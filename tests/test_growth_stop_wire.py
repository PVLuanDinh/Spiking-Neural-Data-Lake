"""specs/022 T047: the growth gate is consulted at the REAL refit, a closed gate stops
GROWTH without stopping MEASUREMENT, and the gate's evidence SURVIVES a restart.

The wire is NeurogenesisSelfImprove(growth_gate=...) -> _refit consults the ONE-ARG
callable with the engine's own trajectory (the system under test reaches the criterion
through its parameter); Brain._make_neuro passes Brain._growth_gate_verdict. These tests
pin (1) a closed gate freezes the unit count while the trajectory keeps appending (the
evidence stream the gate re-opens on must keep flowing), (2) an open gate is
behaviourally identical to no gate (A/A -- the incumbent fixed schedule IS the control
arm), (3) the brain constructs its engine with the gate attached and surfaces verdicts
on state(), and (4) the trajectory tail rides growth_state_bytes so a relaunched daemon
resumes the same verdict evidence (the panel's P4b find: the substrate persisted while
the evidence governing its growth did not)."""

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)


def _run(engine, ticks=200):
    # rank 2 (2026-09-02): the engine synthesizes no stimulus of its own any more -- the live
    # path feeds it the brain's percepts; here the harness stream plays that role
    return SyntheticPerceptStream(seed=engine.seed).drive(engine, ticks)


def test_closed_gate_stops_growth_not_measurement():
    calls = {"n": 0}

    def gate(trajectory):
        calls["n"] += 1
        return False  # closed from the first consult

    eng = _run(NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu", growth_gate=gate))
    # the FIRST refit grows (an engine that has never grown ignores a closed gate: the
    # criterion has no evidence about a substrate that does not exist); every later
    # refit is measure-only, so units freeze at the first refit's count.
    assert eng.trajectory, "no refits ran"
    units = [u for _t, u, _a in eng.trajectory]
    assert units[0] > 0, "the first refit must grow (no substrate = nothing to gate)"
    assert all(u == units[0] for u in units[1:]), (
        f"a closed gate must freeze growth at the first refit's units: {units}"
    )
    assert len(eng.trajectory) >= 5, (
        f"measurement stopped with the gate: only {len(eng.trajectory)} trajectory rows "
        "-- a gate that stops the evidence stream welds itself shut"
    )
    assert calls["n"] >= len(eng.trajectory) - 1, "the gate was not consulted per refit"


def test_open_gate_is_identical_to_no_gate():
    """A/A: gate returning True must not perturb the incumbent behaviour in any way --
    same units, same accs, same trajectory ticks."""
    a = _run(NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu"))
    b = _run(
        NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu", growth_gate=lambda _t: True)
    )
    assert a.trajectory == b.trajectory, "an open gate changed the trajectory (A/A must be exact)"
    assert a.grown_units == b.grown_units


def test_trajectory_tail_survives_the_state_blob():
    """P4b: the gate's evidence rides growth_state_bytes -- a fresh engine restoring the
    blob resumes with the SAME trailing trajectory, so the growth gate is not amnesiac
    across the daemon's routine relaunches (pre-fix: restore left trajectory == [],
    resetting the gate to its 9-refit insufficient-history horizon every restart)."""
    eng = _run(NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu"), ticks=400)
    assert eng.trajectory and eng.substrate_is_retained()
    blob = eng.growth_state_bytes()
    assert blob is not None
    fresh = NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu")
    assert fresh.trajectory == []
    assert fresh.restore_growth_state(blob)
    tail = eng._traj_tail(eng.trajectory)
    assert fresh.trajectory == tail, "the restored trajectory tail differs from what was persisted"
    # and a PRE-T047 blob (no trajectory arrays) still restores, with an empty trajectory
    import io

    import numpy as np

    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        stripped = {k: z[k] for k in z.files if not k.startswith("traj_")}
    buf = io.BytesIO()
    np.savez(buf, **stripped)
    older = NeurogenesisSelfImprove(seed=7, refit_every=20, device="cpu")
    assert older.restore_growth_state(buf.getvalue())
    assert older.trajectory == [], (
        "a pre-T047 blob must restore exactly as before (empty trajectory)"
    )


def test_brain_engine_carries_the_gate_and_surfaces_verdicts():
    """The anatomy pin: Brain._make_neuro constructs the engine with the brain's verdict
    callable attached -- the wire exists at birth -- and a verdict reached through the
    brain's own callable lands on state()['growth_gate'] (P4c: the cockpit renders what
    the brain measures)."""
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0)
    if b.neuro is None:
        pytest.skip("torch tier absent in this brain build")
    assert getattr(b.neuro, "_growth_gate", None) is not None, "the engine has no growth gate"
    assert b.neuro._growth_gate.__func__ is type(b)._growth_gate_verdict, (
        "the engine's gate is not the brain's verdict callable"
    )
    # drive the verdict through the brain's own callable with a real-shaped trajectory
    assert b._growth_gate_verdict([(20, 3, 0.5), (40, 4, 0.55)]) is True
    gg = b.state()["growth_gate"]
    assert "cortex" in gg and gg["cortex"]["grow"] is True and gg["cortex"]["reason"]
    # a poisoned row is COUNTED and skipped, never raised through the tick path
    before = b._growth_feed_refusals
    assert b._growth_gate_verdict([(20, 3, 0.5), (40, 4, 0.55), (60, 5, float("nan"))]) is True
    assert b._growth_feed_refusals == before + 1
    assert b.state()["growth_gate"].get("feed_refusals") == before + 1


# -- the gate across a restart (p4b 7.7, the growth owner's rule of 2026-12-28) -------------------


class _Motion:
    """A |LP| reader whose reading is set by hand."""

    value = 0.0

    def lp(self, _region):
        return self.value


def _life(seed, refits, restart_at=(), tail=36, keep_record=True):
    """One gated run of `refits` refits on a curve that peaks and then declines, growing 3 units
    when the gate is open. At each refit in `restart_at` the process ends: the trajectory comes back
    as its saved tail, the gate as its record. Returns (verdicts, the last gate, its trajectory)."""
    import json
    import random

    from snn_data_lake.growth.growth_stop import GrowthStop, feed_and_decide

    rng, motion = random.Random(seed), _Motion()
    stop, rows, units, verdicts = GrowthStop(lp_reader=motion), [], 0, []
    for i in range(refits):
        if i in restart_at:
            saved = json.loads(json.dumps(stop.state_dict()))
            stop, rows = GrowthStop(lp_reader=motion), rows[-tail:]
            if keep_record:
                stop.load_state_dict(saved)
        motion.value = max(0.0, rng.gauss(0.0, 0.01)) + (0.3 if i in (70, 71, 72) else 0.0)
        verdict, _ = feed_and_decide(stop, rows)
        verdicts.append((verdict, stop.decisions("cortex")[-1][2]))
        units += 3 if verdict else 0
        acc = 0.5 + 0.4 * min(units, 30) / 30 - 0.004 * max(0, units - 30) + rng.gauss(0.0, 0.01)
        rows.append((20 * (i + 1), units, min(1.0, max(0.0, acc))))
    return verdicts, stop, rows


def test_a_gate_asked_before_its_first_row_comes_back_too():
    from snn_data_lake.growth.growth_stop import GrowthStop, feed_and_decide

    rows = [(20 * i, i, 0.5) for i in range(1, 4)]
    live, again = GrowthStop(lp_reader=_Motion()), GrowthStop(lp_reader=_Motion())
    feed_and_decide(live, [])
    again.load_state_dict(live.state_dict())
    for n in (1, 2, 3):
        assert feed_and_decide(live, rows[:n]) == feed_and_decide(again, rows[:n])
    assert again.state_dict() == live.state_dict() and len(again.decisions("cortex")) == 4


@pytest.mark.parametrize("seed", range(10))
def test_a_restarted_gate_gives_the_verdicts_of_one_that_never_stopped(seed):
    whole = _life(seed, 110)[0]
    assert not all(v for v, _ in whole), "the run must reach a stop"
    assert _life(seed, 110, restart_at=(5, 40, 60, 71, 90))[0] == whole


def test_a_held_stop_holds_after_a_restart_and_is_lost_without_its_record():
    held = lost = 0
    for seed in range(10):
        whole = _life(seed, 60)[0]
        if whole[-1][0]:
            continue  # open at this refit: nothing to hold
        held += 1
        assert not _life(seed, 60, restart_at=(59,))[0][-1][0]
        lost += _life(seed, 60, restart_at=(59,), keep_record=False)[0][-1][0]
    assert held >= 5 and lost >= 1, (held, lost)  # the fault this record ends


def test_the_next_refit_reaches_a_restarted_gate():
    from snn_data_lake.growth.growth_stop import GrowthStop, feed_and_decide

    _, stop, rows = _life(3, 80)
    again = GrowthStop(lp_reader=_Motion())
    again.load_state_dict(stop.state_dict())
    rows = rows[-36:]
    feed_and_decide(again, rows)
    assert again.observed("cortex") == 36 and again._hist["cortex"][-1] == rows[-1][1:]
    log = len(again.decisions("cortex"))
    feed_and_decide(again, [*rows, (9999, 40, 0.75)])
    assert again._hist["cortex"][-1] == (40, 0.75) and again.observed("cortex") == 37
    assert again.decisions("cortex")[-1][0] == 37 and len(again.decisions("cortex")) == log


def test_without_a_matching_row_the_gate_is_rebuilt_and_reads_motion_once():
    """No record, or one whose last row is not in the trajectory: the rows alone, and one |LP|
    reading (today's reading is not the older rows' reading)."""
    from snn_data_lake.growth.growth_stop import GrowthStop, feed_and_decide

    _, stop, rows = _life(3, 80)
    foreign = stop.state_dict()
    foreign["cortex"]["tick"] = 7
    for record in ({}, foreign):
        again = GrowthStop(lp_reader=_Motion())
        again.load_state_dict(record)
        feed_and_decide(again, rows[-36:])
        assert again.observed("cortex") == 36 and again._lp_hist["cortex"] == [0.0]
        assert len(again.decisions("cortex")) == 1


@pytest.mark.parametrize(
    "spoil",
    [
        lambda r: r.pop("tick"),
        lambda r: r.update(tick=-1),
        lambda r: r["lp"].append(float("nan")),
        lambda r: r["lp"].append(-0.1),
        lambda r: r["lp"].extend([0.0] * 40),
        lambda r: r["decisions"].append([10**6, False, "later than the last row"]),
        lambda r: r["decisions"].append([1, 0, "not a verdict"]),
        lambda r: r["decisions"].append("not a row"),
    ],
)
def test_a_malformed_record_is_refused_whole(spoil):
    import copy

    from snn_data_lake.growth.growth_stop import GrowthStop

    record = copy.deepcopy(_life(3, 60)[1].state_dict())
    GrowthStop().load_state_dict(copy.deepcopy(record))
    spoil(record["cortex"])
    fresh = GrowthStop()
    with pytest.raises(ValueError, match="malformed growth-stop record"):
        fresh.load_state_dict(record)
    assert fresh.state_dict() == {}


def test_the_brain_saves_the_gate_and_gives_it_back(tmp_path, monkeypatch):
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    rows = [(20 * i, min(3 * i, 60), 0.5 + 0.01 * min(i, 10) - 0.002 * i) for i in range(1, 41)]
    brain = make_brain(seed=7, persist=True)
    for n in range(1, len(rows) + 1):
        verdict = brain._growth_gate_verdict(rows[:n])
    assert verdict is False
    was = brain._growth_stop.state_dict()
    assert brain._flush_prototypes() is not False
    assert load_state(PROTOTYPES_STATE)["growth_stop"]["state"]
    again = make_brain(seed=7, persist=True)
    assert again._growth_stop is None  # built when a refit asks, and the record waits until then
    assert again._growth_gate_verdict(rows[-36:]) is False
    assert again._prototypes_restore_note is None and not again._prototypes_carried.get(
        "growth_stop"
    )
    now = again._growth_stop.state_dict()
    assert now["cortex"]["lp"] == was["cortex"]["lp"] and now["cortex"]["tick"] == 800
    assert [d[1:] for d in now["cortex"]["decisions"]] == [
        d[1:] for d in was["cortex"]["decisions"]
    ]


@pytest.mark.parametrize("bad", [(None, 0.6), (3, float("nan")), (3, 1.5)])
def test_a_refused_row_is_not_followed_by_a_good_row_taken_twice(bad):
    from snn_data_lake.growth.growth_stop import GrowthStop, feed_and_decide

    rows = [(1, 1, 0.5), (2, *bad), (3, 3, 0.6)]
    stop = GrowthStop(lp_reader=_Motion())
    assert feed_and_decide(stop, rows)[1] == 1 and stop.observed("cortex") == 3
    assert feed_and_decide(stop, [*rows, (4, 4, 0.7)])[1] == 0
    assert stop._hist["cortex"] == [(1, 0.5), (3, 0.6), (4, 0.7)]
    again = GrowthStop(lp_reader=_Motion())
    again.load_state_dict(stop.state_dict())
    assert feed_and_decide(again, [*rows, (4, 4, 0.7)])[1] == 0  # counted once, before the restart
    assert again._hist == stop._hist and again.observed("cortex") == 4
