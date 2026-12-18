#!/usr/bin/env python3
"""V: phase volume of the gear flow. Run: ValaQuenta/.venv/bin/python phase_volume.py   (PYTHONPATH=ThePlace)"""
import json, math, random
import numpy as np
from ValaQuenta.engines.operators.h_rb_hat import oblique_sigma_rb as O

REP = O.REP
def to_c(x): return [complex(x[k], x[16 + k]) for k in range(16)]
def to_x(p): return np.array([z.real for z in p] + [z.imag for z in p])

def step_explicit(p, g):            # engine run_train, one step
    return O.run_train(p, g, 1)

def step_midpoint(p, g):            # the gallery's step (gallery/hrb/experiments.py _step), copied
    t0, h = O.tilt_axis(p)[0], list(p)
    for k in REP: h = O.rot_pair(h, k, 0.5 * g * t0[REP.index(k)])
    t1, out = O.tilt_axis(h)[0], list(p)
    for k in REP: out = O.rot_pair(out, k, g * t1[REP.index(k)])
    return out

def jac(step, p, g, h=1e-6):
    x0 = to_x(p); J = np.zeros((32, 32))
    for i in range(32):
        e = np.zeros(32); e[i] = h
        J[:, i] = (to_x(step(to_c(x0 + e), g)) - to_x(step(to_c(x0 - e), g))) / (2 * h)
    return J

def logdet(step, p, g):
    s, ld = np.linalg.slogdet(jac(step, p, g)); return ld if s > 0 else float('nan')

def predicted(p, g):                 # analytic, derived before the run
    d2 = [abs(p[k]) ** 2 - abs(p[k ^ 4]) ** 2 for k in REP]
    return sum(math.log(abs(1 + g * d)) for d in d2), d2

def rpsi(seed, scale=1.0):
    r = random.Random(seed); return [complex(r.gauss(0, scale), r.gauss(0, scale)) for _ in range(16)]

def main():
    OUT = {}
    g = 0.0125
    # (1) random states: measured against the analytic product, both maps
    rows = []
    for sd in range(200):
        p = rpsi(sd)
        ld_e = logdet(step_explicit, p, g); pr, d2 = predicted(p, g)
        ld_m = logdet(step_midpoint, p, g)
        rows.append((ld_e, pr, ld_m))
    A = np.array(rows)
    OUT['random200'] = dict(explicit_mean=float(A[:, 0].mean()), explicit_min=float(A[:, 0].min()), explicit_max=float(A[:, 0].max()),
        max_abs_explicit_minus_analytic=float(np.abs(A[:, 0] - A[:, 1]).max()), midpoint_mean=float(A[:, 2].mean()),
        midpoint_min=float(A[:, 2].min()), midpoint_max=float(A[:, 2].max()), fraction_explicit_negative=float((A[:, 0] < 0).mean()),
        nonzero_count=int((np.abs(A[:, 0]) > 1e-8).sum()))
    # (2) trajectories
    def traj(p0, step, n=400):
        p, cum, series, conserved = p0, 0.0, [], []
        e0 = sum(abs(z) ** 2 for z in p0); a0 = math.hypot(*O.tilt_axis(p0)[1])
        for i in range(n):
            ld = logdet(step, p, g); cum += ld; series.append(cum)
            p = step(p, g)
        return dict(cum_logdet_final=cum, cum_at_50=series[49], cum_at_200=series[199],
                    norm2_drift=abs(sum(abs(z) ** 2 for z in p) - e0), axis_drift=abs(math.hypot(*O.tilt_axis(p)[1]) - a0),
                    max_tilt_final=max(abs(t) for t in O.tilt_axis(p)[0]))
    base = rpsi(7); rn = random.Random(5)
    bal = [z + 1e-9 * complex(rn.gauss(0, 1), rn.gauss(0, 1)) for z in O.balanced(base)]
    for name, p0 in (('generic_seed3', rpsi(3)), ('balanced_plus_noise', bal)):
        for sname, st in (('explicit', step_explicit), ('midpoint', step_midpoint)):
            OUT[f'traj/{name}/{sname}'] = traj(p0, st)
    # pairs at the repelling zero-tilt angle (d2 > 0) against the attracting one (d2 < 0), at the balanced start and the generic start
    for name, p0 in (('balanced_start', O.balanced(base)), ('generic_start', rpsi(3))):
        t = O.tilt_axis(p0)[0]; d2 = [abs(p0[k]) ** 2 - abs(p0[k ^ 4]) ** 2 for k in REP]
        OUT[f'pairs/{name}'] = dict(max_abs_tilt=max(abs(x) for x in t), d2=[round(x, 4) for x in d2], repelling_d2_positive=sum(1 for x in d2 if x > 0), attracting_d2_negative=sum(1 for x in d2 if x < 0))
    json.dump(OUT, open('phase_volume.json', 'w'), indent=1)
    print(json.dumps(OUT, indent=1))


if __name__ == '__main__':
    main()
