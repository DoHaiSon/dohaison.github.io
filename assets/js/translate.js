/*
 * On-demand page translation for al-folio (free, no API key, no files to maintain).
 *
 * Nothing happens when a page opens. When a visitor picks a language from the
 * navbar's translate button, the visible text of the current page is sent to
 * Google Translate's free public endpoint (translate.googleapis.com, client=gtx,
 * which allows browser requests) and swapped in place. New and updated pages
 * work with no extra step, because the text is read from the page itself.
 *
 * If anything goes wrong (offline, blocked by the network, rate limit, timeout),
 * the page is put back exactly as it was in the original language and a pop-up
 * explains what happened. The visitor never leaves the page.
 *
 * Choosing the original language again restores the original text.
 */
(function () {
  "use strict";

  var cfg = window.LG_TRANSLATE || {};
  var SOURCE = cfg.source || "en";
  var ENDPOINT = cfg.endpoint || "https://translate.googleapis.com/translate_a/single";
  var CACHE_PREFIX = "lg-tr-cache:";
  var LANG_KEY = "lg-tr-lang"; // the language the visitor picked, kept across pages
  var MAX_CHARS = 1800; // per request, keeps the GET URL well under limits
  var TIMEOUT_MS = 15000;

  var SKIP_TAGS = {
    SCRIPT: 1,
    STYLE: 1,
    NOSCRIPT: 1,
    CODE: 1,
    PRE: 1,
    KBD: 1,
    SAMP: 1,
    TEXTAREA: 1,
    INPUT: 1,
    SELECT: 1,
    OPTION: 1,
    SVG: 1,
    MATH: 1,
    "MJX-CONTAINER": 1,
    "NINJA-KEYS": 1,
    TEMPLATE: 1,
    IFRAME: 1,
  };
  var SKIP_SELECTOR = [
    "code",
    "pre",
    "kbd",
    "samp",
    "noscript",
    "textarea",
    "svg",
    "math",
    "mjx-container",
    "ninja-keys",
    ".highlight",
    ".notranslate",
    "[translate='no']",
    ".MathJax",
    ".author",
    ".navbar-brand",
    ".bibtex",
    ".ti",
    ".fa",
    ".fab",
    ".fas",
    ".far",
    ".ai",
    ".badges",
    "abbr",
    ".lg-toast",
    ".lg-dialog",
  ].join(",");

  var originals = new Map(); // Text node -> original text
  var memory = {}; // lang -> { source text: translation }
  var current = SOURCE;
  var running = 0;

  function norm(s) {
    return s.replace(/\s+/g, " ").trim();
  }

  function worthTranslating(key) {
    if (key.length < 2) return false;
    if (!/[A-Za-zÀ-ɏ]/.test(key)) return false; // numbers, symbols, years
    if (/^(https?:\/\/|www\.)\S+$/.test(key)) return false;
    if (/^[\w.+-]+@[\w-]+\.[\w.]+$/.test(key)) return false;
    if (/\$|\\\(|\\\[/.test(key)) return false; // raw LaTeX before MathJax runs
    return true;
  }

  function collect(root) {
    var nodes = [];
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentElement;
        if (!p) return NodeFilter.FILTER_REJECT;
        if (SKIP_TAGS[p.tagName]) return NodeFilter.FILTER_REJECT;
        if (p.closest(SKIP_SELECTOR)) return NodeFilter.FILTER_REJECT;
        return worthTranslating(norm(n.nodeValue)) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      },
    });
    while (walker.nextNode()) nodes.push(walker.currentNode);
    return nodes;
  }

  // A small per-tab cache of earlier answers, so switching back and forth
  // between languages doesn't ask the API again. It is not a file in the repo.
  function loadCache(lang) {
    if (memory[lang]) return memory[lang];
    var obj = {};
    try {
      obj = JSON.parse(sessionStorage.getItem(CACHE_PREFIX + lang) || "{}") || {};
    } catch (e) {
      obj = {};
    }
    memory[lang] = Object.assign(obj, (cfg.fixed || {})[lang]);
    return obj;
  }

  function saveCache(lang) {
    try {
      sessionStorage.setItem(CACHE_PREFIX + lang, JSON.stringify(memory[lang] || {}));
    } catch (e) {
      /* storage full or blocked: the in-memory cache still works */
    }
  }

  function makeError(kind, status) {
    var e = new Error(kind);
    e.kind = kind;
    e.status = status;
    return e;
  }

  function fetchWithTimeout(url) {
    if (typeof AbortController === "undefined") return fetch(url);
    var ctl = new AbortController();
    var timer = setTimeout(function () {
      ctl.abort();
    }, TIMEOUT_MS);
    return fetch(url, { signal: ctl.signal }).then(
      function (r) {
        clearTimeout(timer);
        return r;
      },
      function (e) {
        clearTimeout(timer);
        throw e;
      }
    );
  }

  // One request translates many strings: they are joined with newlines and the
  // endpoint returns the same lines translated.
  function requestBatch(lang, keys) {
    var url =
      ENDPOINT +
      "?client=gtx&dt=t&sl=" +
      encodeURIComponent(SOURCE) +
      "&tl=" +
      encodeURIComponent(lang) +
      "&q=" +
      encodeURIComponent(keys.join("\n"));
    return fetchWithTimeout(url)
      .then(function (r) {
        if (r.status === 429) throw makeError("limit", 429);
        if (!r.ok) throw makeError("http", r.status);
        return r.json();
      })
      .then(function (data) {
        var text = (data && data[0] ? data[0] : [])
          .map(function (seg) {
            return seg && seg[0] ? seg[0] : "";
          })
          .join("");
        var lines = text.split("\n");
        if (lines.length !== keys.length) return null; // caller retries one by one
        var out = {};
        keys.forEach(function (k, i) {
          out[k] = lines[i].trim();
        });
        return out;
      });
  }

  function translateMissing(lang, keys) {
    var batches = [];
    var batch = [];
    var size = 0;
    keys.forEach(function (k) {
      if (size + k.length > MAX_CHARS && batch.length) {
        batches.push(batch);
        batch = [];
        size = 0;
      }
      batch.push(k);
      size += k.length + 1;
    });
    if (batch.length) batches.push(batch);

    var cache = loadCache(lang);
    var queue = batches.slice();
    function worker() {
      var b = queue.shift();
      if (!b) return Promise.resolve();
      return requestBatch(lang, b)
        .then(function (res) {
          if (res) {
            Object.assign(cache, res);
            return;
          }
          // Line count did not match: ask for these strings one at a time.
          return b.reduce(function (p, k) {
            return p.then(function () {
              return requestBatch(lang, [k]).then(function (one) {
                if (one) Object.assign(cache, one);
              });
            });
          }, Promise.resolve());
        })
        .then(worker);
    }
    // Three requests at a time keeps us polite to the free endpoint.
    return Promise.all([worker(), worker(), worker()]).then(function () {
      saveCache(lang);
    });
  }

  function keepSpacing(original, translated) {
    var lead = original.match(/^\s*/)[0];
    var trail = original.match(/\s*$/)[0];
    return lead + translated + trail;
  }

  function apply(nodes, table) {
    var done = 0;
    nodes.forEach(function (n) {
      var src = originals.has(n) ? originals.get(n) : n.nodeValue;
      var t = table[norm(src)];
      if (t) {
        if (!originals.has(n)) originals.set(n, n.nodeValue);
        n.nodeValue = keepSpacing(src, t);
        done++;
      }
    });
    return done;
  }

  function restore() {
    originals.forEach(function (orig, n) {
      n.nodeValue = orig;
    });
    originals.clear();
    document.documentElement.lang = SOURCE;
    document.documentElement.removeAttribute("data-translated");
  }

  function setBusy(on) {
    var el = document.getElementById("lg-lang");
    if (el) el.classList.toggle("is-busy", on);
    var btn = document.getElementById("lg-lang-btn");
    if (btn) btn.setAttribute("aria-busy", on ? "true" : "false");
  }

  function langName(code) {
    var b = document.querySelector('#lg-lang-menu [data-lang="' + code + '"] span');
    return b ? b.textContent : code;
  }

  function updateUI(lang) {
    var code = document.getElementById("lg-lang-code");
    if (code) code.textContent = lang.split("-")[0].toUpperCase();
    document.querySelectorAll("#lg-lang-menu [data-lang]").forEach(function (b) {
      b.setAttribute("aria-checked", b.getAttribute("data-lang") === lang ? "true" : "false");
    });
  }

  var toastTimer;
  function toast(message, actionLabel, action) {
    var el = document.querySelector(".lg-toast");
    if (!el) {
      el = document.createElement("div");
      el.className = "lg-toast notranslate";
      el.setAttribute("translate", "no");
      el.setAttribute("role", "status");
      document.body.appendChild(el);
    }
    el.textContent = "";
    var span = document.createElement("span");
    span.textContent = message;
    el.appendChild(span);
    if (actionLabel) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = actionLabel;
      btn.addEventListener("click", function () {
        el.classList.remove("is-visible");
        action();
      });
      el.appendChild(btn);
    }
    el.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.classList.remove("is-visible");
    }, 5000);
  }

  // The pop-up shown when translation fails. The page itself stays as it was.
  function failDialog(lang, err) {
    var reason;
    if (typeof navigator !== "undefined" && navigator.onLine === false) {
      reason = "Your device seems to be offline.";
    } else if (err && err.kind === "limit") {
      reason = "The free translation service is busy or has reached its limit for now. Please try again in a few minutes.";
    } else if (err && err.name === "AbortError") {
      reason = "The translation service took too long to answer.";
    } else if (err && err.kind === "http") {
      reason = "The translation service answered with an error (HTTP " + err.status + ").";
    } else if (err && err.kind === "empty") {
      reason = "The translation service sent back an empty answer.";
    } else {
      reason = "The translation service could not be reached. A network, browser extension or privacy setting may be blocking it.";
    }

    var old = document.querySelector(".lg-dialog-backdrop");
    if (old) old.parentNode.removeChild(old);
    var back = document.createElement("div");
    back.className = "lg-dialog-backdrop notranslate";
    back.setAttribute("translate", "no");
    var box = document.createElement("div");
    box.className = "lg-dialog";
    box.setAttribute("role", "alertdialog");
    box.setAttribute("aria-modal", "true");
    box.setAttribute("aria-labelledby", "lg-dialog-title");
    box.setAttribute("aria-describedby", "lg-dialog-text");

    var icon = document.createElement("div");
    icon.className = "lg-dialog-icon";
    icon.innerHTML = '<i class="ti ti-language-off"></i>';
    var h = document.createElement("h2");
    h.id = "lg-dialog-title";
    h.textContent = "Couldn't translate this page to " + langName(lang);
    var p = document.createElement("p");
    p.id = "lg-dialog-text";
    p.textContent = reason + " You're still reading the original page.";
    var row = document.createElement("div");
    row.className = "lg-dialog-actions";
    var retry = document.createElement("button");
    retry.type = "button";
    retry.textContent = "Try again";
    var ok = document.createElement("button");
    ok.type = "button";
    ok.className = "is-primary";
    ok.textContent = "OK";
    row.appendChild(retry);
    row.appendChild(ok);
    box.appendChild(icon);
    box.appendChild(h);
    box.appendChild(p);
    box.appendChild(row);
    back.appendChild(box);
    document.body.appendChild(back);

    var lastFocus = document.activeElement;
    function close() {
      back.classList.remove("is-open");
      document.removeEventListener("keydown", onKey);
      setTimeout(function () {
        if (back.parentNode) back.parentNode.removeChild(back);
      }, 250);
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    }
    function onKey(e) {
      if (e.key === "Escape") close();
      if (e.key === "Tab") {
        e.preventDefault(); // keep focus on the two buttons
        (document.activeElement === ok ? retry : ok).focus();
      }
    }
    ok.addEventListener("click", close);
    retry.addEventListener("click", function () {
      close();
      translateTo(lang);
    });
    back.addEventListener("click", function (e) {
      if (e.target === back) close();
    });
    document.addEventListener("keydown", onKey);
    (window.requestAnimationFrame || setTimeout)(function () {
      back.classList.add("is-open");
      ok.focus();
    });
  }

  function rememberLang(lang) {
    try {
      if (lang && lang !== SOURCE) localStorage.setItem(LANG_KEY, lang);
      else localStorage.removeItem(LANG_KEY);
    } catch (e) {}
  }

  function savedLang() {
    try {
      return localStorage.getItem(LANG_KEY);
    } catch (e) {
      return null;
    }
  }

  function translateTo(lang, auto) {
    var ticket = ++running;
    // Always start from the original text, so every lookup uses the source.
    restore();
    if (lang === SOURCE) {
      rememberLang(SOURCE);
      current = SOURCE;
      updateUI(SOURCE);
      setBusy(false);
      return Promise.resolve();
    }
    setBusy(true);
    var nodes = collect(document.body);
    var cache = loadCache(lang);
    var missing = [];
    var seen = {};
    nodes.forEach(function (n) {
      var k = norm(n.nodeValue);
      if (!cache[k] && !seen[k]) {
        seen[k] = 1;
        missing.push(k);
      }
    });

    var work = missing.length ? translateMissing(lang, missing) : Promise.resolve();
    return work
      .then(function () {
        if (ticket !== running) return;
        var done = apply(nodes, loadCache(lang));
        if (!done && nodes.length) throw makeError("empty");
        current = lang;
        rememberLang(lang);
        updateUI(lang);
        document.documentElement.lang = lang;
        document.documentElement.setAttribute("data-translated", lang);
        setBusy(false);
        toast("Translated to " + langName(lang) + " by Google Translate", "Show original", function () {
          translateTo(SOURCE);
        });
      })
      .catch(function (err) {
        if (ticket !== running) return;
        // Put the page back exactly as it was and explain what happened.
        restore();
        current = SOURCE;
        rememberLang(SOURCE);
        updateUI(SOURCE);
        setBusy(false);
        failDialog(lang, err);
      });
  }

  function initMenu() {
    var btn = document.getElementById("lg-lang-btn");
    var menu = document.getElementById("lg-lang-menu");
    if (!btn || !menu) return;
    function close() {
      menu.classList.remove("is-open");
      btn.setAttribute("aria-expanded", "false");
    }
    btn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = !menu.classList.contains("is-open");
      menu.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) {
        var sel = menu.querySelector('[aria-checked="true"]') || menu.querySelector("button");
        if (sel) sel.focus();
      }
    });
    menu.addEventListener("click", function (e) {
      var item = e.target.closest("[data-lang]");
      if (!item) return;
      close();
      var lang = item.getAttribute("data-lang");
      if (lang !== current) translateTo(lang);
    });
    menu.addEventListener("keydown", function (e) {
      var items = Array.prototype.slice.call(menu.querySelectorAll("[data-lang]"));
      var i = items.indexOf(document.activeElement);
      if (e.key === "ArrowDown") {
        e.preventDefault();
        items[(i + 1) % items.length].focus();
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        items[(i - 1 + items.length) % items.length].focus();
      } else if (e.key === "Escape") {
        close();
        btn.focus();
      }
    });
    document.addEventListener("click", function (e) {
      if (!menu.contains(e.target) && !btn.contains(e.target)) close();
    });
  }

  function init() {
    initMenu();
    updateUI(SOURCE);
    // A visitor who translated one page keeps that language on every page they open next.
    var lang = savedLang();
    if (lang && lang !== SOURCE && document.querySelector('#lg-lang-menu [data-lang="' + lang + '"]')) {
      translateTo(lang, true);
    }
  }

  window.lgTranslate = translateTo;
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
