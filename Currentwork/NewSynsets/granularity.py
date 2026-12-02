#!/usr/bin/env python3
"""granularity.py — a sliding scale of reading level for words, MEASURED from the texts (WordNet.pilot.bin usage table).
word_grade(word, register) = mean Flesch-Kincaid grade of the sentences the word occurred in (textkit.grade, cited constants).
best_way_to_say(word, level): alternatives = lemmas of the word's synsets and of their hypernyms/hyponyms; keep those whose measured grade is
<= level, nearest to the level first.  LEVELS: k12 = 12, college = 16, masters = 18, phd = 20 are NOMINAL years-of-schooling (FK reads as a US grade;
the stated mapping is ASSIGNED, not measured).  min hits per word: MIN_HITS = 5 (ASSIGNED, pilot; below that the mean is noise).
TEST G1 (pairs written BEFORE looking at the data): the plainer word of each synonym pair should have the lower measured grade."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
from synset_store import SynsetStore
from nltk.corpus import wordnet as wn
MIN_HITS = 5
LEVELS = {"k5": 5, "k8": 8, "k12": 12, "college": 16, "masters": 18, "phd": 20}
PAIRS = [("use", "utilize"), ("begin", "commence"), ("help", "assist"), ("buy", "purchase"), ("end", "terminate"),
         ("show", "demonstrate"), ("need", "require"), ("ask", "inquire"), ("get", "obtain"), ("enough", "sufficient")]

def grade(S, w):
    """pooled over both registers (a word's reading level should not depend on which register carried it) but only with MIN_HITS."""
    u = S.usage.get(w)
    if not u or u[0] + u[1] < MIN_HITS: return None
    return (u[2] + u[3]) / (u[0] + u[1])

def best_way_to_say(S, word, level):
    cands = {}
    for s in wn.synsets(word):
        for rel in ([s], s.hypernyms(), s.hyponyms()):
            for t in rel:
                for l in t.lemma_names():
                    l = l.lower()
                    if "_" in l or l == word: continue
                    g = grade(S, l)
                    if g is not None and g <= level: cands[l] = g
    return sorted(cands.items(), key=lambda kv: -kv[1])[:8]

if __name__ == "__main__":
    S = SynsetStore.load(HERE / "WordNet.pilot.bin")
    ok = tot = 0
    for plain, hard in PAIRS:
        a, b = grade(S, plain), grade(S, hard)
        if a is None or b is None: print(f"  {plain}/{hard}: not enough hits ({S.usage.get(plain, [0,0])[:2]}, {S.usage.get(hard, [0,0])[:2]})"); continue
        tot += 1; ok += a < b; print(f"  {plain} {a:5.2f}   {hard} {b:5.2f}   {'ok' if a < b else 'WRONG ORDER'}")
    print(f"G1: {ok}/{tot} pairs ordered plain < complex")
    for w in ("utilize", "happy", "ameliorate", "big", "implement"):
        print(w, {k: best_way_to_say(S, w, v)[:5] for k, v in LEVELS.items() if k in ("k5", "k12", "phd")})
    # does register matter?  the same word's grade inside each register
    for w in ("use", "show", "need", "mind", "think"):
        print(w, "grade narrative", S.word_grade(w, "narrative"), "dissertation", S.word_grade(w, "dissertation"))
