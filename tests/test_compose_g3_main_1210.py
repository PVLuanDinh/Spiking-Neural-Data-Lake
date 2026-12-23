"""Compose of the G3 filtered-births stack onto main (2026-12-10), the A+B ruling's reds.

BinLog torn tail, shape A (A+B ruled): piece 2's fused boot pass is THE scan; only bytes past
its last complete frame go to the E2 owner-lock decision. Conditions 1-5 of the ruling, each
pinned here with its control. Hydrate scope tally (A+B ruled): under a scope, a percept event
of another scope counts only in `out_of_scope`. The scope-None byte-equality against main's and
ours' pre-compose functions was checked out of tree (400 fuzzed streams, both pre-compose sources
from git); it is not pinned here.
"""

import os
import subprocess
import sys

import pytest

from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions, pack_percept
from snn_data_lake.substrate import binlog
from snn_data_lake.substrate.binlog import _LEN, _MAGIC, BinLog

real_lock_one = binlog.lock_one
real_unlock_close = binlog._unlock_close
DEFERRED = binlog.BinLogRepairDeferred
P1, P2 = b"A" * 30, b"B" * 40


def _frame(p):
    return _LEN.pack(len(p)) + p


F1, F2 = _frame(P1), _frame(P2)
HALF = len(F2) // 2


def _lake(tmp_path, frames=(F1,), partial=b""):
    path = str(tmp_path / "lake.bin")
    with open(path, "wb") as f:
        f.write(_MAGIC + b"".join(frames) + partial)
    return path


def _raw_append(path, data):
    with open(path, "ab") as f:
        f.write(data)


@pytest.fixture
def held(tmp_path, monkeypatch):
    """A torn lake whose sidecar is held by a live foreign handle; one lock round, no wait."""
    monkeypatch.setattr(binlog, "_REPAIR_TRIES", 1)
    monkeypatch.setattr(binlog, "_REPAIR_WAIT_S", 0)
    lake = _lake(tmp_path, partial=F2[:HALF])
    fh = real_lock_one(binlog.owner_lock_path(lake))
    assert fh is not None
    box = {"lake": lake, "fh": fh}
    yield box
    if box["fh"] is not None:
        real_unlock_close(box["fh"])


def _release(box):
    real_unlock_close(box["fh"])
    box["fh"] = None


# ---- condition 1: the boot view stops at the last complete frame -----------------------------
@pytest.mark.parametrize("dedup", [False, True])
def test_c1_a_deferred_view_holds_only_the_complete_frames(held, capsys, dedup):
    inst = BinLog(held["lake"], dedup=dedup)
    assert inst._deferred is True
    assert inst.count() == 1 and inst._last == P1 and inst.tag_count(P1[0]) == 1
    assert inst.tag_count(P2[0]) == 0, "the torn tail's first byte was indexed"
    if dedup:
        assert len(inst._seen) == 1
    assert list(inst.replay()) == [P1]
    # condition 4: the boot line and the status name the deferral, the holder and the tail length
    d = inst.deferral
    assert d["tail_bytes"] == HALF and d["valid"] == len(_MAGIC) + len(F1)
    assert binlog.owner_lock_path(held["lake"]) in d["holder"]
    err = capsys.readouterr().err
    assert "DEFERRED" in err and f"{HALF} B" in err and binlog.owner_lock_path(held["lake"]) in err
    assert not inst.catch_up(), "a deferred view adopted the tail through catch_up"


def test_c1_control_no_holder_is_clean_and_not_deferred(tmp_path, capsys):
    inst = BinLog(_lake(tmp_path, partial=F2[:HALF]), dedup=False)
    assert inst._deferred is False and inst.deferral is None and inst.count() == 1
    assert "DEFERRED" not in capsys.readouterr().err


# ---- condition 2: no write past the torn bytes ------------------------------------------------
def test_c2_append_during_deferral_then_release_lands_intact(held):
    lake = held["lake"]
    inst = BinLog(lake, dedup=False)
    size0 = os.path.getsize(lake)
    with pytest.raises(DEFERRED):
        inst.append(b"x")
    assert os.path.getsize(lake) == size0
    _raw_append(lake, F2[HALF:])  # the holder finishes its frame, then releases
    _release(held)
    assert inst.append(b"x") is True
    fresh = BinLog(lake, dedup=False)  # the pass re-run on the healed lake
    assert fresh._deferred is False and fresh.count() == 3
    assert list(fresh.replay()) == [P1, P2, b"x"]


def test_c2_append_after_a_holder_died_mid_frame_cuts_only_the_torn_bytes(held):
    lake = held["lake"]
    inst = BinLog(lake, dedup=False)
    with pytest.raises(DEFERRED):
        inst.append(b"x")
    _release(held)  # dies without finishing: the half frame is garbage now
    assert inst.append(b"x") is True
    assert list(BinLog(lake, dedup=False).replay()) == [P1, b"x"]
    with open(lake, "rb") as f:
        assert f.read() == _MAGIC + F1 + _frame(b"x")


@pytest.mark.parametrize("since", [False, True])
def test_c2_a_streamed_rewrite_during_deferral_refuses(held, tmp_path, since):
    lake = held["lake"]
    inst = BinLog(lake, dedup=False)
    before, size0 = sorted(os.listdir(tmp_path)), os.path.getsize(lake)
    with pytest.raises(DEFERRED):
        inst.rewrite(iter([P1]), since=inst.snapshot() if since else None)
    assert os.path.getsize(lake) == size0 and sorted(os.listdir(tmp_path)) == before


# ---- condition 3: "holder alive" is the OS lock, not a file ------------------------------------
def test_c3_a_stale_lock_file_whose_holder_died_truncates(tmp_path):
    lake = _lake(tmp_path, partial=F2[:HALF])
    side = binlog.owner_lock_path(lake)
    code = (
        "import sys; from snn_data_lake.substrate import binlog as b; "
        "fh = b.lock_one(sys.argv[1]); assert fh is not None; print('locked')"
    )
    out = subprocess.run([sys.executable, "-c", code, side], capture_output=True, text=True)
    assert out.returncode == 0 and "locked" in out.stdout, out.stderr  # the holder ran, then died
    assert os.path.exists(side), "the dead holder's lock file must be left behind"
    inst = BinLog(lake, dedup=False)
    assert inst._deferred is False and os.path.getsize(lake) == len(_MAGIC) + len(F1)


def test_c3_control_a_live_holder_in_another_process_defers(tmp_path, monkeypatch):
    monkeypatch.setattr(binlog, "_REPAIR_TRIES", 1)
    monkeypatch.setattr(binlog, "_REPAIR_WAIT_S", 0)
    lake = _lake(tmp_path, partial=F2[:HALF])
    side = binlog.owner_lock_path(lake)
    code = (
        "import sys; from snn_data_lake.substrate import binlog as b; "
        "fh = b.lock_one(sys.argv[1]); print('locked', flush=True); sys.stdin.read()"
    )
    child = subprocess.Popen(
        [sys.executable, "-c", code, side], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
    )
    try:
        assert child.stdout.readline().strip() == "locked"
        inst = BinLog(lake, dedup=False)
        assert inst._deferred is True and os.path.getsize(lake) == len(_MAGIC) + len(F1) + HALF
    finally:
        child.stdin.close()
        child.wait(timeout=30)


# ---- condition 4: healing is the one second pass ----------------------------------------------
def test_c4_a_heal_runs_the_boot_pass_exactly_once_more(held, monkeypatch):
    calls = []
    real = BinLog._repair_torn_tail

    def counting(self, end):
        calls.append(end)
        return real(self, end)

    monkeypatch.setattr(BinLog, "_repair_torn_tail", counting)
    inst = BinLog(held["lake"], dedup=False)
    with pytest.raises(DEFERRED):
        inst.append(b"x")
    assert len(calls) == 1, "a refused write re-ran the boot pass"
    _raw_append(held["lake"], F2[HALF:])
    _release(held)
    inst.append(b"x")
    assert len(calls) == 2, f"the heal ran the boot pass {len(calls) - 1} more times"
    inst.append(b"y")
    assert len(calls) == 2, "a healed instance re-ran the pass"


# ---- condition 5: no resident payload copy; a clean lake is scanned once ----------------------
def test_c5_no_payload_structure_grows_with_the_lake(tmp_path):
    n = 3000
    payloads = [i.to_bytes(4, "little") + b"p" * 12 for i in range(n)]
    lake = _lake(tmp_path, frames=[_frame(p) for p in payloads])
    for dedup in (False, True):
        inst = BinLog(lake, dedup=dedup)
        assert not hasattr(inst, "_payloads")
        for name, value in vars(inst).items():
            if isinstance(value, (list, tuple, set, frozenset, dict)):
                held = sum(isinstance(v, (bytes, bytearray)) for v in value)
                assert held < n // 10, f"{name} holds {held} payloads"


def test_c5_a_clean_lake_is_scanned_exactly_once(tmp_path, monkeypatch):
    lake = _lake(tmp_path, frames=[F1, F2])
    passes, scans = [], []
    real_pass, real_scan = BinLog._repair_torn_tail, BinLog._scan_valid

    def p(self, end):
        passes.append(end)
        return real_pass(self, end)

    def s(self, start=None):
        scans.append(start)
        return real_scan(self, start)

    monkeypatch.setattr(BinLog, "_repair_torn_tail", p)
    monkeypatch.setattr(BinLog, "_scan_valid", s)
    BinLog(lake, dedup=True)
    assert passes == [os.path.getsize(lake)] and scans == []
    BinLog(_lake(tmp_path, partial=F2[:HALF]), dedup=True)  # control: a torn lake scans more
    assert scans, "instrument: the torn control never reached the decision"


# ---- hydrate: the out_of_scope tally (A+B ruling) ----------------------------------------------
W = 4


def _ev(seq, cat, scope, *, session=1, pseq=None, flushed="10"):
    return {
        "kind": "percept",
        "event_id": f"{session}-{seq}",
        "session": str(session),
        "seq": str(seq),
        "valid": "1",
        "split": "train",
        "provenance": "self",
        "x": pack_percept([float(cat == k) for k in range(W)]),
        "category": str(cat),
        "n_protos": "10",
        "proto_boot": "10",
        "proto_flushed": flushed,
        "pseq": str(pseq if pseq is not None else seq),
        "encoder": f"arm.percept gained width={W}",
        "scope": str(scope),
    }


def _fold(events, scope):
    return hydrate_transitions(events, width=W, n_units=None, buffer_cap=1000, scope=scope)


def test_one_out_of_scope_event_is_tallied_and_not_refused():
    ev = [_ev(1, 0, 2), _ev(2, 1, 2), _ev(3, 0, 1)]
    out = _fold(ev, 2)
    assert out["out_of_scope"] == 1 and out["refused_events"] == 0 and out["total"] == 1
    plain = _fold(ev, None)  # control: unscoped, the same event is an ordinary pair
    assert plain["out_of_scope"] == 0 and plain["total"] == 2


def test_scoped_refused_equals_the_unscoped_refused_within_the_scope():
    mine = [_ev(i, i % 3, 2) for i in range(1, 9)] + [_ev(9, 11, 2), _ev(10, 1, 2, pseq=40)]
    other = [_ev(i, 12, 1, session=2) for i in range(1, 6)]  # stale AND other-scope: never counted
    scoped = _fold(mine + other, 2)
    assert scoped["refused_events"] == _fold(mine, None)["refused_events"] > 0
    assert scoped["out_of_scope"] == len(other)
