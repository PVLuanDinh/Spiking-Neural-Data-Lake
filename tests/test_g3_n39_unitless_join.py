"""G10 N39 B3 r3 (design g3-n39-b3-served-port-DESIGN-1215.md sec r3; A+B recommend option (a)
with F1-F8): an actor that holds no units joins the multi-problem port population on its
factory-declared return spec (sources, signs, rule, no wiring), appends nothing, and reads the
population's units through an episode view of the one port kind. Reds R1-R9 of the lens report.
Reds' intents, committed before the build; fixture units on throwaway homes; nothing measured."""

import ast
import inspect
import json

import pytest
from test_g9_posed_actor import _bind
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.readout.posed_problem import PosedRefused

TRAIN_IDS = [0, 1]  # _bind(n=2): windows 12


def _unitless(brain, problem_id="ii.twin", **kw):
    """A unit-less posed factory: no units, attachments or birth rows (the served form)."""
    labels = tuple(brain.brain._ixn.responses)
    f = {
        "problem_id": problem_id,
        "labels": list(labels),
        "seed": 0,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": {label: 1 for label in labels},
        "attachments": [],
        "out_eligible": [],
    }
    f.update(kw)
    brain.bind_part_d_reader(f)
    return brain._g9_actors.get(problem_id)


def _pop(brain):
    """The one population (before any join it is the first actor's own)."""
    pop = brain._g9_population or brain._g9_actors["ii.xor"].population
    return json.dumps(pop.state(), sort_keys=True, default=repr)


def _held(actor, problem_id):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[problem_id].teach_epochs(0, 1)
    return tuple(actor.read_held([[t.text, t.role, None] for t in ep]) for ep in epoch)


def _refused_before_any_write(brain, match, **kw):
    pop, actors = _pop(brain), dict(brain._g9_actors)
    with pytest.raises(PosedRefused, match=match):
        _unitless(brain, **kw)
    assert _pop(brain) == pop and brain._g9_actors == actors


def test_r1_a_unitless_join_leaves_every_existing_read_and_the_population_byte_equal():
    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        xor = brain._g9_actors["ii.xor"]
        held, pop = _held(xor, "ii.xor"), _pop(brain)
        b = _unitless(brain)
        assert b is not None and b.shared and b.population is brain._g9_population
        assert _pop(brain) == pop
        assert _held(brain._g9_actors["ii.xor"], "ii.xor") == held
        assert b.segment_ids() == [] and b.segment_units() == ()


def test_r2_the_joined_actors_read_is_driven_by_the_train_units(monkeypatch):
    import snn_data_lake.growth.grown_code as gcode

    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        b = _unitless(brain)
        seen, real = [], gcode.kept_latencies

        def spy(units, *r, **k):
            out = real(units, *r, **k)
            seen.append(([u.unit_id for u in units], out))
            return out

        monkeypatch.setattr(gcode, "kept_latencies", spy)
        _held(b, "ii.twin")
        assert seen and all(ids == TRAIN_IDS for ids, _ in seen)
        assert any(t is not None for _, out in seen for t in out)  # a TRAIN unit fires (phi > 0)
        assert b.port.rows is brain._g9_actors["ii.xor"].port.rows


def test_r3_a_mismatched_sign_is_refused_before_any_write():
    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        labels = tuple(brain.brain._ixn.responses)
        signs = {label: 1 for label in labels}
        signs[labels[0]] = -1
        _refused_before_any_write(brain, "sign set, rule and wiring", source_signs=signs)


def test_r3_a_stamped_reader_rate_differing_from_trains_joins_with_the_port_rate_fixed(monkeypatch):
    """RE-PIN 2026-12-15 (G10 N40 rate lever, A+B; was "a mismatched reader_lr is refused"): a
    factory stamped with another boot's harness rate than TRAIN's now JOINS; the reader takes its
    own rate and the shared return port keeps the population's rate (tests/test_g3_n40_rate_lever.py
    holds the refusals that remain: unstamped and any other rule field)."""
    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        port_lr = brain._g9_actors["ii.xor"].port.factory["rule"]["lr"]
        monkeypatch.setattr(Brain, "posed_reader_lr", lambda self: 0.0123)
        b = _unitless(brain, reader_lr=0.0123)
        assert b.shared and b.reader.learner.lr == 0.0123
        assert b.port.factory["rule"]["lr"] == port_lr != 0.0123


def test_r3_a_mismatched_out_band_is_refused_before_any_write():
    with _port_brain() as (brain, _):
        _bind(brain, n=2)  # bound OFF; the unit-less factory asks ON
        _refused_before_any_write(brain, "one out_band per population", out_band=True)


def test_r4_a_unitless_read_time_inside_a_shared_units_window_is_refused():
    """F5: a unit-less actor is checked against the POPULATION's windows (a unit whose window
    reaches the read time feeds exactly zero: carry claimed but empty). The door pins t_post_g at
    15.0 and every unit-holding actor checks its own windows, so this red plants a window-15 unit
    in a copy of the population and calls the join directly."""
    import copy
    import dataclasses

    from snn_data_lake.readout.posed_problem import PosedActor

    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        labels = tuple(brain.brain._ixn.responses)
        shared = copy.deepcopy(brain._g9_actors["ii.xor"].population)
        shared.units = [dataclasses.replace(u, window=15) for u in shared.units]
        f = {
            "problem_id": "ii.twin",
            "labels": list(labels),
            "seed": 0,
            "arm": "RSTDP_BRAIN",
            "population_origin": "born",
            "units": [],
            "birth_rows": [],
            "w_feed": [[] for _ in range(256)],
            "t_post_g": 15.0,
            "source_signs": {label: 1 for label in labels},
            "attachments": [],
            "out_eligible": [],
        }
        b = PosedActor(f, {}, brain._reservoir_of)
        with pytest.raises(PosedRefused, match="read time"):
            b._join(shared, attach=False)
        assert b.population is not shared and not getattr(b, "shared", False)


def test_r5_reopen_replays_the_unitless_bind_to_the_same_state():
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        b = _unitless(brain)
        held, pop, view = _held(b, "ii.twin"), _pop(brain), b.state_dict()
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert _pop(again) == pop
            b2 = again._g9_actors["ii.twin"]
            assert b2.shared and b2.population is again._g9_population
            assert json.dumps(b2.state_dict(), sort_keys=True, default=repr) == json.dumps(
                view, sort_keys=True, default=repr
            )
            assert _held(b2, "ii.twin") == held
        finally:
            again.close()


def test_r8_two_unitless_binds_on_an_empty_port_home_are_refused_by_name():
    """F8 precondition: a unit-less actor joins only a population already holding a learned half.
    The first unit-less bind founds the population; the second is the one refused, by name."""
    with _port_brain() as (brain, _):
        assert _unitless(brain, problem_id="ii.xor") is not None
        with pytest.raises(PosedRefused, match="unit-less join needs a population with units"):
            _unitless(brain)
        assert "ii.twin" not in brain._g9_actors


def test_r9_a_unitless_composite_is_refused_at_the_bind():
    """F4, keyed half: a unit-less composite never reaches the join -- the bind validation refuses
    it first (lens fold: `_join`'s keyed-source line is kept as defence only, NOT red-tested)."""
    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        labels = tuple(brain.brain._ixn.responses)
        with pytest.raises(PosedRefused, match="composite:"):
            _unitless(brain, composite={"parts": ["ii.xor"], "labels": list(labels)})


def _admit(brain, pid, uid, monkeypatch):
    from test_g10_shared_admit import _live_true, _unit, _value_and_ticket

    _live_true(monkeypatch)
    value, ticket = _value_and_ticket(brain, pid, _unit(uid))
    brain._g9_apply_source(value, ticket=ticket)
    assert ticket.consumed


def _open(problem_id):
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(problem_id, PROBLEMS[problem_id].n_teach_codes(0))
    return ledger


def test_r6_the_first_admit_after_a_unitless_join_is_a_shared_admit_of_only_the_new_unit(
    monkeypatch,
):
    from snn_data_lake.engine.brain import Brain

    seen, real = [], Brain._g9_population_admit
    monkeypatch.setattr(
        Brain,
        "_g9_population_admit",
        lambda self, actors, value, born: (
            seen.append(value["problem_id"]) or real(self, actors, value, born)
        ),
    )
    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        _unitless(brain)
        _open("ii.twin")
        _admit(brain, "ii.twin", 20, monkeypatch)
        b = brain._g9_actors["ii.twin"]
        assert seen == ["ii.twin"]
        assert b.segment_ids() == [20] and [u.unit_id for u in b.segment_units()] == [20]
        assert [u.unit_id for u in brain._g9_population.units] == [0, 1, 20]
        assert b.port.rows is brain._g9_actors["ii.xor"].port.rows


def test_f3_a_train_admit_restages_the_unitless_actor_on_the_grown_population(monkeypatch):
    """admitted_onto (attach=True) on the unit-less path: TRAIN grows while the served actor holds
    nothing; the unit-less actor stays shared, holds nothing, and reads the grown population."""
    with _port_brain() as (brain, _):
        _bind(brain, n=2)
        _unitless(brain)
        _admit(brain, "ii.xor", 20, monkeypatch)
        b = brain._g9_actors["ii.twin"]
        assert b.shared and b.population is brain._g9_population and b.segment_ids() == []
        assert [u.unit_id for u in b.population.units] == [0, 1, 20]
        assert b.port.rows is brain._g9_actors["ii.xor"].port.rows


def test_f3_a_train_retire_restages_the_unitless_actor(monkeypatch):
    """retired_onto (attach=True) on the unit-less path."""
    with _port_brain() as (brain, _):
        ledger, _, _ = _bind(brain, n=2)
        _unitless(brain)
        assert brain.retire_posed_unit("ii.xor", 0, ledger=ledger) is None  # None = retired
        b = brain._g9_actors["ii.twin"]
        assert [u.unit_id for u in b.population.units] == [1]  # unit 0 left the population
        assert b.shared and b.population is brain._g9_population and b.segment_ids() == []
        assert b.port.rows is brain._g9_actors["ii.xor"].port.rows


def test_f2_the_episode_view_is_a_named_classmethod_not_a_bare_new():
    from snn_data_lake.growth.grown_code import GrownReturnPort
    from snn_data_lake.readout.posed_problem import PosedActor

    assert isinstance(inspect.getattr_static(GrownReturnPort, "episode_view"), classmethod)
    assert "__new__" not in inspect.getsource(PosedActor._join)


def test_r7_the_bound_adapter_reads_only_the_actors_own_segment():
    """F6: the brain-bound growth adapter's `segment` and `admit` name the actor's own segment
    (`segment_units`/`segment_feed`, equal to units/feed with the port off), never the whole
    population (guard 2 refused a shared actor: 'unit 0 is in the segment with no birth row')."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    def attrs(fn):
        tree = ast.parse(inspect.cleandoc("\n" + inspect.getsource(fn)))
        return {
            (n.value.id, n.attr)
            for n in ast.walk(tree)
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
        }

    seg = attrs(CanonicalGrowthAdapter.segment.fget)
    adm = attrs(CanonicalGrowthAdapter.admit)
    for got in (seg, adm):
        assert ("actor", "units") not in got and ("actor", "feed") not in got
    assert ("actor", "segment_units") in seg
    assert {("actor", "segment_units"), ("actor", "segment_feed")} <= adm
