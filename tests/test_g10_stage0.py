"""G10 stage 0 (prereg 8a): the instrument runs end to end on the exposed fixture seed, small cap."""

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.instruments import g10_stage0 as s0
from snn_data_lake.readout import taught_problems as tp

SMALL = tp.STABLE * 8  # the smallest cap the scorer accepts for an 8-item problem


def test_one_seed_reads_price_aa_and_liveness_and_the_summary_pins_nothing(monkeypatch):
    from snn_data_lake.substrate import home as H

    monkeypatch.setitem(sb._SETTINGS, gb.RATE, s0.RATE_RANGE)
    with H.throwaway_home() as root:
        row = s0.one_seed(root, 9900, cap=SMALL)  # 9900: exposed fixture seed, not a claimed seed
    assert row["stage"] == 0 and row["aa_diff"] == 0  # same settings, same state: an exact tie
    assert set(row["live_cost"]) == set(s0.RATE_RANGE) and row["live_diff"] >= 0
    roles = [r["role"] for r in row["sittings"]]
    assert (
        roles
        == ["exam"]
        + ["aa-before"] * 3
        + ["aa-after"] * 3
        + ["live-before"] * 3
        + ["live-after"] * 3
    )
    assert [r["problem"] for r in row["training"]] == [s0.TRAIN] and len(row["forks"]) == 4
    assert all(v > 0 for v in row["price"].values())
    got = s0.summary([row])
    assert got["satisfies_live_knob_gate"] is False and got["aa_margin_provisional"] == 0.0
    assert got["report_at_once"] is (row["live_diff"] == 0)


def test_bare_self_check():
    assert s0.main([]) == 0
    with pytest.raises(ValueError):
        s0.summary([])
