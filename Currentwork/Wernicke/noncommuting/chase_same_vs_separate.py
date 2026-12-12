"""chase_same_vs_separate.py — why does context_pruner.coherent() say SAME for ~84% of a prompt's WordNet neighbourhood?
Samples 300 neighbourhood synsets of the 'turing' prompt against ONE focus (philosopher.n.01) and compares SAME vs SEPARATE on the 16-D vector (non-zero entries, norm, max)."""
import sys, random, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT.parent), str(ROOT / "Currentwork/Broca/src"), str(HERE.parent / "basin_rain"), str(HERE.parent / "swartz_harness")]
from nltk.corpus import wordnet as wn
from wordnet_boxkite import context_vector
import context_pruner as cp
from gather_test import SEP, split_entry, lemmas_of, neighbours, H
random.seed(3); hz = H.Harness(); title, pre, _ = split_entry((SEP / "turing.html").read_bytes(), hz)
pl = list(dict.fromkeys(lemmas_of(title + ". " + pre))); seeds = {s for w in pl for s in wn.synsets(w)}; nodes = set(seeds)
for s in seeds: nodes |= neighbours(s)
nodes = sorted(nodes, key=lambda s: s.name()); samp = random.sample(nodes, 300); v = lambda s: cp.embed16(context_vector(s)); f = v(wn.synset("philosopher.n.01"))
for fn_ in ("turing.n.01", "philosopher.n.01", "paper.n.01"):
    ff = v(wn.synset(fn_)); vs = [cp.coherent(ff, v(s))["verdict"] for s in samp[:120]]
    print("focus %-18s 16-D nonzero %d norm %.1f raw %s -> SAME %d / SEPARATE %d / AMBIG %d of 120" % (fn_, (ff > 0).sum(), np.linalg.norm(ff), ff.astype(int).tolist(), vs.count("SAME"), vs.count("SEPARATE"), vs.count("AMBIGUOUS")))
rows = {"SAME": [], "SEPARATE": [], "AMBIGUOUS": []}
for s in samp:
    a = v(s); r = cp.coherent(f, a); rows[r["verdict"]].append((int((a > 0).sum()), float(np.linalg.norm(a)), float(a.max()), s.name(), r.get("invariant_gap")))
for k, l in rows.items():
    if l: print("%-9s n=%3d  nonzero entries mean %.1f (min %d, max %d) | norm mean %.1f | max entry mean %.1f | examples %s" % (k, len(l), np.mean([x[0] for x in l]), min(x[0] for x in l), max(x[0] for x in l), np.mean([x[1] for x in l]), np.mean([x[2] for x in l]), [x[3] for x in l[:4]]))
print("focus philosopher.n.01: nonzero %d norm %.1f" % ((f > 0).sum(), np.linalg.norm(f)))
