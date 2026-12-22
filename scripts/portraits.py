#!/usr/bin/env python3
"""Thu nhỏ chân dung tướng (nguồn: lubo.vn, trang Tướng) về site/assets/heroes/*.webp
và ghi bảng tên → file vào site/assets/heroes/map.json.
Đầu vào: thư mục ảnh gốc đã tải (đối số 1) + bảng tên→{u,pos} (đối số 2)."""
import json, os, sys, unicodedata, re
from PIL import Image
src_dir, mp = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8'))
out = os.path.join(os.path.dirname(__file__), '..', 'site', 'assets', 'heroes')
os.makedirs(out, exist_ok=True)
def slug(n):
    s = unicodedata.normalize('NFD', n).replace('đ', 'd').replace('Đ', 'D')
    return re.sub(r'[^a-z0-9]+', '-', ''.join(c for c in s if not unicodedata.combining(c)).lower()).strip('-')
res = {}
for n, v in mp.items():
    f = os.path.join(src_dir, os.path.basename(v['u']))
    if not os.path.exists(f): continue
    im = Image.open(f).convert('RGB')
    im.thumbnail((320, 400), Image.LANCZOS)
    name = slug(n) + '.webp'
    im.save(os.path.join(out, name), 'WEBP', quality=78, method=6)
    res[n] = [name, v.get('pos', '50% top')]
json.dump(res, open(os.path.join(out, 'map.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(res), 'ảnh')
