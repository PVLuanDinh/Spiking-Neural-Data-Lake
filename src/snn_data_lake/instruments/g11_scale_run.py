# distinct-from: instruments/g11_cost.py -- constructs PARTS at each size; this runs a scratch BRAIN carrying a born-n reservoir through ticks, joins, saves and fresh-process restarts (and reuses g11_cost.fit/findings)
# distinct-from: instruments/g9_recut_run.py -- G9's pool-width check and fresh-process E-RET read at 256; this reads restart continuity at each size
# distinct-from: instruments/ci1_driver.py -- CI1's per-task driver and its reopen peak; this borrows only its peak_wset read
"""G11 scale run: a scratch brain whose reservoir is born at n units (SCALE-RUN-DESIGN-1216.md).

An instrument, not a mechanism. For each size n it runs a CHAIN of fresh processes on one scratch home:

  step 0 (born)     seed the scratch lake with `reservoir_carrier(make_reservoir(seed, n), seed, 0)` so the
                    brain's own `_restore_reservoir` replaces its 256 pool at construction; T ticks; J joins;
                    one night flush; close (the brain's save); the expected continuation (K percepts on a
                    deep copy of the saved pool: fired-mask crc and fingerprint per step).
  steps 1..R        construct on the same lake, read the continuation (NF_STRUCT), then T ticks, one more
                    join, night flush, close, write the next expected continuation.

Only the reservoir is at n: nothing on main reads it, so no answer cost of the brain depends on n here (the
reader's costs are g11_cost's). Joins call the pool's draw_join/apply_join: a LOWER BOUND on the brain's join
(no ledger row, feed retirement or copy-trial). The scratch lake holds no join ledger (record OR ledger).

Findings (facts, never verdicts): g11_cost's SUPERLINEAR and DENSE over the fitted metrics, plus
  NF_STRUCT   a restart that lost something: REFUSED (fresh 256 pool), CONTINUATION_DIFFERS, SAVE_FAILED
  MACHINE_LIMIT  MemoryError, the RSS cap or the wall cap (with the cause)
  CODE_LIMIT     any other exception (with its text); only this one is an engine finding

Bare invocation is the self-check (reds R1-R6 and their twins, about a minute). `--sizes` runs the measurement;
`--parent` names where scratch homes go (on the PC: the data drive). It never writes the live lake.
"""

import argparse
import copy
import json
import os
import platform
import random
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import zlib

SEED = 0  # development seed; the counted PC run passes its claimed seed with --seed
TICKS = 40  # brain.tick() calls per process
JOINS0 = 4  # joins in the born process; each restart adds one
RESTARTS = 3
K = 12  # continuation percepts
PERCEPT_SEED = 1216
SPLIT_REPS = 3
RSS_CAP = 20 * 2**30  # MACHINE_LIMIT above this (the whole process tree)
WALL_CAP = 90 * 60  # seconds per process
SCALE_DENSE = (
    "wake_tick_s",
    "fingerprint_s",
    "percept_s",
    "join_s",
    "night_flush_s",
    "construct_s",
)
PLANTS = ("none", "drop_grown", "edit_grown", "extra_tick", "memerror")

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "exponent_interval": ("NOT_A_RULE", "A bootstrap over measured costs; updates no weight."),
}


class Refused(RuntimeError):
    """R6: the run would not be on a scratch home with the live-home guard armed."""


def require_scratch():
    """R6, before any lake import: NORD_HOME set and isolated, SNDL_LIVE_HOME_GUARD armed."""
    if os.environ.get("SNDL_LIVE_HOME_GUARD") != "1":
        raise Refused("REFUSED: SNDL_LIVE_HOME_GUARD is not 1")
    if not os.environ.get("NORD_HOME"):
        raise Refused("REFUSED: NORD_HOME is unset (home() would be the live lake)")
    from snn_data_lake.substrate.home import require_isolated_home

    return require_isolated_home()


def peak_rss():
    """The OS peak of this process: peak_wset on Windows, VmHWM on Linux, else rss."""
    import psutil

    mem = psutil.Process().memory_info()
    if hasattr(mem, "peak_wset"):
        return int(mem.peak_wset)
    try:
        with open("/proc/self/status", encoding="ascii") as fh:
            for line in fh:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1]) * 1024
    except OSError:
        pass
    return int(mem.rss)


def percepts(count, seed=PERCEPT_SEED):
    from snn_data_lake.reservoir.recurrent_pool import random_percepts

    return random_percepts(seed, count)


def continuation(pool):
    """[(fired-mask crc, fingerprint)] of a deep copy of `pool` driven by K fixed percepts."""
    import numpy as np

    twin = copy.deepcopy(pool)
    out = []
    for x in percepts(K):
        twin.percept(x)
        out.append([zlib.crc32(np.packbits(twin._s).tobytes()), int(twin.fingerprint())])
    return out


def _dir_bytes(path):
    return sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(path) for f in fs)


def _threads():
    """What the worker actually runs with (BLAS per library, torch intra-op)."""
    out = {}
    try:
        from threadpoolctl import threadpool_info

        out["blas"] = sorted(
            {(i.get("internal_api"), i.get("num_threads")) for i in threadpool_info()}
        )
    except Exception as e:  # noqa: BLE001 - a pin that cannot be read is stated, never guessed
        out["blas"] = f"unread: {type(e).__name__}"
    try:
        import torch

        out["torch"] = torch.get_num_threads()
    except Exception as e:  # noqa: BLE001
        out["torch"] = f"unread: {type(e).__name__}"
    return out


THREAD_ENV = {"OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}


def _timed(op):
    t0 = time.perf_counter()
    value = op()
    return value, time.perf_counter() - t0


def plant_record(plant):
    """R1/R2: corrupt the saved reservoir record through the lake's own load/save (never a file edit)."""
    from snn_data_lake.engine.brain import RESERVOIR_STATE
    from snn_data_lake.substrate.home import load_state, save_state

    rec = load_state(RESERVOIR_STATE)
    if "grown" in rec:  # 2026-12-15 form (main before the PR 89 batch): the whole grown structure
        if plant == "drop_grown":
            rec.pop("grown")
        elif "w" in rec["grown"]:
            rec["grown"]["w"][0] = float(rec["grown"]["w"][0]) + 0.5
        else:
            rec["grown"]["joins"][0]["seed"] = int(rec["grown"]["joins"][0]["seed"]) + 1
    elif plant == "drop_grown":  # v3 form (PR 79/89): the record's own join rows, top level
        rec.pop("joins")
    else:
        rec["joins"][0]["seed"] = int(rec["joins"][0]["seed"]) + 1
    save_state(RESERVOIR_STATE, rec)


def worker(n, step, base, seed, ticks, joins, plant):
    """One process of a size's chain. Returns its JSON-able result (also written by main)."""
    require_scratch()
    if plant == "memerror":
        raise MemoryError("planted (R5)")
    from snn_data_lake.engine.brain import (
        RESERVOIR_STATE,
        make_brain,
        make_reservoir,
        reservoir_carrier,
    )
    from snn_data_lake.reservoir.recurrent_pool import N_IN, _blas_threads
    from snn_data_lake.substrate.home import load_state, save_state

    _limit = _blas_threads(1)  # held for the process (BLAS pinned to 1)
    home = os.environ["NORD_HOME"]
    r = {"n": n, "step": step, "plant": plant, "seed": seed}
    if step == 0:
        _, r["seed_s"] = _timed(
            lambda: save_state(RESERVOIR_STATE, reservoir_carrier(make_reservoir(seed, n), seed, 0))
        )
    elif plant in ("drop_grown", "edit_grown"):
        plant_record(plant)
    r["lake_bytes_before"] = _dir_bytes(home)
    # step 0 restores an unjoined record; steps 1.. restore J0 + step - 1 joins: kept apart (fixed J per metric)
    brain, dt = _timed(lambda: make_brain(seed=seed, persist=True, device="cpu"))
    r["construct0_s" if step == 0 else "construct_s"] = dt
    r["threads"] = _threads()
    pool = brain.reservoir
    r.update(
        restore_note=brain._reservoir_restore_note,
        restored_n=pool.n,
        restored_joins=len(pool.joins),
    )
    if step > 0:  # the never-forget (structure) read
        with open(os.path.join(base, f"expect{step - 1}.json"), encoding="ascii") as fh:
            want = json.load(fh)
        if (
            plant == "extra_tick"
        ):  # R3: ticks until one wake percept drives the restored pool, then the read
            start = brain._reservoir_ticks
            for _ in range(
                200
            ):  # the clock may open asleep (seed 0 does); sleep ticks take no percept
                brain.tick()
                if brain._reservoir_ticks > start:
                    break
        if brain._reservoir_restore_note is not None or pool.n != want["n"]:
            r["nf"] = "REFUSED"
        elif len(pool.joins) != want["joins"] or continuation(pool) != want["seq"]:
            r["nf"] = "CONTINUATION_DIFFERS"
        else:
            r["nf"] = "PASS"
    r["rss_after_construct"] = peak_rss()
    kinds, wake, sleep, entries = [], [], [], []
    for i in range(ticks):
        kind, dt = _timed(brain.tick)
        if kind != "awake" and kinds and kinds[-1] == "awake":
            entries.append(i)
            r.setdefault("enter_sleep_tick_s", dt)
        elif kind == "awake":
            wake.append(dt)
        else:
            sleep.append(dt)
        kinds.append(kind)
    r.update(wake_count=len(wake), sleep_count=ticks - len(wake), sleep_entries=entries)
    if wake:
        q = statistics.quantiles(wake, n=10) if len(wake) > 1 else [wake[0]] * 9
        r.update(wake_tick_s=statistics.median(wake), wake_tick_p10=q[0], wake_tick_p90=q[-1])
    if sleep:
        r["sleep_tick_s"] = statistics.median(sleep)
    xs = percepts(SPLIT_REPS, seed=PERCEPT_SEED + 1)
    r["percept_s"] = statistics.median(_timed(lambda x=x: pool.percept(x))[1] for x in xs)
    r["fingerprint_s"] = statistics.median(_timed(pool.fingerprint)[1] for _ in xs)
    if "wake_tick_s" in r:
        r["other_s"] = r["wake_tick_s"] - r["percept_s"] - r["fingerprint_s"]
    draws, applies = [], []
    for j in range(joins):
        row, d = _timed(
            lambda j=j: pool.draw_join(
                1 if j % 2 == 0 else -1, 10_000 * step + j, [0.0] * N_IN, coin=True
            )
        )
        _, a = _timed(lambda row=row: pool.apply_join(row))
        draws.append(d)
        applies.append(a)
    if joins:
        r.update(
            draw_s=draws,
            apply_s=applies,
            draw_med_s=statistics.median(draws),
            apply_med_s=statistics.median(applies),
            join_s=statistics.median(d + a for d, a in zip(draws, applies, strict=True)),
        )
        _, r["join_fp_s"] = _timed(pool.fingerprint)
    # the night flush (brain.py:4111's call) writes the changed record; one more wake percept through the
    # brain's own path then changes it again, so close()'s flush is a real write too (an unchanged record is
    # skipped by the lake: home.py save_named_state), and save_s times the save it names
    _, r["night_flush_s"] = _timed(brain._flush_reservoir)
    rec = reservoir_carrier(pool, seed, brain._reservoir_ticks)
    r["night_flush_bytes"] = len(json.dumps(rec, sort_keys=True))
    brain._drive_reservoir(percepts(1, seed=PERCEPT_SEED + 2)[0])
    live_fp = pool.fingerprint()
    r["save_bytes"] = len(
        json.dumps(reservoir_carrier(pool, seed, brain._reservoir_ticks), sort_keys=True)
    )
    before = _dir_bytes(home)
    _, r["save_s"] = _timed(brain.close)
    r["save_written"] = _dir_bytes(home) > before
    saved = load_state(RESERVOIR_STATE)
    r["save_failed"] = bool(
        brain._reservoir_flush_failed or saved is None or saved.get("fingerprint") != live_fp
    )
    r["lake_bytes_after"] = _dir_bytes(home)
    r["rss_before_twin"] = peak_rss()
    expect = {"n": pool.n, "joins": len(pool.joins), "seq": continuation(pool)}
    with open(os.path.join(base, f"expect{step}.json"), "w", encoding="ascii") as fh:
        json.dump(expect, fh)
    r["rss_peak"] = peak_rss()
    return r


def spawn(n, step, base, seed, ticks, joins, plant, rss_cap=RSS_CAP, wall_cap=WALL_CAP):
    """Run one worker in a fresh process; enforce the caps over its whole tree. Returns its result, or
    {"limit": MACHINE|CODE, "why": text}."""
    import psutil

    out = os.path.join(base, f"step{step}.json")
    env = dict(
        os.environ,
        **THREAD_ENV,
        NORD_HOME=os.path.join(base, "home"),
        SNDL_LIVE_HOME_GUARD="1",
        MUJOCO_GL="disable",
    )
    cmd = [
        sys.executable,
        "-m",
        "snn_data_lake.instruments.g11_scale_run",
        "--worker",
        f"--n={n}",
        f"--step={step}",
        f"--base={base}",
        f"--seed={seed}",
        f"--ticks={ticks}",
        f"--joins={joins}",
        f"--plant={plant}",
        f"--out={out}",
    ]
    proc = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    t0, why = time.monotonic(), None
    try:
        root = psutil.Process(proc.pid)
    except psutil.Error:  # the child already exited (e.g. an import error): read its out file below
        root = None
    log = []
    import threading

    reader = threading.Thread(target=lambda: log.extend(proc.stdout), daemon=True)
    reader.start()
    while root is not None and proc.poll() is None:
        try:
            tree = [root, *root.children(recursive=True)]
            rss = sum(p.memory_info().rss for p in tree if p.is_running())
        except psutil.Error:
            rss = 0
        if rss > rss_cap:
            why = f"MACHINE: RSS {rss} above cap {rss_cap}"
        elif time.monotonic() - t0 > wall_cap:
            why = f"MACHINE: wall above cap {wall_cap} s"
        if why:
            try:
                tree = [root, *root.children(recursive=True)]
            except psutil.Error:
                tree = [root]
            for p in reversed(tree):
                try:
                    p.kill()
                except psutil.Error:
                    pass
            break
        time.sleep(0.5)
    proc.wait()
    reader.join(timeout=5)
    if why:
        return {"limit": "MACHINE", "why": why}
    if os.path.exists(out):
        with open(out, encoding="ascii") as fh:
            return json.load(fh)
    tail = b"".join(log[-20:]).decode("ascii", "replace")
    kind = "MACHINE" if "MemoryError" in tail else "CODE"
    return {
        "limit": kind,
        "why": tail.strip().splitlines()[-1] if tail.strip() else f"rc={proc.returncode}",
    }


def chain(n, parent, seed, ticks=TICKS, joins0=JOINS0, restarts=RESTARTS, plants=None, keep=False):
    """One size: step 0 then `restarts` fresh processes on one scratch home. plants: {step: plant}."""
    from snn_data_lake.substrate.home import assert_not_live_home

    base = tempfile.mkdtemp(prefix=f"g11_scale_{n}_", dir=parent)
    assert_not_live_home(base)
    os.makedirs(os.path.join(base, "home"))
    steps = []
    try:
        for step in range(restarts + 1):
            plant = (plants or {}).get(step, "none")
            r = spawn(n, step, base, seed, ticks, joins0 if step == 0 else 1, plant)
            steps.append(r)
            print(f"g11_scale n={n} step={step} {json.dumps(r, sort_keys=True)}", flush=True)
            if "limit" in r or r.get("nf") == "REFUSED":  # the lake now holds a fresh 256 pool
                break
    finally:
        if not keep:
            shutil.rmtree(base, ignore_errors=True)
    return steps


def exponent_interval(points_by_n, draws=200, rng_seed=0):
    """(2.5%, 97.5%) of the whole-span exponent, resampling each size's process values."""
    from snn_data_lake.instruments.g11_cost import fit

    rng = random.Random(rng_seed)
    sizes = sorted(points_by_n)
    if len(sizes) < 2:
        return None
    exps = []
    for _ in range(draws):
        pts = [
            (n, statistics.median(rng.choices(points_by_n[n], k=len(points_by_n[n]))))
            for n in sizes
        ]
        e = fit(pts)["exponent"]
        if e is not None:
            exps.append(e)
    if not exps:
        return None
    exps.sort()
    return [exps[int(0.025 * (len(exps) - 1))], exps[int(0.975 * (len(exps) - 1))]]


def read(chains, dense=SCALE_DENSE):
    """Fits, intervals, findings and report-only extrapolations over {n: [step results]}."""
    from snn_data_lake.instruments.g11_cost import findings, fit

    out_findings, metrics, by_n = [], {}, {}
    for n, steps in sorted(chains.items()):
        for r in steps:
            if "limit" in r:
                out_findings.append((f"{r['limit']}_LIMIT", n, r["why"]))
                continue
            if r.get("nf") not in (None, "PASS"):
                out_findings.append(("NF_STRUCT", n, f"step {r['step']}: {r['nf']}"))
            if r.get("save_failed"):
                out_findings.append(("NF_STRUCT", n, f"step {r['step']}: SAVE_FAILED"))
            if r.get("nf") not in (None, "PASS") or r.get("save_failed"):
                continue  # a step that lost its pool (e.g. a fresh 256 after a refusal) is not size n's cost
            for k, v in r.items():
                if (
                    isinstance(v, (int, float))
                    and not isinstance(v, bool)
                    and k not in ("n", "step", "seed")
                ):
                    by_n.setdefault(k, {}).setdefault(n, []).append(float(v))
    for k, per in by_n.items():
        metrics[k] = [(n, statistics.median(v)) for n, v in sorted(per.items())]
    fits = {k: fit(v) for k, v in metrics.items()}
    for k in fits:
        fits[k]["interval"] = exponent_interval(by_n[k])
        pts = metrics[k]
        if (
            len(pts) >= 3
        ):  # the quadratic term on n / 1e6 (raw n squared conditions badly), reported
            import numpy as np

            xs = [p[0] / 1e6 for p in pts]
            fits[k]["quadratic_per_1e6_sq"] = float(np.polyfit(xs, [p[1] for p in pts], 2)[0])
    extrap = {}
    for k in ("wake_tick_s", "join_s", "rss_peak", "night_flush_bytes", "construct_s"):
        f = fits.get(k)
        if f and f["slope"] is not None:
            top_n, top_y = metrics[k][-1]
            b = f["exponent"]
            extrap[k] = {
                "linear": {str(int(m)): f["intercept"] + f["slope"] * m for m in (1e7, 1e9)},
                "power": None
                if b is None or top_y <= 0
                else {str(int(m)): top_y * (m / top_n) ** b for m in (1e7, 1e9)},
            }
    return {
        "fits": fits,
        "findings": out_findings + [tuple(f) for f in findings(metrics, dense=dense)],
        "EXTRAPOLATION (report-only)": extrap,
    }


def pins():
    import numpy as np
    import psutil

    try:
        sha = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=False,
            cwd=os.path.dirname(os.path.abspath(__file__)),
        ).stdout.strip()
    except OSError:
        sha = None
    return {
        "tree": sha,
        "host": platform.node(),
        "cpu": platform.processor() or platform.machine(),
        "cores": os.cpu_count(),
        "ram": psutil.virtual_memory().total,
        "os": platform.platform(),
        "python": sys.version,
        "numpy": np.__version__,
        "thread_env": THREAD_ENV,  # what each worker actually ran with is in its own "threads"
        "device": "cpu",
    }


def run(sizes, parent=None, seed=SEED, ticks=TICKS, joins0=JOINS0, restarts=RESTARTS):
    if not (parent is None or os.path.isdir(parent)):
        raise Refused(f"REFUSED: --parent {parent!r} is not a directory")
    chains = {}
    warm = chain(256, parent, seed, ticks=2, joins0=0, restarts=0)  # first-call costs; not fitted
    for n in sizes:
        chains[n] = chain(n, parent, seed, ticks, joins0, restarts)
    return {
        "pins": pins(),
        "sizes": list(sizes),
        "seed": seed,
        "ticks": ticks,
        "joins0": joins0,
        "restarts": restarts,
        "warm": warm,
        "chains": {str(n): v for n, v in chains.items()},
        **read(chains),
    }


# ---- the self-check: reds R1-R6 and their twins --------------------------------------------------------

RED_N = 2560


def red_chain(plant):
    """Steps 0 and 1 at RED_N with `plant` on step 1 (the read): the step-1 nf outcome."""
    steps = chain(RED_N, None, SEED, ticks=2, joins0=1, restarts=1, plants={1: plant})
    return steps[-1].get("nf", steps[-1].get("limit"))


def red_dense(dense):
    """R4: a per-tick op through read()'s fit/findings; True if DENSE is flagged."""
    from snn_data_lake.instruments.g11_cost import scan

    def make(n):
        return [0.0] * n, list(range(0, n, n // 64))[:64]

    op = (lambda s: sum(s[0])) if dense else (lambda s: sum(s[0][i] for i in s[1]))
    pts = scan((10_000, 100_000, 1_000_000), make, op, 15)
    chains = {n: [{"step": 0, "wake_tick_s": y}] for n, y in pts}
    return any(f[0] == "DENSE" and f[1] == "wake_tick_s" for f in read(chains)["findings"])


def red_cap():
    """R5b: the parent's RSS cap kills the worker's whole tree. (limit, processes of it still alive)."""
    import psutil

    base = tempfile.mkdtemp(prefix="g11_scale_cap_")
    try:
        os.makedirs(os.path.join(base, "home"))
        r = spawn(RED_N, 0, base, SEED, 1, 0, "none", rss_cap=1)
        time.sleep(0.5)
        left = 0
        for p in psutil.process_iter(["cmdline"]):
            try:
                left += any(base in str(a) for a in (p.info["cmdline"] or []))
            except psutil.Error:
                pass
        return r.get("limit"), left
    finally:
        shutil.rmtree(base, ignore_errors=True)


def red_worker_unguarded():
    """R6 on the run path: a worker started without NORD_HOME and the guard exits nonzero and writes nothing."""
    base = tempfile.mkdtemp(prefix="g11_scale_r6_")
    out = os.path.join(base, "step0.json")
    try:
        env = {
            k: v for k, v in os.environ.items() if k not in ("NORD_HOME", "SNDL_LIVE_HOME_GUARD")
        }
        cmd = [
            sys.executable,
            "-m",
            "snn_data_lake.instruments.g11_scale_run",
            "--worker",
            f"--n={RED_N}",
            "--step=0",
            f"--base={base}",
            f"--out={out}",
        ]
        rc = subprocess.run(cmd, env=env, capture_output=True, check=False).returncode
        return "refused" if rc != 0 and not os.path.exists(out) else "runs"
    finally:
        shutil.rmtree(base, ignore_errors=True)


def red_guard(env):
    saved = {k: os.environ.get(k) for k in ("NORD_HOME", "SNDL_LIVE_HOME_GUARD")}
    try:
        for k, v in env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        require_scratch()
        return "runs"
    except Refused:
        return "refused"
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def planted_checks():
    """[(name, expected, got)]."""
    scratch = tempfile.mkdtemp(prefix="g11_scale_guard_")
    try:
        r5 = chain(RED_N, None, SEED, ticks=1, joins0=0, restarts=0, plants={0: "memerror"})[-1]
        return [
            ("R1 grown key removed -> REFUSED", "REFUSED", red_chain("drop_grown")),
            ("R2 one grown value changed -> REFUSED", "REFUSED", red_chain("edit_grown")),
            (
                "R3 extra tick before the read -> CONTINUATION_DIFFERS",
                "CONTINUATION_DIFFERS",
                red_chain("extra_tick"),
            ),
            ("R1-R3 twin, untouched -> PASS", "PASS", red_chain("none")),
            ("R4 per-tick op over all n -> DENSE", True, red_dense(True)),
            ("R4 twin, 64 active only -> not flagged", False, red_dense(False)),
            ("R5 planted MemoryError -> MACHINE", "MACHINE", r5.get("limit")),
            ("R5b RSS cap -> MACHINE, no process of the tree left", ("MACHINE", 0), red_cap()),
            (
                "R6 worker started unguarded -> refused, nothing written",
                "refused",
                red_worker_unguarded(),
            ),
            (
                "R6 NORD_HOME unset -> refused",
                "refused",
                red_guard({"NORD_HOME": None, "SNDL_LIVE_HOME_GUARD": "1"}),
            ),
            (
                "R6 guard unset -> refused",
                "refused",
                red_guard({"NORD_HOME": scratch, "SNDL_LIVE_HOME_GUARD": None}),
            ),
            (
                "R6 twin, scratch + guard -> runs",
                "runs",
                red_guard({"NORD_HOME": scratch, "SNDL_LIVE_HOME_GUARD": "1"}),
            ),
        ]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sizes", help="comma-separated born sizes (e.g. 2560,10000,100000)")
    ap.add_argument("--parent", help="directory for the scratch homes (PC: the data drive)")
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--ticks", type=int, default=TICKS)
    ap.add_argument("--joins", type=int, default=JOINS0)
    ap.add_argument("--restarts", type=int, default=RESTARTS)
    ap.add_argument("--out", help="write the JSON result here")
    ap.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    ap.add_argument("--n", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--step", type=int, help=argparse.SUPPRESS)
    ap.add_argument("--base", help=argparse.SUPPRESS)
    ap.add_argument("--plant", default="none", choices=PLANTS, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.worker:
        r = worker(a.n, a.step, a.base, a.seed, a.ticks, a.joins, a.plant)
        with open(a.out, "w", encoding="ascii") as fh:
            json.dump(r, fh, sort_keys=True)
        return 0
    if not a.sizes:
        bad, checks = 0, planted_checks()
        for name, want, got in checks:
            ok = want == got
            bad += not ok
            print(f"{'OK' if ok else 'FAIL'} {name}: got={got} expected={want}")
        print(f"g11_scale_run self-check: {len(checks) - bad}/{len(checks)}")
        return 1 if bad else 0
    result = run(
        tuple(int(s) for s in a.sizes.split(",")), a.parent, a.seed, a.ticks, a.joins, a.restarts
    )
    for f in result["findings"]:
        print("FINDING", *f)
    if a.out:
        with open(a.out, "w", encoding="ascii") as fh:
            json.dump(result, fh, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
