# The generational lineage of the phase operator and the arena changer

*2026-12-02, Claude Sonnet 5.5, with Cody; skills `Yoga-generational-lineage` (§0–§9) and `Yoga-cs-paper-code-conventions` (§8, §12) running. Status at this commit: **REGISTERED, NOT YET RUN.***

**Cody:** "find the generational lineage of the phase operator ... the arena changer ... do the tests" and, mid-run: "like the n-ball volume scalar scaling function ... what is the scalar phase scaling function".

**Objects.** *Phase operator* G_φ: z ↦ e^{iφ} z (the gate of the records: exp(iφ_ZD)). *Arena changer* A_λ: z ↦ λ z (a change of the unit that fixes the circle: λ ∈ {2, π, 1/π, 1/ln 10, …}; Part F of the derivation chain). *Ptolemy inversion* I_R: z ↦ R²/z̄ (the records' NULL map, R = 1/√2). *Scalar scaling function:* the n-ball volume V_s = π^(s/2)/Γ(s/2+1), so that V(λr) = λ^s V(r) (dimension s is the scaling exponent; V_s the normalisation).

**Method (the skill).** Decompose against the tiers (ADD, SCALE, SIGN at tier 0; REFLECT, ROTATE, DILATE at tier 1); build each step as an `ASS` word; run the §3 decomposition test; classify with the `matrix_flow` and `circle` toolsets; control before measurement; report in the §9 table; end with "no new generator" or the §5 signature that fired. Native space (§7b): log-polar (u = ln r, θ), where the maps are linear.

## Predictions (written before the run; what each returns if the idea is wrong)

| id | what | prediction | if false |
|---|---|---|---|
| **L1** | gate, arena change and inversion as maps on (u, θ): G_φ = ADD(φ) on θ; A_λ = ADD(ln λ) on u; I_R = ASS(add = 2 ln R, sign = −1) on u, θ untouched | the complex-plane maps equal the log-polar ASS maps to 1e-12 on 10,000 random z | the lineage reading is wrong |
| **L2** | relations (plane arithmetic): G and A commute; **I_R commutes with G** (circle inversion leaves the argument unchanged); I_R A_s I_R = A_(1/s); the holomorphic inversion z ↦ R²/z flips the gate: G_φ ↦ G_(−φ) | all to 1e-12. (My first sketch put a sign flip on θ for I_R; arg(1/z̄) = +arg z, so it is wrong, corrected before the run.) | the relations differ |
| **L3** | exact (Fraction) `ASS` relations: SIGN(−1) ADD(a) SIGN(−1)⁻¹ = ADD(−a); I_u ADD(a) I_u⁻¹ = ADD(−a); SCALE(s) ADD(a) = ADD(s·a) SCALE(s) | equal exactly | the tier-0 signature `[SCALE, ADD] = ADD` fails |
| **L4** | angle-unit arena: the gate e^{iφ} is the same number whether the angle is given in radians, turns (full turn = 1) or half-turns (full turn = 2); the offset φ_ZD = −0.233401 rad becomes −0.037147 turns and −0.074294 half-turns | gate identical to 1e-15; the offset changes by the arena factor | the offset is invariant (it is not) |
| **L5** | `circle` toolset: π-unit circles Add: C = π (r = ½), Scale: A = π (r = 1), Sign: d = π (r = π/2); the six named arenas (d, r, C ∈ {1, π}) | radii at lattice points (a, b) in 2^a π^b: (−1,0), (0,0), (−1,1); the six named arenas give **5 distinct circles** (C = π is d = 1) | the repository's placement differs from the lattice reading |
| **L6** | §3 decomposition: G_0.7 = product of two reflections (mirror angles 0.35 apart); det G = +1; det A_s = s²; fixed set of G, A = {0}; fixed set of I_R = the circle \|z\| = R | rotation = 2 reflections to 1e-14; the circle fixed to 1e-12 | the phase operator needs more than REFLECT |
| **L7** | `matrix_flow` classification of the generators: J → centre; aI (a > 0) → star (unstable); aI + bJ → unstable spiral; boost K → saddle | as listed | the toolset's circle kinds differ |
| **L8** | **the scalar phase scaling function.** At complex dimension s = σ + it: V_s(λ r) / V_s(r) = λ^s has modulus λ^σ and phase **t ln λ**; the arena change at dimension s equals λ^σ times the gate G_(t ln λ); in the log plane w = ln z: A_λ is w ↦ w + ln λ, G_φ is w ↦ w + iφ, J (w ↦ iw) conjugates one into the other, J A_λ J⁻¹ = G_(ln λ), and J² = −1 (point reflection) | exact to 1e-15 | the phase operator is not the arena changer turned by J |
| **L9** | the tower (sedenions, the module's multiplication): G(φ) := L_(cos φ + sin φ û) for û = e₁ (control: an octonion unit), a random unit pure-imaginary sedenion, and û_z = (e₁ + e₁₀)/√2 (a zero-divisor direction, û_z² = −1). Element level: e^{φû} e^{ψû} = e^{(φ+ψ)û} for all three (power-associativity). Operator level: **e₁: G orthogonal, operator group law holds, L_û² = −I**; **random û: G not orthogonal (defect > 1e-3), L_û² ≠ −I, operator group law fails**; **û_z: exactly 4 singular values equal \|cos φ\| (the kernel directions are contracted), rank 12 at φ = π/2, not orthogonal, operator group law fails**. L_s (real scalar) commutes with every G | as listed | the phase operator is an isometry through a zero divisor |

Nothing is fitted. A prediction that lands is rerun with its control (L9's control is û = e₁; L1's is a deliberately wrong inversion with a flipped θ).

## Results

*(not yet run)*
