# Thư viện đội hình Mưu Định (Tam Quốc Mưu Định Thiên Hạ)

Trang tĩnh: `site/index.html` + `site/data.json`.

**Web:** https://dylan1310.github.io/TQC-muudinhthienha/ (tự deploy thư mục `site/` qua GitHub Pages mỗi lần push lên `main`).

Ảnh chân dung tướng (`site/assets/heroes/`, chỉ hiện trên desktop) lấy từ lubo.vn, bản quyền thuộc lubo.vn. `sources/raw/` không đưa lên git.

## Chạy thử
```
cd site && python3 -m http.server 8766
# mở http://localhost:8766/index.html
```
(Phải chạy qua server vì trang fetch data.json.)

## Thư mục
- `site/` — trang và dữ liệu đang chạy.
- `scripts/` — script đã dùng để lấy, dịch và gộp dữ liệu (đường dẫn trong script trỏ /tmp/..., cần sửa lại khi chạy).
  - `lubo_parse.py`, `lubo2.py`: lubo.vn (S1, S2/S3).
  - `sg.js`, `tr.py`, `s23.py` (+ `s23_desc.txt`): sgmdtx.com, bảng dịch Trung→Việt.
  - `unify.py`, `unify2.py`, `match.py`, `enrich.py`, `build.py`: gộp nguồn thành data.json.
  - `khparse.py`, `khdata.py`, `khguide.py`: cẩm nang Kim Hạo (Google Sheet) → L, DT, KHG.
  - `wiki_merge.py`: gộp MDTH Wiki (tỉ lệ phát động, mô tả chiến pháp, Kim Thư) và bảng tổng hợp thao lược (`sources/thao_luoc.csv`) vào SC/HC/TL của data.json. Chạy lại được nhiều lần.
  - `*.js`: các khối JS đã chèn vào index.html (combo, kế hoạch, cẩm nang...), giữ để tham khảo.
- `sources/raw/` — dữ liệu gốc đã tải: `kh/` (CSV từng tab sheet Kim Hạo), `lubo/`, `lubo2/`, `sg/`.
- `sources/parsed/` — dữ liệu trung gian (JSON).
- `sources/thao_luoc.csv` — bảng tổng hợp thao lược (Vàng + Tím, UTF-8). Sửa file này rồi chạy `python3 scripts/wiki_merge.py` để cập nhật data.json.
- `tools-cdp/cdp.mjs` — chụp màn hình bằng Chrome DevTools: `node cdp.mjs URL W H out.png "jsExpr" [mobile=1]`, thêm `DARK=1` để chụp chế độ tối.
- `docs/NOTES.md` — ghi chú thiết kế, nguồn, quy ước.
