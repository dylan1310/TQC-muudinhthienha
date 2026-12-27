# Ghi chú dự án

## Nguồn
- Doc 1 `15giREzX8...`: 20 đội S1 (src `doc1`). Doc 2 `1kJdYYYJ...`: tier tướng, trận pháp (src `doc2`).
- Excel `10gf1N3CP...`: 25 đội + kèo đấu (src `xlsx`).
- lubo.vn/lineups?season=S1|S2|S3 (src `lubo`), catalog lubo 109 tướng / 140 chiến pháp; sau khi gộp nguồn data có HC 103 tướng, SC 151 chiến pháp.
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
- Kế hoạch (autoPlan): tìm bộ 5 đội không trùng tướng, ưu tiên đủ đội rồi tổng tier tốt nhất; thay tướng thiếu bằng tướng cùng phe/binh chủng (phạt 0,3 bậc).
- Chiến pháp thay thế chọn theo combo với đồng đội (bestSub, cSyn).
- localStorage: dùng chung `tqc-season`, `tqc-theme`, `tqc-view`; danh sách hồ sơ ở `tqc-profiles`; dữ liệu theo hồ sơ (kho tướng/chiến pháp, kế hoạch, khdone) ở `tqc:p:<id>:*` (key cũ `tqc-*` được chuyển vào hồ sơ đầu tiên). Link chia sẻ kho: `#p=<deflate base64url>`. Deep link: `#doi/<id>`, `#tuong/<tên>`.
- Dữ liệu: `python3 scripts/normalize.py` (chuẩn hoá tier, tách "( chọn N trong M)" ra trường `pick`, bổ sung FAC; chạy lại không đổi gì) rồi `python3 scripts/validate.py [-v]` (lỗi cứng làm CI fail; trùng đội, chiêu/tướng thiếu chỉ cảnh báo). CI Pages chạy validate trước khi deploy.
- Kiểm định mô phỏng: `node scripts/sim_corr.mjs --url http://localhost:8000/ --season 1 --n 60 --games 30 [--rows]` (mở trang với `?simcorr=1`, đấu vòng tròn các đội tier cao, in Spearman tier ↔ tỉ lệ thắng). S1 hiện ~0.25: còn yếu, chưa làm ma trận khắc chế.

- Menu **Mô phỏng** (`#mo-phong`, renderMP; tab con Đấu 2 đội / Khắc chế / Thao lược / Cách tính, lưu ở sessionStorage `tqc-mp`). Khắc chế: đội A đấu 80 đội tier cao nhất mùa, 40 trận mỗi cặp. Mô phỏng trận (tương đối): 2 đội × 300 trận × 8 hiệp. Chiến pháp đọc từ mô tả (tỉ lệ lấy từ wiki, thiếu thì 40%), sát thương `10*hệ số*sqrt(binh/1e4)*(1+(công-thủ)/150)`, chỉ số gốc + 50 điểm, không sao đỏ/trang bị. Thua khi chủ tướng hoặc cả đội hết quân. "Đánh giá thao lược" bỏ từng quyển, đo điểm thắng mất đi trước 5 đối thủ và ảnh hưởng tới số lần kích chiêu đồng đội. Cột Mô phỏng ở Khắc chế và khối "Thao lược và đánh đổi" ở phân tích đội dùng cùng engine. Chiêu "⚠ chưa đọc được" không được tính.

- Chọn hồ sơ: ngoài ô ở thanh menu, Kho (`#profBar`) và Kế hoạch (`#planProf`, bước 1 trước khi xếp) có `select[data-pfsel]` + nút "+ Thêm hồ sơ"; đổi hồ sơ gọi `profGo(id, hash hiện tại)` (reload, giữ tab).
- Hồ sơ tướng có khối **Đội hình đề xuất** (`recoHtml`): mọi bộ 3 có tướng đó ở mùa đang chọn, xếp theo tier đồng thuận (`trioTier`), rồi số nguồn, số biến thể. Không dùng kho (coi như đủ tướng, đủ chiến pháp); biến thể hiển thị là biến thể tier tốt nhất.
- Mô phỏng: đội A ở trên, thanh VS (Chạy / Đổi A↔B) ở giữa, đội B ở dưới. Mỗi đội 3 thẻ tướng: hàng tướng (chọn tướng, phe, binh chủng, tier), hàng chiến pháp (ô 1 = chiêu tự mang, cố định; ô 2–3 chọn), hàng thao lược (3 ô; ô 1 có Kim Thư riêng của tướng). Đội có sẵn hiện cùng dạng thẻ, chỉ đọc, có bật/tắt thao lược. Bấm "Tự tạo" khi đội tự tạo đang trống thì điền sẵn đội có sẵn đang chọn.

- Cẩm nang "Tra cứu mọi mùa": khi ô tìm trống hiện chip 12 tướng xuất hiện nhiều nhất (data-tcq). Tự xếp đội báo toast khi kho chỉ đủ dưới 5 đội.

- Bản tối ưu không theo kho: `bestBuild(g)` lấy thứ tự tướng + trận hình của biến thể tier tốt nhất, chiến pháp/thao lược dùng nhiều nhất giữa các biến thể. Nút ▶ Mô phỏng ở thẻ Đội hình và ở Đội hình đề xuất (hồ sơ tướng) dùng `data-simg` → bestBuild. Biến thể trong thẻ xếp theo tier trước, độ khớp kho chỉ là phụ. "Gợi ý cải thiện" mặc định không giới hạn theo kho.

- Tab Đội hình: mặc định xếp theo tier đồng thuận (shTv, trioTier, số nguồn), không theo kho. Ô `#fSort` "Ưu tiên hợp kho" đưa đội có nhiều tướng trong kho lên trước.

- Tìm đội theo tên tướng (ô tìm Đội hình, nút "Xem các đội có X") lọc theo `g.heroes`, không theo chữ trong chiến pháp/tướng thay. Đội chưa có tier xuống cuối. Tướng/chiến pháp chưa có hiện nhãn "Chưa có" (`.lack`, `.skno`), không làm xám ảnh hay gạch tên.

- bestBuild chia chiến pháp tham lam theo tần suất trên cả bộ 3, mỗi chiến pháp chỉ 1 tướng (luật game) và không trùng kỹ năng tự mang. Đề xuất ở trang tướng xếp cùng thứ tự với Đội hình (shTv trước). Link `#tuong/<tên lạ>` báo toast thay vì giữ hồ sơ cũ. Đã test tự động mọi tướng × 21 mùa: danh sách và đề xuất đủ đội, đúng tướng, đúng thứ tự tier.

- Mô phỏng: `skFit(tướng, chiến pháp)` dùng cùng luật `fit()` của Kế hoạch (binh đao ăn Võ, mưu lược ăn Trí, lệch ≥20 là Không hợp; hồi máu theo Thống là hợp), trừ khi nguồn dữ liệu/carry có ghi tướng đó dùng chiêu đó. Gợi ý cải thiện (optCands) bỏ chiến pháp không hợp; trình chỉnh sửa hiện cảnh báo; Nhận xét nhanh liệt kê. Vd. Trương Phi không còn được gợi ý Bó Tay Bất Lực.

- Ma trận tướng × chiến pháp: `sources/skill_profile.csv` là hồ sơ đọc tay 151 chiến pháp (hệ sát thương dmg, chỉ số chi phối w, chỉ số hồi quân heal, thẻ atk/act/tank/taunt/selfcc/bdps/mdps/util). `python3 scripts/skill_profile.py` kiểm tên với SC rồi ghi `SKP` vào data.json (trang đọc thành biến `SKPF`; `SKP` trong optCands là cache khác). Chạy lại script sau mỗi lần đổi SC. Script cũng điền chỉ số tướng sgmdtx không có trang từ `sources/hero_stats_extra.csv` (Trần Đáo, Dương Tu, Lô Thực; có link nguồn từng dòng); SP Gia Cát Lượng, SP Chu Du, Tôn Kiên (Quần) chưa tìm được nguồn nên vẫn trống. `skMatch()` chấm Hợp/Tạm được/Không hợp + điểm 0–100 + lý do; `fit()` và `skFit()` dùng nó. `skRank()` = độ hợp + phẩm chất + độ phổ biến meta + số lần chính tướng đó mang; `kitSyn()` cộng thêm sức sát thương ước tính (hệ số cao nhất × số mục tiêu × tỉ lệ `r`, ×0,75 nếu chuẩn bị) và cộng hưởng với kỹ năng tự mang (nội tại ăn trạng thái bất thường + chiêu gây trạng thái; nội tại ăn số lần gây sát thương + chiêu nhiều mục tiêu; nội tại hồi quân + chiêu hồi; carry ưu tiên chiêu sát thương, phụ trợ ưu tiên chiêu hỗ trợ). `skBest()` lấy top 5 mỗi loại (Chỉ huy/Chủ động/Truy kích/Bị động) cho mục "Chiến pháp hợp nhất theo chỉ số" ở trang tướng. Gợi ý cải thiện chỉ lấy chiêu Hợp hoặc meta đã dùng trên tướng đó (không cứu chiêu Không hợp). Nhận xét nhanh cảnh báo ≥6 chủ động (sợ Hết Kế) hoặc ≥4 truy kích (sợ Tước Vũ Khí). Tướng có chiến pháp riêng tự Hết Kế (Hoa Hùng) bị hạ chủ động xuống Tạm được. `node scripts/skill_matrix.mjs` xuất `docs/hero_skill_matrix.csv`, `docs/hero_skill_top.csv` và in độ khớp với cặp tướng–chiêu trong meta (hiện Hợp 5409 / Tạm được 36 / Không hợp 2). Nguồn luật loại chiến pháp và chỉ số: news.17173.com/content/07032024/000304338.shtml, bilibili.com/opus/949548687131934768, tieba.baidu.com/p/9325479194, game.xiaomi.com/viewpoint/1579299286_1713840561898_13, 7723.cn/strategy/319895.html, sgmdtx.com/zf/, wiki.ldmnq.com/sanguo_modingtianxia/zhanfa/.

- Đổi tên chiến pháp: thêm dòng `old,new` vào `sources/skill_renames.csv`, chạy `python3 scripts/rename_skills.py` rồi `python3 scripts/normalize.py`. Giữ dòng cũ trong csv: normalize biến chúng thành alias (SKA) để kho đã lưu tự đổi tên. Danh sách tên hiện tại (zh, loại, cờ tạm dịch, cột trống `ten_moi`) ở `docs/skill_names.csv`.

## Thiết kế
- Người dùng dùng chế độ tối: mọi màu qua biến `light-dark()`.
- Phong cách Tam Quốc (giấy, sơn mài, ấn 謀定). Không cuộn ngang ở 400px, nút ≥44px.
- Giao diện tiếng Việt.

## Kho mẫu (giả lập, dùng cho nút "Nạp kho mẫu")
20 tướng: Ngụy Nhạc Tiến, Chân Lạc, Tào Tháo, Điển Vi, Trương Liêu, Vương Song; Thục Bàng Thống, Từ Thứ, Mã Siêu, SP Gia Cát Lượng, Mã Vân Lộc, Khương Duy; Ngô Cam Ninh, Chu Thái; Quần Viên Thiệu, Lữ Bố, Điền Phong, Mã Đằng, Công Tôn Toản, Trần Cung. 38 chiến pháp: xem `SEEDS` trong `site/index.html`. Kho này chọn tự động để ghép đủ nhiều đội trong thư viện, không phải kho của ai.
- Tên chiến pháp: bảng đội Kim Hạo dùng tên Hán-Việt, catalog SC dùng tên dịch. `scripts/normalize.py` đổi tên đội sang tên SC (SK_ALIAS) và lưu bản đồ vào `SKA` để trang chuyển tên trong kho cũ của người dùng.
- Số liệu chiến pháp riêng của tướng (ownDesc) có chỗ khác sgmdtx (vd Triệu Vân, Quan Vũ, Mã Siêu, Tiểu Kiều): có thể do bản máy chủ VN; chưa sửa, cần đối chiếu trong game.
- Sheet Kim Hạo có vài đội hai tướng cùng ghi một chiến pháp đầu (KH-CN-S11-08, S15-13, S19-04) nhưng đều có chiêu thay thế sau dấu "/", và vài build thao lược lặp tên ("giảm sát thương · giảm sát thương" là dòng phụ khi tẩy; SG3-06 "Đoạt Kế · Đoạt Kế" từ sgmdtx). Giữ nguyên như nguồn.
