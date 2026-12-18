#!/usr/bin/env python3
import json, math
import numpy as np
from collections import Counter, defaultdict
from nltk.corpus import brown
sents = []
for i, f in enumerate(brown.fileids()):
    if i % 5 != 4: continue
    for s in brown.tagged_sents(f, tagset='universal'):
        t = [tag for w, tag in s if tag in ('NOUN', 'VERB', 'ADJ') and w.isalpha()]
        if len(t) >= 2: sents.append(t)
N = len(sents); L = Counter(len(s) for s in sents); lens = np.array([len(s) for s in sents])
haz = {}; atrisk = N
for n in range(2, 25):
    ended = L.get(n, 0); at = int(np.sum(lens >= n)); haz[n] = ended / at if at else None
OUT = dict(sentences=N, mean_len=float(lens.mean()), sd_len=float(lens.std()), hazard_by_position={k: round(v, 4) for k, v in haz.items() if v is not None},
           geometric_with_same_mean_hazard=float(1 / (lens.mean() - 1)))
# obligation state at each position
st = defaultdict(lambda: [0, 0])      # (position bucket, o) -> [ended, at risk]
for t in sents:
    o = 0; n = len(t)
    for k, tag in enumerate(t, 1):
        if tag == 'VERB' and o == 0: o = 1
        elif tag in ('NOUN', 'ADJ') and o == 1: o = 2
        if k < 2: continue
        b = min(k, 12) if k <= 12 else 13
        st[(b, o)][0] += int(k == n); st[(b, o)][1] += 1
res = {}
for o in (0, 1, 2):
    e = sum(st[(b, o)][0] for b in range(2, 14)); a = sum(st[(b, o)][1] for b in range(2, 14)); res[f'o={o}'] = dict(ended=e, at_risk=a, hazard=round(e / a, 4) if a else None)
OUT['hazard_by_obligation_state_all_positions'] = res
OUT['hazard_by_state_and_position'] = {f'pos{b}': {f'o={o}': (round(st[(b, o)][0] / st[(b, o)][1], 3) if st[(b, o)][1] >= 80 else None) for o in (0, 1, 2)} for b in (3, 5, 8, 12)}
json.dump(OUT, open('chase_7.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
