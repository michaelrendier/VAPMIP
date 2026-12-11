#!/usr/bin/env python3
"""gather_test.py — can the 'rain' of words be gathered by WordNet closeness + a usage band? (Wernicke, 2026-12-11)

Question (Cody): from a decomposed prompt, attract ONLY the words close at hand according to WordNet, inside the
usage band (SD 1 and 2 of the norm).  Falsifiable test on the Stanford Encyclopedia of Philosophy (SEP):

  BASIN   = 60 SEP entries (the usage statistics: log-frequency mean/SD per lemma, document counts).
  TARGETS = 8 OTHER entries (held out; never in the basin).
  PROMPT  = a target's title + its preamble (the abstract).   ANSWER = content lemmas used in its main text
            that are NOT in the prompt (what a good reply to that prompt would need).
  Candidates C(prompt):
     R<r>        every lemma of every synset within r WordNet hops of ANY sense of a prompt lemma (no WSD).
     R<r>+band   R<r> restricted to lemmas whose basin log-frequency z lies within +-k SD (k = 1, 2); unseen lemmas kept apart.
  Baselines of the SAME size |C|:  FREQ (top-|C| basin lemmas by frequency), RAND (random lemmas of the basin vocabulary).
  Scores: recall = |C & ANSWER| / |ANSWER|; precision = |C & ANSWER| / |C|; lift = precision / precision of RAND at same size.

Every number is COMPUTED here.  Nothing is fitted: radii and band widths are the ones Cody named (SD 1 and 2) or the
plain hop counts 1..3.  The text of SEP is read from ~/Documents through the Swartz Harness and is NOT copied anywhere;
only counts and lemma sets are used and written (results JSON holds no sentences).
"""
import json, math, random, re, sys, time
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from nltk.corpus import wordnet as wn, stopwords

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "swartz_harness"))
import harness as H

SEP = Path("/home/rendier/Documents/Collections/StanfordEncyclopedia/html")
STOP = set(stopwords.words("english"))
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
_lem = {}


def lemma(w):
    """WordNet content lemma of a surface form, or None (function words, non-WordNet tokens)."""
    if w in _lem:
        return _lem[w]
    r = None
    if w not in STOP and len(w) > 2:
        for pos in ("n", "v", "a", "r"):
            m = wn.morphy(w, pos)
            if m:
                r = m
                break
    _lem[w] = r
    return r


def lemmas_of(text):
    return [l for l in (lemma(w) for w in WORD.findall(text.lower())) if l]


def split_entry(html_bytes, hz):
    """(title, preamble_text, main_text) through the harness feed-in so the regions are the same ones html2text sees."""
    page = H.decode(html_bytes)
    pre = H._element_span(page, "id", "preamble"); main = H._element_span(page, "id", "main-text")
    t = re.search(r"<h1>(.*?)</h1>", page, re.S)
    conv = lambda sp: hz.convert(page[sp[0]:sp[1]])[0] if sp else ""
    return (re.sub(r"<[^>]+>", "", t.group(1)).strip() if t else ""), conv(pre), conv(main)


# ── WordNet neighbourhood ────────────────────────────────────────────────────────────────────
REL = ["hypernyms", "hyponyms", "instance_hypernyms", "instance_hyponyms", "member_holonyms", "member_meronyms",
       "part_holonyms", "part_meronyms", "substance_holonyms", "substance_meronyms", "similar_tos", "also_sees",
       "attributes", "entailments", "causes", "verb_groups"]


def neighbours(s):
    out = set()
    for r in REL:
        out.update(getattr(s, r)())
    for l in s.lemmas():
        out.update(d.synset() for d in l.derivationally_related_forms())
        out.update(p.synset() for p in l.pertainyms())
        out.update(a.synset() for a in l.antonyms())
    return out


def hood(prompt_lemmas, radius):
    """synsets within `radius` hops of any sense of any prompt lemma -> set of lemma names (single words only)."""
    seen = set(); frontier = set()
    for w in prompt_lemmas:
        frontier.update(wn.synsets(w))
    seen |= frontier
    layers = [set(frontier)]
    for _ in range(radius):
        nxt = set()
        for s in frontier:
            nxt |= neighbours(s)
        nxt -= seen; seen |= nxt; frontier = nxt; layers.append(nxt)
    return {l.name().lower() for s in seen for l in s.lemmas() if "_" not in l.name() and "-" not in l.name()}, layers


def main(n_basin=60, n_target=8, seed=2026):
    t0 = time.time()
    hz = H.Harness()
    names = sorted(p.stem for p in SEP.glob("*.html") if "__supplement" not in p.stem)
    rng = random.Random(seed)
    pick = rng.sample(names, n_basin + n_target)
    basin_names, target_names = pick[:n_basin], pick[n_basin:]
    # ── basin statistics: lemma counts, document counts ──
    cnt, doc, ntok = Counter(), Counter(), 0
    for n in basin_names:
        _, pre, main_t = split_entry((SEP / (n + ".html")).read_bytes(), hz)
        ls = lemmas_of(pre + "\n" + main_t); cnt.update(ls); doc.update(set(ls)); ntok += len(ls)
    V = sorted(cnt)
    logf = {w: math.log10(cnt[w] / ntok) for w in V}                # log10 relative frequency
    mu = np.mean([logf[w] for w in V]); sd = np.std([logf[w] for w in V])
    # token-weighted band as Cody described (the norm of what is READ): mean/SD over tokens
    mu_t = sum(cnt[w] * logf[w] for w in V) / ntok; sd_t = math.sqrt(sum(cnt[w] * (logf[w] - mu_t) ** 2 for w in V) / ntok)
    z = {w: (logf[w] - mu_t) / sd_t for w in V}
    print(f"basin: {n_basin} entries, {ntok} content tokens, {len(V)} lemma types; log10 freq token-weighted mean {mu_t:.3f} sd {sd_t:.3f}; type-weighted mean {mu:.3f} sd {sd:.3f}")
    print("  z shares of TOKENS within 1/2/3 SD: " + " ".join("%.3f" % (sum(cnt[w] for w in V if abs(z[w]) <= k) / ntok) for k in (1, 2, 3)))
    print("  z shares of TYPES  within 1/2/3 SD: " + " ".join("%.3f" % (sum(1 for w in V if abs(z[w]) <= k) / len(V)) for k in (1, 2, 3)))
    byfreq = sorted(V, key=lambda w: -cnt[w])
    results = []
    for n in target_names:
        title, pre, main_t = split_entry((SEP / (n + ".html")).read_bytes(), hz)
        plem = list(dict.fromkeys(lemmas_of(title + ". " + pre)))
        ans = set(lemmas_of(main_t)) - set(plem)
        ans_wn = {w for w in ans if wn.synsets(w)}
        row = {"entry": n, "prompt_lemmas": len(plem), "answer": len(ans_wn), "answer_in_basin_vocab": len(ans_wn & set(V))}
        for r in (1, 2, 3):
            C, layers = hood(plem, r)
            row[f"R{r}_synsets"] = sum(len(l) for l in layers)
            variants = {f"R{r}": C}
            for k in (2, 1):
                variants[f"R{r}+band{k}"] = {w for w in C if w in z and abs(z[w]) <= k}
            for name, Cs in variants.items():
                hit = len(Cs & ans_wn); size = len(Cs)
                # same-size baselines drawn from the basin vocabulary (FREQ = top-size by frequency; RAND = random, mean of 20 draws)
                fq = set(byfreq[:size]) if size else set(); fh = len(fq & ans_wn)
                rh = np.mean([len(set(rng.sample(V, min(size, len(V)))) & ans_wn) for _ in range(20)]) if size else 0
                row[name] = {"size": size, "hit": hit, "recall": hit / max(1, len(ans_wn)), "precision": hit / max(1, size),
                             "freq_precision": fh / max(1, size), "rand_precision": rh / max(1, size),
                             "lift_vs_rand": (hit / max(1, size)) / max(1e-9, rh / max(1, size)),
                             "lift_vs_freq": (hit / max(1, size)) / max(1e-9, fh / max(1, size))}
        results.append(row)
        print(f"{n:24s} prompt {len(plem):3d} lemmas, answer {len(ans_wn):5d} | " + " ".join(f"R{r}:{row[f'R{r}']['size']}/{row[f'R{r}']['recall']:.2f}" for r in (1, 2, 3)), flush=True)
    # ── summary: mean over targets ──
    keys = [k for k in results[0] if k.startswith("R") and isinstance(results[0][k], dict)]
    print("\nmean over %d held-out entries   (size | recall | precision | FREQ-precision | RAND-precision | lift vs FREQ)" % len(results))
    summ = {}
    for k in keys:
        m = {f: float(np.mean([r[k][f] for r in results])) for f in results[0][k]}
        summ[k] = m
        print(f"  {k:12s} {m['size']:9.0f} | {m['recall']:.3f} | {m['precision']:.3f} | {m['freq_precision']:.3f} | {m['rand_precision']:.3f} | x{m['lift_vs_freq']:.2f}")
    out = {"basin_entries": basin_names, "target_entries": target_names, "tokens": ntok, "types": len(V),
           "mu_tok": mu_t, "sd_tok": sd_t, "results": results, "summary": summ, "elapsed_s": time.time() - t0}
    (HERE / "gather_test.json").write_text(json.dumps(out, indent=1))
    print("elapsed %.0fs" % (time.time() - t0))


if __name__ == "__main__":
    main()
