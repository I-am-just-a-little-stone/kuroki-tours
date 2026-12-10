# Kuroki Tours — final delivery report

**Project:** Kuroki Tours, a private travel-agency website for Japan  
**Edition:** 2026/27 · prepared December 2026  
**Build:** plain HTML, CSS and JavaScript · no framework, database or build step required to view  
**Status:** delivered for review

---

## 1. Executive summary

Kuroki Tours is delivered as a complete, self-contained website with a working browser-side admin demo, a real 209-place destination atlas, 69 editorial field guides, a four-season visual layer, local photography and fonts, and an editable Figma/vector handoff.

The site is designed as an independent travel studio rather than a booking engine: an ink-and-paper editorial system, a rotating photographic hero, regional chapters, interest collections, planning pages, a journal, seasonal notes, community pages and a full-screen map. The tone is quiet and practical; the interaction is restrained.

**At a glance**

| Item | Delivered |
| --- | ---: |
| HTML pages | **137** |
| Public pages in the admin registry | **133** |
| Mapped destinations | **209** |
| Full destination field guides | **69** |
| Regions | **9** |
| Interest collections | **10** + index |
| Planning pages | **7** + index |
| Journal series | **12** + index |
| News and seasonal hubs | **2** + 5 articles |
| Figma page boards | **6** at 1440 × 1024 |
| Brand SVGs | **9** |
| Design fonts | **6 TTF files** (3 families) |
| Source photographs | **100** (24 Unsplash + 39 regional Wikimedia + 37 guide Wikimedia) |
| Local image renditions | **291** files, ≈128 MB |

Prices are fixed editorial content for this edition: **Essential €39 / $45**, **Explorer €75 / $85**, **Immersion €109 / $125**, one-time with **12 months of access**.

The packages page sets those prices against published Japan costs checked in December 2026 (Tokyo–Kyoto Nozomi, JR Pass, business hotels, city passes, Skytree and the departure tax), with sources and the ECB rate (€1 = ¥173.95 on 4 December 2026) cited on the page. Optional add-ons are also priced: city chapters €15–€19, onsen night €15, rail briefing €12, personal route review €45, complete atlas €49, gift cards €39–€109 and custom routes from €180. These are concept-edition price points, not live inventory.

---

## 2. What to open first

### Review the site

Open **`site/index.html`** directly, or serve the folder:

```powershell
python -m http.server 8000 --directory site
```

Then visit <http://localhost:8000>. The local server is recommended because it gives the map and every relative path the same behaviour they would have on a static host.

### Review the admin

Open **`site/admin.html`**.

- Studio name: `studio`
- Password: `kuroki`

The login is a client-side demo. It is not authentication and must not be used as one.

### Review the design

Open **`figma/README.md`**, install the six TTFs from `figma/fonts/`, then import the six SVGs from `figma/pages/` into Figma. The boards are 1440 × 1024 and contain live text layers.

### Read the built-in report

**`site/report.html`** is the printable, client-facing version of this report. It is linked from the admin and can be printed to PDF from the browser.

---

## 3. Page inventory

The 137 HTML files break down exactly as follows.

| Group | Count | Notes |
| --- | ---: | --- |
| Home | 1 | Rotating hero, seasonal board, atlas preview, journal and community entries. |
| Atlas | 2 | Destinations index and the full 209-place map. |
| Routes and prices | 4 | Packages index, Essential, Explorer, Immersion. |
| Studio and core | 2 | Studio page and contact page. |
| Experiences | 11 | Index plus 10 interests: onsen, food, temples, shrines, castles, gardens, hiking, flowers, anime, shopping. |
| Regional hubs | 9 | Hokkaido, Tohoku, Kanto, Chubu, Kansai, Chugoku, Shikoku, Kyushu, Okinawa. |
| Destination field guides | 69 | 8 per region plus 5 for Okinawa. |
| Plan your trip | 8 | Index plus before-you-go, itineraries, transport, stay, living, tours, learn Japan. |
| Journal | 13 | Index plus 12 series. |
| News and seasons | 7 | Seasonal hub, news hub, 5 articles. |
| Community and studio | 7 | Forum, newsletter, sumo guide, advertise, privacy, careers, credits. |
| System and tools | 4 | `404.html`, `admin.html`, `custom.html`, `report.html`. |
| **Total** | **137** | 133 public pages + 4 system/tool pages. |

The admin registry contains the 133 public pages. It excludes the 404, the admin, the custom-page shell and the report page.

### Destination distribution

| Region | Destinations | Field guides |
| --- | ---: | ---: |
| Hokkaido | 20 | 8 |
| Tohoku | 28 | 8 |
| Kanto | 26 | 8 |
| Chubu | 43 | 8 |
| Kansai | 20 | 8 |
| Chugoku | 20 | 8 |
| Shikoku | 13 | 8 |
| Kyushu | 34 | 8 |
| Okinawa | 5 | 5 |
| **Total** | **209** | **69** |

The remaining 140 destinations appear in their regional hubs, in the atlas and as map pins, with name, region, coordinates, category tags and a short blurb. They do not have a dedicated HTML guide.

---

## 4. Design system

### Palette

| Token | Value | Use |
| --- | --- | --- |
| Ink | `#0B1B2B` | Primary dark surface and text on paper |
| Deep ink | `#071420` | Image overlays |
| Paper | `#F4F0E6` | Main light surface |
| Card | `#FBF8F0` | Cards on paper |
| Cream | `#F5F1E8` | Text and marks on ink |
| Vermilion | `#D6202A` | Primary signal and calls to action |
| Muted dark | `#9FB0BE` | Secondary text on ink |
| Muted light | `#6F6A60` | Secondary text on paper |
| Line light | `#D8D1C2` | Hairlines on paper |

Seasonal accents are tokenised on `<html data-season="…">`: spring rose, summer green, autumn rust and winter blue. The default season is computed from the visitor's month; the admin can override it.

### Typography

- **Fraunces** — display serif, variable, normal and italic.
- **Plus Jakarta Sans** — body and UI, variable.
- **IBM Plex Mono** — labels, metadata, buttons and data.

Site copies are local WOFF2 files; design copies are TTF files in `figma/fonts/`.

### Layout

- 1440 px review width; 64 px outer margin on public pages.
- 92 px public header; 64 px admin top bar; 244 px admin sidebar.
- 10 px card radius; 1 px hairlines; pill buttons use half-height radius.
- Motion: GSAP + ScrollTrigger for reveals and Lenis for smooth scroll, with a reduced-motion path that removes non-essential movement.
- The hero carousel, mega menu, tabs, filters and dialogs are keyboard reachable; focus styles are visible; decorative SVG is hidden from assistive technology.

---

## 5. Seasonal layer

The season is applied client-side by `site.js`:

1. Read `kuroki.season` from `localStorage`.
2. If absent, derive the season from the current month.
3. Set `data-season` on `<html>`.
4. Update every `[data-season-label]` element and the seasonal accent tokens.
5. Format winter as `2026/27`; other seasons use the edition year.

The admin writes the same keys and can switch between automatic and fixed seasons. The seasonal hub, header chip, homepage board, package pages and editorial notes all consume the shared tokens.

To reset: **Admin → Data & export → Reset demo data**, or remove the `kuroki.*` keys from the browser.

---

## 6. Map and destination data

The atlas is a real Leaflet map, not a static image:

- 209 destinations with latitude/longitude, region, category, tags and blurb.
- Marker clustering for legibility at low zoom.
- Region filter, category filter and text search.
- Deep links: `mapa.html?region=kansai`, `mapa.html?spot=kyoto`, and search/category query parameters.
- Popups with a link to the destination guide and a transport hand-off.
- Regional maps embedded in the nine regional hubs, plus a single-place map on each of the 69 guides.
- Leaflet 1.9.4 and Leaflet.markercluster 1.5.3 are stored locally.

Map tiles are the one intentional network dependency. Without a connection the page, filters, list and pins still work; the tile canvas stays blank. Positions are approximate and intended for orientation, not navigation.

The destination dataset is generated from `tools/destinations_data.py` into `site/assets/js/destinations.js`. The same data powers the hubs, atlas, map and page registry.

---

## 7. Admin demo

The admin is a complete front-end interface at `site/admin.html`, with its own CSS and JavaScript. It is reached at `/admin` on the deployed site (or `site/admin.html` locally) and is deliberately honest about being a demo.

### Works

- Sign in with the demo credentials; session is stored in `sessionStorage`.
- Overview with counts, health check, live season preview, activity log and storage usage.
- Change season and edition year; apply across the site.
- Search and filter the 133-page registry.
- Hide or restore pages in navigation and footer.
- Create, edit, publish, unpublish and delete custom pages.
- Add, edit and remove sample reviews on the homepage.
- Show/hide the announcement strip and set its text.
- Show/hide the sample reviews.
- Enable a maintenance/pause screen with a custom message.
- View demo newsletter entries and export them as CSV.
- Export the complete admin state as JSON, import a snapshot, reset everything.

### Deliberately not real

- **No server.** All state is in `localStorage` under `kuroki.*` keys.
- **No real authentication.** Credentials and session are client-side and provide no security.
- **No cross-device state.** Another browser sees the default site.
- **No file operations.** Hiding a generated page removes its navigation links, but the HTML file remains on disk and reachable by direct URL.
- **Custom pages are records.** They render through `custom.html?slug=…`; they are not new HTML files.
- **No email, payments or booking inventory.** Contact and newsletter forms validate and confirm in the browser only.
- **Sample reviews are invented** and labelled as sample editorial content on the homepage.

Admin keys: `kuroki.season`, `kuroki.year`, `kuroki.pages.hidden`, `kuroki.pages.custom`, `kuroki.reviews`, `kuroki.newsletter`, `kuroki.settings`, `kuroki.activity`, `kuroki.noticeDismissed`; session key `kuroki.admin.session`.

If a maintenance screen is left on, the admin remains accessible. Clear `kuroki.settings` or use **Data & export → Reset demo data** to recover the public site.

---

## 8. Figma / vector handoff

`figma/pages/` contains six 1440 × 1024 page compositions:

1. `01-home.svg`
2. `02-destinations.svg`
3. `03-guide-kyoto.svg`
4. `04-map.svg`
5. `05-seasonal.svg`
6. `06-admin.svg`

Each board uses named groups, live `<text>` layers and embedded JPEG photography. The brand marks in `figma/brand/` are original SVGs. `figma/fonts/` contains Fraunces, Plus Jakarta Sans and IBM Plex Mono in TTF form for installation before import.

Figma cannot round-trip a proprietary `.fig` file from this environment. The SVG page set plus brand SVGs and TTFs is the editable handoff. Import instructions, font mapping, layer names, colour tokens and known limitations are in `figma/README.md`.

The map board is a designed plate built from Natural Earth land geometry and the same 209-place dataset; the live interactive map is `site/mapa.html`.

---

## 9. Verification

### Link and document check

```powershell
python tools/check_links.py
```

Result:

- **137** HTML pages scanned.
- **0** missing internal page targets.
- No replacement characters (mojibake) in page source.
- Every page has a `<main>` landmark and loads `site.js` where expected.

### Browser QA

```powershell
node tools/qa.mjs
```

Run in Chromium with Playwright at 1440 × 1000 and 390 × 844, reduced motion enabled for the structural pass.

Result:

- **136 pages** (every HTML file except the `custom.html` shell) loaded to `domcontentloaded` with a title and an `h1`.
- **69/69** destination guides passed; no mojibake, broken images or horizontal overflow.
- **0** page errors and **0** console errors on the checked set (external map tile requests excluded by design).
- No horizontal overflow at 1440, 390 or 360 px on the sampled page set. The four package pages were rechecked at 390 px after the pricing work; the comparison table scrolls inside its wrapper, the cost table becomes labelled cards and the route cards collapse without page overflow.
- All 69 priority guides resolve to a distinct image, and the four package pages share no hero or gallery image.
- Homepage hero carousel advances and updates its caption.
- Seasonal tabs activate the correct panel.
- Atlas: 209 rows, Leaflet canvas present, Kansai filter returns 20 rows, row click opens a popup, transport dialog opens, region deep link applies.
- Mobile: menu opens with body lock and `aria-expanded="true"`, closes correctly, atlas has no horizontal overflow.
- Admin: login, 133-page registry, season `autumn` / year `2027` persisted, hidden Kyoto links removed from region cards and atlas rows, custom page rendered by `custom.html`, review added, announcement shown, maintenance overlay shown, reset clears state.

The machine-readable QA record is `tools/qa/report.json`; screenshots from the pass are in `tools/qa/`.

### Figma check

- Six SVGs parse and render at 1440 × 1024.
- Each board has a `<title>` and `<desc>`.
- Text layers use the three intended families; italic is preserved as a style.
- Embedded photography means the boards open without missing assets.
- The supplied TTF names match the SVG `font-family` values.
- Board screenshots were reviewed at 1440 × 1024 for overflow and text collisions.

---

## 10. Assets and licences

### Photography

- **24 Unsplash photographs** form the base library: Tokyo, Kyoto, Osaka, Fuji, Hokkaido, Kyushu, Okinawa, food and experience imagery. They are stored at multiple widths (900 / 1600 / 2400) and credited on `site/credits.html`.
- **39 Wikimedia Commons photographs** cover regions and seasons. Author, file title and licence are recorded in `tools/regional-photo-manifest.json` and on the credits page.
- **37 Wikimedia Commons photographs** give the 69 priority guides a distinct image each. All 69 guide records now resolve to unique files; the set is recorded in `tools/guide-photo-manifest.json`.
- **291 local image files**, approximately **128 MB**, in `site/assets/img/`.
- Photography is stand-in portfolio material. Confirm that the Unsplash and Wikimedia licences fit the intended commercial use, or replace with licensed client photography before launch.

### Typography

Fraunces, Plus Jakarta Sans and IBM Plex Mono are licensed under the SIL Open Font License. Site copies are WOFF2 subsets; design copies are TTF.

### Code and mapping

- Leaflet 1.9.4 — BSD-2-Clause.
- Leaflet.markercluster 1.5.3 — MIT.
- GSAP and ScrollTrigger — local vendor copies; see the licence in the vendor files.
- Lenis — local vendor copy.
- OpenStreetMap tiles — ODbL data, © OpenStreetMap contributors; tiles require internet access.
- Natural Earth land geometry in the Figma map plate — public domain.

### Brand

The Kuroki Tours logo family, symbol, favicon and app icon are original SVGs created for this project. The editable marks are in `site/assets/brand/` and `figma/brand/`.

---

## 11. Delivery archives

Two archives are produced from the project folder and verified by reopening:

| Archive | Contents |
| --- | --- |
| **`Kuroki_Tours_Delivery.zip`** | Full delivery: `site/`, `figma/`, `README.md`, `REPORT.md`, and a pruned `tools/` folder with the build and QA scripts, destination data and asset manifests. |
| **`Kuroki_Tours_Website.zip`** | Deployable website only: the contents of `site/` at the archive root (`index.html`, `admin.html`, `assets/`, etc.). |

The website archive is the one to upload to a static host. The delivery archive is the one to keep as the project source.

The archives are built with PowerShell `Compress-Archive` and checked by listing their entries and opening `index.html` from the extracted website archive. `tools/node_modules`, QA screenshots, debug scripts and local caches are excluded from the delivery archive to keep it clean.

To rebuild:

```powershell
# See tools/build_packages.ps1 for the exact staging steps.
powershell -ExecutionPolicy Bypass -File tools/build_packages.ps1
```

SHA-256 checksums for the final archives are written next to them in `SHA256SUMS.txt` after the archives are built.

---

## 12. Known limitations

1. **Static site.** No server-side rendering, database, user accounts, payments or email delivery.
2. **Admin is a demo.** State is per browser, not shared. Authentication is cosmetic.
3. **Hidden pages remain reachable by URL.** Only navigation is affected.
4. **Custom pages are records.** They render through one shell and live only in the browser that created them.
5. **Map tiles need internet.** All other assets are local. Pins are approximate and not for navigation.
6. **Contact and newsletter forms are simulated.** They do not transmit or persist submissions on a server.
7. **Sample reviews and some editorial names are invented** for the portfolio demo and labelled as sample content.
8. **Photography is stand-in.** Unsplash and Wikimedia images are credited; confirm licensing for commercial use.
9. **No analytics or consent tooling** is included.
10. **No real booking inventory.** Package prices, add-on prices, the cost table and spot counts are fixed editorial content for the 2026/27 edition, not live quotes or availability.
11. **The admin cannot edit generated page copy.** It controls visibility, custom records, reviews, settings and the seasonal layer; changing the editorial copy of a generated page means editing the generator or the HTML.
12. **The Figma boards are compositions, not a component library.** They document the visual system; a production design system would add variables, variants and component sets.

---

## 13. Reproducing the build

Requires Python 3.10+ and, for the browser checks only, Node.js with the dependencies in `tools/node_modules` and a Playwright Chromium build.

```powershell
python tools/build_site.py
python tools/build_pages_registry.py
python tools/build_custom_page.py
python tools/build_figma_pages.py
python tools/check_links.py
node tools/qa.mjs
```

The generated site does not need Python, Node or any build step to run.

---

## 14. Sign-off checklist

- [x] Site opens from `site/index.html`.
- [x] All 137 HTML files have a title and a main landmark.
- [x] Internal link check passes with 0 missing targets.
- [x] All 69 destination guides pass the browser pass.
- [x] 209 destinations present in the data and the atlas.
- [x] 9 regional hubs and all interest/planning/journal/news pages present.
- [x] Seasonal layer switches and persists.
- [x] Hero carousel advances with caption.
- [x] Atlas filters, popups, transport dialog and deep links work.
- [x] Mobile menu and 390 px layout have no horizontal overflow.
- [x] Admin login, season, page visibility, custom page, reviews, announcement, maintenance and reset verified.
- [x] Admin state is documented as per-browser `localStorage`, not a CMS.
- [x] Sample reviews labelled as sample editorial content.
- [x] Six Figma page SVGs with live text and embedded photography.
- [x] Brand SVGs and TTF fonts included.
- [x] README, REPORT.md and `site/report.html` consistent on counts and prices.
- [x] Two ZIP archives rebuilt and verified as valid archives.

---

Kuroki Tours · 2026/27 edition · prepared December 2026.
