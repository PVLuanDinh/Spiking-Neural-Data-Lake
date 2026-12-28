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
import array
import contextlib
import copy
import functools
import hashlib
import json
import math
import os
import random
import shutil
import statistics
import sys
import tempfile
import time
import tracemalloc
import types

import numpy as np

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


# ---- the saved-answer check: its cost by saved items, and the check limited to what moved ------------
# DESIGN: specs/022-unified-brain-arc/evidence/g11-cost/SAVED-CHECK-DESIGN-1228.md. PROTOTYPE: nothing in the
# engine calls it; it moves to readout/ only after reviewers A and B sign.

#: what `content` leaves out of an actor's mark, by class. Everything NOT named here counts, a new attribute
#: too, so forgetting one costs reads and never misses a change.
NOT_IN_MARK = {
    # marked apart, all but the last one: what the last read left there
    "snn_data_lake.readout.posed_problem.PosedActor": {
        "population",
        "reader",
        "port",
        "factory",
        "last_held_afferents",
    },
    # a read takes a pool fork of its own; `probe` is the boot line's word on the host
    "snn_data_lake.readout.posed_problem.OwnedPartDReader": {
        "drive",
        "reservoir_of",
        "return_port",
        "probe",
    },
    "snn_data_lake.growth.grown_code.GrownReturnPort": {"_learned"},  # see PER_UNIT
    "snn_data_lake.growth.grown_code.SparseRows": {"n"},  # the population's row count
    "snn_data_lake.readout.posed_problem.GrownPopulation": {  # the first four per unit, the rest is for learning only
        *("units", "feed", "scopes", "equal_pulse"),
        *("learned", "frozen", "frozen_by", "mid_episode_binds", "retired_over", "_out_band"),
        *("_units", "holders", "judged"),  # PR 252: `units` again, and the guard on changing them
    },
}
#: keys of the bind factory's `engine_binding` that only teaching reads (25,600 lessons on a real brain)
TEACH_ONLY = ("schedule", "projections")
#: the return port's lists with one entry per unit or link. Every read checks the first three whole, so the
#: read made at every check does; the last is a record that no read uses. The rest of the port's record counts
#: (a source only some answers use is missed by one read). The port's weights and rows are not in the mark
#: because a held read starts from an empty return context; `check` makes sure of that at each real read
PER_UNIT = ("targets", "birth_rows", "attachments", "wiring_refused")
SLACK = 1e-9  # relative: a drive this close under a threshold counts as firing


def content(x, h=None, inside=()):
    """sha256 of everything `x` holds: exact float bits, array bytes, types and attribute names. An object it
    cannot see into raises TypeError, which a check answers with a full read."""
    top = h is None
    h = hashlib.sha256() if top else h
    t = type(x)
    h.update(f"<{t.__module__}.{t.__qualname__}:".encode())
    if x is None or t in (bool, int, float, complex, str, bytes):
        h.update(repr(x).encode())
    elif t is np.ndarray or isinstance(x, np.generic) and t.__module__ == "numpy":
        if x.dtype.hasobject:
            raise TypeError(f"content: {t} of objects")
        h.update(f"{x.dtype.str}{x.shape}".encode())
        h.update(np.ascontiguousarray(x).tobytes())
    elif t is types.FunctionType:
        if x.__closure__ or x.__defaults__ or x.__kwdefaults__ or x.__name__ == "<lambda>":
            raise TypeError(f"content: {x} holds values of its own")
        h.update(f"{x.__module__}.{x.__qualname__}".encode())
    elif t is types.ModuleType:
        h.update(x.__name__.encode())
    elif any(x is y for y in inside):
        h.update(b"cycle")
    elif t in (list, tuple):
        h.update(str(len(x)).encode())
        if x and set(map(type, x)) == {float}:
            h.update(array.array("d", x).tobytes())
        else:
            for v in x:
                content(v, h, (*inside, x))
    elif t is dict:
        h.update(str(len(x)).encode())
        for k, v in x.items():
            content(k, h, (*inside, x))
            content(v, h, (*inside, x))
    elif t in (set, frozenset):
        h.update("".join(sorted(content(v) for v in x)).encode())
    elif t is random.Random:
        content(x.getstate(), h)
    elif isinstance(x, (types.MethodType, type)) or callable(x):
        raise TypeError(f"content: cannot see into {x!r}")
    else:
        classes = t.__mro__[:-1]
        if any("__firstlineno__" not in vars(c) for c in classes):  # not all written in Python
            raise TypeError(f"content: cannot see into {x!r}")
        held = dict(getattr(x, "__dict__", {}))
        for c in classes:  # a slot is read where it is made: a private one goes by another name
            for name, slot in vars(c).items():
                if type(slot) is types.MemberDescriptorType:
                    if name in held:  # made twice: one hides the other
                        raise TypeError(f"content: cannot see into {x!r}")
                    with contextlib.suppress(AttributeError):  # not set
                        held[name] = slot.__get__(x)
        out = NOT_IN_MARK.get(f"{t.__module__}.{t.__qualname__}", ())
        for name in sorted(set(held) - set(out)):
            h.update(name.encode())
            content(held[name], h, (*inside, x))
        h.update(b"end")
    h.update(b">")
    return h.hexdigest() if top else None


class _Units:
    """What each unit of a population gives any read, as arrays: its input weights, its feed column, and
    everything else but `out` (which only a composite reads)."""

    def __init__(self, population):
        from dataclasses import fields

        us = population.units
        self.linked = any(u.pre for u in us)  # a unit that hears a unit: not limited, read in full
        self.ids = [u.unit_id for u in us]
        self.w_in = np.array([u.w_in for u in us], dtype=np.float64)
        self.feed = np.array(population.feed, dtype=np.float64)  # one row for each pool line
        names = [f.name for f in fields(us[0]) if f.name not in ("w_in", "out")] if us else []
        self.scopes = [population.scopes.get(i) for i in self.ids]
        self.rest = [
            (*(repr(getattr(u, n)) for n in names), s, i in population.equal_pulse)
            for u, i, s in zip(us, self.ids, self.scopes, strict=True)
        ]
        self.threshold = np.array([u.threshold for u in us], dtype=np.float64)
        self.window = np.array([u.window for u in us])
        self.same = (
            not us or self.w_in.ndim == self.feed.ndim == 2 and len(set(self.ids)) == len(us)
        )

    def moved_from(self, old):
        """(rows here, rows in `old`) of the units that differ or stand in one of the two only, or None when
        nothing can be said and every text counts as touched."""
        if self.linked or old.linked or not (self.same and old.same):
            return None
        if self.ids and old.ids:
            if self.w_in.shape[1] != old.w_in.shape[1] or len(self.feed) != len(old.feed):
                return None
        at = {i: k for k, i in enumerate(old.ids)}
        here = [k for k, i in enumerate(self.ids) if i in at]
        there = [at[self.ids[k]] for k in here]
        if there != sorted(there):  # the drives would be added in another order
            return None
        differ = np.zeros(len(here), dtype=bool)
        if here:
            differ |= (self.w_in[here] != old.w_in[there]).any(axis=1)
            differ |= (self.feed[:, here] != old.feed[:, there]).any(axis=0)
            differ |= [self.rest[a] != old.rest[b] for a, b in zip(here, there, strict=True)]
        both, both_old = set(here), set(there)
        new = [k for k in range(len(self.ids)) if k not in both]
        gone = [k for k in range(len(old.ids)) if k not in both_old]
        return (
            sorted(new + [k for k, d in zip(here, differ, strict=True) if d]),
            sorted(gone + [k for k, d in zip(there, differ, strict=True) if d]),
        )

    def may_fire(self, rows, problem_id, ranks, tau):
        """Per row of `ranks` (one text each): may any of the units `rows` that `problem_id` hears cross its
        threshold on it? The drive of `grown_code._drive` with no arrivals, never under it by more than
        rounding: SLACK is far above that, and a NaN counts as firing."""
        rows = [k for k in rows if self.scopes[k] is None or problem_id in self.scopes[k]]
        hit = np.zeros(len(ranks), dtype=bool)
        if not rows:
            return hit
        n = min(self.w_in.shape[1], ranks.shape[1])
        w, bar, window = self.w_in[rows][:, :n], self.threshold[rows], self.window[rows]
        bar = bar - SLACK * (np.abs(w).sum(axis=1) + np.abs(bar))
        for t in range(1, int(window.max()) + 1):
            dt = t - ranks[:, :n]
            psp = np.where(dt > 0, np.exp(-np.maximum(dt, 0) / tau), 0.0)
            hit |= (~(psp @ w.T < bar) & (window >= t)).any(axis=1)
        return hit


class SavedReads:
    """The held reads of many problems, each really taken only when something it uses moved since it was last
    taken. `check` returns exactly what `PosedActor.held_output` returns for every episode (answers and exact
    drive bits), so every rule that judges those records judges the same values.

    A read is a function of (1) its actor's own state, (2) the reservoir's reset fork, (3) per text, the
    units that fire on it in the actor's scope, with their feed columns. (1) and (2) are compared by content:
    one difference and every item of that problem is read. (3) is compared per unit: an item is read when a
    unit that differs may fire on one of its texts, as it was or as it is. Nothing here asks what a change
    says about itself. `always` items per check are read whatever the marks say, in turn: one of them always
    goes through the shared return port, and one that disagrees with its kept value raises.
    A new process has nothing kept: its first check is the full one."""

    def __init__(self, always=8):
        self.kept, self.always, self.turn = {}, always, 0
        self.last = None  # the last check's {"items", "read", "why": {problem: reason}}

    def check(self, actors, episodes):
        """{problem_id: held_output items} for `actors` {problem_id: actor} on `episodes`
        {problem_id: [turns, ...]}. Composite actors are refused: their reads take other actors' answers."""
        out, plan, why, pools, populations = {}, {}, {}, {}, {}
        for pid, actor in actors.items():
            if "composite" in actor.factory:
                raise ValueError(f"SAVED_READS: {pid} is a composite: read it in full")
            pool = actor.reader.reservoir_of()
            if id(pool) not in pools:
                pools[id(pool)] = _mark(lambda p=pool: _fork_content(p))
            pop = actor.population
            if id(pop) not in populations:
                populations[id(pop)] = _Units(pop)
            units, name = populations[id(pop)], actor.factory["problem_id"]
            own = _mark(lambda a=actor: _actor_content(a))
            keys = [json.dumps(turns) for turns in episodes[pid]]
            old = self.kept.get(pid)
            touched, why[pid] = self._touched(name, actor, keys, old, own, pools[id(pool)], units)
            plan[pid] = (keys, touched, own, pools[id(pool)], units)
        due = self._due(plan)
        for pid, (keys, touched, own, pool, units) in plan.items():
            old = self.kept.get(pid)
            items = {} if old is None else old["items"]
            todo = sorted(set(np.flatnonzero(touched).tolist()) | due.get(pid, set()))
            got = actors[pid].held_output([episodes[pid][k] for k in todo]) if todo else []
            if todo and not _read_cold(
                actors[pid]
            ):  # the return weights were heard, and no mark has them
                own, todo = None, list(range(len(keys)))
                got = actors[pid].held_output(episodes[pid])
            fresh = dict(zip(todo, got, strict=True))
            for k in due.get(pid, ()):
                if not touched[k] and items[keys[k]] != fresh[k]:
                    self.kept.clear()
                    raise RuntimeError(f"SAVED_READS_MISSED: {pid} item {k} moved and no mark did")
            out[pid] = [fresh[k] if k in fresh else items[keys[k]] for k in range(len(keys))]
            self.kept[pid] = {
                "own": own,
                "pool": pool,
                "units": units,
                # an item of another episode list was not looked at here: it goes
                "items": dict(
                    zip(keys, copy.deepcopy(out[pid]), strict=True)
                ),  # the caller gets its own
            }
        self.last = {
            "items": sum(len(p[0]) for p in plan.values()),
            "touched": int(sum(p[1].sum() for p in plan.values())),
            "why": why,
        }
        return out

    def _touched(self, pid, actor, keys, old, own, pool, units):
        everything = np.ones(len(keys), dtype=bool)
        if old is None:
            return everything, "nothing kept"
        if own is None or own != old["own"]:
            return everything, "its own state"
        if pool is None or pool != old["pool"]:
            return everything, "the reservoir"
        rows = units.moved_from(old["units"])
        if rows is None:
            return everything, "the units, as a whole"
        touched = np.array([k not in old["items"] for k in keys], dtype=bool)
        if rows[0] or rows[1]:
            ranks, item = _ranks(tuple(keys))
            tau = actor.reader.learner.tau
            hit = units.may_fire(rows[0], pid, ranks, tau)
            hit |= old["units"].may_fire(rows[1], pid, ranks, tau)
            touched[item[hit]] = True
        return touched, f"{len(set(rows[0]) | set(rows[1]))} units" if rows[0] or rows[1] else ""

    def _due(self, plan):
        """The next `always` items in turn, over all problems of this check, one per population at least."""
        flat = [(pid, k) for pid, (keys, *_) in plan.items() for k in range(len(keys))]
        n = min(self.always, len(flat))
        chosen = [flat[(self.turn + j * max(1, len(flat) // n)) % len(flat)] for j in range(n)]
        self.turn += 1
        first = {id(p[4]): pid for pid, p in plan.items() if p[0]}
        reached = {id(plan[pid][4]) for pid, _ in chosen}
        chosen += [(pid, 0) for u, pid in first.items() if u not in reached]
        due = {}
        for pid, k in chosen:
            due.setdefault(pid, set()).add(k)
        return due


def _read_cold(actor):
    """Was the actor's last held read taken with no return arrivals at any unit?"""
    from snn_data_lake.readout.posed_problem import afferent_digest

    empty = {} if actor.port is None else {u.unit_id: [] for u in actor.population.units}
    return actor.last_held_afferents == afferent_digest(empty)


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
    rows, base = [], list(actors)
    population = actors[base[0]].population
    for more in add:
        add_units(population, more, ("planted",)) if more else None
        for n in problems:
            named = {f"{base[k % len(base)]}#{k}": actors[base[k % len(base)]] for k in range(n)}
            texts = {name: episodes[name.split("#")[0]] for name in named}
            saved = SavedReads()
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


def _mark(make):
    try:
        return make()
    except TypeError:  # something `content` cannot see into: never equal, so always read
        return None


def _fork_content(pool):
    from snn_data_lake.readout.posed_problem import reservoir_fork

    return content(reservoir_fork(pool))


def _actor_content(actor):
    factory = dict(actor.factory)
    bound = factory.get("engine_binding")
    if type(bound) is dict:
        factory["engine_binding"] = {k: v for k, v in bound.items() if k not in TEACH_ONLY}
    learned = actor.population.learned
    port = (
        None if learned is None else {k: v for k, v in learned.factory.items() if k not in PER_UNIT}
    )
    return content([actor, actor.reader, actor.port, port, actor.population, factory])


@functools.lru_cache(maxsize=4096)
def _ranks(keys):
    """(one row of ranks per turn, the item each row belongs to): a function of the texts and the code."""
    from snn_data_lake.readout import inseparable_problem as ip

    rows = [(ip.ranks(turn[0]), k) for k, key in enumerate(keys) for turn in json.loads(key)]
    return np.array([r for r, _ in rows], dtype=np.float64), np.array([k for _, k in rows])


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
