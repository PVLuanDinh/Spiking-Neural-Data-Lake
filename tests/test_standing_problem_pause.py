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


def _off_refit_blob():
    src, _ = _gated()
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(205):  # 205 is not a multiple of refit_every: the save falls off a refit tick
        src.observe(*stream.next())
        src.tick()
    return src, stream, src.growth_state_bytes()


def _blob_with(blob, **members):
    """The blob with members replaced (None drops one): an old blob, or a planted member."""
    import io

    import numpy as np

    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    for k, v in members.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v
    out = io.BytesIO()
    np.savez(out, **d)
    return out.getvalue()


def test_od9_d_off_refit_save_restores_a_matched_pair_and_never_reads_unmatched():
    """OD-9 (d) (reviewer B note 1): the floors row's own tick rides in the blob, so a save off a
    refit tick restores a MATCHED pair: restore, refit, the reading is SOLVED or UNSOLVED, never
    UNMATCHED; and the restored floors tick names the restored trajectory row."""
    _src, stream, blob = _off_refit_blob()
    eng, prob = _gated()
    assert eng.restore_growth_state(blob)
    assert eng.floors_tick_refused is None
    assert eng.baselines[-1][0] == eng.trajectory[-1][0]
    assert GR.percept_reading(eng) in (GR.SOLVED, GR.UNSOLVED)
    for _ in range(200):
        eng.observe(*stream.next())
        eng.tick()
        if prob.readings:
            break
    assert prob.readings, "no refit passed the early returns after the restore"
    assert all(r != GR.UNMATCHED for _t, r in prob.readings)


def test_od9_d_a_floors_tick_naming_no_trajectory_row_is_refused():
    """OD-9 (d), the named (c) case: a saved floors tick that matches no restored trajectory tick
    is refused (recorded, not trusted); the floors row takes the save tick and OD-9 (b) applies."""
    import numpy as np

    _src, _stream, blob = _off_refit_blob()
    eng, _prob = _gated()
    assert eng.restore_growth_state(_blob_with(blob, floors_tick=np.array([10**6], dtype=np.int64)))
    assert eng.floors_tick_refused == 10**6
    assert GR.percept_reading(eng) == GR.UNMATCHED


def test_od9_a_restored_engine_off_a_refit_tick_grows_nothing_at_its_first_passing_refit():
    """OD-9 restored-engine red (OPEN-15 (b): no hydration), on an OLD blob (no floors_tick
    member, written before OD-9 (d)). Guard first: the restored trajectory row is unmatched. The
    first refit that passes the early returns grows nothing and appends exactly one trajectory
    row; the refit after it decides normally."""
    _src, stream, blob = _off_refit_blob()
    blob = _blob_with(blob, floors_tick=None)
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


# ---- GAP4 step 10: the budget half (turnover renewal by D-1's rule, post-fit refusal) ----------
def _opens(led):
    return [
        r
        for r in led.rows()
        if r.get("problem_id") == GR.PERCEPT_PROBLEM and r.get("op") in ("open", "teach")
    ]


def _always_unsolved(monkeypatch):
    real = GR.percept_reading
    monkeypatch.setattr(
        GR, "percept_reading", lambda e: GR.UNMATCHED if real(e) == GR.UNMATCHED else GR.UNSOLVED
    )


def test_d1_r2_one_opening_row_per_crossing_with_its_allowance(tmp_path, monkeypatch):
    """D1-R2: crossing a grid boundary unsolved writes exactly one opening row, allowance
    refit_holdout(n) at that refit and C at opening; a refit inside the same episode writes none."""
    from snn_data_lake.growth.ng_snn import episode_boundary, refit_holdout

    _always_unsolved(monkeypatch)
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng, prob = _gated(ledger=led)
    stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    for _ in range(600):
        eng.observe(*stream.next())
        eng.tick()
    rows = _opens(led)
    assert rows and len(rows) == len(prob.events)
    assert [r["c_at_open"] for r in rows] == [e["c_at_open"] for e in prob.events]
    for r in rows:  # each opening sits at the first refit at or after a boundary
        c = r["c_at_open"]
        assert any(
            episode_boundary(k, eng.buffer_cap) <= c < episode_boundary(k, eng.buffer_cap) + 20
            for k in range(1, 40)
        )
        assert r["budget"] == refit_holdout(min(c, eng.buffer_cap))
    assert len({r["c_at_open"] for r in rows}) == len(rows), "two rows in one episode"


def test_red5a_a_turnover_read_while_solved_draws_no_budget(tmp_path, monkeypatch):
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng, prob = _gated(ledger=led)
    monkeypatch.setattr(
        GR,
        "percept_reading",
        lambda e: GR.SOLVED if e.trajectory else GR.UNSOLVED,  # solved from the first row on
    )
    SyntheticPerceptStream(seed=SEED).drive(eng, 600)
    assert prob._last_k > 1, "no boundary was crossed while solved"
    assert len(_opens(led)) <= 1, "a SOLVED turnover drew a budget"


def test_d1_r4_r5_cumulative_spend_binds_and_unspent_allowance_lapses(tmp_path):
    """D1-R5 (and r21's constructed cumulative-binding red): batches that each fit but together
    cross the allowance -- the crossing batch is refused whole. D1-R4: the next episode starts at
    zero spend with its own allowance (nothing carries over)."""
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng, prob = _gated(ledger=led)
    prob.mode = "grid"
    prob._open(15, {"mode": "grid", "c_at_open": 15, "lapsed_unopened": 0})  # refit_holdout(15) = 5
    assert (prob.allowance, prob.spend) == (5.0, 0)
    assert prob.slot("post", 3) is True and prob.spend == 3
    assert prob.slot("post", 3) is False and eng.slot_cause == "budget" and prob.spend == 3
    assert prob.slot("post", 2) is True and prob.spend == 5
    prob._open(30, {"mode": "grid", "c_at_open": 30, "lapsed_unopened": 0})
    assert (prob.allowance, prob.spend) == (10.0, 0)
    rec = led.ledger(GR.PERCEPT_PROBLEM)
    assert (rec.budget, rec.spend_since_teach, rec.spend_units) == (10.0, 0, 5)


def test_planted_allowance_refuses_the_whole_first_batch(tmp_path):
    """The planted-allowance refusal control: an allowance below the batch refuses it whole; the
    refit adopts nothing and records cause "budget"."""
    eng, prob = _gated()
    real = prob._open

    def tiny(n, report):
        real(n, report)
        prob.allowance = 0.5  # planted: below any batch

    prob._open = tiny
    SyntheticPerceptStream(seed=SEED).drive(eng, 200)
    causes = Counter(r["cause"] for r in eng.refit_records)
    assert causes["budget"] >= 1 and eng._model is None


def test_d1_r6_a_pruned_candidate_refunds_no_spend(tmp_path):
    led = Ledger(str(tmp_path / "l.bin"), None)
    eng, prob = _gated(ledger=led)
    stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    for _ in range(1500):
        eng.observe(*stream.next())
        eng.tick()
        if eng.last_commit and eng.last_commit.get("pruned"):
            break
    assert eng.last_commit and eng.last_commit["pruned"] > 0, "no candidate was pruned"
    spend = led.ledger(GR.PERCEPT_PROBLEM).spend_units
    assert spend == sum(int(r["units"]) for r in led.rows() if r.get("op") == "spend")
    assert spend >= len(led.units()), "spend fell below the units it admitted"


def _restarted(src, ledger=None):
    eng, prob = _gated(ledger=ledger)
    assert eng.restore_growth_state(src.growth_state_bytes()), eng.growth_refused
    return eng, prob


def test_d1_r8_r9c_a_restart_opens_nothing_before_sixty_new_transitions(tmp_path, monkeypatch):
    """D1-R8 / D1-R9c: after a restart the opening rule runs in restart mode; a refit right after
    the restart, and any refit before RESTART_SPACING new transitions, opens nothing."""
    _always_unsolved(monkeypatch)
    led = Ledger(str(tmp_path / "l.bin"), None)
    src, _ = _gated(ledger=led)
    stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    for _ in range(300):
        src.observe(*stream.next())
        src.tick()
    n_open = len(_opens(led))
    eng, prob = _restarted(src, led)
    eng.ticks = 300
    for _ in range(GR.RESTART_SPACING - 1):
        eng.observe(*stream.next())
        eng.tick()
    assert prob.mode == "restart" and len(_opens(led)) == n_open
    for _ in range(40):
        eng.observe(*stream.next())
        eng.tick()
    assert len(_opens(led)) == n_open + 1, "restart mode never opened after the spacing"
    row = _opens(led)[-1]
    assert row["mode"] == "restart" and row["report_only"]["since_restart"] >= GR.RESTART_SPACING
    assert "c0_lower_bound" in row["report_only"]  # D1-R10: labelled, report-only


def test_d1_r9_restarts_never_give_more_chances_than_an_uninterrupted_run(tmp_path, monkeypatch):
    """D1-R9 / D1-R9b: on the same transition stream, with the reading held UNSOLVED (so openings
    equal chances), runs restarted once and three times never open more episodes than the
    uninterrupted run; B's case (a long solved stretch, then a restart) opens at most one episode
    in the next 100 transitions."""
    _always_unsolved(monkeypatch)

    def run(cuts, total=900):
        led = Ledger(str(tmp_path / f"l{len(cuts)}.bin"), None)
        eng, prob = _gated(ledger=led)
        stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
        for t in range(total):
            if t in cuts:
                ticks = eng.ticks
                eng, prob = _restarted(eng, led)
                eng.ticks = ticks
            eng.observe(*stream.next())
            eng.tick()
        return len(_opens(led))

    whole = run(set())
    assert run({300}) <= whole and run({200, 450, 700}) <= whole
    led = Ledger(str(tmp_path / "b.bin"), None)
    src, _ = _gated(ledger=led)
    SyntheticPerceptStream(seed=SEED).drive(src, 260)
    n = len(_opens(led))
    eng, _p = _restarted(src, led)
    eng.ticks = 260
    SyntheticPerceptStream(seed=SEED + 1).drive(eng, 100)
    assert len(_opens(led)) - n <= 1


def test_d1_r10_no_rule_reads_the_report_only_counts():
    """D1-R10 (static): the restart-mode report fields are written in one place and read by none."""
    import pathlib

    src = pathlib.Path(GR.__file__).parents[1]
    hits = [
        p.name
        for p in src.rglob("*.py")
        if "c0_lower_bound" in p.read_text(encoding="utf-8")
        or "since_restart" in p.read_text(encoding="utf-8")
    ]
    assert hits == ["grower.py"]
    text = pathlib.Path(GR.__file__).read_text(encoding="utf-8")
    assert text.count('"c0_lower_bound"') == 1 and text.count('"since_restart"') == 1


def test_the_standing_slot_installs_over_a_brain_on_a_throwaway_home():
    """Reviewer A G1: the step-11 guard is keyed on the lake, not the store kind. A Brain's owner
    store inside a throwaway home installs the slot."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = make_brain(seed=7, persist=True)
        try:
            prob = GR.PerceptProblem(b.neuro).install()
            assert b.neuro.admission == prob.slot
        finally:
            b.close()


def test_the_standing_slot_refuses_an_owner_store_on_the_live_home(monkeypatch):
    """D-1 record 6 C (reviewer A G1): no percept budget row on the live home's lake before step
    11. The live home is pointed at the Brain's home (simulated); the install refuses and the
    engine keeps no admission slot."""
    import os

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = make_brain(seed=7, persist=True)
        try:
            lake_dir = os.path.dirname(os.path.realpath(b.neuro.unit_ledger._store._bin.path))
            monkeypatch.setattr(home, "_default_live_home", lambda: lake_dir)
            with pytest.raises(GR.AdmissionRefused, match="step 11"):
                GR.PerceptProblem(b.neuro).install()
            assert b.neuro.admission is None
        finally:
            monkeypatch.undo()
            b.close()


def test_an_explicit_path_ledger_on_the_live_home_refuses(tmp_path, monkeypatch):
    """Reviewer A G1, the other half: an explicit-path Ledger is refused on the live home at
    construction (_refuse_path), so it can never carry the slot there."""
    from snn_data_lake.substrate import home

    monkeypatch.setattr(home, "_default_live_home", lambda: str(tmp_path))
    with pytest.raises(home.LiveHomeRefused):
        Ledger(str(tmp_path / "l.bin"), None)


def test_od9_d_saves_the_floors_row_matching_the_last_trajectory_row():
    """Reviewer B low note on f83b6e39: when the last refit wrote a floors row and no trajectory
    row, the save carries the floors row whose tick is trajectory[-1]'s, so the restore lands on a
    matched pair (not on (b) for an unnamed reason)."""
    import io

    import numpy as np

    src, _stream, _blob = _off_refit_blob()
    t_last = src.trajectory[-1][0]
    src.baselines.append((t_last + 3, 0.99, 0.99))  # planted: a floors row with no trajectory row
    blob = src.growth_state_bytes()
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        assert int(z["floors_tick"][0]) == t_last and float(z["base_majority"][0]) != 0.99
    eng, _prob = _gated()
    assert eng.restore_growth_state(blob)
    assert eng.floors_tick_refused is None
    assert GR.percept_reading(eng) in (GR.SOLVED, GR.UNSOLVED)


# ---- r21 3.3 / section 10 row 10: the starvation detector's controls (method condition 2) ----
def _planted_tiny(prob):
    real = prob._open

    def tiny(n, report):
        real(n, report)
        prob.allowance = 0.5  # planted: below any batch

    prob._open = tiny


def test_starvation_positive_control_a_never_grown_engine_refused_past_180_reads_seen():
    """A never-grown engine whose planted allowance refuses every refit, driven past recorded
    n = 180, must read "seen"; before 180 the same refusals are not the starvation case."""
    assert GR.STARVATION_N == 180 == 3 * GR.RESTART_SPACING
    eng, prob = _gated()
    _planted_tiny(prob)
    stream = SyntheticPerceptStream(seed=SEED)
    stream.drive(eng, 150)
    early = list(eng.refit_records)
    assert eng._model is None and any(r["cause"] == "budget" for r in early)
    assert all(r["n"] < 180 for r in early) and not GR.starvation_seen(early)
    assert GR.starvation_reading(early) == (0, "NOT EXERCISED")  # never "not seen"
    stream.drive(eng, 250)
    assert eng._model is None and not eng.trajectory
    hits = [r for r in eng.refit_records if r["cause"] == "budget" and r["n"] >= 180]
    assert hits and not any(r["retained"] for r in hits)
    assert GR.starvation_seen(eng.refit_records)
    eligible, reading = GR.starvation_reading(eng.refit_records)
    assert reading == "SEEN" and eligible >= len(hits)


def test_starvation_negative_twin_the_same_refusal_with_a_retained_model_reads_not_seen():
    eng, prob = _gated()
    stream = SyntheticPerceptStream(seed=SEED, shuffle_transitions=True)
    for _ in range(3000):  # grow a model first, under the real allowance
        eng.observe(*stream.next())
        eng.tick()
        if eng._model is not None and len(eng._buf_x) >= 180:
            break
    assert eng._model is not None
    _planted_tiny(prob)
    prob.allowance = 0.5
    before = len(eng.refit_records)
    for _ in range(3000):
        eng.observe(*stream.next())
        eng.tick()
        if any(r["cause"] == "budget" for r in eng.refit_records[before:]):
            break
    hits = [r for r in eng.refit_records[before:] if r["cause"] == "budget"]
    assert hits, "the twin never met a budget refusal: the control is vacuous"
    assert all(r["retained"] and r["n"] >= 180 for r in hits)
    assert GR.starvation_reading(eng.refit_records) == (0, "NOT EXERCISED")  # all retained
    quiet = [{**hits[0], "retained": False, "cause": "other"}]  # eligible, no budget refusal
    assert GR.starvation_reading(quiet) == (1, "NOT SEEN")
    planted = [{**hits[0], "retained": False}]  # the one field decides it
    assert GR.starvation_seen(planted) and not GR.starvation_seen([{**planted[0], "n": 179}])


@pytest.fixture(autouse=True)
def _t5_live():
    """These tests exercise the T5 commit path, which ships DORMANT (grower.T5_COMMIT_LIVE)."""
    from snn_data_lake.growth import grower

    shipped = grower.T5_COMMIT_LIVE
    grower.T5_COMMIT_LIVE = True
    yield
    grower.T5_COMMIT_LIVE = shipped
