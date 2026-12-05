"""G10 design rule 5: the sealed exam scorer (instruments/sealed_exam.py); reds, then control."""

import json

import pytest

from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.instruments import taught_problems as tp

PID, SEED, SPLIT = "i.S0C1", 9900, "validation"


def test_const_not_solved_oracle_solved_and_chain_verifies(tmp_path):
    store, wire = tmp_path / "exam", []
    n = se.administer(store, PID, SEED, SPLIT, "const", lambda _t: "no-such-answer", wire=wire)
    se.administer(store, PID, SEED, SPLIT, "oracle", se._oracle(PID, SEED, SPLIT))
    rows = se.read_scores(store)
    assert [r["solved"] for r in rows] == [False, True]
    assert [r["tag"] for r in rows] == ["const", "oracle"]
    assert n == tp.PROBLEMS[PID].presentations(SEED, SPLIT)
    # the wire carries no label, no seed, no score, no path
    sent = [json.loads(line) for line in wire]
    assert all(set(m) <= {"episode", "text", "role", "done", "presentations"} for m in sent)
    assert str(store) not in "".join(wire) and str(SEED) not in "".join(wire)


def test_store_inside_home_refused(tmp_path):
    with pytest.raises(se.Unsealed):
        se.check_sealed(tmp_path / "home" / "exam", home=tmp_path / "home")
    with pytest.raises(se.Unsealed):
        se.check_sealed(tmp_path, home=tmp_path / "home")
    assert se.check_sealed(tmp_path / "exam", home=tmp_path / "home")


def test_tampered_row_refused(tmp_path):
    store = tmp_path / "exam"
    se.administer(store, PID, SEED, SPLIT, "const", lambda _t: "x")
    path = store / se.SCORES
    path.write_text(path.read_text(encoding="ascii").replace("false", "true", 1), encoding="ascii")
    with pytest.raises(se.Unsealed):
        se.read_scores(store)


def test_abandoned_sitting_is_recorded_not_solved(tmp_path):
    store = tmp_path / "exam"

    def off_protocol(_turns):
        raise RuntimeError("examinee quits")

    with pytest.raises(RuntimeError):
        se.administer(store, PID, SEED, SPLIT, "quit", off_protocol)
    (row,) = se.read_scores(store)
    assert row["solved"] is False and row["abandoned"]
