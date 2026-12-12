#!/usr/bin/env python3
"""seven_census.py — walk the categorical partitions inside the installed language resources and report every size, flagging 7.
Looking for (A) the seven spider silks (Wernicke roles ANCHOR SPAN SCAFFOLD ELABORATE HOOK WRAP SHELL) and (B) the seven neuromodulator axes.
PRIME DIRECTIVE #5: counting until something equals 7 would put the target in the input; so EVERY partition enumerated is printed, and the
share equal to 7 is compared with the share any single size would have."""
import collections, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
from nltk.corpus import wordnet as wn, framenet as fn
rows = []   # (resource, partition, size)
def add(res, name, items): rows.append((res, name, len(set(items))))
# WordNet
add("WordNet", "parts of speech", [s.pos() for s in wn.all_synsets()])
for pos in "nvar": add("WordNet", f"lexicographer files ({pos})", [s.lexname() for s in wn.all_synsets(pos)])
add("WordNet", "lexicographer files (all)", [s.lexname() for s in wn.all_synsets()])
ptr = set()
for s in wn.all_synsets():
    for r in ("hypernyms","hyponyms","instance_hypernyms","instance_hyponyms","member_holonyms","member_meronyms","part_holonyms","part_meronyms","substance_holonyms","substance_meronyms","similar_tos","also_sees","attributes","entailments","causes","verb_groups","topic_domains","region_domains","usage_domains"):
        if getattr(s, r)(): ptr.add(r)
add("WordNet", "synset relation types with at least one pair (nltk)", ptr)
add("WordNet", "adjective satellite/head markers", [s.pos() for s in wn.all_synsets("a")] + [s.pos() for s in wn.all_synsets("s")])
add("WordNet", "verb frame strings", [f for s in wn.all_synsets("v") for l in s.lemmas() for f in l.frame_strings()])
# VerbNet (XML)
vn = Path.home()/"nltk_data/corpora/verbnet3"; roles, rest, cls = collections.Counter(), set(), 0
for f in vn.glob("*.xml"):
    cls += 1
    for e in ET.parse(f).iter():
        if e.tag == "THEMROLE": roles[e.get("type")] += 1
        if e.tag == "SELRESTR": rest.add(e.get("type"))
add("VerbNet", "top-level class files", range(cls)); add("VerbNet", "thematic role types", roles); add("VerbNet", "selectional restriction types", rest)
top = collections.Counter(re.sub(r"-.*", "", f.stem) for f in vn.glob("*.xml")); add("VerbNet", "class stems (before the first '-')", top)
# FrameNet
try:
    add("FrameNet", "frame relation types", [r.name for r in fn.frame_relation_types()])
    add("FrameNet", "frame element core types", [fe.coreType for f in fn.frames() for fe in f.FE.values()])
    add("FrameNet", "lexical unit POS", [lu.POS for lu in fn.lus()])
    add("FrameNet", "semantic types", [st.name for st in fn.semtypes()])
except Exception as e: print("FrameNet error", e)
# PropBank argument labels
try:
    from nltk.corpus import propbank
    labs = set()
    for inst in propbank.instances()[:20000]:
        for _ptr, a in inst.arguments: labs.add(re.sub(r"^(R|C)-", "", a).split("-")[0] if a.startswith(("ARG", "R-ARG", "C-ARG")) else a)
    add("PropBank", "argument labels in first 20,000 instances (R-/C- prefixes folded)", labs)
except Exception as e: print("PropBank:", str(e)[:80])
# tagsets
import nltk
try: add("NLTK", "Penn Treebank tags", nltk.data.load("help/tagsets/upenn_tagset.pickle").keys())
except Exception: pass
print("%-10s %-64s %6s" % ("resource", "partition", "size")); 
for r, n, k in rows: print("%-10s %-64s %6d %s" % (r, n[:64], k, "  <== 7" if k == 7 else ""))
sizes = [k for _, _, k in rows]; c = collections.Counter(sizes)
print("\n%d partitions enumerated; sizes equal to 7: %d; most common size %s; sizes between 3 and 12: %d" % (len(rows), c[7], c.most_common(3), sum(1 for k in sizes if 3 <= k <= 12)))
