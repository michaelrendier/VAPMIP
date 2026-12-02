#!/usr/bin/env python3
"""critical_line_phase_offset.py -- Addendum D of Alpha-NN-Error-Check.md (Cody 2026-12-02: phase gate vs phase offset; how the 1/2 line looks in that jurisdiction; the n-ball-volume analog of the critical line in higher dimension; what the equatorial geodesic is a phase offset of).
Records read first: ValaQuenta/modules/singularity_null/maths.py (phase_gate = exp(i phi_ZD), phi_ZD = V_24 - V_16 = -0.2334; "sigma=1/2 is the equatorial geodesic"), ValaQuenta/modules/tier8_sedenion/maths.py ("V_n IS the Lagrangian phase offset at the n-th CD stratum"), VAPMIP/docs/wiki/Tuning-the-Engine/08_the_lagrangian_of_information_propagation.md ("sigma=1/2 <=> H/4 <=> pi/2").
V_s := pi^(s/2)/Gamma(s/2 + 1) (the n-ball volume continued to complex s).  theta(t) := Riemann-Siegel theta = arg Gamma(1/4 + it/2) - (t/2) ln pi (mpmath.siegeltheta).
PREDICTIONS (written and committed before the run):
 S1  for n = 1..12:  pi^(-n/2) Gamma(n/2) = 2/(n V_n) = 2 / (surface area of the unit (n-1)-sphere), to 1e-12   [the Gamma factor of the completed zeta function IS the reciprocal sphere area]
 S2  Hardy: exp(i theta(t)) zeta(1/2 + it) is real (Z(t)), imaginary part below 1e-12 for 50 values of t in [1, 200]   [on the line the phase of zeta is the pure offset -theta(t)]
 S3  arg V_{1/2+it} = -theta(t) - arctan(2t)  (mod 2 pi) to 1e-12 for the same t   [the ball volume's phase on the line is the zeta offset plus arctan(2t) -> pi/2]
 S4  pi/2 - arctan(2 gamma_n) for the zeros gamma_1 = 14.13 ... gamma_25000 = 21942.59: 0.0353 (n=1) ... 2.3e-5 (n=25000), i.e. the offset tends to pi/2 from below
 S5  |V_{1/2+it}| grows exponentially with t on the line (the Gamma in the denominator decays like exp(-pi t/4)); it is the phase, not the size, that is stable
 S6  the gate/offset relation: exp(i phi_ZD) has modulus 1 and phi_ZD = -0.23340 rad = -13.372 degrees; in 'turns' the same offset is -0.037146 (the arena factor 2 pi)"""
import sys
from pathlib import Path
import mpmath as mp
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[3]
mp.mp.dps = 40
out = []; say = lambda *a: (print(" ".join(map(str, a))), out.append(" ".join(map(str, a))))
V = lambda s: mp.pi ** (s / 2) / mp.gamma(s / 2 + 1)
w = max(abs(mp.pi ** (-mp.mpf(n) / 2) * mp.gamma(mp.mpf(n) / 2) - 2 / (n * V(mp.mpf(n)))) for n in range(1, 13))
say(f"S1  max |pi^(-n/2) Gamma(n/2) - 2/(n V_n)| for n = 1..12: {mp.nstr(w, 3)};  example n = 3: pi^(-3/2)Gamma(3/2) = {mp.nstr(mp.pi**(-1.5)*mp.gamma(1.5), 12)};  2/(S_2) with S_2 = 4 pi: {mp.nstr(2/(4*mp.pi), 12)}")
ts = [mp.mpf(1) + i * mp.mpf(199) / 49 for i in range(50)]
im = max(abs(mp.im(mp.exp(1j * mp.siegeltheta(t)) * mp.zeta(mp.mpc(0.5, t)))) for t in ts)
say(f"S2  max |Im(exp(i theta(t)) zeta(1/2 + i t))| over 50 t in [1, 200]: {mp.nstr(im, 3)};  example t = 14.134725: Z = {mp.nstr(mp.re(mp.exp(1j*mp.siegeltheta(mp.mpf('14.134725141734693')))*mp.zeta(mp.mpc(0.5, mp.mpf('14.134725141734693')))), 5)} (a zero: Z = 0)")
def wrap(x): return (x + mp.pi) % (2 * mp.pi) - mp.pi
d = max(abs(wrap(mp.arg(V(mp.mpc(0.5, t))) - (-mp.siegeltheta(t) - mp.atan(2 * t)))) for t in ts)
say(f"S3  max |arg V_(1/2+it) - (-theta(t) - arctan(2t))| (mod 2 pi) over the 50 t: {mp.nstr(d, 3)}")
gz = [mp.mpf(x) for x in ("14.134725141734693790457251983562", "21.022039638771554992628479593897", "25.010857580145688763213790992563")]
last = [l.split("\t")[1] for l in (ROOT / "RiemannHypothesisProof" / "data" / "zeros_25000_hp.tsv").read_text().splitlines()[1:]][-1]
say("S4  pi/2 - arctan(2 gamma_n):  n=1: " + mp.nstr(mp.pi / 2 - mp.atan(2 * gz[0]), 5) + ",  n=2: " + mp.nstr(mp.pi / 2 - mp.atan(2 * gz[1]), 5) + ",  n=3: " + mp.nstr(mp.pi / 2 - mp.atan(2 * gz[2]), 5) + ",  n=25000 (gamma = " + last[:10] + "): " + mp.nstr(mp.pi / 2 - mp.atan(2 * mp.mpf(last)), 5))
say("S5  |V_(1/2+it)|: " + ", ".join(f"t={t}: {mp.nstr(abs(V(mp.mpc(0.5, t))), 5)}" for t in (0, 5, 14.134725, 30, 60, 100)) + f";  V_(1/2) = {mp.nstr(V(mp.mpf(1)/2), 8)}")
phi = mp.pi ** 12 / mp.factorial(12) - mp.pi ** 8 / mp.factorial(8)
say(f"S6  phi_ZD = V_24 - V_16 = {mp.nstr(phi, 12)} rad = {mp.nstr(phi*180/mp.pi, 8)} deg = {mp.nstr(phi/(2*mp.pi), 8)} turns;  |exp(i phi_ZD)| = {mp.nstr(abs(mp.exp(1j*phi)), 12)}")
(HERE / "output_critical_line_phase_offset.txt").write_text("\n".join(out) + "\n")
