#!/usr/bin/env python3
"""test_F1.py -- F1 exactly as in PREREG_F.md (590911b). Leave-one-lemma-out class transfer. Writes out_F1.json."""
import sys, json, math, collections, glob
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
syn_top = collections.defaultdict(set)
def walk(c, top):
    for m in c.findall('MEMBERS/MEMBER'):
        for k in (m.get('wn') or '').split():
            try: syn_top[wn.lemma_from_key(k + '::').synset().name()].add(top)
            except Exception: pass
    for s in c.findall('SUBCLASSES/VNSUBCLASS'): walk(s, top)
for fn in sorted(glob.glob(str(VN / '*.xml'))):
    r = ET.parse(fn).getroot(); walk(r, r.get('ID'))
rows = []                                     # (lemma, synset, y)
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
    for t, x in enumerate(seq):
        if x[0] != 'L' or x[4] != 'v' or x[2] not in syn_top: continue
        nxt = seq[t + 1] if t + 1 < len(seq) else ('E',)
        y = '<END>' if nxt[0] == 'E' else (nxt[1] if nxt[0] == 'U' else '<content:%s>' % nxt[4])
        rows.append((x[3], x[2], y))
lemma_rows = collections.defaultdict(list)
for i, (l, s, y) in enumerate(rows): lemma_rows[l].append(i)
lemmas = sorted(l for l, ix in lemma_rows.items() if len(ix) >= 20)
ys = sorted({r[2] for r in rows}); yi = {y: i for i, y in enumerate(ys)}; Y = np.array([yi[r[2]] for r in rows]); K = len(ys)
w19 = {}
def w19of(s):
    if s not in w19: w19[s] = tuple(wb.raw_context_vector(wn.synset(s)))
    return w19[s]
def ctx_of(kind, assign=None):
    out = []
    for l, s, y in rows:
        if kind == 'none': out.append(0)
        elif kind == 'vn': out.append(tuple(sorted(syn_top[s])) if assign is None else assign[s])
        elif kind == 'wn19': out.append(w19of(s))
    return out
def lolo(ctx, want_kl=True):
    """per-lemma LOLO cost arrays (bits per held-out token) with PPM-C; ctx = list of context labels, one per token."""
    tot = collections.defaultdict(lambda: collections.Counter())
    for i, c in enumerate(ctx): tot[c][Y[i]] += 1
    uni = np.bincount(Y, minlength=K + 1).astype(float)
    res = {}; kl = {}
    for L in lemmas:
        ix = lemma_rows[L]
        own_uni = np.bincount(Y[ix], minlength=K + 1).astype(float)
        u = uni - own_uni; P0 = (u + .5) / (u.sum() + .5 * (K + 1))
        own = collections.defaultdict(collections.Counter)
        for i in ix: own[ctx[i]][Y[i]] += 1
        adj = {}
        for c, oc in own.items():
            m = dict(tot[c])
            for y, n in oc.items():
                m[y] -= n
                if m[y] == 0: del m[y]
            adj[c] = (m, sum(m.values()), len(m))
        bits = []; mix = collections.defaultdict(float)
        for i in ix:
            m, N, d = adj[ctx[i]]
            p = (m.get(Y[i], 0) / (N + d) + d / (N + d) * P0[Y[i]]) if N > 0 else P0[Y[i]]
            bits.append(-math.log2(p))
        res[L] = np.array(bits)
        if not want_kl: continue
        # KL(lemma empirical || pooled class) and || global, on the lemma's own support
        q = collections.Counter(Y[ix]); nq = sum(q.values()); klc = klg = 0.0
        for y, n in q.items():
            pc = np.mean([((adj[ctx[i]][0].get(y, 0) / (adj[ctx[i]][1] + adj[ctx[i]][2]) + adj[ctx[i]][2] / (adj[ctx[i]][1] + adj[ctx[i]][2]) * P0[y]) if adj[ctx[i]][1] > 0 else P0[y]) for i in ix])
            klc += n / nq * math.log2((n / nq) / pc); klg += n / nq * math.log2((n / nq) / P0[y])
        kl[L] = (klc, klg)
    return res, kl
base, klb = lolo(ctx_of('none'))
vn, klv = lolo(ctx_of('vn'))
wn19r, klw = lolo(ctx_of('wn19'))
ntok = np.array([len(lemma_rows[L]) for L in lemmas], float)
def micro(r): return sum(r[L].sum() for L in lemmas) / ntok.sum()
out = {'linked_verb_tokens': len(rows), 'lemmas_used(>=20 tokens)': len(lemmas), 'held_out_tokens': int(ntok.sum()),
       'bits': {'none': micro(base), 'VNtop': micro(vn), 'WN19': micro(wn19r)}, 'gain': {'VNtop': micro(base) - micro(vn), 'WN19': micro(base) - micro(wn19r)}}
# null: class labels shuffled across the linked synsets
rng = np.random.default_rng(SEED); syns = sorted(syn_top); lab = [tuple(sorted(syn_top[s])) for s in syns]; ng = []
for _ in range(20):
    p = rng.permutation(len(lab)); assign = {syns[i]: lab[p[i]] for i in range(len(syns))}
    r, _ = lolo(ctx_of('vn', assign), want_kl=False); ng.append(micro(base) - micro(r))
ng = np.array(ng); out['null_gain'] = {'mean': float(ng.mean()), 'p99': float(np.percentile(ng, 99)), 'max': float(ng.max())}
out['H_F1a_above_null_p99'] = bool(out['gain']['VNtop'] > np.percentile(ng, 99))
idx = np.random.default_rng(SEED).integers(0, len(lemmas), (1000, len(lemmas)))
sb = np.array([base[L].sum() for L in lemmas]); sv = np.array([vn[L].sum() for L in lemmas]); sw = np.array([wn19r[L].sum() for L in lemmas])
def ci(a, b): d = (a[idx].sum(1) - b[idx].sum(1)) / ntok[idx].sum(1); return {'obs': float((a.sum() - b.sum()) / ntok.sum()), 'lo': float(np.percentile(d, 2.5)), 'hi': float(np.percentile(d, 97.5))}
out['H_F1b_bits_saved_VNtop_vs_WN19'] = ci(sw, sv)
out['VNtop_gain_ci'] = ci(sb, sv); out['WN19_gain_ci'] = ci(sb, sw)
frac = np.array([1 - klv[L][0] / klv[L][1] if klv[L][1] > 0 else np.nan for L in lemmas]); fr = frac[~np.isnan(frac)]
bs = [np.median(fr[np.random.default_rng(i).integers(0, len(fr), len(fr))]) for i in range(1000)]
out['H_F1c_fraction_of_deviation_explained_by_class'] = {'median': float(np.median(fr)), 'ci': [float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], 'share_of_lemmas_positive': float((fr > 0).mean()), 'n': int(len(fr))}
# anomalies: by lemma size and by class-size
sizes = ntok; small = sizes < np.median(sizes)
out['gain_by_lemma_size_half'] = {'smaller_half': float((sb[small].sum() - sv[small].sum()) / ntok[small].sum()), 'larger_half': float((sb[~small].sum() - sv[~small].sum()) / ntok[~small].sum())}
worst = sorted(lemmas, key=lambda L: -(vn[L].mean() - base[L].mean()))[:10]; best = sorted(lemmas, key=lambda L: (vn[L].mean() - base[L].mean()))[:10]
out['lemmas_class_helps_most'] = [(L, len(lemma_rows[L]), round(float(base[L].mean() - vn[L].mean()), 2)) for L in best]
out['lemmas_class_hurts_most'] = [(L, len(lemma_rows[L]), round(float(base[L].mean() - vn[L].mean()), 2)) for L in worst]
(HERE / 'out_F1.json').write_text(json.dumps(out, indent=1, default=str)); print(json.dumps(out, indent=1, default=str))
