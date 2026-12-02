# NewSynsets NOTEPAD (newest first)

## 2026-12-01: first pilot, 8 MB narrative + 8 MB dissertation (sample_prose.py: every k-th listed file, 25 and 102 files; dissertation is mostly Stanford entries, so it is philosophy-heavy)
Every number is COMPUTED on those samples unless marked ASSIGNED or HAND.

### 1. What differs between the registers (register_contrast.py, out/register_contrast.json)
| | narrative | dissertation |
|---|---|---|
| tokens / types | 1.47 M / 39.6 k | 1.19 M / 43.8 k |
| mean sentence length (words) | 13.8 | 18.8 |
| Flesch-Kincaid grade, mean (p10 / p90) | 6.2 (0.5 / 12.3) | 12.3 (3.7 / 20.9) |
| tokens with a WordNet lemma | 67.5 % | 70.8 % |
| WordNet senses per token | 9.0 | 7.4 |
| mean hypernym depth (first sense) | 4.66 | 4.90 |
| mean gamma_radial of first senses | -0.7055 | -0.7003 |
| top lexical fields | quantity, substance, person, cognition, location | quantity, cognition, communication, person |
- Sentence length and reading grade separate the registers cleanly. **The 19-vector means barely separate them** (gamma -0.7055 vs -0.7003): the scalar is not a register detector at token-mean level.
- Words: 1,183 of 4,833 frequent words occur only in dissertation, 892 are ≥90 % narrative, and the middle is thin. The ends are mostly **names** (garion, lilah / locke, frege) and format residue (doi, rightarrow, ch), not vocabulary. Dissertation leans on cognition/communication nouns (stimulus, theorem, epistemology); narrative on motion/body/speech (corridor, abruptly, trembling, swallowed, glanced).
- The same word reads differently by register: use 8.5 narrative / 12.8 dissertation, show 7.7 / 16.9, think 5.7 / 16.1 (mean FK grade of the sentences containing it).

### 2. Is there enough information in the text to store knowledge reliably? (edge_reader.py, edge_audit.py)
- Defined edges found: **24 per MB narrative, 128 per MB dissertation**. Dissertation text yields 5x more, mostly "such as" lists.
- **HAND audit, N=30 each, labelled by Claude (not independent): sound ≈ 17/30 dissertation (57 %), 14/30 narrative (47 %).** Failure kinds: list boundary (the last item of a longer clause taken as an item: "confuses", "Pakistan"), head picked from the wrong span ("Husserl hypernym Brentano"), quoted multiword items, discourse words as names, figurative copulas ("The man is a monster"), fictional names glued to the wrong appositive.
- Agreement with WordNet (both words in WordNet; some sense of X has a sense of Y above it): 15 % dissertation, 3 % narrative. This is a weak test: true statements such as "emotions such as joy" are not in WordNet's hierarchy. It cannot be used as precision. The hand audit is the only precision figure so far.
- Of 1,222 edges read in the ingest pilot, **1,088 were skipped because Y has several senses** (or is not a noun), 92 because X is already known; **41 became new synsets**. Narrative new synsets are fictional names (bofort, melnibone, valharik) as instance_hypernyms; two are junk (thine). 
- Conclusion so far: definitional text carries a trickle, not a flood, and about half of it is wrong with these three-frame rules. It is enough to *create* a few synsets per MB, not to build vocabulary at scale. Distributional co-occurrence (English field) is what carries bulk. Frames and a sense-choice rule are the open work.

### 3. The 19-vector does update, and propagates (ingest_pilot.py, tests T3, T4)
- A new word has no gamma (all-zero vector -> None). One hypernym edge -> -0.9049; a second relation -> higher. 
- The reciprocal moves the other end: 27 existing WordNet synsets changed gamma_radial in the pilot (theorist.n.01 -0.713 -> -0.513, lancer.n.01 -0.905 -> -0.815, ...). WordNet's own edges are never double counted (T5).
- Replay of the journal reproduces `WordNet.pilot.bin` byte for byte (T6, and the pilot run). Run time 42 s for 2.66 M tokens including edge reading (the English-field `hear` runs at ~132 k tokens/s separately).
- Journal size 13 MB for 2.66 M tokens (usage batches). Plan for compression before 100 M tokens.
- `WordNet.bin` base reproduces `wordnet_boxkite.context_vector` and `gamma_radial` for **all 117,659** synsets (T1).

### 4. Typos and variants (typo_variants.py, typo_pilot.py)
- Keyboard model: US QWERTY with ISO staggers; neighbour = key centres within 1.5 pitch (ASSIGNED, geometric). For R: 4 5 e t d f, not g (test K1, matches Cody's list). Order: keyboard substitution, extra key, missing key, transposition; accept only if exactly one candidate.
- On Cody's own writing (11.5 k tokens): the accepted fixes are real slips: vessle->vessel, itslef->itself, forawrd->forward, sialing->sailing, witht->with, betweein->between, rignt->right, wth->with, bak->back, hsd->had, oit->out. Wrong or doubtful: pard->par, mah->may (dialect?), com->come. **Habitual misspellings that are not keyboard slips are left unplaced** (hydrolic, imperitively, reintegration): they need a phonetic/edit-distance tier, not a keyboard one.
- **Failures found and fixed in the pilot (kept in the tests):** WordNet has no closed-class words, so "the" was a typo of "thd"; "don't" mapped to "don"; archaic/foreign tokens "corrected" (thee->the, hath->bath, von->con, del->de). Fixes: function-word list, contraction table, candidate must be more frequent in the same text than the token (evidence), and a token in ≥2 documents is a word the writers use, not a slip ("recurrent-unknown": 120 narrative types, 270 dissertation types).
- **The keyboard model is for hand-typed text only.** On scraped books it still proposes hundreds of "fixes" that are really hyphenation truncations (nym, tion, publica), dialect spellings (magick, gettin, keepin) and foreign words. The ingest pilot therefore does not apply typo fixes on scraped text (2,465 candidates counted, none applied).
- Variants resolved: contractions/possessives, UK/US spelling, hyphen-joined (well-being -> wellbeing), prefix-hyphen, hyphen compounds of known words. 8,529 aliases in the pilot (mostly contractions and hyphen compounds). Unplaced: names (capitalised mid-sentence: 2,938 narrative types, 9,562 dissertation types), abbreviations, coinages, "cannot", "something".

### 5. Reading level scale (granularity.py)
- Word level = mean FK grade of its sentences (pooled; ≥5 hits, ASSIGNED). Test G1, pairs written before looking: **9 of 10** plainer words have the lower grade (use 11.3/utilize 17.3, buy 8.4/purchase 12.7, end 12.2/terminate 22.5, get 7.9/obtain 15.1); wrong: begin 10.7 / commence 8.2 (commence occurs mostly in fiction).
- The scale confounds register with difficulty (see section 1). And `best_way_to_say` lists hypernym/hyponym lemmas of *all* senses, so it offers "devote" for "utilize": needs sense choice before it is usable. The k5 level is empty because sentence grades of words rarely fall below 5.

### Open questions for Cody
1. Sense choice for the target (Y) of a defined edge: SemCor first sense / gloss overlap / UsageStore.disambiguate?
2. Reading level per register (a narrative scale and a dissertation scale), or pooled?
3. Archaic/dialect/foreign tokens: tag as register/language instead of synset?
