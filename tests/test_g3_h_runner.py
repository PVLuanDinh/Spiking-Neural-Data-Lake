"""G3 amendment (h) point 10 + amendment (n): the (h) check-half runner
(`growth_campaign.sequence_outcome`, the runner draft r3 sec 6/13 names) refuses, before any run
or row, a ledger that holds a composite row (point 10: a composite's summed baseline entry is
never (h)'s m) or amendment (n)'s flat_first marker (no baseline is read there). Reds' intents,
committed before the build. Fixtures only: scripted arms, no seed read, beta planted."""

import pytest
from test_g3_sequence import _run

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp


def _ledger(path, beta=1.5):
    return Ledger(path, BudgetValues(first=tp.FIRST_BUDGET, beta=beta))


def test_h10_the_check_runner_refuses_a_ledger_holding_a_composite_row(tmp_path):
    led = _ledger(tmp_path / "sequence.bin")
    led.open_composite("c1d", [("ii.xor", 4), ("ii.twin", 4), ("c1d", 32)])
    before = (tmp_path / "sequence.bin").read_bytes()
    with pytest.raises(gc.HRunnerRefused, match="H10_COMPOSITE_LEDGER"):
        _run(tmp_path, beta=1.5, first_at=18)
    assert (tmp_path / "sequence.bin").read_bytes() == before  # nothing ran, no row


def test_h_the_check_runner_refuses_a_flat_first_ledger(tmp_path):
    from snn_data_lake.instruments import engine_generation as eg

    led = _ledger(tmp_path / "sequence.bin")
    eg.mark_flat_first(led)
    before = (tmp_path / "sequence.bin").read_bytes()
    with pytest.raises(gc.HRunnerRefused, match="H_FLAT_FIRST_LEDGER"):
        _run(tmp_path, beta=1.5, first_at=18)
    assert (tmp_path / "sequence.bin").read_bytes() == before


def test_h_a_plain_ledger_runs_as_before(tmp_path):
    out, _ = _run(tmp_path, beta=1.5, first_at=18)
    assert out["state"] == "READ" and out["budget_is_beta_x_s_b"]


def test_h_the_refusal_is_one_named_check_any_h_runner_calls(tmp_path):
    """Point 10 binds every runner of either half; the setting half has no runner yet, so the check
    is one function the check runner calls first and a future setting-half runner must call."""
    import inspect

    assert "h_ledger_refusal(" in inspect.getsource(gc.sequence_outcome)
    assert gc.h_ledger_refusal(_ledger(tmp_path / "plain.bin")) is None
