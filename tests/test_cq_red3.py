"""Reds for the cq.and red-3 driver (tests/cq_red3.py; G10 design r3.4): the screen, the grid, and
the reachable reds r3.4 names. Exposed scratch seed 9991 only (SEEDS.md line 164)."""

import functools
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import cq_red3 as r3  # noqa: E402

GOOD = {"teaches": 240, "out_step": 2.0, "born": 0.3, "w0": 0.35}


@functools.cache
def _run(pid, **kw):
    point = dict(GOOD, **{k: v for k, v in kw.items() if k not in ("credit_off", "seam")})
    return r3.run(
        9991, pid, point, credit_off=kw.get("credit_off", False), seam=kw.get("seam", "key")
    )


def test_the_grid_is_twelve_points_in_picking_order():
    g = r3.grid()
    assert len(g) == 12 and all(p["w0"] == 0.35 for p in g)
    assert g[0] == {"teaches": 240, "out_step": 1.0, "born": 0.2, "w0": 0.35}
    assert len({r3.point_key(p) for p in g}) == 12


def test_the_tshuf_screen_skips_period_four_seeds():
    """Lens B's count named 9981, 9982, 9985 and 9992 as failing; the screen is labels only."""
    assert not any(r3.tshuf_ok(s) for s in (9981, 9982, 9985, 9992))
    assert all(r3.tshuf_ok(s) for s in r3.PRE_SEEDS)
    _rows, tune, judge = r3.screen()
    assert len(tune) == len(judge) == 8 and not set(tune) & set(judge)
    assert set(tune + judge) <= set(r3.BLOCK)


@pytest.mark.slow
def test_a_good_point_passes_every_check_and_its_null_passes():
    a, n = _run("cq.and"), _run("cq.null")
    assert all(a["checks"].values()), a["checks"]
    assert n["null"] == {"exercised": True, "signatures": [], "passes": True}


@pytest.mark.slow
def test_the_null_scorer_on_cq_and_rows_shows_both_signatures():
    """The null test can fail: its scorer, run on a passing cq.and record, finds both signatures."""
    from snn_data_lake.instruments.g5_part_d2 import cq_null_signatures

    assert sorted(cq_null_signatures(_run("cq.and"))) == ["and_pattern", "role_sign"]


@pytest.mark.slow
def test_a_born_out_below_m_out_plants_no_role():
    rec = _run("cq.and", born=0.04, teaches=40)
    assert rec["checks"]["1"] is False and "None" in rec["trace"]["roles"]


@pytest.mark.slow
def test_w0_point_one_never_fires_early():
    rec = _run("cq.and", w0=0.1, teaches=40)
    assert rec["checks"]["3"] is False and rec["trace"]["fires_per_epoch"][0] == 0


@pytest.mark.slow
def test_a_null_with_credit_off_is_not_exercised():
    rec = _run("cq.null", teaches=40, credit_off=True)
    assert rec["null"]["exercised"] is False and rec["null"]["passes"] is False


@pytest.mark.slow
def test_the_out_step_key_and_the_wrapper_seam_give_the_same_run():
    """PR 98's out_step key gives the same run as lens B's wrapper seam."""
    key, wrap = _run("cq.and", teaches=40), _run("cq.and", teaches=40, seam="wrapper")
    assert key["bind_out_step"] == 2.0 and wrap["bind_out_step"] is None
    for f in ("dw", "out", "answers", "trace", "checks", "credit_step"):
        assert key[f] == wrap[f], f


@pytest.mark.slow
def test_the_erosion_deposit_is_the_computed_value_and_x4_fails_check_one():
    good = _run("cq.and")
    assert good["erosion_matches"] and good["erosion_deposit"] == pytest.approx(2 * r3.EROSION_X1)
    assert not good["credit_step_clipped"] and good["label"] == r3.LABEL and good["head"]
    assert _run("cq.and", out_step=4.0)["checks"]["1"] is False
