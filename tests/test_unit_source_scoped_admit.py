"""Unit-source re-cut, door reds (A+B 2026-12-07 13:26Z B form + finding of the dev smoke): a shared
admit onto a population holding a SOLVED composite restages it (its solve-row field
composite_solved rode into the staged bind check and refused "factory fields"); an a2-scoped unit's
step 2 silence is judged only on actors in its scope, non-owners stay protected by step 3; the
scope tripwire sits on the read path."""

import copy

import pytest
from test_g10_shared_admit import _live_true, _unit, _value_and_ticket
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _bind_b, _two

from snn_data_lake.readout.posed_problem import PosedRefused


def _solved_q(brain):
    from test_g9_posed_actor import _teach
    from test_g10_alpha_route import Q
    from test_g10_composite_port import _bind_q, _quiet_parts

    a, _b = _quiet_parts(brain)
    _bind_q(brain)
    _teach(brain, a)
    for part in ("ii.xor", "ii.twin", Q):  # the test marks them solved (door op), disclosed
        brain._g9_apply_source({"op": "solved", "problem_id": part})
    assert "composite_solved" in brain._g9_actors[Q].factory
    return Q


def test_r_shared_admit_restages_a_solved_composite(monkeypatch):
    with _port_brain() as (brain, _):
        q = _solved_q(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "i.S0C0", _unit(60))
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed and 60 in brain._g9_actors["i.S0C0"].segment_ids()
        assert "composite_solved" in brain._g9_actors[q].factory


def _scoped_value(brain, pid, unit, col):
    """_value_and_ticket with an a2 birth row (scope [pid], feed_column, feed_rule) and `col` as the
    new unit's feed column."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.substrate import home

    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    actor = brain._g9_actors[pid]
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    batch = ledger.next_batch_id()
    labels, ticket = admission(
        (unit,), pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    extra = {unit.unit_id: {"feed_column": list(col), "feed_rule": gl.COLUMN_RULE, "scope": [pid]}}
    ledger.record_units((unit,), labels, pid, batch, extra=extra)
    ledger.record_spend(pid, 1, 1)
    seg = actor.segment_units()
    attachments = copy.deepcopy(actor.factory["attachments"]) + [
        {
            "source": label,
            "target": unit.unit_id,
            "sign": 1,
            "weight": 0.2,  # the fixture-width weight: the warm bound alone would refuse an a1 unit
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    value = {
        "op": "admit",
        "problem_id": pid,
        "units": unit_rows((*seg, unit)),
        "birth_rows": [r for r in ledger.birth_records().values() if r["problem_id"] == pid],
        "w_feed": [row + [c] for row, c in zip(actor.segment_feed(), col, strict=True)],
        "attachments": attachments,
    }
    return value, ticket


COL = [0.0] * 250 + [0.5] * 6  # a non-zero column (sign +1 unit), lines 250-255


def test_r_scoped_unit_loud_on_a_solved_non_owner_is_admitted_and_its_held_out_is_unchanged(
    monkeypatch,
):
    with _port_brain() as (brain, _):
        _two(brain)  # ii.xor solved; ii.twin unsolved (the owner)
        rec = brain.held_output_record("ii.xor")
        _live_true(monkeypatch)
        value, ticket = _scoped_value(brain, "ii.twin", _unit(12, loud=True), COL)
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed and brain._g9_population.scopes == {12: ("ii.twin",)}
        assert brain.held_output_record("ii.xor") == rec  # byte-unchanged, no tolerance


def test_r_the_same_loud_unit_unscoped_is_still_refused_at_silence():
    with _port_brain() as (brain, _):
        _two(brain)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12, loud=True))
        with pytest.raises(PosedRefused, match="GATE10_HELD_SILENCE"):
            brain._g9_apply_source(value, ticket=ticket)


def _leak(monkeypatch):
    """PLANTED scope leak: the read path's scope filter is bypassed (every column feeds every
    reader); the tripwire reads the same function, so it sees the raw feed."""
    from snn_data_lake.readout import posed_problem

    monkeypatch.setattr(posed_problem, "scoped_feed", lambda rows, scopes, pid: rows)


def test_r_planted_scope_leak_is_refused_at_step_3(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        _leak(monkeypatch)
        value, ticket = _scoped_value(brain, "ii.twin", _unit(12, loud=True), COL)
        with pytest.raises(PosedRefused, match="G9_SCOPE_LEAK|held_out moved"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed and 12 not in {u.unit_id for u in brain._g9_population.units}


def test_r_read_path_tripwire_after_the_units_return_weights_move(monkeypatch):
    """A's condition: after the a2 unit's return weights move (planted) and its scope leaks
    (planted), a non-owner's read raises G9_SCOPE_LEAK (posed read and held read)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, Turn

    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        value, ticket = _scoped_value(brain, "ii.twin", _unit(12, loud=True), COL)
        brain._g9_apply_source(value, ticket=ticket)
        learned = brain._g9_population.learned
        for k, r in enumerate(learned.rows):
            if r["target"] == 12:
                learned.weights[k] += 0.5  # PLANTED: the unit's return weights moved
        _leak(monkeypatch)
        xor = brain._g9_actors["ii.xor"]
        with pytest.raises(PosedRefused, match="G9_SCOPE_LEAK: ii.xor"):
            brain.held_output_record("ii.xor")
        ep = next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1)))[0]
        with pytest.raises(PosedRefused, match="G9_SCOPE_LEAK: ii.xor"):
            brain.read_part_d_episode(
                "ii.xor",
                tuple(Turn(t.text, t.role, None) for t in ep),
                neuron_mask=[True] * len(xor.reader.learner.neurons),
                return_mask=[True] * len(xor.port.rows),
                return_neutered=False,
            )


def _plant_out(brain, q, w_in=False):
    """Move one of Q's units on the shared carrier as an out_v1 deposit would (out only), or, with
    w_in, a field the factory owns."""
    from dataclasses import replace

    pop = brain._g9_actors[q].population
    uid = brain._g9_actors[q].segment_ids()[0]
    k = [u.unit_id for u in pop.units].index(uid)
    u = pop.units[k]
    moved = (
        replace(u, w_in=tuple(v + 0.125 for v in u.w_in))
        if w_in
        else replace(u, out=(0.5 * u.sign,) + tuple(u.out[1:]))
    )
    pop.units = tuple(pop.units[:k]) + (moved,) + tuple(pop.units[k + 1 :])
    return uid, moved


def test_r_shared_admit_restages_a_composite_whose_out_learned(monkeypatch):
    with _port_brain() as (brain, _):
        q = _solved_q(brain)
        uid, moved = _plant_out(brain, q)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "i.S0C0", _unit(60))
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed and 60 in brain._g9_actors["i.S0C0"].segment_ids()
        after = {u.unit_id: u for u in brain._g9_actors[q].units}[uid]
        assert after == moved  # the learned out rides the restage unchanged


def test_r_shared_admit_still_refuses_a_carrier_whose_w_in_moved(monkeypatch):
    with _port_brain() as (brain, _):
        q = _solved_q(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        _plant_out(brain, q, w_in=True)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "i.S0C0", _unit(60))
        with pytest.raises((PosedRefused, ValueError)):  # either guard; no admit
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed
