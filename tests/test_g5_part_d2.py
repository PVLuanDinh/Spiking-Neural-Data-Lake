"""G5 Part D D2 step 1 (g5-d2-DESIGN-DRAFT-1214.md): return-path arms and PD-P2 planted reds."""

import pytest

from snn_data_lake.instruments import g5_part_d2 as d2


def test_self_check_passes():
    assert d2.self_check() == 0


def test_tshuf_lands_every_arrival_where_the_psp_is_zero_inside_the_window():
    from snn_data_lake.growth.grown_code import _psp

    ctx = {
        "units": [{"unit_id": 7, "window": 4}],
        "afferents": [[7, [[-3.0, 0.4], [-1.0, 0.2]]]],
    }
    sh = d2.time_shuffled(ctx)
    for t_arr, _w in sh["afferents"][0][1]:
        assert all(_psp(t - t_arr, 8.0) == 0.0 for t in range(1, 5))
    assert [w for _, w in sh["afferents"][0][1]] == [0.4, 0.2]  # weights and count unchanged


def test_the_planted_block_and_unknown_seeds_are_refused():
    with pytest.raises(d2.D2Refused, match="lead"):
        d2.admit(d2.PD_P2_SEEDS)
    with pytest.raises(d2.D2Refused, match="only fixture"):
        d2.admit((11430,), lead_go=True)
    assert d2.admit(d2.FIXTURE_SEEDS) == "fixture"


@pytest.mark.pool
def test_pd_p2_planted_control_is_met_on_a_fixture_seed_and_each_arm_has_teeth():
    rec = d2.planted_seed(d2.FIXTURE_SEEDS[1])
    assert rec["return_learned"] and rec["before_teach"] == rec["baseline"]
    a = rec["answers"]
    assert a["INTACT"] == rec["target"] != rec["baseline"]
    assert a["NEUTER"] == a["ZERO"] == a["TSHUF"] == rec["baseline"]
    assert rec["met"] and d2.read_pd_p2([rec])["PD-P2"] is True
