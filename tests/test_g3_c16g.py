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
