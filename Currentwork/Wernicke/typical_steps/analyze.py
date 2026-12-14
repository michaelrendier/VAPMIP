#!/usr/bin/env python3
"""analyze.py: applies the PREREG decision rules to results.json and writes RESULTS.md. Nothing here is chosen after seeing a number; every rule is quoted from PREREG.md."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
R = json.load(open(HERE / "results.json"))
BY = lambda c, name: next(s for s in c["samplers"] if s["sampler"] == name)
L = ["# typical_steps: RESULTS (2026-12-13; the PREREG was committed 21660ef before the first run)", "",
     "Rules applied mechanically by analyze.py. KS = Kolmogorov-Smirnov distance between the generated step statistic and the held-out real one (lower = closer to human text). CI = bootstrap over chains (95 %). "
     "Floor = KS between two alternate-sentence halves of the held-out text (a difference below it is not claimed).", ""]
L += ["## The data", "", "| corpus | train sents | held-out sents | vocab | held-out bigrams | covered | unread | out-of-vocab | floor δ / z / d |", "|---|---|---|---|---|---|---|---|---|"]
for c in R:
    k = c["coverage"]; f = c["noise_floor_KS"]
    L.append(f"| {c['corpus']} | {c['train_sents']} | {c['heldout_sents']} | {c['vocab']} | {k['steps']} | {k['covered']} ({100*k['covered']/k['steps']:.0f} %) | {k['unread_bigram']} ({100*k['unread_bigram']/k['steps']:.0f} %) | {k['out_of_vocab']} ({100*k['out_of_vocab']/k['steps']:.0f} %) | {f['delta']:.3f} / {f['z']:.3f} / {f['d']:.3f} |")
L += ["", "Unread = both words known but the bigram never read in training (an unread bigram is reported, never invented: no smoothing).", ""]
# sanity
L += ["## Sanity checks (a failure here would mean the code is wrong, not the hypotheses)", "", "| corpus | mean δ of ancestral samples (expect ≈ 0) | KS_δ(τ=1.0) − KS_δ(ancestral) (expect within the floor) | pass |", "|---|---|---|---|"]
for c in R:
    a, t = BY(c, "S0 ancestral"), BY(c, "τ=1.0 (sanity)")
    d = t["KS_delta"] - a["KS_delta"]
    ok = abs(a["mean_delta"]) < 0.1 and abs(d) <= max(c["noise_floor_KS"]["delta"], (a["KS_delta_ci"][1] - a["KS_delta_ci"][0]))
    L.append(f"| {c['corpus']} | {a['mean_delta']:+.3f} | {d:+.3f} | {'yes' if ok else '**NO**'} |")
# H1: PREREG says "outside the bootstrap range" AND (Measures) a difference below the human-vs-human floor is not claimed: both rules are applied and both are shown
L += ["", "## H1: LTS lowers KS_δ below ancestral's, outside the bootstrap range, in ≥ 3 of 4 corpora (and a difference below the human-vs-human floor is not claimed)", "",
      "| corpus | ancestral KS_δ [CI] | LTS 0.95 (gain) | LTS 0.2 (gain) | floor δ | τ=0.95: outside CI | τ=0.95: gain ≥ floor | τ=0.2: outside CI | τ=0.2: gain ≥ floor |", "|---|---|---|---|---|---|---|---|---|"]
ci95 = fl95 = ci20 = fl20 = 0
for c in R:
    a = BY(c, "S0 ancestral"); x, y = BY(c, "a: LTS τ=0.95"), BY(c, "a: LTS τ=0.2"); fl = c["noise_floor_KS"]["delta"]
    o95, o20 = x["KS_delta"] < a["KS_delta_ci"][0], y["KS_delta"] < a["KS_delta_ci"][0]
    f95, f20 = (a["KS_delta"] - x["KS_delta"]) >= fl, (a["KS_delta"] - y["KS_delta"]) >= fl
    ci95 += o95; fl95 += o95 and f95; ci20 += o20; fl20 += o20 and f20
    L.append(f"| {c['corpus']} | {a['KS_delta']:.3f} [{a['KS_delta_ci'][0]:.3f}, {a['KS_delta_ci'][1]:.3f}] | {x['KS_delta']:.3f} ({a['KS_delta']-x['KS_delta']:+.3f}) | {y['KS_delta']:.3f} ({a['KS_delta']-y['KS_delta']:+.3f}) | {fl:.3f} | {'yes' if o95 else 'no'} | {'yes' if f95 else 'no'} | {'yes' if o20 else 'no'} | {'yes' if f20 else 'no'} |")
L += ["", f"**H1 verdict:** bootstrap rule alone: τ=0.95 {ci95}/4, τ=0.2 {ci20}/4. With the floor rule too: τ=0.95 {fl95}/4, τ=0.2 {fl20}/4. Registered ≥ 3 of 4: τ=0.95 **{'HOLDS' if fl95 >= 3 else 'FAILS'}** (it passes the bootstrap rule alone in {ci95}/4), τ=0.2 **{'HOLDS' if fl20 >= 3 else 'FAILS'}**.", ""]
# H2
L += ["## H2: the normalised band |z| ≤ 1 is better calibrated to 68.27 % than the raw ±1σ band, on held-out real steps, in ≥ 3 of 4 corpora", "",
      "| corpus | raw band, held-out | \\|z\\|≤1, held-out | dev raw | dev z | z better | (train: raw / z, z≈68.27 % by construction) |", "|---|---|---|---|---|---|---|"]
n2 = 0
for c in R:
    b = c["band_coverage_real"]; raw, z = b["raw |s-mu|<=sd"], b["|z|<=1"]
    dr, dz = abs(raw - 0.6827), abs(z - 0.6827); n2 += dz < dr
    t = c.get("band_coverage_train", {})
    L.append(f"| {c['corpus']} | {100*raw:.1f} % | {100*z:.1f} % | {100*dr:.1f} pp | {100*dz:.1f} pp | {'yes' if dz < dr else 'no'} | {100*t.get('raw |s-mu|<=sd', float('nan')):.1f} % / {100*t.get('|z|<=1', float('nan')):.1f} % |")
L += ["", f"**H2 verdict:** z better calibrated in {n2}/4 corpora: **{'HOLDS' if n2 >= 3 else 'FAILS'}**.", ""]
# H3
L += ["## H3 (descriptive): Fisher-Rao step", "", "| corpus | Spearman ρ(d, δ) real | ρ(d, s) real | KS_d ancestral | best KS_d (sampler) | human-vs-human floor_d | any sampler below floor |", "|---|---|---|---|---|---|---|"]
for c in R:
    best = min((s for s in c["samplers"] if s["sampler"] != "τ=1.0 (sanity)"), key=lambda s: s["KS_d"])
    L.append(f"| {c['corpus']} | {c['spearman_d_vs_delta_real']:+.3f} | {c['spearman_d_vs_s_real']:+.3f} | {BY(c, 'S0 ancestral')['KS_d']:.3f} | {best['KS_d']:.3f} ({best['sampler']}) | {c['noise_floor_KS']['d']:.3f} | {'yes' if best['KS_d'] < c['noise_floor_KS']['d'] else 'no'} |")
L.append("")
# H4
L += ["## H4 (descriptive): band alone vs band + LTS, under the band's own ruler (KS; lower = closer to human)", "", "| corpus | b alone | b+LTS .95 | b+LTS .2 | c alone | c+LTS .95 | c+LTS .2 |", "|---|---|---|---|---|---|---|"]
for c in R:
    g = lambda n, k: BY(c, n)[k]
    L.append(f"| {c['corpus']} | {g('b: |z|≤1','KS_z'):.3f} | {g('b+LTS τ=0.95','KS_z'):.3f} | {g('b+LTS τ=0.2','KS_z'):.3f} | {g('c: |d-μ|≤σ','KS_d'):.3f} | {g('c+LTS τ=0.95','KS_d'):.3f} | {g('c+LTS τ=0.2','KS_d'):.3f} |")
L.append("")
# H5
L += ["## H5: REP-4(LTS) < REP-4(argmax) in every corpus", "", "| corpus | argmax | ancestral | LTS .95 | LTS .2 |", "|---|---|---|---|---|"]
ok5 = True
for c in R:
    am, an, x, y = (BY(c, n)["REP4"] for n in ("S1 argmax", "S0 ancestral", "a: LTS τ=0.95", "a: LTS τ=0.2"))
    ok5 &= (x < am) and (y < am)
    L.append(f"| {c['corpus']} | {am:.3f} | {an:.3f} | {x:.3f} | {y:.3f} |")
L += ["", f"**H5 verdict:** **{'HOLDS' if ok5 else 'FAILS'}**.", ""]
# full tables
L += ["## Every sampler, every ruler (KS to held-out real; CI in brackets)", ""]
for c in R:
    L += [f"### {c['corpus']}", "", "| sampler | KS_δ (a) | KS_z (b) | KS_d (c) | mean δ | sd δ | REP4 | distinct-2 | dead-end | fallback |", "|---|---|---|---|---|---|---|---|---|---|"]
    for s in c["samplers"]:
        L.append(f"| {s['sampler']} | {s['KS_delta']:.3f} [{s['KS_delta_ci'][0]:.3f}, {s['KS_delta_ci'][1]:.3f}] | {s['KS_z']:.3f} [{s['KS_z_ci'][0]:.3f}, {s['KS_z_ci'][1]:.3f}] | {s['KS_d']:.3f} [{s['KS_d_ci'][0]:.3f}, {s['KS_d_ci'][1]:.3f}] | {s['mean_delta']:+.2f} | {s['sd_delta']:.2f} | {s['REP4']:.3f} | {s['distinct2']:.2f} | {s['dead_end_rate']:.3f} | {s['fallback_rate']:.3f} |")
    r = c["real"]
    L += ["", f"Real held-out: δ mean {r['delta']['mean']:+.2f} sd {r['delta']['sd']:.2f} · z mean {r['z']['mean']:+.2f} sd {r['z']['sd']:.2f} · d mean {r['d']['mean']:.2f} sd {r['d']['sd']:.2f}.", ""]
(HERE / "RESULTS.md").write_text("\n".join(L) + "\n")
print("\n".join(L[:60]))
