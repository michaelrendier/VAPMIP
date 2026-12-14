#!/usr/bin/env python3
"""calm_down_map.py: STAGE A (WordNet only, no GoEmotions data is read). The WordNet context of "calm down" (the action) against "calming" (the feeling), as the beginning of the map.
Graph: every synset; undirected edges from the 19 relation methods of wsd.py plus antonyms and derivationally related forms (lemma level, lifted to synsets). Distances are unweighted shortest paths.
Seeds (ASSIGNED, by the glosses printed in calm_down_map_output.md): RESP = calm.v.01 (make calm: what the RESPONSE does); USER = calm.v.03, lull.v.02 (become calm after agitation: what the USER does);
FEEL = composure.n.01, calm.s.01 (the feeling); NOUN = appeasement.n.01 (WordNet's noun 'calming'); SRC = agitate.v.02 (antonym of calm.v.01), discomposure.n.02 (antonym of composure.n.01),
agitation.n.01 and agitation.n.03 (the nouns named in calm.v.03's gloss, 'a state of agitation': the two senses that are a mental state or feeling). Each emotion label of GoEmotions = its noun synsets; a label's distance to a seed set = the minimum over its noun senses."""
import collections
from pathlib import Path
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent
RELS = ['hypernyms', 'instance_hypernyms', 'hyponyms', 'instance_hyponyms', 'member_holonyms', 'substance_holonyms', 'part_holonyms', 'member_meronyms', 'substance_meronyms', 'part_meronyms',
        'attributes', 'entailments', 'causes', 'also_sees', 'verb_groups', 'similar_tos', 'topic_domains', 'region_domains', 'usage_domains']
adj = collections.defaultdict(set)
for s in wn.all_synsets():
    for m in RELS:
        for t in getattr(s, m)(): adj[s].add(t); adj[t].add(s)
    for l in s.lemmas():
        for a in l.antonyms(): adj[s].add(a.synset()); adj[a.synset()].add(s)
        for d in l.derivationally_related_forms(): adj[s].add(d.synset()); adj[d.synset()].add(s)
def bfs(seeds):
    dist = {s: 0 for s in seeds}; q = collections.deque(seeds)
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist: dist[v] = dist[u] + 1; q.append(v)
    return dist
SEEDS = {"RESP": ["calm.v.01"], "USER": ["calm.v.03", "lull.v.02"], "FEEL": ["composure.n.01", "calm.s.01"], "NOUN": ["appeasement.n.01"],
         "SRC": ["agitate.v.02", "discomposure.n.02", "agitation.n.01", "agitation.n.03"]}
S = {k: [wn.synset(n) for n in v] for k, v in SEEDS.items()}; D = {k: bfs(v) for k, v in S.items()}
out = ["# calm down vs calming: the WordNet map (Stage A; WordNet only, no GoEmotions data read)", "", "## The seeds and their radius-1 context (19 relations + antonyms + derivationally related forms)", ""]
lem = {}
for k, ss in S.items():
    out.append(f"### {k}: " + ", ".join(s.name() for s in ss))
    L = set()
    for s in ss:
        out.append(f"* **{s.name()}**: {s.definition()}")
        nb = sorted(adj[s], key=lambda x: x.name())
        out.append("  neighbours: " + ", ".join(n.name() for n in nb))
        L |= {l.name().lower().replace("_", " ") for n in [s] + nb for l in n.lemmas()}
    lem[k] = L; out.append(f"  lemmas in the radius-1 map: {len(L)}"); out.append("")
J = lambda a, b: len(lem[a] & lem[b]) / len(lem[a] | lem[b])
out += ["## Overlap of the radius-1 lemma sets (Jaccard)", "", "| | RESP | USER | FEEL | NOUN | SRC |", "|---|---|---|---|---|---|"]
for a in S: out.append(f"| {a} | " + " | ".join(f"{J(a, b):.2f}" for b in S) + " |")
labels = "admiration amusement anger annoyance approval caring confusion curiosity desire disappointment disapproval disgust embarrassment excitement fear gratitude grief joy love nervousness optimism pride realization relief remorse sadness surprise".split()
out += ["", "## Each GoEmotions label's distance (unweighted path length, minimum over its noun senses) to the seed sets", "",
        "| label | to SRC (agitation) | to FEEL (composure, calm) | to RESP (make calm) | to USER (become calm) | nearer to | sense nearest SRC / FEEL |", "|---|---|---|---|---|---|---|"]
rows = {}
for lab in labels:
    ss = wn.synsets(lab, "n")
    def best(k):
        c = [(D[k].get(s, 99), s.name()) for s in ss]; return min(c) if c else (99, "-")
    (ds, ns), (df, nf), (dr, _), (du, _) = best("SRC"), best("FEEL"), best("RESP"), best("USER")
    side = "SRC" if ds < df else "FEEL" if df < ds else "tie"
    rows[lab] = (ds, df, side)
    out.append(f"| {lab} | {ds} | {df} | {dr} | {du} | {side} | {ns} / {nf} |")
srcside = sorted(l for l, r in rows.items() if r[2] == "SRC"); feelside = sorted(l for l, r in rows.items() if r[2] == "FEEL"); tie = sorted(l for l, r in rows.items() if r[2] == "tie")
out += ["", f"**Nearer to the agitation seeds (SRC):** {', '.join(srcside)}", f"**Nearer to the feeling seeds (FEEL):** {', '.join(feelside)}", f"**Tied:** {', '.join(tie) or 'none'}",
        "", "The earlier assigned set (axis_test/PREREG.md) was NC = anger, annoyance, disgust, fear, nervousness; PLAY = amusement; POS = admiration, approval, gratitude, joy, love, optimism, pride, relief, caring."]
(HERE / "calm_down_map_output.md").write_text("\n".join(out) + "\n"); print("\n".join(out[-34:]))
