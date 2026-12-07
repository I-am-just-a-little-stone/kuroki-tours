import re, json
from pathlib import Path
p=Path('site/assets/js/destinations.js').read_text(encoding='utf-8')
m=re.search(r'window\.KUROKI_DATA\s*=\s*(\{.*\});?\s*$', p, re.S)
data=json.loads(m.group(1))
print(data.keys())
print('regions',len(data['regions']),'destinations',len(data.get('destinations',[])))
ds=data.get('destinations',[])
from collections import Counter
print('image keys', ds[0].keys() if ds else None)
c=Counter(d.get('image') for d in ds)
print('dest image uniqueness',len(c),'of',len(ds))
print(c.most_common(20))
for d in ds[:5]: print(json.dumps(d,ensure_ascii=False)[:500])
