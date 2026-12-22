"""G10 capacity family, the testbed "bare fails" half (criteria r1, PR 28 fd587198; A+B Dec 6).
Read at 01:55Z.
Smoke reads use seed 11 only; the fixture pairs (7, w0) and (8900, w1) are never read here."""

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout import taught_problems as tp


def _reads(pid, wrong_items=0):
    """One validation read's (answer, label) pairs with every presentation of the first
    `wrong_items` items answered wrong."""
    problem = pg.resolve(pid)
    texts = [pg.text(it) for it in problem.items(11, "teach")][:wrong_items]
    out = []
    for episode in problem.episodes(11, "validation"):
        probe = episode[-1]
        other = next(name for name in pg.LABELS if name != probe.label)
        out.append((other if probe.text in texts else probe.label, probe.label))
    return problem, out


def test_pca_one_read_rule_needs_all_four_items_right_at_that_read():
    pid = pg.all_ids("cap4r", 0)[0]
    problem, good = _reads(pid)
    assert sw.pca_solved(problem, 11, good)
    problem, three = _reads(pid, wrong_items=1)  # 3 of 4 items right
    assert not sw.pca_solved(problem, 11, three)
    # the testbed's stable-run predicate can never be met by one read: not the rule used
    assert not tp.solves_stably([True])


def test_pca_one_read_rule_refuses_a_partial_read():
    problem, good = _reads(pg.all_ids("cap4", 0)[0])
    with pytest.raises(ValueError):
        sw.pca_solved(problem, 11, good[:-1])


def _row(seed, pid, floor, pca):
    return {"seed": seed, "id": pid, "floor_solved": floor, "pca_solved": pca}


def _all_rows(floor=False, pca=True):
    return [
        _row(seed, pid, floor, pca)
        for seed, world in sw.BF_FIXTURE
        for family in pg.CAPACITY
        for pid in pg.all_ids(family, world)
    ]


def test_the_reading_labels_mirror_each_other():
    rows = _all_rows()
    assert len(rows) == 64
    assert sw.bare_fails_reading(rows)["label"] == "BOTH HALVES SHOWN"
    one_blind = [dict(r, pca_solved=False) if i == 40 else r for i, r in enumerate(rows)]
    assert sw.bare_fails_reading(one_blind)["label"] == "BLIND"  # one (seed, id) is enough
    one_floor = [dict(r, floor_solved=True) if i == 3 else r for i, r in enumerate(rows)]
    assert sw.bare_fails_reading(one_floor)["label"] == "INSTRUMENT FAULT"
    assert sw.bare_fails_reading(rows[:-1])["label"] == "INCOMPLETE"


def test_the_fault_outranks_blind_and_a_floor_solve_stops_the_run(monkeypatch):
    rows = [dict(r, pca_solved=False) for r in _all_rows(floor=True)]
    assert sw.bare_fails_reading(rows)["label"] == "INSTRUMENT FAULT"
    calls = []

    def fake_floor(seed, pid):
        calls.append(pid)
        return {"floor_solved": True, "floor_fault": True}

    monkeypatch.setattr(sw, "floor_row", fake_floor)
    monkeypatch.setattr(sw, "pca_row", lambda seed, pid: {"pca_solved": True})
    rows = sw.bare_fails_rows(11, 0)
    assert len(calls) == 1 and rows[-1]["stopped"] == "INSTRUMENT FAULT"


def test_only_the_fixture_pairs_are_run_by_the_command():
    assert sw.BF_FIXTURE == ((7, 0), (8900, 1))
    with pytest.raises(ValueError):
        sw.run_bare_fails("/tmp/never.jsonl", 11, 0)


def test_the_run_uses_combined_the_cap_and_held_outputs():
    assert sw.BF_CELL == "combined" and sw.BF_CAP == 320


def test_smoke_seed_11_one_id_per_family_reads_both_halves():
    for family in pg.CAPACITY:
        pid = pg.all_ids(family, 0)[0]
        floor = sw.floor_row(11, pid)
        assert floor["cap"] == 320 and "last_accuracy" in floor
        pca = sw.pca_row(11, pid)
        assert pca["hold_outputs"] is True and pca["units"] <= cf.k_bound()
        assert pca["digest_before"] != pca["digest_after_admission"]


def test_one_perfect_floor_read_without_stability_is_an_instrument_fault(monkeypatch):
    """A's fix 1: no readout setting gets all 4 right (proof), so an all-right read is a fault."""
    from snn_data_lake.instruments import taught_campaign as tc

    def one_perfect(problem, reader, seed, epochs, **kw):
        return {"stable": False, "future_solved": False, "max_accuracy": 1.0,
                "epochs_run": 80, "accuracy_ends": [0.75] * 79 + [1.0]}  # fmt: skip

    monkeypatch.setattr(tc, "attempt", one_perfect)
    row = sw.floor_row(11, pg.all_ids("cap4", 0)[0])
    assert row["floor_solved"] is False and row["floor_fault"] is True
    monkeypatch.setattr(sw, "pca_row", lambda seed, pid: {"pca_solved": True})
    rows = sw.bare_fails_rows(11, 0)
    assert len(rows) == 1 and rows[-1]["stopped"] == "INSTRUMENT FAULT"
    clean = [dict(r, floor_fault=False) for r in _all_rows()]
    clean[5] = dict(clean[5], floor_fault=True)  # floor_solved stays False
    assert sw.bare_fails_reading(clean)["label"] == "INSTRUMENT FAULT"


def test_a_fault_row_already_written_stops_every_later_pair(monkeypatch, tmp_path):
    """A's fix 2: a fault on (7, w0) refuses the (8900, w1) command."""
    out = tmp_path / "rows.jsonl"
    monkeypatch.setattr(sw, "bare_fails_rows", lambda seed, world: [
        {"seed": seed, "world": world, "id": "x", "floor_fault": True,
         "stopped": "INSTRUMENT FAULT"}])  # fmt: skip
    sw.run_bare_fails(str(out), 7, 0)
    with pytest.raises(ValueError, match="INSTRUMENT FAULT"):
        sw.run_bare_fails(str(out), 8900, 1)


def test_a_pair_already_written_is_never_run_again(monkeypatch, tmp_path):
    out = tmp_path / "rows.jsonl"
    monkeypatch.setattr(sw, "bare_fails_rows", lambda seed, world: [
        {"seed": seed, "world": world, "id": "x", "floor_fault": False}])  # fmt: skip
    sw.run_bare_fails(str(out), 7, 0)
    with pytest.raises(ValueError, match="already"):
        sw.run_bare_fails(str(out), 7, 0)
    sw.run_bare_fails(str(out), 8900, 1)
