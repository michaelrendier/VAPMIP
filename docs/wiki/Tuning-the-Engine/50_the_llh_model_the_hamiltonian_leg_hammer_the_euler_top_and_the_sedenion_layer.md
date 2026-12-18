## Phase 50: The LLH Model, the Hamiltonian Leg: HAMMER, the Euler Top, the Sedenion Layer, a Dissipative Stop Signal (2026-12-17)

*Claude Sonnet 5.5, at Cody's direction: look at the Hamiltonian language model according to his work and the history of this log, then build a model of the HAMMER paper and lay it beside his Hamiltonian. Labels as in Phase 48: ESTABLISHED (cited), OURS, THEORETICAL, OPEN; the suffix `:CALCULATED` marks a number a script of ours printed. Every script named here is in `Currentwork/Hammer/` or `Currentwork/EulerTop/` and was run on 2026-12-17; each test that was meant to decide something has a `PREREG` file committed before the run; chases written after a result say so, and failed checks stay in the files.*

---

### The phase

**LLH** is the project's name for the engine, **L**agrangian **L**aplacian **H**amiltonian, set against the LLM (`ContextPlease/claude/hist_prime/PTOLEMY_DOCS/001_LLH_system.txt`: Lagrangian = least action over information paths; Laplacian = diffusion over the semantic graph; Hamiltonian = the total). This page covers **the Hamiltonian leg only**, because that is what was measured on 2026-12-17. The Lagrangian and Laplacian legs have no new measurement here and are **OPEN** against this page.

Two outside objects were set beside the project's own Hamiltonian: a Hamiltonian language-model layer (ZIP-0418: `dq/dt = p`, `dp/dt = −V′(q) + Attn(q)`, one leapfrog step per layer) and HAMMER (arXiv:2509.25240v1, ESTABLISHED, read in full; PDF kept local), an ordering of training data by a minimum-adjacent-similarity Hamiltonian path. HAMMER could not be replicated (it needs LLM reinforcement learning on DeepScaleR); what was built is its algorithm exactly as printed, its worked examples, and a model of its stated mechanism.

---

### The path, in order

| # | what | what it returned | where |
|---|------|------------------|-------|
| 1 | **The paper's own example and algorithm** (A1, A2). | Example 3 is wrong as printed: the path it names (x2→x3→x5→x4→x1) sums to 0.0 and ranks 9th of 120 orders; the four edges it lists belong to x1→x3→x2→x5→x4, the true minimum. Algorithm 1 as printed starts at w* = −∞ and keeps a path when w > w*, so it keeps the MOST similar restart and contradicts Definition 3 (+1.49 against random +0.92 and the defined variant −0.38). | `Hammer/hammer_model.py`, `PREREG.md` |
| 2 | **Mechanism model** (not a replication): one pass of SGD, order varied, 20 seeds. | The count learner (additive counts: the kind of learner the Monad's usage store and bigram are) is EXACTLY order-invariant. HAMMER's order is WORSE than random for SGD (accuracy 0.545 against 0.918 after 20 samples, worse in 20 of 20 seeds); easy-to-hard equals random. | `Hammer/RESULTS_2026-12-17.md` |
| 3 | **Chase of that result** (hypothesis written before the run). | Cause: a minimum adjacent-similarity path alternates between the two mutually least-similar classes (82% of the first 50 picks in two classes, random 45%). The sign is negative in all 12 configurations (K 6 and 30; η 3, 10, 40; centred and not). The paper's own diversity score (DCScore) rates it HIGHER on uncentred embeddings while it learns worse: the diversity score and the learning disagree. | `chase_4.py`, `chase_5.py` |
| 4 | **The regime the paper is about** (long-tailed classes, balanced test). | HAMMER covers 5.8–7.1 classes in its first 50 (random 16.5, a coverage-first round-robin 20.2); AUC 0.54–0.60 against random 0.82; worse than random in 16 of 16 seeds. NOT established: that it fails on real LLM reinforcement learning (Table 1 reports +3 to +4%; not run). What fails is the stated mechanism. | `chase_6.py` |
| 5 | **Real sentences** (Brown, 3,000 test sentences). | Mean adjacent cosine: actual order 0.236, random 0.206, HAMMER's minimum 0.072, maximum 0.376. Sentence order sits just above random and nowhere near HAMMER's objective. | `hammer_model.py` |
| 6 | **The Hamiltonian LLM layer** (toy, d = 8, 2,000 layers). | Gradient force: leapfrog energy bounded, step map symplectic to 4e-10; Euler overflows. Attention-like force (Jacobian not symmetric): the leapfrog step still has det = 1 exactly but is NOT symplectic (defect 0.55) and the energy grows by about 600. **Volume preservation is not the same as being Hamiltonian.** The 4- and 6-bit quantisation rows are degenerate (state frozen); at 8 and 12 bits RK4 is as good or better than leapfrog. | `EulerTop/hllm_and_sedenion_layer.py`, `PREREG_hllm.md` |
| 7 | **The sedenion layer** ψ′ = L_a ψ, a = cos θ·e0 + sin θ·û. | **Phase 17's "det(L_a) = 1" is FALSE as stated**: random û gives det mean 0.207 (range 9e-5 to 0.90) and the sedenion norm is not multiplicative. It holds exactly, at every θ, for û a basis direction or a non-zero-divisor pair direction (e_i ± e_j)/√2; for a zero-divisor û it falls from 0.985 (θ 0.3) to 0.06 (θ 1.2). L_e8 satisfies L² = −I and is symplectic for the pairing (e_k, e_{k+8}): a complex structure compatible with Ω. | same |
| 8 | **The gear flow's phase volume** (H_V1, H_V2). | Not volume preserving (log\|det J\| ≠ 0 at all 200 states, both signs) so not Hamiltonian in these coordinates; the product det J = Π(1 + g·d2_k) was derived before the run and matches to 1.6e-9. Volume contracts on a generic trajectory (−123.5 over 400 steps) and expands from balanced + noise. The "σ_self = ½ is a saddle" of record R9 conflated two sets: the state `balanced()` builds is a SOURCE in the tilt directions. | `EulerTop/RESULTS_2026-12-17.md` |
| 9 | **The Euler top** (I = (1, 2, 3)). | The vector field equals Π∇H (Lie–Poisson, so(3)) to 2e-18 and {J_blue, J_red} − J_green = 0 exactly: **the documented trine is the so(3) Lie–Poisson bracket.** Strang splitting keeps \|J\|² to 3e-14 and volume to 7e-16; Euler drifts. J_red + J_blue + J_green is NOT conserved by the top (−1.03 … +1.68); the Casimir \|J\|² is the conserved balance. | same |
| 10 | **Phase 1's Gnarl map**. | As printed (both coordinates from the old point) it is NOT area preserving (79% of points expanding); updated sequentially (symplectic Euler) it is, det = 1 to 2e-9. The Hamiltonian reading holds for the sequential map only. | `EulerTop/gnarl_check.py` |
| 11 | **Two directions** (forward and backward bigram, Brown). | Equal total cost (54.1570 bits per sentence both ways) is an algebraic identity of a matched bigram: it measures nothing about language. Direction moves WHERE the uncertainty falls (first slot 3.18 bits forward, last slot 0.21 backward), not how much there is. | `EulerTop/directions.py` |
| 12 | **A dissipative stop signal** (Brown, 10,859 sentences). | The hazard of a sentence ending is not flat: 0.074 after the 2nd content word, 0.108 after the 6th, 0.149 after the 12th, 0.231 after the 24th (a geometric law gives 0.116 throughout): a spent budget. An obligation proxy (verb seen; object followed) multiplies the hazard by 2–4 at equal position, but alone it is a weak stop signal (about 0.13 per content word). The Monad's `cv_write` ends a sentence when the frame's slots are used up; nothing dissipative decides it. The history's candidate is the Mind's Eye steering residual G_steer = G_prompt − G_response (Phase 3). | `Hammer/chase_7.py` |

Two anomalies were traced to their source on the same day and are kept as data: the recorded Lyapunov rate 6.141 is the midpoint step's own discrete rate, the continuous rate being d2_max = 6.147 (the O(g²) cubic term); and the ANS state rank that scored 0.083 for a random table order is a rarity-of-the-last-word score (`Currentwork/Wernicke/coder_neighbourhoods/chase_2.py`).

---

### What this does to the LLH reading

* **Held:** the red/blue trine is a Lie–Poisson bracket; the Casimir is the conserved quantity; the splitting integrators keep invariants and volume; the doubling unit is a complex structure compatible with the doubling pairing.
* **Fell (kept in the files, not edited out of the older pages):** Phase 17's det(L_a) = 1 for a general unit; "Gnarl IS the discrete Hamiltonian" for the map as printed; the saddle reading of σ_self = ½; HAMMER's example, algorithm and stated mechanism.
* **A reading for the engine, not a result about it:** an order-invariant count learner is untouched by HAMMER-type ordering, and the Monad's usage store is such a learner. The order of the words in a sentence carries their construction (Phase 51), not extra training signal.

### OPEN

* The Lagrangian and Laplacian legs of LLH have no new measurement on this page.
* A dissipative stop signal that is more than the proxy: the steering residual G_steer has not been run as a stop rule.
* Whether a coverage-first ordering, which beat random here (+0.04), helps anything the Monad does.
