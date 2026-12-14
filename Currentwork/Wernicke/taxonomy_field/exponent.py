#!/usr/bin/env python3
"""exponent.py: EXPLORATORY (2026-12-13), no hypothesis registered. At a WordNet node with n = k+1 outcomes the usage entropy U (bits) in a basin; 2^U is the effective number of outcomes used.
If U = beta * log2(n) then 2^U = n^beta. This script estimates beta per basin and mass decade by ordinary least squares of U on G = log2(n), with a bootstrap over nodes, and shows the slope
a plug-in entropy would give for a UNIFORM truth and for a Zipf-2 truth sampled at the same mass (so the finite-sample bias of the estimator is visible). Same counting as explore.py (equal split over senses)."""
import math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
src = (HERE / "explore.py").read_text().split("BINS = ")[0]          # the shared definitions (counting, vec, ...) up to the analysis; nothing is changed
exec(compile(src, "explore_defs", "exec"))
rng = np.random.default_rng(2026)
def plug_in_U(v):
    p = v / v.sum(); p = p[p > 0]; return float(-(p * np.log2(p)).sum())
corp = T.load_corpora(); out = ["| basin | mass T | nodes | slope beta of U on G [95 % bootstrap] | intercept | slope if the truth were UNIFORM (same T, k) | slope if the truth were Zipf s=2 (same T, k) |", "|---|---|---|---|---|---|---|"]
for name, texts in corp.items():
    d, c = count(K.tag_corpus(name, texts))
    for lo, hi in [(100, 1000), (1000, 1e12)]:
        G, U, TT = [], [], []
        for p, m in c.items():
            if not (lo <= m < hi) or not p.hyponyms(): continue
            v = vec(p, d, c)
            if v.sum() <= 0 or (v > 0).sum() < 2: continue
            G.append(math.log2(len(v))); U.append(plug_in_U(v)); TT.append(v.sum())
        if len(G) < 20: continue
        G, U, TT = np.array(G), np.array(U), np.array(TT)
        ols = lambda g, u: np.polyfit(g, u, 1)
        b, a = ols(G, U)
        bs = [ols(G[i], U[i])[0] for i in (rng.integers(0, len(G), len(G)) for _ in range(300))]
        def sim(shape):
            Us = []
            for g, t in zip(G, TT):
                n = int(round(2 ** g)); w = shape(n); Us.append(plug_in_U(rng.multinomial(int(round(t)), w / w.sum()).astype(float)))
            return ols(G, np.array(Us))[0]
        out.append(f"| {name} | {lo:.0f}+ | {len(G)} | {b:.3f} [{np.percentile(bs, 2.5):.3f}, {np.percentile(bs, 97.5):.3f}] | {a:+.2f} | {sim(lambda n: np.ones(n)):.3f} | {sim(lambda n: 1 / np.arange(1, n + 1) ** 2.0):.3f} |")
        print(out[-1], flush=True)
(HERE / "exponent_output.md").write_text("\n".join(out) + "\n")
