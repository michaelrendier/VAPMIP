#!/usr/bin/env python3
"""good_turing_check.py: EXPLORATORY (2026-12-13), nothing registered. Does the Good-Turing estimate of unseen mass, N1/N (hapax events over all events, read from the TRAINING counts alone), match the share of
held-out bigram events whose bigram was never read in training? Same corpora, same 90/10 split by position as typical_steps. No constant is involved."""
import collections, sys
sys.argv = [sys.argv[0]]
import typical_steps as T, constructors as K
rows = ["| corpus | train bigram events N | hapax bigrams N1 | Good-Turing prediction N1/N | observed held-out share never read | held-out share where a word itself is new | train unigram: N1/N | observed share of held-out words never read |", "|---|---|---|---|---|---|---|---|"]
for name, texts in T.load_corpora().items():
    tr, he = [], []
    for tt in K.tag_corpus(name, texts):
        k = int(len(tt) * 0.9); tr += tt[:k]; he += tt[k:]
    bi, uni = collections.Counter(), collections.Counter()
    for s in tr:
        w = [x for x, _ in s]; uni.update(w); bi.update(zip(w, w[1:]))
    N, N1 = sum(bi.values()), sum(1 for v in bi.values() if v == 1)
    NU, NU1 = sum(uni.values()), sum(1 for v in uni.values() if v == 1)
    tot = unseen = newword = tokens = newtok = 0
    for s in he:
        w = [x for x, _ in s]
        for a, b in zip(w, w[1:]):
            tot += 1; unseen += (a, b) not in bi; newword += (a not in uni) or (b not in uni)
        for x in w:
            tokens += 1; newtok += x not in uni
    rows.append(f"| {name} | {N} | {N1} | {100*N1/N:.1f} % | {100*unseen/tot:.1f} % | {100*newword/tot:.1f} % | {100*NU1/NU:.1f} % | {100*newtok/tokens:.1f} % |")
    print(rows[-1], flush=True)
open("good_turing_output.md", "w").write("\n".join(rows) + "\n")
