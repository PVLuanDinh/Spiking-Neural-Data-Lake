"""G10 capacity family latency why-look (criteria r1, report only). The overlay records only; the
identity check against a plain `arm_run` row is what proves it. Smoke reads use seed 11 only."""

import json

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import g10_latency_look as ll
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg


@pytest.fixture
def seed11(monkeypatch):
    real = gl.seed_block
    monkeypatch.setattr(gl, "seed_block", lambda b=gl.SEED_BLOCK: b if b == (11, 12) else real(b))
    return (11, 12)


def test_flattened_keys_differ_from_the_real_keys_in_timing_only():
    real = [(("f", 0, 3), ("g", 0, 2), ("g", 1, None)), (("f", 0, 1), ("g", 0, 5), ("g", 1, 4))]
    flat = ll.flatten(real)
    assert flat == [
        (("f", 0, 3), ("g", 0, 1), ("g", 1, None)),
        (("f", 0, 1), ("g", 0, 1), ("g", 1, 1)),
    ]
    for r, f in zip(real, flat, strict=True):  # same keys, same firing, only the time changed
        assert [(k[0], k[1], k[2] is None) for k in r] == [(k[0], k[1], k[2] is None) for k in f]


def test_the_label_table_is_fixed_before_data():
    ll.selfcheck()


def test_the_overlay_records_only_the_replayed_row_equals_a_plain_run(seed11):
    pid = pg.all_ids("cap4r", 0)[0]
    plain = sw.arm_run(11, pid, "TARGETED", block=seed11, epochs=40)
    spent = json.loads(json.dumps(plain))
    out = ll.replay(11, pid, spent, block=seed11, epochs=40)
    assert out["identical"] is True and out["differing_fields"] == []
    assert sw._arm_recorder().__name__ == "ArmRecorder"  # the swap is undone


def test_a_spent_row_differing_in_one_field_reads_not_identical_and_nothing_is_read(seed11):
    pid = pg.all_ids("cap4r", 0)[0]
    spent = json.loads(json.dumps(sw.arm_run(11, pid, "TARGETED", block=seed11, epochs=40)))
    spent["stop_reason"] = "planted"
    out = ll.replay(11, pid, spent, block=seed11, epochs=40)
    assert out["identical"] is False and out["differing_fields"] == ["stop_reason"]
    assert "read" not in out
    assert out["label"] in (ll.NOT_IDENTICAL, ll.NOT_READ)


def test_a_crash_reads_not_read(monkeypatch, seed11):
    def boom(*a, **k):
        raise RuntimeError("planted")

    monkeypatch.setattr(sw, "arm_run", boom)
    out = ll.replay(11, pg.all_ids("cap4r", 0)[0], {}, block=seed11, epochs=1)
    assert out["label"] == ll.NOT_READ and "planted" in out["crash"]


def test_measure_on_a_solved_witness_learner_reads_every_item_right_and_finds_no_real_witness():
    """PC-A's witness units read every item right: real keys carry no exact Farkas witness."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.readout.posed_problem import units_from_rows

    items = cf.items(pg.all_ids("cap4r", 0)[0])
    units, _ = cf.witness(cf.incumbent(), items, [])
    learner = _detached_copy(cf.incumbent())
    cf._port(learner, units)
    seg = tuple(units_from_rows(learner._g9_context["units"], len(learner.responses)))
    m = ll.measure(learner, seg, items)
    assert m["reader_all_right"] is True and m["real_witness"] is None
    assert len(m["latencies"]) == 4 and all(len(r) == len(seg) for r in m["latencies"])
    assert m["fires_on"] == [[i for i in range(4) if m["latencies"][i][j] is not None]
                             for j in range(len(seg))]  # fmt: skip


def test_the_runner_refuses_an_existing_rows_file(tmp_path):
    out = tmp_path / "rows.jsonl"
    out.write_text("")
    with pytest.raises(SystemExit, match="REFUSED"):
        ll.run([], out)


def test_measure_leaves_the_learner_state_digest_unchanged():
    """The seed-11 smoke never solves, so the replay above never calls `measure` mid-run; this pins
    that `measure` changes nothing on the learner (full state digest: attributes, stack, RNG)."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.readout.posed_problem import units_from_rows

    items = cf.items(pg.all_ids("cap4", 0)[0])
    units, _ = cf.witness(cf.incumbent(), items, [])
    learner = _detached_copy(cf.incumbent())
    cf._port(learner, units)
    seg = tuple(units_from_rows(learner._g9_context["units"], len(learner.responses)))
    before = sw.state_digest(sw.learner_state(learner))
    ll.measure(learner, seg, items)
    assert sw.state_digest(sw.learner_state(learner)) == before


def test_a_read_whose_digest_moved_around_measure_reads_not_read():
    ok = {"reader_all_right": True, "real_witness": None, "flat_witness": 4,
          "units_unequal_latency": 1, "digest_before": "x", "digest_after": "x"}  # fmt: skip
    assert ll.label(True, ok) == ll.SEPARATES
    assert ll.label(True, {**ok, "digest_after": "y"}) == ll.NOT_READ


# ---- dated amendment 1 (all 64 TARGETED + 64 SHAM runs, read at each run's end) ----


def test_per_unit_lift_counts_a_one_item_timing_shift_and_not_a_flat_firing_set():
    """A unit firing on all four items lifts by latency when one item's time differs (a singleton
    set, k* = 1) and never in the firing-set form (fires on all four = no feature)."""
    frozen = [cf.incumbent()]
    learner = frozen[0]
    items = cf.items(pg.all_ids("cap4r", 0)[0])
    from snn_data_lake.growth import capacity_certificate as cc

    base = [cc.lift_keys(r) for r in cc.item_ranks(learner, [t for t, _ in items])]
    ys = [learner.responses.index(y) for _, y in items]
    n = len(learner.responses)
    assert ll.unit_lifts(base, [5, 5, 5, 6], ys, n) is True
    assert ll.unit_lifts(base, [5, 5, 5, 5], ys, n) is False
    assert ll.unit_lifts(base, [1, 1, 1, None], ys, n) is True  # same singleton by firing
    assert ll.unit_lifts(base, [5, 5, 6, 6], ys, n) is ll.unit_lifts(
        base, [1, 1, None, None], ys, n
    )


def test_the_all_runs_read_is_taken_at_run_end_and_rows_carry_the_identity(seed11):
    pid = pg.all_ids("cap4", 0)[0]
    spent = json.loads(json.dumps(sw.arm_run(11, pid, "SHAM", block=seed11, epochs=20)))
    out = ll.replay_end(11, pid, "SHAM", spent, block=seed11, epochs=20)
    assert out["identical"] is True and out["arm"] == "SHAM"
    m = out["read"]
    assert m["read_point"] == "run end"
    assert m["digest_before"] == m["digest_after"]
    assert (
        m["digest_last_attempt_end"] == m["digest_before"]
    )  # nothing moved after the last attempt
    assert len(m["unit_lifts_real"]) == len(m["unit_lifts_flat"]) == spent["admitted"]
    assert sw._arm_recorder().__name__ == "ArmRecorder"


def test_the_all_runs_reading_counts_both_forms_per_arm():
    def read(real, flat, run_real, run_flat, right=True):
        return {"unit_lifts_real": real, "unit_lifts_flat": flat, "run_lift_real": run_real,
                "run_lift_flat": run_flat, "reader_all_right": right}  # fmt: skip

    rows = [
        {"arm": "TARGETED", "identical": True, "solved": True,
         "read": read([True, False], [False, False], True, False)},
        {"arm": "TARGETED", "identical": True, "solved": True,  # joint lifting: not a fault
         "read": read([False, False], [False, False], True, False)},
        {"arm": "TARGETED", "identical": True, "solved": True,  # fault: run-level witness
         "read": read([False], [False], False, False, right=False)},
        {"arm": "SHAM", "identical": True, "solved": False,  # lift present, not learned
         "read": read([False, False], [False, False], True, True)},
        {"arm": "SHAM", "identical": False, "solved": False},
    ]  # fmt: skip
    r = ll.all_runs_reading(rows)
    t = r["TARGETED"]
    assert (t["runs_read"], t["units"], t["lifting_latency"], t["lifting_firing_set"]) == (
        3,
        5,
        1,
        0,
    )
    assert (t["runs_set_lifts_latency"], t["set_lift_latency"]) == (2, 1)
    assert (t["solved_faults"], t["solved_reader_misses"], t["lift_present_not_learned"]) == (
        1,
        1,
        0,
    )
    s = r["SHAM"]
    assert (s["not_identical"], s["lift_present_not_learned"]) == (1, 1)
    assert (s["set_lift_latency"], s["set_lift_firing"], s["solved_faults"]) == (1, 1, 0)


def test_run_level_lift_is_the_whole_unit_set_on_the_frozen_lift():
    """Fold 1: the run-level flag is the real/flattened keys with every unit together."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.readout.posed_problem import units_from_rows

    items = cf.items(pg.all_ids("cap4", 0)[0])
    units, _ = cf.witness(cf.incumbent(), items, [])
    learner = _detached_copy(cf.incumbent())
    cf._port(learner, units)
    seg = tuple(units_from_rows(learner._g9_context["units"], len(learner.responses)))
    m = ll.measure(learner, seg, items)
    assert m["run_lift_real"] is True  # PC-A's witness set separates the items
    assert m["run_lift_real"] == (m["real_witness"] is None)
    assert m["run_lift_flat"] == (m["flat_witness"] is None)
    m0 = ll.measure(_detached_copy(cf.incumbent()), (), items)
    assert m0["run_lift_real"] is False and m0["run_lift_flat"] is False  # no units: CAPACITY
