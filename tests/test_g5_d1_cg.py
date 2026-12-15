from snn_data_lake.instruments import g5_d1_cg as cg


def test_self_check_cases():
    assert cg.self_check()


def test_dormant_until_ruling_9b_and_null_rate():
    assert "ruling 9b" in cg.RULING_9B
    met, x = cg.reading_sign([0.5] * 7 + [0.0])
    assert met and x["nontied"] == 7 and x["null_rate"] == 1 / 128


def test_reading_comes_only_from_the_frozen_map():
    import pytest

    with pytest.raises(ValueError, match="no registered reading"):
        cg.decided_reading({"x": "t"}, "y")
    assert cg.decided_reading({"x": "t"}, "x") == "t"


def _rec(carry=1.0, reset=0.5, nc=1.0, nr=0.5):
    arms = dict(zip(cg.ARMS_A, (carry, reset, nc, nr), strict=True))
    return {s: {c: dict(arms) for c in cg.CELLS_A} for s in range(8)}


def test_read_row_a_scores_a_constant_gap_and_refuses_a_foreign_map():
    import pytest

    assert cg.read_row_a(_rec(), log=lambda *_: None)["MET"] is True
    assert cg.read_row_a(_rec(carry=0.5), log=lambda *_: None)["MET"] is False
    bad = {**cg.FREEZE_MAP_A, cg.BARS_A[0]: "t"}
    with pytest.raises(ValueError, match="registers reading_sign"):
        cg.read_row_a(_rec(), freeze_map=bad, log=lambda *_: None)


def test_cue_blind_changes_only_the_cue_turn():
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import taught_problems as tp

    p = tp.PROBLEMS["i.S1C0"]
    real, blind = p.episodes(261003, "future"), cg._CueBlind(p).episodes(261003, "future")
    assert [e[1:] for e in real] == [e[1:] for e in blind]
    assert all(e[0].text in dc.CUE for e in blind)
    assert [e[0].text for e in real] != [e[0].text for e in blind]


def test_run_block_refuses_a_wrong_sha(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="expect-sha"):
        cg.run_block("red", str(tmp_path / "r.json"), "0" * 64)
