#!/usr/bin/env python3
"""typo_pilot.py — the typo/variant classifier on the user's REAL out-of-vocabulary words.
Source words: tokens not known to WordNet in the user's own writing (samples are drawn from the narrative list; here the 'Written Work' files are read directly)
and in the dissertation/narrative samples.  Output: a table per class; the typo candidates are for HAND checking (are they what the author meant?)."""
import collections, os, re, sys, json
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, typo_variants as tv
V = tv.Vocabulary()
lst = HERE.parent / "Wernicke" / "prose_lists" / "narrative_prose.txt"
own = [os.path.expanduser(l.strip()) for l in lst.read_text().splitlines() if "Written Work" in l and l.strip().endswith((".txt", ".TXT"))]
texts = {"own writing": [Path(p).read_text(errors="ignore") for p in own]}
for reg in ("narrative", "dissertation"):
    texts[reg + " sample"] = [f.read_text(errors="ignore") for f in sorted((HERE / "samples" / reg).glob("*.txt"))]
out = {}
for name, ts in texts.items():
    c = collections.Counter(); capd = collections.Counter(); dc = collections.Counter()
    for t in ts:
        dc.update({w.lower() for s_ in tk.sentences(t) for w in tk.tokens(s_)})
    for t in ts:
        for s_ in tk.sentences(t):
            tt = tk.tokens(s_)
            for i, w in enumerate(tt):
                c[w.lower()] += 1
                if i and w[0].isupper(): capd[w.lower()] += 1
    oov = {w: n for w, n in c.items() if not V.known(w) and len(w) >= 3}
    cls = collections.defaultdict(list)
    for w, n in oov.items():
        r = tv.classify(w, V, count=n, counts=c, capitalised=capd[w] > 0 and capd[w] >= n / 2, docs=dc[w]); cls[r["class"] + (":" + r.get("decision", r.get("kind", "")) if r["class"] != "unplaced" else "")].append((w, n, r.get("candidates") or r.get("target")))
    out[name] = {k: len(v) for k, v in cls.items()}
    print(f"\n== {name}: {sum(c.values()):,} tokens, {len(c):,} types, {len(oov):,} not known to WordNet")
    for k, v in sorted(cls.items(), key=lambda kv: -len(kv[1])):
        v.sort(key=lambda x: -x[1])
        print(f"  {k:32s} {len(v):6d}   e.g. " + ", ".join(f"{w}({n})->{t}" if t else f"{w}({n})" for w, n, t in v[:8]))
    (HERE / "out" / f"typo_{name.split()[0]}.json").write_text(json.dumps({k: v[:200] for k, v in cls.items()}, indent=0))
