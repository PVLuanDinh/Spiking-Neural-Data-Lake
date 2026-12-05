r"""The shared-weights testbed on generated problems (G10 / T128; plan
g10-shared-weights-testbed-PLAN-2026-12-05.md, r2). It fills no rung and makes no claim.

The bare incumbent learner is taught a stream of generated TRAIN problems one after another (carried) and
each problem alone (fresh), under cells that each take ONE shared path away or add ONE mechanism. Every cell
is a switch installed on this instrument's own learner instance: the learner in the tree is not changed. The
switch helpers follow the sister fixture on PR 23 (retention_forgetting_fixture_1205.py at 76094e33), so the
two agree: nofill = its f.tail, combined = its e plus d.syn, rest = its b, replay = its c.

Order, enforced: fresh rows (two episode orders) -> margins filed -> carried rows -> the reading.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights fresh FRESH.jsonl SEED...
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights margins FRESH.jsonl M.json
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights carried M.json C.jsonl SEED...
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights read FRESH.jsonl C.jsonl M.json
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g10_shared_weights      (self-check, fixture)

The world of a seed is its position on the command line. Deterministic; ASCII-only prints; builds no Brain,
touches no lake.
"""

import copy
import itertools
import json
import pathlib
import statistics
import sys

from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import g10_generator_dev as gd
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.instruments import taught_problems as tp
from snn_data_lake.plasticity import benna_fusi
from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.readout.interaction_learning import text_features

# distinct-from: instruments/g10_generator_dev.py -- the generator's dev read over the conveyor's roles at
#   three rates; this walks TRAIN problems only, at one rate, under learner switches. Site read 2026-12-05.

CELLS = (
    "a",
    "nofill",
    "norescale",
    "noconsol",
    "rest",
    "replay",
    "protect.full",
    "protect.words",
    "combined",
    "plant.swap",
)
PLANT = "plant.swap"
# Amendment 1 (freeze versus carry): the anchors, the two new cells and the plant
CELLS_A1 = ("a", "protect.full", "combined", "frozenfill", "fillfreeze", PLANT)
STREAMS = {"A": pg.ALL_NEW, "B": "sep4"}
RATE, CAP = 0.06, gd.CAP
ORDER_KEY = 100_000  # the second episode order's key: seed + this; never a learner seed
SMALLEST = 4  # presentations: the dev read's smallest carried-minus-fresh effect
PASS_SHARE = 7 / 8


def stream_ids(stream, world):
    family = STREAMS[stream]
    return [pg.ids(family, world, g)["train"][0] for g in range(pg.generations(family))]


def judged(stream):
    """The problem indices line 1 is judged on: the second half of the stream."""
    n = pg.generations(STREAMS[stream])
    return range(n // 2 + 1, n)


# ---- the switches (each on the instrument's own learner instance) ----------------------------------


def track_active(learner):
    """Remember which input lines carry a nonzero feature in the stimulus being encoded."""
    encode = learner.encode

    def remembering(stimulus):
        learner._fixture_active = [x != 0 for x in stimulus]
        code = encode(stimulus)
        learner._fixture_filler = {  # always-on lines: no word, and the spike reaches the output in time
            k
            for k, t in enumerate(code)
            if stimulus[k] == 0 and learner._psp(learner.t_post - t) > 0
        }
        return code

    learner.encode = remembering


def tail_excluded(learner):
    """nofill: the deposit is taken off the lines that carry no word, before the stabilizers run."""
    deposit, stabilize = learner._deposit, learner.stack.stabilize
    before = {}

    def noting(li, code, d):
        before["w"] = list(learner.neurons[li].w)
        return deposit(li, code, d)

    def trimmed(neuron_id, weights, activity):
        weights = [
            w if on else w0
            for w, w0, on in zip(weights, before["w"], learner._fixture_active, strict=True)
        ]
        return stabilize(neuron_id, weights, activity)

    learner._deposit, learner.stack.stabilize = noting, trimmed


def put_back(learner, lines):
    """After the whole deposit (stabilizers included) the lines `lines(learner)` names are put back, with
    their consolidation cascade and its reference weight."""
    deposit, cons = learner._deposit, learner.stack._cons

    def kept(li, code, d):
        neuron, hold_ = learner.neurons[li], sorted(lines(learner))
        w = list(neuron.w)
        cas = None if cons is None or cons._cas[li] is None else copy.deepcopy(cons._cas[li])
        out = deposit(li, code, d)
        for k in hold_:
            neuron.w[k] = w[k]
            if cas is not None:
                cons._prev[li][k] = w[k]
                cons._cas[li][k] = cas[k]
        return out

    learner._deposit = kept


def _idle(learner):
    return {k for k, on in enumerate(learner._fixture_active) if not on}


def held_lines(learner, pid, full):
    """The input lines the problem's reads depend on: its word lines, and with `full` every line whose
    spike reaches the output before the read time (the filler lines)."""
    out = set()
    for it in pg.items(pid):
        stimulus = text_features(pg.text(it), learner.n_in)
        out |= {k for k, x in enumerate(stimulus) if x != 0}
        if full:
            code = learner.encode(stimulus)
            out |= {k for k, t in enumerate(code) if learner._psp(learner.t_post - t) > 0}
    return out


def hold(learner, pid):
    """A solved problem's lines join the held set (protect.full, protect.words, combined)."""
    learner._fixture_held |= held_lines(learner, pid, learner._fixture_full)


def rest(learner):
    """Every output neuron rests `benna_fusi.RELAX` steps through the stack's own `relax`."""
    for li, neuron in enumerate(learner.neurons):
        settled = learner.stack.relax(li, benna_fusi.RELAX)
        if settled is not None:
            neuron.w = list(settled)


def replay_from(learner, pids, seed):
    """From now on each teaching of the current problem is followed by one teaching episode of an earlier
    solved problem (round robin over `pids`, each on its own schedule)."""
    streams = [
        (e for epoch in pg.problem(pid).teach_epochs(seed, sys.maxsize) for e in epoch)
        for pid in pids
    ]
    learner._fixture_replay = (next(s) for s in itertools.cycle(streams)) if streams else None


def _replaying(learner):
    learn = learner.learn_turn
    learner._fixture_replay, learner._fixture_replayed = None, 0

    def learn_turn(utterance, firewall_intent, feedback=None):
        out = learn(utterance, firewall_intent, feedback=feedback)
        if learner._fixture_replay is not None:
            episode = next(learner._fixture_replay)
            learn(episode[-1].text, None, feedback=episode[-1].label)
            learner._fixture_replayed += 1
        return out

    learner.learn_turn = learn_turn


def swap(learner, pids):
    """The plant: the two label neurons' weights are swapped on the listed problems' labelled-word lines."""
    zero, one = (learner.responses.index(name) for name in dc.LABELS)
    for k in {dc.bucket(it[0]) for pid in pids for it in pg.items(pid)}:
        a, b = learner.neurons[zero].w, learner.neurons[one].w
        a[k], b[k] = b[k], a[k]


def build(seed, cell):
    learner = tp.canonical_incumbent(seed, lr=RATE)
    if cell == "norescale":  # the three whole-row rewrites off
        learner.stack = PlasticityRuleStack(
            n_neurons=len(learner.responses),
            seed=seed,
            homeostatic=False,
            ei=False,
            consolidation=False,
        )
    elif (
        cell == "noconsol"
    ):  # the consolidation step alone off: its diffusion relaxes every line of a row
        learner.stack = PlasticityRuleStack(
            n_neurons=len(learner.responses), seed=seed, consolidation=False
        )
    elif cell == "nofill":
        track_active(learner)
        tail_excluded(learner)
    elif cell == "replay":
        _replaying(learner)
    elif cell in ("protect.full", "protect.words", "combined"):
        learner._fixture_held, learner._fixture_full = set(), cell != "protect.words"
        if cell == "combined":
            track_active(learner)
            put_back(learner, lambda u: u._fixture_held | _idle(u))
        else:
            put_back(learner, lambda u: u._fixture_held)
    elif cell == "frozenfill":  # the filler lines never move; word lines as found, nothing held
        track_active(learner)
        put_back(learner, lambda u: u._fixture_filler)
    elif (
        cell == "fillfreeze"
    ):  # as found until the first solve; then only the text's own lines move
        learner._fixture_frozen = False
        track_active(learner)
        put_back(learner, lambda u: _idle(u) if u._fixture_frozen else ())
    return learner


# ---- the rows ---------------------------------------------------------------------------------------


def right(learner, pid):
    """Each item of the problem read once, learning off."""
    return [learner.route_text(pg.text(it)) == pg.label(it) for it in pg.items(pid)]


def _answers(learner, pid):
    """label -> how many of the problem's items the learner answers with it (learning off)."""
    out = {}
    for it in pg.items(pid):
        name = learner.route_text(pg.text(it))
        out[name] = out.get(name, 0) + 1
    return out


def fresh_rows(seed, world, stream, cell, order, n=None):
    """Each problem of the stream alone on a fresh learner of the cell, under episode order `order`."""
    return [
        dict(
            gd.sit(build(seed, cell), pid, seed + order * ORDER_KEY, CAP),
            arm="fresh",
            seed=seed,
            world=world,
            stream=stream,
            cell=cell,
            order=order,
            index=i,
            id=pid,
        )  # fmt: skip
        for i, pid in enumerate(stream_ids(stream, world)[:n])
    ]


def carried_rows(seed, world, stream, cell, n=None):
    """The stream taught problem after problem on one learner of the cell: (per-problem rows, summary)."""
    learner, pids = build(seed, cell), stream_ids(stream, world)[:n]
    rows, then, solved, worst, after_rest = [], [], [], 0, 0
    epoch = {"taught": 0, "worst": 0, "upto": 0}
    learn = learner.learn_turn

    def counting(utterance, firewall_intent, feedback=None):
        out = learn(utterance, firewall_intent, feedback=feedback)
        epoch["taught"] += 1
        if (
            epoch["upto"] and epoch["taught"] % epoch["n"] == 0
        ):  # an epoch of the current problem ended
            epoch["worst"] = max(epoch["worst"], lost(epoch["upto"]))
        return out

    learner.learn_turn = counting

    def lost(upto):
        return sum(
            was and not now
            for pid, flags in zip(pids[:upto], then, strict=False)
            for was, now in zip(flags, right(learner, pid), strict=True)
        )

    for i, pid in enumerate(pids):
        if i and cell == "rest":
            before = lost(i)
            rest(learner)
            after_rest += (
                lost(i) - before
            )  # what rest alone loses, before the next problem is taught
        if i and cell == PLANT:
            swap(
                learner, pids[i - 1 : i]
            )  # once per earlier problem, between problems; never undone
        if cell == "replay":
            replay_from(learner, solved, seed)
            taught = learner._fixture_replayed
        epoch.update(taught=0, upto=i, n=len(pg.items(pid)))
        try:
            out = gd.sit(learner, pid, seed, CAP)
        except OverflowError:  # the learner's own arithmetic ran away under this cell: void here
            return [], {
                "arm": "summary", "seed": seed, "world": world, "stream": stream, "cell": cell,
                "crashed": f"OverflowError at problem {i}",
            }  # fmt: skip
        epoch["upto"] = 0
        if cell == "replay":
            learner._fixture_replay = None
            out["replayed"] = learner._fixture_replayed - taught
        then.append(right(learner, pid))
        if out["solved"]:
            solved.append(pid)
            if hasattr(learner, "_fixture_held"):
                hold(learner, pid)
            if hasattr(learner, "_fixture_frozen"):
                learner._fixture_frozen = True
        worst = max(worst, lost(i))
        rows.append(
            dict(
                out,
                arm="carried",
                seed=seed,
                world=world,
                stream=stream,
                cell=cell,
                order=0,
                index=i,
                id=pid,
                right_then=sum(then[-1]),
                answers=_answers(learner, pid),
            )  # fmt: skip
        )
    for row, pid, flags in zip(rows, pids, then, strict=True):
        now = right(learner, pid)
        row["right_end"] = sum(now)
        row["lost_end"] = sum(was and not is_ for was, is_ in zip(flags, now, strict=True))
        row["lost_items"] = [
            f"{pg.text(it)}={pg.label(it)}"
            for it, was, is_ in zip(pg.items(pid), flags, now, strict=True)
            if was and not is_
        ]
    return rows, {
        "arm": "summary", "seed": seed, "world": world, "stream": stream, "cell": cell,
        "worst_boundary_loss": worst, "worst_epoch_loss": max(worst, epoch["worst"]),
        "lost_after_rest": after_rest,
    }  # fmt: skip


# ---- margins and the reading ------------------------------------------------------------------------


def _seed_means(rows, stream, key="cost"):
    """seed -> mean of `key` over the stream's judged problems."""
    by = {}
    for r in rows:
        if r["index"] in judged(stream):
            by.setdefault(r["seed"], []).append(r[key])
    return {seed: statistics.fmean(v) for seed, v in sorted(by.items())}


def _two_se(values):
    return 2 * statistics.stdev(values) / len(values) ** 0.5 if len(values) > 1 else 0.0


def margins(fresh):
    """cell -> stream -> m: twice the standard error of the mean paired fresh-minus-fresh difference between
    the two episode orders. Refuses rows of any other arm: m is filed before a carried row exists."""
    if any(r["arm"] != "fresh" for r in fresh):
        raise ValueError("margins are computed from fresh rows alone")
    out = {}
    for cell in sorted({r["cell"] for r in fresh}):
        for stream in sorted({r["stream"] for r in fresh if r["cell"] == cell}):
            rows = [r for r in fresh if r["cell"] == cell and r["stream"] == stream]
            one, two = (_seed_means([r for r in rows if r["order"] == o], stream) for o in (0, 1))
            out.setdefault(cell, {})[stream] = _two_se([one[s] - two[s] for s in one])
    return out


def reading(fresh, carried, m):
    """The plan's three lines per cell and stream, and whether the end read was seen able to fail."""
    rows = [r for r in carried if r["arm"] == "carried"]
    plant = [r for r in rows if r["cell"] == PLANT]
    plant_seeds = {r["seed"] for r in plant}
    can_fail = bool(plant) and all(
        sum(r["lost_end"] for r in plant if r["seed"] == s) > 0 for s in plant_seeds
    )
    cells = {}
    for cell in sorted({r["cell"] for r in rows} - {PLANT}):  # the plant is a check, never judged
        for stream in sorted({r["stream"] for r in rows if r["cell"] == cell}):
            mine = [r for r in rows if r["cell"] == cell and r["stream"] == stream]
            base = [
                r for r in fresh if r["cell"] == cell and r["stream"] == stream and r["order"] == 0
            ]
            c, f = _seed_means(mine, stream), _seed_means(base, stream)
            diffs = [c[s] - f[s] for s in c]
            d, se2 = statistics.fmean(diffs), _two_se(diffs)
            margin = m[cell][stream]
            line1 = "FAIL" if d > margin else "PASS" if d + se2 < SMALLEST else "NOT RESOLVED"
            lost = sum(r["lost_end"] for r in mine)
            share = sum(bool(r["solved"]) for r in mine) / len(mine)
            fresh_cost = {(r["seed"], r["index"]): r["cost"] for r in base}
            by_index = {}
            for r in mine:
                by_index.setdefault(r["index"], []).append(
                    r["cost"] - fresh_cost[r["seed"], r["index"]]
                )
            crashed = sum(
                "crashed" in r and r["cell"] == cell and r["stream"] == stream for r in carried
            )
            cells.setdefault(cell, {})[stream] = {
                "crashed_seeds": crashed,
                "d": d,
                "two_se": se2,
                "m": margin,
                "seeds_slower": sum(x > 0 for x in diffs),
                "seeds": len(diffs),
                "line1": line1,
                "items_lost": lost,
                "solved_share": share,
                "replayed": sum(r.get("replayed", 0) for r in mine),
                "own_presentations": sum(r["cost"] for r in mine),
                "by_index": {i: statistics.fmean(v) for i, v in sorted(by_index.items())},
                "accepted": bool(
                    line1 == "PASS"
                    and lost == 0
                    and can_fail
                    and share >= PASS_SHARE
                    and not crashed
                ),
            }
    summaries = [r for r in carried if r["arm"] == "summary"]
    return {"end_read_can_fail": can_fail, "cells": cells, "summaries": summaries}


def contrast(fresh, carried, m, stream="A"):
    """Amendment 1's C: carried protect.full minus FRESH frozenfill over the judged problems, per seed."""
    c = _seed_means(
        [
            r
            for r in carried
            if r["arm"] == "carried" and r["cell"] == "protect.full" and r["stream"] == stream
        ],
        stream,
    )
    f = _seed_means(
        [
            r
            for r in fresh
            if r["cell"] == "frozenfill" and r["stream"] == stream and r["order"] == 0
        ],
        stream,
    )
    diffs = [c[s] - f[s] for s in c]
    value, se2, margin = statistics.fmean(diffs), _two_se(diffs), m["frozenfill"][stream]
    if value < -margin:
        verdict = "TRANSFERS" if value + se2 < 0 else "NOT RESOLVED"
    else:
        verdict = "WITHIN" if value <= margin else "ABOVE"
    return {"C": value, "two_se": se2, "m": margin, "verdict": verdict, "seeds": len(diffs)}


# ---- the command line -------------------------------------------------------------------------------


def _load(path):
    with open(path, encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def _append(path, rows):
    with open(path, "a", encoding="utf-8") as sink:
        for row in rows:
            sink.write(json.dumps(row, sort_keys=True) + "\n")


def run_fresh(out, seeds):
    for world, seed in enumerate(seeds):
        for stream in STREAMS:
            for cell in CELLS:
                for order in (0, 1):
                    _append(out, fresh_rows(seed, world, stream, cell, order))
        print(f"fresh rows written: seed {seed}", flush=True)


def run_carried(margin_file, out, seeds):
    if not pathlib.Path(margin_file).is_file():
        raise FileNotFoundError(f"{margin_file}: the margins are filed before any carried row")
    for world, seed in enumerate(seeds):
        for stream in STREAMS:
            for cell in CELLS:
                rows, summary = carried_rows(seed, world, stream, cell)
                _append(out, [*rows, summary])
        print(f"carried rows written: seed {seed}", flush=True)


def main(argv):
    if not argv:
        seed = 7  # a fixture seed and world 0: no dev seed is read by the self-check
        rows, _ = carried_rows(seed, 0, "A", PLANT, n=3)
        assert sum(r["lost_end"] for r in rows) > 0, "the plant lost nothing on the fixture"
        fresh = [r for o in (0, 1) for r in fresh_rows(seed, 0, "A", "a", o, n=3)]
        assert margins(fresh)["a"]["A"] == 0.0  # one seed: no spread to take
        print(
            f"self-check OK: {len(CELLS)} cells, streams {STREAMS}; the plant lost "
            f"{sum(r['lost_end'] for r in rows)} items on the fixture; judged A {list(judged('A'))}, "
            f"B {list(judged('B'))}"
        )
        return
    command, args = argv[0], argv[1:]
    if command == "fresh":
        run_fresh(args[0], [int(s) for s in args[1:]])
    elif command == "margins":
        pathlib.Path(args[1]).write_text(
            json.dumps(margins(_load(args[0])), indent=1, sort_keys=True), encoding="ascii"
        )
    elif command == "carried":
        run_carried(args[0], args[1], [int(s) for s in args[2:]])
    elif command == "read":
        m = json.loads(pathlib.Path(args[2]).read_text(encoding="ascii"))
        print(json.dumps(reading(_load(args[0]), _load(args[1]), m), indent=1, sort_keys=True))
    else:
        raise SystemExit(f"unknown command {command!r}")


if __name__ == "__main__":
    main(sys.argv[1:])
