"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) 0b item 1: the projection front end as a SECOND
SCHEMA of the ONE input-map class (P2 ruling: one class, schema-dispatched from_record, one
restore).

Reds, registered in 0b item 1: (i) a PROJ brain reopened restores a byte-identical map; (ii) a
mismatched PROJ record is refused; (iii) an unknown schema is refused; (iv) the default brain (no
input map) writes no input-map record. Plus the projection's own formula (r5's map g:
u = clip(c * max(P x_n, 0), 0, 1)). RED FIRST: written before the projection schema existed."""

import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

SRC = str(Path(__file__).resolve().parents[1] / "src")

CHILD = r"""
import json, random, sys
import numpy as np
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.sensorimotor.eprop_shd import EncoderInput
mode = sys.argv[1]
rng = random.Random(0)
kw = {}
if mode != "default":
    pmap = None
    if mode in ("first", "other"):
        g = np.random.default_rng(1 if mode == "first" else 2)
        P = g.normal(0.0, 1.0 / 8.0, size=(64, 700))
        pmap = EncoderInput.projection(P, np.zeros(700), np.ones(700), 0.5)
    kw = dict(percept_source=lambda: [rng.random() for _ in range(700)], learner_dim=700,
              attention=False, input_map=pmap)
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
out = {"record": None if p is None else p.record(), "reservoir_ticks": st["reservoir_ticks"],
       "refusals": st["reservoir_refusals"]}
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


def _pmap(seed=1, c=0.5):
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    P = np.random.default_rng(seed).normal(0.0, 1.0 / 8.0, size=(64, 700))
    return EncoderInput.projection(P, np.zeros(700), np.ones(700), c), P


def test_the_projection_applies_r5_map_g():
    pmap, P = _pmap()
    x = np.random.default_rng(3).random(700)
    want = np.clip(0.5 * np.maximum(P @ x, 0.0), 0.0, 1.0)
    assert np.allclose(pmap.apply(x), want, rtol=0, atol=1e-12) and len(pmap.apply(x)) == 64
    pmap.reset()  # a projection carries no state; reset is a no-op, not an error


def test_red_i_a_projection_brain_reopens_with_the_byte_identical_map(tmp_path):
    first = _run(tmp_path, "first")
    again = _run(tmp_path, "restart")  # handed no map: adopts the lake's
    assert first["record"]["schema"] == "ci_in.projection.v1"
    assert again["record"] == first["record"]
    assert again["reservoir_ticks"] > first["reservoir_ticks"] and again["refusals"] == 0


def test_red_ii_a_mismatched_projection_record_is_refused(tmp_path):
    _run(tmp_path, "first")
    out = _run(tmp_path, "other")
    assert "refused" in out and "different input map" in out["refused"]


def test_red_iii_an_unknown_schema_is_refused():
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    rec = _pmap()[0].record()
    with pytest.raises(ValueError, match="REFUSED"):
        EncoderInput.from_record(dict(rec, schema="ci_in.unknown.v1"))
    with pytest.raises(ValueError, match="REFUSED"):  # a tampered matrix fails its sha
        bad = json.loads(json.dumps(rec))
        bad["P"][0][0] += 1.0
        EncoderInput.from_record(bad)
    assert EncoderInput.from_record(rec).record() == rec


def test_red_iv_the_default_brain_writes_no_input_map_record(tmp_path):
    out = _run(tmp_path, "default")
    assert out["record"] is None
    again = _run(tmp_path, "default")
    assert again["record"] is None
