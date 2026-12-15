# PREREG: the tree of next symbols (written 2026-12-15, before the object was run)

Author's brief (Cody, 2026-12-15): constructor words tell the slots what to expect next; add "next expected word" frequencies "according to a frame of topic/subject"; the count of predictive steps needed to build a valid sentence is small; the sedenion window increments the slots; on each increment the object should hold the full tree of what it could be trying to say; the data changes with ingested usage and with prompt content; hold it in one Python object and test it.

## The object (`skeleton_tree.py`)
- **Symbols.** A closed-class word (the window's `CLOSED`: determiners, prepositions, conjunctions, auxiliaries, pronouns) is its own symbol; an open-class word is its part of speech: `NOUN VERB ADJ ADV NUM X`. Sentence boundaries `<S>` and `</S>`.
- **State** = the last two symbols. **Topic** = a key the caller supplies (here the Brown genre); the object stores counts per (state, topic) and per state.
- **Probability** = Witten-Bell back-off through (2 symbols, topic) -> (2 symbols) -> (1 symbol, topic) -> (1 symbol) -> unigram. It has no tuned parameter.
- **Next word** = counts of (slot symbol, previous word, topic) -> word, backing off to (slot, topic) -> (slot).
- **Ingestion** is additive counting (order does not matter); `save`/`load` are JSON; `merge` adds two objects.
- **`expand(prefix, depth, topic)`** returns the tree of continuations (top k at each node, with probabilities and the top words for open slots).
- **VerbNet layer** (`verbnet_tree()`): the prefix tree of the 44 skeletons of VerbNet 3.x with frame counts.

## Data and split
Brown corpus, universal tags (human-corrected), punctuation dropped, 15 genres. Sentences are split by index: the first half is ingested, the second half is held out. Evaluation sample: 8,000 held-out sentences drawn with a fixed seed (1).

## Hypotheses, baselines, and what counts as failure
- **H1** (constructor words predict the next slot): next-symbol top-1 accuracy of the full model, with the HISTORY symbols taken from gold tags, exceeds (a) the unigram baseline, (b) the one-symbol-state baseline and (c) a POS-tag-only bigram baseline (state = previous symbol's POS class, closed-class words NOT kept as themselves). Pass: the 95 % bootstrap interval (over sentences) of the difference to the best of the three baselines excludes 0.
- **H2** (topic frame helps): mean log-loss (bits) of the topic-conditioned model is below that of the same model without topic. Pass: the interval of the difference excludes 0.
- **H3** (usage changes the object): log-loss falls as more text is ingested (10 %, 25 %, 50 %, 100 % of the training half); and ingesting the same sentences in a shuffled sentence order gives identical counts (exact equality).
- **H4** (next word given topic): for open-class gold slots, the actual word is among the top 10 words of (slot, previous word, topic) more often than among the top 10 of (slot, previous word) with no topic. Pass: interval of the difference excludes 0.
- **H5** (realistic history): the same as H1, but the history symbols come from the word's own most frequent POS in the ingested half instead of gold tags (what the reader would have). Reported, with the drop from gold; no pass/fail threshold set.
- **Controls (must fail to help):** (C1) the model trained on sentences with the word order shuffled inside each sentence must lose to the real model on H1 (the order carries the signal); (C2) training with topic labels shuffled must give no log-loss gain over no topic.

## Not tested here
Whether the VerbNet skeletons cover the real post-verb continuations; a topic inferred from the prompt rather than given; the live window and the C twin; any claim of valid English.

## Failure is kept
Every result goes into `RESULTS.md` as found, including the hypotheses that fail.
