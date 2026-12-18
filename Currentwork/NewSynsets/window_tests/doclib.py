"""doclib.py -- plain-text loaders for TEST F (Documents corpora, token caps as registered in PREREG_F.md)."""
import re, glob, os
from pathlib import Path
DOCS = Path.home() / 'Documents'
TOK = re.compile(r"[a-z]+")
CAP = 3_000_000
SOURCES = {'expository_SEP': str(DOCS / 'Collections/StanfordEncyclopedia/**/*.txt'),
           'narrative_eBooks': str(DOCS / 'Literature-Fiction/eBooks/**/*.txt'),
           'religious_SacredTexts': str(DOCS / 'Collections/SacredTexts/**/*.txt')}
def load_docs(name, cap=CAP):
    """-> list of (path, token list); files in sorted order until `cap` tokens; list/readme helper files skipped."""
    out = []; n = 0
    for f in sorted(glob.glob(SOURCES[name], recursive=True)):
        b = os.path.basename(f).lower()
        if 'list' in b or b.startswith('readme'): continue
        try: txt = open(f, encoding='utf-8', errors='ignore').read().lower()
        except Exception: continue
        t = TOK.findall(txt)
        if len(t) < 500: continue
        out.append((f, t)); n += len(t)
        if n >= cap: break
    return out
