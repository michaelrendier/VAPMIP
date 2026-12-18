#!/usr/bin/env python3
"""test_E.py -- chase_E.py: POST-HOC chase of TEST E stack failure. Writes out_E_chase.json."""
import sys, json, math, collections, glob, zlib
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import wordnet_boxkite as wb
from nltk.corpus import wordnet as wn, semcor
from nltk.tree import Tree
SEED = 20261218
VN = HERE.parents[2] / 'datasets' / 'verbnet' / 'verbnet3.4'

# ── VerbNet: synset -> class set and shape sets (subclasses inherit the frames of their ancestors) ──
syn = {k: collections.defaultdict(set) for k in ('top', 'ps', 'full')}
def frame_shapes(f):
    ps = ''; full = []
    for p in f.findall('SEMANTICS/PRED'):
        ev = [a.get('value') for a in p.findall('ARGS/ARG') if a.get('type') == 'Event']
        k = ('P' if 'ë' in ev[0] else 'S') if ev else '?'
        ps += k; full.append(k + ('!' if p.get('bool') == '!' else '') + ':' + p.get('value'))
    return ps, '|'.join(full)
def walk(c, top, inh_ps, inh_full):
    ps_set = set(inh_ps); full_set = set(inh_full)
    for f in c.findall('FRAMES/FRAME'):
        ps, full = frame_shapes(f)
        if ps: ps_set.add(ps); full_set.add(full)
    for m in c.findall('MEMBERS/MEMBER'):
        for k in (m.get('wn') or '').split():
            try: s = wn.lemma_from_key(k + '::').synset().name()
            except Exception: continue
            syn['top'][s].add(top); syn['ps'][s] |= ps_set; syn['full'][s] |= full_set
    for s in c.findall('SUBCLASSES/VNSUBCLASS'): walk(s, top, ps_set, full_set)
for fn in sorted(glob.glob(str(VN / '*.xml'))):
    r = ET.parse(fn).getroot(); walk(r, r.get('ID'), set(), set())
linked = sorted(syn['top'])
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
res = {'linked_verb_synsets': len(linked)}
wcache = {}
def w19of(s):
    if s not in wcache: wcache[s] = tuple(wb.raw_context_vector(wn.synset(s)))
    return wcache[s]
res['fields_on_linked_synsets'] = {}
for name, fn_ in (('wn19', lambda s: w19of(s)), ('vn_top', lambda s: tuple(sorted(syn['top'][s]))),
                  ('vn_ps', lambda s: tuple(sorted(syn['ps'][s]))), ('vn_full', lambda s: tuple(sorted(syn['full'][s])))):
    c = collections.Counter(fn_(s) for s in linked); res['fields_on_linked_synsets'][name] = {'distinct': len(c), 'entropy_bits': H(c)}
all_ps = set().union(*syn['ps'].values()); all_full = set().union(*syn['full'].values())
res['distinct_frame_shapes'] = {'process_state_strings': len(all_ps), 'full_sequences': len(all_full)}

# ── the SemCor stream ──
toks = []
for fid in sorted(semcor.fileids()):
    seq = []
    for sent in semcor.tagged_sents(fid, tag='sem'):
        for it in sent:
            if isinstance(it, Tree):
                lab = it.label()
                if hasattr(lab, 'synset'):
                    sy = lab.synset(); seq.append(('L', ' '.join(it.leaves()).lower(), sy.name(), lab.name().lower(), 'a' if sy.pos() == 's' else sy.pos()))
                else: seq.append(('U', ' '.join(it.leaves()).lower()))
            else:
                for w in it: seq.append(('U', str(w).lower()))
        seq.append(('E',))
    toks.append(seq)
rows = []
for f, seq in enumerate(toks):
    for t, x in enumerate(seq):
        if x[0] != 'L' or x[4] != 'v' or x[2] not in syn['top']: continue
        nxt = seq[t + 1] if t + 1 < len(seq) else ('E',)
        y = '<END>' if nxt[0] == 'E' else (nxt[1] if nxt[0] == 'U' else '<content:%s>' % nxt[4])
        s = x[2]
        rows.append((f, {'none': 0, 'lemma': x[3], 'wn19': w19of(s), 'vn_top': tuple(sorted(syn['top'][s])),
                         'vn_ps': tuple(sorted(syn['ps'][s])), 'vn_full': tuple(sorted(syn['full'][s]))}, y))
def is_test(f): return f % 5 == 2
F = np.array([r[0] for r in rows]); te = np.array([is_test(f) for f in F]); tr = ~te
Y = [r[2] for r in rows]; itr = np.where(tr)[0]; ite = np.where(te)[0]
Ytr = [Y[i] for i in itr]; Yte = [Y[i] for i in ite]
yi = {}
for y in Ytr: yi.setdefault(y, len(yi))
K = len(yi); yte = np.array([yi.get(y, K) for y in Yte]); ytr = np.array([yi[y] for y in Ytr])
uni = np.bincount(ytr, minlength=K + 1).astype(float); P0 = (uni + .5) / (uni.sum() + .5 * (K + 1))

def model(ctx_all):
    ci = {}
    for i in itr: ci.setdefault(ctx_all[i], len(ci))
    M = np.zeros((len(ci) + 1, K + 1)); np.add.at(M, ([ci[ctx_all[i]] for i in itr], ytr), 1.0)
    return ci, M
def true_p(ci, M, ctx_te, yidx):
    c = np.array([ci.get(x, len(ci)) for x in ctx_te]); N = M.sum(1); d = (M > 0).sum(1)
    den = np.where(N[c] + d[c] > 0, N[c] + d[c], 1.0)
    p = M[c, yidx] / den + d[c] / den * P0[yidx]
    return np.where(N[c] == 0, P0[yidx], p), c
preds = ['lemma', 'wn19', 'vn_top', 'vn_ps', 'vn_full']
cost = {'none': -np.log2(P0[yte])}; out = {'tokens': len(rows), 'test_tokens': int(len(ite)), 'none': {'bits': float(cost['none'].mean())}}
models = {}; cte_ctx = {}
for pr in preds:
    C = [r[1][pr] for r in rows]; ci, M = model(C); models[pr] = (ci, M)
    ctx_te = [C[i] for i in ite]; cte_ctx[pr] = ctx_te
    p, _ = true_p(ci, M, ctx_te, yte); cost[pr] = -np.log2(p)
    gain = out['none']['bits'] - float(cost[pr].mean())
    rng = np.random.default_rng(SEED + zlib.crc32(pr.encode()) % 1000); ng = []
    for _ in range(2):
        perm = rng.permutation(len(C)); Cp = [C[i] for i in perm]; ci2, M2 = model(Cp)
        p2, _ = true_p(ci2, M2, [Cp[i] for i in ite], yte); ng.append(out['none']['bits'] - float((-np.log2(p2)).mean()))
    ng = np.array(ng)
    out[pr] = {'contexts_train': len(ci), 'bits': float(cost[pr].mean()), 'gain': gain, 'null_gain_mean': float(ng.mean()),
               'null_gain_p99': float(np.percentile(ng, 99)), 'adjusted_gain': gain - float(ng.mean()), 'above_null_p99': bool(gain > np.percentile(ng, 99))}

# ── CHASE: three ways to combine P_wn19 and P_vn_top (equal weights, no fitted constant) and a joint context ──
def rows_p(pr, idx_batch):
    ci, M = models[pr]; N = M.sum(1); d = (M > 0).sum(1)
    c = np.array([ci.get(cte_ctx[pr][i], len(ci)) for i in idx_batch])
    den = np.where(N[c] + d[c] > 0, N[c] + d[c], 1.0)[:, None]
    P = M[c] / den + (d[c][:, None] / den) * P0[None, :]
    return np.where((N[c] == 0)[:, None], P0[None, :], P)
comb = {k: np.zeros(len(ite)) for k in ('product_over_P0', 'mixture_half', 'geometric_pool_half')}
for a in range(0, len(ite), 800):
    b = np.arange(a, min(len(ite), a + 800)); ar = np.arange(len(b))
    Pw = rows_p('wn19', b); Pv = rows_p('vn_top', b)
    S = Pw * Pv / P0[None, :]; S /= S.sum(1, keepdims=True); comb['product_over_P0'][b] = -np.log2(S[ar, yte[b]])
    comb['mixture_half'][b] = -np.log2((0.5 * Pw + 0.5 * Pv)[ar, yte[b]])
    G = np.sqrt(Pw * Pv); G /= G.sum(1, keepdims=True); comb['geometric_pool_half'][b] = -np.log2(G[ar, yte[b]])
for k, v in comb.items(): cost[k] = v
JC = [(r[1]['wn19'], r[1]['vn_top']) for r in rows]; ci, M = model(JC)
p, _ = true_p(ci, M, [JC[i] for i in ite], yte); cost['joint_context'] = -np.log2(p)
Fte = F[te]; fids = sorted(set(Fte)); fi = {f: np.where(Fte == f)[0] for f in fids}; n_f = np.array([len(fi[f]) for f in fids], float)
idx = np.random.default_rng(SEED).integers(0, len(fids), (1000, len(fids)))
def paired(a, b):
    ca = np.array([cost[a][fi[f]].sum() for f in fids]); cb = np.array([cost[b][fi[f]].sum() for f in fids])
    d = (cb[idx].sum(1) - ca[idx].sum(1)) / n_f[idx].sum(1)
    return {'obs': float((cb.sum() - ca.sum()) / n_f.sum()), 'lo': float(np.percentile(d, 2.5)), 'hi': float(np.percentile(d, 97.5))}
res = {'none_bits': float(cost['none'].mean()), 'bits': {k: float(cost[k].mean()) for k in cost},
       'gain': {k: float(cost['none'].mean() - cost[k].mean()) for k in cost if k != 'none'}}
for k in ('product_over_P0', 'mixture_half', 'geometric_pool_half', 'joint_context'):
    res['paired_bits_saved_vs_vn_top_' + k] = paired(k, 'vn_top'); res['paired_bits_saved_vs_wn19_' + k] = paired(k, 'wn19')
gw, gv = res['gain']['wn19'], res['gain']['vn_top']
res['sum_of_single_gains'] = gw + gv
(HERE / 'out_E_chase.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
