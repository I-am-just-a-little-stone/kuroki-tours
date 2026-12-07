# Kuroki Tours — Figma / vector handoff

This folder is the editable design handoff for the Kuroki Tours site. It contains six 1440 × 1024 page compositions as SVG, the original brand marks and the three type families used by the site.

The site itself is in `../site/`. The page SVGs are design boards, not production HTML.

---

## 1. What is in the bundle

```text
figma/
├─ pages/
│  ├─ 01-home.svg
│  ├─ 02-destinations.svg
│  ├─ 03-guide-kyoto.svg
│  ├─ 04-map.svg
│  ├─ 05-seasonal.svg
│  ├─ 06-admin.svg
│  └─ manifest.json
├─ brand/
│  ├─ kuroki-logo-horizontal.svg
│  ├─ kuroki-logo-horizontal-reversed.svg
│  ├─ kuroki-logo-stacked.svg
│  ├─ kuroki-logo-mono.svg
│  ├─ kuroki-symbol.svg
│  ├─ kuroki-symbol-reversed.svg
│  ├─ kuroki-symbol-mono.svg
│  ├─ kuroki-favicon.svg
│  └─ kuroki-app-icon.svg
├─ fonts/
│  ├─ Fraunces-Variable.ttf
│  ├─ Fraunces-Italic-Variable.ttf
│  ├─ PlusJakartaSans-Variable.ttf
│  ├─ PlusJakartaSans-Italic-Variable.ttf
│  ├─ IBMPlexMono-Regular.ttf
│  └─ IBMPlexMono-Medium.ttf
└─ README.md
```

The six page boards:

| Board | What it covers |
| --- | --- |
| `01-home.svg` | Night-Tokyo hero, headline, carousel caption, atlas and map calls to action, season chip, carousel controls. |
| `02-destinations.svg` | Destinations index hero, atlas totals, regional chapter introduction and the first three region cards. |
| `03-guide-kyoto.svg` | Kyoto field-guide hero, tags, lead, article opening, pull quote and the “At a glance” panel. |
| `04-map.svg` | Map hero, atlas search/filter shell, 209-pin Japan map, category legend and Kyoto callout. |
| `05-seasonal.svg` | Seasonal hero, calendar introduction and four season cards. |
| `06-admin.svg` | Admin overview: sidebar, registry stats, health check, seasonal preview, activity and shortcuts. |

The page SVGs have embedded JPEG photography, so they open without missing assets and can be reviewed offline. Brand SVGs remain vector. All page copy, navigation, labels, numbers and most rules are live `<text>` or vector layers.

---

## 2. Install the fonts first

Figma will use the installed desktop fonts when importing the SVGs. Install the six TTFs in `fonts/` before importing any page:

1. macOS: select the TTFs → **Open** in Font Book → **Install Font**.
2. Windows: select the TTFs → right-click → **Install** (or **Install for all users**).
3. Restart Figma if the font menu does not refresh.

The expected names are:

- **Fraunces** — display serif, normal and italic, variable weights 300–700.
- **Plus Jakarta Sans** — UI/body sans, variable weights 300–800.
- **IBM Plex Mono** — labels, buttons and data, regular 400 and medium 500.

The site uses WOFF2 subsets for the browser; the Figma bundle uses full TTFs. If Figma shows a substitution warning, select the affected text layer and reassign the font manually. The most common is italic Fraunces, which some importers separate into a second family.

---

## 3. Import into Figma

### Option A — one board at a time (recommended)

1. Create a new Figma file.
2. **File → Import** (or drag the SVG onto the canvas).
3. Select the imported frame and set its position to `0, 0`. The board is already 1440 × 1024.
4. Repeat for the other boards and lay them out left to right at 80 px intervals.

### Option B — build a presentation page

1. Create a 1440 × 1024 frame named `01 / Home`.
2. Drag `01-home.svg` into the frame.
3. Use **Frame selection** so the SVG becomes a child layer.
4. Repeat with the remaining boards.

### After import

- Rename the top-level frame to the page name.
- Open the layers panel. Groups are named with `id` values such as `site-header`, `hero-title-1`, `region-card-01`, `atlas-panel`, `season-card-spring`, `admin-sidebar` and `admin-health`.
- Text is imported as editable text, not outlined paths. Double-click to edit.
- Photography is a placed image layer. Right-click → **Replace image** to swap in client photography.
- Check the italic words: `guesswork.`, `properly edited.`, `four movements.`, `has a reason.`, `studio.` and `Winter 2026/27.`.

Figma cannot open a proprietary `.fig` file generated outside Figma. The SVG page set plus brand SVGs and TTFs is the editable handoff; this is the standard way to move vector work between tools without flattening.

---

## 4. Layer and type guidance

### Type scale used on the boards

| Role | Family | Size / weight |
| --- | --- | --- |
| Hero display | Fraunces | 72–148 px, 300, tight tracking |
| Section display | Fraunces | 34–52 px, 300 |
| Card title | Fraunces | 20–25 px, 400 |
| Body | Plus Jakarta Sans | 11–18 px, 400 |
| Utility label | IBM Plex Mono | 7–10 px, 400–500, 0.8–1.8 px tracking |
| Button | IBM Plex Mono | 8–10 px, 500, uppercase |

### Colour tokens

| Token | Hex | Use |
| --- | --- | --- |
| Ink | `#0B1B2B` | Dark surfaces, primary text on paper |
| Deep ink | `#071420` | Home and guide image overlays |
| Paper | `#F4F0E6` | Light surfaces |
| Card | `#FBF8F0` | Cards on paper |
| Cream | `#F5F1E8` | Text and marks on ink |
| Vermilion | `#D6202A` | Primary signal, calls to action, sun mark |
| Muted dark | `#9FB0BE` | Secondary text on ink |
| Muted light | `#6F6A60` | Secondary text on paper |
| Line light | `#D8D1C2` | Hairlines on paper |
| Sea | `#D8E4DF` | Atlas water |
| Land | `#EDE9DB` | Atlas land |

Seasonal accents live in the site tokens and are not fixed on the boards: spring rose, summer green, autumn rust, winter blue. The boards show the winter state (`#8FB3C9` season dot, `#6C8FA8` winter accent).

### Spacing

- 64 px outer margin on public pages.
- 24 px inner card padding; 20 px on the admin.
- 32 px gutters between region cards.
- 1 px hairlines; 10 px card radius; 4–6 px control radius; pill buttons use half-height radius.
- 92 px public header; 64 px admin top bar; 244 px admin sidebar.

### Naming

Groups are deliberately named so a designer can find a block quickly:

- `site-header`, `brand-logo`, `breadcrumbs`, `eyebrow`, `pill-*`
- `hero-title-1/2/3`, `hero-copy`, `hero-actions`, `hero-meta`
- `region-card-01/02/03`, `season-card-spring/summer/autumn/winter`
- `atlas-panel`, `map-land-context`, `map-legend`
- `admin-sidebar`, `admin-topbar`, `admin-stats`, `admin-health`, `admin-preview`

The SVG group names survive the import; Figma may append a number when names collide.

---

## 5. Review checklist

1. Install the fonts and reopen the file.
2. Confirm the Fraunces italic lines are still italic and not faux-italic.
3. Check that the logo mark is vector, not a raster image.
4. Check that each board is exactly 1440 × 1024.
5. Replace the stand-in photography with licensed client photography where needed.
6. If the board is used as a presentation slide, hide the admin or map board from the client-facing page if it is not part of the scope.
7. Export a PDF or PNG preview from Figma for sign-off; the SVGs are the source.

---

## 6. Known limitations

- **Photography is stand-in.** The JPEGs are the same Unsplash/Wikimedia images used on the site. See `../site/credits.html` and `../tools/regional-photo-manifest.json` for attribution. Confirm licensing before commercial use.
- **Text metrics can shift.** SVG letter-spacing and line breaks are tuned for the supplied fonts. If a font is substituted, re-check the hero lines; they are separate text layers so they can be re-broken without affecting the layout.
- **The map is a designed plate, not a live map.** Land geometry comes from Natural Earth (public domain), pins from the site's 209-destination dataset, and the board is not interactive. The live map is `../site/mapa.html`.
- **The admin board is a UI composition.** It documents the demo; the working admin is `../site/admin.html`.
- **No design tokens file.** The tokens above are the source of truth. The site CSS uses the same values.

---

Kuroki Tours · 2026/27 edition · Figma handoff prepared December 2026.
