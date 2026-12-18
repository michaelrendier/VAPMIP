#!/usr/bin/env python3
"""Chase two anomalies from coder_tests.py (not pre-registered; hypotheses stated here before the run):
 (i) the ANS state rank scored ~0.086 against held-out successor similarity even for a RANDOM table order.
     Hypothesis: the state's size follows the frequencies of the context words (rare words -> big state), and context frequency alone predicts
     successor-distribution similarity. Test: the same score with NO ANS, using log context count as the position.
 (ii) random neighbourhoods beat WordNet and context neighbourhoods in the escape (T4).
     Hypothesis A (coverage): random neighbours cover more of the unseen next words. Hypothesis B (concentration): real neighbourhoods overlap, so
     their transferred mass sits on fewer words. Test both on the 31.6% of held-out words never seen after the previous word."""
import json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
from nltk.corpus import wordnet as wn
HERE = Path(__file__).resolve().parent; src = (HERE / 'coder_tests.py').read_text()
g = {'__file__': str(HERE / 'coder_tests.py')}
exec(src[:src.index('# ── T1 ─')], g)
exec("WNPOS = {'NOUN': 'n', 'VERB': 'v', 'ADJ': 'a'}\n", g)
exec(src[src.index('# ── orderings'):src.index('# ── T3 ─')], g)
G = g; rng = np.random.default_rng(20261217); OUT = {}
# ── (i) ──
tr2, he2, uni, V, train = G['tr2'] if 'tr2' in G else None, None, G['uni'], G['V'], G['train']
exec(src[src.index('# ── T3 ─'):src.index('for name, order in orders.items():')], G)
ctx, n, A, B, sim, diff_last = G['ctx'], G['n'], G['A'], G['B'], G['sim'], G['diff_last']
tr2 = G['tr2']; logc = np.array([math.log(sum(tr2[k].values())) for k in ctx]); logu = np.array([math.log(sum(uni[w] for w in k)) for k in ctx])
def score(z, m=None):
    m = np.ones(len(A), bool) if m is None else m
    return float(spearmanr(-np.abs(z[A] - z[B])[m], sim[m]).statistic)
tab_for = lambda order: ({int(i): (int(uni[i]), c) for i, c in zip(order, np.cumsum([0] + [int(uni[i]) for i in order[:-1]]))}, int(sum(uni[i] for i in order)))
push = lambda x, s, t: (x // t[0][s][0]) * t[1] + t[0][s][1] + x % t[0][s][0]
random_tab = tab_for(G['orders']['random']); X = [push(push(1, a, random_tab), b, random_tab) for a, b in ctx]
rank = np.empty(n); rank[sorted(range(n), key=X.__getitem__)] = np.arange(n)
logX = np.array([math.log(x) for x in X])
Mtot = float(uni.sum()); logsum = np.array([sum(math.log(Mtot / uni[w]) for w in k) for k in ctx]); logsum_first = np.array([math.log(Mtot / uni[k[0]]) for k in ctx]); logsum_last = np.array([math.log(Mtot / uni[k[1]]) for k in ctx])
OUT['i'] = dict(control_sum_log_M_over_f_no_ans=score(logsum), control_last_word_only=score(logsum_last), control_first_word_only=score(logsum_first), ans_state_rank_random_order=score(rank), log_state_size=score(logX), log_context_count_no_ans=score(logc), log_context_word_frequency_no_ans=score(logu),
                corr_state_rank_with_log_context_count=float(spearmanr(rank, logc).statistic), corr_state_rank_with_log_word_freq=float(spearmanr(rank, logu).statistic))
# ── (ii) ──
exec(src[src.index('# ── T4 ─'):src.index('models = [')], G)
NB, transfer, p_word, ps, succ, held, tag_of, words = G['NB'], G['transfer'], G['p_word'], G['ps'], G['succ'], G['held'], G['tag_of'], G['words']
kinds = ['wordnet', 'context_order', 'context_cosine', 'random']
base_bits = []; cov = {k: [] for k in kinds}; support = {k: [] for k in kinds}; ent = {k: [] for k in kinds}; bits = {k: [] for k in kinds}; nobits = []; unseen = 0
for s in held:
    for a, w in zip(s, s[1:]):
        if w in succ.get(a, {}): continue
        key = (a, tag_of[w])
        if key not in ps: continue
        unseen += 1; nobits.append(-math.log2(p_word(a, w, 'previous+slot'))); base_bits.append(nobits[-1])
        for k in kinds:
            t, tn = transfer(key, k)
            cov[k].append(w in t); support[k].append(len(t))
            p = np.array(list(t.values())); p = p / p.sum() if len(p) else p
            ent[k].append(float(-(p * np.log2(p)).sum()) if len(p) else 0.0)
            bits[k].append(-math.log2(p_word(a, w, 'escape:' + k)))
OUT['ii'] = dict(unseen_words_with_observed_successors=unseen, bits_previous_plus_slot=float(np.mean(nobits)),
                 **{k: dict(coverage_of_unseen_word=float(np.mean(cov[k])), mean_support_size=float(np.mean(support[k])), mean_entropy_bits_of_transferred_mass=float(np.mean(ent[k])),
                            bits_on_unseen=float(np.mean(bits[k])), gain_vs_no_escape_when_covered=float(np.mean([bb - b for bb, b, c in zip(base_bits, bits[k], cov[k]) if c])), gain_vs_no_escape_when_not_covered=float(np.mean([bb - b for bb, b, c in zip(base_bits, bits[k], cov[k]) if not c])), net_gain_on_unseen=float(np.mean([bb - b for bb, b in zip(base_bits, bits[k])])), bits_when_covered=float(np.mean([b for b, c in zip(bits[k], cov[k]) if c])) if any(cov[k]) else None,
                            bits_when_not_covered=float(np.mean([b for b, c in zip(bits[k], cov[k]) if not c]))) for k in kinds})
(HERE / 'chase_2.json').write_text(json.dumps(OUT, indent=1)); print(json.dumps(OUT, indent=1))
