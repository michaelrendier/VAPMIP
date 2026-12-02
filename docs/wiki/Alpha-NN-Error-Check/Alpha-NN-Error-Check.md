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

## Results

*(not yet run)*

## Addendum A: "if the forward pass is X/1, is the reverse path 1/X?" (Cody, asked during the run; predictions written before this part was run)

Read as: the forward pass multiplies by X (the map x ↦ X·x); is the reverse path multiplication by 1/X? Predictions, each with what it returns if false:

| id | what | prediction | if false |
|---|---|---|---|
| **P7** | in the engine's own `Quaternion` and `Octonion`: X⁻¹ = X̄/\|X\|²; X⁻¹(X x) = x for 1,000 random X, x; and for two layers, applying the inverses in the reverse order recovers x | holds to 1e-12 in both (the algebras are alternative division algebras; for single multiplications non-associativity does not enter) | the reverse path is not 1/X in that algebra |
| **P8** | left-multiplication matrix L_X: L_Xᵀ L_X = \|X\|² I and L_Xᵀ = L_X̄ | holds, so the reverse path = Lᵀ/\|X\|² and equals the transpose (what backpropagation uses) exactly when \|X\| = 1 | the transpose is not the inverse even for a unit element |
| **P9** | at a sedenion zero divisor X (a diagonal of a de Marrais Assessor): L_X is singular and there is y ≠ 0 with X y = 0 | smallest singular value 0 (to 1e-12); X x = X (x + y): **1/X does not exist**, the reverse path is not unique | a zero divisor has an inverse |
| **P10** | the engine's tower layers (dense real W, then bias and ReLU): reverse = Wᵀ, not W⁻¹ | Wᵀ(W x) ≠ x for a generic W (relative error of order 1); W⁻¹(W x) = x; with ReLU a fraction of entries is zeroed and no inverse exists | the engine's reverse path is the inverse |
| **P11** | `LKinetic.yang_mills_update` (read from the file): `grad_input` is accumulated from `self.W` after `self.W[i][j]` has been updated within the same loop | grad_input differs from the pre-update Wᵀ·grad by an amount of order lr | the update does not enter the returned gradient |
