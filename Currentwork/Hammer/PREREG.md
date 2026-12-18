# A model of HAMMER (arXiv:2509.25240), set beside the Hamiltonian of this project: pre-registration (2026-12-17, before the run)

Request (Cody): "build me a model of the one in the HAMMER paper if you can... then lay that side by side with my hamiltonian... and draw some conclusions."
HAMMER cannot be replicated (it needs LLM reinforcement learning on DeepScaleR). What can be built: (1) its ordering algorithm exactly as the paper states it, (2) a model of the MECHANISM
(early diversity helps an order-sensitive learner), (3) the checks of the paper's own worked examples, (4) a test of what its objective does to real sentences.

## A. The paper's worked examples (Example 3: the 5-sample similarity matrix; Example 5: prefix diversity)
* A1: brute force over all 120 orders. The paper says the path x2→x3→x5→x4→x1 has weight −0.5 and is the minimum. I EXPECT the printed path does not sum to −0.5 (the numbers −0.4, −0.8, 0.3, 0.4 are edges of a different path).
* A2: Algorithm 1 as printed starts w* = −∞ and keeps a path if w > w*, which selects the MOST similar path; Definition 3 minimises. I EXPECT the printed algorithm to return a path whose cumulative similarity is above the random-order average.

## B. η-GHS on random embeddings (n = 120, d = 16, 8 seeds)
Compare cumulative adjacent similarity: random order, η-GHS as defined (minimise), η-GHS as printed (maximise), η = 1 nearest-neighbour-of-least-similarity, exact optimum on n = 9.

## C. Mechanism model (NOT a replication): one pass of SGD on a K-cluster softmax problem, order varied
n = 600 samples, K = 6 clusters in d = 10 (embeddings are the features), 20 seeds; orders: random, HAMMER (min-similarity η-GHS), clustered (max similarity: all of a cluster together), easy-to-hard (by distance to the class mean).
Learners: SGD softmax regression (order-sensitive) and class-count naive Bayes (additive counts: the kind of learner the Monad's usage store and bigram are).
* C1: the count learner is exactly order-invariant (same test accuracy for every order).
* C2: clustered order is far worse than random for SGD early on.
* C3: HAMMER ≥ random for SGD in area under the accuracy curve, by a small margin at most (random order is already diverse). A null or a loss is a result.
* C4: HAMMER's prefix diversity (DCScore, p = 0.5) exceeds random's.

## D. Real language (Brown, content words, PPMI-SVD embeddings, 50 d, test files)
Adjacent cosine between consecutive content words in the ACTUAL order against 100 random permutations, the HAMMER (min) order and the max order of the same words.
* D1: HAMMER's min-similarity order is below the actual order (it is anti-language); the actual order is at or above random. If the actual order equals random, the objective says nothing about sentence order.

## Chase 1 (hypothesis written before the run; after seeing C)
In the first model HAMMER's order did WORSE than random for SGD (AUC −0.156, 0 of 20 seeds better) and its prefixes were LESS diverse than random's by DCScore.
Hypothesis: a minimum ADJACENT-similarity path is not a maximum-coverage prefix. With few clusters the least similar neighbour of cluster A is nearly always the same cluster B, and the least similar to B is A,
so the path alternates between two clusters and its prefixes cover few classes. Predictions: (a) HAMMER's first-50 prefix contains fewer distinct classes than a random first-50; (b) the effect shrinks as η
grows and as the number of clusters K grows; (c) removing the shared component of the embeddings (centring) changes the numbers but not the sign. If (a) fails, the explanation is wrong.

## Chase 2 (before the run): the regime the paper's mechanism is about
Class frequencies long-tailed (Zipf, exponent 1.2, K = 30, d = 30, n = 600), test set balanced over classes (so rare classes count). Random order misses rare classes early; a diversity-first order should cover more.
* E1: HAMMER's first-50 prefix covers more distinct classes than random's here. If it still covers fewer, the algorithm's adjacent-dissimilarity objective does not give coverage even where coverage is the point.
* E2: HAMMER beats random in AUC on the balanced test set. A tie or loss is a result.
Also compared: a coverage-first order (round-robin over clusters found by k-means on the embeddings): what "diversity first" would be if coverage were the aim.

## F. A dissipative stop signal (Cody, 2026-12-17: "a dissipative context mechanism that can be used to know when a sentence is finished")
Brown test sentences, content words only (NOUN, VERB, ADJ). Hazard h = P(sentence ends after this content word | it has not ended). Obligation proxy: o = 0 until a verb has been seen, then 1 while no noun has followed the verb, then 2 once a noun (or adjective) has followed it.
* F1: if the ending were a pure exponential decay of a context (constant hazard), h would be flat in position. I EXPECT it is not flat (short sentences are rarer than a geometric law gives).
* F2: if the ending is the discharge of an obligation, h(o = 2) > h(o = 1) > h(o = 0) at the same position. If the three are equal, the proxy carries no stop information and I say so.
