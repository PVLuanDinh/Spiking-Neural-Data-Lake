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


def _solved_q(brain, out_v1=False):
    from test_g9_posed_actor import _teach
    from test_g10_alpha_route import Q
    from test_g10_composite_port import _bind_q, _quiet_parts
    from test_g10_unit_answer_path import _marked

    a, _b = _quiet_parts(brain)
    _bind_q(brain, factory=_marked(brain, w_target=0.8) if out_v1 else None)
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
    with pop.judging():  # PLANTED past the out-of-trial guard, which refuses this write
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


def _delivered_goal(monkeypatch):
    """Q's held reads get both parts delivered as GOAL (live and staged alike), so Q's unit fires
    and its out is on Q's read path; the parts' own reads are untouched."""
    from snn_data_lake.readout import posed_problem as pp

    read_held = pp.PosedActor.read_held

    def planted(self, turns, **kw):
        if kw.get("parts") is not None:
            kw["parts"] = ["GOAL"] * len(kw["parts"])
        return read_held(self, turns, **kw)

    monkeypatch.setattr(pp.PosedActor, "read_held", planted)


@pytest.mark.parametrize("move", [False, True])
def test_r_planted_out_change_on_a_solved_composite_is_refused_at_step_3(monkeypatch, move):
    """A 14:03Z (fix (b) accepted): the join no longer compares `out`, so a change to a solved
    composite's out during a shared admit must be caught by step 3 (held_out.v1 on its reads). Q
    answers by out_v1 with its unit firing (parts delivered GOAL); move=False is the control: the
    same admit is taken when nothing moves."""
    from dataclasses import replace

    from snn_data_lake.readout import posed_problem as pp

    with _port_brain() as (brain, _):
        q = _solved_q(brain, out_v1=True)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        _live_true(monkeypatch)
        _delivered_goal(monkeypatch)
        staged_onto = pp.PosedActor.admitted_onto

        def moved_out(self, value, birth_records, population):
            staged = staged_onto(self, value, birth_records, population)
            if move and self.factory["problem_id"] == q:
                moved = tuple(
                    replace(u, out=tuple(v + 1e6 * u.sign * (i == 0) for i, v in enumerate(u.out)))
                    for u in staged.units
                )
                with staged.population.judging():  # past the out-of-trial guard, to reach step 3
                    staged.units = moved
            return staged

        monkeypatch.setattr(pp.PosedActor, "admitted_onto", moved_out)
        live = {u.unit_id: u for u in brain._g9_actors[q].units}
        value, ticket = _value_and_ticket(brain, "i.S0C0", _unit(60))
        if not move:
            brain._g9_apply_source(value, ticket=ticket)
            assert ticket.consumed
            return
        with pytest.raises(PosedRefused, match="shared admit: held (items lost|_out moved)"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed
        assert {u.unit_id: u for u in brain._g9_actors[q].units} == live  # live carrier untouched


def test_the_scope_check_is_kept_for_every_problem_and_a_leak_in_any_is_still_refused(monkeypatch):
    """A lesson asks it for every problem, on the brain and on its staged copy: with five problems
    nothing is worked out again, and a new feed is looked at whoever it is for."""
    from types import SimpleNamespace as NS

    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.readout import posed_problem

    asked, real = [], posed_problem.scoped_feed

    def counted(rows, scopes, pid):
        asked.append(pid)
        return real(rows, scopes, pid)

    monkeypatch.setattr(posed_problem, "scoped_feed", counted)
    pids = [f"p{k}" for k in range(5)]
    units = tuple(NS(unit_id=k) for k in range(5))
    laws = [(pid,) for pid in pids]
    learned = NS(factory={"attachments": []})
    pop = NS(units=units, learned=learned, scopes=dict(enumerate(laws)), unit_scopes=lambda: laws)
    brains = [{p: NS(population=pop, feed=[[1.0] * 5]) for p in pids} for _ in range(2)]
    own = NS(_g9_tripwired={})
    for _ in range(3):
        for registry in brains:
            Brain._g9_scope_tripwire(own, registry)
            for pid in pids:  # a lesson's own name is read from its row: equal, another object
                Brain._g9_scope_tripwire(own, {"".join([*pid]): registry[pid]})
    assert sorted(asked) == sorted(pids * 2)
    for pid in pids:
        brains[0][pid].feed = [[2.0] * 5]
        Brain._g9_scope_tripwire(own, brains[0])
    assert asked[10:] == pids

    def look():
        asked.clear()
        Brain._g9_scope_tripwire(own, brains[0])
        return asked

    assert look() == []
    for change in (  # each part of what was checked, put in anew or grown in place
        lambda: setattr(pop, "units", tuple([*units])),
        lambda: setattr(pop, "scopes", dict(pop.scopes)),
        lambda: pop.scopes.update({5: ("p0",)}),
        lambda: learned.factory.update(attachments=[]),
        lambda: learned.factory["attachments"].append({"source": "yes", "target": 0}),
    ):
        change()
        assert look() == pids and look() == []
    monkeypatch.setattr(posed_problem, "scoped_feed", lambda rows, scopes, pid: rows)
    for pid in pids:  # each one alone, beside no other
        with pytest.raises(PosedRefused, match=f"G9_SCOPE_LEAK: {pid}"):
            Brain._g9_scope_tripwire(own, {pid: brains[0][pid]})


def test_a_read_leaves_the_columns_it_does_not_hear_alone_and_gets_the_same_feed(monkeypatch):
    """The feed of a read is the whole sum with the unheard columns at zero, bit for bit, without
    reading them: 25 problems' columns cost every read of every one of them otherwise."""
    from snn_data_lake.growth import grown_code
    from snn_data_lake.instruments import g5_readout_cells as cells
    from snn_data_lake.readout import posed_problem
    from snn_data_lake.readout.taught_problems import PROBLEMS

    class Row(list):
        def __getitem__(self, j):
            read.add(j)
            return super().__getitem__(j)

    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        value, ticket = _scoped_value(brain, "ii.twin", _unit(12, loud=True), COL)
        brain._g9_apply_source(value, ticket=ticket)
        text = next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1)))[0][0].text
        read, feeds, real = set(), [], cells.pool_features

        def kept(p, t, feed):
            feeds.append(feed)
            return real(p, t, feed=feed)

        for pid, hears in (("ii.xor", False), ("ii.twin", True)):
            actor = brain._g9_actors[pid]
            pool, tau = copy.deepcopy(actor.reader.drive._pool), actor.reader.learner.tau
            pool.reset_carriers()
            read.clear()
            feeds.clear()
            with monkeypatch.context() as m:
                m.setattr(actor, "feed", [Row(row) for row in actor.feed])
                m.setattr(cells, "pool_features", kept)
                crossing = actor._turn_features(pool, [[text, "probe", None]], tau, {})[2]
            assert crossing[12] is not None  # it is loud: a reader that hears it reads its column
            assert ([u.unit_id for u in actor.units].index(12) in read) == hears
            t_post = actor.factory["t_post_g"]
            phi = [
                0.0 if t is None else grown_code._psp(t_post - t, tau)
                for _, t in sorted(crossing.items())
            ]
            scopes = [actor.population.scopes.get(u.unit_id) for u in actor.units]
            whole = [
                sum((v * p for v, p in zip(row, phi, strict=True)), 0.0)
                for row in posed_problem.scoped_feed(actor.feed, scopes, pid)
            ]
            assert feeds and feeds[0][: len(whole)] == whole and not any(feeds[0][len(whole) :])
