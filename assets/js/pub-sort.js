// Publications: switch between "By type" (the page as built: type sections, years inside)
// and "By year" (years, with each year's papers in the same type order, no type headings).
// The list items are moved between the two views, not copied, so every id stays unique and
// the Bib/Abstract buttons keep working. The choice is remembered on this device.
(function () {
  var byType = document.getElementById("pub-by-type");
  var byYear = document.getElementById("pub-by-year");
  var toggle = document.querySelector(".pub-sort .lg-segmented");
  if (!byType || !byYear || !toggle) return;

  // Walk the type view once: remember each paper's year and its original slot.
  var items = [];
  byType.querySelectorAll("h2.bibliography").forEach(function (h2) {
    var year = parseInt(h2.textContent, 10) || 0;
    var ol = h2.nextElementSibling;
    while (ol && ol.tagName !== "OL") ol = ol.nextElementSibling;
    if (!ol) return;
    Array.prototype.slice.call(ol.children).forEach(function (li) {
      items.push({ li: li, year: year, home: ol, order: items.length });
    });
  });
  if (!items.length) return;

  // Build the year view's skeleton: newest year first, papers keep the type order.
  var years = [];
  items.forEach(function (it) {
    if (years.indexOf(it.year) < 0) years.push(it.year);
  });
  years.sort(function (a, b) {
    return b - a;
  });
  var yearLists = {};
  years.forEach(function (y) {
    var h2 = document.createElement("h2");
    h2.className = "bibliography";
    h2.textContent = y;
    var ol = document.createElement("ol");
    ol.className = "bibliography";
    byYear.appendChild(h2);
    byYear.appendChild(ol);
    yearLists[y] = ol;
  });

  var current = "type";
  function show(mode) {
    if (mode === current) return;
    current = mode;
    items.forEach(function (it) {
      (mode === "year" ? yearLists[it.year] : it.home).appendChild(it.li);
    });
    byType.hidden = mode === "year";
    byYear.hidden = mode !== "year";
    toggle.querySelectorAll("[data-sort]").forEach(function (b) {
      var on = b.getAttribute("data-sort") === mode;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    // let the search box re-apply its filter to the view now showing
    var search = document.getElementById("bibsearch");
    if (search && search.value) search.dispatchEvent(new Event("input"));
  }

  function pick(e) {
    var b = e.target.closest("[data-sort]");
    if (!b) return;
    if (e.type === "keydown" && e.key !== "Enter" && e.key !== " ") return;
    e.preventDefault();
    var mode = b.getAttribute("data-sort");
    show(mode);
    try {
      localStorage.setItem("pub-sort", mode);
    } catch (err) {}
  }
  toggle.addEventListener("click", pick);
  toggle.addEventListener("keydown", pick);

  var saved = null;
  try {
    saved = localStorage.getItem("pub-sort");
  } catch (err) {}
  if (saved === "year") show("year");
})();
