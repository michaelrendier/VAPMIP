#!/usr/bin/env python3
"""tone_test.py — wiring the 7 neuromodulator axes to words through WordNet anchors, checked against independent lexicons (2026-12-11).

AXES (DA, 5-HT, NE, OXT, GLU, GABA, CB1) and the state vectors are CITED from the Gemini deep-dive primer
(ContextPlease/claude/hist_prime/VAPMIP/PRIMER_2026-11-20_GEMINI_NEUROTRANSMITTER_DEEP_DIVE_SOURCE.md, section 3 table): they are ASSIGNED
numbers (a design table), not measurements.  The anchors below (state -> WordNet synset) are ASSIGNED by me; each is listed in the output.
A word gets the anchor vector(s) of every anchor whose hyponym tree contains it (mean if several).  No WSD (lemma membership only).

INDEPENDENT CHECKS (computed, not assigned): VADER lexicon valence (Hutto & Gilbert, in NLTK) and SentiWordNet 3.0 (Esuli & Sebastiani):
  C1  do the words in each anchor tree carry the valence sign the anchor implies (love/contentment +, fear/sadness/anger -)?
  C2  do VADER and SentiWordNet agree with each other on sentences of the books?  (are they usable as independent witnesses)
  C3  how much of each book is emotion-anchored, and is the sentence valence 'mostly within 1 SD'?
Texts are read from ~/Documents (not copied); only counts are written."""
import json, math, re, sys, random
from pathlib import Path
from collections import Counter
import numpy as np
from nltk.corpus import wordnet as wn, sentiwordnet as swn
from nltk.sentiment.vader import SentimentIntensityAnalyzer
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "../NewSynsets")); sys.path.insert(0, str(HERE.parent / "swartz_harness"))
import textkit, harness as H
AX = ["DA", "5HT", "NE", "OXT", "GLU", "GABA", "CB1"]
STATES = {  # primer table rows used (others are clinical / not everyday emotion words): vector in AX order
 "fear/panic":   ([0.10, 0.15, 0.95, 0.10, 0.90, 0.10, 0.05], ["fear.n.01", "panic.n.01", "terror.n.01"], -1),
 "contentment":  ([0.50, 0.75, 0.30, 0.65, 0.45, 0.65, 0.60], ["contentment.n.01", "satisfaction.n.01"], +1),
 "depression":   ([0.10, 0.15, 0.20, 0.20, 0.25, 0.40, 0.15], ["sadness.n.01", "depression.n.05"], -1),
 "love":         ([0.85, 0.70, 0.40, 0.95, 0.60, 0.50, 0.80], ["love.n.01", "affection.n.01"], +1),
 "rage":         ([0.90, 0.05, 0.95, 0.10, 0.90, 0.10, 0.05], ["anger.n.01", "rage.n.01"], -1),
}
sia = SentimentIntensityAnalyzer(); LEX = sia.lexicon
_swn = {}
def swn_word(w):
    if w not in _swn:
        ss = list(swn.senti_synsets(w)); _swn[w] = float(np.mean([s.pos_score() - s.neg_score() for s in ss])) if ss else None
    return _swn[w]
def tree(names):
    out = set()
    for n in names:
        try: s = wn.synset(n)
        except Exception: print("  (no synset", n, ")"); continue
        for t in {s} | set(s.closure(lambda x: x.hyponyms())):
            out |= {l.name().lower() for l in t.lemmas() if "_" not in l.name() and "-" not in l.name()}
    return out
TREES = {k: tree(v[1]) for k, v in STATES.items()}
print("ANCHORS (assigned):"); [print(f"  {k:12s} {STATES[k][1]}  -> {len(TREES[k])} lemmas, expected valence sign {STATES[k][2]:+d}") for k in STATES]
overl = Counter(w for t in TREES.values() for w in t); print("  lemmas in more than one anchor tree:", sum(1 for c in overl.values() if c > 1))
# ---- C1 ----
print("\nC1  independent valence of the words in each anchor tree (VADER lexicon: -4..+4; SentiWordNet mean pos-neg)")
print("   %-12s %6s %8s %8s %9s %9s %8s" % ("anchor", "lemmas", "inVADER", "agree%", "meanVAD", "inSWN-nz", "SWN-agree%"))
c1 = {}
for k, ws in TREES.items():
    sign = STATES[k][2]; v = [LEX[w] for w in ws if w in LEX]; s = [x for x in (swn_word(w) for w in ws) if x not in (None, 0.0)]
    ag = np.mean([np.sign(x) == sign for x in v]) if v else float("nan"); sg = np.mean([np.sign(x) == sign for x in s]) if s else float("nan")
    c1[k] = dict(lemmas=len(ws), in_vader=len(v), vader_agree=ag, mean_vader=float(np.mean(v)) if v else None, swn_nz=len(s), swn_agree=sg)
    print("   %-12s %6d %8d %8.2f %9.2f %9d %10.2f" % (k, len(ws), len(v), ag, np.mean(v) if v else float('nan'), len(s), sg))
allw = set().union(*TREES.values()); chance = np.mean([x > 0 for x in LEX.values()])
print("   (base rate: %.2f of all %d VADER words are positive)" % (chance, len(LEX)))
# ---- books ----
D = Path.home() / "Documents/Literature-Fiction"; F = D / "eBooks/Fantasy"
BOOKS = {"LeGuin Left Hand of Darkness": next(F.glob("*Left Hand of Darkness*")), "Hobb Assassin's Apprentice": next(F.glob("*Assassin*Apprentice*")),
 "Rowling HP1": next(F.glob("*Harry Potter 1*")), "Pullman Subtle Knife": next(F.glob("*subtle knife*")), "Moorcock Storm Bringer": next(F.glob("*Storm Bringer*")),
 "Heinlein Stranger": D / "SciFi-RobertHeinlein-StrangerinaStrangeLand.txt", "Milton Paradise Lost (verse)": D / "paradiselost.txt", "Machiavelli The Prince": D / "Machiavelli_The_Prince_PressBooks.txt"}
def prep(p):
    t = Path(p).read_text(errors="replace"); a = re.search(r"\*\*\* ?START OF.*?\*\*\*", t); b = re.search(r"\*\*\* ?END OF", t)
    return t[a.end():b.start() if b else None] if a else t
random.seed(2026); rows = {}
hz = H.Harness(); SEP = Path.home() / "Documents/Collections/StanfordEncyclopedia/html"
sep_names = random.sample(sorted(p.stem for p in SEP.glob("*.html") if "__supp" not in p.stem), 8)
texts = {k: prep(p) for k, p in BOOKS.items()}; texts["SEP (8 entries, via harness)"] = "\n\n".join(hz.convert((SEP / (n + ".html")).read_bytes())[0] for n in sep_names)
print("\nC2/C3  per text (sentences sampled up to 3000, fixed seed)")
print("   %-30s %6s %7s %8s %8s %7s %7s %8s %8s" % ("text", "sents", "emo/1k", "%sentEmo", "rho V-SWN", "sdV", "in1SD", "in1SDnz", "mean|V|"))
from scipy.stats import spearmanr
for k, t in texts.items():
    ss = textkit.sentences(t); random.shuffle(ss); ss = ss[:3000]
    V, S, E, nt = [], [], 0, 0; emo_sent = 0
    for s in ss:
        ws = [w.lower() for w in textkit.tokens(s)]; nt += len(ws)
        e = sum(1 for w in ws if w in allw); E += e; emo_sent += e > 0
        V.append(sia.polarity_scores(s)["compound"]); x = [swn_word(w) for w in ws if wn.synsets(w)]; x = [a for a in x if a is not None]
        S.append(float(np.mean(x)) if x else 0.0)
    V, S = np.array(V), np.array(S); m, sd = V.mean(), V.std(); nz = V[V != 0]
    rho = spearmanr(V, S).correlation
    rows[k] = dict(sents=len(ss), emo_per_1k=1000 * E / max(1, nt), pct_sent_emo=emo_sent / len(ss), rho=rho, sd=sd, in1=float(np.mean(abs(V - m) <= sd)), in1nz=float(np.mean(abs(nz - nz.mean()) <= nz.std())), mean_abs=float(np.mean(abs(V))))
    r = rows[k]; print("   %-30s %6d %7.1f %8.2f %8.2f %7.2f %7.2f %8.2f %8.2f" % (k[:30], r["sents"], r["emo_per_1k"], r["pct_sent_emo"], r["rho"], r["sd"], r["in1"], r["in1nz"], r["mean_abs"]))
json.dump({"c1": c1, "texts": rows}, open(HERE / "tone_test.json", "w"), indent=1, default=float)
