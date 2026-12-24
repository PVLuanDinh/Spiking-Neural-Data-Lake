"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p), the pose and the run of one problem. No seed is claimed
here, and nothing here gives a problem another one's units (that is G10's build)."""

import copy
import os

from snn_data_lake.growth.grower import TRIAL_KIND
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments.growth_confirm import BUDGET_KIND, K_MAX

#: amendment (p) 9: one row for each start of a problem's teaching, and the two ends it adds
START_KIND = "shared_start"
CRASHED_TWICE = "crashed twice"
NO_PROGRESS = "no progress after two starts"


def mark(ledger):
    """G3 amendment (p): every `gs.` problem on `ledger` opens at the first budget. The marker's one writer."""
    from snn_data_lake.substrate.home import assert_not_live_home

    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    if any(r.get("kind") == BUDGET_KIND for r in ledger.events()):
        raise LedgerError(
            "FLAT_FIRST_ORDER: this ledger is the growth confirmation's (amendment (o))"
        )
    ledger.mark_flat_shared()


def pose(brain, problem_id, seed):
    """One `gs.` problem posed on `brain` under exam.v1, beside every problem it has solved. Its new units
    reach this problem alone, and its batches are placed by its own count, not the whole brain's. The units
    and their feed are the growth confirmation's `learned` arm, "column.v1" on join_law_ordinal.v3: amendment
    (p) 8. Every result says "learned source, not compared with random units here"."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import taught_problems as tp

    problem, grower, epochs = tp.GS_PROBLEMS[problem_id], brain.grower, tp.GS_FIT_EPOCHS
    ledger = grower.ledger
    solved = [
        p for p in ledger.problem_ids() if p != problem_id and ledger.ledger(p).state == "SOLVED"
    ]
    if solved and not ledger.units():  # N39 B3, F8: no reader joins a brain without units
        raise LedgerError("NO_UNIT_SET: no unit set, this brain is not usable as a start")
    factory, kw = _start_factory(brain, problem_id, seed)
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch)
        for epoch in problem.teach_epochs(seed, tp.GS_ATTEMPTS * epochs)
    )
    kw["projections"], kw["feed_law"] = fr.apply_feed_law(
        brain.reservoir, seed, problem_id, gc.BATCH, kw["projections"], name="join_law_ordinal.v3"
    )
    kw["growth_fix"] = {"source": "column.v1", "check": "exam.v1", "fit_epochs": epochs}
    kw["scope"] = {"train": [problem_id], "served": []}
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
        kw["held"] = {p: gl.held_problem(tp.GS_PROBLEMS[p], seed) for p in solved}
        kw["report"] = lambda: {  # None until this process has taken its first exam
            "exam_wrong": loop.learner.last_check and len(loop.learner.last_check["wrong"])
        }
    loop = grower.pose_taught(brain, problem, factory=factory, **kw)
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
    return pp.reader_weights_digest(actor.reader.learner.neurons)


def _starts(ledger, problem_id):
    return [
        r for r in ledger.events() if r.get("kind") == START_KIND and r["problem_id"] == problem_id
    ]


def _start(brain, problem_id, seed):
    """Amendment (p) 9 points 4 to 6: write this start's row, or refuse it before anything is written.
    The name of the end when this start is one too many, else None."""
    ledger, earlier = brain.grower.ledger, _starts(brain.grower.ledger, problem_id)
    code = gc.code_identity()
    machine = code.pop("machine")
    if earlier and earlier[0]["code"] != code:
        raise LedgerError(f"SHARED_CODE: {problem_id!r} began on {earlier[0]['code']}, not {code}")
    check = _machine_check(brain, problem_id, seed)
    if earlier and earlier[0]["check"] != check:
        raise LedgerError(f"SHARED_MACHINE: this machine does not answer as {problem_id!r}'s first")
    actor = brain._g9_actors.get(problem_id)
    row = {
        "kind": START_KIND,
        "problem_id": problem_id,
        "code": code,
        "machine": machine,
        "check": check,
        "rows": sum(r["op"] != "open" for r in ledger._problem_rows(problem_id)),
        "lessons": 0 if actor is None else actor.teaches,
        "cause": None,
    }
    if earlier:
        row["cause"] = "crash" if earlier[-1]["machine"] == machine else "machine replaced"
    ledger.record_event(row)
    starts = [*earlier, row]
    if sum(r["cause"] == "crash" for r in starts) >= 2:
        return CRASHED_TWICE
    if len(starts) > 3 and len({(r["rows"], r["lessons"]) for r in starts[-4:]}) == 1:
        return NO_PROGRESS
    return None


def outcome(brain, problem_id):
    """What every result gives beside the ledger record, amendment (p) 9 point 8."""
    ledger, actor = brain.grower.ledger, brain._g9_actors[problem_id]
    held = set(actor.segment_ids())
    return {
        "restarts": [r["cause"] for r in _starts(ledger, problem_id)[1:]],
        "units_spent": ledger.ledger(problem_id).spend_units,
        "units_in_use": sum(
            r["problem_id"] == problem_id and r["unit_id"] in held for r in ledger.units()
        ),
        "batches_lost": sum(
            r.get("kind") == TRIAL_KIND
            and r["problem_id"] == problem_id
            and r["reason"].startswith("unfinished trial")
            for r in ledger.events()
        ),
    }


def teach(brain, problem_id, seed):
    """Pose one problem and run it: a further draw only when the last one is used up. Its ledger record.
    Called again after a stop it goes on where the ledger stands (amendment (p) 9); a problem that is
    solved or ended by name is left as it is."""
    from snn_data_lake.growth.batch_reconciler import reconcile_batches
    from snn_data_lake.readout import taught_problems as tp

    ledger, rec = brain.grower.ledger, None
    actor = brain._g9_actors.get(problem_id)
    if (
        actor is not None and actor.reader.solved is not None
    ):  # told already: the engine poses no more
        return ledger.ledger(problem_id)

    def next_draw():
        states = [r for r in ledger._problem_rows(problem_id) if r["op"] == "state"]
        return (
            bool(states)
            and states[-1].get("reason") not in (CRASHED_TWICE, NO_PROGRESS)
            and ledger.ledger(problem_id).budgets_drawn < K_MAX
            and ledger.shared_draw_used_up(problem_id)
        )

    if ledger.run_ended(problem_id) and not next_draw():
        return ledger.ledger(problem_id)
    reconcile_batches(ledger, problem_id)  # a half-written batch: this brain is lost, by name
    end = _start(brain, problem_id, seed)
    if end is not None and not (
        problem_id in ledger.problem_ids() and ledger.ledger(problem_id).state == "SOLVED"
    ):
        ledger.open_problem(problem_id, tp.GS_PROBLEMS[problem_id].n_teach_codes(seed), exam=True)
        ledger.set_state(problem_id, "UNSOLVED", reason=end)
        return ledger.ledger(problem_id)
    pose(brain, problem_id, seed)
    while rec is None or next_draw():
        if next_draw():  # also at the start: a restart between two draws goes on with the next
            ledger.new_teaching(problem_id)
        rec = brain.grower.run(problem_id)
    return rec
