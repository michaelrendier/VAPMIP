#!/usr/bin/env python3
"""H and S of PREREG_hllm.md. Run: PYTHONPATH=ThePlace ValaQuenta/.venv/bin/python hllm_and_sedenion_layer.py"""
import json, math
import numpy as np
rng = np.random.default_rng(20261217)
d = 8; dt = 0.05; N = 2000
A = rng.normal(size=(d, d)); K = A @ A.T / d + 0.5 * np.eye(d); lam = 0.4
X = rng.normal(size=(6, d)); W = rng.normal(size=(d, d)) * 0.8; beta = 1.5
Om = np.block([[np.zeros((d, d)), np.eye(d)], [-np.eye(d), np.zeros((d, d))]])
def Vp(q): return K @ q + lam * q ** 3
def V(q): return 0.5 * q @ K @ q + 0.25 * lam * np.sum(q ** 4)
def U_attn(q): s = beta * X @ q; m = s.max(); return -(m + np.log(np.sum(np.exp(s - m)))) / beta          # a potential whose gradient is a softmax-weighted mean of the xj
def F_grad(q): s = beta * X @ q; e = np.exp(s - s.max()); return (e / e.sum()) @ X * 0.8                   # = -grad U_attn (scaled): symmetric Jacobian
def F_attn(q): s = beta * X @ q; e = np.exp(s - s.max()); return W @ ((e / e.sum()) @ X)                   # generic W: not a gradient
def energy(x, force):
    q, p = x[:d], x[d:]; E = 0.5 * p @ p + V(q)
    return E - (0.8 * U_attn(q) * (-1) if force == 'grad' else 0.0) * (-1) if force == 'grad' else E
def acc(q, force): return -Vp(q) + (F_grad(q) if force == 'grad' else F_attn(q) if force == 'attn' else 0.0)
def leapfrog(x, force):
    q, p = x[:d].copy(), x[d:].copy(); p = p + 0.5 * dt * acc(q, force); q = q + dt * p; p = p + 0.5 * dt * acc(q, force); return np.concatenate([q, p])
def euler(x, force):
    q, p = x[:d], x[d:]; return np.concatenate([q + dt * p, p + dt * acc(q, force)])
def rk4(x, force):
    f = lambda y: np.concatenate([y[d:], acc(y[:d], force)]); k1 = f(x); k2 = f(x + 0.5 * dt * k1); k3 = f(x + 0.5 * dt * k2); k4 = f(x + dt * k3); return x + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
def jac(step, x, force, h=1e-6):
    M = np.zeros((2 * d, 2 * d))
    for i in range(2 * d):
        e = np.zeros(2 * d); e[i] = h; M[:, i] = (step(x + e, force) - step(x - e, force)) / (2 * h)
    return M
def H_total(x, force):          # the Hamiltonian whose flow the force belongs to (gradient case only): p²/2 + V(q) + 0.8*U_attn(q)  (F_grad = -grad(0.8 U_attn))
    q, p = x[:d], x[d:]; return 0.5 * p @ p + V(q) + (0.8 * U_attn(q) if force == 'grad' else 0.0)
OUT = {}
x0 = np.concatenate([rng.normal(size=d) * 0.5, rng.normal(size=d) * 0.5])
for force in ('none', 'grad', 'attn'):
    for name, st in (('leapfrog', leapfrog), ('euler', euler), ('rk4', rk4)):
        x = x0.copy(); E0 = H_total(x, force); errs = []
        for n in range(N):
            x = st(x, force)
            if n % 20 == 0: errs.append(H_total(x, force) - E0)
        h = len(errs) // 2
        M = jac(st, x0, force)
        OUT[f'{force}/{name}'] = dict(max_energy_error=float(np.max(np.abs(errs))), mean_error_first_half=float(np.mean(errs[:h])), mean_error_second_half=float(np.mean(errs[h:])), final_error=float(errs[-1]),
                                      det_one_step=float(np.linalg.det(M)), symplectic_defect=float(np.linalg.norm(M.T @ Om @ M - Om)))
# reversibility: leapfrog is inverted by running the same map with dt -> -dt
def back(x, force):
    global dt
    dt = -dt
    try: return leapfrog(x, force)
    finally: dt = -dt
for force in ('grad', 'attn'):
    x = x0.copy()
    for _ in range(500): x = leapfrog(x, force)
    for _ in range(500): x = back(x, force)
    OUT[f'{force}/leapfrog_round_trip_error_500_layers'] = float(np.max(np.abs(x - x0)))
# H4: rounding to b bits (relative to a fixed scale of 4) after every layer, gradient force
def quant(x, b): s = 4.0 / 2 ** (b - 1); return np.round(x / s) * s
Q = {}
for b in (4, 6, 8, 12):
    for name, st in (('leapfrog', leapfrog), ('euler', euler), ('rk4', rk4)):
        runs = []
        for seed in range(8):
            x = x0 + np.random.default_rng(seed).normal(size=2 * d) * 1e-3; E0 = H_total(x, 'grad')
            for n in range(N): x = quant(st(x, 'grad'), b)
            runs.append(abs(H_total(x, 'grad') - E0))
        Q[f'{b}bits/{name}'] = float(np.median(runs))
OUT['quantised_energy_error_median_after_2000_layers'] = Q
# ---------- S ----------
from ValaQuenta.engines.operators.h_rb_hat import sigma16 as S16
n = 500; dets = []; orth = []; sympl_dbl = []; sympl_shell = []; sv_spread = []
Om16 = np.zeros((16, 16))
for k in range(8): Om16[k, k + 8] = 1; Om16[k + 8, k] = -1
Omsh = np.zeros((16, 16))
for k in (0, 1, 2, 3, 8, 9, 10, 11): Omsh[k, k ^ 4] = 1; Omsh[k ^ 4, k] = -1; Omsh = np.where(np.abs(Omsh) > 0, np.sign(np.triu(Omsh) - np.triu(Omsh).T + (np.triu(Omsh) == 0) * 0), 0) if False else Omsh
for k in (0, 1, 2, 3, 8, 9, 10, 11): Omsh[k, k ^ 4] = 1; Omsh[k ^ 4, k] = -1
for s in range(n):
    a = np.random.default_rng(100 + s).normal(size=16); a /= np.linalg.norm(a); M = np.array(S16.L(a))
    dets.append(np.linalg.det(M)); orth.append(np.linalg.norm(M.T @ M - np.eye(16)))
    sympl_dbl.append(np.linalg.norm(M.T @ Om16 @ M - Om16)); sympl_shell.append(np.linalg.norm(M.T @ Omsh @ M - Omsh))
    sv = np.linalg.svd(M, compute_uv=False); sv_spread.append(sv.max() - sv.min())
e8 = np.zeros(16); e8[8] = 1; Mj = np.array(S16.L(e8))
OUT['S'] = dict(samples=n, det_mean=float(np.mean(dets)), det_min=float(np.min(dets)), det_max=float(np.max(dets)), max_abs_det_minus_1=float(np.max(np.abs(np.array(dets) - 1))),
                orthogonality_defect_mean=float(np.mean(orth)), singular_value_spread_mean=float(np.mean(sv_spread)),
                symplectic_defect_doubling_pairing_mean=float(np.mean(sympl_dbl)), symplectic_defect_shell_pairing_mean=float(np.mean(sympl_shell)),
                L_e8_squared_plus_identity=float(np.linalg.norm(Mj @ Mj + np.eye(16))), L_e8_symplectic_defect_doubling=float(np.linalg.norm(Mj.T @ Om16 @ Mj - Om16)), L_e8_orthogonality_defect=float(np.linalg.norm(Mj.T @ Mj - np.eye(16))))
json.dump(OUT, open('hllm_and_sedenion_layer.json', 'w'), indent=1)
for k, v in OUT.items(): print(k, json.dumps(v)[:420])
