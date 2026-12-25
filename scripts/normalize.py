"""Normalize site/data.json in place. Safe to run many times (idempotent).

What it does:
  1. Tier strings: ranges get a T on both ends ("T0-0.5" -> "T0-T0.5"),
     spaces are removed, "t" becomes "T".
  2. Team names: a leading note such as "( chọn 1 trong 2) " or "( dự phòng) "
     is moved out of the name into the `pick` field and in front of `note`.
  3. FAC: adds the faction of heroes that appear in teams but had none.

Usage: python3 scripts/normalize.py [path/to/data.json]
Then run python3 scripts/validate.py.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'site', 'data.json')

# Heroes seen in teams with no faction in FAC.
FAC_ADD = {'Ngô Quốc Thái': 'Ngô', 'Lăng Thống': 'Ngô', 'Cao Thuận': 'Quần', 'Sa Ma Kha': 'Thục'}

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
    n_tier = n_name = n_fac = 0
    for x in D['L']:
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
    tmp = P + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, P)
    print(f'normalize: {n_tier} tier, {n_name} team names, {n_fac} FAC entries changed')


if __name__ == '__main__':
    main()
