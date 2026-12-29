"""F5 v1 reach read runner (f5-v1-reach-read-PREREG-DRAFT-1215.md r2). A driver, not a test module.

    python -P tests/f5_v1_reach_read.py OUT SEED P R    # one cell -> OUT/<seed>_<P>_<R>.json
    python -P tests/f5_v1_reach_read.py OUT --all       # every missing row, in order
    python -P tests/f5_v1_reach_read.py OUT --read      # ONCE, after all 48 rows

PYTHONPATH=src:tests, no PYTEST env, SNDL_LIVE_HOME_GUARD=1 (set here). Each cell runs on its own
throwaway home. PLANTED, disclosed: taught_problems.solved -> True and BETA = 4, scoped to the cell
and restored. R is posed bound and never run. No figure from this read sets or bounds any gain; R's
task labels are never read; the seen and probe-seen cells are reported and never decide."""

import contextlib
import copy
import gc
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path

SEEDS = tuple(range(9380, 9388))  # SEEDS.md line 176, claimed 2026-12-15T23:00:19Z
PROBLEMS = ("ii.xor", "ii.twin", "c1d")
CELLS = tuple((p, r) for p in PROBLEMS for r in PROBLEMS if p != r)
DECIDING = (("ii.xor", "c1d"), ("c1d", "ii.xor"), ("ii.twin", "ii.xor"))  # never-seen cells
REACH_V1 = (
    "REACH-V1: on fixed planted births, columns swapped at read time, no labels. Feature or drive"
    " movement vs the zero arm. Not carry benefit or harm, not retention (P is not re-read), not"
    " end-to-end (nothing is re-grown with zero columns)."
)
NOT_RARE = "v1 reach not rare by the pre-registered bar"
RARE = "v1 reach rare by the pre-registered bar"
INCONCLUSIVE = "INCONCLUSIVE (more than one faulted cell)"
PLANT = {"solved": True, "BETA": 4}


class ReachRefused(RuntimeError):
    pass


@contextlib.contextmanager
def planted():
    """The plant, applied by the driver itself (no pytest monkeypatch), restored on exit."""
    from snn_data_lake.readout import taught_problems as tp

    solved, beta = tp.solved, tp.BETA
    tp.solved, tp.BETA = (lambda *a, **k: True), PLANT["BETA"]
    try:
        yield
    finally:
        tp.solved, tp.BETA = solved, beta


def _features(actor, episodes):
    """The pinned red's read (test_g3_f5_feed_law._features): a deep-copied fork, carriers reset,
    empty arrivals."""
    out = []
    pool = copy.deepcopy(actor.reader.drive._pool)
    for turns in episodes:
        pool.reset_carriers()
        pool.count = 0
        out.append(actor._turn_features(pool, turns, actor.reader.learner.tau, {})[0])
    return out


def _arm(actor, ids, p_ids, kept, gain, episodes):
    actor.feed = [[gain * w if ids[j] in p_ids else w for j, w in enumerate(row)] for row in kept]
    try:
        return {
            "features": _features(actor, episodes),
            "keys": actor.posed_keys(episodes)["keys"],
            "held": actor.held_output(episodes),  # [answer, [drive hex per label]] per episode
        }
    finally:
        actor.feed = kept


def _p_ids(g, p):
    return {u["unit_id"] for u in g.ledger.units() if u["problem_id"] == p}


def _moved(a, b):
    return sum(x != y for x, y in zip(a, b, strict=True))


def run_cell(seed, p, r):
    if seed not in SEEDS:
        raise ReachRefused(f"REACH_SEED: {seed} is not a claimed seed {SEEDS[0]}-{SEEDS[-1]}")
    return _cell(seed, p, r)


def _cell(seed, p, r, home_dir=None):
    from test_posed_trial_grower import _args

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth.grower import unit_batch
    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home

    if (p, r) not in CELLS:
        raise ReachRefused(f"REACH_CELL: {p}->{r} is not one of the six canonical pairs")
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    t0 = time.time()
    row = {"seed": seed, "P": p, "R": r, "label": REACH_V1, "plant": dict(PLANT)}
    with contextlib.ExitStack() as stack:
        if home_dir is None:
            home_dir = stack.enter_context(home.throwaway_home())
        try:
            home.assert_not_live_home(home_dir)
        except home.LiveHomeRefused as exc:
            raise ReachRefused(f"REACH_LIVE_HOME: {exc}") from exc
        stack.enter_context(planted())
        brain = make_brain(seed=seed, persist=True, multi_problem_port=True)
        try:
            if brain._r2_fault is not None:  # no json: the same seed and cell re-run
                raise ReachRefused(f"REACH_R2_FAULT: {brain._r2_fault!r}")
            if brain._g9_on_live_home():
                raise ReachRefused("REACH_LIVE_HOME: the brain reports the live home")
            g = brain.grower
            problem, kw = _args(brain, p, seed)
            batch = unit_batch(kw["unit_arm"], kw["k"])
            kw["projections"], kw["feed_law"] = fr.apply_feed_law(
                brain.reservoir, seed, p, batch, kw["projections"]
            )
            g.pose_taught(brain, problem, **kw)
            row["P_state"] = g.run(p).state
            p_ids = _p_ids(g, p)
            row["births"] = len(p_ids)
            brain._g9_refuse_live_feed_columns()  # silent on a scratch home
            problem, kw = _args(brain, r, seed)
            try:
                g.pose_taught(brain, problem, **kw)
            except Exception as exc:  # a unit-less join: counted, not a reach read
                if "needs a population with units" not in str(exc) or p_ids:
                    raise
                row.update(zero_births=True, refusal=str(exc)[:200])
                return row
            row["zero_births"] = not p_ids
            actor = brain._g9_actors[r]
            units = sorted(actor.units, key=lambda u: u.unit_id)
            ids = [u.unit_id for u in units]
            if not p_ids <= set(ids) or [u.unit_id for u in actor.units] != ids:
                raise ReachRefused("REACH_COLUMNS: the zero swap would miss P's columns")
            (epoch,) = tp.PROBLEMS[r].teach_epochs(seed, 1)
            episodes = [[[t.text, t.role, None] for t in ep] for ep in epoch]  # label-free
            tau, t_post = actor.reader.learner.tau, actor.factory["t_post_g"]
            phi = [
                q
                for ep in epoch
                for q, i in zip(
                    segment_psp(units, ip.ranks(ep[-1].text), tau, t_post), ids, strict=True
                )
                if i in p_ids
            ]
            row["phi_max"], row["phi_npos"] = max(phi, default=0.0), sum(q > 0 for q in phi)
            kept = actor.feed
            snap = copy.deepcopy(kept)
            pool = actor.reader.drive._pool
            row["drive_ceiling_max"] = max(
                (
                    pool.g * sum(abs(rw[j]) for rw in kept) / pool.THR
                    for j, i in enumerate(ids)
                    if i in p_ids
                ),
                default=0.0,
            )
            z1 = _arm(actor, ids, p_ids, kept, 0.0, episodes)
            v1 = _arm(actor, ids, p_ids, kept, 1.0, episodes)
            z2 = _arm(actor, ids, p_ids, kept, 0.0, episodes)
            v2 = _arm(actor, ids, p_ids, kept, 1.0, episodes)
            row["instrument"] = {
                "zero_repeat": z1 == z2,
                "v1_repeat": v1 == v2,
                "feed_restored": actor.feed is kept and actor.feed == snap,
            }
            row["n_eps"] = len(episodes)
            row["feat_diff_eps"] = _moved(v1["features"], z1["features"])
            row["lines_diff"] = [
                sum(x != y for x, y in zip(a, b, strict=True))
                for a, b in zip(v1["features"], z1["features"], strict=True)
            ]
            row["key_diff_eps"] = _moved(v1["keys"], z1["keys"])
            row["drive_diff_eps"] = _moved([h[1] for h in v1["held"]], [h[1] for h in z1["held"]])
            row["ans_diff_eps"] = _moved([h[0] for h in v1["held"]], [h[0] for h in z1["held"]])
            return row
        finally:
            row["platform"] = sys.platform
            row["wall_s"] = round(time.time() - t0, 1)
            brain.close()
            del brain
            gc.collect()


def _reach(row):
    return not row["zero_births"] and row.get("phi_npos", 0) > 0 and row["feat_diff_eps"] > 0


def read_rows(rows):
    """The one read (sec 3-4). Denominator 8 per cell; ZERO_BIRTHS and phi = 0 are no reach; a
    fault at any seed faults the whole cell; more than one faulted cell over all six is
    INCONCLUSIVE. Seen and probe-seen cells are reported and never decide."""
    for row in rows:
        if row.get("plant") != PLANT or row.get("label") != REACH_V1:
            raise ReachRefused(f"REACH_PLANT: row {row.get('seed')} lacks the plant or the label")
    got = sorted((row["seed"], row["P"], row["R"]) for row in rows)
    if got != sorted((s, p, r) for s in SEEDS for p, r in CELLS):
        raise ReachRefused(f"REACH_ROWS: the read needs all {len(SEEDS) * len(CELLS)} rows once")
    cells, faulted, split = {}, [], []
    for p, r in CELLS:
        mine = [row for row in rows if (row["P"], row["R"]) == (p, r)]
        checks = [{"ok": True} if row["zero_births"] else row.get("instrument") for row in mine]
        if any(c is None for c in checks):
            raise ReachRefused(f"REACH_ROWS: a row of {p}->{r} has births and no instrument check")
        if any(not all(c.values()) for c in checks):
            faulted.append([p, r])
        diffs = [max(row.get("lines_diff") or [0]) for row in mine]
        cells[f"{p}->{r}"] = {
            "deciding": (p, r) in DECIDING,
            "reach": sum(_reach(row) for row in mine),
            "drives_moved": sum(row.get("drive_diff_eps", 0) > 0 for row in mine),
            "answers_moved": sum(row.get("ans_diff_eps", 0) > 0 for row in mine),
            "lines_median": statistics.median(diffs),
            "lines_max": max(diffs),
            "phi_seeds": sum(row.get("phi_npos", 0) > 0 for row in mine),
            "zero_births": sum(row["zero_births"] for row in mine),
            "n_eps": mine[0].get("n_eps"),
        }
        split += [
            [row["seed"], p, r]
            for row in mine
            if (row.get("feat_diff_eps", 0) > 0) != (row.get("drive_diff_eps", 0) > 0)
        ]  # listed, never rescored
    if len(faulted) > 1:
        outcome = INCONCLUSIVE
    else:
        passing = sum(
            cells[f"{p}->{r}"]["reach"] >= 4 and [p, r] not in faulted for p, r in DECIDING
        )
        outcome = NOT_RARE if passing >= 2 else RARE
    return {
        "label": REACH_V1,
        "outcome": outcome,
        "cells": cells,
        "faulted": faulted,
        "split": split,
    }


def main(argv):
    if "PYTEST_CURRENT_TEST" in os.environ:
        raise ReachRefused("REACH_ENV: run outside pytest")
    out = Path(argv[0])
    out.mkdir(parents=True, exist_ok=True)
    if argv[1:] == ["--read"]:
        if (out / "READ.json").exists():
            raise ReachRefused("REACH_READ_ONCE: READ.json exists")
        files = sorted(out.glob("9*_*.json"))
        logged = (out / "ROWS.sha256").read_text().splitlines()
        if sorted(logged) != sorted(
            f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}" for f in files
        ):
            raise ReachRefused("REACH_ROWS: rows on disk differ from the append-only sha log")
        rows = [json.loads(f.read_text()) for f in files]
        result = read_rows(rows)
        (out / "READ.json").write_text(json.dumps(result, indent=1, sort_keys=True))
        print(json.dumps(result, indent=1, sort_keys=True))
        return
    jobs = (
        [(s, p, r) for s in SEEDS for p, r in CELLS]
        if argv[1:] == ["--all"]
        else [(int(argv[1]), argv[2], argv[3])]
    )
    log = out / "ROWS.sha256"
    for seed, p, r in jobs:
        f = out / f"{seed}_{p}_{r}.json"
        logged = log.exists() and any(
            line.endswith(f"  {f.name}") for line in log.read_text().splitlines()
        )
        if logged:
            continue  # an unlogged row on disk never entered the record: re-run, same seed+cell
        row = run_cell(seed, p, r)
        text = json.dumps(row, sort_keys=True)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(text)
        os.replace(tmp, f)
        with open(log, "a") as fh:  # each row's sha, appended after the atomic write
            fh.write(f"{hashlib.sha256(text.encode()).hexdigest()}  {f.name}\n")
        print(seed, p, r, row.get("wall_s"), flush=True)  # counts and timing only


if __name__ == "__main__":
    main(sys.argv[1:])
