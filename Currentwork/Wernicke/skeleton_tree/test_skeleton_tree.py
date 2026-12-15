"""Tests of the SkeletonTree object (small corpora; the held-out experiment is run_test.py)."""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
import skeleton_tree as ST

S1 = [('the', 'DET'), ('priest', 'NOUN'), ('read', 'VERB'), ('the', 'DET'), ('prayer', 'NOUN')]
S2 = [('the', 'DET'), ('stock', 'NOUN'), ('fell', 'VERB'), ('in', 'ADP'), ('the', 'DET'), ('market', 'NOUN')]
S3 = [('he', 'PRON'), ('will', 'VERB'), ('read', 'VERB'), ('it', 'PRON')]


def build(sents, topics=None, **kw):
    t = ST.SkeletonTree(**kw)
    for i, s in enumerate(sents): t.observe(s, (topics or [None] * len(sents))[i])
    return t


def test_constructor_words_are_their_own_symbols_and_open_words_are_their_pos():
    t = ST.SkeletonTree()
    assert t.symbols(S1) == ['the', 'NOUN', 'VERB', 'the', 'NOUN'] and t.symbols(S3) == ['he', 'will', 'VERB', 'it']


def test_the_constructor_word_sets_the_expectation():
    t = build([S1, S2] * 5)
    assert t.next_symbols(['<S>', 'the'], k=1)[0][0] == 'NOUN'            # after "the" a noun
    assert t.p_next('NOUN', ['<S>', 'the']) > t.p_next('VERB', ['<S>', 'the'])


def test_ingestion_is_additive_and_order_independent():
    sents = [S1, S2, S3] * 7
    a = build(sents); shuffled = sents[:]; random.Random(2).shuffle(shuffled); b = build(shuffled)
    assert a.counts_equal(b)
    half = build(sents[:10]); half2 = build(sents[10:]); half.merge(half2)
    assert half.counts_equal(a)


def test_save_and_load_round_trip():
    a = build([S1, S2, S3], ['religion', 'finance', 'religion'])
    b = ST.SkeletonTree.from_json(a.to_json())
    assert a.counts_equal(b) and a.p_next('NOUN', ['<S>', 'the'], 'religion') == b.p_next('NOUN', ['<S>', 'the'], 'religion')


def test_the_distribution_is_normalised():
    t = build([S1, S2, S3] * 3, ['a', 'b', 'a'] * 3)
    for topic in (None, 'a', 'b'):
        tot = sum(t.p_next(s, ['<S>', 'the'], topic) for s in t.vocab)
        assert 0.9 < tot <= 1.0 + 1e-9                                     # the rest is the unseen mass of the floor


def test_topic_changes_the_distribution_only_if_the_topics_differ():
    t = build([S1] * 20 + [S2] * 20, ['religion'] * 20 + ['finance'] * 20)
    assert t.top_words('NOUN', None, 'religion', 1) != t.top_words('NOUN', None, 'finance', 1)
    same = build([S1] * 20 + [S2] * 20, ['x'] * 40)
    assert same.top_words('NOUN', None, 'x', 3) == same.top_words('NOUN', None, None, 3)      # a single topic = no topic (control)


def test_expand_returns_a_tree_of_the_stated_depth():
    t = build([S1, S2, S3] * 4)
    tree = t.expand(['<S>', 'the'], depth=3, k=2)
    assert tree and 'next' in tree[0] and 'next' in tree[0]['next'][0]
    assert all(0 < n['p'] <= 1 for n in tree)


def test_the_order_trained_is_the_order_predicted():
    t = build([S1] * 30)                       # the NOUN VERB the NOUN
    assert t.next_symbols(['<S>', 'the', 'NOUN', 'VERB'], k=1)[0][0] == 'the'      # after NOUN VERB comes the determiner
    assert t.p_next('the', ['<S>', 'the', 'NOUN', 'VERB']) > 10 * t.p_next('NOUN', ['<S>', 'the', 'NOUN', 'VERB'])


def test_verbnet_prefix_tree_has_the_measured_shape():
    sk = ST.verbnet_skeletons()
    tree = ST.prefix_tree(sk)
    assert len(sk) == 44 and sum(sk.values()) == 1555
    assert set(tree[()]) >= {'NP'} and 'VERB' in tree[('NP',)]
    assert len(tree) == 83                                               # the measured prefix tree: 83 nodes including the empty root
