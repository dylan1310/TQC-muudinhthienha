import json,unicodedata as u
N=lambda s:u.normalize('NFC',s)
d=json.load(open('/tmp/site/data.json'))
H=set(N(x) for x in "Đại Kiều,Tiểu Kiều,Chu Du,Tôn Sách,Từ Thịnh,Hoàng Cái,Lữ Mông,Thái Sử Từ,Lưu Bị,Trương Phi,Hoàng Nguyệt Anh,Hoàng Trung,Quách Gia,Tuân Úc,Vu Cấm,Hạ Hầu Uyên,Đổng Trác,Thái Văn Cơ,Trương Lương,Nhan Lương".split(','))
S=set(N(x.strip()) for x in "Thanh Nang Cấp Cứu, Uy Danh Hiển Hách, Vạch Đường Chỉ Lối, Đánh Bất Ngờ, Trảm Tướng Đoạt Cờ, Lập Kế, Phá Trận Giải Vây, Khéo Lập Thiên Tai, Dùng Mưu Ly Gián, Phá Quân Đánh Địch,Vườn Không Nhà Trống, Phá Đê Diệt Địch, Một Kế Quyết Thắng, Uống Rượu Ca Hát, Bó Tay Bất Lực, Tập Kích Thần Tốc, Hỏa Vũ, Dựng Cờ Khởi Nghĩa, Cuồng Phong Diệt Địch, Bày Mưu Tính Kế,Không Thể Ngăn Chặn, Hết Lòng Tương Trợ, Hiền Tài Phò Tá,Thần Linh Giúp Sức, Nói Cười Diệt Địch, Dáng Vẻ Dũng Mãnh, Thu Quân Nghỉ Ngơi, Như Tắm Gió Xuân, Chiến Dưỡng Chiến,Nhìn Người Chọn Thế,Né Tránh Nhuệ Khí, Đúc Giáp Hạ Khiên, Dùng Mưu Chiến Thắng, Văn Trị Võ Công,Thiết Kỵ Càn Quét, Bắn Kích Viên Môn,Phá Đội Hình Địch, Đột Kích Giữa Trận".split(','))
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
