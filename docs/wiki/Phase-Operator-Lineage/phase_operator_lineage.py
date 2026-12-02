#!/usr/bin/env python3
"""phase_operator_lineage.py -- runs L1..L9 of Phase-Operator-Lineage.md (predictions committed 2fb0376 before this was run).  Output: output_phase_operator_lineage.txt."""
import cmath, importlib.util, math, random, sys
from fractions import Fraction
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path.insert(0, str(ROOT))
from ValaQuenta.modules.add_scale_sign.maths import ASS
from ValaQuenta.modules.box_kite import maths as M
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
circle = load(ROOT / "GenerationalLineage/engine/toolsets/circle.py", "gl_circle")
mflow = load(ROOT / "GenerationalLineage/engine/toolsets/matrix_flow.py", "gl_mflow")
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
random.seed(20261202); rng = np.random.default_rng(20261202)
R = 1 / math.sqrt(2); phi, lam, s0 = 0.7, 2.0, 3.0
G = lambda z, p: cmath.exp(1j * p) * z; A = lambda z, s: s * z; I = lambda z: R * R / z.conjugate(); IH = lambda z: R * R / z
zs = [complex(random.gauss(0, 1.5), random.gauss(0, 1.5)) for _ in range(10000)]
# L1: log-polar ASS maps
inv_u = ASS(add=2 * math.log(R), scale=1.0, sign=-1)
def lp(z, gate=0.0, arena=1.0, inv=False):
    u, th = math.log(abs(z)), cmath.phase(z)
    if inv: u = inv_u(u)
    u = ASS.ADD(math.log(arena))(u); th = ASS.ADD(gate)(th); return cmath.exp(u + 1j * th)
e1 = max(abs(lp(z, gate=phi) - G(z, phi)) for z in zs); e2 = max(abs(lp(z, arena=s0) - A(z, s0)) for z in zs); e3 = max(abs(lp(z, inv=True) - I(z)) for z in zs)
bad = max(abs(lp(z, inv=True) - IH(z)) for z in zs)
say(f"L1  log-polar ASS maps against the complex-plane maps over 10,000 z: gate {e1:.1e}  arena {e2:.1e}  inversion {e3:.1e};   control (the wrong reading: circle inversion compared with the holomorphic z -> R^2/z): max difference {bad:.2f}")
# L2
r_a = max(abs(I(G(I(z), phi)) - G(z, phi)) for z in zs); r_b = max(abs(G(A(z, s0), phi) - A(G(z, phi), s0)) for z in zs); r_c = max(abs(I(A(I(z), s0)) - A(z, 1 / s0)) for z in zs); r_d = max(abs(IH(G(IH(z), phi)) - G(z, -phi)) for z in zs)
say(f"L2  max errors over 10,000 z:  I G I = G {r_a:.1e};   G A = A G {r_b:.1e};   I A_s I = A_(1/s) {r_c:.1e};   holomorphic inversion: G_phi -> G_(-phi) {r_d:.1e}")
# L3 exact
a = Fraction(3, 7); L = Fraction(5, 11)
SG = ASS.SIGN(-1); Iu = ASS(add=2 * L, scale=Fraction(1), sign=-1)
c1 = (SG @ ASS.ADD(a) @ ~SG) == ASS.ADD(-a); c2 = (Iu @ ASS.ADD(a) @ ~Iu) == ASS.ADD(-a); s = Fraction(3); c3 = (ASS.SCALE(s) @ ASS.ADD(a)) == (ASS.ADD(s * a) @ ASS.SCALE(s))
lhs = ASS.SCALE(s) @ ASS.ADD(a); rhs = ASS.ADD(s * a) @ ASS.SCALE(s)
say(f"L3 diagnosis: ASS.ADD / ASS.SCALE cast to float, so the third comparison above is float-vs-float: lhs.add = {lhs.add!r}, rhs.add = {rhs.add!r} (difference {abs(lhs.add - rhs.add):.1e}); with the exact constructors ASS(add, scale, sign):")
ex_l = ASS(Fraction(0), s, 1) @ ASS(a, Fraction(1), 1); ex_r = ASS(s * a, Fraction(1), 1) @ ASS(Fraction(0), s, 1)
say(f"    SCALE(s) ADD(a) = ADD(s a) SCALE(s) with Fractions: {ex_l == ex_r}  (add = {ex_l.add}, scale = {ex_l.scale})")
say(f"L3  exact (Fraction) ASS relations:  SIGN ADD(a) SIGN^-1 = ADD(-a): {c1};  I_u ADD(a) I_u^-1 = ADD(-a): {c2};  SCALE(s) ADD(a) = ADD(s a) SCALE(s): {c3}")
# L4
phi_zd = math.pi ** 12 / math.factorial(12) - math.pi ** 8 / math.factorial(8)
g_rad = cmath.exp(1j * phi_zd); g_turn = cmath.exp(2j * math.pi * (phi_zd / (2 * math.pi))); g_half = cmath.exp(1j * math.pi * (phi_zd / math.pi))
say(f"L4  gate exp(i phi_ZD): radians {g_rad:.12f}, turns {g_turn:.12f}, half-turns {g_half:.12f};  max difference {max(abs(g_rad-g_turn), abs(g_rad-g_half)):.1e};  offset: {phi_zd:.6f} rad = {phi_zd/(2*math.pi):.6f} turns = {phi_zd/math.pi:.6f} half-turns")
# L5
pc = circle.pi_unit_circles(); rows = []
for slot, d in pc.items():
    r = d["radius"]; rows.append((slot, d["role"], r, circle.pi_lattice(r)))
say("L5  circle toolset: pi-unit circles:  " + ";  ".join(f"{s}: {role} = pi -> r = {r:.6f}, lattice (a,b) = {lat}" for s, role, r, lat in rows))
six = []
for role in ("diameter", "radius", "circumference"):
    for v in (1.0, math.pi):
        c = circle.from_role(v, role); six.append((f"{role} {'1' if v == 1.0 else 'pi'}", c.radius))
distinct = sorted({round(r, 12) for _, r in six}); lat = {n: circle.pi_lattice(r) for n, r in six}
say("    six named arenas -> radii and lattice vectors: " + "; ".join(f"{n}: r = {r:.6f} {lat[n]}" for n, r in six) + f";  distinct circles: {len(distinct)}")
# L6
def refl(al): return np.array([[math.cos(2 * al), math.sin(2 * al)], [math.sin(2 * al), -math.cos(2 * al)]])
Rot = np.array([[math.cos(phi), -math.sin(phi)], [math.sin(phi), math.cos(phi)]]); rr = np.abs(refl(0.35 + 0.0) @ refl(0.0) - Rot).max()
ang = np.linspace(0, 2 * math.pi, 1000, endpoint=False); fx = max(abs(I(R * cmath.exp(1j * t)) - R * cmath.exp(1j * t)) for t in ang)
say(f"L6  two reflections (mirror angles 0 and {phi/2}): max |R R - Rot(0.7)| = {rr:.1e};  det gate = {np.linalg.det(Rot):.6f};  det arena (s={s0}) = {np.linalg.det(np.eye(2)*s0):.1f};  nullity of (gate - I) = {int(2 - np.linalg.matrix_rank(Rot - np.eye(2)))};  nullity of (arena - I) = {int(2 - np.linalg.matrix_rank(np.eye(2)*s0 - np.eye(2)))};  inversion fixes |z| = R: max |I z - z| = {fx:.1e}")
# L7
cl = {n: mflow.classify(Mx) for n, Mx in (("J (phase generator)", [[0, -1], [1, 0]]), ("aI, a = 1 (arena generator)", [[1, 0], [0, 1]]), ("aI + bJ, a = 0.3, b = 1", [[0.3, -1], [1, 0.3]]), ("boost K", [[1, 0], [0, -1]]))}
say("L7  matrix_flow classes: " + "; ".join(f"{k}: {v}" for k, v in cl.items()))
# L8
lam8 = 2.5; sg, t = 0.5, 14.134725; sc = complex(sg, t)
import mpmath as mp
V = lambda s_, r: mp.pi ** (s_ / 2) / mp.gamma(s_ / 2 + 1) * mp.mpf(r) ** s_
ratio = complex(V(sc, 3.0 * lam8) / V(sc, 3.0))
say(f"L8  s = {sc}: V_s(lambda r)/V_s(r) with lambda = {lam8}: modulus {abs(ratio):.12f} (lambda^sigma = {lam8**sg:.12f}), phase {cmath.phase(ratio):.12f} (t ln lambda mod 2 pi = {(t*math.log(lam8)+math.pi)%(2*math.pi)-math.pi:.12f})")
gate_t = cmath.exp(1j * t * math.log(lam8)) * lam8 ** sg; say(f"    arena change at dimension s = lambda^sigma * gate G_(t ln lambda): |ratio - that| = {abs(ratio - gate_t):.1e}")
w = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(1000)]
J = lambda x: 1j * x; Ji = lambda x: -1j * x; Aw = lambda x: x + math.log(lam8); Gw = lambda x, p: x + 1j * p
c8 = max(abs(J(Aw(Ji(x))) - Gw(x, math.log(lam8))) for x in w); j2 = max(abs(J(J(x)) + x) for x in w)
say(f"    log plane w = ln z:  max |J A_lambda J^-1 - G_(ln lambda)| = {c8:.1e};  max |J J w + w| = {j2:.1e}  (J^2 = -1: the point reflection, the SIGN)")
# L9
mul = lambda x, y: np.array(M.multiply(list(x), list(y)), float); one = np.zeros(16); one[0] = 1
Lm = lambda X: np.array([mul(X, np.eye(16)[j]) for j in range(16)]).T
conj_ok = lambda x: x
dirs = {}
e1v = np.zeros(16); e1v[1] = 1.0; dirs["e1 (control, octonion unit)"] = e1v
gv = rng.normal(size=16); gv[0] = 0; dirs["random unit pure-imaginary"] = gv / np.linalg.norm(gv)
zv = np.array(M.diagonals(1, 2)[0], float); dirs["zero-divisor direction (e1+e10)/sqrt2"] = zv / np.linalg.norm(zv)
ex = lambda u, p: math.cos(p) * one + math.sin(p) * u
say("\nL9  tower: G(phi) = L_(cos phi + sin phi u); phi = 0.7, psi = 0.5")
for name, u in dirs.items():
    sq = np.linalg.norm(mul(u, u) + one); el = np.linalg.norm(mul(ex(u, 0.7), ex(u, 0.5)) - ex(u, 1.2))
    G7 = Lm(ex(u, 0.7)); sv = np.sort(np.linalg.svd(G7, compute_uv=False)); orth = np.abs(G7.T @ G7 - np.eye(16)).max()
    opg = np.abs(Lm(ex(u, 0.7)) @ Lm(ex(u, 0.5)) - Lm(ex(u, 1.2))).max(); alt = np.abs(Lm(u) @ Lm(u) + np.eye(16)).max(); Gh = Lm(ex(u, math.pi / 2)); rk = int(np.sum(np.linalg.svd(Gh, compute_uv=False) > 1e-9))
    cm = np.abs(Lm(3.0 * one) @ G7 - G7 @ Lm(3.0 * one)).max()
    n4 = int(np.sum(np.abs(sv - abs(math.cos(0.7))) < 1e-9))
    say(f"    {name}:  |u u + 1| = {sq:.1e};  element law |e^(0.7u) e^(0.5u) - e^(1.2u)| = {el:.1e};  orthogonality defect {orth:.2e};  operator group-law defect {opg:.2e};  |L_u^2 + I| = {alt:.2e};  rank at phi = pi/2: {rk};  singular values equal to |cos 0.7| = {abs(math.cos(0.7)):.4f}: {n4};  [L_3, G] = {cm:.1e}")
    say(f"        singular values of G(0.7): min {sv.min():.4f}, max {sv.max():.4f}, distinct (rounded 4): {sorted(set(np.round(sv, 4)))}")
(HERE / "output_phase_operator_lineage.txt").write_text("\n".join(out) + "\n")
