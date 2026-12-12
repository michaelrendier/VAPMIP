#!/usr/bin/env python3
"""genre_baselines.py — emotion-basin baselines per genre from Cody's own library (~/Documents/Literature-Fiction zips, read IN MEMORY, nothing extracted or copied) (2026-12-12).
Per book: rate per 1000 tokens of words in each anchor tree (fear, rage, depression, love, contentment-widened; assigned anchors as in tone_test.py).
Per genre: mean and SD of that rate ACROSS BOOKS (up to 25 books per genre, fixed seed, first 400k characters of each).  Non-fiction reference = SEP entries via the Swartz Harness.
Point (Cody): a baseline from horror reads differently from non-fiction; an emotion's 'basin' needs its own genre-conditional norm.  Only counts are written."""
import json, random, re, sys, zipfile, collections
from pathlib import Path
import numpy as np
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "swartz_harness")); import harness as H
ANC = {"fear": ["fear.n.01", "panic.n.01", "terror.n.01"], "rage": ["anger.n.01", "rage.n.01"], "sadness": ["sadness.n.01", "depression.n.05"], "love": ["love.n.01", "affection.n.01"], "contentment": ["contentment.n.01", "satisfaction.n.01", "happiness.n.01", "serenity.n.01"]}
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
TOK = re.compile(r"[a-z]+(?:'[a-z]+)?")
def rates(t):
    ws = TOK.findall(t.lower()); n = len(ws)
    if n < 5000: return None
    c = collections.Counter(lem(w) for w in ws); return {k: 1000 * sum(c[w] for w in s if w in c) / n for k, s in T.items()}
random.seed(2026); D = Path.home() / "Documents/Literature-Fiction/eBooks"
GEN = {"Horror (King et al.)": D / "Horror - King et al.zip", "Fantasy": D / "Fantasy.zip", "SciFi novels": D / "SciFiction - Novels.zip", "Military/Historical": D / "Military - Historical.zip",
       "General": D / "General.zip", "Parody (Pratchett, Adams)": D / "Parody - Pratchett - Douglas Adams.zip", "Kids": D / "Kids.zip", "SciFi short stories": D / "SciFiction - Short Story.zip"}
out = {}
for g, zp in GEN.items():
    z = zipfile.ZipFile(zp); fs = [i for i in z.infolist() if i.filename.lower().endswith(".txt") and i.file_size > 40000]; random.shuffle(fs); R = []
    for i in fs[:25]:
        r = rates(z.read(i)[:400000].decode("utf-8", "replace"))
        if r: R.append(r)
    out[g] = R
hz = H.Harness(); SEP = Path.home() / "Documents/Collections/StanfordEncyclopedia/html"; names = sorted(p.stem for p in SEP.glob("*.html") if "__supp" not in p.stem); random.shuffle(names); R = []
for n in names[:25]:
    r = rates(hz.convert((SEP / (n + ".html")).read_bytes())[0])
    if r: R.append(r)
out["Non-fiction: SEP entries"] = R
print("%-28s %5s | " % ("genre (rate per 1000 tokens)", "books") + " | ".join("%-13s" % k for k in T) + " | all-5")
tab = {}
for g, R in out.items():
    if not R: continue
    cells = []; tot = [sum(r.values()) for r in R]
    for k in T: v = [r[k] for r in R]; cells.append("%5.2f ±%4.2f" % (np.mean(v), np.std(v)))
    print("%-28s %5d | " % (g, len(R)) + " | ".join("%-13s" % c for c in cells) + " | %5.2f ±%4.2f" % (np.mean(tot), np.std(tot)))
    tab[g] = {k: [float(np.mean([r[k] for r in R])), float(np.std([r[k] for r in R]))] for k in T}
# how far apart are genres, in within-genre SDs: horror vs non-fiction, per basin
h, s = out["Horror (King et al.)"], out["Non-fiction: SEP entries"]
print("\nhorror mean vs non-fiction mean, in units of the non-fiction SD (per basin):", {k: round((np.mean([r[k] for r in h]) - np.mean([r[k] for r in s])) / max(1e-9, np.std([r[k] for r in s])), 1) for k in T})
f = out["Fantasy"]; print("horror mean vs fantasy mean, in units of the fantasy SD:", {k: round((np.mean([r[k] for r in h]) - np.mean([r[k] for r in f])) / max(1e-9, np.std([r[k] for r in f])), 1) for k in T})
json.dump(tab, open(HERE / "genre_baselines.json", "w"), indent=1)
