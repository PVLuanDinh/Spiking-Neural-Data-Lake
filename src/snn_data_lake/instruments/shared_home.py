"""Several five-word problems in one brain (specs/022-unified-brain-arc/evidence/
g3-five-word-shared-home-DESIGN-1223.md r3, signed by A and B). Throwaway homes only, off by default.
Built so far: the ledger marker of amendment (p), the pose and the run of one problem. No seed is claimed
here, and nothing here gives a problem another one's units (that is G10's build)."""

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
    solved = [p for p in ledger.problem_ids() if ledger.ledger(p).state == "SOLVED"]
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
    if solved:
        kw["held"] = {p: grower.problems[p].learner.as_held() for p in solved}
        kw["report"] = lambda: {"exam_wrong": len(loop.learner.last_check["wrong"])}
    loop = grower.pose_taught(brain, problem, **kw)
    return loop


def teach(brain, problem_id, seed):
    """Pose one problem and run it: a further draw only when the last one is used up. Its ledger record."""
    grower = brain.grower
    pose(brain, problem_id, seed)
    rec = grower.run(problem_id)
    while (
        rec.state == "UNSOLVED"
        and rec.budgets_drawn < K_MAX
        and rec.spend_since_teach + gc.BATCH > rec.budget
    ):
        grower.ledger.new_teaching(problem_id)
        rec = grower.run(problem_id)
    return rec
