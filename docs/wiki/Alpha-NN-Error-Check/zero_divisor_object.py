#!/usr/bin/env python3
"""zero_divisor_object.py -- Addendum C of Alpha-NN-Error-Check.md (Cody 2026-12-02: "0_RB maps divergence into complex turbulent flow ... what does it map a zero divisor into ... what is the higher dimensional zero divisor object?").
PREDICTIONS (written and committed before this was run; 0_RB = Fix(G2) = span(e0, e8) is read from the records, not assumed here):
 R1  every one of the 84 diagonals e_a +- e_{b+8} has zero component on e0 and on e8: the projection onto span(e0, e8) of a zero divisor is 0.
 R2  the same holds for every element of the 336 ordered annihilating pairs (x, y), and for the whole 4-dimensional annihilator of each diagonal.
 R3  every diagonal has a kernel of dimension exactly 4 (rank of L_x = 12); the kernel itself has zero e0, e8 components.
 R4  the unit annihilators of one diagonal form a 3-sphere S^3 (a 4-dimensional real kernel).  The dimension count 14 - 3 = 11 = dim V(7,2) fits (G2 -> G2/SU(2) with fibre S^3 = SU(2)); the 14 is CITED (Moreno 1997; tangent dimension measured in VAPMIP wiki 41), not measured here.
 R5  the 84 diagonals together with their annihilators span exactly the 14-dimensional complement of span(e0, e8): rank 14."""
import itertools, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.box_kite import maths as M
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
mul = lambda a, b: np.array(M.multiply(list(a), list(b)), float)
Lmat = lambda X: np.array([mul(X, np.eye(16)[j]) for j in range(16)]).T
diag = [np.array(d, float) for a, b in M.assessors() for d in M.diagonals(a, b)]
say(f"diagonals: {len(diag)}")
proj = max(abs(d[0]) + abs(d[8]) for d in diag)
say(f"R1  max |x_0| + |x_8| over the 84 diagonals = {proj:.1e}")
kdims = []; kmax = 0.0; kvecs = []
for d in diag:
    U, S, Vt = np.linalg.svd(Lmat(d)); k = int(np.sum(S < 1e-9)); kdims.append(k); K = Vt[16 - k:]; kmax = max(kmax, np.abs(K[:, [0, 8]]).max()); kvecs.extend(K)
say(f"R3  kernel dimension of L_x over the 84 diagonals: min {min(kdims)}, max {max(kdims)};   R2/R3  max |component on e0 or e8| over all kernel basis vectors: {kmax:.1e}")
pairs = M.zero_divisor_pairs(); say(f"R2  ordered annihilating pairs from the module: {len(pairs)}")
# R4: the unit annihilators of one diagonal: kernel basis K (4 x 16); the sphere in it
d0 = diag[0]; U, S, Vt = np.linalg.svd(Lmat(d0)); K = Vt[12:]; rng = np.random.default_rng(5)
res = max(np.linalg.norm(mul(d0, (rng.normal(size=4) @ K))) for _ in range(200))
say(f"R4  kernel of one diagonal is {K.shape[0]}-dimensional; 200 random vectors of it: max |x y| = {res:.1e}  (a 3-sphere of unit annihilators)")
A = np.array(diag + kvecs); r = np.linalg.matrix_rank(A, tol=1e-9)
say(f"R5  rank of the span of the 84 diagonals and their annihilators: {r} of 16;  the e0/e8 columns are zero: {np.abs(A[:, [0, 8]]).max() < 1e-12}")
say(f"    dimension count (cited, not measured): G2 = 14; SU(2) = S^3 = 3; V(7,2) = SO(7)/SO(5) = 21 - 10 = 11 = 14 - 3")
(HERE / "output_zero_divisor_object.txt").write_text("\n".join(out) + "\n")
