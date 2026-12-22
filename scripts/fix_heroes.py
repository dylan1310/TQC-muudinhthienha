"""Clean hero names and the hero catalog in site/data.json.

- Unify hero name variants used in teams (Gia Cát Lượng SP -> SP Gia Cát Lượng, ...).
- Merge duplicate catalog entries (season variants with a different own skill):
  keep the most used one, put the others in `alt`.
- Strip the "tên dịch· " prefix from ownType and mark it with `tr`.
- Hàn Đương is Ngô; team troop "Thuẫn" -> "Khiên" to match the catalog.
Usage: python3 scripts/fix_heroes.py
"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = f'{ROOT}/site/data.json'; D = json.load(open(P))
REN = {'Gia Cát Lượng SP': 'SP Gia Cát Lượng', 'Chu Du SP': 'SP Chu Du', 'Hách Chiêu': 'Hác Chiêu'}
n_ren = 0
for x in D['L']:
    for h in x['heroes']:
        if h['n'] == 'Từ Thịnh\nChu Thái':
            h['n'] = 'Từ Thịnh'
            x['note'] = ((x.get('note') or '') + ' Từ Thịnh có thể thay bằng Chu Thái.').strip()
            n_ren += 1
        elif h['n'] in REN:
            h['n'] = REN[h['n']]; n_ren += 1
        if h.get('troop') == 'Thuẫn':
            h['troop'] = 'Khiên'
for k, v in REN.items():
    if k in D['FAC']:
        D['FAC'].setdefault(v, D['FAC'].pop(k))
D['FAC']['Hàn Đương'] = 'Ngô'

def clean(h):
    t = h.get('ownType') or ''
    if t.startswith('tên dịch'):
        h['ownType'] = t.split('·', 1)[1].strip() if '·' in t else ''
        h['tr'] = 1
    return h

groups = {}
for h in D['HC']:
    groups.setdefault(h['n'], []).append(clean(h))
HC = []
for n, hs in groups.items():
    hs.sort(key=lambda h: (bool(h.get('own')), h.get('cnt') or 0), reverse=True)
    main = hs[0]
    alts = [dict(own=h['own'], ownType=h.get('ownType', ''), ownDesc=h.get('ownDesc', ''), cnt=h.get('cnt', 0))
            for h in hs[1:] if h.get('own') and h['own'] != main.get('own')]
    if alts: main['alt'] = alts
    for h in hs[1:]:
        for key in ('carry', 'bk', 'pt', 'gr', 'gold', 'role', 'st', 'tier', 'troop', 'zh'):
            if not main.get(key) and h.get(key): main[key] = h[key]
    if n == 'Hàn Đương': main['fac'] = 'Ngô'
    HC.append(main)
D['HC'] = HC
json.dump(D, open(P, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('renamed', n_ren, 'HC', len(HC), 'merged', [n for n, hs in groups.items() if len(hs) > 1])
