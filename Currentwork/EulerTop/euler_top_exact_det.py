#!/usr/bin/env python3
"""T3 redone with complex-step derivatives (exact to rounding), because the finite-difference determinant in euler_top.py has a floor near 1e-10.
Fixed iteration counts replace convergence tests so the maps stay analytic."""
import json, math, numpy as np
I = np.array([1.0, 2.0, 3.0])
f = lambda J: np.cross(J, J / I)
def euler(J, dt): return J + dt * f(J)
def rk4(J, dt):
    k1 = f(J); k2 = f(J + 0.5 * dt * k1); k3 = f(J + 0.5 * dt * k2); k4 = f(J + dt * k3); return J + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
def midpoint(J, dt):
    Jn = J + dt * f(J)
    for _ in range(60): Jn = J + dt * f(0.5 * (J + Jn))
    return Jn
def rot(J, ax, ang):
    a, b = [(1, 2), (2, 0), (0, 1)][ax]; c, s = np.cos(ang), np.sin(ang); out = J.copy()
    out[a] = J[a] * c + J[b] * s; out[b] = J[b] * c - J[a] * s; return out
def split(J, dt):
    for ax, h in ((0, dt / 2), (1, dt / 2), (2, dt), (1, dt / 2), (0, dt / 2)): J = rot(J, ax, h * J[ax] / I[ax])
    return J
def det_cs(step, J, dt, h=1e-30):
    M = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3, dtype=complex); e[i] = 1j * h; M[:, i] = np.imag(step(J.astype(complex) + e, dt)) / h
    return float(np.linalg.det(M))
out = {}
for dt in (0.05, 0.01):
    out[f'dt{dt}'] = {n: float(np.max([abs(det_cs(st, np.random.default_rng(s).normal(size=3), dt) - 1) for s in range(100)])) for n, st in (('euler', euler), ('rk4', rk4), ('midpoint', midpoint), ('splitting', split))}
json.dump(out, open('euler_top_exact_det.json', 'w'), indent=1); print(json.dumps(out, indent=1))
