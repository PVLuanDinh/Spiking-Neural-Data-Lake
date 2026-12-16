"""Grower restart state (specs/022-unified-brain-arc/evidence/grower-restart-state-DESIGN-1211.md,
sections 8-9): a restarted engine equals an uninterrupted run with a SESSION BOUNDARY at the kill
point (never "equals live"). The session-cut twin is the live engine with `_prev = None` set at the
kill point, exactly what a new session does. Fixture only: tmp ledgers, the step-11 slot harness,
the reading held UNSOLVED (so the slot opens on its chances), flag off (no gram, no full_history).
"""

import shutil

import pytest

torch = pytest.importorskip("torch")

from test_gap4_fold_count import N_UNITS, SEED, _feats  # noqa: E402
from test_gap4_step11_resync import _Run  # noqa: E402

from snn_data_lake.growth import grower as GR  # noqa: E402
from snn_data_lake.growth.growth_loop import Ledger  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    ENGINE_STATE,
    SLEEP_MARK_KIND,
    NeurogenesisSelfImprove,
)

KILLS = (60, 100, 160, 260)
AFTER = 140  # seven refits past every kill point


@pytest.fixture(autouse=True)
def _unsolved(monkeypatch):
    real = GR.percept_reading
    monkeypatch.setattr(
        GR, "percept_reading", lambda e: GR.UNMATCHED if real(e) == GR.UNMATCHED else GR.UNSOLVED
    )


@pytest.fixture
def dues(monkeypatch):
    """Every commit's due set and sleep number, per engine (what commit_percept decides on)."""
    seen = {}
    real = GR.commit_percept

    def spy(engine):
        now = int(engine._sleep_n)
        due = sorted(
            u for u, p in engine._pending.items() if p["sleep"] < now and u in engine._unit_ids
        )
        seen.setdefault(id(engine), []).append((int(engine.ticks), now, due))
        return real(engine)

    monkeypatch.setattr(GR, "commit_percept", spy)
    return seen


def _model(e):
    m = e._model
    if m is None:
        return None
    W, b, beta = (t.numpy().tobytes() for t in (m.W, m.b, m.beta))
    return (W, b, beta, tuple(e._unit_ids))


def _restart(tmp_path, run, *, before_hydration=False):
    """A new process on a COPY of the run's ledger and journal (the run itself goes on as the twin).
    `before_hydration` restores the blob first, as Brain._make_neuro does."""
    blob, events = run.eng.growth_state_bytes(), list(run.events)
    path = tmp_path / f"r{run.n}.bin"
    shutil.copy(run.led._store._bin.path, path)
    e = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    e.unit_ledger = Ledger(str(path), None)
    e.transition_sink = lambda f, c: True

    def hydrate():
        e.restore_transitions(events, n_units=N_UNITS, current_session=run.session + 1)

    if not before_hydration:
        hydrate()
    assert blob is None or e.restore_growth_state(blob)
    if before_hydration:
        hydrate()
    GR.PerceptProblem(e).install()
    return e


def _cut(run):
    run.eng._prev = None  # the session boundary at the kill point


def _step(engines, n, observe=True):
    for e in engines:
        if observe:
            e.observe(_feats(n), n % 4)
        e.tick()


def _sleep_ids(ledger, start):
    return [
        (r.get("kind"), r.get("sleep_id"), r.get("unit_id"))
        for r in ledger.rows()[start:]
        if "sleep_id" in r
    ]


def _labels(lab):
    def norm(v):
        if isinstance(v, (list, tuple)):
            return tuple(norm(x) for x in v)
        if isinstance(v, dict):
            return {k: norm(x) for k, x in v.items()}
        return v

    return norm(lab)


def _continue(twin, e, n0, steps):
    """Drive both; the next refit and every one after must agree. Returns the first refit tick."""
    first = None
    for i in range(steps):
        n = n0 + 1 + i
        _step((twin, e), n)
        if twin.ticks % twin.refit_every == 0:
            first = first or twin.ticks
            assert _model(twin) == _model(e), f"refit at tick {twin.ticks} differs"
    return first


# ---- RS1 / RS0 ---------------------------------------------------------------------------------


@pytest.mark.parametrize("kill", KILLS)
def test_rs1_next_refit_equals_the_session_cut_twin(tmp_path, kill):
    """RS1 + RS0: nothing copied by hand; state equal at restart, every refit after it equal."""
    run = _Run(tmp_path, "a").drive(kill)
    e = _restart(tmp_path, run)
    _cut(run)
    t = run.eng
    assert (e._appended, e._pending, e._sleep_n) == (t._appended, t._pending, t._sleep_n)
    assert e.last_restore["legacy_pending"] == []
    assert _continue(t, e, kill, AFTER) is not None


def test_rs0_the_cut_is_load_bearing(tmp_path):
    """RS0: the UNCUT twin (carrying `_prev` over the kill) differs from the restart at some kill
    point, so the session boundary is what the equality rests on, not a vacuous match."""
    differs = []
    for kill in KILLS:
        run = _Run(tmp_path, f"u{kill}").drive(kill)
        e = _restart(tmp_path, run)
        t = run.eng  # NOT cut
        for i in range(20):
            _step((t, e), kill + 1 + i)
        differs.append(_model(t) != _model(e))
    assert any(differs)


# ---- RS2 ---------------------------------------------------------------------------------------


@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_rs2_kill_between_birth_and_verdict(tmp_path, dues):
    """A candidate born at the kill point's sleep is judged at the next refit on the same slice."""
    run = _Run(tmp_path, "a").drive(160)
    assert run.eng._pending, "fixture: a candidate is pending at the kill"
    e = _restart(tmp_path, run)
    _cut(run)
    t = run.eng
    t0, e0 = len(run.led.rows()), len(e.unit_ledger.rows())
    for i in range(20):
        _step((t, e), 161 + i)
    assert t.last_commit is not None and t.last_commit["judged"] >= 1
    assert e.last_commit == t.last_commit
    assert dues[id(e)] == dues[id(t)][-len(dues[id(e)]) :]
    assert _sleep_ids(e.unit_ledger, e0) == _sleep_ids(run.led, t0)
    assert _model(e) == _model(t)


@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_mutant_birth_mark_dropped_from_the_fold_fails_rs1_and_rs2(tmp_path, monkeypatch):
    real = GR._fold_pending

    def mark0(ledger, births, ids, mark_now):
        stripped = {u: {k: v for k, v in b.items() if k != "birth_mark"} for u, b in births.items()}
        pending, n, legacy = real(ledger, stripped, ids, 0)
        return pending, n, []

    monkeypatch.setattr(GR, "_fold_pending", mark0)
    run = _Run(tmp_path, "a").drive(160)
    e = _restart(tmp_path, run)
    _cut(run)
    for i in range(20):
        _step((run.eng, e), 161 + i)
    assert e.last_commit != run.eng.last_commit or _model(e) != _model(run.eng)


# ---- RS3 ---------------------------------------------------------------------------------------


@pytest.mark.parametrize("before_hydration", [False, True])
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_rs3_legacy_pending_row_takes_the_journal_total_and_is_named(
    tmp_path, monkeypatch, before_hydration
):
    """A birth row without `birth_mark` (written before this build) keeps T5's rule: only rows
    buffered after the restart are certainly post-birth, so mark = the global count at restore. In
    either boot order (Brain restores the blob before hydration)."""
    real = Ledger.record_units

    def legacy(self, units, labels, problem, batch, *, encoder, extra=None):
        extra = {u: {k: v for k, v in x.items() if k != "birth_mark"} for u, x in extra.items()}
        return real(self, units, labels, problem, batch, encoder=encoder, extra=extra)

    monkeypatch.setattr(Ledger, "record_units", legacy)
    run = _Run(tmp_path, "a").drive(160)
    assert run.eng._pending
    e = _restart(tmp_path, run, before_hydration=before_hydration)
    total = e.transition_origin["total"]
    assert e._appended == total
    assert sorted(e.last_restore["legacy_pending"]) == sorted(run.eng._pending)
    assert {u: p["mark"] for u, p in e._pending.items()} == {u: total for u in run.eng._pending}


# ---- RS5 ---------------------------------------------------------------------------------------


class _Refusing(_Run):
    """The step-11 harness whose sink refuses chosen percepts (a pseq is spent, no event lands)."""

    REFUSE = frozenset({7, 8, 33, 61, 95})

    def _sink(self, feats, cat):
        if self.n in self.REFUSE:
            self.seq += 1
            self.pseq += 1  # the gap hydration breaks the chain at
            return False
        return super()._sink(feats, cat)

    def drive(self, n):
        for _ in range(n):
            self.n += 1
            try:
                self.eng.observe(_feats(self.n), self.n % 4)
            except RuntimeError:
                pass  # the refused write: the observation is not buffered
            self.eng.tick()
        return self


def test_rs5_appended_with_refusals_gaps_and_two_session_boundaries(tmp_path):
    run = _Refusing(tmp_path, "a")
    twin = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    refused = _Refusing.REFUSE
    twin.transition_sink = lambda f, c, r=run: r.n not in refused
    for stop in (40, 80, 120):
        while run.n < stop:
            run.drive(1)
            try:
                twin.observe(_feats(run.n), run.n % 4)
            except RuntimeError:
                pass
        run.boot()  # a session boundary: a new process hydrates the journal
        twin._prev = None
        assert run.eng._appended == twin._appended, f"drift at {stop}"
    # 120 percepts, 3 session starts pair with nothing, each refusal breaks the pair into and out of
    # it (7 and 8 are adjacent: 3 pairs, not 4): 120 - 3 - (2 * 5 - 1)
    assert twin._appended == 108


# ---- RS6 ---------------------------------------------------------------------------------------

#: (name, steps driven with observe+tick, then the kill action, then the continuation)
PHASES = {
    "mid_sleep": (165, "tick"),  # sleep 165's second tick: no row written in it
    "just_after_sleep_boundary": (165, None),  # sleep 165 just began
    "just_before_sleep_boundary": (165, "observe"),  # awake, the next tick begins sleep 166
    "just_before_due_refit": (179, None),
    "just_after_due_refit": (180, None),
}


def _rs6(tmp_path, phase, dues):
    k, act = PHASES[phase]
    run = _Run(tmp_path, phase).drive(k)
    if act == "tick":
        run.eng.tick()
    elif act == "observe":
        run.n += 1
        run.eng.observe(_feats(run.n), run.n % 4)
    e = _restart(tmp_path, run)
    _cut(run)
    t = run.eng
    t0, e0 = len(run.led.rows()), len(e.unit_ledger.rows())
    # first sleep-only ticks through the next refit (the no-observe edge), then normal steps
    while t.ticks % t.refit_every:
        _step((t, e), 0, observe=False)
    _step((t, e), 0, observe=False)
    n = run.n
    for _ in range(60):
        n += 1
        _step((t, e), n)
    return t, e, run.led, t0, e0


#: sec 10.3's AWAKE_EDGE ("just_before_sleep_boundary") is closed by sec 11 path (a): `_awake` is
#: restored from landed percepts, so every phase is a plain red.
@pytest.mark.parametrize("phase", sorted(PHASES))
def test_rs6_due_sets_and_sleep_ids_equal_the_twin(tmp_path, dues, phase):
    t, e, led, t0, e0 = _rs6(tmp_path, phase, dues)
    mine, theirs = dues.get(id(e), []), dues.get(id(t), [])
    assert mine, "fixture: a refit ran after the restart"
    assert mine == theirs[-len(mine) :]
    assert _sleep_ids(e.unit_ledger, e0) == _sleep_ids(led, t0)
    assert e._sleep_n == t._sleep_n


def test_rs6_mutant_no_marker_fails_mid_sleep(tmp_path, dues, monkeypatch):
    real = Ledger.record_event

    def drop(self, row):
        if row.get("kind") == SLEEP_MARK_KIND:
            return None
        return real(self, row)

    monkeypatch.setattr(Ledger, "record_event", drop)
    t, e, led, t0, e0 = _rs6(tmp_path, "mid_sleep", dues)
    assert _sleep_ids(e.unit_ledger, e0) != _sleep_ids(led, t0) or e._sleep_n != t._sleep_n


def test_rs6_marker_is_written_before_the_sleep_advances(tmp_path):
    """A refused marker write raises with nothing changed; the next tick retries the sleep."""
    run = _Run(tmp_path, "a").drive(5)
    e = run.eng
    e.observe(_feats(6), 2)
    before = (e.ticks, e._sleep_n, e._awake)
    real = e.unit_ledger.record_event
    e.unit_ledger.record_event = lambda row: (_ for _ in ()).throw(OSError("disk"))
    with pytest.raises(OSError):
        e.tick()
    assert (e.ticks, e._sleep_n, e._awake) == before
    e.unit_ledger.record_event = real
    e.tick()
    assert e._sleep_n == before[1] + 1
    marks = [r for r in run.led.rows() if r.get("kind") == SLEEP_MARK_KIND]
    assert marks[-1]["sleep_n"] == e._sleep_n and marks[-1]["tick"] == e.ticks


# ---- RS7 / RS8 ---------------------------------------------------------------------------------


def test_rs7_unit_labels_equal_modulo_sequence_type(tmp_path):
    run = _Run(tmp_path, "a").drive(160)
    e = _restart(tmp_path, run)
    assert e._unit_labels.keys() == run.eng._unit_labels.keys()
    assert _labels(e._unit_labels) == _labels(run.eng._unit_labels)
    moved = {u: dict(v) for u, v in e._unit_labels.items()}
    u = next(iter(moved))
    moved[u]["layer"] = "moved"
    assert _labels(moved) != _labels(run.eng._unit_labels)  # a value change fails it


def _blob_view(e, k):
    v = getattr(e, k)
    if k == "trajectory":
        return e._traj_tail(v)
    if k == "_model":
        return _model(e)[:3]
    if isinstance(v, torch.Tensor):
        return v.numpy().tobytes()
    if k == "_placement":
        return [(float(d), lay, int(s)) for d, lay, s in v]
    return v


def test_rs8_census_every_attribute_classified_and_blob_entries_round_trip(tmp_path):
    fresh = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    run = _Run(tmp_path, "a").drive(160)
    e = _restart(tmp_path, run)
    seen = set(vars(fresh)) | set(vars(run.eng)) | set(vars(e))
    missing = sorted(seen - set(ENGINE_STATE))
    assert not missing, f"unclassified engine state: {missing}"
    assert {c for c, _why in ENGINE_STATE.values()} == {"blob", "fold", "process"}
    assert all(why for _c, why in ENGINE_STATE.values())
    wrong = [
        k
        for k, (c, _w) in ENGINE_STATE.items()
        if c == "blob" and k in vars(run.eng) and _blob_view(e, k) != _blob_view(run.eng, k)
    ]
    assert not wrong, f"blob entries a round trip does not reproduce: {wrong}"


# ---- sec 11: the sleep-id census and path (a) ----------------------------------------------------


def test_sleep_id_census_every_reader_is_named():
    """Step 1 (sec 11.1): every src file that reads the sleep number or forms a sleep id. A new
    consumer fails here until the census names it."""
    import pathlib
    import re

    src = pathlib.Path(__file__).resolve().parents[1] / "src"
    pat = re.compile(r"_sleep_n\b|_sleep_id\(|percept-sleep-")
    hits = sorted(
        f.relative_to(src).as_posix() for f in src.rglob("*.py") if pat.search(f.read_text("utf-8"))
    )
    assert hits == [
        "snn_data_lake/engine/brain.py",  # telemetry "sleeps" (/api/state), report only
        "snn_data_lake/growth/grower.py",  # due set, sid in A12 rows, pending, fold
        "snn_data_lake/growth/neurogenesis_engine.py",  # tick, marker, stuck-filling age report
    ]


def test_sleep_id_enters_the_mask_digest_and_the_committed_pair():
    """Step 1's finding: the sleep id is hashed into `mask_digest` (sha256 over the prepared row),
    which the sleep_save rows, the commit row and unit_label_gate's committed (sleep_id,
    mask_digest) check carry. Sleep ids one behind write different digests: (b) is out."""
    from snn_data_lake.instruments.sleep_mask_apply import prepare

    a = prepare("percept-sleep-165", 180, kept=[5])
    b = prepare("percept-sleep-166", 180, kept=[5])
    assert a["mask_digest"] != b["mask_digest"]


def test_a_refused_write_wakes_nothing(tmp_path):
    """Live move named in sec 11: only a LANDED percept wakes (and counts)."""
    run = _Run(tmp_path, "a").drive(3)
    e = run.eng
    assert not e._awake
    n0 = e._percepts
    e.transition_sink = lambda f, c: False
    with pytest.raises(RuntimeError):
        e.observe(_feats(4), 0)
    assert not e._awake and e._percepts == n0
    with pytest.raises(ValueError):
        e.observe([0.0], 0)  # a malformed width wakes nothing either
    assert not e._awake and e._percepts == n0


def test_marker_carries_the_landed_count_and_restore_reads_it(tmp_path):
    run = _Run(tmp_path, "a").drive(30)
    marks = [r for r in run.led.rows() if r.get("kind") == SLEEP_MARK_KIND]
    assert [m["percepts"] for m in marks] == list(range(1, 31))
    assert _restart(tmp_path, run)._awake is False  # every landed percept was followed by a sleep
    run.n += 1
    run.eng.observe(_feats(run.n), run.n % 4)
    e = _restart(tmp_path, run)
    assert e._awake is True and e._percepts == run.eng._percepts == 31


def test_no_marker_yet_wakes_iff_a_percept_landed(tmp_path):
    run = _Run(tmp_path, "a")
    run.n += 1
    run.eng.observe(_feats(1), 1)  # killed before the first tick
    assert _restart(tmp_path, run)._awake is True


@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_first_boot_on_a_legacy_lake_restores_awake_and_numbers_on(tmp_path, monkeypatch):
    """Sec 11.4: the live lake has percepts and sleep rows but no percept_sleep marker. Its first
    boot after the upgrade restores AWAKE, whatever state it shut down in. The first tick begins
    sleep fold + 1 (the highest sleep_save / birth sleep + 1), observe or not, so the id is above
    every id the lake holds and nothing is reused."""
    real = Ledger.record_event

    def legacy(self, row):  # a lake written before markers
        return None if row.get("kind") == SLEEP_MARK_KIND else real(self, row)

    with monkeypatch.context() as m:  # R3: undo() would also drop the fixture's flags
        m.setattr(Ledger, "record_event", legacy)
        run = _Run(tmp_path, "a").drive(165)  # shut down asleep (every percept followed by a sleep)
    rows = run.led.rows()
    assert not [r for r in rows if r.get("kind") == SLEEP_MARK_KIND]
    held = [int(r["sleep_n"]) for r in rows if "sleep_n" in r]
    held += [int(p["sleep"]) for p in run.eng._pending.values()]
    e = _restart(tmp_path, run)
    assert e._awake is True
    fold = e._sleep_n
    assert fold == max(held)
    e.tick()  # no observe
    assert e._sleep_n == fold + 1 > max(held)
