import pytest

from rnakf.folding.structure_utils import (bp_distance, db_from_pairs, mountain_ensemble, mountain_structure,
                                           pair_table, pairs_from_db)
from rnakf.prediction.inputs import InputError, clean_sequence, parse_fasta, parse_intervals, parse_reactivities


def test_clean_sequence_converts_t_and_warns():
    r = clean_sequence("acgt acgt\n")
    assert r.sequence == "ACGUACGU"
    assert any("T converted" in w for w in r.warnings)


@pytest.mark.parametrize("bad", ["ACGN", "ACG-U", "ACGX", ""])
def test_clean_sequence_rejects(bad):
    with pytest.raises(InputError):
        clean_sequence(bad)


def test_length_limit():
    with pytest.raises(InputError, match="exceeds"):
        clean_sequence("A" * 50, max_length=10)


def test_parse_fasta_multi():
    recs = parse_fasta(">a desc\nGGGAAA\nCCC\n>b\nAUGC\n")
    assert [(r.name, r.sequence) for r in recs] == [("a", "GGGAAACCC"), ("b", "AUGC")]


def test_parse_fasta_bare():
    assert parse_fasta("GGGAAACCC")[0].sequence == "GGGAAACCC"


def test_reactivities_list_and_positions():
    assert parse_reactivities("0.1 NA -999 1.5", 4) == [0.1, None, None, 1.5]
    assert parse_reactivities("1 0.5\n3 0.2\n", 4) == [0.5, None, 0.2, None]
    with pytest.raises(InputError):
        parse_reactivities("0.1 0.2", 4)
    with pytest.raises(InputError):
        parse_reactivities("1 0.5\n9 0.2", 4)


def test_intervals():
    assert parse_intervals("1-5, 10-12", 20) == [(1, 5), (10, 12)]
    with pytest.raises(InputError):
        parse_intervals("1-5, 4-8", 20)
    with pytest.raises(InputError):
        parse_intervals("5-1", 20)


def test_pairs_roundtrip_and_validation():
    db = "((..((...))..))."
    p = pairs_from_db(db)
    assert db_from_pairs(p, len(db)) == db
    pt = pair_table(db)
    assert pt[1] == 15 and pt[15] == 1 and pt[3] == 0
    with pytest.raises(ValueError):
        pairs_from_db("((.)")
    assert bp_distance("((...))", "(.....)") == 1


def test_mountain_structure_and_ensemble_agree_for_single_structure():
    db = "((..((...))..))."
    m = mountain_structure(db)
    assert m[0] == 1 and m[1] == 2 and max(m) == 4 and m[-1] == 0
    bpp = [(i, j, 1.0) for i, j in pairs_from_db(db)]
    assert mountain_ensemble(len(db), bpp) == m
