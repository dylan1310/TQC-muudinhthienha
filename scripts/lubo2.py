import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import re,html,json,glob
T=lambda s:html.unescape(re.sub(r'<!-- -->','',re.sub(r'<[^>]+>','',s))).strip()
out=[]
for f in sorted(glob.glob(f'{WORK}/dl/lubo2/S*_*.html')):
    t=open(f,encoding='utf-8').read()
    for c in t.split('<li class="card p-4">')[1:]:
        m=re.search(r'lineups/(LU-\d+)">(.*?)</a>',c)
        if not m: continue
        head=c[:c.find('<div class="mt-3">')]
        chips=[T(x) for x in re.findall(r'<span class="chip[^"]*">(.*?)</span>',head)]
        heroes=[]
        for hl in re.findall(r'<li class="flex gap-3 rounded-md(.*?)</ul>',c,re.S):
            n=re.search(r'/heroes/[^"]*">(.*?)</a>',hl)
            sk=[T(x) for x in re.findall(r'/skills/[^"]*">(.*?)</a>',hl)]
            if n: heroes.append(dict(n=T(n.group(1)),sk=sk))
        out.append(dict(id=m.group(1),chips=chips,heroes=heroes,f=f.split('/')[-1]))
print(len(out))
from collections import Counter
print(Counter(c for o in out for c in o['chips']).most_common(40))
print(Counter(len(o['heroes']) for o in out), Counter(len(h['sk']) for o in out for h in o['heroes']))
print(out[0])
json.dump(out,open(f'{WORK}/work/lubo23.json','w',encoding='utf-8'),ensure_ascii=False)
