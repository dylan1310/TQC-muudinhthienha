import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import json, re, sys, openpyxl
D=f'{WORK}/claude-tool-results/8c1312db-e24a-5cf0-9003-7f2b58d7592d/'
out={}
# ---- doc1: 20 lineups
txt=open(D+'mcp-Google_Drive-blob-1797826855661-btwuzc-53812b53.txt',encoding='utf-8-sig').read()
txt=txt.split('Đội hình 21 [T')[0]
blocks=re.split(r'\n\s*(?=1\.\d+\.\s)',txt)[1:]
doc1=[]
for b in blocks:
    # merge book lines: 《》 multi-line
    lines=[l.strip() for l in b.split('\n')]
    lines=[l for l in lines if l]
    head=lines[0]
    m=re.match(r'1\.(\d+)\.\s*(.*?)\s*\[(.*?)\]',head)
    name=m.group(2).strip(); tier=m.group(3).strip()
    rest=lines[1:]
    # books: collapse consecutive 《 lines
    merged=[]
    for l in rest:
        if l.startswith('《') and merged and merged[-1].startswith('《') and merged[-1].count('《')<3:
            merged[-1]+=' '+l
        else: merged.append(l)
    rest=merged
    i=0
    gens=rest[0:3]; form=rest[3].split(':',1)[1].strip()
    sk1=rest[4:7]; sk2=rest[7:10]; pts=rest[10:13]; books=rest[13:16]; troops=rest[16:19]; pri=rest[19:22]
    note=' '.join(rest[22:]).replace('Đánh giá:','').strip()
    cp=lambda s: re.sub(r'^Cộng điểm:\s*','',s).strip()
    doc1.append(dict(name=name,tier=tier,formation=form,heroes=[dict(name=gens[k].strip(),skills=[sk1[k],sk2[k]],points=cp(pts[k]),books=books[k],troop=troops[k],priority=pri[k].replace('Ưu Tiên:','').replace('Ưu Tiên:','').strip()) for k in range(3)],note=note))
out['doc1']=doc1
# ---- xlsx
wb=openpyxl.load_workbook(f'{WORK}/xl/a.xlsx',data_only=True)
ws=wb['Tổng Quan & Bậc Đội Hình']
over={}
for r in ws.iter_rows(min_row=4,values_only=True):
    if r[0] is None or not str(r[0]).isdigit(): continue
    over[int(r[0])]=dict(group=r[1],tier=r[2],name=r[3],formation=r[4],heroes=r[5],note=r[6])
ws=wb['Chi Tiết Từng Đội Hình']
rows=[r for r in ws.iter_rows(values_only=True)]
xl=[];cur=None
for r in rows:
    a=r[0]
    if a is None: continue
    a=str(a)
    m=re.match(r'#(\d+)\s',a)
    if m:
        n=int(m.group(1)); cur=dict(over[n]); cur['id']=n; cur['rows']={}; xl.append(cur); continue
    if cur is None: continue
    if a.startswith('Hạng Mục'):
        cur['heroNames']=[str(x) for x in r[1:4]]; continue
    if 'heroNames' in cur and r[1] is not None:
        cur['rows'][a]=[('' if x is None else str(x)) for x in r[1:4]]
    elif 'heroNames' not in cur:
        pass
out['xlsx']=xl
# ---- lubo
R={'V':'Bản Việt','T':'Bản Trung','?':'Chưa rõ'}
P={'P':'PvP','K':'Khai hoang','C':'Dùng chung'}
S={'L':'Lubo đề xuất','O':'Hướng dẫn chính thức','N':'Người chơi','X':'Xếp hạng cộng đồng'}
lu=[]
for l in open(f'{WORK}/work/lubo.txt',encoding='utf-8'):
    f=l.strip().split('|')
    hs=[]
    for h in f[6:9]:
        n,s=h.split(':',1); hs.append(dict(name=n,skills=s.split(';')))
    lu.append(dict(id=f[0],region=R[f[1]],purpose=P[f[2]],source=S[f[3]],tier=None if f[4]=='-' else f[4],formation=None if f[5]=='-' else f[5],heroes=hs))
out['lubo']=lu
json.dump(out,open(f'{WORK}/work/raw.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(doc1),len(xl),len(lu))
print(json.dumps(doc1[0],ensure_ascii=False)[:1500])
print(json.dumps(xl[16],ensure_ascii=False)[:1500])
