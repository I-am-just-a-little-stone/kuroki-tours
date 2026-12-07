/* ==========================================================================
   Kuroki Tours — custom page renderer
   Reads a page record created in admin.html from localStorage and renders it
   through text nodes, never innerHTML.
   ========================================================================== */
(function () {
  "use strict";

  var titleEl = document.querySelector("[data-custom-title]");
  if (!titleEl) return;

  function read(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (error) {
      return fallback;
    }
  }

  function slug() {
    return new URLSearchParams(window.location.search).get("slug") || "";
  }

  var pages = read("kuroki.pages.custom", []);
  if (!Array.isArray(pages)) pages = [];
  var page = pages.filter(function (item) {
    return item && item.slug === slug();
  })[0];

  var crumb = document.querySelector("[data-custom-crumb]");
  var section = document.querySelector("[data-custom-section]");
  var date = document.querySelector("[data-custom-date]");
  var summary = document.querySelector("[data-custom-summary]");
  var body = document.querySelector("[data-custom-body]");

  if (!page) {
    if (crumb) crumb.textContent = "Page not found";
    titleEl.textContent = "This page is not in this browser.";
    if (summary) {
      summary.textContent =
        "Custom pages live in the browser that created them. Open the admin demo on this device, or ask the studio for a published link.";
    }
    if (body) {
      body.innerHTML = "";
      var note = document.createElement("p");
      note.textContent =
        "The admin demo is a front-end prototype: it does not write files to a server. A real deployment would store pages in a CMS or database.";
      body.appendChild(note);
    }
    return;
  }

  document.title = page.title + " — Kuroki Tours";
  var meta = document.querySelector('meta[name="description"]');
  if (meta && page.summary) meta.setAttribute("content", page.summary);
  titleEl.textContent = page.title;
  if (crumb) crumb.textContent = page.title;
  if (section) section.textContent = page.section || "Studio";
  if (date && page.updated) {
    var when = new Date(page.updated);
    if (!isNaN(when.getTime())) {
      date.textContent = when.toLocaleDateString("en-GB", {
        day: "2-digit",
        month: "short",
        year: "numeric"
      });
    }
  }
  if (summary) summary.textContent = page.summary || "";

  if (body) {
    body.innerHTML = "";
    var lines = String(page.body || "").replace(/\r\n/g, "\n").split("\n");
    var paragraph = [];
    var list = null;

    function flushParagraph() {
      if (!paragraph.length) return;
      var p = document.createElement("p");
      p.textContent = paragraph.join(" ");
      body.appendChild(p);
      paragraph = [];
    }

    function flushList() {
      if (list) {
        body.appendChild(list);
        list = null;
      }
    }

    lines.forEach(function (line) {
      var trimmed = line.trim();
      if (!trimmed) {
        flushParagraph();
        flushList();
        return;
      }
      if (trimmed.indexOf("## ") === 0) {
        flushParagraph();
        flushList();
        var h2 = document.createElement("h2");
        h2.textContent = trimmed.slice(3);
        body.appendChild(h2);
        return;
      }
      if (trimmed.charAt(0) === ">") {
        flushParagraph();
        flushList();
        var quote = document.createElement("blockquote");
        quote.textContent = trimmed.replace(/^>\s?/, "");
        body.appendChild(quote);
        return;
      }
      if (trimmed.indexOf("- ") === 0) {
        flushParagraph();
        if (!list) list = document.createElement("ul");
        var item = document.createElement("li");
        item.textContent = trimmed.slice(2);
        list.appendChild(item);
        return;
      }
      flushList();
      paragraph.push(trimmed);
    });
    flushParagraph();
    flushList();

    if (!body.childNodes.length) {
      var empty = document.createElement("p");
      empty.textContent = "This page has a title but no body copy yet. Open the admin panel to write it.";
      body.appendChild(empty);
    }
  }
})();
