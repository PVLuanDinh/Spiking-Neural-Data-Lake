"""G10 selection S1 (criteria r1 PR 28 6cebe3e0 section 4; A+B 21:49Z): arms 1-0 (band ON, rule
untouched), 1a (error-gated target deposit) and 1b (per-label centred d) on the grown outputs.
Dev, report-only. Reds first. Fixture seed 9900 only."""

import functools

import pytest

from snn_data_lake.instruments import g10_selection_s1 as s1


@functools.cache
def _pid():
    from snn_data_lake.instruments import capacity_family as cf

    return cf.all_ids("cap4", 0)[0]


@functools.cache
def _row(arm):
    return s1.s1_run(9900, _pid(), arm, epochs=4)


def test_arms_are_the_three_confirmed():
    assert s1.ARMS == ("1-0", "1a", "1b")
    with pytest.raises(ValueError):
        s1.s1_run(9900, _pid(), "1c", epochs=4)


def test_1a_gates_the_target_deposit_on_the_answer():
    gate = s1.Rule("1a")
    assert gate.d(li=0, d=1.0, target=0, answer=0) == 0.0  # right answer: no +1 on the target
    assert gate.d(li=0, d=1.0, target=0, answer=1) == 1.0  # wrong answer: +1 on the target
    assert gate.d(li=1, d=-1.0, target=0, answer=1) == -1.0  # today's -1 on the wrong answer kept


def test_1b_centres_d_on_a_running_per_label_mean():
    c = s1.Rule("1b")
    assert c.d(li=0, d=1.0, target=0, answer=1) == 1.0  # no history: mean 0
    assert c.d(li=0, d=1.0, target=0, answer=0) == 0.0  # mean of [1.0] is 1.0
    assert c.d(li=0, d=-1.0, target=1, answer=0) == -2.0  # mean of [1.0, 1.0]
    assert c.d(li=1, d=1.0, target=1, answer=0) == 1.0  # labels keep their own means


def test_put_back_1_0_leaves_d_as_today():
    r = s1.Rule("1-0")
    for li, d, target, answer in ((0, 1.0, 0, 0), (0, 1.0, 0, 1), (1, -1.0, 0, 1)):
        assert r.d(li=li, d=d, target=target, answer=answer) == d


def test_band_is_on_in_every_arm_and_the_loop_stops_on_the_band():
    for arm in s1.ARMS:
        row = _row(arm)
        assert row["band"] == {"out_band": True, "stop_rule": "band"}, arm
        assert row["max_abs_out"] <= row["w_max"] + 1e-12, arm


def test_the_arms_change_only_the_grown_deposit():
    """1-0 and 1a/1b see the same first trial (nothing differs before a grown unit exists)."""
    rows = [_row(a) for a in s1.ARMS]
    assert len({r["first_trial"] and tuple(r["first_trial"]) for r in rows}) == 1


def test_the_fixed_item_table_is_carried():
    row = _row("1-0")
    assert row["log"]["items"] and sum(i["n"] for i in row["log"]["items"]) == sum(
        u["n"] for u in row["log"]["units"]
    )
    assert sum(u["mismatch"] for u in row["log"]["units"]) == 0


def test_patches_are_restored():
    from snn_data_lake.growth import grower
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout import posed_problem as pp

    before = (
        pp.chat_grown_deposit,
        il.SpikingInteractionLearner.interact,
        gc.ArmLearner._install,
        grower.Grower.pose_arm,
    )
    _row("1a")
    after = (
        pp.chat_grown_deposit,
        il.SpikingInteractionLearner.interact,
        gc.ArmLearner._install,
        grower.Grower.pose_arm,
    )
    assert before == after


def test_1a_reads_the_pre_deposit_answer_from_inside_interact():
    """A+B 22:03Z: the answer 1a gates on is the same trial's pre-deposit answer, taken inside
    interact, with no extra encode or later _argmax_label: on every taught trial exactly one
    _argmax_label call (interact's own) precedes the first deposit, and the captured answer
    equals interact's returned one."""
    row = _row("1a")
    assert row["answers_checked"] > 0
    assert row["answers_agree"] == row["answers_checked"]
    assert row["argmax_before_deposit"] == {"1": row["answers_checked"]}


def test_1b_mean_is_causal_on_the_first_trial():
    row = _row("1b")
    first = row["first_deposit"]
    assert first is not None and first["centred"] == first["raw"]  # no earlier d: mean 0


def test_max_out_above_the_band_is_an_instrument_fault():
    assert s1.fault({"max_abs_out": 4.0000001, "w_max": 4.0}) == "INSTRUMENT FAULT"
    assert s1.fault({"max_abs_out": 4.0, "w_max": 4.0}) is None
    assert s1.fault({"max_abs_out": 1.0, "w_max": None}) == "INSTRUMENT FAULT"  # no band = no read
