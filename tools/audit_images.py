import re, json
from pathlib import Path
root=Path('.')
files=list((root/'site').glob('*.html'))
print('html',len(files))
pat=re.compile(r'assets/img/([A-Za-z0-9_-]+)-(\d{3,4})\.jpg')
pairs={}
for f in files:
    t=f.read_text(encoding='utf-8', errors='ignore')
    for m in pat.finditer(t):
        pairs.setdefault(m.group(1),set()).add(f.name)
print('unique images',len(pairs))
for k,v in sorted(pairs.items(), key=lambda x:-len(x[1]))[:30]:
    print(len(v), k, sorted(v)[:8])
