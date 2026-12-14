#!/usr/bin/env python3
"""placebo.py: EXPLORATORY (2026-12-13), no hypothesis registered. Where does the usage-concentration ratio C/G ≈ ½ (explore_output.md) come from? Two placebos on the SAME counts:
P1 shuffle the observed noun-synset masses among the observed support (the mass-to-node alignment is destroyed, the support stays);
P2 shuffle the masses AND draw the support at random from all noun synsets (only the tree shape, the mass distribution and the support SIZE remain).
If the ratio survives a placebo, it is a property of tree shape and heavy-tailed word frequency, not of what the words mean. Same equal-split counting as explore.py; seed 2026."""
import math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
src = (HERE / "explore.py").read_text().split("BINS = ")[0]
exec(compile(src, "explore_defs", "exec"))
rng = np.random.default_rng(2026)
ALL = list(wn.all_synsets("n"))
def cum_from(direct):
    cum = collections.Counter()
    for s, m in direct.items():
        for a in ancestors(s): cum[a] += m
    return cum
_desc = {}
def descendants(s):
    d = _desc.get(s)
    if d is None:
        d = set()
        for c in s.hyponyms() + s.instance_hyponyms(): d.add(c); d |= descendants(c)
        _desc[s] = d
    return d
def kl_sub(direct, cum, lo=100, hi=1e12):
    """median over nodes of KL(usage share || subtree-size prior), bits (the departure of usage from the structure-only expectation)"""
    out = []
    for p, m in cum.items():
        if not (lo <= m < hi) or not p.hyponyms(): continue
        v = vec(p, direct, cum)
        if v.sum() <= 0 or (v > 0).sum() < 2: continue
        w = np.array([1.0] + [1.0 + len(descendants(c)) for c in outcomes(p)[1:]]); pi = w / w.sum(); q = v / v.sum(); nz = q > 0
        out.append(float((q[nz] * np.log2(q[nz] / pi[nz])).sum()))
    return float(np.median(out)) if out else float("nan")
def stats(direct, cum, lo=100, hi=1e12):
    G, U, R = [], [], []
    for p, m in cum.items():
        if not (lo <= m < hi) or not p.hyponyms(): continue
        v = vec(p, direct, cum)
        if v.sum() <= 0 or (v > 0).sum() < 2: continue
        g = math.log2(len(v)); q = v / v.sum(); q = q[q > 0]; u = float(-(q * np.log2(q)).sum())
        G.append(g); U.append(u); R.append((g - u) / g)
    G, U = np.array(G), np.array(U)
    return len(G), float(np.median(R)), float(np.polyfit(G, U, 1)[0]) if len(G) > 5 else float("nan")
out = ["| basin | version | nodes with mass >= 100 | median C/G | slope of U on G | median KL(usage ‖ subtree-size prior), bits |", "|---|---|---|---|---|---|"]
for name, texts in T.load_corpora().items():
    direct, cum = count(K.tag_corpus(name, texts))
    keys, vals = list(direct), np.array(list(direct.values()))
    n, r, b = stats(direct, cum); out.append(f"| {name} | REAL | {n} | {r:.3f} | {b:.3f} | {kl_sub(direct, cum):.3f} |")
    p1 = dict(zip(keys, rng.permutation(vals))); c1 = cum_from(p1); n, r, b = stats(p1, c1); out.append(f"| {name} | P1 shuffled masses, observed support | {n} | {r:.3f} | {b:.3f} | {kl_sub(p1, c1):.3f} |")
    sup = rng.choice(len(ALL), size=len(keys), replace=False); p2 = {ALL[i]: m for i, m in zip(sup, rng.permutation(vals))}
    c2 = cum_from(p2); n, r, b = stats(p2, c2); out.append(f"| {name} | P2 shuffled masses, random support | {n} | {r:.3f} | {b:.3f} | {kl_sub(p2, c2):.3f} |")
    print("\n".join(out[-3:]), flush=True)
(HERE / "placebo_output.md").write_text("\n".join(out) + "\n")
