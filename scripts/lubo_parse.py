import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import re,html,json
T=lambda s:html.unescape(re.sub(r'<!-- -->','',re.sub(r'<[^>]+>','',s))).strip()
h=open(f'{WORK}/dl/lubo/heroes.html',encoding='utf-8').read()
heroes=[]
for li in re.findall(r'<li class="hero-card">(.*?)</li>',h,re.S):
    name=T(re.search(r'<p class="font-display leading-tight[^"]*">(.*?)</p>',li).group(1))
    zh=T(re.search(r'<span>([^<]*)</span></div></div>',li).group(1)) if re.search(r'<span>([^<]*)</span></div></div>',li) else ''
    fac=T(re.search(r'</span>(Ngụy|Thục|Ngô|Quần)</span>',li).group(1)) if re.search(r'</span>(Ngụy|Thục|Ngô|Quần)</span>',li) else ''
    tr=re.search(r'<span class="sr-only">(.*?)</span>',li); tr=T(tr.group(1)).replace(' binh','') if tr else ''
    own=re.search(r'Chiến pháp tự mang</p><p[^>]*>(.*?)<span[^>]*>(.*?)</span></p><p[^>]*>(.*?)</p>',li,re.S)
    carry=re.search(r'Hay mang</p><p[^>]*>(.*?)</p>',li)
    n=re.search(r'(\d+) đội</span>',li)
    tags=[T(x) for x in re.findall(r'<span class="chip[^"]*">(.*?)</span>',li)]
    heroes.append(dict(n=name,zh=zh,fac=fac,troop=tr,own=T(own.group(1)) if own else '',ownType=T(own.group(2)).strip('· ') if own else '',ownDesc=T(own.group(3)) if own else '',carry=T(carry.group(1)).split(' · ') if carry else [],cnt=int(n.group(1)) if n else 0))
s=open(f'{WORK}/dl/lubo/skills.html',encoding='utf-8').read()
skills=[]
for li in re.findall(r'<li>(<a[^>]*href="/games/three-kingdoms-battle-for-the-world/skills/.*?)</li>',s,re.S):
    name=T(re.search(r'<p class="font-display[^"]*"[^>]*>(.*?)</p>',li).group(1))
    zh=re.search(r'<span>([^<]*)</span>',li); zh=T(zh.group(1)) if zh else ''
    chips=[T(x) for x in re.findall(r'<span class="chip[^"]*">(.*?)</span>',li)]
    desc=re.search(r'<p class="mt-2 line-clamp-2[^"]*">(.*?)</p>',li,re.S)
    n=re.search(r'(\d+) đội đang dùng',li)
    q=next((c for c in chips if c in('Cam','Tím','Lam')),'')
    ty=next((c for c in chips if c in('Chủ động','Bị động','Chỉ huy','Truy kích')),'')
    sp=[c for c in chips if c in('Binh đao','Mưu lược','Hỗ trợ','Phòng ngự','Trị liệu','Văn võ')]
    skills.append(dict(n=name,zh=zh,q=q,t=ty,sp=sp,vn='Bản Việt S1' in chips,tr='tên dịch' in li,d=T(desc.group(1)) if desc else '',cnt=int(n.group(1)) if n else 0))
print(len(heroes),len(skills))
print(heroes[0]);print(skills[0]);print(sum(x['vn'] for x in skills))
from collections import Counter
print(Counter(x['fac'] for x in heroes),Counter(x['troop'] for x in heroes))
json.dump(dict(heroes=heroes,skills=skills),open(f'{WORK}/work/lubo_cat.json','w',encoding='utf-8'),ensure_ascii=False)
