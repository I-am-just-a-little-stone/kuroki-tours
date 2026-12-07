/* ==========================================================================
   Kuroki Tours — site behaviour
   Season/year · mega menu · hero carousel · tabs · atlas filters · reviews
   newsletter demo · sumo demo · read progress · announcement
   ========================================================================== */
(function () {
  "use strict"; 

  var docEl = document.documentElement;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var KEYS = {
    season: "kuroki.season",
    year: "kuroki.year",
    reviews: "kuroki.reviews",
    newsletter: "kuroki.newsletter",
    sumo: "kuroki.sumo",
    settings: "kuroki.settings",
    notice: "kuroki.noticeDismissed",
    hiddenPages: "kuroki.pages.hidden",
    customPages: "kuroki.pages.custom"
  };
  var SEASONS = ["spring", "summer", "autumn", "winter"];
  var SEASON_NAME = { spring: "Spring", summer: "Summer", autumn: "Autumn", winter: "Winter" };

  function read(key, fallback) {
    try {
      var raw = window.localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (error) {
      return fallback;
    }
  }

  function save(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
      return true;
    } catch (error) {
      return false;
    }
  }

  function autoSeason() {
    var month = new Date().getMonth();
    if (month >= 2 && month <= 4) return "spring";
    if (month >= 5 && month <= 7) return "summer";
    if (month >= 8 && month <= 10) return "autumn";
    return "winter";
  }

  function getSeason() {
    var stored = read(KEYS.season, null);
    if (SEASONS.indexOf(stored) !== -1) return stored;
    var attr = docEl.getAttribute("data-season");
    if (SEASONS.indexOf(attr) !== -1) return attr;
    return autoSeason();
  }

  function getYear() {
    var stored = read(KEYS.year, null);
    var year = parseInt(stored, 10);
    if (!year || year < 2024 || year > 2100) year = new Date().getFullYear();
    return year;
  }

  function seasonLabel(season, year) {
    if (season === "winter") {
      var next = String(year + 1).slice(-2);
      return "Winter " + year + "/" + next;
    }
    return SEASON_NAME[season] + " " + year;
  }

  function applySeason() {
    var season = getSeason();
    var label = seasonLabel(season, getYear());
    docEl.setAttribute("data-season", season);
    document.querySelectorAll("[data-season-label]").forEach(function (el) {
      el.textContent = label;
    });
  }

  applySeason();

  /* Settings ------------------------------------------------------------- */
  var settings = read(KEYS.settings, {}) || {};

  function injectAnnouncement() {
    if (!settings.announcement || settings.announcementOn === false) return;
    var dismissed = read(KEYS.notice, null);
    if (dismissed === settings.announcement) return;
    if (document.querySelector(".site-notice")) return;
    var notice = document.createElement("div");
    notice.className = "site-notice";
    notice.setAttribute("role", "status");
    var mark = document.createElement("i");
    var text = document.createElement("p");
    text.textContent = settings.announcement;
    var close = document.createElement("button");
    close.type = "button";
    close.setAttribute("aria-label", "Dismiss announcement");
    close.textContent = "×";
    close.addEventListener("click", function () {
      save(KEYS.notice, settings.announcement);
      notice.remove();
    });
    notice.appendChild(mark);
    notice.appendChild(text);
    notice.appendChild(close);
    document.body.appendChild(notice);
  }

  function injectMaintenance() {
    if (settings.maintenance !== true) return;
    if (/admin\.html$/.test(window.location.pathname)) return;
    if (document.querySelector(".site-maintenance")) return;
    var panel = document.createElement("div");
    panel.className = "site-maintenance";
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-modal", "true");
    panel.setAttribute("aria-label", "Site preview paused");
    var inner = document.createElement("div");
    var kicker = document.createElement("span");
    kicker.className = "mono";
    kicker.textContent = "Kuroki · preview mode";
    var title = document.createElement("h1");
    title.textContent = "The studio is editing.";
    var copy = document.createElement("p");
    copy.textContent =
      settings.maintenanceText ||
      "This preview has been paused from the admin demo. Open the admin panel to switch it back on.";
    var link = document.createElement("a");
    link.className = "btn btn--red";
    link.href = "admin.html";
    link.textContent = "Open admin";
    inner.appendChild(kicker);
    inner.appendChild(title);
    inner.appendChild(copy);
    inner.appendChild(link);
    panel.appendChild(inner);
    document.body.appendChild(panel);
    document.body.classList.add("is-locked");
  }

  injectAnnouncement();
  injectMaintenance();

  /* Admin-managed pages --------------------------------------------------
     Hidden pages lose every link in this browser. Published custom pages
     are added as a quiet row in the footer. Both live in localStorage. */
  function initManagedPages() {
    var hidden = read(KEYS.hiddenPages, []);
    if (!Array.isArray(hidden)) hidden = [];

    function linkTarget(href) {
      return String(href || "").split("?")[0].split("#")[0].replace(/^\.\//, "");
    }

    if (hidden.length) {
      document.querySelectorAll("a[href]").forEach(function (anchor) {
        if (hidden.indexOf(linkTarget(anchor.getAttribute("href"))) !== -1) {
          anchor.hidden = true;
          anchor.setAttribute("data-page-hidden", "true");
        }
      });
      var current = linkTarget(window.location.pathname.split("/").pop());
      if (hidden.indexOf(current) !== -1) {
        var ribbon = document.createElement("div");
        ribbon.className = "page-hidden-ribbon";
        var text = document.createElement("span");
        text.textContent = "Hidden page · local preview";
        var link = document.createElement("a");
        link.href = "admin.html#pages";
        link.textContent = "Restore in admin";
        ribbon.appendChild(text);
        ribbon.appendChild(link);
        document.body.appendChild(ribbon);
      }
    }

    var custom = read(KEYS.customPages, []);
    if (!Array.isArray(custom)) custom = [];
    var published = custom.filter(function (page) {
      return page && page.slug && page.title && page.status === "published";
    });
    if (!published.length) return;
    var bottom = document.querySelector(".site-footer__bottom");
    if (!bottom) return;
    var row = document.createElement("p");
    row.className = "site-footer__custom";
    var label = document.createElement("span");
    label.className = "mono";
    label.textContent = "Studio pages";
    row.appendChild(label);
    published.slice(0, 6).forEach(function (page) {
      var anchor = document.createElement("a");
      anchor.href = "custom.html?slug=" + encodeURIComponent(page.slug);
      anchor.textContent = page.title;
      row.appendChild(anchor);
    });
    bottom.appendChild(row);
  }

  initManagedPages();

  if (settings.hideReviews === true) {
    document.querySelectorAll(".reviews-section").forEach(function (section) {
      section.hidden = true;
    });
  }

  /* Mega menu ------------------------------------------------------------ */
  var mega = document.querySelector("[data-mega]");
  var megaToggle = document.querySelector("[data-mega-toggle]");

  function closeMega() {
    if (!mega || !megaToggle) return;
    mega.classList.remove("is-open");
    mega.setAttribute("aria-hidden", "true");
    megaToggle.setAttribute("aria-expanded", "false");
  }

  if (mega && megaToggle) {
    megaToggle.addEventListener("click", function () {
      var open = mega.classList.toggle("is-open");
      mega.setAttribute("aria-hidden", open ? "false" : "true");
      megaToggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("click", function (event) {
      if (!mega.classList.contains("is-open")) return;
      if (mega.contains(event.target) || megaToggle.contains(event.target)) return;
      closeMega();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeMega();
    });
    mega.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMega();
    });
  }

  /* Hero carousel -------------------------------------------------------- */
  function initCarousel() {
    var carousel = document.querySelector("[data-hero-carousel]");
    if (!carousel) return;
    var slides = Array.prototype.slice.call(carousel.querySelectorAll("[data-hero-slide]"));
    var dots = Array.prototype.slice.call(carousel.querySelectorAll("[data-hero-dot]"));
    var prev = carousel.querySelector("[data-hero-prev]");
    var next = carousel.querySelector("[data-hero-next]");
    var caption = carousel.querySelector("[data-hero-caption]");
    if (slides.length < 2) return;
    var index = 0;
    var timer = null;

    function updateCaption() {
      if (!caption) return;
      var slide = slides[index];
      var place = slide.getAttribute("data-caption") || "";
      var region = slide.getAttribute("data-region") || "Japan";
      var count = (index + 1 < 10 ? "0" : "") + (index + 1) + " / " + (slides.length < 10 ? "0" : "") + slides.length;
      caption.classList.add("is-changing");
      window.setTimeout(function () {
        caption.innerHTML = "";
        var meta = document.createElement("span");
        meta.className = "mono";
        meta.textContent = region + " · " + count;
        var strong = document.createElement("strong");
        strong.textContent = place;
        caption.appendChild(meta);
        caption.appendChild(strong);
        caption.classList.remove("is-changing");
      }, reduceMotion ? 0 : 220);
    }

    function show(target, manual) {
      if (target === index) return;
      slides[index].classList.remove("is-active");
      if (dots[index]) dots[index].setAttribute("aria-current", "false");
      index = (target + slides.length) % slides.length;
      slides[index].classList.add("is-active");
      if (dots[index]) dots[index].setAttribute("aria-current", "true");
      updateCaption();
      if (manual) start();
    }

    function start() {
      stop();
      if (reduceMotion) return;
      timer = window.setInterval(function () {
        if (document.hidden) return;
        show(index + 1, false);
      }, 6500);
    }

    function stop() {
      if (timer) window.clearInterval(timer);
      timer = null;
    }

    dots.forEach(function (dot, i) {
      dot.addEventListener("click", function () {
        show(i, true);
      });
    });
    if (prev) prev.addEventListener("click", function () { show(index - 1, true); });
    if (next) next.addEventListener("click", function () { show(index + 1, true); });

    carousel.addEventListener("mouseenter", stop);
    carousel.addEventListener("mouseleave", start);
    carousel.addEventListener("focusin", stop);
    carousel.addEventListener("focusout", function (event) {
      if (!carousel.contains(event.relatedTarget)) start();
    });
    document.addEventListener("visibilitychange", function () {
      if (document.hidden) stop();
      else start();
    });

    updateCaption();
    start();
  }

  initCarousel();

  /* Season tabs ---------------------------------------------------------- */
  function initSeasonBoard() {
    var board = document.querySelector("[data-season-board]");
    if (!board) return;
    var tabs = Array.prototype.slice.call(board.querySelectorAll("[data-season-tab]"));
    var panels = Array.prototype.slice.call(board.querySelectorAll("[data-season-panel]"));
    if (!tabs.length) return;

    function activate(id, focus) {
      tabs.forEach(function (tab) {
        var on = tab.getAttribute("data-season-tab") === id;
        tab.setAttribute("aria-selected", on ? "true" : "false");
        tab.classList.toggle("is-active", on);
        if (on && focus) tab.focus();
      });
      panels.forEach(function (panel) {
        var on = panel.getAttribute("data-season-panel") === id;
        panel.classList.toggle("is-active", on);
        if (on) panel.removeAttribute("hidden");
        else panel.setAttribute("hidden", "");
      });
    }

    tabs.forEach(function (tab, i) {
      tab.addEventListener("click", function () {
        activate(tab.getAttribute("data-season-tab"), false);
      });
      tab.addEventListener("keydown", function (event) {
        if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
        event.preventDefault();
        var next = (i + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
        activate(tabs[next].getAttribute("data-season-tab"), true);
      });
    });

    var current = getSeason();
    if (tabs.some(function (tab) { return tab.getAttribute("data-season-tab") === current; })) {
      activate(current, false);
    }
  }

  initSeasonBoard();

  /* Atlas filters -------------------------------------------------------- */
  function initAtlas() {
    document.querySelectorAll("[data-atlas]").forEach(function (root) {
      var search = root.querySelector("[data-atlas-search]");
      var region = root.querySelector("[data-atlas-region-select]");
      var chips = Array.prototype.slice.call(root.querySelectorAll("[data-atlas-cat]"));
      var rows = Array.prototype.slice.call(root.querySelectorAll(".atlas-row"));
      var count = root.querySelector("[data-atlas-count]");
      var empty = root.querySelector("[data-atlas-empty]");
      var cat = "all";
      var params = new URLSearchParams(window.location.search);

      if (params.get("q") && search) search.value = params.get("q");
      if (params.get("region") && region) region.value = params.get("region");
      if (params.get("cat") && chips.some(function (c) { return c.getAttribute("data-atlas-cat") === params.get("cat"); })) {
        cat = params.get("cat");
      }

      function apply() {
        var query = (search ? search.value : "").trim().toLowerCase();
        var regionValue = region ? region.value : "all";
        var shown = 0;
        rows.forEach(function (row) {
          var name = row.getAttribute("data-name") || "";
          var tags = row.getAttribute("data-tags") || "";
          var rowRegion = row.getAttribute("data-region") || "";
          var rowCat = row.getAttribute("data-cat") || "";
          var managedHidden = row.getAttribute("data-page-hidden") === "true";
          var match = (!query || name.indexOf(query) !== -1 || tags.indexOf(query) !== -1) &&
            (regionValue === "all" || rowRegion === regionValue) &&
            (cat === "all" || rowCat === cat) && !managedHidden;
          row.hidden = !match;
          if (match) shown += 1;
        });
        if (count) {
          var total = count.getAttribute("data-total") || rows.length;
          count.textContent = shown === rows.length ? rows.length + " places" : shown + " of " + total + " places";
        }
        if (empty) empty.hidden = shown !== 0;
      }

      chips.forEach(function (chip) {
        var active = chip.getAttribute("data-atlas-cat") === cat;
        chip.classList.toggle("is-active", active);
        chip.setAttribute("aria-pressed", active ? "true" : "false");
        chip.addEventListener("click", function () {
          cat = chip.getAttribute("data-atlas-cat");
          chips.forEach(function (c) {
            var on = c === chip;
            c.classList.toggle("is-active", on);
            c.setAttribute("aria-pressed", on ? "true" : "false");
          });
          apply();
        });
      });
      if (search) search.addEventListener("input", apply);
      if (region) region.addEventListener("change", apply);
      apply();
    });
  }

  initAtlas();

  /* Newsletter demo ------------------------------------------------------ */
  function initNewsletter() {
    document.querySelectorAll("[data-newsletter]").forEach(function (form) {
      var status =
        form.querySelector("[data-newsletter-status]") ||
        (form.parentElement && form.parentElement.querySelector("[data-newsletter-status]"));
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        var input = form.querySelector('input[type="email"]');
        if (!input) return;
        var email = input.value.trim();
        if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email)) {
          if (status) {
            status.textContent = "That email does not look quite right.";
            status.classList.add("is-error");
            status.classList.remove("is-success");
          }
          input.focus();
          return;
        }
        var list = read(KEYS.newsletter, []);
        if (!Array.isArray(list)) list = [];
        if (list.indexOf(email) === -1) list.push(email);
        save(KEYS.newsletter, list);
        if (status) {
          status.textContent = "You're on the list — saved in this browser only.";
          status.classList.add("is-success");
          status.classList.remove("is-error");
        }
        form.reset();
      });
    });
  }

  initNewsletter();

  /* Sample reviews from admin state -------------------------------------- */
  function svgStar() {
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("fill", "currentColor");
    svg.setAttribute("aria-hidden", "true");
    var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    path.setAttribute("d", "m12 3 2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6L3.3 9.3l6.1-.7L12 3Z");
    svg.appendChild(path);
    return svg;
  }

  function initReviews() {
    var grid = document.querySelector("[data-reviews-grid]");
    if (!grid) return;
    var stored = read(KEYS.reviews, null);
    if (!Array.isArray(stored) || !stored.length) return;
    grid.innerHTML = "";
    stored.forEach(function (review) {
      var card = document.createElement("article");
      card.className = "review-card";
      var stars = document.createElement("div");
      stars.className = "review-card__stars";
      var rating = Math.max(1, Math.min(5, parseInt(review.rating, 10) || 5));
      stars.setAttribute("aria-label", rating + " out of 5");
      for (var i = 0; i < rating; i += 1) stars.appendChild(svgStar());
      var quote = document.createElement("blockquote");
      quote.textContent = "\u201C" + (review.quote || "") + "\u201D";
      var by = document.createElement("div");
      by.className = "review-card__by";
      var avatar = document.createElement("span");
      avatar.className = "review-card__avatar";
      avatar.textContent = (review.name || "KT").replace(/[^A-Za-z\u00C0-\u024F]/g, "").slice(0, 2).toUpperCase() || "KT";
      var meta = document.createElement("div");
      var name = document.createElement("strong");
      name.textContent = review.name || "Traveller";
      var city = document.createElement("span");
      city.textContent = (review.city || "Japan") + " · sample editorial";
      meta.appendChild(name);
      meta.appendChild(city);
      by.appendChild(avatar);
      by.appendChild(meta);
      card.appendChild(stars);
      card.appendChild(quote);
      card.appendChild(by);
      grid.appendChild(card);
    });
  }

  initReviews();

  /* Sumo demo ------------------------------------------------------------ */
  var SUMO_SCORES = {
    Kurogane: 14, Hoshizakura: 13, Takanami: 11, Onikaze: 10,
    Shirayuki: 9, Ryujin: 8, Komainu: 8, Yamabiko: 7, Aobane: 6, Kintsugi: 5
  };

  function initSumo() {
    var game = document.querySelector("[data-sumo-game]");
    if (!game) return;
    var form = game.querySelector("[data-sumo-form]");
    var result = game.querySelector("[data-sumo-result]");
    if (!form || !result) return;
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var picks = Array.prototype.slice.call(form.querySelectorAll("select")).map(function (select) {
        return select.value;
      });
      if (picks.some(function (p) { return !p; })) {
        result.hidden = false;
        result.textContent = "Pick one wrestler in every slot.";
        return;
      }
      if (new Set(picks).size !== picks.length) {
        result.hidden = false;
        result.textContent = "You have picked the same wrestler twice. One card, five different names.";
        return;
      }
      var total = picks.reduce(function (sum, name) { return sum + (SUMO_SCORES[name] || 0); }, 0);
      var best = read(KEYS.sumo, null);
      var isBest = !best || total > best.total;
      if (isBest) save(KEYS.sumo, { picks: picks, total: total, date: new Date().toISOString() });
      result.hidden = false;
      result.innerHTML = "";
      var kicker = document.createElement("span");
      kicker.className = "mono";
      kicker.textContent = isBest ? "New personal best" : "Card submitted";
      var score = document.createElement("strong");
      score.textContent = total + " wins";
      var list = document.createElement("p");
      list.textContent = picks.join(" · ");
      var note = document.createElement("small");
      note.textContent = "Demo scoring based on fictional results. Saved in this browser only.";
      result.appendChild(kicker);
      result.appendChild(score);
      result.appendChild(list);
      result.appendChild(note);
    });
  }

  initSumo();

  /* Reading progress ----------------------------------------------------- */
  function initReadProgress() {
    if (!document.querySelector(".article-body") && !document.querySelector(".dest-content")) return;
    var bar = document.createElement("div");
    bar.className = "read-progress";
    bar.setAttribute("aria-hidden", "true");
    document.body.appendChild(bar);

    function update() {
      var height = docEl.scrollHeight - window.innerHeight;
      var progress = height > 0 ? Math.min(1, Math.max(0, window.scrollY / height)) : 0;
      bar.style.width = (progress * 100).toFixed(1) + "%";
    }

    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update, { passive: true });
    update();
  }

  initReadProgress();

  /* Current year (if main.js has not already set it) ---------------------- */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });
})();
