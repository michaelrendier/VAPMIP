#!/usr/bin/env python3
"""phase_orthogonality_followup.py -- follow-ups to phase_orthogonality.py (its O5 tower prediction and O6 prediction failed as registered; see Phase-Operator-Lineage.md Addendum B).
PREDICTIONS (written and committed before this was run):
 F1  O6 corrected.  zeta(1/2) = -1.46 < 0, so Z(t) < 0 before the first zero and sign Z = (-1)^(n+1) after n zeros:  arg zeta(1/2 + i t_n) - (-theta(t_n)) = (n+1) pi (mod 2 pi) at the midpoints t_n between zero n and zero n+1, for n = 1..29, to 1e-9.
 F2  the orthogonality defect law.  L_u is skew-symmetric for a pure imaginary unit u in every direction (L_u^T = -L_u, 1e-15); hence G^T G = I + sin^2(phi) (L_u^T L_u - I) and the squared singular values of G(phi) are 1 + sin^2(phi) (s^2 - 1), s the singular values of L_u (sorted lists, 1e-12), for the three directions at phi in {0.3, 0.7, 1.2, 2.0}.
 F3  the HS inner product does not see the defect: tr(L_u^T L_u) = 16 for every unit u (1e-12), because each row and column of L_u contains every component of u once, with a sign."""
import math, sys
from pathlib import Path
import numpy as np, mpmath as mp
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.box_kite import maths as M
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
rng = np.random.default_rng(5)
mp.mp.dps = 30
zer = [mp.mpf(l.split("\t")[1]) for l in (ROOT / "RiemannHypothesisProof" / "data" / "zeros_25000_hp.tsv").read_text().splitlines()[1:31]]
worst = 0
for n in range(1, 30):
    t = (zer[n - 1] + zer[n]) / 2; d = (mp.arg(mp.zeta(mp.mpc(0.5, t))) + mp.siegeltheta(t) - (n + 1) * mp.pi + mp.pi) % (2 * mp.pi) - mp.pi; worst = max(worst, abs(d))
say(f"F1  n = 1..29: max |arg zeta + theta - (n+1) pi| (mod 2 pi) = {mp.nstr(worst, 3)}")
mul = lambda x, y: np.array(M.multiply(list(x), list(y)), float); one = np.zeros(16); one[0] = 1
Lm = lambda X: np.array([mul(X, np.eye(16)[j]) for j in range(16)]).T
e1 = np.zeros(16); e1[1] = 1; gv = rng.normal(size=16); gv[0] = 0; gv /= np.linalg.norm(gv); zv = np.array(M.diagonals(1, 2)[0], float); zv /= np.linalg.norm(zv)
dirs = {"e1": e1, "random imaginary": gv, "zero-divisor": zv}
for name, u in dirs.items():
    Lu = Lm(u); sk = np.abs(Lu.T + Lu).max(); su = np.linalg.svd(Lu, compute_uv=False); worst2 = 0
    for p in (0.3, 0.7, 1.2, 2.0):
        G = Lm(math.cos(p) * one + math.sin(p) * u); sg = np.sort(np.linalg.svd(G, compute_uv=False) ** 2); pred = np.sort(1 + math.sin(p) ** 2 * (su ** 2 - 1)); worst2 = max(worst2, np.abs(sg - pred).max())
    say(f"F2  {name}: |L_u^T + L_u| = {sk:.1e};  max |sv(G)^2 - (1 + sin^2 phi (s^2 - 1))| over four phi = {worst2:.1e};  singular values of L_u: min {su.min():.4f}, max {su.max():.4f}")
    say(f"F3  {name}: tr(L_u^T L_u) = {np.trace(Lu.T @ Lu):.12f}")
(HERE / "output_phase_orthogonality_followup.txt").write_text("\n".join(out) + "\n")
