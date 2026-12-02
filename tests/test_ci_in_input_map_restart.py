"""CI-IN commit 5 + ENC port (P4b): the input map (frozen e-prop encoder) is a lake record.

A persisted CI1 brain with an input map closes; a NEW interpreter over the same lake, given NO
map, rebuilds the byte-identical one from the lake and drives its reservoir with it. The planted
red: a restart handed a DIFFERENT map is refused at construction, never silently switched. A
default brain writes no input-map record.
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
from snn_data_lake.sensorimotor.eprop_shd import EncoderInput, EpropAudioEncoder, EpropAudioNet
mode = sys.argv[1]
rng = random.Random(0)
kw = {}
if mode != "default":
    proj = None
    if mode in ("first", "other"):
        seed = 11 if mode == "first" else 12
        net = EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=seed)
        proj = EncoderInput(EpropAudioEncoder(net), np.zeros(700), np.ones(700), 0.5)
    kw = dict(percept_source=lambda: [rng.random() for _ in range(700)], learner_dim=700,
              attention=False, input_map=proj)
try:
    b = make_brain(seed=0, persist=True, device="cpu", **kw)
except ValueError as e:
    print("@@" + json.dumps({"refused": str(e)}))
    sys.exit(0)
for _ in range(5):
    b.clock.phase = 0.25
    b.tick()
p = b._input_map
st = b.state()
out = {"sha": None if p is None else p.record()["weights_sha256"],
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
def test_a_restart_rebuilds_the_input_map_and_refuses_a_different_one(tmp_path):
    a = _run(tmp_path, "first")
    assert a["sha"] is not None and a["refusals"] == 0 and a["reservoir_ticks"] == 5
    b = _run(tmp_path, "restart")  # a NEW interpreter, no map handed in
    assert b["sha"] == a["sha"], "the lake did not rebuild the same input map"
    assert b["refusals"] == 0 and b["reservoir_ticks"] == 10
    c = _run(tmp_path, "other")  # the planted red: a different map over the same lake
    assert "REFUSED" in c.get("refused", ""), c


@pytest.mark.slow
def test_a_default_brain_writes_no_input_map_record(tmp_path):
    _run(tmp_path, "default")
    assert not list(Path(tmp_path).rglob("ci_in_input_map*"))
