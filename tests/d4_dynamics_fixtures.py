"""D4-DYNAMICS Phase A shared fixtures (PREREG lanes/tickets/D4-DYNAMICS/PREREG.md, e28354d7bfcb).

Not a test module. The F1-F3 builders, the run helper that records a train ONLY through D11's
`TickTrace` (installed on the KernelState flag, never a pool-level observer), the end-state digests,
and the golden loader. lanes/tickets/D4-DYNAMICS/golden_capture.py used these SAME builders on the
UNTOUCHED D11 head (28428086) to write tests/fixtures/d4_golden.json before any src edit.

Pre-data fixture choices, each stated here because the PREREG leaves it open (section 4, Phase A):
- F1: the tests/test_kernel_tick.py net (rng 3: 64 units, 512 edges, w ~ N(0.4, 0.2), delays 1..5,
  frac_bits 16, thr 1.0, decay 0.5, v_reset 0.0), refrac_ticks in {0, 2} (TKT._build hard-codes 1,
  so this builder restates it with refrac as a parameter), P in {1, 2, 8}, T in {1, 4}, 300 ticks.
  "One pre-drawn drive" is read as ONE drive realization drawn before the loop: 300 per-tick drives
  (8 units at 2.0 x thr, rng 31) drawn up front, the same for every arm.
- F2: `g5_readout_cells.pd_pool(seed, "carry")` (= make_pool("lsm", PD_POOL_CONFIG, seed,
  "carried", window=0), the one Part D path), recording seeds 9101 and 9102; 200 `pool.step(u)`
  calls (one kernel tick each) on 200 pre-drawn binary u vectors (p = 0.1, rng seed + 17).
- F3: `h01_ingest.population(art)` on the pinned artifact (read-only, from the main repo when the
  worktree has no data/h01), 200 ticks, the P5ROUTE W2 drive: `drive_indices(kt, 0.01)`, each
  driven unit on with p 0.5 per tick at thr x 2**frac_bits, pre-drawn (rng 20261106).
- Known positives are derived from the TickTrace rows (decoded back to int64), never from a second
  collector. "A crossing refraction blocks" is only observable from STATE: refrac is copied before
  each tick and a unit with v >= thr, refrac_before > 0 and not fired counts (a state read after the
  tick, not a per-tick train).
- np.savez zips stamp wall-clock time into member headers (D11 golden_capture disclosure), so
  snapshot / KernelState blobs are compared by MEMBER-CONTENT sha (npz_members_sha), not raw bytes.
"""

from __future__ import annotations

import base64
import hashlib
import io
import json
import zipfile
import zlib
from pathlib import Path

import numpy as np

import snn_data_lake

TESTS = Path(__file__).resolve().parent
WORKTREE = TESTS.parent
assert Path(snn_data_lake.__file__).resolve().is_relative_to((WORKTREE / "src").resolve()), (
    snn_data_lake.__file__
)

from snn_data_lake.gates.replay_gate import capture  # noqa: E402
from snn_data_lake.reservoir.kernel_state import KernelState, TickTrace  # noqa: E402
from snn_data_lake.reservoir.kernel_tick import KernelTick, Synapses  # noqa: E402

GOLDEN_PATH = TESTS / "fixtures" / "d4_golden.json"
H01_MAIN = Path(r"D:\AI-project\spiking-neural-data-lake\data\h01\h01_c3_graph.npz")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def framed(chunks) -> bytes:
    return b"".join(len(c).to_bytes(4, "little") + c for c in chunks)


def unframe(blob: bytes):
    out, at = [], 0
    while at < len(blob):
        n = int.from_bytes(blob[at : at + 4], "little")
        out.append(blob[at + 4 : at + 4 + n])
        at += 4 + n
    return out


def npz_members_sha(blob: bytes) -> str:
    h = hashlib.sha256()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in sorted(z.namelist()):
            data = z.read(name)
            h.update(name.encode() + b"\0" + len(data).to_bytes(8, "little") + data)
    return h.hexdigest()


def with_models(kt, models):
    """A fresh KernelTick over the SAME state and synapse table and parameters, running `models`.
    `models=None` builds the kernel exactly as HEAD would (no keyword passed)."""
    kw = {} if models is None else {"models": models}
    return KernelTick(
        kt.state, kt.syn, kt.decay, kt.v_reset, kt.refrac_ticks, threads=kt.threads, **kw
    )


# ---- F1 --------------------------------------------------------------------------------------
F1_N, F1_EDGES, F1_FRAC, F1_TICKS = 64, 512, 16, 300
F1_P, F1_T, F1_REFRAC = (1, 2, 8), (1, 4), (0, 2)


def f1_kernel(p_parts, threads, refrac, models=None):
    rng = np.random.default_rng(3)
    n, e = F1_N, F1_EDGES
    pre, post = rng.integers(0, n, e), rng.integers(0, n, e)
    weight, delay = rng.normal(0.4, 0.2, e), rng.integers(1, 6, e)
    state = KernelState([("net", n)])
    state.arrays["thr"][:] = 1.0
    syn = Synapses(pre, post, weight, delay, n, p_parts, F1_FRAC)
    kt = KernelTick(state, syn, decay=0.5, v_reset=0.0, refrac_ticks=refrac, threads=threads)
    return kt if models is None else with_models(kt, models)


def f1_drives():
    rng = np.random.default_rng(31)
    out = []
    for _ in range(F1_TICKS):
        ext = np.zeros(F1_N, dtype=np.int64)
        ext[rng.choice(F1_N, 8, replace=False)] = int(2.0 * (1 << F1_FRAC))
        out.append(ext)
    return out


# ---- F2 --------------------------------------------------------------------------------------
F2_SEEDS, F2_TICKS = (9101, 9102), 200


def f2_pool(seed, models=None):
    from snn_data_lake.instruments.g5_readout_cells import pd_pool

    pool = pd_pool(seed, "carry")
    if models is not None:
        pool._kt = with_models(pool._kt, models)  # before any step: the pool's fresh tick-0 kernel
    return pool


def f2_drives(pool, seed):
    rng = np.random.default_rng(seed + 17)
    return [(rng.random(pool.n) < 0.1).astype(np.float64) for _ in range(F2_TICKS)]


# ---- F3 --------------------------------------------------------------------------------------
F3_TICKS = 200


def h01_artifact_path():
    from snn_data_lake.growth import h01_ingest as h

    for path in (h.ARTIFACT, H01_MAIN):
        if Path(path).exists():
            return Path(path)
    return None


def f3_kernel(models=None):
    from snn_data_lake.growth import h01_ingest as h

    art = h.load_artifact(h01_artifact_path())
    _state, _syn, kt = h.population(art)
    return kt if models is None else with_models(kt, models)


def f3_drives(kt):
    from snn_data_lake.growth import h01_ingest as h

    idx = np.asarray(h.drive_indices(kt, 0.01), np.int64)
    scale = 1 << kt.syn.frac_bits
    thr = float(kt.state.arrays["thr"][0])
    rng = np.random.default_rng(20261106)
    out = []
    for _ in range(F3_TICKS):
        q = np.zeros(kt.state.n_units, np.int64)
        q[idx[rng.random(idx.size) < 0.5]] = int(thr * scale)
        out.append(q)
    return out


# ---- running and reading ---------------------------------------------------------------------
def run(state, tick, inputs):
    """Install a TickTrace on the state flag, feed every input to `tick`, restore the flag OFF.
    Returns (trace, blocked) -- `blocked` = refraction-blocked crossings (a state read)."""
    tr = TickTrace()
    state.observer = tr
    blocked = 0
    try:
        a = state.arrays
        for x in inputs:
            before = a["refrac"].copy()
            fired = np.asarray(tick(x))
            if fired.dtype.kind != "i":  # pool.step returns the 0/1 activity vector
                fired = np.flatnonzero(fired)
            hit = (a["v"] >= a["thr"]) & (before > 0)
            hit[fired] = False
            blocked += int(hit.sum())
    finally:
        state.observer = None
    return tr, blocked


def run_flag_off(state, tick, inputs):
    """The same run with NO recorder installed (R6): the returned trace stays empty."""
    state.observer = None
    tr = TickTrace()
    for x in inputs:
        tick(x)
    return tr


def known_positive(trace, blocked):
    fired = [np.frombuffer(b, dtype=np.int64) for _, b in trace.rows]
    allf = np.concatenate(fired) if fired else np.zeros(0, np.int64)
    counts = np.bincount(allf) if allf.size else np.zeros(1, np.int64)
    return {"total": int(allf.size), "max_unit_fires": int(counts.max()), "blocked": int(blocked)}


def end_state_sha(kt):
    h = hashlib.sha256()
    for f in sorted(kt.state.arrays):
        h.update(f.encode() + b"\0" + kt.state.arrays[f].tobytes())
    for acc in kt._acc:
        h.update(acc.astype(np.int64).tobytes())  # D6: values, not the derived storage dtype
    h.update(json.dumps([[list(map(list, s)) for s in r] for r in kt._rings]).encode())
    h.update(str(int(kt.tick_index)).encode())
    return h.hexdigest()


def snap_sha(kt):
    return npz_members_sha(capture(kt, {}))


# ---- the arms (one place, so golden capture and tests run the same thing) ---------------------
def arm_keys(include_f3=True):
    keys = [f"F1/P{p}/T{t}/R{r}" for p in F1_P for t in F1_T for r in F1_REFRAC]
    keys += [f"F2/{s}" for s in F2_SEEDS]
    if include_f3:
        keys.append("F3")
    return keys


def build_arm(key, models=None):
    """-> (kt, state, tick_fn, inputs, pool_or_None) for one arm."""
    if key.startswith("F1/"):
        _, p, t, r = key.split("/")
        kt = f1_kernel(int(p[1:]), int(t[1:]), int(r[1:]), models)
        return kt, kt.state, kt.tick, f1_drives(), None
    if key.startswith("F2/"):
        seed = int(key.split("/")[1])
        pool = f2_pool(seed, models)
        return pool._kt, pool._kt.state, pool.step, f2_drives(pool, seed), pool
    kt = f3_kernel(models)
    return kt, kt.state, kt.tick, f3_drives(kt), None


def n_ticks(key):
    return F1_TICKS if key.startswith("F1/") else (F2_TICKS if key.startswith("F2/") else F3_TICKS)


def record_arm(key, models=None):
    kt, state, tick, inputs, pool = build_arm(key, models)
    trace, blocked = run(state, tick, inputs)
    out = {
        "trace": trace,
        "kp": known_positive(trace, blocked),
        "end_sha": end_state_sha(kt),
        "snap_sha": snap_sha(kt),
    }
    if pool is not None:
        out["fp"] = int(pool.fingerprint())
    return out


# ---- golden ----------------------------------------------------------------------------------
def encode_rows(trace):
    blob = framed([b for _, b in trace.rows])
    return base64.b64encode(zlib.compress(blob, 9)).decode("ascii"), sha(blob)


def golden():
    return json.loads(GOLDEN_PATH.read_bytes())


def golden_trace(arm):
    """The golden rows as a TickTrace, built the ONE way D11 allows (TickTrace.from_rows)."""
    blob = zlib.decompress(base64.b64decode(arm["rows_z"]))
    assert sha(blob) == arm["rows_sha"], "golden rows corrupted"
    return TickTrace.from_rows((i, b) for i, b in enumerate(unframe(blob)))
