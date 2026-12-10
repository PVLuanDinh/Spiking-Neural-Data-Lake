"""v4 (A-REPIN-MAIN-1210.md): the counted reds with main's numbers; the tree is a clean worktree of
main 6380fd80 (D14_REACH_D14_TREE), the pool is brain.reservoir, T_IN 1, settled 65.

d14_reach.py v2 on the D14 tree: each planted red in its OWN process (REACH-PROBE-PLAN s5,
A10.2b N1-N3) and the unmodified CONTROL that must PASS. A red the probe cannot tell from a healthy
run makes the certificate blind (A10.2 / A11.2): this file is what shows it can.

Every test builds a real brain on the D14 tree (one process at a time, about 1.4 GB, 10 s for a
red, about 50 s for the 800-tick control). Set D14_REACH_D14_TREE to move the tree; it must be a git
worktree with `git status --porcelain -- src` == 0 (the header refuses a dirty one).
Run: python -I -B -m pytest test_d14_reach_reds.py -p no:cacheprovider --no-cov   (this folder)"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
TREE = Path(os.environ.get("D14_REACH_D14_TREE", r"D:\AI-project\lanes\d14-build-1110"))
RED_TICKS = "120"  # enough for >= 2 feed ticks and a few nights' worth of observe() calls
HEAD = "6380fd8078e44599109345bc46aa370f76065e17"  # main, the A-section's pin
ARGS = ["--tree", str(TREE), "--role", "d14", "--pool-attr", "reservoir", "--expect-head", HEAD]


def _run(*extra):
    r = subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / "d14_reach.py"), *ARGS, *extra],
        capture_output=True,
        text=True,
        timeout=600,
        cwd=str(HERE),
    )
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("D14REACH ")]
    assert lines, (r.returncode, r.stdout[-800:], r.stderr[-1200:])
    return r.returncode, json.loads(lines[-1][len("D14REACH ") :])


def test_control_the_unmodified_carried_run_passes_the_exact_certificate():
    rc, rec = _run()  # the real KP1 command shape: 800 ticks, no red
    c = rec["counts"]
    assert (rc, rec["verdict"]) == (0, "PASS"), rec
    assert c["P"] > 0 and c["TI"] == c["KT"] - 1 == 1 * c["P"] and c["B"] == 1 and c["A"] > 0
    assert c["refusals"] == 0 and c["res_refusals"] == 0 and c["ticks_done"] == 800
    assert c["obs_widths"] == [c["d"]]  # v4: main's grower sees the percept alone
    assert c["same_pool"] is True and "kernel-reach clause only" in rec["scope"]
    assert rec["A_loop"] > 0 and rec["red"] is None


@pytest.mark.parametrize(
    ("red", "expected"),
    [
        ("wire-cut", ("FAIL",)),
        ("over-count", ("FAIL",)),
        ("forced-rebuild", ("VOID",)),
        ("settled-form", ("FAIL", "VOID")),
        ("second-kernel", ("VOID",)),
    ],
)
def test_each_planted_red_is_read_the_way_it_must_and_never_as_a_pass(red, expected):
    rc, rec = _run("--red", red, "--ticks", RED_TICKS)
    assert rec["red"] == red and rec["verdict"] != "PASS", rec
    assert rec["verdict"] in expected and rc == 0, rec  # rc 4 means the probe could not tell
    c = rec["counts"]
    if red == "wire-cut":  # P > 0 at the caller side, no kernel tick below it
        assert c["P"] > 0 and c["KT"] - 1 == 0
    if red == "over-count":  # two ticks per percept
        assert c["KT"] - 1 == 2 * c["P"]
    if red == "forced-rebuild":  # the index restarted mid-run
        assert c["TI"] < c["KT"] - 1
    if red == "second-kernel":  # a ticked copy adds to KT but not to the pool's TI
        assert c["KT"] - 1 > c["TI"]
