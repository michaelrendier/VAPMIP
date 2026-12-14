# typical_steps: PREREG (written 2026-12-13, committed BEFORE the first run)

**Question (Cody, 2026-12-13).** The word-selection picture (words slide on the dry web, chosen words stick) needs a ruler for a "step". Three candidates, each tested with and without
Locally Typical Sampling (LTS; Meister, Pimentel, Wiher, Cotterell, TACL 2023, Definition 3.5 and Algorithm 5.3; Cody: "information is near a conditional entropy" is the proper wording).

| ruler | statistic of one step c → w | band that defines "near the norm" |
|---|---|---|
| **a** surprisal | s = −log₂ P(w\|c); δ = s − H(c) with H(c) = −Σ P log₂ P (bits) | LTS itself: the paper's rule, on δ |
| **b** quantile-normalised | z = Φ⁻¹(F(s)), F = mid-rank CDF of s over the TRAINING steps | \|z\| ≤ 1 (one SD in the normalised space) |
| **c** Fisher–Rao | d = 2 arccos Σ_x √(P(x\|c) P(x\|w)) between the successor distributions of c and w | \|d − μ_d\| ≤ σ_d (train mean and SD of d) |
| control **b0** | raw s | \|s − μ_s\| ≤ σ_s (the plain SD step Cody asked to compare against) |

**Data.** The 30 narrative books and 24 SEP entries of Wernicke/word_paths (same seed, same selection), four corpora: horror, fantasy, kids, SEP. Bigrams inside a sentence only, vocabulary = words with
train count ≥ 3, MLE bigram model, NO smoothing (an unread bigram is reported, not invented). Split by position inside each text: first 90 % of its sentences train, last 10 % held out.

**Samplers** (2000 chains × 30 steps per sampler and corpus; start word drawn by train frequency; one fixed seed): S0 ancestral · S1 argmax (the 1-step cheapest) · LTS τ=0.95 · LTS τ=0.2 · b · b+LTS(0.95) · b+LTS(0.2) ·
c · c+LTS(0.95) · c+LTS(0.2) · b0. A band that leaves no candidate falls back to the single candidate nearest the band centre (counted and reported). band+LTS applies LTS to the band-restricted, renormalised distribution.
Every generated step is MEASURED against the original model P, whatever sampler chose it.

**Inputs, by kind.** CITED: τ ∈ {0.2, 0.95} (the paper's own values; no other τ is run), Definition 3.5 / Algorithm 5.3. ASSIGNED (Cody or a convention, not derived): the ±1 SD band width, the 90/10 split, 30-step chains, 2000 chains,
count ≥ 3, seed 2026. COMPUTED: H, F, μ, σ, d, every KS and coverage below. Nothing is fitted to make a result look right; no value is chosen after a result.

**Measures.** Per sampler and ruler: KS distance between the generated step statistic and the held-out real one (covered steps: context read, next word read in that context); bootstrap over chains (100 resamples) for a 95 % range.
NOISE FLOOR: KS between the two alternate-sentence halves of the held-out text; a difference smaller than that floor is not claimed. Also: coverage of each band on held-out real steps, REP-4 (share of 4-grams already seen in the chain),
distinct-1/2, dead-end rate, fallback rate, the share of held-out steps whose bigram was never read (unread).

**Sanity checks the run must pass (else the code is wrong, not the hypotheses):** mean δ of ancestral samples ≈ 0 (expected surprisal = entropy); LTS with τ = 1.0 reproduces ancestral (KS within the noise floor).

## Hypotheses and what the computation returns if each is FALSE
- **H1 (a, with vs without LTS).** LTS (τ = 0.95 or 0.2) lowers KS_a below ancestral's, outside the bootstrap range, in ≥ 3 of 4 corpora. *If false:* LTS's KS_a ≥ ancestral's, or inside its range.
- **H2 (b vs raw SD).** The normalised band |z| ≤ 1 is better calibrated than the raw ±1σ band: on held-out real steps |coverage_z − 68.27 %| < |coverage_raw − 68.27 %| in ≥ 3 of 4 corpora (word frequencies are Zipfian: a raw SD should mislead).
  *If false:* the raw band covers as near 68.27 % as the normalised one, and the normalisation buys nothing. (The training-step coverage of |z| ≤ 1 is ≈ 68.27 % by construction and is NOT evidence.)
- **H3 (c, descriptive: no direction registered).** Report KS_c of every sampler, whether any beats the human-vs-human floor, and Spearman ρ(d, δ) on real steps: if |ρ| is near 1, Fisher–Rao adds nothing to surprisal.
- **H4 (band + LTS vs band alone, descriptive: no direction registered).** Report KS under the band's own ruler with and without LTS on top.
- **H5 (repetition).** REP-4(LTS) < REP-4(argmax) in every corpus. *If false:* LTS repeats as much as the most-probable choice.

Failed hypotheses stay in RESULTS with their numbers (Prime Directive #2). The user-state tilt, the use-count "charge" and any "magnetic" claim are NOT tested here: that is the next discussion.
