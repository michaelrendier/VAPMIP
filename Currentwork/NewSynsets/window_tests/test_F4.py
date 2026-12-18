#!/usr/bin/env python3
"""test_F4.py -- F4 exactly as in PREREG_F.md (590911b). Writes out_F4.json."""
import json, collections, sys
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr, mannwhitneyu
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
import wordnet_boxkite as wb
from nltk.corpus import brown, wordnet as wn
SEED = 20261218
TAGS = sorted({t for s in brown.tagged_sents(tagset='universal') for _, t in s}) + ['B']
ti = {t: i for i, t in enumerate(TAGS)}; K = len(TAGS)
ctx = collections.defaultdict(list); tagc = collections.defaultdict(collections.Counter)
for s in brown.tagged_sents(tagset='universal'):
    for i, (w, t) in enumerate(s):
        if not w.isalpha(): continue
        w = w.lower(); p = ti[s[i - 1][1]] if i else ti['B']; n = ti[s[i + 1][1]] if i + 1 < len(s) else ti['B']
        ctx[w].append((p, n)); tagc[w][t] += 1
rng = np.random.default_rng(SEED)
def H(c):
    c = c[c > 0]; p = c / c.sum(); return float(-(p * np.log2(p)).sum())
def js(a, b):
    a = a / a.sum(); b = b / b.sum(); m = .5 * (a + b)
    def kl(x, y): z = x > 0; return float((x[z] * np.log2(x[z] / y[z])).sum())
    return .5 * kl(a, m) + .5 * kl(b, m)
POSMAP = {'NOUN': 'n', 'VERB': 'v', 'ADJ': 'a', 'ADV': 'r'}
rows = []
for w, lst in ctx.items():
    if len(lst) < 100: continue
    pos = tagc[w].most_common(1)[0][0]
    if pos not in POSMAP: continue
    ss = wn.synsets(w, pos=POSMAP[pos])
    if not ss: continue
    arr = np.array(lst); br = []; asy = []
    for _ in range(50):
        sub = arr[rng.choice(len(arr), 100, replace=False)]
        J = np.zeros((K, K)); np.add.at(J, (sub[:, 0], sub[:, 1]), 1)
        br.append(H(J.ravel())); asy.append(js(J.sum(1), J.sum(0)))
    rv = wb.raw_context_vector(ss[0])
    rows.append({'w': w, 'pos': pos, 'breadth': float(np.mean(br)), 'asym': float(np.mean(asy)), 'n_senses': len(ss), 'area19': int(sum(rv)),
                 'depth': (ss[0].min_depth() if pos in ('NOUN', 'VERB') else np.nan), 'tokens': len(lst)})
out = {'words': len(rows), 'by_pos': dict(collections.Counter(r['pos'] for r in rows))}
def corr(sel, feat):
    x = np.array([r['breadth'] for r in sel]); y = np.array([r[feat] for r in sel], float); ok = ~np.isnan(y)
    x, y = x[ok], y[ok]
    if len(x) < 10: return None
    rho = spearmanr(x, y).correlation; null = [spearmanr(x, rng.permutation(y)).correlation for _ in range(1000)]
    return {'n': int(len(x)), 'rho': float(rho), 'null_p01': float(np.percentile(null, 1)), 'null_p99': float(np.percentile(null, 99)), 'outside_null_98': bool(rho > np.percentile(null, 99) or rho < np.percentile(null, 1))}
for feat in ('n_senses', 'area19', 'depth'):
    out['breadth_vs_' + feat] = {'all': corr(rows, feat)}
    for pos in ('NOUN', 'VERB', 'ADJ', 'ADV'):
        out['breadth_vs_' + feat][pos] = corr([r for r in rows if r['pos'] == pos], feat)
nn = [r['asym'] for r in rows if r['pos'] == 'NOUN']; vv = [r['asym'] for r in rows if r['pos'] == 'VERB']
u = mannwhitneyu(nn, vv)
out['asymmetry'] = {'noun_median': float(np.median(nn)), 'verb_median': float(np.median(vv)), 'n_noun': len(nn), 'n_verb': len(vv), 'mannwhitney_p': float(u.pvalue)}
out['breadth_by_pos_median'] = {p: float(np.median([r['breadth'] for r in rows if r['pos'] == p])) for p in ('NOUN', 'VERB', 'ADJ', 'ADV')}
out['breadth_vs_frequency_check_spearman'] = float(spearmanr([r['breadth'] for r in rows], [r['tokens'] for r in rows]).correlation)
out['extremes'] = {'broadest': [(r['w'], r['pos'], round(r['breadth'], 2)) for r in sorted(rows, key=lambda r: -r['breadth'])[:12]],
                   'narrowest': [(r['w'], r['pos'], round(r['breadth'], 2)) for r in sorted(rows, key=lambda r: r['breadth'])[:12]]}
(HERE / 'out_F4.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
