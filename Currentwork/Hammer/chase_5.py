#!/usr/bin/env python3
import json, math
import numpy as np
src = open('hammer_model.py').read(); exec(src[:src.index("R = {k: [] for k in ('random'")])
def kmeans(E, K, r, it=15):
    C = E[r.choice(len(E), K, replace=False)]
    for _ in range(it):
        a = np.argmax(E @ C.T, axis=1)
        for k in range(K):
            if np.any(a == k): C[k] = unit_rows(E[a == k].mean(0, keepdims=True))[0]
    return a
def roundrobin(a, r):
    groups = [list(r.permutation(np.where(a == k)[0])) for k in np.unique(a)]; out = []
    while any(groups):
        for g in groups:
            if g: out.append(g.pop())
    return out
OUT = {}
for eta in (3, 10, 40):
    rows = {k: [] for k in ('hammer', 'random', 'coverage_first')}; auc = {k: [] for k in rows}; cov = {k: [] for k in rows}
    for s in range(16):
        r = np.random.default_rng(s); K, d, n = 30, 30, 600
        pri = 1 / np.arange(1, K + 1) ** 1.2; pri /= pri.sum(); mu = r.normal(size=(K, d)) * 2.2; y = r.choice(K, size=n, p=pri); X = mu[y] + r.normal(size=(n, d))
        yt = r.integers(K, size=3000); Xt = mu[yt] + r.normal(size=(3000, d)); E = unit_rows(X - X.mean(0)); M = E @ E.T
        orders = {'hammer': eta_ghs(M, eta, r, 30, 'min')[0], 'random': list(r.permutation(n)), 'coverage_first': roundrobin(kmeans(E, K, r), r)}
        for k, o in orders.items():
            c = sgd_curve(X, y, Xt, yt, o, K, checks=(50, 100, 200, 400, 600)); auc[k].append(np.mean(list(c.values()))); cov[k].append(len(set(y[o[:50]])))
    OUT[f'eta{eta}'] = dict(distinct_classes_in_first_50={k: float(np.mean(v)) for k, v in cov.items()}, auc_balanced_test={k: float(np.mean(v)) for k, v in auc.items()},
                            hammer_minus_random_auc=float(np.mean(np.array(auc['hammer']) - np.array(auc['random']))), seeds_hammer_better=int(np.sum(np.array(auc['hammer']) > np.array(auc['random']))), of=16)
json.dump(OUT, open('chase_5.json', 'w'), indent=1)
for k, v in OUT.items(): print(k, json.dumps(v)[:420])
