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
    # dbar 8 > 7: the primary at k = 8 refuses by the count limit (160 x 7 / 2 = 560 < 640), named;
    # the k* secondary (20) is scored beside its within-column random control and is labelled
    assert "IMPOSED" in out["half"]["refused"]
    p = out["imposed_primary"]
    assert p["state"] == "REFUSED" and p["cause"].startswith("count limit")
    assert "NOT RUN at the engine's column size 8" in p["label"]
    sec = out["imposed_secondary"]
    assert (
        sec["state"] == "SCORED"
        and sec["k"] == 20
        and "not the engine's column size" in sec["label"]
    )
    assert set(sec["q"]) == {"IMPOSED", "IMPOSED-RANDOM"} and sec["q_note"] == E.IMPOSED_Q_NOTE
    assert "to be reported to the owner by name" in p["label"]
    # beta = 0: RULE and DIST-ONLY are the same draw, so the shared-partner term is never credited
    assert out["half"]["q"]["RULE"] == out["half"]["q"]["DIST-ONLY"]
    assert out["half"]["verdicts"]["shared-partner"]["met"] is False


def test_primary_imposed_scores_at_dbar_7_with_its_share_and_label():
    out = E.run(E.synthetic_record(dbar={"dbar": 7.0}), n=160, louvain_seeds=_FAST)
    p = out["imposed_primary"]
    assert p["state"] == "SCORED" and p["share"] == 1.0 and "near-complete" in p["label"]
    assert set(p["q"]) == {"IMPOSED", "IMPOSED-RANDOM"}
    assert E.k_star(160, 3.0) == 8  # a k* of 8 is written as such, never left absent (reviewer D)


def test_k_star_of_8_writes_same_as_primary(monkeypatch):
    # sparse fixtures (dbar <= 4, N <= 480) refuse at IR1 before IMPOSED is read: k* = 8 is forced
    monkeypatch.setattr(E, "k_star", lambda n, dbar: 8)
    same = E.run(E.synthetic_record(dbar={"dbar": 7.0}), n=160, louvain_seeds=_FAST)
    assert same["imposed_secondary"] == {"state": "SAME AS PRIMARY", "k": 8}


def test_k_star_rule_and_imposed_reading_boundary():
    assert E.K_STAR_FACTOR == 2.0
    assert [E.k_star(1000, 9.8), E.k_star(2000, 8.0), E.k_star(4000, 3.5)] == [25, 20, 8]
    assert E.k_star(16, 10.0) is None
    # C (2): M = 7N/2 is within the count limit at k = 8, M + 1 is refused by it
    assert "cause" not in E.imposed_reading(80, 280, 8, {"IMPOSED": [0.1]})
    r = E.imposed_reading(80, 281, 8, {})
    assert r["cause"] == "count limit: M = 281 > N(k - 1)/2 = 280"
    assert E.imposed_reading(80, 200, 8, {})["cause"] == "too few positive-weight column mates"
    assert "label" not in E.imposed_reading(80, 140, 8, {"IMPOSED": [0.1]})  # share 0.5


def test_lower_bound_dbar_is_carried_and_labelled():
    # PR 123's f4_dbar_by_z writes dbar["lower_bound"] (bool) and dbar["label"]; both are carried
    lab = "LOWER BOUND: degree rises toward the slab centre (fixture)"
    with pytest.raises(E.T4Refused):
        E.t4_inputs(E.synthetic_record(dbar={"dbar": 8.0, "lower_bound": "yes"}))
    low8 = {"dbar": 8.0, "lower_bound": True, "label": lab}
    out = E.run(E.synthetic_record(dbar=low8), n=160, louvain_seeds=_FAST)
    assert out["dbar_bound"] == "lower" and out["dbar_label"] == E.DBAR_LOWER_LABEL
    assert out["dbar_record_label"] == lab
    assert out["imposed_primary"]["dbar_lower"] == "refusal holds at the true dbar"
    assert "lower bound" in out["imposed_secondary"]["dbar_lower"]
    low7 = {"dbar": 7.0, "lower_bound": True, "label": lab}
    low = E.run(E.synthetic_record(dbar=low7), n=160, louvain_seeds=_FAST)
    assert "may exceed 7" in low["imposed_primary"]["dbar_lower"]
    plain = E.run(
        E.synthetic_record(dbar={"dbar": 8.0, "lower_bound": False}), n=160, louvain_seeds=_FAST
    )
    assert "dbar_label" not in plain and plain["dbar_bound"] is None


def test_refused_n_reports_why():
    out = E.run(E.synthetic_record(sigma_um=500.0))
    assert out["state"] == "REFUSED" and "no N" in out["why"]


def test_self_check():
    assert E.main([]) == 0
