# The Monad, through all its incarnations

*A plain overview. Written 2026-12-15 by Claude Sonnet 5.5 (`claude-sonnet-5-5`) at the author's request, from the code, the git history, `CHANGELOG.md`, the paper `paper/Forward_Propagation_of_Information.md` and four measurements made for this page. Nothing here is a claim of the mathematics behind the project; it describes what the programs do and what was measured when they were run.*

*How to read it: section 1 is the whole story in ten lines. Sections 2 to 6 say what each part is. Section 7 says what was measured. Section 8 says where the machinery lands. Everything marked **measured** has a script in `ContextPlease/claude/scratchpad/2026-12-15_falsifiability_sweep/vapmip/` that anyone can rerun.*

## 1. The whole story in ten lines

1. The **Monad** is a program that reads text, keeps a vocabulary, and writes a reply, with no neural network and no training by gradient descent. It has been rebuilt many times.
2. May 2026: a sedenion "learning engine" that stored every word as a point in a 16-number space (`lshs.py`, `monad.c`, `monad.py`, versions 1.0 to 3.x).
3. June 2026: the same idea rebuilt as a "Wankel rotary" engine whose reply words come from a vocabulary that already exists (v4.0, `rotary_monad.py` and its relatives).
4. August 2026: **the turn that matters.** Each word is replaced by the *counts of its 19 WordNet relation pointers* (hypernyms, hyponyms, meronyms ...). That is the "box-kite context vector" (v5.0, `wordnet_boxkite.py`). A sentence is the sum of its words' vectors.
5. September 2026: the 19-number word becomes the **scalar boxkite**; a second kite, the **scaled boxkite**, carries context along a sentence; the **orbweaver** plans a reply from it (`19D_*`, `scaled_mind_eye_boxkite_kernel_monad.py`, `boxkite_orbweaver_monad.py`).
6. November 2026: the orbweaver is rebuilt without template prose (`scaled_boxkite_orbweaver_monad.py`); a **window** writes each sentence word by word (`sedenion_window.py`); a **usage channel** lets the speaker's own words change the statistics; the **child's voice** is ported to C (`PtolC/ptol.c`, `monad_harness.c`).
7. The **harness** is not one thing: it is four (section 4).
8. Today the working path is: **text -> WordNet first sense -> 19 numbers per word -> summed sentence vector -> a direction -> a slot-filled reply made from the prompt's own words.**
9. Measured: the reading carries real topical information, but less than a plain count of WordNet's 45 semantic fields; its sense choice is worse than "take WordNet's first sense"; its replies depend on the prompt's content words and are not good English (the paper says so too).
10. It is a working, offline, reproducible machine. It is not yet shown to be better than a trivial baseline at any task.

## 2. What the Monad is made of

| job | what does it | file(s) | state |
|---|---|---|---|
| **read** a word | look it up in WordNet (first sense), count its 19 relation pointers, log-compress | `wordnet_boxkite.py` (`context_vector`) | works, deterministic |
| **read** a sentence | add the word vectors; keep the strongest relation as the *direction* | `sentence_context.py`, `ptolemy_monad.py` (`infer_direction`) | works; order-blind |
| **address** | turn the 19 numbers into one prime number (lossless) and one real number `gamma_radial` | `wordnet_boxkite.py` (`context_addr`, `gamma_radial`) | works |
| **plan** a reply | the orbweaver: radii (one per direction), depth ("reach"), a reversal when the context is turbulent | `scaled_boxkite_orbweaver_monad.py`, `weave_cycle.py` | works as a test bench |
| **write** | the window picks each word and its form (tense, tone) | `sedenion_window.py`, `tone_chord.py`, `lyndon_conjugation.py`, `tenseplan.py`, `numeric.py` | works; replies are not good English |
| **remember** | usage counts, a live vocabulary, a gearbox of past turns | `vocab_store.py` (in `Currentwork/UserState/`), `live_vocabulary.py`, `context_gearbox.py`, `conversation_usage.py` | works |
| **hear the user's state** | a battery of small language meters into 15 layers | `user_state.py`, `neuro_recipes.py` | works; own probe results in `Currentwork/UserState/` |
| **the harness** | the plumbing, the diagnostics, the C link, the sanitiser | section 4 | works |
| **the C twin** | `ptol.c`: geometry projection, an older word-shadow voice, and the child's voice | `PtolC/` | partly Python still (section 6) |

## 3. The incarnations in order

| # | when | name | what it did | what changed and why |
|---|---|---|---|---|
| G0 | 2026-05-14 | **LSHS** (`lshs.py`) | one file; `learn()` deepens a field, `speak()` answers; every word -> a Riemann-zero index | the first sketch |
| G1 | 05-16 to 05-19 | **`monad.c` v1.0 to v1.221, `monad.py` v2.0** | a sedenion per word; co-occurrence edges (6.8M after ingest); a daemon on port 7297; `generate(seed)` | C and Python kept identical in mathematics; "the HyperIndexor names itself" (v2.0.0) |
| G2 | 05-26 to 06-01 | **TDI, v3.x** | three systems "timed": sedenion camshaft, H_hat_RB crankshaft, Monad injection; a Zork parser (`zork.c`) | v4.0 says the TDI "pre-encoded words as sedenions" (a hidden-variable mistake) and replaces it |
| G3 | 06-10 to 06-14 | **Ahura Mazda, the rotary monad, v4.0** (`rotary_monad.py`, `ZD_rotary_monad.py`, `VQ_rotary_monad.py`, `RF_monad.py`, `rotary_monad.c`) | words are NOT encoded first; a *housing vocabulary* exists, the prompt supplies pressure, a zero-divisor "port" opens and a word that was already there emerges | the causal direction reversed; many metaphors (Wankel, bumblebee, apex seals) |
| G4 | 07-29 | **specialised monads** (`lio_monad.py`, `translator_monad.py`, `walkwithme_monad.py`, `UDEO_monad.py`) | an inside-out path of the primes; a translator (the "larynx"); an "ask" mechanism; the SHA-1/RSA UDEO monad | experiments on one idea each |
| G5 | 08-17 to 08-25 | **the diagnostic monad and the harness** (`rotary_rerun_monad.py` 3,462 lines, `harness.py`, `ptolemy_monad.py`) | a monad that *watches* the rotor and reports every fault as a record; the first Monad built to *use* the harness | piston-engine ideas removed (no PIDs, no valve timing, `cam3.py`); **v5.0 "Box Kite"**: WordNet relation hashing (`wordnet_boxkite.py`, `sentence_context.py`) |
| G6 | 08-27 to 09-26 | **one file; the combined store; the 19-D monads** (v5.1, v5.2: `monad3_c.bin`, `19D_rotary_boxkite_monad.py`, `19D_boxkite_context_monad.py`, `scaled_mind_eye_boxkite_kernel_monad.py`, `boxkite_orbweaver_monad.py`) | three language-centre files merged into one mmap-able store; the **scalar** boxkite per word (`gamma_radial`); the **scaled** boxkite (the Mind's Eye kite that moves); the first orbweaver with template prose | the two boxkites separated on purpose (the 19-D WordNet one gathers word context; the De Marrais one is the Mind's Eye's own) |
| G7 | 11-21 to 11-25 | **the current Monad** (`sedenion_window.py`, `scaled_boxkite_orbweaver_monad.py`, `weave_cycle.py`, `numeric.py`, `responder.py`, `PtolC/ptol.c` child's voice, `PtolC/monad_harness.c`) | numbers leave first (they are not words); the window writes each word; the orbweaver is the same step at word, sentence and paragraph scale; **template prose removed**; `hash(w) % 19` replaced by real 19-vectors; the child's voice ported to C | "a child we have to teach how to speak English" |
| G8 | 11-22 to 12-12 | **around the Monad** (`Currentwork/UserState`, `Wernicke/*`, `swartz_harness`) | the user's state from text; basin, tone and word-path experiments; the sanitiser | measurement work; several honest nulls (section 7) |

**What is gone, and why** (from the code's own notes): the template prose of the first orbweaver ("it is a kind of {0}"); the `hash(w) % 19` sniffer (changes from run to run); the piston-engine garage (PIDs, variable valve timing); the idea that words are pre-encoded as sedenions (v4.0); the Python-pickle `monad3.bin` store as the reference (the C-native `monad3_c.bin` replaced it, and the two drifted: a finding recorded in `19D_rotary_boxkite_monad.py`).

## 4. The harness: four different things with one name

| harness | what it is | file | additions and subtractions |
|---|---|---|---|
| **the API harness** | the one place anything talks to a Monad, a repo's engine or its tools; `reach()`, `present()`, `browse()`, `observe()`, `persist()`; every call returns one `FaceResult(ok, data, error, handled_by)` | `harness.py` (1,474 lines, 7 commits) | 08-25 created (v5.0); 08-30 passive ingest and in-place fold of `monad3_c.bin`; 08-31 + monad bus, browse/search, a memory governor; 09-02 follows the GenerationalLineage rename; **11-22 + Tao 41** (`three_hearers.py`: laughter is expected, only an explicit correction retracts); **11-25 + usage channel** (`observe` feeds the usage store, the live vocabulary and the Broca-Wernicke drift), **+ `respond`** (`responder.py`). Several methods are stubs on purpose |
| **the diagnostic harness** | wraps the rotor, reports relationships and every fault as a record, never re-implements the rotor | `rotary_rerun_monad.py` | 08-17 created; **subtracted**: piston-engine cosplay, PIDs, writable valve advance (`cam3.py`) |
| **the C link** | frames between the C voice (`ptol`) and the tabbed curses console | `PtolC/monad_harness.c` | 09-04 `ptol -w` forks the console; 09-24 real `mh_pump` and `mh_ingest_support` (were stubs); **11-25 ported** "the harness's ears" from the tested Python |
| **the Swartz harness** | not part of the Monad: the sanitiser and feed-in/feed-out for corpora (html2text vendored byte-identical, hashed on every load) | `Currentwork/Wernicke/swartz_harness/` | built 12-12; open sanitiser misses M1 to M8 |

Rule stated in `harness.py`: nothing above the harness talks to a Monad, an engine or a repository's tools directly.

## 5. The core, step by step (what runs today)

A worked example, run on `The priest read the prayer for the congregation in the temple.` (measured with `sentence_context.build_sentence_context`):

| word | synset chosen (first sense) | its 19 numbers (nonzero) | `gamma_radial` |
|---|---|---|---|
| priest | `priest.n.01` | hypernyms 2, hyponyms 4, instance_hyponyms 2 | -0.418 |
| read | `read.n.01` (the **noun**) | hypernyms 1 | -0.905 |
| prayer | `prayer.n.01` | hypernyms 1, hyponyms 2 | -0.735 |
| congregation | `congregation.n.01` | hypernyms 1, hyponyms 1, member_holonyms 1 | -0.732 |
| in | `inch.n.01` (WordNet lists "in" as an abbreviation of *inch*) | hypernyms 1, part_holonyms 1, part_meronyms 2, region_domains 2 | -0.501 |
| temple | `temple.n.01` | hypernyms 1, hyponyms 2, instance_hyponyms 2 | -0.591 |

`the`, `for` have no WordNet entry and are skipped. The **sentence vector** is the sum: `hypernyms 7, hyponyms 9, instance_hyponyms 4, member_holonyms 1, part_holonyms 1, part_meronyms 2, region_domains 2`. The strongest relation (hyponyms) sets the **direction** (`infer_direction`), which sets the processing mode (classify, decompose, situate ...).

The steps:

1. **Numbers leave first** (`numeric.py`): `3`, `2024`, `x2` are reported apart and never spoken.
2. **Each content word -> a sense.** In the sentence reader the sense is **WordNet's first** (a deliberate stub, flagged in the code). In the usage store (`vocab_store.UsageStore.disambiguate`) it is a score: rank prior + gloss overlap with the sentence + this user's history + register.
3. **Word vector** = `round(log2(count + 1))` of the 19 relation counts (`compress_count`); the **address** is `next_prime(prod p_i^e_i)` with the difference kept, so the vector can be recovered exactly.
4. **Sentence vector** = the sum of the leaves (order does not matter).
5. **Direction/radii** = the ranked relations; **turbulence** = three or more radii within half of the strongest -> the spiral reverses along a strut (a "but/however" and a recap).
6. **The window writes** one sentence per radius from that radius's own words, in the tense of its depth (past lobe, node, future lobe), led by a closed-class connective; the tone comes from the user's state.
7. **The usage channel** feeds what is said back into the counts (additive; order does not matter).

## 6. The current Monad: scaled boxkite + orbweaver, and `ptol.c`

**Scalar boxkite** = one word, never moved (the 19 numbers, the seven ordered pairs, `gamma_radial`). **Scaled boxkite** = the Mind's Eye kite that moves along a sentence (context relations, struts, context flow); it *constrains and orders* and supplies no candidate words. **Orbweaver** = chooses *which* words, by their relation to the prompt, with seven deconstruction names `ANCHOR SPAN SCAFFOLD ELABORATE HOOK WRAP SHELL`. Built: the bench (`scaled_boxkite_orbweaver_monad.py`: plan, window-written sentences, `audit`). **Not built** (README of `Currentwork/Wernicke`): the S and G scorers, and the orbweaver as a voice that *plays* a reply.

**`ptol.c`** (3,121 lines) has three modes:

| mode | flag | what it does | state |
|---|---|---|---|
| geometry | `-r`, `-s`, `-b`, `-H` | project the input string onto 16 scalars `e0..e15` with prime-frequency Dirichlet weights; print sigma, Gamma and the primes; draw SVG/PPM/HTML | works (measured: prints sigma and Gamma for any text) |
| word-shadow voice (legacy) | `-say`; in the console `/legacy <text>` or mode `legacy` | choose words by the projection from the vocabulary pickles; **the selection still shells out to `ptol_layer.py`** and needs `PTorrent/bin_archive/clean/holcus_monad_*.bin` | measured: on the three prompts tried it returned unrelated rare words ("virginals noun+noun"; "boomed wolfing titivate feastday eldritch romp klingon"); with no vocabulary directory it fires nothing |
| the child's voice (default since 2026-11-25) | `-turn`; the default of the console (`-w`) | the port of the window and the orbweaver to C (`cv_turn`: hear, read the state, plan, the window picks every word, the verb group inflects); state in `PTOL_USAGE_DIR` | measured: echoes the prompt's words into slots ("Because, this man dogs this bite."; "this sat sat this mat"); "the dog bites the man" and "the man bites the dog" differ only in the verb form |

Known gaps stated by the paper (section 11): the C reads the **first** synset (no sense choice); connectives rotate in a fixed order; one user-state meter instead of the Python battery; `monad3_c.bin` maps a word to one entry; not built: negation, questions, noun irregulars, non-ASCII. The 194 tests of `VAPMIP/tests` pass, including `test_c_parity.py`.

## 7. What was measured for this page

All four use independent labels (the Brown corpus genres, SemCor's human-tagged senses) and baselines; none of the Monad's own numbers are used as the answer. Scripts: `exp0_vector_resolution.py`, `exp1_genre.py`, `exp2_wsd.py`, `exp3_orbweaver.py`.

1. **How much does the 19-number vector tell apart?** WordNet has 117,659 synsets; the vector takes only **1,276 distinct values**; 45,441 synsets (39 %) share one single vector; entropy 4.3 bits per synset (a unique id would be 16.8 bits). So the vector is a *coarse structural class*, not a meaning.
2. **Does the sentence reading carry topic?** 6-way genre classification of 60-word Brown windows, 5-fold, logistic regression. Chance 0.167; shuffled-label null 0.14. **Monad 19-vector (mean): 0.390**; WordNet's 45 semantic-field counts from the *same* first senses: **0.441**; plain bag of words (3,000): **0.718**. Real signal, below simpler counts of the same words.
3. **Does it choose the right sense?** SemCor, 1,500 polysemous nouns and verbs (7.2 candidates on average). Random 0.243; **first sense 0.677** (what the sentence reader and the C read); NLTK Lesk 0.348; **the Monad's own `UsageStore.disambiguate`, cold store: 0.549 (CI 0.520-0.574)**; nearest 19-vector to the sentence vector (my test of using the vector for sense choice; the repository does not claim it): 0.164, below random. The cold disambiguator is worse than taking the first sense; whether history improves it is untested.
4. **Does the reply depend on the prompt?** Yes: *bridge/river/farmers* -> "Hence, the breaking bridges the farmer."; *priest/prayer/congregation* -> "Hence, the congregation reads the prayer." **Order is ignored**: "the dog bites the man" and "the man bites the dog" give the identical reply, and a shuffled prompt gives the identical reply to the original. **All seven audit checks pass for every prompt, including nonsense words**: the `audit` measures wiring (no numerals, tense = station, known words), and cannot fail unless the wiring breaks.

The repository's own measurements agree with this picture: `Currentwork/Wernicke/basin_rain` (WordNet closeness helps only to one hop; a same-size frequency list wins), `noncommuting` (the real Broca gate admits 84 % of a neighbourhood and is no better than random), `tone` (distance from the norm works; distance to an assigned ideal fails), `UserState` (62 of 85 probes in v1; signed meters work, unsigned distance does not).

## 8. Where the machinery lands

**It is:** a reproducible, offline, no-training pipeline from text to WordNet structure to a planned, slot-filled reply, with a C twin that matches the Python on its tests, an honest paper section on its limits, and a usage store that changes with what is said.

**What "reads" means here, measured:** it looks up each content word's first WordNet sense, counts its relation pointers, adds them, and chooses a direction. The result depends on the content words, carries topical information (2.3 times chance on six genres), and loses word order, negation, sense and every word WordNet lacks.

**Not demonstrated:** that the 19-vector does anything a simpler count of WordNet does not; that the scaled boxkite improves a reply; that the orbweaver's plan is better than a random plan; that the replies are English.

**Solid:** the lossless address and `gamma_radial` (exact functions of WordNet); the numbers-apart rule; the C-Python parity; the usage store; the repository's habit of recording its own failures.

**What would decide the open questions** (each needs a task and a baseline fixed before running, with the author's choice of task): a topic or sense task where the 19-vector should win and a semantic-field count should lose; the orbweaver plan against a shuffled plan with a human or a language-model judge for quality; the usage store with history against the first-sense baseline; the child's voice with order-sensitive prompts.

## 9. Reproduce

`cd VAPMIP && PYTHONDONTWRITEBYTECODE=1 .venv/bin/python ../ContextPlease/claude/scratchpad/2026-12-15_falsifiability_sweep/vapmip/exp0_vector_resolution.py` (and `exp1`, `exp2`, `exp3`). The C voice: copy `PtolC` to a scratch directory, `make ptol`, then `PTOLC_DIR=. PTOL_USAGE_DIR=./usage HOLCUS_BIN_DIR=.../PTorrent/bin_archive/clean PTOL_PY=.../VAPMIP/.venv/bin/python3 ./ptol -turn "the cat sat on the mat"`. Tests: `.venv/bin/python -m pytest tests -q` (194 pass).
