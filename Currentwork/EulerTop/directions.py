#!/usr/bin/env python3
"""D: forward (start to end) and backward (end to start) cost of the slot (tag) sequence. Brown, universal tags, train / held-out files."""
import json, math
from collections import Counter, defaultdict
from nltk.corpus import brown
tr, te = [], []
for i, f in enumerate(brown.fileids()):
    (te if i % 5 == 4 else tr).extend([[t for _, t in s] for s in brown.tagged_sents(f, tagset='universal')])
tags = sorted({t for s in tr + te for t in s}) + ['<s>', '</s>']; V = len(tags)
def model(seqs, direction):
    c = defaultdict(Counter)
    for s in seqs:
        q = ['<s>'] + s + ['</s>']
        pairs = zip(q, q[1:]) if direction == 'f' else zip(q[::-1], q[::-1][1:])
        for a, b in pairs: c[a][b] += 1
    return c
def cost(c, a, b): return -math.log2((c[a][b] + 0.5) / (sum(c[a].values()) + 0.5 * V))
F, B = model(tr, 'f'), model(tr, 'b'); K = 10
fp, bp = defaultdict(list), defaultdict(list); tf = tb = 0.0
for s in te:
    q = ['<s>'] + s + ['</s>']; n = len(s)
    cf = [cost(F, a, b) for a, b in zip(q, q[1:])]                     # n + 1 terms, position 1 = first tag
    r = q[::-1]; cb = [cost(B, a, b) for a, b in zip(r, r[1:])]        # n + 1 terms, position 1 = last tag
    tf += sum(cf); tb += sum(cb)
    for k in range(min(K, n + 1)): fp[k + 1].append(cf[k]); bp[k + 1].append(cb[k])
N = len(te)
OUT = dict(sentences=N, forward_bits_per_sentence=tf / N, backward_bits_per_sentence=tb / N, relative_difference=(tb - tf) / tf,
           forward_by_position_from_start={k: sum(v) / len(v) for k, v in fp.items()}, backward_by_position_from_end={k: sum(v) / len(v) for k, v in bp.items()})
OUT['max_relative_profile_difference_mirror'] = max(abs(OUT['forward_by_position_from_start'][k] - OUT['backward_by_position_from_end'][k]) / OUT['forward_by_position_from_start'][k] for k in range(1, K + 1))
json.dump(OUT, open('directions.json', 'w'), indent=1); print(json.dumps(OUT, indent=1))
