#!/usr/bin/env python3
"""alpha_nn_tower_check.py -- runs T0..T6 of Alpha-NN-Error-Check.md (predictions P0..P6 were registered and committed, 4447489, before this file was run).
Loads PtolemyDesktop/Archive/ainulindale_smip_core/smnnip_lagrangian_pure.py unmodified (importlib).  Seeded; output_alpha_nn_tower_check.txt."""
import importlib.util, math, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
SRC = ROOT / "PtolemyDesktop" / "Archive" / "ainulindale_smip_core" / "smnnip_lagrangian_pure.py"
spec = importlib.util.spec_from_file_location("smnnip_lagrangian_pure", SRC); E = importlib.util.module_from_spec(spec); sys.modules["smnnip_lagrangian_pure"] = E; spec.loader.exec_module(E)
out = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)
random.seed(1)
say(f"engine: {SRC.relative_to(ROOT)}   (unmodified; loaded by importlib)")
# ---- T0
tw = E.SMNNIPTower(vocab_size=8, hidden_dim=8, context_len=2)
al = [(l.algebra, l.g, l.hbar, l.alpha) for l in tw.layers]
say("\nT0  alpha_NN = g^2/(4 pi hbar) from each layer's own constants (layer.alpha, and recomputed):")
for n, g, h, a in al: say(f"    {n}: g = {g}  hbar = {h}  alpha = {a:.6e}   recomputed {g*g/(4*math.pi*h):.6e}")
a_ = [x[3] for x in al]; say(f"    spread max/min = {max(a_)/min(a_):.4f};  R,C,H max/min = {max(a_[:3])/min(a_[:3]):.4f};  O / mean(R,C,H) = {a_[3]/(sum(a_[:3])/3):.4f}")
# ---- T1
def relerr(x, y, cls):
    z = x * y; return abs(z.norm() - x.norm() * y.norm()) / max(1e-300, x.norm() * y.norm())
w1 = max(relerr(E.Complex(random.gauss(0, 1), random.gauss(0, 1)), E.Complex(random.gauss(0, 1), random.gauss(0, 1)), E.Complex) for _ in range(1000))
w2 = max(relerr(E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]), E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]), E.Quaternion) for _ in range(1000))
w3 = max(relerr(E.Octonion.rand(1.0), E.Octonion.rand(1.0), E.Octonion) for _ in range(1000))
say(f"\nT1  max relative error of |xy| = |x||y| over 1,000 random pairs:  C {w1:.2e}   H {w2:.2e}   O {w3:.2e}")
# ---- T2
f = 0; m = 0.0; fo = 0; mo = 0.0
for _ in range(1000):
    z = E.Complex(random.gauss(0, 1), random.gauss(0, 1)); u = E.Complex(random.gauss(0, 1), random.gauss(0, 1)); p = z * u
    q = E.Quaternion(z.re, z.im, 0, 0) * E.Quaternion(u.re, u.im, 0, 0); d = max(abs(q.w - p.re), abs(q.x - p.im), abs(q.y), abs(q.z)); m = max(m, d); f += d > 1e-12
    o = E.Octonion([z.re, z.im, 0, 0, 0, 0, 0, 0]) * E.Octonion([u.re, u.im, 0, 0, 0, 0, 0, 0]); c = o.components
    d2 = max(abs(c[0] - p.re), abs(c[1] - p.im), *[abs(x) for x in c[2:]]); mo = max(mo, d2); fo += d2 > 1e-12
say(f"\nT2  C -> H by (re, im) -> (w, x): max difference {m:.2e}, failures {f}/1000;   C -> O by (re, im) -> (c0, c1): max difference {mo:.2e}, failures {fo}/1000")
# ---- T3
fa = fb = 0; ma = mb = 0.0
for _ in range(1000):
    q = E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]); r = E.Quaternion(*[random.gauss(0, 1) for _ in range(4)]); p = q * r; P = [p.w, p.x, p.y, p.z]
    naive = lambda h: E.Octonion([h.w, h.x, h.y, h.z, 0, 0, 0, 0]); sub = lambda h: E.Octonion([h.w, h.x, h.y, 0, h.z, 0, 0, 0])
    on = (naive(q) * naive(r)).components; os_ = (sub(q) * sub(r)).components
    dn = max(max(abs(on[i] - P[i]) for i in range(4)), max(abs(x) for x in on[4:])); ds = max(max(abs(os_[i] - P[k]) for i, k in zip((0, 1, 2, 4), range(4))), abs(os_[3]), abs(os_[5]), abs(os_[6]), abs(os_[7]))
    ma = max(ma, dn); mb = max(mb, ds); fa += dn > 1e-12; fb += ds > 1e-12
say(f"\nT3  H -> O, 1,000 random quaternion pairs (product in H against product in O):")
say(f"    (a) naive  (w,x,y,z) -> components 0,1,2,3 : failures {fa}/1000, max difference {ma:.3f}")
say(f"    (b) subalgebra (w,x,y,z) -> components 0,1,2,4 : failures {fb}/1000, max difference {mb:.2e}")
eo = lambda i, j: (lambda a, b: (a * b).components)(E.Octonion([1.0 if k == i else 0.0 for k in range(8)]), E.Octonion([1.0 if k == j else 0.0 for k in range(8)]))
say(f"    table: e1*e2 = {[round(x) for x in eo(1,2)]} (index of the 1 is the product);  e2*e3 = {[round(x) for x in eo(2,3)]};  Quaternion class: i*j = k (index 3)")
# ---- T4
def fresh(): 
    random.seed(1); return E.SMNNIPTower(vocab_size=8, hidden_dim=8, context_len=2)
random.seed(2); ctx = [[random.random() for _ in range(8)] for _ in range(2)]
t = fresh(); t.forward(ctx)
say("\nT4  NoetherMonitor after ONE clean forward pass:  history lengths " + str([len(l.noether.history) for l in t.layers]) + ";  violation " + str([l.noether.violation() for l in t.layers]) + ";  is_conserved " + str([l.noether.is_conserved() for l in t.layers]))
t = fresh(); psi = t.flatten_context(ctx); rng = random.Random(3)
for l in t.layers:
    psi, _ = l.forward(psi); rng.shuffle(psi)                                  # mutation between levels: the vector is shuffled
say("    after ONE pass with the vector SHUFFLED between layers:  history lengths " + str([len(l.noether.history) for l in t.layers]) + ";  violation " + str([l.noether.violation() for l in t.layers]) + ";  is_conserved " + str([l.noether.is_conserved() for l in t.layers]))
t = fresh(); t.forward(ctx); psi = t.flatten_context(ctx)
for l in t.layers:
    psi, _ = l.forward(psi); rng.shuffle(psi)
say("    (unregistered extra) a clean pass followed by a shuffled pass on the same tower:  violation " + str([round(l.noether.violation(), 6) for l in t.layers]) + ";  is_conserved " + str([l.noether.is_conserved() for l in t.layers]) + ";  tolerance 0.01")
# ---- T5
t = fresh(); psi = t.flatten_context(ctx); rows = []
for l in t.layers:
    pin = list(psi); pout, _ = l.forward(pin)
    J_mon = l.g * sum(a * b for a, b in zip(pin, [max(0.0, x) for x in pout])); J_self = l.g * sum(x * x for x in pout); n2 = sum(x * x for x in pout)
    rows.append((l.algebra, l.g, n2, J_self, J_mon)); psi = pout[:l.out_dim] + [0.0] * max(0, l.out_dim - len(pout))
say("\nT5  on one forward pass (untrained, seed 1): layer, g, ||psi_out||^2, J = g psi.psi, J_monitor = g psi_in.psi_out(relu)")
for r in rows: say(f"    {r[0]}: g {r[1]:.3f}  |psi|^2 {r[2]:.6f}  J {r[3]:.3e}  J_mon {r[4]:.3e}")
for name, k in (("|psi|^2", 2), ("J", 3), ("J_monitor", 4)):
    v = [r[k] for r in rows]; say(f"    relative spread of {name} across the 4 layers: (max-min)/mean = {(max(v)-min(v))/(sum(v)/len(v)):.3f}")
# ---- T6
inc = lambda comps, dim: [list(c) + [0.0] * (dim - len(c)) for c in comps]
x0 = [[random.gauss(0, 1)] for _ in range(4)]                      # four real numbers
dims = [1, 2, 4, 8]; mx_clean = 0.0; lev = [x0]
for d in dims[1:]: lev.append(inc(lev[-1], d))
ref = lambda d: inc(x0, d)
for l, d in zip(lev, dims): mx_clean = max(mx_clean, max(abs(a - b) for u, v in zip(l, ref(d)) for a, b in zip(u, v)))
lev2 = [x0]
for i, d in enumerate(dims[1:], start=1):
    nxt = inc(lev2[-1], d)
    if i == 2: nxt[0][0] += 1e-3                                       # injected mutation at the H level
    lev2.append(nxt)
mx_inj = [max(abs(a - b) for u, v in zip(l, ref(d)) for a, b in zip(u, v)) for l, d in zip(lev2, dims)]
say(f"\nT6  carry-only tower R->C->H->O (CD inclusion): max |level - embedded input| = {mx_clean:.1e}.  With 1e-3 injected at the H level: per level {[f'{x:.1e}' for x in mx_inj]}")
(HERE / "output_alpha_nn_tower_check.txt").write_text("\n".join(out) + "\n")
