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
import hashlib, json, sys
from snn_data_lake.growth import neurogenesis_engine as ne
real = ne.NeurogenesisSelfImprove.__init__
def init(self, *a, **kw):
    kw["buffer_cap"] = 20
    real(self, *a, **kw)
ne.NeurogenesisSelfImprove.__init__ = init
from snn_data_lake.engine.brain import make_brain
try:
    b = make_brain(seed=15001, persist=True, device="cpu")
except ne.FullHistoryRefused as exc:
    print("RESULT " + json.dumps({"refused": str(exc)}))
    sys.exit(0)
n, t, phase = b.neuro, 0, sys.argv[1]
catchup = n._catchup_to
if phase == "grow":
    while (n._n_evicted < 30 or len(n.trajectory) < 2 or n._stage is not None) and t < 3000:
        b.tick(); t += 1
elif phase == "run":  # sleep and wake through at least one refit point and fresh evictions
    seen = n.transitions_buffered
    while (n.transitions_buffered < seen + 30 or n._catchup_to is not None
           or n._stage is not None) and t < 3000:
        b.tick(); t += 1
m = n._model
dig = None if m is None else hashlib.sha256(
    b"".join(getattr(m, k).detach().cpu().numpy().tobytes() for k in ("W", "b", "beta"))
).hexdigest()
out = {"flag": n.full_history, "suspended": n.fh_suspended, "grown": n.grown_units,
       "evicted": n._n_evicted, "arch_n": None if n._arch is None else n._arch["n"],
       "ids": list(n._unit_ids), "digest": dig, "status": n.state().get("full_history"),
       "causes": sorted({r["cause"] for r in n.refit_records if r["cause"]}), "ticks": t,
       "catchup_at_boot": catchup, "rebuilds": list(n.store_rebuilds)}
b.close()
print("RESULT " + json.dumps(out))
"""


def _child(home, phase, flag, stdout=None):
    env = dict(os.environ, NORD_HOME=str(home), PYTHONUTF8="1", OMP_NUM_THREADS="2")
    env.pop("NORD_FULL_HISTORY", None)
    if flag:
        env["NORD_FULL_HISTORY"] = "1" if flag is True else flag
    src = Path(__file__).resolve().parents[1] / "src"
    env["PYTHONPATH"] = str(src)
    proc = subprocess.run(
        [sys.executable, "-c", CHILD, phase], env=env, capture_output=True, text=True, timeout=900
    )
    assert proc.returncode == 0, proc.stderr[-2000:]
    if stdout is not None:
        stdout.append(proc.stdout)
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


@pytest.mark.pool  # spawns brain children; never beside xdist
def test_on_suspend_restart_resume_keeps_the_grown_units_and_folds_only_the_gap(tmp_path):
    """Switch-off r0 on real Brain children: on -> suspend (runs, evicts) -> restart suspended ->
    resume. Suspended: refits refused, model bytes unchanged, visible at boot and in the status,
    the since-time persists. Resume: a catch-up (never a rebuild) folds the pairs evicted while
    suspended, and every grown unit is still there."""
    home = tmp_path / "home"
    home.mkdir()
    grown = _child(home, "grow", True)
    out = []
    s1 = _child(home, "run", "suspend", out)
    assert "[full_history] full-history suspended since " in out[0]  # visible at boot
    assert s1["suspended"] and s1["status"].endswith("readout frozen, not learning"), s1
    assert s1["digest"] == grown["digest"] and s1["causes"] == ["fh_suspended"], (grown, s1)
    assert s1["arch_n"] == grown["arch_n"]  # nothing folded while suspended
    s2 = _child(home, "boot", "suspend")
    assert s2["status"] == s1["status"] and s2["digest"] == grown["digest"]  # since-time persists
    on = _child(home, "run", True)
    assert on["catchup_at_boot"] and on["catchup_at_boot"] > grown["evicted"], on
    assert on["rebuilds"] == [] and on["arch_n"] == on["evicted"], on
    assert set(grown["ids"]) <= set(on["ids"]) or on["grown"] >= grown["grown"], (grown, on)
    bad = _child(home, "boot", "yes")
    assert "only 1, suspend or unset" in bad.get("refused", ""), bad
