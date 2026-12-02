"""astro_exposure.py — exposure inside ONE research domain: the 19 BulletCluster PDFs (read-only; pdftotext).  What a specialist's repeated reading looks like:
how many tokens per paper, which words occur in (nearly) every paper, and how often per paper.  (No dust corpus exists locally; this is lensing/cluster papers.)"""
import collections, subprocess, sys, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import textkit as tk
root = Path("/home/rendier/Projects/ThePlace/BulletCluster")
docs = []
for p in sorted(root.rglob("*.pdf")):
    t = subprocess.run(["pdftotext", "-q", str(p), "-"], capture_output=True, text=True).stdout
    c = collections.Counter(w.lower() for s in tk.sentences(t) for w in tk.tokens(s))
    if sum(c.values()) > 2000: docs.append((p.name, c))
n = len(docs); T = [sum(c.values()) for _, c in docs]; spread = collections.Counter(); tot = collections.Counter()
for _, c in docs: spread.update(c.keys()); tot.update(c)
from typo_variants import Vocabulary
V = Vocabulary()
core = sorted(((w, tot[w], spread[w]) for w in tot if spread[w] == n and not V.func.__contains__(w) and len(w) > 3), key=lambda x: -x[1])
print(f"papers {n}; tokens per paper median {st.median(T):.0f} (min {min(T)}, max {max(T)}); total {sum(T)}")
print(f"types in every paper: {sum(1 for w in spread if spread[w] == n)}; types in >=half of papers: {sum(1 for w in spread if spread[w] >= n/2)}")
print("content words in every paper, times seen / papers:", [(w, c, f"{c/n:.0f}/paper") for w, c, _ in core[:25]])
for w in ("lensing", "dust", "cluster", "shear", "polarization", "extinction"):
    print(w, "total", tot[w], "papers with it", spread[w], "of", n)
