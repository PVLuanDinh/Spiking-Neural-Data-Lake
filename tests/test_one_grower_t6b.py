"""One-grower T6b: the Grower is the one constructor of taught loops (one-grower-t6-fold-1205.md
section 7). Throwaway lakes and throwaway homes only."""

import ast
import gc as _gc
from contextlib import contextmanager
from pathlib import Path

import pytest

from snn_data_lake.growth import column_batch, grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import AdmissionRefused, Grower
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SRC = Path(gl.__file__).resolve().parents[1]
DEV_SEED, BRAIN_SEED, PID = 9000, 9900, "ii.xor"
TRAIN = {**gc.TRAIN, "epochs": 2}  # fixture: fewer trace-training epochs, for speed


def _admission(seed):
    return gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=seed,
    )


def _ledger(path):
    return gl.Ledger(path, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def _arm():
    return gc.ArmLearner(
        tp.canonical_incumbent(DEV_SEED), tp.PROBLEMS[PID], DEV_SEED, t_post_g=gc.T_POST_G
    )


def test_the_batch_is_read_from_the_unit_arm_at_one_site():
    assert [grower.unit_batch(a, 8) for a in ("BATCH9", "COL", "SINGLE")] == [9, 9, 1]
    with pytest.raises(ValueError):
        grower.unit_batch("NINE", 8)
    readers = [
        p.relative_to(SRC).as_posix()
        for p in SRC.rglob("*.py")
        if "batch_size(" in p.read_text(encoding="utf-8")
        and "def batch_size(" not in p.read_text(encoding="utf-8")
        and any(
            isinstance(n, ast.Call) and getattr(n.func, "id", None) == "batch_size"
            for n in ast.walk(ast.parse(p.read_text(encoding="utf-8")))
        )
    ]
    assert readers == ["growth/grower.py"]
    assert column_batch.batch_size("BATCH9", column_batch.K_PRIMARY) == 9


def test_no_taught_loop_is_constructed_in_src_outside_the_grower():
    sites = []
    for p in SRC.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if "GrowthLoop" not in text:
            continue
        for n in ast.walk(ast.parse(text)):
            name = (
                getattr(n.func, "id", getattr(n.func, "attr", None))
                if isinstance(n, ast.Call)
                else None
            )
            if name == "GrowthLoop":
                sites.append(p.relative_to(SRC).as_posix())
    # growth_loop.py's own bare self-check (`main`) is the definition's file, not a caller
    assert sorted(set(sites) - {"growth/growth_loop.py"}) == ["growth/grower.py"]


def test_run_arm_through_the_grower_writes_the_rows_a_bare_loop_writes(tmp_path):
    """Dev seed 9000 (already exposed; a fixture here, no reading): the arm runner's ledger rows
    equal a bare GrowthLoop's, row for row, apart from the grower's one `taught_pose` row."""
    bare_arm, bare = _arm(), _ledger(tmp_path / "bare.bin")
    state = (
        gl.GrowthLoop(
            bare_arm,
            PID,
            bare,
            gc.targeted_source(bare_arm, train=TRAIN, k=1),
            9,
            gated=True,
            epochs=2,
            n_codes=tp.PROBLEMS[PID].n_teach_codes(DEV_SEED),
            admission=_admission(DEV_SEED),
            resolve_problem=lambda pid: pid == PID,
        )
        .run()
        .state
    )
    arm, held = _arm(), _ledger(tmp_path / "held.bin")
    out = gc.run_arm(
        "TARGETED",
        arm,
        held,
        source=gc.targeted_source(arm, train=TRAIN, k=1),
        admission=_admission(DEV_SEED),
        epochs=2,
    )
    assert out["state"] == state
    pose = [r for r in held.rows() if r.get("kind") == grower.POSE_KIND]
    assert [r for r in held.rows() if r.get("kind") != grower.POSE_KIND] == bare.rows()
    assert len(bare.units()) >= 9 and len(pose) == 1
    assert (pose[0]["unit_arm"], pose[0]["k"], pose[0]["batch"]) == ("BATCH9", 8, 9)
    assert pose[0]["values"] == {"first": 52, "beta": None, "k_max": 3}


def test_a_ledger_only_grower_has_no_percept_and_holds_an_id_once(tmp_path):
    g = Grower.over_ledger(_ledger(tmp_path / "l.bin"))
    kw = dict(unit_arm="SINGLE", k=8, admission=_admission(DEV_SEED), resolve_problem=bool)
    loop = g.pose_arm(_arm(), PID, lambda n: [], **kw)
    assert loop.batch == 1 and g.posed[PID]["unit_arm"] == "SINGLE" and loop.ledger is g.ledger
    with pytest.raises(AdmissionRefused, match="already held"):
        g.pose_arm(_arm(), PID, lambda n: [], **kw)
    with pytest.raises(AdmissionRefused, match="no percept engine"):
        g.tick()
    with pytest.raises(AdmissionRefused, match="no ledger"):
        Grower.over_ledger(None).pose_arm(_arm(), "x", lambda n: [], **kw)
    with pytest.raises(TypeError):  # no default arm: the caller names it
        g.pose_arm(_arm(), "y", lambda n: [], admission=None, resolve_problem=bool)


# ---- the owner-binding line, on a real Brain in a throwaway home ----


@contextmanager
def _owner():
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=BRAIN_SEED, persist=True)
    try:
        assert brain._r2_fault is None
        yield brain
    finally:
        if not getattr(brain, "_r2_draft_closed", False):
            brain.close()
        del brain
        _gc.collect()


def _pose_args(brain, units=135):  # ruling S: a first problem's lifetime births, 3 x 9 x (52 // 9)
    labels = list(brain.brain._ixn.responses)
    problem = tp.PROBLEMS[PID]
    factory = {
        "problem_id": PID,
        "labels": labels,
        "seed": BRAIN_SEED,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
    }
    projections = {
        str(i): {
            "feed": [0.0] * 256,
            "return": [{"source": lab, "sign": 1, "weight": 0.2, "delay": 0} for lab in labels],
        }
        for i in range(units)
    }
    schedule = tuple(
        tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(BRAIN_SEED, 8)
    )
    return (
        problem,
        dict(
            factory=factory,
            teach_schedule=schedule,
            projections=projections,
            unit_arm="BATCH9",
            k=8,
            diagnosis=False,  # as tests/test_fcc_e2b_pieces.py
            epochs=1,
            admission=_admission(BRAIN_SEED),
        ),
    )


def test_pose_taught_binds_the_real_owner_and_runs_on_the_growers_own_ledger():
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        problem, kw = _pose_args(brain)
        g = brain.grower
        assert g.ledger is not None and g.ledger.values is None and PID not in brain._g9_actors
        with pytest.raises(AdmissionRefused, match="whose grower this is"):
            Grower.over_ledger(g.ledger).pose_taught(brain, problem, **kw)
        loop = g.pose_taught(brain, problem, **kw)
        assert PID in brain._g9_actors and loop.ledger is g.ledger and loop.batch == 9
        assert g.ledger.values == gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None)
        with pytest.raises(AdmissionRefused, match="already held"):
            g.pose_taught(brain, problem, **kw)
        rec = g.run(PID)
        born = [r for r in g.ledger.units() if r["problem_id"] == PID]
        assert rec.state in ("SOLVED", "UNSOLVED") and len(born) == rec.spend_units >= 9
        assert len(brain._g9_actors[PID].units) == rec.spend_units


def test_the_taught_run_carries_the_grown_licence_and_closed_growth_refuses_admissions():
    """Carried acceptance red (live-adapter ruling): after an admission the diagnosis row reads the
    grown-segment licence. (b)(1): a taught admission is refused while growth is refused."""
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        problem, kw = _pose_args(brain)
        g = brain.grower
        loop = g.pose_taught(brain, problem, **kw)
        assert g.posed[PID] == {
            "unit_arm": "BATCH9",
            "k": 8,
            "batch": 9,
            "values": {"first": 52, "beta": None, "k_max": 3},
        }
        assert g.run(PID).spend_units >= 9
        loop.learner.diagnose()
        # gate 10 (2026-12-06): the bound adapter certifies the posed read's code, whole population
        assert loop.learner.last_diagnosis.log["licence"] == gl.POSED_LICENCE
        assert loop.learner.last_diagnosis.log["units"] == sorted(
            u.unit_id for u in brain._g9_actors[PID].units
        )
        rows = len(g.ledger.rows())
        g.percept.engine.growth_refused = "planted: a failed restore"
        with pytest.raises(AdmissionRefused, match="growth is refused"):
            loop.admission([], PID, 0, resolve_problem=bool, known_unit=bool)
        with pytest.raises(AdmissionRefused, match="growth is refused"):
            g.run(PID)
        assert len(g.ledger.rows()) == rows


def test_pose_taught_refuses_the_live_home_and_other_budget_values(monkeypatch):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        problem, kw = _pose_args(brain)
        g = brain.grower

        def live(path):
            raise home.LiveHomeRefused(f"planted: {path} is the live home")

        with monkeypatch.context() as m:
            m.setattr(home, "assert_not_live_home", live)
            with pytest.raises(AdmissionRefused, match="live home"):
                g.pose_taught(brain, problem, **kw)
            with pytest.raises(AdmissionRefused, match="live home"):  # the one constructor itself
                g.pose_arm(_arm(), PID, lambda n: [], unit_arm="BATCH9", k=8, admission=None)
            with pytest.raises(AdmissionRefused, match="live home"):
                g.accept_values("2026-12-05 planted", "planted.md")
        with pytest.raises(
            Exception, match="admitted population origin"
        ):  # a refused owner binding
            g.pose_taught(
                brain, problem, **dict(kw, factory=dict(kw["factory"], population_origin="x"))
            )
        assert g.ledger.values is None, "a refused binding left the budget values set"
        g.ledger.values = gl.BudgetValues(first=40, beta=None)
        with pytest.raises(AdmissionRefused, match="other budget values"):
            g.pose_taught(brain, problem, **kw)
        assert PID not in brain._g9_actors and PID not in g.problems
        assert not [r for r in g.ledger.rows() if r.get("kind") == grower.POSE_KIND]
        with pytest.raises(TypeError):  # the values are never a caller argument
            grower.taught_values(first=40)


def test_budget_values_are_written_only_by_the_ledger_and_the_growers_pose():
    writers = []
    for p in SRC.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if ".values" not in text or not ("Ledger" in text or "unit_ledger" in text):
            continue  # only files that can hold a ledger
        for n in ast.walk(ast.parse(text)):
            targets = n.targets if isinstance(n, ast.Assign) else []
            if any(isinstance(t, ast.Attribute) and t.attr == "values" for t in targets):
                writers.append(p.relative_to(SRC).as_posix())
    # instruments/g5_part_d2.py (2026-12-21, PR 134): _open_composite sets taught_values() around
    # open_composite exactly as pose_taught does, and restores the prior values (throwaway Brain)
    # instruments/shared_home.py (2026-12-24, PR 185): `teach` does the same around the end of a
    # problem that was never posed (throwaway homes)
    assert set(writers) == {
        "growth/grower.py",
        "growth/growth_loop.py",
        "instruments/g5_part_d2.py",
        "instruments/shared_home.py",
    }


def test_percept_rows_do_not_read_the_values_and_percept_is_not_the_first_problem(tmp_path):
    """A's challenge: percept IS a problem id on the shared ledger, but its rows never read the
    budget values, and it is never SOLVED, so no taught budget is drawn from it."""
    from snn_data_lake.growth.neurogenesis_engine import (
        NeurogenesisSelfImprove,
        SyntheticPerceptStream,
    )

    def dev_run(name, values):
        ledger = gl.Ledger(str(tmp_path / name), values)
        eng = NeurogenesisSelfImprove(seed=DEV_SEED, device="cpu")
        eng.unit_ledger = ledger
        stream = SyntheticPerceptStream(seed=DEV_SEED)
        for _ in range(400):
            eng.observe(*stream.next())
            eng.tick()
            if eng._pending:
                break
        ledger.new_teaching(grower.PERCEPT_PROBLEM, budget=5.0, tick=1)
        ledger.record_spend(grower.PERCEPT_PROBLEM, 2, 0)
        return ledger

    unset, held = dev_run("unset.bin", None), dev_run("set.bin", grower.taught_values())
    assert held.rows() == unset.rows() and held.units(), "the percept rows moved with the values"
    assert grower.PERCEPT_PROBLEM in held.problem_ids() and held.baseline() is None
    rec = held.open_problem(PID, 4)  # the first TAUGHT problem on a ledger with percept births
    assert rec.budget == tp.FIRST_BUDGET


def test_after_a_restart_the_caller_poses_again_with_the_same_factory_arm_and_k():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        with _owner() as brain:
            problem, kw = _pose_args(brain)
            spent = brain.grower.pose_taught(brain, problem, **kw) and brain.grower.run(PID)
            units = len([r for r in brain.grower.ledger.units() if r["problem_id"] == PID])
            factory = dict(brain._g9_actors[PID].factory)
        assert units == spent.spend_units >= 9
        brain = make_brain(seed=BRAIN_SEED, persist=True)
        try:
            g = brain.grower
            assert PID in brain._g9_actors and PID not in g.problems  # the registry is in memory
            assert g.unposed_unsettled() == []  # the batch was settled before the restart
            report = brain.state()["taught_growth"]  # T6c piece B: the Brain's state report
            assert report["unposed_unsettled"] == [] and report["closed"] is None
            born = dict(g.ledger.units()[-1], unit_id=g.ledger.next_unit_id())
            g.ledger._append_raw(born)  # a crash's birth row: journaled, never charged
            (row,) = brain.state()["taught_growth"]["unposed_unsettled"]
            assert (row["problem_id"], row["unsettled"]) == (PID, 1) and "sleeps" in report
            g.ledger.record_spend(PID, 1, 0)  # settled again, so the re-pose below can run
            g.ledger.record_event(
                {"kind": "unit_retire", "problem_id": PID, "unit_id": born["unit_id"]}
            )
            with pytest.raises(AdmissionRefused, match="no posed taught problem"):
                g.run(PID)
            factory.pop("engine_binding", None)
            again = dict(kw, factory=factory)
            with pytest.raises(AdmissionRefused, match="same arm, k and values"):
                g.pose_taught(brain, problem, **dict(again, unit_arm="SINGLE"))
            with pytest.raises(PosedRefused):
                g.pose_taught(brain, problem, **dict(again, factory=dict(factory, t_post_g=16.0)))
            loop = g.pose_taught(brain, problem, **again)
            assert loop.ledger.ledger(PID).spend_units == units + 1  # resumes from the rows
            assert len([r for r in g.ledger.rows() if r.get("kind") == grower.POSE_KIND]) == 1
        finally:
            brain.close()


def test_an_unposed_problem_with_an_unsettled_batch_is_listed_with_its_age(tmp_path):
    ledger = _ledger(tmp_path / "l.bin")
    arm = _arm()
    Grower.over_ledger(ledger).pose_arm(
        arm,
        PID,
        gc.targeted_source(arm, train=TRAIN, k=1),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(DEV_SEED),
        epochs=2,
        n_codes=4,
        resolve_problem=lambda pid: pid == PID,
    ).run()
    fresh = Grower.over_ledger(ledger)
    assert fresh.unposed_unsettled() == []
    ledger._append_raw(dict(ledger.units()[-1], unit_id=ledger.next_unit_id()))
    ledger.record_event({"kind": "sleep_bout", "n": 1})
    assert fresh.unposed_unsettled() == [{"problem_id": PID, "unsettled": 1, "rows_since_birth": 1}]


def test_a_dated_values_change_row_lets_a_held_problem_be_posed_again(tmp_path):
    """B: the day G3's dev amendment sets beta, a re-pose under the new values is refused until ONE
    dated `taught_values_change` row is on the ledger; the comparison is never dropped."""
    path, kw = (
        tmp_path / "l.bin",
        dict(unit_arm="BATCH9", k=8, admission=None, resolve_problem=bool),
    )
    Grower.over_ledger(_ledger(path)).pose_arm(_arm(), PID, lambda n: [], **kw)
    later = Grower.over_ledger(gl.Ledger(path, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=1.5)))
    with pytest.raises(AdmissionRefused, match="same arm, k and values"):
        later.pose_arm(_arm(), PID, lambda n: [], **kw)
    with pytest.raises(AdmissionRefused, match="dated amendment note"):
        later.accept_values(" ", "planted.md")
    with pytest.raises(AdmissionRefused, match="amendment's record"):
        later.accept_values("2026-12-05 planted", "")
    with pytest.raises(
        AdmissionRefused, match="nothing to change"
    ):  # A: no pose row, no change row
        fresh = gl.Ledger(tmp_path / "fresh.bin", gl.BudgetValues(first=tp.FIRST_BUDGET, beta=1.5))
        Grower.over_ledger(fresh).accept_values("2026-12-05 planted", "planted.md")
    with pytest.raises(AdmissionRefused, match="to no values"):
        Grower.over_ledger(gl.Ledger(path, None)).accept_values("2026-12-05 planted", "planted.md")
    later.ledger.open_problem(PID, 4)
    crash = dict(unit_id=0, problem_id=PID, batch_id=0)
    later.ledger._append_raw({"kind": "unit", **crash})  # births journaled, spend row missing
    with pytest.raises(AdmissionRefused, match="unsettled batches under the old values"):
        later.accept_values("2026-12-05 planted", "planted.md")
    later.ledger.record_spend(PID, 1, 0)
    later.accept_values("2026-12-05 planted amendment: beta 1.5", "planted.md@0000000")
    with pytest.raises(AdmissionRefused, match="nothing changed"):
        later.accept_values("2026-12-05 again", "planted.md")
    with pytest.raises(AdmissionRefused, match="born units .0. are not in the segment"):
        later.pose_arm(_arm(), PID, lambda n: [], **kw)  # guard 2's restart form (T6c)
    later.ledger.record_event({"kind": "unit_retire", "problem_id": PID, "unit_id": 0})
    later.pose_arm(_arm(), PID, lambda n: [], **kw)
    change = [r for r in later.ledger.rows() if r.get("kind") == grower.VALUES_KIND]
    assert len(change) == 1 and change[0]["from"]["beta"] is None and change[0]["to"]["beta"] == 1.5
    assert change[0]["record"] == "planted.md@0000000"
    assert len([r for r in later.ledger.rows() if r.get("kind") == grower.POSE_KIND]) == 1
    old = Grower.over_ledger(_ledger(path))  # the OLD values after the change: refused
    with pytest.raises(AdmissionRefused, match="same arm, k and values"):
        old.pose_arm(_arm(), PID, lambda n: [], **kw)


def test_percept_restore_and_its_watermark_ignore_taught_pose_rows(tmp_path):
    """A: taught_pose / taught_values_change rows in the same ledger, before and after the blob's
    watermark, change neither the percept restore nor the percept fold."""
    from snn_data_lake.growth.neurogenesis_engine import (
        NeurogenesisSelfImprove,
        SyntheticPerceptStream,
    )

    def run(taught_rows):
        ledger = gl.Ledger(str(tmp_path / f"{taught_rows}.bin"), None)
        g = Grower.over_ledger(ledger)
        kw = dict(unit_arm="BATCH9", k=8, admission=None, resolve_problem=bool)
        eng = NeurogenesisSelfImprove(seed=DEV_SEED, device="cpu")
        eng.unit_ledger = ledger
        stream = SyntheticPerceptStream(seed=DEV_SEED)
        if taught_rows:
            g.pose_arm(_arm(), "before", lambda n: [], **kw)
        stream.drive(eng, 120)
        blob = eng.growth_state_bytes()
        if taught_rows:
            g.pose_arm(_arm(), "after", lambda n: [], **kw)
            ledger.values = gl.BudgetValues(first=tp.FIRST_BUDGET, beta=1.5)
            g.accept_values("2026-12-05 planted", "planted.md")  # a change row after the watermark
            ledger.values = None
        for _ in range(60):
            eng.observe(*stream.next())
            eng.tick()
        out = []
        for b in (blob, eng.growth_state_bytes()):  # the old blob lags the ledger
            dst = NeurogenesisSelfImprove(seed=DEV_SEED, device="cpu")
            dst.unit_ledger = ledger
            assert dst.restore_growth_state(b), dst.growth_refused
            out.append((dst._pending, dst._sleep_n, sorted(dst._journal)))
        return out, grower.fold_percept_journal(ledger), len(ledger.units())

    plain, with_rows = run(0), run(1)
    assert with_rows == plain and plain[2] > 0


def test_nothing_in_src_calls_accept_values():
    """B: budget values are not a writable setting. The only path that changes them has no caller in
    src, so no settings source (G10's included) can reach it; a caller added later reds here."""
    callers = []
    for p in SRC.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if "accept_values" not in text:
            continue
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, ast.Call) and getattr(n.func, "attr", None) == "accept_values":
                callers.append(p.relative_to(SRC).as_posix())
            if isinstance(n, ast.Constant) and n.value == "accept_values":  # getattr by name
                callers.append(p.relative_to(SRC).as_posix())
    assert callers == []
