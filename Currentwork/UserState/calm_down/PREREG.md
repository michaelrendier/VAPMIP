# "Calming down" (the action) against "calming" (the feeling): PREREG (written 2026-12-13; committed BEFORE any GoEmotions text is read by this test)

**Cody (2026-12-13):** "calming is a multifaceted word. I am focused on 'calming down' rather than 'calming'… use the WordNet context of that word as a beginning of the map… calming is a feeling; 'calming down' is an action."
The axis-list test of 2026-12-12 (`../axis_test/`) asked about "needs calming" with a gold set I assigned (anger, annoyance, disgust, fear, nervousness). This test replaces that framing.

**Stage A (done, WordNet only, committed with this file):** `calm_down_map.py` → `calm_down_map_output.md`; `calm_down_lexicons.py` → `calm_down_lexicons.json`, `.md`. What it found, as inputs to this registration:
* WordNet's three verb senses of "calm down": `calm.v.03` (become calm, especially after a state of agitation; cool off, chill out, simmer down, settle down, cool it: **the USER's action**), `calm.v.01` (make calm; hypernym `comfort.v.01`, troponyms `reassure`, `pacify`, `compose`, `lull`; antonym `agitate.v.02`: **the RESPONSE's action**), `lull.v.02`. The feeling is `composure.n.01` / `calm.s.01`; the NOUN "calming" is `appeasement.n.01` (the act of appeasing; `pacification`, `placation`, `social_control`).
* The radius-1 lemma sets overlap little (Jaccard RESP–USER 0.12, USER–FEEL 0.20, FEEL–RESP 0.16, and the noun "calming" **0.00** with all others).
* The agitation side (`agitate.v.02`, `discomposure.n.02`, `agitation.n.01/.03`) is **arousal, not negativity**: its neighbours include `arousal`, `excitation`, `hype_up`, `electrify`, `turn-on`; of the 27 GoEmotions labels only `excitement` is one hop from it.
* **A design that FAILED, kept as data:** deriving the gold labels from WordNet path distance (label → agitation seeds against → composure seeds). 25 of 27 labels are nearer to the agitation seeds and 2 tie; none is nearer to composure. Path distance at 2–3 hops is hub effect (consistent with basin_rain 2026-12-11: WordNet closeness carries signal to about one hop). So the map supplies WORDS and relations, not label distances.

**Frozen lexicons** (`calm_down_lexicons.json`; a lemma is kept when its WordNet sense frequency inside the map is ≥ 0.5 of its total: the majority-sense convention, assigned, not tuned):
* **G_user** (the user's action, phrasal verbs): calm down, cool off, chill out, simmer down, cool it, hush up.
* **G_resp** (the response's action, lemmas from the VERB synsets of the RESP map other than `agitate.v.02`, kept): the kept lemmas of `calm.v.01`, `comfort.v.01`, `compose.v.05`, `lull.v.01`, `pacify.v.01`, `reassure.v.01`.
* **G_feel** (the feeling, lemmas from the noun/adjective synsets of the FEEL map, kept, excluding the phrasal verbs and the tranquilize forms).
* **G_noun** (the noun "calming"): the kept lemmas of the NOUN map (appeasement, calming, mollification, pacification, placation, propitiation, social control).
* **S** (the agitation meter): the kept lemmas of the SRC map **minus** every lemma kept in the USER, RESP or FEEL maps (so that calm words do not sit inside the agitation meter).
Matching: lowercase tokens, lemmatised with WordNet `morphy` (verb, noun, adjective, adverb in that order, as in `axis_lists_test.py`); phrases match consecutive lemmas.

## Data
The 58,011 GoEmotions comments of `axis_test` (human labels are the ANSWER KEY ONLY; a label counts for a comment when ≥ 2 raters gave it). Signed axis scores exactly as `axis_lists_test.py` (CORT, NE, DA, 5HT, ACh, CB, GABA, GLU, OXT, ORX; z over all comments; "signed" = the pole, not the distance). Gold sets, **assigned** (not derived: the derivation failed): **NC** = anger, annoyance, disgust, fear, nervousness (the 12-12 set); **AR** = NC + excitement (the one label WordNet puts one hop from agitation); **PLAY** = amusement; **NEU** = neutral only; **POS** = admiration, approval, gratitude, joy, love, optimism, pride, relief, caring. A group needs **n ≥ 20** comments to be evaluated; below that it is reported as "not evaluable".

## T1: what the action looks like in language (lift of a label among comments containing a group, against its base rate; 95 % bootstrap over comments, 200 resamples)
* **P1.** Comments with **G_user** over-represent anger or annoyance: lift > 1, the range excluding 1. *If false:* the phrase is not mostly used by or toward agitated speakers in this corpus.
* **P2.** Comments with **G_resp** over-represent caring, gratitude or approval: lift > 1, the range excluding 1. *If false:* the response-action words are not mostly used warmly.
* **P3.** The anger-or-annoyance lift of **G_user** exceeds that of **G_feel** (paired bootstrap difference, range excluding 0). *If false:* the action and the feeling are not distinguishable in how they are used here.
* **Descriptive:** the label lifts of **G_noun**; mean signed axis z (all ten) for G_user, G_resp, G_feel, G_noun and the rest.

## T2: does the WordNet-seeded agitation meter S detect who needs to calm down?
* AUC of S (count of matches per comment) for NC, AR, each against all other comments, against PLAY, and against NEU; the signed axes on the same sets (CORT high, 5HT low, NE high); paired bootstrap differences of S against the best signed axis on each set. No direction registered: a gap counts only if its paired range excludes 0.
* **P4.** S and the signed CORT meter are not the same measurement: |Spearman ρ| < 0.5 (two independently built meters). *If false:* the WordNet map adds nothing the lexicon meters did not already hold.
* **P5.** On NC against PLAY (amusement), S is above chance (AUC 0.5; range excluding 0.5). *If false:* the WordNet agitation vocabulary cannot tell agitation from harmless play either (as the unsigned distance could not).

**Known limits, stated before the run.** Lemma matching is not sense disambiguation (a majority-sense convention only); GoEmotions comments carry no parent text, so a comment that says "calm down" cannot be paired with the speaker it was said to; the gold sets are assigned; the corpus is Reddit. Nothing here picks words.
