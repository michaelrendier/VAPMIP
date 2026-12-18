# TEST E: do the two verb contexts add (orthogonality), and the event shape in two forms (2026-12-18), committed BEFORE the run
Cody: WordNet and VerbNet have different jurisdictions and may be run orthogonally; the 87 shapes are few enough to try both the process-versus-state form and the full sequence; the statistical mechanisms are weights on a vocabulary, stacked.
Everything else as PREREG_D.md: same SemCor gold-sense INPUT, same VerbNet link, verbs only, same fold (%5==2), same tokens for every predictor. ESTIMATOR fixed here (not KT): PPM method C (Moffat 1990): P(y|c) = n(c,y)/(N_c+d_c) + d_c/(N_c+d_c) * P0(y), P0 = KT unigram with an escape for unseen next-tokens; an unseen context -> P0. Reason: TEST D showed the KT ruler charges dilution (chase_D.py); the change was made after D, before E.
## Predictors (next-token cost, bits; gain = bits(none) - bits(predictor); NULL = labels shuffled among all verb tokens, 50 shuffles)
none; lemma; WN19 (raw 19-vector); VNtop (top-level class set); VNps (the set, over the sense's classes incl. inherited frames, of each frame's process/state string, S for an e-variable subevent predicate and P for a diaeresis variable, in order); VNfull (the set of each frame's full sequence 'S|P' + '!' if negated + ':' + predicate name, in order).
STACK (the weights-on-a-vocabulary reading, no fitted weights): S(y) proportional to P_WN19(y|c1) * P_VNtop(y|c2) / P0(y), renormalised over the alphabet plus escape. Equal weights, nothing tuned.
## Hypotheses
E1 (the two add): STACK costs fewer bits than the better of WN19 and VNtop alone; paired bootstrap CI over test files (B = 1000, seed 20261218) excludes 0.
E2 (reported, no threshold): ratio r = gain(STACK) / (gain(WN19) + gain(VNtop)). r near 1 = orthogonal information, r near max(single)/(sum) = redundant.
E3: VNps and VNfull each beat their null p99. E4 (reported): which of VNps, VNfull, VNtop has the larger gain, with paired CIs.
Also reported: number of distinct values of each field on the linked verb synsets, and the number of contexts seen in train.
A predictor that does not beat its null is a result.
## NOT TESTED
the resolver; adjectives, adverbs, nouns here; the e/ë event variable beyond S/P; any use of the roles' selectional restrictions.
