"""G10 design instrument (instruments/g10_design.py): null control, reachable red, sizing."""

import math

import pytest

from snn_data_lake.instruments import g10_design as gd

K, EFFECT, SLACK, RHO, R12, SIMS = 4, 0.5, 0.5, 0.5, 0.3, 4000
MC = 3 * math.sqrt(gd.ALPHA * (1 - gd.ALPHA) / SIMS)


def test_control_planted_null_is_met_at_most_at_alpha():
    cap = gd.single_cap(EFFECT)
    assert gd.joint_power(cap, K, 0.0, 0.0, RHO, R12, sims=SIMS) <= gd.ALPHA + MC
    one_null = gd.joint_power(cap, K, EFFECT, SLACK, RHO, R12, null_contrasts=1, sims=SIMS)
    assert one_null <= gd.ALPHA + MC
    # a single contrast, one endpoint effectively free: the boundary itself holds alpha
    assert gd.joint_power(cap, 1, 0.0, 9.0, 0.0, 0.0, sims=SIMS) <= gd.ALPHA + MC


def test_red_single_contrast_sizing_underpowers_the_rung():
    cap = gd.single_cap(EFFECT)
    assert gd.joint_power(cap, K, EFFECT, SLACK, RHO, R12, sims=SIMS) < gd.TARGET


def test_joint_cap_reaches_the_target_and_is_larger():
    cap, power = gd.size_joint(K, EFFECT, SLACK, RHO, R12, sims=SIMS)
    assert power >= gd.TARGET and cap > gd.single_cap(EFFECT) and cap % 3 == 0


def test_an_unaffordable_design_raises_instead_of_shrinking():
    with pytest.raises(ValueError):
        gd.size_joint(K, 0.05, 0.05, RHO, R12, limit=60, sims=500)
