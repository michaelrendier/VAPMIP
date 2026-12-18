#!/usr/bin/env python3
"""T: the Euler top as the three-face dynamics. J = (J_red, J_blue, J_green) = (J1, J2, J3), bracket {J_i, J_j} = -eps_ijk J_k
(so {J_blue, J_red} = J_green, the documented trine), H = 1/2 sum J_i^2 / I_i, dJ/dt = J x (J/I).  Pure numpy."""
import json, math
import numpy as np

I = np.array([1.0, 2.0, 3.0])
def f(J): return np.cross(J, J / I)
def H(J): return 0.5 * float(np.sum(J * J / I))
def C(J): return float(J @ J)

def euler(J, dt): return J + dt * f(J)
def rk4(J, dt):
    k1 = f(J); k2 = f(J + 0.5 * dt * k1); k3 = f(J + 0.5 * dt * k2); k4 = f(J + dt * k3); return J + dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
def midpoint(J, dt):
    Jn = J + dt * f(J)
    for _ in range(100):
        Jm = 0.5 * (J + Jn); new = J + dt * f(Jm)
        if np.max(np.abs(new - Jn)) < 1e-16: Jn = new; break
        Jn = new
    return Jn
def rot(J, ax, ang):            # exact flow of H_ax: (J_a, J_b) rotate, J_ax constant;  dJ/dt = J x omega, omega = e_ax J_ax / I_ax
    a, b = [(1, 2), (2, 0), (0, 1)][ax]; c, s = math.cos(ang), math.sin(ang); out = J.copy()
    out[a] = J[a] * c + J[b] * s; out[b] = J[b] * c - J[a] * s; return out
def split(J, dt):               # Strang 1-2-3-2-1
    for ax, h in ((0, dt / 2), (1, dt / 2), (2, dt), (1, dt / 2), (0, dt / 2)): J = rot(J, ax, h * J[ax] / I[ax])
    return J

def jac_det(step, J, dt, h=1e-6):
    M = np.zeros((3, 3))
    for i in range(3):
        e = np.zeros(3); e[i] = h; M[:, i] = (step(J + e, dt) - step(J - e, dt)) / (2 * h)
    return float(np.linalg.det(M))

OUT = {'moments_I': I.tolist()}
J0 = np.array([0.3, 0.8, -0.5])
# the one-step split flow against the vector field (consistency of the sub-flows with f)
dt0 = 1e-6; OUT['splitting_vs_vector_field_max'] = float(np.max(np.abs((split(J0, dt0) - J0) / dt0 - f(J0))))
for dt, T in ((0.05, 1000.0), (0.01, 1000.0)):
    n = int(T / dt)
    for name, st in (('euler', euler), ('rk4', rk4), ('midpoint', midpoint), ('splitting', split)):
        J = J0.copy(); c0, h0 = C(J), H(J); dc = dh = 0.0; sums = []; hs = []
        for k in range(n):
            J = st(J, dt)
            if k % 10 == 0:
                dc = max(dc, abs(C(J) - c0)); dh = max(dh, abs(H(J) - h0)); sums.append(float(J.sum())); hs.append(H(J) - h0)
        if not np.all(np.isfinite(J)): dc = dh = float('inf')
        half = len(hs) // 2
        OUT[f'dt{dt}/{name}'] = dict(max_casimir_drift=dc, max_H_drift=dh, H_mean_first_half=float(np.mean(hs[:half])) if hs else None,
                                     H_mean_second_half=float(np.mean(hs[half:])) if hs else None, sum_J_min=min(sums), sum_J_max=max(sums))
    OUT[f'dt{dt}/det_one_step'] = {name: float(np.mean([abs(jac_det(st, np.random.default_rng(s).normal(size=3), dt) - 1) for s in range(50)])) for name, st in (('euler', euler), ('rk4', rk4), ('midpoint', midpoint), ('splitting', split))}
# the Poisson structure: Pi_ij = -eps_ijk J_k ; dJ/dt = Pi grad H ; Casimir; Jacobi
def Pi(J): return np.array([[0, -J[2], J[1]], [J[2], 0, -J[0]], [-J[1], J[0], 0]])
rng = np.random.default_rng(0); Jr = rng.normal(size=3)
OUT['vector_field_equals_Pi_gradH'] = float(np.max(np.abs(Pi(Jr) @ (Jr / I) - f(Jr))))
OUT['Casimir_annihilated'] = float(np.max(np.abs(Pi(Jr) @ (2 * Jr))))
OUT['bracket_J_blue_J_red'] = float(Pi(Jr)[1, 0] - Jr[2])          # {J2, J1} - J3 : zero means {J_blue, J_red} = J_green
json.dump(OUT, open('euler_top.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
