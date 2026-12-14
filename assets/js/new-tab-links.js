// On computers, open links to other sites and to files (PDF, slides, images...)
// in a new tab. Links between pages of this site stay in the same tab, and
// phones and tablets keep the browser's default. Switch: new_tab_links in _config.yml.
(function () {
  var desktop = window.matchMedia("(hover: hover) and (pointer: fine) and (min-width: 768px)");
  var FILE = /\.(pdf|pptx?|docx?|xlsx?|zip|bib|txt|jpe?g|png|gif|webp|svg|mp4|webm|mp3)$/i;

  function opensNewTab(a) {
    if (!a.href || a.hasAttribute("download") || a.target) return false;
    var url;
    try {
      url = new URL(a.href, location.href);
    } catch (e) {
      return false;
    }
    if (url.protocol !== "http:" && url.protocol !== "https:") return false;
    if (url.origin !== location.origin) return true;
    return FILE.test(url.pathname) || url.pathname.indexOf("/assets/") !== -1;
  }

  // Decided at click time, so links added later (search, translation) follow the same rule.
  document.addEventListener(
    "click",
    function (event) {
      if (!desktop.matches || event.defaultPrevented || event.button !== 0) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      var a = event.target.closest && event.target.closest("a[href]");
      if (!a || !opensNewTab(a)) return;
      a.target = "_blank";
      var rel = (a.getAttribute("rel") || "").split(/\s+/);
      if (rel.indexOf("noopener") === -1) rel.push("noopener");
      a.setAttribute("rel", rel.join(" ").trim());
    },
    true
  );
})();
