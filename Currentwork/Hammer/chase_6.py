#!/usr/bin/env python3
"""(i) Source of the low coverage: which samples does the min-adjacent-similarity path keep visiting?  (ii) D of PREREG: real sentences."""
import json, math
import numpy as np
from collections import Counter, defaultdict
src = open('hammer_model.py').read(); exec(src[:src.index("R = {k: [] for k in ('random'")])
OUT = {}
# (i) share of the first 50 picks taken by the two most frequent classes; and distance of the picked samples from the data centre
sh_h, sh_r, ds_h, ds_r = [], [], [], []
for s in range(16):
    r = np.random.default_rng(s); K, d, n = 30, 30, 600; pri = 1 / np.arange(1, K + 1) ** 1.2; pri /= pri.sum(); mu = r.normal(size=(K, d)) * 2.2; y = r.choice(K, size=n, p=pri); X = mu[y] + r.normal(size=(n, d))
    Z = X - X.mean(0); E = unit_rows(Z); M = E @ E.T; oh = eta_ghs(M, 3, r, 30, 'min')[0]; orr = list(r.permutation(n))
    for o, a, b in ((oh, sh_h, ds_h), (orr, sh_r, ds_r)):
        c = Counter(y[o[:50]]).most_common(2); a.append(sum(v for _, v in c) / 50); b.append(float(np.mean(np.linalg.norm(Z[o[:50]], axis=1)) / np.mean(np.linalg.norm(Z, axis=1))))
OUT['i_first50'] = dict(top2_class_share=dict(hammer=float(np.mean(sh_h)), random=float(np.mean(sh_r))), picked_distance_from_centre_relative_to_average=dict(hammer=float(np.mean(ds_h)), random=float(np.mean(ds_r))))
# (ii) language
import scipy.sparse as sp
from scipy.sparse.linalg import svds
from nltk.corpus import brown
tr, te = [], []
for i, f in enumerate(brown.fileids()):
    for sent in brown.tagged_sents(f, tagset='universal'):
        ws = [w.lower() for w, t in sent if t in ('NOUN', 'VERB', 'ADJ') and w.isalpha() and len(w) > 2]
        if len(ws) >= 2: (te if i % 5 == 4 else tr).append(ws)
cnt = Counter(w for s in tr for w in s); vocab = [w for w, c in cnt.items() if c >= 15]; vid = {w: i for i, w in enumerate(vocab)}; V = len(vocab)
pairs = defaultdict(float)
for s in tr:
    ids = [vid[w] for w in s if w in vid]
    for i, a in enumerate(ids):
        for b in ids[max(0, i - 3):i]: pairs[(a, b)] += 1; pairs[(b, a)] += 1
rows, cols, vals = zip(*[(a, b, v) for (a, b), v in pairs.items()]); C = sp.csr_matrix((vals, (rows, cols)), shape=(V, V)); tot = C.sum(); rs = np.asarray(C.sum(1)).ravel(); cs = np.asarray(C.sum(0)).ravel()
C = C.tocoo(); pmi = np.log(C.data * tot / (rs[C.row] * cs[C.col])); keep = pmi > 0; P = sp.csr_matrix((pmi[keep], (C.row[keep], C.col[keep])), shape=(V, V))
U, S, _ = svds(P, k=50); Emb = unit_rows(U * np.sqrt(S) + 1e-12)
r = np.random.default_rng(11); act, rnd, mn, mx = [], [], [], []
test = [[vid[w] for w in s if w in vid] for s in te]; test = [t for t in test if len(t) >= 8][:3000]
for ids in test:
    ids = ids[:12]; E = Emb[ids]; Msm = E @ E.T; n = len(ids)
    act.append(w(list(range(n)), Msm) / (n - 1)); rnd.append(np.mean([w(list(r.permutation(n)), Msm) for _ in range(60)]) / (n - 1))
    mn.append(eta_ghs(Msm, 2, r, n, 'min')[1] / (n - 1)); mx.append(-eta_ghs(-Msm, 2, r, n, 'min')[1] / (n - 1))
act, rnd, mn, mx = map(np.array, (act, rnd, mn, mx))
OUT['ii_language_adjacent_cosine'] = dict(sentences=len(act), vocabulary=V, actual_order=float(act.mean()), random_permutations=float(rnd.mean()), hammer_min_order=float(mn.mean()), max_order=float(mx.mean()),
                                         actual_minus_random_mean=float((act - rnd).mean()), actual_minus_random_sem=float((act - rnd).std(ddof=1) / math.sqrt(len(act))), fraction_sentences_actual_above_random=float((act > rnd).mean()))
json.dump(OUT, open('chase_6.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
