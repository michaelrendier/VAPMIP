#!/usr/bin/env python3
"""chase_F3.py -- POST-HOC chase of F3: the VerbNet-only license violated MORE often (47.0%) than a shuffle of the observed patterns (42.2%); the shipped license (VerbNet + PropBank arity + copulars) violated 9.7%.
Which part of the shipped license carries the information? Licensed-set variants built from the same frame_of() pieces; same clauses (EWT, all splits, verb known)."""
import sys, json, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from engine.grammar import conllu, shadow, frames
rows = []
for split in ('train', 'dev', 'test'):
    for s in conllu.read(conllu.EWT[split]):
        sh = shadow.reduce(s)
        if sh is None: continue
        fr = frames.frame_of(sh.verb_lemma)
        if not fr['known']: continue
        vn = set(fr['vn_patterns'].keys()); cop = set(frames.COPULAR.get(sh.verb_lemma, []))
        a = fr['pb_argmax']; pb = set()
        if a >= 0: pb.add('SV')
        if a >= 1: pb.add('SVO')
        if a >= 3: pb.add('SVOO')
        rows.append((sh.verb_lemma, sh.pattern, {'VN': vn, 'VN+copular': vn | cop, 'PB_arity': pb, 'VN+PB': vn | pb, 'shipped': set(fr['licensed_patterns'])}))
rng = np.random.default_rng(20261218); out = {'n_known_clauses': len(rows)}
for name in ('VN', 'VN+copular', 'PB_arity', 'VN+PB', 'shipped'):
    obs = [r[1] for r in rows]; lic = [r[2][name] for r in rows]
    viol = np.mean([o not in l for o, l in zip(obs, lic)])
    null = [np.mean([obs[p[i]] not in lic[i] for i in range(len(obs))]) for p in (rng.permutation(len(obs)) for _ in range(100))]
    empty = np.mean([len(l) == 0 for l in lic])
    out[name] = {'mean_size': float(np.mean([len(l) for l in lic])), 'empty_license_share': float(empty), 'violation': float(viol), 'null_mean': float(np.mean(null)), 'violation_over_null': float(viol / np.mean(null))}
# without 'be' (2,953 of the VN-only violations were be -> SVC)
nb = [r for r in rows if r[0] != 'be']
for name in ('VN', 'shipped'):
    obs = [r[1] for r in nb]; lic = [r[2][name] for r in nb]
    viol = np.mean([o not in l for o, l in zip(obs, lic)])
    null = [np.mean([obs[p[i]] not in lic[i] for i in range(len(obs))]) for p in (rng.permutation(len(obs)) for _ in range(100))]
    out['without_be_' + name] = {'n': len(nb), 'violation': float(viol), 'null_mean': float(np.mean(null))}
# how many VN-only clauses are observed SV while the verb's VerbNet list has no SV
sv = [r for r in rows if r[1] == 'SV']
out['SV_observed'] = {'n': len(sv), 'VN_lists_SV': float(np.mean(['SV' in r[2]['VN'] for r in sv])), 'VN_empty': float(np.mean([len(r[2]['VN']) == 0 for r in sv])), 'PB_lists_SV': float(np.mean(['SV' in r[2]['PB_arity'] for r in sv]))}
(HERE / 'out_F3_chase.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
