#!/usr/bin/env python3
"""chase_F5c.py -- POST-HOC variant after chase_F5b: a DOCUMENT-level analogue of Good-Turing.
Prediction for a new document's unseen-token share = share of TRAINING tokens whose type occurs in exactly one training document (the document-level 'singleton mass'), no constant.
Compared with token-level Good-Turing N1/N on the same document splits (Brown categories, 20 splits each)."""
import json, collections
import numpy as np
from pathlib import Path
from nltk.corpus import brown
HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261218); rows = []
for cat in brown.categories():
    docs = [[w.lower() for w in brown.words(f) if w.isalpha()] for f in brown.fileids(categories=cat)]
    gt = []; dg = []; ob = []
    for _ in range(20):
        p = rng.permutation(len(docs)); k = max(1, int(round(.8 * len(docs)))); trd = [docs[i] for i in p[:k]]; te = [w for i in p[k:] for w in docs[i]]
        c = collections.Counter(w for d in trd for w in d); N = sum(c.values()); df = collections.Counter(w for d in trd for w in set(d))
        gt.append(sum(1 for v in c.values() if v == 1) / N); dg.append(sum(c[w] for w, n in df.items() if n == 1) / N); ob.append(sum(1 for w in te if w not in c) / len(te))
    rows.append((cat, float(np.mean(gt)), float(np.mean(dg)), float(np.mean(ob))))
a = np.array([[r[1], r[2], r[3]] for r in rows])
out = {'mean_abs_error_token_GT': float(np.abs(a[:, 0] - a[:, 2]).mean()), 'mean_abs_error_doc_singleton_mass': float(np.abs(a[:, 1] - a[:, 2]).mean()),
       'mean_signed_error_token_GT': float((a[:, 0] - a[:, 2]).mean()), 'mean_signed_error_doc_singleton': float((a[:, 1] - a[:, 2]).mean()),
       'spearman_pred_vs_obs_token_GT': float(np.corrcoef(np.argsort(np.argsort(a[:, 0])), np.argsort(np.argsort(a[:, 2])))[0, 1]),
       'spearman_pred_vs_obs_doc_singleton': float(np.corrcoef(np.argsort(np.argsort(a[:, 1])), np.argsort(np.argsort(a[:, 2])))[0, 1]),
       'per_category': {r[0]: {'GT': round(r[1], 3), 'doc_singleton': round(r[2], 3), 'obs': round(r[3], 3)} for r in rows}}
(HERE / 'out_F5c_chase.json').write_text(json.dumps(out, indent=1)); print(json.dumps({k: v for k, v in out.items() if k != 'per_category'}, indent=1)); print(out['per_category'])
