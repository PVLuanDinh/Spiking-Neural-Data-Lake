"""R2 seed 15000 cross-platform divergence trace, r1 (design REFIT-XPLAT-TRACE-DESIGN-1207.md r1).

Runs the two K1g processes the divergence sits in, `pre_K1g0` (session 1 to its night, closed) and
`pre_K1g` (session 2 on a copy of that home, killed in the night's `_flush_growth`), EXACTLY as the
instrument runs them (same child entry `replay_hydration.main(["--proc", ...])`, same env keys,
same home copy). Every pass keeps a per-process ledger: each percept handed to the grower (exact
float bits) and each refit's model digest.

Passes (B: pass 0 first; A: pass 2 at the bracket):
  pass 0  no profile hook; thread env (OMP/OPENBLAS/MKL/NUMEXPR) + torch.set_num_threads(N).
          Run at N=4 and N=1. Equal session-1 percepts across platforms at some N = class (a).
  pass 1  profile hook: for every RETURN of a function defined under `snn_data_lake`, record
          [seq, qualname, digest of the return, evidence flag, self-state digest]. Self-state
          (B MEDIUM b) = digest of self's ndarray/tensor/float attributes, taken on returns of
          methods in STATE_MODULES. Evidence flag (A 2, A 3): "V" value-carrying, "U" truncated
          (compares as UNKNOWN, never equal), "O" an object/self return (not evidence).
  pass 2  `--dump ROLE:NAME:K`: pickle the frame locals and the return of the K-th return of NAME
          in ROLE (plain values only), then let the process run on.

  PYTHONPATH=<tree>/src python refit_xplat_trace.py OUT --pass0 N        [--seed 15000]
  PYTHONPATH=<tree>/src python refit_xplat_trace.py OUT [--threads 4]    (pass 1)
  PYTHONPATH=<tree>/src python refit_xplat_trace.py OUT --dump ROLE:NAME:K [--threads 4]
  PYTHONPATH=<tree>/src python refit_xplat_trace.py OUT --all [--against OTHER_OUT]
        OUT/pass0-t4, OUT/pass0-t1 (assets as found), OUT/pass0-t4-noassets, OUT/pass1 (no
        assets: every SNN_* model-asset override set empty, the cloud's asset-less brain); with --against: OUT/compare-pass1.json and OUT/pass2
        at the decided bracket (OTHER_OUT/pass1 must hold the other platform's pass 1).
  python refit_xplat_trace.py --compare A_DIR B_DIR      (two pass dirs, either pass)

A pass dir gets: platform.json, <role>.ledger.jsonl, <role>.arm.json (the arm's own record, for
C1 non-perturbation), <role>.stderr.txt; pass 1 adds <role>.calls.jsonl.gz; pass 2 adds
<role>.dump.pkl.
"""

import gzip
import hashlib
import json
import os
import pickle
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROLES = (("pre_K1g0", None), ("pre_K1g", "pre_K1g0"))
EXPECTED_TREE = "a92ccd420ec71b9964fd54dfb4a791ee1b42b379"
LEAF_CAP = 4096
THREAD_ENV = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
STATE_MODULES = (
    "snn_data_lake.engine.autonomous_loop",
    "snn_data_lake.faculties.learned_attention",
    "snn_data_lake.growth.grower",
    "snn_data_lake.growth.neurogenesis_engine",
    "snn_data_lake.growth.ng_snn",
    "snn_data_lake.growth.growing_learner",
)
TRUNC = ("seq:", "dict:", "ndarray:object")
# the brain's gitignored model assets (brain._model_asset): an env override, else <repo>/models/...
ASSETS = (("SNN_EPROP_CKPT", "models/eprop_nmnist.pt"), ("SNN_PERCEPTION_PACK", "models/nmnist_pack.npz"),
          ("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt"), ("SNN_SHD_PACK", "models/shd_pack.npz"),
          ("SNN_PC_CKPT", "models/pc_cortex_nmnist.json"))


# ---- digest -------------------------------------------------------------------------------------


def _sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def _is_array(v):
    mod = type(v).__module__ or ""
    return (mod.startswith("numpy") and type(v).__name__ == "ndarray") or (
        mod.startswith("torch") and type(v).__name__ in ("Tensor", "Parameter")
    )


def digest(v, budget=None):
    budget = [LEAF_CAP] if budget is None else budget
    t = type(v)
    if v is None or t in (bool, int, str):
        return repr(v)
    if t is float:
        return v.hex()
    mod = t.__module__ or ""
    if mod.startswith("numpy"):
        import numpy as np

        if isinstance(v, np.ndarray):
            a = np.ascontiguousarray(v)
            if a.dtype == object:
                return "ndarray:object:" + str(a.shape)
            return f"nd:{a.dtype}:{a.shape}:" + _sha(a.tobytes())
        if isinstance(v, np.generic):
            return f"np:{v.dtype}:" + _sha(np.asarray(v).tobytes())
    if mod.startswith("torch") and t.__name__ in ("Tensor", "Parameter"):
        a = v.detach().cpu().contiguous()
        try:
            raw = a.numpy().tobytes()
        except Exception:  # noqa: BLE001 - e.g. bfloat16
            raw = repr(a.tolist()).encode()
        return f"t:{a.dtype}:{tuple(a.shape)}:" + _sha(raw)
    if t in (list, tuple):
        if len(v) > budget[0]:  # truncated: carries floats only, so it is UNKNOWN, never equal
            return f"seq:{t.__name__}:{len(v)}:" + _sha(
                "|".join(x.hex() if type(x) is float else repr(type(x)) for x in v).encode()
            )
        budget[0] -= len(v)
        return [digest(x, budget) for x in v]
    if t is dict:
        if len(v) > budget[0]:
            return f"dict:{len(v)}"
        budget[0] -= len(v)
        return {str(k): digest(x, budget) for k, x in sorted(v.items(), key=lambda kv: str(kv[0]))}
    return "obj:" + t.__name__


def evidence(d):
    """V = every leaf carries its value; U = some leaf truncated (UNKNOWN); O = object-only."""
    leaves = []

    def walk(x):
        if isinstance(x, list):
            for y in x:
                walk(y)
        elif isinstance(x, dict):
            for y in x.values():
                walk(y)
        else:
            leaves.append(x)

    walk(d)
    if any(isinstance(x, str) and x.startswith(TRUNC) for x in leaves):
        return "U"
    if leaves and all(isinstance(x, str) and x.startswith("obj:") for x in leaves):
        return "O"
    return "V"


def _short(d):
    return d if isinstance(d, str) and len(d) < 120 else _sha(json.dumps(d, sort_keys=True).encode())


def self_state(obj):
    """B MEDIUM b: self's ndarray/tensor/float attributes, sorted by name."""
    try:
        attrs = vars(obj)
    except TypeError:
        return None
    picked = {k: digest(v) for k, v in attrs.items() if type(v) is float or _is_array(v)}
    return _short(picked) if picked else None


def _plain(v, depth=0):
    """Pass 2: a picklable copy of a value, arrays and floats exact, other objects named."""
    if v is None or type(v) in (bool, int, float, str, bytes):
        return v
    if _is_array(v):
        import numpy as np

        return np.array(v.detach().cpu().numpy() if hasattr(v, "detach") else v, copy=True)
    mod = type(v).__module__ or ""
    if mod.startswith("numpy"):
        return v
    if depth < 4 and type(v) in (list, tuple):
        return type(v)(_plain(x, depth + 1) for x in v)
    if depth < 4 and type(v) is dict:
        return {str(k): _plain(x, depth + 1) for k, x in v.items()}
    if depth < 2 and hasattr(v, "__dict__"):
        return {"__obj__": type(v).__name__,
                **{k: _plain(x, depth + 1) for k, x in vars(v).items()
                   if type(x) in (float, int) or _is_array(x)}}
    return "obj:" + type(v).__name__


def _patch_cr_exp(scope):
    """Diagnostic: replace math.exp by a correctly rounded exp (mpmath, 120 bits), either in the
    population encoder only ("site") or for every `math.exp` caller ("global")."""
    import math

    import mpmath

    real = math.exp

    def cr_exp(x):
        x = float(x)
        if not -700.0 < x < 700.0:
            return real(x)
        with mpmath.workprec(120):
            return float(mpmath.exp(mpmath.mpf(x)))

    if scope == "global":
        math.exp = cr_exp
    else:
        import types

        from snn_data_lake.sensorimotor import population_encoding as pe

        pe.math = types.SimpleNamespace(**{k: getattr(math, k) for k in dir(math)
                                           if not k.startswith("_")}, )
        pe.math.exp = cr_exp


# ---- child: hooks + the instrument's own --proc entry --------------------------------------------


def _child(opts, argv):
    role = argv[1]
    trace_dir = Path(opts["dir"])
    mode = opts["mode"]
    if opts.get("cr_exp"):  # DIAGNOSTIC arm, never a result: math.exp correctly rounded
        _patch_cr_exp(opts["cr_exp"])
    if opts.get("threads"):
        import torch

        torch.set_num_threads(int(opts["threads"]))
    ledger = open(trace_dir / f"{role}.ledger.jsonl", "w", encoding="utf-8")  # noqa: SIM115
    calls = (gzip.open(trace_dir / f"{role}.calls.jsonl.gz", "wt", encoding="utf-8")
             if mode == "pass1" else None)
    state = {"seq": 0, "inside": False, "hits": 0}
    want = None
    if mode == "dump":
        d_role, d_name, d_k = opts["dump"].rsplit(":", 2)
        want = (d_name, int(d_k)) if d_role == role else None

    def flush():
        ledger.flush()
        if calls:
            calls.flush()

    def prof(frame, event, arg):
        if event != "return" or state["inside"]:
            return
        g = frame.f_globals.get("__name__", "")
        if not g.startswith("snn_data_lake"):
            return
        state["inside"] = True
        try:
            name = f"{g}.{frame.f_code.co_qualname}"
            seq = state["seq"]
            state["seq"] += 1
            if calls is not None:
                d = digest(arg)
                me = frame.f_locals.get("self") if g in STATE_MODULES else None
                rec = [seq, name, _short(d), evidence(d), None if me is None else self_state(me)]
                calls.write(json.dumps(rec, separators=(",", ":")) + "\n")
            elif want is not None and name == want[0]:
                if state["hits"] == want[1]:
                    with open(trace_dir / f"{role}.dump.pkl", "wb") as f:
                        pickle.dump({"seq": seq, "name": name, "k": want[1],
                                     "locals": {k: _plain(v) for k, v in frame.f_locals.items()},
                                     "return": _plain(arg)}, f)
                state["hits"] += 1
        except Exception as exc:  # noqa: BLE001 - a digest failure is recorded, never raised
            if calls is not None:
                calls.write(json.dumps([state["seq"], "TRACE_ERROR", repr(exc), "U", None]) + "\n")
        finally:
            state["inside"] = False

    from snn_data_lake.growth import grower as grower_mod
    from snn_data_lake.growth import neurogenesis_engine as ne

    real_observe, real_refit = grower_mod.Grower.observe, ne.NeurogenesisSelfImprove._refit

    def observe(self, features, category):
        ledger.write(json.dumps({"k": "percept", "seq": state["seq"], "cat": int(category),
                                 "x": [float(v).hex() for v in features]}) + "\n")
        return real_observe(self, features, category)

    def refit(self):
        out = real_refit(self)
        m = self._model
        ledger.write(json.dumps({
            "k": "refit", "seq": state["seq"], "ticks": self.ticks,
            "buf": _short(digest([list(self._buf_x), list(self._buf_y)])),
            "model": None if m is None else {k: digest(getattr(m, k)) for k in ("W", "b", "beta")},
            "traj_rows": len(self.trajectory),
        }) + "\n")
        flush()
        return out

    grower_mod.Grower.observe = observe
    ne.NeurogenesisSelfImprove._refit = refit
    real_exit = os._exit

    def _exit(code):
        sys.setprofile(None)
        flush()
        if calls:
            calls.close()
        ledger.close()
        real_exit(code)

    os._exit = _exit
    import snn_data_lake.instruments.replay_hydration as rh

    src = Path(os.environ["PYTHONPATH"].split(os.pathsep)[0]).resolve()
    if not Path(rh.__file__).resolve().is_relative_to(src):  # the stale-install lesson
        raise SystemExit(f"tracer: snn_data_lake imported from {rh.__file__}, not under {src}")
    if mode != "pass0":
        sys.setprofile(prof)
    try:
        rh.main(argv)
    finally:
        sys.setprofile(None)
        flush()


# ---- parent: the instrument's run_seed, for the two roles only ------------------------------------


def platform_key():
    import numpy

    key = {
        "machine": platform.machine(),
        "system": platform.platform(),
        "processor": platform.processor(),
        "python": sys.version,
        "numpy": numpy.__version__,
        "cpu_count": os.cpu_count(),
        "env": {k: os.environ.get(k) for k in (*THREAD_ENV, "MKL_CBWR", "PYTHON_GIL",
                                               "PYTHONHASHSEED")},
    }
    try:
        from threadpoolctl import threadpool_info

        key["threadpools"] = threadpool_info()
    except Exception as exc:  # noqa: BLE001
        key["threadpools"] = repr(exc)
    try:
        import torch

        key["torch"] = {
            "version": torch.__version__,
            "threads": torch.get_num_threads(),
            "interop": torch.get_num_interop_threads(),
            "capability": torch.backends.cpu.get_cpu_capability(),
            "deterministic": torch.are_deterministic_algorithms_enabled(),
            "config": torch.__config__.show(),
        }
    except Exception as exc:  # noqa: BLE001
        key["torch"] = repr(exc)
    return key


def assets_key():
    """Which perception assets the children will load (a present encoder checkpoint switches the
    wake percept from the synthetic stimulus to real frames from the second tick on)."""
    from snn_data_lake.engine.brain import _model_asset

    out = {}
    for env, rel in ASSETS:
        path = _model_asset(env, rel)
        p = Path(path) if path else None
        out[env] = {"env": os.environ.get(env), "path": path,
                    "sha": _sha(p.read_bytes()) if p and p.is_file() else None}
    return out


def run(out_dir, seed, mode, threads=None, dump=None, cr_exp=None, no_assets=False):
    import snn_data_lake.instruments.replay_hydration as rh

    out_dir = Path(out_dir).absolute()
    out_dir.mkdir(parents=True, exist_ok=True)
    src = Path(rh.__file__).resolve().parents[2]
    tree = subprocess.run(["git", "-C", str(src), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()
    status = subprocess.run(["git", "-C", str(src), "status", "--porcelain", "--", "src"],
                            capture_output=True, text=True).stdout
    if tree != EXPECTED_TREE or status:
        raise SystemExit(f"tracer: tree {tree} (dirty: {status!r}); expected clean {EXPECTED_TREE}")
    env = dict(os.environ, PYTHONPATH=str(src), PYTHONUTF8="1")
    if threads:
        env.update({k: str(threads) for k in THREAD_ENV})
    if no_assets:  # an empty override is an override: no asset (brain._model_asset)
        env.update({k: "" for k, _ in ASSETS})
    key = {"tree": tree, "src_dirty": status, "src": str(src), "mode": mode, "threads": threads,
           "dump": dump, "cr_exp": cr_exp, "no_assets": no_assets, "tracer": _sha(Path(__file__).read_bytes()), **platform_key()}
    key["child_env"] = {k: env.get(k) for k in (*THREAD_ENV, *(a for a, _ in ASSETS))}
    saved = {k: os.environ.get(k) for k, _ in ASSETS}
    os.environ.update({k: env[k] for k, _ in ASSETS if k in env})
    try:
        key["assets"] = assets_key()
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    (out_dir / "platform.json").write_text(json.dumps(key, indent=1, default=repr), encoding="utf-8")
    opts = json.dumps({"dir": str(out_dir), "mode": mode, "threads": threads, "dump": dump,
                       "cr_exp": cr_exp})
    homes = {}
    with tempfile.TemporaryDirectory(prefix="xplat-", dir=out_dir) as scratch:
        for role, parent in ROLES:
            home, nonce = rh._create_private_home(Path(scratch), prefix=f"{role}-")
            homes[role] = home, nonce
            if parent is not None:
                shutil.copytree(rh._owned_private_home(*homes[parent]), home, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns(rh._HOME_MARK))
            arm = out_dir / f"{role}.arm.json"
            arm.unlink(missing_ok=True)
            args = [sys.executable, str(Path(__file__).resolve()), "--child", opts,
                    "--proc", role, str(seed), str(home), str(arm), "r2", nonce]
            proc = subprocess.run(args, env=dict(env, NORD_HOME=str(home)),
                                  capture_output=True, text=True, timeout=7200)
            (out_dir / f"{role}.stderr.txt").write_text(proc.stderr, encoding="utf-8")
            print(f"{mode} {role}: exit {proc.returncode}, arm "
                  f"{'ok' if arm.exists() else 'MISSING'}", flush=True)


# ---- compare --------------------------------------------------------------------------------------


def _calls(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def _ledger(d, role):
    p = Path(d) / f"{role}.ledger.jsonl"
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def _arm(d, role):
    p = Path(d) / f"{role}.arm.json"
    return json.loads(p.read_text()) if p.exists() else None


def _value_diff(x, y):
    """Both records value-carrying and different (return or self-state)."""
    if x[3] == "V" == y[3] and x[2] != y[2]:
        return True
    return x[4] is not None and y[4] is not None and x[4] != y[4]


def compare_role(a_dir, b_dir, role):
    r = {}
    aa, ab = _arm(a_dir, role), _arm(b_dir, role)
    r["arm_equal"] = None if aa is None or ab is None else aa == ab
    la, lb = _ledger(a_dir, role), _ledger(b_dir, role)
    r["ledger_len"] = [len(la), len(lb)]
    first = next((i for i, (x, y) in enumerate(zip(la, lb))
                  if {k: v for k, v in x.items() if k != "seq"}
                  != {k: v for k, v in y.items() if k != "seq"}), None)
    if first is not None:
        x, y = la[first], lb[first]
        r["ledger_first"] = {"index": first, "kind": x["k"], "a": x, "b": y}
        if x["k"] == "percept" == y["k"]:
            r["ledger_first"]["features"] = [
                (j, u, v, float.fromhex(u), float.fromhex(v))
                for j, (u, v) in enumerate(zip(x["x"], y["x"])) if u != v
            ]
            r["ledger_first"].pop("a")
            r["ledger_first"].pop("b")
    cat = next((i for i, (x, y) in enumerate(zip(la, lb))
                if x["k"] == y["k"] == "percept" and x["cat"] != y["cat"]), None)
    r["first_category_flip"] = cat
    pa, pb = Path(a_dir) / f"{role}.calls.jsonl.gz", Path(b_dir) / f"{role}.calls.jsonl.gz"
    if not (pa.exists() and pb.exists()):
        return r
    # sequence view: lockstep in process order
    n, prev, seq_view, unknown, by_a, by_b = 0, [], None, None, {}, {}
    for x, y in zip(_calls(pa), _calls(pb)):
        by_a.setdefault(x[1], []).append(x)
        by_b.setdefault(y[1], []).append(y)
        if seq_view is None:
            if x[1] != y[1]:
                seq_view = {"index": n, "kind": "control flow", "a": x, "b": y,
                            "before": prev[-12:]}
            elif _value_diff(x, y):
                seq_view = {"index": n, "kind": "value", "a": x, "b": y, "before": prev[-12:]}
            elif unknown is None and x[2] != y[2] and "U" in (x[3], y[3]):
                unknown = {"index": n, "a": x, "b": y}
            prev.append(x[1])
        n += 1
    r["calls_compared"] = n
    r["sequence_view"] = seq_view
    r["first_unknown"] = unknown
    # per-name view (B MEDIUM a): k-th return per qualname; earliest differing (name, k) by a's seq
    best = None
    for name, xs in by_a.items():
        ys = by_b.get(name, [])
        for k, (x, y) in enumerate(zip(xs, ys)):
            if _value_diff(x, y):
                if best is None or x[0] < best["a"][0]:
                    best = {"name": name, "k": k, "a": x, "b": y}
                break
    r["per_name_view"] = best
    if seq_view and best:
        agree = seq_view["kind"] == "value" and seq_view["a"][1] == best["name"]
    else:
        agree = seq_view is None and best is None
    r["views_agree"] = agree
    decided = best or (seq_view if seq_view and seq_view["kind"] == "value" else None)
    if decided is not None:
        name = decided.get("name") or decided["a"][1]
        k = decided.get("k")
        if k is None:
            k = sum(1 for x in by_a[name] if x[0] < decided["a"][0])
        r["decided"] = {"name": name, "k": k, "by": "per-name" if best else "sequence"}
    else:
        r["decided"] = None
    return r


def _asset_shas(d):
    p = Path(d) / "platform.json"
    key = json.loads(p.read_text()) if p.exists() else {}
    a = key.get("assets")
    return None if a is None else {k: v.get("sha") for k, v in a.items()}


def compare_dir(a_dir, b_dir):
    """Refuses unless both dirs name their perception assets and the shas are equal (A+B C4: a
    comparison across perception tiers compares two inputs, not one input on two platforms)."""
    sa, sb = _asset_shas(a_dir), _asset_shas(b_dir)
    if sa is None or sb is None or sa != sb:
        raise SystemExit(f"REFUSED unequal or unnamed perception assets: {a_dir}={sa} {b_dir}={sb}")
    return {role: compare_role(a_dir, b_dir, role) for role, _ in ROLES}


def _bracket(report):
    for role, _ in ROLES:
        d = report[role].get("decided")
        if d:
            return f"{role}:{d['name']}:{d['k']}"
    return None


def main(argv):
    if argv[:1] == ["--child"]:
        return _child(json.loads(argv[1]), argv[2:])
    if argv[:1] == ["--compare"]:
        print(json.dumps(compare_dir(argv[1], argv[2]), indent=1))
        return None
    opt = lambda name: argv[argv.index(name) + 1] if name in argv else None  # noqa: E731
    seed = int(opt("--seed") or 15000)
    out = Path(argv[0])
    if "--all" in argv:
        run(out / "pass0-t4", seed, "pass0", threads=4)
        run(out / "pass0-t1", seed, "pass0", threads=1)
        run(out / "pass0-t4-noassets", seed, "pass0", threads=4, no_assets=True)
        run(out / "pass1", seed, "pass1", threads=4, no_assets=True)
        against = opt("--against")
        if against:
            report = compare_dir(Path(against) / "pass1", out / "pass1")
            (out / "compare-pass1.json").write_text(json.dumps(report, indent=1))
            br = _bracket(report)
            print("bracket:", br, flush=True)
            if br:
                run(out / "pass2", seed, "dump", threads=4, dump=br, no_assets=True)
        return None
    if opt("--pass0"):
        return run(out, seed, "pass0", threads=int(opt("--pass0")), cr_exp=opt("--cr-exp"),
                   no_assets="--no-assets" in argv)
    threads, na = int(opt("--threads") or 4), "--no-assets" in argv
    if opt("--dump"):
        return run(out, seed, "dump", threads=threads, dump=opt("--dump"), no_assets=na)
    return run(out, seed, "pass1", threads=threads, no_assets=na)


if __name__ == "__main__":
    main(sys.argv[1:])
