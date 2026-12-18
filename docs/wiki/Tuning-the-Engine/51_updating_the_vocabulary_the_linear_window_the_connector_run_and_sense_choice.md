## Phase 51: Updating the Vocabulary: the Linear Window, the Connector Run, and Sense Choice (2026-12-17 to 2026-12-18)

*Claude Sonnet 5.5, at Cody's direction: how ingested text, read through the sedenion window, updates the custom synsets and lemmas, keeping both usage counts (read and used) and the context around each word. Labels as in Phase 48: ESTABLISHED (cited), OURS, THEORETICAL, OPEN; the suffix `:CALCULATED` marks a number a script of ours printed. Scripts are in `Currentwork/NewSynsets/` and `Currentwork/NewSynsets/window_tests/`; every test was registered (`PREREG.md`, two amendments, all committed before the run they govern); the chase of the sense-choice anomaly was written AFTER the result and says so. Nothing here changes `monad3_c.bin`.*

---

### The phase

**Updating the Vocabulary** is Cody's name (2026-12-17) for the whole mechanism: a stream of text passes through the sedenion window, and each content word updates the synsets and lemmas. This page continues the orbweaver phases (43, 44, 46, 48, 49) and records what was stated, what was measured, and which earlier statements it replaces. Earlier pages are not edited; the replacements are listed below.

**Statements, in Cody's terms (2026-12-17/18).**
1. Both counts are kept per word in context: **read** (ingested) and **used** (produced in responses). They are different statistics and give different contextual neighbourhoods; scales will differ greatly between users. Times read in context feed the Lorenz–Sterling basin, the Lorenz attractor being there because word ORDER is chaotic: enough pathway words exist to put the content words in several orders that still carry one central idea.
2. **The window is linear, the sentence is the ring.** It is one stream that moves one word at a time and does not stop at a sentence end: e0 is the first word, e1 the next, and when e15 is used the window moves one slot forward and the mechanism runs for the next word. Punctuation and whitespace indicate the next sentence; whether a sentence is finished, continuing or ancillary can be measured at its end (Phase 50, entry 12).
3. **The Guide Path** assigns the slot types expected; the slots pull only words of those types from the contextual and semantic neighbourhoods. Nouns, verbs, adjectives are the constructor words; the pathway words (usually 1 to 3) lead from one to the next. The connector words are defined by the word before and the word after, and verbs take different connectors from nouns: **rule based and statistical both**. The content words must appear; their order can be played with in the **repass**, which goes back over the window to correct or adjust words used contextually.
4. State descriptors ("closed", "open") are not always needed: a viewer makes them redundant, so they are more often found in a dissertative than a narrative mechanism.
5. Ingest also builds the response mechanism: recompose a response from a decomposed prompt, as the Zork parser run backwards, without a hard-coded library of responses. Handlers for non-prose types (mathematics, chemistry names, law, medical procedures) are separate and are **parked** for now.

---

### The path, in order

| # | date | what | what it returned | where |
|---|------|------|------------------|-------|
| 1 | 2026-12-17 | **Coverage audit** of English WordNet (`COVERAGE_PREREG.md`). | WordNet covers 88.9–95.5% of running content tokens, 78–92% of distinct words (philosophy 54%, names). What is missing is terms of art, new coinages, archaic forms and spelling variants, not common words. 65% of lemmas have one sense but running text averages 7–9 senses per token. Lin's thesaurus is a topical neighbourhood source (27% related in WordNet), MyThes is WordNet restated. An empty LEMMA node, not an empty synset, is the honest first record of an unseen word. | `COVERAGE_RESULTS_2026-12-17.md` |
| 2 | 2026-12-18 | **TEST A: the connector run** (Brown, 612,642 runs, 122,335 held out; registered). | 45.7% of runs have no pathway word, 52.3% have 1–3, 1.9% have 4 or more: of runs that have any, 96.4% have 1–3. Cost per run (class level): none 3.481 bits; given the word before 3.314; given the word after 3.232; **given both 3.015**. The gain of both over the before-class alone is 0.300 bits against a shuffled-label null of −0.041. Noun-before and verb-before differ (total variation 0.358, null 0.020; after a noun the run is empty 36%, a preposition 12%, "." 10.6%; after a verb empty 45%, a determiner 15.7%). **HOLDS.** | `window_tests/out_A.json` |
| 3 | 2026-12-18 | **TEST C: state adjectives by register** (Brown; registered; Amendment 1 fixed a flaw found before the run: copulas are tagged VERB). | Predicate adjective after a copula per 1000 nouns: dissertation minus narrative −1.15, CI [−3.98, +1.62]. **FAILS as registered.** The control, attributive adjectives, differs strongly (+59.7, CI [44.7, 73.9]). The proxy is broader than "closed/open"; learned 22.2 and government 12.3 differ by 2×. | `out_C.json` |
| 4 | 2026-12-18 | **TEST B: sense choice from the window** (SemCor, 149,067 train / 38,363 held-out ambiguous targets, 71 test files; registered; Amendment 2 added accuracy by part of speech). | Accuracy: first sense 0.684; train frequency prior 0.589; the window as a bag of ±15 content words 0.573; exact offsets 0.587; same sentence only 0.583; shuffled-window control 0.529. **B1 FAILS** (bag below prior, −0.015); B2 holds (bag beats control +0.044); B3, B4 and B5 as registered failed or showed no difference. By part of speech (first / prior / bag): noun .753 / .629 / .638; **verb .594 / .513 / .477**; adjective .772 / .703 / .683; adverb .740 / .666 / .664. The bag helps nouns and hurts verbs. | `out_B.json`, `RESULTS_2026-12-18.md` |
| 5 | 2026-12-18 | **Chase of the sense-choice anomaly** (post-hoc, exploratory). | 11.4% of window items were never seen as context in training; the smoothing over a 28k-word vocabulary charges each of them a cost that grows with the sense's training count, so frequent senses lose. Skipping unseen items gives 0.5884, exactly the prior (0.5885): **the whole deficit was the smoothing, and at this training size the window adds nothing over the prior.** By the training count of the gold sense: 0 → 0.306 (2,297 targets that no counting method can pick), 5–29 → prior .491, bag .501, 30+ → prior .727, bag .692, skip-rule .722. B3, B4, B5 are confounded by the same artifact and need a re-registered run before any conclusion about order, stream or forward context. The first-sense score is probably not an independent baseline (WordNet's sense order is itself built from tagged-corpus counts); NOT verified. | `window_tests/chase_B.py`, `chase_B_output.txt` |

---

### Which earlier orbweaver statements this replaces or qualifies

| earlier page | statement | now |
|---|---|---|
| 44 | The window as a 16-slot labelling (the code's own docstring calls it a ring). | The window is **linear** (a stream, e0 first word, oldest); the **sentence** is the ring. The docstring of `sedenion_window.py` still says "ring": a recorded mismatch, code untouched. |
| 44, 49 | Usage as a probability, with the unread priced by a constant or Good–Turing. | Test B's chase adds: 11.4% of window items are unseen, and 6% of held-out targets have a gold sense never seen in training; those cannot be chosen by counting at all. |
| 48 | Sense choice, five attempts. | A sixth, the window bag with Krichevsky–Trofimov smoothing, does not beat the frequency prior; it beats a shuffled window. Verbs are the weakest class. |
| 49 | The Guide Path as a rule. | Re-run 2026-12-17 (`exp9_guide_path.py`, rule table written before the data): 2.88% of 538,444 positions fall outside the allowed set, mean allowed set 9.86 of 12 classes; the DET (10.7%) and `to` (9.8%) violations are kept as the interface to the basin drain. Test A adds that the connector run is a function of the neighbours on both sides. |
| 43, 46 | The orbweaver as a path through the semantic hash. | Unchanged. The Zork examples ("You are west of a white house", "west of a white house you see a mailbox", "the mailbox west of the white house is closed") show three construction paths over one content set; in WordNet 3.0 the part-meronyms of `house.n.01` (porch, study, loft, library) do not include the mailbox and `mailbox.n.01` has no part-holonym (the other relations were not checked). "West of" is not among the 19, so locative and state patterns belong in the context tables, not in edges. |

---

### OPEN

* A re-registered Test B with the skip rule for unseen items, then the order, stream and forward-context questions (B3–B5) again.
* **Verbs, adjectives and adverbs:** the edge reader has seven patterns, all about nouns and classes (hypernym, instance, part, member, substance); none writes entailment, cause, verb group, attribute or similar-to. The verb slot is also the weakest sense-choice class. VerbNet is the named candidate for the verb context.
* A **used** journal does not exist, so the read/used ratio, and its possible role in the Hamiltonian fields, cannot be measured yet.
* The register test with a measure that can isolate state descriptors; the sentence-ending signal as a stop rule (Phase 50, entry 12).
* Handlers for chemistry names, medical terms, law and mathematics (parked by Cody).
