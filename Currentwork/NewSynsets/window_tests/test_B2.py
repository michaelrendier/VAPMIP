#!/usr/bin/env python3
"""test_B2.py -- TEST B2 exactly as written in PREREG_B2.md (committed 404e235 before this ran). Writes out_B2.json."""
import sys, json, math, random, collections
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import window_tests as W

HERE = Path(__file__).resolve().parent
def is_test(f): return f % 5 == 1

files, wn = W.load_semcor()
cc = {}
def cands(n, p):
    k = (n, p)
    if k not in cc: cc[k] = [s.name() for s in wn.synsets(n, pos=p if p != 's' else 'a')]
    return cc[k]
tg = []; dropped = collections.Counter()
for f, items in enumerate(files):
    for i, (surf, gold, lem, pos, si) in enumerate(items):
        cs = cands(lem, pos)
        if len(cs) < 2: dropped['unambiguous'] += 1; continue
        if gold not in cs: dropped['gold_not_in_candidates'] += 1; continue
        tg.append((f, i, gold, cs))
tr = [t for t in tg if not is_test(t[0])]; te = [t for t in tg if is_test(t[0])]

KINDS = ('bag', 'off', 'sent', 'back', 'fwd', 'w3', 'w7')
def keys_for(kind, w):
    if kind == 'bag': return [c for c, d, s in w]
    if kind == 'off': return [(c, d) for c, d, s in w]
    if kind == 'sent': return [c for c, d, s in w if s]
    if kind == 'back': return [c for c, d, s in w if d < 0]
    if kind == 'fwd': return [c for c, d, s in w if d > 0]
    if kind == 'w3': return [c for c, d, s in w if abs(d) <= 3]
    if kind == 'w7': return [c for c, d, s in w if abs(d) <= 7]
prior = collections.Counter(); tab = {k: collections.defaultdict(collections.Counter) for k in KINDS}
for f, i, g, cs in tr:
    prior[g] += 1
    w = W.windows(files[f], i)
    for k in KINDS:
        for key in keys_for(k, w): tab[k][g][key] += 1
Vset = {k: {x for cn in tab[k].values() for x in cn} for k in KINDS}
V = {k: len(Vset[k]) for k in KINDS}
T = {k: {s: sum(cn.values()) for s, cn in tab[k].items()} for k in KINDS}

def lp_prior(s, cs): return math.log((prior[s] + .5) / (sum(prior[x] for x in cs) + .5 * len(cs)))
def lp_ctx(kind, s, keys):
    cn = tab[kind].get(s); den = T[kind].get(s, 0) + .5 * V[kind]
    return sum(math.log(((cn[k] if cn else 0) + .5) / den) for k in keys)

rng = random.Random(W.SEED); idxs = list(range(len(te)))
models = ['N0_first', 'N1_prior', 'N2_bag', 'N2b_back', 'N2f_fwd', 'N3_offset', 'N4_sentence', 'N5_control', 'N2g_geomean', 'N2w3', 'N2w7']
corr = {m: collections.defaultdict(int) for m in models}; cnt = collections.defaultdict(int)
cat = {}                                                   # per-category tallies: (kind, value) -> model -> [ok, n]
def tally(kind, val, m, ok):
    d = cat.setdefault((kind, val), {}); x = d.setdefault(m, [0, 0]); x[0] += ok; x[1] += 1
cornoun = {m: collections.defaultdict(int) for m in models}; corverb = {m: collections.defaultdict(int) for m in models}
nnoun = collections.defaultdict(int); nverb = collections.defaultdict(int)
skip = [0, 0]
for n_, (f, i, g, cs) in enumerate(te):
    w = W.windows(files[f], i)
    j = rng.choice(idxs)
    while j == n_ and len(te) > 1: j = rng.choice(idxs)
    wj = W.windows(files[te[j][0]], te[j][1])
    pri = {s: lp_prior(s, cs) for s in cs}
    kept = {}
    for k in KINDS:
        allk = keys_for(k, w); kk = [x for x in allk if x in Vset[k]]
        kept[k] = kk
        if k == 'bag': skip[0] += len(allk) - len(kk); skip[1] += len(allk)
    ctl = [x for x in keys_for('bag', wj) if x in Vset['bag']]
    def best(kind, ks, scale=1.0):
        return max(cs, key=lambda s: (pri[s] + scale * lp_ctx(kind, s, ks), -cs.index(s)))
    pred = {'N0_first': cs[0], 'N1_prior': max(cs, key=lambda s: (pri[s], -cs.index(s))),
            'N2_bag': best('bag', kept['bag']), 'N2b_back': best('back', kept['back']), 'N2f_fwd': best('fwd', kept['fwd']),
            'N3_offset': best('off', kept['off']), 'N4_sentence': best('sent', kept['sent']), 'N5_control': best('bag', ctl),
            'N2g_geomean': best('bag', kept['bag'], 1.0 / max(1, len(kept['bag']))),
            'N2w3': best('w3', kept['w3']), 'N2w7': best('w7', kept['w7'])}
    pos = files[f][i][3]; pos = 'a' if pos == 's' else pos
    nb = '0' if prior[g] == 0 else ('1-4' if prior[g] < 5 else ('5-29' if prior[g] < 30 else '30+'))
    ns = '2' if len(cs) == 2 else ('3-5' if len(cs) <= 5 else '6+')
    cnt[f] += 1
    if pos == 'n': nnoun[f] += 1
    if pos == 'v': nverb[f] += 1
    for m in models:
        ok = pred[m] == g
        corr[m][f] += ok
        if pos == 'n': cornoun[m][f] += ok
        if pos == 'v': corverb[m][f] += ok
        tally('pos', pos, m, ok); tally('senses', ns, m, ok); tally('gold_train_count', nb, m, ok)
fids = sorted(cnt)
N = np.array([cnt[f] for f in fids], float)
Nn = np.array([nnoun[f] for f in fids], float); Nv = np.array([nverb[f] for f in fids], float)
C = {m: np.array([corr[m][f] for f in fids], float) for m in models}
Cn = {m: np.array([cornoun[m][f] for f in fids], float) for m in models}
Cv = {m: np.array([corverb[m][f] for f in fids], float) for m in models}
idx = np.random.default_rng(W.SEED).integers(0, len(fids), (W.B_BOOT, len(fids)))
def diff(a, b, CC=C, NN=N):
    d = (CC[a][idx].sum(1) / NN[idx].sum(1)) - (CC[b][idx].sum(1) / NN[idx].sum(1))
    return {'obs': float(CC[a].sum() / NN.sum() - CC[b].sum() / NN.sum()), 'lo': float(np.percentile(d, 2.5)), 'hi': float(np.percentile(d, 97.5))}
res = {'targets': len(tg), 'train': len(tr), 'test': len(te), 'test_files': len(fids), 'dropped': dict(dropped), 'keys': V,
       'window_items_skipped_share': skip[0] / skip[1],
       'accuracy': {m: float(C[m].sum() / N.sum()) for m in models},
       'H': {'H1 N2-N1': diff('N2_bag', 'N1_prior'), 'H2 N2-N5': diff('N2_bag', 'N5_control'), 'H3 N3-N2': diff('N3_offset', 'N2_bag'),
             'H4 N2-N4': diff('N2_bag', 'N4_sentence'), 'H5a N2-N2b': diff('N2_bag', 'N2b_back'), 'H5b N2-N2f': diff('N2_bag', 'N2f_fwd'),
             'H6 verbs N2-N1': diff('N2_bag', 'N1_prior', Cv, Nv), 'H7 nouns N2-N1': diff('N2_bag', 'N1_prior', Cn, Nn),
             'desc N2g-N1': diff('N2g_geomean', 'N1_prior'), 'desc N2w3-N1': diff('N2w3', 'N1_prior'), 'desc N2w7-N1': diff('N2w7', 'N1_prior')},
       'breakdown': {f'{k}={v}': {m: [round(a / b, 4), b] for m, (a, b) in d.items() if m in ('N0_first', 'N1_prior', 'N2_bag', 'N5_control')} for (k, v), d in sorted(cat.items())}}
(HERE / 'out_B2.json').write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
