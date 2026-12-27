"""Normalize site/data.json in place. Safe to run many times (idempotent).

What it does:
  1. Tier strings: ranges get a T on both ends ("T0-0.5" -> "T0-T0.5"),
     spaces are removed, "t" becomes "T".
  2. Team names: a leading note such as "( chọn 1 trong 2) " or "( dự phòng) "
     is moved out of the name into the `pick` field and in front of `note`.
  3. FAC: adds the faction of heroes that appear in teams but had none.
  4. Skill names in teams: Hán-Việt or other-translation names that have a
     catalog (SC) entry under another name are renamed to the catalog name
     (SK_ALIAS), "Diễn Nghĩa ·" variants become "Diễn ·", and the alias map is
     stored as D["SKA"] so the page can migrate names saved in a user's kho.
  5. Hero card fixes from the content review (HC_FIX, HC_BK_FIX, Hác Chiêu
     spelling, BD bond Tài Năng Xứng Đôi). Each one is a no-op once applied.

Usage: python3 scripts/normalize.py [path/to/data.json]
Then run python3 scripts/validate.py.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'site', 'data.json')

# Heroes seen in teams with no faction in FAC.
FAC_ADD = {'Ngô Quốc Thái': 'Ngô', 'Lăng Thống': 'Ngô', 'Cao Thuận': 'Quần', 'Sa Ma Kha': 'Thục'}

# Team-sheet skill name -> catalog (SC) name. Longest match wins.
SK_ALIAS = {
    'Chiết Xung Ngự Vũ': 'Đẩy Lùi Quân Thù', 'Tiễn Mặc Tùy Địch': 'Tùy Địch Ứng Biến',
    'Đạp Phong Ẩm Huyết': 'Xông Trận Uống Máu', 'Bộ Bộ Vi Doanh': 'Từng Bước Vững Chắc',
    'Tỏa Nhuệ Chiết Phong': 'Bẻ Gãy Mũi Nhọn', 'Kim Thành Thang Trì': 'Kim Thành',
    'Gió Giúp Lửa Bùng': 'Gió Thổi Lửa Bùng', 'Tẩy Cân Phạt Tủy': 'Thay Gân Đổi Cốt',
    'Sân Mục Hoành Mâu': 'Trừng Mắt Cầm Mâu', 'Sân Mục': 'Trừng Mắt Cầm Mâu',
    'Ngự Địch Lâm Tiền': 'Chặn Địch Trước Trận', 'Vận Trí Phô Mưu': 'Vận Trí Bày Mưu',
    'Tiềm Long Tại Uyên': 'Rồng Ẩn Dưới Vực', 'Rút Kinh Nghiệm': 'Răn Trước Ngừa Sau',
    'Cơ Biến Vô Cùng': 'Biến Hóa Khôn Lường', 'Lược Trận Phá Quân': 'Càn Trận Phá Quân',
    'Bạt Đao Tương Hướng': 'Rút Đao Đối Đầu', 'Rút Đao Tương Hướng': 'Rút Đao Đối Đầu',
    'Bạt Đao': 'Rút Đao Đối Đầu', 'Mưu Nhi Hậu Động': 'Tính Kỹ Mới Đánh',
    'Mưu Rồi Mới Động': 'Tính Kỹ Mới Đánh', 'Kính Mưu Nhi': 'Tính Kỹ Mới Đánh · Kính',
    'Vững Như Núi': 'Sừng Sững Bất Động', 'Phòng Bị Từ Sớm': 'Lo Xa Phòng Bị',
    'Mượn Lực Thiên Tai': 'Mượn Lực Thiên Tai', 'Khéo Dùng Thiên Tai': 'Mượn Lực Thiên Tai',
    'Thiên Tai': 'Mượn Lực Thiên Tai', 'Vạn Quân Tị Dịch': 'Vạn Quân Lùi Bước',
    'Duệ Lự Hợp Đồ': 'Mưu Sâu Tính Kỹ', 'Đoạn Qua Đoạt Phong': 'Bẻ Giáo Đoạt Gươm',
    'Hoàng Thiên Họa Tâm': 'Trời Vàng Mê Hoặc', 'Hoàng Thiên Hoặc Tâm': 'Trời Vàng Mê Hoặc',
    'Lạc Bất Tư Thục': 'Vui Quên Đất Thục', 'Lạc Bất': 'Vui Quên Đất Thục',
    'Ân Uy Tịnh Hành': 'Ân Uy Song Hành', 'Ân Uy Tịnh Thi': 'Ân Uy Song Hành', 'Ân Uy': 'Ân Uy Song Hành',
    'Cập Phong Nhi Thí': 'Thừa Thế Ra Tay', 'Cập Phong': 'Thừa Thế Ra Tay',
    'Thừa Hư Nhi Nhập': 'Thừa Cơ Xâm Nhập', 'Sấn Hư Nhi Nhập': 'Thừa Cơ Xâm Nhập', 'Thừa Hư': 'Thừa Cơ Xâm Nhập',
    'Công Kỳ Bất Bị': 'Tập Kích Bất Ngờ', 'Truy Đuổi Không Ngừng': 'Truy Đuổi Không Tha',
    'Thần Lược Chế Biến': 'Thần Lược Ứng Biến', 'Thần Lược': 'Thần Lược Ứng Biến',
    'Dụ Địch Thâm Nhập': 'Dụ Địch Vào Sâu', 'Dụ Địch': 'Dụ Địch Vào Sâu',
    'Ám Độ Âm Bình': 'Lén Qua Âm Bình', 'Tiềm Sư Tập Viễn': 'Lặng Lẽ Đánh Xa', 'Tiềm Sư': 'Lặng Lẽ Đánh Xa',
    'Thập Diện': 'Mai Phục Mười Phía', 'Nhiệm Nhân Trạch Thế': 'Nhìn Người Chọn Thế',
    'Diễn Nghĩa Nhậm Nhân': 'Nhìn Người Chọn Thế · Diễn', 'Diễn Nghĩa Vương Tá': 'Hiền Tài Phò Tá · Diễn',
}
# Catalog renames (sources/skill_renames.csv, applied by scripts/rename_skills.py): old name -> new name,
# merged into SK_ALIAS so team sheets and saved kho names follow; chains (A->B, B->C) resolve to the last name.
import csv as _csv
_REN = {r['old'].strip(): r['new'].strip() for r in _csv.DictReader(open(os.path.join(ROOT, 'sources', 'skill_renames.csv'), encoding='utf-8')) if r['old'].strip()}
def _final(n, seen=()):
    b = n.split(' · ')[0]
    return _final(_REN[b] + n[len(b):], seen + (b,)) if b in _REN and b not in seen else n
SK_ALIAS = {k: _final(v) for k, v in SK_ALIAS.items()}
SK_ALIAS.update({o: _final(n) for o, n in _REN.items()})
SK_ALIAS = {k: v for k, v in SK_ALIAS.items() if k != v}
# Catalog names map to themselves so a short alias inside one ("Thiên Tai" in
# "Mượn Lực Thiên Tai") is never rewritten: this keeps the script idempotent.
_SK_ALL = {**{v.split(' · ')[0]: v.split(' · ')[0] for v in SK_ALIAS.values()}, **SK_ALIAS}
SK_RE = re.compile(r'(?<!\w)(' + '|'.join(re.escape(k) for k in sorted(_SK_ALL, key=len, reverse=True)) + r')(?!\w)')
# Strings in skill slots that are not skill names: replaced by "?" (unknown).
SK_JUNK = {'CP Tím hoặc Cam có hiệu ứng Hồi Máu', 'Hồi phục', 'Sát thương mưu lược'}


# Prose only gets the long (3+ word) aliases: short ones such as "Thiên Tai"
# or "Dụ Địch" are ordinary words in a sentence.
_SK_LONG = {k: v for k, v in _SK_ALL.items() if len(k.split()) >= 3}
SK_RE_LONG = re.compile(r'(?<!\w)(' + '|'.join(re.escape(k) for k in sorted(_SK_LONG, key=len, reverse=True)) + r')(?!\w)')


def norm_text(o, in_sk=False):
    """Rename skills inside DT / KHG: full rules in "sk" lists, long aliases elsewhere."""
    if isinstance(o, str):
        o2 = o.replace('•', '·') if in_sk else o
        return norm_sk(o2) if in_sk else SK_RE_LONG.sub(lambda m: _SK_LONG[m.group(1)], o2)
    if isinstance(o, list):
        return [norm_text(v, in_sk) for v in o]
    if isinstance(o, dict):
        return {k: (v if k == 'gloss' else norm_text(v, in_sk or k == 'sk')) for k, v in o.items()}
    return o


def norm_sk(z):
    z = SK_RE.sub(lambda m: _SK_ALL[m.group(1)], z)
    z = re.sub(r'\bDiễn Nghĩa\s*·', 'Diễn ·', z)
    z = re.sub(r'·\s*Diễn Nghĩa(?!\w)', '· Diễn', z)
    parts = re.split(r'(\s*[/>]\s*)', z)
    parts = ['?' if p.strip() in SK_JUNK else p for p in parts]
    return ''.join(parts)


# Field fixes on HC entries: (hero, field, old substring, new substring).
HC_FIX = [
    ('Từ Thịnh', 'troop', 'Thương', 'Khiên'),
    ('Lưu Bị', 'ownDesc', 'rồi hồi thêm một lần 45–90% cho tướng ít binh lực nhất.',
     'rồi xoá 1 trạng thái bất lợi của tướng ít binh lực nhất và hồi thêm cho tướng đó một lần 45–90%.'),
    ('Vu Cát', 'ownDesc', 'miễn Hết Kế 1 hiệp; tăng 5–10% tỉ lệ phát động chiến pháp Chủ Động 1 hiệp.',
     'miễn Hết Kế 2 hiệp; tăng 5–10% tỉ lệ phát động chiến pháp Chủ Động 2 hiệp.'),
    ('Viên Thuật', 'own', 'Usurped Throne', 'Tiếm Vị'),
    ('Viên Thuật', 'ownDesc', 'Ngọc Tỷ (Imperial Seal)', 'Ngọc Tỷ'),
    ('Viên Thuật', 'ownDesc', '% ST gây ra', '% sát thương gây ra'),
    ('Viên Thuật', 'ownDesc', '% ST Binh Đao', '% sát thương binh đao'),
    ('Vương Dị', 'own', 'Luring Strike', 'Xảo Sách Dẫn Phong'),
    ('Vương Dị', 'ownDesc', '% ST Mưu Lược', '% sát thương mưu lược'),
    ('Vương Dị', 'ownDesc', '% ST phải chịu', '% sát thương phải chịu'),
]
HC_CARRY_FIX = {'镜·水淹七军': 'Nước Dìm Bảy Quân · Kính', '魏武挥鞭': 'Ngụy Vũ Huy Tiên'}
# HC.bk tactic names that differ from the TL catalog name.
HC_BK_FIX = {'Khiêu Chiến': 'Khiếu Trận', 'Để Hộ': 'Tí Hộ', 'Tích Lực': 'Súc Lực', 'Thảo Kế': 'Thảo Ký',
             'Sơn Lâm Đoạt Kế': 'Sơn Lâm Đoạt Ký', 'Thiết Kỵ': 'Thiết Kỵ Lệnh',
             'Thái Bình Đạo Pháp': 'Thái Bình Đạo Pháp (1)'}
_BK_ALL = {**{v: v for v in HC_BK_FIX.values()}, **HC_BK_FIX}
HC_BK_RE = re.compile(r'(?<!\w)(' + '|'.join(re.escape(k) for k in sorted(_BK_ALL, key=len, reverse=True)) + r')(?![\w(])(?! \()')
# 郝昭 is Hác Chiêu (HC spelling); TL and KHG used "Hách Chiêu".
NAME_FIX = {'Hách Chiêu': 'Hác Chiêu', 'Lã Bố': 'Lữ Bố', 'Chân Cơ': 'Chân Lạc', 'Nguỵ': 'Ngụy'}
# TL wording -> the term used on the rest of the site.
TL_TERMS = [('át thương binh nhận', 'át thương binh đao'), ('"Binh nhận"', '"Binh đao"'), ('"Binh nhận /', '"Binh đao /'), ('Thống soái', 'Thống Lĩnh'),
            ('thống soái', 'Thống Lĩnh'), ('Cạn Kế', 'Hết Kế'), ('Hồng Thủy', 'Lũ Lụt')]
# Glossary notes that were not supported by any source.
GLOSS_NOTE_FIX = {'空城计': 'Chiến pháp chỉ huy'}
# Single-team note fixes: (team id, old, new).
TEAM_NOTE_FIX = [('D1-18', 'Ưu Tiên: Trí / Thống Ưu Tiên: Trí / Thống', 'Ưu Tiên: Trí / Thống.')]
# Bond missing from BD (才堪相配, sgwj.json).
BD_ADD = [{'n': 'Tài Năng Xứng Đôi', 'd': 'Tăng 8% lượng hồi phục nhận được',
           'm': ['Gia Cát Lượng', 'Hoàng Nguyệt Anh', 'Gia Cát Lượng (SP)']}]


def fix_cards(D):
    n = 0
    H = {h['n']: h for h in D['HC']}
    for hero, f, old, new in HC_FIX:
        h = H.get(hero)
        if h and isinstance(h.get(f), str) and old in h[f] and new not in h[f]:
            h[f] = h[f].replace(old, new)
            n += 1
    for h in D['HC']:
        if h.get('carry'):
            c2 = [HC_CARRY_FIX.get(c, c) for c in h['carry']]
            if c2 != h['carry']:
                h['carry'] = c2
                n += 1
        for row in h.get('bk') or []:
            if isinstance(row[0], str):
                r2 = HC_BK_RE.sub(lambda m: _BK_ALL[m.group(1)], row[0])
                if r2 != row[0]:
                    row[0] = r2
                    n += 1
    for key in ('TL', 'KHG', 'L', 'DT', 'BD'):
        if key in D:
            raw = json.dumps(D[key], ensure_ascii=False)
            new = raw
            for a, b in NAME_FIX.items():
                new = new.replace(a, b)
            if new != raw:
                D[key] = json.loads(new)
                n += 1
    for t in D.get('TL', []):
        for k, v in list(t.items()):
            if k in ('n', 'zh', 'hero', 'fit', 'en'):
                continue
            raw = json.dumps(v, ensure_ascii=False)
            new = raw
            for a, b in TL_TERMS:
                new = new.replace(a, b)
            # a sentence appended after a date had no full stop
            new = re.sub(r'(\d{2}/\d{2}/\d{4}) (Mô phỏng)', r'\1. \2', new)
            if new != raw:
                t[k] = json.loads(new)
                n += 1
    G = (D.get('KHG') or {}).get('gloss') or []
    S = {c.get('zh'): c['n'] for c in D['SC'] if c.get('zh')}
    for r in G:
        cat = S.get(r[0])
        # show the catalog name first, keep the Hán-Việt reading in brackets
        if cat and cat != r[1] and not r[1].startswith(cat + ' ('):
            r[1] = f'{cat} ({r[1]})'
            n += 1
        if r[0] in GLOSS_NOTE_FIX and len(r) > 3 and r[3] != GLOSS_NOTE_FIX[r[0]]:
            r[3] = GLOSS_NOTE_FIX[r[0]]
            n += 1
    X = {x['id']: x for x in D['L']}
    for tid, old, new in TEAM_NOTE_FIX:
        x = X.get(tid)
        if x and old in (x.get('note') or ''):
            x['note'] = x['note'].replace(old, new)
            n += 1
    have = {b.get('n') for b in D.get('BD', [])}
    for b in BD_ADD:
        if b['n'] not in have:
            D.setdefault('BD', []).append(dict(b))
            n += 1
    return n


NUM = r'\d+(?:\.\d+)?'


def norm_tier(t):
    t = re.sub(r'\s+', '', str(t or '')).replace('t', 'T')
    m = re.fullmatch(rf'T({NUM})-T?({NUM})', t)
    if m:
        return f'T{m.group(1)}-T{m.group(2)}'
    return t


PICK = re.compile(r'^\s*\(\s*((?:chọn\s*\d+\s*trong\s*\d+)|(?:dự\s*phòng))\s*\)\s*', re.I)


def main():
    D = json.load(open(P, encoding='utf-8'))
    n_tier = n_name = n_fac = n_sk = 0
    for x in D['L']:
        for h in x['heroes']:
            if h.get('sk'):
                new = [norm_sk(z) for z in h['sk']]
                if new != h['sk']:
                    h['sk'] = new
                    n_sk += 1
        t = norm_tier(x.get('tier'))
        if t != x.get('tier'):
            x['tier'] = t
            n_tier += 1
        m = PICK.match(x.get('name') or '')
        if m:
            pick = re.sub(r'\s+', ' ', m.group(1)).strip()
            pick = pick[0].upper() + pick[1:]
            x['name'] = x['name'][m.end():].strip()
            x['pick'] = pick
            note = (x.get('note') or '').strip()
            if not note.startswith(pick + '.'):
                x['note'] = (pick + '. ' + note).strip()
            n_name += 1
    for n, f in FAC_ADD.items():
        if n not in D['FAC'] and any(h.get('n') == n for x in D['L'] for h in x['heroes']):
            D['FAC'][n] = f
            n_fac += 1
    names = {c['n'] for c in D['SC']}
    for c in D['SC']:
        n2 = norm_sk(c['n'])
        if n2 != c['n'] and n2 not in names:
            names.discard(c['n'])
            names.add(n2)
            c['n'] = n2
            n_sk += 1
    n_card = fix_cards(D)
    for key in ('DT', 'KHG'):
        if D.get(key):
            new = norm_text(D[key])
            if new != D[key]:
                D[key] = new
                n_sk += 1
    ska = dict(SK_ALIAS)
    if D.get('SKA') != ska:
        D['SKA'] = ska
    tmp = P + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, P)
    print(f'normalize: {n_tier} tier, {n_name} team names, {n_fac} FAC entries, {n_sk} hero skill lists, {n_card} card fixes changed')


if __name__ == '__main__':
    main()
