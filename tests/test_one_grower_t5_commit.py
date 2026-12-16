"""One-grower T5, owner ruling O-C: percept candidates drawn at sleep k are committed or pruned
only by a LATER sleep, on transitions buffered after their birth, before that sleep's refit (record
specs/022-unified-brain-arc/evidence/one-grower-d1-standing-renewal-1205.md section 4;
reds OC-R1..R5)."""

import pytest

from snn_data_lake.growth import candidate_lifecycle as LC
from snn_data_lake.growth import grower as GR
from snn_data_lake.growth.growth_loop import Ledger
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)
from snn_data_lake.instruments.sleep_mask_apply import mask_committed

SEED = 9000


SHIPPED_T5 = GR.T5_COMMIT_LIVE


@pytest.fixture(autouse=True)
def _t5_live():
    """This module tests the T5 commit path itself, which ships DORMANT (grower.T5_COMMIT_LIVE).
    Set and restored by hand: several tests here call monkeypatch.undo()."""
    GR.T5_COMMIT_LIVE = True
    yield
    GR.T5_COMMIT_LIVE = SHIPPED_T5


@pytest.fixture
def ledger(tmp_path):
    return Ledger(str(tmp_path / "ledger.bin"), None)


def _engine(ledger=None):
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    eng.unit_ledger = ledger
    return eng


def _until_pending(eng, stream, limit=400):
    for _ in range(limit):
        eng.observe(*stream.next())
        eng.tick()
        if eng._pending:
            return eng
    raise AssertionError("the positive control drew no candidate")


def test_candidates_are_pending_at_birth_and_their_own_sleep_cannot_judge_them(ledger):
    """OC-R1: a candidate is PENDING at its birth sleep; a commit at that sleep judges nothing,
    and the refit prune is not allowed to drop it."""
    eng = _until_pending(_engine(ledger), SyntheticPerceptStream(seed=SEED))
    born = {u: p["sleep"] for u, p in eng._pending.items()}
    assert set(born.values()) == {eng._sleep_n}
    for u in born:
        assert ledger.units()[-1]["birth_sleep"] == eng._sleep_n or u in eng._journal
    assert GR.commit_percept(eng) is None, "the birth sleep judged its own candidates"
    assert {u: p["sleep"] for u, p in eng._pending.items()} == born
    assert not [r for r in ledger.rows() if r.get("kind") == "sleep_save"]


def test_the_refit_prune_protects_pending_candidates(monkeypatch):
    seen = []
    real = LC.heldout_prune

    def spy(S, Y, y, solve, tol=0.0, eligible=None, **kw):  # T4 added signs=; passed through
        seen.append(eligible)
        return real(S, Y, y, solve, tol, eligible=eligible, **kw)

    monkeypatch.setattr(LC, "heldout_prune", spy)
    eng = _engine()
    stream = SyntheticPerceptStream(seed=SEED)
    eng.refit_every = 20
    _until_pending(eng, stream)
    pending_rows = {i for i, u in enumerate(eng._unit_ids) if u in eng._pending}
    real_commit = GR.commit_percept
    monkeypatch.setattr(
        GR, "commit_percept", lambda e: None
    )  # keep them pending into the next refit
    seen.clear()
    for _ in range(eng.refit_every):
        eng.observe(*stream.next())
        eng.tick()
    monkeypatch.setattr(GR, "commit_percept", real_commit)
    refit_calls = [e for e in seen if e is not None]
    assert refit_calls, "the refit prune ran without a protected set"
    assert all(not (pending_rows & set(e)) for e in refit_calls)


def test_the_commit_runs_before_the_refit_fit(monkeypatch):
    """OC-R4: at sleep k' the commit of earlier candidates precedes the k' fit."""
    from snn_data_lake.growth import ng_snn

    order = []
    real_fit, real_commit = ng_snn.NGSNN.fit, GR.commit_percept

    def fit(self, *a, **k):
        order.append("fit")
        return real_fit(self, *a, **k)

    def commit(engine):
        order.append("commit")
        return real_commit(engine)

    monkeypatch.setattr(ng_snn.NGSNN, "fit", fit)
    monkeypatch.setattr(GR, "commit_percept", commit)
    eng = _engine()
    SyntheticPerceptStream(seed=SEED).drive(eng, 200)
    fits = [i for i, o in enumerate(order) if o == "fit"]
    assert fits and all(i > 0 and order[i - 1] == "commit" for i in fits)


def test_a_planted_refit_before_the_commit_is_red(monkeypatch):
    """OC-R4's red is reachable: with the commit moved after the fit the order check fails."""
    from snn_data_lake.growth import ng_snn

    order = []
    real_fit = ng_snn.NGSNN.fit

    def fit(self, *a, **k):
        order.append("fit")
        out = real_fit(self, *a, **k)
        order.append("commit")  # planted: the judge runs on the k' fit's data
        return out

    monkeypatch.setattr(ng_snn.NGSNN, "fit", fit)
    monkeypatch.setattr(GR, "commit_percept", lambda e: None)
    SyntheticPerceptStream(seed=SEED).drive(_engine(), 200)
    fits = [i for i, o in enumerate(order) if o == "fit"]
    assert not all(i > 0 and order[i - 1] == "commit" for i in fits)


def test_the_verdict_reads_only_post_birth_rows_and_writes_the_a12_rows(ledger, monkeypatch):
    """OC-R2 + the A12 order: the judged slice is exactly the rows buffered after the latest
    birth; prepared, one sleep_save per candidate, retirements, then the commit row, whose digest
    commits."""
    eng = _until_pending(_engine(ledger), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    for _ in range(15):  # one wake/sleep pair each: a later sleep, 15 post-birth rows
        eng.observe(*stream.next())
        eng._awake = False
        eng._sleep_n += 1
    sizes = []
    real = LC.heldout_prune

    def spy(S, *a, **k):
        sizes.append(int(S.shape[0]))
        return real(S, *a, **k)

    monkeypatch.setattr(LC, "heldout_prune", spy)
    due = set(eng._pending)
    n0 = len(ledger.rows())
    rep = GR.commit_percept(eng)
    assert rep is not None and rep["judged"] == len(due) and sizes == [15]
    new = ledger.rows()[n0:]
    kinds = [r["kind"] for r in new]
    assert kinds[0] == "sleep_mask_prepared" and kinds[-1] == "sleep_mask_commit"
    saves = [r for r in new if r["kind"] == "sleep_save"]
    assert {r["unit_id"] for r in saves} == due
    assert all(mask_committed(new, r["sleep_id"], r["mask_digest"]) for r in saves)
    pruned = {r["unit_id"] for r in saves if r["verdict"] == "pruned"}
    assert {r["unit_id"] for r in new if r["kind"] == "unit_retire"} == pruned
    assert not (pruned & set(eng._unit_ids)) and not eng._pending
    assert len(eng._unit_ids) == int(eng._model.W.shape[0]) == len(eng._placement)


def test_a_tiny_slice_gives_no_verdict_and_the_candidate_stays_pending(ledger):
    """OC-R5: under MIN_VERDICT_SLICE post-birth rows nothing is judged and no row is written."""
    eng = _until_pending(_engine(ledger), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    for _ in range(GR.MIN_VERDICT_SLICE - 1):
        eng.observe(*stream.next())
    eng._sleep_n += 2  # two sleeps later, still too few post-birth rows
    before = dict(eng._pending)
    n0 = len(ledger.rows())
    assert GR.commit_percept(eng) is None
    assert eng._pending == before and len(ledger.rows()) == n0
    assert eng.last_commit["judged"] == 0
    assert list(eng.last_commit["slices"].values()) == [GR.MIN_VERDICT_SLICE - 1]


def test_pending_candidates_restore_exactly_across_sleeps_and_the_watermark(ledger, monkeypatch):
    """OC-R3: PENDING restores exactly, including candidates pending across two sleeps and
    candidates born after the blob's watermark (rebuilt from their birth rows); an uncommitted
    verdict stays PENDING."""
    eng = _engine(ledger)
    stream = SyntheticPerceptStream(seed=SEED)
    SyntheticPerceptStream(seed=SEED).drive(eng, 120)
    blob = eng.growth_state_bytes()
    monkeypatch.setattr(GR, "commit_percept", lambda e: None)  # hold them pending for many sleeps
    for _ in range(120):
        eng.observe(*stream.next())
        eng.tick()
    monkeypatch.undo()
    sleeps = {p["sleep"] for p in eng._pending.values()}
    assert len(sleeps) >= 2, "no candidate is pending across two sleeps"
    # restart state (grower-restart-state-DESIGN-1211.md sec 9.2): a birth row carries its
    # birth_mark, so the live marks restore exactly (mark 0 now holds only for a legacy row: RS3)
    with_marks = {u: dict(p) for u, p in eng._pending.items()}
    for b in (blob, eng.growth_state_bytes()):  # the old blob lags: later births are reinstalled
        dst = _engine(ledger)
        assert dst.restore_growth_state(b), dst.growth_refused
        assert dst._pending == with_marks
        assert dst._sleep_n == eng._sleep_n >= max(sleeps)  # the percept_sleep markers (sec 9.1)
    # a prepared verdict with no commit row is rolled back: the unit stays pending after a restart
    from snn_data_lake.instruments.sleep_mask_apply import prepare, write_prepared

    u = sorted(eng._pending)[0]
    row = write_prepared(ledger, prepare("percept-sleep-999", 0, kept=[u]))
    ledger.record_sleep_save(
        {
            "problem_id": GR.PERCEPT_PROBLEM,
            "unit_id": u,
            "sleep_id": "percept-sleep-999",
            "sleep_n": 999,
            "mask_digest": row["mask_digest"],
            "verdict": "kept",
        }
    )
    dst = _engine(ledger)
    assert dst.restore_growth_state(eng.growth_state_bytes(), position=None)
    assert u in dst._pending and dst._sleep_n >= 999


def test_a_commit_that_breaks_retention_prunes_every_candidate():
    """Design T5 red: a commit whose retention check fails (a solved problem lost more than its
    F_bound) prunes all of that sleep's candidates; the control (retention holds) keeps the earned
    verdicts."""
    from snn_data_lake.growth.growth_loop import retention_ok

    def run(probe):
        eng = _until_pending(_engine(), SyntheticPerceptStream(seed=SEED))
        eng.retention_probe = probe
        stream = SyntheticPerceptStream(seed=SEED + 1)
        for _ in range(15):
            eng.observe(*stream.next())
        eng._sleep_n += 1
        due = set(eng._pending)
        return due, GR.commit_percept(eng), eng

    due, rep, eng = run(lambda kept: retention_ok(before=0.9, after=0.5, f_bound=0.1))
    assert rep["retention_ok"] is False and rep["pruned"] == len(due) and rep["kept"] == 0
    assert not (due & set(eng._unit_ids))
    due, rep, _ = run(lambda kept: retention_ok(before=0.9, after=0.85, f_bound=0.1))
    assert rep["retention_ok"] is True and rep["pruned"] + rep["kept"] == len(due)


# ---- GAP4 step 5 / D-1: the standing problem's episodes, no lifetime cap ----------------
def _taught_ledger(tmp_path):
    from snn_data_lake.growth.growth_loop import BudgetValues

    return Ledger(str(tmp_path / "taught.bin"), BudgetValues(first=52.0, beta=None))


def test_the_percept_problem_draws_past_k_max_while_a_taught_problem_is_refused(tmp_path):
    """D1-R1 + D1-R1c (r21 step 5's k_max reds): the standing problem draws a 4th and a 50th budget,
    each row carrying its own allowance; a taught problem is still refused at its 4th."""
    from snn_data_lake.growth.growth_loop import LedgerError

    led = _taught_ledger(tmp_path)
    for k in range(50):
        led.new_teaching(GR.PERCEPT_PROBLEM, budget=3 + k % 7, c_at_open=9 + k)
    rec = led.ledger(GR.PERCEPT_PROBLEM)
    assert rec.budgets_drawn == 50 and rec.budget == 3 + 49 % 7 and rec.state == "OPEN"
    led.open_problem("taught", 4)
    for _ in range(2):
        led.new_teaching("taught")
    with pytest.raises(LedgerError, match="budgets drawn"):
        led.new_teaching("taught")
    with pytest.raises(LedgerError, match="fixed at open"):
        led.new_teaching("taught", budget=10)
    with pytest.raises(LedgerError, match="allowance"):
        led.new_teaching(GR.PERCEPT_PROBLEM)


def test_a_fresh_process_folds_the_same_allowance_and_spend_and_unspent_allowance_lapses(tmp_path):
    """r21 red 5b-step5 (fold and lapse): a new Ledger over the same lake folds the same episode
    allowance and spend; a new episode starts from zero spend (nothing carries over)."""
    led = _taught_ledger(tmp_path)
    led.new_teaching(GR.PERCEPT_PROBLEM, budget=20, c_at_open=60)
    led.record_spend(GR.PERCEPT_PROBLEM, 7, 0)
    again = _taught_ledger(tmp_path).ledger(GR.PERCEPT_PROBLEM)
    assert (again.budget, again.spend_since_teach) == (20.0, 7)
    led.new_teaching(GR.PERCEPT_PROBLEM, budget=60, c_at_open=120)
    rec = _taught_ledger(tmp_path).ledger(GR.PERCEPT_PROBLEM)
    assert (rec.budget, rec.spend_since_teach, rec.spend_units) == (60.0, 0, 7)


def test_the_standing_exemption_is_one_id_read_only_by_new_teaching(tmp_path):
    """D1-R7 (static): STANDING_PROBLEMS holds exactly the percept id and is read by no function
    but Ledger.new_teaching and the two SOLVED writers (r21 1.2); a planted second id or reader is
    red."""
    import ast
    import pathlib

    from snn_data_lake.growth import growth_loop

    def readers(root):
        out = set()
        for path in pathlib.Path(root).rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for fn in ast.walk(tree):
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for n in ast.walk(fn):
                        name = n.id if isinstance(n, ast.Name) else getattr(n, "attr", None)
                        if name == "STANDING_PROBLEMS":
                            out.add(f"{path.name}::{fn.name}")
        return out

    src = pathlib.Path(growth_loop.__file__).parents[1]
    assert growth_loop.STANDING_PROBLEMS == frozenset({GR.PERCEPT_PROBLEM})
    assert readers(src) == {
        "growth_loop.py::new_teaching",
        "growth_loop.py::record_attempt",  # GAP4 r21 1.2 / red 5d: no SOLVED row
        "growth_loop.py::set_state",
    }
    planted = tmp_path / "planted.py"
    planted.write_text("def sneak(p):\n    return p in STANDING_PROBLEMS\n", encoding="utf-8")
    assert readers(tmp_path) == {"planted.py::sneak"}, "the static red cannot fire"
    assert frozenset({GR.PERCEPT_PROBLEM, "taught"}) != growth_loop.STANDING_PROBLEMS


def test_a_ledger_write_failing_mid_commit_changes_nothing_and_closes_growth(ledger, monkeypatch):
    """Reviewer A C1 on T5: the commit is write-ahead; a ledger write that fails partway leaves the
    model, ids and journal exactly as they were, and the refit that called it closes growth."""
    eng = _until_pending(_engine(ledger), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    for _ in range(15):
        eng.observe(*stream.next())
    eng._sleep_n += 1
    before = (
        eng._model.W.clone(),
        eng._model.b.clone(),
        list(eng._unit_ids),
        dict(eng._journal),
        dict(eng._pending),
    )

    def full_disk(payload):
        raise OSError("planted: disk full")

    monkeypatch.setattr(ledger, "record_sleep_save", full_disk)
    eng.ticks = eng.refit_every - 1  # the next tick refits
    eng.tick()
    W, b, ids, journal, pending = before
    assert eng.growth_refused and "OSError" in eng.growth_refused
    assert bool((eng._model.W == W).all()) and bool((eng._model.b == b).all())
    assert eng._unit_ids == ids and eng._journal == journal and eng._pending == pending
    n = len(ledger.rows())
    eng.observe(*stream.next())
    eng.tick()
    assert len(ledger.rows()) == n, "growth stays closed after the failed commit"


def test_each_birth_group_is_judged_on_its_own_post_birth_rows(ledger, monkeypatch):
    """Reviewer B 2 on T5: an older birth group with enough post-birth rows gets its verdict while a
    newer group with too few stays PENDING (one slice after the latest birth judges neither)."""
    eng = _engine(ledger)
    stream = SyntheticPerceptStream(seed=SEED)
    monkeypatch.setattr(GR, "commit_percept", lambda e: None)  # let two birth groups form
    for _ in range(600):
        eng.observe(*stream.next())
        eng.tick()
        if len({p["sleep"] for p in eng._pending.values()}) >= 2 and eng.ticks % 20 == 0:
            break
    monkeypatch.undo()
    births = sorted({p["sleep"] for p in eng._pending.values()})
    assert len(births) >= 2, "no second birth group formed"
    young = {u for u, p in eng._pending.items() if p["sleep"] == births[-1]}
    older = set(eng._pending) - young
    for _ in range(3):  # the newest group sees 3 post-birth rows, every older group 23 or more
        eng.observe(*stream.next())
    eng._awake = False
    eng._sleep_n += 1
    rep = GR.commit_percept(eng)
    assert rep is not None and rep["judged"] == len(older)
    assert young <= set(eng._pending) and not (older & set(eng._pending))
    assert rep["slices"][births[-1]] == 3 and min(rep["slices"].values()) == 3


def test_a_commit_failing_after_a_retirement_saves_nothing_and_the_restart_agrees(
    ledger, monkeypatch
):
    """Reviewer A F1 on T5: a commit that fails after its unit_retire rows closes growth, and a
    closed grower writes no growth record; restarting from the last good record installs without
    the retired units, with growth open."""
    eng = _until_pending(_engine(ledger), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    good = eng.growth_state_bytes()
    for _ in range(15):
        eng.observe(*stream.next())
    eng._awake = False
    eng._sleep_n += 1
    real = ledger.record_event

    def fail_at_commit(row):
        if row.get("kind") == "sleep_mask_commit":
            raise OSError("planted: crash before the commit row")
        return real(row)

    monkeypatch.setattr(ledger, "record_event", fail_at_commit)
    eng.retention_probe = lambda kept: (
        False
    )  # every candidate pruned: retire rows precede the crash
    eng.ticks = eng.refit_every - 1
    eng.tick()
    monkeypatch.setattr(ledger, "record_event", real)
    retired = {r["unit_id"] for r in ledger.rows() if r.get("kind") == "unit_retire"}
    assert eng.growth_refused and retired & set(eng._unit_ids), "no retirement before the crash"
    assert eng.growth_state_bytes() is None, "a closed grower wrote a growth record"
    dst = _engine(ledger)
    assert dst.restore_growth_state(good), dst.growth_refused
    assert dst.growth_refused is None and not (retired & set(dst._unit_ids))


def test_a_closed_brain_grower_flushes_no_growth_record():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = make_brain(seed=7, persist=True)
        try:
            b.neuro._model = object()  # substrate present ...
            b.neuro.growth_refused = "planted"  # ... but growth closed
            assert b._flush_growth() is False
        finally:
            b.neuro._model = None
            b.close()


class _Switch:
    """A growth gate the test opens and closes (reviewers A+B on f83b6e39)."""

    def __init__(self):
        self.open, self.calls = True, 0

    def __call__(self, trajectory):
        self.calls += 1
        return self.open


def _commit_rows(ledger):
    kinds = ("sleep_mask_prepared", "sleep_save", "unit_retire", "sleep_mask_commit")
    return [r for r in ledger.rows() if r.get("kind") in kinds or r.get("op") in kinds]


def test_a_closed_gate_skips_the_commit_and_the_reopened_gate_judges_the_full_slices(ledger):
    """Reviewers A+B on f83b6e39 (D-1 record section 16): while the growth gate is closed the T5
    commit is skipped: no sleep_save, mask or retire rows, the pending set unchanged, and the
    pending age grows in the per-refit records. When the gate reopens the due groups are judged on
    every row since their birth (the slice is not cut back to the reopening)."""
    gate = _Switch()
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu", growth_gate=gate)
    eng.unit_ledger = ledger
    stream = SyntheticPerceptStream(seed=SEED)
    _until_pending(eng, stream)
    pending = {u: dict(p) for u, p in eng._pending.items()}
    rows = len(_commit_rows(ledger))
    gate.open = False
    n_rec = len(eng.refit_records)
    for _ in range(4 * eng.refit_every):
        eng.observe(*stream.next())
        eng.tick()
    closed = eng.refit_records[n_rec:]
    assert closed and all(r["cause"] == "gate" and r["pruned"] == 0 for r in closed)
    assert len(_commit_rows(ledger)) == rows, "a closed gate wrote commit rows"
    assert {u: dict(p) for u, p in eng._pending.items()} == pending
    assert closed[-1]["pending_max_age"] > closed[0]["pending_max_age"] >= 1
    marks = {u: p["mark"] for u, p in pending.items()}
    gate.open = True
    eng.last_commit = None
    for _ in range(4 * eng.refit_every):
        eng.observe(*stream.next())
        eng.tick()
        if eng.last_commit is not None:
            break
    assert eng.last_commit is not None, "the reopened gate judged nothing"
    for birth, n_post in eng.last_commit["slices"].items():
        mark = max(m for u, m in marks.items() if pending[u]["sleep"] == birth)
        assert n_post == min(int(eng._appended) - mark, len(eng._buf_x))
        assert n_post > 4 * eng.refit_every, "the slice was cut back to the reopening"


def test_a_never_grown_engine_still_ignores_a_closed_gate():
    """Reviewer A (2): reading the gate before the commit does not change the never-grown rule:
    an engine with no substrate grows at its first measuring refit under a closed gate."""
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu", growth_gate=lambda t: False)
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(400):
        eng.observe(*stream.next())
        eng.tick()
        if eng.trajectory:
            break
    assert eng.trajectory and eng.trajectory[0][1] > 0
    assert eng.refit_records[0]["cause"] is None and eng.refit_records[0]["added"] > 0


def test_the_verdict_does_not_read_the_width_the_online_readout_widened():
    """LANDING RED (win32 battery at d7cc09bcb, test_real_percept_stream R4 leak; traced in the
    cloud 2026-12-12: seed 5 LIVE vs L1C, same buffer, sleep 11 judged 0 vs 1). The commit's guard
    "a category the model has never been solved for cannot judge it" read `m.beta.shape[1]`, and
    the online readout (L1c) WIDENS the live beta on a new category while the refit's own width is
    the decoupled batch instrument's. Two engines that differ only in that widening must reach the
    same verdict: the online readout may not reach the grower's structure (R4 is an identity)."""

    import copy

    from snn_data_lake.readout.online_readout import OnlineReadout

    eng = _until_pending(_engine(None), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    width = int(eng._model.beta.shape[1])
    for k in range(15):
        f, c = stream.next()
        eng.observe(f, width if k == 7 else c)  # one category the refit never solved for
        eng._awake = False
        eng._sleep_n += 1
    widened = copy.deepcopy(eng)
    OnlineReadout.widen(widened._model, width + 1)  # what L1c's learn does on that category
    assert int(widened._model.beta.shape[1]) == width + 1
    GR.commit_percept(eng)
    GR.commit_percept(widened)
    assert widened.last_commit == eng.last_commit
    assert widened._unit_ids == eng._unit_ids and widened._pending == eng._pending


def test_a_mutant_reading_the_live_width_again_fails_the_width_red():
    """Reviewer A (2026-12-12): the fix is load-bearing. With `bb` forced to None the commit reads
    `m.beta.shape[1]` again, and the widened engine reaches a different verdict."""
    import copy
    import inspect
    import textwrap

    from snn_data_lake.readout.online_readout import OnlineReadout

    src = textwrap.dedent(inspect.getsource(GR.commit_percept))
    assert src.count("bb = engine._batch_beta") == 1
    ns = dict(vars(GR))
    exec(src.replace("bb = engine._batch_beta", "bb = None"), ns)
    mutant = ns["commit_percept"]
    eng = _until_pending(_engine(None), SyntheticPerceptStream(seed=SEED))
    stream = SyntheticPerceptStream(seed=SEED + 1)
    width = int(eng._model.beta.shape[1])
    for k in range(15):
        f, c = stream.next()
        eng.observe(f, width if k == 7 else c)
        eng._awake = False
        eng._sleep_n += 1
    widened = copy.deepcopy(eng)
    OnlineReadout.widen(widened._model, width + 1)
    mutant(eng)
    mutant(widened)
    assert widened.last_commit != eng.last_commit


# ---- oracle block 2026-12-15 outcome C: the commit dropped units on slices missing a category ----
@pytest.mark.xfail(
    strict=True,
    reason="the live T5 commit judges a candidate on a slice lacking its category (dormant since "
    "2026-12-16); this must pass before T5_COMMIT_LIVE is switched on again",
)
def test_a_slice_missing_a_buffer_category_gives_no_verdict():
    """RED for the landing's unit loss (cloud trace 2026-12-16, seed 54004, oracle cell, real packs:
    five commits pruned the category-1 unit on post-birth slices holding only category 2; the net
    fell from 3 units to 1). A slice that lacks a category the buffer holds cannot judge a candidate
    carrying it: removing it costs nothing there, and tol 0.0 drops it. Required: no verdict."""
    eng = _until_pending(_engine(None), SyntheticPerceptStream(seed=SEED))
    assert len(set(eng._buf_y)) >= 2, "the control needs a buffer of two categories"
    stream = SyntheticPerceptStream(seed=SEED + 1)
    cat = eng._buf_y[-1]
    for _ in range(15):
        eng.observe(stream.next()[0], cat)
        eng._awake = False
    eng._sleep_n += 2
    before, ids = dict(eng._pending), list(eng._unit_ids)
    GR.commit_percept(eng)
    assert eng.last_commit["judged"] == 0
    assert eng._pending == before and eng._unit_ids == ids


def test_t5_ships_dormant_and_the_engine_keeps_no_candidate(monkeypatch):
    """The fix: with T5_COMMIT_LIVE at its shipped value no unit is ever PENDING, the commit judges
    nothing, and the refit prune runs on every unit (eligible=None), the pre-T5 path that main's
    oracle block measured."""
    assert SHIPPED_T5 is False
    GR.T5_COMMIT_LIVE = SHIPPED_T5
    seen = []
    real = LC.heldout_prune

    def spy(S, Y, y, solve, tol=0.0, eligible=None, **kw):
        seen.append(eligible)
        return real(S, Y, y, solve, tol, eligible=eligible, **kw)

    monkeypatch.setattr(LC, "heldout_prune", spy)
    eng = _engine(None)
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(200):
        eng.observe(*stream.next())
        eng.tick()
        assert not eng._pending
    assert eng.grown_units > 0, "the positive control grew nothing"
    assert GR.commit_percept(eng) is None
    assert seen and all(e is None for e in seen)
