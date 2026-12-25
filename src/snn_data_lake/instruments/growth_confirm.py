# distinct-from: instruments/g9_arms.py -- G9's arms teach a registered order and sleep between problems; this grows one new problem from one saved brain, per unit source
"""G3's growth confirmation, the driver (plan r4, 2026-12-23): does growth help on one new problem?

Per seed, on a port Brain in a throwaway home:
  1. c1d is taught with growth (the learned source), then gc.easy without units. That home is saved.
  2. Every arm starts from a copy of it. The earlier problems' held-out answers are read twice, the
     test problem is taught and grown, and they are read again.
  3. The arm's row records the test problem's 12 held-out answers, read once, when its run has ended.

An arm is a pose and, for `planted`, a source put in place of the posed one:
  learned, shuffled, random  the engine's own column source, by name
  none                       random units whose feed columns are all zero, so nothing reaches the reader
                             and the schedule and the restarts stay the same
  planted                    units written by hand on the rule's three words (`planted_units`)
  today                      the trace-trained source, on the new feed and with the restart
  start                      the learned units, all 135 before the first attempt, no restart

Refused by name: a seed that is neither exposed nor claimed, a claimed seed before the freeze, on
uncommitted code or with other arms than its use has, a main seed before its problem's admission passed,
and any arm whose units read labels on a confirmation problem before the freeze or on an exposed seed.
The bare module is the self-check. `--seed N --problem P --out DIR` runs one seed and writes one file;
a main seed also takes `--admission DIR`, the folder with the problem's admission files."""

import argparse
import contextlib
import functools
import glob
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

EXPOSED = range(9900, 9908)  # every design choice was made on these; rehearsal only
#: {problem id: {use: its seeds, in claimed order}}, claimed in one commit with the freeze line below.
#: gc.u is the reserve: its main seeds are gc.m1's, unused if gc.m1 failed its admission
_MAIN = (*range(9140, 9186), *range(9240, 9278))
CLAIMED = {
    "gc.m1": {"admission": tuple(range(9278, 9286)), "main": _MAIN},
    "gc.u": {"admission": tuple(range(9317, 9325)), "main": _MAIN},
    "gc.m1x6": {"report": tuple(range(9325, 9333))},
}
FROZEN = "2026-12-25, g3-growth-loop.md, section 'The growth confirmation is frozen'"

ARMS = ("learned", "none", "random", "shuffled", "planted", "today", "start")
CONTROLS = ("none", "random", "shuffled")
READS_LABELS = ("learned", "shuffled", "today", "start")
#: What a claimed seed is for, and the arms it runs, all of them in one go. `report`: the six-word case
USES = {
    "admission": ("planted", "none", "random"),
    "main": ARMS,
    "report": ("none", "learned", "planted"),
}
CONFIRM = ("gc.m1", "gc.u", "gc.m1x6")  # no label-reading unit meets these before the freeze
EASY = "gc.easy"  # an earlier problem, or the rehearsal's test problem for the label-reading arms

EPOCHS, BATCH, UNITS, T_POST_G = 25, 9, 135, 15.0
K_MAX = 3  # the taught budgets a problem may draw (`growth.grower.taught_values`)
SEEDS_MAIN, SEEDS_LOOK, SEEDS_ADMIT, SEEDS_SOLVED = 84, 42, 8, 60
ALPHA = 0.025
#: The one return row's source, the same in every arm. No problem here teaches it, so the return path is in
#: effect off: rows from taught labels pile up unread signals and slow every attempt (plan r4, section 2)
RETURN_LABEL = "EXPLORE"
#: Amendment (o) of g3-growth-loop.md: every problem of this run opens at the first budget, before any work.
#: The marker row below is written first, so that amendment (h)'s runners refuse the ledger
BUDGET_KIND, BUDGET_RULE = "growth_confirm_budget", "flat first budget (o), not beta"
BETA_SEEDS = range(9000, 9016)  # amendment (h)'s own seeds, never claimed here

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "best_margin": (
        "NOT_A_RULE",
        "A closed-form fit on recorded lines, reported beside the run; updates no weight.",
    ),
}


class ConfirmRefused(ValueError):
    """A run or a verdict refused by name (the message starts with the name)."""


def _need(ok, why):
    if not ok:
        raise ConfirmRefused(why)


def source_digest(root):
    """One sha256 over every source file and compiled module of the package at `root`."""
    digest = hashlib.sha256()
    for path in sorted(p for p in Path(root).rglob("*") if p.suffix in (".py", ".pyd", ".so")):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def code_identity():
    """The code this run is: the commit, whether the package matches it, every source file's bytes, the
    platform and the machine, its name hashed (`harness`: the shared crossing check's own sha)."""
    import platform

    import numpy
    import torch

    from snn_data_lake.instruments.growth_campaign import harness_sha

    root = Path(__file__).resolve().parents[1]

    def git(*args):
        done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        return done.stdout.strip() if done.returncode == 0 else None

    return {
        "commit": git("rev-parse", "HEAD"),
        "clean": git("status", "--porcelain", "--untracked-files=all", "--", ".") == "",
        "source": source_digest(root),
        "harness": harness_sha(),
        "platform": f"{sys.platform} python {sys.version.split()[0]}"
        f" numpy {numpy.__version__} torch {torch.__version__}",
        "machine": hashlib.sha256(platform.node().encode()).hexdigest()[:12],
    }


def _same_code(code):
    now = code_identity()
    if now != code:
        raise PermissionError(f"campaign run VOID: code at start {code!r} is now {now!r}")


def _use(seed, problem_id):
    """What `seed` is claimed for on this problem, or None."""
    uses = [u for u, seeds in CLAIMED.get(problem_id, {}).items() if seed in seeds]
    _need(len(uses) < 2, f"SEED: {seed!r} is claimed twice, for {uses}")
    return uses[0] if uses else None


def check_run(seed, problem_id, arms, admission=()):
    """Refuse a seed, problem or arm this run may not touch, before anything is built. `admission`: the
    rows of the problem's admission, needed for a main seed."""
    _need(problem_id in (*CONFIRM, EASY), f"PROBLEM: {problem_id!r} is not a test problem")
    _need(arms and set(arms) <= set(ARMS), f"ARM: {arms!r} holds an arm outside {ARMS}")
    _need(seed not in BETA_SEEDS, f"SEED: {seed!r} is one of amendment (h)'s own")
    use = _use(seed, problem_id)
    _need(use or seed in EXPOSED, f"SEED: {seed!r} is not claimed for {problem_id}")
    if use is None:
        early = [a for a in arms if a in READS_LABELS and problem_id in CONFIRM]
        _need(not early, f"FREEZE: {early} read labels; on {problem_id} only on a claimed seed")
        return
    _need(FROZEN is not None, f"FREEZE: claimed seed {seed} before the freeze")
    _need(sorted(arms) == sorted(USES[use]), f"ARM: a seed for {use} runs exactly {USES[use]}")
    code = code_identity()
    _need(code["clean"], "CODE: a claimed seed runs on committed code only")
    if use == "main":
        passed = admitted(admission)
        own = all(r["problem"] == problem_id and r["code"] == code for r in admission)
        _need(passed and own, f"ADMISSION: {problem_id} has not passed it under this code")


# ---- the arms ---------------------------------------------------------------------------------------


def planted_units(problem_id, ordinal, count, *, n_out, first_id):
    """The ceiling's units: number i fires when all three words of one combination are there (gc.u: first,
    second and fourth word; else first, second and third). i cycles through the 16 combinations; every
    ninth is inhibitory, as in a grown batch."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout import taught_problems as tp

    words = tp.COMBO_FAMILIES["c1d"]  # the six-word family's first four words too
    third = words["R2" if problem_id == "gc.u" else "R1"]
    window = 6 if problem_id == "gc.m1x6" else 4  # one step past the first word, which is read last
    units = []
    for i in range(ordinal, ordinal + count):
        on = {ip._bucket(w) for w in (words["P"][i >> 1 & 1], words["Q"][i & 1], third[i // 4 % 4])}
        w_in = tuple(float(line in on) for line in range(ip.N_IN))
        sign = -1 if i % BATCH == BATCH - 1 else 1
        units.append(GrownUnit(first_id + i - ordinal, w_in, 1.9, window, sign, (0.0,) * n_out))
    return units


def _planted_source(problem_id, ledger, n_out):
    def source(count):
        ordinal = sum(r["problem_id"] == problem_id for r in ledger.units())
        return planted_units(
            problem_id, ordinal, count, n_out=n_out, first_id=ledger.next_unit_id()
        )

    return source


def pose(brain, problem_id, seed, arm, epochs):
    """(problem, `Grower.pose_taught` keywords) for one arm, or for `bare`: no units at all."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    problem, labels, code = (
        tp.PROBLEMS[problem_id],
        list(brain.brain._ixn.responses),
        "event.v1/raw",
    )
    factory = {
        "problem_id": problem_id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(brain.reservoir.n)],
        "t_post_g": T_POST_G,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
        "reader_code": code,
        "reader_teach": pp.READER_TEACH_RULE,
        "m_r": pp.reader_d1(pp._reader_learner(labels, seed, code)),
        "teach_cap": pp.teach_cap_for(problem_id, seed),
        "reader_band": {
            "form": pp.READER_BAND_FORM,
            "w_max": pp.canonical_out_w_max(len(labels), seed),
        },
    }
    _need(RETURN_LABEL in labels and RETURN_LABEL not in tp.LABELS, "RETURN_LABEL: it is taught")
    back = [{"source": RETURN_LABEL, "sign": 1, "weight": 0.2, "delay": 0}]
    projections = {
        str(i): {"feed": [0.0] * brain.reservoir.n, "return": back} for i in range(UNITS)
    }
    kw = {}
    if arm not in ("none", "bare"):
        projections, kw["feed_law"] = fr.apply_feed_law(
            brain.reservoir, seed, problem_id, BATCH, projections, name="join_law_ordinal.v3"
        )
    source = {
        "learned": "column.v1",
        "start": "column.v1",
        "shuffled": "column.shuffled.v1",
        "random": "column.random.v1",
        "none": "column.random.v1",
    }.get(arm)
    fix = {"check": "four_refits.v1"}
    if source is not None:
        fix["source"] = source
    if arm == "start":
        kw["presize"] = UNITS
    else:
        fix["restart"] = "start_weights.v1"
    if arm != "bare":  # new units reach this problem alone; `bare` has none to limit
        kw["scope"] = {"train": [problem_id], "served": []}
    if problem_id != "c1d":  # c1d opens the brain, and a problem without units cannot
        kw["attempt_first"] = True
    return problem, dict(
        factory=factory,
        teach_schedule=tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(seed, 16 * epochs)
        ),
        projections=projections,
        unit_arm="BATCH9",
        k=BATCH - 1,
        diagnosis=False,
        epochs=epochs,
        growth_fix=fix,
        admission=gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=seed,
        ),
        **kw,
    )


# ---- reads ------------------------------------------------------------------------------------------


def _texts(problem, seed, split):
    from snn_data_lake.readout import taught_problems as tp

    return [tp.combo_text(problem.family, i) for i in problem.items(seed, split)]


def held_answers(brain, problem_id, seed):
    """The answers to `problem_id`'s 12 held-out texts, learning off, each from a reset state."""
    from snn_data_lake.readout import taught_problems as tp

    actor = brain._g9_actors[problem_id]
    texts = _texts(tp.PROBLEMS[problem_id], seed, "future")
    return [actor.read_held([[t, "probe", None]]) for t in texts]


def _truth(problem_id, seed, split):
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.PROBLEMS[problem_id]
    return [tp.LABELS[problem.labelling(*i)] for i in problem.items(seed, split)]


def end_folds(problem, seed):
    """The second check's folds (reviewers A and B): each taught (third, fourth) word pair, held out alone,
    if every word of its texts is still taught without it."""
    from snn_data_lake.readout import taught_problems as tp

    cells = {}
    for item in problem.items(seed, "teach"):
        cells.setdefault(item[2:], set()).add(tp.combo_text(problem.family, item))
    folds = []
    for cell, held in sorted(cells.items()):
        rest = {w for c, texts in cells.items() if c != cell for t in texts for w in t.split()}
        if {w for t in held for w in t.split()} <= rest:
            folds.append(frozenset(held))
    return folds


def end_check(validation, refits):
    """Passed: the 8 validation items right, and all 4 held-out texts of every fold; no fold, no pass."""
    return bool(validation and refits and all(r == 4 for r in refits))


def _lines(actor, texts, units=None):
    """Which lines each text drives, from a reset pool (`units`: read with these in the units' place)."""
    import numpy as np

    from snn_data_lake.readout.posed_problem import reservoir_fork

    rows = []
    for text in texts:
        pool = reservoir_fork(actor.reader.reservoir_of())
        turn = [(text, "probe", None)]
        rows.append(actor._turn_features(pool, turn, actor.reader.learner.tau, {}, units)[0])
    return np.array(rows, float)


def best_margin(taught, truth, held, held_truth):
    """Held-out answers right by the best-margin fit on the taught lines; None: no fit separates them."""
    import numpy as np
    from scipy.optimize import nnls

    sign = np.array([1.0 if y == truth[0] else -1.0 for y in truth])
    signed = taught * sign[:, None]
    a = np.vstack([signed.T, np.ones(len(taught))])
    b = np.zeros(len(a))
    b[-1] = 1.0
    x, _ = nnls(a, b, maxiter=20000)
    if (b - a @ x)[-1] < 1e-9:
        return None
    w = signed.T @ x
    want = np.array([1.0 if y == truth[0] else -1.0 for y in held_truth])
    return int((want * (held @ w) > 0).sum())


@contextlib.contextmanager
def return_signals():
    """Counts, while open, the reads and teaches that any return signal reached (every port, scratch
    copies too). The plan wants none: one voids the run."""
    from snn_data_lake.growth.grown_code import GrownReturnPort

    real, count = GrownReturnPort.context, [0]

    @functools.wraps(real)
    def counted(*a, **k):
        arrivals = real(*a, **k)
        count[0] += any(arrivals.values())
        return arrivals

    GrownReturnPort.context = counted
    try:
        yield count
    finally:
        GrownReturnPort.context = real


# ---- one seed ---------------------------------------------------------------------------------------


def make(seed):
    """The run's brain on the current home, which must be a throwaway one: the only port boot here."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.home import require_isolated_home

    require_isolated_home()
    return make_brain(seed=seed, persist=True, multi_problem_port=True)


def teach(brain, problem_id, seed, arm, epochs, after_attempt=None):
    """Pose one problem and run it until its check passes or its budgets are spent. Returns the loop, its
    ledger record, the schedule and the CPU seconds, the four refits' own share apart."""
    grower = brain.grower
    problem, kw = pose(brain, problem_id, seed, arm, epochs)
    cpu0, checks = time.process_time(), []
    loop = grower.pose_taught(brain, problem, **kw)
    if arm == "planted":  # `loop.source` is where the loop asks for each batch
        n_out = len(brain.brain._ixn.responses)
        loop.source = _planted_source(problem_id, grower.ledger, n_out)
    elif arm == "bare":
        loop.source = lambda count: []
    if after_attempt is not None:
        loop.after_attempt = after_attempt
    refits = loop.learner.four_refits

    @functools.wraps(refits)
    def timed(*a, **k):
        start = time.process_time()
        out = refits(*a, **k)
        checks.append(time.process_time() - start)
        return out

    loop.learner.four_refits = timed
    rec = grower.run(problem_id)
    while arm != "bare" and rec.state == "UNSOLVED" and rec.budgets_drawn < K_MAX:
        grower.ledger.new_teaching(problem_id)
        rec = grower.run(problem_id)
    cost = {"cpu_s": time.process_time() - cpu0, "check_cpu_s": sum(checks)}
    loop.learner.four_refits = refits
    return loop, rec, kw["teach_schedule"], cost


def open_first(brain, seed, problem_ids):
    """Amendment (o): open every problem of the run before the first is taught, on a marked ledger. The
    ledger fixes a budget at the open: the first budget while no problem was solved with growth, else BETA
    times what earlier solves spent. BETA is unset, so the engine refuses a problem opened after one."""
    from snn_data_lake.growth.grower import taught_values
    from snn_data_lake.readout import taught_problems as tp

    ledger = brain.grower.ledger
    ledger.values = taught_values()
    ledger.record_event({"kind": BUDGET_KIND, "budget_rule": BUDGET_RULE})
    for pid in problem_ids:
        ledger.open_problem(pid, tp.PROBLEMS[pid].n_teach_codes(seed))


def budgets(ledger, problem_ids):
    """Each problem's budget, the budgets it drew and the baseline it was opened on, and whether it was
    opened before any problem of the run had a unit, a run or an attempt."""
    events = [r for r in ledger._store.events() if r.get("problem_id") in problem_ids]
    opens = {r["problem_id"]: (i, r) for i, r in enumerate(events) if r.get("op") == "open"}
    work = [
        i
        for i, r in enumerate(events)
        if r.get("kind") == "unit" or r.get("op") in ("run", "spend", "attempt")
    ]
    first = min(work, default=len(events))
    return {
        pid: {
            "budget": opens[pid][1]["budget"],
            "draws": ledger.ledger(pid).budgets_drawn,
            "baseline": opens[pid][1]["baseline"],
            "opened_first": opens[pid][0] < first,
        }
        for pid in problem_ids
    }


def base(seed, epochs, problem_ids, test):
    """Teach the earlier problems on a new brain in the current home, save it, return what passed."""
    brain = make(seed)
    try:
        open_first(brain, seed, (*problem_ids, test))
        done = {}
        for pid in problem_ids:
            arm = "bare" if pid == EASY else "learned"
            with return_signals() as signals:
                _, rec, _, cost = teach(brain, pid, seed, arm, epochs)
            done[pid] = {
                "solved": rec.state == "SOLVED",
                "attempts": rec.attempts,
                "return_signals": signals[0],
                **cost,
            }
        return done
    finally:
        brain.close()


def run_arm(seed, problem_id, arm, epochs, earlier, code):
    """One arm on the saved brain in the current home; its row. `code`: `code_identity()` when the seed
    began; an arm that starts or ends under other code voids the run (with rule D's shared check)."""
    from snn_data_lake.growth.candidate_lifecycle import silence_units
    from snn_data_lake.instruments.g9_recut_run import learning_digest
    from snn_data_lake.instruments.growth_campaign import void_on_crossing
    from snn_data_lake.readout import taught_problems as tp

    _same_code(code)
    problem, truth = tp.PROBLEMS[problem_id], _truth(problem_id, seed, "future")
    brain, first = make(seed), []
    try:
        void_on_crossing(brain, code["harness"])

        def answers():
            before = learning_digest(brain)
            out = {p: held_answers(brain, p, seed) for p in brain._g9_actors}
            still.append(learning_digest(brain) == before)
            return out

        def right():
            got = held_answers(brain, problem_id, seed)
            return [a == t for a, t in zip(got, truth, strict=True)]

        def note_first(loop, epochs, solved):  # B: the all-at-start arm's first 25 epochs
            if not first:
                first.append(sum(right()))
            return True

        still = []
        reads = [answers(), answers()]
        hook = note_first if arm == "start" else None
        with return_signals() as signals:
            loop, rec, schedule, cost = teach(brain, problem_id, seed, arm, epochs, hook)
        reads.append(answers())
        held = [a == t for a, t in zip(reads[-1][problem_id], truth, strict=True)]

        start = time.process_time()
        last = schedule[(rec.attempts - 1) * epochs : rec.attempts * epochs]
        validation = loop.learner.last_check["validation"]
        refits = loop.learner.four_refits(last, end_folds(problem, seed)) if validation else None
        cost["end_check_cpu_s"] = time.process_time() - start

        actor = brain._g9_actors[problem_id]
        own = {r["unit_id"] for r in brain.grower.ledger.units() if r["problem_id"] == problem_id}
        _need(
            {
                u.unit_id
                for u, s in zip(actor.units, actor.population.unit_scopes(), strict=True)
                if s is None or problem_id in s
            }
            == own,
            "SCOPE: the test problem's reader is fed by a unit grown for another problem",
        )
        texts = {s: _texts(problem, seed, s) for s in ("teach", "validation", "future")}
        silent = silence_units(actor.units, [u.unit_id for u in actor.units])
        without = {s: _lines(actor, t, silent) for s, t in texts.items()}
        moved = [abs(_lines(actor, t) - without[s]).astype(bool).sum(1) for s, t in texts.items()]
        _same_code(code)
        return {
            "seed": seed,
            "problem": problem_id,
            "arm": arm,
            "epochs": epochs,
            "rehearsal": seed in EXPOSED,
            "right": all(held),
            "held_out": sum(held),
            "held_out_right": held,
            "stopped": rec.state == "SOLVED",
            "units": len(own),
            "attempts": rec.attempts,
            "last_check": loop.learner.last_check,
            "end_check": {
                "attempt": rec.attempts,
                "validation": validation,
                "refits": refits,
                "passed": end_check(validation, refits),
            },
            **({"first_attempt_held_out": first[0]} if arm == "start" else {}),
            "lines_changed": sum(int(m.sum()) for m in moved) / sum(map(len, moved)),
            "best_margin_held_out": best_margin(
                without["teach"], _truth(problem_id, seed, "teach"), without["future"], truth
            ),
            "earlier": {p: {**e, "reads": [r[p] for r in reads]} for p, e in earlier.items()},
            "read_moved_nothing": all(still),
            "return_signals": signals[0],
            "code": code,
            "budget_rule": BUDGET_RULE,
            "budgets": budgets(brain.grower.ledger, (*earlier, problem_id)),
            "cost": cost,
        }
    finally:
        brain.close()


def run_seed(seed, problem_id, arms=ARMS, *, epochs=EPOCHS, tell=None, admission=()):
    """Every arm of one seed, each from a copy of one saved brain, in throwaway homes."""
    from snn_data_lake.substrate import home

    check_run(seed, problem_id, arms, admission)
    _need(epochs == EPOCHS or seed in EXPOSED, f"EPOCHS: a claimed seed runs {EPOCHS}")
    rows, code = [], code_identity()
    with home.throwaway_home() as saved:
        earlier = base(seed, epochs, ("c1d",) if problem_id == EASY else ("c1d", EASY), problem_id)
        for arm in arms:
            with home.throwaway_home() as own:
                shutil.copytree(saved, own, dirs_exist_ok=True)
                rows.append(run_arm(seed, problem_id, arm, epochs, earlier, code))
            if tell is not None:
                tell(rows[-1])
    return rows


def shared_unit_refusal(seed, *, epochs=EPOCHS, force_solved=False):
    """Plan section 8, point 5, shown once in the rehearsal: a planted unit allowed to reach c1d too is
    refused by the engine. `force_solved` marks c1d solved without a pass (fixtures only)."""
    from snn_data_lake.substrate import home

    _need(seed in EXPOSED, f"SEED: {seed!r}: the refusal is shown on an exposed seed")
    with home.throwaway_home():
        brain = make(seed)
        try:
            open_first(brain, seed, ("c1d", "gc.m1"))
            loop, rec, _, _ = teach(brain, "c1d", seed, "learned", epochs)
            if force_solved and rec.state != "SOLVED":
                loop.learner.on_solved()
            else:
                _need(
                    rec.state == "SOLVED",
                    "C1D_UNSOLVED: only a solved problem refuses a shared unit",
                )
            problem, kw = pose(brain, "gc.m1", seed, "planted", epochs)
            del kw["scope"]  # without a limit a unit reaches every problem on the brain
            loop = brain.grower.pose_taught(brain, problem, **kw)
            n_out = len(brain.brain._ixn.responses)
            loop.source = _planted_source("gc.m1", brain.grower.ledger, n_out)
            try:
                brain.grower.run("gc.m1")
            except ValueError as e:
                return str(e)
            raise ConfirmRefused("SHARED_UNIT_ADMITTED: the engine took a unit that reaches c1d")
        finally:
            brain.close()


# ---- the verdict ------------------------------------------------------------------------------------


def mcnemar(only_a, only_b):
    """Exact one-sided McNemar p that A is right more often, from the seeds only one of them gets."""
    n = only_a + only_b
    return sum(math.comb(n, k) for k in range(only_a, n + 1)) / 2**n


def _table(rows, use, count):
    """({the first `count` seeds claimed for `use`}, {(seed, arm): row}), or a refusal: one row for each of
    those seeds and arms, all from claimed, full-length runs of one problem on one committed code."""
    first = rows[0] if rows else {"problem": None, "code": {"clean": False}}
    claimed = CLAIMED.get(first["problem"], {}).get(use, ())
    seeds, table = claimed[:count], {(r["seed"], r["arm"]): r for r in rows}
    want = {(s, a) for s in seeds for a in USES[use]}
    _need(
        len(seeds) == count and len(rows) == len(table) and set(table) == want,
        f"ROWS: want one row for each arm {USES[use]} on the first {count} seeds claimed for {use}",
    )
    one = all(
        r["problem"] == first["problem"]
        and r["code"] == first["code"]
        and r["epochs"] == EPOCHS
        and not r["rehearsal"]
        for r in rows
    )
    _need(
        one and first["code"]["clean"],
        f"ROWS: want one problem, one committed code version, {EPOCHS} epochs and no rehearsal",
    )
    return seeds, table


def _budget_kept(row):
    """Amendment (o) 2: every problem at the first budget, at most three draws, opened before any work."""
    from snn_data_lake.readout.taught_problems import FIRST_BUDGET

    return row["budget_rule"] == BUDGET_RULE and all(
        b["budget"] == FIRST_BUDGET
        and b["draws"] <= K_MAX
        and b["baseline"] is None
        and b["opened_first"]
        for b in row["budgets"].values()
    )


def _signals(rows):
    return sum(
        r["return_signals"] + sum(e["return_signals"] for e in r["earlier"].values()) for r in rows
    )


def _reads(rows):
    """The three reads of every earlier problem that was solved: two before growth, one after."""
    return [e["reads"] for r in rows for e in r["earlier"].values() if e["solved"]]


def _void(rows):
    """What voids a run whatever its answers: a delivered return signal, any other budget, or answers
    that move without growth."""
    return bool(
        _signals(rows)
        or not all(map(_budget_kept, rows))
        or not all(r["read_moved_nothing"] for r in rows)
        or any(a != b for a, b, _ in _reads(rows))
    )


def _changed(rows):
    """An earlier problem's answer differs after growth."""
    return any(b != c for _, b, c in _reads(rows))


def _sound(rows):
    """Admission, the look and the report stop on rows that would void or fail the run."""
    _need(
        not _void(rows), "VOID: a return signal, another budget, or answers that moved unprompted"
    )
    _need(not _changed(rows), "FAIL: an earlier answer changed after growth")


def _too_small(table, seeds):
    """Learned leads a control by under 2 of `seeds`."""
    right = {a: sum(table[s, a]["right"] for s in seeds) for a in ARMS}
    return any(right["learned"] - right[c] < 2 for c in CONTROLS)


def futility(rows):
    """The one look, after the first 42 seeds: True stops the run (learned leads a control by under 2)."""
    seeds, table = _table(rows, "main", SEEDS_LOOK)
    _sound(rows)
    return _too_small(table, seeds)


def admitted(rows):
    """Admission of a test problem on its own 8 seeds, before any label-reading unit meets it."""
    seeds, table = _table(rows, "admission", SEEDS_ADMIT)
    _sound(rows)
    right = {a: sum(table[s, a]["right"] for s in seeds) for a in USES["admission"]}
    return right["planted"] >= 7 and right["none"] <= 2 and right["random"] <= 2


def _summary(rows):
    from scipy.stats import binomtest

    n, right = len(rows), sum(r["right"] for r in rows)
    low, high = binomtest(right, n).proportion_ci()
    return {
        "right": right,
        "of": n,
        "interval95": [float(low), float(high)],
        "stopped": sum(r["stopped"] for r in rows),
        "wrong_stops": sum(r["stopped"] and not r["right"] for r in rows),
        "end_check_passed": sum(r["end_check"]["passed"] for r in rows),
        "units": sum(r["units"] for r in rows) / n,
        "held_out": sum(r["held_out"] for r in rows) / n,
        "lines_changed": sum(r["lines_changed"] for r in rows) / n,
    }


def report(rows):
    """The six-word case: counts for each arm on its 8 seeds; it decides nothing."""
    seeds, table = _table(rows, "report", SEEDS_ADMIT)
    _sound(rows)
    return {a: _summary([table[s, a] for s in seeds]) for a in USES["report"]}


def verdict(rows):
    """Plan section 7 on all 84 seeds. The first of VOID, FAIL, NOT SHOWN and PASS that applies."""
    seeds, table = _table(rows, "main", SEEDS_MAIN)
    solved = sum(table[s, "none"]["earlier"]["c1d"]["solved"] for s in seeds)
    futile = _too_small(table, seeds[:SEEDS_LOOK])  # a look that says stop binds the verdict
    arms = {a: _summary([table[s, a] for s in seeds]) for a in ARMS}
    p = {}
    for c in CONTROLS:
        pairs = [(table[s, "learned"]["right"], table[s, c]["right"]) for s in seeds]
        p[c] = mcnemar(pairs.count((True, False)), pairs.count((False, True)))
    if _void(rows) or 2 * arms["planted"]["right"] < len(seeds):
        name = "VOID"
    elif _changed(rows):
        name = "FAIL"
    elif futile or solved < SEEDS_SOLVED or max(p.values()) > ALPHA:
        name = "NOT SHOWN"
    else:
        name = "PASS"
    return {
        "verdict": name,
        "p": p,
        "arms": arms,
        "seeds_with_c1d_solved": solved,
        "return_signals": _signals(rows),
        "futile": futile,
        "best_margin_right": [s for s in seeds if table[s, "none"]["best_margin_held_out"] == 12],
    }


# ---- self-check and command line --------------------------------------------------------------------


def _refuses(fn, name):
    try:
        fn()
    except ConfirmRefused as e:
        return str(e).startswith(name)
    return False


def self_check():
    checks = {
        "an unclaimed seed is refused": _refuses(
            lambda: check_run(9100, "gc.m1", ("none",)), "SEED"
        ),
        "learned units on gc.m1 wait for the freeze": _refuses(
            lambda: check_run(9900, "gc.m1", ("learned",)), "FREEZE"
        ),
        "a missing row is refused": _refuses(lambda: verdict([]), "ROWS"),
        "six wins and no loss give p 1/64": mcnemar(6, 0) == 1 / 64,
    }
    for name, ok in checks.items():
        print(f"{'OK' if ok else 'FAIL'} {name}")
    return 0 if all(checks.values()) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--problem", choices=(*CONFIRM, EASY))
    ap.add_argument("--arms", help="for a rehearsal; a claimed seed runs the arms of its use")
    ap.add_argument("--out", help="folder for the seed's file; an existing file is never replaced")
    ap.add_argument("--admission", help="folder with the problem's admission files (main seeds)")
    args = ap.parse_args(argv)
    if args.seed is None:
        return self_check()
    if args.problem is None or args.out is None:
        ap.error("--seed needs --problem and --out")
    path = os.path.join(args.out, f"{args.problem}-{args.seed}.json")
    _need(not os.path.exists(path), f"DONE: {path} exists; a seed is read once")

    def tell(row):
        print(json.dumps({k: row[k] for k in ("seed", "arm", "attempts", "cost")}), flush=True)

    arms = args.arms.split(",") if args.arms else USES[_use(args.seed, args.problem) or "main"]
    admission = []
    for name in glob.glob(os.path.join(args.admission, "*.json")) if args.admission else ():
        with open(name, encoding="utf-8") as f:
            admission += json.load(f)
    rows = run_seed(args.seed, args.problem, tuple(arms), tell=tell, admission=admission)
    with open(path, "x", encoding="utf-8") as f:
        json.dump(rows, f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
