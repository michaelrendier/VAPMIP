#!/usr/bin/env python3
"""exposure_neighbourhood.py: EXPLORATORY (2026-12-13), nothing registered. What surrounds "calm down" (the action) in READ text, against what WordNet's map says?
Occurrences: a form of calm (calm, calmed, calming, calms) followed by 'down', or cool off / chill out / simmer down (G_user of PREREG.md). Window: the 12 tokens either side (the monad's WINDOW_MAX), phrase tokens excluded.
Enrichment of a context word = Dunning's log-likelihood G2 of (count in windows, count elsewhere); only words ENRICHED (observed > expected) and seen >= 3 times in windows are listed (a display convention).
Comparison: how many of the enriched words are in the WordNet agitation meter S / the response-action and feeling lexicons / the NRC anger-fear lists."""
import collections, json, math, pickle
from pathlib import Path
HERE = Path(__file__).resolve().parent
TC = HERE.parent.parent / "Wernicke/typical_steps/tagcache"
LX = json.loads((HERE / "calm_down_lexicons.json").read_text()); kept = {k: set(v["kept"]) for k, v in LX.items()}
S_lex = kept["SRC"] - (kept["USER"] | kept["RESP"] | kept["FEEL"])
nrc = collections.defaultdict(set)
for line in open(Path.home() / "Documents/Collections/EmotionLexicons/nrc_emotion_lexicon/NRC-Emotion-Lexicon/NRC-Emotion-Lexicon-Wordlevel-v0.92.txt"):
    w, e, f = line.split("\t")
    if f.strip() == "1": nrc[e].add(w)
AF = nrc["anger"] | nrc["fear"]
CALM = {"calm", "calmed", "calming", "calms"}; W = 12
def g2(a, b, c, d):                      # 2x2 table: a = in windows with word, b = in windows without, c = elsewhere with word, d = elsewhere without
    n = a + b + c + d; r = 0.0
    for o, e in ((a, (a + b) * (a + c) / n), (b, (a + b) * (b + d) / n), (c, (c + d) * (a + c) / n), (d, (c + d) * (b + d) / n)):
        if o > 0: r += o * math.log(o / e)
    return 2 * r
out = ["# the exposure neighbourhood of 'calm down' (EXPLORATORY; nothing registered)", ""]
for f in sorted(TC.glob("*.pkl")):
    name = f.stem.rsplit("_", 1)[0].replace("_", " ")
    texts = pickle.loads(f.read_bytes()); win = collections.Counter(); tot = collections.Counter(); occ = 0; wtok = 0
    for tt in texts:
        toks = [w for sent in tt for w, _ in sent]; tot.update(toks)
        hits = [i for i in range(len(toks) - 1) if (toks[i] in CALM and toks[i + 1] == "down") or (toks[i] in ("cool", "chill") and toks[i + 1] in ("off", "out")) or (toks[i] == "simmer" and toks[i + 1] == "down")]
        for i in hits:
            occ += 1
            ctx = [toks[j] for j in range(max(0, i - W), min(len(toks), i + W + 2)) if j not in (i, i + 1)]
            win.update(ctx); wtok += len(ctx)
    N = sum(tot.values())
    out += [f"## {name}: {occ} occurrences of the action in {N:,} tokens ({wtok:,} window tokens)", ""]
    if occ < 20: out += ["not enough occurrences (< 20) to list enriched words", ""]; continue
    rows = []
    for w, a in win.items():
        if a < 3: continue
        c = tot[w] - a; exp = wtok * tot[w] / N
        if a > exp: rows.append((g2(a, wtok - a, c, N - wtok - c), w, a, tot[w]))
    rows.sort(reverse=True); top = rows[:60]
    out.append("top 30 enriched: " + ", ".join(f"{w} ({a})" for _, w, a, _ in rows[:30]))
    tw = {w for _, w, _, _ in top}
    out += ["", f"of the top 60 enriched context words: {len(tw & S_lex)} are in the WordNet agitation meter S, {len(tw & (kept['RESP'] | kept['FEEL'] | kept['USER']))} in the calm lexicons, {len(tw & AF)} in NRC anger or fear; "
            f"S has {len(S_lex)} lemmas and NRC anger-or-fear {len(AF)}.", ""]
(HERE / "exposure_neighbourhood_output.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
