import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import csv,re,json,sys
SHEETS=[('s1','S1','Cơ bản'),('s2','S2','Cơ bản'),('s3','S3','Cơ bản'),('s4w1','W1','Quốc tế S4 · Nghiệp Chú Sơn Hà'),('s5w2','W2','Quốc tế S5 · Nam Quận Phong Khởi'),('s6w3','W3','Quốc tế S6 · Hưng Hán Thảo Nghịch'),('s7w4','W4','Quốc tế S7 · Trần Thương Chi Vi'),('s4cn_hunghan','CN-S4a','Bản Trung S4 · Hưng Hán Thảo Nghịch'),('s4cn_namquan','CN-S4b','Bản Trung S4 · Nam Quận Phong Khởi'),('s5cn_nghiepchu','CN-S5','Bản Trung S5 · Nghiệp Chú Sơn Hà'),('s11','CN-S11','Bản Trung S11 · Tứ Hải Quy Tâm'),('s12','CN-S12','Bản Trung S12 · Dịch Định Giang Hoài'),('s13','CN-S13','Bản Trung S13 · Hưng Hán Thảo Nghịch'),('s15','CN-S15','Bản Trung S15 · Xích Bích Kinh Đào'),('s15dt','CN-S15b','Bản Trung S15 · Xích Bích Kinh Đào (Đồng thời)'),('s16','CN-S16','Bản Trung S16 · Vũ Hầu Di Chí'),('s17','CN-S17','Bản Trung S17 · Nhị Sĩ Tranh Công'),('s18','CN-S18','Bản Trung S18 · Càn Khôn Dịch Cảnh'),('s19','CN-S19','Bản Trung S19 · Quyết Thủy Hạ Bì'),('vn_chudu','VN-CD','Vương Nghiệp Chi Tranh · Chu Du'),('vn_toantuong','VN-TT','Vương Nghiệp Chi Tranh · Toàn Tướng')]
LABELS={'Võ tướng':'h','Trận pháp':'form','Chiến pháp 1':'s1','Chiến pháp 2':'s2','Cộng điểm':'pts','Thao lược':'bk','Binh chủng':'troop','Ghi chú':'note','Đặc tính':'trait','Ưu tiên':'prio'}
TR=re.compile(r'^(\d+)\s+\|\s+(.*?)\s*(?:\[([^\]]+)\])?\s*$')
out=[]
for f,code,label in SHEETS:
    R=list(csv.reader(open(f'{WORK}/dl/kh/{f}.csv',encoding='utf-8')))
    W=max(len(r) for r in R);R=[r+['']*(W-len(r)) for r in R]
    titles=[]
    for i,r in enumerate(R):
        for j,c in enumerate(r):
            first=c.strip().split('\n')[0].strip()
            m=TR.match(first)
            if m and len(first)<90: titles.append((i,j,m,c.strip().split('\n')[1].strip() if '\n' in c.strip() else ''))
    for (i,j,m,sub) in titles:
        t=dict(sheet=code,group=label,no=int(m.group(1)),name=m.group(2).strip(),tier=(m.group(3) or '').strip(),h=[],form='',sk=[[],[],[]],pts=[],bk=[],troop=[],note='',trait=[],prio=[],sub=sub)
        # find label column: search rows below for a label in cols j..j+1
        k=i+1
        while k<len(R) and k<i+18:
            row=R[k]
            if any(TR.match(row[x].strip().split('\n')[0].strip()) for x in range(j,min(j+5,W))): break
            lab=row[j].strip()
            key=LABELS.get(lab)
            if key:
                vals=[row[x].strip() for x in range(j+1,min(j+4,W))]
                if key=='h': t['h']=[v for v in vals if v]
                elif key=='form': t['form']=vals[0]
                elif key in('s1','s2'):
                    for a,v in enumerate(vals): t['sk'][a].append(v)
                elif key in('pts','bk','troop','trait','prio'): t[key]=vals
                else:
                    t[key]=' '.join(v for v in vals if v) or row[j+1].strip()
            k+=1
        out.append(t)
print(len(out))
from collections import Counter
print(Counter(len(t['h']) for t in out))
bad=[(t['sheet'],t['no'],t['name']) for t in out if len(t['h'])!=3]
print(bad[:20])
json.dump(out,open(f'{WORK}/kh/teams.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
