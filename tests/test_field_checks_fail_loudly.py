"""The meaning and war-field checks must not report 'clear' when they could not read.

Until 2026-12-16 both returned 'clear' for every input: Engine has no hear(), the
exception was swallowed, and the saved field was never loaded.
"""
import pytest

from monad import Engine
from skills.fermat_lattice import FermatLattice
from skills.foundations import FoundationsCorpus
from skills.meaning import MeaningCorpus

SKILLS = (MeaningCorpus, FermatLattice, FoundationsCorpus)


class Reading:
    """A field that can answer, so the check can be seen to say yes."""
    def __init__(self, e_value):
        self.crank = type('C', (), {'n': 1})()
        self.e_value = e_value

    def hear(self, text):
        return [(0, self.e_value, 'word')]


def check(cls, skill):
    return (skill.meaning_check if cls is MeaningCorpus else skill.fermat_check)('some text')


def saved_field(path):
    engine = Engine()
    engine.crank.learn('one two three four')
    engine.save_session(str(path))
    return str(path)


@pytest.mark.parametrize('cls', SKILLS)
def test_saved_field_is_read_back(cls, tmp_path):
    skill = cls(None, bin_path=saved_field(tmp_path / 'field.bin'))
    assert skill._get_engine().crank.n == 4


@pytest.mark.parametrize('cls', SKILLS)
def test_unreadable_field_is_not_overwritten(cls, tmp_path):
    path = tmp_path / 'field.bin'
    path.write_bytes(b'garbage')
    skill = cls(None, bin_path=str(path))
    skill._save()
    assert path.read_bytes() == b'garbage'


@pytest.mark.parametrize('cls', (MeaningCorpus, FermatLattice))
@pytest.mark.parametrize('field', ('corrupt', 'absent', 'real'))
def test_no_reading_is_not_clear(cls, field, tmp_path):
    path = tmp_path / 'field.bin'
    if field == 'corrupt':
        path.write_bytes(b'garbage')
    elif field == 'real':
        saved_field(path)        # loads, but Engine has no hear() yet
    result = check(cls, cls(None, bin_path=str(path)))
    assert result['label'] == 'unavailable' and result['error']


@pytest.mark.parametrize('cls,high,low', ((MeaningCorpus, 'attractor', 'clear'),
                                         (FermatLattice, 'terminal', 'clear')))
def test_label_follows_the_reading(cls, high, low, tmp_path):
    for e_value, label in ((0.95, high), (0.01, low)):
        skill = cls(None, bin_path=str(tmp_path / 'absent.bin'))
        skill._engine, skill._load_error = Reading(e_value), None
        assert check(cls, skill)['label'] == label
