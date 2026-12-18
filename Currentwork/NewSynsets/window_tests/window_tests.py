#!/usr/bin/env python3
"""window_tests.py -- runs TEST A, B, C exactly as written in PREREG.md + AMENDMENT_1.md (2026-12-18).
Usage: VAPMIP/.venv/bin/python window_tests.py [A|B|C ...]   Writes out_<test>.json next to this file.
Every number printed is COMPUTED. Inputs that equal a label (gold tags, SemCor labels) are named in PREREG.md."""
import sys, json, math, random, collections
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
B_BOOT, SEED = 1000, 20261218
CONTENT = {'NOUN', 'VERB', 'ADJ', 'ADV', 'NUM'}


def is_test(i):
    return i % 5 == 0


# ───────────────────────── TEST A ─────────────────────────
def brown_runs():
    """-> list of (file_index, before_class, after_class, run_classes tuple, run_words tuple)"""
    from nltk.corpus import brown
    out = []
    for fi, fid in enumerate(sorted(brown.fileids())):
        prev = None; run_c = []; run_w = []
        for w, t in brown.tagged_words(fid, tagset='universal'):
            if t in CONTENT:
                if prev is not None:
                    out.append((fi, prev, t, tuple(run_c), tuple(run_w)))
                prev = t; run_c = []; run_w = []
            else:
                run_c.append(t); run_w.append(w.lower())
    return out


def kt_cost(ctx_tr, sym_tr, ctx_te, sym_te, nctx, nsym):
    """held-out bits per symbol. KT (+1/2), alphabet = train alphabet + 1 escape (index nsym = escape)."""
    K = nsym + 1
    M = np.zeros((nctx, K))
    np.add.at(M, (ctx_tr, sym_tr), 1.0)
    N = M.sum(1)
    seen = np.zeros(K, bool); seen[np.unique(sym_tr)] = True
    s = np.where(seen[sym_te], sym_te, nsym)           # unseen in train -> the escape symbol (count 0, charged)
    p = (M[ctx_te, s] + 0.5) / (N[ctx_te] + 0.5 * K)
    return float(-np.log2(p).mean())


def test_A():
    runs = brown_runs()
    n = len(runs)
    fi = np.array([r[0] for r in runs]); te = np.array([is_test(f) for f in fi]); tr = ~te
    cls = sorted({r[1] for r in runs}); ci = {c: i for i, c in enumerate(cls)}
    b = np.array([ci[r[1]] for r in runs]); a = np.array([ci[r[2]] for r in runs])
    res = {'n_runs': n, 'n_train': int(tr.sum()), 'n_test': int(te.sum()), 'classes': cls}
    # A3 run-length shares
    L = np.array([len(r[3]) for r in runs])
    res['A3_length_share'] = {'0': float((L == 0).mean()), '1-3': float(((L >= 1) & (L <= 3)).mean()), '4+': float((L >= 4).mean()),
                              'mean': float(L.mean())}
    for lvl, col in (('R_c', 3), ('R_w', 4)):
        sy = [r[col] for r in runs]
        alpha = {}
        for s_ in (sy[i] for i in np.where(tr)[0]): alpha.setdefault(s_, len(alpha))
        # symbols unseen in train get fresh ids beyond the train alphabet (all map to the escape in kt_cost)
        full = dict(alpha); nsym = len(alpha)
        for s_ in sy: full.setdefault(s_, len(full))
        s = np.array([full[x] for x in sy])
        nb = len(cls)
        ctxs = {'none': np.zeros(n, int), 'b': b, 'a': a, 'ba': b * nb + a}
        nctx = {'none': 1, 'b': nb, 'a': nb, 'ba': nb * nb}
        cost = {}
        for name in ctxs:
            # train alphabet ids are 0..nsym-1; ids >= nsym are unseen -> escape
            s_tr = s[tr]; s_te = np.where(s[te] < nsym, s[te], nsym)
            cost[name] = kt_cost(ctxs[name][tr], s_tr, ctxs[name][te], s_te, nctx[name], nsym)
        res[lvl + '_bits'] = cost
        res[lvl + '_unseen_test_share'] = float((s[te] >= nsym).mean())
        res[lvl + '_alphabet'] = nsym
        res[lvl + '_gain_ba_over_b'] = cost['b'] - cost['ba']
        res[lvl + '_gain_ba_over_a'] = cost['a'] - cost['ba']
        if lvl == 'R_c':                                       # NULL: shuffle a within each b stratum, train and test alike
            rng = np.random.default_rng(SEED)
            null = []
            order_by_b = [np.where(b == k)[0] for k in range(nb)]
            for _ in range(200):
                a2 = a.copy()
                for idx in order_by_b:
                    a2[idx] = a[rng.permutation(idx)]
                c2 = kt_cost((b * nb + a2)[tr], s[tr], (b * nb + a2)[te], np.where(s[te] < nsym, s[te], nsym), nb * nb, nsym)
                null.append(cost['b'] - c2)
            null = np.array(null)
            res['A1_null_gain_ba_over_b'] = {'mean': float(null.mean()), 'p99': float(np.percentile(null, 99)), 'max': float(null.max())}
            res['A1_H'] = {'ba<b': cost['ba'] < cost['b'], 'ba<a': cost['ba'] < cost['a'],
                           'gain>null99': bool(res[lvl + '_gain_ba_over_b'] > np.percentile(null, 99))}
            # A2 noun-before vs verb-before, stratified by a
            N_, V_ = ci['NOUN'], ci['VERB']
            sel = np.where((b == N_) | (b == V_))[0]
            def tv_strat(bl):
                tot = 0.0; wsum = 0
                for k in range(nb):
                    ix = sel[a[sel] == k]
                    if len(ix) == 0: continue
                    nn = ix[bl[ix] == N_]; vv = ix[bl[ix] == V_]
                    if len(nn) == 0 or len(vv) == 0: continue
                    pn = np.bincount(s[nn], minlength=s.max() + 1) / len(nn)
                    pv = np.bincount(s[vv], minlength=s.max() + 1) / len(vv)
                    tot += 0.5 * np.abs(pn - pv).sum() * len(ix); wsum += len(ix)
                return tot / wsum
            obs = tv_strat(b)
            rng = np.random.default_rng(SEED + 1); nl = []
            groups = [sel[a[sel] == k] for k in range(nb)]
            for _ in range(1000):
                b2 = b.copy()
                for g in groups:
                    if len(g): b2[g] = b[rng.permutation(g)]
                nl.append(tv_strat(b2))
            nl = np.array(nl)
            res['A2'] = {'TV_obs': obs, 'null_mean': float(nl.mean()), 'null_p99': float(np.percentile(nl, 99)),
                         'H_A2': bool(obs > np.percentile(nl, 99))}
            # descriptive: top run classes after NOUN vs after VERB (all a)
            for nm, k in (('NOUN', N_), ('VERB', V_)):
                cnt = collections.Counter(runs[i][3] for i in np.where(b == k)[0])
                tot = sum(cnt.values())
                res['A2_top_runs_after_' + nm] = [(' '.join(r) or '(none)', round(c / tot, 4)) for r, c in cnt.most_common(6)]
    return res


# ───────────────────────── TEST B ─────────────────────────
def load_semcor():
    from nltk.corpus import semcor
    from nltk.corpus import wordnet as wn
    from nltk.tree import Tree
    files = []
    for fid in sorted(semcor.fileids()):
        items = []                                              # (surface, gold synset name, lemma name, pos, sentence index)
        for si, sent in enumerate(semcor.tagged_sents(fid, tag='sem')):
            for it in sent:
                if isinstance(it, Tree):
                    lab = it.label()
                    if hasattr(lab, 'synset'):
                        syn = lab.synset()
                        items.append((' '.join(it.leaves()).lower(), syn.name(), lab.name().lower(), syn.pos(), si))
        files.append(items)
    return files, wn


def windows(items, i, W=15):
    """-> (back list of (surface, offset), fwd list, same-sentence flags) for target i; offsets are in CONTENT words."""
    out = []
    for d in range(1, W + 1):
        if i - d >= 0: out.append((items[i - d][0], -d, items[i - d][4] == items[i][4]))
        if i + d < len(items): out.append((items[i + d][0], d, items[i + d][4] == items[i][4]))
    return out


def test_B():
    files, wn = load_semcor()
    cand_cache = {}
    def cands(name, pos):
        k = (name, pos)
        if k not in cand_cache:
            cand_cache[k] = [s.name() for s in wn.synsets(name, pos=pos if pos != 's' else 'a')]
        return cand_cache[k]
    targets = []                                                # (file, i, gold, cands)
    dropped = collections.Counter()
    for f, items in enumerate(files):
        for i, (surf, gold, lem, pos, si) in enumerate(items):
            cs = cands(lem, pos)
            if len(cs) < 2: dropped['unambiguous'] += 1; continue
            if gold not in cs: dropped['gold_not_in_candidates'] += 1; continue
            targets.append((f, i, gold, cs))
    tr_t = [t for t in targets if not is_test(t[0])]; te_t = [t for t in targets if is_test(t[0])]
    # training tables
    prior = collections.Counter()
    tabs = {k: collections.defaultdict(collections.Counter) for k in ('bag', 'off', 'sent', 'back', 'fwd')}
    for f, i, gold, cs in tr_t:
        prior[gold] += 1
        for c, d, same in windows(files[f], i):
            tabs['bag'][gold][c] += 1
            tabs['off'][gold][(c, d)] += 1
            if same: tabs['sent'][gold][c] += 1
            (tabs['back'] if d < 0 else tabs['fwd'])[gold][c] += 1
    V = {k: len({x for cn in tabs[k].values() for x in cn}) for k in tabs}
    T = {k: {s: sum(cn.values()) for s, cn in tabs[k].items()} for k in tabs}

    def lp_prior(s, cs):
        return math.log((prior[s] + .5) / (sum(prior[x] for x in cs) + .5 * len(cs)))
    def lp_ctx(kind, s, keys):
        cn = tabs[kind].get(s); Ts = T[kind].get(s, 0); den = Ts + .5 * (V[kind] + 1)
        return sum(math.log(((cn[k] if cn else 0) + .5) / den) for k in keys)
    rng = random.Random(SEED)
    pos_in_te = list(range(len(te_t)))
    models = ['M0_first', 'M1_prior', 'M2_bag', 'M2b_back', 'M2f_fwd', 'M3_offset', 'M4_sentence', 'M5_control']
    corr = {m: collections.defaultdict(int) for m in models}; cnt = collections.defaultdict(int)
    bysense = {m: collections.defaultdict(lambda: [0, 0]) for m in models}
    bypos = {m: collections.defaultdict(lambda: [0, 0]) for m in models}
    for n_, (f, i, gold, cs) in enumerate(te_t):
        w = windows(files[f], i)
        keys = {'bag': [c for c, d, s in w], 'off': [(c, d) for c, d, s in w], 'sent': [c for c, d, s in w if s],
                'back': [c for c, d, s in w if d < 0], 'fwd': [c for c, d, s in w if d > 0]}
        j = rng.choice(pos_in_te)
        while j == n_ and len(te_t) > 1: j = rng.choice(pos_in_te)
        wj = windows(files[te_t[j][0]], te_t[j][1])
        keys_ctl = [c for c, d, s in wj]
        pri = {s: lp_prior(s, cs) for s in cs}
        pred = {'M0_first': cs[0], 'M1_prior': max(cs, key=lambda s: (pri[s], -cs.index(s)))}
        for nm, kind, ks in (('M2_bag', 'bag', keys['bag']), ('M2b_back', 'back', keys['back']), ('M2f_fwd', 'fwd', keys['fwd']),
                             ('M3_offset', 'off', keys['off']), ('M4_sentence', 'sent', keys['sent']), ('M5_control', 'bag', keys_ctl)):
            pred[nm] = max(cs, key=lambda s: (pri[s] + lp_ctx(kind, s, ks), -cs.index(s)))
        cnt[f] += 1
        nb = '2' if len(cs) == 2 else ('3-5' if len(cs) <= 5 else '6+')
        for m in models:
            ok = pred[m] == gold
            corr[m][f] += ok
            bysense[m][nb][0] += ok; bysense[m][nb][1] += 1
            pp = files[f][i][3]; pp = 'a' if pp == 's' else pp
            bypos[m][pp][0] += ok; bypos[m][pp][1] += 1
    fids = sorted(cnt)
    N = np.array([cnt[f] for f in fids], float)
    C = {m: np.array([corr[m][f] for f in fids], float) for m in models}
    res = {'targets_total': len(targets), 'train': len(tr_t), 'test': len(te_t), 'test_files': len(fids), 'dropped': dict(dropped),
           'context_vocab': V, 'accuracy': {m: float(C[m].sum() / N.sum()) for m in models},
           'by_senses': {m: {k: round(v[0] / v[1], 4) for k, v in bysense[m].items()} for m in models},
           'by_pos_acc_and_n': {m: {k: [round(v[0] / v[1], 4), v[1]] for k, v in bypos[m].items()} for m in models}}
    rng2 = np.random.default_rng(SEED)
    idx = rng2.integers(0, len(fids), (B_BOOT, len(fids)))
    def diff(m1, m2):
        d = ((C[m1][idx].sum(1) / N[idx].sum(1)) - (C[m2][idx].sum(1) / N[idx].sum(1)))
        return {'obs': float(C[m1].sum() / N.sum() - C[m2].sum() / N.sum()), 'lo': float(np.percentile(d, 2.5)), 'hi': float(np.percentile(d, 97.5))}
    res['paired'] = {'B1 M2-M1': diff('M2_bag', 'M1_prior'), 'B2 M2-M5': diff('M2_bag', 'M5_control'), 'B3 M3-M2': diff('M3_offset', 'M2_bag'),
                     'B4 M2-M4': diff('M2_bag', 'M4_sentence'), 'B5a M2-M2b': diff('M2_bag', 'M2b_back'), 'B5b M2-M2f': diff('M2_bag', 'M2f_fwd'),
                     'extra M1-M0': diff('M1_prior', 'M0_first'), 'extra M5-M1': diff('M5_control', 'M1_prior')}
    return res


# ───────────────────────── TEST C ─────────────────────────
COP = set('is are was were be been being am seem seems seemed remain remains remained become becomes became look looks looked feel feels felt'.split())
NARR = ['fiction', 'adventure', 'romance', 'mystery', 'science_fiction']
DISS = ['learned', 'government']


def test_C():
    from nltk.corpus import brown
    per = {}
    for cat in brown.categories():
        for fid in brown.fileids(categories=cat):
            toks = [(w.lower(), t) for w, t in brown.tagged_words(fid, tagset='universal') if t in CONTENT]
            nn = pred = attr = 0
            for k in range(len(toks) - 2):
                if toks[k][1] == 'NOUN':
                    nn += 1
                    if toks[k + 1][1] == 'VERB' and toks[k + 1][0] in COP and toks[k + 2][1] == 'ADJ': pred += 1
                if toks[k][1] == 'ADJ' and toks[k + 1][1] == 'NOUN': attr += 1
            per[fid] = (cat, nn, pred, attr)
    res = {'rates_per_1000_nouns': {}}
    for cat in brown.categories():
        v = [x for x in per.values() if x[0] == cat]
        nn = sum(x[1] for x in v)
        res['rates_per_1000_nouns'][cat] = {'files': len(v), 'predicate': round(1000 * sum(x[2] for x in v) / nn, 2), 'attributive': round(1000 * sum(x[3] for x in v) / nn, 2)}
    gA = [x for x in per.values() if x[0] in NARR]; gB = [x for x in per.values() if x[0] in DISS]
    rng = np.random.default_rng(SEED)
    for nm, col in (('predicate', 2), ('attributive', 3)):
        def rate(g, ix): return 1000 * sum(g[i][col] for i in ix) / sum(g[i][1] for i in ix)
        obs = rate(gB, range(len(gB))) - rate(gA, range(len(gA)))
        d = []
        for _ in range(B_BOOT):
            ia = rng.integers(0, len(gA), len(gA)); ib = rng.integers(0, len(gB), len(gB))
            d.append(rate(gB, ib) - rate(gA, ia))
        res['H_C_' + nm + ' (dissertation - narrative)'] = {'obs': round(obs, 3), 'lo': round(float(np.percentile(d, 2.5)), 3), 'hi': round(float(np.percentile(d, 97.5)), 3),
                                                            'narr_files': len(gA), 'diss_files': len(gB)}
    return res


if __name__ == '__main__':
    which = sys.argv[1:] or ['A', 'B', 'C']
    for w in which:
        r = {'A': test_A, 'B': test_B, 'C': test_C}[w]()
        (HERE / f'out_{w}.json').write_text(json.dumps(r, indent=1, default=str))
        print(f'== TEST {w}'); print(json.dumps(r, indent=1, default=str))
