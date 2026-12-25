# Ghi chú dự án

## Nguồn
- Doc 1 `15giREzX8...`: 20 đội S1 (src `doc1`). Doc 2 `1kJdYYYJ...`: tier tướng, trận pháp (src `doc2`).
- Excel `10gf1N3CP...`: 25 đội + kèo đấu (src `xlsx`).
- lubo.vn/lineups?season=S1|S2|S3 (src `lubo`), catalog 111 tướng / 140 chiến pháp (HC/SC).
- sgmdtx.com/zhenfa: JSON nhúng trong chunk Next.js, tiếng Trung đã dịch (src `sg`); /wj/<tên> chỉ số tướng, /zf/<tên> mô tả chiến pháp.
- Cẩm nang Kim Hạo, Google Sheet `1op4Z6crMwNucjKk2oYS93L4JZQYp1fPyx4HEkJcBYhE` (src `kh`, 593 đội). Đọc từng tab bằng
  `https://docs.google.com/spreadsheets/d/ID/gviz/tq?tqx=out:csv&headers=0&gid=GID`.
- MDTH Wiki https://wikimdth2.netlify.app/ (src `wiki`): tỉ lệ phát động, mô tả chiến pháp, Kim Thư từng tướng.
- Bảng tổng hợp thao lược của người dùng `sources/thao_luoc.csv` (src `xlsx`, gộp từ xlsx 2 sheet): nguồn chính cho hiệu ứng thao lược. Cột: Phẩm chất, Tên Hán Việt, Tên gốc, Tướng sở hữu (chỉ Vàng, ưu tiên hơn mọi suy đoán), Nhóm, Hiệu ứng, Ghi chú. Tên tướng được quy về tên trong HC (`hname`, `HFIX` cho SP / bản Quần). Ghi chú "Thay cho X (...)" sẽ bỏ X khỏi thư viện. Khi sửa Hiệu ứng, nhớ sửa luôn hệ số mô phỏng `XM` trong `scripts/wiki_merge.py` (mod rỗng `{}` = chưa mô phỏng được).
- Bài thao lược: jiaoyimao 191904, pp.cn 470452, tieba, Xiaomi, TapTap (dùng làm nguồn phụ / `alt`).
- WEB tier (trong index.html): 52pk, Tencent News (S1), 18183 (S2 Ngô/Thục), 17173 (S2, S3).

## Quy ước dữ liệu (data.json)
- `L`: đội hình {id, src, name, tier, tv, form, fc, ss[mùa], heroes[{n, sk[], pts, books, troop, trait, prio}], note, grp, sub}.
- `fc` chỉ dùng 6 trận bản Việt: Hàng Ngang, Cánh Cung, Cánh Nhạn, Vuông Tròn, Mũi Dùi, Vảy Cá.
  Quy đổi: Hình Quạt/Cơ Hình → Cánh Cung; Hình Chóp/Trùy Hình → Mũi Dùi; Chữ Nhất/Nhất Tự → Hàng Ngang; Nhạn Hành/Nhạn Hình → Cánh Nhạn; Ngư Lân → Vảy Cá; Phương Viên → Vuông Tròn. Yển Nguyệt, Hình Móc giữ tên, không dùng để gợi ý.
- Mùa `ss`: 1/2/3, W1–W4 (quốc tế), CN-S4a…CN-S19 (bản Trung), VN-CD, VN-TT (Vương Nghiệp).
- `TL` thao lược: {n, zh, en, kind (Riêng (Kim Thư)/Thường), q, grp, eff[], alt[], stat, cond, tgt, heroes, ver, src[], ok, note, m}. `ok`=1 khi ≥2 nguồn ngoài wiki khớp. `m` = hệ số cho mô phỏng (dmg/red/rate/ph/aura/r1St/...; xem TLM trong index.html). Trùng tên thì bản Thường thắng trong TLI.
- `FAC` phe, `HC`/`SC` catalog tướng/chiến pháp, `BD` duyên, `DT` 5 đội đồng thời, `KHG` cẩm nang khai hoang.

## Logic chính (index.html)
- Tier đồng thuận: mỗi nguồn góp tier tốt nhất 1 lần cho bộ 3; trọng số SW = {doc1:1, xlsx:1, kh:1, web:0.9, sg:0.8, lubo:0.6, doc2:0.5}.
- Tier là trọng số cao nhất (yêu cầu người dùng); đội 1 = tier cao nhất.
- Kế hoạch (autoPlan): tìm bộ 5 đội không trùng tướng, ưu tiên đủ đội rồi tổng tier tốt nhất; thay tướng thiếu bằng tướng cùng phe/binh chủng (phạt 0,5 bậc).
- Chiến pháp thay thế chọn theo combo với đồng đội (bestSub, cSyn).
- localStorage: dùng chung `tqc-season`, `tqc-theme`, `tqc-view`; danh sách hồ sơ ở `tqc-profiles`; dữ liệu theo hồ sơ (kho tướng/chiến pháp, kế hoạch, khdone) ở `tqc:p:<id>:*` (key cũ `tqc-*` được chuyển vào hồ sơ đầu tiên). Link chia sẻ kho: `#p=<deflate base64url>`. Deep link: `#doi/<id>`, `#tuong/<tên>`.
- Dữ liệu: `python3 scripts/normalize.py` (chuẩn hoá tier, tách "( chọn N trong M)" ra trường `pick`, bổ sung FAC; chạy lại không đổi gì) rồi `python3 scripts/validate.py [-v]` (lỗi cứng làm CI fail; trùng đội, chiêu/tướng thiếu chỉ cảnh báo). CI Pages chạy validate trước khi deploy.
- Kiểm định mô phỏng: `node scripts/sim_corr.mjs --url http://localhost:8000/ --season 1 --n 60 --games 30 [--rows]` (mở trang với `?simcorr=1`, đấu vòng tròn các đội tier cao, in Spearman tier ↔ tỉ lệ thắng). S1 hiện ~0.25: còn yếu, chưa làm ma trận khắc chế.

- Menu **Mô phỏng** (`#mo-phong`, renderMP; tab con Đấu 2 đội / Khắc chế / Thao lược / Cách tính, lưu ở sessionStorage `tqc-mp`). Khắc chế: đội A đấu 80 đội tier cao nhất mùa, 40 trận mỗi cặp. Mô phỏng trận (tương đối): 2 đội × 300 trận × 8 hiệp. Chiến pháp đọc từ mô tả (tỉ lệ lấy từ wiki, thiếu thì 40%), sát thương `10*hệ số*sqrt(binh/1e4)*(1+(công-thủ)/150)`, chỉ số gốc + 50 điểm, không sao đỏ/trang bị. Thua khi chủ tướng hoặc cả đội hết quân. "Đánh giá thao lược" bỏ từng quyển, đo điểm thắng mất đi trước 5 đối thủ và ảnh hưởng tới số lần kích chiêu đồng đội. Cột Mô phỏng ở Khắc chế và khối "Thao lược và đánh đổi" ở phân tích đội dùng cùng engine. Chiêu "⚠ chưa đọc được" không được tính.

## Thiết kế
- Người dùng dùng chế độ tối: mọi màu qua biến `light-dark()`.
- Phong cách Tam Quốc (giấy, sơn mài, ấn 謀定). Không cuộn ngang ở 400px, nút ≥44px.
- Giao diện tiếng Việt.

## Kho mẫu (giả lập, dùng cho nút "Nạp kho mẫu")
20 tướng: Ngụy Nhạc Tiến, Chân Lạc, Tào Tháo, Điển Vi, Trương Liêu, Vương Song; Thục Bàng Thống, Từ Thứ, Mã Siêu, SP Gia Cát Lượng, Mã Vân Lộc, Khương Duy; Ngô Cam Ninh, Chu Thái; Quần Viên Thiệu, Lữ Bố, Điền Phong, Mã Đằng, Công Tôn Toản, Trần Cung. 38 chiến pháp: xem `SEEDS` trong `site/index.html`. Kho này chọn tự động để ghép đủ nhiều đội trong thư viện, không phải kho của ai.
