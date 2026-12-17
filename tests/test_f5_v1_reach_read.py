"""Reds for the F5 v1 reach read runner (f5-v1-reach-read-PREREG-DRAFT-1215.md r2 sec 5). Intents
committed before the runner. Cells here run only at BRAIN_SEED (already used, never a claimed seed);
the claimed seeds are never run by a red. PLANTED, disclosed: the runner's own scoped plant
(taught_problems.solved -> True, BETA = 4), restored after each cell."""

import inspect
import os

import pytest
from test_one_grower_t6b import BRAIN_SEED


def _runner():
    import f5_v1_reach_read as rr

    return rr


def test_the_runner_refuses_a_seed_outside_the_claimed_list():
    rr = _runner()
    assert rr.SEEDS == tuple(range(9380, 9388))
    for bad in (BRAIN_SEED, 9001, 9002, 9379, 9388, 9640, 9700):
        with pytest.raises(rr.ReachRefused, match="REACH_SEED"):
            rr.run_cell(bad, "c1d", "ii.xor")


def test_the_runner_refuses_a_cell_off_the_six_canonical_pairs():
    rr = _runner()
    assert len(rr.CELLS) == 6 and len(set(rr.CELLS)) == 6
    assert rr.DECIDING == (("ii.xor", "c1d"), ("c1d", "ii.xor"), ("ii.twin", "ii.xor"))
    with pytest.raises(rr.ReachRefused, match="REACH_CELL"):
        rr.run_cell(rr.SEEDS[0], "ii.xor", "ii.xor")


def test_the_runner_refuses_a_live_home(monkeypatch):
    """Decoy live home (test_g9_live_home_boot pattern): the cell refuses before any growth."""
    from snn_data_lake.substrate import home

    rr = _runner()
    live = os.environ["NORD_HOME"]
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setattr(home, "_default_live_home", lambda: live)
    with pytest.raises(rr.ReachRefused, match="REACH_LIVE_HOME"):
        rr._cell(BRAIN_SEED, "ii.xor", "ii.twin", home_dir=live)


def test_the_plant_is_scoped_and_restored_and_every_row_declares_it():
    from snn_data_lake.readout import taught_problems as tp

    rr = _runner()
    solved, beta = tp.solved, tp.BETA
    with rr.planted():
        assert tp.solved() is True and tp.BETA == 4
    assert tp.solved is solved and tp.BETA == beta
    row = rr._cell(BRAIN_SEED, "ii.xor", "ii.twin")
    assert row["plant"] == {"solved": True, "BETA": 4}
    assert row["label"] == rr.REACH_V1
    del row["plant"]
    with pytest.raises(rr.ReachRefused, match="REACH_PLANT"):
        rr.read_rows([row])


def test_arm_repeatability_zero_v1_zero_v1_and_the_seen_cell_null():
    """The seen cell at BRAIN_SEED: ZERO, V1, ZERO, V1 byte-equal pairwise, feed restored, and the
    pinned null (features equal to the zero arm) reproduced through the runner's own read."""
    rr = _runner()
    row = rr._cell(BRAIN_SEED, "ii.xor", "ii.twin")
    assert row["instrument"] == {"zero_repeat": True, "v1_repeat": True, "feed_restored": True}
    assert row["births"] == 9 and row["zero_births"] is False
    assert row["feat_diff_eps"] == 0 and row["n_eps"] == 4


def test_a_fault_at_any_seed_faults_the_cell_and_two_faulted_cells_are_inconclusive():
    rr = _runner()

    def row(seed, cell, reach, ok=True):
        return {
            "seed": seed, "P": cell[0], "R": cell[1], "label": rr.REACH_V1,
            "plant": {"solved": True, "BETA": 4}, "zero_births": False, "phi_npos": 1,
            "feat_diff_eps": int(reach), "drive_diff_eps": 0, "ans_diff_eps": 0,
            "lines_diff": [1 if reach else 0], "n_eps": 4,
            "instrument": {"zero_repeat": ok, "v1_repeat": True, "feed_restored": True},
        }  # fmt: skip

    full = [row(s, c, True) for s in rr.SEEDS for c in rr.CELLS]
    assert rr.read_rows(full)["outcome"] == rr.NOT_RARE
    some = [row(s, c, c == rr.DECIDING[0] or s < 9383) for s in rr.SEEDS for c in rr.CELLS]
    assert rr.read_rows(some)["outcome"] == rr.RARE  # 3 of 8 in cells 2-3, 8 of 8 in one cell
    one = [row(s, c, True, ok=not (s == 9380 and c == rr.CELLS[0])) for s in rr.SEEDS
           for c in rr.CELLS]  # fmt: skip
    assert rr.read_rows(one)["faulted"] == [list(rr.CELLS[0])]
    two = [row(s, c, True, ok=not (s == 9380 and c in rr.CELLS[:2])) for s in rr.SEEDS
           for c in rr.CELLS]  # fmt: skip
    assert rr.read_rows(two)["outcome"] == rr.INCONCLUSIVE
    with pytest.raises(rr.ReachRefused, match="REACH_ROWS"):
        rr.read_rows(full[:-1])  # the read needs all 48 rows


def test_zero_births_and_phi_zero_count_as_no_reach_with_denominator_eight():
    rr = _runner()
    rows = []
    for s in rr.SEEDS:
        for c in rr.CELLS:
            rows.append({
                "seed": s, "P": c[0], "R": c[1], "label": rr.REACH_V1,
                "plant": {"solved": True, "BETA": 4}, "zero_births": s >= 9384,
                "phi_npos": 0 if s == 9383 else 1, "feat_diff_eps": 1, "drive_diff_eps": 1,
                "ans_diff_eps": 0, "lines_diff": [1], "n_eps": 4,
                "instrument": {"zero_repeat": True, "v1_repeat": True, "feed_restored": True},
            })  # fmt: skip
    out = rr.read_rows(rows)
    assert all(out["cells"][f"{p}->{r}"]["reach"] == 3 for p, r in rr.CELLS)
    assert out["outcome"] == rr.RARE


def test_no_label_or_score_read_on_r_and_the_answer_is_held_outputs_own():
    rr = _runner()
    src = inspect.getsource(rr)
    for banned in (".label", "accuracy", "solved(", "score("):
        assert banned not in src.replace("REACH_V1", "").replace("label-free", ""), banned
    assert "held_output(" in src and "_features(" in src and "posed_keys(" in src


def test_feed_restored_reads_the_values_not_only_the_binding(monkeypatch):
    """Lens 1: an arm that corrupts the bound rows in place is caught (feed_restored False)."""
    rr = _runner()
    real = rr._arm

    def corrupt(actor, ids, p_ids, kept, gain, episodes):
        out = real(actor, ids, p_ids, kept, gain, episodes)
        kept[0][0] = kept[0][0] + 1.0
        return out

    monkeypatch.setattr(rr, "_arm", corrupt)
    row = rr._cell(BRAIN_SEED, "ii.xor", "ii.twin")
    assert row["instrument"]["feed_restored"] is False


def test_the_zero_swap_must_cover_p_columns_in_reader_order(monkeypatch):
    """Lens 2: a swap keyed off P's columns is refused by name, never read as NO REACH."""
    rr = _runner()
    real = rr._p_ids
    monkeypatch.setattr(rr, "_p_ids", lambda g, p: {i + 10_000 for i in real(g, p)})
    with pytest.raises(rr.ReachRefused, match="REACH_COLUMNS"):
        rr._cell(BRAIN_SEED, "ii.xor", "ii.twin")


def test_a_row_with_births_and_no_instrument_check_is_refused_at_read():
    rr = _runner()
    rows = [
        {"seed": s, "P": c[0], "R": c[1], "label": rr.REACH_V1, "plant": dict(rr.PLANT),
         "zero_births": False, "phi_npos": 1, "feat_diff_eps": 1, "lines_diff": [1], "n_eps": 4}
        for s in rr.SEEDS for c in rr.CELLS
    ]  # fmt: skip
    with pytest.raises(rr.ReachRefused, match="no instrument check"):
        rr.read_rows(rows)


def test_the_read_refuses_rows_that_differ_from_the_append_only_sha_log(tmp_path, monkeypatch):
    """Lens 7: a row rewritten after it was logged is refused before any read."""
    import hashlib

    rr = _runner()
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    f = tmp_path / "9380_ii.xor_c1d.json"
    f.write_text('{"a": 1}')
    (tmp_path / "ROWS.sha256").write_text(f"{hashlib.sha256(b'{"a": 0}').hexdigest()}  {f.name}\n")
    with pytest.raises(rr.ReachRefused, match="sha log"):
        rr.main([str(tmp_path), "--read"])
    assert not (tmp_path / "READ.json").exists()


def test_an_unlogged_row_on_disk_is_re_run_and_a_logged_one_is_skipped(tmp_path, monkeypatch):
    """Re-confirm 1-2: a crash between the row write and the log append leaves an unlogged row;
    resume re-runs that cell on the same seed (stub, no seed runs) and skips logged ones."""
    rr = _runner()
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    calls = []

    def stub(seed, p, r):
        calls.append((seed, p, r))
        return {"seed": seed, "P": p, "R": r}

    monkeypatch.setattr(rr, "run_cell", stub)
    f = tmp_path / "9380_ii.xor_c1d.json"
    f.write_text("torn")
    rr.main([str(tmp_path), "9380", "ii.xor", "c1d"])
    assert calls == [(9380, "ii.xor", "c1d")] and f.read_text() != "torn"
    rr.main([str(tmp_path), "9380", "ii.xor", "c1d"])
    assert len(calls) == 1  # logged now: skipped
    f.write_text('{"changed": 1}')
    with pytest.raises(rr.ReachRefused, match="sha log"):
        rr.main([str(tmp_path), "--read"])
