# Window tests: PREREG (2026-12-18), written and committed BEFORE any run
Purpose: test the claims made in the "Updating the Vocabulary" discussion (2026-12-17/18). Nothing here is tuned after seeing results. A failed hypothesis stays in the results.
Seeds/splits fixed here: files sorted by id, every 5th file = TEST, the rest TRAIN. Bootstrap = resample TEST files, B = 1000, seed 20261218. Estimator everywhere = Krichevsky-Trofimov (+1/2 per symbol), alphabet = train alphabet + 1 escape symbol for unseen (the escape is charged, not hidden). No other constants.

## INPUTS (not derived)
Brown universal tags (gold) and SemCor's own sense labels and its choice of which tokens are content words; the part of speech of a SemCor target is taken from its label. A real tagger would add error that is NOT measured here.

## TEST A. The connector run between two content words, given its neighbours (Brown, universal tags)
Content classes: NOUN VERB ADJ ADV NUM. Everything else (DET ADP CONJ PRT PRON X) and the sentence-final '.' is pathway; the stream is not reset at '.' (the '.' stays inside the run). A run = the pathway tokens between consecutive content tokens (length 0 allowed). Two symbolisations: R_c = tuple of classes ('.' kept), R_w = tuple of lower-cased words.
Claim (Cody): the connector words are defined by the word before and the word after; verbs have different connectors from nouns; usually 1-3 pathway words.
A1 held-out bits per run under contexts: none; before-class b; after-class a; (b,a). H_A1: cost(b,a) < cost(b) and cost(b,a) < cost(a), and the gain of (b,a) over b exceeds the 99th percentile of a NULL made by shuffling a within each b stratum (200 shuffles, train and test alike). FAILS if not.
A2 noun-before against verb-before: total variation distance of R_c distributions, stratified by a, weighted by stratum size; null = shuffle b in {NOUN,VERB} within each a stratum (1000). H_A2: observed TV above the 99th null percentile.
A3 descriptive: share of runs of length 0, 1-3, 4+ (tests "usually 1-3"). No threshold; reported as is.
Repeated for R_w (A1 only).

## TEST B. Sense choice in SemCor from the window (the core of the update function)
Targets: SemCor tokens with a sense label whose (lemma, pos) has >= 2 WordNet synsets and whose gold synset is among them (others counted and dropped). Candidate set = WordNet synsets of the target's lemma and pos. Context items = lower-cased surface strings of the other sense-labelled tokens (neighbours' senses are NOT used: they are unknown in a stream). Window = the 15 nearest such items on each side, within the file, crossing sentence boundaries unless stated.
Models (all trained on TRAIN counts only):
 M0 first WordNet sense. M1 train sense frequency (KT) only.
 M2 = M1 prior x naive Bayes over the bag of context items (both sides), P(c|sense) by KT over the train context vocabulary + escape. Context log-likelihood weight = 1 (no tuning).
 M2b back-only (15 earlier), M2f forward-only (15 later).
 M3 as M2 but each item keyed with its exact signed offset (-15..-1,+1..+15).
 M4 as M2 but restricted to the same sentence.
 M5 CONTROL: as M2 but the window is taken at a randomly chosen other target position in the TEST set (seeded).
Hypotheses (accuracy on TEST targets; paired difference, bootstrap 95% CI over files):
 B1 M2 > M1 (CI excludes 0).  B2 M2 > M5.  B3 (Cody: order is loose) M3 <= M2, i.e. FAILS if M3 > M2 with CI excluding 0.  B4 (stream does not stop at the sentence end) M2 > M4.  B5 (commit at e0 with forward context) M2 > M2b and M2 > M2f.  Also reported: M0, M1, and accuracy by number of senses.
If M2 does not beat M1 the window adds nothing in this form and that is the result.

## TEST C. Predicate state adjectives by register (Brown)
Narrative = fiction, adventure, romance, mystery, science_fiction. Dissertation = learned, government. (ASSIGNED by me, not Cody's list; other categories reported, not contrasted.)
Measure per 1000 NOUN tokens: a NOUN whose next content token is an ADJ and whose run contains a copula from the ASSIGNED list {is are was were be been being am seem seems seemed remain remains remained become becomes became look looks looked feel feels felt}. Control measure: ADJ directly before a NOUN (attributive), per 1000 nouns.
H_C (Cody: state descriptors are found in dissertative rather than narrative text): rate(dissertation) > rate(narrative), bootstrap CI over files excludes 0. FAILS otherwise (the proxy is broader than "closed/open": it cannot isolate those).

## NOT TESTED HERE
read/used ratios and Hamiltonian fields (no "used" journal exists); handlers; sentence-finished measure (see the HAMMER results, VAPMIP fbb81f1); the Guide Path rule table (exp9, re-run 2026-12-17: 2.88% violations, kept).
