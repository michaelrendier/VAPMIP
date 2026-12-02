#!/usr/bin/env python3
"""ingest_pilot.py — the whole update cycle on the samples, into WordNet.pilot.bin (never into monad3_c.bin).
 1 read each document -> sentences -> words; per word: counts and FK-grade sums per register  (observe_words)
 2 words WordNet does not know: typo / variant classification (typo_variants) -> alias events, or left unplaced
 3 DEFINED edges (edge_reader): X is made a NEW synset only if X is not a WordNet lemma and not an alias; Y must be a WordNet lemma with exactly ONE synset
   (no word-sense guessing: a polysemous Y is skipped and counted).  WordNet's own synsets keep their base counts; only reciprocals on Y change.
 4 report: new synsets, edges, how many existing synsets' gamma_radial moved (propagation), time, replay check.
Journal: out/pilot-<n>.journal.jsonl (a fresh file each run; nothing is overwritten)."""
import collections, json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, edge_reader as er, typo_variants as tv, edge_pilot_lib as lib
from synset_store import SynsetStore
from nltk.corpus import wordnet as wn
from nltk.stem import WordNetLemmatizer
LEM = WordNetLemmatizer()
n = 1
while (HERE / "out" / f"pilot-{n}.journal.jsonl").exists(): n += 1
J = HERE / "out" / f"pilot-{n}.journal.jsonl"
t0 = time.time(); S = SynsetStore.from_wordnet(journal=J); V = tv.Vocabulary()
base_g = {i: S.gamma(i) for i in range(len(S.rec))}
stat = collections.Counter(); new_names = []
def lemma(w):
    for p in "nv":
        l = LEM.lemmatize(w, p)
        if wn.synsets(l, pos=p): return l
    return w
for reg in ("narrative", "dissertation"):
    docs = {f.name: f.read_text(encoding="utf-8", errors="replace") for f in sorted((HERE / "samples" / reg).glob("*.txt"))}
    perdoc = {}
    for d, t in docs.items():
        c = collections.Counter(); g = collections.Counter(); sents = tk.sentences(t); perdoc[d] = sents
        for s in sents:
            w = [x.lower() for x in tk.tokens(s)]
            if len(w) < 3: continue
            gr = tk.grade(w)
            for x in w: c[x] += 1; g[x] += gr
        S.observe_words(reg, d, dict(c), dict(g)); stat[reg + "_tokens"] += sum(c.values())
    # 2 variants / typos for words WordNet lacks, using this register's own counts and document spread
    tot = collections.Counter(); dcount = collections.Counter()
    for u in S.usage:
        pass
    for d, sents in perdoc.items():
        seen = set()
        for s in sents:
            for x in tk.tokens(s):
                tot[x.lower()] += 1; seen.add(x.lower())
        dcount.update(seen)
    for w, c in tot.items():
        if V.known(w) or len(w) < 3: continue
        r = tv.classify(w, V, count=c, counts=tot, docs=dcount[w])
        if r["class"].startswith("typo") and r.get("decision") == "accept": stat["typo_candidates_NOT_applied_scraped_text"] += 1   # keyboard model is for hand-typed text only (typo_pilot finding)
        elif r["class"] == "variant": S.alias(w, r["target"], "variant:" + r["kind"], f"register={reg} count={c}"); stat["alias_variant"] += 1
    # 3 defined edges
    for d, sents in perdoc.items():
        for s in sents:
            for e in er.read(s, lib.is_common):
                stat["edges_read"] += 1
                y = lemma(e["y"].lower()); sy = wn.synsets(y)
                if len(sy) != 1 or sy[0].pos() != 'n': stat["skipped_Y_not_a_monosemous_noun"] += 1; continue
                x = e["x"].lower()
                if V.known(x) or lemma(x) != x and wn.synsets(lemma(x)) or x in S.aliases: stat["skipped_X_is_known_or_alias"] += 1; continue
                if not x.isalpha(): stat["skipped_X_not_alpha"] += 1; continue
                i = S.new_synset(x, "n", "", evidence=f"{reg}:{d}")
                r = S.add_edge(i, e["rel"], S.id_of(sy[0].name()), e["pattern"], e["evidence"], source=f"{reg}:{d}")
                stat["edge_" + r] += 1
                if S.names[i] not in new_names: new_names.append(S.names[i])
S.save(HERE / "WordNet.pilot.bin"); t1 = time.time()
moved = [(i, base_g[i], S.gamma(i)) for i in range(len(base_g)) if base_g[i] != S.gamma(i)]
r = SynsetStore.from_wordnet(); r.replay(J); r.save(HERE / "out" / "replay.bin")
same = (HERE / "out" / "replay.bin").read_bytes() == (HERE / "WordNet.pilot.bin").read_bytes()
print("run", n, "seconds", round(t1 - t0, 1), "journal bytes", J.stat().st_size)
print(dict(stat)); print("new synsets", S.n_new(), "usage words", len(S.usage), "aliases", len(S.aliases))
print("existing WordNet synsets whose gamma_radial moved:", len(moved), "of", len(base_g))
for i, a, b in sorted(moved, key=lambda x: -abs((x[2] or 0) - (x[1] or 0)))[:8]: print("   ", S.names[i], a, "->", b)
print("replay of the journal reproduces WordNet.pilot.bin byte for byte:", same)
for nm in new_names[:12]:
    i = S.id_of(nm); print("   ", nm, S.vec19(i), S.gamma(i))
