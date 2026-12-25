import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import json,re,csv
T=json.load(open(f'{WORK}/kh/teams.json'));D=json.load(open(f'{SITE}/data.json'))
AL={'Công Kỳ Bất Bị':'Tập Kích Bất Ngờ','Vịnh Ca Thưởng Tửu':'Uống Rượu Ca Hát','Trù Hoạch':'Bày Mưu Tính Kế','Vạn Phu Mạc Đương':'Dũng Cảm Vô Song','Thúc Thủ Vô Sách':'Bó Tay Bất Lực','Khéo Dùng Thiên Tai':'Khéo Lập Thiên Tai','Phá Quân Tập Địch':'Phá Quân Đánh Địch','Phong Quyển':'Gió Cuốn Mây Tàn','Phất Cờ Khởi Nghĩa':'Dựng Cờ Khởi Nghĩa','Kế Tập':'Mưu Đánh Kho Lương','Như Gió Xuân':'Như Tắm Gió Xuân','Kim Thành':'Kim Thành Thang Trì'}
def fixsk(v):
    v=v.replace('\n',' / ')
    parts=[p.strip() for p in re.split(r'\s*/\s*|\s*>\s*',v) if p.strip()]
    return ' / '.join(AL.get(p.rstrip('*').strip(),p) for p in parts)
FM=[('Hình Quạt','Cánh Cung'),('Hình Chóp','Mũi Dùi'),('Chữ Nhất','Hàng Ngang'),('Nhất Tự','Hàng Ngang'),('Nhạn Hành','Cánh Nhạn'),('Cánh Nhạn','Cánh Nhạn'),('Vuông Tròn','Vuông Tròn'),('Vảy Cá','Vảy Cá'),('Yển Nguyệt','Yển Nguyệt'),('Hình Móc','Hình Móc'),('Cánh Cung','Cánh Cung'),('Mũi Dùi','Mũi Dùi'),('Hàng Ngang','Hàng Ngang')]
def fc(f):
    first=re.split(r'\s*/\s*',f or '')[0]
    for a,b in FM:
        if a in first: return b
    return ''
def tv(t):
    m=re.findall(r'\d+(?:\.\d+)?',t or '')
    if not m or not (t or '').startswith('T'): return None
    v=sum(map(float,m))/len(m)
    if t.endswith('+'): v-=0.05
    if t.endswith('-'): v+=0.05
    return round(v,3)
SS={'S1':'1','S2':'2','S3':'3'}
NEW=[]
for t in T:
    code=t['sheet'];ss=SS.get(code,code)
    tier=t['tier'] if re.match(r'^T\d',t['tier'] or '') else ''
    hs=[]
    for i,n in enumerate(t['h']):
        g=lambda k:(t[k][i] if i<len(t[k]) else '').strip()
        hs.append(dict(n=n,sk=[fixsk(c[i]) for c in t['sk'] if i<len(c) and c[i].strip()],pts=g('pts'),books=' · '.join(re.findall(r'《([^》]+)》',g('bk'))) or g('bk'),troop=g('troop'),trait=g('trait'),prio=g('prio')))
    tag=t['tier'] if t['tier'] and not tier else ''
    NEW.append(dict(id=f'KH-{code}-{t["no"]:02d}',src='kh',name=t['name'],tier=tier,form=t['form'],purpose='',ss=[ss],grp=t['group'],heroes=hs,note=(('['+tag+'] ') if tag else '')+t['note'].strip(),sub=t.get('sub',''),tv=tv(tier),fc=fc(t['form'])))
D['L']=[x for x in D['L'] if x['src']!='kh']+NEW
# dong thoi
R=list(csv.reader(open(f'{WORK}/dl/kh/dongthoi.csv',encoding='utf-8')))
DT=[];cur=None
for r in R:
    r=[c.strip() for c in r]
    if len(r)<5: continue
    if r[1].startswith('Đội ') and r[0] not in('Chiến pháp 1','Chiến pháp 2'):
        plan=r[0];m=re.match(r'Đội (\d)\s*•\s*(.*)',r[1])
        if not m: continue
        if not DT or DT[-1]['plan']!=plan: DT.append(dict(plan=plan,teams=[]))
        cur=dict(form=m.group(2),fc=fc(m.group(2)),h=r[2:5],sk=[[],[],[]]);DT[-1]['teams'].append(cur)
    elif r[0] in('Chiến pháp 1','Chiến pháp 2') and cur:
        for i in range(3): cur['sk'][i].append(fixsk(r[2+i]))
D['DT']=DT
json.dump(D,open(f'{SITE}/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(len(NEW),len(DT),[len(p['teams']) for p in DT]);print(Counter(x['ss'][0] for x in NEW))
print(Counter(x['fc'] for x in NEW))
