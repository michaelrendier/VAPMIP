#!/usr/bin/env python3
"""Chase: (1) the gear-flow eigenvalue sum 17.3316 against sum d2 = 17.3393; (2) the order of the volume error of each top integrator;
(3) the direction-total identity broken on purpose."""
import json, math, numpy as np
import phase_volume as P
from ValaQuenta.engines.operators.h_rb_hat import oblique_sigma_rb as O
g = 0.0125; b = O.balanced(P.rpsi(7)); REP = O.REP
d2 = np.array([abs(b[k]) ** 2 - abs(b[k ^ 4]) ** 2 for k in REP])
OUT = {}
for name, st in (('explicit', P.step_explicit), ('midpoint', P.step_midpoint)):
    ev = np.linalg.eigvals(P.jac(st, b, g)); mag = np.sort(np.abs(ev))[::-1]
    nonzero = [m for m in mag if abs(m - 1) > 1e-5]; neutral = [m for m in mag if abs(m - 1) <= 1e-5]
    pred_exp = np.sort(np.log(1 + g * d2) / g)[::-1]; pred_mid = np.sort(np.log((1 + g * d2 / 2) / (1 - g * d2 / 2)) / g)[::-1]
    rates = np.sort(np.log(np.array(nonzero)) / g)[::-1]
    OUT[name] = dict(n_growing_or_shrinking=len(nonzero), n_neutral=len(neutral), max_neutral_dev=float(max(abs(m - 1) for m in neutral)),
                     rates=[round(float(x), 6) for x in rates], explicit_formula_log1p=[round(float(x), 6) for x in pred_exp], midpoint_formula=[round(float(x), 6) for x in pred_mid],
                     max_rate_error_vs_explicit_formula=float(np.max(np.abs(rates - pred_exp))) if len(rates) == 8 else None,
                     max_rate_error_vs_midpoint_formula=float(np.max(np.abs(rates - pred_mid))) if len(rates) == 8 else None,
                     sum_rates=float(rates.sum()), sum_d2=float(d2.sum()), sum_log1p_formula=float(pred_exp.sum()), sum_mid_formula=float(pred_mid.sum()))
# (2) scaling of the volume error with dt, from the exact (complex-step) runs
ex = json.load(open('euler_top_exact_det.json'))
OUT['volume_error_orders'] = {m: math.log(ex['dt0.05'][m] / ex['dt0.01'][m]) / math.log(5) for m in ('euler', 'midpoint', 'rk4')}
# (3) break the identity: different smoothing in the backward model
from collections import Counter, defaultdict
from nltk.corpus import brown
tr, te = [], []
for i, f in enumerate(brown.fileids()):
    (te if i % 5 == 4 else tr).extend([[t for _, t in s] for s in brown.tagged_sents(f, tagset='universal')])
tags = sorted({t for s in tr + te for t in s}) + ['<s>', '</s>']; V = len(tags)
def model(seqs, d):
    c = defaultdict(Counter)
    for s in seqs:
        q = ['<s>'] + s + ['</s>']; pr = zip(q, q[1:]) if d == 'f' else zip(q[::-1], q[::-1][1:])
        for a, x in pr: c[a][x] += 1
    return c
def total(c, seqs, d, alpha):
    t = 0.0
    for s in seqs:
        q = ['<s>'] + s + ['</s>']; q = q if d == 'f' else q[::-1]
        for a, x in zip(q, q[1:]): t -= math.log2((c[a][x] + alpha) / (sum(c[a].values()) + alpha * V))
    return t / len(seqs)
F, B = model(tr, 'f'), model(tr, 'b'); out3 = {}
for af, ab in ((0.5, 0.5), (0.5, 0.25), (0.5, 0.0001), (1.0, 1.0)):
    out3[f'alpha_f={af},alpha_b={ab}'] = dict(forward=total(F, te, 'f', af), backward=total(B, te, 'b', ab))
OUT['direction_identity_broken'] = out3
# trigram: does the identity survive a second-order model with identical smoothing?
def model3(seqs, d):
    c = defaultdict(Counter)
    for s in seqs:
        q = ['<s>', '<s>'] + s + ['</s>']; q = q if d == 'f' else ['</s>', '</s>'] + s[::-1] + ['<s>']
        for a, b2, x in zip(q, q[1:], q[2:]): c[(a, b2)][x] += 1
    return c
def total3(c, seqs, d, alpha=0.5):
    t = 0.0
    for s in seqs:
        q = ['<s>', '<s>'] + s + ['</s>'] if d == 'f' else ['</s>', '</s>'] + s[::-1] + ['<s>']
        for a, b2, x in zip(q, q[1:], q[2:]): t -= math.log2((c[(a, b2)][x] + alpha) / (sum(c[(a, b2)].values()) + alpha * V))
    return t / len(seqs)
F3, B3 = model3(tr, 'f'), model3(tr, 'b'); OUT['trigram_same_smoothing'] = dict(forward=total3(F3, te, 'f'), backward=total3(B3, te, 'b'))
json.dump(OUT, open('chase_1.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
