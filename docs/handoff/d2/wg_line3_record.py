"""Owed line 3 recorder (WG-LINE3-PREDATA-DRAFT-1206.md s2): copy the live lake without stopping
the brain, boot a second copy with every outward connection refused, and record the exact 64-wide
vectors `_drive_reservoir` hands to `reservoir.percept` on 22,400 wake percepts. Runs on Luan's
machine only. The recorded array is private (percepts derived from chat): it is never uploaded;
only the printed facts and hashes leave the machine.

  python -I wg_line3_record.py <LIVE_HOME> <WORK_DIR>

WORK_DIR must not exist and must not lie inside LIVE_HOME. It receives:
  copy/       the verified copy (byte-identical to the live lake at a quiet stamp); never booted,
              so another check (the drift check) may read it afterwards
  boot/       a second copy that the recording brain boots and writes into
  percepts.npy, record.json   the recording and its facts (record.json holds no percept values)

Run it with the interpreter and checkout the live brain runs on, so the copy boots the live code.
"""

import copy
import hashlib
import json
import os
import shutil
import socket
import sys
import time
from pathlib import Path

import numpy as np

PERCEPTS, TICK_CAP, EXACT, TRIES = 22_400, 4 * 22_400, 100, 5


def _red(ok, what):
    if not ok:
        raise SystemExit(f"RED (stop): {what}")


def _bytes_view(snap):  # (size, digest) per file: a copy keeps bytes, not every mtime
    return {k: (None if v is None else v[1:]) for k, v in snap.items()}


def take_copy(live, dst):
    """s2.1: stamp, copy while the daemon runs, stamp again; accept only if nothing was written
    during the copy and the copy's bytes equal the stamp's, file for file."""
    from snn_data_lake.substrate.home import lake_snapshot

    for attempt in range(1, TRIES + 1):
        before = lake_snapshot(live)
        shutil.copytree(live, dst, symlinks=True)
        after = lake_snapshot(live)
        same = after == before and None not in before.values()
        if same and _bytes_view(lake_snapshot(dst)) == _bytes_view(before):
            return before, attempt
        shutil.rmtree(dst)
        time.sleep(30)
    raise SystemExit(f"NO QUIET WINDOW in {TRIES} tries: the fallback is a stop window, a "
                     "separate yes from Luan (not covered by this ask)")


def refuse_network():
    """Red 3: any outward connection attempt from this process is refused and counted."""
    tries = []

    def refuse(*a, **k):
        tries.append(repr(a[:2])[:80])
        raise OSError("REFUSED: wg_line3_record allows no outward connection")

    socket.socket.connect = refuse
    socket.socket.connect_ex = refuse
    socket.create_connection = refuse
    return tries


def main(argv):
    if len(argv) != 2:
        raise SystemExit(__doc__)
    live, work = Path(argv[0]).resolve(strict=True), Path(argv[1]).resolve()
    _red(not work.exists(), f"{work} exists")
    _red(live not in work.parents and work != live, "WORK_DIR lies inside the live lake")
    work.mkdir(parents=True)
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"  # a popped NORD_HOME never falls back to a live home

    from snn_data_lake.substrate.home import (
        assert_not_live_home,
        lake_snapshot,
        live_lake_untouched,
    )

    root = Path(__file__).resolve().parents[3]
    others = {p: lake_snapshot(p) for p in (root / "models", root / "logs")}  # red 2
    before, attempts = take_copy(live, work / "copy")
    shutil.copytree(work / "copy", work / "boot", symlinks=True)
    os.environ["NORD_HOME"] = str(assert_not_live_home(str(work / "boot"), live_home=str(live)))
    tries = refuse_network()

    from snn_data_lake.engine import brain as B
    from snn_data_lake.substrate.home import load_state

    rec = load_state(B.RESERVOIR_STATE, default=None)  # the live pool's record, read on the copy
    _red(isinstance(rec, dict), "red 4: the lake holds no reservoir record")
    seed = rec["seed"]
    b = B.make_brain(seed=seed, persist=True)
    _red(b._reservoir_restore_note is None, f"reservoir not restored: {b._reservoir_restore_note}")
    binding = B._reservoir_binding(b.reservoir, seed)
    _red(all(rec[k] == v for k, v in binding.items()), "red 4: copy's pool binding != live record")
    _red(b.reservoir.params_fingerprint() == rec["params_crc"], "red 4: params_fingerprint")

    start = copy.deepcopy(b.reservoir)  # red 5: replay the recording into the boot pool
    got, fps, orig = [], [], b.reservoir.percept

    def percept(x, _o=orig):
        got.append(np.array(x, dtype=np.float64))
        out = _o(x)
        if len(got) <= EXACT:
            fps.append(b.reservoir.fingerprint())
        return out

    b.reservoir.percept = percept
    t0, ticks = time.time(), 0
    while len(got) < PERCEPTS and ticks < TICK_CAP:
        b.tick()
        ticks += 1
    wall = time.time() - t0
    imap = b._input_map.record()["weights_sha256"] if b._input_map is not None else None
    refusals = b._reservoir_refusals
    b.close()

    _red(not tries, f"red 3: outward connection attempts {tries}")
    for i, x in enumerate(got[:EXACT]):
        start.percept(x)
        _red(start.fingerprint() == fps[i], f"red 5: replayed tick {i + 1} differs")
    for p, snap in others.items():
        _red(live_lake_untouched(str(p), snap)[0], f"red 2: {p} changed")
    ok, changed = live_lake_untouched(str(live), before)
    _red(ok, f"red 1: live lake changed {changed[:5]}")

    us = np.array(got[:PERCEPTS])
    np.save(work / "percepts.npy", us)
    facts = {
        "percepts": len(us), "short": len(us) < PERCEPTS, "brain_ticks": ticks,
        "wall_s": round(wall), "copy_attempts": attempts, "copy_way": "no-stop, equal stamps",
        "seed": seed, "params_crc": rec["params_crc"], "restored_ticks": rec["ticks"],
        "input_map_sha256": imap, "reservoir_refusals": refusals,
        "percepts_sha256": hashlib.sha256(us.tobytes()).hexdigest(),
        "recorder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "reds": "1-5 held", "outward_attempts": 0,
    }
    (work / "record.json").write_text(json.dumps(facts, indent=1) + "\n")
    print(json.dumps(facts, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
