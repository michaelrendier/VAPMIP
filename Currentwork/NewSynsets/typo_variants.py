#!/usr/bin/env python3
"""typo_variants.py — what a word that is not in the vocabulary can be: a typo, a variant, or genuinely new.

ORDER (Cody, 2026-12-01): 1. typo, keyboard-dependent (each key knows its neighbours on the US QWERTY keyboard)
                          2. variant (inflection, spelling, hyphen/space, contraction, case)
                          3. only then: a candidate for a new synset (needs a defined edge: edge_reader; "non-standard usage" query is LATER).
Dictionary = WordNet single-word lemmas (what WordNet.bin holds).

Keyboard geometry (US QWERTY, ISO staggers): row offsets 0 (digits), 0.5 (qwerty), 0.75 (asdf), 1.25 (zxcv) key-pitches.
Neighbour = key centre within NEIGHBOUR_PITCH of the pressed key.  NEIGHBOUR_PITCH = 1.5 is ASSIGNED: a geometric definition (it admits the
six physically adjacent keys and excludes the next ring: for R it gives 4 5 e t d f and not g).  Test K1 checks that against Cody's own list.
"""
import math, re, sys
from pathlib import Path
ROWS = [("1234567890-=", 0.0), ("qwertyuiop", 0.5), ("asdfghjkl", 0.75), ("zxcvbnm", 1.25)]
POS = {ch: (x + off, y) for y, (row, off) in enumerate(ROWS) for x, ch in enumerate(row)}
NEIGHBOUR_PITCH = 1.5
NB = {c: sorted(d for d in POS if d != c and math.dist(POS[c], POS[d]) <= NEIGHBOUR_PITCH) for c in POS}
LET = "abcdefghijklmnopqrstuvwxyz"

class Vocabulary:
    def __init__(self):
        from nltk.corpus import wordnet as wn
        self.wn = wn
        self.words = {l.lower() for l in wn.all_lemma_names() if re.fullmatch(r"[a-z]+", l.lower())}
        # WordNet holds no closed-class words (the, with, and ...): without them every 'the' looks like a typo.  Found by the pilot 2026-12-01.
        from nltk.corpus import stopwords
        self.func = {w for w in stopwords.words("english") if re.fullmatch(r"[a-z]+", w)} | set(
            "i you he she it we they me him her us them my your his its our their mine yours hers ours theirs myself yourself himself herself itself "
            "ourselves themselves who whom whose which what that this these those am is are was were be been being have has had having do does did "
            "doing will would shall should can could may might must ought a an the and but or nor so yet for of in on at by to from with without within "
            "into onto upon over under about above below between among through during before after since until while although though because if unless "
            "whether than then there here where when why how not no yes all any each every some such only very too also just even still already "
            "ever never always often again once towards toward beyond against around across along behind beside besides near off out up down per via "
            "one two three four five six seven eight nine ten first second third".split())
        self.words |= self.func
    def __contains__(self, w): return w in self.words
    def known(self, w):
        """known = a lemma, or an inflection WordNet's morphy resolves to a lemma."""
        if w in self.words: return True
        return any(self.wn.morphy(w, p) in self.words for p in "nvar" if self.wn.morphy(w, p))

def keyboard_candidates(w, V):
    """edits that a hand makes: K substitution by a NEIGHBOUR key; X extra key (a neighbour of an adjacent key, or the same key twice);
    M missing key; T two keys swapped.  Returned per class, in that priority order."""
    out = {"K": set(), "X": set(), "M": set(), "T": set()}
    for i, c in enumerate(w):
        for n in NB.get(c, []):
            if n.isalpha() and (w[:i] + n + w[i + 1:]) in V.words: out["K"].add(w[:i] + n + w[i + 1:])
        if i and w[i] == w[i - 1] and (w[:i] + w[i + 1:]) in V.words: out["X"].add(w[:i] + w[i + 1:])   # doubled key
        if (w[:i] + w[i + 1:]) in V.words: out["X"].add(w[:i] + w[i + 1:])                              # any single extra key
        if i < len(w) - 1 and (w[:i] + w[i + 1] + w[i] + w[i + 2:]) in V.words: out["T"].add(w[:i] + w[i + 1] + w[i] + w[i + 2:])
    for i in range(len(w) + 1):
        for ch in LET:
            if (w[:i] + ch + w[i:]) in V.words: out["M"].add(w[:i] + ch + w[i:])
    out["X"].discard(w); return {k: sorted(v) for k, v in out.items() if v}

UK_US = [("our", "or"), ("ise", "ize"), ("yse", "yze"), ("isation", "ization"), ("re", "er"), ("ogue", "og"), ("lled", "led"), ("lling", "ling"), ("ae", "e")]
def variant(w, V):
    """(kind, target) or None.  Kinds: inflection, spelling (UK/US), hyphen (parts known or joined known), contraction, case."""
    if "'" in w or "’" in w:
        b = re.split(r"['’]", w)[0]
        if b in V.words or V.known(b): return ("contraction/possessive", b)
    if "-" in w:
        parts = [p for p in w.split("-") if p]
        if "".join(parts) in V.words: return ("hyphen-joined", "".join(parts))
        if parts and all(V.known(p) for p in parts): return ("hyphen-compound-of-known", "_".join(parts))
        if len(parts) == 2 and parts[0] in ("non", "anti", "pre", "post", "re", "un", "co", "semi", "multi", "inter", "sub") and V.known(parts[1]): return ("prefix-hyphen", parts[0] + "+" + parts[1])
    for a, b in UK_US:
        for x, y in ((a, b), (b, a)):
            if w.endswith(x) and (w[:-len(x)] + y) in V.words: return ("spelling-UK/US", w[:-len(x)] + y)
    if V.known(w): return ("inflection", w)
    return None

CONTR = {"n't": "", "'s": "", "’s": "", "'m": "", "'ll": "", "'ve": "", "'d": "", "'re": ""}
CONTR_IRREG = {"can't": "can", "won't": "will", "shan't": "shall", "ain't": "be", "i'm": "i", "let's": "let"}
def contraction_base(w):
    w = w.replace("’", "'")
    if w in CONTR_IRREG: return CONTR_IRREG[w]
    for suf in CONTR:
        if w.endswith(suf) and len(w) > len(suf): return w[:-len(suf)]
    return None

def classify(w, V, count=None, counts=None, capitalised=False, docs=None):
    """count/counts: this word's frequency and the frequency table of the same text.  A typo is rarer than the word it was meant to be:
    a candidate is accepted only if it is more frequent in the same text than the token (evidence from the text, no threshold).
    docs: number of documents the token occurs in.  A slip of the hand is random per instance, so it lives in ONE document; a token spread over two or
    more documents is a word the writers use (archaic, dialect, foreign, abbreviation), recorded as 'recurrent-unknown', never corrected.
    capitalised=True: the token was capitalised mid-sentence in the text -> a name, never given typo treatment."""
    w = w.lower()
    if V.known(w): return {"word": w, "class": "known"}
    cb = contraction_base(w) if re.search(r"['’]", w) else None
    if cb is not None and (cb in V.words or V.known(cb)): return {"word": w, "class": "variant", "kind": "contraction/possessive", "target": cb}
    if capitalised: return {"word": w, "class": "name?"}
    recurrent = docs is not None and docs >= 2
    if re.search(r"[-'’]", w):                       # a hyphen/apostrophe is structure, not a slip of the hand: variant first
        v = variant(w, V)
        return {"word": w, "class": "variant", "kind": v[0], "target": v[1]} if v else {"word": w, "class": "unplaced"}
    kc = keyboard_candidates(w, V)
    if counts is not None and count is not None:                      # evidence rule
        kc = {k: [c for c in v if counts.get(c, 0) > count] for k, v in kc.items()}; kc = {k: v for k, v in kc.items() if v}
    if recurrent and kc: return {"word": w, "class": "recurrent-unknown", "would_be": kc}
    for k in ("K", "X", "M", "T"):
        if k in kc:
            return {"word": w, "class": "typo-" + k, "candidates": kc[k], "decision": "accept" if len(kc[k]) == 1 else "ambiguous", "all": kc}
    v = variant(w, V)
    if v: return {"word": w, "class": "variant", "kind": v[0], "target": v[1]}
    return {"word": w, "class": "unplaced"}        # proper name / coinage / fragment: only a defined edge can make it a synset

if __name__ == "__main__":
    V = Vocabulary()
    for w in sys.argv[1:]: print(classify(w, V))
