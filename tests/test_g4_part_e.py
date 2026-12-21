"""G4 Part E (T4's wiring half as G4 runs it): the record gates, N / M, the substrate, IMPOSED's
columns, and one small fixture run. Synthetic records only; the run uses G7's dev seeds 13200-13207
at a fixture N, never the confirmatory 13210-13217 and never a reading."""

import json
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.growth.placement import LAYER_NAMES
from snn_data_lake.growth.wiring_prior import xy
from snn_data_lake.instruments import g4_part_e as E

_FAST = (13900, 13901)


@pytest.mark.parametrize(
    "bad",
    [
        {"source": "t3"},
        {"frame": "euclidean, not tangential"},
        {"planted": True},
        {"reading": "REFUSED_FRAME"},
        {"reading": None},
        {"reading": "NOT READ"},
        {"keep": "pooled"},
        {"density_per_mm2": {"pooled": 0.0}},
        {"density_per_mm2": {"pooled": float("nan")}},
        {"dbar": {}},
        {"dbar": {"dbar": 0.0}},
        {"sigma_um": float("inf")},
    ],
)
def test_record_gates_refuse(bad):
    with pytest.raises(E.T4Refused):
        E.t4_inputs(E.synthetic_record(**bad))


def test_reading_absent_refuses():
    rec = E.synthetic_record()
    del rec["reading"]
    with pytest.raises(E.T4Refused):
        E.t4_inputs(rec)


def test_main_partb_record_refuses():
    """The Part B record on main reads REFUSED_FRAME (2026-12-05): T4 cannot run on it."""
    rec = json.loads(Path("tools/g4_partb_campaign.json").read_text())
    with pytest.raises(E.T4Refused):
        E.t4_inputs(rec)
    assert E.run(rec)["state"] == "REFUSED"


def test_beta_from_b2_only_when_not_fallback():
    assert E.t4_inputs(E.synthetic_record())[4:] == (0.0, True)
    assert E.t4_inputs(E.synthetic_record(beta=0.7, beta_fallback=False))[4:] == (0.7, False)


def test_choose_n_smallest_and_refuses():
    # side(1000) = 192.4 um, side(2000) = 272.2, side(4000) = 384.9 at 2.7e4 per mm^2
    assert E.choose_n(30.0, 2.7e4) == 1000
    assert E.choose_n(42.76, 2.7e4) == 2000
    assert E.choose_n(60.0, 2.7e4) == 4000
    with pytest.raises(E.T4Refused):
        E.choose_n(65.0, 2.7e4)
    with pytest.raises(E.T4Refused):  # the adopted assumed density at T3's 3-D sigma
        E.choose_n(42.76, 1.1e5)


def test_edge_count():
    assert E.edge_count(2000, 8.0) == 8000
    assert E.edge_count(1000, 9.81) == 4905


def test_substrate_drops_unmodelled_layers():
    units, pops = E.substrate(300, 2.7e4)
    assert len(units) == 300 and len(pops) == 300
    names = {LAYER_NAMES[u["layer"]] if isinstance(u["layer"], int) else u["layer"] for u in units}
    assert names <= {"Layer 2", "Layer 3", "Layer 4", "Layer 5", "Layer 6"}
    assert len({u["position"][:2] for u in units}) == 1  # one map cell
    again, _ = E.substrate(300, 2.7e4)
    assert [u["position"] for u in again] == [u["position"] for u in units]


def test_columns_exact_and_local():
    units, _ = E.substrate(400, 2.7e4)
    pos = xy(units)
    cols = E.columns(pos)
    assert np.all(np.bincount(cols) == E.COLUMN_K)
    spread = np.mean([np.ptp(pos[cols == c], axis=0).max() for c in range(cols.max() + 1)])
    assert spread < 0.5 * np.ptp(pos, axis=0).max()  # columns are spatial, not random groups
    with pytest.raises(ValueError):
        E.columns(pos[:399])


def test_fixture_run_scores_and_marks_fixture():
    out = E.run(E.synthetic_record(), n=160, louvain_seeds=_FAST)
    assert out["fixture"] is True and out["state"] == "SCORED"
    assert out["m"] == 640 and out["shared_partner"].startswith("untested")
    assert out["ir"]["ir1_ok"] and out["ir"]["ir2_ok"]
    assert set(out["half"]["q"]) >= {"RULE", "RANDOM", "RANDOM-SEQ"}
    # G7 2.7's IMPOSED construction refuses whenever q = M // (N - 1) >= 1: the first arrival of
    # a column has no earlier column mate (draft amendment item 5); reported, decides nothing here
    assert "IMPOSED" in out["half"]["refused"]
    # beta = 0: RULE and DIST-ONLY are the same draw, so the shared-partner term is never credited
    assert out["half"]["q"]["RULE"] == out["half"]["q"]["DIST-ONLY"]
    assert out["half"]["verdicts"]["shared-partner"]["met"] is False


def test_refused_n_reports_why():
    out = E.run(E.synthetic_record(sigma_um=500.0))
    assert out["state"] == "REFUSED" and "no N" in out["why"]


def test_self_check():
    assert E.main([]) == 0
