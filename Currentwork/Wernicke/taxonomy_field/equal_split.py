"""equal_split.py: count a list of noun tokens onto WordNet synsets WITHOUT sense disambiguation (Resnik-style): a word's count is split equally over its noun
synsets, and a synset's share is added to itself and to every ancestor once. Extracted verbatim into Tuning the Engine, Phase 48, Listing 1 (tests/test_phase48_listing.py keeps the two the same)."""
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
