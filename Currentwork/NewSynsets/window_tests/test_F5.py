#!/usr/bin/env python3
"""test_F5.py -- F5 exactly as in PREREG_F.md (590911b). Writes out_F5.json."""
import sys, json, collections
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import doclib
from nltk.corpus import brown
SEED = 20261218
NARR = ['fiction', 'adventure', 'romance', 'mystery', 'science_fiction']; DISS = ['learned', 'government']
def bw(fid): return [w.lower() for w in brown.words(fid) if w.isalpha()]
files = {c: [bw(f) for f in brown.fileids(categories=c)] for c in brown.categories()}
rng = np.random.default_rng(SEED); out = {}
# (a) split-half reliability of the log-odds
A = [d for c in NARR for d in files[c]]; B = [d for c in DISS for d in files[c]]
tot = collections.Counter(); 
for d in A + B: tot.update(d)
bins = [(5, 9), (10, 19), (20, 49), (50, 99), (100, 499), (500, 10**9)]
words = [w for w, n in tot.items() if n >= 5]
rel = {b: [] for b in bins}
def counts(docs):
    c = collections.Counter()
    for d in docs: c.update(d)
    return c
for _ in range(20):
    pa = rng.permutation(len(A)); pb = rng.permutation(len(B)); ha = len(A) // 2; hb = len(B) // 2
    halves = []
    for sa, sb in ((pa[:ha], pb[:hb]), (pa[ha:], pb[hb:])):
        ca = counts([A[i] for i in sa]); cb = counts([B[i] for i in sb])
        halves.append({w: np.log((cb[w] + .5) / (ca[w] + .5)) for w in words})
    for b in bins:
        ws = [w for w in words if b[0] <= tot[w] <= b[1]]
        if len(ws) > 20: rel[b].append(spearmanr([halves[0][w] for w in ws], [halves[1][w] for w in ws]).correlation)
out['a_split_half_spearman_by_total_count'] = {f'{b[0]}-{b[1] if b[1] < 10**9 else "inf"}': {'mean': float(np.mean(v)), 'n_words_last': len([w for w in words if b[0] <= tot[w] <= b[1]])} for b, v in rel.items()}
means = [np.mean(rel[b]) for b in bins]; out['a_monotone_rise'] = bool(all(means[i] < means[i + 1] for i in range(len(means) - 1)))
# (c) the S = 0 state: dissertation tokens whose word never appears in narrative
cA = counts(A); nB = sum(len(d) for d in B)
out['c_share_of_dissertation_tokens_with_n_A_zero'] = sum(1 for d in B for w in d if cA[w] == 0) / nB
out['c_share_of_dissertation_types_with_n_A_zero'] = len([w for w in counts(B) if cA[w] == 0]) / len(counts(B))
# (b) Good-Turing calibration on 15 Brown categories + 3 Documents corpora
corp = {c: files[c] for c in files}
for name in doclib.SOURCES:
    toks = [t for _, tt in doclib.load_docs(name) for t in tt]
    n = len(toks) // 40; corp[name] = [toks[i * n:(i + 1) * n] for i in range(40)]
res = {}
for name, docs in corp.items():
    errs = []; preds = []; obss = []
    for _ in range(20):
        p = rng.permutation(len(docs)); k = max(1, int(round(.8 * len(docs)))); tr = [docs[i] for i in p[:k]]; te = [docs[i] for i in p[k:]]
        if not te: continue
        c = counts(tr); N = sum(c.values()); N1 = sum(1 for v in c.values() if v == 1)
        ntok = sum(len(d) for d in te); obs = sum(1 for d in te for w in d if w not in c) / ntok
        preds.append(N1 / N); obss.append(obs)
    res[name] = {'pred': float(np.mean(preds)), 'obs': float(np.mean(obss)), 'abs_err': float(np.mean(np.abs(np.array(preds) - np.array(obss)))), 'docs': len(docs)}
names = list(res); obs_all = np.array([res[n]['obs'] for n in names])
const_err = np.array([abs(np.mean(np.delete(obs_all, i)) - obs_all[i]) for i in range(len(names))])
gt_err = np.array([abs(res[n]['pred'] - res[n]['obs']) for n in names])
d = const_err - gt_err; ix = np.random.default_rng(SEED).integers(0, len(names), (1000, len(names)))
out['b_per_corpus'] = res
out['b_mean_abs_error_goodturing'] = float(gt_err.mean()); out['b_mean_abs_error_constant_leave_one_corpus_out'] = float(const_err.mean())
out['b_paired_const_minus_GT'] = {'obs': float(d.mean()), 'lo': float(np.percentile(d[ix].mean(1), 2.5)), 'hi': float(np.percentile(d[ix].mean(1), 97.5))}
out['b_signed_error_pred_minus_obs_mean'] = float(np.mean([res[n]['pred'] - res[n]['obs'] for n in names]))
(HERE / 'out_F5.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
