#!/usr/bin/env python3
"""A, B, C of PREREG.md. Run: ValaQuenta/.venv/bin/python hammer_model.py"""
import itertools, json, math
import numpy as np
OUT = {}
# ---------- A: the paper's Example 3 ----------
M5 = np.array([[1.0, 0.5, -0.4, 0.7, 0.8], [0.5, 1.0, -0.8, 0.9, 0.3], [-0.4, -0.8, 1.0, 0.2, -0.3], [0.7, 0.9, 0.2, 1.0, 0.4], [0.8, 0.3, -0.3, 0.4, 1.0]])
w = lambda P, M: float(sum(M[a, b] for a, b in zip(P, P[1:])))
paper_path = [1, 2, 4, 3, 0]                               # x2 -> x3 -> x5 -> x4 -> x1 (0-based)
allp = [(w(P, M5), P) for P in itertools.permutations(range(5))]
best = min(allp)
OUT['A1'] = dict(paper_path_weight=w(paper_path, M5), paper_claims=-0.5, true_minimum_weight=best[0], true_minimum_paths=[[x + 1 for x in P] for ww, P in allp if abs(ww - best[0]) < 1e-12],
                 path_that_sums_to_minus_half=[[x + 1 for x in P] for ww, P in allp if abs(ww + 0.5) < 1e-12][:4], paper_path_rank_among_120=sorted(a for a, _ in allp).index(w(paper_path, M5)) + 1,
                 the_four_edges_the_paper_lists=dict(M13=M5[0, 2], M23=M5[1, 2], M25=M5[1, 4], M45=M5[3, 4], sum=float(M5[0, 2] + M5[1, 2] + M5[1, 4] + M5[3, 4])))
# ---------- the algorithm (Algorithm 1) ----------
def eta_ghs(M, eta, rng, restarts=None, objective='min'):
    """objective 'min' = Definition 3 (smallest cumulative similarity kept); 'printed' = Algorithm 1 as printed (w* = -inf, keep if w > w*: the LARGEST kept)."""
    n = len(M); restarts = restarts or n // 2
    best, bw = None, (math.inf if objective == 'min' else -math.inf)
    for _ in range(restarts):
        cur = int(rng.integers(n)); P = [cur]; vis = np.zeros(n, bool); vis[cur] = True
        while len(P) < n:
            s = np.where(vis, np.inf, M[cur]); k = min(eta, n - len(P)); cand = np.argpartition(s, k - 1)[:k]; cur = int(rng.choice(cand)); P.append(cur); vis[cur] = True
        ww = sum(M[a, b] for a, b in zip(P, P[1:]))
        if (objective == 'min' and ww < bw) or (objective == 'printed' and ww > bw): best, bw = P, ww
    return best, float(bw)
rng = np.random.default_rng(7)
# A2 on the paper's own matrix
res = {}
for obj in ('min', 'printed'):
    ws = [w(eta_ghs(M5, 2, np.random.default_rng(s), 20, obj)[0], M5) for s in range(40)]
    res[obj] = dict(mean=float(np.mean(ws)), min=float(np.min(ws)), max=float(np.max(ws)))
res['random_orders_mean'] = float(np.mean([a for a, _ in allp])); res['true_min'] = best[0]; res['true_max'] = max(allp)[0]
OUT['A2_on_the_paper_matrix'] = res
# ---------- B ----------
def unit_rows(X): return X / np.linalg.norm(X, axis=1, keepdims=True)
B = []
for seed in range(8):
    r = np.random.default_rng(seed); E = unit_rows(r.normal(size=(120, 16))); M = E @ E.T
    rand = float(np.mean([w(list(r.permutation(120)), M) for _ in range(200)]))
    row = dict(random=rand)
    for name, eta, obj in (('eta3_min', 3, 'min'), ('eta1_min', 1, 'min'), ('eta3_printed', 3, 'printed')): row[name] = eta_ghs(M, eta, r, None, obj)[1]
    B.append(row)
OUT['B_mean_over_8_seeds_n120'] = {k: float(np.mean([r[k] for r in B])) for k in B[0]}
M9 = unit_rows(np.random.default_rng(3).normal(size=(9, 16))); M9 = M9 @ M9.T
OUT['B_exact_n9'] = dict(exact_min=min(w(P, M9) for P in itertools.permutations(range(9))), eta3_min_best_of_20=min(eta_ghs(M9, 3, np.random.default_rng(s), 20, 'min')[1] for s in range(5)))
# ---------- C: mechanism model ----------
def dcscore(M, p=0.5):                    # Eq. 1: trace of the row-wise softmax of M, times n^p
    S = np.exp(M - M.max(axis=1, keepdims=True)); S /= S.sum(axis=1, keepdims=True); return float(np.trace(S) * len(M) ** p)
def make(seed, n=600, K=6, d=10, sep=2.2):
    r = np.random.default_rng(seed); mu = r.normal(size=(K, d)) * sep; y = r.integers(K, size=n); X = mu[y] + r.normal(size=(n, d)); Xt = None
    yt = r.integers(K, size=2000); Xt = mu[yt] + r.normal(size=(2000, d)); return X, y, Xt, yt, mu
def sgd_curve(X, y, Xt, yt, order, K, lr=0.05, checks=(20, 50, 100, 200, 400, 600)):
    Wm = np.zeros((X.shape[1], K)); b = np.zeros(K); out = {}
    for t, i in enumerate(order, 1):
        z = X[i] @ Wm + b; p = np.exp(z - z.max()); p /= p.sum(); g = p.copy(); g[y[i]] -= 1; Wm -= lr * np.outer(X[i], g); b -= lr * g
        if t in checks: out[t] = float(np.mean(np.argmax(Xt @ Wm + b, axis=1) == yt))
    return out
def count_nb(X, y, Xt, yt, order, K):          # class means and a shared variance from counts: additive, so order cannot matter
    S = np.zeros((K, X.shape[1])); c = np.zeros(K)
    for i in order: S[y[i]] += X[i]; c[y[i]] += 1
    mu = S / np.maximum(c, 1)[:, None]; return float(np.mean(np.argmin(((Xt[:, None, :] - mu[None]) ** 2).sum(-1), axis=1) == yt))
R = {k: [] for k in ('random', 'hammer', 'clustered', 'easy_to_hard')}; NB = {k: [] for k in R}; DIV = {'random': [], 'hammer': [], 'clustered': []}
for seed in range(20):
    X, y, Xt, yt, mu = make(seed); K = 6; E = unit_rows(X); M = E @ E.T; r = np.random.default_rng(seed)
    orders = {'random': list(r.permutation(len(X))), 'hammer': eta_ghs(M, 3, r, 40, 'min')[0],
              'clustered': list(np.lexsort((-(M @ np.ones(len(X))), y))), 'easy_to_hard': list(np.argsort(np.linalg.norm(X - mu[y], axis=1)))}
    for k, o in orders.items():
        R[k].append(sgd_curve(X, y, Xt, yt, o, K)); NB[k].append(count_nb(X, y, Xt, yt, o, K))
        if k in DIV: DIV[k].append([dcscore(M[np.ix_(o[:m], o[:m])]) for m in (20, 50, 100)])
cks = (20, 50, 100, 200, 400, 600)
OUT['C_sgd_test_accuracy_mean_over_20_seeds'] = {k: {c: float(np.mean([r[c] for r in v])) for c in cks} for k, v in R.items()}
auc = {k: np.array([np.mean([r[c] for c in cks]) for r in v]) for k, v in R.items()}
OUT['C_auc_mean'] = {k: float(a.mean()) for k, a in auc.items()}
d = auc['hammer'] - auc['random']; OUT['C_hammer_minus_random_auc'] = dict(mean=float(d.mean()), seeds_hammer_better=int((d > 0).sum()), of=20, sem=float(d.std(ddof=1) / math.sqrt(20)))
OUT['C_count_learner_accuracy_range_over_orders'] = {k: [float(np.min(v)), float(np.max(v))] for k, v in NB.items()}
OUT['C_count_learner_identical_across_orders'] = bool(all(abs(NB['random'][i] - NB[k][i]) < 1e-12 for k in NB for i in range(20)))
OUT['C_prefix_dcscore_mean_20_50_100'] = {k: [float(x) for x in np.mean(v, axis=0)] for k, v in DIV.items()}
json.dump(OUT, open('hammer_model.json', 'w'), indent=1, default=float)
for k, v in OUT.items(): print(k, json.dumps(v, default=float)[:520])
