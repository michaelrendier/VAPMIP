#!/usr/bin/env python3
"""calm_down_lexicons.py: STAGE A2 (WordNet only; no GoEmotions text is read). Freezes the lexicons of the radius-1 maps of calm_down_map.py (same graph, same seeds).
For each lemma of a map: share = (WordNet's own sense count of the lemma inside the map's synsets) / (its sense count over ALL synsets); a lemma with no counts at all uses
(number of its synsets in the map) / (number of its synsets). A lemma is DOMINANT (kept) when share >= 0.5: the map's sense is the lemma's majority sense (a convention, assigned, not tuned).
Multi-word lemmas (calm_down, cool_off ...) are phrases. Output: calm_down_lexicons.json (the frozen input of PREREG.md)."""
import json, runpy
from pathlib import Path
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent
ns = runpy.run_path(str(HERE / "calm_down_map.py"))               # rebuilds the same graph and seeds (writes calm_down_map_output.md again, unchanged)
adj, S = ns["adj"], ns["S"]
out, rep = {}, ["# the frozen lexicons (Stage A2)", ""]
for k, ss in S.items():
    syn = set(ss)
    for s in ss: syn |= adj[s]
    lem = {}
    for s in syn:
        for l in s.lemmas():
            lem.setdefault(l.name().lower(), set()).add(s)
    keep, drop = {}, {}
    for w, inmap in lem.items():
        lemmas = wn.lemmas(w)
        tot = sum(x.count() for x in lemmas); inm = sum(x.count() for x in lemmas if x.synset() in syn)
        share = inm / tot if tot else sum(1 for x in lemmas if x.synset() in syn) / max(len(lemmas), 1)
        (keep if share >= 0.5 else drop)[w.replace("_", " ")] = round(share, 3)
    out[k] = {"kept": keep, "dropped": drop}
    rep += [f"## {k}: {len(keep)} kept, {len(drop)} dropped (share < 0.5)", "", "kept: " + ", ".join(sorted(keep)), "", "dropped: " + ", ".join(f"{w} ({v})" for w, v in sorted(drop.items(), key=lambda x: x[0])), ""]
(HERE / "calm_down_lexicons.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)); (HERE / "calm_down_lexicons.md").write_text("\n".join(rep) + "\n"); print("\n".join(rep)[:6000])
