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


# ---- review folds (plan + code lenses, 2026-12-15) ----
def _stub(monkeypatch, tmp_path, rec=None, halts=()):
    """No pool work: each seed returns `rec` seed 0; seeds in `halts` raise CellHalt."""
    from snn_data_lake.instruments.g5_part_d_cells import CellHalt

    rec = rec or _rec()

    def fake(seed, cue_blind=False, log=None):
        if seed in halts:
            raise CellHalt(f"stub halt {seed}")
        return rec[0]

    monkeypatch.setattr(cg, "row_a_seed", fake)
    monkeypatch.setattr(cg, "_env_ok", lambda env: True)
    monkeypatch.setattr(cg, "LEDGER_A", str(tmp_path / "ledger" / "SPENT.txt"))
    return cg._file_sha()


def test_bad_kind_refused(tmp_path):
    import pytest

    with pytest.raises(ValueError, match="unknown block kind"):
        cg.run_block("look", str(tmp_path / "x.json"), cg._file_sha())


def test_red_halts_when_a_single_bar_reads_met(monkeypatch, tmp_path):
    import pytest

    one = _rec()
    for s in one:
        one[s][cg.CELLS_A[1]]["RSTDP_D"] = 0.5  # only S1C0's bar can read MET
    sha = _stub(monkeypatch, tmp_path, rec=one)
    with pytest.raises(RuntimeError, match="HALT: a cue-blind bar read MET"):
        cg.run_block("red", str(tmp_path / "red.json"), sha, log=lambda *_: None)
    assert (tmp_path / "red.json").exists()  # the payload is written before the halt


def test_dev_and_conf_need_a_clean_red(monkeypatch, tmp_path):
    import pytest

    sha = _stub(monkeypatch, tmp_path)
    with pytest.raises(ValueError, match="red payload"):
        cg.run_block("dev", str(tmp_path / "dev.json"), sha, log=lambda *_: None)


def test_ledger_reserve_and_no_overwrite(monkeypatch, tmp_path):
    import json

    import pytest

    sha = _stub(monkeypatch, tmp_path, rec=_rec(carry=0.5))  # a clean (NOT MET) red
    cg.run_block("red", str(tmp_path / "red.json"), sha, log=lambda *_: None)
    assert not (tmp_path / "ledger" / "SPENT.txt").exists()  # fixtures are never ledgered
    _stub(monkeypatch, tmp_path, halts={cg.DEV_A[2], cg.RESERVE_A[0]})
    red = str(tmp_path / "red.json")
    d = cg.run_block("dev", str(tmp_path / "dev.json"), sha, red=red, log=lambda *_: None)
    assert d["seeds"] == sorted({*cg.DEV_A} - {cg.DEV_A[2]} | {cg.RESERVE_A[1]})
    assert d["reserve_used"] == [cg.RESERVE_A[1]] and d["diagnostic_only"] is True
    spent = cg._spent(root="/")
    assert {*cg.DEV_A, cg.RESERVE_A[0], cg.RESERVE_A[1]} == spent
    with pytest.raises(ValueError, match="spent seeds"):
        cg.run_block("dev", str(tmp_path / "dev2.json"), sha, red=red, log=lambda *_: None)
    c = cg.run_block("conf", str(tmp_path / "conf.json"), sha, red=red, log=lambda *_: None)
    assert c["reserve_used"] == [] and c["read"]["MET"] is True
    with pytest.raises(FileExistsError):
        cg.run_block("red", str(tmp_path / "red.json"), sha, log=lambda *_: None)
    rows = [json.loads(x) for x in open(tmp_path / "dev.json.seeds.jsonl")]
    assert rows[0]["kind"] == "dev" and sum("halted" in r for r in rows) == 2


def test_problems_restored_and_teach_blinded(monkeypatch):
    import pytest

    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import g5_part_d_cells as pc
    from snn_data_lake.instruments import taught_problems as tp

    before = {c: tp.PROBLEMS[pc.PD_CELLS[c]] for c in cg.CELLS_A}

    def boom(seed, c, log=None, **kw):
        assert isinstance(tp.PROBLEMS[pc.PD_CELLS[c]], cg._CueBlind)
        raise RuntimeError("boom")

    monkeypatch.setattr(pc, "pd_cell", boom)
    with pytest.raises(RuntimeError, match="boom"):
        cg.row_a_seed(261011, cue_blind=True)
    assert {c: tp.PROBLEMS[pc.PD_CELLS[c]] for c in cg.CELLS_A} == before
    p = tp.PROBLEMS["i.S1C0"]
    real, blind = p.teach_epochs(261011, 2), cg._CueBlind(p).teach_epochs(261011, 2)
    assert [[e[1:] for e in ep] for ep in real] == [[e[1:] for e in ep] for ep in blind]
    assert all(e[0].text in dc.CUE for ep in blind for e in ep)


def test_exact_bound_halt(monkeypatch):
    import pytest

    from snn_data_lake.instruments import g5_part_d_cells as pc

    monkeypatch.setattr(pc, "pd_cell", lambda seed, c, log=None, **kw: {**_rec(nr=0.53)[0][c]})
    with pytest.raises(RuntimeError, match="not the exact 0.5"):
        cg.row_a_seed(261011)
