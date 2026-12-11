"""A+B (2026-12-11): a flag-OFF boot on a home whose growth record carries full-history state
REFUSES construction, loudly, and never boots ungrown; the same home boots again with the flag on.
Real Brain children on a throwaway home (buffer forced small so pairs are evicted in seconds)."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CHILD = r"""
import json, sys
from snn_data_lake.growth import neurogenesis_engine as ne
real = ne.NeurogenesisSelfImprove.__init__
def init(self, *a, **kw):
    kw["buffer_cap"] = 20
    real(self, *a, **kw)
ne.NeurogenesisSelfImprove.__init__ = init
from snn_data_lake.engine.brain import make_brain
try:
    b = make_brain(seed=15001, persist=True, device="cpu")
except ne.FullHistoryStatePresent as exc:
    print("RESULT " + json.dumps({"refused": str(exc)}))
    sys.exit(0)
n, t = b.neuro, 0
if sys.argv[1] == "grow":
    while (n._n_evicted < 30 or len(n.trajectory) < 2 or n._stage is not None) and t < 3000:
        b.tick(); t += 1
out = {"flag": n.full_history, "grown": n.grown_units, "evicted": n._n_evicted,
       "arch_n": None if n._arch is None else n._arch["n"]}
b.close()
print("RESULT " + json.dumps(out))
"""


def _child(home, phase, flag):
    env = dict(os.environ, NORD_HOME=str(home), PYTHONUTF8="1", OMP_NUM_THREADS="2")
    env.pop("NORD_FULL_HISTORY", None)
    if flag:
        env["NORD_FULL_HISTORY"] = "1"
    src = Path(__file__).resolve().parents[1] / "src"
    env["PYTHONPATH"] = str(src)
    proc = subprocess.run(
        [sys.executable, "-c", CHILD, phase], env=env, capture_output=True, text=True, timeout=900
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    line = [ln for ln in proc.stdout.splitlines() if ln.startswith("RESULT ")][-1]
    return json.loads(line[7:])


@pytest.mark.pool  # spawns brain children; never beside xdist
def test_a_flag_off_boot_on_full_history_state_refuses_loudly_never_ungrown(tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    grown = _child(home, "grow", True)
    assert grown["flag"] and grown["grown"] > 0 and grown["evicted"] >= 30, grown
    off = _child(home, "boot", False)
    assert "switch-off path not built" in off.get("refused", ""), off  # never a quiet boot
    again = _child(home, "boot", True)  # the refusal dropped nothing
    assert again["grown"] == grown["grown"] and again["arch_n"] == grown["arch_n"], (grown, again)
