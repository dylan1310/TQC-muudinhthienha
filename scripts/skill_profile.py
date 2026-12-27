"""Merge sources/skill_profile.csv into site/data.json as SKP.

One row per skill in SC: hand-read from the skill description.
  dmg  : B (binh đao, Võ), M (mưu lược, Trí), BM (both), hi (whichever of Võ/Trí is higher),
         ally (damage dealt by an ally's stat, holder does not matter), empty = no own damage
  w    : holder stats the skill scales on, V=Võ T=Trí H=Thống S=Tốc (Chủ Động) hi=max(Võ,Trí), digit = weight
  heal : stats the heal scales on (heals default to Trí, the game rule, unless the text says otherwise)
  tags : atk (fires after a normal attack), act (boosts the holder's active skills), tank (taunt,
         self-defence or fires when hit), back (wants the back row), selfcc (disables the holder),
         bdps / mdps (needs the holder to deal binh đao / mưu lược damage), deb (needs the holder to apply debuffs),
         dps (self damage amp), taunt (Khiêu Khích: wants a high-Thống front hero),
         util (meta also carries it on off-stat heroes for its status effect: off-stat is Tạm được, not Không hợp)
Run: python3 scripts/skill_profile.py
"""
import csv, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
DJ = os.path.join(ROOT, 'site', 'data.json')
D = json.load(open(DJ, encoding='utf-8'))
names = {s['n'] for s in D['SC']}
SKP, bad = {}, []
for r in csv.DictReader(open(os.path.join(ROOT, 'sources', 'skill_profile.csv'), encoding='utf-8')):
    n = r['n'].strip()
    if n not in names: bad.append('unknown skill: ' + n); continue
    w = {}
    for tok in r['w'].split():
        m = re.fullmatch(r'(V|T|H|S|hi)(\d)', tok)
        if not m: bad.append(f'{n}: bad weight {tok}'); continue
        w[m.group(1)] = int(m.group(2))
    if r['dmg'] not in ('', 'B', 'M', 'BM', 'hi', 'ally'): bad.append(f'{n}: bad dmg {r["dmg"]}')
    p = {'w': w}
    if r['dmg']: p['dmg'] = r['dmg']
    if r['heal']: p['heal'] = r['heal']
    if r['tags'].strip(): p['tags'] = r['tags'].split()
    SKP[n] = p
miss = sorted(names - set(SKP))
if miss: bad.append('missing profile: ' + ', '.join(miss))
if bad: sys.exit('\n'.join(bad))
D['SKP'] = SKP
json.dump(D, open(DJ, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(SKP), 'skill profiles written')
