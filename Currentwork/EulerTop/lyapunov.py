#!/usr/bin/env python3
"""Source of the 6.1: eigenvalues of the one-step Jacobian at the balanced start of the gear flow, against the pair energies and d2."""
import json, math, random, numpy as np
from ValaQuenta.engines.operators.h_rb_hat import oblique_sigma_rb as O
import phase_volume as P
g = 0.0125; base = P.rpsi(7); b = O.balanced(base)
J = P.jac(P.step_midpoint, b, g)
ev = np.linalg.eigvals(J); rates = np.sort(np.log(np.abs(ev)) / g)[::-1]
REP = O.REP; d2 = [abs(b[k]) ** 2 - abs(b[k ^ 4]) ** 2 for k in REP]; E = [abs(b[k]) ** 2 + abs(b[k ^ 4]) ** 2 for k in REP]
out = dict(top_rates=[float(x) for x in rates[:10]], bottom_rates=[float(x) for x in rates[-4:]], d2_sorted=sorted(d2, reverse=True), pair_energy_sorted=sorted(E, reverse=True),
           sum_log_eigs_over_g=float(np.sum(np.log(np.abs(ev))) / g), sum_d2=float(sum(d2)), engine_lambda_recorded=6.141)
json.dump(out, open('lyapunov.json', 'w'), indent=1); print(json.dumps(out, indent=1))
