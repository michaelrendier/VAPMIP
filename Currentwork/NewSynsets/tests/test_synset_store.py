import json, sys, tempfile
from pathlib import Path
import pytest
HERE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(HERE))
from synset_store import SynsetStore
import wordnet_boxkite as wb
from nltk.corpus import wordnet as wn

@pytest.fixture(scope='module')
def base(): return SynsetStore.from_wordnet()

def test_T1_base_reproduces_paper_hash_for_every_synset(base):
    bad = 0
    for i, n in enumerate(base.names):
        y = wn.synset(n)
        if base.vec19(i) != wb.context_vector(y) or base.gamma(i) != wb.gamma_radial(y): bad += 1
    assert bad == 0

def test_T2_saved_file_roundtrips(base, tmp_path):
    p = tmp_path / 'W.bin'; base.save(p); b2 = SynsetStore.load(p)
    assert (b2.rec == base.rec).all() and b2.names == base.names and b2.lemmas == base.lemmas

def test_T3_new_word_has_no_gamma_until_an_edge_then_moves(base):
    s = SynsetStore.from_wordnet(); i = s.new_synset('blockchain', 'n', 'a distributed ledger')
    assert s.gamma(i) is None
    s.add_edge(i, 'hypernyms', s.id_of('database.n.01'), 'T3', 'a blockchain is a database')
    g1 = s.gamma(i); assert g1 == pytest.approx(-0.904887, abs=1e-5)
    s.add_edge(i, 'part_holonyms', s.id_of('computer.n.01'), 'T3', 'x')
    assert s.gamma(i) > g1                                   # more relation evidence -> the scalar moves

def test_T4_reciprocal_propagates_to_the_other_end(base):
    s = SynsetStore.from_wordnet(); db = s.id_of('database.n.01'); before = s.counts(db)[2]
    i = s.new_synset('blockchain', 'n'); g0 = s.gamma(db)
    s.add_edge(i, 'hypernyms', db, 'T4', 'e')
    assert s.counts(db)[2] == before + 1                     # hyponyms of database grew
    for k in range(4):                                       # enough new hyponyms to change the compressed count
        j = s.new_synset(f'ledger{k}', 'n'); s.add_edge(j, 'hypernyms', db, 'T4', 'e')
    assert s.gamma(db) != g0

def test_T5_wordnet_edge_not_counted_twice_and_repeat_is_support(base):
    s = SynsetStore.from_wordnet(); dog, can = s.id_of('dog.n.01'), s.id_of('canine.n.02')
    assert s.add_edge(dog, 'hypernyms', can, 'T5', 'e') == 'in-wordnet' and s.counts(dog)[0] == base.counts(dog)[0]
    i = s.new_synset('qq', 'n')
    assert s.add_edge(i, 'hypernyms', dog, 'T5', 'e') == 'counted'
    assert s.add_edge(i, 'hypernyms', dog, 'T5', 'e2') == 'support' and s.counts(i)[0] == 1

def test_T6_replay_of_journal_rebuilds_the_same_bytes(tmp_path):
    j = tmp_path / 'j.jsonl'; s = SynsetStore.from_wordnet(journal=j)
    a = s.new_synset('blockchain', 'n', 'ledger'); s.add_edge(a, 'hypernyms', s.id_of('database.n.01'), 'p', 'e')
    s.seen(a, 'dissertation', 14.2); s.seen(s.id_of('dog.n.01'), 'narrative', 4.0)
    s.alias('blockcain', 'blockchain', 'typo', 'k'); b = s.new_synset('ethereum', 'n')
    s.add_edge(b, 'hypernyms', a, 'p', 'e'); s.retract(b, 'hypernyms', a, 'wrong')
    s.save(tmp_path / 'a.bin')
    r = SynsetStore.from_wordnet(); r.replay(j); r.save(tmp_path / 'b.bin')
    assert (tmp_path / 'a.bin').read_bytes() == (tmp_path / 'b.bin').read_bytes()

def test_T7_retract_keeps_the_record_and_undoes_the_count():
    s = SynsetStore.from_wordnet(); a = s.new_synset('zzz', 'n')
    s.add_edge(a, 'hypernyms', s.id_of('dog.n.01'), 'p', 'e'); assert s.counts(a)[0] == 1
    s.retract(a, 'hypernyms', s.id_of('dog.n.01'), 'bad'); assert s.counts(a)[0] == 0
    assert any(v['retracted'] for v in s.edges.values())

def test_T8_usage_batches_replay_and_keep_registers_apart(tmp_path):
    j = tmp_path / 'j.jsonl'; s = SynsetStore.from_wordnet(journal=j)
    s.observe_words('narrative', 'a', {'dog': 3}, {'dog': 12.0}); s.observe_words('dissertation', 'b', {'dog': 1, 'ledger': 2}, {'dog': 14.0, 'ledger': 30.0})
    assert s.usage['dog'][:2] == [3, 1] and s.word_grade('dog', 'narrative') == 4.0 and s.word_grade('dog', 'dissertation') == 14.0
    s.save(tmp_path / 'a.bin'); r = SynsetStore.from_wordnet(); r.replay(j); r.save(tmp_path / 'b.bin')
    assert (tmp_path / 'a.bin').read_bytes() == (tmp_path / 'b.bin').read_bytes()
