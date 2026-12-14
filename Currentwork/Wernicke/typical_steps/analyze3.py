#!/usr/bin/env python3
"""analyze3.py: applies PREREG_3_connectors_kept.md (with its AMENDMENT) to results_connectors.json, results_classes{,_o2,_o3}.json and writes RESULTS_3.md. No rule is chosen after a number is seen."""
import json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
C = json.load(open(HERE / "results_connectors.json"))
first = json.load(open(HERE / "results_connectors_first.json"))
CORP = [c["corpus"] for c in C]
L = ["# typical_steps round 3: RESULTS (the constructor test with the connecting words kept)", "",
     "PREREG_3_connectors_kept.md committed 6ae776c before any round-3 model ran; its AMENDMENT (null-context control) committed 6fa63d0 after the first connector results were seen (kept as results_connectors_first.json). Rules applied mechanically by analyze3.py.", ""]

def interp(curve, cov):
    """Δ_null at coverage `cov` by linear interpolation between the grid points of the noise curve; None outside the grid's coverage range (no extrapolation)."""
    pts = sorted((c, d) for c, d in curve if d is not None)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    if not xs or cov < xs[0] - 1e-12 or cov > xs[-1] + 1e-12:
        return None
    return float(np.interp(cov, xs, ys))

ENDPOINT = False                                                # post-hoc rule 2 (see section 3): add the identity point (coverage of the reference itself, Δ = 0)

def judge(c, task, x, r):
    """(verdict, raw Δ, ci, coverage, null Δ at that coverage, excess). coverage >= 0.90: raw Δ rule; else the excess-over-null rule (amendment)."""
    t = c[task]; p = t["pairs"][f"{x} vs {r}"]
    if not p["n"]:
        return ("no matched steps", None, None, None, None, None)
    cov = t["models"][x]["coverage"]; lo, hi = p["ci"]
    curve = t["null_curve"].get(r)
    if curve and ENDPOINT:
        curve = list(curve) + [(t["models"][r]["coverage"], 0.0)]
    nul = interp(curve, cov) if curve else None
    exc = p["delta"] - nul if nul is not None else None
    if cov >= 0.90:
        ok = lo > 0
        return ("holds" if ok else "fails", p["delta"], p["ci"], cov, nul, exc)
    if nul is None:
        return ("outside the null grid: not judged", p["delta"], p["ci"], cov, None, None)
    return ("holds" if lo - nul > 0 else "fails", p["delta"], p["ci"], cov, nul, exc)

def table(task, pairs, title, note=""):
    out = [f"### {title}", "", note, "", "| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |", "|---|---|---|---|---|---|---|---|"] if note else [f"### {title}", "", "| corpus | pair | matched n | X coverage | Δ raw [95 %] | null Δ at that coverage | **excess over null** | verdict |", "|---|---|---|---|---|---|---|---|"]
    for c in C:
        for x, r in pairs:
            v, d, ci, cov, nul, exc = judge(c, task, x, r); n = c[task]["pairs"][f"{x} vs {r}"]["n"]
            out.append(f"| {c['corpus']} | {x} vs {r} | {n} | {'' if cov is None else f'{100*cov:.0f} %'} | " + ("" if d is None else f"{d:+.3f} [{ci[0]:+.3f}, {ci[1]:+.3f}]") + f" | {'' if nul is None else f'{nul:+.3f}'} | {'' if exc is None else f'**{exc:+.3f}**'} | {v} |")
    return out + [""]

def count(task, x, r):
    return sum(1 for c in C if judge(c, task, x, r)[0] == "holds")

# ── the selection effect, shown ──
L += ["## 0. What the first connector results taught (the selection effect), shown", "",
      "A model is scored only on steps whose exact (context, target) pair was read in training, so a sparser context always looks better on its own covered steps. The null contexts (the base context plus a label that cannot know the target) measure it: pure-noise Δ against the reference, by coverage.", "",
      "| corpus | task / reference | noise coverage → Δ (bits) at m = 2, 8, 32, 128, 512, 2048, 8192 |", "|---|---|---|"]
for c in C:
    for t in "AB":
        for ref, cur in c[t]["null_curve"].items():
            L.append(f"| {c['corpus']} | {t} / {ref} | " + ", ".join(f"{100*cv:.0f} % → {d:+.2f}" for cv, d in cur if d is not None) + " |")
L += ["", "Reading: at 24 % coverage pure noise earns about +1.3 bits over the unigram, and at 4 % about +4 to +5. Any raw Δ at low coverage must be compared with this curve, not with 0.", ""]
# ── constructor chain information ──
L += ["## 1. How much does knowing the previous constructors tell you about the next one (every connecting word kept)", "",
      "F = (CE_class-unigram − CE_model) / CE_class-unigram over held-out steps whose transition was read; same baseline for every order. Unread = held-out transitions never read in training (never given a made-up probability).", "",
      "| corpus | chain | states | covered steps | unread share | CE_uni | CE_model | **F** | top-1 |", "|---|---|---|---|---|---|---|---|---|"]
R = {k: json.load(open(HERE / f"results_{k}.json")) for k in ("classes", "classes_o2", "classes_o3")}
for i, cn in enumerate(CORP):
    for k, name in (("classes", "C (order 1)"), ("classes_o2", "order 2"), ("classes_o3", "order 3")):
        v = R[k][i]["coverage"]
        L.append(f"| {cn} | {name} | {R[k][i]['vocab']} | {v['covered']} | {100*v['unread_share']:.2f} % | {v['CE_uni']:.2f} | {v['CE_model']:.2f} | **{100*v['F']:.1f} %** | {100*v['top1']:.1f} % |")
L += ["", "(CE_model for order 2 and 3 is measured on a shrinking set of covered steps; the matched comparison in section 2 is the fair one.)", ""]
# ── task A ──
L += ["## 2. Task A: what CLASS comes next (matched steps, bits; Δ = CE_reference − CE_model)", ""]
L += table("A", [("A1", "U"), ("A0", "U"), ("A4", "U")], "Information over the class unigram: the previous class, the connectors alone, the anchor class + connectors")
L += table("A", [("A2", "A1"), ("A3", "A1"), ("A3", "A2")], "History (H3′)")
L += table("A", [("A4", "A1"), ("A4", "A0")], "His sentence at class level (H1′ = A4 vs A0, H2′ = A4 vs A1)")
L += table("A", [("A5", "A4"), ("A5", "A1")], "The anchor WORD beyond the anchor class (H5′; coverage < 90 %, so the excess-over-null rule)")
# ── task B ──
L += ["## 3. Task B: what CONTENT WORD comes next (matched steps; coverage is low: the excess-over-null rule applies)", ""]
L += table("B", [("B1", "B0"), ("B2", "B0"), ("B3", "B0")], "Information over the content-word unigram (H4′, first part = B1 vs B0)")
L += table("B", [("B2", "B1")], "Do the connectors add to the anchor word? (H4′, second part = B2 vs B1; the null reference is B1 + noise)")
L += table("B", [("B3", "B1")], "B3 vs B1 (reference SPARSER than the model: the matched steps are selected by B1, so a negative Δ is expected and is not read as 'the class anchor is worse'; descriptive only)")
# ── verdicts ──
h1 = count("A", "A4", "A0"); h2 = count("A", "A4", "A1"); a2 = count("A", "A2", "A1"); a3 = count("A", "A3", "A2"); a31 = count("A", "A3", "A1")
h3 = sum(1 for c in C if judge(c, "A", "A2", "A1")[0] == "holds" and judge(c, "A", "A3", "A2")[0] == "holds" and judge(c, "A", "A3", "A1")[1] > judge(c, "A", "A2", "A1")[1])
h4a = count("B", "B1", "B0"); h4b = count("B", "B2", "B1"); h5 = count("A", "A5", "A4")
nj = sum(1 for c in C if judge(c, "B", "B2", "B1")[0].startswith("outside"))
ENDPOINT = True
h4b_end = count("B", "B2", "B1")
endrows = [judge(c, "B", "B2", "B1") for c in C]
ENDPOINT = False
san = all(c["sanity_matched_le_coverage"] for c in C)
L += ["## 4. Verdicts on H1′-H5′ (each: holds in ≥ 3 of 4 corpora by the rules above)", "",
      f"- Sanity (matched n never exceeds either model's coverage): **{'pass' if san else 'FAIL'}**",
      f"- **H1′ (his sentence: the anchor's class adds beyond the connectors alone, A4 vs A0):** holds in {h1}/4 → **{'HOLDS' if h1 >= 3 else 'FAILS'}**",
      f"- **H2′ (anchor + connectors beat the previous class alone, A4 vs A1):** {h2}/4 → **{'HOLDS' if h2 >= 3 else 'FAILS'}**",
      f"- **H3′ (history, monotone: A2 > A1, A3 > A2, A3 gains more than A2):** {h3}/4 → **{'HOLDS' if h3 >= 3 else 'FAILS'}** (A2 vs A1 {a2}/4, A3 vs A2 {a3}/4, A3 vs A1 {a31}/4)",
      f"- **H4′ (words), first part, B1 vs B0 (the content word before predicts the next content word beyond the unigram):** excess > 0 in {h4a}/4 → **{'HOLDS' if h4a >= 3 else 'FAILS'}**",
      f"- **H4′, second part, B2 vs B1 (the connectors add to the anchor word):** as registered, the amendment's grid does not reach the coverage of B2 in {nj}/4 corpora → **NOT JUDGED**. With the identity endpoint added (post-hoc rule 2: a null at the reference's own coverage has Δ = 0 by definition): holds in {h4b_end}/4 (" + "; ".join(f"{c['corpus']}: Δ {r[1]:+.2f}, null {r[4]:+.2f}, excess {r[5]:+.2f}" for c, r in zip(C, endrows) if r[1] is not None and r[4] is not None) + ")",
      f"- **H5′ (the anchor word beyond the anchor class, A5 vs A4):** {h5}/4 → **{'HOLDS' if h5 >= 3 else 'FAILS'}**", ""]
L += ["## 4b. Exploratory (NOT registered; added after the first results): does the anchor help where a connector intervenes?", "",
      "With no connector between the anchor and the position, A4's context equals A1's, so the overall A4 vs A1 is diluted by those steps. Matched Δ (bits) split by the stratum:", "",
      "| corpus | pair | stratum | matched n | Δ [95 %] |", "|---|---|---|---|---|"]
for c in C:
    for k, v in c["A"]["strata"].items():
        pair, stratum = k.split(" | ")
        L.append(f"| {c['corpus']} | {pair} | {stratum} | {v['n']} | {v['delta']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] |")
L += [""]
# ── H6' rulers ──
def load(rep): return json.load(open(HERE / f"results_{rep}.json"))
BY = lambda c, n: next(s for s in c["samplers"] if s["sampler"] == n)
L += ["## 5. H6′: the round-1 battery (rulers, with and without LTS) on the order-2 and order-3 constructor chains", ""]
for rep, k in (("classes", "C (order 1; round 2, connectors kept)"), ("classes_o2", "order 2"), ("classes_o3", "order 3")):
    D = load(rep); w95 = w20 = c95 = n2 = 0; rows = []
    san = all(abs(BY(c, "S0 ancestral")["mean_delta"]) < 0.1 and abs(BY(c, "τ=1.0 (sanity)")["KS_delta"] - BY(c, "S0 ancestral")["KS_delta"]) <= max(c["noise_floor_KS"]["delta"], BY(c, "S0 ancestral")["KS_delta_ci"][1] - BY(c, "S0 ancestral")["KS_delta_ci"][0]) for c in D)
    for c in D:
        a = BY(c, "S0 ancestral"); x, y = BY(c, "a: LTS τ=0.95"), BY(c, "a: LTS τ=0.2"); fl = c["noise_floor_KS"]["delta"]
        o95 = x["KS_delta"] < a["KS_delta_ci"][0] and (a["KS_delta"] - x["KS_delta"]) >= fl; o20 = y["KS_delta"] < a["KS_delta_ci"][0] and (a["KS_delta"] - y["KS_delta"]) >= fl
        w95 += o95; w20 += o20
        b = c["band_coverage_real"]; dz, dr = abs(b["|z|<=1"] - 0.6827), abs(b["raw |s-mu|<=sd"] - 0.6827); n2 += dz < dr
        rows.append(f"| {c['corpus']} | {a['KS_delta']:.3f} [{a['KS_delta_ci'][0]:.3f}, {a['KS_delta_ci'][1]:.3f}] | {x['KS_delta']:.3f} | {y['KS_delta']:.3f} | {fl:.3f} | {100*b['raw |s-mu|<=sd']:.1f} % | {100*b['|z|<=1']:.1f} % | {100*b['|d-mu|<=sd (d defined)']:.1f} % |")
    L += [f"### {k}", "", f"Sanity: **{'pass' if san else 'FAIL'}**. H1: τ=0.95 wins {w95}/4 → **{'HOLDS' if w95 >= 3 else 'FAILS'}**; τ=0.2 wins {w20}/4 → **{'HOLDS' if w20 >= 3 else 'FAILS'}**. H2: z nearer 68.27 % in {n2}/4 → **{'HOLDS' if n2 >= 3 else 'FAILS'}**.", "",
          "| corpus | ancestral KS_δ [CI] | LTS 0.95 | LTS 0.2 | floor | raw ±1σ cover | \\|z\\|≤1 cover | Fisher-Rao band cover |", "|---|---|---|---|---|---|---|---|"] + rows + [""]
(HERE / "RESULTS_3.md").write_text("\n".join(L) + "\n")
(HERE / "RESULTS_3.md").write_text("\n".join(L) + "\n")
print("\n".join(L[L.index("## 4. Verdicts on H1′-H5′ (each: holds in ≥ 3 of 4 corpora by the rules above)"):L.index("## 5. H6′: the round-1 battery (rulers, with and without LTS) on the order-2 and order-3 constructor chains")]))
