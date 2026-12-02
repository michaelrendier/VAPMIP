#!/usr/bin/env python3
"""register_contrast.py — what differs, measurably, between the narrative sample and the dissertation sample.
Reads samples/<register>/*.txt (made by sample_prose.py).  Writes out/register_contrast.json and prints a report.
Every number is COMPUTED on the sample (stated size).  WSD stand-in = first WordNet sense of the lemma (crude, flagged)."""
import json, math, sys, collections, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, wordnet_boxkite as wb
from nltk.corpus import wordnet as wn
from nltk.stem import WordNetLemmatizer
LEM = WordNetLemmatizer()
R = ("narrative", "dissertation")

def scan(reg):
    cnt = collections.Counter(); sl = []; grades = []; nsent = 0
    for f in sorted((HERE / "samples" / reg).glob("*.txt")):
        for s in tk.sentences(f.read_text(encoding="utf-8", errors="replace")):
            w = [t.lower() for t in tk.tokens(s)]
            if len(w) < 3: continue
            nsent += 1; sl.append(len(w)); grades.append(tk.grade(w)); cnt.update(w)
    return cnt, sl, grades

def first_sense(word):
    for pos in "nvar":
        l = LEM.lemmatize(word, pos); ss = wn.synsets(l, pos=pos)
        if ss: return ss[0]
    return None

res = {}; C = {}
for reg in R:
    c, sl, gr = scan(reg); C[reg] = c; tot = sum(c.values())
    res[reg] = {"tokens": tot, "types": len(c), "sentences": len(sl), "mean_sentence_len": st.mean(sl),
                "median_sentence_len": st.median(sl), "FK_grade_mean": st.mean(gr), "FK_grade_median": st.median(gr),
                "FK_grade_p10": st.quantiles(gr, n=10)[0], "FK_grade_p90": st.quantiles(gr, n=10)[-1]}
tot = {r: sum(C[r].values()) for r in R}
vocab = set(C[R[0]]) | set(C[R[1]])
rows = []
prof = {r: {"in_wordnet_tokens": 0, "tok": 0, "gamma_sum": 0.0, "gamma_n": 0, "rel": [0.0] * wb.RELATION_METHODS.__len__(),
            "lex": collections.Counter(), "senses": 0, "depth": 0, "depth_n": 0} for r in R}
fs = {}
for w in vocab:
    s = first_sense(w); fs[w] = s
    for r in R:
        n = C[r][w]
        if not n: continue
        p = prof[r]; p["tok"] += n
        if s is None: continue
        p["in_wordnet_tokens"] += n; p["senses"] += n * len(wn.synsets(w))
        v = wb.context_vector(s); g = wb.gamma_radial(v)
        if g is not None: p["gamma_sum"] += n * g; p["gamma_n"] += n
        for i, e in enumerate(v): p["rel"][i] += n * e
        p["lex"][s.lexname()] += n
        try: p["depth"] += n * s.min_depth(); p["depth_n"] += n
        except Exception: pass
for r in R:
    p = prof[r]; res[r].update({
        "tokens_in_wordnet_share": p["in_wordnet_tokens"] / p["tok"],
        "mean_senses_per_token": p["senses"] / p["in_wordnet_tokens"],
        "mean_gamma_radial_of_first_senses": p["gamma_sum"] / p["gamma_n"],
        "mean_hypernym_depth": p["depth"] / p["depth_n"],
        "mean_relation_exponent": {wb.RELATION_METHODS[i]: p["rel"][i] / p["in_wordnet_tokens"] for i in range(len(wb.RELATION_METHODS))},
        "top_lexnames": {k: v / p["in_wordnet_tokens"] for k, v in p["lex"].most_common(12)}})
# word-level register ratio: relative frequency per million, words with >=50 total hits (ASSIGNED floor: sample is small)
FLOOR = 50
for w in vocab:
    a, b = C[R[0]][w], C[R[1]][w]
    if a + b < FLOOR: continue
    fa, fb = a / tot[R[0]] * 1e6, b / tot[R[1]] * 1e6
    rows.append((w, a, b, fa / (fa + fb)))       # narrative share of the word's per-million frequency, 0..1
rows.sort(key=lambda x: x[3])
res["word_register_share"] = {"floor": FLOOR, "n_words": len(rows),
    "most_dissertation": [(w, a, b, round(x, 3)) for w, a, b, x in rows[:40]],
    "most_narrative": [(w, a, b, round(x, 3)) for w, a, b, x in rows[-40:]],
    "share_hist": {f"{i/10:.1f}": sum(1 for r_ in rows if i/10 <= r_[3] < (i+1)/10 + (1e-9 if i == 9 else 0)) for i in range(10)}}
# words in BOTH registers: how many sit near the middle (used the same way) vs the ends
(HERE / "out").mkdir(exist_ok=True)
(HERE / "out" / "register_contrast.json").write_text(json.dumps(res, indent=1))
for r in R:
    print("==", r); [print(f"  {k}: {v if not isinstance(v, float) else round(v, 4)}") for k, v in res[r].items() if k not in ("mean_relation_exponent", "top_lexnames")]
    print("  relation exponents:", {k: round(v, 3) for k, v in res[r]["mean_relation_exponent"].items() if v > 0.02})
    print("  lexnames:", {k: round(v, 3) for k, v in res[r]["top_lexnames"].items()})
w = res["word_register_share"]
print("words >= %d hits: %d ; share histogram (0 = only dissertation, 1 = only narrative):" % (FLOOR, w["n_words"]), w["share_hist"])
print("most dissertation:", [x[0] for x in w["most_dissertation"]]); print("most narrative:", [x[0] for x in w["most_narrative"]])
