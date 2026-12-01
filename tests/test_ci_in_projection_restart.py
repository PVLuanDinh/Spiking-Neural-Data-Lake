"""CI-IN commit 5 (BUILD-PLAN v7 sec. 1 item 2 red (b), P4b): the projection is a lake record.

A persisted CI1 brain with a projection closes; a NEW interpreter over the same lake, given NO
projection, rebuilds the byte-identical one from the lake and drives its reservoir with it. The
planted red: a restart handed a DIFFERENT projection is refused at construction, never silently
switched. A default brain writes no projection record.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")

CHILD = r"""
import json, os, random, sys
import numpy as np
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.reservoir.input_projection import InputProjection
mode = sys.argv[1]
rng = random.Random(0)
kw = {}
if mode != "default":
    proj = None
    if mode in ("first", "other"):
        seed = 11 if mode == "first" else 12
        proj = InputProjection.from_seed(seed, 700, 64, np.zeros(700), np.ones(700), 0.1)
    kw = dict(percept_source=lambda: [rng.random() for _ in range(700)], learner_dim=700,
              attention=False, input_projection=proj)
try:
    b = make_brain(seed=0, persist=True, device="cpu", **kw)
except ValueError as e:
    print("@@" + json.dumps({"refused": str(e)}))
    sys.exit(0)
for _ in range(5):
    b.clock.phase = 0.25
    b.tick()
p = b._input_projection
st = b.state()
out = {"sha": None if p is None else p.record()["p_sha256"],
       "reservoir_ticks": st["reservoir_ticks"], "refusals": st["reservoir_refusals"]}
b.close()
print("@@" + json.dumps(out))
"""


def _run(home, mode):
    env = dict(os.environ, NORD_HOME=str(home), PYTHONPATH=SRC, PYTHONUTF8="1")
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        env[var] = os.path.join(str(home), "absent")
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", CHILD, mode], capture_output=True, text=True, env=env
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
def test_a_restart_rebuilds_the_projection_and_refuses_a_different_one(tmp_path):
    a = _run(tmp_path, "first")
    assert a["sha"] is not None and a["refusals"] == 0 and a["reservoir_ticks"] == 5
    b = _run(tmp_path, "restart")  # a NEW interpreter, no projection handed in
    assert b["sha"] == a["sha"], "the lake did not rebuild the same projection"
    assert b["refusals"] == 0 and b["reservoir_ticks"] == 10
    c = _run(tmp_path, "other")  # the planted red: a different projection over the same lake
    assert "REFUSED" in c.get("refused", ""), c


@pytest.mark.slow
def test_a_default_brain_writes_no_projection_record(tmp_path):
    _run(tmp_path, "default")
    assert not list(Path(tmp_path).rglob("ci_in_projection*"))
