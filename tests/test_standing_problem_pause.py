"""GAP4 build step 8: the predicate half of the standing problem's pause (r21-FROZEN,
docs/handoff/gap4/, sections 1.1-1.5 and 4: reds 1, 2, 3 with its mutant, the OD-9 reds, 5d, and
the per-refit records).
Throwaway engines and explicit Ledgers only; the live lake is never read."""

from collections import Counter

import pytest

from snn_data_lake.growth import grower as GR
from snn_data_lake.growth import ng_snn
from snn_data_lake.growth.growth_loop import Ledger, LedgerError
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)

SEED = 7  # r21 4.0: the harness stream's seed


def _gated(seed=SEED, ledger=None):
    eng = NeurogenesisSelfImprove(seed=seed, device="cpu")
    eng.unit_ledger = ledger
    return eng, GR.PerceptProblem(eng).install()


def _fit_ticks(monkeypatch, eng):
    ticks = []
    real = ng_snn.NGSNN.fit

    def fit(self, *a, **k):
        ticks.append(eng.ticks)
        return real(self, *a, **k)

    monkeypatch.setattr(ng_snn.NGSNN, "fit", fit)
    return ticks


def test_red1_unsolved_with_a_retained_model_grows_labelled_units(tmp_path):
    """Red 1, structure-free condition: at a refit with a retained model whose previous held-out
    accuracy is at or below the larger floor, the engine grows at least one labelled, journaled unit
    (the never-grown first refit is reported apart and does not count)."""
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng, prob = _gated(ledger=led)
    stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    hits = []
    for _ in range(3000):
        before = int(eng._model.W.shape[0]) if eng._model is not None else None
        n_rec = len(eng.refit_records)
        eng.observe(*stream.next())
        eng.tick()
        if len(eng.refit_records) > n_rec and before is not None:
            rec = eng.refit_records[-1]
            if prob.readings and prob.readings[-1][1] == GR.UNSOLVED and rec["added"] > 0:
                hits.append(rec)
                break
    assert hits, "red 1 not reached: no UNSOLVED refit with a retained model grew a unit"
    born = {r["unit_id"] for r in led.units()}
    assert hits[0]["added"] > 0 and born


def test_red2_solved_refuses_at_the_pre_fit_ask_without_a_fit(monkeypatch):
    """Red 2 (existence): on a SOLVED reading with a retained model the pre-fit ask refuses, no fit
    runs, exactly one measurement-only trajectory row is appended, and no unit grows. The
    structure-free SOLVED rate is printed beside it for description only."""
    eng, prob = _gated()
    fits = _fit_ticks(monkeypatch, eng)
    stream = SyntheticPerceptStream(seed=SEED)
    found = None
    for _ in range(3000):
        n_traj = len(eng.trajectory)
        units = None if eng._model is None else int(eng._model.W.shape[0])
        eng.observe(*stream.next())
        eng.tick()
        if prob.readings and prob.readings[-1] == (eng.ticks, GR.SOLVED) and units is not None:
            found = (n_traj, units)
            break
    assert found, "red 2 not reached on the structured condition"
    n_traj, units = found
    assert eng.refit_records[-1]["cause"] == "predicate"
    assert eng.ticks not in fits, "a SOLVED refusal cost a fit"
    assert len(eng.trajectory) == n_traj + 1 and eng.trajectory[-1][0] == eng.ticks
    rec = eng.refit_records[-1]  # grows nothing; the T5 commit before the ask may still prune
    assert rec["added"] == 0 and int(eng._model.W.shape[0]) == units - rec["pruned"]
    free, fprob = _gated()
    SyntheticPerceptStream(seed=SEED, shuffle_transitions=True).drive(free, 1500)
    print("structure-free readings (description only):", Counter(r for _, r in fprob.readings))


def _red3(monkeypatch, mutant=False):
    eng, prob = _gated()
    if mutant:  # the measurement-only append is skipped: the last row freezes
        monkeypatch.setattr(type(eng), "_row_for_kept_model", lambda self, *a: None)
    fits = _fit_ticks(monkeypatch, eng)
    first = SyntheticPerceptStream(seed=SEED)
    refused_rows_ok = True
    switched = None
    for _ in range(3000):
        n_traj = len(eng.trajectory)
        eng.observe(*first.next())
        eng.tick()
        rec = eng.refit_records[-1] if eng.refit_records else None
        if rec and rec["tick"] == eng.ticks and rec["cause"] == "predicate" and rec["retained"]:
            refused_rows_ok &= len(eng.trajectory) == n_traj + 1
            switched = eng.ticks
            break
    assert switched, "no SOLVED refusal on the structured condition (a stream null, r21 8)"
    second = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    for _ in range(eng.buffer_cap):  # one further full buffer after the switch (r21 9.2)
        n_traj = len(eng.trajectory)
        eng.observe(*second.next())
        eng.tick()
        rec = eng.refit_records[-1] if eng.refit_records else None
        if rec and rec["tick"] == eng.ticks and rec["cause"] in ("predicate", "gate"):
            refused_rows_ok &= len(eng.trajectory) == n_traj + 1
        if (
            prob.readings
            and prob.readings[-1] == (eng.ticks, GR.UNSOLVED)
            and eng.ticks in fits
            and eng.ticks > switched
        ):
            return refused_rows_ok, True
    return refused_rows_ok, False


def test_red3_the_pause_re_opens_after_the_stream_changes(monkeypatch):
    """Red 3 (OD-14 (b)): structured first, structure-free from the first tick after a refused
    SOLVED refit; (1) every refused refit with a retained model appends exactly one row; (2) a later
    refit reading at or below the larger floor admits at the pre-fit ask and fits."""
    rows_ok, reopened = _red3(monkeypatch)
    assert rows_ok, "a refused refit did not append exactly one measurement-only row"
    assert reopened, "the pause did not re-open within one buffer after the switch"


def test_red3_mutant_skipping_the_measurement_row_never_re_opens(monkeypatch):
    """Red 3's own reachability: with the measurement-only append skipped, assertion (2) fails."""
    _rows_ok, reopened = _red3(monkeypatch, mutant=True)
    assert not reopened


def test_od9_a_planted_unmatched_row_refuses_and_the_next_refit_reads_matched():
    """OD-9 (b): a trajectory row with no floors row at its tick reads UNMATCHED (a third reading,
    not a flip); growth is refused, the measurement-only branch appends a matched pair at one tick,
    and the next refit decides normally."""
    eng, prob = _gated()
    stream = SyntheticPerceptStream(seed=SEED)
    stream_drive = 200
    for _ in range(stream_drive):
        eng.observe(*stream.next())
        eng.tick()
    assert eng.trajectory and eng._model is not None
    t, u, a = eng.trajectory[-1]
    eng.trajectory[-1] = (t + 1, u, a)  # planted: no floors row at this tick
    assert GR.percept_reading(eng) == GR.UNMATCHED
    units = int(eng._model.W.shape[0])
    for _ in range(eng.refit_every):
        eng.observe(*stream.next())
        eng.tick()
    assert prob.readings[-1] == (eng.ticks, GR.UNMATCHED)
    assert eng.refit_records[-1]["cause"] == "unmatched"
    assert int(eng._model.W.shape[0]) == units
    assert GR.percept_reading(eng) in (GR.SOLVED, GR.UNSOLVED), "the pair is not matched"


def test_od9_a_restored_engine_off_a_refit_tick_grows_nothing_at_its_first_passing_refit():
    """OD-9 restored-engine red (OPEN-15 (b): no hydration). Guard first: the restored trajectory
    row is unmatched. The first refit that passes the early returns grows nothing and appends
    exactly one trajectory row; the refit after it decides normally."""
    src, _ = _gated()
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(205):  # 205 is not a multiple of refit_every: the save falls off a refit tick
        src.observe(*stream.next())
        src.tick()
    blob = src.growth_state_bytes()
    eng, prob = _gated()
    assert eng.restore_growth_state(blob)
    assert GR.percept_reading(eng) == GR.UNMATCHED, "guard: the restored row should be unmatched"
    units = int(eng._model.W.shape[0])
    first = None
    for _ in range(200):
        n_traj = len(eng.trajectory)
        eng.observe(*stream.next())
        eng.tick()
        if prob.readings and first is None:
            first = (n_traj, eng.ticks)
            assert prob.readings[-1] == (eng.ticks, GR.UNMATCHED)
            assert len(eng.trajectory) == n_traj + 1 and int(eng._model.W.shape[0]) == units
        elif first is not None and len(prob.readings) >= 2:
            assert prob.readings[-1][1] in (GR.SOLVED, GR.UNSOLVED)
            return
    raise AssertionError("no refit passed the early returns after the restore")


def test_red5d_no_solved_row_reaches_the_store_for_the_standing_problem(tmp_path):
    led = Ledger(str(tmp_path / "l.bin"), None)
    led.new_teaching(GR.PERCEPT_PROBLEM, budget=9)
    n = len(led.rows())
    with pytest.raises(LedgerError, match="SOLVED"):
        led.record_attempt(GR.PERCEPT_PROBLEM, True)
    with pytest.raises(LedgerError, match="SOLVED"):
        led.set_state(GR.PERCEPT_PROBLEM, "SOLVED")
    assert len(led.rows()) == n
    led.record_attempt(GR.PERCEPT_PROBLEM, False)  # an unsolved attempt is still a row
    assert len(led.rows()) == n + 1 and led.ledger(GR.PERCEPT_PROBLEM).state == "OPEN"


def test_the_per_refit_records_reproduce_a_planted_refusal_pattern(tmp_path):
    """The step 7 records' planted red: a slot that refuses every other refit is reproduced exactly
    in the records (cause, added = 0 on refused refits), and the added counts sum to the birth rows
    the ledger holds."""
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    eng.unit_ledger = led
    asks = {"n": 0}

    def slot(ask, n):
        if ask != "pre":
            return True
        asks["n"] += 1
        if asks["n"] % 2 == 0:
            eng.slot_cause = "predicate"
            return False
        return True

    eng.admission = slot
    SyntheticPerceptStream(seed=SEED, shuffle_transitions=True).drive(eng, 800)
    recs = eng.refit_records
    assert len(recs) == asks["n"] > 4
    for i, r in enumerate(recs, start=1):
        if i % 2 == 0:
            assert r["cause"] == "predicate" and r["added"] == 0 and not r["replaced"]
        else:
            assert r["cause"] is None
    assert sum(r["added"] for r in recs) == len(led.units())
