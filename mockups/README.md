# Kuroki Tours — mockup set 2026/27

Twelve presentation-ready device mockups of the Kuroki Tours website, captured
from the live GitHub Pages build and composed in the studio's editorial system.
Each piece is **1000 × 1500 px**, made for client decks, social posts and
Pinterest.

The set covers desktop, tablet and mobile views across the home page, atlas,
map, routes, the Imersão package, seasonal guide, studio admin, journal,
contact page and a Kyoto field guide.

---

## 1. Open the set

| File | What it is |
| --- | --- |
| `index.html` | Visual index of all twelve pieces, with links to the full-size PNGs. Open this first. |
| `Kuroki_Tours_Mockups.pdf` | Twelve-page PDF of the complete set. |
| `contact-sheet.png` | One-image overview, 2120 × 2760 px. |
| `pinterest/` | The twelve final PNGs, 1000 × 1500 px, RGB / sRGB. |
| `mockups.json` | Machine-readable index of pieces, pages, devices and source frames. |

The HTML index uses local font files and the local logo, so it works offline.
The PDF is generated from the same twelve PNGs.

---

## 2. The twelve pieces

| # | File | Page | Device | Headline |
| --- | --- | --- | --- | --- |
| 01 | `01-home.png` | Home | Desktop + mobile | Japan, without the guesswork. |
| 02 | `02-home-mobile.png` | Home | Mobile | The country, in your pocket. |
| 03 | `03-destinations.png` | Atlas | Desktop | 209 places, properly edited. |
| 04 | `04-kyoto-guide.png` | Kyoto guide | Mobile | Kyoto, before eight. |
| 05 | `05-map.png` | Map | Desktop | The atlas, mapped. |
| 06 | `06-packages.png` | Routes | Desktop | Three ways in. |
| 07 | `07-imersao.png` | Imersão route | Mobile | Nine days. Three cities. One rhythm. |
| 08 | `08-seasonal.png` | Seasons | Tablet | The year, in four movements. |
| 09 | `09-admin.png` | Studio admin | Desktop | Good morning, studio. |
| 10 | `10-journal.png` | Journal | Mobile | Field notes, not content. |
| 11 | `11-contact.png` | Contact | Desktop | Tell us about your Japan. |
| 12 | `12-guide-desktop.png` | Kyoto guide | Desktop | A guide, in full. |

Every piece uses the same header, footer, numbered index and metadata strip, so
the twelve read as one series rather than twelve unrelated screenshots.

---

## 3. How the set was made

### Capture

Screenshots were taken with Playwright from the live site:

`https://i-am-just-a-little-stone.github.io/kuroki-tours/`

| Device | Viewport | Scale |
| --- | --- | --- |
| Desktop | 1440 × 1000 | 1× |
| Mobile | 390 × 844 | 2× |
| Tablet | 834 × 1112 | 1.5× |

The admin piece uses the browser-local demo (`studio` / `kuroki`); its state is
not stored on a server. The routes piece uses a scrolled desktop capture so the
three route cards and prices are visible.

### Device frames

Transparent frames were generated with **SetGet**'s free device-mockup API:

- Tool: <https://setget.net/tools/device-mockup>
- API: `https://setget.net/v1/tools/device-mockup`
- Browser, phone and tablet frames
- `background: transparent`, `padding: 0`, `shadow: false`
- Dark frames for paper layouts; light browser frames for ink layouts

Shadows, rims and the soft halo behind dark devices are drawn locally with
Pillow, not baked into the SetGet frames.

### Composition

`compose.py` builds each piece at **2000 × 3000** and downsamples to
**1000 × 1500** with Lanczos for crisp type and clean edges. The system uses:

- Ink `#0b1b2b`, paper `#f4f0e6`, paper-2 `#ece6d8`, red `#d6202a`
- Fraunces for display, Plus Jakarta Sans for body, IBM Plex Mono for labels
- Paper grain, hairline frame, numbered watermark, metadata row and footer
- A thin red rule and tracked mono labels as the recurring editorial signature

---

## 4. Regenerate

Run from the repository root. Python 3.10+ with Pillow, plus Node and
Playwright for the capture scripts.

```powershell
# 1. Capture fresh screenshots from the live site
node tools/capture-mockups.mjs
node tools/capture-packages-scroll.mjs

# 2. Upload screenshots to SetGet and download transparent frames
python mockups/tools/fetch_frames.py

# 3. Compose the twelve pieces and the PDF
python mockups/tools/compose.py

# 4. Rebuild the HTML index and contact sheet
python mockups/tools/build_index.py

# 5. Optional: browser QA of the index
node tools/qa-mockups.mjs
```

`fetch_frames.py` skips frames that already exist. Use `--force` to regenerate
all of them, or edit the `JOBS` list to add a page. `compose.py` also accepts
`--only 01 02` to render selected pieces and `--no-pdf` to skip the PDF.

---

## 5. Folder map

| Path | Purpose |
| --- | --- |
| `pinterest/` | Final 1000 × 1500 PNGs. This is the deliverable. |
| `index.html` | Visual index with captions and links. |
| `contact-sheet.png` | Single overview image. |
| `Kuroki_Tours_Mockups.pdf` | Twelve-page PDF. |
| `raw/` | Source screenshots at desktop, mobile and tablet sizes. |
| `frames/` | Transparent SetGet frames plus `frames.json`. |
| `assets/` | Logo PNGs, local fonts and optional QA screenshots. |
| `tools/` | Capture, framing, composition and index scripts. |
| `mockups.json` | Generated manifest of the twelve pieces. |

---

## 6. Notes

- The mockups live on the `main` branch only. The `site/` folder and the
  `gh-pages` branch were not changed, so the live site is unaffected.
- Page copy and prices reflect the site as captured on **8 December 2026**.
  Re-run the capture and compose steps if the site changes.
- SetGet is a free online tool; check its current terms before commercial
  redistribution of the raw frames. The composed layouts, typography and copy
  are part of the Kuroki Tours project.
- The admin screenshot is a demo, not a production back office.
