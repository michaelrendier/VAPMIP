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

## Results (run 2026-12-02; `phase_operator_lineage.py`, raw output `output_phase_operator_lineage.txt`; :CALCULATED)

| id | predicted | result | verdict |
|---|---|---|---|
| L1 | log-polar ASS maps = plane maps to 1e-12 | gate 2.4e-15, arena 7.4e-15, inversion 4.4e-14; control (wrong reading, holomorphic inversion) differs by 38.06 | as predicted |
| L2 | I commutes with G; I A_s I = A_(1/s); holomorphic inversion flips G; G A = A G | 1.8e-15, 5.0e-16, 1.8e-15, 4.0e-15 | as predicted |
| L3 | three exact ASS relations | first two **True**; the third printed **False**: `ASS.ADD` and `ASS.SCALE` cast their arguments to float, so the comparison was float against float (add 1.2857142857142856 against 1.2857142857142858); with the exact constructors `ASS(add, scale, sign)` it is **True** (add 9/7, scale 3) | prediction failed as registered; cause is the float cast in the two class constructors (a nuance of the engine, not the maths); failure kept |
| L4 | gate invariant; offset scales with the arena | gate identical (difference 0); −0.233401 rad = −0.037147 turns = −0.074294 half-turns | as predicted |
| L5 | lattice (−1,0), (0,0), (−1,1); 5 distinct circles | Add (C = π): r = ½ (−1,0); Scale (A = π): r = 1 (0,0); Sign (d = π): r = π/2 (−1,1); six named arenas, 5 distinct circles (C = π is d = 1) | as predicted |
| L6 | rotation = 2 reflections; det; fixed sets | 0.0; det gate +1, det arena 9 (s = 3); nullities 0, 0; inversion fixes the circle to 2.8e-16 | as predicted |
| L7 | centre / star / unstable spiral / saddle | J: centre; aI: star; aI + bJ: unstable spiral; K: saddle | as predicted |
| L8 | the scalar phase scaling function | at s = ½ + 14.134725 i, λ = 2.5: V_s(λr)/V_s(r) has modulus 1.581138830084 (= λ^½) and phase 0.385146900731 (= t ln λ mod 2π); \|ratio − λ^σ G_(t ln λ)\| = 8e-16; in the log plane J A_λ J⁻¹ = G_(ln λ) exactly (0.0) and J² = −1 (0.0) | as predicted |
| L9 | tower | **e₁ (control):** orthogonality defect 2e-17, operator group law 1e-16, L_û² = −I, all singular values 1. **Random û:** defect 0.261, group-law defect 0.194, \|L_û² + I\| 0.629, singular values 0.7689…1.1869. **Zero-divisor û:** defect 0.415, group-law defect 0.309, \|L_û² + I\| 1.0, **exactly 4 singular values = \|cos 0.7\| = 0.7648**, rank 12 at φ = π/2, singular values 0.7648…1.1895. Element law e^(φû)e^(ψû) = e^((φ+ψ)û) holds to 1.6e-16 in all three; real-scalar commutation 0 in all | as predicted |

### Report (skill §9)

| operation | tier | descends from | status |
|---|---|---|---|
| arena changer A_λ (r → λr) | 0: SCALE; in u = ln r it is ADD(ln λ) | SCALE | irreducible (L1, L3) |
| phase operator G_φ (z → e^(iφ) z) | 1: ROTATE = ADD(φ) on θ; two REFLECTs in the plane; **= J · A_(e^φ) · J⁻¹ in the log plane** | ADD on θ; REFLECT∘REFLECT; SCALE turned by J | derived (L1, L6, L8) |
| quarter turn J (w → iw) | 1: J² = −1 = SIGN (point reflection in (u, θ)) | SIGN, REFLECT | derived (L8, L6) |
| circle inversion I_R | 1: REFLECT in u (mirror u = ln R), θ untouched | SIGN∘ADD on u | derived (L1, L2) |
| phase operator in the tower, G(φ) = cI + s L_û | operator ADD of SCALEd operators | SCALE, ADD (composed), then the sedenion table | derived; **not an isometry** outside ℝ, ℂ, ℍ, 𝕆 (L9) |

**Scalar scaling and phase scaling functions.** The scalar scaling function is λ ↦ λ^s with V_s the normalising constant (the unit ball's volume): V(λr) = λ^s V(r). Continued to complex dimension s = σ + it the same function has modulus λ^σ and **phase t·ln λ** (L8): the scalar phase scaling function. So the arena changer at an imaginary dimension *is* a phase gate, G_(t ln λ), and the phase operator is the arena changer turned by the quarter turn J in the log plane. The offset of the normalising constant itself on the critical line is arg V_(½+it) = −θ(t) − arctan(2t) (Addendum D of `Alpha-NN-Error-Check.md`).

**Emergence check (§5).** The signature "a quantity that changes length where only isometries were in play" fires in the tower (L9: singular values 0.7648…1.1895 for a zero-divisor direction; the same loss appears for a generic imaginary direction, so it is the sedenions' failure of alternativity, not zero divisors alone). It does not need a new generator: G(φ) = c I + s L_û is built from SCALE and ADD of operators (a branch, not a graft). The zero-divisor-specific part: the 4-dimensional annihilator is contracted by exactly |cos φ|, the arena changer acting inside the phase operator on the kernel. **No new generator required.**

## Addendum A: the table of phase offsets and gates (Cody's question; `phase_table.py`, predictions T1–T4 committed before the run; output `output_phase_table.txt`; :CALCULATED, 30 digits)

Definitions: offset φ in radians, gate = e^(iφ). **Reading A** (the records, `tier8_sedenion`: "V_n IS the Lagrangian phase offset at the n-th CD stratum"): offset = unit n-ball volume V_n; for the boundary spheres, offset = area of S^(n−1) = n V_n. **Reading B** (standard geometry): the angle a figure accumulates (triangle: sum of angles; Gauss–Bonnet / Lambert). **Reading C**: the n-ball volume itself, at real and at complex dimension.

| object | n | offset (rad) | gate | note |
|---|---|---|---|---|
| point | 0 | V₀ = 1 | 0.5403 + 0.8415i | |
| line (segment [−1,1]) | 1 | V₁ = 2 | −0.4161 + 0.9093i | |
| disk (plane circle) | 2 | V₂ = π | **−1** | the SIGN gate (antipode e^(iπ)) |
| 3-ball | 3 | V₃ = 4π/3 | −½ − (√3/2)i | a primitive cube root of unity (g³ = 1 to 1.3e-30) |
| 4-ball | 4 | π²/2 = 4.9348 | 0.2206 − 0.9754i | |
| 5-ball | 5 | 8π²/15 = 5.2638 | 0.5239 − 0.8518i | the maximum of V_n (n* ≈ 5.257) |
| 8-ball | 8 | π⁴/24 = 4.0587 | −0.6081 − 0.7939i | octonion stratum |
| 16-ball | 16 | π⁸/8! = 0.23533 | 0.9724 + 0.2332i | sedenion stratum |
| 24-ball | 24 | π¹²/12! = 0.0019296 | 0.999998 + 0.0019i | Leech stratum |
| circle S¹ | | 2π | **1** | full turn |
| 2-sphere S² | | 4π | **1** | two full turns (the spinor period) |
| 3-sphere S³ | | 2π² = 19.739 | 0.6297 + 0.7769i | |
| two points S⁰ | | 2 | −0.4161 + 0.9093i | |
| Euclidean triangle | | π (angle sum; error 4e-16) | **−1** | Reading B |
| spherical triangle, unit sphere | | π + area (checked 1.4e-15, random triangle) | −e^(i·area) | octant (three right angles): 3π/2, excess π/2 = 4π/8, gate −i |
| ideal hyperbolic triangle | | 0 (deficit π; cited: Lambert, not computed here) | 1 | |
| the n-ball volume, real n | any | arg V_n = 0 | 1 | V_n is real and positive: a pure scale |
| n-ball volume, complex n = ½ + it | | arg V_s = −θ(t) − arctan(2t) (error 3.9e-31); at the first zeta zero 0.193233 | 0.9814 + 0.1920i | \|V_s\| = 8113.08 |
| scaling phase, V(λr) at s = σ + it | | t ln λ (error 1.6e-30; λ = 2.5: 0.385147) | e^(it ln λ), modulus λ^σ | the phase scaling function |

Step ratios between strata: V₁/V₀ = 2; **V₂/V₁ = V₄/V₂ = π/2 exactly** (the Phase 8 claim "R→C = C→H = π/2", confirmed by arithmetic: 0 and 2e-31); V₈/V₄ = π²/12 = 0.8225 (not π/2); V₁₆/V₈ = 0.05798; V₂₄/V₁₆ = 0.0082; V_n/V_(n−2) = 2π/n for n = 2…24 (2e-31). φ_ZD = V₂₄ − V₁₆ = −0.233401 rad, gate 0.9729 − 0.2313i.

Limits: "the phase offset of a point/line/triangle/sphere" is not a standard-maths notion; the table gives three readings and says which row belongs to which. Reading A treats a volume as an angle (an arena choice: radians); Reading B is standard; the hyperbolic row is cited, not computed.

## Addendum B: is the phase operator an orthogonal model? Offset and gate as two depictions of one object (Cody; predictions O1–O8 and follow-ups F1–F3 committed before their runs; `phase_orthogonality.py`, `phase_orthogonality_followup.py`; outputs beside this page; :CALCULATED)

The object: G_φ = exp(φJ), J² = −1. Offset φ ∈ ℝ (Lie-algebra coordinate); gate e^(iφ) (group element). "Orthogonal" tested in seven senses.

| id | sense | result | verdict |
|---|---|---|---|
| O1 | velocity ⟂ position: Re(ḡ·dg/dφ) = 0; arena direction ⟂ phase direction (∇ln\|z\| · ∇arg z = 0) | 0.0; 1.3e-9 | the identity holds. **Tolerance missed as registered** (1e-12): the second check used central differences at h = 1e-6, whose noise floor is about 1e-9; analytically ∇u = (x,y)/\|z\|², ∇θ = (−y,x)/\|z\|², dot product 0 |
| O2 | matrix orthogonality | plane: GᵀG − I ≤ 2.2e-16, Jᵀ = −J, J² = −I. Tower, defect max over φ: e₁ **0.000**; random imaginary **0.513**; zero divisor **1.000**. At φ = 0 and **φ = π (the SIGN gate) the defect is 0 for all three** (≤ 1.5e-32); at π/2: 0.000, 0.513, 1.000 | as predicted |
| O3 | information: gate = offset mod 2π | log(e^(iφ)) − iφ = −2πi·n(φ), error 1.1e-16 over 3001 φ: the gate loses exactly the integer winding. Unwrapping a sampled path from its gates: step 3.0 error 3e-12; **step 3.3 (> π) aliased, error 2507** | as predicted |
| O4 | characters | ⟨e^(inφ), e^(imφ)⟩ = 2πδ_nm (5.2e-16); ∫cos·sin = 0 | as predicted |
| O5 | Hilbert–Schmidt | plane: tr(G_aᵀG_b) = 2cos(a−b) (2.2e-16); Gram of I, J, −I, −J: I ⟂ J, I ⟂ −J, J ⟂ −I. **Tower: tr(L_aᵀL_b)/16 = cos(a−b) for all three directions** (1.1e-16, 1.4e-16, 1.4e-16) | plane as predicted; **tower prediction failed** (I predicted the zero-divisor and random directions would deviate by > 1e-3): F3 explains it |
| O6 | critical line: arg ζ(½+it) against −θ(t) | **registered relation failed** (nπ; worst 3.14) because I omitted the initial sign: ζ(½) = −1.46 < 0. Corrected (F1): arg ζ(½+it_n) − (−θ(t_n)) = (n+1)π (mod 2π) at the midpoints between zeros n and n+1, n = 1..29, error 1.3e-29 | prediction failed as registered; corrected relation holds |
| O7 | homomorphism, element level | e^(0.7u)e^(0.5u) = e^(1.2u) to 1.6e-16 (e₁), 1.6e-16 (random), 1.1e-16 (zero divisor) | as predicted |
| O8 | arena changer | AᵀA = λ²I (0.0); [A, G_φ] = 0.0 | as predicted (conformal and commuting) |
| F2 | defect law | L_u is skew-symmetric (0.0) in every direction; **sv(G(φ))² = 1 + sin²φ (s² − 1)**, s the singular values of L_u, to 1.1e-15 / 1.3e-15 / 2.2e-16. Zero divisor: s ∈ {0, 1, √2} (min 0.0000, max 1.4142) so sv(G) ∈ {\|cos φ\|, 1, √(1 + sin²φ)}; random: s ∈ [0.4370, 1.3450]; e₁: s = 1 | as predicted |
| F3 | HS blind to the defect | tr(LᵀL) = 16.000000000000 for every unit direction | as predicted |

### What it says
* **The phase operator is an orthogonal model where the algebra is a composition algebra** (ℝ, ℂ, ℍ, 𝕆): G_φ ∈ SO(n), generator skew and orthogonal, the offset–gate relation is a rotation. Orthogonality shows up in four independent senses at once: velocity ⟂ position, orthogonal matrix, orthogonal characters e^(inφ), HS-orthogonal gates a quarter turn apart.
* **Offset and gate are not independent.** The gate is the offset modulo 2π; what the gate loses is the winding number, and a sampled path is recovered from its gates only while each step is below π. They are one object in two coordinates: the Lie-algebra coordinate and the group element (exp and its multivalued log).
* **They see different things.** On the critical line the gate ζ/|ζ| carries a sign flip at every zero, the smooth offset −θ(t) does not: arg ζ = −θ(t) + (n+1)π after n zeros (F1).
* **In the tower the orthogonality fails only pointwise, and by a law.** The defect is sin²φ·(L_uᵀL_u − I): zero for a composition unit, and for a zero divisor it contracts the 4-dimensional kernel by \|cos φ\| and stretches another part to √(1 + sin²φ). The SIGN gate (φ = π, G = −I) is orthogonal in every jurisdiction. The HS inner product is blind to the defect (tr LᵀL = 16 always), so the relation between gates, ⟨G_a, G_b⟩ = cos(a−b), survives where pointwise orthogonality does not.
