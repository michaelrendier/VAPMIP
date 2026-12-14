#!/usr/bin/env python3
"""analyze2.py: applies the PREREG_2_constructors.md rules to results_{words,content_words,classes,content_classes}.json and writes RESULTS_2.md. No rule is chosen after a number is seen."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
REPS = [("words", "W", "every word"), ("content_words", "Wc", "content words only"), ("classes", "C", "constructor classes, every word"), ("content_classes", "Cc", "constructor classes, content words only")]
D = {r: json.load(open(HERE / f"results_{r}.json")) for r, _, _ in REPS}
KEY = {r: k for r, k, _ in REPS}
BY = lambda c, n: next(s for s in c["samplers"] if s["sampler"] == n)
CORPORA = [c["corpus"] for c in D["words"]]
get = lambda rep, i: D[rep][i]
L = ["# typical_steps round 2: RESULTS (constructors and content-only streams). PREREG_2_constructors.md was committed 7365793 before the tagger ran on the representations.", "",
     "Rules applied mechanically by analyze2.py. W = words, Wc = content words only, C = constructor classes, Cc = constructor classes of the content words only. Tagger: NLTK averaged perceptron (outside resource, not retrained); see tagger_check.txt for what it produced.", ""]
# reproducibility
r1 = json.load(open(HERE / "results.json"))
same = all(abs(BY(a, "S0 ancestral")["KS_delta"] - BY(b, "S0 ancestral")["KS_delta"]) < 1e-12 and abs(BY(a, "a: LTS τ=0.95")["KS_delta"] - BY(b, "a: LTS τ=0.95")["KS_delta"]) < 1e-12 for a, b in zip(r1, D["words"]))
L += ["## Reproducibility", "", f"The words run of round 2 reproduces round 1 (results.json) to 1e-12 on KS_δ for ancestral and LTS τ=0.95 in every corpus: **{'yes' if same else 'NO'}**.", ""]
# representation table
L += ["## What each representation is, and what knowing the previous symbol tells you about the next (the 'what should come next' measure)", "",
      "F = (CE_uni − CE_model) / CE_uni over held-out steps whose bigram was read (covered); top-1 = share of covered steps where argmax P(·|prev) was the next symbol; unread = held-out bigrams (both symbols in the vocabulary) never read in training.", "",
      "| corpus | rep | symbols | covered steps | unread share | CE_uni (bits) | CE_model (bits) | **F** | top-1 |", "|---|---|---|---|---|---|---|---|---|"]
for i, cn in enumerate(CORPORA):
    for r, k, _ in REPS:
        c = get(r, i); v = c["coverage"]
        L.append(f"| {cn} | {k} | {c['vocab']} | {v['covered']} | {100*v['unread_share']:.2f} % | {v['CE_uni']:.2f} | {v['CE_model']:.2f} | **{100*v['F']:.1f} %** | {100*v['top1']:.1f} % |")
L.append("")
# HA / HB
def count(f):
    return sum(1 for i in range(len(CORPORA)) if f(i))
ha1 = count(lambda i: get("content_classes", i)["coverage"]["F"] > get("classes", i)["coverage"]["F"])
ha2 = count(lambda i: get("content_words", i)["coverage"]["F"] > get("words", i)["coverage"]["F"])
L += ["## HA (Cody's claim): removing the connecting words raises F (the content words point at what follows)", "",
      f"F(Cc) > F(C) in {ha1}/4 corpora → **{'HOLDS' if ha1 >= 3 else 'FAILS'}**; F(Wc) > F(W) in {ha2}/4 corpora → **{'HOLDS' if ha2 >= 3 else 'FAILS'}**.", ""]
hb1 = all(get(r, i)["coverage"]["unread_share"] < 0.01 for r in ("classes", "content_classes") for i in range(4))
hb2 = count(lambda i: get("content_words", i)["coverage"]["unread_share"] < get("words", i)["coverage"]["unread_share"])
L += ["## HB (coverage)", "", f"Unread share of C and Cc below 1 % in every corpus: **{'HOLDS' if hb1 else 'FAILS'}**. Unread share of Wc below W's in {hb2}/4 corpora: **{'HOLDS' if hb2 >= 3 else 'FAILS'}**.", ""]
# HC per rep
def h1(rep):
    rows, ci95, fl95, ci20, fl20 = [], 0, 0, 0, 0
    for i, cn in enumerate(CORPORA):
        c = get(rep, i); a = BY(c, "S0 ancestral"); x, y = BY(c, "a: LTS τ=0.95"), BY(c, "a: LTS τ=0.2"); fl = c["noise_floor_KS"]["delta"]
        o95, o20 = x["KS_delta"] < a["KS_delta_ci"][0], y["KS_delta"] < a["KS_delta_ci"][0]
        f95, f20 = (a["KS_delta"] - x["KS_delta"]) >= fl, (a["KS_delta"] - y["KS_delta"]) >= fl
        ci95 += o95; fl95 += o95 and f95; ci20 += o20; fl20 += o20 and f20
        rows.append(f"| {cn} | {a['KS_delta']:.3f} [{a['KS_delta_ci'][0]:.3f}, {a['KS_delta_ci'][1]:.3f}] | {x['KS_delta']:.3f} ({a['KS_delta']-x['KS_delta']:+.3f}) | {y['KS_delta']:.3f} ({a['KS_delta']-y['KS_delta']:+.3f}) | {fl:.3f} | {'yes' if o95 and f95 else 'no'} | {'yes' if o20 and f20 else 'no'} |")
    return rows, fl95, fl20, ci95, ci20
def h2(rep):
    rows, n = [], 0
    for i, cn in enumerate(CORPORA):
        c = get(rep, i); b = c["band_coverage_real"]; raw, z = b["raw |s-mu|<=sd"], b["|z|<=1"]; dr, dz = abs(raw - 0.6827), abs(z - 0.6827); n += dz < dr
        d = b["|d-mu|<=sd (d defined)"]
        rows.append(f"| {cn} | {100*raw:.1f} % | {100*z:.1f} % | {100*dr:.1f} / {100*dz:.1f} pp | {'yes' if dz < dr else 'no'} | {100*d:.1f} % |")
    return rows, n
L += ["## HC (rinse and repeat): the round-1 rules in each representation", ""]
summary = []
for r, k, desc in REPS:
    san = all(abs(BY(get(r, i), "S0 ancestral")["mean_delta"]) < 0.1 and abs(BY(get(r, i), "τ=1.0 (sanity)")["KS_delta"] - BY(get(r, i), "S0 ancestral")["KS_delta"]) <= max(get(r, i)["noise_floor_KS"]["delta"], BY(get(r, i), "S0 ancestral")["KS_delta_ci"][1] - BY(get(r, i), "S0 ancestral")["KS_delta_ci"][0]) for i in range(4))
    rows1, fl95, fl20, ci95, ci20 = h1(r); rows2, n2 = h2(r)
    summary.append((k, san, fl95, ci95, fl20, n2))
    L += [f"### {k}: {desc}", "", f"Sanity (ancestral mean δ ≈ 0; τ=1.0 reproduces ancestral): **{'pass' if san else 'FAIL'}**.", "",
          "**H1** (LTS vs ancestral on KS_δ; a win must be outside the bootstrap range AND larger than the human-vs-human floor)", "",
          "| corpus | ancestral KS_δ [CI] | LTS 0.95 (gain) | LTS 0.2 (gain) | floor δ | τ=0.95 wins | τ=0.2 wins |", "|---|---|---|---|---|---|---|"] + rows1
    L += ["", f"H1: τ=0.95 wins {fl95}/4 (bootstrap rule alone {ci95}/4) → **{'HOLDS' if fl95 >= 3 else 'FAILS'}**; τ=0.2 wins {fl20}/4 → **{'HOLDS' if fl20 >= 3 else 'FAILS'}**.", "",
          "**H2** (calibration to 68.27 % of the two bands on held-out real steps; the last column is the Fisher-Rao band, HD)", "",
          "| corpus | raw ±1σ coverage | \\|z\\|≤1 coverage | deviation raw / z | z nearer | \\|d−μ\\|≤σ coverage |", "|---|---|---|---|---|---|"] + rows2
    L += ["", f"H2: z nearer 68.27 % in {n2}/4 → **{'HOLDS' if n2 >= 3 else 'FAILS'}**.", ""]
L += ["### Summary of HC", "", "| rep | sanity | H1 τ=0.95 (wins/4) | H1 τ=0.2 (wins/4) | H2 (z nearer, /4) |", "|---|---|---|---|---|"]
for k, san, fl95, ci95, fl20, n2 in summary:
    L.append(f"| {k} | {'pass' if san else 'FAIL'} | {fl95} ({'HOLDS' if fl95 >= 3 else 'FAILS'}; bootstrap alone {ci95}) | {fl20} | {n2} ({'HOLDS' if n2 >= 3 else 'FAILS'}) |")
L += ["", "## Full tables: every sampler under every ruler (KS to held-out real text, within each representation; NOT comparable across representations)", ""]
for r, k, desc in REPS:
    for i, cn in enumerate(CORPORA):
        c = get(r, i)
        L += [f"### {k} / {cn}", "", "| sampler | KS_δ (a) | KS_z (b) | KS_d (c) | mean δ | sd δ | distinct-2 | dead-end | fallback |", "|---|---|---|---|---|---|---|---|---|"]
        for s in c["samplers"]:
            L.append(f"| {s['sampler']} | {s['KS_delta']:.3f} | {s['KS_z']:.3f} | {s['KS_d']:.3f} | {s['mean_delta']:+.2f} | {s['sd_delta']:.2f} | {s['distinct2']:.2f} | {s['dead_end_rate']:.3f} | {s['fallback_rate']:.3f} |")
        rr = c["real"]; L += ["", f"Real held-out: δ mean {rr['delta']['mean']:+.2f} sd {rr['delta']['sd']:.2f} · z mean {rr['z']['mean']:+.2f} sd {rr['z']['sd']:.2f} · d mean {rr['d']['mean']:.2f} sd {rr['d']['sd']:.2f}; floor δ/z/d {c['noise_floor_KS']['delta']:.3f}/{c['noise_floor_KS']['z']:.3f}/{c['noise_floor_KS']['d']:.3f}.", ""]
(HERE / "RESULTS_2.md").write_text("\n".join(L) + "\n")
print("wrote RESULTS_2.md")
