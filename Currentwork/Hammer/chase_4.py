#!/usr/bin/env python3
import json, math
import numpy as np
src = open('hammer_model.py').read(); exec(src[:src.index("R = {k: [] for k in ('random'")])
def run(K, d, eta, center, seeds=12, n=600, sep=2.2):
    cov_h, cov_r, auc_d, div_h, div_r = [], [], [], [], []
    for s in range(seeds):
        r = np.random.default_rng(s); mu = r.normal(size=(K, d)) * sep; y = r.integers(K, size=n); X = mu[y] + r.normal(size=(n, d)); yt = r.integers(K, size=2000); Xt = mu[yt] + r.normal(size=(2000, d))
        Z = X - X.mean(0) if center else X + 3 * np.ones(d) * np.linalg.norm(X, axis=1, keepdims=True).mean() / math.sqrt(d)      # uncentred: a large shared component, as in mean-pooled LLM states
        E = unit_rows(Z); M = E @ E.T
        ordh = eta_ghs(M, eta, r, 30, 'min')[0]; ordr = list(r.permutation(n))
        cov_h.append(len(set(y[ordh[:50]]))); cov_r.append(len(set(y[ordr[:50]])))
        ch = sgd_curve(X, y, Xt, yt, ordh, K); cr = sgd_curve(X, y, Xt, yt, ordr, K); auc_d.append(np.mean(list(ch.values())) - np.mean(list(cr.values())))
        div_h.append(dcscore(M[np.ix_(ordh[:50], ordh[:50])])); div_r.append(dcscore(M[np.ix_(ordr[:50], ordr[:50])]))
    return dict(distinct_classes_in_first_50=dict(hammer=float(np.mean(cov_h)), random=float(np.mean(cov_r)), of_K=K), auc_hammer_minus_random=float(np.mean(auc_d)), seeds_hammer_better=int(sum(1 for x in auc_d if x > 0)),
                prefix50_dcscore=dict(hammer=float(np.mean(div_h)), random=float(np.mean(div_r))))
OUT = {}
for K, d in ((6, 10), (30, 30)):
    for eta in (3, 10, 40):
        for center in (True, False):
            OUT[f'K{K}_d{d}_eta{eta}_{"centred" if center else "uncentred"}'] = run(K, d, eta, center)
json.dump(OUT, open('chase_4.json', 'w'), indent=1)
for k, v in OUT.items(): print(k, v['distinct_classes_in_first_50'], 'dAUC %.3f' % v['auc_hammer_minus_random'], 'better', v['seeds_hammer_better'], 'dcs', {a: round(b, 2) for a, b in v['prefix50_dcscore'].items()})
