#!/usr/bin/env python3
"""edge_pilot.py — run edge_reader over the samples; test what it finds against WordNet itself.
Independent check: for an edge (X hypernyms Y) where BOTH words are in WordNet, does any sense of X have a sense of Y among its
hypernym ancestors?  (agreement, not truth: WordNet can lack a true relation).  Edges with a word WordNet lacks go to out/edges_*.tsv for hand audit."""
import collections, json, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, edge_reader as er
from nltk.corpus import wordnet as wn
from nltk.stem import WordNetLemmatizer
LEM = WordNetLemmatizer()

def lem(w): 
    w = w.lower(); 
    for p in "nv":
        l = LEM.lemmatize(w, p)
        if wn.synsets(l, pos=p): return l
    return w
def is_common(w):
    return any(l.name().islower() or True for s in wn.synsets(w.lower()) if not s.instance_hypernyms() for l in s.lemmas() if l.name().lower() == w.lower())
def ancestors(s): return {a for p in s.hypernym_paths() for a in p} | {a for p in s.instance_hypernyms() for q in p.hypernym_paths() for a in q} | set(s.instance_hypernyms())
res = {}
for reg in ("narrative", "dissertation"):
    edges = []; nsent = 0; nbytes = 0
    for f in sorted((HERE / "samples" / reg).glob("*.txt")):
        t = f.read_text(encoding="utf-8", errors="replace"); nbytes += len(t)
        for s in tk.sentences(t):
            nsent += 1
            for e in er.read(s, is_common): e["file"] = f.name; edges.append(e)
    by = collections.Counter(e["pattern"] for e in edges)
    agree = dis = unk = 0; dis_ex = []; unk_rows = []; seen = set()
    for e in edges:
        key = (e["x"].lower(), e["rel"], e["y"].lower())
        if key in seen: continue
        seen.add(key)
        x, y = lem(e["x"]), lem(e["y"]); sx, sy = wn.synsets(x), wn.synsets(y)
        if e["rel"] in ("hypernyms", "instance_hypernyms") and sx and sy:
            ok = any(b in ancestors(a) for a in sx for b in sy)
            if ok: agree += 1
            else: dis += 1; dis_ex.append(e)
        elif not sx and sy: unk_rows.append(e)
    res[reg] = {"MB": nbytes / 1e6, "sentences": nsent, "edges": len(edges), "distinct": len(seen), "per_MB": len(edges) / (nbytes / 1e6),
                "by_pattern": dict(by), "both_in_wordnet": agree + dis, "agree": agree, "disagree": dis,
                "agree_rate": agree / max(1, agree + dis), "x_not_in_wordnet": len(unk_rows)}
    random.Random(20261201).shuffle(unk_rows); random.Random(1).shuffle(dis_ex)
    for name, rows in (("new", unk_rows[:40]), ("disagree", dis_ex[:40])):
        (HERE / "out" / f"edges_{reg}_{name}.tsv").write_text("\n".join(f"{e['pattern']}\t{e['x']}\t{e['rel']}\t{e['y']}\t{e['evidence'][:200]}" for e in rows))
(HERE / "out" / "edge_pilot.json").write_text(json.dumps(res, indent=1))
for r, v in res.items(): print(r, json.dumps({k: (round(x, 3) if isinstance(x, float) else x) for k, x in v.items()}))
