#!/usr/bin/env python3
"""gather_test2.py — follow-up controls to gather_test.py (same basin, same 8 held-out entries, same seed).
Q1  Does WordNet closeness carry information BEYOND the usage band?  (precision of R<r>+band vs random words of the SAME band, same size)
Q2  Is 'closer' better?  precision of the words first reached at hop 1, 2, 3 (inside band 2) vs band-matched random.
Q3  CONVERGENCE ('rain falls toward the crater'): score(word) = how many DIFFERENT prompt lemmas reach it within 2 hops.
    Take the top-K by score (inside band 2) and compare with the top-K by frequency inside band 2 and band-matched random.
All numbers computed; nothing fitted (K are round sizes, bands are Cody's SD 1/2)."""
import json, math, random, sys
from collections import Counter, defaultdict
import numpy as np
from gather_test import *   # noqa

def run(n_basin=60, n_target=8, seed=2026):
    hz = H.Harness()
    names = sorted(p.stem for p in SEP.glob("*.html") if "__supplement" not in p.stem)
    rng = random.Random(seed); pick = rng.sample(names, n_basin + n_target)
    basin_names, target_names = pick[:n_basin], pick[n_basin:]
    cnt, ntok = Counter(), 0
    for n in basin_names:
        _, pre, m = split_entry((SEP / (n + ".html")).read_bytes(), hz); ls = lemmas_of(pre + "\n" + m); cnt.update(ls); ntok += len(ls)
    V = sorted(cnt); lf = {w: math.log10(cnt[w] / ntok) for w in V}
    mu = sum(cnt[w] * lf[w] for w in V) / ntok; sd = math.sqrt(sum(cnt[w] * (lf[w] - mu) ** 2 for w in V) / ntok)
    z = {w: (lf[w] - mu) / sd for w in V}
    band2 = [w for w in V if abs(z[w]) <= 2]; band2s = set(band2)
    per = defaultdict(list)
    for n in target_names:
        title, pre, m = split_entry((SEP / (n + ".html")).read_bytes(), hz)
        plem = list(dict.fromkeys(lemmas_of(title + ". " + pre)))
        ans = {w for w in set(lemmas_of(m)) - set(plem) if wn.synsets(w)}
        P = lambda S: len(S & ans) / max(1, len(S))
        rand_band = lambda size: float(np.mean([P(set(rng.sample(band2, min(size, len(band2))))) for _ in range(30)]))
        # per-hop layers (all prompt lemmas pooled), restricted to band 2 and to words not in the prompt
        _, layers = hood(plem, 3)
        first = set(); lay_words = []
        for L in layers:
            ws = {l.name().lower() for s in L for l in s.lemmas() if "_" not in l.name() and "-" not in l.name()} - first - set(plem)
            first |= ws; lay_words.append(ws & band2s)
        for h, ws in enumerate(lay_words):
            per[f"hop{h}_first_reached_inband2"].append((len(ws), P(ws), rand_band(len(ws))))
        # convergence: number of prompt lemmas whose own 2-hop neighbourhood contains the word
        score = Counter()
        for p in plem:
            Cp, _ = hood([p], 2)
            for w in Cp & band2s:
                if w not in plem: score[w] += 1
        for K in (300, 1000, 3000):
            top = {w for w, _ in score.most_common(K)}
            fq = set(sorted(band2s - set(plem), key=lambda w: -cnt[w])[:K])
            per[f"convergence_top{K}"].append((len(top), P(top), rand_band(len(top))))
            per[f"freq_inband2_top{K}"].append((len(fq), P(fq), rand_band(len(fq))))
        mx = max(score.values()) if score else 0
        per["max_convergence_count"].append((mx, 0, 0))
    print("mean over %d held-out entries: size | precision | band-matched random precision | lift vs band-random" % len(target_names))
    out = {}
    for k, v in per.items():
        a = np.array(v, float); out[k] = a.mean(axis=0).tolist()
        if k == "max_convergence_count": print(f"  {k:34s} mean max = {a[:,0].mean():.1f} of {np.mean([len(plem)]):.0f}-ish prompt lemmas"); continue
        print(f"  {k:34s} {a[:,0].mean():8.0f} | {a[:,1].mean():.3f} | {a[:,2].mean():.3f} | x{a[:,1].mean()/max(1e-9,a[:,2].mean()):.2f}")
    json.dump(out, open("gather_test2.json", "w"), indent=1)
run()
