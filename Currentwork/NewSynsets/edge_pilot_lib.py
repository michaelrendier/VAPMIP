import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
import textkit as tk, edge_reader as er
from nltk.corpus import wordnet as wn
def is_common(w):
    return any(l.name().lower() == w.lower() for s in wn.synsets(w.lower()) if not s.instance_hypernyms() for l in s.lemmas())
def edges(reg):
    out = []
    for f in sorted((HERE / "samples" / reg).glob("*.txt")):
        for s in tk.sentences(f.read_text(encoding="utf-8", errors="replace")):
            for e in er.read(s, is_common): e["file"] = f.name; out.append(e)
    return out
