#!/usr/bin/env python3
"""connector_models.py: round 3 (PREREG_3_connectors_kept.md). The constructor test with the connecting words KEPT: what class / what content word comes next, given the nearest earlier content
token (the 'anchor') and the connecting classes since it. Matched-step comparisons (both models must cover the step), bootstrap over held-out sentences. No smoothing, no backoff, no constants.
Run: VAPMIP/.venv/bin/python connector_models.py   -> results_connectors.json"""
import collections, json, math, sys, time, zlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0]]                                        # typical_steps parses sys.argv at import: keep its defaults
import typical_steps as T
import constructors as K

BOOT, SEED = 200, 2026
CONTENT = K.CONTENT


def positions(sent):
    """Yield (i, anchor, connectors since the anchor) BEFORE token i is consumed. anchor = (word, class) of the nearest earlier content token, or None."""
    anchor, conn = None, []
    for i, (w, c) in enumerate(sent):
        yield i, anchor, tuple(conn)
        if c in CONTENT:
            anchor, conn = (w, c), []
        else:
            conn.append(c)


# task A: next CLASS.  model -> context function(sent, i, anchor, conn) or None when the context is not available at this position
A_MODELS = {
    "U":  lambda s, i, a, cn: (),
    "A0": lambda s, i, a, cn: ("conn", cn) if a is not None else None,
    "A1": lambda s, i, a, cn: (s[i - 1][1],) if i >= 1 else None,
    "A2": lambda s, i, a, cn: (s[i - 2][1], s[i - 1][1]) if i >= 2 else None,
    "A3": lambda s, i, a, cn: (s[i - 3][1], s[i - 2][1], s[i - 1][1]) if i >= 3 else None,
    "A4": lambda s, i, a, cn: (a[1], cn) if a is not None else None,
    "A5": lambda s, i, a, cn: (a[0], cn) if a is not None else None,
}
# task B: next CONTENT WORD (target positions: the token is a content word AND an anchor exists)
B_MODELS = {
    "B0": lambda s, i, a, cn: (),
    "B1": lambda s, i, a, cn: (a[0],),
    "B2": lambda s, i, a, cn: (a[0], cn),
    "B3": lambda s, i, a, cn: (a[1], cn),
}
# NULL contexts (PREREG_3 amendment): the base context plus a label that cannot know the target: crc32 of the words before position i, modulo m. Pure selection effect by construction.
GRID = [2, 8, 32, 128, 512, 2048, 8192]
label = lambda s, i, m: zlib.crc32(" ".join(w for w, _ in s[:i]).encode()) % m
for _m in GRID:
    A_MODELS[f"NA{_m}"] = (lambda m: lambda s, i, a, cn: (s[i - 1][1], label(s, i, m)) if i >= 1 else None)(_m)     # A1 + noise
    A_MODELS[f"NU{_m}"] = (lambda m: lambda s, i, a, cn: (label(s, i, m),))(_m)                                   # unigram + noise
    A_MODELS[f"NA4_{_m}"] = (lambda m: lambda s, i, a, cn: (a[1], cn, label(s, i, m)) if a is not None else None)(_m)   # A4 + noise (reference for A5 vs A4)
    B_MODELS[f"NB1_{_m}"] = (lambda m: lambda s, i, a, cn: (a[0], label(s, i, m)) if a is not None else None)(_m)      # B1 + noise (reference for B2 vs B1)
    B_MODELS[f"NB{_m}"] = (lambda m: lambda s, i, a, cn: (label(s, i, m),) if a is not None else None)(_m)       # B0 + noise
A_PAIRS = [("A1", "U"), ("A0", "U"), ("A4", "U"), ("A2", "A1"), ("A3", "A1"), ("A3", "A2"), ("A4", "A1"), ("A4", "A0"), ("A5", "A4"), ("A5", "A1")]
B_PAIRS = [("B1", "B0"), ("B2", "B0"), ("B3", "B0"), ("B2", "B1"), ("B3", "B1")]
A_PAIRS += [(f"NA{m}", "A1") for m in GRID] + [(f"NU{m}", "U") for m in GRID]
B_PAIRS += [(f"NB{m}", "B0") for m in GRID] + [(f"NB1_{m}", "B1") for m in GRID]
A_PAIRS += [(f"NA4_{m}", "A4") for m in GRID]


def train_tables(train, models, task):
    tabs = {m: collections.defaultdict(collections.Counter) for m in models}
    for sent in train:
        for i, a, cn in positions(sent):
            if task == "B" and not (sent[i][1] in CONTENT and a is not None):
                continue
            tgt = sent[i][1] if task == "A" else sent[i][0]
            for m, f in models.items():
                ctx = f(sent, i, a, cn)
                if ctx is not None:
                    tabs[m][ctx][tgt] += 1
    return tabs


def ce_of(tab, ctx, tgt):
    row = tab.get(ctx)
    if row is None:
        return None
    n = row.get(tgt)
    return None if not n else -math.log2(n / sum(row.values()))


def evaluate(train, held, models, task, pairs):
    tabs = train_tables(train, models, task)
    # totals per context (cached sums)
    tot = {m: {c: sum(r.values()) for c, r in t.items()} for m, t in tabs.items()}
    steps = []                                                   # per held-out step: sentence id, {model: CE or None}, {model: eligible}
    for si, sent in enumerate(held):
        for i, a, cn in positions(sent):
            if task == "B" and not (sent[i][1] in CONTENT and a is not None):
                continue
            tgt = sent[i][1] if task == "A" else sent[i][0]
            ce, el = {}, {}
            for m, f in models.items():
                ctx = f(sent, i, a, cn)
                el[m] = ctx is not None
                if ctx is None:
                    ce[m] = None
                    continue
                row = tabs[m].get(ctx)
                n = row.get(tgt) if row else None
                ce[m] = -math.log2(n / tot[m][ctx]) if n else None
            steps.append((si, ce, el, len(cn) > 0))
    sid = np.array([s[0] for s in steps])
    nsent = len(held)
    res = {"n_steps": len(steps), "pairs": {}, "models": {}}
    for m in models:
        elig = sum(1 for s in steps if s[2][m])
        cov = sum(1 for s in steps if s[1][m] is not None)
        res["models"][m] = {"eligible": elig, "covered": cov, "coverage": cov / max(elig, 1), "contexts": len(tabs[m])}
    rng = np.random.default_rng(SEED)
    for x, r in pairs:
        keep = [(s[0], s[1][r], s[1][x]) for s in steps if s[1][r] is not None and s[1][x] is not None]
        if not keep:
            res["pairs"][f"{x} vs {r}"] = {"n": 0}
            continue
        ids = np.array([k[0] for k in keep]); cr = np.array([k[1] for k in keep]); cx = np.array([k[2] for k in keep])
        d = cr - cx
        sum_d = np.bincount(ids, weights=d, minlength=nsent); cnt = np.bincount(ids, minlength=nsent).astype(float)
        boots = []
        for _ in range(BOOT):
            pick = rng.integers(0, nsent, nsent)
            n = cnt[pick].sum()
            if n > 0:
                boots.append(sum_d[pick].sum() / n)
        eligible_x = res["models"][x]["covered"]
        res["pairs"][f"{x} vs {r}"] = {"n": int(len(d)), "CE_ref": float(cr.mean()), "CE_x": float(cx.mean()), "delta": float(d.mean()),
                                       "ci": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))], "x_coverage": res["models"][x]["coverage"], "matched_share_of_x_covered": len(d) / max(eligible_x, 1)}
    # EXPLORATORY (not registered; added after the first results): the same matched Δ split by whether any connector sits between the anchor and this position.
    # With no connector since the anchor, A4's context equals A1's, so the overall A4 vs A1 is diluted by those steps.
    res["strata"] = {}
    for x, r in ([("A4", "A1"), ("A4", "A0"), ("A2", "A1"), ("A3", "A1")] if task == "A" else []):
        for name, flag in (("connectors since anchor", True), ("none since anchor (anchor is the previous token)", False)):
            keep = [(s[0], s[1][r], s[1][x]) for s in steps if s[3] == flag and s[1][r] is not None and s[1][x] is not None]
            if not keep:
                continue
            ids = np.array([k[0] for k in keep]); d = np.array([k[1] - k[2] for k in keep])
            sum_d = np.bincount(ids, weights=d, minlength=nsent); cnt = np.bincount(ids, minlength=nsent).astype(float)
            rng2 = np.random.default_rng(SEED + 7)
            boots = [sum_d[pick].sum() / max(cnt[pick].sum(), 1) for pick in (rng2.integers(0, nsent, nsent) for _ in range(BOOT))]
            res["strata"][f"{x} vs {r} | {name}"] = {"n": int(len(d)), "delta": float(d.mean()), "ci": [float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))]}
    return res


def main():
    corp = T.load_corpora()
    out = []
    for name, texts in corp.items():
        t0 = time.time()
        tg = K.tag_corpus(name, texts)
        train, held = [], []
        for tt in tg:
            k = int(len(tt) * 0.9)
            train += tt[:k]; held += tt[k:]
        a = evaluate(train, held, A_MODELS, "A", A_PAIRS)
        b = evaluate(train, held, B_MODELS, "B", B_PAIRS)
        # internal consistency (the registered sanity): a model against itself gains exactly 0, and matched n never exceeds either model's coverage
        sane = all(p["n"] <= min(a["models"][x]["covered"], a["models"][r]["covered"]) for (x, r), p in ((k.split(" vs "), v) for k, v in a["pairs"].items()) if p["n"])
        out.append({"corpus": name, "train_sents": len(train), "heldout_sents": len(held), "A": a, "B": b, "sanity_matched_le_coverage": bool(sane), "seconds": round(time.time() - t0, 1)})
        for task, res in (("A", a), ("B", b)):                  # the null curve per reference: (coverage of the noise model, its Δ) at each grid point
            res["null_curve"] = {ref: [(res["models"][x]["coverage"], res["pairs"][f"{x} vs {r}"].get("delta")) for x, r in ((f"{pre}{m}", ref) for m in GRID)] for pre, ref in ((("NA", "A1"), ("NU", "U"), ("NA4_", "A4")) if task == "A" else (("NB", "B0"), ("NB1_", "B1")))}
        print(f"== {name}: A steps {a['n_steps']}  B steps {b['n_steps']}  ({out[-1]['seconds']} s)", flush=True)
        for k, v in list(a["pairs"].items()) + list(b["pairs"].items()):
            if v["n"]:
                print(f"   {k:12s} n {v['n']:6d}  Δ {v['delta']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}]  x-coverage {100*v['x_coverage']:.0f} %", flush=True)
    (HERE / "results_connectors.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("wrote results_connectors.json")


if __name__ == "__main__":
    main()
