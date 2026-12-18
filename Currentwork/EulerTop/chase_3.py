#!/usr/bin/env python3
"""Chase (hypotheses before the run): (1) Phase 17's det(L_a) = 1 holds only for directions u whose L_u is orthogonal (basis directions and the non-zero-divisor
pairs (e_i ± e_j)/sqrt2; the gallery's S1 found sv(L_u) = [1.0] for them), fails for a generic u, and is 0 at theta = pi/2 for a zero-divisor u.
(2) the 4- and 6-bit rows of the quantisation toy are identical across integrators because rounding freezes the state (steps smaller than half a quantum)."""
import json, math, numpy as np
from ValaQuenta.engines.operators.h_rb_hat import sigma16 as S16
OUT = {}
def L(a): return np.array(S16.L(a))
def unit(i, j=None, s=1):
    v = np.zeros(16); v[i] = 1.0
    if j is not None: v[j] = s
    return v / np.linalg.norm(v)
def a_of(u, th): a = np.zeros(16); a[0] = math.cos(th); a += math.sin(th) * u; return a
rng = np.random.default_rng(1)
classes = {'basis e1': unit(1), 'basis e9': unit(9), 'non-ZD pair (e1+e2)/√2': unit(1, 2), 'non-ZD pair (e1-e2)/√2': unit(1, 2, -1), 'ZD pair (e1+e10)/√2': unit(1, 10), 'ZD pair (e3-e12)/√2': unit(3, 12, -1),
           'random imaginary u': (lambda v: v / np.linalg.norm(v))(np.r_[0, rng.normal(size=15)])}
for name, u in classes.items():
    rows = []
    for th in (0.3, 0.8, 1.2, math.pi / 2):
        M = L(a_of(u, th)); sv = np.linalg.svd(M, compute_uv=False)
        rows.append(dict(theta=round(th, 4), det=float(np.linalg.det(M)), orth_defect=float(np.linalg.norm(M.T @ M - np.eye(16))), sv_min=float(sv.min()), sv_max=float(sv.max())))
    OUT[name] = rows
# is L_a's non-orthogonality explained by the norm not being multiplicative? |a x| / |x| over random x
a = a_of(classes['random imaginary u'], 0.8); M = L(a); xs = rng.normal(size=(2000, 16)); ratio = np.linalg.norm(xs @ M.T, axis=1) / np.linalg.norm(xs, axis=1)
OUT['random u, theta 0.8: |a x| / |x| over 2000 random x'] = dict(min=float(ratio.min()), max=float(ratio.max()), norm_a=float(np.linalg.norm(a)))
# (2) frozen state under rounding
import importlib.util, sys
spec = importlib.util.spec_from_file_location('h', 'hllm_and_sedenion_layer.py')
src = open('hllm_and_sedenion_layer.py').read(); src = src[:src.index('OUT = {}')]
g = {}; exec(src, g)
rngq = np.random.default_rng(0); x0 = np.concatenate([rngq.normal(size=g['d']) * 0.5, rngq.normal(size=g['d']) * 0.5])
for b in (4, 6, 8):
    s = 4.0 / 2 ** (b - 1); x = np.round(x0 / s) * s; xs = [x.copy()]
    for n in range(400): x = np.round(g['leapfrog'](x, 'grad') / s) * s; xs.append(x.copy())
    moved = [int(np.any(xs[k] != xs[k - 1])) for k in range(1, len(xs))]
    OUT[f'frozen_{b}bit'] = dict(quantum=s, steps_where_state_changed_of_400=int(sum(moved)), last_change_step=max([k for k, m in enumerate(moved, 1) if m] or [0]), distinct_states=len({tuple(v) for v in xs}))
json.dump(OUT, open('chase_3.json', 'w'), indent=1)
for k, v in OUT.items(): print(k, json.dumps(v)[:330])
