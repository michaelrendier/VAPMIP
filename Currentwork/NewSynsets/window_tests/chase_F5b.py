#!/usr/bin/env python3
"""chase_F5b.py -- POST-HOC chase of the F5b anomaly: the Good-Turing prediction N1/N under-predicted the unseen share in EVERY corpus (mean signed error -0.040).
Hypothesis written before the run: Good-Turing assumes held-out tokens are an i.i.d. sample from the training distribution; splitting by DOCUMENT puts topic-specific words (burstiness) in held-out documents, so the unseen share is larger than i.i.d. predicts.
Prediction: with a random TOKEN split (same corpora) the prediction matches; with a DOCUMENT split it under-predicts. Also a split by document within the same token budget."""
import json, collections
import numpy as np
from pathlib import Path
from nltk.corpus import brown
HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(20261218)
out = {}
for cat in brown.categories():
    docs = [[w.lower() for w in brown.words(f) if w.isalpha()] for f in brown.fileids(categories=cat)]
    allt = [w for d in docs for w in d]; doc_pred = []; doc_obs = []; tok_pred = []; tok_obs = []
    for _ in range(20):
        # document split
        p = rng.permutation(len(docs)); k = max(1, int(round(.8 * len(docs)))); tr = [w for i in p[:k] for w in docs[i]]; te = [w for i in p[k:] for w in docs[i]]
        c = collections.Counter(tr); doc_pred.append(sum(1 for v in c.values() if v == 1) / len(tr)); doc_obs.append(sum(1 for w in te if w not in c) / len(te))
        # token split with the same fraction
        m = rng.random(len(allt)) < len(tr) / len(allt); tr2 = [w for w, f in zip(allt, m) if f]; te2 = [w for w, f in zip(allt, m) if not f]
        c2 = collections.Counter(tr2); tok_pred.append(sum(1 for v in c2.values() if v == 1) / len(tr2)); tok_obs.append(sum(1 for w in te2 if w not in c2) / len(te2))
    out[cat] = {'document_split': {'pred': round(float(np.mean(doc_pred)), 4), 'obs': round(float(np.mean(doc_obs)), 4)}, 'token_split': {'pred': round(float(np.mean(tok_pred)), 4), 'obs': round(float(np.mean(tok_obs)), 4)}}
ds = np.mean([v['document_split']['pred'] - v['document_split']['obs'] for v in out.values()]); ts = np.mean([v['token_split']['pred'] - v['token_split']['obs'] for v in out.values()])
out['_mean_signed_error_pred_minus_obs'] = {'document_split': float(ds), 'token_split': float(ts)}
(HERE / 'out_F5b_chase.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out['_mean_signed_error_pred_minus_obs'])); print({k: (v['document_split'], v['token_split']) for k, v in list(out.items())[:4]})
