"""G9LIVE step-4 review, condition 2: a dedup=False BinLog must not hold the lake in memory.

Since the owner goal store (step 4) every persisted Brain boot builds one dedup=False BinLog
(GoalStore's) through substrate.home._log. `BinLog.__init__` used to run
`payloads = list(self.replay())` for BOTH modes, loading every payload of the lake (about 3.46 GB)
into memory although dedup=False keeps none of it (it needs only the count). The fix counts the
pass for dedup=False. dedup=True is unchanged (it needs the list for `_seen` and the resident copy).
"""

import os
import struct
import tracemalloc

import pytest

from snn_data_lake.substrate.binlog import _BOOT_BUF, _LEN, _MAGIC, BinLog

N = 2000
SIZE = 4096
FILE_BYTES = N * SIZE  # the payload bytes a materialised list would hold: about 8 MB
# compose 2026-12-10: the boot pass (piece 2) reads through ONE _BOOT_BUF (4 MiB) buffer, so the
# no-list bound is that buffer plus 1 MiB (was 2 MiB, set before the 4 MiB buffer existed); a list
# of the payloads (FILE_BYTES, about 8 MB) is still far above it.
BOUND = _BOOT_BUF + 1024 * 1024
TORN = _LEN.pack(500) + b"abc"


def _payloads():
    return [i.to_bytes(4, "little") + b"x" * (SIZE - 4) for i in range(N)]


@pytest.fixture
def lake(tmp_path):
    """A clean BinLog file of N unique 4 KiB frames, written raw (no BinLog involved)."""
    path = str(tmp_path / "lake.bin")
    with open(path, "wb") as f:
        f.write(_MAGIC)
        for p in _payloads():
            f.write(_LEN.pack(len(p)) + p)
    return path


def _construct_peak(path, dedup):
    tracemalloc.start()
    try:
        log = BinLog(path, dedup=dedup)
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    return log, peak


def test_a_dedup_false_construction_holds_no_list_of_the_payloads(lake):
    """RED on the current code: the peak is at least FILE_BYTES (about 8 MB) because the boot
    pass is list(replay()); after the fix it is a frame and a buffer (far under BOUND, 2 MB).
    tracemalloc counts exact Python allocations, so the bound is deterministic."""
    log, peak = _construct_peak(lake, dedup=False)
    assert log.count() == N
    # compose 2026-12-10 (A+B shape A, condition 5): the resident `_payloads` is retired outright
    assert not hasattr(log, "_payloads") and log._seen is None
    assert peak < BOUND, f"construction peaked at {peak} bytes (a list would hold {FILE_BYTES})"


def test_control_dedup_true_still_holds_the_resident_copy(lake):
    """CONTROL: the measurement is not blind. Compose 2026-12-10 (A+B shape A, condition 5): the
    dedup=True resident copy this control used to point at is retired, so the positive is now an
    explicit list of the payloads, whose peak must exceed the bound; the instance holds none."""
    log, _peak = _construct_peak(lake, dedup=True)
    tracemalloc.start()
    try:
        held = list(log.replay())
        peak = tracemalloc.get_traced_memory()[1]
    finally:
        tracemalloc.stop()
    assert peak >= FILE_BYTES // 2 and held == _payloads()
    assert not hasattr(log, "_payloads") and len(log._seen) == N and log.count() == N


def test_control_dedup_true_behaviour_is_unchanged(lake):
    """CONTROL (green on both): same replay output, same dedup decisions."""
    log = BinLog(lake, dedup=True)
    assert list(log.replay()) == _payloads()
    assert log.append(_payloads()[3]) is False  # a duplicate is skipped
    assert log.append(b"fresh") is True
    assert log.count() == N + 1 and list(log.replay())[-1] == b"fresh"


@pytest.mark.parametrize("dedup", [True, False])
def test_control_a_torn_tail_is_repaired_as_before(lake, dedup):
    """CONTROL (green on both): construction truncates a torn frame, counts the complete ones,
    and leaves every on-disk byte of the complete frames untouched."""
    clean = open(lake, "rb").read()
    with open(lake, "ab") as f:
        f.write(TORN)
    log = BinLog(lake, dedup=dedup)
    assert open(lake, "rb").read() == clean
    assert os.path.getsize(lake) == len(clean)
    assert log.count() == N and list(log.replay()) == _payloads()


def test_control_a_dedup_false_log_still_appends_and_replays(lake):
    """CONTROL (green on both): no dedup, an exact count, replay in order, and not stale after
    its own writes."""
    log = BinLog(lake, dedup=False)
    assert log.append(_payloads()[3]) is True  # dedup=False writes a repeat
    assert log.append(b"fresh") is True
    assert log.count() == N + 2
    assert list(log.replay()) == [*_payloads(), _payloads()[3], b"fresh"]
    assert not log.stale()
    again = BinLog(lake, dedup=False)  # a new construction counts what the first wrote
    assert again.count() == N + 2
    assert struct.unpack("<I", open(lake, "rb").read()[8:12])[0] == SIZE
