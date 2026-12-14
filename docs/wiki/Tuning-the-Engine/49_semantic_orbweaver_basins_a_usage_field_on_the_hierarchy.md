## Phase 49: Semantic Orbweaver Basins — a Usage Field on the Hierarchy (2026-12-13)

*Claude Sonnet 5.5, at Cody's direction: develop the semantic side first (Phase 48, sense disambiguation, is not finished and is the emotional side). Labels as in Phase 48: ESTABLISHED (cited), OURS, THEORETICAL, OPEN; the suffix `:CALCULATED` marks a number a script of ours printed. Every script named here is in `Currentwork/Wernicke/` and was run on 2026-12-13; exploratory runs say so, and every test that was meant to decide something was registered (a `PREREG` file) before it ran.*

---

### The phase

The paper's two windspeeds (`ScalarContextPropagation` §9.1) are the **Gamma-Radial Windspeed**, shipped, scalar, computed from a word's address alone, and the **A-Matrix Basin Windspeed**, live, corpus-dependent, reserved for sentence construction. The second slot is empty: the code holds a static associator defect, not the live drift the paper defines (Primer 2026-12-10). This phase is the work toward filling it: a usage field on the WordNet hierarchy, updated as counts arrive, that sits beside the 19D context.

**What Cody asked (2026-12-13).** Refine the metric before any word is picked. A hypercomplex field, by the nature of the hypercomplex construction of context, added to the Scalar Context Propagation boxkite beside the 19D WordNet context, updated as synsets change. The connection wanted: the gradients in the basins, the vocabulary's granularity, and usage. It all has to happen inside the Sedenion Window of the Monad (the Scaled Mind's Eye Orbweaver boxkite and `ptol.c`) on the user state. The convergence and gradient are to rest on **semantic neighbourhoods built from the statistical variation recorded from the ingested corpus, counting both kinds of exposure, reading and usage**. The final goal: scaling a prompt into a response is the one build left.

**Three things Cody stated that this page keeps in his words, not in mine.** (1) The pencil's stations are an anchoring object in the Gamma-Radial Windspeed for hashing purposes: that is the hypercomplex nature of the pencil, "multiple pathways from 1". They are not the values of the usage field. (2) The 7 struts are a different object, assumed able to identify both the 7 neurotransmitters and the 7 silks; the Neurochemical Recipe Book already holds a working assignment (below). (3) The ½ and the π/2 around the hashing, and the absolute value in ζ, are his reading of the Riemann work; this page records what was tested and what was not.

---

### The path, in order

| # | date | what | what it returned | where |
|---|------|------|------------------|-------|
| 1 | 2026-12-10 | Basin statistics on Brown and the Stanford Encyclopedia of Philosophy (SEP; counts kept local). | Large basins are near-normal on **log** frequency: 61 / 97 / 99.8 % of tokens within 1 / 2 / 3 SD; register is carried by function words and slots, not rare words; a basin's mean and SD settle by about 300 SEP entries. Open: the definition of a basin (topic × register), and what is counted (word, slot, neighbourhood). :CALCULATED | `ContextPlease/claude/hist_prime/RiemannHypothesisProof/PRIMER_2026-12-10_BASINS_DSTAR_CLEANHOUSE_CREDSCAN.md`; scripts in `ContextPlease/claude/scratchpad/2026-12-10_basin_stats/` |
| 2 | 2026-12-11 | Basin "rain": gathering a basin's words by WordNet radius (Phase 48, entry 4). | Usage band (token-weighted log₁₀ frequency, 60 SEP entries): 67.4 / 95.7 / 99.0 % within 1 / 2 / 3 SD. A same-size top-frequency list beats WordNet closeness. :CALCULATED | `Wernicke/basin_rain/RESULTS_2026-12-11.md` |
| 3 | 2026-12-13 | **The step ruler.** Three rulers for "a step" (surprisal; surprisal normalised by quantile; Fisher–Rao distance between successor distributions), each with and without Locally Typical Sampling (Meister et al., TACL 2023), then on word classes, then with the connecting words kept. Three rounds, each preregistered. | The raw ±1 SD band on surprisal covers 55 %, not 68 %, of held-out steps; the quantile-normalised band is nearer (57–63 %). Locally typical sampling did not beat plain sampling as registered. A first-order chain over word classes reproduces real step statistics near the noise floor (KS 0.009–0.011 against floors of 0.005–0.008). **A comparison scored only on steps whose exact context was read favours sparse contexts**: a context of pure noise "earns" about 1.3 bits at 24 % coverage; judge sparse contexts by their excess over that curve. :CALCULATED | `Wernicke/typical_steps/` (`RESULTS.md`, `RESULTS_2.md`, `RESULTS_3.md`) |
| 4 | 2026-12-13 | **Usage shares at WordNet nodes** (exploratory, nothing registered): the share of a basin's noun tokens on each child of a node, against the structure's own uniform split; the Fisher–Rao angle between two basins' shares at the same node, against a split-half noise floor. | Between SEP and the three fiction basins the angle is about 1.0 against floors of 0.4–0.56 (74–90 % of nodes above both floors); between horror, fantasy and kids it is near the floor (31–60 %). The same children carry different shares: at `skilled_worker.n.01` the fiction basins put 33–53 % on `serviceman`, SEP puts 82 % on `official`. Counting splits a word's count equally over its senses (Phase 48, Listing 1), so senses leak. :CALCULATED | `Wernicke/taxonomy_field/explore.py`, `explore_output.md` |
| 5 | 2026-12-13 | **Which structural prior predicts a basin's shares?** (`PREREG_4_priors.md`, committed before the run.) Held-out texts; prior ∝ 1 + the number of descendants of each child, against uniform; two ways of counting, both without a sense choice: only unambiguous nouns (M), and the equal split (E). | The subtree-size prior beats uniform in **4 of 4 corpora under both counts**: M saves 1.6–1.9 bits per token (3.7 → 1.9 to 2.1), E saves 1.3–1.6. Sanity checks pass (a basin drawn from each prior is told apart in the right direction). Only 11–15 % of noun tokens are unambiguous: common words are polysemous, so M is itself a selection toward specific words. :CALCULATED | `taxonomy_field/PREREG_4_priors.md`, `priors_stage1.py`, `priors_stage1_output.md` |
| 6 | 2026-12-13 | **Where the usage-entropy ratio of about ½ comes from** (exploratory; the entropy of the usage split is about half of the structure's: C/G 0.49–0.60 at every node size and basin). Slope of usage entropy on granularity, and two placebos: usage masses shuffled among the observed synsets, and shuffled onto a random set of synsets. | Not a pinned ½: the slope is 0.49–0.59 at nodes of mass ≥ 100 and 0.66–0.71 at ≥ 1000 (wide ranges). **The ratio survives both placebos (0.52–0.65 under the placebos against 0.51–0.53 real): it comes from the shape of the tree and heavy-tailed word frequency, not from meaning.** The departure of usage from the subtree-size prior (KL, bits) is the same for real and mass-shuffled usage (0.55–0.84 against 0.50–0.79) and smaller for a random footprint (0.36–0.60): what is specific to a basin is **which synsets it occupies**. :CALCULATED | `taxonomy_field/exponent.py`, `placebo.py`, `placebo_output.md` |
| 7 | 2026-12-13 | **The absolute value, in the Monad's own learning law.** `monad_learn_ex` (`PtolC/monad.c`): Δβ = E² · α · \|sin γ\| · π/2, γ the word's zero. Mean of the amplitude over the first 25,000 zeros (`RiemannHypothesisProof/data/zeros_25000_hp.tsv`). | Mean \|sin γ\| = 0.6365 against 2/π = 0.6366, so the π/2 factor makes the mean amplitude 0.9999. Without the absolute value the mean is +0.0001 and 49.9 % of words get a negative rate: the absolute value is what makes usage accumulate in one direction. :CALCULATED | `PtolemyDesktop/PtolC/monad.c` line 434; `RiemannHypothesisProof/paper/PAPER.md` §3.2, §7.1 |

The Riemann paper's own statement of the limit, quoted because it governs how entries 6 and 7 are read: the map θ = πσ with the offset ½ = (π/2)/π "is an exact change of variable… bookkeeping, not evidence about zeros", and ½ is "over-determined by independent routes in the surrounding mathematics", which "is a statement about the problem's structure, not a proof that the zeros obey it" (`RiemannHypothesisProof/paper/PAPER.md` §3.2, §4). Whether the ratio of entry 6 and the learning law of entry 7 share a source with the critical line is untested; entry 6 removes the usage-entropy ratio as evidence for it.

---

### Listing 1 — the structural prior at a node, and the Fisher–Rao angle (OURS)

Extracted verbatim from `VAPMIP/Currentwork/Wernicke/taxonomy_field/node_prior.py` (docstring removed); `tests/test_phase49_listing.py` re-extracts it, compares it with this page, and runs it cold. The scoring that used it is `priors_stage1.py`.

```python
import math
from nltk.corpus import wordnet as wn


def descendants(s, memo):
    d = memo.get(s)
    if d is None:
        d = set()
        for c in s.hyponyms() + s.instance_hyponyms():
            d.add(c)
            d |= descendants(c, memo)
        memo[s] = d
    return d


def subtree_prior(p, memo):
    outcomes = [p] + sorted(p.hyponyms(), key=lambda s: s.name())
    w = [1.0] + [1.0 + len(descendants(c, memo)) for c in outcomes[1:]]
    total = sum(w)
    return outcomes, [x / total for x in w]


def fisher_rao(a, b):
    sa, sb = sum(a), sum(b)
    bc = sum(math.sqrt((x / sa) * (y / sb)) for x, y in zip(a, b))
    return 2 * math.acos(min(1.0, bc))
```

Literal session (Convention D; `VAPMIP/.venv/bin/python`, WordNet 3.0 through NLTK):

```text
>>> memo = {}
>>> p = wn.synset("tract.n.01")
>>> outcomes, pi = subtree_prior(p, memo)
>>> len(outcomes), round(1 / len(outcomes), 4)
(40, 0.025)
>>> for o, x in sorted(zip(outcomes, pi), key=lambda t: -t[1])[:4]:
...     print("%-22s %.4f" % ("SELF" if o is p else o.name(), x))
park.n.01              0.2099
desert.n.01            0.1440
plot.n.02              0.1358
site.n.01              0.1111
>>> round(fisher_rao([1, 0, 0], [0, 1, 0]), 4), round(fisher_rao([1, 1], [1, 1]), 4), round(fisher_rao([3, 1], [1, 3]), 4)
(3.1416, 0.0, 1.0472)
```

A node with 40 outcomes would give each 0.025 under the uniform split; the subtree-size prior gives `park.n.01` (51 synsets in its subtree) 0.21. Two basins that share no outcome are π apart, two that agree are 0, and a 3:1 against a 1:3 split is π/3. The angle is finite where a share is zero, which is why it needs no smoothing constant.

---

### Where this sits (Cody's statements of 2026-12-13, recorded)

* **The sedenion window and the user state.** The window has sixteen slots; the speaker's state has sixteen numbers (Phase 44): `e0` the anchor, `e1..e7` the dark poles in kite order (OPI GLU GABA DA 5HT NE OXT), `e8` the cursor, `e9..e15` the light poles. The window's own gaps (`Sedenion-Window.md`): no step checks a sentence for sense, and nothing lets a neuromodulator axis steer which words are candidates. The C side reads the first synset, not a sense (Phase 47).
* **Sense disambiguation (Phase 48, unfinished)** selects a **basin value** for a rough **emotional** granularity, not a semantic one. The prompt's own basin of language is used to scale that rough emotional granularity, to return a mindset that is not learning gently toward the ideal learning state.
* **The struts** are assumed able to identify both the seven neurotransmitters and the seven silks. The Neurochemical Recipe Book's working assignment (engineering setpoints, provisional; `neuro_recipes.py`): hub OPI = SHELL; axis 1 GLU = SPAN, GABA = WRAP; axis 2 DA = HOOK, 5HT = ELABORATE; axis 3 NE = SCAFFOLD, OXT = ANCHOR. The kite positions (a hub and three antagonist pairs) follow the three lines through `e1` of the Fano plane (each pair has XOR 1, the hub's slot, so a pair with the hub is a line; Phase 44, `tests/test_state_repass.py`).
* **The pencil's stations** are the anchoring object of the Gamma-Radial Windspeed (hashing); the usage field is not indexed by them.

---

### What is wanted and not built (THEORETICAL)

```text
usage_field(node p, relation channel r, basin value b)          THEORETICAL, nothing here runs
  outcomes   {p} U the children of p along channel r
  prior      pi(c)  from the structure only (subtree size first; then the 19D subtree size; then uniform)
  usage      u_b(c) = the share of basin b's counts in the subtree of c   (reading and usage kept as two vectors)
  step       log2( u_b(c) / pi(c) ) bits, the structure-normalised step; bounded form tanh( (1/2) ln( u_b(c) / pi(c) ) )
  gradient   Fisher-Rao angle between u_b and u_b' at the same node (no smoothing constant)
  update     one observation adds mass to a synset and its ancestors (O(depth)); a new synset is a new child
  placement  inside the Sedenion Window: the user state selects b (Phase 48), the field supplies the candidate tilt
  open       what "19D subtree size" means (per-channel subtree size; summed 19D weight; a radius set, which explodes);
             what a basin is (topic x register) and what is counted; what neighbourhoods replace the sense-free counts
  rule       every comparison on covered steps carries a null of the same mass (Phase 49, entry 3)
```

**Candidates this could replace, not yet tested.** Phase 44 lists as provisional (engineering, not measured): the 1/9 gain, the √(fill/16) law, the 0.35 / 0.15 drift thresholds; the Persuader's step is one level per word. A step measured in the basin's own normalised units is a candidate to derive them from, instead of assigning them.

---

### Pointers

`Currentwork/Wernicke/typical_steps/` (PREREG files and RESULTS; commits `387a36c`, `51948c2`, `253985c`); `Currentwork/Wernicke/taxonomy_field/` (`PREREG_4_priors.md` `1bb354c`, `priors_stage1_output.md`, `explore_output.md`, `exponent_output.md`, `placebo_output.md`, `node_prior.py`); `FourthAgePaper/ScalarContextPropagation/` §9.1; `RiemannHypothesisProof/paper/PAPER.md`; `PtolemyDesktop/PtolC/monad.c`; `docs/wiki/Neurochemical-Recipe-Book.md`; `docs/wiki/Sedenion-Window.md`; Phases 44, 47 and 48. Cited, not fetched: P. Resnik (1995), information content over a taxonomy (IJCAI); the Locally Typical Sampling paper is fetched and verified (`ContextPlease/claude/references/locally_typical_sampling_2023/`).

---

### Addendum, same day (Cody, 2026-12-13, later): the neurotransmitter selection brought up to date, two statements of the mechanism, and one more measurement

**The selection, as of the 2026-12-12 sessions** (`PRIMER_2026-12-12_WERNICKE_USERSTATE_AXES.md`; `Currentwork/UserState/axis_test/`; `DSM5_NEUROTRANSMITTERS.md`). The assignment quoted above from the Recipe Book (2026-11-22, `neuro_recipes.py`) is **no longer the working set**; the seven is not settled and Cody's rule is to pick on design grounds. What stands:
* The code's seven (`user_state.py`): OPI GLU GABA DA 5HT NE OXT. The Gemini primer's seven: DA 5HT NE OXT GLU GABA CB1. DSM-5 support: DA and 5HT strong; the cannabinoid receptors one explicit passage; opioids one or two; NE weak; GABA and GLU indirect; oxytocin none. Supported but in neither seven: **acetylcholine**, **hypocretin/orexin**, **cortisol/HPA**. Cody keeps the cannabinoid receptors (CB1/CB2): the funny, arbitrary, harmless irrational lives there; sane against irrational matters more than the emotions.
* The tested lists share **DA, 5HT, ACh, CB, CORT, GABA** and differ only in the seventh: A +ORX, B +GLU, C +OXT (NE scored for context). `PREREG.md` was committed before the run. :CALCULATED on 58,011 GoEmotions comments (the human labels are the answer key only):
  * the three lists are indistinguishable on "needs calming" (AUC 0.595 / 0.593 / 0.592) and all sit at chance on calming against harmless play (0.488 / 0.488 / 0.487): **an unsigned distance from the norm cannot tell play from threat**;
  * ORX is non-zero in 3 % of comments; GLU is non-zero in 96 % and collinear with NE (+0.57) and GABA (−0.56); OXT correlates 0.42–0.47 with DA and 5HT;
  * **signed, each meter detects what it was written to detect:** CB high → amusement 0.880; ACh low → confusion 0.774; OXT high → love, caring, gratitude, admiration 0.715; CORT high → needs calming 0.707; 5HT low → needs calming 0.698; DA high → positive 0.673. Direction carries the information: play is CB up with ACh and CORT quiet, threat is CORT up with 5HT down.
* **What follows for this page.** The silk assignment of the Recipe Book covers OPI, GLU, GABA, DA, 5HT, NE and OXT only; **ACh, CB, CORT and ORX have no silk and no place in the hub-and-three-pairs (Fano) layout**, and no pairing of antagonists has been fixed for the six shared axes. That assignment, and the struts as the common index of axes and silks, remain Cody's assumption to settle once the seven is chosen. The next test the record names is signed and preregistered.

**Two statements of the mechanism (Cody, 2026-12-13), recorded in his terms.**
1. *The emotional state of the user selects specific types of words to use: not words semantically nearby in meaning or function, but positive words, negative words, damaging words, words that show anger or irrationality. The emotional state is the type of semantic domain.* (The domain cuts across the hierarchy; it is not a WordNet neighbourhood.)
2. *Use the 19D WordNet semantic neighbourhoods to run Dijkstra's shortest path for the probabilities of the granular next hops, within the first standard deviation of the word-selection domains, between WordNet and the recorded exposures (read and used): the trees that form from the future possibility of the next word from these words.* (Dijkstra is Cody's choice, E. W. Dijkstra 1959; see `ContextPlease/claude/references/INDEX.md`.)

**Entry 8 — what an unexposed edge should cost (exploratory, nothing registered; `Wernicke/typical_steps/good_turing_check.py`).** Dijkstra over the exposures alone has no path where a bigram was never read (the 12-12 demo: `he → afraid` has none in non-fiction), and Phase 44 prices the unread with a constant, λ = N/(N+200). Good–Turing (I. J. Good, 1953; cited, not fetched) estimates the mass of the unseen from the counts themselves: the number of events seen once over the number of events, N1/N. Read from the training counts alone, it predicts the share of held-out bigram events never read in training. :CALCULATED

| corpus | train bigram events | Good–Turing N1/N | observed held-out share never read | of which a word itself is new |
|---|---|---|---|---|
| horror | 409,761 | 33.0 % | 35.3 % | 5.7 % |
| fantasy | 444,484 | 32.9 % | 34.8 % | 5.6 % |
| kids | 296,439 | 30.6 % | 31.4 % | 3.7 % |
| non-fiction (SEP) | 283,292 | 32.3 % | 38.5 % | 6.1 % |

About a third of next-word events are unread, and the training counts predict that to within 0.8–6.2 points with no constant. What it does not do: say which unread continuation, nor hold at the level of one context (not tested). The structural prior of entry 5 is the candidate for that allocation.

