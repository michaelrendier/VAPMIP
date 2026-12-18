#!/usr/bin/env python3
"""Phase 1: Gnarl/Popcorn  x_new = x - h sin(y + tan(a y)),  y_new = y + h sin(x + tan(a x))  'IS the discrete RedBlue Hamiltonian; antisymmetry = exact Noether conservation'.
Hypothesis before the run: as printed (both updates from the OLD point) the map is NOT area preserving (det = 1 + h^2 F'(x) F'(y) != 1); the sequential (symplectic-Euler) variant, y updated from the NEW x, is exactly area preserving."""
import json, math, numpy as np
a, h = 3.0, 0.05
F = lambda t: math.sin(t + math.tan(a * t))
def dF(t): return math.cos(t + math.tan(a * t)) * (1 + a / math.cos(a * t) ** 2)
def det_printed(x, y): return 1 + h * h * dF(x) * dF(y)          # M = [[1, -h dF(y)], [h dF(x), 1]]
def det_sequential(x, y):                                          # x' = x - h F(y);  y' = y + h F(x')
    xn = x - h * F(y); M = np.array([[1, -h * dF(y)], [h * dF(xn), 1 - h * h * dF(xn) * dF(y)]]); return float(np.linalg.det(M))
rng = np.random.default_rng(0); pts = rng.uniform(-1.2, 1.2, size=(6000, 2)); pts = np.array([p for p in pts if abs(math.cos(a * p[0])) > 0.4 and abs(math.cos(a * p[1])) > 0.4 and abs(math.cos(a * (p[0] - h * F(p[1])))) > 0.4])[:2000]   # away from the poles of tan(a t), where finite differences are meaningless
def num_det(step, p, e=1e-7):
    J = np.zeros((2, 2))
    for i in range(2): d = np.zeros(2); d[i] = e; J[:, i] = (np.array(step(*(p + d))) - np.array(step(*(p - d)))) / (2 * e)
    return float(np.linalg.det(J))
printed = lambda x, y: (x - h * F(y), y + h * F(x)); seq = lambda x, y: (lambda xn: (xn, y + h * F(xn)))(x - h * F(y))
out = dict(printed_max_abs_det_minus_1=float(max(abs(det_printed(*p) - 1) for p in pts)), printed_numeric_agrees_with_formula=float(max(abs(num_det(printed, p) - det_printed(*p)) for p in pts[:100])),
           sequential_max_abs_det_minus_1_numeric=float(max(abs(num_det(seq, p) - 1) for p in pts[:600])), points=len(pts), printed_median_abs_det_minus_1=float(np.median([abs(det_printed(*p) - 1) for p in pts])), h=h, alpha=a,
           printed_fraction_expanding=float(np.mean([det_printed(*p) > 1 for p in pts])))
json.dump(out, open('gnarl_check.json', 'w'), indent=1); print(json.dumps(out, indent=1))
