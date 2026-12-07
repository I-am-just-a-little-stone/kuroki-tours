/* ==========================================================================
   Kuroki Tours — studio admin demo
   Front-end only. All state lives in localStorage under the `kuroki.` prefix.
   ========================================================================== */
(function () {
  "use strict";

  var KEYS = {
    season: "kuroki.season",
    year: "kuroki.year",
    hidden: "kuroki.pages.hidden",
    custom: "kuroki.pages.custom",
    reviews: "kuroki.reviews",
    newsletter: "kuroki.newsletter",
    settings: "kuroki.settings",
    activity: "kuroki.activity",
    notice: "kuroki.noticeDismissed"
  };
  var SEASONS = ["spring", "summer", "autumn", "winter"];
  var SEASON_NAME = { spring: "Spring", summer: "Summer", autumn: "Autumn", winter: "Winter" };
  var SESSION = "kuroki.admin.session";
  var REGISTRY = window.KUROKI_PAGES || { pages: [], groups: [] };
  var VIEW_TITLES = {
    overview: "Overview",
    season: "Season & year",
    pages: "Pages",
    reviews: "Reviews",
    newsletter: "Newsletter",
    settings: "Settings",
    data: "Data & export"
  };
  var DEFAULT_REVIEWS = [
    { id: "sample-1", name: "Elena & Marco", city: "Milan", rating: 5, quote: "We came back with a notebook full of small places we would never have found. The Kyoto morning walk alone was worth the trip." },
    { id: "sample-2", name: "Priya", city: "London", rating: 5, quote: "The map is the thing. I opened it on the train, picked a pin, and ended up in a neighbourhood I had never heard of." },
    { id: "sample-3", name: "Daniel", city: "Seattle", rating: 5, quote: "The weather day saved us. When the mountain closed, the alternative was better than our original plan." },
    { id: "sample-4", name: "Sofia", city: "Lisbon", rating: 5, quote: "First time in Japan and it never felt like a tour. It felt like a very well-read friend had written everything down." }
  ];

  var state = {
    view: "overview",
    season: "winter",
    year: new Date().getFullYear(),
    auto: true,
    pageQuery: "",
    pageGroup: "all",
    editingPage: null,
    editingReview: null
  };

  function $(selector, scope) {
    return (scope || document).querySelector(selector);
  }

  function $$(selector, scope) {
    return Array.prototype.slice.call((scope || document).querySelectorAll(selector));
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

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
      toast("This browser refused the save. Storage may be full or blocked.");
      return false;
    }
  }

  function remove(key) {
    try {
      window.localStorage.removeItem(key);
    } catch (error) {
      /* ignore */
    }
  }

  function autoSeason() {
    var month = new Date().getMonth();
    if (month >= 2 && month <= 4) return "spring";
    if (month >= 5 && month <= 7) return "summer";
    if (month >= 8 && month <= 10) return "autumn";
    return "winter";
  }

  function storedSeason() {
    var value = read(KEYS.season, null);
    return SEASONS.indexOf(value) !== -1 ? value : null;
  }

  function storedYear() {
    var value = parseInt(read(KEYS.year, null), 10);
    if (!value || value < 2024 || value > 2100) return new Date().getFullYear();
    return value;
  }

  function seasonLabel(season, year) {
    if (season === "winter") return "Winter " + year + "/" + String(year + 1).slice(-2);
    return SEASON_NAME[season] + " " + year;
  }

  function getHidden() {
    var list = read(KEYS.hidden, []);
    return Array.isArray(list) ? list.filter(function (item) { return typeof item === "string"; }) : [];
  }

  function getCustom() {
    var list = read(KEYS.custom, []);
    return Array.isArray(list)
      ? list.filter(function (item) { return item && typeof item === "object" && item.slug && item.title; })
      : [];
  }

  function getReviews() {
    var list = read(KEYS.reviews, null);
    if (!Array.isArray(list) || !list.length) return DEFAULT_REVIEWS.slice();
    return list.filter(function (item) { return item && item.quote; });
  }

  function getSubs() {
    var list = read(KEYS.newsletter, []);
    return Array.isArray(list) ? list.filter(function (item) { return typeof item === "string"; }) : [];
  }

  function getSettings() {
    var value = read(KEYS.settings, {});
    return value && typeof value === "object" ? value : {};
  }

  function getActivity() {
    var list = read(KEYS.activity, []);
    return Array.isArray(list) ? list.slice(0, 20) : [];
  }

  function log(action, detail) {
    var list = getActivity();
    list.unshift({ action: action, detail: detail || "", at: new Date().toISOString() });
    save(KEYS.activity, list.slice(0, 20));
    renderActivity();
  }

  /* Toast ----------------------------------------------------------------- */
  var toastTimer = null;
  function toast(message) {
    var node = $("[data-toast]");
    if (!node) return;
    node.textContent = message;
    node.hidden = false;
    if (toastTimer) window.clearTimeout(toastTimer);
    toastTimer = window.setTimeout(function () {
      node.hidden = true;
    }, 3600);
  }

  /* Auth ------------------------------------------------------------------ */
  function hasSession() {
    try {
      return window.sessionStorage.getItem(SESSION) === "open";
    } catch (error) {
      return false;
    }
  }

  function setSession(open) {
    try {
      if (open) window.sessionStorage.setItem(SESSION, "open");
      else window.sessionStorage.removeItem(SESSION);
    } catch (error) {
      /* ignore */
    }
  }

  function showApp() {
    var login = $("[data-admin-login]");
    var app = $("[data-admin-app]");
    if (login) login.hidden = true;
    if (app) app.hidden = false;
    syncFromStore();
    var hash = (window.location.hash || "").replace("#", "");
    setView(VIEW_TITLES[hash] ? hash : "overview", false);
    var main = $("#admin-content");
    if (main) {
      main.setAttribute("tabindex", "-1");
      main.focus({ preventScroll: true });
    }
  }

  function initLogin() {
    if (hasSession()) {
      showApp();
    } else {
      var user = $('[data-login-form] [name="user"]');
      if (user) user.focus({ preventScroll: true });
    }

    var form = $("[data-login-form]");
    if (!form) return;
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var userValue = (form.elements.user.value || "").trim().toLowerCase();
      var passValue = form.elements.password.value || "";
      var error = $("[data-login-error]");
      if (userValue === "studio" && passValue === "kuroki") {
        setSession(true);
        if (error) error.textContent = "";
        showApp();
      } else {
        if (error) error.textContent = "Those are not the demo credentials. Use studio / kuroki.";
        form.elements.password.focus();
      }
    });
  }

  /* Navigation ------------------------------------------------------------ */
  function setView(name, updateHash) {
    if (!VIEW_TITLES[name]) name = "overview";
    state.view = name;
    $$(".admin-view").forEach(function (view) {
      view.hidden = view.getAttribute("data-view") !== name;
    });
    $$("[data-view-link]").forEach(function (button) {
      var on = button.getAttribute("data-view-link") === name;
      if (on) button.setAttribute("aria-current", "true");
      else button.removeAttribute("aria-current");
    });
    var title = $("[data-admin-view-title]");
    if (title) title.textContent = VIEW_TITLES[name];
    if (updateHash !== false) {
      try {
        window.history.replaceState(null, "", "#" + name);
      } catch (error) {
        window.location.hash = name;
      }
    }
    if (name === "data") renderData();
    if (name === "newsletter") renderNewsletter();
    if (name === "reviews") renderReviews();
    window.scrollTo({ top: 0, behavior: "instant" in document.documentElement.style ? "instant" : "auto" });
  }

  function initNav() {
    $$("[data-view-link]").forEach(function (button) {
      button.addEventListener("click", function () {
        setView(button.getAttribute("data-view-link"));
      });
    });
    $$("[data-goto]").forEach(function (button) {
      button.addEventListener("click", function () {
        setView(button.getAttribute("data-goto"));
      });
    });
    var logout = $("[data-logout]");
    if (logout) {
      logout.addEventListener("click", function () {
        setSession(false);
        window.location.reload();
      });
    }
    document.addEventListener("click", function (event) {
      var link = event.target.closest('a[href^="#"]');
      if (!link) return;
      var target = link.getAttribute("href").replace("#", "");
      if (VIEW_TITLES[target]) {
        event.preventDefault();
        setView(target);
      }
    });
  }

  /* Season ---------------------------------------------------------------- */
  function syncSeasonState() {
    var season = storedSeason();
    state.auto = !season;
    state.season = season || autoSeason();
    state.year = storedYear();
    applyAdminSeason();
  }

  function applyAdminSeason() {
    document.documentElement.setAttribute("data-season", state.season);
  }

  function renderSeasonForm() {
    $$("[data-season-choice]").forEach(function (button) {
      var on = button.getAttribute("data-season-choice") === state.season;
      button.setAttribute("aria-checked", on ? "true" : "false");
    });
    var yearInput = $("[data-season-year]");
    if (yearInput) yearInput.value = state.year;
    var auto = $("[data-season-auto]");
    if (auto) auto.checked = state.auto;
    renderSeasonLabels();
  }

  function renderSeasonLabels() {
    var label = seasonLabel(state.season, state.year);
    $$("[data-season-preview]").forEach(function (node) {
      node.textContent = label;
    });
    $$("[data-preview-season]").forEach(function (node) {
      node.textContent = label;
    });
    var top = $("[data-admin-season-label]");
    if (top) top.textContent = label;
    var nav = $("[data-nav-season]");
    if (nav) nav.textContent = SEASON_NAME[state.season];
    var stat = $("[data-stat-season]");
    if (stat) stat.textContent = SEASON_NAME[state.season];
    var statYear = $("[data-stat-year]");
    if (statYear) statYear.textContent = state.year;
    var auto = $("[data-stat-auto]");
    if (auto) auto.textContent = state.auto ? "calendar season" : "pinned season";
    applyAdminSeason();
  }

  function initSeason() {
    $$("[data-season-choice]").forEach(function (button) {
      button.addEventListener("click", function () {
        state.season = button.getAttribute("data-season-choice");
        state.auto = false;
        renderSeasonForm();
      });
    });
    var yearInput = $("[data-season-year]");
    if (yearInput) {
      yearInput.addEventListener("input", function () {
        var value = parseInt(yearInput.value, 10);
        if (value >= 2024 && value <= 2100) {
          state.year = value;
          renderSeasonLabels();
        }
      });
    }
    var auto = $("[data-season-auto]");
    if (auto) {
      auto.addEventListener("change", function () {
        state.auto = auto.checked;
        if (state.auto) state.season = autoSeason();
        renderSeasonForm();
      });
    }
    var saveButton = $("[data-season-save]");
    if (saveButton) {
      saveButton.addEventListener("click", function () {
        if (state.auto) remove(KEYS.season);
        else save(KEYS.season, state.season);
        save(KEYS.year, state.year);
        renderSeasonForm();
        renderStats();
        log("Season updated", seasonLabel(state.season, state.year) + (state.auto ? " · calendar" : " · pinned"));
        toast("Season applied. Open the site in this browser to see it.");
      });
    }
    var resetButton = $("[data-season-reset]");
    if (resetButton) {
      resetButton.addEventListener("click", function () {
        syncSeasonState();
        renderSeasonForm();
        toast("Season fields reset to the saved values.");
      });
    }
  }

  /* Pages ----------------------------------------------------------------- */
  function allPages() {
    var hidden = getHidden();
    var custom = getCustom().map(function (record) {
      return {
        title: record.title,
        href: "custom.html?slug=" + encodeURIComponent(record.slug),
        group: "Custom pages",
        description: record.summary || "",
        kind: "custom",
        visible: record.status === "published",
        record: record
      };
    });
    var core = (REGISTRY.pages || []).map(function (page) {
      return {
        title: page.title,
        href: page.href,
        group: page.group,
        description: page.description || "",
        kind: "core",
        visible: hidden.indexOf(page.href) === -1
      };
    });
    return custom.concat(core);
  }

  function renderPageGroups() {
    var select = $("[data-page-group]");
    if (!select) return;
    var current = state.pageGroup;
    var groups = (REGISTRY.groups || []).slice();
    if (getCustom().length) groups.push("Custom pages");
    select.textContent = "";
    var all = el("option", null, "All groups");
    all.value = "all";
    select.appendChild(all);
    groups.forEach(function (group) {
      var option = el("option", null, group);
      option.value = group;
      select.appendChild(option);
    });
    if (groups.indexOf(current) !== -1 || current === "all") select.value = current;
    else {
      state.pageGroup = "all";
      select.value = "all";
    }
  }

  function renderPages() {
    var host = $("[data-pages-table]");
    if (!host) return;
    var query = state.pageQuery.trim().toLowerCase();
    var pages = allPages().filter(function (page) {
      if (state.pageGroup !== "all" && page.group !== state.pageGroup) return false;
      if (!query) return true;
      return (page.title + " " + page.href + " " + page.group + " " + (page.description || ""))
        .toLowerCase()
        .indexOf(query) !== -1;
    });
    host.textContent = "";
    pages.forEach(function (page) {
      var row = el("div", "admin-row" + (page.visible ? "" : " is-hidden"));
      var title = el("div", "admin-row__title");
      title.appendChild(el("strong", null, page.title));
      var meta = page.kind === "custom"
        ? "custom.html?slug=" + page.record.slug + " · " + (page.record.section || "Studio")
        : page.href;
      title.appendChild(el("small", null, meta));
      row.appendChild(title);
      row.appendChild(el("span", "admin-row__group", page.group));

      var toggle = el("div", "admin-row__toggle");
      var label = el("label", "admin-switch");
      var input = document.createElement("input");
      input.type = "checkbox";
      input.checked = page.visible;
      input.setAttribute("aria-label", (page.visible ? "Hide " : "Show ") + page.title);
      if (page.kind === "core" && page.href === "index.html") {
        input.disabled = true;
        input.checked = true;
      }
      input.addEventListener("change", function () {
        if (page.kind === "core") setCoreVisible(page.href, input.checked);
        else setCustomStatus(page.record.id, input.checked ? "published" : "draft");
      });
      label.appendChild(input);
      label.appendChild(el("span", "admin-switch__track"));
      toggle.appendChild(label);
      toggle.appendChild(el("small", null, page.href === "index.html" ? "Required" : page.visible ? "Live" : "Hidden"));
      row.appendChild(toggle);

      var actions = el("div", "admin-row__actions");
      var view = el("a", null, "Open");
      view.href = page.href;
      view.target = "_blank";
      view.rel = "noopener";
      actions.appendChild(view);
      if (page.kind === "custom") {
        var edit = el("button", null, "Edit");
        edit.type = "button";
        edit.addEventListener("click", function () { openPageForm(page.record); });
        var del = el("button", "is-danger", "Delete");
        del.type = "button";
        del.addEventListener("click", function () { deleteCustomPage(page.record); });
        actions.appendChild(edit);
        actions.appendChild(del);
      } else if (getHidden().indexOf(page.href) !== -1) {
        var restore = el("button", null, "Restore");
        restore.type = "button";
        restore.addEventListener("click", function () { setCoreVisible(page.href, true); });
        actions.appendChild(restore);
      }
      row.appendChild(actions);
      host.appendChild(row);
    });

    var empty = $("[data-pages-empty]");
    if (empty) empty.hidden = pages.length !== 0;
    var count = $("[data-page-count]");
    var total = allPages().length;
    if (count) {
      count.textContent = pages.length === total
        ? total + (total === 1 ? " page" : " pages")
        : pages.length + " of " + total + " pages";
    }
  }

  function setCoreVisible(href, visible) {
    if (href === "index.html") return;
    var hidden = getHidden().filter(function (item) { return item !== href; });
    if (!visible) hidden.push(href);
    save(KEYS.hidden, hidden);
    log(visible ? "Page restored" : "Page hidden", href);
    toast(visible ? "Page restored to navigation." : "Page hidden from navigation in this browser.");
    renderPages();
    renderStats();
  }

  function setCustomStatus(id, status) {
    var list = getCustom().map(function (record) {
      if (record.id !== id) return record;
      var copy = Object.assign({}, record, { status: status, updated: new Date().toISOString() });
      return copy;
    });
    save(KEYS.custom, list);
    log(status === "published" ? "Custom page published" : "Custom page set to draft",
      (list.filter(function (r) { return r.id === id; })[0] || {}).title || "Custom page");
    toast(status === "published" ? "Custom page published." : "Custom page moved to draft.");
    renderPages();
    renderStats();
  }

  function slugify(value) {
    return String(value)
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase()
      .replace(/&/g, " and ")
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "")
      .slice(0, 60);
  }

  var pageDialog = null;
  var pageForm = null;
  var slugEdited = false;

  function openPageForm(record) {
    if (!pageDialog || !pageForm) return;
    state.editingPage = record ? record.id : null;
    pageForm.reset();
    pageForm.elements.id.value = record ? record.id : "";
    pageForm.elements.title.value = record ? record.title : "";
    pageForm.elements.slug.value = record ? record.slug : "";
    pageForm.elements.section.value = record ? record.section || "Studio" : "Studio";
    pageForm.elements.status.value = record ? record.status || "published" : "published";
    pageForm.elements.summary.value = record ? record.summary || "" : "";
    pageForm.elements.body.value = record ? record.body || "" : "";
    slugEdited = Boolean(record);
    var kicker = $("[data-page-dialog-kicker]");
    var title = $("[data-page-dialog-title]");
    var submit = $("[data-page-submit]");
    if (kicker) kicker.textContent = record ? "Edit custom page" : "New page";
    if (title) title.textContent = record ? "Edit the page." : "Add a page.";
    if (submit) submit.textContent = record ? "Save changes" : "Create page";
    var error = $("[data-page-error]");
    if (error) error.textContent = "";
    openDialog(pageDialog);
    pageForm.elements.title.focus();
  }

  function closePageForm() {
    closeDialog(pageDialog);
    state.editingPage = null;
    if (pageForm) pageForm.reset();
  }

  function deleteCustomPage(record) {
    askConfirm(
      "Delete this page?",
      "“" + record.title + "” will be removed from this browser. The generated site files are not touched.",
      "Delete page",
      function () {
        var list = getCustom().filter(function (item) { return item.id !== record.id; });
        save(KEYS.custom, list);
        log("Custom page deleted", record.title);
        toast("Custom page deleted.");
        if (state.editingReview === record.id) state.editingReview = null;
        renderPages();
        renderStats();
      }
    );
  }

  function initPages() {
    pageDialog = $("[data-page-dialog]");
    pageForm = $("[data-page-form]");
    var search = $("[data-page-search]");
    if (search) {
      search.addEventListener("input", function () {
        state.pageQuery = search.value;
        renderPages();
      });
    }
    var group = $("[data-page-group]");
    if (group) {
      group.addEventListener("change", function () {
        state.pageGroup = group.value;
        renderPages();
      });
    }
    var newButton = $("[data-page-new]");
    if (newButton) {
      newButton.addEventListener("click", function () { openPageForm(null); });
    }
    $$("[data-page-cancel]").forEach(function (button) {
      button.addEventListener("click", closePageForm);
    });
    if (pageForm) {
      pageForm.elements.title.addEventListener("input", function () {
        if (slugEdited) return;
        pageForm.elements.slug.value = slugify(pageForm.elements.title.value);
      });
      pageForm.elements.slug.addEventListener("input", function () {
        slugEdited = true;
        pageForm.elements.slug.value = slugify(pageForm.elements.slug.value);
      });
      pageForm.addEventListener("submit", function (event) {
        event.preventDefault();
        var title = pageForm.elements.title.value.trim();
        var slug = slugify(pageForm.elements.slug.value || title);
        var error = $("[data-page-error]");
        if (!title) {
          if (error) error.textContent = "Give the page a title first.";
          pageForm.elements.title.focus();
          return;
        }
        if (!slug) {
          if (error) error.textContent = "The slug needs at least one letter or number.";
          pageForm.elements.slug.focus();
          return;
        }
        var clash = getCustom().filter(function (item) {
          return item.slug === slug && item.id !== state.editingPage;
        });
        if (clash.length) {
          if (error) error.textContent = "Another custom page already uses that slug.";
          pageForm.elements.slug.focus();
          return;
        }
        var record = {
          id: state.editingPage || "page-" + Date.now().toString(36),
          title: title,
          slug: slug,
          section: pageForm.elements.section.value,
          status: pageForm.elements.status.value,
          summary: pageForm.elements.summary.value.trim(),
          body: pageForm.elements.body.value,
          updated: new Date().toISOString()
        };
        var list = getCustom().slice();
        var index = -1;
        list.forEach(function (item, i) { if (item.id === record.id) index = i; });
        if (index === -1) list.unshift(record);
        else list[index] = record;
        save(KEYS.custom, list);
        log(state.editingPage ? "Custom page edited" : "Custom page created", record.title);
        toast(state.editingPage ? "Page saved." : "Page created. Publish status: " + record.status + ".");
        closePageForm();
        renderPages();
        renderStats();
      });
    }
  }

  /* Reviews --------------------------------------------------------------- */
  function stars(rating) {
    var value = Math.max(1, Math.min(5, parseInt(rating, 10) || 5));
    return "★★★★★".slice(0, value) + "☆☆☆☆☆".slice(0, 5 - value);
  }

  function renderReviews() {
    var host = $("[data-reviews-list]");
    var reviews = getReviews();
    if (host) {
      host.textContent = "";
      reviews.forEach(function (review) {
        var item = el("div", "admin-review");
        var top = el("div", "admin-review__top");
        var name = el("div", "admin-review__name");
        name.appendChild(document.createTextNode(review.name || "Traveller"));
        name.appendChild(el("span", null, " · " + (review.city || "Japan")));
        top.appendChild(name);
        top.appendChild(el("span", "admin-stars", stars(review.rating)));
        item.appendChild(top);
        item.appendChild(el("p", "admin-review__quote", "“" + (review.quote || "") + "”"));
        var actions = el("div", "admin-review__actions");
        var edit = el("button", null, "Edit");
        edit.type = "button";
        edit.addEventListener("click", function () { editReview(review); });
        var del = el("button", "is-danger", "Remove");
        del.type = "button";
        del.addEventListener("click", function () {
          askConfirm(
            "Remove this review?",
            "The note from " + (review.name || "this traveller") + " will disappear from the homepage.",
            "Remove review",
            function () {
              save(KEYS.reviews, getReviews().filter(function (r) { return r.id !== review.id; }));
              if (state.editingReview === review.id) resetReviewForm();
              log("Review removed", review.name || "Traveller");
              toast("Review removed.");
              renderReviews();
              renderStats();
            }
          );
        });
        actions.appendChild(edit);
        actions.appendChild(del);
        item.appendChild(actions);
        host.appendChild(item);
      });
      if (!reviews.length) {
        host.appendChild(el("p", "admin-empty-line", "No reviews yet. Add one on the left, or restore the sample notes."));
      }
    }
    var count = $("[data-review-count]");
    if (count) count.textContent = reviews.length;
    var nav = $("[data-nav-reviews]");
    if (nav) nav.textContent = reviews.length;
  }

  function resetReviewForm() {
    state.editingReview = null;
    var form = $("[data-review-form]");
    if (form) form.reset();
    var error = $("[data-review-error]");
    if (error) error.textContent = "";
    var kicker = $("[data-review-form-kicker]");
    if (kicker) kicker.textContent = "New note";
    var title = $("[data-review-form-title]");
    if (title) title.textContent = "Add a review.";
    var submit = $("[data-review-submit]");
    if (submit) submit.textContent = "Add review";
    var cancel = $("[data-review-cancel]");
    if (cancel) cancel.hidden = true;
  }

  function editReview(review) {
    var form = $("[data-review-form]");
    if (!form) return;
    state.editingReview = review.id;
    form.elements.name.value = review.name || "";
    form.elements.city.value = review.city || "";
    form.elements.rating.value = String(review.rating || 5);
    form.elements.quote.value = review.quote || "";
    var kicker = $("[data-review-form-kicker]");
    if (kicker) kicker.textContent = "Editing note";
    var title = $("[data-review-form-title]");
    if (title) title.textContent = "Edit the review.";
    var submit = $("[data-review-submit]");
    if (submit) submit.textContent = "Save changes";
    var cancel = $("[data-review-cancel]");
    if (cancel) cancel.hidden = false;
    var error = $("[data-review-error]");
    if (error) error.textContent = "";
    form.scrollIntoView({ behavior: "smooth", block: "center" });
    form.elements.name.focus({ preventScroll: true });
  }

  function initReviews() {
    var form = $("[data-review-form]");
    if (form) {
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        var name = form.elements.name.value.trim();
        var city = form.elements.city.value.trim();
        var quote = form.elements.quote.value.trim();
        var error = $("[data-review-error]");
        if (!name || !city || !quote) {
          if (error) error.textContent = "Name, city and quote are all needed.";
          return;
        }
        var reviews = getReviews();
        if (state.editingReview) {
          reviews = reviews.map(function (review) {
            if (review.id !== state.editingReview) return review;
            return {
              id: review.id,
              name: name,
              city: city,
              rating: parseInt(form.elements.rating.value, 10) || 5,
              quote: quote
            };
          });
          log("Review edited", name);
          toast("Review saved.");
        } else {
          reviews.unshift({
            id: "review-" + Date.now().toString(36),
            name: name,
            city: city,
            rating: parseInt(form.elements.rating.value, 10) || 5,
            quote: quote
          });
          log("Review added", name);
          toast("Review added to the homepage.");
        }
        save(KEYS.reviews, reviews);
        resetReviewForm();
        renderReviews();
        renderStats();
      });
    }
    var cancel = $("[data-review-cancel]");
    if (cancel) cancel.addEventListener("click", resetReviewForm);
    var reset = $("[data-reviews-reset]");
    if (reset) {
      reset.addEventListener("click", function () {
        askConfirm(
          "Restore the sample reviews?",
          "This removes your edits from this browser and brings back the four original demo notes.",
          "Restore samples",
          function () {
            remove(KEYS.reviews);
            resetReviewForm();
            log("Reviews restored", "four sample notes");
            toast("Sample reviews restored.");
            renderReviews();
            renderStats();
          }
        );
      });
    }
  }

  /* Newsletter ------------------------------------------------------------ */
  function renderNewsletter() {
    var subs = getSubs();
    var host = $("[data-newsletter-list]");
    if (host) {
      host.textContent = "";
      if (!subs.length) {
        host.appendChild(el("p", "admin-empty-line", "No local sign-ups yet. Add one from the footer of any site page."));
      } else {
        subs.forEach(function (email, index) {
          var row = el("div", "admin-subscriber");
          row.appendChild(el("span", null, String(index + 1).padStart(2, "0")));
          row.appendChild(el("span", null, email));
          row.appendChild(el("span", null, "local"));
          host.appendChild(row);
        });
      }
    }
    var count = $("[data-newsletter-count]");
    if (count) count.textContent = subs.length;
    var nav = $("[data-nav-subs]");
    if (nav) nav.textContent = subs.length;
    var last = $("[data-newsletter-last]");
    if (last) last.textContent = subs[subs.length - 1] || "—";
    var stat = $("[data-stat-subs]");
    if (stat) stat.textContent = subs.length;
  }

  function csvDownload() {
    var subs = getSubs();
    if (!subs.length) {
      toast("The list is empty — nothing to export yet.");
      return;
    }
    var csv = "email\n" + subs.map(function (email) { return '"' + email.replace(/"/g, '""') + '"'; }).join("\n");
    download("kuroki-postcards-" + new Date().toISOString().slice(0, 10) + ".csv", csv, "text/csv");
    log("Newsletter exported", subs.length + " addresses");
    toast("CSV downloaded with " + subs.length + " addresses.");
  }

  function initNewsletter() {
    var exportButton = $("[data-newsletter-export]");
    if (exportButton) exportButton.addEventListener("click", csvDownload);
    var clear = $("[data-newsletter-clear]");
    if (clear) {
      clear.addEventListener("click", function () {
        askConfirm(
          "Clear the postcards list?",
          "Every local email address will be removed from this browser. There is no undo.",
          "Clear list",
          function () {
            save(KEYS.newsletter, []);
            log("Newsletter cleared", "all local addresses");
            toast("Postcards list cleared.");
            renderNewsletter();
            renderStats();
          }
        );
      });
    }
  }

  /* Settings -------------------------------------------------------------- */
  function fillSettings() {
    var form = $("[data-settings-form]");
    if (!form) return;
    var settings = getSettings();
    form.elements.announcementOn.checked = settings.announcementOn === true;
    form.elements.announcement.value = settings.announcement || "";
    form.elements.hideReviews.checked = settings.hideReviews === true;
    form.elements.maintenance.checked = settings.maintenance === true;
    form.elements.maintenanceText.value = settings.maintenanceText || "";
    renderSettingsState();
  }

  function renderSettingsState() {
    var settings = getSettings();
    var announcement = $("[data-state-announcement]");
    if (announcement) announcement.textContent = settings.announcementOn === true ? "Live" : "Off";
    var reviews = $("[data-state-reviews]");
    if (reviews) reviews.textContent = settings.hideReviews === true ? "Hidden" : "Visible";
    var maintenance = $("[data-state-maintenance]");
    if (maintenance) maintenance.textContent = settings.maintenance === true ? "Paused" : "Live";
  }

  function initSettings() {
    var form = $("[data-settings-form]");
    if (form) {
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        var text = form.elements.announcement.value.trim();
        if (form.elements.announcementOn.checked && !text) {
          toast("Write the announcement first, or switch it off.");
          form.elements.announcement.focus();
          return;
        }
        var settings = {
          announcementOn: form.elements.announcementOn.checked,
          announcement: text,
          hideReviews: form.elements.hideReviews.checked,
          maintenance: form.elements.maintenance.checked,
          maintenanceText: form.elements.maintenanceText.value.trim()
        };
        save(KEYS.settings, settings);
        renderSettingsState();
        log("Site settings saved", settings.maintenance ? "preview paused" : "public preview live");
        toast("Settings saved for this browser.");
      });
    }
    var note = $("[data-settings-reset-note]");
    if (note) {
      note.addEventListener("click", function () {
        remove(KEYS.notice);
        toast("The next announcement will show again, even if it was dismissed.");
        log("Announcement dismissal cleared", "");
      });
    }
  }

  /* Data ------------------------------------------------------------------ */
  function allKurokiKeys() {
    try {
      return Object.keys(window.localStorage)
        .filter(function (key) { return key.indexOf("kuroki.") === 0; })
        .sort();
    } catch (error) {
      return [];
    }
  }

  function snapshot() {
    var data = {};
    allKurokiKeys().forEach(function (key) {
      data[key] = read(key, window.localStorage.getItem(key));
    });
    return {
      app: "Kuroki Tours admin demo",
      version: 1,
      exported: new Date().toISOString(),
      data: data
    };
  }

  function download(filename, text, type) {
    try {
      var blob = new Blob([text], { type: type || "application/json;charset=utf-8" });
      var url = URL.createObjectURL(blob);
      var link = document.createElement("a");
      link.href = url;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.setTimeout(function () { URL.revokeObjectURL(url); }, 1200);
    } catch (error) {
      toast("The browser blocked the download.");
    }
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / (1024 * 1024)).toFixed(2) + " MB";
  }

  function storageBytes() {
    var total = 0;
    allKurokiKeys().forEach(function (key) {
      total += key.length + (window.localStorage.getItem(key) || "").length;
    });
    return total * 2;
  }

  function renderData() {
    var keys = allKurokiKeys();
    var bytes = storageBytes();
    var bar = $("[data-storage-bar]");
    if (bar) bar.style.width = Math.min(100, (bytes / (5 * 1024 * 1024)) * 100).toFixed(2) + "%";
    var label = $("[data-storage-label]");
    if (label) label.textContent = formatBytes(bytes) + " used · " + keys.length + " keys";
    var host = $("[data-keylist]");
    if (host) {
      host.textContent = "";
      if (!keys.length) {
        host.appendChild(el("div", null, "No Kuroki keys in this browser yet."));
      } else {
        keys.forEach(function (key) {
          var row = el("div");
          row.appendChild(el("span", null, key));
          row.appendChild(el("strong", null, formatBytes((window.localStorage.getItem(key) || "").length * 2)));
          host.appendChild(row);
        });
      }
    }
  }

  function syncFromStore() {
    syncSeasonState();
    fillSettings();
    renderSeasonForm();
    renderStats();
    renderPageGroups();
    renderPages();
    renderReviews();
    renderNewsletter();
    renderData();
    renderActivity();
  }

  function initData() {
    var exportButton = $("[data-export]");
    if (exportButton) {
      exportButton.addEventListener("click", function () {
        download(
          "kuroki-admin-export-" + new Date().toISOString().slice(0, 10) + ".json",
          JSON.stringify(snapshot(), null, 2)
        );
        log("Demo state exported", allKurokiKeys().length + " keys");
        toast("Snapshot downloaded. Import it in another browser to carry the demo across.");
      });
    }
    var importInput = $("[data-import]");
    if (importInput) {
      importInput.addEventListener("change", function () {
        var file = importInput.files && importInput.files[0];
        var error = $("[data-import-error]");
        if (!file) return;
        var reader = new FileReader();
        reader.onload = function () {
          try {
            var parsed = JSON.parse(String(reader.result));
            var data = parsed && parsed.data && typeof parsed.data === "object" ? parsed.data : parsed;
            if (!data || typeof data !== "object") throw new Error("Not an object");
            var count = 0;
            Object.keys(data).forEach(function (key) {
              if (key.indexOf("kuroki.") !== 0) return;
              window.localStorage.setItem(key, JSON.stringify(data[key]));
              count += 1;
            });
            if (!count) throw new Error("No Kuroki keys");
            if (error) error.textContent = "";
            syncFromStore();
            log("Demo state imported", count + " keys");
            toast("Imported " + count + " Kuroki keys.");
          } catch (parseError) {
            if (error) error.textContent = "That file is not a Kuroki snapshot. Export one first, then try again.";
            toast("Import failed. Use a JSON file from this admin panel.");
          }
          importInput.value = "";
        };
        reader.readAsText(file);
      });
    }
    var reset = $("[data-reset]");
    if (reset) {
      reset.addEventListener("click", function () {
        askConfirm(
          "Reset the whole demo?",
          "Every Kuroki key in this browser will be removed: season, year, hidden pages, custom pages, reviews, subscribers and settings. The static site files are untouched.",
          "Reset everything",
          function () {
            allKurokiKeys().forEach(function (key) { remove(key); });
            syncFromStore();
            log("Demo state reset", "all Kuroki keys cleared");
            toast("Demo reset. The site is back to its original sample state.");
          }
        );
      });
    }
  }

  /* Overview and activity ------------------------------------------------ */
  function renderStats() {
    var hidden = getHidden().length;
    var custom = getCustom().length;
    var pages = (REGISTRY.pages || []).length + custom;
    var reviews = getReviews().length;
    var subs = getSubs().length;
    var map = {
      "[data-stat-pages]": pages,
      "[data-stat-hidden]": hidden,
      "[data-stat-custom]": custom,
      "[data-stat-subs]": subs,
      "[data-stat-reviews]": reviews,
      "[data-status-pages]": pages,
      "[data-nav-pages]": pages,
      "[data-nav-reviews]": reviews,
      "[data-nav-subs]": subs
    };
    Object.keys(map).forEach(function (selector) {
      $$(selector).forEach(function (node) { node.textContent = map[selector]; });
    });
    renderSeasonLabels();
  }

  function activityTime(value) {
    var when = new Date(value);
    if (isNaN(when.getTime())) return "";
    var diff = Date.now() - when.getTime();
    if (diff < 60000) return "Just now";
    if (diff < 3600000) return Math.floor(diff / 60000) + "m ago";
    if (diff < 86400000) return Math.floor(diff / 3600000) + "h ago";
    return when.toLocaleDateString("en-GB", { day: "2-digit", month: "short" });
  }

  function renderActivity() {
    var host = $("[data-activity-list]");
    if (!host) return;
    var activity = getActivity();
    host.textContent = "";
    if (!activity.length) {
      host.appendChild(el("li", "admin-empty-line", "No edits yet. Anything you save in this demo will appear here."));
      return;
    }
    activity.slice(0, 6).forEach(function (entry) {
      var item = el("li");
      item.appendChild(el("span", "activity-time", activityTime(entry.at)));
      var copy = el("span");
      copy.appendChild(el("strong", null, entry.action));
      if (entry.detail) copy.appendChild(document.createTextNode(" — " + entry.detail));
      item.appendChild(copy);
      host.appendChild(item);
    });
  }

  function initOverview() {
    var clear = $("[data-clear-activity]");
    if (clear) {
      clear.addEventListener("click", function () {
        remove(KEYS.activity);
        renderActivity();
        toast("Activity cleared.");
      });
    }
  }

  /* Confirmation ---------------------------------------------------------- */
  var confirmCallback = null;
  var confirmDialog = null;

  function askConfirm(title, copy, label, callback) {
    if (!confirmDialog) return;
    var titleNode = $("[data-confirm-title]");
    var copyNode = $("[data-confirm-copy]");
    var action = $("[data-confirm-action]");
    if (titleNode) titleNode.textContent = title;
    if (copyNode) copyNode.textContent = copy;
    if (action) action.textContent = label;
    confirmCallback = callback;
    openDialog(confirmDialog);
    if (action) action.focus();
  }

  function initConfirm() {
    confirmDialog = $("[data-confirm-dialog]");
    $$("[data-confirm-cancel]").forEach(function (button) {
      button.addEventListener("click", function () {
        confirmCallback = null;
        closeDialog(confirmDialog);
      });
    });
    var action = $("[data-confirm-action]");
    if (action) {
      action.addEventListener("click", function () {
        var callback = confirmCallback;
        confirmCallback = null;
        closeDialog(confirmDialog);
        if (typeof callback === "function") callback();
      });
    }
  }

  /* Dialog helpers -------------------------------------------------------- */
  function openDialog(dialog) {
    if (!dialog) return;
    if (typeof dialog.showModal === "function") dialog.showModal();
    else dialog.setAttribute("open", "");
  }

  function closeDialog(dialog) {
    if (!dialog) return;
    if (typeof dialog.close === "function") dialog.close();
    else dialog.removeAttribute("open");
  }

  function initDialogs() {
    $$("dialog").forEach(function (dialog) {
      dialog.addEventListener("click", function (event) {
        if (event.target === dialog) {
          if (dialog === pageDialog) closePageForm();
          else closeDialog(dialog);
        }
      });
    });
  }

  /* Boot ------------------------------------------------------------------ */
  function init() {
    initLogin();
    initNav();
    initSeason();
    initPages();
    initReviews();
    initNewsletter();
    initSettings();
    initData();
    initOverview();
    initConfirm();
    initDialogs();

    window.addEventListener("storage", function (event) {
      if (!event.key || event.key.indexOf("kuroki.") !== 0) return;
      syncFromStore();
      toast("Admin state changed in another tab. View refreshed.");
    });
  }

  init();
})();
