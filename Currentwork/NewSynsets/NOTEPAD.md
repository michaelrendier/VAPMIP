# NewSynsets NOTEPAD (newest first)

## 2026-12-02: which sentence-frame method? (frame_lab.py, out/frame_lab.json; Brown corpus, hand-tagged, independent of this repo; train/test split by document; monad3_c.bin untouched)
Cody's rules for this step: pathway words point into sub-domains of context ("is a" shrinks the neighbourhood); Tone, Tense, Conjugation, phonetics, semantics, usage, granularity = seven struts, ideally two orthogonal functions each; dynamic on-the-fly frames preferred, fixed ones to be tried too; Hands is updateable (the non-updateable setting was only to protect the first bins).
**EXP1, frames (short sentences, 4-8 symbols; learned = dissertation-like 243 held-out, fiction = narrative-like 640):**
| generator | coverage of real held-out sentences (learned / fiction) | every 3-class window attested in held-out text | next-class bits/symbol (learned / fiction) |
|---|---|---|---|
| FIXED: the 3 frames of ptol.c | 0.4 % / 0.8 % | 100 % | n/a |
| G0 chain on classes | 94 % / 89 % | 94 % / 92 % | 2.579 / 2.708 |
| G1 state = previous symbol, pathway words by identity | 88 % / 75 % | 95 % / 92 % | 2.493 / 2.601 |
| G2 last two symbols | 60 % / 40 % | 97 % / 94 % | 2.477 / 2.675 |
| G3 G1 + semantic field of last content word | 61 % / 45 % | 93 % / 91 % | 2.577 / 2.717 |
| null: random classes | - | 21 % / 21 % | - |
- Fixed frames are always well formed and match about 1 real short sentence in 150. Dynamic chains keep 91-97 % well-formed windows (null 21 %) and cover 40-94 %.
- Keeping the identity of the pathway word (G1) beats class-only (G0): -0.085 and -0.107 bits per symbol (3-4 %). Two-symbol state (G2) is the best-formed but coverage falls (sparse). Adding the content word's field to the frame state (G3) is WORSE than G1 at this corpus size (2.5 k states vs 225): the semantic domain does not belong in the frame model; it belongs in the word choice (EXP2).
- The first 'precision' measure (exact class-pattern attested) was abandoned: the held-out set has 231-600 distinct patterns, so any correct generator scores ~1 %. Kept in the notes as a failed measure; the trigram window measure replaced it.
- Recommendation from this test: dynamic generation, state = last pathway word (G1), falling back to class state (G0) when unseen; use G2 only where its state was seen. Keep the three fixed frames as a fallback for short answers and as a regression baseline.
**EXP2, do pathway words point into a semantic domain?** I(next content word's lexname ; connector | last content word's lexname): real 0.77 bits vs permutation null 0.49 (max 0.50); learned 0.83 vs 0.57; fiction 1.09 vs 0.87. Excess over null 0.22-0.27 bits. 'to' leads to verb fields (social, communication, cognition, motion). After is/was + a/an (415 cases): the next content word is an adjective 43 % of the time (all connectors: 16 %).
**EXP3, are the seven struts independent?** (7,000 Brown sentences; normalised mutual information, null ~0.001)
tense x conjugation 0.85 (one function, two readouts); phonetics x usage 0.21; phonetics x granularity 0.21 (shared syllable count: FK grade is built from syllables, so this one is by construction); usage x granularity 0.17; conjugation x usage 0.14; tense x usage 0.12; everything involving tone <= 0.02; semantics x anything <= 0.05.
- Tone and semantics are independent of the rest. Tense and conjugation are NOT two orthogonal functions: they are one rule-based strut. Phonetics and granularity overlap through syllables. Usage is only a genre proxy here.

## 2026-12-01 (later): exposure (dissertation) and usage (narrative) statistics (exposure_usage_stats.py, astro_exposure.py; out/exposure_usage.json)
Cody's definitions: dissertation weight = HOW MANY TIMES the word has been read/seen; narrative weight = HOW OFTEN the writer USES it. Also decided: pooled reading level; monad3_c.bin untouched (only the daemon); defined edges in, neighbourhood vectors out.
- **Exposure (dissertation sample, 1.20 M tokens, 102 docs):** 44,252 types; 17,368 seen once (39 %); 26,884 twice or more; 8,925 >=10; 1,463 >=100; 121 >=1,000; 10 >=10,000. Top 100 types = 43.6 % of tokens, top 1,000 = 69.7 %, top 10,000 = 93.7 %. Types in >=10 documents: 4,561.
- **No saturation:** types met after 10 k / 100 k / 1 M tokens read = 3,273 / 9,932 / 39,605 (10x the reading, ~4x the types). Stanford 38.4 k types, practical/DIY 12.5 k; hapax share 40 % in both.
- **Domain-owned words** (>=50 hits, zero hits in the other domain): 605 philosophy words (median seen 84), 77 practical words (median 89): philosophy, feminist, aristotle, metaphysics / tbsp, flour, dough, cinnamon. (First attempt, ">=90 % of hits in one domain", returned 'of' and 'that': it echoed domain size. Replaced.)
- **Usage (25 novels, 1.49 M tokens):** 39,852 types, 16,318 hapax; top 100 types = 52.2 % of tokens (vs 43.6 % dissertation: narrative piles on function words); only 124 types occur in all 25 novels; 20,700 types (52 %) occur in ONE novel but they are only 4.1 % of tokens (names, invented words).
- **Own writing (15 files, 29.6 k tokens, txt/rtf/odt):** 3,524 types, hapax 32 %, 98.6 % of own tokens are words the novels also use; 151 own types appear in neither sample (names, coinages, typos, markup residue: apos, arial). Rates per million vs novels: far less he 4,825 vs 16,502, his 2,767 vs 11,372, said 709 vs 4,425, eyes 540 vs 1,280; far more place/time/boat words (jib 1,552 vs 17, hospital 810 vs 7, pm, jul, norfolk, chesapeake). Words the novels never use: cody, lsd, entanglement, meningitis, hurricane, katrina, spirituality, parkour, tao.
- **Both axes together (9,453 words with >=20 hits):** 1,190 only in dissertation, 1,091 only in narrative; words seen 10-99 times in dissertation and never in narrative: 1,064 (reading vocabulary); words used 10-99 times in narrative and never read in dissertation: 969 (speaking vocabulary); 76 words are >=1,000 in both (the shared core).
- **Exposure does not predict reading grade:** Spearman rho = -0.046 (n=9,369 words >=20 hits) between log10 count and mean FK grade. Seen-often and hard-sentence are separate axes, so both belong in the store.
- **Within one research domain (astro_exposure.py, 8 usable BulletCluster PDFs, no dust set exists locally):** 6,150 tokens per paper (median); 144 types occur in every paper, 987 in half. 'lensing' 128 times in 7/8 papers (~16 per paper), 'galaxy' 29/paper, 'model' 36/paper; 'dust' 2 hits in 1 paper (not a dust corpus). Arithmetic only: a word at 16 per paper reaches a million sightings after ~62,500 papers; a domain core word at ~30/paper after ~33,000. 'Millions' is real only for the most frequent words; a specialist term's exposure is tens of thousands unless books, lectures and rereading count.
- **Gaps:** own writing is too small (29.6 k) for per-word usage rates (a third of its types are hapax); usage should be tallied per writer (Cody = writer 1, novels = other writers). No dust corpus locally.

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
