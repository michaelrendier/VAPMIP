#!/usr/bin/env python3
"""zero_divisor_inverse.py -- Addendum B of Alpha-NN-Error-Check.md (Cody 2026-12-02: "how would a zero divisor's inverse get done ... is it because 0/1 gives 1/0?").
PREDICTIONS (written and committed before this file was run):
 Q1  For a sedenion zero divisor X (|X| = 1) the ELEMENT 1/X := conj(X)/|X|^2 exists and X (1/X) = (1/X) X = 1 exactly (every Cayley-Dickson algebra has X conj(X) = |X|^2).
 Q2  But the REVERSE PATH fails depending on the brackets: (X^-1 X) x = x for every x, while X^-1 (X x) != x; for x in the null space of L_X (X y = 0): X^-1 (X y) = 0 but (X^-1 X) y = y.   [non-associativity: the order of operations decides]
 Q3  The failure is not special to zero divisors: for a generic sedenion X (not a zero divisor) X^-1 (X x) != x too (the sedenions are not alternative), but the multiplication MATRIX L_X is then invertible (det != 0) and its inverse L_X^-1 exists though it is not L_Z for any element Z that we can name by the formula.
 Q4  For the zero divisor: det L_X = 0 (rank 12 of 16); Cramer's rule L^-1 = adj(L)/det(L) has the 1/0; the Moore-Penrose pseudo-inverse L_X^+ exists and recovers x up to its component in the 4-dimensional null space: |x - L^+ L x| = |P_null x|.
 Q5  Matrix exponent: det(exp M) = exp(tr M) != 0 for every M (so no singular matrix is a matrix exponential); a projection (singular) is only reached as a limit t -> infinity of invertible exp(-t M).
 Q6  Z/6: 2 and 3 are zero divisors (2*3 = 0), have no inverse; units are the residues coprime to 6; Z/6 = Z/2 x Z/3 and 3 <-> (1, 0), 2 <-> (0, 2): a zero divisor is invertible on the factor where it is nonzero and zero on the other."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.box_kite import maths as M
from scipy.linalg import expm
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
rng = np.random.default_rng(11)
mul = lambda a, b: np.array(M.multiply(list(a), list(b)), float)
conj = lambda a: np.concatenate([[a[0]], -a[1:]])
one = np.zeros(16); one[0] = 1.0
Lmat = lambda X: np.array([mul(X, np.eye(16)[j]) for j in range(16)]).T
inv = lambda X: conj(X) / (X @ X)
X = np.array(M.diagonals(1, 2)[0], float); X /= np.linalg.norm(X); Xi = inv(X)
say(f"Q1  X = diagonals(1,2)[0] normalised (a de Marrais zero divisor), |X| = {np.linalg.norm(X):.3f}: |X (1/X) - 1| = {np.linalg.norm(mul(X, Xi) - one):.2e}; |(1/X) X - 1| = {np.linalg.norm(mul(Xi, X) - one):.2e}")
xs = rng.normal(size=(200, 16)); e_br = max(np.linalg.norm(mul(Xi, mul(X, x)) - x) / np.linalg.norm(x) for x in xs); e_l = max(np.linalg.norm(mul(mul(Xi, X), x) - x) for x in xs)
L = Lmat(X); U, S, Vt = np.linalg.svd(L); y = Vt[-1]
say(f"Q2  200 random x: max |X^-1 (X x) - x|/|x| = {e_br:.3f};   max |(X^-1 X) x - x| = {e_l:.1e}")
say(f"    null vector y (X y = 0, |y| = 1): |X^-1 (X y)| = {np.linalg.norm(mul(Xi, mul(X, y))):.2e}   but |(X^-1 X) y - y| = {np.linalg.norm(mul(mul(Xi, X), y) - y):.2e}")
G = rng.normal(size=16); G /= np.linalg.norm(G); Gi = inv(G); LG = Lmat(G); sg = np.linalg.svd(LG, compute_uv=False)
eg = max(np.linalg.norm(mul(Gi, mul(G, x)) - x) / np.linalg.norm(x) for x in xs)
say(f"Q3  generic unit sedenion G: max |G^-1 (G x) - x|/|x| = {eg:.3f};  singular values of L_G: min {sg.min():.3f}, max {sg.max():.3f}, det L_G = {np.linalg.det(LG):.3e}; |L_G^-1 - L_(G^-1)|_max = {np.abs(np.linalg.inv(LG) - Lmat(Gi)).max():.3f}")
sv = np.linalg.svd(L, compute_uv=False); Lp = np.linalg.pinv(L, rcond=1e-10); x = xs[0]
say(f"Q4  zero divisor: det L_X = {np.linalg.det(L):.2e};  rank {int(np.sum(sv > 1e-9))} of 16;  |x - L^+ L x| = {np.linalg.norm(x - Lp @ L @ x):.4f};  |P_null x| = {np.linalg.norm(Vt[12:] @ x):.4f}  (the part of x the forward map destroyed)")
Mm = rng.normal(size=(16, 16)); say(f"Q5  random 16x16 M: det(exp M) = {np.linalg.det(expm(Mm)):.4e};  exp(tr M) = {np.exp(np.trace(Mm)):.4e}.  Projection P = diag(1,0): exp(-t diag(0,1)) = diag(1, e^-t): det = e^-t for t = 5, 20, 50: {np.exp(-5):.2e}, {np.exp(-20):.2e}, {np.exp(-50):.2e} -> 0 only as t -> infinity")
z6 = {a: [b for b in range(6) if (a * b) % 6 == 1] for a in range(6)}
say(f"Q6  Z/6: inverses {z6};  2*3 mod 6 = {(2*3)%6};  3 -> (3 mod 2, 3 mod 3) = {(3%2, 3%3)};  2 -> (2 mod 2, 2 mod 3) = {(2%2, 2%3)}")
(HERE / "output_zero_divisor_inverse.txt").write_text("\n".join(out) + "\n")
