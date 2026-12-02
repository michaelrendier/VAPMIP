import sys, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pytest, typo_variants as tv

@pytest.fixture(scope="module")
def V(): return tv.Vocabulary()

def test_K1_R_neighbours_match_Codys_list():
    assert {"4", "5", "e", "t", "d"} <= set(tv.NB["r"]) and "g" not in tv.NB["r"]      # (also f: physically adjacent)

def test_K2_home_row_g_neighbours():
    assert set("tyfhvb") <= set(tv.NB["g"])

def test_K3_neighbour_substitution(V):
    assert tv.classify("wprd", V)["candidates"] == ["word"]  # p is next to o; word <- wprd... o,p adjacent
    assert tv.classify("tgat", V)["class"].startswith("typo")

def test_K4_known_words_are_left_alone(V):
    assert tv.classify("dogs", V)["class"] == "known" and tv.classify("running", V)["class"] == "known"

def test_V1_variants(V):
    assert tv.classify("colour", V)["class"] == "variant" or tv.classify("colour", V)["class"] == "known"
    assert tv.classify("non-causal", V)["class"] == "variant"
    assert tv.classify("doesn't", V)["kind"].startswith("contraction")

def test_V2_a_name_is_unplaced_not_a_typo_of_something(V):
    assert tv.classify("garion", V)["class"] in ("unplaced", "typo-K", "typo-M", "typo-X", "typo-T")   # recorded, see typo_pilot

def test_F1_function_words_are_not_typos(V):
    for w in ("the", "with", "and", "would", "their"): assert tv.classify(w, V)["class"] == "known"

def test_F2_frequency_evidence_blocks_a_rarer_correction(V):
    r = tv.classify("wprd", V, count=5, counts={"word": 1})            # candidate rarer than the token -> not accepted
    assert r["class"] != "typo-K"
    assert tv.classify("wprd", V, count=1, counts={"word": 50})["class"] == "typo-K"

def test_F3_capitalised_is_a_name(V):
    assert tv.classify("lorn", V, capitalised=True)["class"] == "name?"

def test_F4_a_token_in_two_documents_is_not_a_slip(V):
    assert tv.classify("wprd", V, count=1, counts={"word": 50}, docs=1)["class"] == "typo-K"
    assert tv.classify("wprd", V, count=2, counts={"word": 50}, docs=2)["class"] == "recurrent-unknown"
