#!/usr/bin/env python3
"""skeleton_tree.py -- the tree of next symbols, held in one Python object (2026-12-15; see PREREG.md).

Constructor words (the window's closed classes) are their own symbols; open-class words are their part of speech.  The object counts, additively, which symbol follows which
two symbols, per topic frame, and which word follows which word in an open slot, per topic frame.  From any prefix it can expand the tree of what could come next.  Counting is
order independent (like ``vocab_store``); the object saves to and loads from JSON and two objects can be merged.

No tuned parameter: probabilities use Witten-Bell back-off.  Nothing here claims that a continuation is valid English; it states how often things followed things in the
text that was ingested.

    t = SkeletonTree()
    t.observe([('the', 'DET'), ('priest', 'NOUN'), ('read', 'VERB')], topic='religion')
    t.expand(['<S>', 'the'], depth=2, topic='religion')
"""
from __future__ import annotations

import collections
import json
import math
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Tuple

START, END = '<S>', '</S>'
OPEN = ('NOUN', 'VERB', 'ADJ', 'ADV')


def default_closed() -> set:
    """The window's own closed-class inventory (``sedenion_window.CLOSED``); a small built-in copy if that module is not importable."""
    try:
        import sedenion_window as SW
        return set(SW.CLOSED)
    except Exception:
        return set("a an the this that these those my your his her its our their some any each every no of in on at for with by from about into through over under between among "
                   "against during before after above below up down out off near to toward upon within without and or but nor yet so is are was were be been am has have had will "
                   "would can could may might shall should do does did i you he she it we they me him us them who which what".split())


def symbol_of(word: str, tag: str, closed: set) -> str:
    """A closed-class word is its own symbol; an open-class word is its part of speech; anything else is X."""
    w = word.lower()
    if w in closed:
        return w
    return tag if tag in ('NOUN', 'VERB', 'ADJ', 'ADV', 'NUM') else 'X'


class SkeletonTree:
    """Counts of next symbols per (state, topic) and of next words per (slot, previous word, topic); expansion of the tree of continuations."""

    def __init__(self, order: int = 2, closed: Optional[set] = None, state_map: Optional[Callable[[str], str]] = None):
        """
        :param order: how many previous symbols form the state (0, 1 or 2)
        :param closed: the closed-class words (default: the window's inventory)
        :param state_map: optional function applied to each state symbol (a baseline can forget WHICH constructor word it saw)
        """
        self.order = order
        self.closed = set(closed) if closed is not None else default_closed()
        self.state_map = state_map or (lambda s: s)
        self.sym: Dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)    # (k, state, topic) -> Counter(next symbol)
        self.words: Dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)  # (slot, previous word, topic) -> Counter(word)
        self.vocab: set = {END}
        self.n_sentences = 0

    # ── ingestion ───────────────────────────────────────────────────────────────────────────────────
    def symbols(self, tagged: Sequence[Tuple[str, str]]) -> List[str]:
        return [symbol_of(w, t, self.closed) for w, t in tagged]

    def _contexts(self, seq: Sequence[str], i: int) -> List[tuple]:
        out = [(0, ())]
        if self.order >= 1:
            out.append((1, (self.state_map(seq[i - 1]),)))
        if self.order >= 2:
            out.append((2, (self.state_map(seq[i - 2]), self.state_map(seq[i - 1]))))
        return out

    def observe(self, tagged: Sequence[Tuple[str, str]], topic: Optional[str] = None) -> None:
        """Ingest one sentence of (word, part-of-speech tag) pairs under a topic frame (additive)."""
        syms = self.symbols(tagged)
        seq = [START, START] + syms + [END]
        words = ['', ''] + [w.lower() for w, _ in tagged] + ['']
        for i in range(2, len(seq)):
            nxt = seq[i]; self.vocab.add(nxt)
            for k, st in self._contexts(seq, i):
                self.sym[(k, st, None)][nxt] += 1
                if topic is not None:
                    self.sym[(k, st, topic)][nxt] += 1
            if nxt in OPEN or nxt == 'NUM':
                prev = words[i - 1] if i > 2 else START
                for tp in {None, topic}:
                    self.words[(nxt, prev, tp)][words[i]] += 1
                    self.words[(nxt, None, tp)][words[i]] += 1
        self.n_sentences += 1

    def merge(self, other: 'SkeletonTree') -> None:
        """Add another object's counts (usage ingested elsewhere)."""
        for k, c in other.sym.items():
            self.sym[k].update(c)
        for k, c in other.words.items():
            self.words[k].update(c)
        self.vocab |= other.vocab
        self.n_sentences += other.n_sentences

    # ── probability (Witten-Bell back-off; no tuned parameter) ──────────────────────────────────────
    def p_next(self, nxt: str, history: Sequence[str], topic: Optional[str] = None) -> float:
        h = [START, START] + list(history)
        chain = [(0, (), None)]
        if self.order >= 1:
            s1 = (self.state_map(h[-1]),)
            chain.append((1, s1, None))
            if topic is not None: chain.append((1, s1, topic))
        if self.order >= 2:
            s2 = (self.state_map(h[-2]), self.state_map(h[-1]))
            chain.append((2, s2, None))
            if topic is not None: chain.append((2, s2, topic))
        p = 1.0 / (len(self.vocab) + 1)
        for key in chain:
            c = self.sym.get(key)
            if not c: continue
            n = sum(c.values()); t = len(c)
            p = (n / (n + t)) * (c.get(nxt, 0) / n) + (t / (n + t)) * p
        return p

    def candidates(self, history: Sequence[str], topic: Optional[str] = None, extra: int = 10, per_context: int = 15) -> List[str]:
        """The symbols worth scoring: the likeliest few of the highest-order context that has been seen, plus the commonest symbols overall."""
        h = [START, START] + list(history); cand: set = set()
        keys = []
        if self.order >= 2:
            s2 = (self.state_map(h[-2]), self.state_map(h[-1])); keys += [(2, s2, topic), (2, s2, None)]
        if self.order >= 1:
            s1 = (self.state_map(h[-1]),); keys += [(1, s1, topic), (1, s1, None)]
        for key in keys:
            c = self.sym.get(key)
            if c:
                cand |= {s for s, _ in c.most_common(per_context)}
                break
        cand |= {s for s, _ in self.sym.get((0, (), None), collections.Counter()).most_common(extra)}
        return list(cand)

    def next_symbols(self, history: Sequence[str], topic: Optional[str] = None, k: int = 5) -> List[Tuple[str, float]]:
        scored = sorted(((s, self.p_next(s, history, topic)) for s in self.candidates(history, topic)), key=lambda x: -x[1])
        return scored[:k]

    def top_words(self, slot: str, prev_word: Optional[str], topic: Optional[str], k: int = 10) -> List[str]:
        for key in ((slot, prev_word, topic), (slot, prev_word, None), (slot, None, topic), (slot, None, None)):
            c = self.words.get(key)
            if c: return [w for w, _ in c.most_common(k)]
        return []

    # ── the tree of what it could be trying to say ──────────────────────────────────────────────────
    def expand(self, prefix: Sequence[str], depth: int = 2, topic: Optional[str] = None, k: int = 4, prev_word: Optional[str] = None, n_words: int = 3) -> List[dict]:
        """The top-k continuations of the prefix (symbols), each with its probability, the likeliest words if it is an open slot, and its own continuations to ``depth``."""
        out = []
        for s, p in self.next_symbols(prefix, topic, k):
            node = {'symbol': s, 'p': round(p, 4)}
            if s in OPEN or s == 'NUM':
                node['words'] = self.top_words(s, prev_word, topic, n_words)
            elif s != END and s != START:
                node['word'] = s
            if depth > 1 and s != END:
                node['next'] = self.expand(list(prefix) + [s], depth - 1, topic, k, node.get('word') or prev_word, n_words)
            out.append(node)
        return out

    # ── storage ─────────────────────────────────────────────────────────────────────────────────────
    def to_json(self) -> str:
        return json.dumps({'order': self.order, 'n_sentences': self.n_sentences, 'vocab': sorted(self.vocab),
                           'sym': [[k[0], list(k[1]), k[2], dict(c)] for k, c in self.sym.items()],
                           'words': [[k[0], k[1], k[2], dict(c)] for k, c in self.words.items()]})

    @classmethod
    def from_json(cls, s: str, closed: Optional[set] = None) -> 'SkeletonTree':
        d = json.loads(s); t = cls(order=d['order'], closed=closed)
        t.n_sentences = d['n_sentences']; t.vocab = set(d['vocab'])
        for k, st, tp, c in d['sym']: t.sym[(k, tuple(st), tp)] = collections.Counter(c)
        for slot, pw, tp, c in d['words']: t.words[(slot, pw, tp)] = collections.Counter(c)
        return t

    def counts_equal(self, other: 'SkeletonTree') -> bool:
        return ({k: dict(v) for k, v in self.sym.items()} == {k: dict(v) for k, v in other.sym.items()}
                and {k: dict(v) for k, v in self.words.items()} == {k: dict(v) for k, v in other.words.items()})


# ── the VerbNet layer: the prefix tree of the syntactic skeletons ────────────────────────────────────
def verbnet_skeletons(corpus: str = 'verbnet3') -> collections.Counter:
    """Counter of the syntactic skeletons (tuples of NP, VERB, PREP, ADV, ADJ, LEX) over all VerbNet frames."""
    from nltk.corpus import LazyCorpusLoader
    from nltk.corpus.reader.verbnet import VerbnetCorpusReader
    vn = LazyCorpusLoader(corpus, VerbnetCorpusReader, r'(?!\.).*\.xml')
    cnt: collections.Counter = collections.Counter()
    for c in vn.classids():
        for f in vn.vnclass(c).findall('FRAMES/FRAME'):
            cnt[tuple(e.tag for e in f.findall('SYNTAX/*'))] += 1
    return cnt


def prefix_tree(skeletons: collections.Counter) -> Dict[tuple, collections.Counter]:
    """node (a prefix) -> Counter of the symbols that may follow it, with the number of frames behind each."""
    tree: Dict[tuple, collections.Counter] = collections.defaultdict(collections.Counter)
    for sk, n in skeletons.items():
        for i in range(len(sk) + 1):
            tree[sk[:i]][sk[i] if i < len(sk) else END] += n
    return tree
