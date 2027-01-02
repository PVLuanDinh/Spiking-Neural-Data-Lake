"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p), the pose and the run of one problem. No seed is claimed
here. `offer_sets` names the sets a problem posed with `pick_sets` may be given (G10's set grant);
`offer_sets_to` does so for each new problem of a practice list."""

import contextlib
import copy
import functools
import hashlib
import json
import math
import os
import random
import threading
import time
import traceback
from pathlib import Path

from snn_data_lake.growth import grown_code, set_steps
from snn_data_lake.growth.grower import (
    COMMIT_KIND,
    TRIAL_KIND,
    AdmissionRefused,
    _held_fillers,
    taught_values,
)
from snn_data_lake.growth.growth_loop import (
    CORE_VOID,
    EXAMS,
    FLAT_SHARED_RULE,
    FLOOR_SOURCES,
    FLOOR_STOPPED,
    FLOOR_UNDONE,
    GROWTH_FIXES,
    MACHINE_ERRNO,
    LedgerError,
    practice_rest,
    void_lifted,
    void_row,
)
from snn_data_lake.growth.growth_loop import START_KIND as START_KIND
from snn_data_lake.growth.growth_loop import VOID_LIFTED as VOID_LIFTED
from snn_data_lake.growth.growth_loop import lift_void as lift_void
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments.growth_confirm import BUDGET_KIND, K_MAX
from snn_data_lake.readout.posed_problem import PICK_EVERY_SET, PICK_SETS
from snn_data_lake.substrate.home import load_state, save_state

#: amendment (p) 9: one row for each start of a problem's teaching, and the two ends it adds
FAULT_KIND = "shared_fault"  # an error the program raised, written before it ends
PAUSE_KIND = "shared_pause"  # the brain was closed between two pieces of night practice
CRASH, MACHINE_FAULT = "crash", "machine fault"
BRAIN_LOST, REFUSED = "brain lost", "refused"
CORE_MISMATCH = ("G9_CORE_MISMATCH", "G9_TRIAL_MISMATCH", "G9_CORE_LIVE", "G9_CORE_EXAM")
CRASHED_TWICE = "crashed twice"
NO_PROGRESS = "no progress after two starts"
SAVE_EVERY = 4  # attempts: each save holds every problem's whole state, and none is removed
HELD_ENDED = "held, could not be finished"  # G10, 5.2: A and B end a held run by this name
NIGHT_TICKS = 12  # a night's ticks, the fewest seen (12 to 14)
STARTS_WITHOUT_ATTEMPT = 3  # in pieces: then practice stops by name (reviewer B, 2026-12-28)
SILENT_STOPS = 5  # stops that are no crash, then a hold until A and B have seen them


class Paused(BaseException):
    """The brain closes between two pieces of practice. No error: `teach` writes PAUSE_KIND.
    Its argument: whether a trial was open (on its way up the exception may drop it)."""


def _raised_in_core(exc):
    """An error out of the training core's two calls. A full memory in PyTorch is a RuntimeError, so it counts."""
    from snn_data_lake.training import many_brains as mb

    codes = (mb.attempt.__code__, mb.install.__code__)
    return any(f.f_code in codes for f, _ in traceback.walk_tb(exc.__traceback__))


def mark(ledger):
    """G3 amendment (p): every `gs.` problem on `ledger` opens at the first budget. The marker's one writer."""
    _refuse_mark(ledger)
    ledger.mark_flat_shared()


def mark_memory(ledger):
    """G3 amendment (q): a memory problem, ii.xor or c1d on `ledger` opens at the first budget, whatever was
    solved before it, and draws once. The marker's one writer. No live caller. Kept to
    2027-04-30 (A+B, 2027-01-01): the counted run of 2026-12-29 passed and the next one, in the engine with a shuffled
    twin, needs them; by then in a signed run, or in a signed plan with a start date in it, or deleted. Goes earlier,
    in the next batch after 2027-02-14, if that day's plan has no memory problem beside a solved one."""
    _refuse_mark(ledger)
    ledger.mark_flat_memory()


def _refuse_mark(ledger):
    """Never on the live home, never on the growth confirmation's ledger."""
    from snn_data_lake.substrate.home import assert_not_live_home

    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    if any(r.get("kind") == BUDGET_KIND for r in ledger.events()):
        raise LedgerError(
            "FLAT_FIRST_ORDER: this ledger is the growth confirmation's (amendment (o))"
        )


def _damaged(brain, groups, alone):
    """What moved, of every one of these solved groups and single problems, "" if nothing did. All of them: the
    owner is asked about one, and told that the others are well, only after that (B 2026-12-29). Practice may rest
    in here, and one that the owner set aside meanwhile is passed over (D 2026-12-29)."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    found = []
    for pid in groups:
        if pid not in brain._g9_actors:
            continue
        try:
            found.append(brain._g9_marked_groups_moved([pid], {}, rest=True))
        except PosedRefused as exc:
            found.append(str(exc))
    for pid in alone:
        if pid not in brain._g9_actors:
            continue
        gone = brain._answers_gone(pid)
        if gone:
            found.append(f"{pid} no longer has its saved texts {gone} right")
        elif gone is None and (fault := brain.grower._snapshot_fault(pid)):
            found.append(f"{pid} {fault}")
    return "; ".join(filter(None, found))


def old_whole(brain, alone):
    """Refuses by name, before anything is written, while one of these solved single problems lost an answer."""
    if moved := _damaged(brain, (), alone):
        raise LedgerError(
            f"SHARED_OLD_BROKEN: {moved}: bring back the whole home from its last good save, ledger too, or set it "
            "aside; then call again"
        )


def _solved(ledger, problem_id):
    """The other problems this brain has solved. A brain that lives also holds its own percept neurons in
    this ledger: they are no unit set. (Its percept problem is never SOLVED: `set_state` refuses it.)"""
    from snn_data_lake.readout.taught_problems import GS_PROBLEMS

    solved = [
        p for p in ledger.problem_ids() if p != problem_id and ledger.ledger(p).state == "SOLVED"
    ]
    taught = any(r["problem_id"] in GS_PROBLEMS for r in ledger.units())
    if solved and not taught:  # N39 B3, F8: no reader joins a brain without units
        raise LedgerError("NO_UNIT_SET: no unit set, this brain is not usable as a start")
    return solved


def offer_sets(brain, left_out=()):
    """The `set_offer` record of a start (g10-set-grant-DESIGN-1224.md 5.0), written once, before any problem
    is posed with `pick_sets`: every solved problem's own set, those of `left_out` not offered. One start
    serves one new problem: once that one has units of its own, no later problem can be posed on this
    record, and there is no second."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.substrate.home import assert_not_live_home

    ledger = brain.grower.ledger
    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    if any(r.get("kind") == pp.SET_OFFER_KIND for r in ledger.events()):
        raise LedgerError("SET_OFFER_TWICE: this home has its one offer record")
    sets = brain._g9_solved_sets()
    if set(left_out) - set(sets):
        raise LedgerError(
            f"SET_OFFER: {sorted(set(left_out) - set(sets))}: not a solved problem with a set of its own"
        )
    row = {
        "kind": pp.SET_OFFER_KIND,
        "v": 1,
        "offered": {p: ids for p, ids in sets.items() if p not in left_out},
        "left_out": {p: {"unit_ids": sets[p], "reason": pp.SET_LEFT_OUT} for p in left_out},
    }
    pp.check_set_offer(row)
    ledger.record_event(row)


def offer_sets_to(brain, problem_id):
    """The `set_offer` record of one new problem of a practice list (5.0's addition of 2026-12-29): every
    solved problem's own set, none left out. Until the problem is bound, one that no longer fits is replaced
    by a new one that names it; after that a second one is refused. Practice only: `require_judged` refuses
    such a home, and a home with the exam's one record takes none of these."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.substrate.home import assert_not_live_home

    ledger = brain.grower.ledger
    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    offers = [r for r in ledger.events() if r.get("kind") == pp.SET_OFFER_KIND]
    if any(r.get("v") != 2 for r in offers):
        raise LedgerError("SET_OFFER_KINDS: this home has the exam's one offer record")
    if waiting := sorted(brain._g9_waiting()):  # one set aside counts as gone
        raise LedgerError(f"SET_OFFER_WAITS: {waiting} must be learned again first")
    if problem_id in brain._g9_actors:
        raise LedgerError(f"SET_OFFER_TWICE: {problem_id!r} is posed already")
    old = [r for r in offers if r["problem_id"] == problem_id][-1:]
    row = {"kind": pp.SET_OFFER_KIND, "v": 2, "problem_id": problem_id}
    row["offered"] = brain._g9_solved_sets(but=problem_id)
    if old and old[0]["offered"] == row["offered"]:
        return
    if old:
        row["replaces"] = hashlib.sha256(json.dumps(old[0], sort_keys=True).encode()).hexdigest()
    pp.check_own_offer(row)
    ledger.record_event(row)


def mark_report_only(brain):
    """This home is for a report-only arm of G10's exam (5.5): a problem may be given more than one set
    here, and no judged read takes it. Never undone."""
    from snn_data_lake.readout.posed_problem import REPORT_ONLY_KIND
    from snn_data_lake.substrate.home import assert_not_live_home

    ledger = brain.grower.ledger
    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    ledger.record_event({"kind": REPORT_ONLY_KIND, "v": 1})


def _own_offers(ledger):
    """The offers made to one problem each, as a practice list makes them."""
    from snn_data_lake.readout.posed_problem import SET_OFFER_KIND

    return [r for r in ledger.events() if r.get("kind") == SET_OFFER_KIND and r.get("v") == 2]


def require_judged(brain):
    """What a judged read of G10's exam asks first: this brain never carried the report-only setting, its
    offer is the exam's, not a practice list's, and none of its problems was ever set aside."""
    from snn_data_lake.readout.posed_problem import REPORT_ONLY_KIND

    if _own_offers(brain.grower.ledger):
        raise LedgerError("PRACTICE_OFFER_HOME: no judged read on a home of a practice list")
    if any(r.get("kind") == REPORT_ONLY_KIND for r in brain.grower.ledger.events()) or any(
        a.picks_every_set() for a in brain._g9_actors.values()
    ):
        raise LedgerError("REPORT_ONLY_HOME: no judged read on a brain that may hold many sets")
    if brain._g9_laid_aside:
        raise LedgerError(
            f"ASIDE_HOME: no judged read, {sorted(brain._g9_laid_aside)} was set aside"
        )


def pose(
    brain,
    problem_id,
    seed,
    exam="exam.v1",
    source="column.v1",
    quiet=None,
    floor=None,
    core=None,
    pick_sets=None,
    rank=None,
    keep_trial=False,
):
    """One `gs.` problem posed on `brain` under `exam` (or "exam.v2", amendment (p) 11), beside every problem it has solved. Its new units
    reach this problem alone, and its batches are placed by its own count, not the whole brain's. The units
    and their feed are the growth confirmation's `learned` arm, "column.v1" on join_law_ordinal.v3: amendment
    (p) 8; `source` "column.v2" or its shuffled twin is amendment (p) 12; `quiet` "quiet.v1" is amendment (p) 13; `floor` "floor99.v1" is amendment (p) 14. Every result says "learned source, not compared with random units here"."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import taught_problems as tp

    problem, grower, epochs = tp.GS_PROBLEMS[problem_id], brain.grower, tp.GS_FIT_EPOCHS
    ledger = grower.ledger
    aside = brain._aside_now()  # lost, and its owner said so
    solved = [p for p in _solved(ledger, problem_id) if p not in aside]
    if lost := [p for p in solved if p not in brain._g9_actors]:  # nothing can be held against it
        raise LedgerError(f"SOLVED_REFUSED: {lost} was solved and has no reader in this process")
    factory, kw = _start_factory(brain, problem_id, seed)
    practice_rest(brain, long=True)
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch)
        for epoch in problem.teach_epochs(seed, tp.GS_ATTEMPTS * epochs)
    )
    kw["projections"], kw["feed_law"] = fr.apply_feed_law(
        brain.reservoir, seed, problem_id, gc.BATCH, kw["projections"], name="join_law_ordinal.v3"
    )
    practice_rest(brain, long=True)
    kw["growth_fix"] = {"source": source, "check": exam, "fit_epochs": epochs}
    if quiet is not None:
        kw["growth_fix"]["quiet"] = quiet
    if floor is not None:
        kw["growth_fix"]["floor"] = floor
    if core is not None:  # training/many_brains.py teaches the trials
        kw["growth_fix"]["core"] = core
    kw["scope"] = {"train": [problem_id], "served": []}
    if pick_sets is not None:  # G10: it tries the solved problems' sets before it may grow
        kw["pick_sets"] = pick_sets
    kw["admission"] = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
        seed=seed,
        per_problem_ledger=ledger,
    )
    if problem_id in brain._g9_actors:  # after a restart: the factory as its units left it
        factory = copy.deepcopy(brain._g9_actors[problem_id].factory)
    if solved:
        kw["held"] = {
            p: gl.held_problem(tp.GS_PROBLEMS[p], seed, brain._g9_actors[p].first_round())
            for p in solved
        }
        kw["report"] = lambda: {  # None until this process has taken its first exam
            "exam_wrong": loop.learner.last_check and len(loop.learner.last_check["wrong"]),
            **({} if loop.step_report is None else {"step": loop.step_report}),
        }
    if keep_trial:
        kw["keep_trial"] = True
    loop = grower.pose_taught(brain, problem, factory=factory, **kw)
    if pick_sets is not None:  # `rank`: how the offered sets are put in order
        code, rule = gc.code_identity()["commit"], rank or {"rule": "refits"}
        loop.steps = lambda posed: set_steps.run(posed, grower, rule, code)
    return loop


def _start_factory(brain, problem_id, seed):
    """(the factory of a reader without units, the other pose keywords)."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    _, kw = gc.pose(brain, "c1d", seed, "learned", tp.GS_FIT_EPOCHS)  # reader, returns and site
    factory = {
        **kw.pop("factory"),
        "problem_id": problem_id,
        "teach_cap": pp.teach_cap_for(problem_id, seed),
    }
    return factory, kw


def _save(brain):
    """Save the brain. A failed save is a machine fault only for the errors amendment (p) 9 point 6 lists;
    the brain keeps the first error as text."""
    if brain._flush_interaction_learner():
        return
    cause = (brain._r2_fault or {}).get("cause", "deferred")
    why = f"SAVE_POINT: the brain was not saved: {cause}"
    if cause.startswith("MemoryError"):
        raise MemoryError(why)
    for number in MACHINE_ERRNO:
        if f"[Errno {number}]" in cause:
            raise OSError(number, why)
    raise RuntimeError(why)


def _machine_check(brain, problem_id, seed):
    """Amendment (p) 9 point 5: a new reader of this problem, outside the brain, taught one epoch. The
    digest of its weights: a machine that computes differently gives another one."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    actor = pp.PosedActor(_start_factory(brain, problem_id, seed)[0], {}, brain._reservoir_of)
    for i, episode in enumerate(next(iter(tp.GS_PROBLEMS[problem_id].teach_epochs(seed, 1)))):
        actor.effect(
            {
                "op": "teach",
                "problem_id": problem_id,
                "turns": [[t.text, t.role, t.label] for t in episode],
                "shifted_label": None,
                "neuron_mask": [True] * len(actor.reader.learner.neurons),
                "return_mask": [],
                "return_neutered": False,
            },
            event_id=f"0-{i}",
        )
        practice_rest(brain)
    return pp.reader_weights_digest(actor.reader.learner.neurons)


def _boot_id():
    """This machine's start, or None where the system gives none. Cloud machines all have one name."""
    try:
        with open("/proc/sys/kernel/random/boot_id", encoding="ascii") as f:
            return f.read().strip()
    except OSError:
        return None


def _rows(ledger, problem_id, kind):
    return [r for r in ledger.events() if r.get("kind") == kind and r["problem_id"] == problem_id]


def _end(reached, crashes):
    """The name of the end when the next start is one too many, else None (amendment (p) 9 point 6).
    `reached`: for every start so far (ledger rows, lessons, seconds after its launch) of the furthest
    point it got to, None when it reached no lesson. A start that died sooner than the furthest one needed is not judged."""
    if crashes >= 2:
        return CRASHED_TWICE
    best, needed, stuck = None, 0.0, 0
    for rows, lessons, seconds in filter(None, reached):
        if best is None or (rows, lessons) > best:
            best, needed, stuck = (rows, lessons), seconds, 0
        elif (rows, lessons) == best or seconds >= needed:
            stuck += 1
    return NO_PROGRESS if stuck >= 2 else None


def _point(brain, problem_id):
    """Where the problem durably stands: (its ledger rows, its lessons)."""
    actor = brain._g9_actors.get(problem_id)
    rows = brain.grower.ledger._problem_rows(problem_id)
    return sum(r["op"] != "open" for r in rows), 0 if actor is None else actor.teaches


def _reach_path(ledger, problem_id):
    return os.path.join(os.path.dirname(ledger._store._bin.path), f"shared_reach.{problem_id}.json")


def _reached(brain, problem_id, start):
    """The furthest point of start number `start`: its last note, or what is durable if further. None
    when it reached no lesson: nothing to judge."""
    try:
        with open(_reach_path(brain.grower.ledger, problem_id), encoding="ascii") as f:
            noted, rows, lessons, seconds = json.loads(f.read())
    except (FileNotFoundError, ValueError):  # none, or not readable
        return None
    if noted != start:  # an earlier start's note
        return None
    return [*max((rows, lessons), _point(brain, problem_id)), seconds]


def _attempts(ledger, problem_id):
    """0 also for a problem that is not opened: its first start may end before the pose. A finished ranking
    of the sets and each finished attempt with one (G10) count too: a stop never undoes them."""
    known = problem_id in ledger.problem_ids()
    sets = sum(len(_rows(ledger, problem_id, k)) for k in (set_steps.RANK_KIND, set_steps.TRY_KIND))
    return ledger.ledger(problem_id).attempts + sets if known else 0


def _trial_goes_on(ledger, problem_id):
    """In pieces a stop leaves a trial at a known lesson, so the next start takes its units up again:
    only if all were born in starts in pieces and no error came after a birth, in this start or later."""
    pieces = born = broken = False
    for row in ledger.rows():
        if row.get("problem_id") != problem_id:
            continue
        kind = row.get("kind")
        if kind == START_KIND:
            pieces = "pieces" in row
        elif kind == "unit":
            born, broken = True, broken or not pieces
        elif kind == FAULT_KIND:
            broken = broken or born
        elif kind in (COMMIT_KIND, TRIAL_KIND):
            born = broken = False
    return born and not broken


def _pieces_too_small(ledger, problem_id, taught, piece):
    """In pieces a stop inside a trial teaches it again from its start, at the nights' own pace. Refused
    when the last three starts, none in larger pieces, finished no attempt and kept no lesson."""
    last = _rows(ledger, problem_id, START_KIND)[-STARTS_WITHOUT_ATTEMPT:]
    now = [_attempts(ledger, problem_id), taught]
    if len(last) == STARTS_WITHOUT_ATTEMPT and all(
        r.get("pieces", 0) >= piece and [r["attempts"], r["point"][1]] == now for r in last
    ):
        raise LedgerError(
            f"PIECES_TOO_SMALL: {problem_id!r} finished no attempt in {len(last)} starts with "
            f"{piece} lessons a tick; its units and state stay, and a larger piece goes on"
        )


@functools.cache  # once: the files may change under a process that runs on
def _loaded():
    """The bytes of every source file and compiled module this process runs."""
    return gc.source_digest(Path(gc.__file__).resolve().parents[1])


def _start(
    brain,
    problem_id,
    seed,
    seen,
    exam,
    source,
    quiet,
    floor,
    core=None,
    *,
    pick_sets=None,
    rank=None,
    piece=None,
    saved=False,
    words=False,
):
    """Amendment (p) 9 points 4 to 6: write this start's row, or refuse it before anything is written.
    `_end`'s answer."""
    ledger = brain.grower.ledger
    earlier = _rows(ledger, problem_id, START_KIND)
    faults = {r["start"]: r["cause"] for r in _rows(ledger, problem_id, FAULT_KIND)}
    paused = {r["start"] for r in _rows(ledger, problem_id, PAUSE_KIND)}
    crashes = list(faults.values()).count(CRASH)
    code = gc.code_identity()
    machine = code.pop("machine")
    if earlier and earlier[0]["code"] != code:
        raise LedgerError(f"SHARED_CODE: {problem_id!r} began on {earlier[0]['code']}, not {code}")
    if earlier and earlier[0]["exam"] != exam:
        raise LedgerError(f"SHARED_EXAM: {problem_id!r} began under {earlier[0]['exam']}")
    if earlier and earlier[0]["source"] != source:
        raise LedgerError(f"SHARED_SOURCE: {problem_id!r} began on {earlier[0]['source']}")
    if earlier and earlier[0].get("quiet") != quiet:
        raise LedgerError(f"SHARED_QUIET: {problem_id!r} began with {earlier[0].get('quiet')}")
    if earlier and earlier[0].get("floor") != floor:
        raise LedgerError(f"SHARED_FLOOR: {problem_id!r} began with {earlier[0].get('floor')}")
    if earlier and earlier[0].get("core") != core:
        raise LedgerError(f"SHARED_CORE: {problem_id!r} began with {earlier[0].get('core')}")
    if earlier and earlier[0].get("pick_sets") != pick_sets:
        raise LedgerError(f"SHARED_SETS: {problem_id!r} began with {earlier[0].get('pick_sets')}")
    if earlier and earlier[0].get("rank") != rank:
        raise LedgerError(f"SHARED_RANK: {problem_id!r} began with {earlier[0].get('rank')}")
    check = _machine_check(brain, problem_id, seed)
    if earlier and earlier[0]["check"] != check:
        raise LedgerError(f"SHARED_MACHINE: this machine does not answer as {problem_id!r}'s first")
    row = {
        "kind": START_KIND,
        "problem_id": problem_id,
        "seed": seed,
        "exam": exam,
        "source": source,
        "quiet": quiet,
        "floor": floor,
        **({} if core is None else {"core": core}),
        **({} if pick_sets is None else {"pick_sets": pick_sets, "rank": rank}),
        **({"saved": "touched.v2"} if saved else {}),
        **({"words": "index.v1"} if words else {}),
        "code": code,
        "machine": [machine, _boot_id()],
        "check": check,
        "point": list(_point(brain, problem_id)),
        "cause": None,
    }
    if piece is not None:
        from snn_data_lake.readout import taught_problems as tp

        lessons = tp.GS_FIT_EPOCHS * len(
            next(iter(tp.GS_PROBLEMS[problem_id].teach_epochs(seed, 1)))
        )
        row["pieces"] = piece
        row["attempts"] = _attempts(ledger, problem_id)
        # at least: exam texts and re-reads use up pieces too
        row["nights_an_attempt_at_least"] = math.ceil(lessons / (piece * NIGHT_TICKS))
        # lessons of a trial that the last start's end took back
        got = _reached(brain, problem_id, len(earlier)) if earlier else None
        row["taught_again"] = max(0, got[1] - row["point"][1]) if got else 0
    end = None
    if earlier:
        was_paused = len(earlier) in paused  # an ordered stop is not judged
        row["last_reached"] = None if was_paused else _reached(brain, problem_id, len(earlier))
        # G10, 5.2: stops from outside never count against a problem that tries sets
        reached = [] if pick_sets else [r["last_reached"] for r in (*earlier[1:], row)]
        end = _end(reached, crashes)
        if len(earlier) in faults:
            row["cause"] = faults[len(earlier)]
        elif was_paused:
            row["cause"] = "paused"
        elif earlier[-1]["machine"] == row["machine"]:
            row["cause"] = "stopped"
        else:
            row["cause"] = "stopped, machine replaced"
        silent = len(earlier) - crashes - len(paused)
        if end is None and silent >= seen + SILENT_STOPS:
            raise LedgerError(
                f"SHARED_HOLD: {problem_id!r} was stopped {silent} times without a crash; "
                "it starts again when reviewers A and B have seen the list (`seen`)"
            )
    ledger.record_event(row)
    return end


def _exam_counts(ledger, problem_id):
    """The names of source, exam, early end and first growth and, under exam.v2 (amendment (p) 11), for each attempt [units spent before it, wrong of the
    problem's own exam texts, wrong of the spare ones an earlier problem here was taught, wrong of the
    other spare ones], and how many spare texts an earlier problem was taught."""
    from snn_data_lake.readout import taught_problems as tp

    starts = _rows(ledger, problem_id, START_KIND)
    # None: begun before amendments (p) 11 to 14, or never (`quiet`, `floor`: or without it)
    names = ("source", "exam", "quiet", "floor")
    named = {k: starts[0].get(k) if starts else None for k in names}
    if named["floor"]:  # (p) 14 point 9
        named["note"] = "the smallest set was not looked for"
    if named["exam"] != "exam.v2":
        return named
    seed, problem = starts[0]["seed"], tp.GS_PROBLEMS[problem_id]
    pids = [p for p in ledger.problem_ids() if p in tp.GS_PROBLEMS]  # not a living brain's percept
    texts = lambda items: {tp.combo_text(tp.GS, i) for i in items}  # noqa: E731
    own = texts(problem.items(seed, "validation"))
    spare = texts(tp.exam_items(problem, seed, "exam.v2")) - own
    before = pids[: pids.index(problem_id)] if problem_id in pids else []
    taught = spare & {t for p in before for t in texts(tp.GS_PROBLEMS[p].items(seed, "teach"))}
    counts, units = [], 0
    for row in ledger._problem_rows(problem_id):
        if row["op"] == "spend":
            units += row["units"]
        elif row["op"] == "attempt":
            wrong = [w[0] for w in row["check"]["wrong"]]
            parts = (own, taught, spare - taught)
            counts.append([units, *(sum(t in part for t in wrong) for part in parts)])
    return {**named, "exams": counts, "spare_taught_before": len(taught)}


def outcome(brain, problem_id):
    """What every result gives beside the ledger record, amendment (p) 9 point 8."""
    ledger, actor = brain.grower.ledger, brain._g9_actors.get(problem_id)
    rec, held = ledger.ledger(problem_id), set() if actor is None else set(actor.segment_ids())
    lost = [
        r["unit_ids"]
        for r in _rows(ledger, problem_id, TRIAL_KIND)
        if r["reason"].startswith("unfinished trial")
    ]
    starts = _rows(ledger, problem_id, START_KIND)
    again = [r["taught_again"] for r in starts if "taught_again" in r]
    paused = [r["attempts"] for r in _rows(ledger, problem_id, PAUSE_KIND) if r["in_trial"]]
    crashes = sum(r["cause"] == CRASH for r in _rows(ledger, problem_id, FAULT_KIND))
    picks = any(r.get("pick_sets") for r in _rows(ledger, problem_id, START_KIND))
    ends = [r.get("reason") for r in ledger._problem_rows(problem_id) if r["op"] == "state"]
    tried = set_steps.summary(ledger, problem_id) if picks else {}
    mine = [r["offered"] for r in _own_offers(ledger) if r["problem_id"] == problem_id]
    if mine:  # with more sets a lucky pass is likelier; "failed" is said of the offered sets only
        tried |= {
            "sets_offered": len(mine[-1]),
            "set_attempts": sum(len(s["wrong"]) for s in tried.get("steps", ())),
            "sets_solved_later": sorted({*brain._g9_solved_sets(but=problem_id)} - {*mine[-1]}),
        }
    if rec.state == "SOLVED":
        result = "passed"
    elif crashes >= 2:
        result = CRASHED_TWICE
    elif not ledger.run_ended(problem_id):
        result = "not ended"
    elif ends[-1] in (FLOOR_UNDONE, FLOOR_STOPPED, CORE_VOID, HELD_ENDED):
        result = ends[-1]
    elif lost:  # its allowance was not all used to learn
        result = f"not solved, {sum(map(len, lost))} of its units lost to stops"
    else:
        result = ends[-1] or f"not solved within {rec.spend_units} units"
    return {
        "result": result,
        "restarts": [r["cause"] for r in _rows(ledger, problem_id, START_KIND)[1:]],
        "units_spent": rec.spend_units,
        "units_in_use": sum(
            r["problem_id"] == problem_id and r["unit_id"] in held for r in ledger.units()
        ),
        "batches_lost": len(lost),
        **tried,
        # more than five in one trial, so with no attempt between, are for A and B to see; no end
        **({"pauses_in_one_trial": max(map(paused.count, paused))} if paused else {}),
        **({"lessons": _point(brain, problem_id)[1], "taught_again": sum(again)} if again else {}),
        **_exam_counts(ledger, problem_id),
    }


def _ended(ledger, problem_id, seed, reason, **why):
    """The end row `reason` of a problem that no run is ending itself. Its ledger record."""
    from snn_data_lake.readout.taught_problems import GS_PROBLEMS

    before = ledger.values
    ledger.values = taught_values()  # as pose_taught sets it: no pose may have run yet
    try:
        n_codes = GS_PROBLEMS[problem_id].n_teach_codes(seed)
        ledger.open_problem(problem_id, n_codes, exam=True)
        ledger.set_state(problem_id, "UNSOLVED", reason=reason, **why)
    finally:
        ledger.values = before
    return ledger.ledger(problem_id)


def end_held(brain, problem_id):
    """G10, 5.2: a run held after five stops that reviewers A and B find can't go on is ended by name. A
    run that they let go on (`seen`) can still be ended this way later."""
    ledger = brain.grower.ledger
    starts = _rows(ledger, problem_id, START_KIND)
    crashes = sum(r["cause"] == CRASH for r in _rows(ledger, problem_id, FAULT_KIND))
    over = problem_id in ledger.problem_ids() and ledger.run_ended(problem_id)
    if over or len(starts) - crashes < SILENT_STOPS or not starts[0].get("pick_sets"):
        raise LedgerError(f"HELD_NOT: {problem_id!r} is no held run of a problem that tries sets")
    return _ended(ledger, problem_id, starts[0]["seed"], HELD_ENDED)


def _next_draw(ledger, problem_id):
    """Whether an ended run goes on with the next draw of the problem's budget."""
    states = [r for r in ledger._problem_rows(problem_id) if r["op"] == "state"]
    return (
        bool(states)
        and "refusal" not in states[-1]
        and states[-1].get("reason")
        not in (CRASHED_TWICE, NO_PROGRESS, FLOOR_UNDONE, FLOOR_STOPPED, HELD_ENDED)
        and ledger.ledger(problem_id).budgets_drawn < K_MAX
        and ledger.shared_draw_used_up(problem_id)
    )


def _over(ledger, problem_id):
    """Whether nothing more is taught of this problem, however it ended."""
    return ledger.run_ended(problem_id) and not _next_draw(ledger, problem_id)


def teach(
    brain,
    problem_id,
    seed,
    seen=0,
    exam="exam.v1",
    source="column.v1",
    quiet=None,
    floor=None,
    core=None,
    pick_sets=None,
    rank=None,
    piece=None,
    saved=False,
    words=False,
):
    """Pose one problem and run it: a further draw only when the last one is used up. Its ledger record.
    Called again after a stop it goes on where the ledger stands (amendment (p) 9); a problem that is
    solved or ended by name is left as it is. `seen`: how many of its silent stops A and B have seen.
    `exam`: "exam.v1" or "exam.v2"; `source`: where its new units come from; `quiet`: "quiet.v1" ends an
    attempt after a whole epoch that taught it nothing (amendment (p) 13), None never; `floor`: "floor99.v1" makes the first growth 99
    units (amendment (p) 14), None nine; `core`: "many_brains.v1" lets the training core teach the trials (WIRING-NOTE-r2),
    "many_brains.v2" the live attempts too (STEP-2-r2), None never. `pick_sets`: "one_set.v1" tries the
    solved problems' sets before growth (G10's set grant, growth/set_steps.py), None not. `rank`: how those
    sets are put in order, None by refits. All seven stay the same at every start of one problem.
    `saved`: old problems are read by the limited check (row G11, readout/saved_reads.py), which changes what is read and no answer.
    `words`: a read works out only the units whose words are present (`grown_code.WORD_INDEX`); no answer changes."""
    # `piece`: how many lessons a tick of a night in pieces teaches, for the start row; None: not in pieces.
    # in pieces only the time spent practising counts, not the ticks and days between
    clock = time.monotonic if piece is None else time.thread_time
    launched = clock()
    known_as = (
        (exam, EXAMS),
        (source, GROWTH_FIXES["source"]),
        (quiet, (None, *GROWTH_FIXES["quiet"])),
        (floor, (None, *GROWTH_FIXES["floor"])),
        (core, (None, *GROWTH_FIXES["core"])),
        (pick_sets, (None, PICK_SETS, PICK_EVERY_SET)),
    )
    if pick_sets is not None and (exam != "exam.v2" or core is not None):
        raise LedgerError(f"SHARED_SETTING: {pick_sets!r} needs exam.v2 and no training core")
    if pick_sets is None and rank is not None:
        raise LedgerError("SHARED_SETTING: `rank` orders sets, and no `pick_sets` was asked")
    if pick_sets is not None:
        rank = rank or {"rule": "refits"}
        set_steps.check_rule(rank, problem_id)
    if floor is not None and (exam != "exam.v2" or source not in FLOOR_SOURCES):
        raise LedgerError(f"SHARED_SETTING: {floor!r} needs exam.v2 and one of {FLOOR_SOURCES}")
    if core is not None and (exam != "exam.v2" or quiet is not None):
        raise LedgerError(f"SHARED_SETTING: {core!r} needs exam.v2 and no early end")
    for name, known in known_as:
        if name not in known:  # before anything is written: a wrong name must not end the problem
            raise LedgerError(f"SHARED_SETTING: {name!r} is not one of {known}")
    from snn_data_lake.growth.batch_reconciler import reconcile_batches
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.readout.saved_reads import SavedReadsMissed

    ledger, rec = brain.grower.ledger, None
    actor = brain._g9_actors.get(problem_id)
    if (
        actor is not None and actor.reader.solved is not None
    ):  # told already: the engine poses no more
        return ledger.ledger(problem_id)

    def next_draw():
        return _next_draw(ledger, problem_id)

    def solved():
        return problem_id in ledger.problem_ids() and ledger.ledger(problem_id).state == "SOLVED"

    def ended(reason, **why):
        return _ended(ledger, problem_id, seed, reason, **why)

    def notes():
        """For one attempt: write down each lesson reached, trials included. The brain never reads it.
        Every fourth attempt also saves the brain, so that a restart repeats only what came after."""
        made = ledger.ledger(problem_id).attempts
        # one save before the first set is tried: a thrown-away attempt leaves nothing to save
        if made % SAVE_EVERY == 0 and not (
            made == SAVE_EVERY and _rows(ledger, problem_id, set_steps.TRY_KIND)
        ):
            _save(brain)
        rows = _point(brain, problem_id)[0]
        start = len(_rows(ledger, problem_id, START_KIND))
        path = _reach_path(ledger, problem_id)

        def write(lessons):
            with open(path + ".new", "w", encoding="ascii") as f:
                f.write(json.dumps([start, rows, lessons, round(clock() - launched, 3)]))
            os.replace(path + ".new", path)  # whole or not at all

        def note(lessons):
            write(lessons)
            practice_rest(brain)

        if piece is not None and pick_sets is not None:
            write(_point(brain, problem_id)[1])  # the finished attempt before took nothing back
        return note

    def crashed(exc, cause=CRASH):
        row = {
            "kind": FAULT_KIND,
            "problem_id": problem_id,
            "start": len(_rows(ledger, problem_id, START_KIND)),
            "cause": cause,
            "error": f"{type(exc).__name__}: {exc}",
        }
        with contextlib.suppress(Exception):  # a row that can't be written: a stop
            ledger.record_event(row)

    if _over(ledger, problem_id):
        return ledger.ledger(problem_id)
    groups = {c for p in brain._g9_actors for c in brain._g9_solved_composites_of(p)}
    if unheld := sorted(groups - set(_solved(ledger, problem_id))):
        raise LedgerError(  # growth would teach beside them without checking their answers
            f"SHARED_MARKED_GROUP: {unheld} marked solved, but not on the ledger"
        )
    # a trial would refuse beside a broken one, and that ends this problem for good though it did nothing
    try:
        moved = brain._g9_marked_groups_moved(sorted(groups), {}, rest=True)
    except PosedRefused as exc:  # a web group whose list of lessons isn't the one of its mark
        moved = str(exc)
    here = [p for p in _solved(ledger, problem_id) if p in brain._g9_actors]
    alone = [p for p in here if "composite" not in brain._g9_actors[p].factory]
    if moved and (moved := _damaged(brain, sorted(groups), alone)):
        raise LedgerError(f"SHARED_GROUP_BROKEN: {moved}: mend it, then call again")
    if problem_id in brain.grower.problems:  # after an error in this process: write nothing
        raise LedgerError(f"SHARED_HELD: this process ran {problem_id!r}; go on in a new one")
    # A+B 2026-12-27: a void end voids its home, with or without the core, until it is lifted
    if (void := void_row(ledger)) is not None:
        return ended(CORE_VOID, refusal=void["refusal"])
    if core is not None and void_lifted(ledger):
        raise LedgerError("VOID_CORE_OFF: a void end was lifted here, so only the engine teaches")
    # the pose would refuse, and that ends the problem "brain lost" though the brain is whole (reviewer D)
    if (why := _held_fillers(ledger, problem_id, None)) is not None:
        raise LedgerError(why)
    own_offer = pick_sets is not None and bool(_own_offers(ledger))
    if own_offer and pick_sets == PICK_EVERY_SET:
        raise LedgerError("SHARED_SETTING: every set at once is for the exam's report only")
    if pick_sets is not None and (rank["rule"] == "given" or piece is not None or own_offer):
        # also before anything is written: at night an offer that no longer fits must end no problem
        try:
            sets = brain._g9_set_offer(problem_id)
        except PosedRefused as exc:  # on a practice list: an offered set is gone for good (5.2)
            if not str(exc).startswith("SET_OFFER_CHANGED"):
                raise
            return ended(REFUSED, refusal=f"{type(exc).__name__}: {exc}")
        set_steps.check_rule(rank, problem_id, sets)
    if saved and brain._g9_saved is None:  # refused before anything is written
        brain.saved_reads_on()
    if not saved and brain._g9_saved is not None:
        raise LedgerError("SHARED_SAVED: the limited check is on in this brain, say saved=True")
    grown_code.WORD_INDEX = words  # for this process: the last start says it
    brain.saved_reads_settle(start={"source": _loaded(), "core": core})
    # the pose finds a lost answer too, and that would end this problem for good. The limited check doesn't
    # speak for this look: it is held against its own last read, not against the solve (A 2026-12-29). That read
    # may have put the damaged answers into the ledger just now, so a save without its ledger mends nothing (F)
    old_whole(brain, alone)
    if piece is not None:
        _pieces_too_small(ledger, problem_id, _point(brain, problem_id)[1], piece)
    settings = {"exam": exam, "source": source, "quiet": quiet, "floor": floor, "core": core}
    settings |= {"pick_sets": pick_sets, "rank": rank}
    end = _start(brain, problem_id, seed, seen, **settings, piece=piece, saved=saved, words=words)
    if end is not None and not solved():
        return ended(end)
    posed = keep = False
    try:
        reconcile_batches(ledger, problem_id)
        keep = _trial_goes_on(ledger, problem_id)
        practice_rest(brain, long=True)
        loop = pose(brain, problem_id, seed, **settings, keep_trial=keep)
        practice_rest(brain, long=True)
        loop.learner.lesson_notes, posed = notes, True
        while rec is None or next_draw():
            if next_draw():  # also at the start: a restart between two draws goes on with the next
                ledger.new_teaching(problem_id)
            rec = brain.grower.run(problem_id)
    except (LedgerError, AdmissionRefused, PosedRefused) as exc:  # a refusal is no crash
        if solved():  # a late one takes nothing back
            raise
        cause = str((brain._r2_fault or {}).get("cause"))
        if core is not None and _raised_in_core(exc):
            brain._r2_close("training core", exc)
            cause = f"{type(exc).__name__}: {exc}"
        elif core is None or not any(name in cause for name in CORE_MISMATCH):
            cause = None
        if cause:
            return ended(CORE_VOID, refusal=f"{problem_id}: {cause}")
        # `keep`: its trial was refused as it was taken up, after the pose
        posed = posed or (keep and problem_id in brain.grower.problems)
        try:
            brain.saved_reads_settle()
        except SavedReadsMissed as miss:  # no end: the row says what was found
            crashed(miss)
            raise
        return ended(REFUSED if posed else BRAIN_LOST, refusal=f"{type(exc).__name__}: {exc}")
    except Paused as pause:
        start = len(_rows(ledger, problem_id, START_KIND))
        row = {"kind": PAUSE_KIND, "problem_id": problem_id, "start": start}
        row["attempts"] = _attempts(ledger, problem_id)
        ledger.record_event({**row, "in_trial": pause.args[0]})
        raise
    except Exception as exc:
        full = isinstance(exc, OSError) and exc.errno in MACHINE_ERRNO
        machine = full or isinstance(exc, MemoryError)
        if core is not None and not machine and _raised_in_core(exc):
            brain._r2_close("training core", exc)
            return ended(CORE_VOID, refusal=f"{problem_id}: {type(exc).__name__}: {exc}")
        crashed(exc, MACHINE_FAULT if machine else CRASH)
        raise
    return rec


class Pieces:
    """Night practice that lets the brain live between its pieces. The practice runs on a thread of its
    own, and that thread and the ticking one take strict turns: a call (from the tick) lets it go on for
    `size` lessons or exam texts, then it waits inside `rest`. It holds `_r2_lock` for a whole piece and
    gives it up only there, so another thread finds every lesson finished and the taught problems whole."""

    def __init__(self, night, size):
        if type(size) is not int or size < 1:
            raise ValueError(f"a piece is a positive number of lessons, got {size!r}")
        self.night, self.size = night, size
        self.running, self._go, self._closing, self._error = False, False, False, None

    def __call__(self, brain):
        """One piece. Raises what the practice raised."""
        if not self.running:
            self._brain, self._turn = brain, threading.Condition(brain._r2_lock)
            self._thread = threading.Thread(target=self._run, args=(brain,), daemon=True)
            self.running = True
            self._thread.start()
        with self._turn:
            self._go = True
            self._turn.notify_all()
            while self._go:
                self._turn.wait()
        error, self._error = self._error, None
        if error is not None:
            raise error

    def _wait(self):
        while not self._go:
            if self._closing:
                raise Paused(self._brain._g9_trial is not None)
            self._turn.wait()
        self._left = self.size

    def rest(self, long=False):
        if (
            threading.current_thread() is not self._thread
        ):  # a read of someone else's, between pieces
            return
        self._left -= self._left if long else 1
        if self._left <= 0:
            self._go = False
            self._turn.notify_all()
            self._wait()

    def _run(self, brain):
        with self._turn:
            try:
                self._wait()
                brain._practice_rest = self.rest
                self.night(brain)
            except Paused:
                pass
            except BaseException as exc:  # handed to the tick that waits for this piece
                self._error = exc
            finally:
                brain._practice_rest = None
                self.running = self._go = False
                self._turn.notify_all()

    def stop(self):
        """The brain closes: a practice that waits between two pieces ends there."""
        if self.running:
            with self._turn:
                self._closing = True
                self._turn.notify_all()
            self._thread.join()
            self._closing = False


#: `Brain.relearn_posed` refuses these about one problem, before any lesson
NOT_LEARNABLE = tuple(
    f"RELEARN_{name}:" for name in ("CHAT_HELD", "GROUP", "PARTS", "INSTALLED", "SAME_AGAIN")
)


SEALS_STATE = "old_answer_seals.json"
#: how many problems with an unbroken seal a night asks all the same, drawn at random: with 20 solved problems
#: each comes about every ten nights
SEAL_SPOT = 2


def ask_old_answers(brain, seed, code):
    """A night's look at the solved problems (old-answers amendment, section 6): one is asked its saved texts
    again only if its recipe's seal (`posed_problem.answer_seal`) changed since it was last asked, plus
    `SEAL_SPOT` of the others at random. One joined neuron, or a change in a file that the seal names, breaks every
    seal, and then every problem is asked. An answer that the solve had and that is gone, or that moved under an
    unbroken seal, raises, and so stops practice: the next problem's pose would refuse the brain anyway. A
    problem that moved under its seal is asked every night until its answers agree again or its seal changes (B,
    2026-12-29). One without a record of its solve can't be judged: the record and `state()` name it.
    `code`: `seal_source` as this process started. What was asked is written down after each problem, so a night that is cut short goes on from there."""
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout.posed_problem import answer_seal
    from snn_data_lake.readout.taught_problems import growth_problem

    kept = load_state(SEALS_STATE) or {"nights": 0, "asked": {}, "no_solve_record": []}
    had, actors = brain.grower._solve_snapshots(), brain._g9_actors
    solved = sorted(p for p, a in actors.items() if a.reader.solved is not None)
    unjudged = kept["no_solve_record"] = [p for p in solved if p not in had]
    brain._answers_unjudged = unjudged
    save_state(SEALS_STATE, kept)
    seals = {}
    for pid in (p for p in solved if p in had):
        seals[pid] = answer_seal(actors, pid, code)
        practice_rest(brain, long=True)
    same = [p for p, seal in seals.items() if kept["asked"].get(p, {}).get("seal") == seal]
    again = {p for p in same if kept["asked"][p].get("moved")}
    rest = [p for p in same if p not in again]
    spot = random.Random(f"old answers {seed} {kept['nights']}")
    again |= set(spot.sample(rest, min(SEAL_SPOT, len(rest))))
    faults = []
    for pid, seal in seals.items():
        if pid in same and pid not in again:
            continue
        own = brain._g9_actors[pid].factory["seed"]
        items = list(map(bool, held_items(brain, growth_problem(pid), own)))
        if answer_seal(brain._g9_actors, pid, code) != seal:
            continue  # the living brain changed it between two texts: asked again on the next night
        gone = [i for i, (x, y) in enumerate(zip(had[pid], items, strict=True)) if x and not y]
        moved = pid in again and items != kept["asked"][pid]["items"]
        if gone:
            faults.append(f"OLD_ANSWERS_LOST: {pid} no longer has texts {gone} right")
        if moved:
            faults.append(f"OLD_ANSWERS_SEAL: {pid} answers otherwise under the same seal")
        if pid in again and (gone or moved):  # its seal is unbroken: only this mark asks it again
            kept["asked"][pid]["moved"] = True
        elif not gone:
            kept["asked"][pid] = {"seal": seal, "items": items}
        save_state(SEALS_STATE, kept)
    if faults:
        raise RuntimeError("; ".join(faults))
    kept["nights"] += 1
    save_state(SEALS_STATE, kept)
    brain.keep_answers()


def night_practice(
    problems,
    seed,
    exam="exam.v2",
    source="column.v2",
    floor="floor99.v1",
    piece=None,
    picker=None,
    relearn=False,
    combine=False,
    hidden=False,
    own=False,
    seals=False,
    **settings,
):
    """The brain's `night_practice` argument: each night teaches one whole problem of the list, in its order.
    A problem already started goes first, also when a new list leaves it out: `teach` leaves it as it is if
    it is over. Raises, and so stops practice, when the brain can't learn or a problem ended "brain lost".
    Throwaway homes only: `mark` and the pose refuse the live one. `piece`: how many lessons or exam texts
    a tick of the night practises before the brain goes on living (`Pieces`); None = the whole problem.
    `picker`: a `curiosity_pick.Picker` names the next problem once no started one is open, or none; the list
    is then one whose lessons arrive over time. None = the list's order (P3: owner the architecture thread, ends with
    `curiosity_pick`, dormancy_gate.py). `relearn`: a night that finds refused problems teaches one of them its
    saved lessons again (`Brain.relearn_posed`) and does nothing else (P3: off; gone by 2027-05-31 unless A and B keep it).
    One that can't be, or fails its check, is no fault: `state()` names it, and the next night takes the next one.
    `combine`: a problem that two solved ones explain gets a group that hears their answers (`combined_skill`),
    before anything is grown for it. `hidden`, with `combine`: a problem that no old answer explains, but two simple
    steps do, has these taught first, one a night, and is combined out of them (`hidden_step`); with a
    `Picker(apart=48)` from so many lessons on, else once it holds all of them. With `pick_sets` each new
    problem first gets its own offer of the solved problems' sets (`offer_sets_to`). `own`: the problems whose rule the
    owner said (`readout/own_lessons.py`) go before the listed ones that nobody has begun, each once all its texts
    have an answer. `seals`: before anything new, the night asks old problems whose recipe changed again
    (`ask_old_answers`; P3: off, owner the thread "Connect all built engine parts"; no live night without it; planted
    run done 2027-01-01 (one seed, one kind of damage); decided on 2027-05-31 with `night_practice`)."""
    from snn_data_lake.engine.brain import RELEARN_STATE
    from snn_data_lake.instruments import combined_skill, curiosity_pick, hidden_step
    from snn_data_lake.readout import own_lessons
    from snn_data_lake.readout.posed_problem import PosedRefused, seal_source
    from snn_data_lake.readout.taught_problems import GS_PROBLEMS

    listed = tuple(problems)
    code = seal_source() if seals else None

    def night(brain):
        if not brain._g9_port_mode:
            raise RuntimeError("NIGHT_NOT_READY: no multi_problem_port, no problem was opened")
        if brain._append_budget is None:
            raise RuntimeError("NIGHT_NOT_READY: nothing counts what a night writes, so no limit")
        waiting = brain._g9_waiting()
        if relearn and waiting:
            moved = {p: w for p, w in brain._relearn_moved.items() if p in waiting}
            brain._relearn_moved, brain._relearn_refused = moved, {}
            # one that the living brain disturbed three nights in a row holds up no other
            for pid in sorted(waiting, key=lambda p: (len(moved.get(p, ())) >= 3, p)):
                try:
                    brain.relearn_posed(pid)
                    moved.pop(pid, None)
                    break
                except PosedRefused as exc:
                    if str(exc).startswith("RELEARN_MOVED:"):  # no fault, and nothing was written
                        moved.setdefault(pid, []).append(str(exc))
                        break
                    failed = str(exc).startswith("RELEARN_FAILED:")
                    if not failed and not str(exc).startswith(NOT_LEARNABLE):
                        raise
                    # no fault either (A, 2026-12-28): the live brain is as it was, and the next night goes on
                    brain._relearn_refused[pid] = str(exc)
                    if failed:  # its lessons ran, enough for one night
                        break
            save_state(RELEARN_STATE, moved)
            return
        for name in ("_r2_fault", "_g9_refused", "_g9_unabandoned", "_g9_bracket", "_g9_trial"):
            held = waiting if name == "_g9_refused" else getattr(brain, name, None)
            if held:  # `teach` would end a listed problem for good
                raise RuntimeError(f"NIGHT_NOT_READY: {name} is set, no problem was opened")
        ledger = brain.grower.ledger
        # each would end, or crash on, every listed problem from here on. A combined problem is on the list
        # when its id is a `gs.` one that this process knows
        for row in ledger.rows():
            pid = row.get("problem_id")
            if row.get("state") == "SOLVED" and pid not in GS_PROBLEMS:
                raise RuntimeError(f"NIGHT_NOT_READY: {pid} was solved, but is not on the list")
        if (void := void_row(ledger)) is not None:
            pid = void["problem_id"]
            raise RuntimeError(f"NIGHT_NOT_READY: {pid} ended void, so this home is void")
        ended = [p for p in brain._g9_actors if ledger.run_ended(p)]
        if ended and not any(actor.units for actor in brain._g9_actors.values()):
            # no other problem can join a brain without units (F8): each would end "brain lost"
            raise RuntimeError(f"NIGHT_NOT_READY: {ended[0]} ended before this brain had a unit")
        # growth would end that problem for good
        if why := hidden_step.slot_taken(ledger, listed):
            raise RuntimeError(f"NIGHT_NOT_READY: {why}")
        if (rule := ledger.flat_rule()) is None:
            mark(ledger)
        elif rule != FLAT_SHARED_RULE:  # its first listed problem would end "brain lost" for good
            raise RuntimeError(f"NIGHT_NOT_READY: this home is marked {rule}")
        if seals:
            ask_old_answers(brain, seed, code)
        # a problem set aside, and a group that hears one, are passed over without a fault
        aside = brain._aside_now()
        aside |= {
            r["problem_id"]
            for r in ledger.events()
            if r.get("kind") == combined_skill.BUILD_KIND and aside & set(r["parts"])
        }
        begun = [p for p in combined_skill.begun(ledger) if p not in aside]
        if begun and not combine:  # `teach` would grow neurons for a group's reader
            raise RuntimeError(f"COMBINED_BEGUN: {begun} isn't finished, go on with combine=True")
        # closes the owner's problems, so only once nothing above refuses the night
        mine = own_lessons.tonight(brain, seed) if own else []
        problems = [*mine, *listed]
        started = [r["problem_id"] for r in ledger.events() if r.get("kind") == START_KIND]
        started = [*begun, *started]
        if picker is not None:  # a picked one may have been stopped before its first start
            for pid in mine:
                curiosity_pick.arrive(brain, pid, seed, curiosity_pick._all_lessons(pid, seed))
            started += picker.hold(brain, problems, seed)
        else:  # another brain's picker in this process may have left them with few lessons
            for pid in {*started, *problems} & GS_PROBLEMS.keys():
                vars(GS_PROBLEMS[pid]).pop("_items", None)

        def in_turn():
            yield from dict.fromkeys(started)
            if picker is None:
                yield from (p for p in dict.fromkeys(problems) if p not in started)
            elif step := hidden and hidden_step.due(brain, problems):
                picker.web_first(brain)  # web questions wait for no step (B 2026-12-29)
                yield step
            elif pid := picker.pick(brain, problems, seed):
                yield pid

        for pid in in_turn():
            if pid in aside:
                continue
            # a void end may stand without a start
            fresh = not _rows(ledger, pid, START_KIND) and not ledger.run_ended(pid)
            if combine and fresh and (pid in started or pid in problems):  # not for a step
                if combined_skill.combine(brain, pid, seed):
                    return
                if hidden and hidden_step.waits(brain, pid, seed):
                    return
                if hidden:
                    pid = hidden_step.next_step(brain, pid, seed, problems) or pid
            before = len(_rows(ledger, pid, START_KIND))
            if (
                settings.get("pick_sets") == PICK_SETS
                and pid not in brain._g9_actors
                and not ledger.run_ended(pid)
            ):
                offer_sets_to(brain, pid)  # each new problem its own
            teach(brain, pid, seed, exam=exam, source=source, floor=floor, piece=piece, **settings)
            if len(_rows(ledger, pid, START_KIND)) > before:
                ends = [r.get("reason") for r in ledger._problem_rows(pid) if r["op"] == "state"]
                if ends and ends[-1] in (BRAIN_LOST, CORE_VOID):
                    raise RuntimeError(f"{pid} ended: {ends[-1]}")
                return

    if piece is not None and settings.get("core") is not None:
        raise ValueError("practice in pieces is taught by the engine alone, not by `core`")
    if hidden and not combine:
        raise ValueError("HIDDEN_ALONE: the steps are learned to be combined, say combine=True")
    if getattr(picker, "apart", None) is not None and not hidden:
        raise ValueError("APART_ALONE: a problem is taken apart by hidden=True")
    if (
        settings.get("pick_sets") == PICK_EVERY_SET
    ):  # the bind would end the problem "brain lost" for good
        raise ValueError(
            "NIGHT_REPORT_ONLY: every set is tried in the exam's report only, not by a night"
        )
    if relearn and settings.get("saved"):  # the last full read's row holds the reader it had before
        raise ValueError("RELEARN_SAVED: `saved` would take a relearned reader for a missed change")
    if (
        own and exam != "exam.v2"
    ):  # with fewer exam texts a reader that always says the same could pass
        raise ValueError("OWN_EXAM: the owner's own problems need exam.v2")

    def night_and_tell(brain):
        night(brain)
        own_lessons.tell(brain)

    out = night_and_tell if own else night
    out = out if piece is None else Pieces(out, piece)
    # what a line of the owner is answered with
    out.listed, out.own, out.over = listed, seed if own else None, _over
    return out


def main():
    same, on = [1, 8, 60.0], [1, 9, 70.0]
    assert _end([same], 2) == CRASHED_TWICE and _end([same], 1) is None
    assert _end([same] * 3, 0) == NO_PROGRESS and _end([same, same, on], 0) is None
    assert _end([same, [1, 2, 9.0], [1, 3, 9.0]], 0) is None  # killed too soon to be judged
    print("self-check OK: two crashes end a problem, a kill ends it only without progress")


if __name__ == "__main__":
    main()
