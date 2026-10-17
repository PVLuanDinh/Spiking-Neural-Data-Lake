"""P2 2026-10-17 (board CODESEARCH-1016): self-checks that hand-rolled a scratch NORD_HOME around a
mkdtemp adopt substrate/home.py::throwaway_home, which guards the live home (lead ruling 16).

Each red runs the site in a CHILD with a DECOY live home (USERPROFILE/HOME -> tmp) and its temp root
INSIDE that decoy, outside pytest: in-process, home()'s pytest tripwire would refuse first and every
site would look guarded. A hand-rolled site exits 0 there with its lake written into the decoy; an
adopted site refuses before it binds anything. The control runs the same child with the temp root
OUTSIDE the decoy, so a refusal is the guard and not a broken child.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from snn_data_lake.substrate import home as H

SRC = Path(__file__).resolve().parents[1] / "src"
P = "snn_data_lake"

#: site -> the child source that runs it. Only sites whose by-hand run takes seconds are here; the
#: slow ones were red-tested once by hand (recorded in their commit) and are held by the census.
KERNEL_STATE = f"from {P}.reservoir.kernel_state import main; raise SystemExit(main())"
SITES = {
    "autonomous_loop": f"from {P}.engine.autonomous_loop import main; main()",
    "interaction_learning": f"from {P}.readout.interaction_learning import main; main()",
    "efferent_boundary": f"from {P}.sensorimotor.efferent_boundary import main; main()",
    "afferent_boundary": f"from {P}.sensorimotor.afferent_boundary import main; main()",
    "home_main": f"from {P}.substrate.home import main; main()",
    "perf_state_per_unit": f"from {P}.gates.perf_baseline"
    " import _measure_state_per_unit as m; m(ticks=5, caps=(1,))",
    "nightly_skills": f"from {P}.sleep.nightly_skills import main; raise SystemExit(main())",
    "lake_consolidation": f"from {P}.sleep.lake_consolidation import main; main()",
    "neurogenesis_restart": f"from {P}.growth.neurogenesis_engine"
    " import _cross_process_restart as r; r(seed=7, cfg=dict(), ticks=20)",
    "gf_main_al": f"from {P}.reasoning.gf import main_al; main_al()",
    "closed_loop": f"from {P}.sensorimotor.closed_loop import main; main()",
    "autonomous_enrich": f"from {P}.reasoning.autonomous_enrich import _selfcheck as c;"
    " raise SystemExit(c())",
    "signal_calibrator": f"from {P}.substrate.signal_calibrator import main; main()",
    "chat_memory": f"from {P}.substrate.chat_memory import main; raise SystemExit(main())",
    "time_cells": f"from {P}.faculties.time_cells import main; main()",
    "reservoir/kernel_state": KERNEL_STATE,
}


def _run(code, tmp_path, inside=True, inherit_live=False):
    live = tmp_path / ".snn_data_lake"
    tmp = live / "tmp" if inside else tmp_path / "outside_tmp"
    tmp.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTEST_CURRENT_TEST", "NORD_HOME")}
    env.update(
        USERPROFILE=str(tmp_path),
        HOME=str(tmp_path),
        TEMP=str(tmp),
        TMP=str(tmp),
        TMPDIR=str(tmp),
        PYTHONPATH=str(SRC),
        PYTHONUTF8="1",
    )
    if inherit_live:  # a shell that already points NORD_HOME at the live home (the daemon's env)
        env["NORD_HOME"] = str(live)
    p = subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=600
    )
    lakes = [f for f in live.rglob("*") if f.is_file()]
    return p, lakes


@pytest.mark.parametrize("site", sorted(SITES))
def test_a_temp_root_inside_the_live_home_is_refused(site, tmp_path):
    p, lakes = _run(SITES[site], tmp_path)
    assert p.returncode != 0 and "refused (contained)" in p.stderr, (
        f"{site} ran with its scratch home inside the live home (rc={p.returncode}): {lakes}"
    )
    assert not lakes, f"{site} wrote into the live home before refusing: {lakes}"


#: former `setdefault("NORD_HOME", mkdtemp())` sites: they KEPT an inherited NORD_HOME, so a run
#: from a shell already on the live home wrote into it. Each must now run in a fresh home instead.
INHERITED = {
    "interaction_learning": f"import sys; sys.argv = ['x']; from {P}.readout.interaction_learning"
    " import main; main()",
}


@pytest.mark.parametrize("site", sorted(INHERITED))
def test_an_inherited_live_nord_home_is_replaced_not_kept(site, tmp_path):
    p, lakes = _run(INHERITED[site], tmp_path, inside=False, inherit_live=True)
    assert p.returncode == 0, p.stderr[-800:]
    assert not lakes, f"{site} wrote into the live home it inherited: {lakes}"


def test_control_a_temp_root_outside_the_live_home_runs(tmp_path):
    p, lakes = _run(KERNEL_STATE, tmp_path, inside=False)
    assert p.returncode == 0, p.stderr[-800:]
    assert not lakes


def test_hand_rolled_home_writes_only_shrink():
    found = H._hand_rolled_home_census()
    assert {m: n for m, n in found.items() if n > H._HAND_ROLLED_HOME_BASELINE.get(m, 0)} == {}
    assert {m: n for m, n in H._HAND_ROLLED_HOME_BASELINE.items() if found.get(m, 0) < n} == {}
