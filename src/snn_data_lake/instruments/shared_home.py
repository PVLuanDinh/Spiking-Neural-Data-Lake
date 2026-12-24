"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p), the pose and the run of one problem. No seed is claimed
here, and nothing here gives a problem another one's units (that is G10's build)."""

import copy
import os

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments.growth_confirm import BUDGET_KIND, K_MAX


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
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    problem, grower, epochs = tp.GS_PROBLEMS[problem_id], brain.grower, tp.GS_FIT_EPOCHS
    ledger = grower.ledger
    solved = [
        p for p in ledger.problem_ids() if p != problem_id and ledger.ledger(p).state == "SOLVED"
    ]
    if solved and not ledger.units():  # N39 B3, F8: no reader joins a brain without units
        raise LedgerError("NO_UNIT_SET: no unit set, this brain is not usable as a start")
    _, kw = gc.pose(brain, "c1d", seed, "learned", epochs)  # the reader, the returns and the site
    kw["factory"] |= {"problem_id": problem_id, "teach_cap": pp.teach_cap_for(problem_id, seed)}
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
        kw["factory"] = copy.deepcopy(brain._g9_actors[problem_id].factory)
    if solved:
        kw["held"] = {p: gl.held_problem(tp.GS_PROBLEMS[p], seed) for p in solved}
        kw["report"] = lambda: {  # None until this process has taken its first exam
            "exam_wrong": loop.learner.last_check and len(loop.learner.last_check["wrong"])
        }
    loop = grower.pose_taught(brain, problem, **kw)
    return loop


def teach(brain, problem_id, seed):
    """Pose one problem and run it: a further draw only when the last one is used up. Its ledger record.
    Called again after a restart it goes on where the ledger stands; a solved problem is left as it is."""
    ledger, rec = brain.grower.ledger, None
    actor = brain._g9_actors.get(problem_id)
    if (
        actor is not None and actor.reader.solved is not None
    ):  # told already: the engine poses no more
        return ledger.ledger(problem_id)
    pose(brain, problem_id, seed)

    def next_draw():
        return (
            problem_id in ledger.problem_ids()
            and ledger.ledger(problem_id).budgets_drawn < K_MAX
            and ledger.shared_draw_used_up(problem_id)
        )

    while rec is None or next_draw():
        if next_draw():  # also at the start: a restart between two draws goes on with the next
            ledger.new_teaching(problem_id)
        rec = brain.grower.run(problem_id)
    return rec
