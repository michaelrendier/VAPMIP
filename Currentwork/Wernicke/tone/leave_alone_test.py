#!/usr/bin/env python3
"""leave_alone_test.py — Cody 2026-12-12: 'most work happens within one SD of the norm'.  Is a within-1-SD region a usable 'leave the user alone' rule?
Same GoEmotions comments, same anchor estimator (widened contentment) as goemotions_state_test.py.  Per-comment User State = hit-weighted mean of the assigned 7-vectors.
Comments with NO anchor hit have no estimated state: they are left alone by definition (reported).
  Rule R_ideal: steer only if some axis k has |state_k - IDEAL_k| > 1 SD_k   (SD_k = per-axis SD of the estimated states over all covered comments).
  Rule R_norm : steer only if some axis k has |state_k - mean_k| > 1 SD_k     (distance from the population norm, ideal not used).
IDEAL tried both ways (assigned table rows): 'Deep Analytical Flow State' and 'Euthymic Contentment'.  Gold = human Ekman group (>=2 raters, unique), incl. neutral.
Question: does 'steer' fall on anger/fear/sadness and 'leave alone' on joy / neutral?"""
import csv, json, re, sys, collections
from pathlib import Path
import numpy as np
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent; G = Path.home() / "Documents/Collections/EmotionLexicons/goemotions"; csv.field_size_limit(10**7)
ekman = json.load(open(G / "ekman_mapping.json")); lab2grp = {l: g for g, ls in ekman.items() for l in ls}
votes = collections.defaultdict(collections.Counter); text = {}
for i in (1, 2, 3):
    for r in csv.DictReader(open(G / f"goemotions_{i}.csv", newline="", encoding="utf-8")):
        cid = r["id"]; text[cid] = r["text"]
        for g in {lab2grp[l] for l in lab2grp if r.get(l) == "1"}: votes[cid][g] += 1
        if r.get("neutral") == "1": votes[cid]["neutral"] += 1
gold = {c: [g for g, v in cn.items() if v >= 2][0] for c, cn in votes.items() if len([g for g, v in cn.items() if v >= 2]) == 1}
VEC = {"fear": [0.10, 0.15, 0.95, 0.10, 0.90, 0.10, 0.05], "contentment": [0.50, 0.75, 0.30, 0.65, 0.45, 0.65, 0.60], "depression": [0.10, 0.15, 0.20, 0.20, 0.25, 0.40, 0.15],
       "love": [0.85, 0.70, 0.40, 0.95, 0.60, 0.50, 0.80], "rage": [0.90, 0.05, 0.95, 0.10, 0.90, 0.10, 0.05]}
IDEALS = {"flow": [0.70, 0.60, 0.55, 0.30, 0.85, 0.75, 0.40], "contentment": VEC["contentment"]}
ANC = {"fear": ["fear.n.01", "panic.n.01", "terror.n.01"], "contentment": ["contentment.n.01", "satisfaction.n.01", "happiness.n.01", "serenity.n.01"], "depression": ["sadness.n.01", "depression.n.05"], "love": ["love.n.01", "affection.n.01"], "rage": ["anger.n.01", "rage.n.01"]}
def tree(ns):
    o = set()
    for n in ns:
        s = wn.synset(n)
        for t in {s} | set(s.closure(lambda x: x.hyponyms())): o |= {l.name().lower() for l in t.lemmas() if "_" not in l.name() and "-" not in l.name()}
    return o
T = {k: tree(v) for k, v in ANC.items()}; _l = {}
def lem(w):
    if w not in _l:
        r = w
        for p in "nvar":
            m = wn.morphy(w, p)
            if m: r = m; break
        _l[w] = r
    return _l[w]
S = {}
for c in gold:
    ws = re.findall(r"[a-z]+(?:'[a-z]+)?", text[c].lower()); a = set(ws); b = {lem(w) for w in ws}; hit = {}
    for k, s in T.items():
        h = len(b & s) + len(a & s - b)
        if h: hit[k] = h
    if hit: S[c] = sum(np.array(VEC[k]) * h for k, h in hit.items()) / sum(hit.values())
M = np.array(list(S.values())); mu, sd = M.mean(0), M.std(0)
print("comments %d with a gold group; covered (>=1 anchor hit) %d (%.1f%%)" % (len(gold), len(S), 100 * len(S) / len(gold)))
print("per-axis norm of the estimated states (DA 5HT NE OXT GLU GABA CB1): mean %s  SD %s" % (np.round(mu, 2).tolist(), np.round(sd, 2).tolist()))
groups = ["anger", "fear", "sadness", "disgust", "surprise", "joy", "neutral"]
def table(name, steer):
    print("\n%-34s  %-9s %6s %7s %9s %12s" % (name, "gold", "n", "covered", "steered", "steer|covered"))
    out = {}
    for g in groups:
        ids = [c for c in gold if gold[c] == g]; cov = [c for c in ids if c in S]; st = [c for c in cov if steer(S[c])]
        out[g] = (len(ids), len(cov), len(st)); print("%-34s  %-9s %6d %7d %9d %12.2f" % ("", g, len(ids), len(cov), len(st), len(st) / max(1, len(cov))))
    return out
res = {}
res["R_norm"] = table("R_norm  (any axis > 1 SD from norm)", lambda s: bool(np.any(np.abs(s - mu) > sd)))
for nm, ideal in IDEALS.items():
    I = np.array(ideal); res["R_ideal_" + nm] = table("R_ideal[%s] (any axis > 1 SD from ideal)" % nm, lambda s, I=I: bool(np.any(np.abs(s - I) > sd)))
# separation: negative (anger, fear, sadness) vs joy by the z-distance to the ideal (Euclid in SD units), as an AUC
from itertools import product
def auc(pos, neg): return float(np.mean([p > n for p, n in product(pos[:600], neg[:600])]) + 0.5 * np.mean([p == n for p, n in product(pos[:600], neg[:600])]))
rng = np.random.default_rng(1)
for nm, ideal in IDEALS.items():
    I = np.array(ideal); d = lambda c: float(np.linalg.norm((S[c] - I) / sd))
    neg = [d(c) for c in S if gold[c] in ("anger", "fear", "sadness")]; pos = [d(c) for c in S if gold[c] == "joy"]
    rng.shuffle(neg); rng.shuffle(pos); print("\nAUC of z-distance to ideal[%s]: negative-emotion comments farther than joy comments with probability %.3f (0.5 = no separation) (n neg %d, joy %d)" % (nm, auc(neg, pos), len(neg), len(pos)))
json.dump({"mu": mu.tolist(), "sd": sd.tolist(), "tables": res}, open(HERE / "leave_alone_test.json", "w"), indent=1, default=float)
