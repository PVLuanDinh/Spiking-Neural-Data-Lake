"""D14 commit (c): R4 (the ONE hydration rule, across a real process boundary) and R2 (the wire's
neuter) (D14 PREREG A1.3, A2.1, A1.7).

R4. A BASE-tree brain (f93f94f9, `d14-base-1110`, a sibling worktree) grows a model and journals
percept transitions in a throwaway lake, then closes. A D14-tree brain restores the SAME home: its
model must be width d + 256, its predictions on the old inputs zero-padded with 256 zeros must be
BYTE-EQUAL to the base tree's, the old transitions must hydrate (none refused for width), and
ticking on must refuse nothing (`_neuro_feed_refusals == 0`). Planted reds: the rule absent
(the feed then refuses: width d != d + 256), and columns padded in the wrong place (the
predictions then differ). R4's pre-registered byte-equal quantity is the PREDICTIONS (decisions).

R2. The pool's phi reaches the grower. Under a test-only neuter (a CONSTANT 0.5 in every one of the
256 phi slots; 0.5 is in phi's range and is not the "absent" zero) the grown model must DIFFER from
the live run on the same seed, and only where live-vs-live AGREED (a noise floor, A1.7).

Run: python -I -B -m pytest tests/test_brain_reservoir_hydration.py -p no:cacheprovider --no-cov
(brain children one at a time; needs the sibling BASE worktree, set D14_BASE_TREE to move it)."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BASE = Path(os.environ.get("D14_BASE_TREE", r"D:\AI-project\lanes\d14-base-1110"))
pytestmark = [pytest.mark.slow, pytest.mark.pool]
# R4's byte-equal check holds ONLY when both arms run on the SAME device: the engine fits a model
# in-process on the CPU but restores it onto CUDA when one is visible, and CUDA's reciprocal-
# multiply moves some rates by 1 float32 ulp (reviewer-b #11269). Every child here hides CUDA
# (CPU on both arms) and the rates must agree to ZERO ulp; the CUDA artefact has its own test.
MAX_ULP = 0

_CHILD = r"""
import hashlib, json, os, struct, sys
home, mode, src, seed = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
os.environ["NORD_HOME"] = home
sys.path.insert(0, src)
import numpy as np
import snn_data_lake
assert snn_data_lake.__file__.lower().startswith(src.lower()), snn_data_lake.__file__
import snn_data_lake.engine.brain as bm

PAD = 256
if mode == "norule":  # planted red: the hydration rule is absent
    bm.widen_growth_blob = lambda blob: blob
    from snn_data_lake.reservoir.brain_reservoir import BrainReservoir
    BrainReservoir.pad_events = lambda self, events: events
if mode == "frontpad":  # planted red: the zero columns go in FRONT of W, shifting the old ones
    import io
    def front(blob):
        if not blob:
            return blob
        with np.load(io.BytesIO(blob), allow_pickle=False) as z:
            a = {k: z[k] for k in z.files}
        a["W"] = np.concatenate([np.zeros((a["W"].shape[0], PAD), a["W"].dtype), a["W"]], axis=1)
        a["d_in"] = np.array(int(a["d_in"]) + PAD)
        out = io.BytesIO(); np.savez(out, **a); return out.getvalue()
    bm.widen_growth_blob = front
if mode in ("neuter", "live"):
    from snn_data_lake.reservoir import brain_reservoir as br
    if mode == "neuter":  # R2's test-only neuter: a CONSTANT 0.5 in every one of the 256 phi slots
        br.features = lambda percept, phi: [float(v) for v in percept] + [0.5] * br.POOL_COLS

def f32hex(a):
    return np.ascontiguousarray(a, dtype=np.float32).tobytes().hex()

DEVICES = []  # the device of the model AT THE MOMENT each probe computed its rates

def real_probe(eng):
    # rates and decisions on the ENGINE'S OWN buffered old inputs (hydrated or live), keyed by the
    # first 64 values (the original percept) so a base row and its padded twin share a key
    import torch
    m = eng._model
    DEVICES.append(str(m.device))
    out = {}
    for row in eng._buf_x:
        x = torch.tensor(np.asarray(row, dtype=np.float32)[None, :], device=m.device)
        with torch.no_grad():
            rates = m._rates(x, m.W, m.b)
            decision = int(m.decide(rates)[0])
        key = np.asarray(row[:64], dtype="<f8").tobytes().hex()
        out[key] = [f32hex(rates.cpu().numpy()), decision]
    return out

def probe(eng, width):
    import torch
    m = eng._model
    DEVICES.append(str(m.device))
    x = np.random.default_rng(1).random((10, 64)).astype(np.float32)
    if width > 64:
        x = np.concatenate([x, np.zeros((10, width - 64), np.float32)], axis=1)
    with torch.no_grad():
        rates = m._rates(torch.tensor(x, device=m.device), m.W, m.b)
        decisions = m.decide(rates).cpu().numpy().tolist()
    return f32hex(rates.cpu().numpy()), decisions

b = bm.make_brain(seed=seed, persist=(mode in ("seed", "restore", "norule", "frontpad")))
eng = b.neuro
out = {"mode": mode}
if mode == "seed":
    first = None
    for i in range(1, 4001):
        b.tick()
        if first is None and eng.substrate_is_retained():
            first = i
        if first is not None and i >= first + 40:
            break
    out["d"] = int(eng._model.d_in)
    out["rates"], out["decisions"] = probe(eng, out["d"])
    out["buffered"] = len(eng._buf_x)
    out["real"] = real_probe(eng)
elif mode in ("restore", "norule", "frontpad"):
    out["model_d"] = int(eng._model.d_in) if eng._model is not None else None
    if out["model_d"]:
        out["rates"], out["decisions"] = probe(eng, out["model_d"])
    out["hydrated"] = len(eng._buf_x)
    if mode == "restore" and out["model_d"] and eng._buf_x:
        out["real"] = real_probe(eng)
    out["transition_refusals"] = dict(eng.transition_refusals)
    for _ in range(60):
        b.tick()
    out["feed_refusals"] = int(b._neuro_feed_refusals)
    res = getattr(b, "_reservoir", None)  # absent on the base tree
    out["reservoir"] = res.state() if res is not None else None
else:  # live / neuter: grow on a fresh home, report the consumer's output
    for _ in range(160):
        b.tick()
    m = eng._model
    out["retained"] = bool(eng.substrate_is_retained())
    wbytes = m.W.detach().cpu().numpy().tobytes() if m is not None else None
    out["w"] = hashlib.sha256(wbytes).hexdigest() if wbytes is not None else None
    out["trajectory"] = [list(map(float, t)) for t in eng.trajectory]
    out["observed"] = int(eng.observed)
out["probe_devices"] = DEVICES  # one entry per probe, read where the rates were computed
b.close()
print("R4OUT " + json.dumps(out, sort_keys=True))
"""


def _run(home, mode, *, src=ROOT / "src", seed=7, cuda=False):
    env = dict(os.environ)
    if not cuda:
        # "-1" hides every device; an EMPTY value does nothing on Windows (it reads as unset), which
        # is how an earlier version of this test ran on CUDA while claiming CPU
        env["CUDA_VISIBLE_DEVICES"] = "-1"
    r = subprocess.run(
        [sys.executable, "-c", _CHILD, str(home), mode, str(src), str(seed)],
        capture_output=True,
        text=True,
        timeout=900,
        env=env,
    )
    lines = [ln for ln in r.stdout.splitlines() if ln.startswith("R4OUT ")]
    assert r.returncode == 0 and lines, (r.returncode, r.stdout[-600:], r.stderr[-1500:])
    out = json.loads(lines[-1][len("R4OUT ") :])
    if not cuda:  # reviewer-b #11334 (v), reviewer #11408: every probe of a CPU run ran on cpu
        assert set(out["probe_devices"]) <= {"cpu"}, out["probe_devices"]
        if "rates" in out or "real" in out:  # a run that probed names its device: never empty
            assert out["probe_devices"], "a probe ran but recorded no device"
    return out


def _fresh(home, tmp_path):
    """A copy of the pristine seeded home: a D14 child's close flushes a widened blob into the lake,
    so every variant restores its own copy of the BASE tree's home."""
    copy = tmp_path / "home"
    shutil.copytree(home, copy)
    return copy


def _ulps(hex_a, hex_b):
    import numpy as np

    a = np.frombuffer(bytes.fromhex(hex_a), dtype=np.int32).astype(np.int64)
    b = np.frombuffer(bytes.fromhex(hex_b), dtype=np.int32).astype(np.int64)
    return int(np.max(np.abs(a - b)))


@pytest.fixture(scope="module")
def seeded(tmp_path_factory):
    assert (BASE / "src").is_dir(), "VOID: the BASE worktree is absent (set D14_BASE_TREE)"
    home = tmp_path_factory.mktemp("r4_home")
    base = _run(home, "seed", src=BASE / "src")
    assert base["d"] == 64 and base["buffered"] > 0, "VOID: the base brain grew nothing to restore"
    return home, base


def test_r4_a_base_tree_home_restores_widened_with_equal_predictions_and_no_refusals(
    seeded, tmp_path
):
    home, base = seeded
    got = _run(_fresh(home, tmp_path), "restore")
    assert got["model_d"] == base["d"] + 256  # the grown model came back widened
    # the 10-input max-ulp probe first (reviewer-4 advisory): the extra zero terms can change the
    # float32 accumulation order, so the RATES may differ in the last bit; the PREDICTIONS (the
    # decisions) are the pre-registered byte-equal quantity, and the rates stay within a few ulp
    ulps = _ulps(base["rates"], got["rates"])
    print("max ulp over the 10-input probe (rates):", ulps)
    assert ulps <= MAX_ULP, ulps
    assert got["decisions"] == base["decisions"]  # the predictions are byte-equal
    # the same on the engine's OWN hydrated old inputs (not synthetic ones), reviewer #11250 B3
    matched = [k for k in got["real"] if k in base["real"]]
    assert len(matched) >= 20, (len(matched), len(got["real"]), len(base["real"]))
    assert all(got["real"][k][1] == base["real"][k][1] for k in matched)  # decisions equal
    worst = max(_ulps(base["real"][k][0], got["real"][k][0]) for k in matched)
    print("real inputs matched:", len(matched), "max ulp:", worst)
    assert worst <= MAX_ULP, worst
    assert got["hydrated"] > 0 and got["transition_refusals"].get("width", 0) == 0
    assert got["feed_refusals"] == 0  # a widened feed meets a widened model and widened buffer
    assert got["reservoir"]["refusals"] == 0 and got["reservoir"]["faults"] == 0


def test_r4_red_without_the_rule_the_widened_feed_is_refused(seeded, tmp_path):
    home, _ = seeded
    got = _run(_fresh(home, tmp_path), "norule")
    assert got["model_d"] == 64 and got["feed_refusals"] > 0  # width d != d + 256: refused


def test_r4_red_misplaced_pool_columns_change_the_predictions(seeded, tmp_path):
    home, base = seeded
    got = _run(_fresh(home, tmp_path), "frontpad")
    # shifted columns change the rates by far more than the zero columns' ulp noise
    assert got["model_d"] == base["d"] + 256 and _ulps(base["rates"], got["rates"]) > 1000


def test_r2_the_pools_phi_reaches_the_grown_model_beyond_the_noise_floor(tmp_path):
    live_a = _run(tmp_path / "live_a", "live")
    live_b = _run(tmp_path / "live_b", "live")
    neuter = _run(tmp_path / "neuter", "neuter")
    neuter_b = _run(tmp_path / "neuter_b", "neuter")
    assert live_a["retained"] and neuter["retained"], "VOID: no grown model to compare"
    floor_agrees = live_a["w"] == live_b["w"] and live_a["trajectory"] == live_b["trajectory"]
    assert floor_agrees, "VOID: live-vs-live differs, so a neuter difference would prove nothing"
    # a difference counts only where live-vs-live AGREED: the constant-0.5 phi changed the model
    assert neuter["w"] != live_a["w"], "the wire is inert: the pool's phi does not reach the model"
    # the control that the comparison is like with like (reviewer #11250 note b): the neuter run
    # is itself reproducible, so the difference is phi against a constant, not run-to-run noise
    assert neuter["w"] == neuter_b["w"] and neuter["trajectory"] == neuter_b["trajectory"]


def test_a_d14_written_home_restarts_with_its_new_transitions_hydrated_and_the_model_not_rewidened(
    tmp_path,
):
    # reviewer #11250 B1: events a D14 brain wrote (d + 256 floats under an encoder slot that names
    # width d) were refused at the next restart: the new transitions were lost, the old ones kept
    home = tmp_path / "d14_home"
    first = _run(home, "seed")  # a D14-tree brain grows a model and journals widened events
    assert first["d"] == 64 + 256 and first["buffered"] > 0, "VOID: nothing grown to restore"
    again = _run(home, "restore")  # a NEW D14 process restores that home
    assert again["model_d"] == first["d"]  # the tag stops a second widening (320, not 576)
    # same tree, same width, no widening: only the restart itself. Its rates may still differ in the
    # last bit from the live model's (see the restart-noise test), its decisions never
    assert _ulps(again["rates"], first["rates"]) <= MAX_ULP
    assert again["decisions"] == first["decisions"]
    assert again["hydrated"] > 0, "the D14-written transitions were not hydrated"
    assert again["transition_refusals"].get("width", 0) == 0
    assert again["feed_refusals"] == 0 and again["reservoir"]["refusals"] == 0


def test_the_one_ulp_is_a_cpu_versus_cuda_artefact_not_the_widening_and_not_the_restart(
    seeded, tmp_path
):
    # A24.3 blamed the zero columns' accumulation order; A26 first blamed "restart noise".
    # Neither was right (reviewer-b #11269 B2): the engine fits in-process on CPU and restores
    # onto CUDA when one is visible. Same device (CPU), same tree, no widening: ZERO ulp. CUDA
    # visible on the restoring arm only: the 1-ulp figure appears, on the BASE tree too.
    home, base = seeded
    cpu = _run(_fresh(home, tmp_path / "cpu"), "restore", src=BASE / "src")
    assert cpu["model_d"] == base["d"] and _ulps(base["rates"], cpu["rates"]) == 0
    assert cpu["decisions"] == base["decisions"]
    import torch

    if not torch.cuda.is_available():
        pytest.skip("no CUDA here: the artefact needs a CUDA device to show")
    cuda = _run(_fresh(home, tmp_path / "cuda"), "restore", src=BASE / "src", cuda=True)
    noise = _ulps(base["rates"], cuda["rates"])
    print("base on CPU vs base restored onto CUDA: max ulp", noise)
    assert cuda["decisions"] == base["decisions"] and 0 < noise <= 1
