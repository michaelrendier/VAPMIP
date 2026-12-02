"""edge_reader.py — DEFINED edges from a sentence: only what the sentence itself states in a fixed frame.
Each edge: pattern id, x (the head word described), rel (one of the 19 WordNet relations), y (head word of the other end), evidence (the sentence).
No distributional guessing here (that stays in the English field).  Patterns are rules, not trained; the list is the definition.
  P1  X is a kind/type/sort/form/species of Y          -> X hypernyms Y
  P2  A/The X is a/an Y            (sentence-initial)  -> X hypernyms Y
  P3  Y such as / including X1, X2 and X3              -> Xi hypernyms Y
  P4  Name, a/an/the Y             (capitalised appositive) -> Name instance_hypernyms Y
  P5  X is a part of Y / X is part of Y                -> X part_holonyms Y
  P6  X is a member of Y                               -> X member_holonyms Y
  P7  X is made of / made from / composed of Y         -> X substance_meronyms Y
"""
import re
STOP_X = set("he she it they we you i this that these those there who which what one his her their its our my your "
             "something someone anything everything nothing".split())
DET = set("a an the this that these those his her their its our my your some any each every no".split())
CUT = set("that which who whom whose where when while in on at for to from by with of and or but as than because if although whereas".split())
DISCOURSE = set("however thus therefore moreover hence then now so yes no well first second third finally indeed also again instead perhaps here there still but and or if when while although since because for in on at as with without after before during according".split())
PREP = set("for to from by with of in on at as like than after before during about against between among according".split())
W = r"[A-Za-z][A-Za-z'-]*"

def _head_right(s):
    """head of the noun phrase that starts s: words up to the first cut word, last one."""
    out = []
    for w in re.findall(W, s):
        if w.lower() in CUT: break
        out.append(w)
        if len(out) == 3: break
    return out[-1] if out else None

def _head_left(s):
    """head of the noun phrase that ends s (the words right before the verb)."""
    ws = re.findall(W, s)
    out = []
    for w in reversed(ws):
        if w.lower() in CUT or w.lower() in ("is", "are", "was", "were"): break
        out.append(w)
        if w.lower() in DET or len(out) == 3: break
    out = [w for w in reversed(out) if w.lower() not in DET]
    return out[-1] if out else None

P1 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a|an|the|one) (?:\w+ )?(?:kind|type|sort|form|class|species|variety|branch) of (?P<y>.+)", re.I)
P2 = re.compile(rf"^(?P<x>(?:(?:A|An|The) {W}(?: {W})?|[A-Z]{W}(?: [A-Z]{W})?)) (?:is|are) (?:a|an) (?P<y>.+)")
P3 = re.compile(rf"(?P<y>(?:{W} ){{0,2}}{W}),? such as (?P<xs>[^.;()]+)")
P4 = re.compile(rf"(?P<pre>(?:^|[^A-Za-z-] ?)(?:{W} )?)(?P<x>[A-Z]{W}(?: [A-Z]{W})?), (?P<y>(?:a|an|the) (?:{W} ){{0,2}}{W})(?:,|\.|;)")
P5 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a )?part of (?P<y>.+)", re.I)
P6 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a )?member of (?P<y>.+)", re.I)
P7 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are) (?:made of|made from|composed of) (?P<y>.+)", re.I)

def read(sentence, is_common=None):
    """is_common(word)->bool: a capitalised word that is an ordinary word (WordNet common lemma) is not taken as a name."""
    out = []
    def add(pat, x, rel, y):
        if not x or not y or x.lower() in STOP_X or y.lower() in STOP_X or x.lower() == y.lower(): return
        if len(x) < 3 or len(y) < 3: return
        out.append({"pattern": pat, "x": x, "rel": rel, "y": y, "evidence": sentence[:300]})
    for pat, rx, rel in (("P1", P1, "hypernyms"), ("P5", P5, "part_holonyms"), ("P6", P6, "member_holonyms"), ("P7", P7, "substance_meronyms")):
        m = rx.search(sentence)
        if m: add(pat, _head_left(m.group("x")), rel, _head_right(m.group("y")))
    m = P2.search(sentence)
    if m and not P1.search(sentence): add("P2", _head_left(m.group("x")), "hypernyms", _head_right(m.group("y")))
    m = P3.search(sentence)
    if m:
        y = _head_left(m.group("y"))
        for part in re.split(r",\s*(?:and |or )?|\s+(?:and|or)\s+", m.group("xs").replace("\"", "").replace("\u201c", "").replace("\u201d", "")):
            ws = re.findall(W, part.strip())
            if not ws or len(ws) > 2 or ws[0].lower() in CUT or ws[0].lower() in ("etc", "others", "so"): break    # the list ends here
            add("P3", ws[-1], "hypernyms", y)
    m = P4.search(sentence)
    if m:
        pre = m.group("pre").strip().lower(); x = m.group("x").split()[-1]
        if pre not in PREP and x.lower() not in DISCOURSE and not (is_common and is_common(x)):
            add("P4", x, "instance_hypernyms", _head_right(re.sub(r"^(?:a|an|the) ", "", m.group("y"))))
    return out[-1] if out else None

def _head_left(s):
    """head of the noun phrase that ends s (the words right before the verb)."""
    ws = re.findall(W, s)
    out = []
    for w in reversed(ws):
        if w.lower() in CUT or w.lower() in ("is", "are", "was", "were"): break
        out.append(w)
        if w.lower() in DET or len(out) == 3: break
    out = [w for w in reversed(out) if w.lower() not in DET]
    return out[-1] if out else None

P1 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a|an|the|one) (?:\w+ )?(?:kind|type|sort|form|class|species|variety|branch) of (?P<y>.+)", re.I)
P2 = re.compile(rf"^(?P<x>(?:(?:A|An|The) {W}(?: {W})?|[A-Z]{W}(?: [A-Z]{W})?)) (?:is|are) (?:a|an) (?P<y>.+)")
P3 = re.compile(rf"(?P<y>(?:{W} ){{0,2}}{W}),? such as (?P<xs>[^.;()]+)")
P4 = re.compile(rf"(?P<pre>(?:^|[^A-Za-z-] ?)(?:{W} )?)(?P<x>[A-Z]{W}(?: [A-Z]{W})?), (?P<y>(?:a|an|the) (?:{W} ){{0,2}}{W})(?:,|\.|;)")
P5 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a )?part of (?P<y>.+)", re.I)
P6 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are|was|were) (?:a )?member of (?P<y>.+)", re.I)
P7 = re.compile(rf"(?P<x>(?:{W} ){{0,3}}{W}) (?:is|are) (?:made of|made from|composed of) (?P<y>.+)", re.I)

def read(sentence, is_common=None):
    """is_common(word)->bool: a capitalised word that is an ordinary word (WordNet common lemma) is not taken as a name."""
    out = []
    def add(pat, x, rel, y):
        if not x or not y or x.lower() in STOP_X or y.lower() in STOP_X or x.lower() == y.lower(): return
        if len(x) < 3 or len(y) < 3: return
        out.append({"pattern": pat, "x": x, "rel": rel, "y": y, "evidence": sentence[:300]})
    for pat, rx, rel in (("P1", P1, "hypernyms"), ("P5", P5, "part_holonyms"), ("P6", P6, "member_holonyms"), ("P7", P7, "substance_meronyms")):
        m = rx.search(sentence)
        if m: add(pat, _head_left(m.group("x")), rel, _head_right(m.group("y")))
    m = P2.search(sentence)
    if m and not P1.search(sentence): add("P2", _head_left(m.group("x")), "hypernyms", _head_right(m.group("y")))
    m = P3.search(sentence)
    if m:
        y = _head_left(m.group("y"))
        for part in re.split(r",|\band\b|\bor\b", m.group("xs")):
            part = part.strip()
            if part:
                ws = re.findall(W, part)
                if 0 < len(ws) <= 2 and ws[0].lower() not in CUT: add("P3", ws[-1], "hypernyms", y)
    m = P4.search(sentence)
    if m:
        xs = m.group("x").split()
        if xs[-1].lower() not in DISCOURSE and not (is_common and is_common(xs[-1])):
            add("P4", xs[-1], "instance_hypernyms", _head_right(m.group("y")))
    return out
