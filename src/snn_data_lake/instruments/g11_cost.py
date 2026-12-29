# distinct-from: gates/perf_baseline.py::_measure_state_per_unit -- S2's bytes-per-grown-unit slope on a ticked brain; this reuses its slope method on constructed pools, reader and save/restore
# distinct-from: instruments/pool_selection.py -- G1(b)'s per-candidate cost screen at 256 units; this scans size, not candidates
"""G11 / T142: what a unit and an answer cost as the engine grows (plan row G11; PREREG-G11-DRAFT.md).

An instrument, not a mechanism. It CONSTRUCTS the parts built since Phase 3 at each pool size and measures
them with S2's slope method (`gates/perf_baseline._measure_state_per_unit`): cost is regressed on size, the
SLOPE is the cost per added unit and the INTERCEPT the fixed overhead, plus a log-log exponent.

Parts, built directly (no `Brain`):
  * reservoir: `make_reservoir(seed, n)`, the brain's own pool born at n units (until 2026-12-14 the
    factory was fixed at 256 and this instrument rebuilt its body at n). Per answer: one carried
    percept, and one quiet percept (zero drive, 0 active units). Per added unit: one join
    (`draw_join`, the dry `apply_join`, `apply_join`: the join path T117a binds into growth).
  * reader: `SpikingInteractionLearner` over n inputs and LABELS labels. Per answer: `respond` on a
    stimulus with ACTIVE nonzero inputs; per taught item: `interact(stimulus, label)`.
  * save/restore: the brain's own `reservoir_carrier` / `restore_reservoir`, and the reader's
    `state_dict` / `load_state_dict`. A refused restore is REPORTED, never worked around.

Findings (each a fact about today's path, never a verdict; the instrument decides nothing):
  SUPERLINEAR  a metric whose exponent (the larger of the whole-span and top-pair one) exceeds EXPONENT_BAR
  DENSE        a per-answer, per-item or per-join metric, measured at a FIXED active count, whose exponent
               in n exceeds DENSE_BAR: its cost follows the units that exist, not the units that are active
  RESTORE_REFUSED  a size whose saved reservoir the restore refuses
  UNCONSTRUCTED    a size that could not be built (MemoryError or any other exception)

Bare invocation is the self-check: the planted dense path, dense reader (inside `measure_size`),
size-refusing restore and O(N^2) cost must be flagged, and their clean twins must not. `--sizes` runs the measurement (scratch NORD_HOME, armed
live-home guard; it never writes the live lake).
"""

import argparse
import json
import math
import os
import shutil
import statistics
import sys
import tempfile
import time
import tracemalloc

LABELS = ("a", "b", "c", "d")  # the reader's label count, L = 4, held fixed at every size
ACTIVE = 64  # nonzero inputs in the reader's stimulus, held fixed at every size
TEACH = 8  # taught items per size for the per-item memory slope
SEED = 0  # the brain seed the factory draws from (DRAFT: development seed, no seed claimed)
EXPONENT_BAR = 1.5  # SUPERLINEAR above this (halfway between linear and quadratic)
DENSE_BAR = 0.5  # DENSE above this, at a fixed active count (0 = active only, 1 = all units)
DENSE_METRICS = (  # each at a fixed count: 0 active (quiet percept), ACTIVE (reader), 1 added unit (join)
    "reservoir.quiet_percept_s",
    "reservoir.join_s",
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


def worst_exponent(f):
    """The larger of the whole-span and the top-pair exponent (a late turn upward is not averaged away)."""
    exps = [e for e in (f["exponent"], f["top_exponent"]) if e is not None]
    return max(exps) if exps else None


def findings(metrics, dense=DENSE_METRICS, restores=None, unconstructed=None):
    """The flags over {metric: [(n, y)]}: SUPERLINEAR, DENSE, RESTORE_REFUSED, UNCONSTRUCTED. The
    exponent flagged is worst_exponent: the larger of the whole-span and the top-pair one."""
    out = []
    for name, points in sorted(metrics.items()):
        b = worst_exponent(fit(points))
        if b is not None and b > EXPONENT_BAR:
            out.append(("SUPERLINEAR", name, round(b, 3)))
        if name in dense and b is not None and b > DENSE_BAR:
            out.append(("DENSE", name, round(b, 3)))
    for n, outcome in sorted((restores or {}).items()):
        if outcome != "accepted":
            out.append(("RESTORE_REFUSED", n, outcome))
    for n, why in sorted((unconstructed or {}).items()):
        out.append(("UNCONSTRUCTED", n, why))
    return out


# ---- the real parts ---------------------------------------------------------------------------------


def build_pool(n, seed=SEED):
    """The brain's reservoir born at n units: `make_reservoir(seed, n)` itself."""
    from snn_data_lake.engine.brain import make_reservoir

    return make_reservoir(seed, n)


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
    from snn_data_lake.reservoir.recurrent_pool import N_IN, fixture_percepts

    m = {}
    try:
        m["reservoir.build_s"] = timed(lambda: build_pool(n), reps)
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
    m["save.reservoir_s"] = timed(
        lambda: json.dumps(reservoir_carrier(pool, SEED, pool.count)), reps
    )
    rec = reservoir_carrier(pool, SEED, pool.count)
    blob = json.dumps(rec)
    m["save.reservoir_bytes"] = len(blob)
    # the real restore goes through restore_outcomes, as the planted red does: any raise is the refusal
    m["restore.reservoir"] = restore_outcomes(
        (n,), lambda _: json.loads(blob), lambda r: restore_reservoir(r, SEED)
    )[n]
    if m["restore.reservoir"] == "accepted":  # a refusal's time-to-raise stays out of the fits
        m["restore.reservoir_s"] = timed(lambda: restore_reservoir(json.loads(blob), SEED), reps)
    # the size-neutral part a size-accepting restore would pay: the kernel carrier onto a same-size twin
    twin = build_pool(n)
    twin.reset_carriers()
    kernel = bytes.fromhex(rec["kernel_hex"])
    m["restore.kernel_s"] = timed(lambda: kernel_restore(kernel, twin._kt), reps)
    m["save.reader_s"] = timed(lambda: json.dumps(reader.state_dict()), reps)
    state = json.dumps(reader.state_dict())
    m["save.reader_bytes"] = len(state)
    fresh = build_reader(n)
    m["restore.reader_s"] = timed(lambda: fresh.load_state_dict(json.loads(state)), reps)
    # one added unit by growth's own path (growth/feed_readout.join_fed_unit without its ledger and
    # feed column): draw the join row, dry-apply it for its params, apply it. Each rep adds one unit.
    seeds = iter(range(n, n + reps))

    def join():
        row = pool.draw_join(1, next(seeds), [0.0] * N_IN)
        pool.apply_join(dict(row, params=pool.apply_join(row, dry=True)))

    try:
        m["reservoir.join_s"] = timed(join, reps)
    except Exception as e:  # noqa: BLE001 - a refused join is reported, never worked around
        m["reservoir.join"] = f"{type(e).__name__}: {e}"
    return m


def run(sizes, reps):
    """Measure every size, fit every numeric metric, and list the findings. Scratch home only."""
    home = tempfile.mkdtemp(prefix="g11_cost_")
    saved = {k: os.environ.get(k) for k in ("NORD_HOME", "SNDL_LIVE_HOME_GUARD")}
    os.environ["NORD_HOME"], os.environ["SNDL_LIVE_HOME_GUARD"] = home, "1"
    try:
        born = measure_size(256, 1)  # warm-up (first-call costs) and the born-size restore control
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
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        shutil.rmtree(home, ignore_errors=True)
    names = sorted({k for m in rows.values() for k, v in m.items() if isinstance(v, (int, float))})
    metrics = {k: [(n, rows[n][k]) for n in sorted(rows)] for k in names}
    return {
        "sizes": list(sizes),
        "labels": len(LABELS),
        "active": ACTIVE,
        "reps": reps,
        "seed": SEED,
        "scratch_home": home,
        "born_restore": born.get("restore.reservoir"),
        "rows": {str(n): m for n, m in rows.items()},
        "fits": {k: fit(v) for k, v in metrics.items()},
        "findings": findings(metrics, restores=restores, unconstructed=unconstructed),
    }


# ---- the check of saved answers (readout/saved_reads.py): its cost by saved items ---------------------


def add_units(population, count, scope):
    """`count` copies of the first unit for another problem (`scope`), with their feed columns and the return
    port's record of them: what a birth adds for the problems that do not hear it. For measuring only."""
    from dataclasses import replace

    first, port = population.units[0], population.learned
    born, record = dict(port.factory["birth_rows"]), dict(port.factory)
    ids = range(max(u.unit_id for u in population.units) + 1, sys.maxsize)
    ids = [i for i, _ in zip(ids, range(count))]
    kind = type(record["birth_rows"])
    born |= {i: {**born[first.unit_id], "unit_id": i} for i in ids}
    record["birth_rows"] = born if kind is dict else kind(born.items())
    record["targets"] = type(record["targets"])(sorted(born))
    port.factory = record
    population.units = (*population.units, *(replace(first, unit_id=i) for i in ids))
    population.feed = [[*row, *[row[0]] * count] for row in population.feed]
    population.scopes = {**population.scopes, **dict.fromkeys(ids, scope)}
    if first.unit_id in population.equal_pulse:
        population.equal_pulse |= set(ids)


def saved_cost(actors, episodes, problems, add=(0,), reps=3):
    """Seconds of one check after one birth for another problem, full and limited, by saved items and units.
    `actors` {problem_id: actor} of one population stand for `problems` problems by being read again under
    other names (a read and a mark cost the same each time); `add` units are added before each round."""
    from snn_data_lake.readout.saved_reads import SavedReads

    rows, base = [], list(actors)
    population = actors[base[0]].population
    for more in add:
        add_units(population, more, ("planted",)) if more else None
        for n in problems:
            named = {f"{base[k % len(base)]}#{k}": actors[base[k % len(base)]] for k in range(n)}
            texts = {name: episodes[name.split("#")[0]] for name in named}
            saved = SavedReads(beside=0)
            saved.check(named, texts)
            full, limited = [], []
            for _ in range(reps):
                add_units(population, 1, ("planted",))
                t0 = time.perf_counter()
                want = {name: a.held_output(texts[name]) for name, a in named.items()}
                t1 = time.perf_counter()
                got = saved.check(named, texts)
                limited.append(time.perf_counter() - t1)
                full.append(t1 - t0)
                if got != want:
                    raise RuntimeError(
                        "SAVED_READS_MISSED: the limited check and the full one differ"
                    )
            rows.append(
                {
                    "added": more,
                    "units": len(population.units),
                    "problems": n,
                    "items": saved.last["items"],
                    "read_again": saved.last["touched"],
                    "full_s": statistics.median(full),
                    "full_spread": [min(full), max(full)],
                    "limited_s": statistics.median(limited),
                    "limited_spread": [min(limited), max(limited)],
                }
            )
    return rows


def saved_findings(rows):
    """[(kind, units, items, read again)]: a birth nobody hears must not send the check back to every item."""
    return [
        ("SAVED_READ_AGAIN", r["units"], r["items"], r["read_again"])
        for r in rows
        if r["read_again"]
    ]


def run_saved(seed, problems, add, reps, every=4):
    """`saved_cost` on the solved problems of the practice brain at NORD_HOME (a scratch copy: opening writes),
    every `every`-th of each problem's held texts."""
    from snn_data_lake.instruments.growth_confirm import make
    from snn_data_lake.readout.taught_problems import growth_problem

    if os.environ.get("SNDL_LIVE_HOME_GUARD") != "1":
        raise SystemExit(
            "--saved opens the home at NORD_HOME: set SNDL_LIVE_HOME_GUARD=1 and a copy"
        )
    brain, texts = make(seed), {}
    actors = {p: a for p, a in brain._g9_actors.items() if a.reader.solved is not None}
    for p in actors:
        (epoch,) = growth_problem(p).teach_epochs(actors[p].factory["seed"], 1)
        texts[p] = [[[t.text, t.role, None] for t in ep] for ep in epoch][::every]
    rows = saved_cost(actors, texts, problems, add, reps)
    first = [r for r in rows if r["added"] == add[0]]
    fits = {k: fit([(r["items"], r[k]) for r in first]) for k in ("full_s", "limited_s")}
    return {"rows": rows, "fits_by_items": fits, "findings": saved_findings(rows)}


# ---- the self-check: planted reds and their clean twins -------------------------------------------


class StubReader:
    """A planted reader for the red inside measure_size: `dense` touches every input that exists,
    otherwise only the ACTIVE inputs `stimulus` sets (their indices are known, so none is searched)."""

    def __init__(self, n, dense):
        self.dense, self.idx = dense, [i * n // ACTIVE for i in range(ACTIVE)]

    def respond(self, x):
        return sum(x) if self.dense else sum(x[i] for i in self.idx)

    def interact(self, x, label):
        return self.respond(x)

    def state_dict(self):
        return {}

    def load_state_dict(self, state):
        pass


PLANTED_SIZES = (
    10_000,
    100_000,
    1_000_000,
)  # a decade per step, so the twins' noise stays far from 0.5
PLANTED_REPS = 15


def planted_reader(dense, sizes=PLANTED_SIZES, reps=PLANTED_REPS):
    """The findings over the reader.* metrics of the REAL measure_size, with build_reader planted as a
    StubReader and build_pool held at the born 256 units (the pool is not under test, and stays cheap)."""
    global build_reader, build_pool
    real_reader, real_pool = build_reader, build_pool
    build_reader = lambda n: StubReader(n, dense)  # noqa: E731
    build_pool = lambda n, seed=SEED: real_pool(256, seed)  # noqa: E731
    try:
        rows = {n: measure_size(n, reps) for n in sizes}
    finally:
        build_reader, build_pool = real_reader, real_pool
    names = sorted({k for m in rows.values() for k in m if k.startswith("reader.")})
    return findings({k: [(n, rows[n][k]) for n in sizes] for k in names})


def planted_checks():
    """[(name, expected flagged, flagged)] for the four planted defects and their clean twins."""
    sizes, reps = PLANTED_SIZES, PLANTED_REPS

    def dense_answer(x):  # touches every unit that exists
        return sum(x[0])

    def active_answer(x):  # touches only the active units
        return sum(x[0][i] for i in x[1])

    make = lambda n: ([0.0] * n, list(range(0, n, n // ACTIVE))[:ACTIVE])  # noqa: E731
    dense = findings({"reader.answer_s": scan(sizes, make, dense_answer, reps)})
    clean = findings({"reader.answer_s": scan(sizes, make, active_answer, reps)})
    small = (250, 500, 1000, 2000)
    quad = findings({"planted.quadratic_s": scan(small, lambda n: n, lambda n: sum(range(n * n)))})
    linear = findings({"planted.linear_s": scan(sizes, lambda n: n, lambda n: sum(range(n)), reps)})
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
        ("planted dense reader in measure_size", True, flag(planted_reader(True), "DENSE")),
        ("active-only reader in measure_size", False, flag(planted_reader(False), "DENSE")),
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
    ap.add_argument("--saved", type=int, metavar="SEED", help="cost of the saved-answer check")
    ap.add_argument(
        "--problems", default="2,4,8", help="with --saved: solved problems to stand for"
    )
    ap.add_argument("--add", default="0", help="with --saved: units to add before each round")
    ap.add_argument("--out", help="write the JSON result here")
    a = ap.parse_args(argv)
    if a.saved is None and not a.sizes:
        bad, checks = 0, planted_checks()
        for name, want, got in checks:
            ok = want == got
            bad += not ok
            print(f"{'OK' if ok else 'FAIL'} {name}: flagged={got} expected={want}")
        print(f"g11_cost self-check: {len(checks) - bad}/{len(checks)}")
        return 1 if bad else 0
    if a.saved is None:
        result = run(tuple(int(s) for s in a.sizes.split(",")), a.reps)
    else:
        many, add = (tuple(int(s) for s in x.split(",")) for x in (a.problems, a.add))
        result = run_saved(a.saved, many, add, a.reps)
    for f in result["findings"]:
        print("FINDING", *f)
    if a.out:
        with open(a.out, "w", encoding="ascii") as fh:
            json.dump(result, fh, indent=1, sort_keys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
