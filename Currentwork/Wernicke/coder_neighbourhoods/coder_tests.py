#!/usr/bin/env python3
"""Coders (ANS, arithmetic) against neighbourhoods. See PREREG.md. Run: VAPMIP/.venv/bin/python coder_tests.py"""
import json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from nltk.corpus import brown, wordnet as wn
from scipy import sparse
from scipy.sparse.linalg import svds
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from wordnet_boxkite import RELATION_METHODS, context_vector  # noqa: E402

SEED, PERM = 20261217, 200
rng = np.random.default_rng(SEED)
OUT = {}

# ── data ───────────────────────────────────────────────────────────────
train, held = [], []
for i, f in enumerate(brown.fileids()):
    dst = held if i % 5 == 4 else train
    for s in brown.tagged_sents(f, tagset='universal'):
        t = [(w.lower(), g) for w, g in s if w.isalpha()]
        if t:
            dst.append(t)
cnt = Counter(x for s in train for x in s)
vocab = sorted(x for x, c in cnt.items() if c >= 2)
vid = {x: i for i, x in enumerate(vocab)}
UNK = {g: len(vocab) + k for k, g in enumerate(sorted({g for s in train + held for _, g in s}))}
words = vocab + [('<unk>', g) for g in UNK]
V = len(words)
tag_of = [g for _, g in words]
enc = lambda S: [[vid.get(x, UNK[x[1]]) for x in s] for s in S]
train, held = enc(train), enc(held)
OUT['data'] = dict(train_sentences=len(train), held_sentences=len(held), vocabulary=V,
                   train_tokens=sum(map(len, train)), held_tokens=sum(map(len, held)))
print(OUT['data'], flush=True)


def bigrams(S):
    succ = defaultdict(Counter)
    for s in S:
        for a, b in zip(s, s[1:]):
            succ[a][b] += 1
    return succ


succ, succ_held = bigrams(train), bigrams(held)
uni = np.zeros(V)
for s in train:
    for w in s:
        uni[w] += 1
uni = np.maximum(uni, 1)  # every symbol codable (unseen <unk> class gets 1)


def rows(dicts, ncols):
    """sqrt-count rows, L2 normalised (dot product = Hellinger affinity)."""
    r, c, v = [], [], []
    for i, d in enumerate(dicts):
        n = sum(d.values())
        for k, x in d.items():
            r.append(i); c.append(k); v.append(math.sqrt(x / n))
    return sparse.csr_matrix((v, (r, c)), shape=(len(dicts), ncols))


pred = defaultdict(Counter)
for a, d in succ.items():
    for b, c in d.items():
        pred[b][a] += c
F = sparse.hstack([rows([succ.get(i, {}) for i in range(V)], V),
                   rows([pred.get(i, {}) for i in range(V)], V)]).tocsr()
U, S_, _ = svds(F, k=2, v0=np.ones(min(F.shape)))
coord = U[:, np.argsort(S_)[::-1][1]]

# ── T1 ─────────────────────────────────────────────────────────────────
WNPOS = {'NOUN': 'n', 'VERB': 'v', 'ADJ': 'a'}
insent = defaultdict(set)
for k, s in enumerate(train):
    for w in s:
        insent[w].add(k)


def mi(x, y):
    J = np.zeros((x.max() + 1, y.max() + 1))
    np.add.at(J, (x, y), 1)
    J /= J.sum()
    px, py = J.sum(1, keepdims=True), J.sum(0, keepdims=True)
    nz = J > 0
    return float((J[nz] * np.log2(J[nz] / (px @ py)[nz])).sum())


def t1(tag, minc):
    ids = [i for i, (w, g) in enumerate(vocab) if g == tag and cnt[(w, g)] >= minc and wn.synsets(w, WNPOS[tag])]
    n = len(ids)
    syn = [wn.synsets(vocab[i][0], WNPOS[tag]) for i in ids]
    A, B = np.triu_indices(n, 1)
    if len(A) > 60000:
        pick = rng.choice(len(A), 60000, replace=False)
        A, B = A[pick], B[pick]
    M = rows([succ.get(i, {}) for i in ids], V)
    sim_dist = (M @ M.T).toarray()
    sim_co = np.zeros((n, n))
    N = len(train)
    for a in range(n):
        for b in range(a + 1, n):
            j = len(insent[ids[a]] & insent[ids[b]])
            v = math.log2(j * N / (len(insent[ids[a]]) * len(insent[ids[b]]))) if j else -20.0
            sim_co[a, b] = sim_co[b, a] = v
    res = dict(words=n, pairs=len(A))
    freq = np.array([cnt[vocab[i]] for i in ids])
    order = np.argsort(freq, kind='stable')
    bins = np.array_split(order, 10)

    for variant in ('first_sense', 'min_over_senses'):
        D = np.full((n, n), -1, dtype=np.int16)
        cache = {}
        for a, b in zip(A, B):
            if variant == 'first_sense':
                d = syn[a][0].shortest_path_distance(syn[b][0], simulate_root=True)
            else:
                d = min((x for x in (p.shortest_path_distance(q, simulate_root=True)
                                     for p in syn[a][:5] for q in syn[b][:5]) if x is not None), default=None)
            D[a, b] = D[b, a] = min(d, 30) if d is not None else 31
        x = D[A, B].astype(int)
        for name, S in (('successor_similarity', sim_dist), ('same_sentence_pmi', sim_co)):
            vals = S[A, B]
            edges = np.unique(np.quantile(vals, np.linspace(0, 1, 11)[1:-1]))
            obs = mi(x, np.searchsorted(edges, vals, side='right'))
            rho = float(spearmanr(x, vals).statistic)
            null, nrho = [], []
            for _ in range(PERM):
                p = np.arange(n)
                for bb in bins:
                    p[bb] = rng.permutation(bb)
                v2 = S[p[A], p[B]]
                null.append(mi(x, np.searchsorted(edges, v2, side='right')))
                if len(nrho) < 50:
                    nrho.append(spearmanr(x, v2).statistic)
            y = np.searchsorted(edges, vals, side='right')
            py = np.bincount(y) / len(y)
            res[f'{variant}/{name}'] = dict(
                MI_bits=obs, null_mean=float(np.mean(null)), null_975=float(np.quantile(null, .975)),
                H_similarity_bits=float(-(py[py > 0] * np.log2(py[py > 0])).sum()),
                spearman=rho, null_spearman_range=[float(min(nrho)), float(max(nrho))])
            print('T1', tag, minc, variant, name, res[f'{variant}/{name}'], flush=True)
    return res


OUT['T1'] = {f'{t}_min{m}': t1(t, m) for t, m in (('NOUN', 50), ('VERB', 50), ('NOUN', 20), ('VERB', 20))}


# ── T2: rANS on the 19-vector ──────────────────────────────────────────
def ans_tables(columns):
    tabs = []
    for col in columns:
        f = sorted(Counter(col).items())
        c, t = 0, {}
        for s, n in f:
            t[s] = (n, c); c += n
        starts = [t[s][1] for s, _ in f]
        tabs.append((t, c, [s for s, _ in f], starts))
    return tabs


def push(x, sym, tab):
    f, c = tab[0][sym]
    return (x // f) * tab[1] + c + x % f


def pop(x, tab):
    from bisect import bisect_right
    r = x % tab[1]
    s = tab[2][bisect_right(tab[3], r) - 1]
    f, c = tab[0][s]
    return s, f * (x // tab[1]) + r - c


vecs = [tuple(context_vector(s)) for s in wn.all_synsets()]
tabs = ans_tables(list(zip(*vecs)))
bits, bad = [], 0
for v in vecs:
    x = 1
    for s, t in zip(v, tabs):
        x = push(x, s, t)
    bits.append(x.bit_length())
    y, back = x, []
    for t in reversed(tabs):
        s, y = pop(y, t)
        back.append(s)
    bad += tuple(back[::-1]) != v or y != 1
bits = np.array(bits)
OUT['T2'] = dict(synsets=len(vecs), slots=len(RELATION_METHODS), distinct_vectors=len(set(vecs)),
                 round_trip_failures=int(bad), bits_mean=float(bits.mean()), bits_median=float(np.median(bits)),
                 bits_p99=float(np.quantile(bits, .99)), bits_max=int(bits.max()),
                 fraction_le_64=float((bits <= 64).mean()), fraction_le_256=float((bits <= 256).mean()),
                 table_entries=sum(len(t[0]) for t in tabs))
print('T2', OUT['T2'], flush=True)

# ── orderings of the word table (ANS slot layout) ──────────────────────
lex = []
for w, g in words:
    s = wn.synsets(w, WNPOS[g]) if g in WNPOS and w != '<unk>' else []
    lex.append(s[0].lexname() if s else 'none')
orders = {
    'alphabetical': sorted(range(V), key=lambda i: (words[i][0], tag_of[i])),
    'random': list(rng.permutation(V)),
    'wordnet_lexfile': sorted(range(V), key=lambda i: (tag_of[i], lex[i], words[i][0])),
    'context_spectral': sorted(range(V), key=lambda i: (tag_of[i], coord[i])),
}


# ── T3 ─────────────────────────────────────────────────────────────────
def pairs2(S):
    d = defaultdict(Counter)
    for s in S:
        for a, b, c in zip(s, s[1:], s[2:]):
            d[(a, b)][c] += 1
    return d


tr2, he2 = pairs2(train), pairs2(held)
ctx = sorted(k for k in tr2 if sum(tr2[k].values()) >= 5 and sum(he2.get(k, {}).values()) >= 5)
H = rows([he2[k] for k in ctx], V)
n = len(ctx)
A = rng.integers(0, n, 100000)
B = rng.integers(0, n, 100000)
# half again drawn to share the last word, so that stratum is populated
keep = A != B
A, B = A[keep], B[keep]
sim = np.asarray(H[A].multiply(H[B]).sum(1)).ravel()
w2 = np.array([k[1] for k in ctx])
diff_last = w2[A] != w2[B]
OUT['T3'] = dict(contexts=n, pairs=len(A), pairs_not_sharing_last=int(diff_last.sum()))
for name, order in orders.items():
    cum, c = {}, 0
    for i in order:
        cum[int(i)] = (int(uni[i]), c); c += int(uni[i])
    tab = (cum, c)
    X = [push(push(1, a, tab), b, tab) for a, b in ctx]
    rank = np.empty(n); rank[sorted(range(n), key=X.__getitem__)] = np.arange(n)
    res_ = np.array([x % c for x in X], dtype=float)
    for cname, z in (('state_rank', rank), ('residue', res_)):
        for stratum, m in (('all', np.ones(len(A), bool)), ('different_last_word', diff_last)):
            close = -np.abs(z[A] - z[B])[m]
            obs = float(spearmanr(close, sim[m]).statistic)
            null = []
            for _ in range(PERM):
                q = z[rng.permutation(n)]
                null.append(spearmanr(-np.abs(q[A] - q[B])[m], sim[m]).statistic)
            r = dict(spearman=obs, null_975=float(np.quantile(null, .975)), null_025=float(np.quantile(null, .025)))
            OUT['T3'][f'{name}/{cname}/{stratum}'] = r
            print('T3', name, cname, stratum, r, flush=True)

# ── T4 ─────────────────────────────────────────────────────────────────
slot = defaultdict(Counter)
for s in train:
    for w in s:
        slot[tag_of[w]][w] += 1
for g, u in UNK.items():
    slot[g][u] += 1
slot_n = {g: sum(d.values()) for g, d in slot.items()}
all_n = uni.sum()
ps = defaultdict(Counter)
for a, d in succ.items():
    for b, c in d.items():
        ps[(a, tag_of[b])][b] += c


def wn_neigh(i):
    w, g = words[i]
    if g not in WNPOS or w == '<unk>':
        return []
    s = wn.synsets(w, WNPOS[g])
    if not s:
        return []
    near = {s[0]} | {h for p in s[0].hypernyms() for h in p.hyponyms()} | set(s[0].similar_tos())
    out = {vid.get((l.name().lower(), g)) for x in near for l in x.lemmas()}
    return sorted(out - {None, i})


needed = sorted({b for d in succ.values() for b in d})
NB = {k: {} for k in ('wordnet', 'context_order', 'context_cosine', 'random')}
by_tag = defaultdict(list)
for i in orders['context_spectral']:
    by_tag[tag_of[i]].append(int(i))
where = {i: k for lst in by_tag.values() for k, i in enumerate(lst)}
for i in needed:
    NB['wordnet'][i] = wn_neigh(i)
    k = len(NB['wordnet'][i])
    lst = by_tag[tag_of[i]]
    k = min(k, len(lst) - 1)
    lo = max(0, min(where[i] - k // 2, len(lst) - k - 1))
    NB['context_order'][i] = [j for j in lst[lo:lo + k + 1] if j != i][:k]
    NB['random'][i] = [int(j) for j in rng.choice(lst, k, replace=False)] if k else []
for g, lst in by_tag.items():
    ids = [i for i in lst if i in NB['wordnet'] and NB['wordnet'][i]]
    M = F[lst].T.tocsc()
    for start in range(0, len(ids), 500):
        chunk = ids[start:start + 500]
        S = (F[chunk] @ M).toarray()
        for row, i in zip(S, chunk):
            k = min(len(NB['wordnet'][i]), len(lst) - 1)
            row[where[i]] = -1
            NB['context_cosine'][i] = [lst[j] for j in np.argpartition(-row, k - 1)[:k]]

transfer_cache = {}


def transfer(key, kind):
    """counts of the observed successors spread evenly over each one's neighbours"""
    if (key, kind) not in transfer_cache:
        t = defaultdict(float)
        for s, c in ps[key].items():
            nb = NB[kind].get(s) or []
            for j in nb:
                t[j] += c / len(nb)
        transfer_cache[(key, kind)] = (t, sum(t.values()))
    return transfer_cache[(key, kind)]


def p_slot(w, g):
    return slot[g][w] / slot_n[g]


def p_back(w, counts, total, distinct, lower):
    """PPM method C: seen share count/(n+d), escape share d/(n+d) to the lower level"""
    if not total:
        return lower
    return counts.get(w, 0) / (total + distinct) + distinct / (total + distinct) * lower


def p_word(a, w, model):
    g = tag_of[w]
    if model == 'unigram':
        return uni[w] / all_n
    if model == 'slot':
        return p_slot(w, g)
    if model == 'previous':
        d = succ.get(a, {})
        return p_back(w, d, sum(d.values()), len(d), uni[w] / all_n)
    low = p_slot(w, g)
    d = ps.get((a, g), {})
    if model != 'previous+slot' and d:
        t, tn = transfer((a, g), model.split(':')[1])
        low = p_back(w, t, tn, len(t), low)
    return p_back(w, d, sum(d.values()), len(d), low)


models = ['unigram', 'slot', 'previous', 'previous+slot'] + [f'escape:{k}' for k in NB]
total = {m: [] for m in models}
unseen = []
for s in held:
    for a, w in zip(s, s[1:]):
        for m in models:
            total[m].append(-math.log2(p_word(a, w, m)))
        unseen.append(w not in succ.get(a, {}))
unseen = np.array(unseen)
OUT['T4'] = dict(held_words=len(unseen), fraction_never_seen_after_previous=float(unseen.mean()),
                 mean_neighbourhood=float(np.mean([len(v) for v in NB['wordnet'].values()])))
base = np.array(total['escape:random'])
sent = np.repeat(np.arange(len(held)), [len(s) - 1 for s in held])
ns = np.bincount(sent, minlength=len(held))
boot = rng.integers(0, len(held), (1000, len(held)))
for m in models:
    v = np.array(total[m])
    d = np.bincount(sent, weights=v - base, minlength=len(held))
    bd = d[boot].sum(1) / ns[boot].sum(1)
    OUT['T4'][m] = dict(bits_per_word=float(v.mean()), bits_unseen=float(v[unseen].mean()),
                        minus_random=float((v - base).mean()),
                        minus_random_95=[float(np.quantile(bd, .025)), float(np.quantile(bd, .975))])
    print('T4', m, OUT['T4'][m], flush=True)
tg = defaultdict(Counter)
for s in train:
    for a, b in zip(s, s[1:]):
        tg[a][tag_of[b]] += 1
tags = Counter(tag_of[w] for s in train for w in s)
h = []
for s in held:
    for a, w in zip(s, s[1:]):
        d = tg.get(a, {})
        h.append(-math.log2(p_back(tag_of[w], d, sum(d.values()), len(d), tags[tag_of[w]] / sum(tags.values()))))
OUT['T4']['slot_cost_bits_given_previous'] = float(np.mean(h))
(HERE / 'coder_tests.json').write_text(json.dumps(OUT, indent=1))
print(json.dumps(OUT['T4'], indent=1))
