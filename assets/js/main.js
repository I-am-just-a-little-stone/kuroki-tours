/* ==========================================================================
   Kuroki Tours — main behaviour
   Mobile menu · header state · smooth scroll · reveals · contact form
   ========================================================================== */
(function () {
  "use strict"; 

  var docEl = document.documentElement;
  var body = document.body;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasGSAP = typeof window.gsap !== "undefined";
  var hasScrollTrigger = hasGSAP && typeof window.ScrollTrigger !== "undefined";
  var header = document.querySelector("[data-header]");
  var menu = document.querySelector("[data-menu]");
  var menuToggle = document.querySelector("[data-menu-toggle]");
  var lenis = null;
  var menuOpen = false;
  var lastFocused = null;

  /* Header state --------------------------------------------------------- */
  function updateHeader() {
    if (!header) return;
    var y = window.scrollY || window.pageYOffset || 0;
    if (y > 24 || menuOpen) {
      header.classList.add("is-stuck");
    } else {
      header.classList.remove("is-stuck");
    }
  }

  var headerTick = false;
  window.addEventListener(
    "scroll",
    function () {
      if (headerTick) return;
      headerTick = true;
      window.requestAnimationFrame(function () {
        updateHeader();
        headerTick = false;
      });
    },
    { passive: true }
  );
  updateHeader();

  /* Mobile menu ---------------------------------------------------------- */
  function focusableInMenu() {
    if (!menu) return [];
    return Array.prototype.filter.call(
      menu.querySelectorAll("a[href], button:not([disabled])"),
      function (el) {
        return el.offsetParent !== null;
      }
    );
  }

  function openMenu() {
    if (!menu || !menuToggle) return;
    lastFocused = document.activeElement;
    menuOpen = true;
    menu.classList.add("is-open");
    menu.removeAttribute("aria-hidden");
    menu.inert = false;
    menuToggle.setAttribute("aria-expanded", "true");
    menuToggle.setAttribute("aria-label", "Close menu");
    header.classList.add("is-open");
    body.classList.add("is-locked");
    if (lenis) lenis.stop();
    updateHeader();
    var items = focusableInMenu();
    if (items.length) items[0].focus();
  }

  function closeMenu(restoreFocus) {
    if (!menu || !menuToggle) return;
    menuOpen = false;
    menu.classList.remove("is-open");
    menu.setAttribute("aria-hidden", "true");
    menu.inert = true;
    menuToggle.setAttribute("aria-expanded", "false");
    menuToggle.setAttribute("aria-label", "Open menu");
    header.classList.remove("is-open");
    body.classList.remove("is-locked");
    if (lenis) lenis.start();
    updateHeader();
    if (restoreFocus !== false && lastFocused) lastFocused.focus();
  }

  if (menu && menuToggle) {
    menu.setAttribute("aria-hidden", "true");
    menu.inert = true;
    menuToggle.addEventListener("click", function () {
      if (menuOpen) closeMenu();
      else openMenu();
    });
    menu.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu(false);
    });
  }

  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      if (menuOpen) closeMenu();
      var dialog = document.querySelector("dialog[open]");
      if (dialog && typeof dialog.close === "function") dialog.close();
      return;
    }
    if (!menuOpen || event.key !== "Tab") return;
    var items = focusableInMenu();
    if (menuToggle) items.push(menuToggle);
    if (!items.length) return;
    var first = items[0];
    var last = items[items.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  });

  window.addEventListener("resize", function () {
    if (menuOpen && window.innerWidth > 980) closeMenu(false);
  });

  /* Lenis ---------------------------------------------------------------- */
  function initLenis() {
    if (reduceMotion || typeof window.Lenis === "undefined") return;
    lenis = new window.Lenis({
      duration: 1.05,
      easing: function (t) {
        return Math.min(1, 1.001 - Math.pow(2, -10 * t));
      },
      smoothWheel: true,
      wheelMultiplier: 0.92,
      touchMultiplier: 1.6
    });
    if (hasGSAP) {
      if (hasScrollTrigger) {
        lenis.on("scroll", window.ScrollTrigger.update);
      }
      window.gsap.ticker.add(function (time) {
        lenis.raf(time * 1000);
      });
      window.gsap.ticker.lagSmoothing(0);
    } else {
      var raf = function (time) {
        lenis.raf(time);
        window.requestAnimationFrame(raf);
      };
      window.requestAnimationFrame(raf);
    }
    lenis.on("scroll", updateHeader);
    window.__kurokiLenis = lenis;
  }

  /* Anchor scrolling ----------------------------------------------------- */
  function scrollToElement(el) {
    if (!el) return;
    var headerOffset = header ? header.offsetHeight + 8 : 0;
    if (lenis) {
      lenis.scrollTo(el, { offset: -headerOffset, duration: 1.2 });
    } else {
      var top = el.getBoundingClientRect().top + window.scrollY - headerOffset;
      window.scrollTo({ top: top, behavior: reduceMotion ? "auto" : "smooth" });
    }
  }

  document.addEventListener("click", function (event) {
    var link = event.target.closest('a[href^="#"]');
    if (!link) return;
    var hash = link.getAttribute("href");
    if (!hash || hash === "#") return;
    var target = document.querySelector(hash);
    if (!target) return;
    event.preventDefault();
    if (menuOpen) closeMenu(false);
    scrollToElement(target);
    if (history.replaceState) history.replaceState(null, "", hash);
  });

  /* Reveals & hero ------------------------------------------------------- */
  function initReveals() {
    if (!hasGSAP || !hasScrollTrigger || reduceMotion) return;
    docEl.classList.add("motion-ready");
    window.gsap.registerPlugin(window.ScrollTrigger);

    var revealed = new WeakSet();

    window.ScrollTrigger.batch("[data-reveal]", {
      start: "top 90%",
      once: true,
      onEnter: function (batch) {
        var fresh = batch.filter(function (el) {
          return !revealed.has(el);
        });
        fresh.forEach(function (el) {
          revealed.add(el);
        });
        if (!fresh.length) return;
        window.gsap.to(fresh, {
          opacity: 1,
          y: 0,
          duration: 0.9,
          ease: "power3.out",
          stagger: 0.08,
          overwrite: true
        });
      }
    });
  }

  function initHero() {
    if (!hasGSAP || reduceMotion) return;
    var hero = document.querySelector(".hero");
    if (!hero) return;
    var lines = hero.querySelectorAll(".hero__title .line > span");
    var kicker = hero.querySelector(".hero__kicker");
    var sub = hero.querySelector(".hero__sub");
    var meta = hero.querySelector(".hero__meta");
    var media = hero.querySelector(".hero__media img");

    if (media) {
      window.gsap.fromTo(
        media,
        { scale: 1.075 },
        { scale: 1, duration: 2, ease: "power2.out" }
      );
    }

    if (!lines.length) return;
    window.gsap.set(lines, { yPercent: 115 });
    if (kicker) window.gsap.set(kicker, { opacity: 0, y: 12 });
    if (sub) window.gsap.set(sub, { opacity: 0, y: 18 });
    if (meta) window.gsap.set(meta, { opacity: 0 });

    var tl = window.gsap.timeline({ delay: 0.16, defaults: { ease: "power4.out" } });
    if (kicker) tl.to(kicker, { opacity: 1, y: 0, duration: 0.7 }, 0);
    tl.to(
      lines,
      { yPercent: 0, duration: 1.15, stagger: 0.085 },
      0.08
    );
    if (sub) tl.to(sub, { opacity: 1, y: 0, duration: 0.85 }, 0.62);
    if (meta) tl.to(meta, { opacity: 1, duration: 0.7 }, 0.78);
  }

  /* Native dialog helpers ------------------------------------------------ */
  function closeDialog(dialog) {
    if (!dialog) return;
    if (typeof dialog.close === "function") dialog.close();
    else dialog.removeAttribute("open");
  }

  document.addEventListener("click", function (event) {
    var closer = event.target.closest("[data-modal-close]");
    if (closer) {
      closeDialog(closer.closest("dialog"));
      return;
    }
    var dialog = event.target.closest("dialog");
    if (!dialog) return;
    var rect = dialog.getBoundingClientRect();
    var inDialog =
      event.clientX >= rect.left &&
      event.clientX <= rect.right &&
      event.clientY >= rect.top &&
      event.clientY <= rect.bottom;
    if (!inDialog) closeDialog(dialog);
  });

  /* Contact form --------------------------------------------------------- */
  function setStatus(el, message, state) {
    if (!el) return;
    el.textContent = message;
    el.classList.remove("is-error", "is-success");
    if (state) el.classList.add("is-" + state);
  }

  function initContactForm() {
    var form = document.querySelector("[data-contact-form]");
    if (!form) return;
    var status = form.querySelector("[data-form-status]");
    var routeSelect = form.querySelector("#route");
    var message = form.querySelector("#message");
    var params = new URLSearchParams(window.location.search);
    var routeParam = params.get("route");
    var routeMap = {
      essencial: "Essential",
      essential: "Essential",
      explorador: "Explorer",
      explorer: "Explorer",
      imersao: "Immersion",
      "imersão": "Immersion",
      immersion: "Immersion"
    };
    if (routeParam && routeSelect) {
      var label = routeMap[routeParam.toLowerCase()];
      if (label) {
        routeSelect.value = label;
        if (message && !message.value) {
          message.value =
            "I’d like to know more about the " + label + " route, please.";
        }
        window.setTimeout(function () {
          var target = document.getElementById("enquiry");
          if (target) scrollToElement(target);
        }, 320);
      }
    }

    function invalid(field, on) {
      if (!field) return;
      if (on) field.setAttribute("aria-invalid", "true");
      else field.removeAttribute("aria-invalid");
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var name = form.querySelector("#name");
      var email = form.querySelector("#email");
      var consent = form.querySelector("#consent");
      var errors = [];

      [name, email, message, consent].forEach(function (field) {
        invalid(field, false);
      });

      if (!name.value.trim()) {
        errors.push(name);
        invalid(name, true);
      }
      if (!email.value.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email.value)) {
        errors.push(email);
        invalid(email, true);
      }
      if (!message.value.trim() || message.value.trim().length < 10) {
        errors.push(message);
        invalid(message, true);
      }
      if (!consent.checked) {
        errors.push(consent);
        invalid(consent, true);
      }

      if (errors.length) {
        setStatus(
          status,
          "A couple of details need attention — please check the highlighted fields.",
          "error"
        );
        errors[0].focus();
        return;
      }

      var subject =
        "Kuroki enquiry — " + (routeSelect.value || "General question");
      var bodyLines = [
        "Name: " + name.value.trim(),
        "Email: " + email.value.trim(),
        "Route: " + (routeSelect.value || "Not sure yet"),
        "Travel window: " + (form.querySelector("#dates").value.trim() || "Not set"),
        "",
        message.value.trim(),
        "",
        "Sent from the Kuroki Tours concept site."
      ];
      var href =
        "mailto:hello@kurokitours.com?subject=" +
        encodeURIComponent(subject) +
        "&body=" +
        encodeURIComponent(bodyLines.join("\n"));
      setStatus(
        status,
        "Your email app is opening with the enquiry ready to send. If nothing happens, email hello@kurokitours.com directly.",
        "success"
      );
      window.location.href = href;
    });
  }

  /* Current year --------------------------------------------------------- */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });

  /* Header on load + resize --------------------------------------------- */
  window.addEventListener("resize", updateHeader, { passive: true });

  /* Initialise ----------------------------------------------------------- */
  initLenis();
  initHero();
  initReveals();
  initContactForm();

  if (hasScrollTrigger) {
    window.addEventListener("load", function () {
      window.ScrollTrigger.refresh();
    });
  }
})();
