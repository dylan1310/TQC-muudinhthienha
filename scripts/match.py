import json,unicodedata as u
N=lambda s:u.normalize('NFC',s)
import re
d=json.load(open('site/data.json',encoding='utf8'))
_h=open('site/index.html',encoding='utf8').read()
H=set(N(x) for x in re.search(r"const SEEDH='([^']*)'",_h).group(1).split(','))
S=set(N(x) for x in re.search(r"const SEEDS='([^']*)'",_h).group(1).split(','))
print(len(H),len(S))
res=[]
for x in d['L']:
    hs=[h['n'] for h in x['heroes']]
    miss=[n for n in hs if n not in H and n!='Pháp Sư Bất Kỳ']
    if len(miss)>1: continue
    sks=[];have=0;tot=0
    for h in x['heroes']:
        for s in h.get('sk',[]):
            opts=[o.strip() for o in s.split('/')]
            tot+=1
            if any(o in S for o in opts): have+=1
            else: sks.append(s)
    res.append((len(miss),-have,x['tv'] if x['tv'] is not None else 9,x['id'],x['name'],x['tier'],hs,miss,have,tot,sks))
res.sort()
for r in res[:70]: print(r[3],r[5],r[4],r[6],'MISS',r[7],f'{r[8]}/{r[9]}','thiếu CP:',r[10])
