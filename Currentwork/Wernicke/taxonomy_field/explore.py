#!/usr/bin/env python3
"""explore.py: EXPLORATORY look (2026-12-13), no hypothesis registered, nothing here is a finding. Question it serves (Cody): the connection between the gradients in the basins, vocabulary granularity and usage.
At a WordNet node p the structure offers k+1 outcomes (the k hyponyms and p itself); granularity G(p) = log2(k+1) is the entropy of the structure-neutral (uniform) split. Usage in a basin b puts a share on each outcome
(share = cumulative count of the child's subtree / total; p's own count is the 'self' outcome); usage entropy U_b(p) = H(shares); concentration C_b(p) = G - U_b = KL(shares || uniform), in bits.
Basin gradient AT the node = Fisher-Rao angle between two basins' shares, d = 2 arccos sum sqrt(p q). Noise floor = the same angle between two halves (alternate texts) of ONE basin, at the same mass scale.
Counting (Resnik-style, no sense disambiguation): a noun's count is split equally over its noun synsets; a synset's count is added to itself and every ancestor once. Mass bins are decades (a binning, not a fit).
Run: VAPMIP/.venv/bin/python explore.py"""
import collections, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0]]
sys.path.insert(0, str(HERE.parent / "typical_steps"))
import typical_steps as T, constructors as K
from nltk.corpus import wordnet as wn

anc_cache, syn_cache = {}, {}
def ancestors(s):
    a = anc_cache.get(s)
    if a is None:
        a = {s} | set(s.closure(lambda x: x.hypernyms() + x.instance_hypernyms()))
        anc_cache[s] = a
    return a
def synsets_of(word):
    r = syn_cache.get(word)
    if r is None:
        lem = wn.morphy(word, "n"); r = wn.synsets(lem, "n") if lem else []
        syn_cache[word] = r
    return r
def count(tagged_texts):
    direct, cum = collections.Counter(), collections.Counter()
    for tt in tagged_texts:
        for sent in tt:
            for w, c in sent:
                if c != "NOUN": continue
                ss = synsets_of(w)
                for s in ss:
                    direct[s] += 1 / len(ss)
                    for a in ancestors(s): cum[a] += 1 / len(ss)
    return direct, cum
def outcomes(p):
    return [p] + sorted(p.hyponyms(), key=lambda s: s.name())
def vec(p, direct, cum):
    return np.array([direct.get(p, 0.0)] + [cum.get(c, 0.0) for c in outcomes(p)[1:]])
def fr(a, b):
    a, b = a / a.sum(), b / b.sum()
    return 2 * math.acos(min(1.0, float(np.sqrt(a * b).sum())))
def kl_uniform(v):
    p = v / v.sum(); k = len(p); nz = p[p > 0]
    return math.log2(k) + float((nz * np.log2(nz)).sum())
BINS = [(10, 100), (100, 1000), (1000, 10000), (10000, 1e12)]
corp = T.load_corpora()
B = {}
for name, texts in corp.items():
    tg = K.tag_corpus(name, texts)
    B[name] = {"full": count(tg), "A": count(tg[0::2]), "B": count(tg[1::2])}
    d, c = B[name]["full"]; print(f"{name}: {len(tg)} texts, noun synsets with count {len(c)}, total noun mass {sum(d.values()):.0f}", flush=True)
names = list(corp)
rng = np.random.default_rng(2026)
out = []
# (1) granularity vs concentration, per basin and mass decade, with the multinomial null (same mass, same k, uniform truth)
out += ["## 1. concentration C = G - U (bits) at nodes with k >= 1 hyponyms, by node mass T (nodes counted once per basin)", "",
        "| basin | mass T | nodes | median G = log2(k+1) | median U | median C | median C of the uniform-truth null at the same T and k | median C / G |", "|---|---|---|---|---|---|---|---|"]
for name in names:
    d, c = B[name]["full"]
    for lo, hi in BINS:
        rows = []
        for p, m in c.items():
            if not (lo <= m < hi) or not p.hyponyms(): continue
            v = vec(p, d, c); T_ = v.sum()
            if T_ <= 0 or (v > 0).sum() < 2: continue
            k1 = len(v); G = math.log2(k1); C_ = kl_uniform(v)
            nul = np.median([kl_uniform(rng.multinomial(int(round(T_)), np.ones(k1) / k1).astype(float) + 1e-300) for _ in range(30)])
            rows.append((G, G - C_, C_, nul))
        if rows:
            r = np.array(rows); out.append(f"| {name} | {lo:.0f}-{hi:.0f} | {len(r)} | {np.median(r[:,0]):.2f} | {np.median(r[:,1]):.2f} | {np.median(r[:,2]):.2f} | {np.median(r[:,3]):.2f} | {np.median(r[:,2] / r[:,0]):.2f} |")
# (2) basin gradient at the node: cross-basin FR vs split-half FR (same mass scale: halves of each)
out += ["", "## 2. basin gradient at a node: Fisher-Rao angle between basins vs the split-half noise floor (both from HALF-basin counts, binned by the smaller node mass)", "",
        "| pair | mass bin | nodes | median cross-basin FR | median split-half FR (basin 1) | median split-half FR (basin 2) | share of nodes with cross > both floors |", "|---|---|---|---|---|---|---|"]
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        x, y = names[i], names[j]
        (dxa, cxa), (dxb, cxb), (dya, cya) = B[x]["A"], B[x]["B"], B[y]["A"]
        (dyb, cyb) = B[y]["B"]
        for lo, hi in BINS:
            rows = []
            for p in set(cxa) & set(cya) & set(cxb) & set(cyb):
                if not p.hyponyms(): continue
                va, vb, wa, wb = vec(p, dxa, cxa), vec(p, dxb, cxb), vec(p, dya, cya), vec(p, dyb, cyb)
                mm = min(va.sum(), vb.sum(), wa.sum(), wb.sum())
                if not (lo <= mm < hi) or (va + vb + wa + wb > 0).sum() < 2: continue
                rows.append((fr(va, wa), fr(va, vb), fr(wa, wb)))
            if rows:
                r = np.array(rows); out.append(f"| {x} vs {y} | {lo:.0f}-{hi:.0f} | {len(r)} | {np.median(r[:,0]):.3f} | {np.median(r[:,1]):.3f} | {np.median(r[:,2]):.3f} | {100*np.mean((r[:,0] > r[:,1]) & (r[:,0] > r[:,2])):.0f} % |")
# (3) a few concrete nodes: shares of the children in each basin
out += ["", "## 3. examples: the five heaviest nodes with the largest cross-basin angle (full basins), shares of the top children", ""]
cands = []
for p in set.intersection(*[set(B[n]["full"][1]) for n in names]):
    if not p.hyponyms(): continue
    vs = [vec(p, *B[n]["full"]) for n in names]
    if min(v.sum() for v in vs) < 200: continue
    cands.append((max(fr(vs[a], vs[b]) for a in range(len(vs)) for b in range(a + 1, len(vs))), p, vs))
for ang, p, vs in sorted(cands, key=lambda x: -x[0])[:5]:
    outs = outcomes(p); out.append(f"**{p.name()}** ({p.definition()[:70]}…) max cross-basin angle {ang:.2f}")
    for n, v in zip(names, vs):
        sh = v / v.sum(); top = sorted(range(len(sh)), key=lambda t: -sh[t])[:4]
        out.append(f"   {n:18s} T={v.sum():7.0f}  " + "  ".join(f"{('SELF' if t == 0 else outs[t].name().split('.')[0])} {100*sh[t]:.0f}%" for t in top))
    out.append("")
(HERE / "explore_output.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
