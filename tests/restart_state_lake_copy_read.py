"""Restart-state first-boot read on a lake COPY (grower-restart-state-DESIGN-1211.md sec 11.4).

Dev tool, not a test. It boots the build on a COPY of a brain home, never on the live home. It reads
the grower engine's restored sleep state before the first tick, ticks the engine once, and reads the
first `percept_sleep` marker. Every write lands in the copy.

  python -P tests/restart_state_lake_copy_read.py COPY_HOME LIVE_HOME [--seed N]

COPY_HOME is a directory holding a backup copy of the live home (brain_lake.bin and its siblings).
LIVE_HOME is the live home. It is given only so the tool can refuse to run when the copy IS the live
home or shares its brain_lake.bin. Prints one JSON object, then PASS or FAIL per expectation.
"""

import json
import os
import sys
from pathlib import Path


def _refuse_live(copy, live):
    cb, lb = copy / "brain_lake.bin", live / "brain_lake.bin"
    if not cb.is_file():
        raise SystemExit(f"REFUSED: no brain_lake.bin in the copy {copy}")
    if copy.resolve() == live.resolve():
        raise SystemExit("REFUSED: the copy is the live home")
    if lb.exists() and os.path.samefile(cb, lb):
        raise SystemExit("REFUSED: the copy's brain_lake.bin is the live file")


def _fold(rows, pending):
    held = [int(r["sleep_n"]) for r in rows if r.get("kind") == "sleep_save" and "sleep_n" in r]
    held += [int(r["birth_sleep"]) for r in rows if "birth_sleep" in r]
    held += [int(p["sleep"]) for p in pending.values()]
    return max(held, default=0)


def main(argv):
    copy, live = Path(argv[0]), Path(argv[1])
    seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 0
    _refuse_live(copy, live)
    os.environ["NORD_HOME"] = str(copy.resolve())
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.neurogenesis_engine import SLEEP_MARK_KIND

    brain = make_brain(seed=seed, persist=True)
    try:
        e = brain.neuro
        led = e.unit_ledger
        rows = led.rows() if led is not None else []
        marks0 = [r for r in rows if r.get("kind") == SLEEP_MARK_KIND]
        before = {
            "growth_refused": e.growth_refused,
            "ledger_bound": led is not None,
            "awake": e._awake,
            "percepts": e._percepts,
            "sleep_n": e._sleep_n,
            "fold_max": _fold(rows, e._pending),
            "markers": len(marks0),
            "pending": len(e._pending),
            "legacy_pending": (e.last_restore or {}).get("legacy_pending")
            if isinstance(e.last_restore, dict)
            else None,
            "ticks": e.ticks,
            "refit_on_next_tick": (e.ticks + 1) % e.refit_every == 0,
        }
        e.tick()  # the first sleep tick, no observe (writes into the COPY)
        marks1 = [r for r in led.rows() if r.get("kind") == SLEEP_MARK_KIND] if led else []
        after = {"sleep_n": e._sleep_n, "awake": e._awake, "new_markers": marks1[len(marks0) :]}
    finally:
        brain.close()
    out = {"copy": str(copy), "before": before, "after": after}
    print(json.dumps(out, indent=1, sort_keys=True, default=str))
    checks = {
        "ledger bound and growth open": before["ledger_bound"] and before["growth_refused"] is None,
        "no marker on the legacy lake": before["markers"] == 0,
        "restores awake (percepts landed)": before["awake"] is True and before["percepts"] > 0,
        "sleep_n == fold max": before["sleep_n"] == before["fold_max"],
        "first tick begins sleep fold + 1": after["sleep_n"] == before["fold_max"] + 1,
        "one marker, sleep_n fold + 1": [m.get("sleep_n") for m in after["new_markers"]]
        == [before["fold_max"] + 1],
    }
    for name, ok in checks.items():
        print(("PASS " if ok else "FAIL ") + name)
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
