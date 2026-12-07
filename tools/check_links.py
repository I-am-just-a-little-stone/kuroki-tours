"""Check internal links and basic document sanity."""
from pathlib import Path
import re
import urllib.parse
from collections import Counter, defaultdict

SITE = Path(__file__).resolve().parents[1] / "site"
pages = sorted(p.name for p in SITE.glob("*.html"))
texts = {p: (SITE / p).read_text(encoding="utf-8") for p in pages}
links = Counter()
missing = defaultdict(set)
for p, t in texts.items():
    for m in re.finditer(r'href="([^"#]+)(?:#[^"]*)?"', t):
        href = m.group(1)
        if href.startswith(("http", "mailto:", "tel:", "assets/", "data:")):
            continue
        target = urllib.parse.unquote(href.split("?")[0])
        if not target:
            continue
        links[target] += 1
        if not (SITE / target).exists():
            missing[p].add(target)
print("pages", len(pages))
for p, ms in sorted(missing.items()):
    print(p, sorted(ms))
print("missing page targets", sum(len(v) for v in missing.values()))
print("most linked", links.most_common(12))
for p, t in texts.items():
    if "\ufffd" in t:
        print("replacement char in", p)
    if not re.search(r'<main\b', t):
        print("no main", p)
    if "site.js" not in t:
        print("no site.js", p)
