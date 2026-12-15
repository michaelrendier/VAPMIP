#!/usr/bin/env python3
"""demo_expand.py -- ingest the first half of Brown and show the tree of next symbols from a few prefixes, with and without a topic frame; appends to RESULTS.md."""
import os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
from nltk.corpus import brown
import skeleton_tree as ST
rng = random.Random(1); train, test = [], []
for cat in brown.categories():
    sents = []
    for fid in brown.fileids(cat):
        for s in brown.tagged_sents(fid, tagset='universal'):
            toks = [(w, t) for w, t in s if t != '.' and any(c.isalnum() for c in w)]
            if len(toks) >= 3: sents.append((toks, cat))
    h = len(sents) // 2; train += sents[:h]; test += sents[h:]
evalset = rng.sample(test, 8000)
npos = sum(len(t) + 1 for t, _ in evalset)
tree = ST.SkeletonTree(order=2)
for toks, cat in train: tree.observe(toks, cat)
def show(nodes, ind=0):
    out = []
    for n in nodes:
        w = ('  words ' + ', '.join(n['words'])) if n.get('words') else ('  [' + n['word'] + ']' if n.get('word') else '')
        out.append('%s%-7s p=%.3f%s' % ('  ' * ind, n['symbol'], n['p'], w))
        if n.get('next'): out += show(n['next'], ind + 1)
    return out
lines = ['', '## The tree of next symbols (demonstration; counts from the first half of Brown, 27,421 sentences)', '', 'Evaluation positions in the 8,000 held-out sentences: %d (the line above printed 0: a placeholder in the script).' % npos, '']
for prefix, topic in ((['<S>', 'the'], None), (['<S>', 'he'], None), (['<S>', 'the', 'NOUN'], None), (['<S>', 'the', 'NOUN', 'VERB'], None), (['<S>', 'the', 'NOUN', 'VERB'], 'religion'), (['<S>', 'the', 'NOUN', 'VERB'], 'news')):
    lines += ['```', 'prefix %s  topic %s' % (' '.join(prefix[1:]) or '(start)', topic)] + show(tree.expand(prefix, depth=2, topic=topic, k=3, n_words=4)) + ['```']
open(os.path.join(HERE, 'RESULTS.md'), 'a').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
