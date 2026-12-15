#!/usr/bin/env python3
"""run_test.py -- the held-out test of PREREG.md (hypotheses H1-H5, controls C1-C2).  Writes RESULTS.md.  Read-only on everything but its own RESULTS.md."""
import collections, math, os, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', '..'))
import numpy as np
from nltk.corpus import brown
import skeleton_tree as ST
import sedenion_window as SW
rng = random.Random(1)
CLOSED = ST.default_closed()
CLASS = {}
for cls, ws in SW.RING.items():
    for w in ws: CLASS.setdefault(w, cls)
for w in SW.PRON: CLASS.setdefault(w, 'PRON')
classmap = lambda s: CLASS.get(s, s)
# data: per genre, first half ingested, second half held out
train, test = [], []
for cat in brown.categories():
    sents = []
    for fid in brown.fileids(cat):
        for s in brown.tagged_sents(fid, tagset='universal'):
            toks = [(w, t) for w, t in s if t != '.' and any(c.isalnum() for c in w)]
            if len(toks) >= 3: sents.append((toks, cat))
    h = len(sents) // 2; train += sents[:h]; test += sents[h:]
print('train sentences', len(train), 'test sentences', len(test), 'genres', len(brown.categories()), flush=True)
evalset = rng.sample(test, 8000)

def fit(model, data, topics=True):
    for toks, cat in data: model.observe(toks, cat if topics else None)
    return model

def score(model, data, topic_on, hist_fn=None, top1=True):
    """per sentence: (n, hits, bits) with gold next symbols; the history symbols come from hist_fn(sentence) (default: gold)"""
    rows = []
    for toks, cat in data:
        gold = model.symbols(toks); hist = hist_fn(toks) if hist_fn else gold
        seq_g = gold + [ST.END]; n = hits = 0; bits = 0.0
        for i, nxt in enumerate(seq_g):
            h = hist[:i]; tp = cat if topic_on else None
            p = model.p_next(nxt, h, tp); bits += -math.log2(p); n += 1
            if top1:
                c = model.candidates(h, tp); best = max(c, key=lambda s: model.p_next(s, h, tp)) if c else None
                hits += best == nxt
        rows.append((n, hits, bits))
    return np.array(rows, float)

def boot(a, b=None, fn=lambda r: r[:, 1].sum() / r[:, 0].sum(), B=300):
    r = random.Random(7); idx = len(a); out = []
    for _ in range(B):
        s = [r.randrange(idx) for _ in range(idx)]
        out.append(fn(a[s]) - (fn(b[s]) if b is not None else 0))
    return float(np.mean(out)), float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))
acc = lambda r: r[:, 1].sum() / r[:, 0].sum()
bpt = lambda r: r[:, 2].sum() / r[:, 0].sum()
R = []
def say(s): print(s, flush=True); R.append(s)

t0 = time.time()
uni = fit(ST.SkeletonTree(order=0, closed=CLOSED), train, False)
bi = fit(ST.SkeletonTree(order=1, closed=CLOSED), train, False)
cls2 = fit(ST.SkeletonTree(order=2, closed=CLOSED, state_map=classmap), train, False)
full = fit(ST.SkeletonTree(order=2, closed=CLOSED), train, True)
say('# RESULTS (run %s, %.0f s to ingest)\n' % (time.strftime('%Y-%m-%d %H:%M'), time.time() - t0))
say('Train %d sentences, evaluation sample %d held-out sentences (%d positions). Split stratified by genre (the corpus is stored genre by genre), PREREG read that way.\n' % (len(train), len(evalset), 0))
S = {}
for name, m, topic in (('unigram (order 0)', uni, False), ('previous symbol (order 1)', bi, False), ('two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)', cls2, False), ('two symbols, constructor WORD (full model, no topic)', full, False), ('full model WITH topic', full, True)):
    S[name] = score(m, evalset, topic); say('- %-62s top-1 accuracy %.3f   bits per symbol %.3f' % (name, acc(S[name]), bpt(S[name])))
say('')
base = max(['unigram (order 0)', 'previous symbol (order 1)', 'two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)'], key=lambda k: acc(S[k]))
f = S['two symbols, constructor WORD (full model, no topic)']
d = boot(f, S[base]); say('**H1** full model minus best baseline (%s): accuracy difference %.3f (95%% CI %.3f to %.3f): **%s**' % (base, *d, 'PASS' if d[1] > 0 else 'FAIL'))
for k in ('unigram (order 0)', 'previous symbol (order 1)', 'two symbols, constructor CLASS only (DET/PREP/CONJ/AUX/PRON)'):
    dd = boot(f, S[k]); say('    vs %-62s %.3f (%.3f to %.3f)' % (k, *dd))
d2 = boot(S['full model WITH topic'], f, fn=lambda r: -bpt(r)); say('**H2** topic frame: bits per symbol saved %.4f (95%% CI %.4f to %.4f): **%s**' % (*d2, 'PASS' if d2[1] > 0 else 'FAIL'))
d2a = boot(S['full model WITH topic'], f); say('    top-1 accuracy change with topic %.4f (%.4f to %.4f)' % d2a)
# H3
sub = evalset[:2500]; curve = []
for frac in (0.1, 0.25, 0.5, 1.0):
    data = rng.sample(train, int(len(train) * frac)) if frac < 1 else train
    m = fit(ST.SkeletonTree(order=2, closed=CLOSED), data, True)
    curve.append((frac, bpt(score(m, sub, False, top1=False)), bpt(score(m, sub, True, top1=False))))
say('**H3** learning curve (bits per symbol on 2,500 held-out sentences): ' + '; '.join('%d%% ingested: %.3f (no topic), %.3f (topic)' % (100 * a, b, c) for a, b, c in curve) + ' : **%s**' % ('PASS' if all(curve[i][1] > curve[i + 1][1] for i in range(3)) else 'FAIL'))
shuf = train[:6000]; sh2 = shuf[:]; random.Random(3).shuffle(sh2)
a1 = fit(ST.SkeletonTree(order=2, closed=CLOSED), shuf, True); a2 = fit(ST.SkeletonTree(order=2, closed=CLOSED), sh2, True)
say('    the same 6,000 sentences ingested in two different orders give identical counts: **%s**' % ('PASS' if a1.counts_equal(a2) else 'FAIL'))
# H4 next word
def word_hits(model, data, topic_on):
    rows = []
    for toks, cat in data:
        gold = model.symbols(toks); n = h = 0
        for i, (w, t) in enumerate(toks):
            s = gold[i]
            if s not in ST.OPEN: continue
            prev = toks[i - 1][0].lower() if i else ST.START
            top = model.top_words(s, prev, cat if topic_on else None, 10)
            n += 1; h += w.lower() in top
        rows.append((max(n, 0), h, 0.0))
    return np.array(rows, float)
w1 = word_hits(full, evalset, True); w0 = word_hits(full, evalset, False)
wd = boot(w1, w0, fn=lambda r: r[:, 1].sum() / max(r[:, 0].sum(), 1)); say('**H4** next word in an open slot, top-10 hit rate: with topic %.3f, without %.3f; difference %.3f (95%% CI %.3f to %.3f): **%s**' % (w1[:, 1].sum() / w1[:, 0].sum(), w0[:, 1].sum() / w0[:, 0].sum(), *wd, 'PASS' if wd[1] > 0 else 'FAIL'))
# H5 realistic history
wp = collections.defaultdict(collections.Counter)
for toks, cat in train:
    for w, t in toks: wp[w.lower()][t] += 1
def prior_hist(toks): return [ST.symbol_of(w, wp[w.lower()].most_common(1)[0][0] if wp.get(w.lower()) else 'NOUN', CLOSED) for w, t in toks]
f5 = score(full.__class__(order=2, closed=CLOSED) if False else full, evalset, False, hist_fn=prior_hist)
say('**H5** history from the word\'s own most frequent POS instead of gold tags: top-1 accuracy %.3f (gold history %.3f; drop %.3f)' % (acc(f5), acc(f), acc(f) - acc(f5)))
# controls
c1 = ST.SkeletonTree(order=2, closed=CLOSED)
for toks, cat in train:
    sh = toks[:]; rng.shuffle(sh); c1.observe(sh, None)
sc1 = score(c1, evalset, False); dc1 = boot(f, sc1)
say('**C1** model trained on word-order-shuffled sentences: accuracy %.3f, real-order model beats it by %.3f (95%% CI %.3f to %.3f): **%s** (must lose)' % (acc(sc1), *dc1, 'PASS' if dc1[1] > 0 else 'FAIL'))
tops = [c for _, c in train]; rng.shuffle(tops)
c2 = fit(ST.SkeletonTree(order=2, closed=CLOSED), [(t, tp) for (t, _), tp in zip(train, tops)], True)
sc2 = score(c2, evalset, True, top1=False); dc2 = boot(sc2, S['two symbols, constructor WORD (full model, no topic)'], fn=lambda r: -bpt(r))
say('**C2** topic labels shuffled in training: bits saved by topic %.4f (95%% CI %.4f to %.4f): **%s** (must give no gain)' % (*dc2, 'PASS' if dc2[2] <= 0 or dc2[1] <= 0 else 'FAIL'))
open(os.path.join(HERE, 'RESULTS.md'), 'w').write('\n'.join(R) + '\n')
