/* ==========================================================================
   Kuroki Tours — map behaviour
   Leaflet · 209 destinations · clustering · filters · deep links · hand-off
   ========================================================================== */
(function () {
  "use strict"; 

  /* Lenis's classic bundle historically declared a global L, so prefer the
     explicit Leaflet alias when it exists. */
  var L = window.leaflet || window.L;
  var DATA = window.KUROKI_DATA;
  if (!L || !DATA) return;

  var DESTINATIONS = DATA.destinations || [];
  var REGIONS = DATA.regions || [];
  var BY_SLUG = {};
  DESTINATIONS.forEach(function (d) {
    BY_SLUG[d.slug] = d;
  });

  var TILE_URL = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";
  var ATTRIBUTION = '&copy; <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a> contributors';
  var JAPAN_BOUNDS = L.latLngBounds([30.2, 128.6], [45.9, 146.3]);

  function baseMap(element, options) {
    var map = L.map(element, Object.assign({
      zoomControl: false,
      scrollWheelZoom: false,
      attributionControl: true,
      minZoom: 4,
      maxZoom: 17
    }, options || {}));
    L.tileLayer(TILE_URL, {
      attribution: ATTRIBUTION,
      maxZoom: 19
    }).addTo(map);
    L.control.zoom({ position: "bottomright" }).addTo(map);
    map.on("click", function () {
      map.scrollWheelZoom.enable();
    });
    map.on("mouseout", function () {
      map.scrollWheelZoom.disable();
    });
    return map;
  }

  function markerIcon(cat) {
    return L.divIcon({
      className: "map-pin map-pin--" + (cat || "culture"),
      html: "",
      iconSize: [13, 13],
      iconAnchor: [6.5, 6.5],
      popupAnchor: [0, -8]
    });
  }

  function clusterGroup() {
    return L.markerClusterGroup({
      showCoverageOnHover: false,
      maxClusterRadius: 46,
      spiderfyOnMaxZoom: true,
      disableClusteringAtZoom: 11,
      iconCreateFunction: function (cluster) {
        var count = cluster.getChildCount();
        return L.divIcon({
          className: "marker-cluster" + (count > 20 ? " marker-cluster--large" : ""),
          html: "<div>" + count + "</div>",
          iconSize: [40, 40]
        });
      }
    });
  }

  function popupElement(d) {
    var wrap = document.createElement("div");
    wrap.className = "kuroki-popup";
    var region = document.createElement("span");
    region.className = "kuroki-popup__region";
    region.textContent = d.regionName + " · " + (d.cat || "place");
    var title = document.createElement("strong");
    title.textContent = d.name;
    var copy = document.createElement("p");
    var text = d.blurb || "";
    copy.textContent = text.length > 150 ? text.slice(0, 147) + "…" : text;
    wrap.appendChild(region);
    wrap.appendChild(title);
    wrap.appendChild(copy);

    var actions = document.createElement("div");
    actions.style.display = "flex";
    actions.style.flexWrap = "wrap";
    actions.style.gap = "10px";
    actions.style.marginTop = "9px";

    var guide = document.createElement("a");
    guide.className = "kuroki-popup__link";
    if (d.page) {
      guide.href = d.page;
      guide.textContent = "Field guide →";
    } else {
      guide.href = "destinations.html?q=" + encodeURIComponent(d.name);
      guide.textContent = "Find in atlas →";
    }
    actions.appendChild(guide);

    var dialog = document.querySelector("[data-transport-dialog]");
    var lat = Number(d.lat).toFixed(5);
    var lng = Number(d.lng).toFixed(5);
    var maps = "https://www.google.com/maps/dir/?api=1&destination=" + lat + "," + lng + "&travelmode=transit";
    if (dialog) {
      var button = document.createElement("button");
      button.type = "button";
      button.className = "kuroki-popup__link";
      button.textContent = "Transport →";
      button.setAttribute("data-transport", d.slug);
      actions.appendChild(button);
    } else {
      var link = document.createElement("a");
      link.className = "kuroki-popup__link";
      link.href = maps;
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = "Transport →";
      actions.appendChild(link);
    }
    wrap.appendChild(actions);
    return wrap;
  }

  function addDot(map, d, withCluster) {
    var marker = L.marker([d.lat, d.lng], {
      icon: withCluster ? markerIcon(d.cat) : L.divIcon({
        className: "map-single-pin",
        html: "",
        iconSize: [18, 18],
        iconAnchor: [9, 9]
      }),
      title: d.name,
      alt: d.name
    });
    marker.bindPopup(popupElement(d), { maxWidth: 290, minWidth: 230 });
    marker.destination = d;
    return marker;
  }

  /* --------------------------------------------------------------------
     Full atlas page
     -------------------------------------------------------------------- */
  function initAtlasMap() {
    var element = document.getElementById("atlas-map");
    if (!element) return;
    var panel = document.querySelector(".map-panel");
    var search = document.querySelector("[data-map-search]");
    var regionSelect = document.querySelector("[data-map-region]");
    var chips = Array.prototype.slice.call(document.querySelectorAll("[data-map-cat]"));
    var count = document.querySelector("[data-map-count]");
    var list = document.querySelector("[data-map-list]");
    var map = baseMap(element, { scrollWheelZoom: false });
    var cluster = clusterGroup();
    map.addLayer(cluster);
    var markers = DESTINATIONS.map(function (d) {
      return addDot(map, d, true);
    });
    var markerBySlug = {};
    markers.forEach(function (marker) {
      markerBySlug[marker.destination.slug] = marker;
    });

    var state = { q: "", region: "all", cat: "all" };
    var params = new URLSearchParams(window.location.search);
    if (params.get("region")) state.region = params.get("region");
    if (params.get("cat")) state.cat = params.get("cat");
    if (params.get("q")) state.q = params.get("q");
    if (search) search.value = state.q;
    if (regionSelect) regionSelect.value = state.region;

    function matches(d) {
      if (state.region !== "all" && d.region !== state.region) return false;
      if (state.cat !== "all" && d.cat !== state.cat) return false;
      if (!state.q) return true;
      var haystack = [d.name, d.regionName, d.label || "", (d.tags || []).join(" ")].join(" ").toLowerCase();
      return haystack.indexOf(state.q) !== -1;
    }

    function renderList(visible) {
      if (!list) return;
      list.innerHTML = "";
      visible.forEach(function (d, i) {
        var row = document.createElement("button");
        row.type = "button";
        row.className = "map-row";
        row.setAttribute("data-slug", d.slug);
        var idx = document.createElement("span");
        idx.className = "map-row__idx";
        idx.textContent = String(i + 1).padStart(3, "0");
        var name = document.createElement("span");
        name.className = "map-row__name";
        name.textContent = d.name;
        var meta = document.createElement("small");
        meta.textContent = d.regionName + " · " + (d.tags || []).slice(0, 2).join(" · ");
        name.appendChild(meta);
        var type = document.createElement("span");
        type.className = "map-row__type";
        type.textContent = d.page ? "Guide" : "Atlas";
        row.appendChild(idx);
        row.appendChild(name);
        row.appendChild(type);
        row.addEventListener("click", function () {
          var marker = markerBySlug[d.slug];
          if (!marker) return;
          map.setView(marker.getLatLng(), Math.max(map.getZoom(), 11), { animate: true });
          /* Wait for the cluster to dissolve at zoom 11 before opening the
             popup; opening while the marker is still clustered is a no-op. */
          window.setTimeout(function () {
            marker.openPopup();
          }, 360);
          if (window.innerWidth < 900) {
            element.scrollIntoView({ behavior: "smooth", block: "center" });
          }
        });
        list.appendChild(row);
      });
      if (!visible.length) {
        var empty = document.createElement("p");
        empty.className = "map-row-empty";
        empty.textContent = "No places match that search. Try a broader term.";
        list.appendChild(empty);
      }
    }

    function visibleList() {
      return DESTINATIONS.filter(matches);
    }

    function apply(fit) {
      var visible = visibleList();
      cluster.clearLayers();
      visible.forEach(function (d) {
        var marker = markerBySlug[d.slug];
        if (marker) cluster.addLayer(marker);
      });
      if (count) {
        count.textContent = visible.length + (visible.length === 1 ? " place" : " places") +
          (visible.length === DESTINATIONS.length ? "" : " of " + DESTINATIONS.length);
      }
      renderList(visible);
      if (fit && visible.length) {
        var group = L.featureGroup(visible.map(function (d) { return markerBySlug[d.slug]; }).filter(Boolean));
        if (group.getLayers().length) {
          map.fitBounds(group.getBounds().pad(0.18), { maxZoom: 10 });
        }
      }
    }

    if (search) {
      search.addEventListener("input", function () {
        state.q = search.value.trim().toLowerCase();
        apply(false);
      });
    }
    if (regionSelect) {
      regionSelect.addEventListener("change", function () {
        state.region = regionSelect.value;
        state.cat = "all";
        chips.forEach(function (chip) {
          var on = chip.getAttribute("data-map-cat") === "all";
          chip.classList.toggle("is-active", on);
          chip.setAttribute("aria-pressed", on ? "true" : "false");
        });
        state.cat = "all";
        apply(true);
      });
    }
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        state.cat = chip.getAttribute("data-map-cat");
        chips.forEach(function (c) {
          var on = c === chip;
          c.classList.toggle("is-active", on);
          c.setAttribute("aria-pressed", on ? "true" : "false");
        });
        apply(true);
      });
    });

    var initialCat = state.cat;
    chips.forEach(function (chip) {
      var on = chip.getAttribute("data-map-cat") === initialCat;
      chip.classList.toggle("is-active", on);
      chip.setAttribute("aria-pressed", on ? "true" : "false");
    });
    apply(state.region !== "all" || state.cat !== "all");

    if (state.region === "all" && state.cat === "all" && !state.q) {
      map.fitBounds(JAPAN_BOUNDS, { padding: [18, 18] });
    }

    var spot = params.get("spot");
    if (spot && markerBySlug[spot]) {
      var marker = markerBySlug[spot];
      map.setView(marker.getLatLng(), 11, { animate: false });
      marker.openPopup();
    }

    /* The atlas panel is sized by CSS after scripts run. Re-fit once the
       container has its final height so the first frame is centred on Japan. */
    window.setTimeout(function () {
      map.invalidateSize();
      if (spot && markerBySlug[spot]) {
        map.setView(markerBySlug[spot].getLatLng(), 11, { animate: false });
        markerBySlug[spot].openPopup();
      } else if (state.region !== "all" || state.cat !== "all" || state.q) {
        var visible = visibleList();
        if (visible.length) {
          var group = L.featureGroup(visible.map(function (d) { return markerBySlug[d.slug]; }).filter(Boolean));
          if (group.getLayers().length) {
            map.fitBounds(group.getBounds().pad(0.18), { maxZoom: 10 });
          }
        }
      } else {
        map.fitBounds(JAPAN_BOUNDS, { padding: [18, 18] });
      }
    }, 260);
  }

  /* --------------------------------------------------------------------
     Region band, home teaser and single destination maps
     -------------------------------------------------------------------- */
  function initRegionMap() {
    document.querySelectorAll('[data-map="region"]').forEach(function (element) {
      var regionId = element.getAttribute("data-region");
      var region = REGIONS.find(function (r) { return r.id === regionId; });
      var places = DESTINATIONS.filter(function (d) { return d.region === regionId; });
      if (!places.length) return;
      var map = baseMap(element, { scrollWheelZoom: false });
      var cluster = clusterGroup();
      map.addLayer(cluster);
      places.forEach(function (d) {
        cluster.addLayer(addDot(map, d, true));
      });
      map.fitBounds(L.latLngBounds(places.map(function (d) { return [d.lat, d.lng]; })).pad(0.18), { maxZoom: 9 });
      window.setTimeout(function () { map.invalidateSize(); }, 200);
    });
  }

  function initHomeMap() {
    document.querySelectorAll('[data-map="home"]').forEach(function (element) {
      var map = baseMap(element, { scrollWheelZoom: false, zoomControl: false });
      var cluster = clusterGroup();
      map.addLayer(cluster);
      DESTINATIONS.forEach(function (d) {
        cluster.addLayer(addDot(map, d, true));
      });
      map.fitBounds(JAPAN_BOUNDS, { padding: [12, 12] });
      window.setTimeout(function () { map.invalidateSize(); }, 240);
    });
  }

  function initSingleMaps() {
    document.querySelectorAll("[data-map-single]").forEach(function (element) {
      var data;
      try {
        data = JSON.parse(element.getAttribute("data-map-single"));
      } catch (error) {
        return;
      }
      if (!data || !data.lat || !data.lng) return;
      var map = baseMap(element, { scrollWheelZoom: false, zoomControl: false });
      var marker = L.marker([data.lat, data.lng], {
        icon: L.divIcon({
          className: "map-single-pin",
          html: "",
          iconSize: [18, 18],
          iconAnchor: [9, 9]
        }),
        title: data.name
      }).addTo(map);
      var wrap = document.createElement("div");
      wrap.className = "kuroki-popup";
      var region = document.createElement("span");
      region.className = "kuroki-popup__region";
      region.textContent = data.region || "Japan";
      var title = document.createElement("strong");
      title.textContent = data.name;
      var link = document.createElement("a");
      link.className = "kuroki-popup__link";
      link.href = "https://www.google.com/maps/dir/?api=1&destination=" + data.lat + "," + data.lng + "&travelmode=transit";
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = "Transport →";
      wrap.appendChild(region);
      wrap.appendChild(title);
      wrap.appendChild(link);
      marker.bindPopup(wrap, { maxWidth: 260 });
      map.setView([data.lat, data.lng], 12, { animate: false });
      window.setTimeout(function () { map.invalidateSize(); }, 220);
    });
  }

  /* --------------------------------------------------------------------
     Transport dialog
     -------------------------------------------------------------------- */
  var dialog = document.querySelector("[data-transport-dialog]");
  if (dialog) {
    document.addEventListener("click", function (event) {
      var trigger = event.target.closest("[data-transport]");
      if (!trigger) return;
      var slug = trigger.getAttribute("data-transport");
      var d = BY_SLUG[slug];
      if (!d) return;
      var lat = Number(d.lat).toFixed(5);
      var lng = Number(d.lng).toFixed(5);
      var title = dialog.querySelector("[data-transport-name]");
      var coords = dialog.querySelector("[data-transport-coords]");
      var transit = dialog.querySelector("[data-transport-transit]");
      var driving = dialog.querySelector("[data-transport-driving]");
      var search = dialog.querySelector("[data-transport-search]");
      if (title) title.textContent = d.name;
      if (coords) coords.textContent = d.regionName + " · " + lat + "°N, " + lng + "°E · approximate pin";
      if (transit) transit.href = "https://www.google.com/maps/dir/?api=1&destination=" + lat + "," + lng + "&travelmode=transit";
      if (driving) driving.href = "https://www.google.com/maps/dir/?api=1&destination=" + lat + "," + lng + "&travelmode=driving";
      if (search) search.href = "https://www.google.com/maps/search/?api=1&query=" + lat + "," + lng;
      if (typeof dialog.showModal === "function") dialog.showModal();
      else dialog.setAttribute("open", "");
    });
  }

  initAtlasMap();
  initRegionMap();
  initHomeMap();
  initSingleMaps();
})();
