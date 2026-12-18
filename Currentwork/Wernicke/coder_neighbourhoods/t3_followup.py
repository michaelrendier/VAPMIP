#!/usr/bin/env python3
"""T3 control added AFTER seeing T3 (not pre-registered): order by tag only, random inside the tag. If the
context / lexfile orders only work because they group by tag, this control matches them."""
import json
from pathlib import Path
src = (Path(__file__).parent / 'coder_tests.py').read_text()
cut = lambda a, b: src[src.index(a):src.index(b)]
g = {'__file__': str(Path(__file__).parent / 'coder_tests.py')}
exec(src[:src.index('# ── T1 ─')], g)
exec("WNPOS = {'NOUN': 'n', 'VERB': 'v', 'ADJ': 'a'}\n" + cut('def ans_tables', 'vecs = [tuple'), g)
t3 = cut('# ── orderings', '# ── T4 ─')
for name in ('tag_random', 'tag_alphabetical'):
    key = {'tag_random': 'lambda i: (tag_of[i], r[i])', 'tag_alphabetical': 'lambda i: (tag_of[i], words[i][0])'}[name]
    block = t3[:t3.index('orders = {')] + f"r = rng.permutation(V)\norders = {{'{name}': sorted(range(V), key={key})}}\n" + t3[t3.index('# ── T3 ─'):]
    g['rng'] = __import__('numpy').random.default_rng(20261217)
    exec(block, g)
    (Path(__file__).parent / f't3_followup_{name}.json').write_text(json.dumps(g['OUT']['T3'], indent=1))
