#!/usr/bin/env python3
"""phase_table.py -- the table of phase offsets and phase gates of a point, a line, a triangle, a circle/disk, a sphere, the n-ball volume (Cody 2026-12-02).
Definitions: offset phi in radians; gate = exp(i phi).  READING A (the records: tier8_sedenion docstring "V_n IS the Lagrangian phase offset at the n-th CD stratum"): offset(n) = V_n = pi^(n/2)/Gamma(n/2+1), the unit n-ball volume (point n=0, line n=1, disk n=2, ball n=3, ...); for the boundary spheres offset = S_(n-1) = n V_n.  READING B (standard geometry, angle accumulated): triangle = the sum of its angles (Gauss-Bonnet / Lambert: angle excess = area/R^2).  READING C (the n-ball volume continued to complex dimension s = sigma + it): arg V_s and the scaling phase t ln(lambda).
PREDICTIONS (written and committed before the run):
 T1  gate(point) = e^i; gate(line) = e^(2i); gate(disk) = -1 (to 1e-15); gate(3-ball) = exp(4 pi i/3), a primitive cube root of unity (g^3 = 1, g != 1, to 1e-15); gate(circle S^1, offset 2 pi) = 1; gate(2-sphere S^2, offset 4 pi) = 1.
 T2  the ratios between successive strata: V_2/V_1 = pi/2 and V_4/V_2 = pi/2 exactly (1e-15), the records' "R->C = C->H = pi/2"; V_8/V_4 = pi^2/12 (not pi/2); V_n/V_(n-2) = 2 pi/n for n = 2..24 (to 1e-12).
 T3  triangles: a random Euclidean triangle has angle sum pi (1e-12), gate -1; a random spherical triangle on the unit sphere has angle sum pi + area (area from L'Huilier, 1e-9); the octant triangle (three right angles) has sum 3 pi/2, excess pi/2 = (4 pi)/8, gate -i; the ideal hyperbolic triangle has angle sum 0 (deficit pi), gate 1.
 T4  the n-ball volume at real dimension has phase 0, gate 1 (arg V_n = 0 to 1e-15); on the critical line arg V_(1/2+it) = -theta(t) - arctan(2t) (1e-12) and the scaling phase of V(lambda r) is t ln lambda (1e-12)."""
import cmath, math, random, sys
from pathlib import Path
import mpmath as mp
HERE = Path(__file__).resolve().parent
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
mp.mp.dps = 30
mp.mpf.__format__ = lambda self, spec: format(float(self), spec)      # code fault fixed: mpf has no 'e' format; the first run stopped at T1 before any check ran
V = lambda n: mp.pi ** (mp.mpf(n) / 2) / mp.gamma(mp.mpf(n) / 2 + 1)
S = lambda n: n * V(n)                                    # surface of the unit ball in R^n = area of S^(n-1)
gate = lambda phi: mp.exp(1j * phi)
fmt = lambda z: f"{float(mp.re(z)):+.6f}{float(mp.im(z)):+.6f}i"
say("READING A: offset = unit n-ball volume V_n (the records), gate = exp(i V_n)")
say("  n   object                         offset V_n (rad)        gate")
names = {0: "point", 1: "line (segment [-1,1])", 2: "disk (plane circle)", 3: "3-ball", 4: "4-ball (quaternion)", 5: "5-ball (the peak, n* = 5.257)", 6: "6-ball", 8: "8-ball (octonion)", 16: "16-ball (sedenion)", 24: "24-ball (Leech)"}
for n, nm in names.items():
    say(f"  {n:<3d} {nm:<30s} {mp.nstr(V(n), 12):<22s} {fmt(gate(V(n)))}")
g0, g1, g2, g3 = gate(V(0)), gate(V(1)), gate(V(2)), gate(V(3))
say(f"T1  gate(point) = e^i: {abs(g0-mp.exp(1j)):.1e};  gate(line) = e^(2i): {abs(g1-mp.exp(2j)):.1e};  gate(disk) = -1: {abs(g2+1):.1e};  gate(3-ball)^3 - 1 = {abs(g3**3-1):.1e}, gate != 1: {abs(g3-1)>0.1}, = exp(4 pi i/3): {abs(g3-mp.exp(4j*mp.pi/3)):.1e}")
say("  boundary spheres, offset = area of S^(n-1) = n V_n:")
for n, nm in ((1, "S^0 (two points)"), (2, "S^1 (circle)"), (3, "S^2 (sphere)"), (4, "S^3"), (5, "S^4")):
    say(f"  S^{n-1}  {nm:<20s} area {mp.nstr(S(n), 12):<16s} gate {fmt(gate(S(n)))}")
say(f"    gate(S^1 = 2 pi) - 1 = {abs(gate(S(2))-1):.1e};  gate(S^2 = 4 pi) - 1 = {abs(gate(S(3))-1):.1e}")
say("\nstep ratios V_n/V_m between successive strata:")
for a, b in ((0, 1), (1, 2), (2, 4), (4, 8), (8, 16), (16, 24)):
    say(f"  V_{b}/V_{a} = {mp.nstr(V(b)/V(a), 12)}")
say(f"T2  V_2/V_1 - pi/2 = {abs(V(2)/V(1)-mp.pi/2):.1e};  V_4/V_2 - pi/2 = {abs(V(4)/V(2)-mp.pi/2):.1e};  V_8/V_4 - pi^2/12 = {abs(V(8)/V(4)-mp.pi**2/12):.1e} (pi/2 would be {float(mp.pi/2):.6f}; it is {float(V(8)/V(4)):.6f});  max |V_n/V_(n-2) - 2 pi/n| over n = 2..24: {max(abs(V(n)/V(n-2)-2*mp.pi/n) for n in range(2,25)):.1e}")
phi_zd = V(24) - V(16); say(f"    phi_ZD = V_24 - V_16 = {mp.nstr(phi_zd, 12)} rad;  gate {fmt(gate(phi_zd))}")
# T3 triangles
random.seed(3)
pts = [complex(random.random(), random.random()) for _ in range(3)]
def ang(a, b, c):
    u, v = b - a, c - a; return abs(cmath.phase(v / u))
eu = ang(pts[0], pts[1], pts[2]) + ang(pts[1], pts[2], pts[0]) + ang(pts[2], pts[0], pts[1])
say(f"\nT3  Euclidean triangle (random): angle sum - pi = {eu-math.pi:.1e}; gate {cmath.exp(1j*eu):.6f}")
def sph(p):
    import numpy as np
    v = np.array(p, float); return v / np.linalg.norm(v)
import numpy as np
rng = np.random.default_rng(3); A, B, C = (sph(rng.normal(size=3)) for _ in range(3))
def angle_at(P, Q, R):
    t1 = Q - np.dot(P, Q) * P; t2 = R - np.dot(P, R) * P; return math.acos(np.dot(t1, t2) / (np.linalg.norm(t1) * np.linalg.norm(t2)))
tot = angle_at(A, B, C) + angle_at(B, C, A) + angle_at(C, A, B)
a, b, c = (math.acos(np.dot(x, y)) for x, y in ((B, C), (C, A), (A, B))); s = (a + b + c) / 2
area = 4 * math.atan(math.sqrt(max(0, math.tan(s/2) * math.tan((s-a)/2) * math.tan((s-b)/2) * math.tan((s-c)/2))))
say(f"    spherical triangle (random, unit sphere): angle sum {tot:.9f}; pi + area (L'Huilier) {math.pi+area:.9f}; difference {abs(tot-math.pi-area):.1e}")
ex, ey, ez = np.eye(3); to = angle_at(ex, ey, ez) + angle_at(ey, ez, ex) + angle_at(ez, ex, ey)
say(f"    octant (three right angles): angle sum {to:.12f} = 3 pi/2 = {1.5*math.pi:.12f}; excess {to-math.pi:.12f} = 4 pi/8 = {math.pi/2:.12f}; gate {cmath.exp(1j*to):.6f}")
say(f"    ideal hyperbolic triangle: angle sum 0 (cited: Lambert; area = pi - sum = pi), deficit pi; gate {cmath.exp(0j):.1f}")
# T4
def theta(t): return mp.siegeltheta(t)
say("\nREADING C: the n-ball volume itself")
say(f"T4  real dimension: arg V_n for n = 0..8 and 24: max |arg| = {max(abs(mp.arg(V(n))) for n in list(range(9))+[24]):.1e} (V_n is real and positive: phase 0, gate 1)")
t = mp.mpf("14.134725141734693790457251983562"); s_ = mp.mpc(0.5, t); Vs = mp.pi ** (s_ / 2) / mp.gamma(s_ / 2 + 1)
off = mp.arg(Vs); pred = -theta(t) - mp.atan(2 * t); w = (off - pred + mp.pi) % (2 * mp.pi) - mp.pi
say(f"    complex dimension s = 1/2 + i*{mp.nstr(t, 10)} (the first zeta zero): |V_s| = {mp.nstr(abs(Vs), 8)}; offset arg V_s = {mp.nstr(off, 12)} rad = -theta(t) - arctan(2t): difference {abs(w):.1e}; gate exp(i arg V_s) = {fmt(gate(off))}")
lam = mp.mpf("2.5"); sc = (mp.pi ** (s_ / 2) / mp.gamma(s_ / 2 + 1)) * (3 * lam) ** s_ / ((mp.pi ** (s_ / 2) / mp.gamma(s_ / 2 + 1)) * 3 ** s_)
d2 = ((mp.arg(sc) - t * mp.log(lam) + mp.pi) % (2 * mp.pi)) - mp.pi
say(f"    scaling phase: V_s(lambda r)/V_s(r) at lambda = 2.5: modulus {mp.nstr(abs(sc), 10)} (lambda^(1/2) = {mp.nstr(lam**0.5, 10)}), phase {mp.nstr(mp.arg(sc), 12)} = t ln lambda (mod 2 pi): difference {abs(d2):.1e}")
(HERE / "output_phase_table.txt").write_text("\n".join(out) + "\n")
