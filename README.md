# Kuroki Tours — delivery package

A complete private travel-agency website for Japan: 137 HTML pages, 209 mapped destinations, 69 field guides, a seasonal layer, a static admin demo, local photography and fonts, a Figma-ready vector bundle, and the project report.

The site is plain HTML, CSS and JavaScript. There is no framework, build step, database or server requirement for viewing it.

---

## 1. Start here

### Quick look

Open **`site/index.html`** in a modern browser.

### Recommended review mode

From this folder:

```powershell
python -m http.server 8000 --directory site
```

Then open <http://localhost:8000>. This serves the atlas map correctly and keeps every relative path behaving as it would on a static host.

### Admin demo

Open **`site/admin.html`**, or click the account icon in the site header.

- Studio name: `studio`
- Password: `kuroki`

The login is a client-side demo only. It does not protect anything and must not be used as real authentication.

---

## 2. What is in the box

| Folder / file | Purpose |
| --- | --- |
| `site/` | The complete website. Open `site/index.html`. |
| `site/admin.html` | Static admin demo. |
| `site/custom.html` | Shell that renders custom pages created in the admin. |
| `site/report.html` | Printable delivery report, also linked from the admin. |
| `site/assets/` | Local CSS, JS, fonts, brand SVGs and photography. |
| `figma/` | Editable page SVGs, brand marks, TTF fonts and import instructions. |
| `tools/` | Reproduction scripts, destinations data, QA script, manifests. |
| `README.md` | This file. |
| `REPORT.md` | Final delivery report in Markdown. |
| `Kuroki_Tours_Delivery.zip` | Full delivery archive. |
| `Kuroki_Tours_Website.zip` | Website-only archive for hosting. |
| `SHA256SUMS.txt` | Checksums for the two archives. |

### Content totals

- **137 HTML files**: 134 generated pages (including 404), plus `admin.html`, `custom.html` and `report.html`.
- **209 destinations** across **9 regions**: Hokkaido 20, Tohoku 28, Kanto 26, Chubu 43, Kansai 20, Chugoku 20, Shikoku 13, Kyushu 34, Okinawa 5.
- **69 field guides**: 8 per region plus 5 for Okinawa. The remaining 140 destinations appear in regional hubs and the atlas.
- **10 interest collections**: onsen, food, temples, shrines, castles, gardens, hiking, flowers, anime, shopping.
- **7 planning pages** plus the planning index.
- **12 journal series** plus the journal index.
- **Seasonal hub**, news hub and 5 news articles.
- **Community and studio pages**: forum, newsletter, sumo guide, advertise, privacy, careers, credits, contact.
- **Page registry**: 133 public pages in the admin. It excludes `admin.html`, `404.html`, the `custom.html` shell and `report.html`.

Prices are fixed for this edition: **Essential €39 / $45**, **Explorer €75 / $85**, **Immersion €109 / $125**, one-time with **12 months of access**. The packages page also compares the routes with published Japan costs (checked December 2026, sources cited on the page) and prices optional extras: city chapters €15–€19, onsen night €15, rail briefing €12, personal route review €45, complete atlas €49, gift cards €39–€109 and custom routes from €180.

---

## 3. Seasonal layer

The default season is computed from the visitor's current month in `site.js`. The season can be overridden in the admin and is stored in `localStorage`:

- `kuroki.season`
- `kuroki.year`

The site updates `data-season` on `<html>`, all `[data-season-label]` elements, the header chip, seasonal panels and accent tokens. The winter label is formatted as `2026/27`; other seasons use the edition year.

To reset: Admin → **Data & export** → **Reset demo data**, or remove the `kuroki.*` keys from the browser.

---

## 4. Admin demo: what works and what does not

### Works in this browser

- Sign in with the demo credentials.
- Change season and edition year; apply to the site.
- Search and filter the 133-page registry.
- Hide/restore pages in navigation and footer.
- Create, edit, publish, unpublish and delete custom pages.
- Add, edit and remove sample reviews on the homepage.
- Show/hide the announcement strip; set its text.
- Show/hide sample reviews.
- Enable a maintenance/pause screen with a custom message.
- View demo newsletter entries, export them as CSV.
- Export the whole admin state as JSON, import a snapshot, reset everything.
- Read the activity log and storage usage.

### Deliberately not real

- **No server.** Everything is stored in `localStorage` under `kuroki.*` keys.
- **No real authentication.** The session key is `kuroki.admin.session`; the password is in client-side code.
- **No cross-device state.** Another browser or device sees the default site.
- **No file operations.** Hiding a generated page removes its navigation links, but the HTML file stays on disk and remains reachable by direct URL. Custom pages are records rendered by `custom.html?slug=…`, not new HTML files.
- **No email or payments.** Contact and newsletter forms validate and confirm in the browser only.
- **Sample reviews are invented.** They are labelled as sample editorial content on the homepage. Replace them before any real launch.

If a maintenance screen is left on and you need to bypass it, clear the `kuroki.settings` key or use the admin (which is excluded from the maintenance overlay).

---

## 5. Project structure

```text
kuroki-tours/
├─ site/                     # the deliverable website
│  ├─ index.html
│  ├─ admin.html
│  ├─ custom.html
│  ├─ report.html
│  ├─ destinations.html
│  ├─ mapa.html
│  ├─ pacotes.html
│  ├─ pacote-essencial.html
│  ├─ pacote-explorador.html
│  ├─ pacote-imersao.html
│  ├─ region-*.html          # 9 regional hubs
│  ├─ dest-*.html            # 69 field guides
│  ├─ interest-*.html        # 10 collections
│  ├─ plan-*.html            # 7 planning pages
│  ├─ series-*.html          # 12 journal series
│  ├─ news*.html, seasonal.html, journal.html
│  ├─ forum.html, newsletter.html, sumo.html
│  ├─ sobre.html, contacto.html, credits.html, privacy.html, careers.html, advertise.html
│  ├─ 404.html
│  └─ assets/
│     ├─ css/                # base, components, pages, premium, site, map, admin
│     ├─ js/                 # destinations, pages, main, site, map, custom, admin
│     ├─ img/                # local photography (multiple widths)
│     ├─ fonts/              # WOFF2
│     ├─ brand/              # logo and icon SVGs
│     └─ vendor/             # Leaflet, markercluster, GSAP, ScrollTrigger, Lenis
├─ figma/
│  ├─ pages/                 # editable 1440 px page SVGs
│  ├─ brand/                 # logo marks and icons
│  ├─ fonts/                 # TTF families for Figma
│  └─ README.md              # import instructions
├─ tools/                    # build and QA scripts (not needed to view the site)
│  ├─ build_site.py
│  ├─ build_pages_registry.py
│  ├─ build_custom_page.py
│  ├─ check_links.py
│  ├─ qa.mjs
│  └─ ...
├─ REPORT.md
├─ README.md
├─ Kuroki_Tours_Delivery.zip
├─ Kuroki_Tours_Website.zip
└─ SHA256SUMS.txt
```

### Reproducing the build (optional)

Requires Python 3.10+ and Node.js only for the browser checks.

```powershell
python tools/build_site.py
python tools/build_pages_registry.py
python tools/build_custom_page.py
python tools/check_links.py
node tools/qa.mjs
```

`tools/qa.mjs` needs the dependencies in `tools/node_modules` and a Playwright Chromium build. The generated site does not.

---

## 6. Asset credits and licences

See `site/credits.html` for the live list, `tools/regional-photo-manifest.json` for the regional Wikimedia attribution manifest and `tools/guide-photo-manifest.json` for the destination-guide set.

- **Typography**: Fraunces, Plus Jakarta Sans, IBM Plex Mono — SIL Open Font License. Site copies are WOFF2; design copies are TTF in `figma/fonts`.
- **Base photography**: Unsplash, under the Unsplash License.
- **Regional, seasonal and destination-guide photography**: Wikimedia Commons, under the licences recorded in the manifests and credits page. All 69 priority guides use distinct images.
- **Mapping**: Leaflet 1.9.4 (BSD-2-Clause), Leaflet.markercluster 1.5.3 (MIT), OpenStreetMap tiles (ODbL data, © OpenStreetMap contributors). Tiles require internet access.
- **Motion**: GSAP and ScrollTrigger, Lenis. Local vendor copies; see their respective licences.
- **Brand**: original Kuroki Tours SVGs created for this project.

Replace any stand-in photography with licensed client photography before a commercial launch if the Unsplash/Wikimedia terms do not fit the intended use.

---

## 7. Figma bundle

`figma/pages/` contains six 1440 px page compositions as SVG:

1. `01-home.svg`
2. `02-destinations.svg`
3. `03-guide-kyoto.svg`
4. `04-map.svg`
5. `05-seasonal.svg`
6. `06-admin.svg`

Each SVG is built with named groups and live `<text>` elements. Import instructions, font installation notes and layer guidance are in `figma/README.md`.

Figma cannot round-trip a proprietary `.fig` file from this environment; the SVG page set plus brand SVGs and TTFs is the editable handoff. Open the SVGs in Figma via **File → Import**, install the fonts first, then review text layers for any font substitution.

---

## 8. Known limitations

1. **Static site.** No server-side rendering, database, accounts, payments or email delivery.
2. **Admin is a demo.** State is per browser, not shared. Authentication is cosmetic.
3. **Hidden pages remain reachable by URL.** Only navigation is affected.
4. **Custom pages are records.** They render through one shell and live only in the browser that created them.
5. **Map tiles need internet.** All other assets are local. Pins are approximate and not for navigation.
6. **Contact and newsletter forms are simulated.** They do not transmit or persist submissions.
7. **Sample reviews and some editorial names are invented** for the portfolio demo and labelled as such.
8. **Photography is stand-in.** Unsplash and Wikimedia images are credited; confirm licensing for commercial use.
9. **No analytics or consent tooling** is included.
10. **No real booking inventory.** Package prices and spot counts are fixed editorial content for the 2026/27 edition.

---

## 9. Delivery archives

The two ZIPs are produced by `tools/build_packages.ps1` and verified by reopening them:

- **`Kuroki_Tours_Delivery.zip`** — full project: site, Figma bundle, a pruned tools folder, README and report.
- **`Kuroki_Tours_Website.zip`** — deployable website only (`site/` contents at archive root).

The script excludes `tools/node_modules`, QA screenshots, debug scripts and local caches from the delivery archive. It checks that the website ZIP has `index.html`, `admin.html`, `mapa.html`, `report.html`, the core CSS/JS and a hero image, and that the delivery ZIP has all six Figma boards, the TTF fonts, the README, the report and the build tools. Rebuild with:

```powershell
powershell -ExecutionPolicy Bypass -File tools/build_packages.ps1
```

It writes `SHA256SUMS.txt` next to the archives. A quick manual fallback is:

```powershell
Compress-Archive -Path site,figma,README.md,REPORT.md,tools -DestinationPath Kuroki_Tours_Delivery.zip -Force
Compress-Archive -Path site\* -DestinationPath Kuroki_Tours_Website.zip -Force
```

---

Kuroki Tours · 2026/27 edition · prepared December 2026.
