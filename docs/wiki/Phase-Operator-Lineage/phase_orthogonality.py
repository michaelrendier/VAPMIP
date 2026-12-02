#!/usr/bin/env python3
"""phase_orthogonality.py -- is the phase operator an orthogonal model; offset and gate as two depictions of one object (Cody 2026-12-02).  G_phi = exp(phi J), J^2 = -1; offset = phi (Lie-algebra coordinate), gate = e^{i phi} (group element).
PREDICTIONS (written and committed before the run):
 O1  d(gate)/d(phi) is perpendicular to the gate: Re(conj(g) g') = 0 to 1e-15; log-polar coordinates: <grad u, grad theta> = 0 at 1,000 random points to 1e-12 (radial arena direction perpendicular to phase direction)
 O2  G_phi^T G_phi = I (2x2) to 1e-15 for 200 phi; J^T = -J.  Tower (16x16, L_(cos phi + sin phi u)): defect |G^T G - I| = 0 for u = e1 at every phi; for u = zero-divisor direction and for a random unit imaginary: defect 0 at phi = 0 and at phi = pi (G = -I, the SIGN gate), > 0.05 at phi = pi/2
 O3  log(exp(i phi)) - i phi = -2 pi i n(phi) exactly, n = round(phi/2 pi): the gate loses exactly the integer winding number; a path unwrapped from its gates recovers the offset when every step |d phi| < pi (error 1e-12) and aliases when a step exceeds pi (error > 1)
 O4  int_0^{2pi} e^{i n phi} e^{-i m phi} dphi = 2 pi delta_nm for n, m in -5..5 (1e-12); int cos sin = 0
 O5  Hilbert-Schmidt: tr(G_phi^T G_psi) = 2 cos(phi - psi) (2x2, 1e-15); I, J, -I, -J: I is HS-orthogonal to J and -J.  Tower: tr(L_a^T L_b)/16 = cos(phi - psi) for u = e1 (1e-15); for the zero-divisor and random directions it differs by > 1e-3
 O6  critical line: at the midpoints t_n between consecutive zeros (first 30, RHP file), arg zeta(1/2 + i t_n) - (-theta(t_n)) = n pi (mod 2 pi) to 1e-9: the gate sees the zero count, the offset does not
 O7  element level: e^(phi u) e^(psi u) = e^((phi+psi) u) to 1e-15 for u = e1, random, zero-divisor (the one-parameter group exists in every jurisdiction)
 O8  arena changer A_lambda: A^T A = lambda^2 I (conformal) and A commutes with G_phi (1e-15)"""
import cmath, math, random, sys
from pathlib import Path
import numpy as np, mpmath as mp
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.box_kite import maths as M
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
random.seed(5); rng = np.random.default_rng(5)
# O1
v1 = max(abs((cmath.exp(-1j * p) * (1j * cmath.exp(1j * p))).real) for p in np.linspace(-10, 10, 2001))
v2 = 0.0
for _ in range(1000):
    z = complex(random.gauss(0, 2), random.gauss(0, 2)); h = 1e-6
    gu = ((math.log(abs(z + h)) - math.log(abs(z - h))) / (2 * h), (math.log(abs(z + 1j * h)) - math.log(abs(z - 1j * h))) / (2 * h))
    gt = ((cmath.phase(z + h) - cmath.phase(z - h)) / (2 * h), (cmath.phase(z + 1j * h) - cmath.phase(z - 1j * h)) / (2 * h))
    if abs(cmath.phase(z)) > 3.0: continue
    v2 = max(v2, abs(gu[0] * gt[0] + gu[1] * gt[1]) * abs(z) ** 2)
say(f"O1  max |Re(conj(g) dg/dphi)| over 2001 phi: {v1:.1e};  max |<grad u, grad theta>| |z|^2 over 1,000 random z (finite differences, h = 1e-6): {v2:.1e}")
# O2
Rot = lambda p: np.array([[math.cos(p), -math.sin(p)], [math.sin(p), math.cos(p)]]); J2 = np.array([[0, -1], [1, 0]])
d2 = max(np.abs(Rot(p).T @ Rot(p) - np.eye(2)).max() for p in np.linspace(-10, 10, 200))
say(f"O2  2x2: max |G^T G - I| over 200 phi = {d2:.1e};  |J^T + J| = {np.abs(J2.T + J2).max():.0e};  |J^2 + I| = {np.abs(J2@J2 + np.eye(2)).max():.0e}")
mul = lambda x, y: np.array(M.multiply(list(x), list(y)), float); one = np.zeros(16); one[0] = 1
Lm = lambda X: np.array([mul(X, np.eye(16)[j]) for j in range(16)]).T
e1 = np.zeros(16); e1[1] = 1
gv = rng.normal(size=16); gv[0] = 0; gv /= np.linalg.norm(gv)
zv = np.array(M.diagonals(1, 2)[0], float); zv /= np.linalg.norm(zv)
dirs = {"e1 (control)": e1, "random imaginary": gv, "zero-divisor": zv}
ex = lambda u, p: math.cos(p) * one + math.sin(p) * u
dfn = lambda u, p: np.abs(Lm(ex(u, p)).T @ Lm(ex(u, p)) - np.eye(16)).max()
for n, u in dirs.items():
    say(f"    tower, {n}: defect at phi = 0: {dfn(u,0):.1e};  at pi/4: {dfn(u,math.pi/4):.3f};  at pi/2: {dfn(u,math.pi/2):.3f};  at pi (SIGN gate): {dfn(u,math.pi):.1e};  at 3pi/2: {dfn(u,1.5*math.pi):.3f};  max over 200 phi: {max(dfn(u,p) for p in np.linspace(0,2*math.pi,200)):.3f}")
# O3
ph = np.linspace(-30, 30, 3001); wind = max(abs((cmath.log(cmath.exp(1j * p)).imag - p) + 2 * math.pi * round(p / (2 * math.pi))) for p in ph)
say(f"O3  log(exp(i phi)) - i phi + 2 pi n(phi): max |.| = {wind:.1e} over 3001 phi in [-30, 30]  (the gate keeps phi mod 2 pi; the integer winding n is what it loses)")
def unwrap_err(step, n=400):
    phi = np.arange(n) * step; g = np.exp(1j * phi); un = np.unwrap(np.angle(g)); return np.abs(un - (phi - phi[0])).max()
say(f"    unwrapping a sampled path from its gates: step 0.5: error {unwrap_err(0.5):.1e}; step 3.0 (< pi): {unwrap_err(3.0):.1e}; step 3.3 (> pi): {unwrap_err(3.3):.2f} (aliased)")
# O4
x = np.linspace(0, 2 * math.pi, 20001)[:-1]; dx = x[1] - x[0]
G4 = max(abs(np.sum(np.exp(1j * n * x) * np.exp(-1j * m * x)) * dx - (2 * math.pi if n == m else 0)) for n in range(-5, 6) for m in range(-5, 6))
say(f"O4  max |<e^(in phi), e^(im phi)> - 2 pi delta| for n, m in -5..5: {G4:.1e};  int cos sin dphi = {np.sum(np.cos(x)*np.sin(x))*dx:.1e}")
# O5
HS = max(abs(np.trace(Rot(a).T @ Rot(b)) - 2 * math.cos(a - b)) for a, b in zip(np.linspace(0, 6, 50), np.linspace(1, 3, 50)))
gram = [[np.trace(A.T @ B) for B in (np.eye(2), J2, -np.eye(2), -J2)] for A in (np.eye(2), J2, -np.eye(2), -J2)]
say(f"O5  2x2: max |tr(G_a^T G_b) - 2 cos(a - b)| = {HS:.1e};  Gram matrix of I, J, -I, -J (HS): {np.array(gram).round(6).tolist()}")
for n, u in dirs.items():
    dev = max(abs(np.trace(Lm(ex(u, a)).T @ Lm(ex(u, b))) / 16 - math.cos(a - b)) for a, b in ((0.3, 1.1), (0.7, 0.2), (2.0, 0.4), (1.0, 2.6), (0.0, math.pi/2)))
    say(f"    tower, {n}: max |tr(L_a^T L_b)/16 - cos(a - b)| over 5 pairs = {dev:.2e}")
# O6
mp.mp.dps = 30
zer = [mp.mpf(l.split("\t")[1]) for l in (ROOT / "RiemannHypothesisProof" / "data" / "zeros_25000_hp.tsv").read_text().splitlines()[1:31]]
worst = 0; rows = []
for n in range(1, 30):
    t = (zer[n - 1] + zer[n]) / 2; arg = mp.arg(mp.zeta(mp.mpc(0.5, t))); off = -mp.siegeltheta(t)
    d = (arg - off - n * mp.pi + mp.pi) % (2 * mp.pi) - mp.pi; worst = max(worst, abs(d)); rows.append((n, float(t), float(arg), float(off)))
say(f"O6  midpoints t_n between the first 30 zeros: max |arg zeta(1/2 + i t_n) - (-theta(t_n)) - n pi| (mod 2 pi) = {mp.nstr(worst, 3)};  e.g. n = 1, t = {rows[0][1]:.4f}: arg zeta = {rows[0][2]:.6f}, -theta = {rows[0][3]:.6f}, difference {rows[0][2]-rows[0][3]:.6f} (pi = {math.pi:.6f});  n = 2, t = {rows[1][1]:.4f}: difference {rows[1][2]-rows[1][3]:.6f} (2 pi = {2*math.pi:.6f} ~ 0 mod 2 pi)")
# O7
for n, u in dirs.items():
    say(f"O7  element law, {n}: |e^(0.7u) e^(0.5u) - e^(1.2u)| = {np.linalg.norm(mul(ex(u,0.7), ex(u,0.5)) - ex(u,1.2)):.1e}")
# O8
lam = 2.5; Aa = lam * np.eye(2); say(f"O8  arena changer: |A^T A - lambda^2 I| = {np.abs(Aa.T@Aa - lam**2*np.eye(2)).max():.1e};  [A, G_phi] = {np.abs(Aa@Rot(0.7) - Rot(0.7)@Aa).max():.1e}")
(HERE / "output_phase_orthogonality.txt").write_text("\n".join(out) + "\n")
