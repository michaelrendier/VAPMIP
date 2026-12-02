"""textkit.py — the small, defined text helpers the NewSynsets experiments share.  No training, no fitted numbers.

grade(): Flesch-Kincaid grade level = 0.39*(words/sentence) + 11.8*(syllables/word) - 15.59
         (Kincaid, Fishburne, Rogers, Chissom 1975, Naval Technical Training Command RBR 8-75).  CITED constants.
syllables(): count of vowel groups (aeiouy), minus a silent final 'e', minimum 1.  A rule, stated here, not tuned.
"""
import re
_TOK = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")
_SENT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[\"'(\[]?[A-Z0-9])")
_ABBR = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|St|Prof|Fig|vs|etc|e\.g|i\.e|cf|al|No|Vol|pp|ch|sec)\.$")

def clean(text):
    """minimum cleaning before reading: drop markup/formatting runs, keep words (the full sanitiser is Wernicke/sanitize)."""
    text = re.sub(r"[=_*#~|<>\[\]{}\\]{2,}", " ", text)
    text = re.sub(r"\s*\n\s*\n\s*", "\n\n", text)
    return text

def sentences(text):
    out = []
    for para in re.split(r"\n\s*\n", clean(text)):
        para = re.sub(r"\s+", " ", para).strip()
        if not para: continue
        buf = ""
        for piece in _SENT.split(para):
            buf = (buf + " " + piece).strip() if buf else piece
            if _ABBR.search(buf): continue
            out.append(buf); buf = ""
        if buf: out.append(buf)
    return [s for s in out if len(s) > 3]

def tokens(sentence):
    return [m.group(0) for m in _TOK.finditer(sentence)]

def syllables(word):
    w = word.lower(); n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1: n -= 1
    return max(1, n)

def grade(words):
    """FK grade of one sentence given its word list (a single sentence: words/sentence = len(words))."""
    if not words: return None
    return 0.39 * len(words) + 11.8 * sum(syllables(w) for w in words) / len(words) - 15.59
