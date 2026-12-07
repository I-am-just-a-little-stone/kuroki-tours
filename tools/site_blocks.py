"""Shared HTML shells for the generated Kuroki pages."""
from __future__ import annotations

import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "site" / "assets" / "img"

DATA = json.loads((ROOT / "tools" / "destinations-build.json").read_text(encoding="utf-8"))
REGIONS = DATA["regions"]
DESTINATIONS = DATA["destinations"]
INTERESTS = DATA["interests"]
TRIP_PLAN = DATA["tripPlan"]
JOURNAL = DATA["journal"]
NEWS = DATA["news"]


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def widths(image: str) -> list[int]:
    found = [w for w in (900, 1600, 2400) if (IMG / f"{image}-{w}.jpg").exists()]
    return found or [900]


def image_url(image: str, width: int | None = None) -> str:
    options = widths(image)
    chosen = max(options) if width is None else min(options, key=lambda w: abs(w - width))
    return f"assets/img/{image}-{chosen}.jpg"


def img(
    image: str,
    alt: str,
    sizes: str = "100vw",
    css: str = "",
    loading: str = "lazy",
    fetchpriority: str | None = None,
    width: int | None = None,
) -> str:
    options = widths(image)
    largest = max(options)
    src = image_url(image, width)
    srcset = ", ".join(f"assets/img/{image}-{w}.jpg {w}w" for w in options)
    attrs = [
        f'class="{css}"' if css else "",
        f'src="{src}"',
        f'srcset="{srcset}"',
        f'sizes="{sizes}"',
        f'alt="{esc(alt)}"',
        f'loading="{loading}"',
        'decoding="async"',
    ]
    if fetchpriority:
        attrs.append(f'fetchpriority="{fetchpriority}"')
    if width:
        attrs.append(f'width="{width}"')
    visible = [a for a in attrs if a]
    return "<img " + " ".join(visible) + ">"


def svg_arrow() -> str:
    return '<svg class="btn__icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'


def svg_north_east(css: str = "") -> str:
    cls = f' class="{css}"' if css else ""
    return f'<svg{cls} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9"/></svg>'


def svg_pin(css: str = "") -> str:
    cls = f' class="{css}"' if css else ""
    return f'<svg{cls} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M12 21s7-6.1 7-12A7 7 0 0 0 5 9c0 5.9 7 12 7 12Z"/><circle cx="12" cy="9" r="2.2"/></svg>'


def svg_chevron() -> str:
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>'


def svg_star() -> str:
    return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="m12 3 2.6 5.6 6.1.7-4.5 4.2 1.2 6-5.4-3-5.4 3 1.2-6L3.3 9.3l6.1-.7L12 3Z"/></svg>'


def season_label() -> str:
    return "Winter 2026/27"


def header_only(active: str = "", extra_class: str = "") -> str:
    nav_items = [
        ("experiences", "interests.html", "Experiences"),
        ("plan", "plan.html", "Plan"),
        ("journal", "journal.html", "Journal"),
        ("seasons", "seasonal.html", "Seasons"),
        ("map", "mapa.html", "Map"),
        ("studio", "sobre.html", "Studio"),
    ]
    links = []
    for key, href, label in nav_items:
        current = ' aria-current="page"' if active == key else ""
        links.append(f'<a href="{href}"{current}>{label}</a>')
    region_links = "".join(
        f'<a href="{r["page"]}"><span>{esc(r["name"])}</span><span>{r["count"]:02d}</span></a>'
        for r in REGIONS
    )
    return f"""
  <header class="site-header site-header--atelier {extra_class}" data-header>
    <div class="site-header__inner container container--wide">
      <a class="brand" href="index.html" aria-label="Kuroki Tours — home">
        <img class="brand__logo brand__logo--light" src="assets/brand/kuroki-logo-horizontal-reversed.svg" alt="Kuroki Tours">
        <img class="brand__logo brand__logo--dark" src="assets/brand/kuroki-logo-horizontal.svg" alt="" aria-hidden="true">
      </a>
      <nav class="main-nav main-nav--wide" aria-label="Primary">
        <button class="nav-button" type="button" aria-expanded="false" aria-controls="mega-destinations" data-mega-toggle>
          Destinations {svg_chevron()}
        </button>
        {''.join(links)}
      </nav>
      <div class="site-header__actions">
        <a class="season-chip" href="seasonal.html" data-season-chip><i></i><span data-season-label>{season_label()}</span></a>
        <a class="btn btn--small btn--light" href="contacto.html">
          Plan a trip {svg_arrow()}
        </a>
        <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="Open menu" data-menu-toggle>
          <span></span><span></span>
        </button>
      </div>
    </div>
  </header>"""


def mega_menu() -> str:
    region_links = "".join(
        f'<a href="{r["page"]}"><span>{esc(r["name"])}</span><span>{r["count"]:02d}</span></a>'
        for r in REGIONS
    )
    return f"""
  <div class="mega-menu" id="mega-destinations" data-mega aria-hidden="true">
    <div class="mega-menu__inner container container--wide">
      <div class="mega-menu__intro">
        <span class="eyebrow">209 places · 9 regions</span>
        <h2>One country, edited properly.</h2>
        <p>Regional field guides, mapped places and routes that leave room for the weather to change your mind.</p>
        <a class="link-arrow" href="destinations.html">Open the destination atlas {svg_north_east()}</a>
      </div>
      <div class="mega-regions">
        {region_links}
      </div>
      <aside class="mega-menu__aside">
        <h3>Start with</h3>
        <a href="mapa.html">The interactive map</a>
        <a href="interests.html">Experiences</a>
        <a href="plan.html">Plan your trip</a>
        <a href="journal.html">The journal</a>
        <a href="seasonal.html">Seasonal guide</a>
        <a href="pacotes.html">Routes &amp; prices</a>
        <a class="mega-menu__season" href="seasonal.html"><i></i><span data-season-label>{season_label()}</span></a>
      </aside>
    </div>
  </div>"""


def mobile_menu() -> str:
    return f"""
  <div class="mobile-menu" id="mobile-menu" data-menu>
    <nav class="mobile-menu__nav" aria-label="Mobile">
      <a href="destinations.html">Destinations <span>01</span></a>
      <a href="interests.html">Experiences <span>02</span></a>
      <a href="plan.html">Plan your trip <span>03</span></a>
      <a href="journal.html">Journal <span>04</span></a>
      <a href="seasonal.html">Seasons <span>05</span></a>
      <a href="mapa.html">The map <span>06</span></a>
      <a href="sobre.html">Studio <span>07</span></a>
      <a href="contacto.html">Contact <span>08</span></a>
    </nav>
    <div class="mobile-menu__foot">
      <div class="mobile-menu__group">
        <span class="mobile-menu__group-label">Regions</span>
        <div class="mobile-menu__regions">
          {''.join(f'<a href="{r["page"]}">{esc(r["name"])}</a>' for r in REGIONS)}
        </div>
      </div>
      <span class="mono">Kuroki Tours — Japan</span>
      <a href="mailto:hello@kurokitours.com">hello@kurokitours.com</a>
      <span class="small">One country, nine regions, 209 places worth getting to know.</span>
    </div>
  </div>"""


def header(active: str = "", extra_class: str = "") -> str:
    return header_only(active, extra_class) + mega_menu() + mobile_menu()


def footer() -> str:
    year = "2026"
    return f"""
  <footer class="site-footer site-footer--atelier">
    <div class="container container--wide">
      <div class="site-footer__top">
        <div class="site-footer__brand">
          <img class="site-footer__logo" src="assets/brand/kuroki-logo-horizontal-reversed.svg" alt="Kuroki Tours" width="200" height="72">
          <p>A small travel atelier for Japan: nine regions, 209 mapped places and field guides written like a friend lives there. Independent, unhurried, and allergic to tour buses.</p>
          <div class="site-footer__newsletter">
            <span class="mono">Postcards, monthly</span>
            <form data-newsletter novalidate>
              <label class="sr-only" for="footer-email">Email address</label>
              <input id="footer-email" type="email" name="email" placeholder="you@example.com" required>
              <button type="submit">Join</button>
            </form>
            <span class="newsletter-form__status" data-newsletter-status role="status"></span>
          </div>
          <a class="link-arrow link-arrow--light" href="mailto:hello@kurokitours.com">hello@kurokitours.com {svg_north_east()}</a>
        </div>
        <div>
          <h2>Explore</h2>
          <div class="footer-links">
            <a href="destinations.html">All destinations</a>
            <a href="interests.html">Experiences</a>
            <a href="interests.html">Temples &amp; shrines</a>
            <a href="mapa.html">Interactive map</a>
            <a href="seasonal.html">Seasons</a>
          </div>
        </div>
        <div>
          <h2>Plan</h2>
          <div class="footer-links">
            <a href="plan-before-you-go.html">Before you go</a>
            <a href="plan-itineraries.html">Itineraries</a>
            <a href="plan-transport.html">Getting around</a>
            <a href="plan-stay.html">Where to stay</a>
            <a href="pacotes.html">Routes &amp; prices</a>
          </div>
        </div>
        <div>
          <h2>Journal</h2>
          <div class="footer-links">
            <a href="journal.html">All field notes</a>
            <a href="series-recovery-reports.html">3.11 Recovery Reports</a>
            <a href="series-wild-japan.html">Wild Japan</a>
            <a href="news.html">Travel news</a>
            <a href="forum.html">The forum</a>
          </div>
        </div>
        <div>
          <h2>Studio</h2>
          <div class="footer-links">
            <a href="sobre.html">About Kuroki</a>
            <a href="contacto.html">Contact</a>
            <a href="newsletter.html">Postcards</a>
            <a href="advertise.html">Advertise</a>
            <a href="careers.html">Careers</a>
            <a href="admin.html">Admin demo</a>
          </div>
        </div>
      </div>
      <div class="site-footer__bottom">
        <p>© <span data-year>{year}</span> Kuroki Tours. Concept travel project, not a live booking service. Prices are indicative. Photography: Unsplash and Wikimedia Commons (see <a href="credits.html">credits</a>). Reviews are sample editorial content. Map data © OpenStreetMap contributors; map tiles need an internet connection.</p>
        <p><a href="privacy.html">Privacy &amp; terms</a> · <a href="404.html">Not found?</a> · No cookies, no trackers, no group flag.</p>
      </div>
      <div class="site-footer__word" aria-hidden="true">KUROKI</div>
    </div>
  </footer>"""


def scripts(map: bool = False, atlas: bool = False, extra: str = "") -> str:
    tags = ['  <script src="assets/vendor/gsap.min.js"></script>',
            '  <script src="assets/vendor/ScrollTrigger.min.js"></script>',
            '  <script src="assets/vendor/lenis.min.js"></script>']
    if atlas:
        tags.append('  <script src="assets/js/destinations.js"></script>')
    tags.append('  <script src="assets/js/main.js"></script>')
    tags.append('  <script src="assets/js/site.js"></script>')
    if map:
        tags.append('  <script src="assets/vendor/leaflet.js"></script>')
        tags.append('  <script src="assets/vendor/leaflet.markercluster.js"></script>')
        tags.append('  <script src="assets/js/map.js"></script>')
    if extra:
        tags.append(extra)
    return "\n".join(tags)


def head(
    title: str,
    description: str,
    active: str = "",
    og_image: str = "assets/img/chubu-shirakawago-1600.jpg",
    css: list[str] | None = None,
    schema: str = "",
    canonical: str = "",
    body_class: str = "",
    header_class: str = "",
    preload_image: str | None = None,
) -> tuple[str, str]:
    css = css or []
    links = "".join(f'  <link rel="stylesheet" href="{href}">\n' for href in css)
    preload = ""
    if preload_image:
        preload = f'  <link rel="preload" as="image" href="{preload_image}" fetchpriority="high">\n'
    head_html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="{og_image}">
  <meta name="theme-color" content="#0B1B2B">
  <link rel="icon" href="assets/brand/kuroki-favicon.svg" type="image/svg+xml">
  <link rel="preload" href="assets/fonts/fraunces-variable-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="assets/fonts/plus-jakarta-sans-variable-latin.woff2" as="font" type="font/woff2" crossorigin>
{preload}  <link rel="stylesheet" href="assets/css/base.css">
  <link rel="stylesheet" href="assets/css/components.css">
  <link rel="stylesheet" href="assets/css/pages.css">
  <link rel="stylesheet" href="assets/css/premium.css">
  <link rel="stylesheet" href="assets/css/site.css">
{links}{schema}  <script>
    (function () {{
      var root = document.documentElement;
      root.classList.add('js');
      try {{
        var stored = localStorage.getItem('kuroki.season');
        var season = stored ? JSON.parse(stored) : null;
        var month = new Date().getMonth();
        var auto = month >= 2 && month <= 4 ? 'spring' : month >= 5 && month <= 7 ? 'summer' : month >= 8 && month <= 10 ? 'autumn' : 'winter';
        root.setAttribute('data-season', ['spring', 'summer', 'autumn', 'winter'].indexOf(season) !== -1 ? season : auto);
      }} catch (error) {{
        root.setAttribute('data-season', 'winter');
      }}
    }})();
  </script>
</head>
<body class="{body_class}">
  <a class="skip-link" href="#main">Skip to content</a>
"""
    return head_html, header(active, header_class)


def page(
    title: str,
    description: str,
    body: str,
    active: str = "",
    og_image: str = "assets/img/chubu-shirakawago-1600.jpg",
    css: list[str] | None = None,
    map: bool = False,
    atlas: bool = False,
    schema: str = "",
    body_class: str = "",
    preload_image: str | None = None,
    extra_script: str = "",
) -> str:
    head_html, header_html = head(
        title, description, active=active, og_image=og_image, css=css,
        schema=schema, body_class=body_class, preload_image=preload_image,
    )
    return (
        head_html + header_html + "\n\n  <main id=\"main\">\n" + body +
        "\n  </main>\n" + footer() + "\n\n" + scripts(map=map, atlas=atlas, extra=extra_script) + "\n</body>\n</html>\n"
    )


def season_chip() -> str:
    return '<span class="badge-soft"><i></i><span data-season-label>Winter 2026/27</span></span>'


def write(name: str, html_text: str) -> None:
    (ROOT / "site" / name).write_text(html_text, encoding="utf-8")
