# typical_steps, round 3: the constructor test with the connecting words KEPT (PREREG written 2026-12-13, committed BEFORE any round-3 model is run)

**Correction (Cody, 2026-12-13).** The connecting words are pulled out only in the SECOND test; the word-constructor test needs them to show the proper mechanism. In round 2 I also removed them at the class level (Cc); that was not asked for. Cc's numbers stay in RESULTS_2.md as data (Prime Directive #2) and are NOT used in any claim below.
Wc (content words only, connectors removed) is the second test and stays as it was.

**His sentence, taken literally.** "It's generally the words preceding the connecting words that point at the proper following word … what follows verbs, adverbs, descriptive, nouns."
At position i, the **anchor** is the nearest earlier CONTENT token (noun, proper noun, verb, adjective, adverb, number; the closed AUX list is a connector) and the **connectors since** are the connecting classes between it and position i (an empty tuple if the previous token is the anchor).
Same corpora, split (first 90 % of each text's sentences train, last 10 % held out), tagger, tag→class table and closed AUX list as round 2. Every token is kept in the stream. First-order MLE counts, NO smoothing, no backoff, no constants.

## Task A: what CLASS comes next (all tokens kept). Contexts:
| model | context at position i |
|---|---|
| U | none (class unigram) |
| A0 | connectors since the anchor only (the anchor is ignored) |
| A1 | the previous class |
| A2 / A3 | the previous 2 / 3 classes |
| A4 | the anchor's CLASS + the connectors since |
| A5 | the anchor's WORD + the connectors since |

## Task B: what CONTENT WORD comes next (targets: positions whose token is a content word and that have an anchor). Contexts:
| model | context |
|---|---|
| B0 | none (content-word unigram) |
| B1 | the anchor's word only (the connectors are dropped: this is what the content-only stream Wc tests) |
| B2 | the anchor's word + the connectors since |
| B3 | the anchor's CLASS + the connectors since |

## Measure: MATCHED steps (this removes round 2's artefact, where F was measured on a different and biased 30 % of steps for each representation)
For a pair (X, R) the comparison uses ONLY the held-out steps that BOTH models cover (context read in training and the target read in that context). On those steps: CE_R and CE_X in bits, **Δ = CE_R − CE_X** (bits that X's context gains over R's),
the number of matched steps, and X's coverage (share of the steps eligible for X that X covers; an unread step is reported, never given a made-up probability). 95 % range of Δ by bootstrap over held-out SENTENCES (200 resamples). A claim of Δ > 0 holds only if the range excludes 0.

## Rulers and LTS on the constructor chain (the round-1 battery, unchanged)
Two new representations: **classes_o2** and **classes_o3**: the state is the pair / triple of the last 2 / 3 classes, so a transition is P(next class | previous 2 / 3 classes). Same samplers, rulers, τ ∈ {0.95, 0.2} (cited), 2000 chains × 30, seed 2026, same rules for H1 (LTS vs ancestral, outside the bootstrap range AND beyond the human-vs-human floor, ≥ 3 of 4) and H2 (|z| ≤ 1 band nearer 68.27 % than the raw ±1σ band, ≥ 3 of 4).
The information baseline for these is the CLASS unigram of the target (the same baseline for every order), so F is comparable across C, o2, o3.

## Hypotheses and what the computation returns if each is FALSE (each in ≥ 3 of 4 corpora, with the range excluding 0)
- **H1′ (his sentence).** Δ(A4 vs A0) > 0: the anchor's class adds information about what follows beyond the connectors alone. *If false:* the range includes 0 or Δ ≤ 0: knowing the content word before the connectors does not help beyond the connectors themselves.
- **H2′.** Δ(A4 vs A1) > 0: anchor + connectors beats the previous class alone. *If false:* the previous class is as good.
- **H3′ (history).** Δ(A3 vs A1) > Δ(A2 vs A1) > 0, each excluding 0: more constructor history helps, monotonically.
- **H4′ (words).** Δ(B1 vs B0) > 0 (the content word before predicts the next content word beyond its unigram) AND Δ(B2 vs B1) > 0 (keeping the connectors adds information about the next content word).
- **H5′.** Δ(A5 vs A4) > 0: the anchor WORD adds beyond the anchor class (descriptive for coverage: report X's coverage).
- **H6′.** H1 and H2 (round-1 rules) on classes_o2 and classes_o3; no direction claimed beyond the rules; verdicts reported per representation.
- **Sanity:** counts over the held-out steps are internally consistent (n_matched ≤ the coverage of either model; Δ(X vs X) = 0); the sanity rules of rounds 1-2 (ancestral mean δ ≈ 0; τ=1.0 reproduces ancestral).

**Known limits, stated before the run.** The tagger's errors are not independent of register (news-trained, applied to fiction and encyclopedia text). The seven silk roles (ANCHOR, SPAN, SCAFFOLD, ELABORATE, HOOK, WRAP, SHELL) are NOT used: a tag cannot carry them. "Anchor" here is my operational word for the nearest earlier content token, not the silk role. The user-state tilt and the "magnetic" picture are not tested.

---
## AMENDMENT (2026-12-13, written AFTER the first connector results were seen; the data are not hidden: results_connectors.json of that first run is kept as results_connectors_first.json)
**What was seen:** task A (classes, coverage 98-100 %) gave small positive deltas with tight ranges. Task B and model A5 (coverage 18-30 % and 68-71 %) gave deltas of +1 to +6 bits, and B3 (coverage 66-70 %) came out 2.7-4.4 bits WORSE than B1 on the same matched steps. A covered-only matched comparison favours the SPARSER context: a step is covered only
if its exact (context, target) pair was read, and such a step is cheap by selection. The matched design therefore did NOT remove the selection effect it was registered to remove. This was my error in the design, found by reading the numbers.
**Control added (no constants fitted):** a NULL context = the base context plus a label that carries no information about the target: crc32 of the words before position i, modulo m, for m ∈ {2, 8, 32, 128, 512, 2048, 8192} (a fixed grid, reported in full). For task A the null is compared with A1, and with U; for task B with B0.
Every null Δ is pure selection effect (the label cannot know the target). The control is a curve Δ_null(coverage). **Excess = Δ_actual − Δ_null at the same coverage** (linear interpolation in coverage between the grid points; no extrapolation: a model whose coverage lies outside the grid's range is reported as such).
**Rule for the hypotheses H1′-H5′:** a pair whose model X has coverage < 90 % counts only if its EXCESS over the null is > 0 with the bootstrap range excluding 0 (the null Δ is a point per corpus; the range is the actual pair's); a pair with coverage ≥ 90 % is judged on its raw Δ as registered, and its excess is reported beside it.
Nothing else in the registration changes. The round-3 rulers/LTS runs (classes_o2, classes_o3) were already running and are unaffected.
