#!/usr/bin/env python3
"""test_F367.py -- F3, F6, F7 exactly as in PREREG_F.md (590911b). Writes out_F3.json out_F6.json out_F7.json."""
import sys, json, collections, random
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
SEED = 20261218
which = sys.argv[1:] or ['F3', 'F6', 'F7']

if 'F3' in which:
    from engine.grammar import conllu, shadow, frames
    rows = []
    for split in ('train', 'dev', 'test'):
        for s in conllu.read(conllu.EWT[split]):
            sh = shadow.reduce(s)
            if sh is None: continue
            fr = frames.frame_of(sh.verb_lemma)
            rows.append((sh.verb_lemma, sh.pattern, set(fr['licensed_patterns']), set(fr['vn_patterns'].keys()), fr['known']))
    res = {'clauses': len(rows), 'verb_known_share': sum(r[4] for r in rows) / len(rows)}
    known = [r for r in rows if r[4]]
    rng = np.random.default_rng(SEED)
    def block(sel, licidx, name):
        n = len(sel); obs = np.array([r[1] for r in sel]); lic = [r[licidx] for r in sel]
        viol = np.mean([o not in l for o, l in zip(obs, lic)])
        null = []
        for _ in range(200):
            p = rng.permutation(n); null.append(np.mean([obs[p[i]] not in lic[i] for i in range(n)]))
        null = np.array(null)
        top = collections.Counter(r[0] for r, o, l in zip(sel, obs, lic) if o not in l).most_common(8)
        pat = collections.Counter(o for o, l in zip(obs, lic) if o not in l)
        res[name] = {'n': n, 'mean_licensed_size': float(np.mean([len(l) for l in lic])), 'selectivity_fraction_of_7': float(np.mean([len(l) for l in lic]) / 7),
                     'violation_rate': float(viol), 'null_mean': float(null.mean()), 'null_p01': float(np.percentile(null, 1)), 'null_min': float(null.min()),
                     'below_null_p01': bool(viol < np.percentile(null, 1)), 'violating_verbs_top': top, 'violated_observed_patterns': dict(pat.most_common())}
    block(known, 2, 'shipped_VN_PB_copular')
    vn_only = [r for r in known if r[3]]
    block(vn_only, 3, 'VerbNet_patterns_only')
    res['observed_pattern_distribution_known'] = dict(collections.Counter(r[1] for r in known).most_common())
    (HERE / 'out_F3.json').write_text(json.dumps(res, indent=1)); print('F3', json.dumps(res, indent=1)[:3500])

if 'F6' in which:
    import window_tests as W
    from nltk.corpus import wordnet as wn, semcor
    from nltk.tree import Tree
    tagged = collections.Counter(); wncnt = {}
    for fid in sorted(semcor.fileids()):
        for sent in semcor.tagged_sents(fid, tag='sem'):
            for it in sent:
                if isinstance(it, Tree) and hasattr(it.label(), 'synset'):
                    lab = it.label(); k = lab.key(); tagged[k] += 1; wncnt[k] = lab.count()
    keys = list(tagged)
    zero = sum(1 for k in keys if wncnt[k] == 0)
    from scipy.stats import spearmanr
    rho = spearmanr([tagged[k] for k in keys], [wncnt[k] for k in keys]).correlation
    tot_sc = sum(tagged.values()); tot_wn = sum(wncnt[k] for k in keys)
    res = {'semcor_sense_keys': len(keys), 'tokens': tot_sc, 'senses_with_wordnet_count_0': zero, 'share_zero': zero / len(keys),
           'tokens_on_senses_with_count_0': sum(tagged[k] for k in keys if wncnt[k] == 0) / tot_sc,
           'spearman_semcor_count_vs_wordnet_count': float(rho), 'sum_wordnet_count_over_these_senses': tot_wn, 'sum_semcor_count': tot_sc}
    # accuracy of the highest-lemma.count sense on the B2 fold
    files, _ = W.load_semcor()
    ok = n = ok0 = 0
    for f, items in enumerate(files):
        if f % 5 != 1: continue
        for surf, gold, lem, pos, si in items:
            cs = wn.synsets(lem, pos=pos if pos != 's' else 'a')
            if len(cs) < 2 or gold not in [c.name() for c in cs]: continue
            def cnt(s):
                ls = [l for l in s.lemmas() if l.name().lower() == lem]
                return ls[0].count() if ls else 0
            best = max(range(len(cs)), key=lambda i: (cnt(cs[i]), -i))
            ok += cs[best].name() == gold; ok0 += cs[0].name() == gold; n += 1
    res.update({'B2_fold_targets': n, 'accuracy_max_lemma_count': ok / n, 'accuracy_first_sense': ok0 / n})
    (HERE / 'out_F6.json').write_text(json.dumps(res, indent=1)); print('F6', json.dumps(res, indent=1))

if 'F7' in which:
    from nltk.corpus import brown
    COP = set('is are was were be been being am seem seems seemed remain remains remained become becomes became look looks looked feel feels felt'.split())
    C = {'NOUN', 'VERB', 'ADJ', 'ADV', 'NUM'}
    out = {}
    for cat in brown.categories():
        nn = cop = copadj = 0; sl = []
        for fid in brown.fileids(categories=cat):
            t = [(w.lower(), g) for w, g in brown.tagged_words(fid, tagset='universal') if g in C]
            for k, (w, g) in enumerate(t):
                if g == 'NOUN': nn += 1
                if g == 'VERB' and w in COP:
                    cop += 1
                    if k + 1 < len(t) and t[k + 1][1] == 'ADJ': copadj += 1
        sl = [len(s) for s in brown.sents(categories=cat)]
        out[cat] = {'copulas_per_1000_nouns': round(1000 * cop / nn, 1), 'copula_then_ADJ_share': round(copadj / max(1, cop), 4), 'mean_sentence_length': round(float(np.mean(sl)), 1),
                    'predicate_adj_per_1000_nouns': round(1000 * copadj / nn, 2)}
    (HERE / 'out_F7.json').write_text(json.dumps(out, indent=1)); print('F7', json.dumps(out, indent=1))
