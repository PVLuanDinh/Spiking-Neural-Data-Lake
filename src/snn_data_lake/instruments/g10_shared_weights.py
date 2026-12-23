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

import collections
import copy
import inspect
import itertools
import json
import math
import pathlib
import random
import statistics
import sys
import threading
import weakref

from snn_data_lake.growth.column_batch import K_PRIMARY
from snn_data_lake.growth.grower import unit_batch
from snn_data_lake.growth.grown_code import latency
from snn_data_lake.instruments import delayed_cue as dc
from snn_data_lake.instruments import g10_generator_dev as gd
from snn_data_lake.instruments import problem_generator as pg
from snn_data_lake.plasticity import benna_fusi
from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

# distinct-from: instruments/g10_generator_dev.py -- the generator's dev read over the conveyor's roles at
#   three rates; this walks TRAIN problems only, at one rate, under learner switches. Site read 2026-12-05.

GRADIENT_CLAIM = {
    "learner_digest": (
        "NOT_A_RULE",
        "a sha256 of the testbed learner's weights and line sets (key-sorted JSON); reads state, changes "
        "no weight",
    ),
    "learner_state": (
        "NOT_A_RULE",
        "reads the testbed learner's whole state (every attribute, the stack's rules, the RNG) into plain "
        "values for the purity digest; changes no weight",
    ),
    "learning_digest": (
        "NOT_A_RULE",
        "the purity digest: the learner's whole state minus the encode record (by subtraction); reads "
        "state, changes no weight",
    ),
    "pr2_clip": (
        "NOT_A_RULE",
        "row 3's P-R2 bound: scales a grown unit's output vector down by one factor until its harm on each "
        "held item is within its allotment; a projection onto the protection's set, learns nothing",
    ),
    "_move_halfway": (
        "DIRECT_SOLVE",
        "row 3's J+O oracle (report only): moves the free lines halfway to the LP's nearest separating "
        "setting (W2); a direct write of a solved setting, never a learning rule or a candidate",
    ),
}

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


# Amendment 2: the last problem's two answers replaced by another pair of the learner's own labels (the
# first two in its list that are neither GREET nor GOAL). Made here on the instrument's own copy of the
# problem: the generator and its ids are unchanged, and this copy is never scored by the sealed scorer.
OTHER = {"GREET": "INTEROCEPT", "GOAL": "MEMORY"}


# Amendment 3: pairs by rule from the learner's own list order (GREET, INTEROCEPT, GOAL, MEMORY, ATTENTION,
# SAFETY, ...): remove GREET and GOAL, P1 = the next two (amendment 2's), remove them, P2 = the next two.
PAIRS = {"switched": OTHER, "p2": {"GREET": "ATTENTION", "GOAL": "SAFETY"}}
A3_ANSWERS = ("GREET", "GOAL", "INTEROCEPT", "MEMORY", "ATTENTION", "SAFETY")
A3_FORMS = ("same",) * 7 + (
    "switched",
    "p2",
    "switched",
    "same",
)  # problems 7 to 10 are the later four
JUDGED_A3 = ("combined", "protect.full")
CELLS_A3 = (
    "combined",
    "protect.full",
    "a",
    "fillfreeze",
    "frozenfill",
    "answer.rows",
    "plant.swap",
)
A3_SHARE = 21 / 24


class _Switched(tp.Problem):
    pair = OTHER

    def label(self, seed, item, pass_k=0, split="teach", read_index=0):
        own = super().label(seed, item, pass_k=pass_k, split=split, read_index=read_index)
        return self.pair[own]


def switched(pid, form="switched"):
    pg.draw(pid)
    problem = _Switched(pid, "gen")
    problem.pair = PAIRS[form]
    return problem


def _label(pid, it, form):
    return pg.label(it) if form == "same" else PAIRS[form][pg.label(it)]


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


def put_back(learner, lines, rows=None):
    """After the whole deposit (stabilizers included) the lines `lines(learner)` names are put back, with
    their consolidation cascade and its reference weight. With `rows`, only on the rows it names."""
    deposit, cons = learner._deposit, learner.stack._cons

    def kept(li, code, d):
        if rows is not None and li not in rows(learner):
            return deposit(li, code, d)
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


_OWN = weakref.WeakSet()  # every learner build() made: the only ones direct_admit takes


def build(seed, cell):
    learner = tp.canonical_incumbent(seed, lr=RATE)
    _OWN.add(learner)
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
    elif cell == "answer.rows":  # protect.full's lines, put back only on the current answers' rows
        learner._fixture_held, learner._fixture_full, learner._fixture_rows = set(), True, set()
        put_back(learner, lambda u: u._fixture_held, lambda u: u._fixture_rows)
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


def right(learner, pid, form="same"):
    """Each item of the problem read once, learning off."""
    return [learner.route_text(pg.text(it)) == _label(pid, it, form) for it in pg.items(pid)]


def _answers(learner, pid):
    """label -> how many of the problem's items the learner answers with it (learning off)."""
    out = {}
    for it in pg.items(pid):
        name = learner.route_text(pg.text(it))
        out[name] = out.get(name, 0) + 1
    return out


def _forms(pids, switch_last, forms=None):
    if forms is not None:
        return list(forms)[: len(pids)]
    return ["same"] * (len(pids) - 1) + ["switched" if switch_last else "same"]


def _rows_for(learner, pid, form):
    """The output rows of the two answers the problem uses (the answer.rows cell puts back only there)."""
    learner._fixture_rows = {learner.responses.index(_label(pid, it, form)) for it in pg.items(pid)}
    return sorted(learner.responses[li] for li in learner._fixture_rows)


def filler_weight(learner, pid):
    """Per answer of amendment 3: summed weight on the lines that are on for every item of the problem
    with no word on them (the always-on background lines)."""
    fill = None
    for it in pg.items(pid):
        stimulus = text_features(pg.text(it), learner.n_in)
        code = learner.encode(stimulus)
        on = {
            k
            for k, t in enumerate(code)
            if stimulus[k] == 0 and learner._psp(learner.t_post - t) > 0
        }
        fill = on if fill is None else fill & on
    return {
        name: round(sum(learner.neurons[learner.responses.index(name)].w[k] for k in fill), 6)
        for name in A3_ANSWERS
    }


def _problem(pid, form):
    return None if form == "same" else switched(pid, form)


def _fresh_sit(seed, cell, pid, form, order):
    learner = build(seed, cell)
    _rows_for(learner, pid, form)
    return gd.sit(learner, pid, seed + order * ORDER_KEY, CAP, _problem(pid, form))


def fresh_rows(seed, world, stream, cell, order, n=None, switch_last=False, forms=None):
    """Each problem of the stream alone on a fresh learner of the cell, under episode order `order`.
    With `switch_last` the last problem is sat with the other pair of answers (amendment 2)."""
    pids = stream_ids(stream, world)[: n if forms is None else len(forms)]
    return [
        dict(
            _fresh_sit(seed, cell, pid, form, order),
            form=form,
            arm="fresh",
            seed=seed,
            world=world,
            stream=stream,
            cell=cell,
            order=order,
            index=i,
            id=pid,
        )  # fmt: skip
        for i, (pid, form) in enumerate(zip(pids, _forms(pids, switch_last, forms), strict=True))
    ]


def carried_rows(
    seed, world, stream, cell, n=None, switch_last=False, forms=None, before_sit=None, at_solve=None
):
    """The stream taught problem after problem on one learner of the cell: (per-problem rows, summary).
    With `switch_last` the last problem is taught with the other pair of answers (amendment 2).
    `before_sit(learner, i, pid, solved)` runs just before each sitting; its dict joins that row.
    `at_solve(learner, i, pid, phase)` runs at the solve event itself, phase "solve" before any post-solve
    operation (hold, commit, freeze) and phase "hold" after them."""
    learner, pids = build(seed, cell), stream_ids(stream, world)[:n]
    if forms is not None:
        pids = pids[: len(forms)]
    a3, forms = forms is not None, _forms(pids, switch_last, forms)
    rows, then, solved, worst, after_rest, worst_solved = [], [], [], 0, 0, 0
    epoch = {"taught": 0, "worst": 0, "worst_solved": 0, "upto": 0}
    learn = learner.learn_turn

    def counting(utterance, firewall_intent, feedback=None):
        out = learn(utterance, firewall_intent, feedback=feedback)
        epoch["taught"] += 1
        if epoch["taught"] % epoch["n"] == 0:  # which label answers wrongly on the current problem
            pid, form = epoch["pid"], epoch["form"]
            for it in pg.items(pid):
                answer = learner.route_text(pg.text(it))
                if answer != _label(pid, it, form):
                    epoch["wrong"][answer] = epoch["wrong"].get(answer, 0) + 1
        if (
            epoch["upto"] and epoch["taught"] % epoch["n"] == 0
        ):  # an epoch of the current problem ended
            epoch["worst"] = max(epoch["worst"], lost(epoch["upto"]))
            epoch["worst_solved"] = max(epoch["worst_solved"], lost(epoch["upto"], True))
        return out

    learner.learn_turn = counting

    def lost(upto, solved_only=False):
        return sum(
            was and not now
            for pid, form, flags in zip(pids[:upto], forms, then, strict=False)
            if not solved_only or pid in solved
            for was, now in zip(flags, right(learner, pid, form), strict=True)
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
        epoch.update(taught=0, upto=i, n=len(pg.items(pid)), pid=pid, form=forms[i], wrong={})
        put_rows = _rows_for(learner, pid, forms[i])
        try:
            extra = before_sit(learner, i, pid, list(solved)) if before_sit else {}
            out = gd.sit(learner, pid, seed, CAP, _problem(pid, forms[i]))
        except Exception as error:  # any error in the stream: void here, a crashed summary, no rows
            return [], {
                "arm": "summary", "seed": seed, "world": world, "stream": stream, "cell": cell,
                "crashed": f"{type(error).__name__} at problem {i}",
            }  # fmt: skip
        epoch["upto"] = 0
        if cell == "replay":
            learner._fixture_replay = None
            out["replayed"] = learner._fixture_replayed - taught
        then.append(right(learner, pid, forms[i]))
        if out["solved"]:
            if at_solve:
                at_solve(learner, i, pid, "solve")
            solved.append(pid)
            if hasattr(learner, "_fixture_held"):
                hold(learner, pid)
            if hasattr(learner, "_fixture_frozen"):
                learner._fixture_frozen = True
            if at_solve:
                at_solve(learner, i, pid, "hold")
        worst = max(worst, lost(i))
        worst_solved = max(worst_solved, lost(i, True))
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
                form=forms[i],
                stream_form=forms[-1],
                wrong_by_label=dict(epoch["wrong"]),
            )  # fmt: skip
        )
        rows[-1].update(extra)
        if a3:
            rows[-1]["filler_weight"] = filler_weight(learner, pid)
        if cell == "answer.rows":
            rows[-1]["rows_put_back"] = put_rows
    for row, pid, flags in zip(rows, pids, then, strict=True):
        now = right(learner, pid, row["form"])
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
        "worst_epoch_loss_solved": max(worst_solved, epoch["worst_solved"]),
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


JUDGED_A2 = ("fillfreeze", "protect.full")  # amendment 2: the two cells that carried the gain


def k_label(mean, two_se, lower_bound=0, upper_bound=0):
    """Amendment 2's label for K, from the interval mean +/- two paired SE against 0 and 4. Capped
    sittings that make K a lower bound (carried on the switched problem, fresh on the same-answers one)
    allow no label that needs an upper limit; those that make it an upper bound (fresh on the switched
    problem, carried on the same-answers one) allow no label that needs a lower limit."""
    costs = mean - two_se > 0 and not upper_bound
    under = mean + two_se < SMALLEST and not lower_bound
    if costs and under:
        return "A COST UNDER ONE PASS"
    if costs:
        return "COSTS"
    if under:
        return "NO COST SHOWN"
    return "NOT RESOLVED"


def k_reading(fresh, carried, stream="A"):
    """Per cell: K = (carried - fresh on the switched last problem) - (carried - fresh on the same-answers
    one), per seed; an unsolved switched sitting counts at the cap (carried: K is a lower bound; fresh: an
    upper bound). Beside it:
    carried minus FRESH frozenfill on the switched problem ("harms" only if that interval is above zero)."""

    def cost(rows, cell, form):
        return {
            r["seed"]: r
            for r in rows
            if r["cell"] == cell and r["stream"] == stream and r["form"] == form
        }

    last = max(r["index"] for r in carried if r["arm"] == "carried")
    c = [r for r in carried if r["arm"] == "carried" and r["index"] == last]
    f = [r for r in fresh if r["index"] == last and r["order"] == 0]
    fair = cost(f, "frozenfill", "switched")
    out = {}
    for cell in sorted({r["cell"] for r in c} - {PLANT}):
        cs, cm = cost(c, cell, "switched"), cost(c, cell, "same")
        fs, fm = cost(f, cell, "switched"), cost(f, cell, "same")
        seeds = sorted(cs)
        ks = [(cs[s]["cost"] - fs[s]["cost"]) - (cm[s]["cost"] - fm[s]["cost"]) for s in seeds]
        mean, se2 = statistics.fmean(ks), _two_se(ks)
        versus = [cs[s]["cost"] - fair[s]["cost"] for s in seeds]
        vmean, vse = statistics.fmean(versus), _two_se(versus)
        capped = sum(not cs[s]["solved"] for s in seeds)
        fresh_capped = sum(not fs[s]["solved"] for s in seeds)
        same_capped = sum(not cm[s]["solved"] for s in seeds)
        same_fresh = sum(not fm[s]["solved"] for s in seeds)
        lower, upper = capped + same_fresh, fresh_capped + same_capped
        earlier = {
            form: sum(
                r["lost_end"]
                for r in carried
                if r["arm"] == "carried" and r["cell"] == cell and r["stream"] == stream
                and r["index"] < last and r["stream_form"] == form
            ) / len(seeds)
            for form in ("same", "switched")
        }  # fmt: skip
        wrong = {}
        for s in seeds:
            for name, count in cs[s].get("wrong_by_label", {}).items():
                wrong[name] = wrong.get(name, 0) + count
        out[cell] = {
            "K": mean,
            "two_se": se2,
            "judged": cell in JUDGED_A2,
            "label": k_label(mean, se2, lower, upper) if cell in JUDGED_A2 else "not judged",
            "seeds": len(seeds),
            "capped": capped,
            "fresh_capped": fresh_capped,
            "same_capped": same_capped,
            "same_fresh_capped": same_fresh,
            "lower_bound": lower > 0,
            "upper_bound": upper > 0,
            "earlier_lost_end": earlier,
            "solved_share_switched": 1 - capped / len(seeds),
            "cost_switched": statistics.fmean(cs[s]["cost"] for s in seeds),
            "cost_same": statistics.fmean(cm[s]["cost"] for s in seeds),
            "fresh_switched": statistics.fmean(fs[s]["cost"] for s in seeds),
            "fresh_same": statistics.fmean(fm[s]["cost"] for s in seeds),
            "wrong_by_label": wrong,
            "vs_fresh_frozenfill": {"mean": vmean, "two_se": vse, "harms": vmean - vse > 0},
        }
    return out


def a3_fresh(seed, world, forms=A3_FORMS, later=4):
    """Amendment 3's fresh rows for one seed: each later problem alone, in its own form, on a fresh
    learner of every cell but the plant."""
    first = len(forms) - later
    return [
        row
        for cell in CELLS_A3[:-1]
        for row in fresh_rows(seed, world, "A", cell, 0, forms=forms)[first:]
    ]


def a3_carried(fresh_file, seed, world, forms=A3_FORMS, stream="A", cells=CELLS_A3):
    """Amendment 3's carried rows for one seed: every cell on the stream with its later problems in their
    forms; the plant on the unswitched stream. Refuses before the fresh rows are filed."""
    if not pathlib.Path(fresh_file).is_file():
        raise FileNotFoundError(f"{fresh_file}: the fresh rows are filed before any carried row")
    out = []
    for cell in cells:
        try:
            rows, summary = carried_rows(
                seed, world, stream, cell, forms=["same"] * len(forms) if cell == PLANT else forms
            )
        except Exception as error:  # the rule: any error files a crashed summary; never run again
            rows, summary = [], {
                "arm": "summary", "seed": seed, "world": world, "stream": stream, "cell": cell,
                "crashed": f"{type(error).__name__} outside a sitting",
            }  # fmt: skip
        out += [*rows, summary]
    return out


def a3_reading(fresh, carried, seeds, later=4, share=A3_SHARE, judged=JUDGED_A3):
    """Amendment 3, per cell. Co-primary 1: zero items of earlier SOLVED problems lost at the end and at
    the worst epoch on every seed (readable only if the plant loses on every seed). Co-primary 2: each
    later problem solved on the share of the CLAIMED seeds (a problem is readable only if the fresh twin
    reaches the share). ACCEPTED needs both; a co-primary that cannot be read makes the cell UNREAD.
    Refuses unless exactly the claimed seeds are present in every cell; a crashed stream is never a
    failure by itself and never accepted."""
    seeds = sorted(seeds)
    rows = [r for r in carried if r["arm"] == "carried"]
    need = share * len(seeds)
    last = max(r["index"] for r in rows)
    span, late = range(last + 1), range(last - later + 1, last + 1)
    plant = {s: 0 for s in seeds}
    for r in rows:
        if r["cell"] == PLANT:
            plant[r["seed"]] += r["lost_end"]
    plant_ok = all(v > 0 for v in plant.values())
    out = {}
    for cell in sorted({r["cell"] for r in carried} - {PLANT}):
        mine = [r for r in rows if r["cell"] == cell]
        summaries = [r for r in carried if r["arm"] == "summary" and r["cell"] == cell]
        down = sorted(r["seed"] for r in summaries if "crashed" in r)
        twin = {(r["seed"], r["index"]): r for r in fresh if r["cell"] == cell}
        want = sorted((s, i) for s in seeds if s not in down for i in span)
        if (
            sorted((r["seed"], r["index"]) for r in mine) != want
            or sorted(r["seed"] for r in summaries) != seeds
            or sorted(twin) != sorted((s, i) for s in seeds for i in late)
            or len(twin) != sum(r["cell"] == cell for r in fresh)
        ):
            raise ValueError(f"{cell}: the rows are not exactly the {len(seeds)} claimed seeds")
        crashed = len(down)
        if crashed == len(seeds):  # nothing ran in this cell: nothing to read
            out[cell] = {
                "judged": cell in judged, "label": "UNREAD" if cell in judged else "not judged",
                "would_read": "UNREAD", "sentence_must_state": [], "seeds": len(seeds),
                "crashed": crashed, "solved_by_problem": {},
            }  # fmt: skip
            continue
        lost_end = sum(r["lost_end"] for r in mine if r["solved"])
        worst = sum(r.get("worst_epoch_loss_solved", 0) for r in summaries)
        solved, fresh_solved, unsolved, unread, cost, filler = {}, {}, [], [], {}, {}
        for index in late:
            at = {r["seed"]: r for r in mine if r["index"] == index}
            solved[str(index)] = sum(r["solved"] for r in at.values())
            fresh_solved[str(index)] = sum(twin[s, index]["solved"] for s in seeds)
            if fresh_solved[str(index)] < need:
                unread.append(index)
            unsolved += [
                {"seed": s, "index": index, "fresh_cost": twin[s, index]["cost"],
                 "fresh_solved": twin[s, index]["solved"]}
                for s, r in sorted(at.items())
                if not r["solved"]
            ]  # fmt: skip
            diffs = [r["cost"] - twin[s, index]["cost"] for s, r in at.items()]
            lower = sum(not r["solved"] for r in at.values())
            upper = sum(not twin[s, index]["solved"] for s in at)
            cost[str(index)] = {
                "carried": statistics.fmean(r["cost"] for r in at.values()),
                "fresh": statistics.fmean(twin[s, index]["cost"] for s in at),
                "difference": statistics.fmean(diffs),
                "two_se": _two_se(diffs),
                "reading": k_label(statistics.fmean(diffs), _two_se(diffs), lower, upper),
            }
            filler[str(index)] = {
                name: statistics.fmean(r["filler_weight"][name] for r in at.values())
                for name in next(iter(at.values())).get("filler_weight", {})
            }
        apart = [r for r in mine if not r["solved"]]
        if not plant_ok:
            keeps = None
        elif lost_end or worst:
            keeps = False  # a loss seen is a loss, whatever crashed
        else:
            keeps = None if crashed else True
        readable = [i for i in solved if int(i) not in unread]
        if any(solved[i] + crashed < need for i in readable):
            learns = False  # even if every crashed seed had solved it, the share is missed
        else:
            learns = None if unread or crashed or any(solved[i] < need for i in readable) else True
        label = {
            (True, True): "ACCEPTED",
            (False, True): "FORGETS",
            (True, False): "DOES NOT LEARN",
            (False, False): "BOTH FAIL",
        }.get((keeps, learns), "UNREAD")
        state = []  # what the sentence for the owner must say when the label is UNREAD
        if label == "UNREAD" and keeps is False:
            state.append("items of earlier solved problems were lost")
        if label == "UNREAD" and learns is False:
            state.append("a later problem was not learned on the share of seeds")
        out[cell] = {
            "judged": cell in judged,
            "label": label if cell in judged else "not judged",
            "would_read": label,
            "sentence_must_state": state,
            "seeds": len(seeds),
            "retention_holds": keeps,
            "learning_holds": learns,
            "plant_loses_on_every_seed": plant_ok,
            "crashed": crashed,
            "lost_end_solved": lost_end,
            "seeds_losing": len({r["seed"] for r in mine if r["solved"] and r["lost_end"]}),
            "worst_epoch_loss_solved": worst,
            "solved_by_problem": solved,
            "fresh_solved_by_problem": fresh_solved,
            "unread_problems": unread,
            "unsolved": unsolved,
            "unsolved_problem_items": {
                "right_at_own_end": sum(r.get("right_then", 0) for r in apart),
                "of_those_lost_later": sum(r["lost_end"] for r in apart),
            },
            "cost_by_problem": cost,
            "filler_weight_after": filler,
        }
    full = out.get("protect.full")
    for (
        cell
    ) in out.values():  # "no conflict shown on this stream" if the full freeze learned all four
        cell["no_conflict_shown"] = (
            None if full is None else all(n >= need for n in full["solved_by_problem"].values())
        )
    return out


# Amendment 4: stream B (reused words), problems 13 to 16 the later four; `combined` alone is judged.
A4_FORMS = ("same",) * 13 + ("switched", "p2", "switched", "same")
CELLS_A4 = ("combined", "protect.full", "a", "frozenfill", "plant.swap")
SCALE_AT, FLAT_BELOW = (
    range(1, 13),
    0.33,
)  # same-answers problems 1 to 12; one pass of 4 over twelve


def a4_fresh(seed, world, forms=A4_FORMS):
    """Amendment 4's fresh rows for one seed: every problem of the stream alone, in its form, on a fresh
    learner of every cell but the plant (problems 1 to 12 feed the scale reading, the last four the
    co-primaries)."""
    return [
        row for cell in CELLS_A4[:-1] for row in fresh_rows(seed, world, "B", cell, 0, forms=forms)
    ]


def a4_carried(fresh_file, seed, world, forms=A4_FORMS):
    return a3_carried(fresh_file, seed, world, forms, "B", CELLS_A4)


def scale_label(
    slope, slope_2se, contrast, contrast_2se, capped_carried, capped_fresh=0, capped_carried_early=0
):
    """Amendment 4's scale label, from the mean per-seed slope alone; the late-minus-early contrast can
    only veto it (a disagreement is NOT RESOLVED). A capped FRESH sitting overstates the excess at its
    position by an unknown amount, and a capped CARRIED sitting on problems 1 to 4 understates the early
    excess and steepens the slope: either makes the reading NOT RESOLVED. A later capped carried sitting
    makes the slope a lower bound, so FLAT is then not allowed."""
    if capped_fresh or capped_carried_early:
        return "NOT RESOLVED"
    if slope - slope_2se > 0:
        return "COST GROWS WITH WHAT IS HELD" if contrast - contrast_2se > 0 else "NOT RESOLVED"
    if slope + slope_2se < FLAT_BELOW and not capped_carried:
        return "FLAT" if contrast + contrast_2se < SMALLEST else "NOT RESOLVED"
    return "NOT RESOLVED"


def scale_reading(fresh, carried, seeds, cell="combined"):
    """Per seed, the least-squares slope of (carried minus fresh cost) against the problem's position on
    the same-answers problems 1 to 12, and the contrast problems 9-12 minus 1-4. Refuses unless every
    claimed seed has every sitting; a crashed seed makes it UNREAD."""
    seeds = sorted(seeds)
    crashed = [
        r["seed"] for r in carried if r["arm"] == "summary" and r["cell"] == cell and "crashed" in r
    ]
    if crashed:
        return {"label": "UNREAD", "crashed": len(crashed)}
    at = {
        arm: {
            (r["seed"], r["index"]): r
            for r in rows
            if r["cell"] == cell and r["arm"] == arm and r["index"] in SCALE_AT
        }
        for arm, rows in (("fresh", fresh), ("carried", carried))
    }
    want = sorted((s, i) for s in seeds for i in SCALE_AT)
    if sorted(at["fresh"]) != want or sorted(at["carried"]) != want:
        raise ValueError(f"{cell}: the scale rows are not exactly the {len(seeds)} claimed seeds")
    xs = list(SCALE_AT)
    mean_x = statistics.fmean(xs)
    slopes, contrasts = [], []
    for s in seeds:
        ys = [at["carried"][s, i]["cost"] - at["fresh"][s, i]["cost"] for i in xs]
        mean_y = statistics.fmean(ys)
        slopes.append(
            sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True))
            / sum((x - mean_x) ** 2 for x in xs)
        )
        contrasts.append(statistics.fmean(ys[8:12]) - statistics.fmean(ys[0:4]))
    capped = {arm: sum(not r["solved"] for r in at[arm].values()) for arm in at}
    early = sum(not r["solved"] for (_, i), r in at["carried"].items() if i <= 4)
    slope, contrast = statistics.fmean(slopes), statistics.fmean(contrasts)
    return {
        "label": scale_label(
            slope,
            _two_se(slopes),
            contrast,
            _two_se(contrasts),
            capped["carried"],
            capped["fresh"],
            early,
        ),  # fmt: skip
        "slope": slope,
        "slope_two_se": _two_se(slopes),
        "slope_sd": statistics.stdev(slopes) if len(slopes) > 1 else 0.0,
        "contrast_late_minus_early": contrast,
        "contrast_two_se": _two_se(contrasts),
        "capped_carried": capped["carried"],
        "capped_fresh": capped["fresh"],
        "capped_carried_early": early,
        "slope_is_a_lower_bound": capped["carried"] > 0,
        "excess_by_problem": {
            str(i): statistics.fmean(
                at["carried"][s, i]["cost"] - at["fresh"][s, i]["cost"] for s in seeds
            )
            for i in xs
        },
    }


def a4_reading(fresh, carried, seeds):
    """Amendment 4: amendment 3's co-primaries on the last four problems with `combined` alone judged,
    and the scale reading for `combined` beside them (it gates nothing)."""
    last = max(r["index"] for r in carried if r["arm"] == "carried")
    late = [r for r in fresh if r["index"] > last - 4]
    out = a3_reading(late, carried, seeds, judged=("combined",))
    out["combined"]["scale"] = scale_reading(fresh, carried, seeds)
    return out


# ---- G10 capacity family, arm-path growth look (criteria r1, A+B Dec 6 02:42Z; REPORT ONLY) ---------------
ARM_LABEL = "arm path, not positive control B, not engine binding"
ARM_CELL = "a"  # `combined` cannot bind: G3's fork probe refuses its switch closures (arm_binds)
ARM_FIXTURE = (
    (9920, 0),
    (9921, 1),
)  # SEEDS.md line 107 (board FIXTURE, owner RSI, inside G3 block)
ARM_ARMS = ("TARGETED", "SHAM")
ARM_WITNESS_UNITS = 4  # the signed PC-A witness: 4 units on every row (amendment 1)
ARM_STOPS = (
    "solved",
    "A_MAX idle, terminal",
    "budget spent",
    "paused before growth (source dry or early stop)",
    "data",
    "other",
)
ARM_REFUSED = "REFUSED (instrument cannot read units on stack-ON; carried certificate owed)"


def arm_binds(cell):
    """True when G3's trial fork accepts the testbed learner of `cell`, else the probe's refusal text."""
    from snn_data_lake.instruments import growth_campaign as gc

    try:
        gc.TrialFork(
            build(11, cell)
        ).probe()  # seed 11: the binding is a property of the cell, not a seed
    except ValueError as why:
        return str(why)
    return True


def arm_reading(state, admitted, kinds):
    """The row's reading: B's stack-ON rule first, then the source rule; otherwise the loop's state."""
    if state == "UNRESOLVED" and admitted > 0:
        return ARM_REFUSED
    if state == "UNSOLVED" and kinds and all(k == "CAPACITY" for k in kinds):
        return "UNSOLVED: source did not find a separating set"
    return state


def _arm_recorder():
    from snn_data_lake.instruments import growth_campaign as gc

    class ArmRecorder(gc.ArmLearner):
        """ArmLearner as built, recording the lift witness's size (its non-zero multipliers) per diagnosis."""

        def diagnose(self, band_margin=False):  # passed through for the band stop (S1, band ON)
            kind = super().diagnose(band_margin=band_margin)
            w = self.last_diagnosis.witness
            self.readings[-1]["lift_witness"] = (
                None if w is None else sum(1 for v in w.lam.values() if v != 0)
            )
            return kind

    return ArmRecorder


def _stop_reason(state, kinds, rec, batch):
    from snn_data_lake.growth.growth_loop import GROWTH_KINDS

    if state == "SOLVED":
        return "solved"
    if state in ("UNRESOLVED", "LEARNING_RULE_DEFICIT"):
        return "A_MAX idle, terminal"
    if state == "CONTRADICTORY":
        return "data"
    if state == "UNSOLVED" and kinds and kinds[-1] in GROWTH_KINDS:
        if batch and rec.spend_units + batch > rec.budget:
            return "budget spent"
        return "paused before growth (source dry or early stop)"
    return "other"


def arm_run(seed, pid, arm_name, *, block=None, epochs=None):
    """One (seed, id, arm) of G3's loop as built, through ArmLearner, on a fresh cell-`a` learner from zero
    units, with every value at G3's registered value. `block`/`epochs` exist for the seed-11 reds only."""
    import tempfile

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import growth_campaign as gc

    family, world, _ = cf.parse(pid)
    block = gc.BLOCK if block is None else block
    learner = build(seed, ARM_CELL)
    arm = _arm_recorder()(
        learner, pg.resolve(pid), seed, hold_outputs=arm_name == "SHAM", allowed_block=block
    )
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),  # G3's own test values
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
        seed=seed,
        allowed_block=block,
    )
    with tempfile.TemporaryDirectory() as home:
        ledger = Ledger(
            pathlib.Path(home) / "lake.bin", BudgetValues(first=tp.FIRST_BUDGET, beta=None)
        )
        out = gc.run_arm(
            arm_name,
            arm,
            ledger,
            admission=admission,
            epochs=gc.EPOCHS if epochs is None else epochs,
        )
        rec = ledger.ledger(pid)
    readings = [
        {"kind": r["kind"], "size": r["size"], "lift_witness": r.get("lift_witness"),
         "why": (r.get("log") or {}).get("why")}
        for r in arm.readings
    ]  # fmt: skip
    kinds = [r["kind"] for r in readings]
    sizes = sorted({r["size"] for r in readings} | {a["size"] for a in arm.attempts})
    steps = [b - a for a, b in itertools.pairwise(sizes) if b > a]
    batch = steps[0] if steps else None
    after = []  # the first diagnosis after each admission: does the lift witness survive it?
    for size in sizes[1:]:
        first = next((r for r in readings if r["size"] == size), None)
        after.append(None if first is None else {"size": size, "kind": first["kind"],
                                                 "lift_witness": first["lift_witness"]})  # fmt: skip
    units = arm.segment
    its = cf.items(pid)
    others = [t for o in pg.all_ids(family, world) if o != pid for t, _ in cf.items(o)] + [""]
    reader = arm.learner
    codes = {
        t: list(reader.encode(text_features(t, reader.n_in)))
        for t in [*(x for x, _ in its), *others]
    }
    rows = []
    for u in units:
        fires = [i for i, (t, _) in enumerate(its) if latency(u, codes[t], reader.tau) is not None]
        silent = all(latency(u, codes[t], reader.tau) is None for t in others)
        rows.append({"unit_id": u.unit_id, "fires_on": fires, "selective": silent})
    fired = [set(r["fires_on"]) for r in rows]
    kstar = cf.smallest_k_id(pid)["restricted"]
    cover = any(all(set(s) in fired for s in combo) for combo in kstar["sets"])
    counts = collections.Counter(
        "0" if not r["fires_on"] else "1" if len(r["fires_on"]) == 1 else "2+" for r in rows
    )
    return {
        "arm": arm_name,
        "label": ARM_LABEL,
        "cell": "a, unprotected",
        "state": out["state"],
        "reading": arm_reading(out["state"], len(units), kinds),
        "solved": out["solved"],
        "future_solved": out["future_solved"],
        "admitted": len(units),
        "admissions": len(sizes) - 1,
        "batch": batch,
        "readings": readings,
        "attempts": [dict(a) for a in arm.attempts],
        "witness_after_admission": after,
        "units": rows,
        "distinct_sets": len({tuple(r["fires_on"]) for r in rows}),
        "fire_counts": {k: counts.get(k, 0) for k in ("0", "1", "2+")},
        "selective_units": sum(
            r["selective"] for r in rows
        ),  # a unit firing on no item counts here
        "selective_firing_units": sum(r["selective"] and bool(r["fires_on"]) for r in rows),
        "kstar_restricted": kstar["k"],
        "kstar_cover": cover,
        "stop_reason": _stop_reason(out["state"], kinds, rec, batch),
        "over_growth": max(0, len(units) - ARM_WITNESS_UNITS),
        "ledger": {
            "budget": rec.budget,
            "spend_units": rec.spend_units,
            "history": list(rec.history),
        },
    }


def arm_look_rows(seed, world, pids=None):
    """Every served id of both families in the world, in index order: FLOOR-a, static PC-A (A0) on cell `a`,
    then TARGETED and SHAM. Report only: a FLOOR-a solve is reported, never a fault."""
    from snn_data_lake.readout import problem_generator_pure as rpg

    rows = []
    for family in rpg.CAPACITY:
        for pid in pids or pg.all_ids(family, world):
            if pids and not pid.startswith(f"gen.{family}."):
                continue
            static = _why_arm(seed, pid, True, None, margin=A4_MARGIN, cell=ARM_CELL)
            row = {
                "seed": seed, "world": world, "family": family, "id": pid,
                "label": ARM_LABEL, "cell": "a, unprotected",
                "floor_a": floor_row(seed, pid, cell=ARM_CELL),
                "static": {"solved": static["solved"], "wrong": static["wrong"],
                           "units": static["units"]},
            }  # fmt: skip
            for name in ARM_ARMS:
                try:
                    row[name] = arm_run(seed, pid, name)
                except (
                    Exception
                ) as fault:  # any loop exception: an INSTRUMENT FAULT row, the run stops
                    rows.append(dict(row, stopped="INSTRUMENT FAULT", fault=repr(fault)[:400]))
                    return rows
            rows.append(row)
    return rows


def arm_look_reading(rows):
    """Per family: each arm's reading counts and admitted sizes, A's stack-ON counts (TARGETED), FLOOR-a and
    static solves, selectivity and k*-cover counts. Report only."""
    out = {}
    for family in sorted({r["family"] for r in rows}):
        fam = [r for r in rows if r["family"] == family and "stopped" not in r]
        entry = {
            "label": ARM_LABEL,
            "cell": "a, unprotected",
            "ids": len(fam),
            "floor_a_solved": sum(bool(r["floor_a"]["floor_solved"]) for r in fam),
            "static_solved": sum(bool(r["static"]["solved"]) for r in fam),
        }
        for name in ARM_ARMS:
            runs = [r[name] for r in fam]
            entry[name] = {
                "readings": dict(collections.Counter(a["reading"] for a in runs)),
                "admitted": dict(collections.Counter(str(a["admitted"]) for a in runs)),
                "over_growth_runs": sum(a["over_growth"] > 0 for a in runs),
                "kstar_cover": sum(bool(a["kstar_cover"]) for a in runs),
                "selective_units": sum(a.get("selective_units", 0) for a in runs),
                "selective_firing_units": sum(a.get("selective_firing_units", 0) for a in runs),
                "units": sum(a["admitted"] for a in runs),
            }
        reach, first, end, flat = 0, [], 0, 0
        for r in fam:
            a = r["TARGETED"]
            grown = [x for x in a["readings"] if x["size"] > 0]
            hit = next((x for x in grown if x["kind"] == "UNRESOLVED"), None)
            if hit is not None:
                reach += 1
                first.append(hit["size"])
                end += a["state"] == "UNRESOLVED"
            elif grown and all(x["kind"] == "CAPACITY" for x in a["readings"]):
                flat += 1
        entry["stack_on"] = {"reach_unresolved": reach, "first_size": first, "end_there": end,
                             "capacity_throughout": flat}  # fmt: skip
        out[family] = entry
    stopped = [r for r in rows if "stopped" in r]
    if stopped:
        out["stopped"] = [{"id": r["id"], "fault": r.get("fault")} for r in stopped]
    return out


def run_arm_look(out, seed, world):
    """The look's command: board FIXTURE seeds inside G3's block only, its own rows file, run once."""
    from snn_data_lake.instruments import growth_campaign as gc

    if not ARM_FIXTURE:
        raise ValueError("the board's FIXTURE seed line is not filled: nothing runs")
    lo, hi = gc.BLOCK
    if not lo <= seed < hi:
        raise ValueError(f"seed {seed} is outside G3's block {lo}-{hi - 1}")
    if (seed, world) not in ARM_FIXTURE:
        raise ValueError(f"({seed}, w{world}) is not one of the look's fixture pairs {ARM_FIXTURE}")
    if "g10-capacity-arm-path-look/" not in str(out):
        raise ValueError("the look writes its own rows file only")
    done = _load(out) if pathlib.Path(out).exists() else []
    if any(r.get("stopped") == "INSTRUMENT FAULT" for r in done):
        raise ValueError(f"{out} holds an INSTRUMENT FAULT row: the run is stopped")
    if any((r["seed"], r["world"]) == (seed, world) for r in done):
        raise ValueError(f"({seed}, w{world}) is already in {out}: never re-run")
    _append(out, arm_look_rows(seed, world))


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


CELLS_A2 = ("a", "protect.full", "fillfreeze", "combined", "frozenfill", PLANT)


def a2_fresh(seed, world, n=None):
    """Amendment 2's fresh rows for one seed: stream A, every cell but the plant, each problem alone as
    generated, and the last problem once more with the other pair of answers."""
    rows = []
    for cell in CELLS_A2[:-1]:
        rows += fresh_rows(seed, world, "A", cell, 0, n=n)
        rows += fresh_rows(seed, world, "A", cell, 0, n=n, switch_last=True)[-1:]
    return rows


def a2_carried(fresh_file, seed, world, n=None):
    """Amendment 2's carried rows for one seed: each cell's stream with the same-answers and the switched
    last problem; the plant on the same-answers stream only. Refuses before the fresh rows are filed."""
    if not pathlib.Path(fresh_file).is_file():
        raise FileNotFoundError(f"{fresh_file}: the fresh rows are filed before any carried row")
    out = []
    for cell in CELLS_A2:
        for switch in (False,) if cell == PLANT else (False, True):
            rows, summary = carried_rows(seed, world, "A", cell, n=n, switch_last=switch)
            summary["stream_form"] = "switched" if switch else "same"
            out += [*rows, summary]
    return out


# ---- amendment 5, Part 1(a): the extra-units fixture look (report only; never called growth) --------

EXTRA_ARM = "BATCH9"  # growth_campaign.run_arm's registered unit arm
# the engine's batch size, read from code, not tuned: through grower.unit_batch, the one live
# batch_size site (one-grower T6b), so the value is column_batch.batch_size's, unchanged
EXTRA_K = unit_batch(EXTRA_ARM, K_PRIMARY)
EXTRA_AT = 4  # the chosen problem's position on stream B (criteria, fixed before the look)
NO_MOVE = 4  # presentations: a drop of 1-3 is single-sitting noise (reviewer B's pin)
COULD_NOT_ADD = "capacity could not be added under the silence rule on reused words"


def silent_units(learner, units, texts):
    """(kept, refused): a unit is kept only if it does not spike on any of `texts` nor on filler-only
    text (the empty text), read through the learner's own encoder and PSP constant."""
    codes = [list(learner.encode(text_features(t, learner.n_in))) for t in (*texts, "")]
    kept = [u for u in units if all(latency(u, c, learner.tau) is None for c in codes)]
    return kept, len(units) - len(kept)


def add_extra_units(learner, pid, seed, *, hold_outputs, held_texts):
    """One batch of EXTRA_K units for `pid` from growth_campaign's targeted source, admitted UNCONDITIONALLY
    (no diagnosis, no ledger) through the existing one-problem port, after the silence rule. The labels
    are G7's fixture admission values. With `hold_outputs` every output weight stays at zero (sham)."""
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.instruments import growth_campaign as gc

    arm = gc.ArmLearner(  # the fixture seed is its own one-seed block (stated in the result)
        learner, pg.problem(pid), seed, hold_outputs=hold_outputs, allowed_block=(seed, seed + 1)
    )
    units, _ = gc.targeted_source(arm)(EXTRA_K)
    kept, refused = silent_units(learner, units, held_texts)
    if kept:
        admission = make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=9000,
        )  # G7's fixture values
        labels, ticket = admission(
            kept, pid, 0, resolve_problem=lambda p: p == pid, known_unit=lambda uid: False
        )
        arm.admit(kept, labels, ticket)
    return {"admitted": len(kept), "refused": refused}


def extra_units_row(seed, world, sitting):
    """Stream B under `combined`, problems 0..EXTRA_AT-1 carried, then the chosen problem sat `plain`, with
    `extra` units (outputs learn) or `sham` units (outputs held at zero). One rebuilt stream per call."""

    def before(learner, i, pid, solved):
        if i != EXTRA_AT or sitting == "plain":
            return {}
        texts = [pg.text(it) for p in solved for it in pg.items(p)]
        return add_extra_units(learner, pid, seed, hold_outputs=sitting == "sham", held_texts=texts)

    rows, summary = carried_rows(seed, world, "B", "combined", n=EXTRA_AT + 1, before_sit=before)
    base = {"seed": seed, "world": world, "sitting": sitting}
    if "crashed" in summary:
        return dict(base, crashed=summary["crashed"])
    chosen = rows[EXTRA_AT]
    return dict(
        base,
        id=chosen["id"],
        cost=chosen["cost"],
        solved=chosen["solved"],
        admitted=chosen.get("admitted"),
        refused=chosen.get("refused"),
        lost_end_solved=sum(r["lost_end"] for r in rows[:EXTRA_AT] if r["solved"]),
        worst_epoch_loss_solved=summary["worst_epoch_loss_solved"],
    )


def extra_units_reading(rows):
    """The criteria's reading, in their order: could not be added, no movement, else moved."""
    by = {(r["seed"], r["sitting"]): r for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    per_seed = {}
    for s in seeds:
        plain, extra, sham = (by[s, k] for k in ("plain", "extra", "sham"))
        per_seed[s] = {
            "plain": plain["cost"],
            "extra": extra["cost"],
            "sham": sham["cost"],
            "extra_minus_plain": extra["cost"] - plain["cost"],
            "extra_minus_sham": extra["cost"] - sham["cost"],
            "admitted": extra["admitted"],
            "refused": extra["refused"],
            "lower": extra["admitted"] > 0 and extra["cost"] <= plain["cost"] - NO_MOVE,
        }
    if all(v["admitted"] == 0 for v in per_seed.values()):
        label = COULD_NOT_ADD
    elif not any(v["lower"] for v in per_seed.values()):
        label = "NO MOVEMENT"
    else:
        label = "MOVED"
    return {"label": label, "per_seed": per_seed}


def extra_units_spikes(seed, world):
    """Addendum 1's count, learning off for the reads: per admitted unit (the `extra` sitting rebuilt), how
    many of the chosen problem's teach texts it spikes on, and the largest absolute change of its output
    weights between admission and the end of the sitting; and whether the `sham` units end at exactly 0."""
    from snn_data_lake.readout.posed_problem import units_from_rows

    def run(sitting):
        seen = {}

        def before(learner, i, pid, solved):
            if i != EXTRA_AT:
                return {}
            texts = [pg.text(it) for p in solved for it in pg.items(p)]
            out = add_extra_units(
                learner, pid, seed, hold_outputs=sitting == "sham", held_texts=texts
            )
            seen.update(
                learner=learner, pid=pid, at_admit=copy.deepcopy(learner._g9_context["units"])
            )
            return out

        carried_rows(seed, world, "B", "combined", n=EXTRA_AT + 1, before_sit=before)
        learner = seen["learner"]
        n = len(learner.responses)
        return (
            seen,
            units_from_rows(learner._g9_context["units"], n),
            units_from_rows(seen["at_admit"], n),
        )

    seen, end, start = run("extra")
    learner, problem = seen["learner"], pg.problem(seen["pid"])
    codes = [
        list(learner.encode(text_features(pg.text(it), learner.n_in)))
        for it in problem.items(seed, "teach")
    ]
    first = {u.unit_id: u for u in start}
    per_unit = [
        {
            "unit_id": u.unit_id,
            "spikes_on": sum(latency(u, c, learner.tau) is not None for c in codes),
            "out_change": max(abs(a - b) for a, b in zip(u.out, first[u.unit_id].out, strict=True)),
        }
        for u in end
    ]
    _, sham_end, _ = run("sham")
    return {
        "seed": seed,
        "world": world,
        "teach_texts": len(codes),
        "admitted": len(per_unit),
        "spiking_units": sum(u["spikes_on"] > 0 for u in per_unit),
        "moved_units": sum(u["out_change"] > 0 for u in per_unit),
        "per_unit": per_unit,
        "sham_outs_zero": all(w == 0.0 for u in sham_end for w in u.out),
        "out_dtype": sorted({type(w).__name__ for u in end for w in u.out}),
    }


def spike_count_reading(per_seed):
    """Addendum 1's outcomes: (i) inert on both seeds, (ii) spike but frozen, (iii) spike and move,
    (iv) the seeds split."""
    if not all(v["sham_outs_zero"] for v in per_seed.values()):
        return {
            "outcome": "ii-b",
            "record": "INSTRUMENT FAULT: sham output weights not exactly 0; look REFUSED",
            "per_seed": {s: v["sham_outs_zero"] for s, v in per_seed.items()},
        }

    def outcome(v):
        if v["spiking_units"] == 0:
            return "i"
        return "iii" if v["moved_units"] else "ii"

    each = {s: outcome(v) for s, v in per_seed.items()}
    kinds = set(each.values())
    if len(kinds) > 1:
        return {"outcome": "iv", "record": "NOT RESOLVED", "per_seed": each}
    kind = kinds.pop()
    record = {
        "i": "COULD NOT BE ADDED: admitted units silent on the chosen problem under the silence rule on "
        "reused words (admitted units inert)",
        "ii": "INSTRUMENT FAULT: look REFUSED; fix and re-run once on the same seeds",
        "iii": "NO MOVEMENT stands as written",
    }[kind]
    return {"outcome": kind, "record": record, "per_seed": each}


# ---- amendment 5, Part 2(a): the certificate-only screen (no unit admitted; not growth) -------------

SCREEN_MULTIPLE = (
    2  # the budget's multiple of the fresh cost (the route line's), fixed in the criteria
)
SCREEN_AT = range(1, 13)  # amendment 4's same-answer problems
KINDS = ("CAPACITY", "SEPARABLE", "UNRESOLVED", "STATE", "STATE+CAPACITY", "DATA")
SAYS = ("CAPACITY", "STATE+CAPACITY")
_WRAPPERS = ("encode", "_deposit", "learn_turn")  # this instrument's per-instance switches


def screen_budget(fresh_cost, n):
    """SCREEN_MULTIPLE x the fresh cost, rounded up to whole epochs of `n`, at least one epoch, at most CAP."""
    epochs = max(1, -(-SCREEN_MULTIPLE * fresh_cost // n))
    return min(CAP, epochs * n)


def learner_digest(learner):
    """sha256 over the learner's learned state as this instrument holds it: every output neuron's weights,
    the consolidation cascade's reference weights, the switches' line sets and the grown port."""
    import hashlib

    cons = learner.stack._cons
    state = {
        "w": [list(n.w) for n in learner.neurons],
        "prev": None if cons is None else [list(r) if r is not None else None for r in cons._prev],
        "active": getattr(learner, "_fixture_active", None),
        "filler": sorted(getattr(learner, "_fixture_filler", ())),
        "held": sorted(getattr(learner, "_fixture_held", ())),
        "port": learner._g9_context,
        "mask": learner._g9_neuron_mask,
    }
    return hashlib.sha256(json.dumps(state, sort_keys=True).encode("ascii")).hexdigest()


_LOCKS = (type(threading.Lock()), type(threading.RLock()))


def _plain_state(x):
    if x is None or type(x) in (bool, int, float, str):
        return x
    if isinstance(x, (list, tuple, collections.deque)):
        return [_plain_state(v) for v in x]
    if isinstance(x, (set, frozenset)):
        return sorted((_plain_state(v) for v in x), key=repr)
    if isinstance(x, dict):
        return sorted(([_plain_state(k), _plain_state(v)] for k, v in x.items()), key=repr)
    if isinstance(x, random.Random):
        return _plain_state(x.getstate())
    if isinstance(x, _LOCKS):  # a composer's mutex: holds no learned value
        return "<lock>"
    if (
        inspect.isfunction(x) and x.__closure__ is None
    ):  # code named by a rule spec, no captured state
        return f"{x.__module__}.{x.__qualname__}"
    slots = [n for c in type(x).__mro__ for n in getattr(c, "__slots__", ()) if n != "__dict__"]
    if (hasattr(x, "__dict__") or slots) and not callable(x):
        fields = dict(vars(x)) if hasattr(x, "__dict__") else {}
        fields.update({n: getattr(x, n) for n in slots if hasattr(x, n)})
        return {"__type__": type(x).__qualname__, **{k: _plain_state(v) for k, v in fields.items()}}
    raise TypeError(
        f"learner_state cannot read {type(x).__qualname__}"
    )  # unknown state is never skipped


def learner_state(learner):
    """The testbed learner's whole state (every attribute, the plasticity stack's rules, the RNG), minus only
    this instrument's own switch closures (`_WRAPPERS`). An unknown value type refuses."""
    return {k: _plain_state(v) for k, v in vars(learner).items() if k not in _WRAPPERS}


def state_digest(state):
    import hashlib

    text = json.dumps(state, sort_keys=True, allow_nan=True)
    return hashlib.sha256(text.encode("ascii")).hexdigest()


def learning_digest(learner):
    """The purity digest, by subtraction (A's condition, Dec 6 02:26Z): learner_state minus exactly the
    encode record (`_fixture_active`, `_fixture_filler`), which `track_active` rewrites on every encode and
    no later computation reads (every testbed deposit encodes its own stimulus first; staged_sleep_bout
    deposits without an encode but never runs on the testbed). The full digest is kept beside it."""
    state = learner_state(learner)
    for name in ("_fixture_active", "_fixture_filler"):
        state.pop(name, None)
    return state_digest(state)


def _bare_fork(learner):
    """A detached copy with this instrument's per-instance switches taken off (their closures point at the
    original learner, so a read through them would write the original's line sets)."""
    from snn_data_lake.growth import capacity_certificate

    fork = capacity_certificate._detached_copy(learner)
    for name in _WRAPPERS:
        vars(fork).pop(name, None)
    return fork


def screen_row(seed, world, i):
    """Problem i of stream B under `combined` after problems 0..i-1 carried: taught to the cap; a detached
    fork is taken when B presentations have been taught; if the scorer's cost exceeds B, the certificate
    diagnoses the fork (teach-split texts and labels, no units, no history)."""
    from snn_data_lake.growth import capacity_certificate

    pid = stream_ids("B", world)[i]
    problem = pg.problem(pid)
    items = problem.items(seed, "teach")
    fresh = _fresh_sit(seed, "combined", pid, "same", 0)["cost"]
    budget = screen_budget(fresh, len(items))
    seen = {"taught": 0}

    def before(learner, j, _pid, _solved):
        if j != i:
            return {}
        seen["learner"], learn = learner, learner.learn_turn

        def counting(utterance, firewall_intent, feedback=None):
            out = learn(utterance, firewall_intent, feedback=feedback)
            seen["taught"] += 1
            if seen["taught"] == budget:
                seen["fork"] = _bare_fork(learner)
            return out

        learner.learn_turn = counting
        return {}

    rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=before)
    base = {"seed": seed, "world": world, "position": i, "id": pid, "fresh_cost": fresh}
    if "crashed" in summary:
        return dict(base, crashed=summary["crashed"])
    learner, row = seen["learner"], rows[i]
    out = dict(
        base,
        budget=budget,
        cost=row["cost"],
        solved=row["solved"],
        kind=None,
        learner_unchanged=None,
        mask_is_none=learner._g9_neuron_mask is None,
    )
    if row["cost"] <= budget:
        return out  # not slowed at this budget
    texts = [pg.text(it) for it in items]
    labels = [problem.label(seed, it) for it in items]
    before_digest = learner_digest(learner)
    kind = capacity_certificate.diagnose(seen["fork"], texts, labels).kind
    out.update(kind=kind, learner_unchanged=learner_digest(learner) == before_digest)
    return out


def screen_reading(rows):
    """The screen's criteria reading (r1)."""
    diagnosed = [r for r in rows if r["kind"] is not None]
    says = [r for r in diagnosed if r["kind"] in SAYS]
    table = {
        side: {
            "solved": sum(r["solved"] for r in group),
            "unsolved": sum(not r["solved"] for r in group),
        }
        for side, group in (
            ("capacity", says),
            ("other", [r for r in diagnosed if r["kind"] not in SAYS]),
        )
    }
    kinds = {k: sum(r["kind"] == k for r in diagnosed) for k in KINDS}
    out = {"diagnosed": len(diagnosed), "kinds": kinds, "table": table}
    if len(diagnosed) < 4:
        return dict(out, label="NOT READABLE", sentence="fewer than 4 diagnosed sittings")
    invisible = all(r["mask_is_none"] for r in rows)
    if not says:
        sentence = (
            "the diagnosis as built does not see this protection (held lines invisible to the "
            "certificate); so a DOES NOT SAY CAPACITY cannot clear the protection either"
            if invisible
            else "the growth rule as built answers incapacity, not cost (two fixture seeds, budget 2 "
            "times fresh)"
        )
        return dict(out, label="DOES NOT SAY CAPACITY", sentence=sentence)
    share = table["capacity"]["solved"] / len(says)
    sentence = f"{share:.0%} of CAPACITY verdicts are on problems solved alone by the cap"
    if share == 1.0:
        sentence += "; the certificate calls slowness capacity"
    if invisible:
        sentence += "; the verdict was reached without seeing the protection that slows the problem"
    return dict(
        out,
        label="SAYS CAPACITY",
        sentence=sentence,
        capacity_solved_alone_share=share,
        capacity_rows=[
            {k: r[k] for k in ("seed", "position", "kind", "cost", "budget", "solved")}
            for r in says
        ],
    )


def protected_row(seed, world, i):
    """The screen's sitting rebuilt; on the fork at the budget, the certificate is asked twice: without
    protection (must equal the screen's verdict) and with `_g9_line_mask` holding the held lines and every
    line idle on all of the problem's teach texts (what `put_back` restores), on a second fork."""
    from snn_data_lake.growth import capacity_certificate

    pid = stream_ids("B", world)[i]
    problem = pg.problem(pid)
    items = problem.items(seed, "teach")
    fresh = _fresh_sit(seed, "combined", pid, "same", 0)["cost"]
    budget = screen_budget(fresh, len(items))
    seen = {"taught": 0}

    def before(learner, j, _pid, _solved):
        if j != i:
            return {}
        seen["learner"], learn = learner, learner.learn_turn

        def counting(utterance, firewall_intent, feedback=None):
            out = learn(utterance, firewall_intent, feedback=feedback)
            seen["taught"] += 1
            if seen["taught"] == budget:
                seen["forks"] = (_bare_fork(learner), _bare_fork(learner))
            return out

        learner.learn_turn = counting
        return {}

    rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=before)
    base = {"seed": seed, "world": world, "position": i, "id": pid, "fresh_cost": fresh}
    if "crashed" in summary:
        return dict(base, crashed=summary["crashed"])
    learner, row = seen["learner"], rows[i]
    out = dict(base, budget=budget, cost=row["cost"], solved=row["solved"], kind=None,
               unprotected_kind=None, verdict=None, learner_unchanged=None)  # fmt: skip
    if row["cost"] <= budget:
        return out
    texts = [pg.text(it) for it in items]
    labels = [problem.label(seed, it) for it in items]
    plain, fork = seen["forks"]
    words = {k for t in texts for k, x in enumerate(text_features(t, fork.n_in)) if x != 0}
    held = set(fork._fixture_held) | (set(range(fork.n_in)) - words)
    fork._g9_line_mask = [k not in held for k in range(fork.n_in)]
    before_digest = learner_digest(learner)
    unprotected = capacity_certificate.diagnose(plain, texts, labels)
    d = capacity_certificate.diagnose(fork, texts, labels)
    if d.kind == "SEPARABLE":
        verdict = "SEPARABLE"
    elif d.log.get("proof"):
        verdict = "NOT SEPARABLE"
    else:
        verdict = "NO SEPARATOR FOUND"
    out.update(kind=d.kind, unprotected_kind=unprotected.kind, verdict=verdict,
               held_lines=len(held), free_lines=fork.n_in - len(held),
               lam_b=d.log.get("lam_b"), residual=d.log.get("residual"),
               learner_unchanged=learner_digest(learner) == before_digest)  # fmt: skip
    return out


# ---- free-line step look (criteria g10-free-step-look-CRITERIA-2026-12-05.md r1, PR 28) -------------
STEP_LABELS = ("STEP", "BOTH", "DISTANCE", "NEITHER")
STEP_EVERY = 8  # S3: the distance re-read every 8 presentations


def step_label(step_ratio, distance_ratio):
    """A's partition: disjoint, every pair in exactly one label."""
    if step_ratio <= 0.5:
        return "STEP" if distance_ratio < 2 else "BOTH"
    return "DISTANCE" if distance_ratio >= 2 else "NEITHER"


def _ratio(carried, fresh):
    if fresh == 0:
        return 1.0 if carried == 0 else float("inf")
    return carried / fresh


def record_deposits(learner, on_presentation=None):
    """A recorder outside the deposit (after put-back and the stabilizers): per deposit, the presentation
    it fell in, the neuron, the step the rule asked for (`learner._last` deltas), the net change, and the
    lines put back at that deposit (held or idle). Changes no weight. Returns the growing log."""
    log, seen = [], {"p": 0}
    deposit, learn = learner._deposit, learner.learn_turn

    def recording(li, code, d):
        before = list(learner.neurons[li].w)
        pinned = set(getattr(learner, "_fixture_held", ())) | _idle(learner)
        learner._last = None
        out = deposit(li, code, d)
        net = [a - b for a, b in zip(learner.neurons[li].w, before, strict=True)]
        asked = (
            list(learner._last[2]) if learner._last and learner._last[0] == li else [0.0] * len(net)
        )
        log.append({
            "p": seen["p"] + 1, "li": li, "asked": asked, "net": net, "pinned": sorted(pinned),
            "pinned_net": max((abs(net[k]) for k in pinned), default=0.0),
            "asked_pinned": sum(abs(asked[k]) for k in pinned),
        })  # fmt: skip
        return out

    def counting(utterance, firewall_intent, feedback=None):
        out = learn(utterance, firewall_intent, feedback=feedback)
        seen["p"] += 1
        if on_presentation is not None:
            on_presentation(seen["p"])
        return out

    learner._deposit, learner.learn_turn = recording, counting
    return log


def nearest_witness(learner, texts, labels):
    """W2 on a fork whose `_g9_line_mask` is set: an LP minimising the largest change on one free line from
    the current weights, every item read right with margin >= READER margin_floor x scale (the certificate's
    floor); the setting is then read by the real reader. W1 beside it: the max-margin witness's margin and
    its largest free-line weight."""
    import numpy as np
    from scipy.optimize import linprog

    from snn_data_lake.growth import capacity_certificate as cc

    held = cc.effective_held(learner)
    a, b, free_idx, w0, offset = cc._protected_rows(learner, texts, labels, held)
    w0f = np.array([w0[k, i] for k, i in free_idx])
    scale = float(max(np.abs(offset).max() if offset.size else 0.0, 1e-300))
    m, nv = cc.READER["margin_floor"] * scale, len(free_idx)
    eye = np.eye(nv)
    a_ub = np.vstack([
        np.hstack([a, np.zeros((len(a), 1))]),
        np.hstack([eye, -np.ones((nv, 1))]),
        np.hstack([-eye, -np.ones((nv, 1))]),
    ])  # fmt: skip
    b_ub = np.concatenate([b - m - a @ w0f, np.zeros(2 * nv)])
    cost = np.zeros(nv + 1)
    cost[-1] = 1.0
    res = linprog(cost, A_ub=a_ub, b_ub=b_ub, bounds=[(None, None)] * nv + [(0, None)],
                  method=cc.READER["method"])  # fmt: skip
    out = {"distance": None, "reader_accepts": False,
           "start_max": float(np.abs(w0f).max()) if nv else 0.0}  # fmt: skip
    if res.status == 0:
        w = w0.copy()
        for j, (k, i) in enumerate(free_idx):
            w[k, i] = w0f[j] + res.x[j]
        probe = cc._detached_copy(learner)
        for li, neuron in enumerate(probe.neurons):
            neuron.w = [float(v) for v in w[li]]
        out.update(distance=float(res.x[-1]), setting=[list(map(float, row)) for row in w],
                   reader_accepts=[probe.route_text(t) for t in texts] == list(labels))  # fmt: skip
    sep = cc._protected_witness(learner, texts, labels, held)
    if sep is not None:
        wf = np.array([sep.weights[k][i] for k, i in free_idx])
        out.update(witness_margin=float((b - a @ wf).min()) if len(a) else None,
                   witness_max=float(np.abs(wf).max()) if nv else 0.0)  # fmt: skip
    return out


def _step_begin(learner, texts, labels, words):
    """At a sitting's first presentation: W1/W2 on a bare fork, then the recorder (S1) and S3 every
    STEP_EVERY presentations. Reads are on forks with the learner's digest checked around each."""
    held = set(getattr(learner, "_fixture_held", ()))
    pinned = held | (set(range(learner.n_in)) - words)
    state = {"free": sorted(words - held), "checks": [], "curve": []}

    def read():
        before = learner_digest(learner)
        fork = _bare_fork(learner)
        fork._g9_line_mask = [k not in pinned for k in range(fork.n_in)]
        out = nearest_witness(fork, texts, labels)
        state["checks"].append(learner_digest(learner) == before)
        return out

    def every(p):
        if p % STEP_EVERY == 0:
            state["curve"].append((p, read()["distance"]))

    state["start"] = read()
    state["log"] = record_deposits(learner, every)
    return state


def _step_end(state, cost, lines):
    """Summaries over the window (deposits in the first `cost` presentations), on the step lines `lines`."""
    window = [r for r in state["log"] if r["p"] <= cost]
    steps = [max((abs(r["net"][k]) for k in lines), default=0.0) for r in window]
    asked_all = sum(abs(x) for r in window for x in r["asked"])
    asked_free = sum(abs(r["asked"][k]) for r in window for k in lines)
    net_free = sum(abs(r["net"][k]) for r in window for k in lines)
    return dict(
        state["start"], cost=cost, free=state["free"], curve=state["curve"], deposits=len(window),
        median_step=statistics.median(steps) if steps else 0.0,
        taken_back_share=sum(r["asked_pinned"] for r in window) / asked_all if asked_all else None,
        net_over_asked_free=net_free / asked_free if asked_free else None,
        pinned_net_max=max((r["pinned_net"] for r in state["log"]), default=0.0),
        digests_ok=all(state["checks"]),
    )  # fmt: skip


def step_row(seed, world, i):
    """Problem i of stream B under `combined`, carried (after 0..i-1) and its fresh twin, read by the same
    code (criteria r1). Step lines = the carried sitting's free lines F, also in the twin when free there."""
    import math

    pid = stream_ids("B", world)[i]
    problem = pg.problem(pid)
    items = problem.items(seed, "teach")
    texts = [pg.text(it) for it in items]
    labels = [problem.label(seed, it) for it in items]
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == i:
            words = {
                k for t in texts for k, x in enumerate(text_features(t, learner.n_in)) if x != 0
            }
            seen["words"], seen["state"] = words, _step_begin(learner, texts, labels, words)
        return {}

    rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=before)
    base = {"seed": seed, "world": world, "position": i, "id": pid}
    if "crashed" in summary:
        return dict(base, crashed=summary["crashed"])
    lines = seen["state"]["free"]
    carried = _step_end(seen["state"], rows[i]["cost"], lines)
    learner = build(seed, "combined")
    _rows_for(learner, pid, "same")
    state = _step_begin(learner, texts, labels, seen["words"])
    twin_free = set(state["free"])
    step_lines = "same lines" if set(lines) <= twin_free else "twin median"
    fresh_cost = gd.sit(learner, pid, seed, CAP, _problem(pid, "same"))["cost"]
    fresh = _step_end(state, fresh_cost, lines if step_lines == "same lines" else sorted(twin_free))
    s_ratio = _ratio(carried["median_step"], fresh["median_step"])
    d_ratio = _ratio(carried["distance"] or 0.0, fresh["distance"] or 0.0)
    observed = carried["cost"] / fresh_cost
    predicted = d_ratio / s_ratio if s_ratio else float("inf")
    explained = None
    if observed != 1 and math.isfinite(predicted) and predicted > 0:
        explained = math.log(predicted) / math.log(observed)
    checks_ok = (
        carried["digests_ok"] and fresh["digests_ok"]
        and carried["pinned_net_max"] == 0.0 and fresh["pinned_net_max"] == 0.0
        and carried["distance"] is not None and fresh["distance"] is not None
    )  # fmt: skip
    return dict(
        base, carried=carried, fresh=fresh, step_lines=step_lines, step_ratio=s_ratio,
        distance_ratio=d_ratio, label=step_label(s_ratio, d_ratio), observed_cost_ratio=observed,
        predicted_cost_ratio=predicted, log_share_explained=explained,
        log_remainder=None if explained is None else 1 - explained, checks_ok=checks_ok,
    )  # fmt: skip


def step_reading(rows, screen):
    """Criteria r1's reading: checks first (each read left the digest alone, put-back lines exactly 0.0,
    carried cost = the screen's), then the 21/24 shares; the step-and-distance model warning beside it."""
    was = {(r["seed"], r["position"]): r["cost"] for r in screen}
    bad = [
        (r["seed"], r["position"]) for r in rows
        if not r.get("checks_ok") or r["carried"]["cost"] != was.get((r["seed"], r["position"]))
    ]  # fmt: skip
    counts = {lab: sum(r.get("label") == lab for r in rows) for lab in STEP_LABELS}
    off = sum(not (0.5 <= r["predicted_cost_ratio"] / r["observed_cost_ratio"] <= 2) for r in rows)
    out = {"rows": len(rows), "counts": counts, "model_off": off, "model_warning": off >= 13}
    if bad:
        return dict(out, label="REFUSED", why=f"check failed at {bad}")
    if counts["STEP"] + counts["BOTH"] >= 21:
        label = "STEP SIZE IS THE CAUSE"
    elif counts["DISTANCE"] + counts["NEITHER"] >= 21:
        label = "STEP SIZE IS NOT THE CAUSE"
    else:
        label = "NOT RESOLVED"
    return dict(out, label=label)


# ---- stabilizer attribution (criteria g10-stabilizer-attribution-CRITERIA-2026-12-05.md r1, PR 28) ---
PARTS = ("short", "meta", "homeo", "intr", "ei", "cons", "naca")
KEEP_CUT, TIE_BAND = 0.8, 0.1


def _pinned_now(learner):
    """The lines `combined`'s put-back restores at this moment (held, plus idle on the current stimulus)."""
    return set(getattr(learner, "_fixture_held", ())) | _idle(learner)


def _parts_off(fork, off):
    st = fork.stack
    for part in off:
        if part == "naca":
            fork.naca = None
        else:
            setattr(st, "_" + part, None)
    st._pre = [a for a in (st._short,) if a is not None]
    st._post = [a for a in (st._homeo, st._intr) if a is not None]


def _probe(fork, why, fired):
    """Wrappers on the FULL fork's own parts (a fork; never the learner): drive vs ceiling, trim, gates."""
    st = fork.stack
    if st._homeo is not None:
        homeo, run = st._homeo, st._homeo.stabilize

        def homeo_probe(ctx):
            i, w, a = ctx["neuron_id"], ctx["weights"], ctx["activity"]
            drive = sum(x * y for x, y in zip(w, a, strict=True))
            why["drive"] = drive
            why["held_drive"] = sum(w[k] * a[k] for k in why["held"])
            why["filler_drive"] = sum(w[k] * a[k] for k in why["filler"])
            out = run(ctx)
            why["ceiling"] = homeo._target[i]
            fired["homeo"] = drive > homeo._target[i]
            return out

        homeo.stabilize = homeo_probe
    if st._ei is not None:
        ei, apply = st._ei, st._ei.apply

        def ei_probe(i, weights, drive):
            out, inh = apply(i, weights, drive)
            why["ei_factor"] = 1.0 - min(ei._max_trim, ei._k * inh)
            fired["ei"] = why["ei_factor"] < 1.0
            return out, inh

        ei.apply = ei_probe
    if st._meta is not None:
        gate = st._meta.gate

        def meta_probe(i):
            g = gate(i)
            why["meta_gate"], fired["meta"] = g, g < 1.0
            return g

        st._meta.gate = meta_probe
    if st._short is not None:
        short = st._short.stabilize

        def short_probe(ctx):
            g0 = ctx["gain"]
            out = short(ctx)
            why["short_gain"] = out["gain"] / g0 if g0 else None
            fired["short"] = out["gain"] < g0
            return out

        st._short.stabilize = short_probe


def replay_deposit(fork, li, code, d, pinned, off=(), held=(), filler=()):
    """The same deposit replayed on a COPY of `fork` (a bare fork taken just before the live deposit) with the
    parts in `off` switched off, then the same lines put back as `put_back` does. Returns the asked step
    (the rule's local deltas after the PRE gain), the net change, the largest move on a put-back line, and
    (FULL only) what each gated part did."""
    from snn_data_lake.growth import capacity_certificate as cc

    f = cc._detached_copy(fork)
    _parts_off(f, off)
    why, fired = {"held": sorted(held), "filler": sorted(filler)}, {}
    if not off:
        _probe(f, why, fired)
    cons = f.stack._cons
    w = list(f.neurons[li].w)
    cas = None if cons is None or cons._cas[li] is None else copy.deepcopy(cons._cas[li])
    f._last = None
    f._deposit(li, code, d)
    asked = list(f._last[2]) if f._last and f._last[0] == li else [0.0] * len(w)
    neuron = f.neurons[li]
    for k in sorted(pinned):
        neuron.w[k] = w[k]
        if cas is not None:
            cons._prev[li][k] = w[k]
            cons._cas[li][k] = cas[k]
    net = [a - b for a, b in zip(neuron.w, w, strict=True)]
    why.pop("held"), why.pop("filler")
    return {"asked": asked, "net": net, "pinned_net": max((abs(net[k]) for k in pinned), default=0.0),
            "fired": fired, "why": why}  # fmt: skip


def record_attribution(learner):
    """Outside the live deposit: before each deposit, a bare fork; FULL and each part off replayed on copies;
    then the live deposit, whose net change is kept for the FULL-equals-live check. Returns the log."""
    log, seen = [], {"p": 0}
    deposit, learn = learner._deposit, learner.learn_turn

    def attributing(li, code, d):
        pinned = _pinned_now(learner)
        held = set(getattr(learner, "_fixture_held", ())) - _idle(learner)
        filler = set(getattr(learner, "_fixture_filler", ()))
        before_digest = learner_digest(learner)
        fork = _bare_fork(learner)
        variants = {"FULL": replay_deposit(fork, li, code, d, pinned, held=held, filler=filler)}
        for part in PARTS:
            variants[part] = replay_deposit(fork, li, code, d, pinned, off=(part,))
        digest_ok = learner_digest(learner) == before_digest
        before = list(learner.neurons[li].w)
        out = deposit(li, code, d)
        live = [a - b for a, b in zip(learner.neurons[li].w, before, strict=True)]
        full = variants["FULL"]
        log.append({
            "p": seen["p"] + 1, "li": li, "digest_ok": digest_ok,
            "live_gap": max(abs(a - b) for a, b in zip(full["net"], live, strict=True)),
            "pinned_net": max(v["pinned_net"] for v in variants.values()),
            "fired": full["fired"], "why": full["why"],
            "classes": {"filler": sorted(filler & pinned), "held": sorted(held),
                        "idle": sorted(pinned - filler - held)},
            "variants": {k: {"asked": v["asked"], "net": v["net"]} for k, v in variants.items()},
        })  # fmt: skip
        return out

    def counting(utterance, firewall_intent, feedback=None):
        out = learn(utterance, firewall_intent, feedback=feedback)
        seen["p"] += 1
        return out

    learner._deposit, learner.learn_turn = attributing, counting
    return log


def attribution_summary(deps, cost, lines):
    """Ratios of sums over the window's deposits (the first `cost` presentations) on the step lines."""
    window = [r for r in deps if r["p"] <= cost]

    def total(name, key):
        return sum(abs(r["variants"][name][key][k]) for r in window for k in lines
                   if name in r["variants"])  # fmt: skip

    names = sorted({n for r in window for n in r["variants"]} - {"FULL"})
    asked, net = total("FULL", "asked"), total("FULL", "net")
    loss = asked - net
    keep, share, pre = {}, {}, {}
    for n in names:
        a_off, n_off = total(n, "asked"), total(n, "net")
        keep[n] = net / n_off if n_off else 1.0
        share[n] = (n_off - net) / loss if loss else 0.0
        pre[n] = asked / a_off if a_off else 1.0
    fired = {
        part: sum(bool(r["fired"].get(part)) for r in window) / len(window) if window else 0.0
        for part in ("homeo", "ei", "meta", "short")
    }
    return {"deposits": len(window), "asked": asked, "net": net, "loss": loss, "keep": keep,
            "post_share": share, "pre_factor": pre, "fired_share": fired,
            "share_sum": sum(share.values())}  # fmt: skip


def named_part(keep_ratio):
    """The carried-specific part with the smallest keep ratio carried/fresh (<= KEEP_CUT); parts within
    TIE_BAND of it are named with it; none = 'none single'."""
    cut = sorted((r, p) for p, r in keep_ratio.items() if r <= KEEP_CUT)
    if not cut:
        return "none single"
    best = cut[0][0]
    return "+".join(sorted(p for r, p in cut if r <= best * (1 + TIE_BAND)))


def attribution_reading(rows):
    """Checks first, then: the same named part on >= 21 of 24 = NAMED; 'none single' >= 21 = INTERACTION."""
    bad = [(r.get("seed"), r.get("position")) for r in rows if not r["checks_ok"]]
    counts = {}
    for r in rows:
        counts[r["named"]] = counts.get(r["named"], 0) + 1
    out = {"rows": len(rows), "counts": counts}
    if bad:
        return dict(out, label="REFUSED", why=f"check failed at {bad}")
    top, n = max(counts.items(), key=lambda kv: kv[1])
    if n >= 21:
        return dict(out, label="INTERACTION" if top == "none single" else "NAMED", named=top)
    return dict(out, label="NOT RESOLVED")


def _attribution_why(deps, cost):
    window = [r for r in deps if r["p"] <= cost]

    def med(key):
        vals = [r["why"][key] for r in window if r["why"].get(key) is not None]
        return statistics.median(vals) if vals else None

    counts = {c: sorted({len(r["classes"][c]) for r in window}) for c in ("filler", "held", "idle")}
    per_line = {}
    for c in ("filler", "held", "idle"):
        tot = sum(abs(r["variants"]["FULL"]["asked"][k]) for r in window for k in r["classes"][c])
        n = sum(len(r["classes"][c]) for r in window)
        per_line[c] = tot / n if n else None
    asked_all = sum(abs(x) for r in window for x in r["variants"]["FULL"]["asked"])
    pinned = sum(abs(r["variants"]["FULL"]["asked"][k]) for r in window
                 for c in ("filler", "held", "idle") for k in r["classes"][c])  # fmt: skip
    return {"drive": med("drive"), "ceiling": med("ceiling"), "held_drive": med("held_drive"),
            "filler_drive": med("filler_drive"), "ei_factor": med("ei_factor"),
            "meta_gate": med("meta_gate"), "short_gain": med("short_gain"),
            "class_counts": counts, "asked_per_line": per_line,
            "taken_back_share": pinned / asked_all if asked_all else None}  # fmt: skip


def attribution_row(seed, world, i):
    """Problem i of stream B under `combined`, carried and its fresh twin: leave-one-out per deposit."""
    pid = stream_ids("B", world)[i]
    problem = pg.problem(pid)
    items = problem.items(seed, "teach")
    texts = [pg.text(it) for it in items]
    seen = {}

    def before(learner, j, _pid, _solved):
        if j == i:
            words = {
                k for t in texts for k, x in enumerate(text_features(t, learner.n_in)) if x != 0
            }
            seen["words"], seen["free"] = words, sorted(words - set(learner._fixture_held))
            seen["log"] = record_attribution(learner)
        return {}

    rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=before)
    base = {"seed": seed, "world": world, "position": i, "id": pid}
    if "crashed" in summary:
        return dict(base, crashed=summary["crashed"])
    lines, cost = seen["free"], rows[i]["cost"]
    learner = build(seed, "combined")
    _rows_for(learner, pid, "same")
    flog = record_attribution(learner)
    fresh_cost = gd.sit(learner, pid, seed, CAP, _problem(pid, "same"))["cost"]
    twin_free = sorted(seen["words"])
    step_lines = "same lines" if set(lines) <= set(twin_free) else "twin median"
    flines = lines if step_lines == "same lines" else twin_free
    arms = {}
    for name, log, c, ln in (
        ("carried", seen["log"], cost, lines),
        ("fresh", flog, fresh_cost, flines),
    ):
        window = [r for r in log if r["p"] <= c]
        arms[name] = dict(attribution_summary(log, c, ln), why=_attribution_why(log, c),
                          digests_ok=all(r["digest_ok"] for r in log),
                          live_gap=max((r["live_gap"] for r in log), default=0.0),
                          pinned_net=max((r["pinned_net"] for r in log), default=0.0),
                          cost=c, window_deposits=len(window))  # fmt: skip
    ca, fr = arms["carried"], arms["fresh"]
    ratio = {
        p: ca["keep"][p] / fr["keep"][p] if fr["keep"][p] else float("inf") for p in ca["keep"]
    }
    checks_ok = all(a["digests_ok"] and a["live_gap"] <= 1e-12 and a["pinned_net"] == 0.0
                    for a in arms.values())  # fmt: skip
    return dict(base, carried=ca, fresh=fr, step_lines=step_lines, keep_ratio=ratio,
                named=named_part(ratio), naca_absent=getattr(learner, "naca", None) is None,
                checks_ok=checks_ok)  # fmt: skip


# ---- cumulative part-off read (criteria g10-cumulative-part-off-CRITERIA-2026-12-05.md r1, PR 28) ----
CUM_ARMS = ("FULL", "ei.reset", "ei.off", "short.off", "cons.off", "ei+cons.off", "all3.off")
CUM_OFF = {
    "ei.off": ("ei",),
    "short.off": ("short",),
    "cons.off": ("cons",),
    "ei+cons.off": ("ei", "cons"),
    "all3.off": ("ei", "short", "cons"),
}


def _canon(obj):
    """Content only (no object identity, unlike pickle's shared-reference memo)."""
    if isinstance(obj, dict):
        return {str(k): _canon(v) for k, v in sorted(obj.items(), key=lambda kv: str(kv[0]))}
    if isinstance(obj, (list, tuple)):
        return [_canon(v) for v in obj]
    if isinstance(obj, float):
        return repr(obj)
    if obj is None or isinstance(obj, (bool, int, str)):
        return obj
    slots = [n for c in type(obj).__mro__ for n in getattr(c, "__slots__", ())]
    if hasattr(obj, "__dict__") or slots:
        fields = dict(vars(obj)) if hasattr(obj, "__dict__") else {}
        fields.update({n: getattr(obj, n) for n in slots if hasattr(obj, n)})
        return {"__class__": type(obj).__name__, **_canon(fields)}
    return type(obj).__name__  # locks and other handles: no content to compare


def _digest_obj(obj):
    import hashlib

    return hashlib.sha256(json.dumps(_canon(obj), sort_keys=True).encode()).hexdigest()


def part_off_arm(learner, arm, seed):
    """Change the learner in place for one arm: parts skipped (state kept aside, never advanced), or the E/I
    controller's state set to a fresh learner's initial state (the one named exception). Returns the parts
    taken off, {name: object}, so the caller can check their state did not move."""
    st = learner.stack
    if arm == "ei.reset":
        vars(st._ei).update(copy.deepcopy(vars(build(seed, "combined").stack._ei)))
        return {}
    parts = CUM_OFF.get(arm, ())
    kept = {part: getattr(st, "_" + part) for part in parts}
    _parts_off(learner, parts)
    return kept


def _part_state(part, obj):
    """The part's state for the unmoved check. For consolidation, `_prev` (the reference weight) is left out:
    `put_back` writes the current weight of every line it puts back into the cascade object it captured at
    build, even while the part is off (a fixture write, not the part advancing); the writes are counted."""
    state = dict(vars(obj))
    if part == "cons":
        state.pop("_prev")
    return state


def _cum_arm(learner, arm, seed, sink):
    sink["start_digest"] = learner_digest(learner)
    kept = part_off_arm(learner, arm, seed)
    sink["kept"] = {
        k: (v, _digest_obj(_part_state(k, v)), copy.deepcopy(getattr(v, "_prev", None)))
        for k, v in kept.items()
    }
    sink["log"] = record_deposits(learner)


def _prev_writes(obj, before):
    if before is None:
        return 0
    return sum(
        a != b for row, was in zip(obj._prev, before, strict=True) if row is not None
        for a, b in zip(row, was or [None] * len(row), strict=True)
    )  # fmt: skip


def _cum_close(sink, cost, solved, lost_end=None, worst=None):
    return {
        "cost": cost, "solved": solved, "lost_end": lost_end, "worst": worst,
        "start_digest": sink["start_digest"],
        "pinned_net": max((r["pinned_net"] for r in sink["log"]), default=0.0),
        "parts_unmoved": all(
            _digest_obj(_part_state(k, v)) == d for k, (v, d, _) in sink["kept"].items()
        ),
        "cons_prev_writes": sum(
            _prev_writes(v, p) for k, (v, _, p) in sink["kept"].items() if k == "cons"
        ),
    }  # fmt: skip


def cumulative_row(seed, world, i, arms=CUM_ARMS):
    """Problem i of stream B under `combined`: each arm re-runs the stream and changes the part in place just
    before sitting i (whole sitting); the fresh twin runs the same arms. Report only."""
    pid = stream_ids("B", world)[i]
    out = {"seed": seed, "world": world, "position": i, "id": pid, "carried": {}, "fresh": {}}
    for arm in arms:
        sink = {}

        def before(learner, j, _pid, _solved, arm=arm, sink=sink):
            if j == i:
                _cum_arm(learner, arm, seed, sink)
            return {}

        rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=before)
        if "crashed" in summary:
            out["carried"][arm] = {"crashed": summary["crashed"]}
            continue
        r = rows[i]
        out["carried"][arm] = _cum_close(sink, r["cost"], r["solved"], r["lost_end"],
                                         summary["worst_epoch_loss_solved"])  # fmt: skip
        learner, sink = build(seed, "combined"), {}
        _rows_for(learner, pid, "same")
        _cum_arm(learner, arm, seed, sink)
        f = gd.sit(learner, pid, seed, CAP, _problem(pid, "same"))
        out["fresh"][arm] = _cum_close(sink, f["cost"], f["cost"] < CAP)
    sides = [a for side in ("carried", "fresh") for a in out[side].values()]
    fresh = out["fresh"]
    out["checks_ok"] = (
        all("crashed" not in a for a in sides)
        and len({a["start_digest"] for a in out["carried"].values()}) == 1
        and all(a["pinned_net"] == 0.0 and a["parts_unmoved"] for a in sides)
        and ("ei.reset" not in fresh or fresh["ei.reset"]["cost"] == fresh["FULL"]["cost"])
    )
    return out


def _cum_sitting(r, arm):
    c_full, c_x = r["carried"]["FULL"]["cost"], r["carried"][arm]["cost"]
    f_full, f_x = r["fresh"]["FULL"]["cost"], r["fresh"][arm]["cost"]
    fresh_cut = (f_full - f_x) / f_full
    fresh_ok = (
        fresh_cut < 0 or fresh_cut < 0.5 * (c_full - c_x) / c_full
    )  # slowing fresh = specific
    excess, excess_x = c_full - f_full, c_x - f_full
    half = excess_x <= 0.5 * excess if excess > 0 else excess_x <= 0
    lost = r["carried"][arm]["lost_end"] or r["carried"][arm]["worst"]
    return c_x <= 2 * f_full and fresh_ok, half and fresh_ok, not lost


def cumulative_reading(rows, screen=None):
    """Z2: checks first; ROUTE (2x fresh + fresh check on >= 21, zero lost on all) read before PARTIAL (half
    the excess + fresh check on >= 21, zero lost on all); singles in CUM_ARMS order before joints."""
    was = {(r["seed"], r["position"]): r["cost"] for r in screen or ()}
    bad = [
        (r["seed"], r["position"]) for r in rows
        if not r["checks_ok"]
        or (screen is not None and r["carried"]["FULL"]["cost"] != was.get((r["seed"], r["position"])))
    ]  # fmt: skip
    levels = {}
    for arm in CUM_ARMS[1:]:
        if not all(arm in r["carried"] for r in rows):
            continue
        reads = [_cum_sitting(r, arm) for r in rows]
        zero = all(k for _, _, k in reads)
        levels[arm] = {
            "route": sum(a for a, _, _ in reads), "partial": sum(b for _, b, _ in reads),
            "zero_lost_all": zero,
        }  # fmt: skip
    out = {"rows": len(rows), "levels": levels}
    if bad:
        return dict(out, label="REFUSED", why=f"check failed at {bad}")
    for level in ("route", "partial"):
        for arm in CUM_ARMS[1:]:
            lv = levels.get(arm)
            if lv and lv[level] >= 21 and lv["zero_lost_all"]:
                return dict(out, label=f"{level.upper()} {arm}")
    return dict(out, label="NONE")


# ---- held values at solve (row 2's forward read, removed after its result PR 28 f0d1518e; the watch stays)
SAVE_REL = (
    1e-9  # save margin = SAVE_REL x output scale (reads are deterministic: repeat difference 0)
)


def _margins_by_item(learner, held):
    """{(pid, item index): margin} over the held problems, read through the class encoder, and the output
    scale (largest absolute drive) for the save margin."""
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    encode = type(learner).encode.__get__(learner)
    out, scale = {}, 0.0
    for pid, form in held:
        for j, it in enumerate(pg.items(pid)):
            code = encode(text_features(pg.text(it), learner.n_in))
            drives = [learner._drive(n, code) for n in learner.neurons]
            drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, code), strict=True)]
            y = learner.responses.index(_label(pid, it, form))
            out[pid, j] = drives[y] - max(d for k, d in enumerate(drives) if k != y)
            scale = max(scale, max(abs(d) for d in drives))
    return out, scale


def held_watch(world, inner=None):
    """A before-sitting hook over amendment 4's stream B: held margins read before every sitting against
    the reference taken at the solve event (`at_solve`, before any post-solve operation), and answers at
    solve compared with answers after the post-solve operations (phase "hold")."""
    pids = stream_ids("B", world)[: len(A4_FORMS)]
    form_of = dict(zip(pids, A4_FORMS, strict=True))
    state = {"held_at": {}, "save_at": {}, "reads": [], "log": None, "answers_at_solve": {},
             "hold_changed": []}  # fmt: skip

    def answers(learner, pid):
        return {(pid, j): learner.route_text(pg.text(it)) for j, it in enumerate(pg.items(pid))}

    def at_solve(learner, i, pid, phase):
        """Held reference values and answers taken at the solve event, before any post-solve operation;
        at "hold" (after them) the answers are compared with those taken at solve."""
        if phase == "solve":
            margins, scale = _margins_by_item(learner, [(pid, form_of[pid])])
            state["held_at"].update(margins)
            state["save_at"].update({k: SAVE_REL * max(scale, 1e-300) for k in margins})
            state["answers_at_solve"].update(answers(learner, pid))
        else:
            now = answers(learner, pid)
            moved = [j for (_p, j), a in now.items() if a != state["answers_at_solve"][pid, j]]
            if moved:
                state["hold_changed"].append({"position": i, "id": pid, "items": moved})

    def before(learner, i, pid, solved):
        if state["log"] is None:
            state["log"], state["learner"] = record_deposits(learner), learner
        held = [(p, form_of[p]) for p in solved]
        m0, scale = _margins_by_item(learner, held)
        for key, m in m0.items():
            state["held_at"].setdefault(key, m)
        save = SAVE_REL * max(scale, 1e-300)
        drop = max((state["held_at"][k] - m - save for k, m in m0.items()), default=float("-inf"))
        state["reads"].append({"position": i, "margin_excess": drop, "save": save,
                               "held_items": len(m0)})  # fmt: skip
        return inner(learner, i, pid, solved) if inner else {}

    before.state, before.at_solve = state, at_solve
    return before


# ---- row 3 (distance half): P-R2 under the grow-when-slow trigger (criteria g10-row3-distance-half-
# CRITERIA-2026-12-06.md r3). Extra units, admitted by the instrument: never named growth.
ROW3_MECHANISM = "P-R2 under the grow-when-slow trigger"
ROW3_ARMS = ("FULL", "J", "J+X", "J+S", "J+O", "PC1", "PC2")
ROW3_PIN = 4  # presentations (one pass)
ROW3_SHARE = 21  # of 24 sittings
ROW3_ORACLE = 0.5  # J+O: the free lines moved halfway to W2 (report only, an oracle)
STREAM_OWED = "stream check owed"


def _unit_phi(unit, code, tau, t_post_g):
    t = latency(unit, code, tau)
    return 0.0 if t is None else math.exp(-(t_post_g - t) / tau)


def _held_list(learner, solved, form_of):
    """[(key, code, answer index)] for every item of every held problem (keys as `_margins_by_item`)."""
    out = []
    for p in solved:
        for j, it in enumerate(pg.items(p)):
            code = list(learner.encode(text_features(pg.text(it), learner.n_in)))
            out.append(((p, j), code, learner.responses.index(_label(p, it, form_of[p]))))
    return out


def _harm(unit, phi, y):
    """The two-sided harm of one unit on one held item: phi x (largest competitor output - answer output),
    floored at 0. The unit's change to that item's margin is at least minus this."""
    return phi * max(0.0, max(o for c, o in enumerate(unit.out) if c != y) - unit.out[y])


def pr2_clip(learner, budget):
    """2(b) condition c/d at every deposit: each budgeted unit's whole output vector is scaled by one factor
    (Dale's sign kept) until every harm is within its allotment. Input weights must be unchanged since
    admission (phi was read then); a moved w_in is recorded and fails the row's check."""
    from dataclasses import replace

    from snn_data_lake.readout.posed_problem import unit_rows, units_from_rows

    ctx = learner._g9_context
    units, new = units_from_rows(ctx["units"], len(learner.responses)), []
    for u in units:
        b = budget.get(u.unit_id)
        if b is not None:
            if tuple(u.w_in) != b["w_in"]:
                b["w_in_moved"] = True
            lam = 1.0
            for _h, phi, y, allot in b["items"]:
                harm = _harm(u, phi, y)
                if harm > allot:
                    lam = min(lam, allot / harm)
            if lam < 1.0:
                u = replace(u, out=tuple(o * lam for o in u.out))
                b["clips"] += 1
        new.append(u)
    ctx["units"] = unit_rows(new)


def _admission(units, pid):
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2, seed=9000,
    )  # G7's fixture values, as the extra-units look  # fmt: skip
    return admission(
        units, pid, 0, resolve_problem=lambda p: p == pid, known_unit=lambda uid: False
    )


def _admit(learner, arm, pid, units):
    labels, ticket = _admission(units, pid)
    arm.admit(units, labels, ticket)
    return labels


def direct_admit(learner, pid, units, *, hold_outputs):
    """Admit `units` by writing the testbed learner's own grown port directly (A+B, 2026-12-06): one
    make_admission ticket through admit_rows, the single append point; outputs eligible unless
    `hold_outputs`. ONE batch per port: the cross-problem carry was removed (A+B, Dec 6; history at PR 44
    761e97a0), so a port that already holds units is refused. On a single problem the result equals
    ArmLearner's install byte for byte. Refuses any learner this instrument's build() did not make: never
    the engine's, never a live one."""
    from snn_data_lake.growth.grown_code import admit_rows
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout.posed_problem import unit_rows

    if learner not in _OWN:
        raise ValueError("direct admission takes only the testbed instrument's own learner (build)")
    ctx, n = learner._g9_context, len(learner.responses)
    if ctx and ctx["units"]:
        raise ValueError("one batch per port: the port already holds units (carry removed)")
    t_post_g = float(gc.T_POST_G)
    if any(t_post_g <= u.window for u in units):
        raise ValueError(f"t_post_g {t_post_g} must follow every grown unit's window")
    labels, ticket = _admission(units, pid)
    segment = admit_rows((), units, labels, ticket)
    learner._g9_context = {
        "problem_id": pid,
        "units": unit_rows(segment),
        "afferents": [[u.unit_id, []] for u in segment],
        "t_post_g": t_post_g,
        "out_eligible": [[not hold_outputs] * n for _ in segment],
    }
    return labels


def _source_arm(learner, pid, seed, hold_outputs):
    """growth_campaign's ArmLearner on a detached FORK (its constructor resets the port, so it never
    touches the learner itself)."""
    from snn_data_lake.growth import capacity_certificate
    from snn_data_lake.instruments import growth_campaign as gc

    fork = capacity_certificate._detached_copy(learner)
    fork._g9_context = None
    return gc.ArmLearner(
        fork, pg.problem(pid), seed, hold_outputs=hold_outputs, allowed_block=(seed, seed + 1)
    )


def _pr2_budget(learner, units, held, slack, tpg, target=None):
    """P-R2's admission rule over candidate units: with `target`, the activity check (spikes on at least
    one target code); zero-slack refusal; each kept unit takes at most half of what remains on each held
    item it fires on (`slack` updated in place). Returns (kept, budget, refused counts)."""
    tau = learner.tau
    filler = list(learner.encode(text_features("", learner.n_in)))
    kept, budget, refused = [], {}, {"inactive": 0, "zero slack": 0}
    for u in units:
        if target is not None and all(latency(u, c, tau) is None for c in target):
            refused["inactive"] += 1
            continue
        over = [(h, phi, y) for h, code, y in held if (phi := _unit_phi(u, code, tau, tpg)) > 0]
        if any(slack[h] <= 0 for h, _, _ in over):
            refused["zero slack"] += 1
            continue
        items = []
        for h, phi, y in over:
            allot = slack[h] / 2
            slack[h] -= allot
            items.append((h, phi, y, allot))
        kept.append(u)
        budget[u.unit_id] = {"items": items, "w_in": tuple(u.w_in), "clips": 0, "w_in_moved": False,
                             "silent": not over and latency(u, filler, tau) is None}  # fmt: skip
    return kept, budget, refused


def _install_clip(learner, budget):
    deposit = learner._deposit

    def clipped(li, code, d):
        out = deposit(li, code, d)
        pr2_clip(learner, budget)
        return out

    learner._deposit = clipped


def pr2_admit(learner, pid, seed, held, slack, *, hold_outputs):
    """One batch of EXTRA_K units from growth_campaign's targeted source, under P-R2: activity check (spikes
    on at least one of the problem's teach texts), zero-slack refusal, each admission taking at most half of
    what remains on each held item it fires on (`slack` is updated in place). The clip is installed on the
    learner's deposit. Returns the report (2f, 2g) and the budget."""
    from snn_data_lake.instruments import growth_campaign as gc

    arm = _source_arm(learner, pid, seed, hold_outputs)
    units = gc.targeted_source(arm)(EXTRA_K)[0]
    target = [list(learner.encode(text_features(t, learner.n_in))) for t in arm.texts]
    kept, budget, refused = _pr2_budget(learner, units, held, slack, arm.t_post_g, target)
    if kept:
        direct_admit(learner, pid, kept, hold_outputs=hold_outputs)
        _install_clip(learner, budget)
    return {"active": len(kept), "refused": refused,
            "silence_pass": sum(b["silent"] for b in budget.values())}, budget  # fmt: skip


def pr2_unit_report(learner, budget, at_admit):
    """2(g): per unit, its bound (allotment) beside its actual harm at the end, the binding item's slack, the
    number of held items it fires on, the quartiles of those allotments, and its largest output change."""
    from snn_data_lake.readout.posed_problem import units_from_rows

    units = {u.unit_id: u for u in units_from_rows(learner._g9_context["units"],
                                                    len(learner.responses))}  # fmt: skip
    rows = []
    for uid, b in sorted(budget.items()):
        u, harms = (
            units[uid],
            [(_harm(units[uid], phi, y), allot) for _h, phi, y, allot in b["items"]],
        )
        allots = sorted(a for _, a in harms)
        rows.append({
            "unit_id": uid, "overlaps": len(harms), "clips": b["clips"], "w_in_moved": b["w_in_moved"],
            "worst_harm_over_bound": max((h / a for h, a in harms), default=0.0),
            "binding_allotment": allots[0] if allots else None,
            "allotment_quartiles": [statistics.quantiles(allots, n=4) if len(allots) > 1 else allots],
            "out_change": max(abs(a - c) for a, c in zip(u.out, at_admit[uid], strict=True)),
        })  # fmt: skip
    return rows


def _problem_texts(pid, form, seed):
    """Every (text, label) of the problem over its teach, validation and future items, deduplicated."""
    problem, seen = _problem(pid, form) or pg.problem(pid), {}
    for split in ("teach", "validation", "future"):
        for it in problem.items(seed, split):
            seen.setdefault(pg.text(it), problem.label(seed, it))
    return list(seen.items())


def pc_units(learner, pid, form, seed, held_texts, texts=None, cover="wrong"):
    """PC-1 / PC-2's hand-built units: ONE PER ITEM answered wrong now (a single threshold unit cannot single
    out XOR-placed targets such as {bag bet, ear act} against {bag act, ear bet}; amendment for A+B). For each
    target an LP gives input weights and a threshold so the unit reaches threshold at the last step of its
    window on that item and stays below threshold at every step on every other text (the problem's other
    items, every held text, filler-only text). `texts` ([(text, label)]) replaces the problem's own items for a
    caller with no registered Problem (the capacity family's witness). `cover="all"` builds one unit per item
    whatever the learner reads (the why-look's A2 arm only). Returns (units or None if any LP is infeasible,
    report)."""
    import numpy as np
    from scipy.optimize import linprog

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.grown_code import _psp as gpsp
    from snn_data_lake.instruments import growth_campaign as gc

    window, tau, n = gc.TRAIN["window"], learner.tau, learner.n_in
    texts = _problem_texts(pid, form, seed) if texts is None else list(texts)
    wrong = (
        list(texts) if cover == "all" else [(t, y) for t, y in texts if learner.route_text(t) != y]
    )
    report = {"wrong": len(wrong), "feasible": False}
    if not wrong:
        return None, dict(report, why="nothing answered wrong")

    def code(text):
        return list(learner.encode(text_features(text, n)))

    def kernel(text, t):
        return [gpsp(t - r, tau) for r in code(text)]

    units = []
    for j, (target, _y) in enumerate(wrong):
        others = [t for t, _ in texts if t != target] + list(held_texts) + [""]
        rows = [[-v for v in kernel(target, window)] + [1.0, 1.0]]
        rows += [kernel(o, t) + [-1.0, 1.0] for o in others for t in range(1, window + 1)]
        res = linprog([0.0] * (n + 1) + [-1.0], A_ub=np.array(rows), b_ub=np.zeros(len(rows)),
                      bounds=[(-1.0, 1.0)] * n + [(None, None), (0.0, 1.0)], method="highs")  # fmt: skip
        if res.status != 0 or res.x[-1] <= 1e-9:
            return None, dict(report, why=f"no input weights single out wrong item {j}")
        unit = GrownUnit(900_000 + j, tuple(float(v) for v in res.x[:n]), float(res.x[n]), window,
                         1, (0.0,) * len(learner.responses))  # fmt: skip
        if latency(unit, code(target), tau) is None or any(
            latency(unit, code(o), tau) is not None for o in others
        ):
            return None, dict(report, why=f"LP unit for wrong item {j} misfires on the exact read")
        units.append((unit, target, learner.responses.index(_y)))
    return units, dict(report, feasible=True, units=len(units))


def _plant_outputs(learner, unit, target, y, margin=1e-6):
    """LP 2 (PC-1): the smallest non-negative outputs that make the unit's target right, with margin
    `margin` x the largest absolute drive on it (1e-6 as built; the why-look's A4 passes its own)."""
    import numpy as np
    from scipy.optimize import linprog

    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    n_l, code = len(learner.responses), list(learner.encode(text_features(target, learner.n_in)))
    phi = _unit_phi(unit, code, learner.tau, gc.T_POST_G)
    base = [learner._drive(nr, code) + g for nr, g in
            zip(learner.neurons, chat_grown_drives(learner, code), strict=True)]  # fmt: skip
    eps = margin * max(max(abs(b) for b in base), 1e-300)
    rows, rhs = [], []
    for c in range(n_l):
        if c != y:  # base[y] + phi out[y] - base[c] - phi out[c] >= eps
            row = [0.0] * n_l
            row[y], row[c] = -phi, phi
            rows.append(row)
            rhs.append(base[y] - base[c] - eps)
    res = linprog([1.0] * n_l, A_ub=np.array(rows), b_ub=np.array(rhs),
                  bounds=[(0.0, None)] * n_l, method="highs")  # fmt: skip
    return None if res.status != 0 else tuple(float(v) for v in res.x)


def install_pc(learner, pid, seed, units, held, slack, *, planted):
    """Admit the PC units through the one-problem port (G7's admission reads each unit's role off its Dale
    sign), under the SAME P-R2 admission and clip as judged units (A+B): a PC unit refused for zero slack, or
    clipped later (budget clips > 0, read after the sitting), means "bound too tight for the control" and
    the read is REFUSED as blind; the clip is never loosened for the control. PC-1's outputs are planted and
    held (they do not learn); PC-2's start at 0 and learn. Returns (report, budget)."""
    from dataclasses import replace

    from snn_data_lake.instruments import growth_campaign as gc

    ready = []
    for unit, target, y in units:
        out = _plant_outputs(learner, unit, target, y) if planted else unit.out
        if out is None:
            return {"installed": False, "why": "no planted outputs correct a target"}, {}
        ready.append(replace(unit, out=out))
    kept, budget, refused = _pr2_budget(learner, ready, held, slack, gc.T_POST_G)
    if len(kept) < len(ready):
        return {
            "installed": False,
            "why": "bound too tight for the control",
            "refused": refused,
        }, {}
    direct_admit(learner, pid, kept, hold_outputs=planted)
    _install_clip(learner, budget)
    return {"installed": True, "pc_units": len(kept), "k": EXTRA_K}, budget


def _move_halfway(learner, seed, pid, form, solved, form_of):
    """J+O (oracle): the free lines moved ROW3_ORACLE of the way to the step look's nearest witness W2."""
    texts = [pg.text(it) for it in pg.items(pid)]
    labels = [_label(pid, it, form) for it in pg.items(pid)]
    words = {k for t in texts for k, x in enumerate(text_features(t, learner.n_in)) if x != 0}
    held = set(getattr(learner, "_fixture_held", ()))
    pinned = held | (set(range(learner.n_in)) - words)
    fork = _bare_fork(learner)
    fork._g9_line_mask = [k not in pinned for k in range(fork.n_in)]
    w2 = nearest_witness(fork, texts, labels)
    if w2.get("setting") is None:
        return {"distance_start": w2["distance"], "moved": False}
    for li, neuron in enumerate(learner.neurons):
        for k in sorted(words - held):
            neuron.w[k] += ROW3_ORACLE * (w2["setting"][li][k] - neuron.w[k])
    return {"distance_start": w2["distance"], "moved": True}


def _row3_arm(seed, world, i, arm):
    pids = stream_ids("B", world)[: len(A4_FORMS)]
    form_of = dict(zip(pids, A4_FORMS, strict=True))
    seen = {}

    def inner(learner, j, pid, solved):
        if j != i:
            return {}
        seen["learner"], seen["solved"] = learner, list(solved)
        if arm != "FULL":
            part_off_arm(learner, "ei+cons.off", seed)  # J: the cumulative read's joint arm
        if arm in ("J+X", "J+S"):
            st = watch.state
            slack = {k: st["held_at"][k] - st["save_at"][k] for k in st["held_at"]}
            held = _held_list(learner, solved, form_of)
            report, budget = pr2_admit(learner, pid, seed, held, slack, hold_outputs=arm == "J+S")
            seen.update(report=report, budget=budget, slack=slack, at_admit={
                u.unit_id: tuple(u.out) for u in __import__(
                    "snn_data_lake.readout.posed_problem", fromlist=["x"]
                ).units_from_rows(learner._g9_context["units"], len(learner.responses))
            } if learner._g9_context else {})  # fmt: skip
        elif arm == "J+O":
            seen["oracle"] = _move_halfway(learner, seed, pid, form_of[pid], solved, form_of)
        elif arm in ("PC1", "PC2"):
            held_texts = [pg.text(it) for p in solved for it in pg.items(p)]
            units, info = pc_units(learner, pid, form_of[pid], seed, held_texts)
            seen["pc"] = dict(info, k=EXTRA_K)
            if units is not None:
                st = watch.state
                slack = {k: st["held_at"][k] - st["save_at"][k] for k in st["held_at"]}
                report, budget = install_pc(learner, pid, seed, units,
                                            _held_list(learner, solved, form_of), slack,
                                            planted=arm == "PC1")  # fmt: skip
                seen["pc"].update(report)
                seen["pc_budget"] = budget
        return {}

    watch = held_watch(world, inner)
    rows, summary = carried_rows(seed, world, "B", "combined", n=i + 1, before_sit=watch,
                                 at_solve=watch.at_solve)  # fmt: skip
    if "crashed" in summary:
        return {"crashed": summary["crashed"]}
    learner, st = seen["learner"], watch.state
    held = [(p, form_of[p]) for p in seen["solved"]]
    margins, _ = _margins_by_item(learner, held)
    out = {
        "cost": rows[i]["cost"], "solved": rows[i]["solved"],
        "lost_end": sum(r["lost_end"] for r in rows[:i] if r["solved"]),
        "worst": summary["worst_epoch_loss_solved"],
        "margin_floor": min((margins[k] - st["save_at"][k] for k in margins), default=None),
        "hold_changed": st["hold_changed"],
    }  # fmt: skip
    for key in ("report", "oracle"):
        if key in seen:
            out[key] = seen[key]
    if "pc" in seen:
        out.update(seen["pc"])
        if any(b["clips"] for b in seen.get("pc_budget", {}).values()):
            out.update(installed=False, why="bound too tight for the control")
    if "budget" in seen:
        out["units"] = pr2_unit_report(learner, seen["budget"], seen["at_admit"])
        out["zero_slack_items"] = sum(v <= 0 for v in seen["slack"].values())
        if arm == "J+S":
            from snn_data_lake.readout.posed_problem import units_from_rows

            ctx = learner._g9_context
            out["sham_outs_zero"] = ctx is None or all(
                o == 0.0
                for u in units_from_rows(ctx["units"], len(learner.responses))
                for o in u.out
            )
    return out


HARM_TOL = 1.0 + 8 * sys.float_info.epsilon  # A+B: harm over bound above this is a real overshoot


def row3_row(seed, world, i, arms=ROW3_ARMS):
    """Problem i of stream B: every arm re-runs the stream and changes the learner just before sitting i."""
    pid = stream_ids("B", world)[i]
    return {"seed": seed, "world": world, "position": i, "id": pid,
            "arms": {a: _row3_arm(seed, world, i, a) for a in arms}}  # fmt: skip


def row3_reading(rows, cum_rows):
    """Criteria r3, in order: checks (FULL and J reproduce the cumulative read; sham outputs at 0; w_in never
    moved; no crash) -> PC-1 (cost below J on 21 of 24, an infeasible PC-1 counts as not met) or REFUSED as
    blind -> HARMS RETENTION -> COULD NOT ADD USABLE UNITS -> the shortening count. The one-sitting label is
    never stated alone: the stream check is owed (L2), so the result reports the count and no label."""
    cum = {(r["seed"], r["position"]): r["carried"] for r in cum_rows}
    bad = []
    for r in rows:
        a, c = r["arms"], cum.get((r["seed"], r["position"]))
        if any("crashed" in v for v in a.values()) or c is None:
            bad.append((r["seed"], r["position"], "crash or no cumulative row"))
            continue
        if a["FULL"]["cost"] != c["FULL"]["cost"] or a["J"]["cost"] != c["ei+cons.off"]["cost"]:
            bad.append((r["seed"], r["position"], "FULL or J does not reproduce"))
        if not a["J+S"].get("sham_outs_zero", True):
            bad.append((r["seed"], r["position"], "sham outputs moved"))
        if any(u["w_in_moved"] for k in ("J+X", "J+S") for u in a[k].get("units", [])):
            bad.append((r["seed"], r["position"], "input weights moved"))
        if any(u.get("worst_harm_over_bound", 0.0) > HARM_TOL
               for k in ("J+X", "J+S") for u in a[k].get("units", [])):  # fmt: skip
            bad.append((r["seed"], r["position"], "clip overshoot past 1 + 8 eps"))
    if bad:
        return {"label": "REFUSED", "why": bad, "mechanism": ROW3_MECHANISM}
    pc1 = [r for r in rows if r["arms"]["PC1"].get("installed")
           and r["arms"]["PC1"]["cost"] < r["arms"]["J"]["cost"]]  # fmt: skip
    out = {"mechanism": ROW3_MECHANISM, "pc1_met": len(pc1), "sittings": len(rows),
           "stream": STREAM_OWED, "k": EXTRA_K,
           "pc_units_by_sitting": {f"{r['seed']}/{r['position']}": r["arms"]["PC1"].get("wrong")
                                   for r in rows},
           "control_exceeds_k": [f"{r['seed']}/{r['position']}" for r in rows
                                 if (r["arms"]["PC1"].get("wrong") or 0) > EXTRA_K]}  # fmt: skip
    tight = [r for r in rows if r["arms"]["PC1"].get("why") == "bound too tight for the control"]
    if tight:
        return dict(out, label="REFUSED", why="bound too tight for the control: the read is blind")
    if len(pc1) < ROW3_SHARE:
        return dict(out, label="REFUSED", why="PC-1 not met: the read is blind")
    harm = [
        (r["seed"], r["position"])
        for r in rows
        for k in ("J+X", "J+S")
        if r["arms"][k]["lost_end"]
        or r["arms"][k]["worst"]
        or r["arms"][k]["hold_changed"]
        or (r["arms"][k]["margin_floor"] is not None and r["arms"][k]["margin_floor"] < 0)
    ]
    if harm:  # fmt: skip
        return dict(out, label="HARMS RETENTION", where=harm)
    readable = [r for r in rows if r["arms"]["J+X"]["report"]["active"] > 0]
    out["readable"] = len(readable)
    if len(readable) < ROW3_SHARE:
        return dict(out, label="COULD NOT ADD USABLE UNITS")
    short = [r for r in readable
             if r["arms"]["J+X"]["cost"] <= r["arms"]["FULL"]["cost"] - ROW3_PIN
             and r["arms"]["J+X"]["cost"] <= r["arms"]["J+S"]["cost"] - ROW3_PIN]  # fmt: skip
    out["shortened"] = len(short)
    out["one_sitting_count_meets_share"] = len(short) >= ROW3_SHARE
    return dict(out, label=STREAM_OWED)


def protected_reading(rows, screen):
    """Criteria r1's reading: checks first (unprotected verdict = the screen's; digests), then the shares."""
    was = {(r["seed"], r["position"]): r["kind"] for r in screen}
    asked = [r for r in rows if r["kind"] is not None]
    bad = [
        (r["seed"], r["position"]) for r in asked
        if r["unprotected_kind"] != was.get((r["seed"], r["position"])) or not r["learner_unchanged"]
    ]  # fmt: skip
    counts = {v: sum(r["verdict"] == v for r in asked) for v in
              ("SEPARABLE", "NOT SEPARABLE", "NO SEPARATOR FOUND")}  # fmt: skip
    out = {"asked": len(asked), "counts": counts}
    if bad:
        return dict(out, label="REFUSED", why=f"check failed at {bad}")
    if counts["SEPARABLE"] >= 21:
        label = "SEPARABLE UNDER PROTECTION"
    elif counts["NOT SEPARABLE"] >= 21:
        label = "NOT SEPARABLE UNDER PROTECTION"
    else:
        label = "NOT RESOLVED"
    proofs = [(r["seed"], r["position"]) for r in asked if r["verdict"] == "NOT SEPARABLE"]
    return dict(out, label=label, positions_with_proof=proofs)


def held_margins(learner, held):
    """Per item of each (pid, form) in `held`, learning off: the drive of its answer minus the largest other
    drive (frozen code plus any grown units), read through the learner's class encoder so the instrument's
    line sets are not written."""
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    encode = type(learner).encode.__get__(learner)
    out = []
    for pid, form in held:
        for it in pg.items(pid):
            code = encode(text_features(pg.text(it), learner.n_in))
            drives = [learner._drive(n, code) for n in learner.neurons]
            drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, code), strict=True)]
            y = learner.responses.index(_label(pid, it, form))
            out.append(drives[y] - max(d for k, d in enumerate(drives) if k != y))
    return out


def margin_walk(seed, world):
    """Stream B under `combined` with amendment 4's forms: before each sitting, the margins of every item of
    every problem held so far (min, median, count, count at or below 0)."""
    pids = stream_ids("B", world)[: len(A4_FORMS)]
    form_of = dict(zip(pids, A4_FORMS, strict=True))
    walk = []

    def before(learner, i, pid, solved):
        m = sorted(held_margins(learner, [(p, form_of[p]) for p in solved]))
        walk.append(
            {
                "seed": seed,
                "position": i,
                "held_problems": len(solved),
                "held_items": len(m),
                "min": m[0] if m else None,
                "median": statistics.median(m) if m else None,
                "at_or_below_0": sum(v <= 0 for v in m),
            }  # fmt: skip
        )
        return {}

    carried_rows(seed, world, "B", "combined", forms=A4_FORMS, before_sit=before)
    return walk


# ---- G10 capacity family, the testbed "bare fails" half (criteria r1, PR 28 fd587198; A+B Dec 6 01:55Z) ----
BF_FIXTURE = ((7, 0), (8900, 1))  # (fixture seed, world): not board seeds, they claim nothing
BF_CELL = (
    "combined"  # nothing is held at problem 0: the cell only fixes the instrument's own learner
)
BF_CAP = CAP  # 320 presentations (80 passes of the 4 items)
assert BF_CAP == 320


def pca_solved(problem, seed, reads):
    """PC-A's one-read rule (r1, A's condition 1): solved = every presentation of the ONE epoch-end validation
    read right, i.e. all 4 items right at that read. Never the stable-run predicate (one read cannot meet it).
    A read without the split's full presentation count is refused (tp.solved)."""
    return tp.solved(problem, seed, "validation", reads)


def floor_row(seed, pid, cell=BF_CELL):
    """FLOOR: a fresh learner taught the cap problem with no growth, up to the cap; solved = the scorer's
    rule (stable run and the future read), as every testbed sitting."""
    from snn_data_lake.instruments import taught_campaign as tc

    problem, learner, last = pg.resolve(pid), build(seed, cell), {}

    def keep(_k, _reader, records):
        last["records"] = [[t, a] for _, t, a in records]

    n = len(problem.items(seed, "teach"))
    out = tc.attempt(
        problem,
        tc.Reader(learner),
        seed,
        BF_CAP // n,
        judge_future=True,
        stop_when_stable=True,
        on_epoch_end=keep,
    )
    solved = bool(out["stable"] and out["future_solved"])
    return {
        "floor_solved": solved,
        # A's fix 1: the proof says no readout setting gets all 4 right, so ANY all-right read is a fault
        "floor_fault": solved or out["max_accuracy"] == 1.0,
        "cap": BF_CAP,
        "epochs_run": out["epochs_run"],
        "max_accuracy": out["max_accuracy"],
        "last_accuracy": out["accuracy_ends"][-1],
        "last_reads": last.get("records"),
    }


def pca_row(seed, pid):
    """PC-A: the id's witness units (built on this seed's fresh learner, silent on every other served id of the
    family's world and on filler) installed through `direct_admit` with outputs HELD; then one pass of the 4
    teach items with learning on, and ONE epoch-end validation read (learning off) judged by `pca_solved`."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import taught_campaign as tc

    family, world, _ = cf.parse(pid)
    problem, learner = pg.resolve(pid), build(seed, BF_CELL)
    its = cf.items(pid)
    others = [t for o in pg.all_ids(family, world) if o != pid for t, _ in cf.items(o)]
    units, report = cf.witness(learner, its, others)
    row = {"hold_outputs": True, "k": cf.k_bound(), "digest_before": learner_digest(learner)}
    if units is None:
        return dict(row, pca_solved=False, units=None, why=report.get("why", "no witness"))
    direct_admit(learner, pid, units, hold_outputs=True)
    row["digest_after_admission"] = learner_digest(learner)
    fires = {}
    for text, _ in its:
        code = list(learner.encode(text_features(text, learner.n_in)))
        fires[text] = [u.unit_id for u in units if latency(u, code, learner.tau) is not None]
    reads = []

    def keep(_k, _reader, records):
        reads.extend((a, problem.label(seed, it)) for it, t, a in _by_text(problem, seed, records))

    tc.attempt(problem, tc.Reader(learner), seed, 1, on_epoch_end=keep)
    return dict(
        row,
        pca_solved=pca_solved(problem, seed, reads),
        units=len(units),
        unit_fires_on_own_texts=fires,
        digest_after=learner_digest(learner),
        reads=[list(r) for r in reads],
    )


def _by_text(problem, seed, records):
    items = {pg.text(it): it for it in problem.items(seed, "teach")}
    return [(items[t], t, a) for _, t, a in records]


def bare_fails_rows(seed, world, pca=None):
    """Every served id of both families in the world, in index order: FLOOR then PC-A. A FLOOR solve stops
    the run at once (INSTRUMENT FAULT, nothing read as data)."""
    from snn_data_lake.readout import problem_generator_pure as rpg

    rows = []
    for family in rpg.CAPACITY:
        for pid in pg.all_ids(family, world):
            row = {
                "seed": seed,
                "world": world,
                "family": family,
                "id": pid,
                **floor_row(seed, pid),
            }
            if row["floor_fault"]:
                rows.append(dict(row, stopped="INSTRUMENT FAULT"))
                return rows
            rows.append({**row, **(pca or pca_row)(seed, pid)})
    return rows


def bare_fails_reading(rows, fixture=None):
    """INSTRUMENT FAULT: any FLOOR solve or any all-right FLOOR read. BLIND: any single (seed, id) PC-A not solved (all-or-nothing).
    BOTH HALVES SHOWN: every served id of both families on both fixture pairs, FLOOR unsolved and PC-A
    solved. INCOMPLETE: rows missing."""
    from snn_data_lake.readout import problem_generator_pure as rpg

    if any(r.get("floor_fault") or r.get("floor_solved") for r in rows):
        return {"label": "INSTRUMENT FAULT", "rows": len(rows)}
    want = {
        (seed, pid)
        for seed, world in (fixture or BF_FIXTURE)
        for family in rpg.CAPACITY
        for pid in pg.all_ids(family, world)
    }
    blind = [(r["seed"], r["id"]) for r in rows if not r.get("pca_solved")]
    if blind:
        return {"label": "BLIND", "rows": len(rows), "blind": blind}
    if {(r["seed"], r["id"]) for r in rows} != want or len(rows) != len(want):
        return {"label": "INCOMPLETE", "rows": len(rows), "expected": len(want)}
    return {"label": "BOTH HALVES SHOWN", "rows": len(rows)}


def run_bare_fails(out, seed, world):
    """The run command: fixture pairs only; every row written. A fault already in ROWS stops every later
    pair, and a pair whose rows are present is never run again (A's fix 2)."""
    if (seed, world) not in BF_FIXTURE:
        raise ValueError(f"({seed}, w{world}) is not a fixture pair of criteria r1 {BF_FIXTURE}")
    done = _load(out) if pathlib.Path(out).exists() else []
    if any(r.get("stopped") == "INSTRUMENT FAULT" for r in done):
        raise ValueError(f"{out} holds an INSTRUMENT FAULT row: the run is stopped")
    if any((r["seed"], r["world"]) == (seed, world) for r in done):
        raise ValueError(f"({seed}, w{world}) is already in {out}: never re-run")
    _append(out, bare_fails_rows(seed, world))


# ---- G10 capacity PC-A why-look (criteria r0, PR 28 252da20b; A+B Dec 6 02:06Z): REPORT ONLY ---------------
def item_margin(learner, text, label):
    """The label's drive minus the largest other drive, grown drives included (the sum _argmax_label takes)."""
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    code = list(learner.encode(text_features(text, learner.n_in)))
    drives = [learner._drive(nr, code) for nr in learner.neurons]
    if learner._g9_context is not None:
        drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, code), strict=True)]
    k = learner.responses.index(label)
    return drives[k] - max(d for j, d in enumerate(drives) if j != k)


A4_MARGIN = 0.1  # A's pre-written margin rule, fixed (A+B ruled M, 02:13Z)
A4_TOL = 1e-6  # one-sided relative tolerance on A4's bound (A+B 02:15Z): met iff margin >= bound x (1 - tol)
WHY_A4 = True  # A+B ruled M (02:13Z): A4 joins the why-look, report only


def _largest_drive(learner, text):
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    code = list(learner.encode(text_features(text, learner.n_in)))
    drives = [learner._drive(nr, code) for nr in learner.neurons]
    if learner._g9_context is not None:
        drives = [a + b for a, b in zip(drives, chat_grown_drives(learner, code), strict=True)]
    return max(abs(d) for d in drives)


def witness_full(learner, items, others, margin=None):
    """A2: one unit per item, all four, with capacity_family.witness's LP, silence rule and planting rule."""
    from dataclasses import replace

    from snn_data_lake.growth.capacity_certificate import _detached_copy
    from snn_data_lake.instruments import capacity_family as cf

    scratch = _detached_copy(learner)
    scratch._g9_context = None
    found, report = pc_units(scratch, "witness", None, 0, list(others), texts=items, cover="all")
    if found is None:
        return None, report
    if len(found) > cf.k_bound():
        return None, dict(report, why=f"{len(found)} units exceed k = {cf.k_bound()}")
    planted = []
    for unit, target, y in found:
        cf._port(scratch, planted)
        if margin is None:
            out = _plant_outputs(scratch, unit, target, y)
        else:
            out = _plant_outputs(scratch, unit, target, y, margin=margin)
        if out is None:
            why = (
                "no planted outputs correct a target"
                if margin is None
                else "no planting meets the margin"
            )
            return None, dict(report, why=why)
        planted.append(replace(unit, out=out))
    return tuple(planted), dict(report, units=len(planted))


class _NoTeach(tp.Reader):
    """A3: the pass's reads run, its teaching calls do nothing."""

    def teach(self, turns, label):
        return None


def _why_arm(seed, pid, full, teach, margin=None, cell=BF_CELL):
    """One arm on its own fresh learner. teach: None = no pass (A0), True = learning on, False = learning off."""
    from snn_data_lake.instruments import capacity_family as cf
    from snn_data_lake.instruments import taught_campaign as tc

    family, world, _ = cf.parse(pid)
    problem, learner = pg.resolve(pid), build(seed, cell)
    its = cf.items(pid)
    others = [t for o in pg.all_ids(family, world) if o != pid for t, _ in cf.items(o)]
    fresh = {t: item_margin(learner, t, y) for t, y in its}
    # A4's bound: margin x the largest absolute drive on the item BEFORE admission (_plant_outputs' own scale)
    bound = {t: (margin or 0.0) * _largest_drive(learner, t) for t, _ in its}
    if full:
        units, report = witness_full(learner, its, others, margin=margin)
    else:
        units, report = cf.witness(learner, its, others)
    if units is None:
        return {"solved": False, "wrong": None, "units": None, "outputs": None, "items": [],
                "why": report.get("why", "no witness")}  # fmt: skip
    direct_admit(learner, pid, units, hold_outputs=True)
    admitted_digest, admitted_pure = learner_digest(learner), learning_digest(learner)
    admitted = {t: item_margin(learner, t, y) for t, y in its}
    reads = []
    if teach is None:
        reads = tp.read_split(problem, seed, "validation", tc.Reader(learner).route)
    else:

        def keep(_k, _reader, records):
            reads.extend(
                (a, problem.label(seed, it)) for it, t, a in _by_text(problem, seed, records)
            )

        reader = tc.Reader(learner) if teach else _NoTeach(learner)
        tc.attempt(problem, reader, seed, 1, on_epoch_end=keep)
    after = {t: item_margin(learner, t, y) for t, y in its}
    items = []
    for text, _ in its:
        code = list(learner.encode(text_features(text, learner.n_in)))
        items.append({
            "text": text,
            "covered": [u.unit_id for u in units if latency(u, code, learner.tau) is not None],
            "margin_fresh": fresh[text],
            "margin_admitted": admitted[text],
            "margin_after": after[text],
            "flipped": admitted[text] > 0 >= after[text],
            # LP output in floats: met within 1e-6 relative (the LP plants the bound exactly)
            "margin_bound_met": admitted[text] >= bound[text] * (1 - A4_TOL) if margin else None,
            "margin_bound": bound[text] if margin else None,
            "margin_tolerance": A4_TOL if margin else None,
        })  # fmt: skip
    return {
        "solved": pca_solved(problem, seed, reads),
        "wrong": sum(a != b for a, b in reads),
        "units": len(units),
        "outputs": [list(u.out) for u in units],
        "items": items,
        "digest_after_admission": admitted_digest,
        "digest_after": learner_digest(learner),
        "learning_digest_after_admission": admitted_pure,
        "learning_digest_after": learning_digest(learner),
    }


def why_row(seed, pid):
    """The four arms of the why-look for one (seed, id)."""
    return {
        "seed": seed,
        "id": pid,
        "A0": _why_arm(seed, pid, False, None),
        "A1": _why_arm(seed, pid, False, True),
        "A2": _why_arm(seed, pid, True, True),
        "A3": _why_arm(seed, pid, False, False),
        **({"A4": _why_arm(seed, pid, True, True, margin=A4_MARGIN)} if WHY_A4 else {}),
    }


def run_why_look(out, seed, world):
    """The why-look command: exposed fixture pairs only, its own rows file, every served id of both families,
    a written pair never re-run, and never the bare-fails rows file."""
    from snn_data_lake.readout import problem_generator_pure as rpg

    if "g10-capacity-bare-fails" in str(out):
        raise ValueError("the why-look never writes the bare-fails rows file")
    if (seed, world) not in BF_FIXTURE:
        raise ValueError(f"({seed}, w{world}) is not an exposed fixture pair {BF_FIXTURE}")
    done = _load(out) if pathlib.Path(out).exists() else []
    if any(r["seed"] == seed for r in done):
        raise ValueError(f"seed {seed} is already in {out}: never re-run")
    _append(out, [why_row(seed, pid) for f in rpg.CAPACITY for pid in pg.all_ids(f, world)])


# ---- bare-fails dated amendment 1: PC-A's construction (A+B Dec 6 02:19Z; criteria amendment 1) ----------
MEASURED_DEPOSIT = 0.031  # the signed why-look's largest one-pass margin move (PR 28 83e0623f)
# four FRESH fixture seeds, two per committed world: SEEDS.md line 106 (49502-49505, marked FIXTURE, owner RSI
# thread, claims nothing; board census found no prior use). Assignment fixed in criteria amendment 1.
BF_A1_FIXTURE = ((49502, 0), (49503, 0), (49504, 1), (49505, 1))


def pca_a1_row(seed, pid):
    """PC-A as amended: full cover, each item planted to 0.1 x its largest drive (A4), the same learning-on
    pass and one-read rule; the static read (A0) on its own fresh learner beside it. An item whose bound is at or
    below the measured deposit never passes silently."""
    static = _why_arm(seed, pid, True, None, margin=A4_MARGIN)
    run = _why_arm(seed, pid, True, True, margin=A4_MARGIN)
    items = [
        dict(it, deposit_ratio=it["margin_bound"] / MEASURED_DEPOSIT) if it["margin_bound"] else it
        for it in run["items"]
    ]
    low = [
        it["text"]
        for it in items
        if it.get("margin_bound") is not None and it["margin_bound"] <= MEASURED_DEPOSIT
    ]
    ok = (
        bool(run["solved"])
        and bool(items)
        and all(it["margin_bound_met"] for it in items)
        and not low
    )
    row = dict(run, items=items, low_margin=low, pca_solved=ok, hold_outputs=True,
               static={"solved": static["solved"], "wrong": static["wrong"]})  # fmt: skip
    if low:
        row["why"] = "MARGIN AT OR BELOW THE MEASURED DEPOSIT"
    return row


def run_bare_fails_a1(out, seed, world):
    """The amendment's command: its own fresh fixture pairs, its own rows file, the same stop rules."""
    if "g10-capacity-bare-fails/" in str(out) or "why-look" in str(out):
        raise ValueError("the amendment writes its own rows file, never an earlier one")
    if (seed, world) not in BF_A1_FIXTURE:
        raise ValueError(
            f"({seed}, w{world}) is not one of the amendment's fixture pairs {BF_A1_FIXTURE}"
        )
    done = _load(out) if pathlib.Path(out).exists() else []
    if any(r.get("stopped") == "INSTRUMENT FAULT" for r in done):
        raise ValueError(f"{out} holds an INSTRUMENT FAULT row: the run is stopped")
    if any((r["seed"], r["world"]) == (seed, world) for r in done):
        raise ValueError(f"({seed}, w{world}) is already in {out}: never re-run")
    _append(out, bare_fails_rows(seed, world, pca=lambda s, p: pca_a1_row(s, p)))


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
    elif command == "fresh2":  # OUT SEED WORLD
        _append(args[0], a2_fresh(int(args[1]), int(args[2])))
    elif command == "carried2":  # FRESH OUT SEED WORLD
        _append(args[1], a2_carried(args[0], int(args[2]), int(args[3])))
    elif command == "read2":  # FRESH CARRIED
        print(json.dumps(k_reading(_load(args[0]), _load(args[1])), indent=1, sort_keys=True))
    elif command == "fresh3":  # OUT SEED WORLD
        _append(args[0], a3_fresh(int(args[1]), int(args[2])))
    elif command == "carried3":  # FRESH OUT SEED WORLD
        _append(args[1], a3_carried(args[0], int(args[2]), int(args[3])))
    elif command == "read3":  # FRESH CARRIED FIRST_SEED COUNT
        seeds = range(int(args[2]), int(args[2]) + int(args[3]))
        print(
            json.dumps(a3_reading(_load(args[0]), _load(args[1]), seeds), indent=1, sort_keys=True)
        )
    elif command == "fresh4":  # OUT SEED WORLD
        _append(args[0], a4_fresh(int(args[1]), int(args[2])))
    elif command == "carried4":  # FRESH OUT SEED WORLD
        _append(args[1], a4_carried(args[0], int(args[2]), int(args[3])))
    elif command == "read4":  # FRESH CARRIED FIRST_SEED COUNT
        seeds = range(int(args[2]), int(args[2]) + int(args[3]))
        print(
            json.dumps(a4_reading(_load(args[0]), _load(args[1]), seeds), indent=1, sort_keys=True)
        )
    elif command == "look5":  # OUT SEED WORLD: the three sittings and the fresh twin's cost
        seed, world = int(args[1]), int(args[2])
        pid = stream_ids("B", world)[EXTRA_AT]
        fresh = _fresh_sit(seed, "combined", pid, "same", 0)
        rows = [extra_units_row(seed, world, s) for s in ("plain", "extra", "sham")]
        _append(args[0], [dict(r, fresh_cost=fresh["cost"]) for r in rows])
    elif command == "spikes5":  # OUT: addendum 1's count on the look's two fixture seeds, read once
        per_seed = {s: extra_units_spikes(s, w) for s, w in ((7, 0), (8900, 1))}
        pathlib.Path(args[0]).write_text(
            json.dumps(
                {"per_seed": per_seed, "reading": spike_count_reading(per_seed)},
                indent=1,
                sort_keys=True,
            ),
            encoding="ascii",
        )
    elif command == "screen5":  # OUT SEED WORLD: positions 1-12 of stream B, one row each
        _append(args[0], [screen_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif command == "readscreen5":  # ROWS
        print(json.dumps(screen_reading(_load(args[0])), indent=1, sort_keys=True))
    elif (
        command == "row3run"
    ):  # OUT SEED WORLD: row 3's arms on the 12 screen sittings (one-sitting)
        _append(args[0], [row3_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif command == "readrow3":  # ROWS CUM_ROWS (the cumulative read's rows)
        print(json.dumps(row3_reading(_load(args[0]), _load(args[1])), indent=1, sort_keys=True))
    elif (
        command == "margins5"
    ):  # OUT SEED WORLD: held-item margins before each sitting (report only)
        _append(args[0], margin_walk(int(args[1]), int(args[2])))
    elif (
        command == "protect5"
    ):  # OUT SEED WORLD: the screen's 12 sittings with the certificate protected
        _append(args[0], [protected_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif (
        command == "step5"
    ):  # OUT SEED WORLD: the 12 screen sittings, carried and fresh twin (report only)
        _append(args[0], [step_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif command == "readstep5":  # ROWS SCREEN_ROWS
        print(json.dumps(step_reading(_load(args[0]), _load(args[1])), indent=1, sort_keys=True))
    elif command == "attr5":  # OUT SEED WORLD: leave-one-out attribution on the 12 screen sittings
        _append(args[0], [attribution_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif command == "readattr5":  # ROWS
        print(json.dumps(attribution_reading(_load(args[0])), indent=1, sort_keys=True))
    elif (
        command == "cum5"
    ):  # OUT SEED WORLD: the cumulative part-off arms on the 12 screen sittings
        _append(args[0], [cumulative_row(int(args[1]), int(args[2]), i) for i in SCREEN_AT])
    elif command == "readcum5":  # ROWS SCREEN_ROWS
        rows, screen = _load(args[0]), _load(args[1])
        print(json.dumps(cumulative_reading(rows, screen), indent=1, sort_keys=True))
    elif command == "readprotect5":  # ROWS SCREEN_ROWS
        print(
            json.dumps(protected_reading(_load(args[0]), _load(args[1])), indent=1, sort_keys=True)
        )
    elif command == "readlook5":  # ROWS
        print(json.dumps(extra_units_reading(_load(args[0])), indent=1, sort_keys=True))
    elif (
        command == "barefails"
    ):  # OUT SEED WORLD: the capacity family's testbed half, fixture pairs only
        run_bare_fails(args[0], int(args[1]), int(args[2]))
    elif (
        command == "whylook"
    ):  # OUT SEED WORLD: the PC-A why-look (report only), exposed pairs only
        run_why_look(args[0], int(args[1]), int(args[2]))
    elif (
        command == "barefailsa1"
    ):  # OUT SEED WORLD: bare-fails amendment 1, its own fixture pairs only
        run_bare_fails_a1(args[0], int(args[1]), int(args[2]))
    elif (
        command == "armlook"
    ):  # OUT SEED WORLD: the arm-path look (report only), board fixture pairs only
        run_arm_look(args[0], int(args[1]), int(args[2]))
    elif command == "readarmlook":  # ROWS
        print(json.dumps(arm_look_reading(_load(args[0])), indent=1, sort_keys=True))
    elif command == "readbarefailsa1":  # ROWS
        print(
            json.dumps(bare_fails_reading(_load(args[0]), BF_A1_FIXTURE), indent=1, sort_keys=True)
        )
    elif command == "readbarefails":  # ROWS
        print(json.dumps(bare_fails_reading(_load(args[0])), indent=1, sort_keys=True))
    elif command == "read":
        m = json.loads(pathlib.Path(args[2]).read_text(encoding="ascii"))
        print(json.dumps(reading(_load(args[0]), _load(args[1]), m), indent=1, sort_keys=True))
    else:
        raise SystemExit(f"unknown command {command!r}")


if __name__ == "__main__":
    main(sys.argv[1:])
