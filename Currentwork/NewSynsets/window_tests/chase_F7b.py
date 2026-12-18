#!/usr/bin/env python3
"""chase_F7b.py -- POST-HOC chase of the F7 anomaly (TEST C found no register difference; the broader F7 count reverses it).
Hypothesis written before the run: TEST C required a NOUN-tagged word before the copula, which drops pronoun subjects ('she was tired'); narrative uses pronoun subjects more, so TEST C undercounted narrative.
Measure per file: copula followed (next content token) by ADJ, split by the tag of the token immediately before the copula (PRON / NOUN / other), per 1000 tokens; narrative minus dissertation with a bootstrap over files."""
import json
import numpy as np
from pathlib import Path
from nltk.corpus import brown
HERE = Path(__file__).resolve().parent
COP = set('is are was were be been being am seem seems seemed remain remains remained become becomes became look looks looked feel feels felt'.split())
C = {'NOUN', 'VERB', 'ADJ', 'ADV', 'NUM'}
NARR = ['fiction', 'adventure', 'romance', 'mystery', 'science_fiction']; DISS = ['learned', 'government']
per = {}
for cat in NARR + DISS:
    for fid in brown.fileids(categories=cat):
        tw = [(w.lower(), g) for w, g in brown.tagged_words(fid, tagset='universal')]
        cnt = {'PRON': 0, 'NOUN': 0, 'other': 0}
        for i, (w, g) in enumerate(tw):
            if g == 'VERB' and w in COP:
                j = i + 1
                while j < len(tw) and tw[j][1] not in C: j += 1
                if j < len(tw) and tw[j][1] == 'ADJ':
                    p = tw[i - 1][1] if i else 'other'
                    cnt[p if p in ('PRON', 'NOUN') else 'other'] += 1
        per[fid] = (cat, len(tw), cnt)
out = {}
rng = np.random.default_rng(20261218)
def rate(group, key, ix):
    return 1000 * sum(group[i][2][key] if key != 'all' else sum(group[i][2].values()) for i in ix) / sum(group[i][1] for i in ix)
gA = [v for v in per.values() if v[0] in NARR]; gB = [v for v in per.values() if v[0] in DISS]
for key in ('PRON', 'NOUN', 'other', 'all'):
    obs = rate(gB, key, range(len(gB))) - rate(gA, key, range(len(gA)))
    d = [rate(gB, key, rng.integers(0, len(gB), len(gB))) - rate(gA, key, rng.integers(0, len(gA), len(gA))) for _ in range(1000)]
    out[key] = {'narrative_per_1000_tokens': round(rate(gA, key, range(len(gA))), 3), 'dissertation_per_1000_tokens': round(rate(gB, key, range(len(gB))), 3),
                'diss_minus_narr': round(obs, 3), 'ci': [round(float(np.percentile(d, 2.5)), 3), round(float(np.percentile(d, 97.5)), 3)]}
(HERE / 'out_F7b.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
