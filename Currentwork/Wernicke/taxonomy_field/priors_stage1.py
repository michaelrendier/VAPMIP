#!/usr/bin/env python3
"""priors_stage1.py: PREREG_4_priors.md, stage 1 (subtree-size prior vs uniform). Run: VAPMIP/.venv/bin/python priors_stage1.py -> priors_stage1_output.md"""
import collections, math, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
src = (HERE / "explore.py").read_text().split("BINS = ")[0]
exec(compile(src, "explore_defs", "exec"))                      # T, K, wn, ancestors, synsets_of, outcomes, vec  (counting helpers shared with explore.py)
rng = np.random.default_rng(2026)
_desc = {}
def descendants(s):
    d = _desc.get(s)
    if d is None:
        d = set()
        for c in s.hyponyms() + s.instance_hyponyms():
            d.add(c); d |= descendants(c)
        _desc[s] = d
    return d
def size(s): return 1 + len(descendants(s))
def count(tagged_texts, mode):
    direct, cum = collections.Counter(), collections.Counter(); kept = total = 0
    for tt in tagged_texts:
        for sent in tt:
            for w, c in sent:
                if c != "NOUN": continue
                ss = synsets_of(w)
                if not ss: continue
                total += 1
                if mode == "M" and len(ss) != 1: continue
                kept += 1
                for s in ss:
                    direct[s] += 1 / len(ss)
                    for a in ancestors(s): cum[a] += 1 / len(ss)
    return direct, cum, kept, total
def node_scores(p, dt, ct):
    v = vec(p, dt, ct); n = len(v); N = float(v.sum())
    w = np.array([1.0] + [float(size(c)) for c in outcomes(p)[1:]]); pi_sub = w / w.sum()
    assert abs(pi_sub.sum() - 1) < 1e-12
    bits_u = N * math.log2(n)
    bits_s = float(-(v * np.log2(pi_sub)).sum())
    return N, bits_u, bits_s, v, pi_sub
def boot(rows):
    N = np.array([r[0] for r in rows]); bu = np.array([r[1] for r in rows]); bs = np.array([r[2] for r in rows])
    d = []
    for _ in range(300):
        i = rng.integers(0, len(rows), len(rows)); d.append((bu[i].sum() - bs[i].sum()) / N[i].sum())
    return (bu.sum() - bs.sum()) / N.sum(), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5)), bu.sum() / N.sum(), bs.sum() / N.sum()
corp = T.load_corpora(); out = ["# taxonomy_field test 4, stage 1: subtree-size prior vs uniform (PREREG_4_priors.md, committed 1bb354c before the run)", "",
    "CE in bits per test token at the scored nodes; Δ = CE(uniform) − CE(subtree size) (positive: the subtree prior predicts the held-out basin's shares better). Range: bootstrap over nodes.", "",
    "| corpus | counting | noun tokens kept | nodes scored | test tokens | CE uniform | CE subtree | **Δ [95 %]** | verdict (range excludes 0 and Δ>0) |", "|---|---|---|---|---|---|---|---|---|"]
dec = ["", "## Δ by test-mass decade (descriptive, H2)", "", "| corpus | counting | test mass at the node | nodes | Δ [95 %] |", "|---|---|---|---|---|"]
wins = {"M": 0, "E": 0}; sane = []
for name, texts in corp.items():
    tg = K.tag_corpus(name, texts); A, B = tg[0::2], tg[1::2]
    for mode in ("M", "E"):
        dtr, ctr, _, _ = count(A, mode); dte, cte, kept, total = count(B, mode)
        rows, bands = [], collections.defaultdict(list)
        for p in set(ctr):
            if not p.hyponyms() or ctr[p] < 10: continue
            N, bu, bs, v, pi = node_scores(p, dte, cte)
            if N < 10: continue
            rows.append((N, bu, bs)); bands[0 if N < 100 else 1 if N < 1000 else 2].append((N, bu, bs))
        d, lo, hi, cu, cs = boot(rows); ok = lo > 0
        wins[mode] += ok
        out.append(f"| {name} | {mode} | {100*kept/total:.0f} % | {len(rows)} | {sum(r[0] for r in rows):.0f} | {cu:.3f} | {cs:.3f} | **{d:+.3f} [{lo:+.3f}, {hi:+.3f}]** | {'Δ>0, holds' if ok else 'does not hold'} |")
        for b, lab in ((0, "10-100"), (1, "100-1000"), (2, "1000+")):
            if len(bands[b]) >= 5:
                dd, l, h, _, _ = boot(bands[b]); dec.append(f"| {name} | {mode} | {lab} | {len(bands[b])} | {dd:+.3f} [{l:+.3f}, {h:+.3f}] |")
        if name == "horror" and mode == "M":                  # registered sanity: the scorer tells a subtree-drawn basin from a uniform-drawn one
            s_sub, s_uni = [], []
            for p in list(ctr)[:4000]:
                if not p.hyponyms() or ctr[p] < 10: continue
                N, bu, bs, v, pi = node_scores(p, dte, cte)
                if N < 10: continue
                n = len(pi)
                for draw, store in ((pi, s_sub), (np.ones(n) / n, s_uni)):
                    c = rng.multinomial(200, draw).astype(float)
                    store.append((200.0, 200 * math.log2(n), float(-(c * np.log2(pi)).sum())))
            ds, du = boot(s_sub)[0], boot(s_uni)[0]
            sane = [f"synthetic basin drawn FROM the subtree prior: Δ = {ds:+.3f} (must be > 0): {'pass' if ds > 0 else 'FAIL'}", f"synthetic basin drawn FROM uniform: Δ = {du:+.3f} (must be < 0): {'pass' if du < 0 else 'FAIL'}"]
out += ["", f"**H1 verdict:** the subtree-size prior beats uniform (range excludes 0) in {wins['M']}/4 corpora under M and {wins['E']}/4 under E → **{'HOLDS' if wins['M'] >= 3 and wins['E'] >= 3 else 'FAILS'}** (registered: ≥ 3 of 4 under BOTH counting modes).", "", "Sanity (registered): " + "; ".join(sane) + "; Σπ = 1 asserted at every node scored; the uniform CE is N·log₂ n by construction."] + dec
(HERE / "priors_stage1_output.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
