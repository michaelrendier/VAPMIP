#!/usr/bin/env python3
"""axis_lists_test.py — runs PREREG.md exactly as written (2026-12-12). See PREREG.md for the axis definitions, gold sets and metrics."""
import csv, json, re, sys, collections
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT))
from user_state import arousal_features
from empath import Empath
csv.field_size_limit(10**7); E = Path.home() / "Documents/Collections/EmotionLexicons"; G = E / "goemotions"
labs = [l.strip() for l in open(G / "emotions.txt")]; votes = collections.defaultdict(collections.Counter); text = {}
for i in (1, 2, 3):
    for r in csv.DictReader(open(G / f"goemotions_{i}.csv", newline="", encoding="utf-8")):
        text[r["id"]] = r["text"]
        for l in labs:
            if r.get(l) == "1": votes[r["id"]][l] += 1
ids = sorted(text)
nrc = collections.defaultdict(set)
for line in open(E / "nrc_emotion_lexicon/NRC-Emotion-Lexicon/NRC-Emotion-Lexicon-Wordlevel-v0.92.txt"):
    w, e, f = line.split("\t")
    if f.strip() == "1": nrc[e].add(w)
emp = Empath(); ES = lambda *c: set().union(*[set(emp.cats[x]) for x in c])
S = dict(fear=nrc["fear"], anger=nrc["anger"], anticip=nrc["anticipation"], joy=nrc["joy"], sad=nrc["sadness"], trust=nrc["trust"], disg=nrc["disgust"],
         e_threat=ES("fear", "nervousness", "aggression", "rage", "anger", "violence"), e_dream=ES("optimism", "celebration", "fun"), e_steady=ES("contentment", "politeness", "order"),
         e_irrit=ES("aggression", "irritability", "exasperation"), e_conf=ES("confusion"), e_play=ES("cheerfulness", "fun", "play", "celebration", "ridicule", "childish"),
         e_brake=ES("warmth", "sympathy", "giving", "listen"), e_rapp=ES("affection", "love", "friends", "sympathy", "warmth", "giving", "politeness"), e_sleep=ES("sleep", "night"))
LAUGH = {"lol", "lmao", "lmfao", "haha", "hahaha", "hehe", "rofl"}; THANK = {"thanks", "thank", "appreciate", "sorry", "please"}; TIRED = {"tired", "sleepy", "exhausted", "awake", "insomnia", "nap", "yawn", "asleep"}
TOK = re.compile(r"[a-z]+(?:'[a-z]+)?"); _l = {}
def lem(w):
    if w not in _l:
        r = w
        for p in "nvar":
            m = wn.morphy(w, p)
            if m: r = m; break
        _l[w] = r
    return _l[w]
AX = ["CORT", "NE", "DA", "5HT", "ACh", "CB", "GABA", "GLU", "OXT", "ORX"]
M = np.zeros((len(ids), len(AX)))
for k, cid in enumerate(ids):
    t = text[cid]; ws = TOK.findall(t.lower()); a = set(ws) | {lem(w) for w in ws}; af = arousal_features(t)
    h = lambda s: sum(1 for w in a if w in s)
    laugh = sum(1 for w in ws if w in LAUGH) + t.count("😂") + t.count("🤣")
    prof, allc, ex, rep, el, qm, hedge, caps = af["profane"], af["allcaps_words"], af["ex"], af["rep_punct"], af["elong"], af["qm"], af["hedge"], af["caps"]
    M[k] = [h(S["fear"]) + h(S["anger"]) + prof + h(S["e_threat"]),
            ex + allc,
            h(S["anticip"]) + h(S["joy"]) + h(S["e_dream"]) - h(S["sad"]),
            h(S["trust"]) + h(S["e_steady"]) - (h(S["anger"]) + h(S["disg"]) + prof + h(S["e_irrit"])),
            -(h(S["e_conf"]) + qm + hedge),
            h(S["e_play"]) + laugh,
            h(S["e_brake"]) - (prof + allc + rep),
            rep + el + 10 * caps,
            h(S["trust"]) + h(S["e_rapp"]) + sum(1 for w in ws if w in THANK),
            h(S["e_sleep"]) + sum(1 for w in ws if w in TIRED)]
Z = (M - M.mean(0)) / np.where(M.std(0) > 0, M.std(0), 1)
NCs = {"anger", "annoyance", "disgust", "fear", "nervousness"}; POSs = {"admiration", "approval", "gratitude", "joy", "love", "optimism", "pride", "relief", "caring"}
cls = []
for cid in ids:
    v = votes[cid]; ok = lambda s: any(v[l] >= 2 for l in s)
    nc = ok(NCs); neu = v["neutral"] >= 2 and not any(v[l] >= 2 for l in labs if l != "neutral")
    cls.append("NC" if nc else "CONF" if v["confusion"] >= 2 else "PLAY" if v["amusement"] >= 2 else "POS" if ok(POSs) else "NEU" if neu else "OTHER")
cls = np.array(cls); print("gold sets:", dict(collections.Counter(cls)))
LISTS = {"A (+ORX)": ["DA", "5HT", "ACh", "CB", "CORT", "GABA", "ORX"], "B (+GLU)": ["DA", "5HT", "ACh", "CB", "CORT", "GABA", "GLU"], "C (+OXT)": ["DA", "5HT", "ACh", "CB", "CORT", "GABA", "OXT"]}
SIX = ["DA", "5HT", "ACh", "CB", "CORT", "GABA"]
dist = lambda axes: np.sqrt((Z[:, [AX.index(a) for a in axes]] ** 2).sum(1))
def auc(d, pos, neg):
    idx = np.where(pos | neg)[0]; r = rankdata(d[idx]); p = pos[idx]; n1 = p.sum(); n0 = len(p) - n1
    return float((r[p].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
TASKS = {"M1 NC vs all else": (cls == "NC", cls != "NC"), "M2 NC vs PLAY": (cls == "NC", cls == "PLAY"), "M3 NC vs NEU": (cls == "NC", cls == "NEU"), "M4 NC vs POS": (cls == "NC", cls == "POS"), "M5 CONF vs NEU": (cls == "CONF", cls == "NEU")}
rng = np.random.default_rng(2026); BOOT = 200; res = {}
def auc_s(d, s, pos):
    r = rankdata(d[s]); p = pos[s]; n1 = p.sum(); n0 = len(p) - n1
    return float((r[p].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
def boot(d1, d2s, pos, neg):
    """AUC of d1 with 95% CI (resampling comments with replacement), plus paired differences to each d in d2s (same resamples)."""
    idx = np.where(pos | neg)[0]; B = []; D = {k: [] for k in d2s}
    for _ in range(BOOT):
        s = rng.choice(idx, len(idx)); a1 = auc_s(d1, s, pos); B.append(a1)
        for k, d2 in d2s.items(): D[k].append(a1 - auc_s(d2, s, pos))
    return auc(d1, pos, neg), np.percentile(B, [2.5, 97.5]), {k: (np.mean(v), np.percentile(v, [2.5, 97.5])) for k, v in D.items()}
dl = {k: dist(v) for k, v in LISTS.items()}
print("\nAUC of the state distance (95% CI), per list and task")
print("%-18s" % "task" + "".join("%-30s" % k for k in LISTS)); table = {}
for t, (pos, neg) in TASKS.items():
    row = []; table[t] = {}
    for k in LISTS:
        a, ci, _ = boot(dl[k], {}, pos, neg); row.append("%.3f [%.3f,%.3f]" % (a, ci[0], ci[1])); table[t][k] = a
    print("%-18s" % t + "".join("%-30s" % r for r in row), flush=True)
print("\npaired AUC differences (list minus list), mean and 95% CI; '*' = CI excludes 0")
for t, (pos, neg) in TASKS.items():
    out = []
    for x, y in (("A (+ORX)", "C (+OXT)"), ("B (+GLU)", "C (+OXT)"), ("A (+ORX)", "B (+GLU)")):
        _, _, D = boot(dl[x], {y: dl[y]}, pos, neg); m, ci = D[y]; out.append("%s - %s: %+.4f [%+.4f,%+.4f]%s" % (x[0], y[0], m, ci[0], ci[1], "*" if ci[0] > 0 or ci[1] < 0 else ""))
    print("%-18s" % t + " | ".join(out), flush=True)
print("\nEACH AXIS ALONE, M1 (AUC of |z|), and shared-six + one axis (M1)")
pos, neg = TASKS["M1 NC vs all else"]
for a in AX: print("  %-5s alone %.3f   six+%-5s %.3f" % (a, auc(np.abs(Z[:, AX.index(a)]), pos, neg), a, auc(dist(SIX + [a]) if a not in SIX else dist(SIX), pos, neg)))
print("  shared six alone %.3f" % auc(dist(SIX), pos, neg))
print("\nLEAVE-ONE-OUT (M1 AUC when the axis is removed from the list; lower = the axis mattered)")
for k, v in LISTS.items(): print("  %-9s full %.3f | " % (k, auc(dist(v), pos, neg)) + " ".join("-%s %.3f" % (a, auc(dist([x for x in v if x != a]), pos, neg)) for a in v))
C = np.corrcoef(Z.T); print("\naxis correlation (z-scores)\n      " + " ".join("%5s" % a for a in AX))
for i, a in enumerate(AX): print("%-5s " % a + " ".join("%5.2f" % C[i, j] for j in range(len(AX))))
print("\nfraction of comments with a non-zero raw score per axis:", {a: round(float((M[:, i] != 0).mean()), 3) for i, a in enumerate(AX)})
json.dump({"table": table}, open(HERE / "axis_lists_test.json", "w"), indent=1)

# ── ADDED AFTER THE PRE-REGISTERED RUN (not part of PREREG.md): validity of each meter against the thing it is meant to measure ──
print("\nVALIDITY CHECKS (added after the run): AUC of |z| of the axis alone, target set vs NEU")
gold_love = np.array([any(votes[c][l] >= 2 for l in ("love", "caring", "gratitude", "admiration")) and cls[k] != "NC" for k, c in enumerate(ids)])
for name, ax, pos in (("ACh vs CONF (confusion)", "ACh", cls == "CONF"), ("CB vs PLAY (amusement)", "CB", cls == "PLAY"), ("OXT vs love/caring/gratitude/admiration", "OXT", gold_love),
                      ("CORT vs NC", "CORT", cls == "NC"), ("5HT vs NC", "5HT", cls == "NC"), ("DA vs POS", "DA", cls == "POS")):
    neg = cls == "NEU"; sgn = np.abs(Z[:, AX.index(ax)])
    print("  %-42s |z| AUC %.3f   signed-z AUC (high pole = target) %.3f   signed-z AUC (low pole = target) %.3f" % (name, auc(sgn, pos, neg), auc(Z[:, AX.index(ax)], pos, neg), auc(-Z[:, AX.index(ax)], pos, neg)))
