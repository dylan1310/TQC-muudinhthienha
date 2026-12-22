"""Fix Kim Hạo team skills in site/data.json.

khdata.py read teams.json's skill matrix as [slot][hero], but khparse.py stores
it as [hero][slot]. Rebuild each KH hero's skills from sources/parsed/teams.json,
and drop teams whose block overran into the next one (more than 2 rows per hero):
their heroes and skills belong to other teams and the raw sheet is gone.
Usage: python3 scripts/fix_kh_sk.py [input data.json]  (writes site/data.json)
"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL={'Công Kỳ Bất Bị':'Tập Kích Bất Ngờ','Vịnh Ca Thưởng Tửu':'Uống Rượu Ca Hát','Trù Hoạch':'Bày Mưu Tính Kế','Vạn Phu Mạc Đương':'Dũng Cảm Vô Song','Thúc Thủ Vô Sách':'Bó Tay Bất Lực','Khéo Dùng Thiên Tai':'Khéo Lập Thiên Tai','Phá Quân Tập Địch':'Phá Quân Đánh Địch','Phong Quyển':'Gió Cuốn Mây Tàn','Phất Cờ Khởi Nghĩa':'Dựng Cờ Khởi Nghĩa','Kế Tập':'Mưu Đánh Kho Lương','Như Gió Xuân':'Như Tắm Gió Xuân','Kim Thành':'Kim Thành Thang Trì'}
def fixsk(v):
    v=v.replace('\n',' / ')
    parts=[p.strip() for p in re.split(r'\s*/\s*|\s*>\s*',v) if p.strip()]
    return ' / '.join(AL.get(p.rstrip('*').strip(),p) for p in parts)
T=json.load(open(f'{ROOT}/sources/parsed/teams.json'))
P=f'{ROOT}/site/data.json'; D=json.load(open(sys.argv[1] if len(sys.argv)>1 else P))
byid={f'KH-{t["sheet"]}-{t["no"]:02d}':t for t in T}
bad={k for k,t in byid.items() if any(len(c)>2 for c in t['sk'])}
# Teams just before an overrun block whose heroes contradict the team name
# (checked by hand; S1-25 is a duplicate of S1-01).
bad|={'KH-S1-25','KH-S1-26','KH-S1-27','KH-S3-43','KH-W4-22'}
fixed=0; L=[]
for x in D['L']:
    if x['src']!='kh': L.append(x); continue
    if x['id'] in bad: continue
    t=byid.get(x['id'])
    if t and len(t['sk'])==len(x['heroes']):
        for i,h in enumerate(x['heroes']):
            h['sk']=[fixsk(v) for v in t['sk'][i] if v.strip()]
        fixed+=1
    L.append(x)
D['L']=L
json.dump(D,open(P,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print('fixed',fixed,'dropped',sorted(bad))
