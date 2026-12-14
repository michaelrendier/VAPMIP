## Phase 48: Sense and Semantic Disambiguation — the Path So Far (2026-12-13)

*Claude Sonnet 5.5, at Cody's direction: write down the sense-disambiguation work as it was travelled, in order, with what each attempt returned, and record the distinction he drew on 2026-12-13 between sense disambiguation and semantic disambiguation. Labels: ESTABLISHED (cited), OURS, THEORETICAL, OPEN; the suffix `:CALCULATED` marks a number a script of ours printed. Nothing on this page is a fix: it is the record of why one is wanted.*

---

### The phase

Every count the Monad keeps about usage lands on a *word*, and every structure it keeps about meaning lives on a *synset*. Between the two is a choice: which synset did this token mean? Five times since 2026-10-13 that choice has been made some way and measured. This page lists them in order, shows the one counting rule that makes no choice at all (Listing 1), and records what Cody asked for next.

**The distinction (Cody, 2026-12-13).** *Sense* disambiguation picks one synset for one token. *Semantic* disambiguation is different: the convergence and the gradient the Monad follows must be based in **semantic neighbourhoods**, and those neighbourhoods must be based on the **statistical variation recorded from the ingested corpus**, counting **both kinds of exposure: reading and usage**. A neighbourhood is not a WordNet distance and not a single sense pick. (Cody's design of 2026-12-11, design only and not built: the read-count stays with the synsets, and the use-count rides on the word's prime as a decimal, kept both as a lifetime total and as a per-response counter.)

---

### The path, in order

| # | date | attempt | what it returned | where |
|---|------|---------|------------------|-------|
| 1 | 2026-10-13 | An extended-Lesk of our own: the gloss of a sense plus the glosses of its related synsets, against the glosses of the context words' senses; tagger trained offline on UD English-EWT (UPOS 0.9389 on its test set; 0.8729 with the unigram+bigram backoff). Four illustrative prompts. | `bank`, `plant` (power), `first reactor`, `neutron`, `fission` right. **Failed** on "neutron generation in different reactor types": `reactor` → `reactor.n.01` (electrical), `generation` → `coevals.n.01`; wanted `nuclear_reactor.n.01` and `generation.n.06`. Six words give almost no gloss overlap, and the topical tie is not in the glosses either. The tagger called "produces" a noun. :CALCULATED | `ContextPlease/claude/scratchpad/2026-10-13_nltk_extraction_pipeline/` |
| 1b | 2026-10-13 | Same pipeline plus a **topic bag**: a search-engine overview of "neutron generation" ingested (links stripped) into a 114-lemma bag; sense score = overlap of the sense's bag with the topic bag. | `reactor` → `nuclear_reactor.n.01` (21 against 2), `generation` → `generation.n.06` (3 against 2: a thin margin), `neutron` right. **Wrong:** `type` → `type.n.06` (a printing block; 2 against 1 is noise). Generic words need a margin rule or a most-frequent-sense fallback. :CALCULATED | same directory, `topic_bag.py` |
| 2 | 2026-10-13 | Lesk (ESTABLISHED: NLTK's `lesk`) against most-frequent-sense against **personalised PageRank** (ESTABLISHED method, our graph: the 19 `RELATION_METHODS`, undirected) on seven hand-picked sentences. | Each method got **2 of 7**. The graph has 117,659 synsets and 285,946 directed edges, builds in 13.9 s and answers in about 50–80 ms a query. Reading: taxonomy-only edges lack the topical tie (neutron – reactor – generation); an associative or gloss edge family is needed. The sentences are a sketch, not a benchmark. :CALCULATED | `scratchpad/2026-10-13_wsd_lesk_vs_ppr/` (`wsd.py`, `output.txt`) |
| 3 | 2026-10-17 | The **straight ruleset** (Cody: no training, deterministic): regex tokenizer, closed-class tables, WordNet 3.0 lookups, ordered disambiguation rules; the same input always gives the same output. It also reports a **granularity indicator**: WordNet depth, sense count and hyponym count, with the share of technical or unknown words. | Built and run on Cody's own prompts; failures are used to fix, not to disqualify. | `VAPMIP/Currentwork/Wernicke/extractor/` (`extract_v0.py`, `README.md`) |
| 4 | 2026-12-11 | **Basin "rain"**: gathering a basin's answer words by WordNet radius **without** sense disambiguation. | One hop is about 3,900 lemmas, two hops about 14,900, three hops about 34,000 (a third of WordNet). Closeness beats band-matched random only near (×2.03 at hop 0, ×1.48 at hop 1, ×0.97 at hop 2, ×0.64 at hop 3); a same-size top-frequency list beats WordNet closeness (×3.46 against ×2.44 at 300 words). :CALCULATED | `VAPMIP/Currentwork/Wernicke/basin_rain/RESULTS_2026-12-11.md` |
| 5 | 2026-12-12 | **Tone** against VADER and SentiWordNet. | Agreement 94–96 % for fear, sadness, love, rage. The anomalies chased to their source were polysemy with no disambiguation: `love`, `respect`, `heart` read anger as joy; `scene` and `fit` read joy as anger (WordNet's emotional-outburst senses). :CALCULATED | `VAPMIP/Currentwork/Wernicke/tone/RESULTS_2026-12-12.md` |
| 6 | 2026-12-13 | **No choice at all**: split a word's count equally over its noun synsets and add each share to the synset and its ancestors (Listing 1), to measure usage at WordNet nodes per basin. | Works as a count; cannot tell the senses apart, as the transcript below shows. The measurements it supported are exploratory, and say so. :CALCULATED | `VAPMIP/Currentwork/Wernicke/taxonomy_field/` (`equal_split.py`, `explore.py`, `explore_output.md`) |

---

### Listing 1 — counting without a sense choice (OURS)

Extracted verbatim from `VAPMIP/Currentwork/Wernicke/taxonomy_field/equal_split.py` (docstring removed); `tests/test_phase48_listing.py` re-extracts it, compares it with this page, and runs it cold.

```python
import collections
from nltk.corpus import wordnet as wn


def equal_split(nouns):
    direct, cum = collections.Counter(), collections.Counter()
    for word in nouns:
        lemma = wn.morphy(word, "n")
        synsets = wn.synsets(lemma, "n") if lemma else []
        for s in synsets:
            share = 1 / len(synsets)
            direct[s] += share
            for a in {s} | set(s.closure(lambda x: x.hypernyms() + x.instance_hypernyms())):
                cum[a] += share
    return direct, cum
```

Literal session (Convention D; `VAPMIP/.venv/bin/python`, WordNet 3.0 through NLTK; twelve tokens of the word `field`):

```text
>>> direct, cum = equal_split(["field"] * 12)
>>> len(wn.synsets("field", "n"))
17
>>> tract = wn.synset("tract.n.01")
>>> round(cum[tract], 3)
2.118
>>> for c in sorted(tract.hyponyms(), key=lambda s: -cum[s])[:3]:
...     print("%-22s %.3f" % (c.name(), cum[c]))
playing_field.n.02     0.706
battlefield.n.01       0.706
field.n.01             0.706
```

The word has 17 noun senses, so each gets 1/17. Three of them sit under `tract.n.01`, which collects 3 × 12/17 = 2.118; the sense meant (`field.n.01`, land cleared of trees) gets exactly what the battlefield and the playing field get. Under this rule a basin's usage at a node is smeared over every sense of every word in it. That is the limit the exploratory numbers in `explore_output.md` carry (its "examples" section shows `right_field` and `public_square` among the children of `tract`).

---

### What the path shows

* No method tried so far chose senses well on short prompts: 2 of 7 each (entry 2); right on four short prompts and wrong on the one with the least context (entry 1); right once a topic bag supplied context, wrong where the word is generic (entry 1b).
* The context that fixed the failures was **not in WordNet**: the neutron – reactor – generation tie came from ingested text, never from glosses or edges (entries 1, 1b, 2).
* Without a sense choice, WordNet neighbourhoods are too wide to be a neighbourhood (entry 4) and polysemy leaks into every measure built on words (entries 5, 6).
* A frequency list beat WordNet closeness at gathering a basin's words (entry 4): usage carries information the graph does not.

Taken with the distinction above, the record asks for the neighbourhood to be built from the corpus first and for a sense to be read from it afterwards, not the other way round.

---

### What is wanted and not built (THEORETICAL)

```text
semantic_neighbourhood(synset s, basin b)                 THEORETICAL, nothing here runs
  inputs   reading_count_b(t)   per synset t     (the read-count, kept with the synsets)
           usage_count_b(t)     per synset t     (the use-count, a decimal on the prime)
           window statistics    from the ingested text (the A-matrix couplings that `monad_learn_ex` in `PtolC/monad.c` already accumulates)
  output   N_b(s): the synsets whose recorded association with s, in basin b, exceeds what
           chance gives at the same counts (a null of the same mass: a comparison scored only on
           steps whose exact context was read favours sparse contexts; `Currentwork/Wernicke/typical_steps/RESULTS_3.md`)
  property both exposures are kept separate (read, used), so the gap between them is a quantity
  property a new synset or a new count changes N_b(s) by an update, not a rebuild
  open     how a token's sense is then read from N_b; what is a basin (topic x register);
           what is counted (word, slot or neighbourhood)
```

---

### Pointers

Entries 1–1b: `ContextPlease/claude/scratchpad/2026-10-13_nltk_extraction_pipeline/` (`README.md`, `extract.py`, `topic_bag.py`, `tagger_train.py`). Entry 2: `ContextPlease/claude/scratchpad/2026-10-13_wsd_lesk_vs_ppr/` (`wsd.py`, `output.txt`; it ran in `PtolemyDesktop/.venv`). Entry 3: `VAPMIP/Currentwork/Wernicke/extractor/`. Entry 4: `.../basin_rain/RESULTS_2026-12-11.md`. Entry 5: `.../tone/RESULTS_2026-12-12.md`. Entry 6 and Listing 1: `.../taxonomy_field/`. Related pages: Phase 31 (WordNet box kites), Phase 43 (semantic orbweaver pathway construction), Phase 44 (the usage channel), `Live-Vocabulary.md`, `Scaled-Kite-English-Thought-Center-Context.md`. Cited, not fetched: M. Lesk (1986), "Automatic sense disambiguation using machine readable dictionaries" (SIGDOC); P. Resnik (1995), information content over a taxonomy (IJCAI); L. Page, S. Brin et al. (1999), PageRank (personalised: Haveliwala 2002). The Literature Download Protocol has not been run for these; they are named from the author's and the assistant's knowledge and are to be fetched and title-page checked before any paper cites them.

---

### Addendum, same day (Cody, 2026-12-13, later): what "sense" is in the Window, and that this phase is not finished

The entries above are the **word-sense** attempts (which synset did this token mean); they are the prehistory and stay as recorded. Cody's use of the word for the Monad is different. Inside the Sedenion Window, on the user state, **sense disambiguation selects a basin value for a rough emotional granularity, not a semantic one**; the prompt's own basin of language is used to scale that rough emotional granularity, so that a mindset that is not learning can be brought gently back toward the ideal learning state. That step does not exist yet (the Window page: "no step yet checks a sentence for sense"; the C side reads the first synset), so **this phase is open**. The semantic side, which Cody asked to develop first, is Phase 49.

---

### Addendum, same day (Cody, 2026-12-13, later): "calming down" is an action, "calming" is a feeling — the retest (entry 7)

Cody's correction of the target: the 12-12 axis test asked about "needs calming" with a gold set I had assigned. His focus is **"calming down", the action**; "calming" is a feeling. The retest takes WordNet's context of the word as the beginning of the map (`Currentwork/UserState/calm_down/`: `calm_down_map.py`, `calm_down_lexicons.py`, `PREREG.md` `bfb406d` committed before any GoEmotions text was read, `calm_down_test.py`, `RESULTS.md`, `exposure_neighbourhood.py`).

* **WordNet separates them.** "Calm down" has three verb senses: `calm.v.03` (become calm, especially after agitation: cool off, chill out, simmer down, settle down, cool it: **the user's action**), `calm.v.01` (make calm; hypernym `comfort.v.01`, troponyms `reassure`, `pacify`, `compose`, `lull`; antonym `agitate.v.02`: **the response's action**) and `lull.v.02`. The feeling is `composure.n.01` / `calm.s.01`, reached from `calm.v.03` by derivation; the noun "calming" is `appeasement.n.01` (the act of appeasing, with `pacification`, `placation`, `social_control`). Radius-1 lemma overlap (Jaccard): response–user 0.12, user–feeling 0.20, feeling–response 0.16, **the noun "calming" 0.00 with all of them**. :CALCULATED
* **The agitation side is arousal, not negativity.** `agitate.v.02` neighbours `arousal`, `excitation`, `hype_up`, `electrify`, `turn-on`; of the 27 GoEmotions labels only `excitement` is one hop from the agitation seeds.
* **A design that failed, kept.** Deriving the gold labels from WordNet path distance (nearer the agitation seeds or nearer composure): 25 of 27 labels are nearer agitation, 2 tie, none is nearer composure; at 2–3 hops it is hub effect (as in entry 4). The map supplies words and relations, not label distances.
* **Registered results** (58,011 GoEmotions comments; human labels are the answer key only). The lexicons, frozen from the map by WordNet's own sense counts (a lemma is kept when at least half of its sense frequency lies inside the map), occur **rarely**: the user-action phrases in 50 comments, the response-action verbs in 29, the feeling words in 71, the noun "calming" in 2. **P1, P2, P3 fail** as registered with wide ranges (anger-or-annoyance lift of the user action 1.23 [0.25, 2.23]; warm-label lift of the response action 1.46 [0.49, 2.43]; action minus feeling +0.015 [−0.081, +0.115]): not supported, and not refuted at these sizes. The WordNet agitation meter fires in **10** comments: **AUC 0.500 on every set; P5 fails; P4 holds only vacuously** (ρ = −0.001 because the meter is almost always zero). :CALCULATED
* **The signed axes behave as on 12-12.** CORT high 0.70–0.73 and 5HT low 0.70–0.71 on needs-calming sets, **0.73 and 0.71 against harmless play**; adding `excitement` to the gold (the arousal reading of WordNet's agitation) lowers them by about 0.03; **NE high (the arousal meter: exclamation marks and capitals) is at chance, 0.48–0.52, on every set**. No current meter measures arousal as WordNet's "agitation" describes it.
* **The exposure side.** In the read text the action is rare: 5, 8 and 5 occurrences of calm down / cool off / chill out / simmer down in the three novel corpora (about 500,000 tokens each), 1 in the encyclopedia: too few to list a neighbourhood. The WordNet map of the word and the exposures of the word do not meet; whatever builds the domain has to start from the domain's own words (the state's vocabulary), not from the word "calm down".
* **Exploratory, not registered:** comments with the action or the feeling words carry a high `caring` lift (×7.6 and ×7.1, from 9 and 12 comments) and no anger lift.

---

### Addendum, same day (Cody, 2026-12-13, later still): "calming down" is de-escalation (entry 8)

Cody's clarification of entry 7: "calming down" was chosen to **disambiguate "calming" from calming harmless play**; **"calming down" is de-escalation.** The 12-12 axis test had shown why the word was needed: an unsigned distance from the norm could not tell harmless play (amusement) from threat (0.488, chance). **Entry 7 stands as recorded, but it seeded WordNet at `calm.v.01` / `calm.v.03` ("calm down"), not at de-escalation; its null results are about that seed and say nothing yet about de-escalation.**

* **WordNet's own map of the action.** `de-escalate.v.02`: "reduce the level or intensity or size or scope of" (lemmas de-escalate, weaken, step_down; hypernym `decrease.v.02`; **antonym `escalate.v.01`**: "increase in extent or intensity", lemmas escalate, intensify, step_up; hypernym `increase.v.02`). `de-escalate.v.01` is the intransitive "diminish in size, scope, or intensity"; `escalation.n.01` is an economic sense. None of these is linked to the `calm.v.*` synsets. In WordNet's terms de-escalation is **a decrease of intensity, a rate of change, not a feeling and not a state.** :CALCULATED (`wn.synsets('de-escalate')`, `('escalate')`, `('escalation')`, 2026-12-13)
* **What follows for the test.** A state meter (CORT high, 5HT low: 0.70–0.73, and 0.73 against harmless play) says that a comment is escalated. De-escalation needs a **direction over turns**: intensity falling, and only where there is escalation to fall from (threat, not play). That cannot be read from one labelled comment.
* **The data here cannot show a trajectory.** GoEmotions holds 58,011 comments in 44,897 threads; **7,383 threads have 2 or more comments in the data, 2,551 have 3 or more, 667 have 5 or more**, the comments are a sample and not consecutive turns, and **only 703 comment rows have their parent comment in the data**. :CALCULATED
* **No intensity scale is held locally.** The local lexicons are NRC EmoLex (binary word–emotion associations), VADER (valence magnitude, −4 to +4) and SentiWordNet (positive and negative scores per synset); none scores a word's arousal or the intensity of an emotion. De-escalation as a path of falling intensity needs such a scale.
* **Where the mechanism already is.** The Window's Persuader (Phase 44; `Sedenion-Window.md`) meets the heard tone one level below its strength and steps one level per word to the target: the marker run in that page (NE 4, 3, 2, 1, then GABA) is a falling ramp, i.e. de-escalation in WordNet's sense. What is missing is which words realise each level.

---

### Addendum, same day (Cody, 2026-12-13, later still): the intensity lexicons and the conversation data, fetched; what they hold (entry 9)

Cody's answers: fetch the intensity lexicons; use **Conversations Gone Awry** as the turn-structured data. The purpose, in his words: to **determine whether de-escalation is necessary**, or, in a different scenario (a user who seems to be in the throes of imposter syndrome), to switch to **"escalation" techniques**, positive reinforcement that builds the user up to their own best levels; the emotional type of semantic domain is not needed yet, but it will limit the possible trees by sectioning the first standard deviation into its emotional facets. Fetched under the Literature Download Protocol (`ContextPlease/claude/references/INDEX.md`; data local only, outside every repo).

* **NRC Emotion Intensity Lexicon v1 (March 2020):** 9,829 word–emotion intensities between 0 and 1 for eight emotions (anger 1,481; anticipation 862; disgust 1,092; fear 1,763; joy 1,264; sadness 1,294; surprise 583; trust 1,490), from `outraged` 0.964 on anger downward. **NRC VAD Lexicon v2.1 (March 2025):** 54,801 terms scored for valence, arousal and dominance (values from −1 to 1). Terms: non-commercial research and education, cite, credit, **no redistribution**. :CALCULATED (file inspection)
* **Conversations Gone Awry, Wikipedia version (ConvoKit corpus v6):** 4,188 talk-page conversations, **2,094 that end in a personal attack and 2,094 that do not**, 30,021 comments, 3 to 20 turns (mean 7.2); the annotated attack is the last comment in 2,088 of the 2,094 derailing conversations. :CALCULATED
* **The continuous toxicity score (Perspective API, per the paper) exists for only part of it:** 5,340 of the 26,188 non-header comments, in 1,168 conversations (584 derailing, 584 civil: the 2018 annotation set). In those, mean toxicity counted back from the end is **0.703 on the final comment of a derailing conversation, against 0.110–0.131 on the four before it and 0.087–0.090 at every position of a civil one.** The attack arrives as a jump, not a ramp. :CALCULATED
* **What the paper reports for predicting a derailment from the first exchange alone** (balanced, Table 3 of Zhang et al. 2018): bag of words 56.7 %, sentiment lexicon 55.4 %, politeness strategies (38 features) 60.5 %, prompt types (12) 59.2 %, pragmatic features together 61.6 %, trained toxicity 60.5 %, toxicity plus pragmatic 64.9 %, **humans 72.0 %**. A word-affect lexicon is near chance for early warning there, as an unsigned distance was at chance for play against threat (0.488) on 12-12.

