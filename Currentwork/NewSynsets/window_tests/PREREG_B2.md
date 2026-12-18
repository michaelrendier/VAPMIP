# TEST B2: sense choice from the window, re-registered (2026-12-18), committed BEFORE the run
Why: TEST B (RESULTS_2026-12-18.md) failed B1 because the smoothing charged every window item unseen in training a cost that grows with the sense's training count; skipping those items gave exactly the frequency prior (chase_B.py, post-hoc). B2 fixes that in the model, in advance, and is scored on a DIFFERENT fold so nothing is tuned on the fold already seen.
## Fixed here
* Data and inputs exactly as PREREG.md (SemCor labels, POS and choice of content words are INPUTS; neighbours' senses are not used). Ambiguous targets only, gold in candidates.
* Fold: files sorted, index % 5 == 1 is TEST (the first run used % 5 == 0), the rest TRAIN. Bootstrap over test files, B = 1000, seed 20261218. Ties: WordNet candidate order.
* Skip rule: a window item (or (item, offset) key) never seen in TRAIN under that key type is dropped from the score. P(c|sense) = (n(sense,c) + 1/2) / (T_sense + V/2), V = number of train keys of that type (no escape symbol needed). No other constant.
## Models
N0 first WordNet sense (reported only; its order is probably built from tagged-corpus counts, i.e. leaked; NOT verified).  N1 train frequency prior (KT over the candidates).
N2 prior x bag of the 15 + 15 nearest content words (stream, across sentences).  N2b back only.  N2f forward only.  N3 as N2 with exact signed offsets as keys.  N4 same sentence only.  N5 CONTROL: the window of another random test target.
Descriptive variants (no hypothesis, because they depend on a choice): N2g = N2 with the context log-likelihood divided by the number of kept items (geometric mean); N2w3, N2w7 = N2 with windows of 3 and 7 items each side.
## Hypotheses (accuracy, paired difference, bootstrap 95% CI over files; each FAILS if its CI includes 0 or has the wrong sign)
H1 N2 > N1.   H2 N2 > N5.   H3 (order is loose, as Cody says) N3 <= N2: FAILS if N3 > N2 with CI above 0.   H4 (the stream does not stop at the sentence end) N2 > N4.   H5 (commit at e0 with forward context) N2 > N2b and N2 > N2f.
H6 (verbs) N2 > N1 on verb targets alone.   H7 N2 > N1 on noun targets alone.   (The first run found the bag helped nouns and hurt verbs; H6 asks whether that survives the fix.)
Also reported, no threshold: accuracy by POS, by number of senses, by the train count of the gold sense (0, 1-4, 5-29, 30+), and the share of window items skipped.
If N2 does not beat N1 the window adds nothing at this training size; that is the result.
