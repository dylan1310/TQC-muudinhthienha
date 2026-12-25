import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import csv,json
def rows(f):
    out=[]
    for r in csv.reader(open(f'{WORK}/dl/kh/{f}.csv',encoding='utf-8')):
        r=[c.strip() for c in r if c.strip()]
        if r: out.append(r)
    return out
G={}
def steps(f):
    return [dict(stage=r[1],cond=r[2],todo=r[3],res=r[4],prio=r[6] if len(r)>6 else '') for r in rows(f) if r[0].isdigit() and len(r)>=5]
G['d1']=steps('kh_ngay1');G['d2']=steps('kh_ngay2');G['d34']=steps('kh_ngay34')
G['d2team']=[dict(time=r[1],cond=r[2],todo=r[3],res=r[4]) for r in rows('kh_doi2') if r[0].isdigit()]
R=rows('kh_mocap')
def tbl(start,stop):
    i=next(k for k,r in enumerate(R) if r[0].startswith(start));j=next((k for k,r in enumerate(R) if k>i and r[0].startswith(stop)),len(R))
    return R[i+1:j]
G['moc1']=tbl('MỐC ĐÁNH ĐẤT NGÀY 1','PHỒN VINH');G['phonvinh']=tbl('PHỒN VINH','CÁC MỐC');G['mocngay']=tbl('CÁC MỐC TIẾN ĐỘ','zzz')
G['theomua']=[r for r in rows('kh_theomua')[2:] if len(r)>=4]
T=rows('trangbi');k=next(i for i,r in enumerate(T) if r[0].startswith('S1    /'))
G['trangbi']=[r for r in T[2:k] if len(r)>=4 and not r[0].startswith('Tra cứu')]
G['dienvo']=T[k+1:]
C=rows('kh_chugiai');i=next(k for k,r in enumerate(C) if r[0]=='Tiếng Trung');j=next(k for k,r in enumerate(C) if r[0].startswith('TRANG BỊ'))
G['gloss']=C[i+1:j]
Q=rows('quocte')
i=next(k for k,r in enumerate(Q) if r[0]=='Kịch bản');j=next(k for k,r in enumerate(Q) if r[0].startswith('Chiến pháp Ảnh'))
G['qt_map']=Q[i:j];G['qt_note']=Q[j][0]
Q=Q[j:]
tt=[];cur=None
for r in Q[1:]:
    if r[0] in('Thành chính','Cận vệ'):
        cur=dict(pos=r[0],team=r[1],h=r[2:5],sk=[]);tt.append(cur)
    elif r[0].startswith('Chiến pháp') and cur: cur['sk'].append(r[2:5])
G['trthuong']=tt
json.dump(G,open(f'{WORK}/kh/guide.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print({k:len(v) for k,v in G.items()})
print(G['moc1'][:2],G['theomua'][0],G['dienvo'],G['qt_map'][0])
