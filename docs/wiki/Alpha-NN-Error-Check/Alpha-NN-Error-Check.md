# The α_NN error check on the SMNNIP tower: registered predictions, then results

*2026-12-02, Claude Sonnet 5.5, with Cody; skill `Yoga-cs-paper-code-conventions` §8 running. Status at this commit: **REGISTERED, NOT YET RUN.** The results section below is empty until the run.*

**Cody's definition (2026-12-02):** α_NN was "explicitly defined by me as an error check to make sure data was not getting mutated between levels of the tower": the Lagrangian of information propagation "has to say the same thing in every layer of the maths", for error check and calibration of the equation. (Memory: `feedback_alpha_nn_is_an_error_check`.) The engine under test: `PtolemyDesktop/Archive/ainulindale_smip_core/smnnip_lagrangian_pure.py` (classes `Complex`, `Quaternion`, `Octonion`, `NoetherMonitor`, `AlgebraLayer`, `SMNNIPTower`; Python stdlib only). Nothing in that archive is modified.

**What "the same thing in every layer" is made to mean here (the definition under test, stated so it can fail):** (a) the layers' own constants give the same α_NN = g²/(4π ħ_NN) (T0); (b) the algebras the layers are named after agree with each other on the data they share: ℝ ⊂ ℂ ⊂ ℍ ⊂ 𝕆, same products, same norms (T1–T3); (c) the engine's own monitor can see a change made to the data between layers (T4); (d) some quantity computed from the activations is equal across layers (T5); (e) a carry-only tower is the positive control for (c) (T6).

## Predictions (written before the run; each with what it returns if the idea is wrong)

| id | what | prediction | if false |
|---|---|---|---|
| **P0** (T0) | α_NN = g²/(4π ħ) from the four layers' own (g, ħ): (0.010, 0.10), (0.009, 0.08), (0.007, 0.05), (0.005, 0.02) | 7.96e-5, 8.06e-5, 7.80e-5, 9.95e-5: ℝ, ℂ, ℍ within 3.3 % of each other, 𝕆 about 25 % above them. (Arithmetic done by hand before the run.) | the constants were not set to give a constant α_NN, or my arithmetic is wrong |
| **P1** (T1) | norm multiplicative: \|xy\| = \|x\|\|y\| in the engine's `Complex`, `Quaternion`, `Octonion` over 1,000 random pairs each (Hurwitz) | holds to 1e-12 in all three | a bug in that class |
| **P2** (T2) | ℝ ⊂ ℂ ⊂ ℍ by (re, im) → (w, x): the product of the same two data computed in ℂ and in ℍ agrees | agrees to 1e-12 (1,000 pairs) | mutation between the ℂ and ℍ levels in the engine's own algebra |
| **P3** (T3) | ℍ ⊂ 𝕆: (a) the naive embedding (w, x, y, z) → components 0, 1, 2, 3; (b) the sub-algebra embedding (w, x, y, z) → components 0, 1, 2, 4 | (a) **fails**: the engine's octonion table has e₁e₂ = e₄ (Fano line (1,2,4)) while its quaternion class has ij = k at index 3; (b) **passes** to 1e-12 | if (a) passes, I misread the table; if (b) fails, the octonion table is not the quaternion algebra on {e₀, e₁, e₂, e₄} |
| **P4** (T4) | `NoetherMonitor` after one forward pass, then with the activation vector shuffled between layers | each layer's monitor has an empty history; `violation()` = 0.0 and `is_conserved()` = True in both cases: the monitor compares successive calls of one layer, not layers, and cannot see a mutation between levels | the monitor does see it |
| **P5** (T5) | J_l = g_l (ψ_l · ψ_l) on a real forward pass (untrained, seed 1), and ‖ψ_l‖² | not equal across layers (relative spread > 10 %): the engine as built has no cross-layer invariant of the activations | the activations already carry an invariant |
| **P6** (T6) | positive control: a carry-only tower (each level the CD inclusion of the previous, no ReLU, no bias), with and without an injected mutation (one component changed by 1e-3) | max \|ψ_l − ι(ψ_0)\| = 0 without injection; = 1e-3 with it | the check cannot detect a one-component change |

**Observations already made before the run (read from the file, not measured):** the `AlgebraLayer.forward` pass never calls `Complex`, `Quaternion` or `Octonion`; those classes are used only for the algebra named in a layer's label (`LMatter(mass, algebra_name)`). The layer ops are dense real matrix products, a bias term and a ReLU. `RenormalizationGroup.alpha_nn` (in `smnnip_derivation_pure.py`) makes α_NN run with layer, and Test 8 of `smnnip_full_tower.py` flags equality across layers as "STATIC".

Nothing is fitted; no tolerance is changed after a result. A prediction that lands is rerun with its control (P3's control is (a) against (b); P4's is the shuffle against no shuffle).

## Results (run 2026-12-02; scripts `alpha_nn_tower_check.py`, `alpha_nn_reverse_path.py`; raw output `output_*.txt` beside this page; :CALCULATED)

| id | predicted | result | verdict |
|---|---|---|---|
| P0 | 7.96e-5, 8.06e-5, 7.80e-5, 9.95e-5; R,C,H within 3.3 %, O about 25 % above | 7.957747e-5, 8.057219e-5, 7.798592e-5, 9.947184e-5; R,C,H max/min 1.0332; O / mean(R,C,H) 1.2531 | as predicted |
| P1 | \|xy\| = \|x\|\|y\| to 1e-12 | C 4.2e-16, H 4.3e-16, O 3.9e-16 | as predicted |
| P2 | C ⊂ H, C ⊂ O by (re, im) agree | 0/1000 failures, max difference 0 (both) | as predicted |
| P3 | naive H → O fails; sub-algebra (0,1,2,4) passes | (a) **1000/1000 fail**, max difference 8.94; (b) 0/1000 fail, 0.0; the table has e₁e₂ = e₄, the Quaternion class ij = k at index 3 | as predicted |
| P4 | monitor empty after one pass, True with and without the shuffle | history lengths [0,0,0,0]; violation 0.0; is_conserved True in both | as predicted |
| P5 | no cross-layer invariant (spread > 10 %) | spread (max−min)/mean: \|ψ\|² 1.089, J 1.505, J_monitor 1.605 | as predicted |
| P6 | carry-only: 0 clean, 1e-3 injected | 0.0; injected 1.0e-3 at the H level and after | as predicted (control) |
| P7 | X⁻¹(X x) = x in H and O; two layers reversed | 8.9e-16 (H), 8.9e-16 (O), 1.3e-15 (two O layers) | as predicted |
| P8 | LᵀL = \|X\|² I; Lᵀ = L_X̄; reverse = transpose only for \|X\| = 1 | 8.9e-16; 0.0; unit X: \|Lᵀ − L⁻¹\| 1.4e-16, non-unit X: 1.398; Lᵀ/\|X\|² = L⁻¹ to 7.6e-17 | as predicted |
| P9 | zero divisor: L_X singular, X x = X(x + y) | smallest singular values 0, 0, 5e-17, 1e-16; **rank 12 of 16** (null space 4); \|X x − X(x + y)\| 2.3e-16 with \|y\| = 1 | as predicted |
| P10 | transpose ≠ inverse for a generic W; ReLU loses entries | \|Wᵀ(Wx) − x\|/\|x\| 6.74; \|W⁻¹(Wx) − x\|/\|x\| 1.0e-16; ReLU zeroed 2 of 8 | as predicted |
| P11 | grad_input uses the post-update W | differs from the pre-update Wᵀ·grad by 2.75 % at lr 0.005 | as predicted |

Unregistered extra (T4): a clean pass followed by a shuffled pass on the same tower gives violations [0.0, 0.0134, 0.0020, 0.0095] against the tolerance 0.01, so `is_conserved` turns False for one layer of three that changed; the monitor responds weakly and unreliably, and only across calls.

### What this says (limits stated)
* **The tower as built has no α_NN-style invariant.** Layer constants give almost the same α_NN at ℝ, ℂ, ℍ (3.3 %) and 25 % higher at 𝕆 (P0): the constants were close to equal, which fits an error-check intent, but α_NN = g²/(4πħ) is a function of constants and does not depend on the data (P5: nothing computed from the activations is equal across layers). The engine's monitor compares calls, not layers, and cannot see a change between levels (P4).
* **The algebras themselves are consistent as a tower** if the embedding is the right one: C ⊂ H ⊂ O (via components 0,1,2,4) agrees to rounding (P1–P3b). The naive embedding disagrees on every pair (P3a). No code in `PtolemyDesktop/Archive` calls `from_vec` (grep, 2026-12-02), so the naive embedding is not used in the forward pass: it is a latent hazard, not an active mutation. The layers' forward pass never calls the algebra classes at all (read from the file).
* **The reverse path.** In the engine's algebras the reverse of "multiply by X" is "multiply by 1/X = X̄/|X|²" exactly (P7), and it equals the transpose (what backpropagation uses) only when |X| = 1 (P8). At a sedenion zero divisor 1/X does not exist: L_X has a 4-dimensional null space and two inputs map to one output (P9). The tower's own reverse is the transpose of a real dense W, which is not the inverse (P10), and the update-then-propagate order in `yang_mills_update` mixes the updated weights into the returned gradient (P11).
* **For a real error check** the unit-norm composition algebras give a check of your kind for free: if every layer is multiplication by a unit element, the reverse path is exactly 1/X = X̄ = the transpose, the norm is carried unchanged (P1), and a one-component mutation shows up as a difference of that size (P6). That is the positive control, not a result about the trained tower.

## Addendum A: "if the forward pass is X/1, is the reverse path 1/X?" (Cody, asked during the run; predictions written before this part was run)

Read as: the forward pass multiplies by X (the map x ↦ X·x); is the reverse path multiplication by 1/X? Predictions, each with what it returns if false:

| id | what | prediction | if false |
|---|---|---|---|
| **P7** | in the engine's own `Quaternion` and `Octonion`: X⁻¹ = X̄/\|X\|²; X⁻¹(X x) = x for 1,000 random X, x; and for two layers, applying the inverses in the reverse order recovers x | holds to 1e-12 in both (the algebras are alternative division algebras; for single multiplications non-associativity does not enter) | the reverse path is not 1/X in that algebra |
| **P8** | left-multiplication matrix L_X: L_Xᵀ L_X = \|X\|² I and L_Xᵀ = L_X̄ | holds, so the reverse path = Lᵀ/\|X\|² and equals the transpose (what backpropagation uses) exactly when \|X\| = 1 | the transpose is not the inverse even for a unit element |
| **P9** | at a sedenion zero divisor X (a diagonal of a de Marrais Assessor): L_X is singular and there is y ≠ 0 with X y = 0 | smallest singular value 0 (to 1e-12); X x = X (x + y): **1/X does not exist**, the reverse path is not unique | a zero divisor has an inverse |
| **P10** | the engine's tower layers (dense real W, then bias and ReLU): reverse = Wᵀ, not W⁻¹ | Wᵀ(W x) ≠ x for a generic W (relative error of order 1); W⁻¹(W x) = x; with ReLU a fraction of entries is zeroed and no inverse exists | the engine's reverse path is the inverse |
| **P11** | `LKinetic.yang_mills_update` (read from the file): `grad_input` is accumulated from `self.W` after `self.W[i][j]` has been updated within the same loop | grad_input differs from the pre-update Wᵀ·grad by an amount of order lr | the update does not enter the returned gradient |

## Addendum B: how would a zero divisor's inverse get done? (Cody; predictions Q1–Q6 are in the header of `zero_divisor_inverse.py`, committed before the run; output `output_zero_divisor_inverse.txt`; :CALCULATED)

| id | result |
|---|---|
| Q1 | the element 1/X := X̄/\|X\|² exists for a zero divisor and X(1/X) = (1/X)X = 1 exactly (difference 0) |
| Q2 | (X⁻¹X)x = x for all x (difference 0), but X⁻¹(Xx) ≠ x (relative error up to 0.974); for the null vector y (Xy = 0): X⁻¹(Xy) = 0 and (X⁻¹X)y = y. **The brackets decide.** |
| Q3 | a generic sedenion G is not a zero divisor (det L_G = 0.4955, singular values 0.675 … 1.243), but G⁻¹(Gx) ≠ x too (error 0.513) and L_G⁻¹ ≠ L_(G⁻¹) (difference 0.349): the sedenions are not alternative |
| Q4 | zero divisor: det L_X = 0, rank 12 of 16; the pseudo-inverse recovers x except for its null-space component, \|x − L⁺Lx\| = \|P_null x\| = 1.0699 |
| Q5 | det(exp M) = exp(tr M) (1.1175 both): no singular matrix is a matrix exponential; the projection diag(1,0) is reached only as t → ∞ (det e^(−t) = 6.7e-3, 2.1e-9, 1.9e-22 at t = 5, 20, 50) |
| Q6 | Z/6: only 1 and 5 have inverses; 2·3 = 0; 3 ↔ (1, 0), 2 ↔ (0, 2) under Z/6 ≅ Z/2 × Z/3 |

## Addendum C: what does 0_RB map a zero divisor into, and what is the higher-dimensional zero-divisor object? (Cody; predictions R1–R5 in the header of `zero_divisor_object.py`, committed before the run; output `output_zero_divisor_object.txt`; :CALCULATED)

0_RB is read from the records as Fix(G₂) = span(e₀, e₈) (`Boxkite-Relational-Atlas.md` §6). Results: **R1** all 84 diagonals have |x₀| + |x₈| = 0 exactly; **R3** the kernel of L_x has dimension exactly 4 for all 84 diagonals, with e₀, e₈ components ≤ 2.9e-15; **R2** the module lists 336 ordered annihilating pairs; **R4** the 4-dimensional kernel of one diagonal is a space of annihilators (200 random kernel vectors: max |xy| = 2.3e-14), i.e. a 3-sphere of unit annihilators; **R5** the 84 diagonals together with their annihilators span rank 14 of 16, with zero e₀, e₈ columns. All as predicted. Cited, not measured here: G₂ has dimension 14 (Moreno 1997; the tangent dimension 14 + 2 is measured in wiki 41); V(7,2) = SO(7)/SO(5) has dimension 11 = 14 − 3.

## Addendum D: phase gate versus phase offset; the ½ line in that jurisdiction; the n-ball analog (Cody; predictions S1–S6 in the header of `critical_line_phase_offset.py`, committed before the run; output `output_critical_line_phase_offset.txt`; :CALCULATED)

Records read first: `singularity_null/maths.py` (`phase_gate = exp(i φ_ZD)`, φ_ZD = V₂₄ − V₁₆; "σ=½ is the equatorial geodesic"), `tier8_sedenion/maths.py` ("V_n IS the Lagrangian phase offset at the n-th CD stratum"), Phase 8 ("σ=½ ⟺ H/4 ⟺ π/2"). V_s := π^(s/2)/Γ(s/2+1), the n-ball volume continued to complex s; θ(t) the Riemann–Siegel theta.

| id | result (40 digits) |
|---|---|
| S1 | π^(−n/2) Γ(n/2) = 2/(n V_n) = 2/(area of the unit (n−1)-sphere) for n = 1…12, difference 2.9e-42 |
| S2 | exp(iθ(t)) ζ(½ + it) is real (Hardy's Z): max imaginary part 2.9e-39 over 50 values of t in [1, 200]; at t = 14.134725 Z = −6.3e-16 (a zero) |
| S3 | arg V_(½+it) = −θ(t) − arctan(2t) (mod 2π): max difference 3.6e-39 |
| S4 | π/2 − arctan(2γ_n): 0.035359 (n = 1), 0.02378, 0.019989, 2.2787e-5 (n = 25000, γ = 21942.59) |
| S5 | \|V_(½+it)\|: 1.4688 (t = 0, also V_½), 13.47, 8.11e3, 1.19e9, 1.21e19, 3.63e32 at t = 0, 5, 14.13, 30, 60, 100: exponential growth; the phase is the stable part |
| S6 | φ_ZD = −0.233401056049 rad = −13.3729° = −0.0371469 turns; \|exp(iφ_ZD)\| = 1 |

Reading: the Gamma factor of the completed zeta function is the reciprocal sphere area (S1); on the critical line ζ is a pure phase −θ(t) times a real number (S2); the phase of the n-ball volume continued to the same line is that offset plus arctan(2t), which tends to π/2 from below (S3, S4). The π/2 comes from the factor s/2 in Γ(s/2+1) = (s/2) Γ(s/2). Not shown: that this π/2 is the Phase 8 "H/4 = π/2" step between the algebras (the page's claim; not tested here). Unit note: V₂₄ − V₁₆ is a difference of volumes used as an angle; its value as an angle depends on the arena (radians here; the same offset is −0.0371 turns).
