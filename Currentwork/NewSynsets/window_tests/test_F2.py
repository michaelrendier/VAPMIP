#!/usr/bin/env python3
"""test_F2.py -- F2 exactly as in PREREG_F.md (590911b). Mutual information against distance; shuffled-within-file baseline; 10-block jackknife. Writes out_F2.json."""
import sys, json, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import doclib
from nltk.corpus import brown
SEED = 20261218
GRID = [1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 128]
FIT = [2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64]
NB = 10
def mi_from(J):
    J = J.astype(float); s = J.sum()
    if s == 0: return np.nan
    p = J / s; px = p.sum(1, keepdims=True); py = p.sum(0, keepdims=True); m = p > 0
    return float((p[m] * np.log2(p[m] / (px @ py)[m])).sum())
def analyse(name, docs, V):
    """docs: list of int arrays (tokens already mapped to 0..V-1)."""
    rng = np.random.default_rng(SEED)
    raw = np.zeros((NB, len(GRID), V * V), np.int32); base = np.zeros_like(raw)
    for i, x in enumerate(docs):
        b = i % NB; xs = rng.permutation(x)
        for gi, d in enumerate(GRID):
            if len(x) > d:
                raw[b, gi] += np.bincount(x[:-d] * V + x[d:], minlength=V * V).astype(np.int32)
                base[b, gi] += np.bincount(xs[:-d] * V + xs[d:], minlength=V * V).astype(np.int32)
    def curve(excl):
        sel = [b for b in range(NB) if b != excl]
        return np.array([mi_from(raw[sel, gi].sum(0).reshape(V, V)) - mi_from(base[sel, gi].sum(0).reshape(V, V)) for gi in range(len(GRID))]), \
               np.array([mi_from(raw[sel, gi].sum(0).reshape(V, V)) for gi in range(len(GRID))]), np.array([mi_from(base[sel, gi].sum(0).reshape(V, V)) for gi in range(len(GRID))])
    full, rawc, basec = curve(-1)
    def fits(c):
        pts = [(d, c[GRID.index(d)]) for d in FIT if c[GRID.index(d)] > 0]
        if len(pts) < 5: return None
        d = np.array([p[0] for p in pts], float); y = np.log10([p[1] for p in pts])
        def r2(x):
            A = np.vstack([x, np.ones_like(x)]).T; coef, res, *_ = np.linalg.lstsq(A, y, rcond=None)
            pred = A @ coef; return float(coef[0]), float(1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum())
        sp, rp = r2(np.log10(d)); se, re_ = r2(d)
        return {'alpha_power': -sp, 'R2_power': rp, 'slope_semilog': se, 'R2_exp': re_, 'points': len(pts)}
    f_full = fits(full)
    jk = [fits(curve(b)[0]) for b in range(NB)]; al = np.array([j['alpha_power'] for j in jk if j])
    se = float(np.sqrt((len(al) - 1) / len(al) * ((al - al.mean()) ** 2).sum())) if len(al) > 2 else float('nan')
    steps = [full[i + 1] < full[i] for i in range(GRID.index(64))]
    out = {'tokens': int(sum(len(x) for x in docs)), 'docs': len(docs), 'V': V,
           'corrected_MI_bits': {str(d): float(full[i]) for i, d in enumerate(GRID)}, 'raw_MI_bits': {str(d): float(rawc[i]) for i, d in enumerate(GRID)},
           'shuffle_baseline_bits': {str(d): float(basec[i]) for i, d in enumerate(GRID)},
           'fit': f_full, 'alpha_jackknife_se': se, 'alpha_ci95': [f_full['alpha_power'] - 1.96 * se, f_full['alpha_power'] + 1.96 * se] if f_full else None,
           'H_F2a_fraction_of_steps_falling_1_to_64': float(np.mean(steps)), 'H_F2b_power_beats_exp': bool(f_full and f_full['R2_power'] > f_full['R2_exp'])}
    if f_full:
        lo, hi = out['alpha_ci95']; out['H_F2c_excludes_2'] = bool(not (lo <= 2 <= hi)); out['H_F2c_excludes_4'] = bool(not (lo <= 4 <= hi))
    print(name, json.dumps({k: out[k] for k in ('tokens', 'fit', 'alpha_ci95', 'H_F2a_fraction_of_steps_falling_1_to_64', 'H_F2b_power_beats_exp')}), flush=True)
    return out
def to_ids(streams, V):
    cnt = collections.Counter(w for s in streams for w in s); top = {w: i for i, (w, _) in enumerate(cnt.most_common(V - 1))}
    return [np.array([top.get(w, V - 1) for w in s], np.int64) for s in streams]
res = {}
# Brown: words, tags, content-word stream
bw, bt, bc = [], [], []
for fid in brown.fileids():
    tw = brown.tagged_words(fid, tagset='universal')
    bw.append([w.lower() for w, t in tw if w.isalpha()]); bt.append([t for w, t in tw])
    bc.append([w.lower() for w, t in tw if w.isalpha() and t in ('NOUN', 'VERB', 'ADJ', 'ADV')])
tagset = sorted({t for s in bt for t in s}); tid = {t: i for i, t in enumerate(tagset)}
res['Brown_words'] = analyse('Brown_words', to_ids(bw, 501), 501)
res['Brown_content_words'] = analyse('Brown_content_words', to_ids(bc, 501), 501)
res['Brown_tags'] = analyse('Brown_tags', [np.array([tid[t] for t in s], np.int64) for s in bt], len(tagset))
for name in doclib.SOURCES:
    docs = doclib.load_docs(name); res[name] = analyse(name, to_ids([t for _, t in docs], 501), 501)
(HERE / 'out_F2.json').write_text(json.dumps(res, indent=1)); print('done')
