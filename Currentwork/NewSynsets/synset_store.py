#!/usr/bin/env python3
"""synset_store.py — WordNet.bin: the WordNet synsets, held so they can be ADDED to and UPDATED.

Scope: this file is only about synsets.  It does not touch PtolC/monad3_c.bin (that is read-only here);
the later step that writes the rows into a copy of monad3_c.bin is live_vocabulary.bin_rows/repack_monad3c.

What is stored (one record per synset, fixed size, numpy structured array):
    kind     0 = WordNet 3.0 synset, 1 = synset created here
    pos      n v a r s
    base[19] the 19 raw relation counts exactly as WordNet gives them (wordnet_boxkite.RELATION_METHODS order)
             -- never changed after build.  For a created synset it is all zero.
    delta[19]  counts learned from text (signed; edges are added in the journal, counted here)
    n_narr, n_diss   how many times the synset was credited by a text of each register (COUNTS, no weights)
    grade_sum, grade_n  sum / count of the reading grade (Flesch-Kincaid, cited formula) of the sentences credited
Effective count = base + delta; vec19 = compress_count(effective) -- the SAME function the paper uses.
So a synset with no learned edges reproduces wordnet_boxkite.context_vector exactly (test T1).

Truth lives in the JOURNAL (WordNet.journal.jsonl, append-only).  The .bin is a snapshot that replay()
rebuilds byte-for-byte from WordNet + journal (test T6).  Nothing is deleted; a wrong edge is answered by a
later 'retract' event, and both stay.
Events: new_synset, edge, retract, seen, alias, note.   Every edge carries its pattern id and evidence sentence.
Reciprocals (hypernym<->hyponym ...) are counted on the other end, as WordNet does; relations with no
inverse among the 19 (entailments, causes, *_domains) are counted on the source only.
Run tests:  VAPMIP/.venv/bin/python -m pytest tests -q   (from Currentwork/NewSynsets)
"""
from __future__ import annotations
import json, math, os, struct, sys, zlib
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))                      # VAPMIP root
import wordnet_boxkite as wb                                  # noqa: E402

REL = list(wb.RELATION_METHODS)                               # the 19, fixed
NREL = len(REL)
RIDX = {r: i for i, r in enumerate(REL)}
RECIP = {'hypernyms': 'hyponyms', 'hyponyms': 'hypernyms',
         'instance_hypernyms': 'instance_hyponyms', 'instance_hyponyms': 'instance_hypernyms',
         'member_holonyms': 'member_meronyms', 'member_meronyms': 'member_holonyms',
         'substance_holonyms': 'substance_meronyms', 'substance_meronyms': 'substance_holonyms',
         'part_holonyms': 'part_meronyms', 'part_meronyms': 'part_holonyms',
         'attributes': 'attributes', 'also_sees': 'also_sees', 'verb_groups': 'verb_groups',
         'similar_tos': 'similar_tos'}
POS = 'nvasr'
MAGIC = b'NSYNWN01'
DT = np.dtype([('kind', 'u1'), ('pos', 'u1'), ('offset', '<u4'),
               ('base', '<u2', (NREL,)), ('delta', '<i2', (NREL,)),
               ('n_narr', '<u4'), ('n_diss', '<u4'), ('grade_sum', '<f4'), ('grade_n', '<u4')])
REGISTERS = ('narrative', 'dissertation')


class SynsetStore:
    def __init__(self):
        self.rec = np.zeros(0, DT)
        self.names: list[str] = []
        self.lemmas: dict[str, list[int]] = {}      # lemma (lower) -> synset ids
        self.gloss: dict[int, str] = {}             # created synsets only
        self.aliases: dict[str, dict] = {}          # variant -> {to, kind, evidence}
        self.edges: dict[str, dict] = {}            # 'src|rel|dst' -> {support, retracted}   (learned edges only)
        self.usage: dict[str, list] = {}            # word -> [n_narr, n_diss, grade_sum_narr, grade_sum_diss]  (counts and sums only; no weights stored)
        self.journal: Path | None = None
        self._byname: dict[str, int] = {}
        self._nltk = None

    # ---- build / io ---------------------------------------------------------------------------
    @classmethod
    def from_wordnet(cls, journal=None):
        from nltk.corpus import wordnet as wn
        s = cls(); s._nltk = wn
        syns = sorted(wn.all_synsets(), key=lambda x: x.name())
        s.rec = np.zeros(len(syns), DT)
        for i, y in enumerate(syns):
            s.names.append(y.name()); s._byname[y.name()] = i
            s.rec['pos'][i] = POS.index(y.pos()); s.rec['offset'][i] = y.offset()
            for j, m in enumerate(REL):
                try: s.rec['base'][i, j] = len(getattr(y, m)())
                except Exception: pass
            for l in y.lemma_names():
                s.lemmas.setdefault(l.lower(), []).append(i)
        s.journal = Path(journal) if journal else None
        return s

    def save(self, path):
        path = Path(path)
        blob = zlib.compress(json.dumps({'names': self.names, 'lemmas': self.lemmas,
                                         'gloss': {str(k): v for k, v in self.gloss.items()},
                                         'aliases': self.aliases, 'edges': self.edges, 'usage': self.usage},
                                        sort_keys=True, separators=(',', ':')).encode(), 9)
        body = self.rec.tobytes()
        hdr = MAGIC + struct.pack('<IIQQ', 1, len(self.rec), len(body), len(blob))
        tmp = path.with_suffix(path.suffix + '.tmp')
        tmp.write_bytes(hdr + body + blob); os.replace(tmp, path)

    @classmethod
    def load(cls, path, journal=None):
        b = Path(path).read_bytes()
        assert b[:8] == MAGIC, 'not a WordNet.bin'
        ver, n, lb, lblob = struct.unpack('<IIQQ', b[8:32])
        s = cls(); s.rec = np.frombuffer(b[32:32 + lb], DT).copy()
        j = json.loads(zlib.decompress(b[32 + lb:32 + lb + lblob]))
        s.names = j['names']; s.lemmas = j['lemmas']; s.gloss = {int(k): v for k, v in j['gloss'].items()}
        s.aliases = j['aliases']; s.edges = j['edges']; s.usage = j.get('usage', {})
        s._byname = {n_: i for i, n_ in enumerate(s.names)}
        s.journal = Path(journal) if journal else None
        return s

    # ---- reading ------------------------------------------------------------------------------
    def counts(self, i):  return self.rec['base'][i].astype(int) + self.rec['delta'][i].astype(int)
    def vec19(self, i):   return [wb.compress_count(int(c)) for c in self.counts(i)]
    def gamma(self, i):   return wb.gamma_radial(self.vec19(i))
    def ids(self, word):  return list(self.lemmas.get(word.lower(), []))
    def id_of(self, name): return self._byname[name]
    def grade(self, i):
        n = int(self.rec['grade_n'][i]); return float(self.rec['grade_sum'][i]) / n if n else None
    def n_new(self):      return int((self.rec['kind'] == 1).sum())

    # ---- writing (every write is journalled first) --------------------------------------------
    def _log(self, ev):
        if self.journal:
            with open(self.journal, 'a', encoding='utf-8') as f: f.write(json.dumps(ev, sort_keys=True) + '\n')

    def new_synset(self, lemma, pos, gloss='', evidence=None, _log=True):
        lemma = lemma.lower()
        k = sum(1 for x in self.lemmas.get(lemma, []) if self.rec['kind'][x] == 1 and POS[self.rec['pos'][x]] == pos) + 1
        name = f'new:{lemma}.{pos}.{k:02d}'
        if name in self._byname: return self._byname[name]
        if _log: self._log({'ev': 'new_synset', 'name': name, 'lemma': lemma, 'pos': pos, 'gloss': gloss, 'evidence': evidence})
        i = len(self.rec)
        r = np.zeros(1, DT); r['kind'] = 1; r['pos'] = POS.index(pos)
        self.rec = np.concatenate([self.rec, r]); self.names.append(name); self._byname[name] = i
        self.lemmas.setdefault(lemma, []).append(i)
        if gloss: self.gloss[i] = gloss
        return i

    def _wn_has(self, src, rel, dst):
        """is (src rel dst) already in WordNet itself? (so it is not counted twice)"""
        if self.rec['kind'][src] != 0 or self.rec['kind'][dst] != 0: return False
        if self._nltk is None:
            from nltk.corpus import wordnet as wn; self._nltk = wn
        a = self._nltk.synset(self.names[src]); b = self._nltk.synset(self.names[dst])
        try: return b in getattr(a, rel)()
        except Exception: return False

    def add_edge(self, src, rel, dst, pattern, evidence, source='', _log=True):
        """Count the edge on src (and its reciprocal on dst).  Returns 'counted' | 'support' | 'in-wordnet'."""
        assert rel in RIDX, rel
        key = f'{self.names[src]}|{rel}|{self.names[dst]}'
        if key in self.edges and not self.edges[key].get('retracted'):
            self.edges[key]['support'] += 1
            if _log: self._log({'ev': 'edge', 'src': self.names[src], 'rel': rel, 'dst': self.names[dst], 'pattern': pattern,
                               'evidence': evidence, 'source': source, 'result': 'support'})
            return 'support'
        if self._wn_has(src, rel, dst):
            if _log: self._log({'ev': 'edge', 'src': self.names[src], 'rel': rel, 'dst': self.names[dst], 'pattern': pattern,
                               'evidence': evidence, 'source': source, 'result': 'in-wordnet'})
            return 'in-wordnet'
        self.edges[key] = {'support': 1, 'retracted': False, 'pattern': pattern}
        self._bump(src, rel, dst, +1)
        if _log: self._log({'ev': 'edge', 'src': self.names[src], 'rel': rel, 'dst': self.names[dst], 'pattern': pattern,
                           'evidence': evidence, 'source': source, 'result': 'counted'})
        return 'counted'

    def retract(self, src, rel, dst, why, _log=True):
        key = f'{self.names[src]}|{rel}|{self.names[dst]}'
        if key in self.edges and not self.edges[key]['retracted']:
            self.edges[key]['retracted'] = True; self._bump(src, rel, dst, -1)
            if _log: self._log({'ev': 'retract', 'src': self.names[src], 'rel': rel, 'dst': self.names[dst], 'why': why})
            return True
        return False

    def _bump(self, src, rel, dst, d):
        self.rec['delta'][src, RIDX[rel]] += d
        if rel in RECIP: self.rec['delta'][dst, RIDX[RECIP[rel]]] += d

    def seen(self, i, register, grade=None, _log=True):
        assert register in REGISTERS
        if _log: self._log({'ev': 'seen', 'name': self.names[i], 'register': register, 'grade': grade})
        self.rec['n_narr' if register == 'narrative' else 'n_diss'][i] += 1
        if grade is not None: self.rec['grade_sum'][i] += grade; self.rec['grade_n'][i] += 1

    def observe_words(self, register, doc, counts, grade_sums, _log=True):
        """one document's words: counts[word] occurrences and grade_sums[word] = sum of the FK grade of the sentences they occurred in."""
        assert register in REGISTERS
        if _log: self._log({'ev': 'usage_batch', 'register': register, 'doc': doc, 'counts': counts, 'grade_sums': {k: round(v, 4) for k, v in grade_sums.items()}})
        a = 0 if register == 'narrative' else 1
        for w, n in counts.items():
            u = self.usage.setdefault(w, [0, 0, 0.0, 0.0]); u[a] += n; u[2 + a] = round(u[2 + a] + round(grade_sums[w], 4), 4)

    def word_grade(self, word, register):
        u = self.usage.get(word.lower()); a = 0 if register == 'narrative' else 1
        return (u[2 + a] / u[a]) if u and u[a] else None

    def alias(self, variant, to_lemma, kind, evidence='', _log=True):
        variant = variant.lower()
        if variant in self.aliases: return False
        if _log: self._log({'ev': 'alias', 'variant': variant, 'to': to_lemma, 'kind': kind, 'evidence': evidence})
        self.aliases[variant] = {'to': to_lemma, 'kind': kind, 'evidence': evidence}; return True

    def replay(self, journal):
        """apply a journal to this store without re-logging.  Used by test T6 and for recovery."""
        for ln in Path(journal).read_text(encoding='utf-8').splitlines():
            e = json.loads(ln); k = e['ev']
            if k == 'new_synset': self.new_synset(e['lemma'], e['pos'], e.get('gloss', ''), e.get('evidence'), _log=False)
            elif k == 'edge':
                if e['result'] in ('counted', 'support'):
                    self.add_edge(self._byname[e['src']], e['rel'], self._byname[e['dst']], e['pattern'], e['evidence'], e.get('source', ''), _log=False)
            elif k == 'retract': self.retract(self._byname[e['src']], e['rel'], self._byname[e['dst']], e['why'], _log=False)
            elif k == 'seen': self.seen(self._byname[e['name']], e['register'], e.get('grade'), _log=False)
            elif k == 'usage_batch': self.observe_words(e['register'], e['doc'], e['counts'], e['grade_sums'], _log=False)
            elif k == 'alias': self.alias(e['variant'], e['to'], e['kind'], e.get('evidence', ''), _log=False)


if __name__ == '__main__':
    out = HERE / 'WordNet.bin'
    s = SynsetStore.from_wordnet(journal=HERE / 'WordNet.journal.jsonl'); s.save(out)
    print('wrote', out, len(s.rec), 'synsets', out.stat().st_size, 'bytes')
