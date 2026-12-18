# Euler top, phase volume, and the two sentence directions: pre-registration (2026-12-17, before any run)

Request (Cody): focus on the Euler-top version of the three faces (J_red, J_blue, J_green as the so(3) components, J_green the
commutator, the third operator for orthogonal context / semantic neighbourhoods, Broca/Wernicke style); test the phase volume of the gear
flow; read HAMMER; discuss the two directions of sentence construction. Nothing below uses an expected value as input.

## V. Phase volume of the existing gear flow (ValaQuenta oblique_sigma_rb; the gallery's midpoint step)
State psi in C^16 = R^32. One-step maps: (a) explicit step (engine run_train: each pair rotated by gain·tilt), (b) the gallery's midpoint step.
Jacobian by central differences (h = 1e-6); slogdet; along trajectories from (i) generic psi, (ii) balanced + 1e-9 noise, (iii) 200 random psi.
* H_V1 (volume preserving, as a symplectic flow must be): log|det J| = 0 to 1e-8 at every state.  I EXPECT THIS TO FAIL.
* Analytic prediction (derived before the run): each pair is an independent 4-dimensional block, tilt_k depends only on its own pair, so
  det J(explicit) = Π_k (1 + g·d2_k) with d2_k = |psi_k|² − |psi_{k⊕4}|². The test compares the measured determinant with this product.
  If the product does not match, the derivation is wrong and is reported as wrong.
* H_V2: cumulative log det along (i) is negative (contraction), along (ii) positive at first (the repeller), consistent with what R9 shows.
* Also recorded: |psi|² and |axis| conserved along the flow (rounding), the divergence Σ d2_k, and how many of the 8 pairs sit at the
  repelling zero-tilt angle against the attracting one.

## T. Euler top: J = (J_red, J_blue, J_green) with {J_i, J_j} = ε_ijk J_k, H = ½ Σ J_i²/I_i, dJ/dt = J × (J/I)
Integrators: explicit Euler, RK4, implicit midpoint, Strang splitting of H = H_1 + H_2 + H_3 (each H_i flow is an exact rotation).
Moments I = (1, 2, 3) (ASSIGNED, a generic top; also (1,1,2) symmetric). T = 1000, dt = 0.05 and 0.01; J(0) = (0.3, 0.8, −0.5) (ASSIGNED).
* H_T1: |J|² (the Casimir) is conserved to 1e-12 by the splitting and by midpoint; drifts in Euler and RK4.  Falsified if the splitting drifts.
* H_T2: H is bounded (no secular drift) under the splitting; secular under Euler.
* H_T3: the volume dJ1 dJ2 dJ3 is preserved by one step: det = 1 to 1e-12 for the splitting; recorded for the others (midpoint unknown to me).
* H_T4: J_red + J_blue + J_green is NOT conserved by the top (so the three-phase "sum = 0" of the code is a different statement from this).
* Check of the bracket: the exact top reproduces {J_1,J_2} = J_3 by finite differences of the flow (Poisson bracket of the coordinate functions).

## D. Two directions of sentence construction (Brown, universal tags, train / held-out files as in coder_neighbourhoods)
Tags with sentence boundary markers. Forward cost H(t_i | t_{i−1}) by position from the start; backward cost H(t_i | t_{i+1}) by position
from the end; held-out cross-entropy with add-½ smoothing.
* H_D1: the two TOTAL costs per sentence agree to within 2% (the chain rule says both factorise the same joint for a stationary chain).
* H_D2: the cost PROFILES differ: forward is high near the start and falls; backward is high near the end. If the profiles are mirror images
  within 5%, direction carries no extra information at this level and I say so.
