"""FEED-only slice of the join contrast's pilot (JOIN-CONTRAST-PREREG-DRAFT-1205.md, frozen
sha256 a7c830b1...; amendment A1 proposed). NOT RUN: the grown unit's feed-column law (B2) is in
debate, so `run_feed_seed` takes it as one injected function, and a missing law is REFUSED.

One seed, one throwaway home, the posed path on F32's reset fork of THE reservoir:
1. bind problem A through CanonicalGrowthAdapter.for_brain, every unit id the source can emit
   carrying its feed column (`feed_column(pool, seed, unit_id, sign)`) and return rows
   (`return_rows(labels)`);
2. grow A with GrowthLoop over the adapter's own grown_source (G3's batch shape) until A is
   solved or paused;
3. if A is solved, bind problem B (no growth) and teach it in the budget grid's steps, reading
   B's held-out ("future") accuracy after each cumulative step, then A's held-out accuracy (the
   guard) once at the end.
A seed whose A is not solved reads `{"solved_a": False, ...}` and nothing else (amendment A1).

Seeds: only the claimed pilot block (9960-9967) or a fixture seed the board marked;
`run_feed_seed` does not check the board, its caller does.
"""

import gc

import numpy as np

from snn_data_lake.growth.feed_readout import (
    check_feed_record,
    feed_column_record,
    require_out_degree,
)

GRID = (25, 50, 100, 200, 400)  # the frozen budget grid (prereg r2 pre-pilot text)
BATCH = 9  # G3's batch: 8 E + 1 I (grown_source's shape)
#: attempts the growth loop may make on A: one per admitted batch under the first budget, plus
#: a_max idle attempts; the schedule is frozen at bind and an attempt past its end is refused
ATTEMPTS = -(-52 // BATCH) + 3
#: unit ids that carry a projection: one whole BATCH per attempt (grown_source's counter advances
#: per drawn candidate, admitted or not); a later id is refused by the adapter
#: (G9_PROJECTION_REQUIRED)
MAX_UNIT_IDS = ATTEMPTS * BATCH


def _accuracy(reads):
    return sum(answer == label for answer, label in reads) / len(reads)


def _read(owner, problem, seed, split):
    from snn_data_lake.readout import taught_problems as tp

    actor = owner._g9_actors[problem.id]
    return _accuracy(
        tp.read_split(
            problem,
            seed,
            split,
            lambda episode: owner.read_part_d_episode(
                problem.id,
                episode,
                neuron_mask=[True] * len(actor.reader.learner.neurons),
                return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
                return_neutered=False,
            ),
        )
    )


def _factory(owner, problem, seed):
    labels = list(owner.brain._ixn.responses)
    return {
        "problem_id": problem.id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(owner.reservoir.n)],
        "t_post_g": 15.0,
        "source_signs": {label: 1 for label in labels},
        "attachments": [],
        "out_eligible": [],
    }


def _bind(owner, problem, seed, projections, epochs):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    schedule = tuple(
        tuple(tuple(episode) for episode in epoch) for epoch in problem.teach_epochs(seed, epochs)
    )
    return CanonicalGrowthAdapter.for_brain(
        owner,
        problem,
        factory=_factory(owner, problem, seed),
        teach_schedule=schedule,
        projections=projections,
    )


def unit_sign(ordinal):
    """The Dale sign grown_source gives the problem's candidate `ordinal` (0 = its first): every
    draw is one whole BATCH and its LAST unit is the inhibitory one (growth_loop.grown_source, G3
    3.4)."""
    return -1 if ordinal % BATCH == BATCH - 1 else 1


def zero_return_rows(labels):
    """A2 item 4: a grown unit's return rows start at zero, one per label, each with its source's
    sign (_factory's source_signs: +1)."""
    return [{"source": label, "sign": 1, "weight": 0.0, "delay": 0} for label in labels]


def run_feed_seed(seed, *, feed_column, return_rows, problem_a, problem_b, epochs=400, site=None):
    """The FEED arm on one seed (module docstring). `feed_column(pool, seed, unit_id, sign)` returns
    that unit's pool.n feed weights (the B2 law, A2: feed_readout.join_law_feed_column);
    `return_rows(labels)` its return rows (A2: zero_return_rows). REFUSED: no law given, or the A2
    floor guard fails on the bound pool."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import BudgetValues, GrowthLoop, Ledger, make_admission
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home

    if not callable(feed_column) or not callable(return_rows):
        raise ValueError("REFUSED: the feed-column law (B2) and the return rows must be given")
    site = site or {"site": (0.5 / 14, 1.5 / 4), "centre_um": (0.0, 0.0), "density_per_mm2": 2.7e4}
    with home.throwaway_home():
        owner = make_brain(seed=seed, persist=True)
        try:
            if owner._r2_fault is not None:
                raise RuntimeError(f"REFUSED: the brain booted with an R2 fault: {owner._r2_fault}")
            labels = list(owner.brain._ixn.responses)
            pool = owner.reservoir
            degrees = require_out_degree(pool)  # A2 item 2, before any seed reads
            ledger = Ledger(home.knowledge_path(), BudgetValues(first=tp.FIRST_BUDGET, beta=None))
            base = ledger.next_unit_id()  # ids are lake-unique (G9 R-KEY-UNIQUE)
            columns = {
                uid: feed_column(pool, seed, uid, unit_sign(uid - base))
                for uid in range(base, base + MAX_UNIT_IDS)
            }
            records = {
                uid: feed_column_record(col, seed, uid, pool) for uid, col in columns.items()
            }
            projections = {
                str(uid): {"feed": [float(w) for w in col], "return": return_rows(labels)}
                for uid, col in columns.items()
            }
            adapter = _bind(owner, problem_a, seed, projections, epochs * ATTEMPTS)
            loop = GrowthLoop(
                adapter,
                problem_a.id,
                ledger,
                adapter.grown_source(ledger),
                BATCH,
                epochs=epochs,
                n_codes=problem_a.n_teach_codes(seed),
                admission=make_admission(seed=seed, **site),
                resolve_problem=lambda pid: pid == problem_a.id,
            )
            record = loop.run()
            # A2 condition 5, folds 1-3: checked here, before any result of the seed is opened; a
            # refusal excludes the seed from EVERY arm, named and counted (no admission follows
            # the join point, so no arm can refuse alone)
            try:
                for uid in (u.unit_id for u in adapter.segment if u.unit_id in records):
                    check_feed_record(records[uid], pool)
            except ValueError as refusal:
                return {"seed": seed, "excluded": "feed_structure", "reason": str(refusal)}
            out = {"seed": seed, "solved_a": record.state == "SOLVED", "state_a": record.state}
            out["units_a"] = len(adapter.segment)
            # disclosure 2026-12-05 (reviewer B): growth past the first admission is licensed by
            # the frozen-only certificate, so each seed records its number of admission batches
            out["admission_batches_a"] = len(
                {r["batch_id"] for r in ledger.units() if r["problem_id"] == problem_a.id}
            )
            # report only (reviewer D): what the certificate reads with the admitted units passed in
            from snn_data_lake.growth import capacity_certificate

            out["certificate_with_units_a"] = capacity_certificate.diagnose(
                adapter.learner, adapter._texts, adapter._labels, units=tuple(adapter.segment)
            ).kind
            out["expected_out_degree"] = degrees
            grown = [u.unit_id for u in adapter.segment if u.unit_id in columns]
            targets = {uid: int(np.count_nonzero(columns[uid])) for uid in grown}
            out["targets_per_unit"] = targets
            out["feed_records"] = {uid: records[uid] for uid in grown}
            # A2: a zero-target unit is counted, never redrawn; its seed leaves every paired FEED
            # comparison and is counted
            out["void_units"] = [uid for uid, t in targets.items() if t == 0]
            out["void_for_feed"] = bool(out["void_units"])
            if not out["solved_a"]:
                return out
            b = _bind(owner, problem_b, seed, {}, GRID[-1])
            taught, curve = 0, {}
            for budget in GRID:
                b.attempt(budget - taught)
                taught = budget
                curve[budget] = _read(owner, problem_b, seed, "future")
            out["b_future_by_budget"] = curve
            out["a_future"] = _read(owner, problem_a, seed, "future")
            return out
        finally:
            owner.close()
            del owner
            gc.collect()
