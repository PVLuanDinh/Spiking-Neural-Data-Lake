"""The capacity certificate reads the grown segment as the real reader does: with the return port's
afferents (dated change 2026-12-05, record certificate-afferents-1205.md). Fixture seed 9900."""

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth.grown_code import GrownUnit, latencies, segment_psp
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import _chat_context

SEED = 9900


def _arm():
    learner = tp.canonical_incumbent(SEED)
    learner.stack = None
    return gc.ArmLearner(learner, tp.PROBLEMS["c1d"], SEED)


def _silent_unit(n_in):
    return GrownUnit(0, (0.0,) * n_in, 1.0, 6, 1, (0.0,) * 9)  # no frozen drive: spikes only if fed


def test_an_afferent_moves_one_units_latency_and_the_keys_follow():
    arm = _arm()
    unit, aff = _silent_unit(arm.learner.n_in), {0: [(1.0, 2.0)]}
    ranks = cc.item_ranks(arm.learner, arm.texts)[0]
    assert latencies((unit,), ranks, arm.learner.tau) == [None]
    assert latencies((unit,), ranks, arm.learner.tau, afferents=aff) != [None]
    bare = cc.current_keys(arm.learner, arm.texts, (unit,))
    fed = cc.current_keys(arm.learner, arm.texts, (unit,), aff)
    assert bare != fed
    assert (
        cc.current_keys(arm.learner, arm.texts, (unit,), {0: []}) == bare
    )  # an empty queue changes nothing


def test_the_arm_diagnoses_on_the_code_the_reader_reads():
    arm = _arm()
    unit = _silent_unit(arm.learner.n_in)
    arm._install((unit,))
    empty = arm.diagnose()
    arm.learner._g9_context["afferents"] = [[0, [[1.0, 2.0]]]]
    _, units, aff = _chat_context(arm.learner)
    ranks = cc.item_ranks(arm.learner, arm.texts)[0]
    assert segment_psp(units, ranks, arm.learner.tau, arm.t_post_g, afferents=aff) != [0.0]
    seen = []
    real = cc.current_keys

    def spy(learner, texts, units=(), afferents=None):
        seen.append(afferents)
        return real(learner, texts, units, afferents)

    cc.current_keys = spy
    try:
        arm.diagnose()
    finally:
        cc.current_keys = real
    assert seen and all(a == aff for a in seen)
    assert empty == "CAPACITY"  # a silent unit adds nothing to the frozen code


def test_a_port_with_no_afferents_reads_the_keys_it_read_before():
    arm = _arm()
    arm._install(gc.c16_units(arm, "INCAPABLE", "c1d"))
    _, _, aff = _chat_context(arm.learner)
    assert cc.current_keys(arm.learner, arm.texts, arm.segment, aff) == cc.current_keys(
        arm.learner, arm.texts, arm.segment
    )
    assert arm.diagnose() == "CAPACITY"


def test_units_without_the_queue_are_refused_when_the_port_holds_afferents():
    arm = _arm()
    arm._install((_silent_unit(arm.learner.n_in),))
    cc.diagnose(arm.learner, arm.texts, arm.labels, units=arm.segment)  # empty queue: as before
    arm.learner._g9_context["afferents"] = [[0, [[1.0, 2.0]]]]
    with pytest.raises(ValueError, match="REFUSED"):
        cc.diagnose(arm.learner, arm.texts, arm.labels, units=arm.segment)
    assert arm.diagnose() in ("CAPACITY", "UNRESOLVED")  # the arm passes the reader's queue
    cc.diagnose(arm.learner, arm.texts, arm.labels)  # no units: the frozen code alone, as before
