#!/usr/bin/env python3
"""exposure_usage_stats.py — the two meanings of the weights, measured.
  dissertation = EXPOSURE: how many times a reader has met the word (counts, document spread, domain concentration).
  narrative    = USAGE:    how often a writer uses the word (rate per million words).
Reads samples/ (sample_prose.py) and Cody's own writing from the narrative list (txt/rtf/odt).  Reads only; writes out/exposure_usage.json.
No fitted curves: only counts, ranks, coverage and Spearman rank correlation (computed)."""
import collections, json, math, os, random, re, sys, zipfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk
LIST = HERE.parent / "Wernicke" / "prose_lists" / "narrative_prose.txt"

def words(text, per_sentence=False):
    return [w.lower() for s in tk.sentences(text) for w in tk.tokens(s)]
def rtf(t):
    t = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes.fromhex(m.group(1)).decode("cp1252", "ignore"), t)
    t = re.sub(r"\{\\\*[^{}]*\}", " ", t); t = re.sub(r"\\[a-z]+-?\d* ?", " ", t); return re.sub(r"[{}]", " ", t)
def own_texts():
    out = {}
    for l in LIST.read_text().splitlines():
        l = l.strip()
        if "Written Work" not in l or l.startswith("#"): continue
        p = os.path.expanduser(l)
        try:
            if p.lower().endswith(".txt"): out[p] = Path(p).read_text(errors="ignore")
            elif p.lower().endswith(".rtf"): out[p] = rtf(Path(p).read_text(errors="ignore"))
            elif p.lower().endswith(".odt"): out[p] = re.sub(r"<[^>]+>", " ", zipfile.ZipFile(p).read("content.xml").decode("utf8", "ignore"))
        except Exception: pass
    return out
def domain(loc):
    return ("Stanford (philosophy)" if "StanfordEncyclopedia" in loc else "DIY/survival/practical" if "DIY-ebooks" in loc or "diy" in loc.lower()
            else "blockchain/computing" if "lockchain" in loc or "Computing" in loc else "other dissertation")
def cover(c, ns=(100, 1000, 10000)):
    tot = sum(c.values()); r = sorted(c.values(), reverse=True)
    return {f"top{n}_share_of_tokens": round(sum(r[:n]) / tot, 4) for n in ns}
def bands(c):
    return {f">={k}": sum(1 for v in c.values() if v >= k) for k in (1, 2, 10, 100, 1000, 10000)}
def spearman(a, b):
    def rk(x):
        o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rk(a), rk(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))

res = {}
# ---------------- dissertation: exposure ----------------
rows = [l.split("\t") for l in (HERE / "samples" / "dissertation.tsv").read_text().splitlines()]
docs = {}                                     # id -> (domain, Counter)
for i, loc, n in rows:
    f = HERE / "samples" / "dissertation" / f"{int(i):04d}.txt"
    if f.exists(): docs[i] = (domain(loc), collections.Counter(words(f.read_text(errors="replace"))))
tot = collections.Counter(); dom = collections.defaultdict(collections.Counter); dspread = collections.Counter(); ddom = collections.defaultdict(collections.Counter)
for i, (d, c) in docs.items():
    tot.update(c); dom[d].update(c); dspread.update(c.keys()); ddom[d].update(c.keys())
res["dissertation"] = {"documents": len(docs), "tokens": sum(tot.values()), "types": len(tot), "hapax_types": sum(1 for v in tot.values() if v == 1),
                       "types_by_times_seen": bands(tot), **cover(tot), "types_in_>=10_documents": sum(1 for v in dspread.values() if v >= 10),
                       "domains": {d: {"documents": sum(1 for x in docs.values() if x[0] == d), "tokens": sum(c.values()), "types": len(c), "hapax_share_of_types": round(sum(1 for v in c.values() if v == 1) / len(c), 3), "types_by_times_seen": bands(c), **cover(c)} for d, c in dom.items()}}
# vocabulary growth (Heaps): types met after reading X tokens, documents in a seeded shuffled order
order = list(docs); random.Random(20261201).shuffle(order); seen = set(); n = 0; growth = []; mark = [10 ** k for k in range(4, 8)] + [res["dissertation"]["tokens"]]
for i in order:
    seen.update(docs[i][1]); n += sum(docs[i][1].values())
    while mark and n >= mark[0]: growth.append((mark.pop(0), len(seen)))
res["dissertation"]["growth_tokens_read_vs_types_met"] = growth
# domain-owned words: >=50 hits overall and NO hit in the other domain (a definition; the earlier 90 %-share rule just echoed domain size: "of" came out as Stanford's)
owned = collections.defaultdict(list)
for w, v in tot.items():
    if v < 50: continue
    hit = [d for d in dom if dom[d][w]]
    if len(hit) == 1: owned[hit[0]].append((w, v))
res["dissertation"]["domain_owned_words"] = {d: {"n": len(x), "median_times_seen": sorted(v for _, v in x)[len(x) // 2], "top": sorted(x, key=lambda t: -t[1])[:15]} for d, x in owned.items()}
# ---------------- narrative: usage ----------------
ndocs = {}
for f in sorted((HERE / "samples" / "narrative").glob("*.txt")): ndocs[f.name] = collections.Counter(words(f.read_text(errors="replace")))
nt = collections.Counter(); nsp = collections.Counter()
for c in ndocs.values(): nt.update(c); nsp.update(c.keys())
own = {p: collections.Counter(words(t)) for p, t in own_texts().items()}; ot = collections.Counter()
for c in own.values(): ot.update(c)
NT, OT = sum(nt.values()), sum(ot.values())
res["narrative_novels"] = {"documents": len(ndocs), "tokens": NT, "types": len(nt), "hapax_types": sum(1 for v in nt.values() if v == 1), "types_by_times_seen": bands(nt), **cover(nt),
                           "types_in_all_documents": sum(1 for v in nsp.values() if v == len(ndocs)), "types_in_one_document_only": sum(1 for v in nsp.values() if v == 1),
                           "share_of_types_in_one_document_only": round(sum(1 for v in nsp.values() if v == 1) / len(nt), 3),
                           "share_of_tokens_in_one_document_only_types": round(sum(nt[w] for w, v in nsp.items() if v == 1) / NT, 4)}
res["own_writing"] = {"documents": len(own), "tokens": OT, "types": len(ot), "hapax_types": sum(1 for v in ot.values() if v == 1), "hapax_share_of_types": round(sum(1 for v in ot.values() if v == 1) / max(1, len(ot)), 3),
                      "types_by_times_used": bands(ot), **cover(ot, (100, 1000)),
                      "types_also_used_in_the_novels": sum(1 for w in ot if w in nt), "share_of_own_tokens_that_are_novel_vocabulary": round(sum(v for w, v in ot.items() if w in nt) / OT, 4),
                      "own_types_absent_from_novels_and_dissertation_samples": sum(1 for w in ot if w not in nt and w not in tot)}
# usage rate per million; own vs novels (>=10 own uses)
rate = lambda c, T, w: c[w] / T * 1e6
over = sorted(((w, ot[w], rate(ot, OT, w), rate(nt, NT, w)) for w in ot if ot[w] >= 10 and w in nt), key=lambda x: -(x[2] / max(x[3], 1e-9)))
res["own_writing"]["used_far_more_than_novels"] = [(w, n, round(a), round(b)) for w, n, a, b in over[:12]]
res["own_writing"]["used_far_less_than_novels"] = [(w, n, round(a), round(b)) for w, n, a, b in over[-12:]]
res["own_writing"]["own_words_novels_never_use"] = sorted(((w, v) for w, v in ot.items() if v >= 3 and w not in nt), key=lambda x: -x[1])[:15]
# ---------------- the two axes together ----------------
# exposure axis E = times seen in dissertation sample; usage axis U = rate per million in novels.  words in either with total >= 20
both = [w for w in set(tot) | set(nt) if tot[w] + nt[w] >= 20]
D = sum(tot.values())
grid = collections.Counter()
def band(x): return "0" if x == 0 else "1-9" if x < 10 else "10-99" if x < 100 else "100-999" if x < 1000 else "1000+"
for w in both: grid[(band(tot[w]), band(nt[w]))] += 1
res["grid_exposure_dissertation_x_usage_narrative"] = {f"E{e}|U{u}": n for (e, u), n in sorted(grid.items())}
res["words_total>=20"] = len(both)
res["only_dissertation_ge20"] = sum(1 for w in both if nt[w] == 0); res["only_narrative_ge20"] = sum(1 for w in both if tot[w] == 0)
# exposure vs the reading grade (pooled) for words with >=20 hits: does a word met more often sit at a lower grade level?
from synset_store import SynsetStore
S = SynsetStore.load(HERE / "WordNet.pilot.bin")
ws = [w for w in S.usage if S.usage[w][0] + S.usage[w][1] >= 20]
cnt = [math.log10(S.usage[w][0] + S.usage[w][1]) for w in ws]; gr = [(S.usage[w][2] + S.usage[w][3]) / (S.usage[w][0] + S.usage[w][1]) for w in ws]
res["spearman_log10count_vs_mean_FK_grade_(words>=20 hits)"] = {"n": len(ws), "rho": round(spearman(cnt, gr), 3)}
(HERE / "out").mkdir(exist_ok=True); (HERE / "out" / "exposure_usage.json").write_text(json.dumps(res, indent=1, default=list))
print(json.dumps(res, indent=1, default=list))
