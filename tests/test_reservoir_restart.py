"""D14 restart: the liquid reservoir is rebuilt from the lake, in a NEW process (P4b honesty guard).

A runs n wake ticks and closes; B is a fresh interpreter over the same lake and must start with A's
exact pool (tick count and whole-continuation fingerprint); then B and a fresh pool C, given the
same percepts (A's recorded stream, then one probe stream), must agree bit for bit.

Why not B's own ticks against a fresh brain's n+m ticks: measured 2026-11-29 (seed 0, 40+40 ticks),
the BRAIN's percept stream itself diverges across a restart from B's tick 13 on (14 of 40 ticks),
because `_wake_ticks`, `_interval_timer` and other drive state are not restored. That gap is outside
the reservoir and is reported, not bent into this test.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")

CHILD = r"""
import json, os, sys
import numpy as np
from snn_data_lake.engine.brain import make_brain
n, probe_seed, m, sleep = (int(a) for a in sys.argv[1:5])
b = make_brain(seed=0, persist=True)
at_start = {k: v for k, v in b.state().items() if k.startswith("reservoir")}
seen = []
orig = b.brain.tick
def spy(*a, **k):
    res = orig(*a, **k)
    if res.get("unit") is not None:
        seen.append(np.asarray(res["percept"], float).tolist())
    return res
b.brain.tick = spy
for _ in range(n):
    b.clock.phase = 0.25
    b.tick()
for x in np.random.default_rng(probe_seed).uniform(0, 1, (m, 64)):
    b._drive_reservoir(x)
st = {k: v for k, v in b.state().items() if k.startswith("reservoir")}
if sleep:  # cross a sleep onset (the night block flushes), then die without close()
    for _ in range(sleep):
        b.clock.phase = 0.75
        b.tick()
    st["asleep_flush_failed"] = b.state()["reservoir_flush_failed"]
    print("@@" + json.dumps({"start": at_start, "end": st, "seen": seen}), flush=True)
    os._exit(0)
b.close()
print("@@" + json.dumps({"start": at_start, "end": st, "seen": seen}))
"""


def _run(home, n, probe_seed=0, m=0, sleep=0):
    env = dict(os.environ, NORD_HOME=str(home), PYTHONPATH=SRC, PYTHONUTF8="1")
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", CHILD, str(n), str(probe_seed), str(m), str(sleep)],
        capture_output=True,
        text=True,
        env=env,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
@pytest.mark.pool
def test_a_restart_rebuilds_the_reservoir_bit_exact(tmp_path):
    from snn_data_lake.engine.brain import make_reservoir

    n, m = 10, 7
    a = _run(tmp_path, n)
    assert a["start"]["reservoir_restore"].startswith("absent")
    assert a["end"]["reservoir_ticks"] == n == len(a["seen"])
    b = _run(tmp_path, 0, probe_seed=7, m=m)  # a NEW interpreter over A's lake, no brain ticks
    assert b["start"]["reservoir_restore"] is None, b["start"]
    assert b["start"]["reservoir_ticks"] == a["end"]["reservoir_ticks"]
    assert b["start"]["reservoir_fingerprint"] == a["end"]["reservoir_fingerprint"]
    # C: a fresh pool fed A's recorded stream, then B's probe stream -- B must equal it bit for bit
    c = make_reservoir(0)
    for x in a["seen"]:
        c.percept(np.asarray(x))
    assert c.fingerprint() == a["end"]["reservoir_fingerprint"]
    for x in np.random.default_rng(7).uniform(0, 1, (m, 64)):
        c.percept(x)
    assert b["end"]["reservoir_ticks"] == n + m
    assert b["end"]["reservoir_fingerprint"] == c.fingerprint()
    # CONTROL: a fresh lake (no record) does not reproduce A's pool
    fresh = _run(tmp_path / "fresh", 0)
    assert fresh["start"]["reservoir_fingerprint"] != a["end"]["reservoir_fingerprint"]


@pytest.mark.slow
@pytest.mark.pool
def test_a_killed_brain_restores_the_pool_its_night_block_flushed(tmp_path):
    """The night's persist block, not close(), carries the pool: a brain that crosses a sleep
    onset and then dies without close() is restored by a new interpreter at that onset."""
    a = _run(tmp_path, 8, sleep=3)
    # The lake's append budget is NOT asserted here: measured 2026-11-29, origin/main without D14
    # already reads 4 floods over this run (tag 0x07, ~16.1 MB at the onset tick); the reservoir
    # record adds 25,103 B to that tick and no flood of its own (4 with or without it).
    assert a["end"]["asleep_flush_failed"] == 0, a["end"]
    b = _run(tmp_path, 0)
    assert b["start"]["reservoir_restore"] is None, b["start"]
    assert b["start"]["reservoir_ticks"] == 8
    assert b["start"]["reservoir_fingerprint"] == a["end"]["reservoir_fingerprint"]


def test_a_foreign_record_is_refused_and_kept(monkeypatch, tmp_path):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine import brain as B
    from snn_data_lake.substrate.home import load_named_state, named_states, save_state

    foreign = B.reservoir_carrier(B.make_reservoir(1), 1, 0)
    save_state(B.RESERVOIR_STATE, foreign)
    b = B.make_brain(seed=0, persist=True)
    note = b.state()["reservoir_restore"]
    assert note.startswith("refused") and "seed" in note, note
    assert b.reservoir.fingerprint() == B.make_reservoir(0).fingerprint()
    b.close()
    kept = [n for n, _ in named_states(B.RESERVOIR_REFUSED_PREFIX)]
    assert len(kept) == 1 and load_named_state(kept[0]) is not None
    assert "kept" in b.state()["reservoir_restore"]
    assert b.state()["reservoir_flush_failed"] == 0


@pytest.mark.parametrize(
    "plant",
    [
        lambda r: r.update(fingerprint=r["fingerprint"] ^ 1),
        lambda r: r.update(fired=[not r["fired"][0]] + r["fired"][1:]),
        lambda r: r.update(count=r["count"] + 1),
        lambda r: r.pop("ticks"),
    ],
)
def test_a_tampered_record_is_refused(plant):
    from snn_data_lake.engine import brain as B

    pool = B.make_reservoir(0)
    for x in np.random.default_rng(3).uniform(0, 1, (5, 64)):
        pool.percept(x)
    rec = B.reservoir_carrier(pool, 0, 5)
    assert B.restore_reservoir(dict(rec), 0)[0].fingerprint() == pool.fingerprint()
    plant(rec)
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, 0)


def test_a_faulted_kernel_is_named_and_its_refused_saves_counted(monkeypatch, tmp_path):
    """C+D on 34180b03: a tick that raised part way latches `faulted`; every later carrier refuses
    and `_flush_reservoir` would swallow that, so the brain would silently never save its reservoir
    again. The latch is named in state(), each refused save is counted, and the stated recovery
    holds: the lake keeps the last good record and the next boot restores it."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine import brain as B
    from snn_data_lake.substrate.home import load_state

    b = B.make_brain(seed=0, persist=True)
    st = b.state()
    assert st["reservoir_faulted"] is False and st["reservoir_flush_refused_faulted"] == 0
    for x in np.random.default_rng(3).uniform(0, 1, (4, 64)):
        b._drive_reservoir(x)
    assert b._flush_reservoir() is True
    good = load_state(B.RESERVOIR_STATE, default=None)
    b.reservoir._kt.faulted = True  # the plant: the latch a raising tick sets
    assert b._flush_reservoir() is False
    assert b._flush_reservoir() is False
    st = b.state()
    assert st["reservoir_faulted"] is True
    assert st["reservoir_flush_refused_faulted"] == 2
    assert st["reservoir_flush_failed"] == 2
    assert load_state(B.RESERVOIR_STATE, default=None) == good  # the last good record is kept
    b2 = B.make_brain(seed=0, persist=True)
    assert b2.state()["reservoir_restore"] is None
    assert b2.state()["reservoir_ticks"] == 4
    assert b2.state()["reservoir_faulted"] is False  # a rebuilt kernel starts clean
