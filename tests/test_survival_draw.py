"""Survival draw (DESIGN g3-survival-draw-DESIGN-1208.md r3): the pure pieces and their reds.
R-ELIMINATE, R-POOL-SAME and R-LOSER-INERT need the driver's real stager and are not here."""

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth import growth_loop as gl

READS = len(cc.SENS_DIRECTIONS) * len(cc.SENS_MAGNITUDES)


def _rec(**kw):
    r = {
        "why": None,
        "sensitivity_verdict": "licenses",
        "sensitivity_reads_run": READS,
        "sensitivity_split": {"SEPARABLE_IN_CONE": READS},
        "margin": 0.5,
        "threshold": 0.211,
        "w_max": 4.0,
    }
    return {**r, **kw}


SEP = [[1.0, -2.0]]


def test_licence_passes_a_robust_separable_read():
    assert gl.survival_licence("SEPARABLE_IN_CONE", _rec(), SEP) is None


@pytest.mark.parametrize(
    "kind, rec, rows, code",
    [
        ("CAPACITY_IN_BAND", _rec(), SEP, "CONSOLIDATE_CAPACITY_TO_GROWTH"),
        ("UNRESOLVED", _rec(why=cc.UNRESOLVED_SENSITIVE), SEP, "CONSOLIDATE_SENSITIVE"),
        ("UNRESOLVED", _rec(), SEP, "CONSOLIDATE_KIND"),
        ("SEPARABLE_IN_CONE", _rec(sensitivity_verdict="refuses"), SEP, "CONSOLIDATE_SPLIT"),
        (
            "SEPARABLE_IN_CONE",
            _rec(sensitivity_split={"SEPARABLE_IN_CONE": READS - 1, "UNRESOLVED": 1}),
            SEP,
            "CONSOLIDATE_SPLIT",
        ),
        ("SEPARABLE_IN_CONE", _rec(sensitivity_reads_run=READS - 1), SEP, "CONSOLIDATE_SPLIT"),
        ("SEPARABLE_IN_CONE", _rec(margin=0.2), SEP, "CONSOLIDATE_MARGIN"),
        ("SEPARABLE_IN_CONE", _rec(), [[4.5]], "INSTALL_OUT_OF_BAND"),
    ],
)
def test_licence_refuses_in_the_nights_order(kind, rec, rows, code):
    assert gl.survival_licence(kind, rec, rows) == code


def test_red_survivor_planted_keeps_the_largest_and_flips_when_reversed():
    staged = [(0, None, 0.3), (1, None, 2.0), (2, None, 0.9), (3, None, 1.1)]
    assert gl.survive_pick(staged, "SURVIVE", "k") == 1
    rev = [(j, c, -m) for j, c, m in staged]
    assert gl.survive_pick(rev, "SURVIVE", "k") == 0


def test_survivor_ties_go_to_the_lowest_j():
    assert gl.survive_pick([(2, None, 1.0), (1, None, 1.0)], "SURVIVE", "k") == 1


def test_red_licence_beats_margin():
    # the largest margin carries a SENSITIVE read: it must lose to a smaller licensed margin
    big = gl.survival_licence("UNRESOLVED", _rec(margin=3.0, why=cc.UNRESOLVED_SENSITIVE), SEP)
    small = gl.survival_licence("SEPARABLE_IN_CONE", _rec(margin=0.3), SEP)
    assert big == "CONSOLIDATE_SENSITIVE" and small is None
    staged = [(0, big, 3.0), (1, small, 0.3)]
    assert gl.survive_pick(staged, "SURVIVE", "k") == 1
    assert gl.survive_pick(staged, "POOL-RANDOM", "k") == 1


def test_red_no_win_at_k1():
    for staged in ([(0, None, 0.7)], [(0, "CONSOLIDATE_MARGIN", 0.1)]):
        assert gl.survive_pick(staged, "SURVIVE", "k") == gl.survive_pick(
            staged, "POOL-RANDOM", "k"
        )


def test_red_none_eligible_grows_nothing_and_logs_best_rejected():
    staged = [
        (0, "CONSOLIDATE_MARGIN", 0.1),
        (1, "CONSOLIDATE_SENSITIVE", 2.5),
        (2, "CONSOLIDATE_KIND", None),
        (3, "CONSOLIDATE_MARGIN", 0.15),
    ]
    for arm in gl.SURVIVE_ARMS:
        assert gl.survive_pick(staged, arm, "k") is None
    assert gl.best_rejected(staged) == {"j": 1, "margin": 2.5, "refusal": "CONSOLIDATE_SENSITIVE"}
    assert gl.best_rejected([(0, None, 1.0)]) is None


def test_pool_random_is_seeded_by_key_and_spans_the_pool():
    staged = [(j, None, float(j)) for j in range(gl.SURVIVE_K)]
    picks = {gl.survive_pick(staged, "POOL-RANDOM", f"key{i}") for i in range(40)}
    assert picks == set(range(gl.SURVIVE_K))
    assert gl.survive_pick(staged, "POOL-RANDOM", "a") == gl.survive_pick(
        staged, "POOL-RANDOM", "a"
    )


def test_birth_key_and_unknown_arm():
    assert gl.birth_key("s:p:3", 2) == "s:p:3:b2"
    with pytest.raises(ValueError):
        gl.survive_pick([(0, None, 1.0)], "GROWTH", "k")
