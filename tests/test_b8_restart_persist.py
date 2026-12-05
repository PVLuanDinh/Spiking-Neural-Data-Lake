"""B8: what a default restart reads back (read-only status probe, and the test that pins it).

Throwaway NORD_HOMEs only. Child A runs a persisted brain for `--ticks` ticks and lists every
_T_STATE name it left in the lake (with a digest of each name's last blob) and the record count of
every tag. Child B, on a COPY of that home, builds a brain with the DEFAULT environment (only
NORD_HOME set), lists every state name its construction read, ticks on through its first whole
subjective night (the nightly skills restore lazily, at sleep entry), lists what that read, and
finally which of A's records it REPLACED. A name A wrote and B never read is learned state a default
restart does not carry; one B also replaced is learned state the restart overwrote. Child B runs a
second time, on a second copy, with NORD_TIME_CELLS_RESTORE=1. Changes no default.

    PYTHONUTF8=1 PYTHONPATH=src python tests/test_b8_restart_persist.py --ticks 1000

The test pins the status as found on 2026-12-05 (specs/022-unified-brain-arc/evidence/
b8-restart-persist-1205.md): without NORD_TIME_CELLS_RESTORE=1 a restart reads neither the grown
time-cell ladder nor the arm's coverage ledger, and overwrites both; with it, every learned state
name is read back. It goes red the day either changes: whoever changes it updates the record.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")

LAKE_SCAN = """
import hashlib
def _scan(home):
    log = home._log(None)
    tags, names = {{}}, {{}}
    for p in log.replay():
        tags["%02x" % p[0]] = tags.get("%02x" % p[0], 0) + 1
        if p[:1] == home._T_STATE:
            got = home._unpack_state(p)
            if got is not None:
                n = got[0].decode("ascii", "replace")
                names[n] = hashlib.sha256(got[2]).hexdigest()[:16]
    return tags, names
"""

CHILD_A = (
    LAKE_SCAN
    + """
import json
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home
b = make_brain(seed={seed}, persist=True, device="cpu", day_period={day})
for _ in range({ticks}):
    b.tick()
st = b.state()
tags, names = _scan(home)
out = {{"nights": int(b._nights), "tags": tags, "state_last_digest": names,
        "time_cells_width": st.get("time_cells_width"),
        "time_cells_grown": st.get("time_cells_grown")}}
print("@@A@@" + json.dumps(out, sort_keys=True, default=str))
"""
)

CHILD_B = (
    LAKE_SCAN
    + """
import json
from snn_data_lake.substrate import home
read = []
_orig = home.load_named_state
def _logged(name, path=None):
    read.append(str(name))
    return _orig(name, path)
home.load_named_state = _logged
_, before = _scan(home)
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed={seed}, persist=True, device="cpu", day_period={day})
st = b.state()
notes = {{k: v for k, v in st.items() if "restore" in k}}
notes["time_cells_width"] = st.get("time_cells_width")
notes["episodes_restored"] = getattr(b, "_episodes_restored", None)
at_boot = sorted(set(read))
n0 = int(b._nights)
# Through one WHOLE night: a restored clock can boot mid-sleep, and that partial night never
# enters sleep, so the nightly skills (built at sleep entry) would not run until the next one.
for _ in range({day} * 3):
    b.tick()
    if int(b._nights) > n0 + 1:
        break
_, after = _scan(home)
out = {{"read_at_boot": at_boot, "read_by_first_night": sorted(set(read) - set(at_boot)),
        "nights_run": int(b._nights) - n0, "notes": notes,
        "replaced": sorted(n for n in before if after.get(n) != before[n]),
        "time_cells_width_after_night": b.state().get("time_cells_width")}}
print("@@B@@" + json.dumps(out, sort_keys=True, default=str))
"""
)


def _run(src, home, mark, extra_env=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith("NORD_")}
    env.update({"NORD_HOME": home, "PYTHONPATH": SRC, "PYTHONUTF8": "1"})
    env.update(extra_env or {})
    out = subprocess.run(  # noqa: S603 - our own interpreter, our own literal source
        [sys.executable, "-c", src], capture_output=True, text=True, env=env
    )
    if out.returncode != 0:
        raise RuntimeError(f"child rc={out.returncode}: {out.stderr[-2000:]}")
    line = [x for x in out.stdout.splitlines() if x.startswith(mark)][-1]
    return json.loads(line[len(mark) :])


def _verdict(wrote, boot):
    names = set(wrote["state_last_digest"])
    boot_read = set(boot["read_at_boot"])
    read = boot_read | set(boot["read_by_first_night"])
    return {
        "carried_at_boot": sorted(names & boot_read),
        "carried_at_first_night": sorted(names & (read - boot_read)),
        "not_read": sorted(names - read),
        # Written by A, never read by B, then replaced by B: the restart overwrote it unread.
        "overwritten_unread": sorted((names - read) & set(boot["replaced"])),
    }


def probe(ticks, day_period, seed=0):
    fmt = {"seed": seed, "day": day_period, "ticks": ticks}
    arms_env = (("default", None), ("time_cells_restore", {"NORD_TIME_CELLS_RESTORE": "1"}))
    with tempfile.TemporaryDirectory() as td:
        a_home = os.path.join(td, "a")
        os.mkdir(a_home)
        wrote = _run(CHILD_A.format(**fmt), a_home, "@@A@@")
        arms = {}
        for arm, env in arms_env:
            b_home = os.path.join(td, arm)
            shutil.copytree(a_home, b_home)
            boot = _run(CHILD_B.format(**fmt), b_home, "@@B@@", env)
            arms[arm] = {"boot": boot, "verdict": _verdict(wrote, boot)}
    return {"args": fmt, "wrote": wrote, "arms": arms}


# Read lazily by RecallTrace at the every-4th-night consolidation: a one-night run never reaches it.
_LAZY = {"recall_trace.json"}


@pytest.mark.slow
@pytest.mark.pool
def test_default_restart_drops_time_cells_and_coverage():
    got = probe(ticks=60, day_period=20)
    assert got["wrote"]["time_cells_width"] > 64, (
        "the driven brain grew no time cell: nothing to carry"
    )
    default = got["arms"]["default"]["verdict"]
    assert set(default["not_read"]) - _LAZY == {"coverage_cells", "time_cells.json"}
    assert set(default["overwritten_unread"]) == {"coverage_cells", "time_cells.json"}
    assert got["arms"]["default"]["boot"]["notes"]["time_cells_width"] == 64
    restore = got["arms"]["time_cells_restore"]
    assert (
        set(restore["verdict"]["not_read"]) <= _LAZY
        and not restore["verdict"]["overwritten_unread"]
    )
    assert restore["boot"]["notes"]["time_cells_width"] == got["wrote"]["time_cells_width"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticks", type=int, default=1000)
    ap.add_argument("--day-period", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)
    print(json.dumps(probe(a.ticks, a.day_period, a.seed), indent=1, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
