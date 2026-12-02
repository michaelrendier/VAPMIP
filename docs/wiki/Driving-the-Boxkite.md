# Driving the Boxkite

*Written 2026-12-02 (Claude Sonnet 5.5, with Cody), with the skill `Yoga-cs-paper-code-conventions` (§8, §12) running. Status: **a registered plan; nothing in it has been run.** Companion PDF, next to this file: `Driving-the-Boxkite_Two-Boxkites.pdf` (my boxkite beside the de Marrais boxkite; generator `Driving-the-Boxkite_tools/make_two_boxkites_pdf.py`). The related derivation chain (Part F, the units): `Ainulindale/wiki/derivation_chain_hamiltonian_and_sigma_rb.pdf`.*

## 1. What Cody said (verbatim, 2026-12-02)

> with two independent but parallel anchor points...a person can literally drive a boxkite in the wind...this just got interesting. write this down in VAPMIP to try in both my construction and the de Marrais boxkite..."Driving the Boxkite."

It came right after the 25,000-zero measurement (`derivation_chain` Part E: the primes are reproduced best when the zeros sit at Re = ½, a V-shaped minimum that sharpens with the number of zeros and disappears when the zeros are displaced).

## 2. Two readings of "two independent but parallel anchor points" (both recorded; the tests below serve either)

* **R1 — the two fixed points of the continuous motion.** Every G₂ flow of the de Marrais kite leaves e₀ and e₈ fixed: Fix(G₂) = span(e₀, e₈) (`Boxkite-Relational-Atlas.md` §6; wiki 41). Two anchors, independent (orthogonal), "parallel" (both stay put while the kite moves around them). A dual-line sport kite is steered by pulling the two lines differently. Here the two lines would be the two fixed directions: **scale** (the e₀ line: |C|) and **turn** (the e₈ line: the rotation exp(θ e₈)). Those are exactly two of the exact (zero-divisor-preserving) deformations that are not G₂ flows (wiki 41 §1: multiplication by exp(θ e₈), scalings).
* **R2 — the two scalar controls of the scalar kite.** The Pencil HyperString is driven by two numbers, the tension H and the wind speed w (`pencil_hyperstring.md`).

Why R1 fits the data of the same day: the sedenion lift of σ_RB already is a drive. With σ_RB = σ·e₀ + τ·û, the coupling element is C = Σ_p p^(−σ_RB) = α + β·û (`sigma16.py`; α = Σ p^(−σ) cos(τ ln p), β = −Σ p^(−σ) sin(τ ln p)). When û = e₈ this is a complex number acting as scale × turn on the kite; when û is another unit it is not. So "drive the kite with the prime sum" is a precise experiment (D1, D2).

## 3. The experiments (registered before any run)

Observer position: **orientation** — each Assessor read as its native complex pair (d₊, d₋), anchors e₀ and e₈; **aperture** — all 84 diagonals and all 336 ordered zero-divisor pairs, not selected ones. Tolerance 1e-12 on products; the box-kite module `ValaQuenta/modules/box_kite/maths.py` is the table. Standing rule (Cody 2026-10-13): the pencil/string machinery is applied only to the scalar kite, never to the moving kite.

**State.** de Marrais kite: the 84 diagonals x = e_a ± e_{b+8} as 16-vectors. Drive: x ↦ C·x for every diagonal (left multiplication by C = α + β û, û a unit pure imaginary). **Survival S1** = number of the original 336 ordered pairs (x, y) with (Cx)(Cy) = 0; **S2** = number of the 84 diagonals for which Cx is still a zero divisor (smallest singular value of L_{Cx} below 1e-9).

| id | what is driven | grid | what is measured |
|---|---|---|---|
| **D1** | de Marrais kite, C = α + β û, direction û ∈ {e₈; each of e₁…e₇, e₉…e₁₅; 200 random unit imaginaries} | β/α over [0, 10] in 41 steps, α² + β² = 1 | S1, S2; and, per û, the rate at which S2 falls |
| **D2** | de Marrais kite, C = Σ_{p ≤ 71} p^(−(σ + τ e₈)), the module's own prime sum | σ ∈ {½, 1, 2}; τ ∈ the first 20 zeros γ₁…γ₂₀ of ζ (RiemannHypothesisProof/data/zeros_25000_hp.tsv) and 20 displaced values (γ_n + random ±0.45, the control) | S1, S2, |C|, arg C |
| **D3** | scalar kite: Φ_w(H) from `pencil_hyperstring.md` over its (H, w) grid (R2) | H, w ∈ the paper's range; struts 1…7 | whether the six reconstructed Assessor coordinates stay on the zero-divisor surface; the number of phase combinations H depends on (1 for strut 1 only, per wiki 41) |
| **D4** | both kites, the same drive schedule τ(t) through (D2) and (D3) | the 20 zeros in order | which readings both define (invariants), which only one does (frame readings) |
| **D5** | the **arena** as a control: the angle θ of exp(θ e₈) measured in radians (full turn 2π: the r = 1 circle), in turns (full turn 1: the C = 1 circle) and in half-turns (full turn π: the d = 1 circle) | the three arenas, same physical drive | S1, S2 (should not change); arg C and the winding number (change by the arena factor) |

### Predictions (written before the run; what each returns if the idea is wrong)

* **P1 (D1, û = e₈): S1 = 336 and S2 = 84 for every β/α.** Basis: multiplication by exp(θ e₈) and scalings are exact deformations (wiki 41 §1, "measured" there at the tangent level and by flow). *If false:* the record's claim is wrong for this action of C (left multiplication of every diagonal), and "e₈ is the steering line" fails.
* **P2 (D1, û ≠ e₈, β ≠ 0): S1 < 336 and S2 < 84**, falling with β/α. Basis: only the G₂-fixed directions are exact; a rotation off a diagonal tears at a rate set by the singular values of x ↦ xy (√2 or 2; wiki 41). *If false (S1 = 336 for some û ≠ e₈):* e₈ is not special; a second steering line exists.
* **P3 (D2): S1 = 336, S2 = 84 at every σ and τ**, because û = e₈; the drive neither knows nor cares whether τ is a zero. Differences between the true zeros and the displaced control appear only in readings that use arg C (frame-relative). *If false:* the zeros enter the exact structure, which would be a result.
* **P4 (D3): the reconstructed coordinates leave the zero-divisor surface for every depth < 1** (the `depth` admixture √(1 − d²)·e₀ takes the vector off it, wiki 41 §5), and the single-phase tension law holds for strut 1 only on the Assessor-plane pencils. *If false:* the scalar kite is closer to the moving kite than the records say.
* **P5 (D5): S1, S2 identical in the three arenas** (survival depends on û only); arg C and the winding number scale by 2π : 1 : π (the three full-turn values). *If false:* the exactness of exp(θ e₈) depends on the unit of angle, which would be a bug in the code, not in the maths.

Nothing is fitted; no constant is chosen after seeing a result (Prime Directive #1). A result that lands on a prediction is rerun with the target perturbed (Prime Directive #5): for P1 the control is û = e₁, for P3 the displaced zeros, for P5 a deliberately wrong arena.

## 4. How this connects to C12 and the constants

Running the ideal-gas chain exposed a gap, **C12**: k_B and h cannot be derived from F = ma, S = Q/T or the Hamiltonian. The follow-up chain (Part F of the derivation-chain PDF) found: h drops out of PV = N k_B T (executed), and k_B only converts the temperature unit to the energy unit (executed: with k_B = 1 the law is PV = NT). NIST CODATA (read 2026-12-02) lists k_B, h and c as **exact** numbers: the SI fixes the units by assigning them. So C12 is a **unit choice**, not a missing derivation.

Cody's reading: **the constants are how the units define the arena spaces**: unit circles of diameter 1 and π, radius 1 and π, circumference 1 and π. Executed (Part F, F2–F6): the three arenas are d = 1 (C = π, r = ½), r = 1 (C = 2π, d = 2), C = 1 (d = 1/π, r = 1/2π); the unit circle's area is π/4, π, 1/(4π); the arenas differ by integer translations in the exponents of 2 and π; ln 2 and ln π have no integer relation (PSLQ at 80 and 160 digits; π is transcendental); and among the 22 constants of the Irrationality Hamiltonian plus the number 2 the multiplicative lattice has exactly two relations (d* = Ω/ln 10 and 2 = (√2)²), so 2 and π are independent generators. D5 above uses these arenas as a control.

**Is that the constants operator (the Irrationality "Hamiltonian")?** Partly, and exactly which part is stated in F10–F12: the arena changes act as translations on the **multiplicative** (primon-gas) form of the Hamiltonian, whose modes have energies ln g. The Hamiltonian `irrational_constants.py` builds is **additive** (energies = the constants themselves); there ln 2 is a mode and ln π is not, and the translations are not symmetries of it as built. That the multiplicative Hamiltonian with the arena translations as a symmetry is the operator is a definition to be made and tested: it is **open** (F12).

## 5. Status

| item | state |
|---|---|
| this note and the comparison PDF | written 2026-12-02 |
| D1–D5 | **not run** (registered above; awaiting Cody's go: the standing rule is no build until told) |
| scripts for D1–D5 | not written |
| Part F of the derivation chain | executed, checks pass |

*Files read for this note:* `VAPMIP/docs/wiki/Tuning-the-Engine/41_demarrais_deformation_battery_and_the_two_constructs.md`, `Boxkite-Relational-Atlas.md`, `FourthAgePaper/ScalarContextPropagation/repo_appendix/box_kite_engine/{box_kite,pencil_hyperstring}.md`, `marrais_boxkite_catalog.txt`, `ValaQuenta/modules/h_rb_hat/sigma16.py`; de Marrais (2000), arXiv:math/0011260 (abstract and introduction); NIST CODATA constants pages (k, h, c).
