#!/usr/bin/env python3
"""chase_verbs.py -- EXPLORATORY, post-hoc (written after TEST B2 showed the bag does not help verbs). No hypothesis registered.
Verb targets only, fold %5==1 as in B2, skip rule as in B2. Context variants for a verb target:
  bag    the B2 bag (15+15 content words)
  obj_w  the nearest NOUN to the right and the nearest NOUN to the left within 6 content items, as words (an object/subject proxy)
  obj_c  the same two nouns replaced by the WordNet lexicographer class of their FIRST sense (what a stream could know; the gold sense of a neighbour is NOT used)
  obj_wc both of the above
Neighbour POS comes from SemCor's labels (INPUT, as in PREREG.md). Compared with the train frequency prior, paired bootstrap over test files."""
import sys, math, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_tests as W
def is_test(f): return f % 5 == 1
files, wn = W.load_semcor()
cc = {}
def cands(n, p):
    k = (n, p)
    if k not in cc: cc[k] = [s.name() for s in wn.synsets(n, pos=p if p != 's' else 'a')]
    return cc[k]
lexc = {}
def lexclass(lemma):
    if lemma not in lexc:
        ss = wn.synsets(lemma.replace(' ', '_'), pos='n'); lexc[lemma] = ss[0].lexname() if ss else None
    return lexc[lemma]
tg = []
for f, items in enumerate(files):
    for i, (surf, gold, lem, pos, si) in enumerate(items):
        if pos != 'v': continue
        cs = cands(lem, pos)
        if len(cs) >= 2 and gold in cs: tg.append((f, i, gold, cs))
tr = [t for t in tg if not is_test(t[0])]; te = [t for t in tg if is_test(t[0])]
def feats(f, i):
    it = files[f]; out = {'bag': [c for c, d, s in W.windows(it, i)], 'obj_w': [], 'obj_c': []}
    for side, rng_ in (('R', range(i + 1, min(len(it), i + 7))), ('L', range(i - 1, max(-1, i - 7), -1))):
        for j in rng_:
            if it[j][3] == 'n':
                out['obj_w'].append((side, it[j][0]))
                lc = lexclass(it[j][2]);
                if lc: out['obj_c'].append((side, lc))
                break
    out['obj_wc'] = out['obj_w'] + out['obj_c']
    return out
K = ('bag', 'obj_w', 'obj_c', 'obj_wc')
prior = collections.Counter(); tab = {k: collections.defaultdict(collections.Counter) for k in K}
for f, i, g, cs in tr:
    prior[g] += 1; fe = feats(f, i)
    for k in K:
        for x in fe[k]: tab[k][g][x] += 1
Vs = {k: {x for cn in tab[k].values() for x in cn} for k in K}; T = {k: {s: sum(c.values()) for s, c in tab[k].items()} for k in K}
def lpp(s, cs): return math.log((prior[s] + .5) / (sum(prior[x] for x in cs) + .5 * len(cs)))
def lpc(k, s, keys):
    cn = tab[k].get(s); den = T[k].get(s, 0) + .5 * len(Vs[k])
    return sum(math.log(((cn[x] if cn else 0) + .5) / den) for x in keys)
corr = {m: collections.defaultdict(int) for m in ('prior',) + K}; cnt = collections.defaultdict(int); have = [0, 0]
for f, i, g, cs in te:
    fe = feats(f, i); pri = {s: lpp(s, cs) for s in cs}
    cnt[f] += 1
    corr['prior'][f] += max(cs, key=lambda s: (pri[s], -cs.index(s))) == g
    for k in K:
        ks = [x for x in fe[k] if x in Vs[k]]
        if k == 'obj_w': have[0] += bool(ks); have[1] += 1
        corr[k][f] += max(cs, key=lambda s: (pri[s] + lpc(k, s, ks), -cs.index(s))) == g
fids = sorted(cnt); N = np.array([cnt[f] for f in fids], float)
C = {m: np.array([corr[m][f] for f in fids], float) for m in corr}
idx = np.random.default_rng(W.SEED).integers(0, len(fids), (W.B_BOOT, len(fids)))
print('verb test targets', int(N.sum()), 'train', len(tr), '; share of targets with a known object/subject noun feature: %.3f' % (have[0] / have[1]))
for m in C:
    d = C[m][idx].sum(1) / N[idx].sum(1) - C['prior'][idx].sum(1) / N[idx].sum(1)
    print('%-6s accuracy %.4f  vs prior %+.4f  CI [%+.4f, %+.4f]' % (m, C[m].sum() / N.sum(), C[m].sum() / N.sum() - C['prior'].sum() / N.sum(), np.percentile(d, 2.5), np.percentile(d, 97.5)))
