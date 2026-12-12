#!/usr/bin/env python3
"""commutator_real_gate.py — the Broca gate is Broca's own code: context_pruner.coherent() (VAPMIP/Currentwork/Broca/src), not part of speech.
B = projector onto synsets whose 16-D focal point (embed16 of the 19-relation context vector) is coherent (verdict SAME) with a focus of the prompt.
Focus = first sense of each of the first 3 noun lemmas of the prompt (assigned; no WSD).  W = Laplacian of the same WordNet graph as commutator_test.py.
Reported: gate size; verdict counts (SAME / AMBIGUOUS / SEPARATE); cut share of the gate vs a random gate of the same size (control);
heat-kernel leakage across the gate vs random.  Both gates also scored with AMBIGUOUS counted in.  Prompt = 'turing' (held out of the basin, as before).
NOTE (record, Broca/docs ... item D): how zero divisors enter the sentence algebras is OPEN, so this gate is the code as it exists, not a validated extinguish rule."""
import sys, time, json, random
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import expm_multiply
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(ROOT.parent), str(ROOT / "Currentwork/Broca/src"), str(HERE.parent / "basin_rain"), str(HERE.parent / "swartz_harness")]
from nltk.corpus import wordnet as wn
from wordnet_boxkite import context_vector
import context_pruner as cp
from gather_test import SEP, split_entry, lemmas_of, neighbours, H
entry = sys.argv[1] if len(sys.argv) > 1 else "turing"
rng = np.random.default_rng(11); hz = H.Harness()
title, pre, _ = split_entry((SEP / (entry + ".html")).read_bytes(), hz); pl = list(dict.fromkeys(lemmas_of(title + ". " + pre)))
seeds = {s for w in pl for s in wn.synsets(w)}; nodes = set(seeds)
for s in seeds: nodes |= neighbours(s)
nodes = sorted(nodes, key=lambda s: s.name()); ix = {s: i for i, s in enumerate(nodes)}; n = len(nodes)
foci = []
for w in pl:
    ss = wn.synsets(w, "n")
    if ss and ss[0] not in foci: foci.append(ss[0])
    if len(foci) == 3: break
print(entry, "nodes", n, "foci", [f.name() for f in foci], flush=True)
cv = {}
def v16(s):
    if s not in cv: cv[s] = cp.embed16(context_vector(s))
    return cv[s]
t0 = time.time(); verd = []; same = np.zeros(n); amb = np.zeros(n)
for i, s in enumerate(nodes):
    a = v16(s); vs = []
    for f in foci:
        try: vs.append(cp.coherent(v16(f), a)["verdict"])
        except Exception as e: vs.append("ERROR")
    same[i] = "SAME" in vs; amb[i] = "AMBIGUOUS" in vs; verd.append(vs)
    if i % 400 == 0: print("  %d/%d  %.0fs  SAME so far %d" % (i, n, time.time() - t0, same[:i + 1].sum()), flush=True)
cnt = {k: sum(v.count(k) for v in verd) for k in ("SAME", "AMBIGUOUS", "SEPARATE", "ERROR")}; print("verdict counts over node x focus:", cnt, "elapsed %.0fs" % (time.time() - t0))
r, c = [], []
for s in nodes:
    for t in neighbours(s):
        if t in ix: r.append(ix[s]); c.append(ix[t])
A = sp.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); A.setdiag(0); A.eliminate_zeros(); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; E = A.nnz // 2
def score(b, label):
    k = int(b.sum())
    if k < 5 or k > n - 5: print("  %-28s gate size %d: too small/large to score" % (label, k)); return None
    cut = float(A.multiply(np.abs(b[:, None] - b[None, :])).sum() / 2) / E
    ctrl = []; lk = []
    for _ in range(20):
        rb = np.zeros(n); rb[rng.choice(n, k, replace=False)] = 1; ctrl.append(float(A.multiply(np.abs(rb[:, None] - rb[None, :])).sum() / 2) / E)
    idx = np.where(b == 1)[0]; pick = rng.choice(idx, min(40, len(idx)), replace=False); P = np.zeros((n, len(pick))); P[pick, np.arange(len(pick))] = 1
    K = np.abs(expm_multiply(-L.tocsc(), P)); K /= K.sum(0, keepdims=True); leak = float(K[b == 0].sum(0).mean())
    rl = []
    for _ in range(5):
        rb = np.zeros(n); rb[rng.choice(n, k, replace=False)] = 1; ii = rng.choice(np.where(rb == 1)[0], min(40, k), replace=False)
        P2 = np.zeros((n, len(ii))); P2[ii, np.arange(len(ii))] = 1; K2 = np.abs(expm_multiply(-L.tocsc(), P2)); K2 /= K2.sum(0, keepdims=True); rl.append(float(K2[rb == 0].sum(0).mean()))
    comm = sp.diags(b) @ L - L @ sp.diags(b); ident = abs(sp.linalg.norm(comm) ** 2 - 2 * cut * E)
    print("  %-28s gate size %5d (%.1f%% of nodes): cut share %.4f vs random %.4f (sd %.4f) | leakage %.3f vs random %.3f | identity err %.1e" % (label, k, 100 * k / n, cut, np.mean(ctrl), np.std(ctrl), leak, np.mean(rl), ident))
    return dict(size=k, cut=cut, rand_cut=float(np.mean(ctrl)), leak=leak, rand_leak=float(np.mean(rl)))
out = {"entry": entry, "nodes": n, "edges": E, "foci": [f.name() for f in foci], "verdicts": cnt}
out["same"] = score(same, "Broca gate = SAME"); out["same_or_ambiguous"] = score(np.maximum(same, amb), "Broca gate = SAME or AMBIGUOUS")
json.dump(out, open(HERE / f"commutator_real_gate_{entry}.json", "w"), indent=1)
