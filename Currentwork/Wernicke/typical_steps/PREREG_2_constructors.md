# typical_steps, round 2: constructors (PREREG written 2026-12-13, committed BEFORE the tagger or any model is run on these representations)

**Cody's direction (2026-12-13).** "Pull the words out and use their constructors (noun, adverb, verb, adjective…); and a different set where the connecting words not described by the content words are removed … it's
generally the words preceding the connecting words that point at the proper following word … less about what word is being used than what word should come next: what follows verbs, adverbs, descriptive, nouns … that is
our Grant Sanderson mechanism: the actual English literature / language-arts sentence construction, with the grammar portion already tied into the Scaled Boxkite." Round 1 (PREREG.md, RESULTS.md) is the baseline **W** (words); it is rerun here unchanged for the new measures.

## Representations (the same 4 corpora, the same 90/10 split by position, the same 30 books + 24 SEP entries; a symbol is one token of the representation)
| key | symbols | stream |
|---|---|---|
| **W** | the word | every word (round 1) |
| **Wc** | the word | content words only: the connecting words are removed and their neighbours become adjacent |
| **C** | the coarse class (constructor) of the word | every word |
| **Cc** | the coarse class | content words only |

**Constructors.** Tagger: NLTK's averaged-perceptron tagger (Penn Treebank tags; an installed outside resource, not retrained, not redistributed), run on the case-preserved sentence. Coarse class from the tag:
NOUN (NN, NNS) · PROPN (NNP, NNPS) · VERB (VB*) · ADJ (JJ*) · ADV (RB*) · NUM (CD) — these six are **CONTENT**. Everything else is a **connecting (function) class**: DET (DT, PDT, WDT) · ADP (IN) · TO · CONJ (CC) ·
PRON (PRP, PRP$, WP, WP$) · MODAL (MD) · PART (RP, POS) · EX · WH (WRB) · INTJ (UH) · X (FW, SYM, LS), and **AUX**: a VB* token whose word is a form of be / have / do (am is are was were be been being have has had having do does did doing done),
because the records define scaffold roles as the closed class "auxiliaries, tense, signposts" and closed-class roles stay hard-coded (semantic_orbweaver_notes.md, 2026-10-17). The content/function split is DERIVED from the tags and that one closed list; there is no stop-word list.
Sentences with fewer than 2 symbols in a representation are dropped. Vocabulary: words with train count ≥ 3 (W, Wc, as round 1); classes: all (the alphabet is the tag set).

**Samplers, rulers, constants: exactly round 1** (S0 ancestral, S1 argmax, LTS τ ∈ {0.95, 0.2} (cited from the paper), b |z| ≤ 1, c |d−μ| ≤ σ, their +LTS combinations, b0; 2000 chains × 30 steps; seed 2026; first-order transitions, MLE, no smoothing).
No new constant is introduced; the closed AUX list and the tag→class table above are ASSIGNED (grammar), the tagger is an OUTSIDE resource, every statistic is COMPUTED.

## The measure for "what word should come next" (new)
On held-out steps whose previous symbol was read and whose bigram was read (covered): **CE_model** = mean −log₂ P(next | prev), **CE_uni** = mean −log₂ P_unigram(next) over the same steps (train unigram of that representation),
**F = (CE_uni − CE_model) / CE_uni**: the share of the next symbol's surprisal that knowing the previous symbol removes. Also top-1 accuracy of argmax P(· | prev) and the **unread share** (held-out bigrams with both symbols in the vocabulary whose bigram was never read in training).
F is comparable across representations only as "how much does the previous symbol tell you about the next one"; KS values of round-1 type are NOT compared across representations (different state spaces).

## Hypotheses and what the computation returns if each is FALSE
- **HA (Cody's claim: the content words before the connectors point at what follows).** F(Cc) > F(C) and F(Wc) > F(W), each in ≥ 3 of 4 corpora. *If false:* removing the connecting words does not raise F (the connecting words were carrying the predictability; for example DET → NOUN is nearly certain).
- **HB (coverage; this is where "better numbers" can come from).** Unread share of C and of Cc is < 1 % in every corpus; unread share of Wc < that of W in ≥ 3 of 4 corpora. *If false:* the representation leaves the same blind spot as words.
- **HC (rinse and repeat).** In EACH new representation the round-1 hypotheses are evaluated by the round-1 rules: **H1** (LTS τ=0.95 closer to real than ancestral on KS_δ, outside the bootstrap range AND by more than the human-vs-human floor, ≥ 3 of 4) and **H2** (the |z| ≤ 1 band is nearer 68.27 % than the raw ±1σ band on held-out real steps, ≥ 3 of 4). No direction is claimed for the numbers; each verdict is reported per representation.
- **HD (hard wall, descriptive).** Share of held-out real steps outside |z| ≤ 1 and outside |d−μ| ≤ σ, per representation.
- **Sanity (must pass first):** mean δ of ancestral ≈ 0; LTS τ=1.0 reproduces ancestral within the floor; the tagger output is shown for the first sentences of each corpus (a human can see whether it tags sensibly) and the tag distribution is reported.

**Known limits, stated before the run.** The tagger was trained on news text (Penn Treebank / WSJ) and is applied to fiction and encyclopedia text, so its errors are not independent of register; contractions arrive as one token; the SEP text carries markup residue
(SANITIZER_MISSES.md). Classes are a coarse constructor set, not the seven silk roles (ANCHOR, SPAN, SCAFFOLD, ELABORATE, HOOK, WRAP, SHELL): those need discourse information a tag does not carry (a word may carry several roles), so mapping tags to them is a later step.
The seven-role mapping, the user-state tilt and the "magnetic" picture are NOT tested here. Failed hypotheses stay in RESULTS with their numbers.
