import re, json
from pathlib import Path
p=Path('site/assets/js/destinations.js').read_text(encoding='utf-8')
data=json.loads(re.search(r'window\.KUROKI_DATA\s*=\s*(\{.*\});?\s*$',p,re.S).group(1))
guides=[d for d in data['destinations'] if d.get('page')]
print('guides',len(guides))
from collections import defaultdict
by=defaultdict(list)
for d in guides: by[d['image']].append(d['name'])
print('unique images among guides',len(by))
for k,v in sorted(by.items(), key=lambda x:-len(x[1])):
    print(f'{k:26} {len(v):2}  '+', '.join(v))
