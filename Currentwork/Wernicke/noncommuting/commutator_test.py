#!/usr/bin/env python3
"""commutator_test.py — are Broca and Wernicke a non-commuting pair?  (2026-12-11; a measurement, not a derivation)

OBJECT: a context = a distribution psi over WordNet synsets (a prompt's 1-hop neighbourhood graph).
WERNICKE operator W = graph Laplacian L = D - A of the relation graph (the 19 WordNet relations + lemma-level derivational/pertainym/antonym links): spreading, a derivative-like (continuous) operator.
BROCA operator B = diagonal projector onto the synsets a SLOT allows (a gate, position-like and discrete).
Fact (algebra): [B, L] = [B, -A], with entries -A_ij (b_i - b_j): nonzero EXACTLY on edges that cross the gate. So ||[B,L]||_F^2 = 2 * (cut edges).  Verified numerically below.
  -> the 'jurisdiction mismatch' (halocline) between the two lobes is the set of edges crossing the gate.
Measured here: cut-edge share for gates = part of speech / lexicographer file (domain), vs a RANDOM gate of the same size (control); and LEAKAGE:
  the share of heat-kernel mass that Wernicke sends from an allowed word across the gate (mass Broca would extinguish), t = 1.
Nothing is fitted; the prompts are 3 of the held-out Plato entries' titles + preambles (same as gather_test.py)."""
import math, random, sys, json
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import expm_multiply
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "basin_rain")); sys.path.insert(0, str(HERE.parent / "swartz_harness"))
from gather_test import SEP, split_entry, lemmas_of, neighbours, H
random.seed(7); rng = np.random.default_rng(7)
hz = H.Harness(); out = {}
for entry in ("monism", "turing", "propositions", "cockburn"):
    title, pre, _ = split_entry((SEP / (entry + ".html")).read_bytes(), hz)
    pl = list(dict.fromkeys(lemmas_of(title + ". " + pre)))
    seeds = {s for w in pl for s in wn.synsets(w)}
    nodes = set(seeds)
    for s in seeds: nodes |= neighbours(s)
    nodes = sorted(nodes, key=lambda s: s.name()); ix = {s: i for i, s in enumerate(nodes)}; n = len(nodes)
    r, c = [], []
    for s in nodes:
        for t in neighbours(s):
            if t in ix: r.append(ix[s]); c.append(ix[t])
    A = sp.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)).tocsr(); A = ((A + A.T) > 0).astype(float); A.setdiag(0); A.eliminate_zeros()
    L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; E = A.nnz // 2
    def gate(labels):  # one projector per label value; report mean over labels of cut share, and the identity check on the largest
        labs = np.array(labels); res = []
        for v in np.unique(labs):
            b = (labs == v).astype(float)
            if b.sum() < 20 or b.sum() > n - 20: continue
            Bm = sp.diags(b); comm = Bm @ L - L @ Bm
            cut = float(((A.multiply(np.abs(b[:, None] - b[None, :]))).sum()) / 2)
            res.append((int(b.sum()), cut, float(sp.linalg.norm(comm) ** 2), 2 * cut))
        return res
    pos = [s.pos().replace("s", "a") for s in nodes]; lex = [s.lexname() for s in nodes]
    P = gate(pos); X = gate(lex)
    # control: random gates of the same sizes as the POS gates
    ctrl = []
    for size, _, _, _ in P:
        b = np.zeros(n); b[rng.choice(n, size, replace=False)] = 1; ctrl.append(float((A.multiply(np.abs(b[:, None] - b[None, :]))).sum() / 2) / E)
    # leakage under the heat kernel from allowed words (POS gate: noun slot)
    nounb = np.array([1.0 if p == "n" else 0.0 for p in pos]); idx = np.where(nounb == 1)[0]; pick = rng.choice(idx, 60, replace=False)
    Psi = np.zeros((n, 60)); Psi[pick, np.arange(60)] = 1; K = expm_multiply(-L.tocsc(), Psi)   # t = 1
    K = np.abs(K); K /= K.sum(0, keepdims=True); leak = float(K[nounb == 0].sum(0).mean())
    rb = np.zeros(n); rb[rng.choice(n, int(nounb.sum()), replace=False)] = 1; pr = rng.choice(np.where(rb == 1)[0], 60, replace=False)
    Ps2 = np.zeros((n, 60)); Ps2[pr, np.arange(60)] = 1; K2 = np.abs(expm_multiply(-L.tocsc(), Ps2)); K2 /= K2.sum(0, keepdims=True); leak_r = float(K2[rb == 0].sum(0).mean())
    ident = max(abs(a[2] - a[3]) for a in P + X)
    out[entry] = dict(nodes=n, edges=E, pos_cut_share=[round(a[1] / E, 4) for a in P], pos_sizes=[a[0] for a in P], lex_cut_share_mean=float(np.mean([a[1] / E for a in X])), lex_gates=len(X),
                      random_cut_share_same_sizes=[round(x, 4) for x in ctrl], leak_noun_gate=leak, leak_random_gate=leak_r, identity_max_abs_err=ident)
    o = out[entry]; print(f"{entry:13s} nodes {n:5d} edges {E:6d} | POS gates (sizes {o['pos_sizes']}): cut share {o['pos_cut_share']} vs random same size {o['random_cut_share_same_sizes']} | lexname gates ({o['lex_gates']}): mean cut share {o['lex_cut_share_mean']:.3f} | heat-kernel leakage across noun gate {leak:.3f} vs random gate {leak_r:.3f} | ||[B,L]||^2 = 2*cut (max abs err {ident:.1e})", flush=True)
json.dump(out, open(HERE / "commutator_test.json", "w"), indent=1)
