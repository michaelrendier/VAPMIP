#!/usr/bin/env python3
"""frame_lab.py — which way of making a sentence frame is best?  Tests on the Brown corpus (hand-tagged by people; independent of everything in this repo).
Genres: learned = dissertation-like, fiction = narrative-like.  Train / test split BY DOCUMENT (sorted file ids, even -> train, odd -> test).  Nothing here touches monad3_c.bin.

Symbols.  pathway tag (determiner, preposition, conjunction, auxiliary/modal, pronoun, particle) -> the WORD itself; content tag -> its class (NOUN VERB ADJ ADV NUM X); '.' ends the sentence.
Class level: the same sentence with every pathway word replaced by its class (DET PREP CONJ AUX PRON PRT).

EXPERIMENT 1 (frames).  Generators: FIXED = the three frames of ptol.c (DET N V DET N | DET N V PREP DET N | DET N AUX ADJ);
  G0 = chain on classes (state = class of the previous symbol);  G1 = chain where the state is the previous symbol, pathway words by IDENTITY ('is' != 'of');
  G2 = state is the last TWO symbols;  G3 = G1 state + the semantic field (WordNet lexname of the first sense) of the last content word.
  measures: COVERAGE = share of held-out sentences (4..8 symbols) the generator can produce;  PRECISION = share of generated sentences (<=8) whose class-level pattern occurs in the held-out text;
  NULL = classes drawn uniformly, same lengths;  NEXT-CLASS LOG-LOSS on held-out text (add-one smoothing over the class alphabet: ASSIGNED, standard; back off one level only when the state is unseen).
EXPERIMENT 2 (do pathway words shrink the domain?).  I(next content word's lexname ; connector | last content word's lexname), against a permutation null (connector shuffled inside each last-lexname group).
EXPERIMENT 3 (seven struts).  Per sentence: tense, conjugation, phonetics (mean syllables per word, CMUdict, median split), semantics (dominant lexname), granularity (FK grade, median split),
  tone (VADER compound: <-0.05 neg, >0.05 pos, else neu: VADER's own convention), usage-proxy (genre).  Pairwise normalised mutual information with a permutation null.
Run:  VAPMIP/.venv/bin/python frame_lab.py   (about 2-4 minutes)"""
import collections, json, math, random, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from nltk.corpus import brown, wordnet as wn, cmudict
import textkit as tk
rnd = random.Random(20261202)
CATS = {"learned": "dissertation-like", "fiction": "narrative-like"}

def coarse(tag):
    t = tag.split("+")[0].split("-")[0]
    if t == ".": return "."
    if t in ("AT", "DT", "DTI", "DTS", "DTX", "ABN", "ABX", "AP", "PP$", "PP$$") : return "DET"
    if t in ("IN",): return "PREP"
    if t == "TO": return "PREP"
    if t in ("CC", "CS"): return "CONJ"
    if t == "MD" or t.startswith(("BE", "HV", "DO")): return "AUX"
    if t.startswith(("PP", "WP")) or t == "EX": return "PRON"
    if t == "RP": return "PRT"
    if t in ("WDT", "WP$"): return "PRON"
    if t.startswith(("NN", "NP")): return "NOUN"
    if t.startswith("VB"): return "VERB"
    if t.startswith("JJ"): return "ADJ"
    if t.startswith("RB") or t == "WRB": return "ADV"
    if t in ("CD", "OD"): return "NUM"
    if t in (",", ":", "(", ")", "``", "''", "--", "*", "'", "`"): return None
    return "X"
PATH = {"DET", "PREP", "CONJ", "AUX", "PRON", "PRT"}
LEX = {}
def lexname(word, cls):
    k = (word, cls)
    if k not in LEX:
        pos = {"NOUN": "n", "VERB": "v", "ADJ": "a", "ADV": "r"}.get(cls)
        l = None
        if pos:
            m = wn.morphy(word, pos) or word; ss = wn.synsets(m, pos=pos); l = ss[0].lexname() if ss else None
        LEX[k] = l
    return LEX[k]

# ---------------- load ----------------
data = {}                                # genre -> list of (fileid, [(word, cls, fulltag)])
for g in CATS:
    out = []
    for fid in sorted(brown.fileids(categories=g)):
        for s in brown.tagged_sents(fileids=fid):
            seq = []
            for w, t in s:
                c = coarse(t)
                if c is None: continue
                seq.append((w.lower(), c, t))
            if seq and seq[-1][1] == ".": out.append((fid, seq))
    data[g] = out
def split(g):
    ids = sorted({f for f, _ in data[g]}); tr = {f for i, f in enumerate(ids) if i % 2 == 0}
    return [s for f, s in data[g] if f in tr], [s for f, s in data[g] if f not in tr]
def symbols(seq):                        # identity for pathway words, class for content
    return [w if c in PATH else c for w, c, _ in seq[:-1]]
def classes(seq): return [c for _, c, _ in seq[:-1]]
res = {"sizes": {g: len(data[g]) for g in data}}
FIXED = {("DET", "NOUN", "VERB", "DET", "NOUN"), ("DET", "NOUN", "VERB", "PREP", "DET", "NOUN"), ("DET", "NOUN", "AUX", "ADJ")}

# ---------------- experiment 1 ----------------
def exp1(name, train, test):
    cl_te = [tuple(classes(s)) for s in test if 4 <= len(s) - 1 <= 8]
    cl_tr = {tuple(classes(s)) for s in train}
    cl_te_set = set(cl_te)
    def tris(sq): q = ("^",) + tuple(sq) + (".",); return {q[i:i + 3] for i in range(len(q) - 2)}
    te_tri = set().union(*[tris(classes(s_)) for s_ in test]); tr_tri = set().union(*[tris(classes(s_)) for s_ in train])
    tri_ok = lambda g: all(t in te_tri for t in tris(g))
    def state_fn(kind):
        def st(seq, i):
            sy = symbols(seq); prev = sy[i - 1] if i else "^"; prev2 = sy[i - 2] if i > 1 else "^"
            cl = classes(seq); pc = cl[i - 1] if i else "^"
            if kind == "G0": return pc
            if kind == "G1": return prev
            if kind == "G2": return (prev2, prev)
            if kind == "G3":
                dom = "-"
                for j in range(i - 1, -1, -1):
                    w, c, _ = seq[j]
                    if c not in PATH: dom = lexname(w, c) or "-"; break
                return (prev, dom)
        return st
    out = {}
    for kind in ("G0", "G1", "G2", "G3"):
        st = state_fn(kind); tab = collections.defaultdict(collections.Counter)      # state -> next symbol counts (symbols: pathway identity / content class / '.')
        tabc = collections.defaultdict(collections.Counter)                          # state -> next CLASS counts (class level), for the log-loss
        for s in train:
            sy = symbols(s) + ["."]; cl = classes(s) + ["."]
            for i in range(len(sy)): tab[st(s, i)][sy[i]] += 1; tabc[st(s, i)][cl[i]] += 1
        # coverage: all transitions of the sentence seen in training
        cov = 0; n = 0
        for s in test:
            if not 4 <= len(s) - 1 <= 8: continue
            sy = symbols(s) + ["."]; n += 1
            if all(sy[i] in tab.get(st(s, i), {}) for i in range(len(sy))): cov += 1
        # generation (symbols), then class-level attestation
        def gen():
            seq = []; sy = []
            for _ in range(10):
                # state needs the words: build a pseudo sentence of (word, class)
                pseudo = [(x, ("NOUN" if x == "NOUN" else x if x in ("VERB", "ADJ", "ADV", "NUM", "X") else "DET"), "") for x in sy] + [(".", ".", "")]
                key = st(pseudo2(sy), len(sy)); c = tab.get(key)
                if not c: return None
                items = list(c.items()); r = rnd.random() * sum(v for _, v in items); a = 0
                for k, v in items:
                    a += v
                    if r <= a: break
                if k == ".": return sy
                sy.append(k)
            return None
        wc = {}                                                                      # pathway word -> class, from training
        for s in train:
            for w, c, _ in s[:-1]:
                if c in PATH: wc.setdefault(w, c)
        def pseudo2(sy): return [(x, wc.get(x, x), "") for x in sy] + [(".", ".", "")]
        gens = []
        tries = 0
        while len(gens) < 1500 and tries < 15000:
            tries += 1; g = gen()
            if g and 4 <= len(g) <= 8: gens.append(tuple(wc.get(x, x) for x in g))
        tri = sum(1 for g in gens if tri_ok(g)) / max(1, len(gens))
        prec = sum(1 for g in gens if g in cl_te_set) / max(1, len(gens)); prec_tr = sum(1 for g in gens if g in cl_tr) / max(1, len(gens))
        distinct = len(set(gens))
        # log-loss of the next CLASS on held-out text, add-one over the class alphabet, back off to G0 state if the state is unseen
        K = 13; bits = 0; N = 0; unseen = 0
        g0 = collections.defaultdict(collections.Counter)
        for s in train:
            cl = classes(s) + ["."]
            for i in range(len(cl)): g0[(cl[i - 1] if i else "^")][cl[i]] += 1
        for s in test:
            cl = classes(s) + ["."]
            for i in range(len(cl)):
                key = st(s, i); c = tabc.get(key)
                if c is None: unseen += 1; c = g0.get(cl[i - 1] if i else "^", collections.Counter())
                bits += -math.log2((c[cl[i]] + 1) / (sum(c.values()) + K)); N += 1
        out[kind] = {"coverage_of_heldout_4to8": round(cov / n, 4), "all_trigrams_attested_in_heldout": round(tri, 4), "precision_attested_in_heldout": round(prec, 4), "attested_in_train": round(prec_tr, 4),
                     "distinct_frames_generated_of_%d" % len(gens): distinct, "next_class_bits_per_symbol": round(bits / N, 4), "unseen_state_rate": round(unseen / N, 4), "states": len(tabc)}
    fx_cov = sum(1 for c in cl_te if c in FIXED) / len(cl_te)
    out["FIXED(3 frames)"] = {"coverage_of_heldout_4to8": round(fx_cov, 4), "all_trigrams_attested_in_heldout": round(sum(1 for f in FIXED if tri_ok(f)) / 3, 4), "frames": 3}
    # null: uniform classes at the length distribution of the held-out sentences
    alpha = ["DET", "PREP", "CONJ", "AUX", "PRON", "PRT", "NOUN", "VERB", "ADJ", "ADV", "NUM", "X"]
    nul = [tuple(rnd.choice(alpha) for _ in range(len(rnd.choice(cl_te)))) for _ in range(3000)]
    out["NULL(uniform classes)"] = {"all_trigrams_attested_in_heldout": round(sum(1 for x in nul if tri_ok(x)) / len(nul), 4)}
    out["heldout_sentences_4to8"] = len(cl_te); out["distinct_patterns_in_heldout_4to8"] = len(cl_te_set)
    return out
res["exp1"] = {}
for g in CATS:
    tr, te = split(g); res["exp1"][g] = exp1(g, tr, te)
    print("\nEXP1", g, json.dumps(res["exp1"][g], indent=1))

# ---------------- experiment 2 ----------------
def mi(rows):                                              # rows: (L1, C, L2); I(L2;C | L1)
    byL1 = collections.defaultdict(list)
    for a, c, b in rows: byL1[a].append((c, b))
    N = len(rows); tot = 0.0
    for a, lst in byL1.items():
        n = len(lst); pc = collections.Counter(c for c, _ in lst); pb = collections.Counter(b for _, b in lst); pcb = collections.Counter(lst)
        for (c, b), k in pcb.items(): tot += k / N * math.log2((k / n) / ((pc[c] / n) * (pb[b] / n)))
    return tot
rows = []
for g in CATS:
    for fid, s in data[g]:
        last = None; conn = []
        for w, c, _ in s[:-1]:
            if c in PATH: conn.append(w); continue
            ln = lexname(w, c) if c in ("NOUN", "VERB", "ADJ", "ADV") else None
            if last is not None and conn and ln: rows.append((last, " ".join(conn[:2]), ln, g))
            last = ln if ln else last; conn = []
topc = [c for c, _ in collections.Counter(r[1] for r in rows).most_common(40)]
rows = [(a, c if c in topc else "other", b, g) for a, c, b, g in rows]
def run2(rr):
    real = mi([(a, c, b) for a, c, b, _ in rr]); nulls = []
    byL1 = collections.defaultdict(list)
    for i, (a, c, b, _) in enumerate(rr): byL1[a].append(i)
    for _ in range(30):
        cs = [r[1] for r in rr]
        for a, idx in byL1.items():
            sh = [cs[i] for i in idx]; rnd.shuffle(sh)
            for i, v in zip(idx, sh): cs[i] = v
        nulls.append(mi([(rr[i][0], cs[i], rr[i][2]) for i in range(len(rr))]))
    return {"pairs": len(rr), "I_real_bits": round(real, 4), "I_null_mean": round(sum(nulls) / len(nulls), 4), "I_null_max": round(max(nulls), 4)}
res["exp2"] = {"all": run2(rows), **{g: run2([r for r in rows if r[3] == g]) for g in CATS}}
print("\nEXP2", json.dumps(res["exp2"], indent=1))
cons = ["is a", "is an", "of the", "of", "in the", "to", "and", "the", "a", "was a", "as"]
ex = {}
for c in ("is a", "of the", "in the", "to"):
    cnt = collections.Counter(b for a, cc, b, g in rows if cc == c)
    if sum(cnt.values()) >= 30: ex[c] = {"n": sum(cnt.values()), "top_next_fields": [(k, round(v / sum(cnt.values()), 2)) for k, v in cnt.most_common(4)]}
allc = collections.Counter(b for a, c, b, g in rows)
ex["(all connectors)"] = {"n": sum(allc.values()), "top_next_fields": [(k, round(v / sum(allc.values()), 2)) for k, v in allc.most_common(4)]}
res["exp2_examples"] = ex; print(json.dumps(ex, indent=1))

# ---------------- experiment 3 ----------------
from nltk.sentiment.vader import SentimentIntensityAnalyzer
VA = SentimentIntensityAnalyzer(); CMU = cmudict.dict()
def syl(w):
    p = CMU.get(w); return sum(ch[-1].isdigit() for ch in p[0]) if p else None
feat = []
pool = [(g, s) for g in CATS for fid, s in data[g] if 5 <= len(s) - 1 <= 40]
rnd.shuffle(pool); pool = pool[:7000]
for g, s in pool:
    words = [w for w, c, _ in s[:-1]]; tags = [t.split("+")[0].split("-")[0] for _, _, t in s[:-1]]
    verb = next((t for t in tags if t in ("VBD", "VBZ", "VBP", "VBG", "VBN", "VB")), "none")
    tense = "future" if "will" in words else {"VBD": "past", "VBZ": "present", "VBP": "present"}.get(verb, "none")
    sy = [x for x in (syl(w) for w in words if w.isalpha()) if x]; ms = sum(sy) / len(sy) if sy else None
    lex = collections.Counter(l for w, c, _ in s[:-1] for l in [lexname(w, c)] if l and c not in PATH)
    sem = lex.most_common(1)[0][0] if lex else "none"
    gr = tk.grade([w for w in words if w.isalpha()]) if len(words) > 2 else None
    comp = VA.polarity_scores(" ".join(words))["compound"]
    feat.append({"tense": tense, "conjugation": verb, "phonetics": ms, "semantics": sem, "granularity": gr, "tone": "neg" if comp < -0.05 else "pos" if comp > 0.05 else "neu", "usage_proxy": g})
def med(key):
    v = sorted(f[key] for f in feat if f[key] is not None); m = v[len(v) // 2]
    for f in feat: f[key] = None if f[key] is None else ("hi" if f[key] > m else "lo")
med("phonetics"); med("granularity")
top = {k for k, _ in collections.Counter(f["semantics"] for f in feat).most_common(6)}
for f in feat: f["semantics"] = f["semantics"] if f["semantics"] in top else "other"
def H(xs):
    n = len(xs); return -sum(c / n * math.log2(c / n) for c in collections.Counter(xs).values())
def nmi(a, b):
    pr = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]; xs, ys = [p[0] for p in pr], [p[1] for p in pr]
    hx, hy, hxy = H(xs), H(ys), H(pr); I = hx + hy - hxy; return I / max(1e-12, min(hx, hy)), I
names = ["tone", "tense", "conjugation", "phonetics", "semantics", "usage_proxy", "granularity"]
mat = {}; 
for i, a in enumerate(names):
    for b in names[i + 1:]:
        A = [f[a] for f in feat]; B = [f[b] for f in feat]; v, I = nmi(A, B)
        nulls = []
        for _ in range(30):
            B2 = B[:]; rnd.shuffle(B2); nulls.append(nmi(A, B2)[0])
        mat[f"{a} x {b}"] = {"NMI": round(v, 4), "null_mean": round(sum(nulls) / 30, 4), "null_max": round(max(nulls), 4)}
res["exp3"] = {"sentences": len(feat), "pairs": mat}
print("\nEXP3 normalised mutual information (0 = independent), with permutation null:")
for k, v in sorted(mat.items(), key=lambda kv: -kv[1]["NMI"]): print(f"  {k:32s} {v['NMI']:.4f}   null mean {v['null_mean']:.4f}  max {v['null_max']:.4f}")
(HERE / "out").mkdir(exist_ok=True); (HERE / "out" / "frame_lab.json").write_text(json.dumps(res, indent=1))
