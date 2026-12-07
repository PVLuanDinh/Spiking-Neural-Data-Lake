"""R2 seed 15000 cross-platform divergence trace (design REFIT-XPLAT-TRACE-DESIGN-1207.md).

Runs the two K1g processes the divergence sits in, `pre_K1g0` (session 1 to its night, closed) and
`pre_K1g` (session 2 on a copy of that home, killed in the night's `_flush_growth`), EXACTLY as the
instrument runs them (same child entry `replay_hydration.main(["--proc", ...])`, same env keys,
same home copy), with one addition in each child: a profile hook that records, for every RETURN of
a Python function defined under `snn_data_lake`, in call order: (process, seq, qualified name,
digest of the returned value). Values are read, never written. A per-process ledger also records
every percept handed to the grower (exact float bits) and every refit's model digest.

Digest: numpy arrays and torch tensors -> sha256 over (dtype, shape, raw bytes), first 16 hex;
Python floats -> float.hex; int/str/bool/None -> repr; list/tuple/dict -> recursive (over 4,096
leaves -> "seq:<type>:<len>:<sha of reprs of float.hex>"); any other object -> "obj:<type name>".

  PYTHONPATH=<tree>/src python refit_xplat_trace.py OUT [--seed 15000]
  python refit_xplat_trace.py --compare CLOUD_OUT MACHINE_OUT

OUT gets: platform.json, <role>.calls.jsonl.gz, <role>.ledger.jsonl, <role>.arm.json (the arm's own
record, for the non-perturbation check), <role>.stderr.txt.
"""

import gzip
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROLES = (("pre_K1g0", None), ("pre_K1g", "pre_K1g0"))
EXPECTED_TREE = "a92ccd420ec71b9964fd54dfb4a791ee1b42b379"
LEAF_CAP = 4096


# ---- digest -------------------------------------------------------------------------------------


def _sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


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
        if len(v) > budget[0]:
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


def _short(d):
    return d if isinstance(d, str) and len(d) < 120 else _sha(json.dumps(d, sort_keys=True).encode())


# ---- child: hooks + the instrument's own --proc entry --------------------------------------------


def _child(argv, trace_dir):
    role = argv[1]
    trace_dir = Path(trace_dir)
    calls = gzip.open(trace_dir / f"{role}.calls.jsonl.gz", "wt", encoding="utf-8")
    ledger = open(trace_dir / f"{role}.ledger.jsonl", "w", encoding="utf-8")  # noqa: SIM115
    state = {"seq": 0, "inside": False}
    me = Path(__file__).resolve()

    def flush():
        ledger.flush()
        calls.flush()

    def prof(frame, event, arg):
        if event != "return" or state["inside"]:
            return
        g = frame.f_globals.get("__name__", "")
        if not g.startswith("snn_data_lake"):
            return
        state["inside"] = True
        try:
            code = frame.f_code
            rec = [state["seq"], f"{g}.{code.co_qualname}", _short(digest(arg))]
            state["seq"] += 1
            calls.write(json.dumps(rec, separators=(",", ":")) + "\n")
        except Exception as exc:  # noqa: BLE001 - a digest failure is recorded, never raised
            calls.write(json.dumps([state["seq"], "TRACE_ERROR", repr(exc)]) + "\n")
        finally:
            state["inside"] = False

    # the ledger: percepts into the grower, and each refit's model, at the source
    from snn_data_lake.growth import grower as grower_mod
    from snn_data_lake.growth import neurogenesis_engine as ne

    real_observe, real_refit = grower_mod.Grower.observe, ne.NeurogenesisSelfImprove._refit

    def observe(self, features, category):
        ledger.write(
            json.dumps(
                {
                    "k": "percept",
                    "seq": state["seq"],
                    "cat": int(category),
                    "x": [float(v).hex() for v in features],
                }
            )
            + "\n"
        )
        return real_observe(self, features, category)

    def refit(self):
        out = real_refit(self)
        m = self._model
        ledger.write(
            json.dumps(
                {
                    "k": "refit",
                    "seq": state["seq"],
                    "ticks": self.ticks,
                    "buf": _short(digest([list(self._buf_x), list(self._buf_y)])),
                    "model": None
                    if m is None
                    else {k: digest(getattr(m, k)) for k in ("W", "b", "beta")},
                    "traj_rows": len(self.trajectory),
                }
            )
            + "\n"
        )
        flush()
        return out

    grower_mod.Grower.observe = observe
    ne.NeurogenesisSelfImprove._refit = refit
    real_exit = os._exit

    def _exit(code):
        sys.setprofile(None)
        flush()
        calls.close()
        ledger.close()
        real_exit(code)

    os._exit = _exit
    import snn_data_lake.instruments.replay_hydration as rh

    src = Path(os.environ["PYTHONPATH"].split(os.pathsep)[0]).resolve()
    if not Path(rh.__file__).resolve().is_relative_to(src):  # the stale-install lesson
        raise SystemExit(f"tracer: snn_data_lake imported from {rh.__file__}, not under {src}")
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
        "env": {k: os.environ.get(k) for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS",
                "OPENBLAS_NUM_THREADS", "MKL_CBWR", "PYTHON_GIL", "PYTHONHASHSEED")},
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


def run(out_dir, seed):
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
    key = {"tree": tree, "src_dirty": status, "src": str(src), "tracer": _sha(
        Path(__file__).read_bytes()), **platform_key()}
    (out_dir / "platform.json").write_text(json.dumps(key, indent=1, default=repr), encoding="utf-8")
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
            args = [sys.executable, str(Path(__file__).resolve()), "--child", str(out_dir),
                    "--proc", role, str(seed), str(home), str(arm), "r2", nonce]
            proc = subprocess.run(args, env=dict(os.environ, NORD_HOME=str(home),
                                  PYTHONPATH=str(src), PYTHONUTF8="1"),
                                  capture_output=True, text=True, timeout=7200)
            (out_dir / f"{role}.stderr.txt").write_text(proc.stderr, encoding="utf-8")
            print(f"{role}: exit {proc.returncode}, arm {'ok' if arm.exists() else 'MISSING'}",
                  flush=True)


# ---- compare --------------------------------------------------------------------------------------


def _calls(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def compare(a_dir, b_dir):
    a_dir, b_dir = Path(a_dir), Path(b_dir)
    report = {}
    for role, _ in ROLES:
        r = {}
        la = [json.loads(x) for x in (a_dir / f"{role}.ledger.jsonl").read_text().splitlines()]
        lb = [json.loads(x) for x in (b_dir / f"{role}.ledger.jsonl").read_text().splitlines()]
        r["ledger_len"] = [len(la), len(lb)]
        first = next((i for i, (x, y) in enumerate(zip(la, lb)) if x != y), None)
        if first is not None:
            x, y = la[first], lb[first]
            r["ledger_first"] = {"index": first, "kind": x["k"], "a": x, "b": y}
            if x["k"] == "percept" == y["k"]:
                r["ledger_first"]["features"] = [
                    (j, u, v, float.fromhex(u), float.fromhex(v))
                    for j, (u, v) in enumerate(zip(x["x"], y["x"])) if u != v
                ]
        ca, cb = _calls(a_dir / f"{role}.calls.jsonl.gz"), _calls(b_dir / f"{role}.calls.jsonl.gz")
        n, prev = 0, []
        for x, y in zip(ca, cb):
            if x != y:
                r["calls_first"] = {"index": n, "a": x, "b": y,
                                    "same_function": x[1] == y[1], "before": prev[-12:]}
                break
            prev.append(x[1])
            n += 1
        r["calls_compared"] = n
        report[role] = r
    return report


def main(argv):
    if argv[:1] == ["--child"]:
        return _child(argv[2:], argv[1])
    if argv[:1] == ["--compare"]:
        print(json.dumps(compare(argv[1], argv[2]), indent=1))
        return None
    seed = int(argv[argv.index("--seed") + 1]) if "--seed" in argv else 15000
    return run(argv[0], seed)


if __name__ == "__main__":
    main(sys.argv[1:])
