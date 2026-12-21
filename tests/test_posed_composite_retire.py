"""Lens D follow-ups on the posed compose code (T131, 2026-12-21; COMPOSE-GUARDS-1215.md
"not built", COMPOSE-PAIRING-1215.md "still refused"), with lens C+D's folds:

- A retire's read of a SOLVED composite reads it with its parts. Before this, `read_held` refused
  a composite read without the parts' answers: a shared retire raised whenever a composite was
  solved, and so did a retire of a solved composite's own unit. Now the composite is judged by
  ruling F, as R-PART-CHANGE: its probe on the staged registry against the union of its solve
  baseline and its live probe. No baseline, a part not in the registry, a changed answer or a
  retention loss found refuses, with a row.
- The G2 2.19 compose bind check also runs at the door, before a port join stages the population.
- A compose Q's carrier restores and copies under the guard, and a damaged one is refused by name.

Throwaway homes and fixture units only. A test that PLANTS held reads says so (as in
tests/test_retire_guard.py): the fixture learners hold no item, and real reads give the composite
one constant answer, so a real read here can only show that the judge runs without raising."""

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


def _plant(monkeypatch, answer):
    """PLANTED held read: `answer(actor, k, turns, parts)` for the k-th read on that actor object
    (`parts`: a composite read's delivered part answers, else None)."""
    counts = {}

    def fake(self, turns, parts=None, **kw):
        k = counts.get(id(self), 0)
        counts[id(self)] = k + 1
        return answer(self, k, turns, parts)

    monkeypatch.setattr(PosedActor, "read_held", fake)


def _base(brain):
    """Q's solve baseline: the probe on its solve row, read for real at the solve."""
    return brain._g9_actors[Q].factory["composite_solved"]["probe"]


def _epoch_index(actors):
    """Each part's first teach epoch: episode texts -> (item, label)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    index = {}
    for pid in PARTS:
        (epoch,) = PROBLEMS[pid].teach_epochs(actors[pid].factory["seed"], 1)
        index[pid] = {tuple(t.text for t in ep): (i, ep[-1].label) for i, ep in enumerate(epoch)}
    return index


def _shared_solved(brain):
    _quiet_parts(brain)
    _bind_q(brain, w_target=0.9)
    _solve(brain, (*PARTS, Q))
    _publish_xor(brain)


def _three_born_q(brain, *, w_target=0.9):
    """Parts constructed; Q with two BORN units, 40 and 41 (a retire needs born units and leaves
    one): `test_g9_posed_actor._bind`'s admission steps on `_q_factory`'s composite factory. The
    two units are alike, so a retire of one changes no real answer."""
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
        birth_rows=[r for r in ledger.birth_records().values() if r["problem_id"] == Q],
        w_feed=[[0.0] * len(units) for _ in range(256)],
        attachments=[{**r, "target": u.unit_id} for u in units for r in factory["attachments"]],
        out_eligible=[[True] * len(labels) for _ in units],
    )
    brain.bind_part_d_reader(factory)
    assert brain._r2_fault is None
    return brain._g9_actors[Q]


def _q_planted(base, live_q, staged=None):
    """PLANTED: parts answer GOAL; the live Q answers its baseline item by item; a STAGED Q (any
    other object) answers `staged(i)` where that is not None, else its baseline."""

    def answer(actor, k, turns, parts):
        if actor.factory["problem_id"] != Q:
            return "GOAL"
        i = k % len(base)
        other = None if actor is live_q or staged is None else staged(i)
        return base[i] if other is None else other

    return answer


# ---- shared population: every solved composite is judged on the staged registry --------------


def test_a_shared_retire_with_a_solved_composite_is_judged_and_never_raises(monkeypatch):
    """Real reads (before the fix this raised "composite held read needs the parts' answers"): the
    composite is judged first, on the staged registry, and passes; then the quiet fixture parts
    hold no item, which refuses by the plain rule (unchanged), naming the part."""
    from snn_data_lake.engine.brain import Brain

    judged, real = [], Brain._g9_composite_retire_check

    def spy(self, cid, copies):
        out = real(self, cid, copies)
        live = self._g9_actors
        restaged = copies.keys() == live.keys() and not any(copies[p] is live[p] for p in copies)
        judged.append((cid, restaged, out))
        return out

    monkeypatch.setattr(Brain, "_g9_composite_retire_check", spy)
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert judged == [(Q, True, (len(_base(brain)), None))]
        assert row["kind"] == "retire_refused" and row["reason"] == "held read holds no item"
        assert row["judged"] in PARTS, row


def test_a_shared_retire_refuses_when_the_staged_composite_changes_an_answer(monkeypatch):
    """PLANTED: the staged Q (the object the commit would install) changes item 0. Ruling F
    refuses with a row; nothing is appended and the population does not move."""
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        before, n = _pop(brain), len(_sources())
        base, live_q = _base(brain), brain._g9_actors[Q]
        _plant(monkeypatch, _q_planted(base, live_q, lambda i: "CHANGED" if i == 0 else None))
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "composite held items changed"
        assert row["composite"] == Q and row["changed"] == [0] and row["retention_loss_found"] == []
        assert len(_sources()) == n and _pop(brain) == before


def test_a_shared_retire_reads_the_staged_parts_into_the_staged_composite(monkeypatch):
    """PLANTED (lens D's red): each part is right on even items of its first teach epoch and
    EXPLORE on odd ones; only the STAGED ii.xor answers MEMORY on its item 1 (wrong to wrong, so
    ii.xor's own rule loses nothing). Q answers its baseline unless it is the staged Q and a
    delivered part answer is MEMORY. So only the staged parts reaching the staged Q change Q, and
    the refusal names exactly the Q items paired with ii.xor's item 1."""
    with _port_brain() as (brain, _):
        _shared_solved(brain)
        base, live = _base(brain), dict(brain._g9_actors)
        index = _epoch_index(live)

        def answer(actor, k, turns, parts):
            pid = actor.factory["problem_id"]
            if pid == Q:
                staged_q = actor is not live[Q]
                return "CHANGED" if staged_q and "MEMORY" in parts else base[k % len(base)]
            i, label = index[pid][tuple(t[0] for t in turns)]
            if pid == "ii.xor" and actor is not live[pid] and i == 1:
                return "MEMORY"
            return label if i % 2 == 0 else "EXPLORE"

        _plant(monkeypatch, answer)
        paired = brain._g9_part_episodes(Q, live, len(base))
        expect = [
            i
            for i, eps in enumerate(paired)
            if index["ii.xor"][tuple(t.text for t in eps[0])][0] == 1
        ]
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert expect and row["reason"] == "composite held items changed", row
        assert row["composite"] == Q and row["changed"] == expect
        assert row["retention_loss_found"] == []


def test_a_shared_retire_with_unchanged_composite_answers_journals_it_as_judged(monkeypatch):
    """PLANTED: the parts answer GOAL, live and staged; Q, live and staged, answers its own solve
    baseline, so ruling F sees no change. The composite is judged and its items are counted."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _port_brain() as (brain, _):
        _shared_solved(brain)
        base = _base(brain)
        _plant(monkeypatch, _q_planted(base, brain._g9_actors[Q]))
        parts = 0
        for p in PARTS:
            (epoch,) = PROBLEMS[p].teach_epochs(brain._g9_actors[p].factory["seed"], 1)
            parts += len(epoch)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        src = _sources()[-1]
        assert src["op"] == "retire"
        assert src["trial"] == {
            "judged": sorted((*PARTS, Q)),
            "items": len(base) + parts,
            "lost": 0,
        }
        assert 11 not in {u.unit_id for u in brain._g9_population.units}


# ---- a solved composite owner's own retire --------------------------------------------------


def test_a_solved_composite_owner_retire_is_judged_with_its_parts():
    """Not shared, real reads (before the fix this raised): retiring a unit of the solved
    composite reads it with its live parts and journals the judged trial."""
    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        n = len(_base(brain))
        assert brain.retire_posed_unit(Q, 40, ledger=_grower()) is None
        assert _sources()[-1]["trial"] == {"judged": [Q], "items": n, "lost": 0}
        assert [u.unit_id for u in brain._g9_actors[Q].units] == [41]


def test_a_solved_composite_owner_retire_refuses_a_changed_answer(monkeypatch):
    """PLANTED: the staged owner (a new object) changes item 0; the unit is kept."""
    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        base, live_q = _base(brain), brain._g9_actors[Q]
        _plant(monkeypatch, _q_planted(base, live_q, lambda i: "CHANGED" if i == 0 else None))
        row = brain.retire_posed_unit(Q, 40, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "composite held items changed"
        assert row["changed"] == [0] and row["retention_loss_found"] == []
        assert 40 in {u.unit_id for u in brain._g9_actors[Q].units}


def test_a_solved_composite_owner_whose_live_answer_already_left_its_baseline_is_refused(
    monkeypatch,
):
    """PLANTED (lens C): live and staged Q both answer DRIFT on item 2, so the retire itself
    changes nothing, yet the live probe has left the solve baseline: a RETENTION LOSS FOUND
    (ruling F), refused, the unit kept."""
    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        base = _base(brain)

        def answer(actor, k, turns, parts):
            if actor.factory["problem_id"] != Q:
                return "GOAL"
            i = k % len(base)
            return "DRIFT" if i == 2 else base[i]

        _plant(monkeypatch, answer)
        row = brain.retire_posed_unit(Q, 40, ledger=_grower())
        assert row["reason"] == "composite held items changed"
        assert row["changed"] == [2] and row["retention_loss_found"] == [2]
        assert 40 in {u.unit_id for u in brain._g9_actors[Q].units}


@pytest.mark.pool
def test_a_solved_composite_whose_part_was_refused_at_restore_refuses_its_retire_with_a_row(
    monkeypatch,
):
    """DISCLOSED injection (as test_g9_posed_actor's carrier test): ii.twin's restore raises, so
    it is refused alone and the solved composite restores without it. Its retire refuses by name,
    with a row, instead of a bare KeyError (lens D on d0fc2e477)."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _three_born_q(brain)
        _solve(brain, (*PARTS, Q))
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        real = PosedActor.restore.__func__

        def restore(cls, saved, born, reservoir_of, **kw):
            if saved["factory"]["problem_id"] == "ii.twin":
                raise KeyError("t_post_g")
            return real(cls, saved, born, reservoir_of, **kw)

        monkeypatch.setattr(PosedActor, "restore", classmethod(restore))
        again = make_brain(seed=0, persist=True)
        try:
            assert "ii.twin" in again._g9_refused and Q in again._g9_actors
            row = again.retire_posed_unit(Q, 40, ledger=_grower())
            assert row["kind"] == "retire_refused"
            assert row["reason"] == "composite part not in the registry"
            assert row["composite"] == Q and row["parts"] == ["ii.twin"]
            assert 40 in {u.unit_id for u in again._g9_actors[Q].units}
        finally:
            again.close()


def test_a_plain_owner_retire_keeps_the_correctness_rule(monkeypatch):
    """PLANTED: non-composites are unchanged. Right before, wrong after is lost; a changed wrong
    answer is not (a composite's rule counts any change)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        _three_born_a(brain)  # ii.xor born, ii.twin constructed, Q constructed (left unsolved)
        _solve(brain, PARTS)
        live = dict(brain._g9_actors)
        uid = live["ii.xor"].units[0].unit_id

        def answer(actor, k, turns, parts):
            return "GOAL" if actor is live[actor.factory["problem_id"]] else "MEMORY"

        _plant(monkeypatch, answer)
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
