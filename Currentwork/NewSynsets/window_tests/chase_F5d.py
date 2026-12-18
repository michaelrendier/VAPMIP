#!/usr/bin/env python3
"""chase_F5d.py -- POST-HOC replication of chase_F5c on the three Documents corpora (40 contiguous chunks each) and at other train fractions (0.5, 0.8) -- the document-level singleton mass vs token-level Good-Turing."""
import sys, json, collections
import numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); import doclib
rng = np.random.default_rng(20261218); out = {}
for name in doclib.SOURCES:
    toks = [t for _, tt in doclib.load_docs(name) for t in tt]; n = len(toks) // 40; docs = [toks[i * n:(i + 1) * n] for i in range(40)]
    for frac in (0.5, 0.8):
        gt = []; dg = []; ob = []
        for _ in range(20):
            p = rng.permutation(40); k = int(frac * 40); trd = [docs[i] for i in p[:k]]; te = [w for i in p[k:] for w in docs[i]]
            c = collections.Counter(w for d in trd for w in d); N = sum(c.values()); df = collections.Counter(w for d in trd for w in set(d))
            gt.append(sum(1 for v in c.values() if v == 1) / N); dg.append(sum(c[w] for w, m in df.items() if m == 1) / N); ob.append(sum(1 for w in te if w not in c) / len(te))
        out[f'{name}@{frac}'] = {'token_GT': round(float(np.mean(gt)), 4), 'doc_singleton': round(float(np.mean(dg)), 4), 'observed': round(float(np.mean(ob)), 4)}
(HERE / 'out_F5d_chase.json').write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
