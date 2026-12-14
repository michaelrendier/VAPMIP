"""constructors.py: tag every sentence with NLTK's averaged-perceptron tagger (Penn Treebank tags; an installed outside resource, not retrained) and map each tag to a coarse constructor class.
The tag -> class table and the closed AUX list are exactly those of PREREG_2_constructors.md. The content/function split is derived from the classes: there is no stop-word list."""
import pickle, re
from pathlib import Path
import nltk

HERE = Path(__file__).resolve().parent
CACHE = HERE / "tagcache"
TOKC = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")                      # same tokens as the lowercase TOK of round 1, case kept for the tagger
AUX = {"am", "is", "are", "was", "were", "be", "been", "being", "have", "has", "had", "having", "do", "does", "did", "doing", "done"}
CONTENT = {"NOUN", "PROPN", "VERB", "ADJ", "ADV", "NUM"}
TABLE = {"NN": "NOUN", "NNS": "NOUN", "NNP": "PROPN", "NNPS": "PROPN", "JJ": "ADJ", "JJR": "ADJ", "JJS": "ADJ", "RB": "ADV", "RBR": "ADV", "RBS": "ADV", "CD": "NUM",
         "DT": "DET", "PDT": "DET", "WDT": "DET", "IN": "ADP", "TO": "TO", "CC": "CONJ", "PRP": "PRON", "PRP$": "PRON", "WP": "PRON", "WP$": "PRON", "MD": "MODAL",
         "RP": "PART", "POS": "PART", "EX": "EX", "WRB": "WH", "UH": "INTJ", "FW": "X", "SYM": "X", "LS": "X"}


def coarse(word, tag):
    if tag.startswith("VB"):
        return "AUX" if word in AUX else "VERB"
    return TABLE.get(tag, "X")


def tag_text(text):
    sents = [TOKC.findall(s) for s in re.split(r"(?<=[.!?])\s+", text)]
    sents = [s for s in sents if len(s) >= 2]
    return [[(w.lower(), coarse(w.lower(), t)) for w, t in sent] for sent in nltk.pos_tag_sents(sents)]


def tag_corpus(name, texts):
    """Per text: a list of sentences, each a list of (word, class). Cached on disk (untracked) because tagging 2.5 M tokens takes minutes."""
    CACHE.mkdir(exist_ok=True)
    f = CACHE / (re.sub(r"\W+", "_", name) + f"_{len(texts)}.pkl")
    if f.exists():
        return pickle.loads(f.read_bytes())
    out = [tag_text(t) for t in texts]
    f.write_bytes(pickle.dumps(out))
    return out


def rep_sentences(tagged_text, rep):
    """rep: content_words | classes | content_classes | classes_o2 | classes_o3 (words use round 1's own sentences())."""
    out = []
    for sent in tagged_text:
        if rep.startswith("content"):
            sent = [(w, c) for w, c in sent if c in CONTENT]
        sym = [w if rep.endswith("words") else c for w, c in sent]
        if rep.startswith("classes_o"):                          # round 3: the state is the last k classes, so a transition is P(next class | previous k classes); every token kept
            k = int(rep[-1])
            sym = ["|".join(sym[i:i + k]) for i in range(len(sym) - k + 1)]
        if len(sym) >= 2:
            out.append(sym)
    return out
