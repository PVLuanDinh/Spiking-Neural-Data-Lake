"""G10 N40 ask 1, rate lever (design g3-n40-rate-lever-and-b7-DESIGN-1215.md sec 1, A+B BUILD WITH
CONDITIONS): the port join compares the reader rule apart from `lr` when the joining factory carries
a stamped `reader_lr`; every other rule field stays exact; the population's rule (the return port's
deposit rate, the founder's) is immutable and goes on the served receipt as `port_rule_lr`. "A rate
change is not a new rule; the rate lever is the reader's rate; the return port's rate is fixed."
Reds' intents, committed before the build; fixture units on throwaway homes; nothing measured."""

import json

import pytest
from test_g3_n39_unitless_join import _unitless
from test_g9_posed_actor import _bind
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.readout.posed_problem import PosedRefused

FOUNDER, LEVER = 0.02, 0.05


def _rate(monkeypatch, rate):
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "posed_reader_lr", lambda self: rate)


def _stamped_founder(brain, monkeypatch, rate=FOUNDER):
    """TRAIN (ii.xor, two units) bound with a stamped reader_lr (the boot's harness rate)."""
    _rate(monkeypatch, rate)
    real = brain.bind_part_d_reader

    def stamped(factory, *a, **k):
        return real({**factory, "reader_lr": rate}, *a, **k)

    monkeypatch.setattr(brain, "bind_part_d_reader", stamped)
    try:
        _bind(brain, n=2)
    finally:
        monkeypatch.setattr(brain, "bind_part_d_reader", real)
    return brain._g9_actors["ii.xor"]


def _rule(brain):
    pop = brain._g9_population or brain._g9_actors["ii.xor"].population
    return json.dumps(pop.learned.factory["rule"], sort_keys=True)


def test_a_join_differing_only_in_a_stamped_lr_is_accepted_and_the_port_rate_stays_the_founders(
    monkeypatch,
):
    with _port_brain() as (brain, _):
        a = _stamped_founder(brain, monkeypatch)
        assert a.port.factory["rule"]["lr"] == FOUNDER
        rule = _rule(brain)
        _rate(monkeypatch, LEVER)
        b = _unitless(brain, reader_lr=LEVER)
        assert b is not None and b.shared
        assert {b.reader.learner.lr} | {n.lr for n in b.reader.learner.neurons} == {LEVER}
        assert _rule(brain) == rule  # the population rule is immutable
        assert b.port.factory["rule"]["lr"] == FOUNDER  # deposits on shared rows: founder's rate


def test_an_unstamped_lr_difference_is_still_refused(monkeypatch):
    """No stamp: full rule equality (the default-rate joiner differs from a stamped founder)."""
    with _port_brain() as (brain, _):
        _stamped_founder(brain, monkeypatch)
        _rate(monkeypatch, None)
        with pytest.raises(PosedRefused, match="sign set, rule and wiring"):
            _unitless(brain)
        assert "ii.twin" not in brain._g9_actors


def test_any_other_rule_field_differing_is_refused_even_with_a_stamp(monkeypatch):
    from snn_data_lake.readout import posed_problem as pp

    with _port_brain() as (brain, _):
        _stamped_founder(brain, monkeypatch)
        _rate(monkeypatch, LEVER)
        real = pp.PosedActor._return_rule
        monkeypatch.setattr(
            pp.PosedActor,
            "_return_rule",
            lambda self: {**real(self), "a_plus": real(self)["a_plus"] * 2},
        )
        with pytest.raises(PosedRefused, match="sign set, rule and wiring"):
            _unitless(brain, reader_lr=LEVER)


def test_the_rule_compare_names_lr_as_the_only_exempt_field():
    import inspect

    from snn_data_lake.readout.posed_problem import RATE_LEVER_EXEMPT, PosedActor

    assert RATE_LEVER_EXEMPT == ("lr",)
    assert "RATE_LEVER_EXEMPT" in inspect.getsource(PosedActor._join)


def test_a_population_with_mixed_stamped_rates_reopens_to_the_same_state(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _stamped_founder(brain, monkeypatch)
        _rate(monkeypatch, LEVER)
        _unitless(brain, reader_lr=LEVER)
        rule = _rule(brain)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert _rule(again) == rule
            b = again._g9_actors["ii.twin"]
            assert b.shared and b.reader.learner.lr == LEVER
            assert again._g9_actors["ii.xor"].reader.learner.lr == FOUNDER
        finally:
            again.close()


def test_a_stamped_unit_holding_joiner_with_another_lr_joins_and_appends_at_the_founders_rate(
    monkeypatch,
):
    """Lens F2: the append path (a joiner holding units, own.view_on) under another stamped rate."""
    from test_multi_problem_port_2di import _bind_b

    with _port_brain() as (brain, _):
        _stamped_founder(brain, monkeypatch)
        rule = _rule(brain)
        _rate(monkeypatch, LEVER)
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain, "bind_part_d_reader", lambda f, *a, **k: real({**f, "reader_lr": LEVER}, *a, **k)
        )
        _bind_b(brain)
        b = brain._g9_actors["ii.twin"]
        assert b.shared and b.reader.learner.lr == LEVER
        assert [u.unit_id for u in brain._g9_population.units] == [0, 1, 10, 11]
        assert _rule(brain) == rule and b.port.factory["rule"]["lr"] == FOUNDER
