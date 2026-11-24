"""E2 residual: a foreign BinLog construction must not truncate a live goal-slot holder's tail.

Reds R1, R2, R4, R5 (+ the N1 fail-closed red) are red on base e8f6d53e and green with the guard in
BinLog._repair_torn_tail; controls C1, C3, C4 are green on both; C2 is an ablation of the method.
Everything runs in ONE process on tmp_path lakes: a raw lock_one handle on the sidecar NOT in
binlog._HELD reads as a foreign process (two handles of one process conflict on Windows and POSIX).
No sleeps as synchronisation; retry knobs are patched with raising=False so the reds run on base.
"""

import os
import sys
import time

import pytest

from snn_data_lake.substrate import binlog
from snn_data_lake.substrate.binlog import _LEN, _MAGIC, BinLog

# N3: capture the REAL primitives at import, so a test that monkeypatches binlog.lock_one (R4, C2,
# the OSError red) cannot make the helpers re-enter its wrapper or inflate its call count.
real_lock_one = binlog.lock_one
real_unlock_close = binlog._unlock_close
real_getsize = os.path.getsize

# on base the class does not exist: OSError is the base contract (the raise must still happen)
DEFERRED = getattr(binlog, "BinLogRepairDeferred", OSError)

P1 = b"A" * 30
P2 = b"B" * 40


def _frame(payload):
    return _LEN.pack(len(payload)) + payload


F1, F2 = _frame(P1), _frame(P2)
HALF = len(F2) // 2


def _sidecar(lake):
    return lake + ".owner.lock"


def _lake(tmp_path, frames=(F1,), partial=b"", name="lake.bin"):
    path = str(tmp_path / name)
    with open(path, "wb") as f:
        f.write(_MAGIC + b"".join(frames) + partial)
    return path


def _raw_append(path, data):
    with open(path, "ab") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def _replay(path):
    return list(BinLog(path, dedup=False).replay())


@pytest.fixture
def holders():
    live = []
    yield live
    for fh in live:
        try:
            real_unlock_close(fh)
        except Exception:
            pass


def _hold(lake, live):
    fh = real_lock_one(_sidecar(lake))
    assert fh is not None, "test setup: the sidecar must be lockable"
    live.append(fh)
    return fh


def _free(fh, lake, live):
    """Unlock then close, then POLL until the slot is really free (a close lags on nt)."""
    real_unlock_close(fh)
    live.remove(fh)
    end = time.monotonic() + 10.0
    while time.monotonic() < end:
        probe = real_lock_one(_sidecar(lake))
        if probe is not None:
            real_unlock_close(probe)  # the probe must not keep the slot
            return
        time.sleep(0.05)
    raise AssertionError("the slot never became free")


def _knobs(monkeypatch, tries, wait=0):
    monkeypatch.setattr(binlog, "_REPAIR_TRIES", tries, raising=False)
    monkeypatch.setattr(binlog, "_REPAIR_WAIT_S", wait, raising=False)


# ----------------------------------------------------------------------------------------------
# REDS
# ----------------------------------------------------------------------------------------------
def test_a_complete_frame_landing_after_the_scan_is_not_truncated(tmp_path, monkeypatch, holders):
    """R1 (loss A, valid bytes; also pins the PEEK via inst._deferred is False).
    RED ON BASE: the hook appends frame2 at the getsize of
    _repair_torn_tail (after the scan stopped at the end of frame1), so valid < size and base cuts
    the complete frame2: 1 row. R1 is the loss-A pin ON BASE; under the fix it is held by the peek,
    and its attributing mutant is 'truncate to the step-1 valid without consulting the sidecar'
    (today's code), not any mutant of the lock logic."""
    lake = _lake(tmp_path)
    _knobs(monkeypatch, 3)
    _hold(lake, holders)
    fired = []

    def hook(p):
        if not fired and sys._getframe(1).f_code.co_name == "_repair_torn_tail":
            fired.append(1)
            _raw_append(lake, F2)
        return real_getsize(p)

    with monkeypatch.context() as m:  # os.path is process-global: scope the hook to the build
        m.setattr(os.path, "getsize", hook)
        inst = BinLog(lake, dedup=False)
    assert fired, "instrument: the hook never fired inside _repair_torn_tail"
    with open(lake, "rb") as f:
        assert f.read() == _MAGIC + F1 + F2, "the complete frame2 was truncated"
    assert _replay(lake) == [P1, P2]
    # the peek saw the frame complete: no deferral (mutant: peek disabled -> deferred True)
    assert getattr(inst, "_deferred", True) is False


def test_a_partial_frame_of_a_live_holder_is_left_alone_and_the_instance_defers(
    tmp_path, monkeypatch, holders
):
    """R2 (loss B). RED ON BASE: the half frame is truncated (the size shrinks), the second half is
    stranded as garbage and a fresh replay yields 1 row."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    size0 = os.path.getsize(lake)
    _knobs(monkeypatch, 3)
    holder = _hold(lake, holders)
    calls = []

    def counting(path):
        calls.append(path)
        return real_lock_one(path)

    monkeypatch.setattr(binlog, "lock_one", counting)
    inst = BinLog(lake, dedup=False)
    assert os.path.getsize(lake) == size0, "the live holder's partial frame was truncated"
    assert len(calls) == 3, "the bounded wait must make exactly 'tries' lock attempts"
    assert list(inst.replay()) == [P1]
    assert getattr(inst, "_deferred", False) is True
    _raw_append(lake, F2[HALF:])  # the holder finishes its frame
    _free(holder, lake, holders)
    assert _replay(lake) == [P1, P2]


def test_the_decision_to_truncate_is_made_on_a_scan_taken_under_the_lock(
    tmp_path, monkeypatch, holders
):
    """R4 (blocking 1). RED ON BASE: the wrapper is never called (the repair does not consult the
    lock) and the half frame is cut. MUTANT 'truncate to the old valid after acquiring' cuts the
    completed frame2 (1 row): red. The wrapper's side effect happens AFTER the peek, so the peek
    cannot rescue that mutant."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    _knobs(monkeypatch, 5)
    holder = _hold(lake, holders)
    calls = []

    def wrapper(path):
        calls.append(path)
        if len(calls) == 2:  # the holder completes its frame and releases, THEN we acquire
            _raw_append(lake, F2[HALF:])
            _free(holder, lake, holders)
        return real_lock_one(path)

    monkeypatch.setattr(binlog, "lock_one", wrapper)
    BinLog(lake, dedup=False)
    assert len(calls) >= 2, "the repair never consulted the sidecar lock"
    with open(lake, "rb") as f:
        assert f.read() == _MAGIC + F1 + F2, "a frame completed before the lock was cut"
    assert _replay(lake) == [P1, P2]


@pytest.mark.parametrize("dedup", [False, True])
def test_a_deferred_instance_heals_at_write_time(tmp_path, monkeypatch, holders, dedup):
    """R5 (blocking 3). RED ON BASE: the half frame was truncated at construction and the append
    succeeds: DID NOT RAISE. MUTANT 'latched flag' raises forever: red at the second append."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    size0 = os.path.getsize(lake)
    _knobs(monkeypatch, 1)
    holder = _hold(lake, holders)
    inst = BinLog(lake, dedup=dedup)
    with pytest.raises(DEFERRED):
        inst.append(b"x")
    assert os.path.getsize(lake) == size0, "a refused write must not touch the file"
    _raw_append(lake, F2[HALF:])
    _free(holder, lake, holders)
    assert inst.append(b"x") is True  # the SAME instance, never latched
    assert _replay(lake) == [P1, P2, b"x"]
    assert inst.count() == 3, "_load_state must resync the count with the holder's frames"
    if dedup:
        assert inst.append(P2) is False, "the resynced _seen must hold the holder's payload"


def test_an_unlockable_sidecar_fails_closed(tmp_path, monkeypatch):
    """N1 (review 2). A sidecar EXISTS but lock_one raises OSError (unwritable directory, read-only
    file): that says nothing about whether a holder exists, so the repair must not fall through to
    an unlocked truncate. RED ON BASE: base truncates without looking at any sidecar."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    with open(_sidecar(lake), "a"):
        pass
    size0 = os.path.getsize(lake)
    _knobs(monkeypatch, 2)

    def boom(path):
        raise PermissionError("sidecar not lockable")

    monkeypatch.setattr(binlog, "lock_one", boom)
    inst = BinLog(lake, dedup=False)
    assert os.path.getsize(lake) == size0, "an OSError from lock_one restored the unlocked truncate"
    assert getattr(inst, "_deferred", False) is True
    with pytest.raises(DEFERRED):
        inst.append(b"x")


# ----------------------------------------------------------------------------------------------
# CONTROLS (not the method)
# ----------------------------------------------------------------------------------------------
def test_crash_recovery_still_truncates_when_the_sidecar_is_unheld(tmp_path, monkeypatch):
    """C1. The holder was killed (the OS released the lock): torn AND unheld is crash recovery.
    Green on base and must stay green; separates the method from a 'never repair' mutant."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    with open(_sidecar(lake), "a"):
        pass
    _knobs(monkeypatch, 3)
    inst = BinLog(lake, dedup=False)
    assert os.path.getsize(lake) == len(_MAGIC) + len(F1)
    assert inst.append(P2) is True
    assert _replay(lake) == [P1, P2]


def test_neutering_the_lock_consult_brings_back_the_loss(tmp_path, monkeypatch, holders):
    """C2 (ablation of the method, NOT the method; needs the mechanism to mean anything). With
    lock_one stubbed to a free handle on an unrelated path the repair believes the slot is free and
    truncates R2's plant: the loss is back. Restricted to R2's plant (review N2): on R1's plant the
    under-lock re-scan would see the COMPLETE frame2 and rightly cut nothing."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    _knobs(monkeypatch, 3)
    _hold(lake, holders)
    ctl = str(tmp_path / "unrelated.ctl")
    monkeypatch.setattr(binlog, "lock_one", lambda path: real_lock_one(ctl))
    BinLog(lake, dedup=False)
    assert os.path.getsize(lake) == len(_MAGIC) + len(F1), "the stub did not reproduce the loss"


def test_an_in_process_holder_repairs_as_today(tmp_path, monkeypatch):
    """C3. This process holds the slot (key in _HELD): the repair truncates as before. Pins the
    scope line. Green on base."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    _knobs(monkeypatch, 3)
    token, reason = binlog.acquire_owner(_sidecar(lake))
    assert token is not None, reason
    try:
        BinLog(lake, dedup=False)
        assert os.path.getsize(lake) == len(_MAGIC) + len(F1)
    finally:
        binlog.release_owner(token)


def test_no_sidecar_is_created_by_a_clean_or_a_torn_repair_without_one(tmp_path):
    """C4. A clean construction creates no sidecar; a torn lake WITHOUT one is truncated as today
    and still creates none (litter / cost claim). Green on base."""
    clean = _lake(tmp_path, name="clean.bin")
    BinLog(clean, dedup=False)
    assert not os.path.exists(_sidecar(clean))
    torn = _lake(tmp_path, partial=F2[:HALF], name="torn.bin")
    BinLog(torn, dedup=False)
    assert os.path.getsize(torn) == len(_MAGIC) + len(F1)
    assert not os.path.exists(_sidecar(torn))


@pytest.mark.parametrize("op", ["append", "extend", "rewrite"])
def test_every_writer_refuses_while_deferred(tmp_path, monkeypatch, holders, op):
    """R5b (review C2). Each writer's guard is pinned: a deferred instance must raise and leave
    the file (and the directory) untouched. RED ON BASE: construction truncated the half frame and
    the write succeeds (DID NOT RAISE). Mutants: delete the guard of that writer."""
    lake = _lake(tmp_path, partial=F2[:HALF])
    size0 = os.path.getsize(lake)
    _knobs(monkeypatch, 1)
    _hold(lake, holders)
    inst = BinLog(lake, dedup=False)
    calls = {
        "append": lambda: inst.append(b"x"),
        "extend": lambda: inst.extend([b"x"]),
        "rewrite": lambda: inst.rewrite([P1]),
    }
    before = sorted(os.listdir(tmp_path))
    with pytest.raises(DEFERRED):
        calls[op]()
    assert os.path.getsize(lake) == size0, "a refused write must not touch the file"
    assert sorted(os.listdir(tmp_path)) == before, "a refused write left a temp file"


def test_the_repair_wait_is_bounded_by_the_wall_clock_and_by_scan_count(
    tmp_path, monkeypatch, holders
):
    """C5 (review C1). With the REAL wait, a huge round cap and a short budget, the construction
    returns within about the budget, and only the step-1 scan reads the whole lake (every peek
    resumes from an offset). RED ON BASE: no _scan_valid / no deferral."""
    assert hasattr(BinLog, "_scan_valid"), "no _scan_valid: the guard is absent"
    frames = [_frame(i.to_bytes(4, "little") + b"z" * 26) for i in range(20000)]
    lake = _lake(tmp_path, frames=frames, partial=F2[:HALF])
    # 1000 rounds x ~10 ms wait = ~10-15 s if the deadline regressed: finishes, then reds on
    # elapsed < 5.0 below (10**6 rounds hung for ~10^4 s). Healthy code stops at 0.3 s, ~30 rounds.
    monkeypatch.setattr(binlog, "_REPAIR_TRIES", 1000, raising=False)
    monkeypatch.setattr(binlog, "_REPAIR_BUDGET_S", 0.3, raising=False)
    monkeypatch.setattr(binlog, "_REPAIR_WAIT_S", 0.01, raising=False)
    _hold(lake, holders)
    starts = []
    real_scan = BinLog._scan_valid

    def counting(self, start=None):
        starts.append(start)
        return real_scan(self, start)

    monkeypatch.setattr(BinLog, "_scan_valid", counting)
    t0 = time.monotonic()
    inst = BinLog(lake, dedup=False)
    elapsed = time.monotonic() - t0
    assert inst._deferred is True
    assert elapsed < 5.0, f"the wait is not bounded by the wall clock ({elapsed:.1f} s)"
    assert starts.count(None) <= 2, f"full scans: {starts.count(None)}"
    assert len(starts) > 3, "instrument: the bounded wait never peeked"


def test_the_default_repair_budget_is_one_second():
    """C5b: the shipped constants, by value (they run under home._LOG_LOCK)."""
    assert getattr(binlog, "_REPAIR_BUDGET_S", None) == 1.0
    assert getattr(binlog, "_REPAIR_WAIT_S", None) == 0.01
