#!/usr/bin/env python3
"""gather_test3.py — the topic-fair test. Words used in >25 % of the basin's entries (ubiquitous: 'argue', 'claim', 'view' ...) are
removed from BOTH the candidates and the answer, so a plain frequency list cannot win by serving generic vocabulary.
Same basin, same 8 held-out entries, same seed as gather_test.py.  Compared at equal size: hop<=1 in band 2, convergence ranking,
frequency ranking, band-matched random (all restricted to non-ubiquitous, in-band words)."""
import json, math, random
from collections import Counter, defaultdict
import numpy as np
from gather_test import *   # noqa
def run(n_basin=60, n_target=8, seed=2026, ubiq=0.25):
    hz = H.Harness(); names = sorted(p.stem for p in SEP.glob("*.html") if "__supplement" not in p.stem)
    rng = random.Random(seed); pick = rng.sample(names, n_basin + n_target); basin_names, target_names = pick[:n_basin], pick[n_basin:]
    cnt, doc, ntok = Counter(), Counter(), 0
    for n in basin_names:
        _, pre, m = split_entry((SEP / (n + ".html")).read_bytes(), hz); ls = lemmas_of(pre + "\n" + m); cnt.update(ls); doc.update(set(ls)); ntok += len(ls)
    V = sorted(cnt); lf = {w: math.log10(cnt[w] / ntok) for w in V}
    mu = sum(cnt[w] * lf[w] for w in V) / ntok; sd = math.sqrt(sum(cnt[w] * (lf[w] - mu) ** 2 for w in V) / ntok); z = {w: (lf[w] - mu) / sd for w in V}
    U = {w for w in V if doc[w] > ubiq * n_basin}; pool = [w for w in V if abs(z[w]) <= 2 and w not in U]; pools = set(pool)
    print(f"ubiquitous (> {ubiq:.0%} of {n_basin} entries): {len(U)} lemmas; in-band non-ubiquitous pool: {len(pool)} lemmas")
    per = defaultdict(list)
    for n in target_names:
        title, pre, m = split_entry((SEP / (n + ".html")).read_bytes(), hz)
        plem = list(dict.fromkeys(lemmas_of(title + ". " + pre)))
        ans = {w for w in set(lemmas_of(m)) - set(plem) if wn.synsets(w)} - U
        P = lambda S: len(S & ans) / max(1, len(S)); R = lambda S: len(S & ans) / max(1, len(ans & pools))
        rb = lambda size: float(np.mean([P(set(rng.sample(pool, min(size, len(pool))))) for _ in range(30)]))
        base = len(ans & pools) / len(pool)
        _, layers = hood(plem, 1)
        lw = []; first = set()
        for L in layers:
            ws = {l.name().lower() for s in L for l in s.lemmas() if "_" not in l.name() and "-" not in l.name()} - first - set(plem); first |= ws; lw.append(ws & pools)
        near = lw[0] | lw[1]
        score = Counter()
        for p in plem:
            Cp, _ = hood([p], 2)
            for w in Cp & pools:
                if w not in plem: score[w] += 1
        K = len(near)
        sets = {"hop<=1 (in band, non-ubiq)": near,
                "convergence top-K (K=|hop<=1|)": {w for w, _ in score.most_common(K)},
                "frequency top-K (K=|hop<=1|)": set(sorted(pools - set(plem), key=lambda w: -cnt[w])[:K]),
                "hop<=1 AND convergence>=2": {w for w in near if score[w] >= 2},
                "hop<=1 AND convergence>=3": {w for w in near if score[w] >= 3}}
        for k, S in sets.items():
            per[k].append((len(S), P(S), R(S), rb(len(S)), base))
    print("mean over %d held-out entries (topic-specific answers only):" % len(target_names))
    print("  %-34s %6s | %9s | %6s | %10s | lift vs band-random" % ("candidate set", "size", "precision", "recall", "band-rand"))
    out = {}
    for k, v in per.items():
        a = np.array(v, float).mean(axis=0); out[k] = a.tolist()
        print(f"  {k:34s} {a[0]:6.0f} | {a[1]:9.3f} | {a[2]:6.3f} | {a[3]:10.3f} | x{a[1]/max(1e-9,a[3]):.2f}")
    json.dump(out, open("gather_test3.json", "w"), indent=1)
run()
