"""Lens D follow-ups on the posed compose code (T131, 2026-12-21; COMPOSE-GUARDS-1215.md
"not built", COMPOSE-PAIRING-1215.md "still refused"):

- A retire's held read of a SOLVED composite reads it with its parts. Before this, `read_held`
  refused a composite read without the parts' answers, so a shared retire raised whenever any
  composite was solved, and so did a retire of a solved composite's own unit. Now the composite
  is judged in the shared admit's form: its probe on the live registry and on the staged one, and
  any answer that changes counts as lost.
- The G2 2.19 compose bind check also runs at the door, before a port join stages the population.
- A compose Q's carrier restores and copies under the guard, and a damaged one is refused by name.

Throwaway homes and fixture units only; where a fixture learner holds no item, the held read is
PLANTED (disclosed, as in tests/test_retire_guard.py)."""

import pytest
from test_g9_posed_actor import _bind, _saved
from test_g10_alpha_route import PARTS, Q, _q_factory, _three_born_a
from test_g10_composite_port import _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2dii import _grower, _pop, _publish_xor
from test_posed_compose_guards_real import _parts, _q
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused


def _solve(brain, pids):
    for pid in pids:
        brain._g9_apply_source({"op": "solved", "problem_id": pid})


def _plant_strings(monkeypatch, answer):
    """PLANTED held read with real label strings (so a composite's probe answers compare):
    `answer(actor, k)` for the k-th read on that actor object."""
    counts = {}

    def fake(self, turns, **kw):
        k = counts.get(id(self), 0)
        counts[id(self)] = k + 1
        return answer(self, k)

    monkeypatch.setattr(PosedActor, "read_held", fake)


def _shared_solved(brain):
    _quiet_parts(brain)
    _bind_q(brain, w_target=0.9)
    _solve(brain, (*PARTS, Q))
    _publish_xor(brain)


def _three_born_q(brain, *, w_target=0.9):
    """Parts constructed; Q with two BORN units, 40 and 41 (a retire needs born units and leaves
    one): `test_g9_posed_actor._bind`'s admission steps on `_q_factory`'s composite factory."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
    _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
    labels = tuple(brain.brain._ixn.responses)
    units = tuple(GrownUnit(40 + i, (0.0,) * 52, 0.5, 12, 1, (0.0,) * len(labels)) for i in (0, 1))
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(Q, PROBLEMS[Q].n_teach_codes(0))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    rows, ticket = admission(
        units, Q, 0, resolve_problem=lambda p: p == Q, known_unit=ledger.known_unit
    )
    ledger.record_units(units, rows, Q, 0)
    ledger.record_spend(Q, len(units), 3)
    ticket.consume(rows)
    factory = _q_factory(brain, w_target=w_target)
    factory.update(
        population_origin="born",
        units=unit_rows(units),
        birth_rows=list(ledger.birth_records().values()),
        w_feed=[[0.0] * len(units) for _ in range(256)],
        attachments=[{**r, "target": u.unit_id} for u in units for r in factory["attachments"]],
        out_eligible=[[True] * len(labels) for _ in units],
    )
    brain.bind_part_d_reader(factory)
    assert brain._r2_fault is None
    return brain._g9_actors[Q]


# ---- the retire's held read of a solved composite --------------------------------------------


def test_a_shared_retire_with_a_solved_composite_is_judged_and_never_raises():
    """Real reads: before the fix this raised "composite held read needs the parts' answers"."""
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        assert sorted((*PARTS, Q))[0] == Q  # the solved actors are judged in this order
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        # Q was read with its parts and passed; the quiet fixture parts then hold no item, which
        # refuses by the plain rule (unchanged), naming the part
        assert row["kind"] == "retire_refused" and row["reason"] == "held read holds no item"
        assert row["judged"] in PARTS, row


def test_a_shared_retire_refuses_when_the_staged_composite_answers_differ(monkeypatch):
    """PLANTED: every live actor answers GOAL; the staged composite changes its first answer."""
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        before, n = _pop(brain), len(_sources())
        live = dict(brain._g9_actors)

        def answer(actor, k):
            pid = actor.factory["problem_id"]
            if actor is live[pid] or pid != Q:
                return "GOAL"
            return "GREET" if k == 0 else "GOAL"

        _plant_strings(monkeypatch, answer)
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "held items lost"
        assert row["lost"] == {Q: [0]}
        assert len(_sources()) == n and _pop(brain) == before


def test_a_shared_retire_with_unchanged_composite_answers_journals_it_as_judged(monkeypatch):
    """PLANTED: the parts answer GOAL, live and staged; Q, live and staged, answers its own solve
    baseline (the probe on its solve row, read for real), so ruling F's check sees no change. The
    composite is judged and counted."""
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        base = brain._g9_actors[Q].factory["composite_solved"]["probe"]

        def answer(actor, k):
            return base[k % len(base)] if actor.factory["problem_id"] == Q else "GOAL"

        _plant_strings(monkeypatch, answer)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        src = _sources()[-1]
        assert src["op"] == "retire" and src["trial"]["lost"] == 0
        assert src["trial"]["judged"] == sorted((*PARTS, Q))
        assert 11 not in {u.unit_id for u in brain._g9_population.units}


def test_a_solved_composite_owner_retire_is_judged_with_its_parts():
    """Not shared: retiring the solved composite's own unit reads the composite with its live
    parts (real reads; before the fix this raised)."""
    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        row = brain.retire_posed_unit(Q, 40, ledger=_grower())
        assert row is None, row
        assert [u.unit_id for u in brain._g9_actors[Q].units] == [41]


def test_a_solved_composite_owner_retire_refuses_a_changed_answer(monkeypatch):
    """PLANTED: the staged owner (a new object) changes its first answer."""
    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        live = dict(brain._g9_actors)
        uid = 40

        def answer(actor, k):
            if actor is live[actor.factory["problem_id"]]:
                return "GOAL"
            return "GREET" if k == 0 else "GOAL"

        _plant_strings(monkeypatch, answer)
        row = brain.retire_posed_unit(Q, uid, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "held items lost"
        assert row["lost"] == [0]
        assert uid in {u.unit_id for u in brain._g9_actors[Q].units}


def test_a_plain_owner_retire_keeps_the_correctness_rule(monkeypatch):
    """Non-composites are unchanged: right before, wrong after is lost; a changed wrong answer
    is not (the composite rule counts any change)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        _three_born_a(brain)  # ii.xor born, ii.twin constructed, Q constructed (left unsolved)
        _solve(brain, PARTS)
        live = dict(brain._g9_actors)
        uid = live["ii.xor"].units[0].unit_id

        def answer(actor, k):
            return "GOAL" if actor is live[actor.factory["problem_id"]] else "MEMORY"

        _plant_strings(monkeypatch, answer)
        row = brain.retire_posed_unit("ii.xor", uid, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "held items lost"
        (epoch,) = PROBLEMS["ii.xor"].teach_epochs(live["ii.xor"].factory["seed"], 1)
        goal = [i for i, ep in enumerate(epoch) if ep[-1].label == "GOAL"]
        assert goal and row["lost"] == goal  # a wrong answer that changes is not lost


# ---- the compose bind check at the door ------------------------------------------------------


@pytest.mark.pool
def test_a_bad_compose_bind_on_a_port_brain_is_refused_before_any_join(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        before, n = _pop(brain), len(_sources())
        joins = []
        real = Brain._g9_port_join
        monkeypatch.setattr(
            Brain, "_g9_port_join", lambda self, *a, **k: joins.append(1) or real(self, *a, **k)
        )
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            brain.bind_part_d_reader(_q(brain, "cq.and", list(reversed(PARTS))))
        with pytest.raises(PosedRefused, match="COMPOSE_NOT_A_PART"):
            brain.bind_part_d_reader(_q(brain, Q, ["ii.xor", "cq.null"]))
        assert joins == [] and len(_sources()) == n and _pop(brain) == before
        assert "cq.and" not in brain._g9_actors and Q not in brain._g9_actors


# ---- a compose Q's carrier: restore and copy --------------------------------------------------


def _saved_compose(brain, pid):
    _parts(brain)
    brain.bind_part_d_reader(_q(brain, pid))
    assert brain._r2_fault is None
    record = brain.held_output_record(pid)
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    return record


@pytest.mark.pool
def test_a_compose_q_carrier_restores_and_copies_reading_the_same():
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        record = _saved_compose(brain, "cq.and")
        again = make_brain(seed=0, persist=True)
        try:
            assert "cq.and" not in again._g9_refused
            assert again.held_output_record("cq.and")["digest"] == record["digest"]
            copies, _ = again._g9_copy_slice(again._g9_slice_pids("cq.and"))
            staged = {**again._g9_actors, **copies}
            assert copies["cq.and"] is not again._g9_actors["cq.and"]
            assert again.held_output_record("cq.and", staged)["digest"] == record["digest"]
        finally:
            again.close()


@pytest.mark.pool
def test_a_compose_q_carrier_with_its_parts_reversed_is_refused_alone_and_kept():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        _saved_compose(brain, "cq.and")
        rec, carrier = _saved("cq.and")
        parts = _find_parts(carrier)
        assert parts == list(PARTS)
        parts.reverse()
        assert home.save_state("interaction_learner.json", rec)
        again = make_brain(seed=0, persist=True)
        try:
            assert "cq.and" not in again._g9_actors
            entry = again._g9_refused["cq.and"]
            assert "COMPOSE_COMPOSITE_ONLY" in entry["reason"] and entry["carrier"]
            assert set(PARTS) <= set(again._g9_actors)  # the parts restore; Q alone is refused
        finally:
            again.close()


def _find_parts(tree):
    """The saved composite's `parts` list inside the carrier's codec tree (the first list that
    equals PARTS under a `parts` key), returned live so the test can damage it in place."""
    stack = [tree]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "parts" and _plain(value) == list(PARTS):
                    return value if isinstance(value, list) else value["items"]
                stack.append(value)
        elif isinstance(node, list):
            stack.extend(node)
    raise AssertionError("no saved parts list in the carrier")


def _plain(value):
    if isinstance(value, dict) and "items" in value:
        return _plain(value["items"])
    return value
