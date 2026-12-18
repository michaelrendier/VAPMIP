#!/usr/bin/env python3
"""chase_B.py -- EXPLORATORY follow-up to TEST B, written AFTER seeing its result (so it is post-hoc and labelled so; not a registered test).
Question: why does the bag model (M2) score below the train-frequency prior (M1), and the random-window control (M5) 5.9 points below M1?
Hypothesis H*: KT smoothing over a 28k-word context vocabulary penalises senses with MORE training data on every context word unseen in the train vocabulary
(den = T_s + 0.5(V+1) grows with T_s), biasing towards rare senses. Diagnostics: accuracy by the train count of the gold sense; share of window items unseen
in the train vocabulary. Variant M2u = M2 skipping items never seen as context in train (no fitted constant)."""
import sys, math, random, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_tests as W

files, wn = W.load_semcor()
cc = {}
def cands(n, p):
    k = (n, p)
    if k not in cc: cc[k] = [s.name() for s in wn.synsets(n, pos=p if p != 's' else 'a')]
    return cc[k]
tg = []
for f, items in enumerate(files):
    for i, (surf, gold, lem, pos, si) in enumerate(items):
        cs = cands(lem, pos)
        if len(cs) >= 2 and gold in cs: tg.append((f, i, gold, cs))
tr = [t for t in tg if not W.is_test(t[0])]; te = [t for t in tg if W.is_test(t[0])]
prior = collections.Counter(); tab = collections.defaultdict(collections.Counter)
for f, i, g, cs in tr:
    prior[g] += 1
    for c, d, s in W.windows(files[f], i): tab[g][c] += 1
Vset = {x for cn in tab.values() for x in cn}; V = len(Vset); T = {s: sum(cn.values()) for s, cn in tab.items()}
def lpp(s, cs): return math.log((prior[s] + .5) / (sum(prior[x] for x in cs) + .5 * len(cs)))
def lpc(s, keys):
    cn = tab.get(s); den = T.get(s, 0) + .5 * (V + 1)
    return sum(math.log(((cn[k] if cn else 0) + .5) / den) for k in keys)
rng = random.Random(W.SEED)
acc = collections.defaultdict(lambda: [0, 0]); un = [0, 0]
buck = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
for n_, (f, i, g, cs) in enumerate(te):
    w = [c for c, d, s in W.windows(files[f], i)]
    seen = [c for c in w if c in Vset]; un[0] += len(w) - len(seen); un[1] += len(w)
    pri = {s: lpp(s, cs) for s in cs}
    p = {'M1': max(cs, key=lambda s: (pri[s], -cs.index(s))),
         'M2': max(cs, key=lambda s: (pri[s] + lpc(s, w), -cs.index(s))),
         'M2u': max(cs, key=lambda s: (pri[s] + lpc(s, seen), -cs.index(s)))}
    nb = '0' if prior[g] == 0 else ('1-4' if prior[g] < 5 else ('5-29' if prior[g] < 30 else '30+'))
    for m, v in p.items():
        acc[m][0] += v == g; acc[m][1] += 1
        buck[m][nb][0] += v == g; buck[m][nb][1] += 1
print('test targets', len(te), 'context vocab V', V)
print('share of window items unseen in the train context vocabulary: %.3f' % (un[0] / un[1]))
for m in acc: print(m, 'accuracy %.4f' % (acc[m][0] / acc[m][1]))
print('accuracy by train count of the GOLD sense (n in bucket):')
for nb in ['0', '1-4', '5-29', '30+']:
    print(' ', nb, {m: (round(buck[m][nb][0] / max(1, buck[m][nb][1]), 4), buck[m][nb][1]) for m in buck})
