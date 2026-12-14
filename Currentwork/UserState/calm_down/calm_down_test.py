#!/usr/bin/env python3
"""calm_down_test.py: runs PREREG.md exactly as written (2026-12-13). The comment scoring is the prefix of ../axis_test/axis_lists_test.py (same code, same axis scores), run unchanged."""
import collections, json, re, runpy, sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata, spearmanr
HERE = Path(__file__).resolve().parent
src_path = HERE.parent / "axis_test/axis_lists_test.py"
lines = src_path.read_text().splitlines(); cut = next(i for i, l in enumerate(lines) if l.startswith("NCs"))
ns = {"__file__": str(src_path), "__name__": "axis_prefix"}; exec(compile("\n".join(lines[:cut]), str(src_path), "exec"), ns)
ids, votes, text, Z, AX, lem, TOK, labs = ns["ids"], ns["votes"], ns["text"], ns["Z"], ns["AX"], ns["lem"], ns["TOK"], ns["labs"]
wn = ns["wn"]
mp = runpy.run_path(str(HERE / "calm_down_map.py")); adj, SS = mp["adj"], mp["S"]            # the same graph and seeds (Stage A)
LX = json.loads((HERE / "calm_down_lexicons.json").read_text()); kept = {k: set(v["kept"]) for k, v in LX.items()}
def syn_of(k):
    s = set(SS[k])
    for x in SS[k]: s |= adj[x]
    return s
def lemmas_from(k, pos, exclude=()):
    out = set()
    for s in syn_of(k):
        if s.pos() in pos and s.name() not in exclude:
            out |= {l.name().lower().replace("_", " ") for l in s.lemmas()}
    return out & kept[k]
G_user = {"calm down", "cool off", "chill out", "simmer down", "cool it", "hush up"} & kept["USER"]
G_resp = lemmas_from("RESP", "v", exclude=("agitate.v.02",))
G_feel = lemmas_from("FEEL", "nas") - G_user - {l for l in kept["FEEL"] if l.startswith("tranquil")}
G_noun = set(kept["NOUN"])
S_lex = kept["SRC"] - (kept["USER"] | kept["RESP"] | kept["FEEL"])
GROUPS = {"user": G_user, "resp": G_resp, "feel": G_feel, "noun": G_noun}
vlem = lambda w: wn.morphy(w, "v") or w
def match(t):
    ws = TOK.findall(t.lower()); L1 = [lem(w) for w in ws]; L2 = [vlem(w) for w in ws]
    single = set(L1) | set(L2); phr = set()
    for A in (L1, L2):
        phr |= {a + " " + b for a, b in zip(A, A[1:])}
    return single | phr
M = [match(text[c]) for c in ids]
has = {k: np.array([bool(m & lex) for m in M]) for k, lex in GROUPS.items()}
Scount = np.array([len(m & S_lex) for m in M], float)
V = lambda c, l: votes[c][l] >= 2
NCs = {"anger", "annoyance", "disgust", "fear", "nervousness"}; POSs = {"admiration", "approval", "gratitude", "joy", "love", "optimism", "pride", "relief", "caring"}
gold = {"NC": np.array([any(V(c, l) for l in NCs) for c in ids]), "AR": np.array([any(V(c, l) for l in NCs | {"excitement"}) for c in ids]),
        "PLAY": np.array([V(c, "amusement") for c in ids]), "NEU": np.array([V(c, "neutral") and not any(V(c, l) for l in labs if l != "neutral") for c in ids]),
        "POS": np.array([any(V(c, l) for l in POSs) for c in ids])}
rng = np.random.default_rng(2026)
out = ["# calm_down_test: RESULTS (PREREG.md committed bfb406d before this ran)", "", f"comments {len(ids)}; group sizes: " + ", ".join(f"{k} {int(v.sum())}" for k, v in has.items()) + f"; S meter lemmas {len(S_lex)}, comments with any S match {int((Scount > 0).sum())}.", "",
       "Lexicons used: **G_user** " + ", ".join(sorted(G_user)) + "; **G_resp** " + ", ".join(sorted(G_resp)) + "; **G_feel** " + ", ".join(sorted(G_feel)) + "; **G_noun** " + ", ".join(sorted(G_noun)) + f"; **S** ({len(S_lex)}) " + ", ".join(sorted(S_lex)), ""]
# ── T1 ──
def labset(c, ls): return any(V(c, l) for l in ls)
ANG, WARM = {"anger", "annoyance"}, {"caring", "gratitude", "approval"}
def lift(mask, ls, boot=True):
    ind = np.array([labset(c, ls) for c in ids]); base = ind.mean(); g = ind[mask]
    if not len(g): return None
    pt = g.mean() / base
    if not boot or len(g) < 2: return pt, None
    bs = [g[rng.integers(0, len(g), len(g))].mean() / base for _ in range(200)]
    return pt, (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5)))
out += ["## T1: what the action looks like in language (lift = share of the label set among comments with the group / its share overall)", "", "| group | n | anger or annoyance lift [95 %] | caring, gratitude or approval lift [95 %] | verdict |", "|---|---|---|---|---|"]
res = {}
for k in GROUPS:
    n = int(has[k].sum())
    if n < 20: out.append(f"| {k} | {n} | not evaluable (n < 20) | | |"); continue
    a, w = lift(has[k], ANG), lift(has[k], WARM); res[k] = (a, w)
    fa, fw = f"{a[0]:.2f} [{a[1][0]:.2f}, {a[1][1]:.2f}]", f"{w[0]:.2f} [{w[1][0]:.2f}, {w[1][1]:.2f}]"
    v = ""
    if k == "user": v = "P1 holds" if a[1][0] > 1 else "P1 fails"
    if k == "resp": v = "P2 holds" if w[1][0] > 1 else "P2 fails"
    out.append(f"| {k} | {n} | {fa} | {fw} | {v} |")
if "user" in res and "feel" in res:
    gu, gf = np.array([labset(c, ANG) for c in ids])[has["user"]], np.array([labset(c, ANG) for c in ids])[has["feel"]]
    diffs = [gu[rng.integers(0, len(gu), len(gu))].mean() - gf[rng.integers(0, len(gf), len(gf))].mean() for _ in range(200)]
    lo, hi = np.percentile(diffs, [2.5, 97.5]); out += ["", f"**P3** (anger-or-annoyance share, user action minus feeling): {gu.mean() - gf.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] → **{'holds' if lo > 0 else 'fails'}**"]
out += ["", "### Label lifts per group (labels with at least 5 comments in the group; top 6)", ""]
for k in GROUPS:
    n = int(has[k].sum())
    if n < 20: continue
    rows = []
    for l in labs:
        ind = np.array([V(c, l) for c in ids]); g = ind[has[k]]
        if g.sum() >= 5: rows.append((g.mean() / ind.mean(), l, int(g.sum())))
    out.append(f"* **{k}** (n={n}): " + ", ".join(f"{l} ×{r:.1f} ({c})" for r, l, c in sorted(rows, reverse=True)[:6]))
out += ["", "### Mean signed axis z (the pole, not the distance)", "", "| group | n | " + " | ".join(AX) + " |", "|---|---|" + "---|" * len(AX)]
for k in list(GROUPS) + ["rest"]:
    m = has[k] if k != "rest" else ~np.any([has[x] for x in GROUPS], axis=0)
    if m.sum() >= 20: out.append(f"| {k} | {int(m.sum())} | " + " | ".join(f"{Z[m, i].mean():+.2f}" for i in range(len(AX))) + " |")
# ── T2 ──
def auc(score, pos, neg):
    idx = np.where(pos | neg)[0]; r = rankdata(score[idx]); p = pos[idx]; n1, n0 = p.sum(), (~p).sum()
    return (r[p].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
ax = {"CORT high": Z[:, AX.index("CORT")], "5HT low": -Z[:, AX.index("5HT")], "NE high": Z[:, AX.index("NE")]}
out += ["", "## T2: the WordNet-seeded agitation meter S against the signed axes (AUC; positive set against the negative set; 95 % bootstrap over comments)", "",
        "| positive set | against | n pos | S | best signed axis (AUC) | S minus best [95 % paired] |", "|---|---|---|---|---|---|"]
for gname in ("NC", "AR"):
    for against in ("rest", "PLAY", "NEU"):
        pos = gold[gname]; neg = ~gold[gname] if against == "rest" else gold[against] & ~pos
        a_s = auc(Scount, pos, neg); alla = {k: auc(v, pos, neg) for k, v in ax.items()}; bk = max(alla, key=alla.get)
        idx = np.where(pos | neg)[0]; ds = []
        for _ in range(200):
            b = idx[rng.integers(0, len(idx), len(idx))]; P, Nn = np.zeros(len(ids), bool), np.zeros(len(ids), bool); P[b[pos[b]]] = True; Nn[b[neg[b]]] = True
            if P.sum() and Nn.sum(): ds.append(auc(Scount, P, Nn) - auc(ax[bk], P, Nn))
        lo, hi = np.percentile(ds, [2.5, 97.5]); out.append(f"| {gname} | {against} | {int(pos.sum())} | {a_s:.3f} | {bk} {alla[bk]:.3f} | {a_s - alla[bk]:+.3f} [{lo:+.3f}, {hi:+.3f}] |")
out += ["", "### Every registered signed axis on every set (AUC; positive set against the negative set)", "", "| positive set | against | CORT high | 5HT low | NE high | S |", "|---|---|---|---|---|---|"]
for gname in ("NC", "AR"):
    for against in ("rest", "PLAY", "NEU"):
        pos = gold[gname]; neg = ~gold[gname] if against == "rest" else gold[against] & ~pos
        out.append(f"| {gname} | {against} | " + " | ".join(f"{auc(ax[k], pos, neg):.3f}" for k in ("CORT high", "5HT low", "NE high")) + f" | {auc(Scount, pos, neg):.3f} |")
rho = spearmanr(Scount, ax["CORT high"])[0]
pos, neg = gold["NC"], gold["PLAY"] & ~gold["NC"]; idx = np.where(pos | neg)[0]; bsa = []
for _ in range(200):
    b = idx[rng.integers(0, len(idx), len(idx))]; P, Nn = np.zeros(len(ids), bool), np.zeros(len(ids), bool); P[b[pos[b]]] = True; Nn[b[neg[b]]] = True
    if P.sum() and Nn.sum(): bsa.append(auc(Scount, P, Nn))
lo, hi = np.percentile(bsa, [2.5, 97.5]); a5 = auc(Scount, pos, neg)
out += ["", f"**P4** Spearman ρ(S, CORT high) = {rho:+.3f} → **{'holds' if abs(rho) < 0.5 else 'fails'}** (registered: |ρ| < 0.5)", f"**P5** NC against PLAY: AUC of S = {a5:.3f} [{lo:.3f}, {hi:.3f}] → **{'holds' if lo > 0.5 else 'fails'}** (registered: range excluding 0.5; the unsigned distance of 12-12 was 0.488)"]
(HERE / "RESULTS.md").write_text("\n".join(out) + "\n"); print("\n".join(out[:12]))
