"""One new problem tries the solved problems' sets of units, one after another, before it may grow
(specs/022-unified-brain-arc/evidence/g10-set-grant-DESIGN-1224.md, sections 5 and 14.2 to 14.4). Off by
default: it runs only for a problem posed with `pick_sets`, on throwaway homes.

Growth's own loop makes the four attempts of step 0. `run` is called between the last of them and the
first batch: it ranks the offered sets, then gives each in turn on a copy of the brain (a trial), and
keeps only the attempt that passes a step. `check_tried` is what the first batch needs on record."""

import functools
import hashlib
import itertools
import json
import random

from snn_data_lake.growth.growth_loop import EXAM_TRIES, LedgerError, level_passed, practice_rest

#: the ledger rows of this file. A start row with no result after it is an attempt that was stopped
START_KIND, RANK_KIND, TRY_KIND = "set_start", "set_rank", "set_try"
DROPS_KIND = "set_drops"  # one night in which chat turns dropped the same attempt `DROPS` times
RANK_RULES = {
    "refits": set(),
    "random": {"seed"},
    "given": {"first", "picked"},
}  # and what each needs
QUARTERS = 4
#: practice in pieces: how often a chat turn may drop one attempt before the night is over for it, as many
#: as growth's own discarded trials, and how many such nights in a row end the run by name (A+B 2026-12-29:
#: a brain that was only busy has shown nothing about learning)
DROPS, DISTURBED_NIGHTS = 2 * EXAM_TRIES, 3


def _need(ok, why):
    if not ok:
        raise LedgerError(why)


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


# ---- lesson orders -------------------------------------------------------------------------------
def block(place, attempt, every=False):
    """The number of a lesson order. Growth numbers its own attempts from 1 to 64, step 0's among them,
    so no block here meets one. `every`: the arm that is given all sets at once, in a range of its own."""
    return (2000 if every else 1000) + 10 * place + attempt


def block_epochs(problem, seed, number, epochs):
    """The lessons of one block: every taught text once an epoch, each epoch in an order of its own."""
    (lessons,) = problem.teach_epochs(seed, 1)
    rng = random.Random(f"g10.set-block:{seed}:{number}")
    return [rng.sample(lessons, len(lessons)) for _ in range(epochs)]


# ---- the rule of a step ---------------------------------------------------------------------------
def step_passed(rights):
    """14.2's table on a step's attempts, oldest first (True: every exam text right). False: it ended at its
    second failure. True: the last attempt passes it. None: it needs another attempt."""
    if rights.count(False) >= 2:
        return False
    return True if len(rights) >= EXAM_TRIES and rights[-1] else None


def _rows(ledger, problem_id, kind):
    return [r for r in ledger.events() if r.get("kind") == kind and r["problem_id"] == problem_id]


def _steps(ledger, problem_id):
    """The attempts on record as one list for each step, in the order written."""
    return [
        (step, list(rows))
        for step, rows in itertools.groupby(
            _rows(ledger, problem_id, TRY_KIND), key=lambda r: r["step"]
        )
    ]


def _check_step(rows, step, given, place, every):
    """Each row of one step is the attempt that belongs there: its number, its sets and its block."""
    for attempt, row in enumerate(rows, 1):
        want = (step, place, attempt, given, block(step if every else place, attempt, every))
        got = tuple(row[k] for k in ("step", "place", "attempt", "sets", "block"))
        _need(
            got == want,
            f"SETS_NOT_TRIED: step {step}: attempt {attempt} on record is {got}, not {want}",
        )


def _plan(sets, order, every):
    """(step, its place, the sets it gives) in ranked order. Place: among the offered ones, by name."""
    return [
        (step, 1 + sorted(sets).index(name), sets if every else {name: sets[name]})
        for step, name in enumerate(order, 1)
    ]


def check_tried(ledger, problem_id, sets, every=False):
    """14.4: the problem's first batch of units needs on record: step 0's four attempts, not passed, and
    for each offered set, in ranked order, a step that ended at its second failure."""
    zero = ledger._level_rights(problem_id)
    _need(
        len(zero) == EXAM_TRIES and level_passed(zero) is False,
        f"SETS_NOT_TRIED: step 0 has {zero}, not four attempts that did not pass",
    )
    if not sets:  # FRESH: a brain with no sets
        return
    steps, plan = _steps(ledger, problem_id), _plan(sets, _order(ledger, problem_id, sets), every)
    _need(
        [s for s, _ in steps] == [s for s, _, _ in plan],
        f"SETS_NOT_TRIED: steps {[s for s, _ in steps]} on record, not {[s for s, _, _ in plan]}",
    )
    for (_, rows), (step, place, given) in zip(steps, plan, strict=True):
        _check_step(rows, step, given, place, every)
        rights = [not r["wrong"] for r in rows]
        _need(
            step_passed(rights) is False and step_passed(rights[:-1]) is None,
            f"SETS_NOT_TRIED: step {step} did not end at its second failure: {rights}",
        )


# ---- the ranking (5.1) -----------------------------------------------------------------------------
def _word_groups(problem, seed):
    """{word group: its texts}: the taught texts that share all words but the first two places'."""
    from snn_data_lake.readout.taught_problems import combo_text

    groups = {}
    for item in problem.items(seed, "teach"):
        groups.setdefault(tuple(item[2:]), []).append(combo_text(problem.family, item))
    return groups


def _unbroken(quarters, groups):
    """Whole word groups, four quarters, each word of a quarter also in another one."""
    dealt = [set(q) for q in quarters]
    whole = [[g for g, texts in groups.items() if set(texts) <= q] for q in dealt]
    taught = sorted(t for texts in groups.values() for t in texts)
    words = [{w for t in q for w in t.split()} for q in dealt]
    return (
        len(quarters) == QUARTERS
        and sorted(t for q in quarters for t in q) == taught
        and all(sum(len(groups[g]) for g in w) == len(q) for w, q in zip(whole, dealt))
        and all(
            w <= set().union(*(v for j, v in enumerate(words) if j != k))
            for k, w in enumerate(words)
        )
    )


def quarters(problem, seed):
    """The taught texts in four quarters of whole word groups, redrawn until each word of a quarter is
    taught in another one."""
    groups = _word_groups(problem, seed)
    rng = random.Random(f"g10.set-quarters:{problem.id}:{seed}")
    for _ in range(2_000):
        order = rng.sample(sorted(groups), len(groups))
        dealt = [sorted(t for g in order[k::QUARTERS] for t in groups[g]) for k in range(QUARTERS)]
        if _unbroken(dealt, groups):
            return dealt
    raise LedgerError("QUARTER_BROKEN: no quarters of whole groups keep every word taught")


def _margin(lines, labels):
    """The largest lead, on every taught text, that weights in [-1, 1] on these reader lines give the right
    label over each other one, per active line; 0: none separates them. One row stands for every label
    that is never right. As in the practice (g10/five-word-practice-1223/scripts/fit0.py `lp`)."""
    import numpy as np
    from scipy.optimize import linprog

    names, n = sorted(set(labels)), lines.shape[1]
    rows = []
    for x, y in zip(lines / np.maximum(lines.sum(1), 1)[:, None], map(names.index, labels)):
        for k in range(len(names) + 1):
            if k != y:
                row = np.zeros(n * (len(names) + 1) + 1)
                row[k * n : (k + 1) * n], row[y * n : (y + 1) * n], row[-1] = x, -x, 1
                rows.append(row)
    cost = np.zeros(len(rows[0]))
    cost[-1] = -1
    bounds = [(-1, 1)] * (len(cost) - 1) + [(0, None)]
    done = linprog(cost, A_ub=np.array(rows), b_ub=np.zeros(len(rows)), bounds=bounds)
    _need(done.status == 0, f"SET_RANK: no margin: {done.message}")
    return round(float(done.x[-1]), 6)


def _order(ledger, problem_id, sets):
    """The order the one rank record gives; it names exactly the offered sets."""
    rows = _rows(ledger, problem_id, RANK_KIND)
    _need(rows, "SET_RANK_MISSING: the sets were not ranked")
    _need(len(rows) == 1, "SET_RANK_TWICE: one rank record for one run")
    _need(
        sorted(rows[0]["order"]) == sorted(sets),
        f"SET_RANK_DIFFERS: the rank record names {rows[0]['order']}, the offered sets are "
        f"{sorted(sets)}",
    )
    return rows[0]["order"]


def check_rule(rule, problem_id, sets=None):
    """Refuse an order rule that is not whole. `sets`: the offered ones, for a rule that names sets."""
    known = isinstance(rule, dict) and rule.get("rule") in RANK_RULES
    _need(
        known and set(rule) - {"rule"} == RANK_RULES[rule["rule"]],
        f"SET_RANK_RULE: {rule!r} is not one of {RANK_RULES}",
    )
    if rule["rule"] == "random":
        _need(type(rule["seed"]) is int, f"SET_RANK_RULE: seed {rule['seed']!r} is no whole number")
    if sets is not None and rule["rule"] == "given":
        picked = rule["picked"]
        _need(
            picked["rule"] == "refits"
            and picked["problem_id"] == problem_id
            and sorted(picked["order"]) == sorted(sets)
            and rule["first"] in sets,
            "SET_RANK_DIFFERS: that rank record is not one of these sets",
        )


def _rank(loop, sets, rule, start):
    """The order in which the sets are tried. Ranked once; a restart reads the record."""
    ledger, learner, pid = loop.ledger, loop.learner, loop.problem_id
    if _rows(ledger, pid, RANK_KIND):
        return _order(ledger, pid, sets)
    check_rule(rule, pid, sets)
    name = rule["rule"]
    start("rank")
    row = {"kind": RANK_KIND, "v": 1, "problem_id": pid, "rule": name}
    if name == "random":
        order = random.Random(f"g10.random-pick:{pid}:{rule['seed']}").sample(
            sorted(sets), len(sets)
        )
        row |= {"seed": rule["seed"], "quarters": None, "scores": None}
    elif name == "given":  # the right set first, then the order PICK found on the same saved start
        picked = rule["picked"]
        order = [rule["first"], *(p for p in picked["order"] if p != rule["first"])]
        row |= {"quarters": picked["quarters"], "scores": picked["scores"]}
    else:
        problem, seed = learner.problem, learner.seed
        dealt = quarters(problem, seed)
        _need(
            _unbroken(dealt, _word_groups(problem, seed)),
            "QUARTER_BROKEN: a quarter splits a word group or holds a word taught in no other",
        )
        lessons = block_epochs(problem, seed, "rank", loop.epochs)
        scores = {}
        for p, ids in sets.items():
            right = learner.four_refits(lessons, [frozenset(q) for q in dealt], {p: ids})
            scores[p] = [sum(right), _margin(*learner.lines_with({p: ids}))]
            practice_rest(learner._require_engine()[0]["owner"], long=True)
        order = sorted(scores, key=lambda p: (-scores[p][0], -scores[p][1], p))
        row |= {"quarters": _digest(dealt), "scores": scores}
    ledger.record_event({**row, "order": order})
    return order


# ---- one attempt (5.2, 14.3) -----------------------------------------------------------------------
def check_real(learner, given, lessons):
    """5.2, "was the try real?", read on the copy after the exam and before any row. `given`: the unit ids
    of the step's sets, none at step 0; `lessons`: the block's epochs. How many of the units fire on the
    problem's taught texts."""
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.posed_problem import reader_weights_digest, scoped_feed

    binding, actor = learner._require_engine()
    pid, raw, scopes = learner.problem.id, actor.feed, actor.population.unit_scopes()
    ids = [u.unit_id for u in actor.units]
    heard = sorted(u for u, s in zip(ids, scopes, strict=True) if s is None or pid in s)
    read = scoped_feed(raw, scopes, pid)
    _need(
        heard == sorted(given)
        and all(
            line[j] == (full[j] if u in heard else 0.0)
            for line, full in zip(read, raw, strict=True)
            for j, u in enumerate(ids)
        ),
        f"TRY_SET_NOT_READ: {pid!r} hears units {heard} of {sorted(given)}",
    )
    trial, check = binding["owner"]._g9_trial, learner.last_check
    ran, size = check.get("epochs", len(lessons)), sum(map(len, lessons))
    want = [[[t.text, t.role, t.label] for t in e] for epoch in lessons[:ran] for e in epoch]
    learner_now = actor.reader.learner.neurons
    taught = actor.teaches % size == 0 and reader_weights_digest(
        learner_now
    ) != reader_weights_digest(actor._start_learner().neurons)
    if trial is not None:  # a brain that has solved nothing teaches step 0 without a trial
        ops = [json.loads(source) for source, _ in trial["ops"]]
        rest = [op["lessons"] for op in ops if op["op"] == "rest"]
        taught &= [op["turns"] for op in ops if op["op"] == "teach"] == want
        taught &= rest == ([size - len(want)] if len(want) < size else [])
    _need(taught, f"TRY_NOT_TAUGHT: {pid!r} was not taught one whole fit of its lessons")
    fired = actor.fires_on_taught([u for u in actor.units if u.unit_id in set(given)])
    _need(fired or not given, f"TRY_SET_SILENT: none of units {sorted(given)} fires")
    texts = [
        tp.combo_text(learner.problem.family, i)
        for i in tp.exam_items(learner.problem, learner.seed, learner.growth_fix()["check"])
    ]
    _need(
        [check["exam"], check.get("texts")] == [len(texts), _digest(texts)],
        f"TRY_EXAM_CHANGED: {check['exam']} texts were asked, not the {len(texts)} of the exam",
    )
    return len(fired)


def _give(owner, problem_id, sets):
    for p, ids in sorted(sets.items()):
        owner._g9_trial_apply(
            {"op": "grant", "problem_id": problem_id, "from": p, "unit_ids": ids, "v": 1}
        )


def _earlier_same(owner, problem_id, given):
    """Section 7: the copy differs from the saved brain by this reader, and by its name on the lists of the
    given units, and in nothing else."""
    trial, saved = owner._g9_trial, owner._g9_population.state()
    for unit in given:
        lists = saved["scopes"]
        lists[str(unit)] = sorted([*lists[str(unit)], problem_id])
    return trial["population"].state() == saved and all(
        trial["actors"][p].state_dict() == owner._g9_actors[p].state_dict()
        for p in trial["slice"]
        if p != problem_id
    )


def _commit(loop, grower, report):
    """The trial goes into the saved brain, `report` inside the bracket's closing record. False: a chat
    turn dropped it, in practice in pieces, where the brain lives on during a commit."""
    owner, pid = loop.learner._require_engine()[0]["owner"], loop.problem_id
    given = sorted(u for ids in report["sets"].values() for u in ids)
    _need(
        _earlier_same(owner, pid, given),
        "TRY_EARLIER_CHANGED: the attempt moved something of an earlier problem",
    )
    loop.step_report, dropped = report, grower._concurrent(pid)
    try:
        kept = grower._guard_retention(loop, loop.epochs, report["passed"])
    finally:
        loop.step_report = None
    if grower._concurrent(pid) != dropped:
        _need(
            owner._practice_rest is not None,
            "TRY_DROPPED: a chat turn reached the brain at the commit, so the attempt was not kept",
        )
        return False
    _need(kept, "TRY_ANSWER_CHANGED: the attempt was right, but an earlier answer changed")
    return True


def _undisturbed(loop, make, **where):
    """`make`'s answer, once it is not None (a chat turn dropped what it made): the same lessons again.
    After `DROPS` drops (a waking in between takes none back) practice rests until the next night, which
    goes on right here: no stop, no new start. `where`: the attempt, for the row of such a night. The rows
    also count across a restart, a night once: it is named by the step at which it began."""
    ledger, pid = loop.ledger, loop.problem_id
    owner = loop.learner._require_engine()[0]["owner"]

    def nights():
        rows = _rows(ledger, pid, DROPS_KIND)
        return len({r["night"] for r in rows if where.items() <= r.items()})

    while nights() < DISTURBED_NIGHTS:
        for _ in range(DROPS):
            if (made := make()) is not None:
                return made
        row = {"kind": DROPS_KIND, "problem_id": pid, "drops": DROPS, "night": owner._night_onset}
        ledger.record_event({**row, **where})
        owner._flush_circadian()  # a restart goes on in this night or after it, never before it
        if nights() < DISTURBED_NIGHTS:
            _rest_tonight(owner, f"TRY_DROPPED: {pid!r} {where}, night {nights()} in a row")
    raise LedgerError(
        f"TRY_DROPPED: chat turns reached the brain in {DROPS} makes of one attempt, "
        f"{DISTURBED_NIGHTS} nights in a row"
    )


def _rest_tonight(owner, why):
    """No more practice until the brain has woken and sleeps again; `state()` says why."""
    night, owner._practice_disturbed = owner._night_onset, why
    try:
        while owner._night_onset == night:
            practice_rest(owner, long=True)
    finally:
        owner._practice_disturbed = None


def _attempt(loop, grower, step, place, given, earlier, every, start):
    """One attempt of a step; True when it was the one that passes it (then it is in the saved brain).
    None: a chat turn dropped it, in practice in pieces."""
    learner, pid, attempt = loop.learner, loop.problem_id, len(earlier) + 1
    owner = learner._require_engine()[0]["owner"]
    number = block(step if every else place, attempt, every)
    lessons = block_epochs(learner.problem, learner.seed, number, loop.epochs)
    start("try", step=step, attempt=attempt, block=number)
    learner.trial_open()
    _give(owner, pid, given)
    right = bool(learner.attempt(loop.epochs, lessons))
    fired = check_real(learner, [u for ids in given.values() for u in ids], lessons)
    fault = learner.trial_fault()
    if fault is not None:
        grower._guard_retention(loop, loop.epochs, False)  # it names, records and raises today's
        if fault[0] == "concurrent" and owner._practice_rest is not None:
            return None
        raise LedgerError(f"TRY_TRIAL_FAULT: {fault[1]}")
    check = learner.last_check
    row = {
        "problem_id": pid,
        "step": step,
        "place": place,
        "attempt": attempt,
        "sets": given,
        "fired": fired,
        "block": number,
        "exam": [check["exam"], check["texts"]],
        "wrong": check["wrong"],
        "epochs": check.get("epochs", loop.epochs),
    }
    if not step_passed([*earlier, right]):
        result = "right, not kept" if right else "failed"
        loop.ledger.record_event({"kind": TRY_KIND, **row, "result": result})
        learner.trial_discard()
        return False
    row |= {"passed": True, "earlier": earlier, "check": check}
    if not _commit(loop, grower, row):
        return None
    loop.book(True)
    return True


def summary(ledger, problem_id):
    """For the results: each step's sets and the wrong answers of its attempts, and the sets kept."""
    from snn_data_lake.growth.grower import COMMIT_KIND

    steps = [
        {"sets": sorted(rows[0]["sets"]), "wrong": [len(r["wrong"]) for r in rows]}
        for _, rows in _steps(ledger, problem_id)
    ]
    commits = _rows(ledger, problem_id, COMMIT_KIND)
    kept = [c["report"]["step"] for c in commits if "step" in c["report"]]
    if kept and kept[-1]["passed"]:  # the attempt that is kept has no row of its own
        steps[-1]["wrong"].append(len(kept[-1]["wrong"]))
    return {"steps": steps, "sets_kept": sorted(kept[-1]["sets"]) if kept else []}


def run(loop, grower, rule, code):
    """Steps 1 to 5 of `loop`'s problem, from the first attempt without a result. True when one passed: the
    problem is solved and its set and lessons are in the saved brain. `rule`: how the sets are ranked;
    `code`: the commit, for the start rows."""
    learner, ledger, pid = loop.learner, loop.ledger, loop.problem_id
    owner, every = learner._require_engine()[0]["owner"], learner.picks_every_set()
    kept = [c["report"]["step"] for c in learner.closed_commits() if "step" in c["report"]]
    if (
        kept and kept[-1]["passed"]
    ):  # stopped after the commit: only the rows of the solve are missing
        learner.last_check = kept[-1]["check"]
        loop.book(True)
        return True
    sets = owner._g9_set_offer(pid)

    def start(part, **where):
        ledger.record_event(
            {"kind": START_KIND, "problem_id": pid, "part": part, "code": code, **where}
        )

    if sets:
        order = _rank(loop, sets, rule, start)
        done = dict(_steps(ledger, pid))
        for step, place, given in _plan(sets, order, every):
            rows = done.get(step, [])
            _check_step(rows, step, given, place, every)
            rights = [not r["wrong"] for r in rows]
            while step_passed(rights) is None:
                one = (loop, grower, step, place, given, rights, every, start)
                where = {"step": step, "attempt": len(rights) + 1}
                if _undisturbed(loop, functools.partial(_attempt, *one), **where):
                    return True
                rights.append(not learner.last_check["wrong"])
    check_tried(ledger, pid, sets, every)
    start("grow")
    if every and sets and not kept:  # report only: its new units stand beside every set

        def give_all():
            learner.trial_open()
            _give(owner, pid, sets)
            return _commit(loop, grower, {"passed": False, "sets": sets}) or None

        _undisturbed(loop, give_all, step="all")
    return False
