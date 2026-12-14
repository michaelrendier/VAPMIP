#!/usr/bin/env python3
"""typical_steps.py: three step rulers (a surprisal, b quantile-normalised, c Fisher-Rao) and the raw-SD control, each with and without Locally Typical Sampling.
Everything is stated in PREREG.md (committed before the first run). Run:  VAPMIP/.venv/bin/python typical_steps.py [--quick]   (--quick: 200 chains, 1 corpus, for the code check only)

LTS: C. Meister, T. Pimentel, G. Wiher, R. Cotterell, "Locally Typical Sampling", TACL 11:102-121 (2023); Definition 3.5, Algorithm 5.3 (read in
ContextPlease/claude/references/locally_typical_sampling_2023/). tau = 0.2 and 0.95 are the paper's published values; no other tau is run.
Corpora: exactly those of ../word_paths/dijkstra_word_path.py (same seed, same order of random calls)."""
import collections, json, math, random, re, sys, time, zipfile
from pathlib import Path
import numpy as np
import scipy.sparse as sp
import constructors as K
from scipy.special import ndtri

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "swartz_harness"))
QUICK = "--quick" in sys.argv
REP = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--rep=")), "words")      # words | content_words | classes | content_classes (round 2: PREREG_2_constructors.md)
assert REP in ("words", "content_words", "classes", "content_classes", "classes_o2", "classes_o3"), REP
MINCOUNT = 3 if REP.endswith("words") else 1                                                  # words with train count >= 3 (round 1); classes: the whole tag set
N_CHAINS, L, BOOT, SEED, TAUS = (200 if QUICK else 2000), 30, (20 if QUICK else 100), 2026, (0.95, 0.2)
TOK = re.compile(r"[a-z]+(?:'[a-z]+)?|[.!?]")
BOOKS = Path.home() / "Documents/Literature-Fiction/eBooks"
SEPDIR = Path.home() / "Documents/Collections/StanfordEncyclopedia/html"


# ── corpora (identical to word_paths) ──
def load_corpora():
    import harness as H
    random.seed(2026)

    def books(zp, n):
        z = zipfile.ZipFile(BOOKS / zp)
        fs = [i for i in z.infolist() if i.filename.lower().endswith(".txt") and i.file_size > 40000]
        random.shuffle(fs)
        return [z.read(i)[:300000].decode("utf-8", "replace") for i in fs[:n]]
    names = sorted(p.stem for p in SEPDIR.glob("*.html") if "__supp" not in p.stem)
    random.shuffle(names)
    hz = H.Harness()
    return {"horror": books("Horror - King et al.zip", 10), "fantasy": books("Fantasy.zip", 10), "kids": books("Kids.zip", 10),
            "non-fiction (SEP)": [hz.convert((SEPDIR / (n + ".html")).read_bytes())[0] for n in names[:24]]}


def sentences(text):
    out = []
    for sent in re.split(r"(?<=[.!?])\s+", text.lower()):
        w = [x for x in TOK.findall(sent) if x not in ".!?"]
        if len(w) >= 2:
            out.append(w)
    return out


# ── the model: MLE bigram, no smoothing ──
class Model:
    def __init__(self, train_sents):
        uni = collections.Counter(w for s in train_sents for w in s)
        self.vocab = sorted(w for w, c in uni.items() if c >= MINCOUNT)
        self.ix = {w: i for i, w in enumerate(self.vocab)}
        V = len(self.vocab)
        bi = collections.Counter()
        for s in train_sents:
            for a, b in zip(s, s[1:]):
                if a in self.ix and b in self.ix:
                    bi[(self.ix[a], self.ix[b])] += 1
        r, c, v = zip(*((a, b, n) for (a, b), n in bi.items()))
        self.C = sp.csr_matrix((v, (r, c)), shape=(V, V), dtype=np.float64)
        self.C.sort_indices()
        self.out = np.asarray(self.C.sum(axis=1)).ravel()
        P = sp.diags(1.0 / np.maximum(self.out, 1)) @ self.C
        self.P = P.tocsr()
        self.M = self.P.copy()
        self.M.data = np.sqrt(self.M.data)                      # sqrt P: Bhattacharyya coefficient = M[a] . M[b]
        self.unigram = np.array([uni[w] for w in self.vocab], dtype=np.float64)
        # information baseline: the unigram of the TARGET symbol. For the order-k class chains (round 3) a state is "c1|c2|..", its target is the LAST class, so the baseline is the class marginal
        # (the same for every order, which makes F comparable across C, o2, o3); for every other representation it is the symbol's own unigram.
        if REP.startswith("classes_o"):
            marg = collections.Counter()
            for w, n in zip(self.vocab, self.unigram):
                marg[w.split("|")[-1]] += n
            tot = sum(marg.values())
            self.pu_target = np.array([marg[w.split("|")[-1]] / tot for w in self.vocab])
        else:
            self.pu_target = self.unigram / self.unigram.sum()
        self.H = np.zeros(V)                                    # conditional entropy of each row, bits
        for a in range(V):
            lo, hi = self.P.indptr[a], self.P.indptr[a + 1]
            p = self.P.data[lo:hi]
            self.H[a] = float(-(p * np.log2(p)).sum()) if hi > lo else 0.0
        # the training step distribution of s, for the quantile map F (mid-rank, weighted by occurrence)
        s_all = -np.log2(self.P.data)
        w_all = self.C.data
        o = np.argsort(s_all, kind="stable")
        self.s_sorted, cw = s_all[o], np.cumsum(w_all[o])
        self.cw0 = np.concatenate([[0.0], cw])
        self.N = cw[-1]
        self.s_all, self.w_all = s_all, w_all
        self.mu_s = float((s_all * w_all).sum() / self.N)
        self.sd_s = float(math.sqrt(((s_all - self.mu_s) ** 2 * w_all).sum() / self.N))
        self._cache = {}
        # Fisher-Rao step over every training bigram: mean and SD, weighted by occurrence
        ds, ws = [], []
        for a in range(V):
            lo, hi = self.P.indptr[a], self.P.indptr[a + 1]
            if hi == lo:
                continue
            d = self.fr(a, self.P.indices[lo:hi])
            ok = ~np.isnan(d)
            ds.append(d[ok]); ws.append(self.C.data[lo:hi][ok])
        ds, ws = np.concatenate(ds), np.concatenate(ws)
        self.mu_d = float((ds * ws).sum() / ws.sum())
        self.sd_d = float(math.sqrt(((ds - self.mu_d) ** 2 * ws).sum() / ws.sum()))

    def z_of(self, s):
        """z = Phi^-1(F(s)): F is the mid-rank CDF of s over the training steps."""
        left = np.searchsorted(self.s_sorted, s, "left")
        right = np.searchsorted(self.s_sorted, s, "right")
        F = (self.cw0[left] + 0.5 * (self.cw0[right] - self.cw0[left])) / self.N
        return ndtri(np.clip(F, 1e-12, 1 - 1e-12))

    def fr(self, a, bs):
        """Fisher-Rao distance between the successor distributions of a and of each b in bs; NaN where b has no successors (undefined)."""
        bs = np.asarray(bs)
        bc = (self.M[bs] @ self.M[a].T).toarray().ravel()
        d = 2.0 * np.arccos(np.clip(bc, 0.0, 1.0))
        d[self.out[bs] == 0] = np.nan
        return d

    def row(self, a):
        """The candidates of context a with every ruler's statistic, cached."""
        r = self._cache.get(a)
        if r is None:
            lo, hi = self.P.indptr[a], self.P.indptr[a + 1]
            cols, p = self.P.indices[lo:hi], self.P.data[lo:hi]
            s = -np.log2(p)
            r = {"cols": cols, "p": p, "s": s, "delta": s - self.H[a], "z": self.z_of(s), "d": self.fr(a, cols)}
            self._cache[a] = r
        return r


# ── samplers ──
def lts_keep(p, tau):
    """Algorithm 5.3: among the candidates, the set minimising sum |H + log p| subject to sum p >= tau: sort by |H + log2 p| (= |s - H|), take the shortest prefix whose mass reaches tau."""
    s = -np.log2(p)
    H = float(-(p * np.log2(p)).sum())
    order = np.argsort(np.abs(s - H), kind="stable")
    cum = np.cumsum(p[order])
    k = int(np.searchsorted(cum, tau - 1e-12)) + 1
    return order[:min(k, len(p))]


def choose(model, a, rng, kind, tau=None, stat=None):
    """Returns (next word index, fell_back). kind: anc | argmax | lts | band | band+lts; stat: 'z' | 'd' | 's' selects the band."""
    r = model.row(a)
    p = r["p"]
    if kind == "anc":
        return int(rng.choice(r["cols"], p=p)), False
    if kind == "argmax":
        return int(r["cols"][int(np.argmax(p))]), False
    idx, fb = np.arange(len(p)), False
    if kind in ("band", "band+lts"):
        if stat == "z":
            dev = np.abs(r["z"]); inb = dev <= 1.0
        elif stat == "d":
            dev = np.abs(r["d"] - model.mu_d) / model.sd_d; inb = dev <= 1.0       # NaN (undefined d) is never in the band
            dev = np.where(np.isnan(dev), np.inf, dev)
        else:
            dev = np.abs(r["s"] - model.mu_s) / model.sd_s; inb = dev <= 1.0
        idx = np.nonzero(inb)[0]
        if len(idx) == 0:
            idx, fb = np.array([int(np.argmin(dev))]), True
    q = p[idx] / p[idx].sum()
    if kind in ("lts", "band+lts") and len(idx) > 1:
        keep = lts_keep(q, tau)
        idx, q = idx[keep], q[keep] / q[keep].sum()
    return int(r["cols"][int(rng.choice(idx, p=q))]), fb


SAMPLERS = [("S0 ancestral", "anc", None, None), ("S1 argmax", "argmax", None, None)]
SAMPLERS += [(f"a: LTS τ={t}", "lts", t, None) for t in TAUS]
SAMPLERS += [("b: |z|≤1", "band", None, "z")] + [(f"b+LTS τ={t}", "band+lts", t, "z") for t in TAUS]
SAMPLERS += [("c: |d-μ|≤σ", "band", None, "d")] + [(f"c+LTS τ={t}", "band+lts", t, "d") for t in TAUS]
SAMPLERS += [("b0: |s-μ|≤σ", "band", None, "s")]
SANITY = [("τ=1.0 (sanity)", "lts", 1.0, None)]


def generate(model, spec, n, rng):
    name, kind, tau, stat = spec
    starts = np.nonzero(model.out > 0)[0]
    pw = model.unigram[starts] / model.unigram[starts].sum()
    chains, steps = [], {"s": [], "delta": [], "z": [], "d": [], "chain": []}
    dead = fb = tot = 0
    for ci in range(n):
        a = int(rng.choice(starts, p=pw))
        words = [a]
        for _ in range(L):
            if model.out[a] == 0:
                dead += 1
                break
            b, f = choose(model, a, rng, kind, tau, stat)
            fb += f; tot += 1
            r = model.row(a)
            j = int(np.nonzero(r["cols"] == b)[0][0])
            steps["s"].append(r["s"][j]); steps["delta"].append(r["delta"][j]); steps["z"].append(r["z"][j]); steps["d"].append(r["d"][j]); steps["chain"].append(ci)
            words.append(b); a = b
        chains.append(words)
    return {k: np.array(v) for k, v in steps.items()}, chains, dead / n, fb / max(tot, 1)


def rep4(chains):
    v = []
    for c in chains:
        g = [tuple(c[i:i + 4]) for i in range(len(c) - 3)]
        if g:
            seen, rep = set(), 0
            for x in g:
                rep += x in seen; seen.add(x)
            v.append(rep / len(g))
    return float(np.mean(v)) if v else float("nan")


def distinct(chains, n):
    v = []
    for c in chains:
        g = [tuple(c[i:i + n]) for i in range(len(c) - n + 1)]
        if g:
            v.append(len(set(g)) / len(g))
    return float(np.mean(v)) if v else float("nan")


def ks(x, y):
    x, y = np.sort(x[~np.isnan(x)]), np.sort(y[~np.isnan(y)])
    if len(x) == 0 or len(y) == 0:
        return float("nan")
    allv = np.concatenate([x, y])
    return float(np.max(np.abs(np.searchsorted(x, allv, "right") / len(x) - np.searchsorted(y, allv, "right") / len(y))))


def real_steps(model, sents):
    """Held-out steps: context read (has successors) and the bigram read in training (covered). Counts the unread ones."""
    out = {"s": [], "delta": [], "z": [], "d": []}
    uni_s, top1 = [], []                                        # round 2: unigram surprisal of the next symbol and whether argmax P(.|prev) was it, over the SAME covered steps
    pu = model.pu_target
    tot = unread = oov = 0
    for w in sents:
        for a, b in zip(w, w[1:]):
            tot += 1
            if a not in model.ix or b not in model.ix:
                oov += 1
                continue
            ia, ib = model.ix[a], model.ix[b]
            r = model.row(ia)
            hit = np.nonzero(r["cols"] == ib)[0]
            if len(hit) == 0:
                unread += 1
                continue
            j = int(hit[0])
            for k in out:
                out[k].append(r[k][j])
            uni_s.append(-math.log2(pu[ib])); top1.append(int(r["cols"][int(np.argmax(r["p"]))] == ib))
    cov = {"steps": tot, "covered": len(out["s"]), "unread_bigram": unread, "out_of_vocab": oov}
    if out["s"]:
        ce, cu = float(np.mean(out["s"])), float(np.mean(uni_s))
        cov.update({"CE_model": ce, "CE_uni": cu, "F": (cu - ce) / cu, "top1": float(np.mean(top1)), "unread_share": unread / max(tot - oov, 1)})
    return {k: np.array(v) for k, v in out.items()}, cov


def boot_ks(g, real, key, rng):
    chains = g["chain"]
    u = np.unique(chains)
    idx = {c: np.nonzero(chains == c)[0] for c in u}
    vals = []
    for _ in range(BOOT):
        pick = rng.choice(u, size=len(u), replace=True)
        sel = np.concatenate([idx[c] for c in pick])
        vals.append(ks(g[key][sel], real[key]))
    return float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def spearman(x, y):
    ok = ~(np.isnan(x) | np.isnan(y))
    rx, ry = np.argsort(np.argsort(x[ok])), np.argsort(np.argsort(y[ok]))
    return float(np.corrcoef(rx, ry)[0, 1])


def run_corpus(name, texts):
    t0 = time.time()
    tr, he = [], []
    per_text = [sentences(t) for t in texts] if REP == "words" else [K.rep_sentences(tt, REP) for tt in K.tag_corpus(name, texts)]
    for ss in per_text:
        k = int(len(ss) * 0.9)
        tr += ss[:k]; he += ss[k:]
    model = Model(tr)
    real, cov = real_steps(model, he)
    half_a, cov_a = real_steps(model, he[0::2])
    half_b, cov_b = real_steps(model, he[1::2])
    floor = {k: ks(half_a[k], half_b[k]) for k in ("delta", "z", "d")}
    top = sorted(zip(model.vocab, model.unigram), key=lambda x: -x[1])[:15]
    res = {"rep": REP, "unigram_top15": [(w, float(n / model.unigram.sum())) for w, n in top], "corpus": name, "train_sents": len(tr), "heldout_sents": len(he), "vocab": len(model.vocab), "coverage": cov, "mu_s": model.mu_s, "sd_s": model.sd_s, "mu_d": model.mu_d, "sd_d": model.sd_d,
           "noise_floor_KS": floor, "real": {k: {"mean": float(np.nanmean(v)), "sd": float(np.nanstd(v)), "median": float(np.nanmedian(v))} for k, v in real.items()}}
    # H2: coverage of the bands on held-out real steps
    res["band_coverage_real"] = {"raw |s-mu|<=sd": float(np.mean(np.abs(real["s"] - model.mu_s) <= model.sd_s)), "|z|<=1": float(np.mean(np.abs(real["z"]) <= 1)),
                                 "|d-mu|<=sd (d defined)": float(np.nanmean(np.where(np.isnan(real["d"]), np.nan, (np.abs(real["d"] - model.mu_d) <= model.sd_d).astype(float))))}
    # chase of the 62.8 % vs 68.27 % anomaly (quick run): the same bands on the TRAINING steps (z is 68.27 % there by construction: a check on the code, not evidence)
    res["band_coverage_train"] = {"raw |s-mu|<=sd": float(model.w_all[np.abs(model.s_all - model.mu_s) <= model.sd_s].sum() / model.N), "|z|<=1": float(model.w_all[np.abs(model.z_of(model.s_all)) <= 1].sum() / model.N)}
    res["spearman_d_vs_delta_real"] = spearman(real["d"], real["delta"])
    res["spearman_d_vs_s_real"] = spearman(real["d"], real["s"])
    rows = []
    for si, spec in enumerate(SAMPLERS + SANITY):
        rng = np.random.default_rng(SEED)
        g, chains, dead, fb = generate(model, spec, N_CHAINS, rng)
        brng = np.random.default_rng(SEED + 1)
        row = {"sampler": spec[0], "steps": int(len(g["s"])), "dead_end_rate": dead, "fallback_rate": fb, "REP4": rep4(chains), "distinct1": distinct(chains, 1), "distinct2": distinct(chains, 2),
               "mean_s": float(np.mean(g["s"])), "mean_delta": float(np.mean(g["delta"])), "sd_delta": float(np.std(g["delta"]))}
        for key in ("delta", "z", "d"):
            row[f"KS_{key}"] = ks(g[key], real[key])
            row[f"KS_{key}_ci"] = boot_ks(g, real, key, brng)
        row["band_coverage_gen"] = {"raw": float(np.mean(np.abs(g["s"] - model.mu_s) <= model.sd_s)), "|z|<=1": float(np.mean(np.abs(g["z"]) <= 1))}
        rows.append(row)
        print(f"  {name:18s} {spec[0]:18s} KSδ {row['KS_delta']:.3f} KSz {row['KS_z']:.3f} KSd {row['KS_d']:.3f} REP4 {row['REP4']:.3f} dead {dead:.3f} fb {fb:.3f}", flush=True)
    res["samplers"] = rows
    res["seconds"] = round(time.time() - t0, 1)
    return res


if __name__ == "__main__":
    corp = load_corpora()
    todo = list(corp.items())[:1] if QUICK else list(corp.items())
    out = []
    for name, texts in todo:
        print(f"== {name}: {len(texts)} texts", flush=True)
        out.append(run_corpus(name, texts))
    fn = HERE / (f"results_quick_{REP}.json" if QUICK else f"results_{REP}.json")
    fn.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print("wrote", fn)
