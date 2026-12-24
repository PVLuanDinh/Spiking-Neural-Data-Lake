"""G3 amendment (l) C16g (g3-generated-growth-AMENDMENTS-DRAFT-1215.md (l), L1-L5, L11, L12): the
cap4d port control's instrument. Reds' intents, committed before the build. Fixture seeds
9900-9907 only; nothing here is the C16g run."""

import pytest

from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import problem_generator_pure as pg


# C-R1: the sample is pinned: 8 served cap4d ids from worlds 0 and 1, by a string-keyed stream, each
# on one fixture seed (id i on 9900 + i); never a G10 run, check or spent world (L1, L5)
def test_the_sample_is_pinned_and_served():
    pairs = gc.c16g_pairs()
    assert len(pairs) == 8 and pairs == gc.c16g_pairs()
    assert [s for _, s in pairs] == list(range(9900, 9908))
    for pid, _ in pairs:
        family, world = pg.parse(pid)[:2]
        assert family == "cap4d" and world in (0, 1)
        pg.cap_quad(pid)


# C-R2: only fixture seeds, only the pinned pairs
def test_refuses_a_seed_outside_the_fixture_block():
    pid, _ = gc.c16g_pairs()[0]
    with pytest.raises(PermissionError):
        gc.c16g_cell(pid, 9000, "WITNESS")


def test_refuses_an_unpinned_pair():
    (pid, _), (_, other) = gc.c16g_pairs()[:2]
    with pytest.raises(PermissionError):
        gc.c16g_cell(pid, other, "WITNESS")


# C-R3: cells and verdict: every cell (8 of 8), reds MASKED/INCAPABLE/NONE unsolved, INCAPABLE
# certified CAPACITY, any REFUSED witness -> REFUSED, missing -> INCOMPLETE (L1, L3, L4)
def _rows():
    rows = []
    for pid, seed in gc.c16g_pairs():
        rows.append({"problem": pid, "seed": seed, "cell": "WITNESS", "state": "SOLVED"})
        for cell in gc.C16G_REDS:
            row = {"problem": pid, "seed": seed, "cell": cell, "state": "UNSOLVED"}
            if cell == "INCAPABLE":
                row["diagnosis"] = "CAPACITY"
            rows.append(row)
    return rows


def test_verdict_pass_needs_every_cell():
    assert gc.c16g_verdict(_rows()) == "PASS"
    rows = _rows()
    pid = gc.c16g_pairs()[3][0]
    [r for r in rows if r["problem"] == pid and r["cell"] == "WITNESS"][0]["state"] = "UNSOLVED"
    assert gc.c16g_verdict(rows) == "RED"  # 7 of 8 is not a pass (L1)


def test_verdict_red_when_incapable_is_not_certified():
    rows = _rows()
    [r for r in rows if r["cell"] == "INCAPABLE"][0]["diagnosis"] = "SEPARABLE"
    assert gc.c16g_verdict(rows) == "RED"


def test_verdict_red_on_a_solved_red_cell():
    rows = _rows()
    rows[1]["state"] = "SOLVED"
    assert gc.c16g_verdict(rows) == "RED"


def test_verdict_refused_and_incomplete():
    rows = _rows()
    rows[0]["state"] = "REFUSED"
    assert gc.c16g_verdict(rows) == "REFUSED"
    assert gc.c16g_verdict(_rows()[1:]) == "INCOMPLETE"


# C-R4: the witness is recomputed on the seed's own learner, checked AS BUILT (planted outputs),
# then its outputs are zeroed for the learned arm; a learner already right on every item is
# REFUSED (L2, L11, L12)
def test_witness_units_have_zero_outputs_and_window_12():
    pid, seed = gc.c16g_pairs()[0]
    got = gc.c16g_units(pid, seed, "WITNESS")
    if isinstance(got, str):
        pytest.skip(f"refused on this fixture cell: {got}")
    assert got and all(set(u.out) == {0.0} and u.window == 12 for u in got)


def test_masked_units_are_silenced_and_incapable_read_one_quad_bucket():
    pid, seed = gc.c16g_pairs()[0]
    masked = gc.c16g_units(pid, seed, "MASKED")
    incapable = gc.c16g_units(pid, seed, "INCAPABLE")
    if isinstance(masked, str):
        pytest.skip(masked)
    assert all(not u.active for u in masked)
    quad = set(pg.cap_quad(pid))
    for unit in incapable:
        nonzero = [j for j, x in enumerate(unit.w_in) if x != 0.0]
        assert len(nonzero) == 1 and nonzero[0] in quad


# ---- as-built lens folds (A7; 2026-12-15): reds' intents first ----


# C-R5 (Fold 3): no default horizon; the result names the red horizon and the stack-OFF binding
def test_campaign_needs_an_explicit_red_horizon_and_records_it(tmp_path, monkeypatch):
    import inspect

    assert inspect.signature(gc.c16g_campaign).parameters["red_epochs"].default is inspect._empty
    monkeypatch.setattr(
        gc,
        "c16g_cell",
        lambda pid, seed, cell, *, epochs: {
            "problem": pid,
            "seed": seed,
            "cell": cell,
            "state": "REFUSED",
        },
    )
    got = gc.c16g_campaign(tmp_path / "rows.jsonl", red_epochs=456)
    assert got["red_epochs"] == 456 and got["stack"] == "OFF"


# C-R6 (L2): the NONE cell refuses with the others when the seed has no checked witness
@pytest.mark.parametrize("broken", ["no witness", "check fails"])
def test_none_cell_refuses_without_a_checked_witness(monkeypatch, broken):
    from snn_data_lake.instruments import capacity_family as cf

    if broken == "no witness":
        monkeypatch.setattr(cf, "witness", lambda *a, **k: (None, "x"))
    else:
        monkeypatch.setattr(cf, "check_witness", lambda *a, **k: False)
    pid, seed = gc.c16g_pairs()[0]
    assert isinstance(gc.c16g_units(pid, seed, "NONE"), str)


# C-R7 (Fold 4): the installed segment is the checked units (outputs zeroed); an install that moves
# a unit is refused by name
def _no_teach(monkeypatch):
    def attempt(self, epochs):
        self.attempts.append({"epochs": epochs})
        return False

    monkeypatch.setattr(gc.ArmLearner, "attempt", attempt)


def test_installed_segment_agrees_with_the_checked_witness(monkeypatch):
    _no_teach(monkeypatch)
    pid, seed = gc.c16g_pairs()[0]
    row = gc.c16g_cell(pid, seed, "WITNESS", epochs=1)
    if row["state"] == "REFUSED":
        pytest.skip(row["why"])
    assert row["fold4"] is True


def test_an_install_that_moves_a_unit_is_refused(monkeypatch):
    from dataclasses import replace

    _no_teach(monkeypatch)
    real = gc.ArmLearner._install

    def moved(self, units):
        real(self, tuple(replace(u, threshold=u.threshold + 1.0) for u in units))

    monkeypatch.setattr(gc.ArmLearner, "_install", moved)
    pid, seed = gc.c16g_pairs()[0]
    with pytest.raises(AssertionError, match="FOLD4"):
        gc.c16g_cell(pid, seed, "WITNESS", epochs=1)


# ---- lens round 2 (A2, B2, B3; 2026-12-15) ------------------------------------------------------


@pytest.mark.parametrize("field", ["out", "active", "depth"])
def test_fold4_also_compares_outputs_and_activity(monkeypatch, field):
    from dataclasses import replace

    _no_teach(monkeypatch)
    real = gc.ArmLearner._install

    def moved(self, units):
        if field == "out":
            units = tuple(replace(u, out=(1.0,) * len(u.out)) for u in units)
        elif field == "active":
            units = tuple(replace(u, active=not u.active) for u in units)
        real(self, units)

    if field == "depth":  # lens A round 3: every GrownUnit field (the door refuses a planted depth,
        # so the segment READ back is doctored instead)
        seg = gc.ArmLearner.segment.fget
        monkeypatch.setattr(
            gc.ArmLearner,
            "segment",
            property(lambda self: tuple(replace(u, depth=u.depth + 1) for u in seg(self))),
        )
    else:
        monkeypatch.setattr(gc.ArmLearner, "_install", moved)
    pid, seed = gc.c16g_pairs()[0]
    with pytest.raises(AssertionError, match="FOLD4"):
        gc.c16g_cell(pid, seed, "WITNESS", epochs=1)


def test_campaign_refuses_a_red_horizon_below_the_witness_epochs(tmp_path):
    with pytest.raises(ValueError, match="red_epochs"):
        gc.c16g_campaign(tmp_path / "rows.jsonl", red_epochs=gc.EPOCHS - 1)
