"""pairs_group -- the brain grows the group of neurons that hears two answers (composite form pairs.v1).

The group is born WHOLE AT THE BIND: 36 units, nine for each pair of two answers. They get their place and
label from the same function as every grown unit (`growth_loop.make_admission`), birth rows in the brain's
own ledger and one spend row from the problem's own budget. Then the problem is bound with them. They are
not admitted: `admit` marks a new unit as one that may learn to vote, which this form refuses, and half a
group can't be joined. What `admit` does and this path doesn't: the door spends the ticket (here
`grow_pairs` does, against the rows in the lake), and every other solved problem is read once more on a
staged copy (here a test compares those reads). The group never grows past 36.

The wiring is a written rule. The brain doesn't find the pairs; the reader learns from lessons which of them
mean yes.

Birth rows can never be removed, so what the bind can refuse is asked before the first one. A call that was
stopped after its spend row is finished by the next call, with the same units, unless another problem grew on
the shared population in between: then the units' ids are too low to join. That call, and one that was stopped
before its spend row (`batch_reconciler`), is refused by name, and the problem stays closed for good.

Beside a solved group that lost an answer no group is born: the look that a trial takes when it opens comes
first here too. Once the old group is mended the same call goes through. The order then matters: mend, finish a
group that was stopped after its births, and only then let another problem grow.

A part that is a recipe must be solved. The parts of a web group (`composite.web`) are questions, and their
answers come from web records: such a part must be ready (`web_records.ready`).

Design: specs/022-unified-brain-arc/evidence/pairs-group-born-DESIGN-1227.md.

OFF: its one caller is night practice's `combine` (instruments/combined_skill.py), and it refuses the living brain. Its checks need a whole brain, so
they are tests/test_pairs_group.py.
"""

import copy
import hashlib
import itertools

from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3, ordinal_law_column
from snn_data_lake.readout.posed_problem import (
    COMPOSITE_PAIRS,
    COMPOSITE_PORT,
    COMPOSITE_WINDOW,
    PAIRS_THRESHOLD,
    READER_CODE_EVENT,
    READER_TEACH_RULE,
    PosedActor,
    _need,
    _reader_learner,
    compose_bind_check,
    composite_sources,
    pairs_check,
    reader_d1,
    teach_cap_for,
    units_from_rows,
)
from snn_data_lake.readout.taught_problems import LABELS, TWO_PROBLEMS, growth_refusal
from snn_data_lake.sensorimotor.web_records import ready

#: Nine units for each of the four pairs, every ninth unit inhibitory. Fixed: no stop rule, nothing to tune.
PAIRS_UNITS = 36
_COLUMN = 9  # growth's own batch: the ninth unit's sign and feed (join_law_ordinal)


def pairs_factory(brain, start, first=0):
    """`start`, the bind factory of a composite reader without units, with the group in it, placed by hand:
    unit ids from `first` on, each unit with one answer of either part, the four pairs in turn."""
    problem, seed, labels = start["problem_id"], start["seed"], start["labels"]
    said = [composite_sources([part], LABELS) for part in start["composite"]["parts"]]
    pairs = itertools.islice(itertools.cycle(itertools.product(*said)), PAIRS_UNITS)
    columns = [
        ordinal_law_column(brain.reservoir, seed, problem, j, _COLUMN, JOIN_LAW_ORDINAL_V3)
        for j in range(PAIRS_UNITS)
    ]
    connection = {"sign": 1, "weight": 1.0, "delay": 0}
    connection["receipt"] = hashlib.sha256(COMPOSITE_PAIRS.encode()).hexdigest()  # the wiring rule
    return copy.deepcopy(start) | {
        "arm": "RSTDP_D",
        "population_origin": "constructed",
        "birth_rows": [],
        "units": [
            {
                "unit_id": first + j,
                "w_in": [0.0] * 52,
                "threshold": PAIRS_THRESHOLD,
                "window": COMPOSITE_WINDOW,
                "sign": -1 if j % _COLUMN == _COLUMN - 1 else 1,
                "out": [0.0] * len(labels),
                "active": True,
            }
            for j in range(PAIRS_UNITS)
        ],
        "w_feed": [list(row) for row in zip(*columns, strict=True)],
        "out_eligible": [[False] * len(labels) for _ in range(PAIRS_UNITS)],
        "t_post_g": COMPOSITE_WINDOW + 3.0,
        "attachments": [
            {"source": source, "target": first + j, **connection}
            for j, pair in enumerate(pairs)
            for source in pair
        ],
        "composite": {**start["composite"], "form": COMPOSITE_PAIRS},
        "reader_code": READER_CODE_EVENT,
        "reader_teach": READER_TEACH_RULE,
        "trace": "per_event",
        "m_r": reader_d1(_reader_learner(tuple(labels), seed, READER_CODE_EVENT)),
        "teach_cap": teach_cap_for(problem, seed),
    }


def grow_pairs(brain, start, seed):
    """Grow the group for `start`'s problem, which is open on the brain's ledger and not bound yet, and bind
    it. `seed` places the units (make_admission's, 9000 to 9999). Returns the bound actor."""
    from snn_data_lake.growth.batch_reconciler import reconcile_batches
    from snn_data_lake.growth.grower import _held_fillers
    from snn_data_lake.growth.growth_loop import Ledger, composite_bind_check, make_admission
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    problem, parts = start["problem_id"], start["composite"]["parts"]
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),  # as all growth here
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
        seed=seed,
    )
    with brain._r2_lock:
        _need(not brain._g9_on_live_home(), "PAIRS_LIVE: no such group in the living brain")
        _need(brain._r2_fault is None, "PAIRS_STOPPED: the brain is stopped")
        busy = {
            "a problem that could not be restored": brain._g9_waiting(),
            "a bracket that was left open": brain._g9_unabandoned,
            "an open bracket": brain._g9_bracket,
            "an open trial": brain._g9_trial,
        }
        busy = [name for name, held in busy.items() if held not in (None, {})]
        _need(not busy, f"PAIRS_BUSY: the brain has {', '.join(busy)}")
        actors = brain._g9_actors
        _need(problem not in actors, f"PAIRS_BOUND: {problem} already has its neurons")
        away = [part for part in parts if part not in actors]
        _need(not away, f"PAIRS_PARTS: {away} not bound")
        if "web" in start["composite"]:
            unsolved = [line for line in start["composite"]["web"]["lines"] if not ready(line)]
        else:
            unsolved = [part for part in parts if actors[part].reader.solved is None]
        _need(not unsolved, f"PAIRS_PARTS: {unsolved} not solved")
        _need(
            all(actors[part].factory.get("teach_key") == start.get("teach_key") for part in parts),
            "PAIRS_TEACH_KEY: the group and its parts are taught under one key",
        )
        ledger = Ledger._over_owner_store(brain._g9_store, None)
        _need(problem in ledger.problem_ids(), f"PAIRS_CLOSED: {problem} isn't open on the ledger")
        moved = brain._g9_marked_groups_moved(sorted(actors), {})
        _need(moved is None, moved)  # an old group is broken: mend it first, then call again

        born = [r for r in ledger.units() if r["problem_id"] == problem]
        if born:
            reconcile_batches(ledger, problem)
            first = born[0]["unit_id"]
        else:
            rec = ledger.ledger(problem)
            left = rec.budget - rec.spend_since_teach
            _need(rec.open and left >= PAIRS_UNITS, f"PAIRS_BUDGET: {left} left, {rec.state}")
            # these units are plain ones (reviewer D); a problem of two kinds has `_two_kinds_check` instead
            if not (problem in TWO_PROBLEMS and ledger.mixed_terms()):
                why = _held_fillers(ledger, problem, None)
                _need(why is None, why)
            held = [u.unit_id for actor in actors.values() for u in actor.units]
            first = max(ledger.next_unit_id(), *(uid + 1 for uid in held), 0)
        factory = pairs_factory(brain, start, first) | {"population_origin": "born"}
        composite_bind_check(ledger, problem, factory)
        if born:
            _two_kinds_check(factory, born)
            _try_join(brain, factory | {"birth_rows": born})
        else:
            units = units_from_rows(factory["units"], len(start["labels"]))
            batch = ledger.next_batch_id()
            labels, ticket = admission(
                units,
                problem,
                batch,
                resolve_problem=lambda p: growth_refusal(p) is None,
                known_unit=ledger.known_unit,
            )
            scope = {"scope": [problem]} if brain._g9_port_mode else {}
            rows = [
                ledger._birth_row(unit, label, problem, batch) | scope
                for unit, label in zip(units, labels, strict=True)
            ]
            _two_kinds_check(factory, rows)
            _try_join(brain, factory | {"birth_rows": rows})
            extra = {unit.unit_id: scope for unit in units}
            ledger.record_units(units, labels, problem, batch, extra=extra)
            ledger.record_spend(problem, len(units), 0)  # nothing was searched
            born = [r for r in ledger.units() if r["problem_id"] == problem]
            ticket.consume(born)
        brain.bind_part_d_reader(factory | {"birth_rows": born})
        return brain._g9_actors[problem]


def _two_kinds_check(factory, rows):
    """A problem of two kinds stands beside one with fillers, where no plain unit that hears words may be born. Its
    units hear none, and each has its own problem's scope, so the join compares every earlier answer exactly
    (amendment (r), its line of 2027-01-02)."""
    problem = factory["problem_id"]
    if problem in TWO_PROBLEMS:
        why = pairs_check(factory)
        _need(why is None, f"COMPOSITE_PAIRS: {why}")
        _need(
            all(r.get("scope") == [problem] for r in rows),
            f"TWO_SCOPE: each unit of {problem} is born for it alone, on a shared population",
        )


def _try_join(brain, factory):
    """What the bind can refuse (the form, the joining, silence), refused now: the door's own steps with
    the very ids, feed, scope and birth rows that the bind gets. Nothing is written, and the brain is as
    it was afterwards, also when a step fails halfway. The caller holds the brain's lock."""
    compose_bind_check(factory)
    tried = copy.deepcopy(factory)
    rows = brain._g9_birth_records() | {r["unit_id"]: r for r in factory["birth_rows"]}
    if not brain._g9_port_mode:
        PosedActor(tried, rows, brain._reservoir_of)
        return
    before, counts = brain._g9_snapshot(), copy.deepcopy(brain._g9_port_counts)
    try:
        tried["composite_port"] = COMPOSITE_PORT  # the door adds it
        brain._g9_port_join(brain._g9_actors, tried, rows)
    finally:
        brain._g9_restore(before)
        brain._g9_port_counts = counts
