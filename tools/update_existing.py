"""Bring the legacy hand-written pages onto the new shell and styles."""
from __future__ import annotations

import re
from pathlib import Path

from site_blocks import ROOT, footer, header, scripts

SITE = ROOT / "site"

LEGACY = [
    "pacotes.html",
    "pacote-essencial.html",
    "pacote-explorador.html",
    "pacote-imersao.html",
    "sobre.html",
    "contacto.html",
]

ACTIVE = {"sobre.html": "studio"}
SEASON_SCRIPT = """<script>
    (function () {
      var root = document.documentElement;
      root.classList.add('js');
      try {
        var stored = localStorage.getItem('kuroki.season');
        var season = stored ? JSON.parse(stored) : null;
        var month = new Date().getMonth();
        var auto = month >= 2 && month <= 4 ? 'spring' : month >= 5 && month <= 7 ? 'summer' : month >= 8 && month <= 10 ? 'autumn' : 'winter';
        root.setAttribute('data-season', ['spring', 'summer', 'autumn', 'winter'].indexOf(season) !== -1 ? season : auto);
      } catch (error) {
        root.setAttribute('data-season', 'winter');
      }
    })();
  </script>"""


def add_head(text: str) -> str:
    text = text.replace(
        '<link rel="preload" href="assets/fonts/instrument-serif-regular.woff2" as="font" type="font/woff2" crossorigin>',
        '<link rel="preload" href="assets/fonts/fraunces-variable-latin.woff2" as="font" type="font/woff2" crossorigin>\n'
        '  <link rel="preload" href="assets/fonts/plus-jakarta-sans-variable-latin.woff2" as="font" type="font/woff2" crossorigin>',
    )
    if 'assets/css/premium.css' not in text:
        text = text.replace(
            '<link rel="stylesheet" href="assets/css/pages.css">',
            '<link rel="stylesheet" href="assets/css/pages.css">\n'
            '  <link rel="stylesheet" href="assets/css/premium.css">\n'
            '  <link rel="stylesheet" href="assets/css/site.css">',
        )
    text = text.replace(
        "<script>document.documentElement.classList.add('js');</script>",
        SEASON_SCRIPT,
    )
    return text


def main() -> None:
    for name in LEGACY:
        path = SITE / name
        text = path.read_text(encoding="utf-8")
        text = add_head(text)
        active = ACTIVE.get(name, "")

        # Replace the old header + mobile drawer with the national shell.
        text = re.sub(
            r'<header class="site-header".*?(?=<main id="main">)',
            header(active) + "\n\n  ",
            text,
            count=1,
            flags=re.S,
        )

        # Replace the old footer.
        text = re.sub(
            r'<footer class="site-footer">.*?</footer>',
            footer(),
            text,
            count=1,
            flags=re.S,
        )

        # Strip old script tags, then add the current bundle at the very end.
        text = re.sub(r'\n\s*<script src="assets/(?:vendor|js)/[^"]+"></script>', "", text)
        text = text.replace("</body>", scripts() + "\n</body>")

        # National-scale stats and current edition labels.
        text = text.replace(
            '<span class="stat__num">48</span><span class="stat__label">Places mapped</span>',
            '<span class="stat__num">209</span><span class="stat__label">Places mapped</span>',
        )
        text = text.replace(
            '<span class="stat__num">3</span><span class="stat__label">Cities covered</span>',
            '<span class="stat__num">9</span><span class="stat__label">Regions covered</span>',
        )
        text = text.replace("Three digital routes · Spring 2026", "Three digital routes · 2026/27 edition")
        text = text.replace("Spring 2026 edition", "2026/27 edition")
        text = text.replace(
            "Fifteen spots, three cities, and a better sense of what each route feels like.",
            "Twenty-four stops, three cities, and a better sense of what each route feels like.",
        )
        path.write_text(text, encoding="utf-8")
        print("updated", name)


if __name__ == "__main__":
    main()
