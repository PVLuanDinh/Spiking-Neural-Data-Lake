"""Multi-problem posed port, build step 2d-ii (A+B 2026-12-05 21:56Z): retire on the shared
population. The binding read covers every solved actor; the "another posed actor holds" refusal is
lifted in the same commit. Flag on, throwaway homes; fixture units, not a measurement."""

import json
import struct

import pytest
from test_g9_posed_actor import _teach
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _bind_b, _held, _pop, _twin_episode, _two
from test_r2_replay_hydration import _close_for_restart
from test_retire_guard import _plant

from snn_data_lake.readout.posed_problem import PosedRefused


def _grower():
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.substrate import home

    return Ledger(home.knowledge_path(), BudgetValues(52, None))


def _carriers(brain):
    return json.dumps(brain._g9_carrier_map(brain._g9_actors), sort_keys=True, default=repr)


def _publish_xor(brain):
    """Operate ii.xor last so ii.twin's units are not in the published chat context."""
    from snn_data_lake.readout.taught_problems import Turn

    t = _epoch("ii.xor")[0][0]
    brain.read_part_d_episode(
        "ii.xor",
        (Turn(t.text, t.role, None),),
        neuron_mask=[False] * 9,
        return_mask=[False] * len(brain._g9_actors["ii.xor"].port.rows),
        return_neutered=False,
    )


def test_r_retire_shared_judges_every_solved_actor_and_removes_the_unit_everywhere(monkeypatch):
    """The fixture learner holds no item after one teach, so the transaction's held read is
    PLANTED (disclosed, as in test_retire_guard): every read holds; the real reads before and
    after are compared unplanted."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain)  # ii.xor solved and frozen; ii.twin unsolved
        _teach(brain, b, _twin_episode())
        _publish_xor(brain)
        a = brain._g9_actors["ii.xor"]
        held_a = _held(a)
        kept = {
            (r["source"], r["target"]): w
            for r, w in zip(a.port.rows, a.port.weights, strict=True)
            if r["target"] != 11
        }
        with monkeypatch.context() as m:
            _plant(m, lambda actor, k: True)
            assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        src = _sources()[-1]
        assert src["op"] == "retire" and src["trial"]["judged"] == ["ii.xor"]
        assert src["trial"]["lost"] == 0 and src["trial"]["items"] > 0
        a, b = brain._g9_actors["ii.xor"], brain._g9_actors["ii.twin"]
        assert a.population is b.population is brain._g9_population
        assert [u.unit_id for u in a.units] == [0, 1, 2, 10]
        assert b.segment_ids() == [10] and a.segment_ids() == [0, 1, 2]
        assert all(r["target"] != 11 for r in a.port.rows)
        assert len(a.port.eligibility) == len(b.port.eligibility) == len(a.port.rows)
        now = {
            (r["source"], r["target"]): w for r, w in zip(a.port.rows, a.port.weights, strict=True)
        }
        pack = lambda d: struct.pack(f"{len(d)}d", *[d[k] for k in sorted(d)])  # noqa: E731
        assert now.keys() == kept.keys() and pack(now) == pack(kept)
        assert _held(a) == held_a


def test_r_retire_shared_a_loss_on_a_non_owner_solved_problem_refuses_the_retire(monkeypatch):
    """PLANTED held read: the staged copy of ii.xor (not the owner) loses its first item."""
    with _port_brain() as (brain, _):
        _two(brain)
        _publish_xor(brain)
        before, n = _pop(brain), len(_sources())
        live = dict(brain._g9_actors)
        _plant(monkeypatch, lambda actor, k: actor is live[actor.factory["problem_id"]] or k > 0)
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["kind"] == "retire_refused" and row["reason"] == "held items lost"
        assert row["lost"] == {"ii.xor": [0]}
        assert len(_sources()) == n and _pop(brain) == before


def _epoch(pid):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
    return epoch


def test_r_no_gap_the_judged_staged_registry_is_the_installed_one_and_replay_matches(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _two(brain)
        _publish_xor(brain)
        assert brain._flush_interaction_learner()  # the checkpoint is BEFORE the retire
        judged = []
        real = type(brain)._g9_population_retire

        def capture(self, actors, value):
            judged.append(real(self, actors, value))
            return judged[-1]

        monkeypatch.setattr(type(brain), "_g9_population_retire", capture)
        with monkeypatch.context() as m:
            _plant(m, lambda actor, k: True)  # PLANTED held read (the fixture holds no item)
            assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        (staged,) = judged
        assert all(brain._g9_actors[p] is staged[0][p] for p in staged[0])
        assert brain._g9_population is staged[1]
        monkeypatch.setattr(type(brain), "_g9_population_retire", real)
        pop, carriers = _pop(brain), _carriers(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert _pop(again) == pop  # the retire row replayed as recorded
            assert _carriers(again) == carriers
        finally:
            again.close()


def test_a_retire_names_a_unit_of_its_owners_segment():
    with _port_brain() as (brain, _):
        _two(brain)
        _publish_xor(brain)
        n = len(_sources())
        with pytest.raises(PosedRefused, match="owner's segment"):
            brain.retire_posed_unit("ii.twin", 0, ledger=_grower())
        assert len(_sources()) == n


def test_a_bare_retire_on_the_shared_population_is_still_refused():
    from snn_data_lake.readout.posed_problem import RETIRE_RECOVERY, RETIRE_UNTRIALED

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        n = len(_sources())
        with pytest.raises(PosedRefused, match="goes through retire_posed_unit"):
            brain._g9_apply_source(
                {
                    "op": "retire",
                    "problem_id": "ii.twin",
                    "unit_id": 11,
                    "trial": RETIRE_UNTRIALED,
                    "chat_leg": {"published": None, "out_norm": 0.0, "recovery": RETIRE_RECOVERY},
                }
            )
        assert len(_sources()) == n


def test_with_nothing_solved_a_shared_retire_is_untrialed():
    from snn_data_lake.readout.posed_problem import RETIRE_UNTRIALED

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        _publish_xor(brain)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        assert _sources()[-1]["trial"] == RETIRE_UNTRIALED
        assert [u.unit_id for u in brain._g9_population.units] == [0, 1, 2, 10]


def test_condition_1_still_holds_after_2dii_a_refused_actor_refuses_every_retire():
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        _bind_b(brain, problem_id="aii", first=20)
        carriers = brain._g9_carrier_map(brain._g9_actors)
        carriers["aii"]["units"][0]["threshold"] = 0.25
        brain._g9_actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
        _publish_xor(brain)
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["reason"] == "a posed actor is refused" and row["refused"] == ["aii"]


def test_the_chat_leg_rule_holds_on_the_shared_population():
    """C+D chat leg (21:00Z): a unit in the published chat context is refused on the shared path
    too (ii.twin was operated last, so its segment is published)."""
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain.brain._ixn._g9_context["problem_id"] == "ii.twin"
        before, n = _pop(brain), len(_sources())
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["reason"] == "unit in the published chat context"
        assert len(_sources()) == n and _pop(brain) == before


def _replay_last(brain, carriers, tamper):
    """The boot path: the last journaled posed row replays onto a registry restored from
    `carriers` (taken before it) after `tamper` damages one carrier."""
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    event = [e for e in rows if e["kind"] == "posed_problem"][-1]
    tamper(carriers)
    actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
    brain._g9_replay_event(brain.brain._ixn, actors, event, False)
    return actors


def test_a_retire_replayed_over_a_refused_non_owner_is_named_in_the_port_read():
    """(b), B 22:50Z: ii.xor's carrier is damaged at this boot; the retire of ii.twin's unit 11
    replays as recorded; ii.xor stays refused and the port read names the unit its kept carrier
    predates. Owner refused instead: the row is skipped (counted, kept for re-solve)."""

    def damage(pid):
        return lambda c: c[pid]["units"][0].__setitem__("threshold", 0.25)

    for refused, missing in (("ii.xor", [11]), ("ii.twin", None)):
        with _port_brain() as (brain, _):
            _two(brain, solve=False)
            _publish_xor(brain)
            carriers = json.loads(json.dumps(brain._g9_carrier_map(brain._g9_actors)))
            assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
            _replay_last(brain, carriers, damage(refused))
            ids = [u.unit_id for u in brain._g9_population.units]
            report = brain.posed_port_report()
            if missing:
                assert ids == [0, 1, 2, 10]
                assert report["refused_missing_units"] == {"ii.xor": [11]}
            else:
                assert ids == [0, 1, 2, 10, 11] and brain._g9_refused["ii.twin"]["skipped"] == 1
                assert report["refused_missing_units"] == {"ii.twin": []}
