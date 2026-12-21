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
    too (ii.twin was operated last, so its segment is published).
    Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat any more, so ii.twin's context is installed by hand as a named chat-side read
    does (`Brain._g9_actor_context`); the retire guard and its assertions are unchanged."""
    from snn_data_lake.readout.posed_problem import actor_context

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain.brain._ixn._g9_context is None  # P11b: the door published nothing
        twin = brain._g9_actors["ii.twin"]
        brain.brain._ixn._g9_context = brain._g9_actor_context(twin, actor_context)
        assert brain.brain._ixn._g9_context["problem_id"] == "ii.twin"
        before, n = _pop(brain), len(_sources())
        row = brain.retire_posed_unit("ii.twin", 11, ledger=_grower())
        assert row["reason"] == "unit in the published chat context"
        assert len(_sources()) == n and _pop(brain) == before


def _posed_events():
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [e for e in rows if e["kind"] == "posed_problem"]


def _boot_from(brain, carriers, after, tamper):
    """The boot path driven directly on a throwaway home: restore `carriers` (a checkpoint's map,
    taken when `after` posed rows existed) after `tamper` damages one, then replay every later posed
    row in lake order through `_g9_replay_event` (the boot's own effect body)."""
    tamper(carriers)
    actors, brain._g9_refused = brain._g9_restore_carriers(carriers)
    for event in _posed_events()[after:]:
        brain._g9_replay_event(brain.brain._ixn, actors, event, False)
    return actors


def _damage(pid):
    return lambda c: c[pid]["units"][0].__setitem__("threshold", 0.25)


def _checkpoint(brain):
    carriers = json.loads(json.dumps(brain._g9_carrier_map(brain._g9_actors)))
    return carriers, len(_posed_events())


def test_a_retire_replayed_over_a_refused_carrier_is_applied_and_named_in_the_port_read():
    """(b), A+B 22:51Z: the retire of ii.twin's unit 11 replays as recorded whichever carrier is
    damaged at boot, the owner's included; the refused actor's kept carrier predates it and the
    port read names the unit."""
    for refused in ("ii.xor", "ii.twin"):
        with _port_brain() as (brain, _):
            _two(brain, solve=False)
            _publish_xor(brain)
            carriers, n = _checkpoint(brain)
            assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
            _boot_from(brain, carriers, n, _damage(refused))
            assert [u.unit_id for u in brain._g9_population.units] == [0, 1, 2, 10]
            assert set(brain._g9_refused) == {refused}
            assert brain.posed_port_report()["refused_missing_units"] == {refused: [11]}


def test_a_solved_non_owner_taught_after_the_retire_reads_the_same_with_the_owner_refused():
    """Red (A): ii.xor is taught and solved AFTER ii.twin's unit 11 is retired; a boot where
    ii.twin's carrier is damaged gives ii.xor byte-identical held answers and no unit 11.
    Red (B): the population after that boot equals the population before it, and the retired unit
    drives for no actor."""
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        _publish_xor(brain)
        carriers, n = _checkpoint(brain)
        assert brain.retire_posed_unit("ii.twin", 11, ledger=_grower()) is None
        _teach(brain, brain._g9_actors["ii.xor"])
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.xor"})
        held, pop = _held(brain._g9_actors["ii.xor"]), _pop(brain)
        actors = _boot_from(brain, carriers, n, _damage("ii.twin"))
        brain._g9_actors = actors
        assert set(actors) == {"ii.xor"} and set(brain._g9_refused) == {"ii.twin"}
        assert _held(actors["ii.xor"]) == held
        assert all(11 not in [u.unit_id for u in a.units] for a in actors.values())
        assert all(r["target"] != 11 for r in actors["ii.xor"].port.rows)
        state = json.loads(_pop(brain))
        assert state.pop("retired_over") == {"ii.twin": [11]}
        before = json.loads(pop)
        assert before.pop("retired_over") == {} and state == before


def test_a_freeze_row_replays_into_the_population_with_its_owner_refused():
    """Audit (A), freeze: ii.twin solves after the checkpoint; at a boot where its carrier is
    damaged, its freeze row still reaches frozen_by (the actor-local solve stamp is skipped and
    counted). Bind and admission cannot name a refused problem after a checkpoint (record)."""
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        carriers, n = _checkpoint(brain)
        _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.twin"})
        frozen_by = json.loads(json.dumps(brain._g9_population.frozen_by))
        assert "ii.twin" in frozen_by
        _boot_from(brain, carriers, n, _damage("ii.twin"))
        assert brain._g9_population.frozen_by == frozen_by
        assert brain._g9_refused["ii.twin"]["skipped"] == 2  # the teach and the solve's own half
