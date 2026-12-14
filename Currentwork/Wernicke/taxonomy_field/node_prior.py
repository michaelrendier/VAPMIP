"""node_prior.py: the structural prior at a WordNet noun node and the Fisher-Rao angle between two usage-share vectors. Extracted verbatim into Tuning the Engine, Phase 49, Listing 1
(tests/test_phase49_listing.py keeps the two the same). The scoring that used it is priors_stage1.py."""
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
