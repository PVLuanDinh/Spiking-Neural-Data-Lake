# distinct-from: gates/perf_baseline.py::_measure_state_per_unit -- S2's bytes-per-grown-unit slope on a ticked brain; this reuses its slope method on constructed pools, reader and save/restore
# distinct-from: instruments/pool_selection.py -- G1(b)'s per-candidate cost screen at 256 units; this scans size, not candidates
"""G11 / T142: what a unit and an answer cost as the engine grows (plan row G11; PREREG-G11-DRAFT.md).

An instrument, not a mechanism. It CONSTRUCTS the parts built since Phase 3 at each pool size and measures
them with S2's slope method (`gates/perf_baseline._measure_state_per_unit`): cost is regressed on size, the
SLOPE is the cost per added unit and the INTERCEPT the fixed overhead, plus a log-log exponent.

Parts, built directly (no `Brain`: `make_reservoir` is fixed at 256 units, so a brain cannot hold a
resized pool without changing brain.py):
  * reservoir: `KernelLsmPool` over `_lsm_draw` at size n, the brain's config (PD_POOL_CONFIG) and its
    recording seed. Per answer: one carried percept, and one quiet percept (zero drive, 0 active units).
  * reader: `SpikingInteractionLearner` over n inputs and LABELS labels. Per answer: `respond` on a
    stimulus with ACTIVE nonzero inputs; per taught item: `interact(stimulus, label)`.
  * save/restore: the brain's own `reservoir_carrier` / `restore_reservoir`, and the reader's
    `state_dict` / `load_state_dict`. A refused restore is REPORTED, never worked around.

Findings (each a fact about today's path, never a verdict; the instrument decides nothing):
  SUPERLINEAR  a metric whose fitted exponent exceeds EXPONENT_BAR
  DENSE        a per-answer or per-item metric, measured at a FIXED active count, whose exponent in n
               exceeds DENSE_BAR: its cost follows the units that exist, not the units that are active
  RESTORE_REFUSED  a size whose saved reservoir the restore refuses
  UNCONSTRUCTED    a size that could not be built (MemoryError or any other exception)

Bare invocation is the self-check: the planted dense path, size-refusing restore and O(N^2) cost must be
flagged, and their clean twins must not. `--sizes` runs the measurement (scratch NORD_HOME, armed
live-home guard; it never writes the live lake).
"""

import argparse
import json
import math
import os
import statistics
import sys
import tempfile
import time
import tracemalloc

SIZES = (2_560, 10_000, 100_000, 300_000, 1_000_000)
LABELS = ("a", "b", "c", "d")  # the reader's label count, L = 4, held fixed at every size
ACTIVE = 64  # nonzero inputs in the reader's stimulus, held fixed at every size
TEACH = 8  # taught items per size for the per-item memory slope
SEED = 0  # the brain seed the factory draws from (DRAFT: development seed, no seed claimed)
EXPONENT_BAR = 1.5  # SUPERLINEAR above this (halfway between linear and quadratic)
DENSE_BAR = (
    0.5  # DENSE above this, at a fixed active count (0 = follows active only, 1 = all units)
)
DENSE_METRICS = (  # each measured at a fixed active count (0 for the quiet percept, ACTIVE for the reader)
    "reservoir.quiet_percept_s",
    "reader.answer_s",
    "reader.answer_peak_bytes",
    "reader.teach_s",
    "reader.teach_bytes_per_item",
)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "fit": (
        "NOT_A_RULE",
        "An OLS line and log-log exponent over measured costs; updates no weight.",
    ),
}


def fit(points):
    """S2's slope method over [(n, y)]: OLS slope (per added unit), intercept (fixed overhead), the largest
    residual, the log-log exponent over every point with y > 0, and the exponent between the two largest
    sizes. None where fewer than two distinct sizes exist (absence is reported, never divided)."""
    pts = [(float(n), float(y)) for n, y in points if y is not None]
    if len({n for n, _ in pts}) < 2:
        return {"slope": None, "intercept": None, "exponent": None, "top_exponent": None}
    xs, ys = [n for n, _ in pts], [y for _, y in pts]
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    slope = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x in xs)
    intercept = my - slope * mx
    logs = [(math.log(x), math.log(y)) for x, y in pts if y > 0]
    exponent = None
    if len({lx for lx, _ in logs}) >= 2:
        lmx, lmy = statistics.fmean(a for a, _ in logs), statistics.fmean(b for _, b in logs)
        exponent = sum((a - lmx) * (b - lmy) for a, b in logs) / sum(
            (a - lmx) ** 2 for a, _ in logs
        )
    top = sorted(logs)[-2:]
    top_exp = (top[1][1] - top[0][1]) / (top[1][0] - top[0][0]) if len(top) == 2 else None
    return {
        "slope": slope,
        "intercept": intercept,
        "max_abs_residual": max(abs(y - (slope * x + intercept)) for x, y in pts),
        "exponent": exponent,
        "top_exponent": top_exp,
    }


def timed(op, reps):
    """The fastest of `reps` wall-clock runs of op(), in seconds (the minimum is the least ambient-bound)."""
    best = math.inf
    for _ in range(reps):
        t0 = time.perf_counter()
        op()
        best = min(best, time.perf_counter() - t0)
    return best


def retained(build):
    """(obj, bytes): what build() returns and the traced bytes it still holds once built."""
    tracemalloc.start()
    try:
        before = tracemalloc.get_traced_memory()[0]
        obj = build()
        return obj, tracemalloc.get_traced_memory()[0] - before
    finally:
        tracemalloc.stop()


def scan(sizes, make, op, reps=5):
    """[(n, seconds)]: op(make(n)) timed at each size. The reds and the real parts share this path."""
    out = []
    for n in sizes:
        state = make(n)
        out.append((n, timed(lambda s=state: op(s), reps)))
    return out


def restore_outcomes(sizes, save, restore):
    """{n: "accepted" | the refusal text}: restore(save(n)) at each size; a raise is a refusal."""
    out = {}
    for n in sizes:
        try:
            restore(save(n))
            out[n] = "accepted"
        except Exception as e:  # noqa: BLE001 - any refusal is the finding, reported verbatim
            out[n] = f"{type(e).__name__}: {e}"
    return out


def findings(metrics, dense=DENSE_METRICS, restores=None, unconstructed=None):
    """The flags over {metric: [(n, y)]}: SUPERLINEAR, DENSE, RESTORE_REFUSED, UNCONSTRUCTED."""
    out = []
    for name, points in sorted(metrics.items()):
        f = fit(points)
        if f["exponent"] is not None and f["exponent"] > EXPONENT_BAR:
            out.append(("SUPERLINEAR", name, round(f["exponent"], 3)))
        if name in dense and f["exponent"] is not None and f["exponent"] > DENSE_BAR:
            out.append(("DENSE", name, round(f["exponent"], 3)))
    for n, outcome in sorted((restores or {}).items()):
        if outcome != "accepted":
            out.append(("RESTORE_REFUSED", n, outcome))
    for n, why in sorted((unconstructed or {}).items()):
        out.append(("UNCONSTRUCTED", n, why))
    return out


# ---- the real parts ---------------------------------------------------------------------------------


def build_pool(n, seed=SEED):
    """The brain's reservoir at n units: make_reservoir's draws (config, recording seed, encoder law) at
    size n instead of 256. `make_pool` is fixed at N = 256, so this is its body with n."""
    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir import recurrent_pool as rp

    rs = reservoir_recording_seed(seed)
    config = rp.canonical("lsm", PD_POOL_CONFIG)
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rs), n, config["k"], config["w"])
    return rp.KernelLsmPool(pre, w, config, "carried", rp.w_in(rs, n), window=0)


def build_reader(n):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    return SpikingInteractionLearner(list(LABELS), n, seed=SEED)


def stimulus(n, active=ACTIVE):
    """n inputs, `active` of them 1.0 at evenly spaced indices, the rest 0.0."""
    x = [0.0] * n
    for i in range(active):
        x[i * n // active] = 1.0
    return x


def measure_size(n, reps):
    """{metric: value} at one size, or {"unconstructed": reason}. Times are seconds, memory bytes."""
    import numpy as np

    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir
    from snn_data_lake.gates.replay_gate import restore as kernel_restore
    from snn_data_lake.reservoir.recurrent_pool import fixture_percepts

    m = {}
    try:
        t0 = time.perf_counter()
        pool = build_pool(n)
        m["reservoir.build_s"] = time.perf_counter() - t0
        del pool
        pool, m["reservoir.bytes"] = retained(lambda: build_pool(n))
        reader, m["reader.bytes"] = retained(lambda: build_reader(n))
    except Exception as e:  # noqa: BLE001 - a size that cannot be built is the finding
        return {"unconstructed": f"{type(e).__name__}: {e}"}
    fx = fixture_percepts()
    phis = [pool.percept(x) for x in fx]  # carried: the pool's own activity, stated beside its cost
    m["reservoir.active"] = statistics.fmean(float(p.sum()) for p in phis)
    m["reservoir.percept_s"] = timed(lambda: pool.percept(fx[0]), reps)
    quiet = np.zeros(len(fx[0]))
    pool.reset_carriers()
    m["reservoir.quiet_active"] = float(pool.percept(quiet).sum())  # 0 is the precondition
    m["reservoir.quiet_percept_s"] = timed(lambda: pool.percept(quiet), reps)
    x = stimulus(n)
    m["reader.answer_s"] = timed(lambda: reader.respond(x), reps)
    tracemalloc.start()
    reader.respond(x)
    m["reader.answer_peak_bytes"] = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    m["reader.teach_s"] = timed(lambda: reader.interact(x, LABELS[0]), reps)

    def teach():
        for i in range(TEACH):
            reader.interact(stimulus(n, ACTIVE + i), LABELS[i % len(LABELS)])

    _, b = retained(teach)
    m["reader.teach_bytes_per_item"] = b / TEACH
    t0 = time.perf_counter()
    rec = reservoir_carrier(pool, SEED, pool.count)
    blob = json.dumps(rec)
    m["save.reservoir_s"] = time.perf_counter() - t0
    m["save.reservoir_bytes"] = len(blob)
    t0 = time.perf_counter()
    try:
        restore_reservoir(json.loads(blob), SEED)
        m["restore.reservoir"] = "accepted"
    except ValueError as e:
        m["restore.reservoir"] = f"ValueError: {e}"
    m["restore.reservoir_s"] = time.perf_counter() - t0
    # the size-neutral part a size-accepting restore would pay: the kernel carrier onto a same-size twin
    twin = build_pool(n)
    twin.reset_carriers()
    t0 = time.perf_counter()
    kernel_restore(bytes.fromhex(rec["kernel_hex"]), twin._kt)
    m["restore.kernel_s"] = time.perf_counter() - t0
    t0 = time.perf_counter()
    state = json.dumps(reader.state_dict())
    m["save.reader_s"] = time.perf_counter() - t0
    m["save.reader_bytes"] = len(state)
    fresh = build_reader(n)
    t0 = time.perf_counter()
    fresh.load_state_dict(json.loads(state))
    m["restore.reader_s"] = time.perf_counter() - t0
    return m


def run(sizes, reps):
    """Measure every size, fit every numeric metric, and list the findings. Scratch home only."""
    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="g11_cost_")
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    born = measure_size(
        256, 1
    )  # warm-up (imports, first-call costs) and the born-size restore control
    print(f"g11 born n=256 restore.reservoir={born.get('restore.reservoir')}", flush=True)
    rows, unconstructed, restores = {}, {}, {}
    for n in sizes:
        m = measure_size(n, reps)
        print(f"g11 n={n} {json.dumps(m, sort_keys=True)}", flush=True)
        if "unconstructed" in m:
            unconstructed[n] = m["unconstructed"]
            continue
        rows[n] = m
        restores[n] = m["restore.reservoir"]
    names = sorted({k for m in rows.values() for k, v in m.items() if isinstance(v, (int, float))})
    metrics = {k: [(n, rows[n][k]) for n in sorted(rows)] for k in names}
    return {
        "sizes": list(sizes),
        "labels": len(LABELS),
        "active": ACTIVE,
        "reps": reps,
        "seed": SEED,
        "born_restore": born.get("restore.reservoir"),
        "rows": {str(n): m for n, m in rows.items()},
        "fits": {k: fit(v) for k, v in metrics.items()},
        "findings": findings(metrics, restores=restores, unconstructed=unconstructed),
    }


# ---- the self-check: planted reds and their clean twins -------------------------------------------


def planted_checks():
    """[(name, expected flagged, flagged)] for the three planted defects and their clean twins."""
    sizes = (20_000, 40_000, 80_000, 160_000)

    def dense_answer(x):  # touches every unit that exists
        return sum(x[0])

    def active_answer(x):  # touches only the active units
        return sum(x[0][i] for i in x[1])

    make = lambda n: ([0.0] * n, list(range(0, n, n // ACTIVE))[:ACTIVE])  # noqa: E731
    dense = findings({"reader.answer_s": scan(sizes, make, dense_answer)})
    clean = findings({"reader.answer_s": scan(sizes, make, active_answer)})
    small = (250, 500, 1000, 2000)
    quad = findings({"planted.quadratic_s": scan(small, lambda n: n, lambda n: sum(range(n * n)))})
    linear = findings({"planted.linear_s": scan(sizes, lambda n: n, lambda n: sum(range(n)))})
    refuse = restore_outcomes(
        (256, 2_560),
        lambda n: n,
        lambda n: (_ for _ in ()).throw(ValueError("REFUSED")) if n != 256 else n,
    )
    accept = restore_outcomes((256, 2_560), lambda n: n, lambda n: n)
    flag = lambda fs, kind: any(f[0] == kind for f in fs)  # noqa: E731
    return [
        ("planted dense answer", True, flag(dense, "DENSE")),
        ("active-only answer", False, flag(clean, "DENSE")),
        ("planted O(N^2) cost", True, flag(quad, "SUPERLINEAR")),
        ("linear cost", False, flag(linear, "SUPERLINEAR")),
        (
            "planted size-refusing restore",
            True,
            flag(findings({}, restores=refuse), "RESTORE_REFUSED"),
        ),
        ("size-accepting restore", False, flag(findings({}, restores=accept), "RESTORE_REFUSED")),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--sizes", help="comma-separated pool sizes to construct and measure (e.g. 2560,10000)"
    )
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--out", help="write the JSON result here")
    a = ap.parse_args(argv)
    if not a.sizes:
        bad = 0
        for name, want, got in planted_checks():
            ok = want == got
            bad += not ok
            print(f"{'OK' if ok else 'FAIL'} {name}: flagged={got} expected={want}")
        print(f"g11_cost self-check: {6 - bad}/6")
        return 1 if bad else 0
    result = run(tuple(int(s) for s in a.sizes.split(",")), a.reps)
    for f in result["findings"]:
        print("FINDING", *f)
    if a.out:
        with open(a.out, "w", encoding="ascii") as fh:
            json.dump(result, fh, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
