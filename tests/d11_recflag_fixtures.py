"""D11-RECFLAG shared test fixtures (PREREG lanes/tickets/D11-RECFLAG/PREREG.md, sha 06ef6952).

Not a test module: the golden-net, hosted-pool, KernelState and posed-reader fixtures, the hashing
helpers and the A3 B3 AST call-site scanner, shared by test_kernel_recflag.py and
test_kernel_recflag_golden.py. Every fixture here is the one golden_capture.py used for
tests/fixtures/d11_golden.json (captured on the UNTOUCHED int3 2f5a9c22 tree), restated.
"""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path

import numpy as np

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.instruments import carried_state_campaign as cs
from snn_data_lake.instruments import carried_state_stages as st
from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TESTS = Path(__file__).resolve().parent
SRC = TESTS.parent / "src" / "snn_data_lake"
GOLDEN = json.loads((TESTS / "fixtures" / "d11_golden.json").read_text())["items"]


def _load(name):
    spec = importlib.util.spec_from_file_location(f"_d11_{name}", TESTS / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TKT = _load("test_kernel_tick")  # the UNCHANGED _build / _drive


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def framed(chunks) -> bytes:
    return b"".join(len(c).to_bytes(4, "little") + c for c in chunks)


def npz_members_sha(blob: bytes) -> str:
    h = hashlib.sha256()
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for name in sorted(z.namelist()):
            data = z.read(name)
            h.update(name.encode() + b"\0" + len(data).to_bytes(8, "little") + data)
    return h.hexdigest()


# ---- (a)/(f) the golden net (B5): n 64, fan-out 4, U(0.2, 0.8), delays U{1..4}, 8 driven units
N_A, FAN, TICKS_A, DRIVE_K = 64, 4, 200, 8


def golden_net(seed, threads):
    rng = np.random.default_rng(seed)
    pre = np.repeat(np.arange(N_A), FAN)
    post = rng.integers(0, N_A, N_A * FAN)
    weight = rng.uniform(0.2, 0.8, N_A * FAN)
    delay = rng.integers(1, 5, N_A * FAN)
    kt = TKT._build(pre, post, weight, delay, n=N_A, p_parts=2, threads=threads)
    return kt, rng


def run_net(seed, threads, ticks=TICKS_A, observer=None):
    """Returns (kt, per-tick fired bytes). `observer` is installed on the state before tick 0."""
    kt, rng = golden_net(seed, threads)
    kt.state.observer = observer
    trains = []
    for _ in range(ticks):
        ix = rng.choice(N_A, DRIVE_K, replace=False)
        trains.append(kt.tick(TKT._drive(N_A, ix)).tobytes())
    return kt, trains


# ---- (b)/(c) hosted pools
PERCEPTS_B = 8


def golden_pool(recording_seed=rp.DEV_SEED, form="carried"):
    return rp.make_pool(st.POOL, cs.TUNED, recording_seed, form)


def percept_sha(pool):
    return sha(np.stack([pool.percept(x) for x in rp.cycled_fixture(PERCEPTS_B)]).tobytes())


def forward_twin(recording_seed=rp.DEV_SEED):
    return rp._float_twin(
        st.POOL, cs.TUNED, recording_seed, "carried", window=rp.WINDOW, order="forward"
    )


# ---- (d) test_feed_readout's fixture pool (VOID item, kept as a regression read only)
def fr_pool(form="settled", settle=4):
    return KernelLsmPool(
        [[1, 2], [0, 0], [1, 0]],
        [[0.5, 0.25], [1.0, -0.5], [0.5, 0.5]],
        {"lambda": 0.5, "g": 2, "T_in": 3},
        form,
        window=0,
        s_settle=settle,
        w_in=np.full((3, 64), 0.01),
    )


# ---- (e) kernel_state's self-check fixture
def state_fixture(v0=0.0):
    ks = KernelState([("cortex", 5), ("amygdala", 3), ("thalamus", 2)])
    v = np.arange(5, dtype=np.float32)
    v[0] = v0
    ks.slice("cortex", "v")[:] = v
    ks.slice("amygdala", "sign")[:] = -1
    ks.arrays["last_spike"][:] = 42
    return ks


# ---- the hand pool (A3 B1/B2): window 1, s_settle 1, HAND_CFG T_in 2, 3 drives
HAND_TICKS = {"carried": 6, "reset": 6, "settled": 8}


def hand_pool(form):
    bits = KernelLsmPool.lineage_policy(cs.TUNED)["frac_bits"]
    return rp._hosted(
        KernelLsmPool, bits, rp.HAND_PRE, rp.HAND_W, rp.HAND_CFG, form, window=1, s_settle=1
    )


def drive_hand(pool):
    return [pool.percept_drive(u) for u in rp.HAND_U]


# ---- (g) the engine path: one posed-problem reader
def posed_reader(seed):
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.posed_problem import OwnedPartDReader

    # Since 760d40c80 (F32) a reader needs THE reservoir's provider; the brain's own seed-`seed`
    # reservoir stands in for Brain.reservoir (the retired factory pool had the same config).
    problem = tp.PROBLEMS["U"]
    live = make_reservoir(seed)
    reader = OwnedPartDReader(problem, tuple(_IXN_INTENTS), seed, "RSTDP_D", lambda: live)
    first = [ep for epoch in problem.teach_epochs(seed, 1) for ep in epoch][0]
    return reader, first


def canonical_state_sha(reader):
    """(g)'s canonical form: source_receipt dropped (src-file hashes change on ANY src edit by
    construction) and kernel_hex replaced by its npz member-content hash."""
    sd = reader.state_dict()
    canon = dict(sd)
    canon.pop("source_receipt")
    pool = dict(canon["pool"])
    # the pre-F32 reader saved its own pool; a fork-per-episode reader does not
    if "kernel_hex" in pool:
        pool["kernel_members_sha"] = npz_members_sha(bytes.fromhex(pool.pop("kernel_hex")))
    canon["pool"] = pool
    return sha(json.dumps(canon, sort_keys=True).encode())


# ---- A3 B3: the observer call-site scanner
OBS = frozenset({"observer", "_observer"})


def _loads_obs(node):
    if isinstance(node, ast.Attribute) and node.attr in OBS:
        return True
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "getattr"
        and len(node.args) >= 2
        and isinstance(node.args[1], ast.Constant)
        and node.args[1].value in OBS
    )


def _own(stmts):
    """Nodes of one scope, without descending into nested function or class definitions."""
    own, nested, stack = [], [], list(stmts)
    while stack:
        node = stack.pop()
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            nested.append(node)
            continue
        own.append(node)
        stack.extend(ast.iter_child_nodes(node))
    return own, nested


def _scan(stmts, bound_outer, qual, out):
    own, nested = _own(stmts)
    bound = set(bound_outer)
    for node in own:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Tuple) and isinstance(node.value, ast.Tuple):
                    pairs = zip(tgt.elts, node.value.elts, strict=False)
                else:
                    pairs = [(tgt, node.value)]
                for t, v in pairs:
                    if isinstance(t, ast.Name) and _loads_obs(v):
                        bound.add(t.id)
    for node in own:
        if isinstance(node, ast.Call):
            f = node.func
            if _loads_obs(f) or (isinstance(f, ast.Name) and f.id in bound):
                out.append((qual, node.lineno))
    for d in nested:
        inner = bound if not isinstance(d, ast.ClassDef) else bound_outer
        _scan(d.body, inner, f"{qual}.{d.name}" if qual else d.name, out)


def observer_call_sites(source):
    """A3 B3 rules (a)-(c): a Call whose callee is a loaded .observer/._observer attribute, a name
    bound (here or in an enclosing function) from such a load, tuple unpacking element-wise, or a
    getattr(..., "observer"|"_observer"). Returns [(qualified function, line)]."""
    out = []
    _scan(ast.parse(source).body, set(), "", out)
    return out


def src_observer_sites():
    found = []
    for path in sorted(SRC.rglob("*.py")):
        rel = path.relative_to(SRC).as_posix()
        for qual, line in observer_call_sites(path.read_text(encoding="utf-8")):
            found.append((rel, qual, line))
    return found


# ---- the R1 companion rule: a step/_tick/tick that appends its own spike output
STEP_NAMES = frozenset({"step", "_tick", "tick"})
R1_ALLOWLIST = frozenset()  # A3: exactly 0 entries, written before freeze


def _names(node):
    return {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}


def appending_steps(source):
    """Functions named step/_tick/tick that .append/.extend an expression naming their own returned
    value, or `+=` it onto a container. Int counters (`self.multi += int(...)`) name no output."""
    hits = []
    for fn in ast.walk(ast.parse(source)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)) or fn.name not in STEP_NAMES:
            continue
        outputs = set()
        for node in ast.walk(fn):
            if isinstance(node, ast.Return) and node.value is not None:
                outputs |= _names(node.value) - {"np", "self"}
        for node in ast.walk(fn):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("append", "extend")
                and any(_names(a) & outputs for a in node.args)
            ):
                hits.append((fn.name, node.lineno))
            if isinstance(node, ast.AugAssign) and isinstance(node.op, ast.Add):
                if _names(node.value) & outputs and isinstance(node.value, (ast.List, ast.Tuple)):
                    hits.append((fn.name, node.lineno))
    return hits


def src_appending_steps():
    found = []
    for path in sorted((SRC / "reservoir").rglob("*.py")):
        rel = path.relative_to(SRC).as_posix()
        for name, line in appending_steps(path.read_text(encoding="utf-8")):
            if (rel, name) not in R1_ALLOWLIST:
                found.append((rel, name, line))
    return found


# ---- the A2 rule: a stand-in trace class (defines `rows`) in a module that names TickTrace
def standin_trace_classes(source):
    tree = ast.parse(source)
    if not any(isinstance(n, ast.Name) and n.id == "TickTrace" for n in ast.walk(tree)) and (
        "TickTrace" not in {getattr(n, "attr", None) for n in ast.walk(tree)}
    ):
        return []
    hits = []
    for cls in ast.walk(tree):
        if not isinstance(cls, ast.ClassDef) or cls.name == "TickTrace":
            continue
        for item in cls.body:
            named = (
                isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == "rows"
            ) or (
                isinstance(item, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == "rows" for t in item.targets)
            )
            if named:
                hits.append((cls.name, item.lineno))
    return hits


def tree_standin_trace_classes():
    found = []
    for root in (SRC, TESTS):
        for path in sorted(root.rglob("*.py")):
            for name, line in standin_trace_classes(path.read_text(encoding="utf-8")):
                found.append((path.name, name, line))
    return found
