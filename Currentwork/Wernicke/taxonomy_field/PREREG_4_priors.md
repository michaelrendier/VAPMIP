# taxonomy_field, test 4, stage 1: which structural prior predicts a basin's usage shares? (PREREG written 2026-12-13, committed BEFORE the run)

**Cody's order (2026-12-13):** subtree size first, then the 19D WordNet subtree size, then the uniform tests. This file registers STAGE 1 (subtree size; the uniform prior is its comparator and is reported in every stage). Stage 2 (the 19D subtree size) waits for Cody to say what it means (see the last section).

**The object.** At a WordNet noun node p, the outcomes are {p itself} ∪ hyponyms(p) (n = k+1). A basin's usage puts a share on each outcome: the share of tokens whose synset lies in that child's subtree (p's own direct tokens are the "self" outcome).
**A prior** π is a probability vector over the same outcomes that uses the STRUCTURE only. **Uniform:** π(c) = 1/n. **Subtree size:** π(c) ∝ size(c), size(c) = 1 + the number of distinct descendants of c through hyponyms and instance hyponyms; size(self) = 1.

**The score** (no smoothing, no coverage selection: a prior gives every outcome a probability, so every test token counts): for a set of nodes, **CE(π) = −Σ_p Σ_c n_test(p,c) log₂ π_p(c) / Σ_p Σ_c n_test(p,c)**, bits per test token placed at those nodes. Δ = CE(uniform) − CE(subtree): bits the subtree-size prior saves. 95 % range by bootstrap over nodes (300 resamples).

**Data and split.** The four corpora of Wernicke/word_paths (horror, fantasy, kids, SEP), tagged as in typical_steps (NLTK averaged perceptron; NOUN tokens only). **Train = the even-indexed texts, test = the odd-indexed texts** of each corpus (the counts that define a node's usage come from the test texts only; the priors use WordNet alone, so nothing is trained: the "train" half is used only to pick which nodes to score, below).
**Nodes scored:** nodes with at least 1 hyponym and at least 10 test tokens in their subtree AND at least 10 train tokens (so a node is one that the basin really visits; the thresholds are ASSIGNED counts, reported, not tuned). Also reported by test-mass decade.

**Two ways of counting tokens onto synsets (both registered, both reported; neither is a sense disambiguation):**
- **M (monosemous only):** only tokens whose lemma has EXACTLY ONE noun synset are counted (no sense is chosen because none is ambiguous). Biased toward specific, rarer words; the share of noun tokens kept is reported.
- **E (equal split):** a token's count is split equally over its noun synsets (Phase 48, Listing 1). Leaks mass to unintended senses.

**Hypotheses and what the computation returns if each is FALSE.**
- **H1 (Cody's expectation: a bigger subtree takes more usage).** Δ > 0 (the subtree-size prior beats uniform), with the bootstrap range excluding 0, in ≥ 3 of 4 corpora, under M AND under E. *If false:* the range includes 0 or Δ ≤ 0: the number of things below a child does not predict its share of usage better than treating the children as equal.
- **H2 (descriptive, no direction registered).** Δ by test-mass decade, and Δ under M against Δ under E: does the answer survive removing the ambiguous words?
- **Sanity (must pass first):** Σ π = 1 at every node; the score of the uniform prior equals the mean of log₂ n over test tokens (the arithmetic identity); on a synthetic basin whose shares are drawn FROM the subtree prior, Δ > 0 by construction, and drawn from uniform, Δ < 0 (the scorer can tell them apart).

**Known limits, stated before the run.** Tagger errors; monosemous words are rare and specific (a granularity selection that is itself a finding); instance hyponyms are included in size() but not as outcomes. This is one family of priors, measured on four corpora.
**Not done here (Stage 2, waits for Cody):** the "19D WordNet subtree size". Candidate readings, to be chosen by Cody: (a) per relation channel r of the 19, the size of the subtree reached by following r downward (a 19-vector per node, giving 19 priors); (b) the node's own 19D relation-count weight (the `lc` of the shipped `gamma_radial`) summed over its descendants; (c) the size of the set reachable by all 19 relations within a stated radius (this explodes: three hops is a third of WordNet, basin_rain 2026-12-11).
