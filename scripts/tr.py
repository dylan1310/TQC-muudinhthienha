H=dict(zip("刘备 张飞 黄忠 关羽 周仓 关平 诸葛亮 曹操 典韦 甄洛 邓艾 许褚 夏侯惇 张郃 郭嘉 曹仁 徐晃 程昱 于禁 周瑜 小乔 孙权 大乔 黄盖 孙坚 孙策 鲁肃 太史慈 程普 甘宁 吕蒙 徐盛 孙尚香 张梁 张宝 张角 董卓 袁绍 李儒 蔡文姬 貂蝉 吕布 华佗 邹氏 黄月英 徐庶".split(),
"Lưu Bị|Trương Phi|Hoàng Trung|Quan Vũ|Chu Thương|Quan Bình|Gia Cát Lượng|Tào Tháo|Điển Vi|Chân Lạc|Đặng Ngải|Hứa Chử|Hạ Hầu Đôn|Trương Cáp|Quách Gia|Tào Nhân|Từ Hoảng|Trình Dục|Vu Cấm|Chu Du|Tiểu Kiều|Tôn Quyền|Đại Kiều|Hoàng Cái|Tôn Kiên|Tôn Sách|Lỗ Túc|Thái Sử Từ|Trình Phổ|Cam Ninh|Lữ Mông|Từ Thịnh|Tôn Thượng Hương|Trương Lương|Trương Bảo|Trương Giác|Đổng Trác|Viên Thiệu|Lý Nho|Thái Văn Cơ|Điêu Thuyền|Lữ Bố|Hoa Đà|Trâu Thị|Hoàng Nguyệt Anh|Từ Thứ".split('|')))
SK={}
for line in """避其锐气 Né Tránh Nhuệ Khí|无难之志 Chí Lớn Vượt Khó|铸甲销戈 Đúc Giáp Hạ Khiên|咏歌尝酒 Uống Rượu Ca Hát|青囊急救 Thanh Nang Cấp Cứu|清风驱疾 Gió Lành Trừ Bệnh|轻装驰援 Khinh Trang Chi Viện|攻其不备 Tập Kích Bất Ngờ|出其不意 Đánh Bất Ngờ|威名显赫 Uy Danh Hiển Hách|斩将夺旗 Trảm Tướng Đoạt Cờ|战八方 Bát Chiến|揭竿而起 Dựng Cờ Khởi Nghĩa|兵贵神速 Binh Quý Thần Tốc|锐不可当 Không Thể Ngăn Chặn|乘虚而入 Thừa Cơ Xâm Nhập|铁骑横冲 Thiết Kỵ Càn Quét|横扫千军 Quét Sạch Quân Thù|夜袭 Tập Kích Đêm|蓄势待发 Dồn Sức Chờ|水淹七军 Nước Dìm Bảy Quân|势如破竹 Thế Chẻ Tre|如有神助 Thần Linh Giúp Sức|疾行侧击 Tập Kích Thần Tốc|伏兵四起 Phục Binh Tứ Bề|横征暴敛 Bóc Lột Tàn Nhẫn|忘私相助 Hết Lòng Tương Trợ|坚如磐石 Vững Như Bàn Thạch|计袭粮仓 Mưu Đánh Kho Lương|狂风大作 Cuồng Phong Nổi Lên|王佐之才 Hiền Tài Phò Tá|上兵伐谋 Dùng Mưu Chiến Thắng|烈火焚营 Lửa Rực Đốt Doanh|筹划良策 Lập Kế|披坚执锐 Mặc Giáp Cầm Binh|舍生取义 Xả Thân Vì Nghĩa|万夫莫当 Dũng Cảm Vô Song|勇冠三军 Dũng Quán Tam Quân|强袭 Cường Tập|坚壁清野 Vườn Không Nhà Trống|临危勇烈 Lâm Nguy Dũng Liệt|洞若观火 Quan Sát Tinh Tường|百战不殆 Bách Chiến Bất Bại|断敌粮道 Chặn Đường Lương Địch|运筹帷幄 Vận Trù Duy Ác|临阵突袭 Đột Kích Giữa Trận|固若金汤 Cố Nhược Kim Thang|屈人之兵 Khuất Phục Quân Thù|任人择势 Nhìn Người Chọn Thế|奇门遁甲 Kỳ Môn Độn Giáp|料事如神 Liệu Sự Như Thần|一计决胜 Một Kế Quyết Thắng|决水破敌 Phá Đê Diệt Địch|以静制动 Lấy Tĩnh Chế Động|破阵驰围 Phá Trận Giải Vây|破军袭敌 Phá Quân Đánh Địch|三军夺气 Tam Quân Đoạt Khí|束手无策 Bó Tay Bất Lực|胜敌益强 Thắng Địch Ích Cường|指点乾坤 Vạch Đường Chỉ Lối|计逐穷寇 Đuổi Giặc Cùng Đường|谈笑诛心 Nói Cười Diệt Địch|上智为间 Dùng Mưu Ly Gián|如沐春风 Như Tắm Gió Xuân|骁勇之姿 Dáng Vẻ Dũng Mãnh|五雷轰顶 Sét Đánh Trên Đầu|文治武功 Văn Trị Võ Công|文武双全 Văn Võ Song Toàn|辕门射戟 Bắn Kích Viên Môn|奇正相生 Kỳ Chính Tương Sinh|知人善任 Tri Nhân Thiện Nhiệm|携民渡江 Huề Dân Độ Giang|万人之敌 Vạn Nhân Chi Địch|定军扬威 Định Quân Dương Uy|威震华夏 Uy Chấn Hoa Hạ|忠烈勇武 Trung Liệt Dũng Vũ|龙吟四海 Long Ngâm Tứ Hải|草船借箭 Thảo Thuyền Tá Tiễn|乱世奸雄 Loạn Thế Gian Hùng|古之恶来 Cổ Chi Ác Lai|流风回雪 Lưu Phong Hồi Tuyết|屯田令 Đồn Điền Lệnh|裸衣血战 Lõa Y Huyết Chiến|刚烈 Cương Liệt|大破街亭 Đại Phá Nhai Đình|算无遗策 Toán Vô Di Sách|固镇襄樊 Cố Trấn Tương Phàn|长驱直入 Trường Khu Trực Nhập|勇冠贲育 Dũng Quán Bôn Dục|持军毅重 Trì Quân Nghị Trọng|临机制胜 Lâm Cơ Chế Thắng|天香 Thiên Hương|虎踞江东 Hổ Cứ Giang Đông|国色 Quốc Sắc|苦肉计 Khổ Nhục Kế|武烈破虏 Vũ Liệt Phá Lỗ|制霸江东 Chế Bá Giang Đông|划湘分荆 Hoạch Tương Phân Kinh|弦无虚发 Huyền Vô Hư Phát|兴王定霸 Hưng Vương Định Bá|锦帆渠魁 Cẩm Phàm Cừ Khôi|白衣渡江 Bạch Y Độ Giang|百里疑城 Bách Lý Nghi Thành|弓腰姬 Cung Yêu Cơ|妖武 Yêu Vũ|妖风大作 Yêu Phong Đại Tác|黄天当立 Hoàng Thiên Đương Lập|权倾朝野 Quyền Khuynh Triều Dã|合聚群雄 Hợp Tụ Quần Hùng|鸩饮毒弑 Trấm Ẩm Độc Thí|悲愤诗 Bi Phẫn Thi|闭月 Bế Nguyệt|骁勇无前 Kiêu Dũng Vô Tiền|麻沸散 Ma Phí Tán|顾盼生姿 Cố Phán Sinh Tư|木牛流马 Mộc Ngưu Lưu Mã|折节学问 Chiết Tiết Học Vấn""".split('|'):
    k,v=line.split(' ',1); SK[k]=v
BK={}
for line in """先勇 Tiên Dũng|折锋 Chiết Phong|励军 Lệ Quân|励君 Lệ Quân|新亭侯刀铭 Tân Đình Hầu Đao Minh|久战 Cửu Chiến|时利 Thời Lợi|弓术 Cung Thuật|慢战 Mạn Chiến|慢斗 Mạn Đấu|仁义论 Nhân Nghĩa Luận|气临 Khí Lâm|王预 Vương Dự|励心 Lệ Tâm|机动 Cơ Động|玄机 Huyền Cơ|忠烈 Trung Liệt|敌勇 Địch Dũng|龙吟 Long Ngâm|作战 Tác Chiến|胜战 Thắng Chiến|出师表 Xuất Sư Biểu|夺计 Đoạt Kế|孟德新书下 Mạnh Đức Tân Thư (hạ)|折武 Chiết Võ|集气 Tập Khí|分合 Phân Hợp|洛神赋下 Lạc Thần Phú (hạ)|临锋 Lâm Phong|威帅 Uy Soái|济河论 Tế Hà Luận|避险 Tị Hiểm|征南卷宗 Chinh Nam Quyển Tông|突斗 Đột Đấu|威慑 Uy Nhiếp|威摄 Uy Nhiếp|敌武 Địch Võ|守土 Thủ Thổ|合谋 Hợp Mưu|机变 Cơ Biến|鬼谋 Quỷ Mưu|孟德新书上 Mạnh Đức Tân Thư (thượng)|十胜论 Thập Thắng Luận|洛神赋上 Lạc Thần Phú (thượng)|守道 Thủ Đạo|兵令 Binh Lệnh|破军 Phá Quân|智勇 Trí Dũng|持军 Trì Quân|火计 Hỏa Kế|公瑾信 Công Cẩn Tín|先机 Tiên Cơ|坚决 Kiên Quyết|武烈 Võ Liệt|练土 Luyện Sĩ|练士 Luyện Sĩ|后主 Hậu Chủ|霸王传 Bá Vương Truyện|治国论 Trị Quốc Luận|相思文赋 Tương Tư Văn Phú|蓄力 Súc Lực|利时 Thời Lợi|虎臣 Hổ Thần|山林夺计 Sơn Lâm Đoạt Kế|无惧 Vô Cụ|劝学 Khuyến Học|王道 Vương Đạo|疑城 Nghi Thành|武女传 Võ Nữ Truyện|突战 Đột Chiến|太平道法 Thái Bình Đạo Pháp|受势 Thụ Thế|底护 Để Hộ|文武 Văn Võ|兼姿 Kiêm Tư|胡箭十八拍 Hồ Già Thập Bát Phách|援道 Viện Đạo|祸水 Họa Thủy|叫阵 Khiếu Trận|青囊经 Thanh Nang Kinh|世俗 Thế Tục|无双 Vô Song|相怜 Tương Liên|束武 Thúc Võ|机关术 Cơ Quan Thuật|世家 Thế Gia|仗剑行 Trượng Kiếm Hành""".split('|'):
    k,v=line.split(' ',1); BK[k]=v
TR={'重盾兵':'Trọng Thuẫn','长抢兵':'Trường Thương','长枪兵':'Trường Thương','弩兵':'Nỏ Binh','轻骑兵':'Khinh Kỵ','重骑兵':'Trọng Kỵ','长弓兵':'Trường Cung','矛兵':'Mâu Binh','剑盾兵':'Kiếm Thuẫn','小盾兵':'Tiểu Thuẫn'}
SM=dict(x.split(' ',1) for x in "以逸待劳 Dĩ Dật Đãi Lao|愈战愈勇 Dũ Chiến Dũ Dũng|釜底抽薪 Phủ Để Trừu Tân|金底抽薪 Phủ Để Trừu Tân|骁勇善战 Kiêu Dũng Thiện Chiến|铁马金戈 Thiết Mã Kim Qua|密雨箭岚 Mật Vũ Tiễn Lam|屹然不动 Ngật Nhiên Bất Động|兵锋益锐 Binh Phong Ích Nhuệ|袍泽同心 Bào Trạch Đồng Tâm|坚定不移 Kiên Định Bất Di|破敌制胜 Phá Địch Chế Thắng|百战百胜 Bách Chiến Bách Thắng|远攻近守 Viễn Công Cận Thủ|铁壁如山 Thiết Bích Như Sơn|游刃有余 Du Nhận Hữu Dư".split('|'))
FM={'箕形阵':'Trận Cơ Hình','锥形阵':'Trận Trùy Hình','雁形阵':'Trận Nhạn Hình','方圆阵':'Trận Phương Viên','鱼鳞阵':'Trận Ngư Lân','箕形阵/方圆阵':'Trận Cơ Hình / Phương Viên','箕形阵或锥形阵':'Trận Cơ Hình hoặc Trùy Hình'}
def stat(s):
    m={'智':'Trí','武':'Võ','统':'Thống','先':'Tốc','速':'Tốc','主':'Chủ ','一':'Nhất ','全':'Full ',' ':' / '}
    o=''.join(m.get(c,c) for c in s.strip())
    return ' '.join(o.split()).replace('Trí Thống','Trí/Thống').replace('Võ Tốc','Võ/Tốc').replace('Võ Thống','Võ/Thống').replace('Thống Tốc','Thống/Tốc').replace('Trí Tốc','Trí/Tốc').replace('Võ Trí','Võ/Trí')
DESC=["Đào Viên Cung bản liên kích, đánh nhau giỏi, bộc phát rất cao, khá sợ đội tước vũ khí của Lỗ Túc",
"Đào Viên truyền thống, đội lâu năm, cân bằng mọi mặt, khai hoang lẫn PK đều tốt",
"Đội cha con Quan Vũ, đội quá độ, dùng để khai hoang",
"Biến thể Đào Viên, nâng trần sát thương, bớt một chút hiệu ứng bất lợi",
"Đội Điển Vi tốc công, nhờ miễn khống của Xả Thân Vì Nghĩa để hạ gục đối thủ nhanh",
"Đội Điển Vi đỉnh, đánh được phần lớn đội hình, khá sợ đội tước vũ khí của Lỗ Túc",
"Hổ Vệ truyền thống, hơi thiếu độ trâu và hồi máu",
"Hệ Đôn–Đặng Ngải, phối Trương Cáp phá giáp rất tốt, khắc chế đội liên kích",
"Ngụy trí thiên tai truyền thống, Tân Thư của Quách Gia bị giảm nên yếu đi",
"Đội 'hạt nhân' Từ Hoảng, PK giỏi, khai hoang hơi vất",
"Ngụy trí bình thường, chơi được, bản hoàn chỉnh phải chờ Giả Hủ",
"Đội duyên Ngũ Tử Lương Tướng, khống chế tốt, khắc chế đội đánh thường",
"Đội duyên Từ Hoảng, khai hoang mạnh, PK cần ra tay trước",
"Tào Tháo song phong, khai hoang tốt, PK phụ thuộc Từ Hoảng",
"Đội kích hoạt Tiểu Kiều, khống chế toàn diện, ra chiêu ổn định, sát thương khá",
"Đại Tiểu Chu, sát thương ổn định, đủ khống chế, PK và khai hoang đều tốt",
"Chu–Đại–Hoàng, lối mượn đao Chu Du, thêm Đại Kiều sát thương cao hơn",
"Tam Tôn truyền thống, khai hoang và PK đều có độ mạnh nhất định",
"Đội tước vũ khí Lỗ Túc, đánh đội truy kích hiệu quả",
"Cả đội đều có duyên, tứ vi tốt, ngang cơ Đào Viên",
"Đội Chu Du 'đô đốc', khắc chế mọi lối truy kích, ra chiêu ổn định",
"Đội Cam Ninh sát thương 2 loại, sách vàng kích hoạt Đuổi Giặc rồi đánh thường + truy kích, ăn trọn chiến pháp Trình Phổ",
"Bản nâng cấp Tôn–Đại–Sách, khai hoang ổn, PK vẫn cần Từ Thịnh",
"Đội 'đô đốc' truyền thống, khắc chế truy kích nhưng thiếu phòng thủ và hồi máu",
"Đội Chu Du tiêu chuẩn, Hoàng Cái sát thương rất cao, Tiểu Kiều mang chiến pháp phòng thủ",
"Dễ thành hình, đội Tôn Thượng Hương tiêu chuẩn, PK có sức",
"Đội Thượng Hương đỉnh cấu hình, hơi sợ chống đỡ và tước vũ khí, bộc phát rất cao",
"Dễ thành hình, hợp người mới, độ mạnh tạm",
"Tam Bảo tiêu chuẩn, khá nhân phẩm và số sao đỏ, trần và sàn đều cao",
"Đổng Trác văn võ, tạm mạnh, khai hoang tốt, PK thiếu bộc phát và khống chế",
"Đổng Trác văn võ, tạm mạnh, PK thiếu bộc phát và khống chế",
"Đội Lữ Bố tiêu chuẩn, tạm mạnh, cần cho Lữ Bố trạng thái tỉnh táo",
"Lữ Bố phản kích bản thấp, Trâu Thị thay Tào Tháo, sát thương tốt, Lữ Bố hạ người trong 3 hiệp",
"Đổng Trác văn võ, Hoa Đà cho tỉnh táo, rất khắc chế đội Chu Du",
"Đại–Hoàng–Lượng: Khổ Nhục Kế cho Gia Cát Lượng gây sát thương, phối Nói Cười Diệt Địch là full sát thương từ đầu",
"Lữ Bố phản kích bản cao, sách vàng Tào Tháo tăng tỉ lệ phản kích, hạ người trong 3 hiệp",
"Quách Gia 'pháo đài', tỉ lệ phát động rất cao, rất khắc chế đội đánh thường, thiếu phòng thủ",
"Quan Vũ song giảm thương, bảo đảm Quan Vũ khởi động trong 3 hiệp đầu",
"Đội Điển Vi tốc công, nhờ miễn khống của Xả Thân Vì Nghĩa để hạ gục đối thủ nhanh",
"Từ Thứ văn võ phối Tào Tháo, toàn 'quái chỉ số', khá mạnh",
"Biến thể Chân–Hương, có bộc phát và hồi máu, không ngán đội chính meta",
"Đội Thượng Hương lâu năm, bộc phát rất tốt, hiện vẫn ổn",
"Từ Thứ văn võ phối Chân Lạc bộc phát tốt, sách vàng Chân Lạc chọn hoặc không",
"Dễ thành hình, đội Tôn Thượng Hương tiêu chuẩn, PK có sức",
"Dễ thành hình, đội Từ–Đại–Hoàng, PK có sức",
"Hệ Trương Phi–Hoàng Trung, sát thương khá, chủ yếu dùng PK",
"Hệ Đôn–Đặng Ngải, ghép được bất kỳ tướng chủ lực, khá mạnh",
"Hệ Đại Kiều, sát thương khá, có bộc phát có duy trì",
"Hệ Đại Kiều–Hoàng Trung, sát thương khá, có bộc phát có duy trì"]
