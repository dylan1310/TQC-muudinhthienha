"""Check site/data.json before deploy. Exit code 1 on hard errors.

Hard errors (block deploy):
  - missing top-level keys, duplicate team ids, bad id format
  - team without exactly 3 heroes, empty hero name
  - tier not in the normalized format (run scripts/normalize.py)
  - team name that still starts with a "( ... )" note
  - season tag not like 1, W3, VN-TT or CN-S15b

Warnings (printed, deploy goes on):
  - same source with the same 3 heroes and the same skills
  - skill names not in the catalog SC (the page shows them as stubs)
  - heroes in teams that are not in HC or have no faction in FAC

Usage: python3 scripts/validate.py [path/to/data.json] [-v]
"""
import collections, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = [a for a in sys.argv[1:] if not a.startswith('-')]
VERBOSE = '-v' in sys.argv
P = args[0] if args else os.path.join(ROOT, 'site', 'data.json')

KEYS = ['L', 'FAC', 'HC', 'SC']
SEASON = re.compile(r'^(?:\d+|W\d+|VN-[A-Z]+|CN-S\d+[a-z]?)$')
NUM = r'\d+(?:\.\d+)?'
TIER = re.compile(rf'^(?:T{NUM}(?:[+-]|-T{NUM})?)?$')
ID = re.compile(r'^[A-Z][A-Z0-9]*(?:-[A-Za-z0-9]+)+$')
WILD = {'Pháp Sư Bất Kỳ'}
NS = re.compile(r'hoặc|^CP |^Hồi phục$|^Sát thương ', re.I)

errors, warns = [], collections.defaultdict(list)


def split_sk(s):
    return [p.strip() for p in re.split(r'\s*[/>]\s*', str(s)) if p.strip()]


def clean_sk(p):
    """Same cleanup the page does (C0 in index.html)."""
    c = re.sub(r'^chuyên\s*·\s*', '', p, flags=re.I)
    c = re.sub(r'\s*\(\s*dùng chung\s*\)\s*', ' ', c, flags=re.I)
    c = re.sub(r'\(\s*\d+\s*cấp\s*\)', '', c, flags=re.I)
    c = re.sub(r'\s+', ' ', c.replace('*', '')).strip()
    m = re.match(r'^(Diễn Nghĩa|Ảnh|Diễn|Kính)\s*·\s*(.+)$', c)
    if m:
        c = m.group(2) + ' · ' + m.group(1)
    return c


def main():
    D = json.load(open(P, encoding='utf-8'))
    for k in KEYS:
        if k not in D:
            errors.append(f'missing key {k}')
    if errors:
        return
    L = D['L']
    ids = collections.Counter(x.get('id') for x in L)
    for i, c in ids.items():
        if c > 1:
            errors.append(f'duplicate id {i} x{c}')
        if not ID.match(str(i)):
            errors.append(f'bad id {i!r}')
    for x in L:
        i = x.get('id')
        hs = x.get('heroes') or []
        if len(hs) != 3:
            errors.append(f'{i}: {len(hs)} heroes')
        if any(not (h.get('n') or '').strip() for h in hs):
            errors.append(f'{i}: empty hero name')
        if not TIER.match(x.get('tier') or ''):
            errors.append(f'{i}: tier {x.get("tier")!r} not normalized')
        if re.match(r'^\s*\(', x.get('name') or ''):
            errors.append(f'{i}: name starts with a note: {x["name"][:40]!r}')
        bad = [s for s in x.get('ss') or [] if not SEASON.match(str(s))]
        if bad:
            errors.append(f'{i}: unknown season {bad}')

    # warnings
    dup = collections.defaultdict(list)
    for x in L:
        k = (x.get('src'), tuple(sorted(h.get('n', '') for h in x['heroes'])),
             tuple(sorted(s for h in x['heroes'] for s in h.get('sk') or [])))
        dup[k].append(x['id'])
    for v in dup.values():
        if len(v) > 1:
            warns['duplicate team (same source, heroes, skills)'].append(', '.join(v))
    sc = {s['n'] for s in D['SC']}
    unk = collections.Counter()
    for x in L:
        for h in x['heroes']:
            for z in h.get('sk') or []:
                for p in split_sk(z):
                    c = clean_sk(p)
                    if c not in sc and c != '?' and len(c) > 1 and not NS.search(c):
                        unk[c] += 1
    for n, c in unk.most_common():
        warns['skill not in catalog SC'].append(f'{n} ({c})')
    hc = {h['n'] for h in D['HC']}
    seen = collections.Counter(h.get('n', '') for x in L for h in x['heroes'])
    for n, c in seen.most_common():
        if n in WILD:
            continue
        if n not in hc:
            warns['hero not in catalog HC'].append(f'{n} ({c})')
        if n not in D['FAC']:
            warns['hero without faction in FAC'].append(f'{n} ({c})')


main()
for k, v in warns.items():
    print(f'WARN {k}: {len(v)}')
    for s in (v if VERBOSE else v[:5]):
        print('   ', s)
    if not VERBOSE and len(v) > 5:
        print(f'    … {len(v) - 5} more (use -v)')
for e in errors[:50]:
    print('ERROR', e)
print(f'validate: {len(errors)} errors, {sum(len(v) for v in warns.values())} warnings')
sys.exit(1 if errors else 0)
