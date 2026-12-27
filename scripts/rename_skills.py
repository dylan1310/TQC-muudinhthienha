"""Rename skills (chiến pháp) everywhere from sources/skill_renames.csv (columns old,new).

Replaces each old name, including its " · Ảnh/Kính/Diễn" variants, in:
  site/data.json (every string: SC, teams, hero cards, guides, SKP keys ...),
  site/index.html, sources/skill_profile.csv and the generator scripts in scripts/
  (so a later rebuild produces the new name).
scripts/normalize.py also reads the CSV into SK_ALIAS, so team sheets that still use an
old name are mapped to the new one, and D["SKA"] lets the page migrate names saved in a
user's kho. Keep old rows in the CSV after renaming: they are that alias map.
Run: python3 scripts/rename_skills.py   (then python3 scripts/normalize.py)
"""
import csv, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, 'sources', 'skill_renames.csv')
REN = [(r['old'].strip(), r['new'].strip()) for r in csv.DictReader(open(CSV, encoding='utf-8')) if r['old'].strip()]
DJ = os.path.join(ROOT, 'site', 'data.json')
D = json.load(open(DJ, encoding='utf-8'))
names = {s['n'] for s in D['SC']}
for o, n in REN:
    if o == n: sys.exit(f'same name: {o}')
    if n in names and o in names: sys.exit(f'new name already used by another skill: {n}')
    clash = [x for x in names if o in x and x.split(' · ')[0] != o]
    if clash: sys.exit(f'{o} is part of other skill names {clash}: rename them explicitly')
def sub(t):
    for o, n in REN: t = t.replace(o, n)
    return t
files = [os.path.join(ROOT, 'site', 'index.html'), os.path.join(ROOT, 'sources', 'skill_profile.csv')]
files += [f for f in glob.glob(os.path.join(ROOT, 'scripts', '*')) if f.endswith(('.py', '.js', '.mjs', '.txt')) and not f.endswith('rename_skills.py')]
done = []
for f in files:
    t = open(f, encoding='utf-8').read(); u = sub(t)
    if u != t: open(f, 'w', encoding='utf-8').write(u); done.append(os.path.relpath(f, ROOT))
raw = json.dumps(D, ensure_ascii=False, separators=(',', ':')); new = sub(raw)
if new != raw:
    open(DJ, 'w', encoding='utf-8').write(new); done.append('site/data.json')
print('renamed', len(REN), 'skills in', ', '.join(done) or 'nothing (already applied)')
