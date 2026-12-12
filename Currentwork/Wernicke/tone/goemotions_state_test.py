#!/usr/bin/env python3
"""goemotions_state_test.py — can a USER STATE be read from conversational text, and does the 7-vector route work?  (2026-12-12)

GOLD (independent, human): GoEmotions Reddit comments (Apache-2.0; ~/Documents/Collections/EmotionLexicons/goemotions), 27 labels grouped by Google's own
ekman_mapping.json into anger / disgust / fear / joy / sadness / surprise (+neutral).  A comment's gold group = the one group with >= 2 rater votes, unique.
ESTIMATORS (no fitting, no training; every one reads only the comment's words):
  ANCHOR  = WordNet anchor trees (assigned in tone_test.py) -> hits per group (fear->fear, rage->anger, depression->sadness, love+contentment->joy)
  ANCHOR_W= same with the WIDENED contentment anchor (happiness, serenity added) -- the original stays in tone_test.py as a data point
  NRC     = NRC Emotion Lexicon v0.92 word-level associations (anger, fear, sadness, joy)
  EMPATH  = Empath categories (anger/rage, fear/nervousness, sadness, joy/optimism/contentment/affection/love)
  VEC7    = words -> mean of the table's 7-vectors of the anchors hit -> nearest of the five table states by cosine (the pipeline Cody wants)
  VADER   = polarity only (positive/negative gold from sentiment_mapping.json)
Scores: coverage = share of comments with >= 1 hit; accuracy on covered; chance = share of the most common gold class among covered comments.
Failures are data: confusions are printed."""
import csv, json, math, re, sys, collections
from pathlib import Path
import numpy as np
from nltk.corpus import wordnet as wn
from nltk.sentiment.vader import SentimentIntensityAnalyzer
HERE = Path(__file__).resolve().parent; E = Path.home() / "Documents/Collections/EmotionLexicons"
G = E / "goemotions"; csv.field_size_limit(10**7)
ekman = json.load(open(G / "ekman_mapping.json")); lab2grp = {l: g for g, ls in ekman.items() for l in ls}; sent = json.load(open(G / "sentiment_mapping.json")); lab2sent = {l: g for g, ls in sent.items() for l in ls}
votes = collections.defaultdict(lambda: collections.Counter()); sv = collections.defaultdict(lambda: collections.Counter()); text = {}; n_rater = collections.Counter()
for i in (1, 2, 3):
    for r in csv.DictReader(open(G / f"goemotions_{i}.csv", newline="", encoding="utf-8")):
        cid = r["id"]; text[cid] = r["text"]; n_rater[cid] += 1
        gs = {lab2grp[l] for l in lab2grp if r.get(l) == "1"}; ss = {lab2sent[l] for l in lab2sent if r.get(l) == "1"}
        for g in gs: votes[cid][g] += 1
        for s in ss: sv[cid][s] += 1
        if r.get("neutral") == "1": votes[cid]["neutral"] += 1
gold = {}
for cid, c in votes.items():
    top = [g for g, v in c.items() if v >= 2]
    if len(top) == 1 and top[0] != "neutral": gold[cid] = top[0]
print("comments %d; with a unique non-neutral Ekman gold group (>=2 raters agree): %d" % (len(text), len(gold)), dict(collections.Counter(gold.values())))
# ---- lexicons ----
exec(open(HERE / "tone_test.py").read().split("sia = SentimentIntensityAnalyzer()")[0].split("AX = [")[0]) if False else None
AX = ["DA", "5HT", "NE", "OXT", "GLU", "GABA", "CB1"]
VEC = {"fear": [0.10, 0.15, 0.95, 0.10, 0.90, 0.10, 0.05], "contentment": [0.50, 0.75, 0.30, 0.65, 0.45, 0.65, 0.60], "depression": [0.10, 0.15, 0.20, 0.20, 0.25, 0.40, 0.15],
       "love": [0.85, 0.70, 0.40, 0.95, 0.60, 0.50, 0.80], "rage": [0.90, 0.05, 0.95, 0.10, 0.90, 0.10, 0.05]}
ANC = {"fear": ["fear.n.01", "panic.n.01", "terror.n.01"], "contentment": ["contentment.n.01", "satisfaction.n.01"], "depression": ["sadness.n.01", "depression.n.05"],
       "love": ["love.n.01", "affection.n.01"], "rage": ["anger.n.01", "rage.n.01"]}
ANC_W = dict(ANC); ANC_W["contentment"] = ["contentment.n.01", "satisfaction.n.01", "happiness.n.01", "serenity.n.01"]
GRP = {"fear": "fear", "rage": "anger", "depression": "sadness", "love": "joy", "contentment": "joy"}
def tree(names):
    out = set()
    for n in names:
        s = wn.synset(n)
        for t in {s} | set(s.closure(lambda x: x.hyponyms())): out |= {l.name().lower() for l in t.lemmas() if "_" not in l.name() and "-" not in l.name()}
    return out
T, TW = {k: tree(v) for k, v in ANC.items()}, {k: tree(v) for k, v in ANC_W.items()}
nrc = collections.defaultdict(set)
for line in open(E / "nrc_emotion_lexicon/NRC-Emotion-Lexicon/NRC-Emotion-Lexicon-Wordlevel-v0.92.txt"):
    w, e, f = line.split("\t")
    if f.strip() == "1": nrc[e].add(w)
from empath import Empath
emp = Empath(); EC = {"anger": ["anger", "rage"], "fear": ["fear", "nervousness"], "sadness": ["sadness"], "joy": ["joy", "optimism", "contentment", "affection", "love"]}
ESET = {g: set().union(*[set(emp.cats[c]) for c in cs if c in emp.cats]) for g, cs in EC.items()}
sia = SentimentIntensityAnalyzer(); _lem = {}
def lem(w):
    if w not in _lem:
        r = w
        for pos in "nvar":
            m = wn.morphy(w, pos)
            if m: r = m; break
        _lem[w] = r
    return _lem[w]
TOK = re.compile(r"[a-z]+(?:'[a-z]+)?")
def words(t): ws = TOK.findall(t.lower()); return ws, [lem(w) for w in ws]
def argmax_or_none(c):
    if not c: return None
    top = c.most_common(2)
    return top[0][0] if len(top) == 1 or top[0][1] > top[1][1] else None
def cos(a, b): a, b = np.array(a), np.array(b); return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
print("\ncosine between the five assigned state vectors (Gemini table):"); ks = list(VEC)
for a in ks: print("   %-12s" % a + " ".join("%5.2f" % cos(VEC[a], VEC[b]) for b in ks))
pred = {k: {} for k in ("ANCHOR", "ANCHOR_W", "NRC", "EMPATH", "VEC7", "VEC7_W", "VEC7_W_EUCLID")}
trig = collections.defaultdict(collections.Counter)
for cid in gold:
    ws, ls = words(text[cid]); set_ws, set_ls = set(ws), set(ls)
    for name, TT in (("ANCHOR", T), ("ANCHOR_W", TW)):
        c = collections.Counter(); hit = collections.Counter()
        for k, s in TT.items():
            h = len(set_ls & s) + len(set_ws & s - set_ls)
            if h: c[GRP[k]] += h; hit[k] += h
        pred[name][cid] = argmax_or_none(c)
        if hit:
            v = sum(np.array(VEC[k]) * h for k, h in hit.items()) / sum(hit.values()); best = max(VEC, key=lambda k: cos(v, VEC[k]))
            pred["VEC7" if name == "ANCHOR" else "VEC7_W"][cid] = GRP[best]
            if name == "ANCHOR_W":
                pred["VEC7_W_EUCLID"][cid] = GRP[min(VEC, key=lambda k: float(np.linalg.norm(v - np.array(VEC[k]))))]
                for k, ssx in TT.items():
                    for w in (set_ls & ssx) | (set_ws & ssx): trig[(gold[cid], GRP[best], k)][w] += 1
        else: pred["VEC7" if name == "ANCHOR" else "VEC7_W"][cid] = None
    c = collections.Counter({g: len(set_ws & nrc[g]) for g in ("anger", "fear", "sadness", "joy") if set_ws & nrc[g]}); pred["NRC"][cid] = argmax_or_none(c)
    c = collections.Counter({g: len((set_ws | set_ls) & s) for g, s in ESET.items() if (set_ws | set_ls) & s}); pred["EMPATH"][cid] = argmax_or_none(c)
four = {"anger", "fear", "sadness", "joy"}; ev = [c for c in gold if gold[c] in four]
print("\nEvaluation on comments whose gold is one of anger / fear / sadness / joy: %d (gold counts %s)" % (len(ev), dict(collections.Counter(gold[c] for c in ev))))
print("   %-10s %8s %8s %10s %8s %s" % ("estimator", "covered", "coverage", "acc|cover", "chance", "per-class recall on covered"))
res = {}
for name, P in pred.items():
    cov = [c for c in ev if P.get(c) is not None]
    if not cov: continue
    acc = np.mean([P.get(c) == gold[c] for c in cov]); ch = collections.Counter(gold[c] for c in cov).most_common(1)[0][1] / len(cov)
    pc = {g: np.mean([P.get(c) == g for c in cov if gold[c] == g]) if any(gold[c] == g for c in cov) else float("nan") for g in four}
    res[name] = dict(covered=len(cov), coverage=len(cov) / len(ev), acc=float(acc), chance=ch, per_class=pc)
    print("   %-10s %8d %8.3f %10.3f %8.3f   %s" % (name, len(cov), len(cov) / len(ev), acc, ch, " ".join(f"{g}:{pc[g]:.2f}" for g in four)))
print("\nconfusion for VEC7_W (rows gold, cols predicted):"); conf = collections.defaultdict(collections.Counter)
for c in ev:
    if pred["VEC7_W"][c]: conf[gold[c]][pred["VEC7_W"][c]] += 1
for g in four: print("   %-8s" % g + " ".join("%s:%d" % (p, conf[g][p]) for p in four))
# VADER polarity on sentiment gold
sg = {}
for cid, c in sv.items():
    top = [s for s, v in c.items() if v >= 2 and s in ("positive", "negative")]
    if len(top) == 1 and top[0] != "ambiguous": sg[cid] = top[0]
ok = [(sg[c], "positive" if (v := sia.polarity_scores(text[c])["compound"]) > 0.05 else "negative" if v < -0.05 else None) for c in sg]; cv = [(g, p) for g, p in ok if p]
print("\nVADER polarity vs gold positive/negative: comments %d, covered %.3f, accuracy on covered %.3f (chance %.3f)" % (len(sg), len(cv) / len(sg), np.mean([g == p for g, p in cv]), max(collections.Counter(g for g, _ in cv).values()) / len(cv)))
# the user-state -> ideal-state difference picks words (design demonstration, not a result)
IDEAL = [0.70, 0.60, 0.55, 0.30, 0.85, 0.75, 0.40]   # 'Deep Analytical Flow State' row of the table (assigned)
print("\nDEMONSTRATION (assigned numbers): mean estimated user state per gold group -> difference to the Flow-State ideal -> anchor families whose vector points the same way (cosine)")
for g in ("anger", "fear", "sadness", "joy"):
    vs = []
    for c in ev:
        if gold[c] != g: continue
        ws, ls = words(text[c]); hit = collections.Counter()
        for k, s in TW.items():
            h = len(set(ls) & s) + len(set(ws) & s - set(ls))
            if h: hit[k] += h
        if hit: vs.append(sum(np.array(VEC[k]) * h for k, h in hit.items()) / sum(hit.values()))
    if not vs: continue
    u = np.mean(vs, axis=0); d = np.array(IDEAL) - u
    print("   user=%-8s (n=%d): delta=%s -> %s" % (g, len(vs), np.round(d, 2).tolist(), ", ".join("%s %.2f" % (k, cos(d, VEC[k])) for k in sorted(VEC, key=lambda k: -cos(d, VEC[k])))))
print("\nDIAGNOSIS (VEC7_W): trigger words behind the biggest errors (gold -> predicted, anchor family: top words)")
for key in (("anger", "joy"), ("sadness", "joy"), ("joy", "anger")):
    agg = collections.Counter()
    for (g, p, k), c in trig.items():
        if (g, p) == key:
            for w, n in c.items(): agg[(k, w)] += n
    print("   %s -> %s: %s" % (key[0], key[1], ", ".join("%s/%s:%d" % (k, w, n) for (k, w), n in agg.most_common(10))))
json.dump(res, open(HERE / "goemotions_state_test.json", "w"), indent=1, default=float)
