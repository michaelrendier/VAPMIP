#!/usr/bin/env python3
"""test_D.py -- TEST D exactly as written in chase_D.py (POST-HOC variant of test_D.py with a different estimator). Writes out_D_ppmc.json."""
import sys, json, math, collections, glob
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import wordnet_boxkite as wb
from nltk.corpus import wordnet as wn, semcor
from nltk.tree import Tree
SEED = 20261218
VN = HERE.parents[2] / 'datasets' / 'verbnet' / 'verbnet3.4'

# ── VerbNet: synset -> fields (subclasses inherit ancestors' frames and roles) ──
syn_top = collections.defaultdict(set); syn_all = collections.defaultdict(set)
syn_prep = collections.defaultdict(set); syn_role = collections.defaultdict(set); syn_pred = collections.defaultdict(set)
cls_info = {}
def walk(c, top, inh_roles, inh_preps, inh_preds):
    cid = c.get('ID')
    roles = set(inh_roles) | {t.get('type') for t in c.findall('THEMROLES/THEMROLE')}
    preps = set(inh_preps); preds = set(inh_preds)
    for f in c.findall('FRAMES/FRAME'):
        for p in f.findall('SYNTAX/PREP'):
            for w in (p.get('value') or '').split(): preps.add(w.lower())
        for p in f.findall('SEMANTICS/PRED'): preds.add(p.get('value'))
    cls_info[cid] = (top, roles, preps, preds)
    for m in c.findall('MEMBERS/MEMBER'):
        for k in (m.get('wn') or '').split():
            try: lem = wn.lemma_from_key(k + '::')
            except Exception: continue
            s = lem.synset().name()
            syn_top[s].add(top); syn_all[s].add(cid); syn_role[s] |= roles; syn_prep[s] |= preps; syn_pred[s] |= preds
    for s in c.findall('SUBCLASSES/VNSUBCLASS'): walk(s, top, roles, preps, preds)
for fn in sorted(glob.glob(str(VN / '*.xml'))):
    r = ET.parse(fn).getroot(); walk(r, r.get('ID'), set(), set(), set())
FIELD = {'vn_top': lambda s: tuple(sorted(syn_top[s])), 'vn_fine': lambda s: tuple(sorted(syn_all[s])),
         'vn_prep': lambda s: tuple(sorted(syn_prep[s])), 'vn_role': lambda s: tuple(sorted(syn_role[s])), 'vn_pred': lambda s: tuple(sorted(syn_pred[s]))}
res = {'verbnet_linked_synsets': len(syn_top)}

def H(counter):
    n = sum(counter.values()); return -sum(c / n * math.log2(c / n) for c in counter.values())
# ── D1 ──
linked = sorted(syn_top)
D1 = {}
w19 = {s: tuple(wb.raw_context_vector(wn.synset(s))) for s in linked}
D1['wn19'] = {'distinct': len(set(w19.values())), 'entropy_bits': H(collections.Counter(w19.values()))}
for k, f in FIELD.items():
    c = collections.Counter(f(s) for s in linked); D1[k] = {'distinct': len(c), 'entropy_bits': H(c)}
res['D1_linked_verb_synsets'] = {'n': len(linked), 'fields': D1}
# ── D2 ──
def mi(xs, ys):
    jc = collections.Counter(zip(xs, ys)); cx = collections.Counter(xs); cy = collections.Counter(ys); n = len(xs)
    return sum(c / n * math.log2((c / n) / ((cx[x] / n) * (cy[y] / n))) for (x, y), c in jc.items())
xs = [w19[s] for s in linked]; ys = [FIELD['vn_top'](s) for s in linked]
obs = mi(xs, ys); rng = np.random.default_rng(SEED); nulls = []
for _ in range(200):
    nulls.append(mi(xs, [ys[i] for i in rng.permutation(len(ys))]))
res['D2'] = {'MI_bits': obs, 'H_vn_top': H(collections.Counter(ys)), 'MI_over_H_vn': obs / H(collections.Counter(ys)),
             'null_mean': float(np.mean(nulls)), 'null_p99': float(np.percentile(nulls, 99))}

# ── D3: the next token in the SemCor stream ──
toks = []                                                       # per file: list of tokens ('L', surf, synset, lemma, pos) or ('U', word)
for fid in sorted(semcor.fileids()):
    seq = []
    for sent in semcor.tagged_sents(fid, tag='sem'):
        for it in sent:
            if isinstance(it, Tree):
                lab = it.label()
                if hasattr(lab, 'synset'):
                    syn = lab.synset(); seq.append(('L', ' '.join(it.leaves()).lower(), syn.name(), lab.name().lower(), 'a' if syn.pos() == 's' else syn.pos()))
                else: seq.append(('U', ' '.join(it.leaves()).lower()))
            else:
                for w in it: seq.append(('U', str(w).lower()))
        seq.append(('E',))
    toks.append(seq)
rows = collections.defaultdict(list)                            # pos -> list of (file, ctxdict, y)
lexc = {}; wcache = {}
def w19of(s):
    if s not in wcache: wcache[s] = tuple(wb.raw_context_vector(wn.synset(s)))
    return wcache[s]
for f, seq in enumerate(toks):
    for t, x in enumerate(seq):
        if x[0] != 'L' or x[4] not in 'nv': continue
        nxt = seq[t + 1] if t + 1 < len(seq) else ('E',)
        y = '<END>' if nxt[0] == 'E' else (nxt[1] if nxt[0] == 'U' else '<content:%s>' % nxt[4])
        pos, s = x[4], x[2]
        if pos == 'v':
            if s not in syn_top: continue
            c = {'none': 0, 'lemma': x[3], 'wn19': w19of(s)}
            for k, fn in FIELD.items(): c[k] = fn(s)
        else:
            if s not in lexc: lexc[s] = wn.synset(s).lexname()
            c = {'none': 0, 'lemma': x[3], 'wn19': w19of(s), 'lexname': lexc[s]}
        rows[pos].append((f, c, y))

def is_test(f): return f % 5 == 2
def kt_bits(ctx_tr, y_tr, ctx_te, y_te):
    """POST-HOC variant (chase_D.py): PPM method C blending of the context's counts with the unigram (Moffat 1990; no constants).
    P(y|c) = n(c,y)/(N_c+d_c) + d_c/(N_c+d_c) * P0(y); unseen context -> P0; P0 = KT unigram with an escape for unseen y."""
    ci = {}; yi = {}
    for c in ctx_tr: ci.setdefault(c, len(ci))
    for y in y_tr: yi.setdefault(y, len(yi))
    K = len(yi)
    M = np.zeros((len(ci) + 1, K + 1))
    np.add.at(M, ([ci[c] for c in ctx_tr], [yi[y] for y in y_tr]), 1.0)
    uni = M.sum(0); P0 = (uni + .5) / (uni.sum() + .5 * (K + 1))
    N = M.sum(1); d = (M > 0).sum(1)
    cte = np.array([ci.get(c, len(ci)) for c in ctx_te]); yte = np.array([yi.get(y, K) for y in y_te])
    denom = np.where(N[cte] + d[cte] > 0, N[cte] + d[cte], 1.0)
    p = M[cte, yte] / denom + (d[cte] / denom) * P0[yte]
    p = np.where(N[cte] == 0, P0[yte], p)
    return -np.log2(p), len(ci)

D3 = {}
for pos, preds in (('v', ['none', 'lemma', 'wn19', 'vn_top', 'vn_fine', 'vn_prep', 'vn_role', 'vn_pred']), ('n', ['none', 'lemma', 'wn19', 'lexname'])):
    R = rows[pos]; F = np.array([r[0] for r in R]); te = np.array([is_test(f) for f in F]); tr = ~te
    Y = [r[2] for r in R]; Ytr = [Y[i] for i in np.where(tr)[0]]; Yte = [Y[i] for i in np.where(te)[0]]
    Fte = F[te]; fids = sorted(set(Fte))
    out = {'tokens': len(R), 'test_tokens': int(te.sum())}; per = {}
    for pr in preds:
        C = [r[1][pr] for r in R]
        cost, nctx = kt_bits([C[i] for i in np.where(tr)[0]], Ytr, [C[i] for i in np.where(te)[0]], Yte)
        per[pr] = cost; out[pr] = {'bits': float(cost.mean()), 'contexts_train': nctx}
        if pr != 'none':
            rng = np.random.default_rng(SEED + __import__("zlib").crc32(pr.encode()) % 1000); nl = []
            for _ in range(50):
                perm = rng.permutation(len(C)); Cp = [C[i] for i in perm]
                cc, _ = kt_bits([Cp[i] for i in np.where(tr)[0]], Ytr, [Cp[i] for i in np.where(te)[0]], Yte); nl.append(cc.mean())
            nl = np.array(nl); gain = out['none']['bits'] - out[pr]['bits']; nullgain = out['none']['bits'] - nl
            out[pr].update({'gain': gain, 'null_gain_mean': float(nullgain.mean()), 'null_gain_p99': float(np.percentile(nullgain, 99)),
                            'adjusted_gain': gain - float(nullgain.mean()), 'above_null_p99': bool(gain > np.percentile(nullgain, 99))})
    # paired bootstrap over files for adjusted-gain differences
    idx = np.random.default_rng(SEED).integers(0, len(fids), (1000, len(fids)))
    fi = {f: np.where(Fte == f)[0] for f in fids}
    def per_file(cost): return np.array([cost[fi[f]].sum() for f in fids]), np.array([len(fi[f]) for f in fids], float)
    def paired(a, b):                                           # bits(b) - bits(a): positive means a is cheaper than b
        ca, n = per_file(per[a]); cb, _ = per_file(per[b])
        d = (cb[idx].sum(1) - ca[idx].sum(1)) / n[idx].sum(1)
        return {'obs': float((cb.sum() - ca.sum()) / n.sum()), 'lo': float(np.percentile(d, 2.5)), 'hi': float(np.percentile(d, 97.5))}
    if pos == 'v':
        out['paired_bits_saved_vn_top_vs_wn19'] = paired('vn_top', 'wn19')
        out['paired_bits_saved_lemma_vs_vn_top'] = paired('lemma', 'vn_top')
    else:
        out['paired_bits_saved_wn19_vs_lexname'] = paired('wn19', 'lexname')
    D3[pos] = out
res['D3'] = D3
(HERE / 'out_D_ppmc.json').write_text(json.dumps(res, indent=1, default=str)); print(json.dumps(res, indent=1, default=str))
