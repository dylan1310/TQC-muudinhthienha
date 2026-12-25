import os as _os;HERE=_os.path.dirname(_os.path.abspath(__file__));SITE=_os.path.join(HERE,'..','site');WORK=_os.environ.get('TQC_WORK','/tmp')  # repo-relative site, scratch dir from $TQC_WORK
import json,re,collections,unicodedata
P=f'{SITE}/data.json'
d=json.load(open(P,encoding='utf-8'))
N=lambda s:unicodedata.normalize('NFC',s)
FIXZH={'Trương Giác':'张角','Pháp Chính':'法正','Tôn Kiên':'孙坚','Đổng Trác':'董卓','Trương Bảo':'张宝','Trương Lương':'张梁'}
for h in d['HC']:
    if not h['zh'] and h['n'] in FIXZH:h['zh']=FIXZH[h['n']]
zh={h['zh']:h['n'] for h in d['HC'] if h['zh']}
zh.update({'严颜':'Nghiêm Nhan','凌统':'Lăng Thống','吕玲绮':'Lữ Linh Khởi','吴国太':'Ngô Quốc Thái','周瑜2':'Chu Du (SP)','孙坚2':'Tôn Kiên (SP)','张昭':'Trương Chiêu','张曼成':'Trương Mạn Thành','张辽2':'Trương Liêu (SP)','曹真':'Tào Chân','沙摩柯':'Sa Ma Kha','潘璋':'Phan Chương','皇甫嵩2':'Hoàng Phủ Tung (SP)','董袭':'Đổng Tập','蒋钦':'Tưởng Khâm','蒋钦2':'Tưởng Khâm (SP)','诸葛亮2':'Gia Cát Lượng (SP)','陈武':'Trần Vũ','高顺':'Cao Thuận','黃忠':'Hoàng Trung','曹洪':'Tào Hồng','王平':'Vương Bình'})
W={w['name']:w for w in json.load(open(f'{WORK}/work/sgwj.json',encoding='utf-8'))}
ROLE={'兵刃':'Binh đao','谋略':'Mưu lược','辅助':'Phụ trợ','防御':'Phòng ngự','追击':'Truy kích','文武':'Văn võ (cả hai hệ)','治疗':'Hồi binh','前排':'Hàng trước','反击':'Phản kích','增伤':'Tăng sát thương','谋略追击':'Truy kích mưu lược','专属辅助':'Phụ trợ chuyên biệt'}
def roles(tags):
    out=[];tier=None
    for t in tags:
        m=re.match(r'(T\d)(.*)',t)
        if m:
            tier=tier or m.group(1);t=m.group(2)
        if t and ROLE.get(t) and ROLE[t] not in out:out.append(ROLE[t])
    return tier,out
# own skill fixes (dịch từ sgmdtx)
OWNFIX={
 'Đổng Trác':('Quyền Khuynh Triều Dã','Chỉ huy','Mỗi hiệp khi hành động, đoạt 10–20 Thống Lĩnh của toàn bộ tướng hai phe, rồi gây 30–60% sát thương binh đao và mưu lược lên toàn địch (thêm theo Thống Lĩnh). Thống Lĩnh đoạt được trả lại cuối hiệp; hiệu quả đoạt giảm 10% mỗi hiệp.'),
 'Trương Lương':('Yêu Võ','Chủ động','Tỉ lệ 65%. Tự tăng 12,5–25% Đảo Qua và Né Tránh trong 2 hiệp, rồi gây 110–220% sát thương binh đao lên hai địch ngẫu nhiên và đặt Yêu Thuật 2 hiệp.'),
 'Vu Cấm':('Trì Quân Nghị Trọng','Bị động','Tự tăng 15–30 Thống Lĩnh. Mỗi hiệp, lần đầu nhận sát thương thì khiến hai địch ngẫu nhiên nhận thêm 4–8% sát thương (theo Thống Lĩnh) và có 30–60% xác suất Tước Vũ Khí kẻ tấn công trong 2 hiệp.'),
}
# book aggregation
BN={'Giữ Đất':'Thủ Thổ','Thư Công Cẩn':'Công Cẩn Tín','Tân Đình Hầu':'Tân Đình Hầu Đao Minh','Chuẩn Bị Chiến':'Bị Chiến','Tế Hà':'Tế Hà Luận','Nhân Nghĩa':'Nhân Nghĩa Luận'}
def books(s):
    s=s.replace('Vàng:','').replace('\n',' · ')
    return [BN.get(b.strip(),b.strip()) for b in s.split('·') if b.strip()]
agg=collections.defaultdict(lambda:{'set':collections.Counter(),'one':collections.Counter(),'pts':collections.Counter(),'gear':collections.Counter()})
for x in d['L']:
    for h in x['heroes']:
        a=agg[h['n']]
        if h.get('books'):
            b=books(h['books']);a['set'][' · '.join(b)]+=1
            for y in b:a['one'][y]+=1
        if h.get('pts'):a['pts'][h['pts'].strip()]+=1
        if h.get('gear'):a['gear'][h['gear'].strip()]+=1
GOLD={ # tóm tắt từ wap.pp.cn/news/470452.html (dịch, diễn đạt lại)
 'Lưu Bị':[('Quốc Chí Hán Thư','Nếu đội chưa kích hoạt thưởng phe Thục thì kích hoạt/tăng thưởng phe Thục'),('Nhân Nghĩa Luận','Tăng lượng hồi binh mà các tướng có duyên trong đội nhận được')],
 'Quan Vũ':[('Vương Dự','Sau khi nhận sát thương mưu lược có xác suất tăng tỉ lệ chủ động'),('Thủy Sư','Đánh binh đao có xác suất đặt Lũ Lụt')],
 'Trương Phi':[('Tân Đình Hầu Đao Minh','Địch Lại Vạn Người phát động 100% nhưng Kinh Sợ và sát thương binh đao yếu đi'),('Thích Binh','Địch Lại Vạn Người cần thêm 1 hiệp chuẩn bị nhưng sát thương và hiệu ứng uy hiếp mạnh hơn')],
 'Triệu Vân':[('Thần Dũng','Tăng Né Tránh và Đảo Qua'),('Long Đảm','Tăng sát thương khi Né Tránh của bản thân thấp')],
 'Mã Siêu':[('Kỵ Thuật','Tăng sát thương Hội Tâm và truy kích, mỗi hiệp 1 lần'),('Thiết Kỵ Lệnh','Tăng tỉ lệ chiến pháp ở hiệp lẻ')],
 'Tào Tháo':[('Mạnh Đức Tân Thư (thượng)','Tăng sát thương chiến pháp chủ động'),('Mạnh Đức Tân Thư (hạ)','Tăng Phản Kích cho đồng minh Thống cao nhất và sát thương đánh thường cho đồng minh Võ cao nhất')],
 'Tư Mã Ý':[('Đại Lược','Giảm thưởng phe của cả hai bên')],
 'Tuân Du':[('Kỳ Sách','Tăng tỉ lệ phát động, ưu tiên hiệu ứng khống chế')],
 'Giả Hủ':[('Quỷ Đạo','Đầu hiệp 3 đặt Hỗn Loạn lên một địch ngẫu nhiên')],
 'Quách Gia':[('Thập Thắng Luận','Sau khi nhận buff hoặc debuff có xác suất xoá 1 hiệu ứng bất lợi ngẫu nhiên')],
 'Tuân Úc':[('Phục Hán','Tăng tỉ lệ mưu lược cho cả đội')],
 'Điển Vi':[('Ngự Chiến','Tăng Phá Giáp và sát thương Phản Kích'),('Chiết Võ','Tăng Võ Lực và sát thương Phản Kích')],
 'Hứa Chử':[('Chiến Thư','Tăng Hội Tâm 3 hiệp đầu'),('Chinh Nam Quyển Tông','Tăng tỉ lệ và sát thương truy kích')],
 'Tôn Kiên':[('Võ Liệt','Sát thương chiến pháp binh đao tăng theo Thống Lĩnh của bản thân')],
 'Tôn Quyền':[('Đông Quan Hán Ký','Tăng sát thương nếu là tướng Võ cao nhất đội'),('Hậu Chủ','Tăng sát thương nếu là tướng Trí cao nhất đội')],
 'Tôn Sách':[('Bá Vương Truyện','Hiệp lẻ, sau khi phát động chủ động thì xoá 1 hiệu ứng bất lợi ngẫu nhiên'),('Vô Cụ','Hiệp lẻ có xác suất đặt Sợ Hãi lên một địch ngẫu nhiên')],
 'Tôn Thượng Hương':[('Võ Nữ Truyện','Tăng Liên Kích')],
 'Tiểu Kiều':[('Quan Văn','Tướng nữ gây thêm sát thương mưu lược sau lần hồi binh đầu mỗi hiệp'),('Công Cẩn Tín','Tăng tỉ lệ phát động nhưng giảm hồi binh và hiệu ứng Suy Yếu')],
 'Đại Kiều':[('Tương Tư Văn Phú','Hiệu ứng bất lợi từ chiến pháp của bản thân đánh lên toàn địch, nhưng lượng hồi giảm')],
 'Đổng Trác':[('Vương Thần','Tăng Thống Lĩnh; tự mang có thể đoạt từ địch hoặc đồng minh Thống cao nhất')],
 'Lý Nho':[('Tí Hộ','Vào trận có 2 lớp Chống Đỡ và tăng Thống Lĩnh')],
 'Lữ Bố':[('Khiếu Trận','Hiệp 2 đấu tay đôi với địch Võ cao nhất'),('Vô Song','Tăng Phản Kích'),('Huyết Thư','Đổi một phần Thống Lĩnh thành Võ Lực')],
 'Điêu Thuyền':[('Tương Liên','Cuối hiệp tăng Phá Giáp cho đồng minh Võ cao nhất'),('Họa Thủy','Giảm sát thương chuẩn từ chiến pháp của bản thân, tăng Liên Kích cho đồng minh Võ cao nhất')],
}
for h in d['HC']:
    w=W.get(h['zh'],{})
    if w:
        h['st']=[int(w.get(k) or 0) for k in ('wl','zl','ts','xg')]
        h['tier'],h['role']=roles(w.get('tags',[]))
    if h['n'] in OWNFIX:
        o=OWNFIX[h['n']];h['own'],h['ownType'],h['ownDesc']=o
    a=agg.get(h['n'])
    if a:
        h['bk']=[[s,c] for s,c in a['set'].most_common(3)]
        h['bk1']=[s for s,c in a['one'].most_common(6)]
        h['pt']=[s for s,c in a['pts'].most_common(2)]
        h['gr']=[s for s,c in a['gear'].most_common(2)]
    if h['n'] in GOLD:h['gold']=GOLD[h['n']]
# bonds
BT={
'黄巾起义':('Khăn Vàng Khởi Nghĩa','2 hiệp đầu, tướng có duyên tăng 8% tỉ lệ phát động chủ động'),
'道法自然':('Đạo Pháp Tự Nhiên','3 hiệp đầu, khi phát động chiến pháp cần chuẩn bị có 20% bỏ qua 1 hiệp chuẩn bị'),
'锋矢陷阵':('Phong Thỉ Hãm Trận','Tăng 5% sát thương binh đao'),
'五子良将':('Ngũ Tử Lương Tướng','Tăng 6% Phá Giáp'),
'河北庭将':('Hà Bắc Đình Tướng','Tăng 20 Võ Lực'),
'西蜀之智':('Tây Thục Chi Trí','Giảm 8% sát thương mưu lược phải nhận'),
'骁龙飞将':('Kiêu Long Phi Tướng','Tăng 10% Đảo Qua'),
'江表虎臣':('Giang Biểu Hổ Thần','Tăng 10 Thống Lĩnh, giảm 3% sát thương phải nhận'),
'苦肉计':('Khổ Nhục Kế','Sau lần đầu nhận sát thương từ đồng minh, giảm 12% sát thương chủ động phải nhận'),
'老当益壮':('Lão Đương Ích Tráng','Giảm 5% sát thương phải nhận'),
'西凉铁骑':('Tây Lương Thiết Kỵ','Tăng 8% sát thương truy kích'),
'西州雄骏':('Tây Châu Hùng Tuấn','Tăng 5% sát thương binh đao'),
'曹魏宗将':('Tào Ngụy Tông Tướng','Chỉ số cao nhất tăng 15 điểm'),
'顾曲唱和':('Cố Khúc Xướng Họa','Tăng 4% tỉ lệ phát động chủ động'),
'东吴大都督':('Đông Ngô Đại Đô Đốc','Nhận 8% Công Tâm'),
'国之栋梁':('Quốc Chi Đống Lương','Tăng 8% sát thương mưu lược'),
'柱石之臣':('Trụ Thạch Chi Thần','Tăng 8% sát thương lên mục tiêu đang có trạng thái bất thường'),
'懿范长存':('Ý Phạm Trường Tồn','3 hiệp đầu giảm 15% sát thương binh đao phải nhận'),
'武皇宣后':('Võ Hoàng Tuyên Hậu','3 hiệp đầu giảm 15% sát thương mưu lược phải nhận'),
'义薄云天':('Nghĩa Bạc Vân Thiên','Tăng 6% Phá Giáp'),
'志继江东':('Chí Kế Giang Đông','Tăng 7% sát thương gây ra'),
'三分天下':('Tam Phân Thiên Hạ','Giảm 6% sát thương phải nhận'),
'折冲左右':('Chiết Xung Tả Hữu','Tăng 20 Võ Lực'),
'五谋臣':('Ngũ Mưu Thần','Tăng 5% Xem Thấu, giảm 4% sát thương phải nhận'),
'汉末栋梁':('Hán Mạt Đống Lương','Giảm 5% sát thương phải nhận'),
'陈仓双壁':('Trần Thương Song Bích','4 hiệp đầu giảm 10% sát thương phải nhận'),
'士别三日':('Sĩ Biệt Tam Nhật','Đầu hiệp 3, giảm 12% sát thương chủ động phải nhận'),
'馨香俎豆':('Hinh Hương Trở Đậu','Tăng 20 Thống Lĩnh'),
'神亭酣战':('Thần Đình Hàm Chiến','Tăng 20 Võ Lực'),
'吴宫冷闭':('Ngô Cung Lãnh Bế','Tăng 20 Trí Lực'),
'共承天地':('Cộng Thừa Thiên Địa','3 hiệp đầu giảm 12% sát thương phải nhận'),
'承继太平':('Thừa Kế Thái Bình','Giảm 6% sát thương binh đao phải nhận'),
'仙人抚顶':('Tiên Nhân Phủ Đỉnh','Giảm 6% sát thương mưu lược phải nhận'),
'虎卫御侮':('Hổ Vệ Ngự Vũ','Tăng 12% sát thương đánh thường'),
'乱世红颜':('Loạn Thế Hồng Nhan','Vào trận nhận 2 lớp Chống Đỡ'),
'南疆烽沏':('Nam Cương Phong Hỏa','Coi là tộc Di; mỗi tướng tộc Di trong đội giúp cả nhóm giảm 6% sát thương phải nhận'),
'才堪相配':('Tài Kham Tương Phối','Tăng 8% lượng hồi binh nhận được'),
'五虎上将':('Ngũ Hổ Thượng Tướng','Tăng 10% tỉ lệ Hội Tâm'),
'桃园结义':('Đào Viên Kết Nghĩa','Hiệp 3, trước khi hành động tự xoá 1 trạng thái bất lợi ngẫu nhiên'),
'秋波送情':('Thu Ba Tống Tình','Giảm 12% sát thương đánh thường phải nhận'),
'汉末兴乱':('Hán Mạt Hưng Loạn','Tăng 20 Thống Lĩnh'),
'义烈同途':('Nghĩa Liệt Đồng Đồ','Khi hành động có 50% xác suất đặt Sợ Hãi lên một địch ngẫu nhiên'),
'珠联璧合':('Châu Liên Bích Hợp','Giảm 6% sát thương mưu lược phải nhận'),
'弯弓饮羽':('Loan Cung Ẩm Vũ','Tăng 8% sát thương đánh thường'),
'夺射锦袍':('Đoạt Xạ Cẩm Bào','Tăng 5% Phá Giáp'),
'三贤同殒':('Tam Hiền Đồng Vẫn','Tăng 5% Trí Lực và Võ Lực'),
'懿德芳姿':('Ý Đức Phương Tư','Khi nhận sát thương có 35% xác suất giảm 5 điểm của nguồn gây sát thương'),
'薪火相传':('Tân Hỏa Tương Truyền','Tăng 6% Trí Lực và Thống Lĩnh'),
'枭鸾同谋':('Kiêu Loan Đồng Mưu','Khi gây mưu lược có 35% nhận 1 trạng thái bố cục, mỗi hiệp 1 lần'),
'四世三公':('Tứ Thế Tam Công','Giảm 3% sát thương mưu lược và 3% binh đao phải nhận'),
'托孤辅主':('Thác Cô Phụ Chủ','Tăng 7% sát thương gây ra'),
'昭烈承嗣':('Chiêu Liệt Thừa Tự','Giảm 6% sát thương phải nhận'),
'长坂怀主':('Trường Bản Hoài Chủ','Tăng 6% Né Tránh'),
'诸葛望族':('Gia Cát Vọng Tộc','Mỗi tướng của duyên trong đội giúp cả nhóm tăng 5% Phá Giáp và Xem Thấu'),
'缘系皇思':('Duyên Hệ Hoàng Tư','Giảm 6% sát thương binh đao phải nhận'),
'乱世相依':('Loạn Thế Tương Y','Giảm 6% sát thương mưu lược phải nhận'),
'嗣业承乾':('Tự Nghiệp Thừa Càn','Tăng 20 Thống Lĩnh'),
'魏阙凝妆':('Ngụy Khuyết Ngưng Trang','Giảm 6% sát thương binh đao phải nhận'),
}
B={}
for w in W.values():
    for b in w.get('jb',[]):B[b['name']]=b
d['BD']=[{'n':BT[k][0],'d':BT[k][1],'m':[zh.get(x,x) for x in dict.fromkeys(b['member'])]} for k,b in B.items() if k in BT and b['member']]
d['BD']=[{**b,'m':[N(x) for x in dict.fromkeys(b['m'])]} for b in d['BD']]
json.dump(d,open(P,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(d['BD']),sum(1 for h in d['HC'] if h.get('st')),sum(1 for h in d['HC'] if h.get('bk')))
miss=[x for b in d['BD'] for x in b['m'] if re.search(r'[\u4e00-\u9fff]',x)];print('untranslated',miss)
