"""G3 unit-source part 2 (output path, a2 owner-scoped) REDS: DESIGN
g3-unit-output-path-DESIGN-1207.md r1, sections 8 and 11.8 (A+B confirmed for build 2026-12-07
09:25Z at e962a18c). Written before any code.

Strict xfails fail only by a missing name or keyword until the code exists; building it turns each
into a pass. The fixture-rule reds exercise the Step 0' pick function in tests/unit_source_step0.py.
"""

import pytest

UNBUILT = pytest.mark.xfail(
    strict=True,
    raises=(AttributeError, ImportError, TypeError),
    reason="UNBUILT: output-path src build (build order sec 11.9), reds first",
)


# ---- 1. R-SCOPE-DEFAULT / 9. R-SEED-UNIT / 12. R-SCOPE-REPLAY ------------------------------------
@UNBUILT
def test_r_scope_default_owner_only():
    """A new unit's scope is [owner] at birth; a non-owner actor's feed for it reads as zero."""
    from snn_data_lake.readout.posed_problem import scope_of

    assert scope_of({"unit_id": 7, "problem_id": "P", "scope": ["P"]}) == ("P",)
    assert scope_of({"unit_id": 7, "problem_id": "P"}) is None  # a1-era row: no scope field


@UNBUILT
def test_r_scope_feed_masks_non_owner():
    """feed_for(actor) zeroes every column whose unit's scope excludes the actor."""
    from snn_data_lake.readout.posed_problem import scoped_feed

    feed = [[0.5, 0.25], [0.5, -0.25]]
    scopes = (("P",), ("Q",))
    assert scoped_feed(feed, scopes, "P") == [[0.5, 0.0], [0.5, 0.0]]
    assert scoped_feed(feed, scopes, "Q") == [[0.0, 0.25], [0.0, -0.25]]


@UNBUILT
def test_r_scope_replay_rebuilds_exactly():
    """Scope = birth row scope + grant rows, in journal order; a carrier cannot widen it."""
    from snn_data_lake.readout.posed_problem import replay_scopes

    births = [{"unit_id": 1, "scope": ["P"]}, {"unit_id": 2, "scope": ["Q"]}]
    assert replay_scopes(births, grants=[]) == {1: ("P",), 2: ("Q",)}


# ---- 2. R-SCOPE-TRIPWIRE / 3. R-SCOPE-FROZEN / 13. R-GRANT-RESERVED ------------------------------
@UNBUILT
def test_r_grant_reserved_and_frozen():
    """The grant row kind exists; every grant is refused until S2 builds it; a grant to a solved
    reader is refused by name."""
    from snn_data_lake.readout.posed_problem import GRANT_KIND, PosedRefused, refuse_grant

    assert GRANT_KIND == "unit_scope_grant"
    with pytest.raises(PosedRefused, match="S2"):
        refuse_grant({"unit_id": 1, "reader": "Q"}, solved=False)
    with pytest.raises(PosedRefused, match="SOLVED_SCOPE_FROZEN"):
        refuse_grant({"unit_id": 1, "reader": "Q"}, solved=True)


@UNBUILT
def test_r_scope_tripwire_kept():
    """The door keeps non-owner step 2/3 checks as tripwires: a planted leak (scope bypassed) is
    refused."""
    from snn_data_lake.engine.brain import Brain

    assert callable(Brain._g9_scope_tripwire)


# ---- 4. R-CASCADE-SCOPE --------------------------------------------------------------------------
@UNBUILT
def test_r_cascade_scope():
    from snn_data_lake.readout.posed_problem import scoped_afferents

    aff = {2: ((3, 0.4),)}  # unit 2 receives from unit 1's spike at t=3
    assert scoped_afferents(aff, {1: ("P",), 2: ("Q",)}, sources={2: (1,)}) == {2: ()}


# ---- 5/11. R-COLUMN-FROM-CERT / R-NO-LABEL-LINES, 16. R-Y-FROM-LICENCE ---------------------------
@UNBUILT
def test_r_column_rule_constants_and_label():
    from snn_data_lake.growth import growth_loop as gl

    assert (gl.COLUMN_RULE, gl.COLUMN_L, gl.COLUMN_F0) == ("witness_lines_v1", 8, 0.5)
    assert gl.COLUMN_LABEL == (
        "column by witness sensitivity (heuristic); L=8, f0=0.5 chosen, not derived"
    )


@UNBUILT
def test_r_column_top_l_by_sensitivity():
    """column = f0*sign(d_l) on the L lines of largest |d_l| among keyed lines, 0 elsewhere; ties by
    line."""
    from snn_data_lake.growth.growth_loop import column_from_sensitivity

    d = {3: 0.2, 5: -0.9, 7: 0.9, 9: 0.0, 11: -0.1}
    col = column_from_sensitivity(d, n=16, L=2, f0=0.5)
    assert col[5] == -0.5 and col[7] == 0.5 and sum(1 for x in col if x) == 2


@UNBUILT
def test_r_no_label_lines():
    """A column request naming label neurons (the BYPASS form) is refused."""
    from snn_data_lake.growth.growth_loop import column_from_sensitivity

    with pytest.raises(ValueError, match="BYPASS"):
        column_from_sensitivity({"GOAL": 1.0}, n=16, L=1, f0=0.5)


@UNBUILT
@pytest.mark.parametrize(
    "kind,source",
    [
        ("CAPACITY_IN_BAND", "band"),
        ("CAPACITY_AT_RESOLUTION", "band"),
        ("CAPACITY_IN_CONE", "cone"),
    ],
)
def test_r_y_from_licence(kind, source):
    from snn_data_lake.growth.growth_loop import y_source

    assert y_source(kind) == source


# ---- 6. R-COLUMN-ONE-SOURCE / 15. R-PROJECTIONS-TEST-ONLY ----------------------------------------
@UNBUILT
def test_r_projections_test_only():
    from snn_data_lake.growth.growth_loop import PROJECTIONS_TEST_ONLY

    assert PROJECTIONS_TEST_ONLY is True


# ---- 7/14. R-COLUMN-BIRTH-ROW / R-COLUMN-OLD-BUILD -----------------------------------------------
@UNBUILT
def test_r_column_birth_fields():
    from snn_data_lake.growth.grower import COLUMN_BIRTH_FIELDS

    assert COLUMN_BIRTH_FIELDS == ("feed_column", "feed_rule", "scope")


# ---- 8. R-SHAM-COLUMN ----------------------------------------------------------------------------
@UNBUILT
def test_r_sham_column_same_law():
    from snn_data_lake.growth.growth_loop import sham_column

    keyed = list(range(40))
    a = sham_column("g9:candidate:9920:P:0", keyed, n=256, L=8, f0=0.5)
    assert a == sham_column("g9:candidate:9920:P:0", keyed, n=256, L=8, f0=0.5)
    assert sum(1 for x in a if x) == 8 and set(abs(x) for x in a if x) == {0.5}
    assert all(i in keyed for i, x in enumerate(a) if x)


# ---- 10/17. R-FIXTURE-RULE / R-FIXTURE-RULE-ARM (Step 0' tool) -----------------------------------
def test_r_fixture_rule_first_passing_in_list_order():
    import unit_source_step0 as s0

    checks = {
        "A": {"c1": True, "c2": False, "c3": True, "c4": True},
        "B": {"c1": True, "c2": True, "c3": True, "c4": True},
        "C": {"c1": True, "c2": True, "c3": True, "c4": True},
    }
    assert s0.pick_fixture(["A", "B", "C"], checks) == "B"
    assert s0.pick_fixture(["A"], checks) is None


def test_r_fixture_rule_arm_never_rstdp_brain():
    import unit_source_step0 as s0

    assert s0.CHECK3_ARM in ("RSTDP_D", "label_margin_v1")
    with pytest.raises(ValueError, match="RSTDP_BRAIN"):
        s0.check3_arm("RSTDP_BRAIN")
