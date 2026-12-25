import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import json,re,sys
sys.path.insert(0,HERE)
from tr import *
import json as _j
_c=_j.load(open(f'{WORK}/work/lubo_cat.json'))
SK.update({x['zh']:x['n'] for x in _c['skills'] if x['zh']})
OWNZ={}
H.update({x['zh']:x['n'] for x in _c['heroes'] if x['zh'] and x['zh'] in H})
raw=json.load(open(f'{WORK}/work/raw.json'))
sg=json.load(open(f'{WORK}/work/sg.json'))
AL={'Lã Bố':'Lữ Bố','Chân Cơ':'Chân Lạc','Tiêu Kiều':'Tiểu Kiều'}
def hn(n):
    n=re.sub(r'\(.*?\)','',n).strip(); return AL.get(n,n)
def tv(t):
    if not t: return None
    m=re.search(r'T(\d(?:\.\d)?)',t); return float(m.group(1)) if m else None
FC=[('Cơ Hình',['Cơ Hình','Hình Nia','Cánh Cung']),('Nhạn Hình',['Nhạn Hình','Cánh Nhạn']),('Trùy Hình',['Trùy Hình','Truỳ Hình','Mũi Dùi']),('Phương Viên',['Phương Viên','Vuông Tròn']),('Phong Thi',['Phong Thi']),('Ngư Lân',['Ngư Lân','Vảy Cá']),('Nhất Tự',['Hàng Ngang','Nhất Tự'])]
def fc(f):
    if not f: return ''
    for c,al in FC:
        if any(a in f for a in al): return c
    return f
L=[]
for i,x in enumerate(raw['doc1']):
    L.append(dict(id=f'D1-{i+1:02d}',src='doc1',name=x['name'],tier=x['tier'],form=x['formation'],purpose='',
      heroes=[dict(n=hn(h['name']),sk=h['skills'],books=h['books'].replace('》 《',' · ').strip('《》'),pts=h['points'],troop=h['troop'],gear=h['priority']) for h in x['heroes']],note=x['note']))
# fix Ngũ Đại Mưu Thần row
for x in L:
    if x['name'].startswith('Ngũ Đại Mưu Thần'):
        x['name']='Ngũ Đại Mưu Thần Ở Vũ Trụ Song Song'
        for h,(p,b,g) in zip(x['heroes'],[('Cứ 1 Tốc thì 2 Thống','Thế Gia · Mưu Chiến · Hợp Mưu','Thống/Tốc'),('Cứ 1 Thống thì 1 Trí','Xuất Sư Biểu · Liệu Địch · Đoạt Kế','Trí/Thống'),('Full Trí','Phục Hán · Cơ Động · Lệ Tâm','Trí/Thống')]):
            h.update(pts=p,books=b,troop='Cung Binh',gear=g)
for x in raw['xlsx']:
    r=x['rows'];names=x['heroNames']
    hs=[]
    for k in range(3):
        g=lambda key:(r.get(key,['','',''])[k] or '').strip()
        alt=g('Chiến Pháp Thay Thế'); alt='' if alt in('—','-') else alt
        hs.append(dict(n=hn(names[k]),sk=[s for s in g('Chiến Pháp (Tactics)').split('\n') if s],alt=alt,books=' · '.join(g('Thao Lược (Art of War)').split('\n')),pts=g('Cộng Điểm Thuộc Tính'),gear=g('Thuộc Tính Trang Bị')))
    nm=re.sub(r'\s*\(.*\)\s*$','',x['name']).replace(' — Bản S1','')
    nm=re.sub(r'\s*\(.*?\)','',x['name']).split(' — ')[0].strip()
    L.append(dict(id=f'XL-{x["id"]:02d}',src='xlsx',name=nm,tier=x['tier'],form=x['formation'],group=x['group'],purpose='',heroes=hs,note=x['note']))
for x in raw['lubo']:
    L.append(dict(id=x['id'],src='lubo',name='',tier=x['tier'] or '',form=x['formation'] or '',purpose=x['purpose'],region=x['region'],by=x['source'],heroes=[dict(n=hn(h['name']),sk=h['skills']) for h in x['heroes']],note=''))
s1=[x for x in sg if '1' in x['sj']]
assert len(s1)==len(DESC)
miss=set()
def t(m,k):
    if k in m: return m[k]
    if k: miss.add(k)
    return k
FAC={}
for i,x in enumerate(s1):
    hs=[]
    for w in x['wj']:
        own=[s['name'] for s in w['skills'] if s.get('req')=='own']
        must=[t(SK,s['name']) for s in w['skills'] if s.get('req')=='must']
        opt=[t(SK,s['name']) for s in w['skills'] if s.get('req') not in('own','must') and s['name']]
        n=t(H,w['name']); FAC[n]={'魏':'Ngụy','蜀':'Thục','吴':'Ngô','群':'Quần'}[w['country']]
        hs.append(dict(n=n,own=t(SK,own[0]) if own else '',sk=must,opt=opt,books=' · '.join(t(BK,b.strip()) for b in w['book'] if b.strip()),troop=t(TR,w['soldier'])+' · '+t(SM,w.get('soldier_major','')),gear=stat(w['equipment']),pts=stat(w['major'])))
    L.append(dict(id=f'SG-{i+1:02d}',src='sg',name='',tier='T'+x['t'],form=t(FM,x['formation']),purpose='PvP',seasons=x['sj'],heroes=hs,note=DESC[i]))
print('missing',miss)
for x in L:
    x['tv']=tv(x['tier']); x['fc']=fc(x['form'])
json.dump(dict(L=L,FAC=FAC),open(f'{WORK}/work/unified.json','w',encoding='utf-8'),ensure_ascii=False)
from collections import Counter
print(len(L),Counter(x['src'] for x in L))
print(sorted(Counter(h['n'] for x in L for h in x['heroes']).items(),key=lambda a:-a[1]))
print(Counter(x['fc'] for x in L))
print(json.dumps([x for x in L if x['src']=='xlsx'][0],ensure_ascii=False))
