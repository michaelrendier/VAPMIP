#!/usr/bin/env python3
"""alpha_nn_reverse_path.py -- P7..P11 of Alpha-NN-Error-Check.md, Addendum A (predictions committed 24b78c1 before this ran).  Output: output_alpha_nn_reverse_path.txt."""
import importlib.util, math, random, sys, copy
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location("smnnip_lagrangian_pure", ROOT / "PtolemyDesktop" / "Archive" / "ainulindale_smip_core" / "smnnip_lagrangian_pure.py")
E = importlib.util.module_from_spec(spec); sys.modules["smnnip_lagrangian_pure"] = E; spec.loader.exec_module(E)
from ValaQuenta.modules.box_kite import maths as M
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
random.seed(7); rng = np.random.default_rng(7)
inv = lambda X: X.conjugate().scale(1.0 / X.norm_sq())
# P7
mq = mo = m2 = 0.0
for _ in range(1000):
    X = E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]); x = E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]); mq = max(mq, max(abs(a - b) for a, b in zip((inv(X) * (X * x)).to_vec(), x.to_vec())))
    X = E.Octonion.rand(1.0); x = E.Octonion.rand(1.0); mo = max(mo, max(abs(a - b) for a, b in zip((inv(X) * (X * x)).to_vec(), x.to_vec())))
    X2 = E.Octonion.rand(1.0); y = X2 * (X * x); back = inv(X) * (inv(X2) * y); m2 = max(m2, max(abs(a - b) for a, b in zip(back.to_vec(), x.to_vec())))
say(f"P7  X^-1 = conj(X)/|X|^2;  max |X^-1 (X x) - x| over 1,000 random pairs:  quaternion {mq:.2e}   octonion {mo:.2e};   two octonion layers, inverses in reverse order: {m2:.2e}")
# P8
def Lmat(X):
    cols = [(X * E.Octonion([1.0 if k == j else 0.0 for k in range(8)])).to_vec() for j in range(8)]; return np.array(cols).T
X = E.Octonion.rand(1.0); L = Lmat(X); n2 = X.norm_sq()
say(f"P8  octonion X, |X|^2 = {n2:.6f}:  max |L^T L - |X|^2 I| = {np.abs(L.T @ L - n2 * np.eye(8)).max():.2e};  max |L^T - L_conj(X)| = {np.abs(L.T - Lmat(X.conjugate())).max():.2e}")
Xu = X.scale(1 / X.norm()); Lu = Lmat(Xu); say(f"    unit X: max |L^T - L^-1| = {np.abs(Lu.T - np.linalg.inv(Lu)).max():.2e};  non-unit X: max |L^T - L^-1| = {np.abs(L.T - np.linalg.inv(L)).max():.3f}  (L^-1 = L^T/|X|^2: max |L^T/|X|^2 - L^-1| = {np.abs(L.T / n2 - np.linalg.inv(L)).max():.2e})")
# P9
d = M.diagonals(1, 2)[0]; Xz = np.array(d, float); Xz = Xz / np.linalg.norm(Xz)
Ls = np.array([M.multiply(Xz, [1.0 if k == j else 0.0 for k in range(16)]) for j in range(16)]).T; sv = np.linalg.svd(Ls, compute_uv=False)
U, S, Vt = np.linalg.svd(Ls); y = Vt[-1]; xr = rng.normal(size=16)
say(f"P9  sedenion zero divisor X = diagonals(1,2)[0] normalised (Assessor (1,{2+8})): singular values of L_X, smallest 4: {np.sort(sv)[:4]};  rank {int(np.sum(sv > 1e-9))} of 16")
say(f"    y (null vector of L_X): |X y| = {np.linalg.norm(np.array(M.multiply(Xz, y))):.2e};  |X x - X(x + y)| = {np.linalg.norm(np.array(M.multiply(Xz, xr)) - np.array(M.multiply(Xz, xr + y))):.2e}  while |y| = {np.linalg.norm(y):.2f}:  two different inputs, one output")
# P10
W = rng.normal(size=(8, 8)); x = rng.normal(size=8); b = W @ x
say(f"P10 generic 8x8 real W: |W^T (W x) - x| / |x| = {np.linalg.norm(W.T @ b - x) / np.linalg.norm(x):.3f};  |W^-1 (W x) - x| / |x| = {np.linalg.norm(np.linalg.inv(W) @ b - x) / np.linalg.norm(x):.1e};  ReLU(W x) zeroes {int(np.sum(b < 0))} of 8 entries")
# P11
random.seed(3); lk = E.LKinetic(8, 8, 0.01, 0.1); psi = [random.gauss(0, 1) for _ in range(8)]; g = [random.gauss(0, 1) for _ in range(8)]
pre = [sum(lk.W[i][j] * g[i] for i in range(8)) for j in range(8)]; post = lk.yang_mills_update(psi, g, 0.005)
say(f"P11 LKinetic.yang_mills_update: |grad_input(returned) - W_pre^T grad| / |W_pre^T grad| = {np.linalg.norm(np.array(post) - np.array(pre)) / np.linalg.norm(pre):.3e}  (lr = 0.005, momentum 0.9)")
(HERE / "output_alpha_nn_reverse_path.txt").write_text("\n".join(out) + "\n")
