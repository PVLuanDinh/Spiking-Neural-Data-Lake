"""Reds of grower-refit-estop-yield-DESIGN-1211.md r1 (section 7; A+B 2026-12-11): the base grower
refit abandons cleanly when its yield check fires (a queued E-STOP), keeps what it had, and never
yields inside a write or the tail. Fixture: the GAP4 step 11 slot harness (tmp ledger, slot,
reading held UNSOLVED)."""

import queue
import threading
import time
import zlib

import pytest

torch = pytest.importorskip("torch")

from test_gap4_step11_resync import _Run  # noqa: E402

from snn_data_lake.growth import grower as GR  # noqa: E402
from snn_data_lake.growth import ng_snn  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import SLEEP_MARK_KIND  # noqa: E402

REFIT = 20  # the harness refits every 20 ticks (refit_every default)
#: The quiet refit: no pending candidate to judge (no commit writes in half 1), the refit before
#: it pruned none in its commit (so an empty commit leaves `_commit_pruned` as it was), and a pre
#: ask that writes no opening row (probe). DATED 2026-12-15 (a271c38f4, refit_seed keyed on the
#: refit tick): the new candidate draw leaves 9 candidates pending at refit 140 (born at 120), so
#: 140 commits in half 1 and stopped being quiet; 260 is the first quiet refit of the new draw (240
#: has no pending but follows a commit that pruned one). The reds assert the premise (`_quiet`) so
#: a later draw change fails here by name, not as a row or digest diff.
QUIET = 260


@pytest.fixture(autouse=True)
def _t4_signed_on(monkeypatch):
    """DATED 2026-12-12 (FINDING T4-ORACLE, A+B): the T4 sign draw is dormant by default
    (neurogenesis_engine.T4_SIGN_LIVE = False). These reds' yield points sit in the SIGNED solve's
    BVLS column loop, so they switch it on for the test only; never a live setting."""
    from snn_data_lake.growth import neurogenesis_engine as _ne

    monkeypatch.setattr(_ne, "T4_SIGN_LIVE", True)


@pytest.fixture(autouse=True)
def _unsolved(monkeypatch):
    real = GR.percept_reading
    monkeypatch.setattr(
        GR, "percept_reading", lambda e: GR.UNMATCHED if real(e) == GR.UNMATCHED else GR.UNSOLVED
    )


@pytest.fixture
def phase(monkeypatch):
    """The phase stack: 'commit' while commit_percept runs, 'tail' once prune_unearned returned."""
    stack = ["-"]
    real_commit = GR.commit_percept

    def commit(e):
        stack.append("commit")
        try:
            return real_commit(e)
        finally:
            stack.pop()

    real_prune = ng_snn.NGSNN.prune_unearned

    def prune(self, *a, **k):
        out = real_prune(self, *a, **k)
        stack.append("tail")
        return out

    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove as NE

    real_once = NE._refit_once

    def once(self):
        stack[:] = ["-"]  # each refit starts outside commit and tail
        return real_once(self)

    monkeypatch.setattr(GR, "commit_percept", commit)
    monkeypatch.setattr(ng_snn.NGSNN, "prune_unearned", prune)
    monkeypatch.setattr(NE, "_refit_once", once)
    return stack


class _Check:
    """A planted yield check: answers `when(phase)` and counts its calls."""

    def __init__(self, stack, when):
        self.stack, self.when, self.calls, self.fired_at = stack, when, 0, None

    def __call__(self):
        self.calls += 1
        hit = bool(self.when(self.stack[-1]))
        if hit and self.fired_at is None:
            self.fired_at = time.perf_counter()
        return hit


def _rows(run):
    return [dict(r) for r in run.led.rows()]


def _slot(run):
    p = run.prob
    return repr(
        (
            p.readings,
            p.events,
            p.mode,
            p.allowance,
            p.spend,
            p._last_k,
            p._last_r,
            p._c0,
            p._resumed,
        )
    )


def _blob_crc(e):
    """crc32 of the growth blob's members except `ticks` (the tick advances it, refit or not) and
    `ledger_watermark` (the row count: the tick's own `percept_sleep` marker advances it, refit or
    not; grower-restart-state-DESIGN-1211.md sec 9.1; `_digest` compares the rows apart)."""
    import io

    import numpy as np

    blob = e.growth_state_bytes()
    if blob is None:
        return None
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        keep = [k for k in z.files if k not in ("ticks", "ledger_watermark")]
        return zlib.crc32(b"".join(k.encode() + z[k].tobytes() for k in keep))


def _digest(run):
    e = run.eng
    return (
        _blob_crc(e),
        len(e.baselines),
        getattr(e, "_pruned", 0),
        e.slot_cause,
        e._commit_pruned,
        len(e.trajectory),
        len(e.refit_records),
        _slot(run),
        [r for r in run.led.rows() if r.get("kind") != SLEEP_MARK_KIND],
        len([r for r in run.led.rows() if r.get("kind") == SLEEP_MARK_KIND]) - run.eng._sleep_n,
    )


def _to_refit(run, tick):
    """Drive to the tick before refit `tick` (a multiple of REFIT), then observe its percept."""
    run.drive(tick - 1 - run.n)
    run.n += 1
    run.eng.observe(GR_feats(run.n), run.n % 4)


def GR_feats(n):
    from test_gap4_fold_count import _feats

    return _feats(n)


def _refit_tick(run):
    run.eng.tick()


def _quiet(run):
    assert not run.eng._pending and run.eng._commit_pruned == 0, (
        f"refit {QUIET} is not quiet: candidates pending or a commit prune before it "
        "(re-probe QUIET)"
    )


def test_Y0_unarmed_and_never_firing_checks_are_byte_identical(tmp_path):
    a, b = _Run(tmp_path, "a"), _Run(tmp_path, "b")
    b.eng.abort_check = lambda: False
    a.drive(100)
    b.drive(100)
    assert a.eng.growth_state_bytes() == b.eng.growth_state_bytes()
    assert _rows(a) == _rows(b) and _slot(a) == _slot(b)
    assert a.eng.refit_abandoned == b.eng.refit_abandoned == 0


def test_Y1_half_two_abort_keeps_the_model_and_writes_nothing(tmp_path, phase, capsys):
    run = _Run(tmp_path)
    _to_refit(run, QUIET)  # the quiet refit: no commit judging, its pre ask writes no row (probe)
    _quiet(run)
    m0, beta0 = run.eng._model, run.eng._model.beta.numpy().tobytes()
    before = _digest(run)
    chk = _Check(phase, lambda ph: ph == "-")  # the first armed solve outside the commit (in fit)
    run.eng.abort_check = chk
    _refit_tick(run)
    assert run.eng.refit_abandoned == 1 and chk.fired_at is not None
    assert run.eng._model is m0 and run.eng._model.beta.numpy().tobytes() == beta0
    assert _digest(run) == before  # Y8 (half 2 with an empty commit = the refit's start)
    assert "[grower] refit abandoned" in capsys.readouterr().out
    assert run.eng._model.yield_check is None


def test_Y2_half_one_abort_in_the_commit_judging_writes_no_commit_row(tmp_path, phase):
    run = _Run(tmp_path)
    _to_refit(run, 60)  # refit 60: the commit judges pending candidates with solves (probe)
    pending = dict(run.eng._pending)
    assert pending
    before = _digest(run)
    chk = _Check(phase, lambda ph: ph == "commit")
    run.eng.abort_check = chk
    _refit_tick(run)
    assert run.eng.refit_abandoned == 1 and chk.fired_at is not None
    assert run.eng._pending == pending  # still PENDING, nothing judged
    assert _digest(run) == before  # Y8 (half 1)


def test_Y3_the_tail_is_unarmed_and_the_next_refit_yields(tmp_path, phase):
    run = _Run(tmp_path)
    _to_refit(run, 140)
    n_traj = len(run.eng.trajectory)
    chk = _Check(phase, lambda ph: ph == "tail")  # true only after prune_unearned returned
    run.eng.abort_check = chk
    _refit_tick(run)
    assert run.eng.refit_abandoned == 0 and len(run.eng.trajectory) == n_traj + 1
    assert chk.fired_at is None  # never asked in the tail
    _to_refit(run, 160)
    chk.when = lambda ph: True  # the next refit: true at its first armed solve
    _refit_tick(run)
    assert run.eng.refit_abandoned == 1


def test_Y8_mutant_without_rollback_is_caught(tmp_path, phase, monkeypatch):
    run = _Run(tmp_path)
    _to_refit(run, 140)
    before = _digest(run)
    monkeypatch.setattr(type(run.eng), "_yield_rollback", lambda self, snap: None)
    run.eng.abort_check = _Check(phase, lambda ph: ph == "-")
    _refit_tick(run)
    assert _digest(run) != before


def test_Y9_a_pre_row_then_abort_then_next_refit_gives_exactly_the_unaborted_row(tmp_path, phase):
    a, b = _Run(tmp_path, "a"), _Run(tmp_path, "b")
    for r in (a, b):
        _to_refit(r, 100)  # refit 100: its pre ask writes an opening row (probe)
    n_open = len(a.opens())
    a.eng.abort_check = _Check(phase, lambda ph: ph == "-")
    _refit_tick(a)
    _refit_tick(b)
    assert a.eng.refit_abandoned == 1
    assert a.opens() == b.opens() and len(a.opens()) == n_open + 1  # kept, idempotent
    a.eng.abort_check = None
    for r in (a, b):
        r.drive(REFIT)  # the next refit (120)
    assert a.opens() == b.opens()  # exactly one row per boundary: the next pre wrote no second


def test_Y7_Y10_abandon_kill_restart_equals_the_twins(tmp_path, phase, monkeypatch):
    """Y7 (refit QUIET, no pre row): the aborted run equals a twin whose refit QUIET was never
    asked.
    Y10 (refit 100, pre row): abort, restart, finish equals a twin that completed normally.
    'Equal' = the slot's ledger rows (openings + resync rows), and (Y7) every ledger row. Harness
    restart rebuilds from the ledger and the journal; the blob is compared before the kill."""
    for tick, skip_twin in ((QUIET, True), (100, False)):
        a = _Run(tmp_path, f"a{tick}")
        b = _Run(tmp_path, f"b{tick}")
        for r in (a, b):
            _to_refit(r, tick)
        if skip_twin:
            _quiet(a)
        a.eng.abort_check = _Check(phase, lambda ph: ph == "-")
        _refit_tick(a)
        assert a.eng.refit_abandoned == 1
        if skip_twin:
            real = type(b.eng)._refit
            monkeypatch.setattr(type(b.eng), "_refit", lambda self: None)
            _refit_tick(b)
            monkeypatch.setattr(type(b.eng), "_refit", real)
            assert _rows(a) == _rows(b)
            assert a.eng.growth_state_bytes() == b.eng.growth_state_bytes()
        else:
            b.eng.abort_check = None
            _refit_tick(b)
        for r in (a, b):
            r.boot()  # kill + restart over the same ledger and journal
            r.drive(3 * REFIT)
        assert a.opens() == b.opens() and a.resyncs() == b.resyncs()
        if skip_twin:
            assert _rows(a) == _rows(b)


def test_Y7_blob_round_trip_after_the_restart_state_row(tmp_path, phase, monkeypatch):
    """Y7 as written (sec 4), re-run after the restart-state row (its design sec 12): after the
    abort, the BLOB plus the ledger restored into a fresh engine with the same journal gives a next
    refit equal, byte for byte, to a twin whose refit QUIET was never asked, with the twin cut at
    the kill (`_prev = None`, a session boundary)."""
    from test_grower_restart_state import _model, _restart

    a, b = _Run(tmp_path, "a"), _Run(tmp_path, "b")
    for r in (a, b):
        _to_refit(r, QUIET)
    _quiet(a)
    a.eng.abort_check = _Check(phase, lambda ph: ph == "-")
    _refit_tick(a)
    assert a.eng.refit_abandoned == 1
    real = type(b.eng)._refit
    monkeypatch.setattr(type(b.eng), "_refit", lambda self: None)
    _refit_tick(b)
    monkeypatch.setattr(type(b.eng), "_refit", real)
    e = _restart(tmp_path, a)
    b.eng._prev = None
    for n in range(a.n + 1, a.n + 1 + 2 * REFIT):
        for eng in (b.eng, e):
            eng.observe(GR_feats(n), n % 4)
            eng.tick()
        if b.eng.ticks % REFIT == 0:
            assert _model(e) == _model(b.eng), f"refit at tick {b.eng.ticks} differs"


@pytest.mark.timing
def test_Y6_a_fired_check_returns_within_the_bound(tmp_path, phase):
    run = _Run(tmp_path)
    _to_refit(run, 160)  # refit 160: commit judging + fit + prune (probe)
    chk = _Check(phase, lambda ph: ph != "tail" and chk.calls >= 3)
    run.eng.abort_check = chk
    _refit_tick(run)
    assert run.eng.refit_abandoned == 1
    assert time.perf_counter() - chk.fired_at <= 2.0


class _Acts:
    def __init__(self):
        self._q = queue.Queue()
        self._lock = threading.Lock()


def test_Y11_estop_peek_is_read_only():
    acts = _Acts()
    assert GR.estop_queued(acts) is False
    for i, c in enumerate(("HOME", "EMERGENCY_STOP", "RETRACT_ALL")):
        acts._q.put((i + 1, c))
    snap = list(acts._q.queue)
    assert GR.estop_queued(acts) is True
    assert list(acts._q.queue) == snap and acts._q.qsize() == 3
    other = _Acts()
    other._q.put((1, "HOME"))
    assert GR.estop_queued(other) is False


def test_mutant_without_the_per_column_yield_never_abandons(tmp_path, phase, monkeypatch):
    monkeypatch.setattr(ng_snn, "_yield", lambda check: None)
    run = _Run(tmp_path)
    _to_refit(run, 140)
    run.eng.abort_check = _Check(phase, lambda ph: True)
    _refit_tick(run)
    assert run.eng.refit_abandoned == 0


def test_Y12_the_kept_resync_row_case(tmp_path, phase):
    """Q2' kept-row case (A+B): the first refit after a lost-tail boot writes the resync
    row at its pre ask, then the check fires in fit. Next refit: one resync row, equal to the
    unaborted twin's. Abort, restart, finish: equal to the twin that wrote it and completed."""
    a, b = (_Run(tmp_path, n).drive(160) for n in ("a", "b"))
    for r in (a, b):
        r.boot(lose=30)  # restart mode: the first pre ask writes ONE resync row (probe: refit 20)
        _to_refit(r, r.n + REFIT)
    assert not a.resyncs()
    a.eng.abort_check = _Check(phase, lambda ph: ph == "-")
    _refit_tick(a)
    _refit_tick(b)
    assert a.eng.refit_abandoned == 1
    assert len(a.resyncs()) == 1 and a.resyncs() == b.resyncs()  # written once, kept
    a.eng.abort_check = None
    for r in (a, b):
        r.drive(REFIT)  # the next refit
    assert len(a.resyncs()) == 1 and a.resyncs() == b.resyncs()
    for r in (a, b):
        r.boot()  # kill + clean restart, then finish
        r.drive(3 * REFIT)
    assert a.resyncs() == b.resyncs() and a.opens() == b.opens()


@pytest.fixture(autouse=True)
def _t5_live():
    """These tests exercise the T5 commit path, which ships DORMANT (grower.T5_COMMIT_LIVE)."""
    from snn_data_lake.growth import grower

    shipped = grower.T5_COMMIT_LIVE
    grower.T5_COMMIT_LIVE = True
    yield
    grower.T5_COMMIT_LIVE = shipped
