import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import json,sys,re
sys.path.insert(0,HERE)
from tr import *
D=json.load(open(f'{SITE}/data.json'))
hz={h['zh']:h['n'] for h in D['HC'] if h.get('zh')}
sz={s['zh']:s['n'] for s in D['SC'] if s.get('zh')}
MS={'鹰视狼顾':'Ưng Thị Lang Cố','建计举人':'Kiến Kế Cử Nhân','疾恶如仇':'Tật Ác Như Cừu','睹事知机':'Đổ Sự Tri Cơ','神速奔袭':'Phi Nhanh Đột Kích','每战先登':'Mỗi Trận Tiên Đăng','红妆缭乱':'Hồng Trang Liêu Loạn','火烧连营':'Hỏa Thiêu Liên Doanh','荐计阻敌':'Tiến Kế Trở Địch','膂力过人':'Lữ Lực Quá Nhân','巧言眩惑':'Xảo Ngôn Huyễn Hoặc','纵马横枪':'Tung Mã Hoành Thương','设伏诱敌':'Thiết Phục Dụ Địch','陷阵蹈难':'Hãm Trận Đạo Nạn','威震塞外':'Uy Chấn Biên Tái','承天太平':'Thừa Thiên Thái Bình','风袭逍遥':'Phong Tập Tiêu Dao','诡道玄机':'Quỷ Đạo Huyền Cơ','不屈意志':'Bất Khuất Ý Chí','七进七出':'Bảy Vào Bảy Ra','守明却灾':'Thủ Minh Khước Tai','连环计':'Liên Hoàn Kế','交锋震威':'Giao Phong Chấn Uy','矢志不移':'Thỉ Chí Bất Di','皇思淑仁':'Hoàng Tư Thục Nhân','智令从计':'Trí Lệnh Tòng Kế'}
MB={'山林夺记':'Sơn Lâm Đoạt Ký','摄':'Nhiếp','战利':'Chiến Lợi','凝城':'Ngưng Thành','武下':'Võ (hạ)','大略':'Đại Lược','技艺':'Kỹ Nghệ','同登':'Đồng Đăng','神勇':'Thần Dũng','权略':'Quyền Lược','武上':'Võ (thượng)','楚粮':'Phần Lương','胜敌':'Thắng Địch','矗':'Súc','文稻':'Văn Thao','文韬':'Văn Thao','不屈':'Bất Khuất','胜敏':'Thắng Mẫn','奇智':'Kỳ Trí','铁骑令':'Thiết Kỵ Lệnh','守士':'Thủ Sĩ','草记':'Thảo Ký','风俗通义':'Phong Tục Thông Nghĩa','延气':'Diên Khí','论武':'Luận Võ','谋略':'Mưu Lược','疾斗':'Tật Đấu','汉女传':'Hán Nữ Truyện','神速':'Thần Tốc','劫术':'Kiếp Thuật','束伍':'Thúc Ngũ','威师':'Uy Sư','觉道':'Giác Đạo','诡道':'Quỷ Đạo','焚营':'Phần Doanh','互势':'Hỗ Thế','临峰':'Lâm Phong','简智':'Giản Trí','权势':'Quyền Thế','料敌':'Liệu Địch','敌阴':'Địch Âm','奇战':'Kỳ Chiến','焚粮':'Phần Lương','敌腹':'Địch Phúc','书佐':'Thư Tá','久时':'Cửu Thời','复汉':'Phục Hán','兵教':'Binh Giáo'}
MO={'负坚执锐':'Phụ Kiên Chấp Nhuệ','长攻兵':'Trường Cung','泡泽同心':'Bào Trạch Đồng Tâm','步步为营':'Bộ Bộ Vi Doanh','纵马驰矛':'Tung Mã Trì Mâu','陷阵摧锋':'Hãm Trận Tồi Phong','乘胜追击':'Thừa Thắng Truy Kích','乘胜谁击':'Thừa Thắng Truy Kích','乘胜超击':'Thừa Thắng Truy Kích','谋定后动':'Mưu Định Hậu Động','弦无虚发':'Huyền Vô Hư Phát','长枪拒马':'Trường Thương Cự Mã','游办有余':'Du Nhận Hữu Dư'}
FMX={'钩形阵':'Trận Hình Móc','偃月阵':'Trận Yển Nguyệt','一字阵':'Trận Hàng Ngang'}
DESC=open(f'{HERE}/s23_desc.txt',encoding='utf-8').read().strip().split('\n')
def H_(z):return H.get(z) or hz.get(z) or z
def S_(z):z=z.strip();return sz.get(z) or SK.get(z) or MS.get(z) or z
def B_(z):z=z.strip();return BK.get(z) or MB.get(z) or z
def O_(m,z):z=(z or '').strip();return m.get(z) or MO.get(z) or z
VNF={'Cơ Hình':'Cánh Cung','Hình Nia':'Cánh Cung','Cánh Cung':'Cánh Cung','Nhạn Hình':'Cánh Nhạn','Cánh Nhạn':'Cánh Nhạn','Trùy Hình':'Mũi Dùi','Mũi Dùi':'Mũi Dùi','Phương Viên':'Vuông Tròn','Vuông Tròn':'Vuông Tròn','Ngư Lân':'Vảy Cá','Vảy Cá':'Vảy Cá','Hàng Ngang':'Hàng Ngang','Nhất Tự':'Hàng Ngang','Yển Nguyệt':'Yển Nguyệt','Hình Móc':'Hình Móc'}
def fc(f):
    for k,v in VNF.items():
        if k in (f or ''): return v
    return ''
sg=json.load(open(f'{WORK}/work/sg.json'))
sel=[x for x in sg if ('2' in x['sj'] or '3' in x['sj']) and '1' not in x['sj']]
assert len(sel)==len(DESC),(len(sel),len(DESC))
NEW=[];FAC=D['FAC']
cnt={'2':0,'3':0}
for i,x in enumerate(sel):
    s=x['sj'][0];cnt[s]+=1
    hs=[]
    for w in x['wj']:
        own=[q['name'] for q in w['skills'] if q.get('req')=='own']
        must=[S_(q['name']) for q in w['skills'] if q.get('req')=='must']
        opt=[S_(q['name']) for q in w['skills'] if q.get('req') not in('own','must') and q['name'].strip()]
        n=H_(w['name']);FAC.setdefault(n,{'魏':'Ngụy','蜀':'Thục','吴':'Ngô','群':'Quần'}[w['country'][0]])
        hs.append(dict(n=n,own=S_(own[0]) if own else '',sk=must,opt=opt,books=' · '.join(B_(b) for b in w['book'] if b.strip()),troop=O_(TR,w['soldier'])+' · '+O_(SM,w.get('soldier_major','')),gear=stat(w['equipment']),pts=stat(w['major'])))
    form=FM.get(x['formation']) or FMX.get(x['formation'],x['formation'])
    NEW.append(dict(id=f'SG{s}-{cnt[s]:02d}',src='sg',name='',tier='T'+x['t'],form=form,purpose='PvP',ss=[s],heroes=hs,note=DESC[i],tv=float(x['t']),fc=fc(form)))
lu=json.load(open(f'{WORK}/work/lubo23.json'))
PUR={'PvP':'PvP','Khai hoang':'Khai hoang','Dùng chung':'Dùng chung'}
for o in lu:
    ch=o['chips'];s=next(c for c in ch if c in('S2','S3'))[1]
    form=next((c for c in ch if c.startswith('Trận ')),'')
    NEW.append(dict(id=o['id'],src='lubo',name='',tier='',form=form,purpose=next((PUR[c] for c in ch if c in PUR),''),region=next((c for c in ch if c in('Bản Trung','Bản Việt','Chưa rõ khu vực')),''),by=next((c for c in ch if c in('Người chơi','Hướng dẫn chính thức')),''),ss=[s],heroes=[dict(n=h['n'],sk=h['sk']) for h in o['heroes']],note='',tv=None,fc=fc(form)))
# tag existing as S1
for x in D['L']:
    if 'ss' not in x: x['ss']=['1']
    if x['src']=='sg' and x.get('seasons'): x['ss']=x['seasons']
D['L']=[x for x in D['L'] if not (x['id'].startswith('SG2-') or x['id'].startswith('SG3-') or (x['src']=='lubo' and x['ss']!=['1'] and x not in []))]
ids={x['id'] for x in D['L']}
D['L']+= [x for x in NEW if x['id'] not in ids]
# report unknown names
hn={h['n'] for h in D['HC']};sn={s['n'] for s in D['SC']}|{h.get('own') for h in D['HC']}
uh={h['n'] for x in NEW for h in x['heroes'] if h['n'] not in hn}
us={k for x in NEW for h in x['heroes'] for k in h['sk']+h.get('opt',[]) if k not in sn}
print('unknown heroes',uh);print('unknown skills',us)
from collections import Counter
print(len(D['L']),Counter(tuple(x['ss']) for x in D['L']))
json.dump(D,open(f'{SITE}/data.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
