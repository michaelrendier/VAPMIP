#!/usr/bin/env python3
"""dijkstra_word_path.py — shortest path over reading-derived word probabilities (2026-12-12; a MECHANICS DEMO, not a speech engine).
Cody: the gate is Dijkstra's shortest path, not a walk over WordNet nodes: edge cost = -log2 P(next | word) counted from what was READ, so a path's cost is its code length in bits
('compression is intelligence': the cheapest sentence is the most probable one; 3Blue1Brown Sanderson's series, as listed on his site; I have not seen the videos).
Graph: nodes = words (count >= 3), edges = bigrams actually observed inside a sentence (no smoothing, no invented edges).  Layered Dijkstra: state = (word, steps so far), so a path from
START to END has exactly K transitions.  Corpora (read from ~/Documents, counts only): 10 horror books, 10 fantasy books, 10 kids books, 24 SEP entries (non-fiction, via the Swartz Harness).
Cited (read, title pages checked): E. W. Dijkstra, 'A Note on Two Problems in Connexion with Graphs', Numer. Math. 1, 269-271 (1959) = the algorithm; C. E. Shannon, 'A Mathematical Theory of Communication', BSTJ 27 (1948) = the cost -log2 p.
Output: the cheapest K-step word chain for the same START/END in each corpus, with its bits.  The corpus IS the baseline: nothing else is a parameter."""
import heapq, math, random, re, sys, zipfile, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "swartz_harness")); import harness as H
random.seed(2026); D = Path.home() / "Documents/Literature-Fiction/eBooks"; TOK = re.compile(r"[a-z]+(?:'[a-z]+)?|[.!?]")
def books(zp, n):
    z = zipfile.ZipFile(D / zp); fs = [i for i in z.infolist() if i.filename.lower().endswith(".txt") and i.file_size > 40000]; random.shuffle(fs)
    return [z.read(i)[:300000].decode("utf-8", "replace") for i in fs[:n]]
SEP = Path.home() / "Documents/Collections/StanfordEncyclopedia/html"; names = sorted(p.stem for p in SEP.glob("*.html") if "__supp" not in p.stem); random.shuffle(names); hz = H.Harness()
CORP = {"horror": books("Horror - King et al.zip", 10), "fantasy": books("Fantasy.zip", 10), "kids": books("Kids.zip", 10), "non-fiction (SEP)": [hz.convert((SEP / (n + ".html")).read_bytes())[0] for n in names[:24]]}
def build(texts):
    uni, bi = collections.Counter(), collections.defaultdict(collections.Counter)
    for t in texts:
        for sent in re.split(r"(?<=[.!?])\s+", t.lower()):
            w = [x for x in TOK.findall(sent) if x not in ".!?"]
            for a, b in zip(w, w[1:]): uni[a] += 1; bi[a][b] += 1
    keep = {w for w, c in uni.items() if c >= 3}; return uni, {a: {b: c for b, c in nb.items() if b in keep} for a, nb in bi.items() if a in keep}
def dijkstra(bi, uni, start, end, K):
    """cheapest path start -> end with exactly K transitions. State (word, k). Cost = sum of -log2 count(a,b)/count_out(a)."""
    out = {a: sum(nb.values()) for a, nb in bi.items()}; pq = [(0.0, start, 0, (start,))]; best = {}
    while pq:
        c, w, k, path = heapq.heappop(pq)
        if (w, k) in best: continue
        best[(w, k)] = c
        if k == K: 
            if w == end: return c, path
            continue
        for b, n in bi.get(w, {}).items():
            if (b, k + 1) not in best and (k + 1 < K or b == end): heapq.heappush(pq, (c - math.log2(n / out[w]), b, k + 1, path + (b,)))
    return None
G = {name: build(t) for name, t in CORP.items()}
for name, (u, b) in G.items(): print("%-18s words %6d  distinct bigrams %8d  tokens %8d" % (name, len(b), sum(len(x) for x in b.values()), sum(u.values())))
print()
PAIRS = [("she", "dark", 3), ("he", "afraid", 3), ("i", "love", 3), ("the", "death", 3), ("it", "angry", 3), ("they", "truth", 4)]
for s, e, K in PAIRS:
    print("%s -> %s in %d steps:" % (s, e, K))
    for name, (u, b) in G.items():
        r = dijkstra(b, u, s, e, K); print("   %-18s %s" % (name, ("%5.1f bits   %s" % (r[0], " ".join(r[1]))) if r else "no path (a needed bigram was never read)"))
