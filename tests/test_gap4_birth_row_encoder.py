"""GAP4 verdict J2: a birth row carries the encoder its caller names, not the text literal.

Red on the unmodified base: `record_units` takes no `encoder`, so the non-text call fails
(TypeError) and a non-text unit cannot be journaled without the text encoder on its immortal row.
Every lake is pytest's tmp_path.
"""

import pytest

from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import (
    ENCODER,
    BudgetValues,
    Ledger,
    LedgerError,
    make_admission,
)
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
# FIXTURE site/centre/density, the same values tests/test_growth_loop.py uses
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4),
    centre_um=(0.0, 0.0),
    density_per_mm2=DENSITY_FIXTURE_PER_MM2,
    seed=9000,
)
PERCEPT_ENCODER = "percept_features fixture"


def _batch(ledger, problem, encoder=None, explicit=False):
    units = [GrownUnit(i, (0.0,) * 4, 1.0, 12, 1 if i < 8 else -1, (0.0,)) for i in range(9)]
    labels, _ticket = ADMISSION(
        units, problem, 0, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    if encoder is None and not explicit:
        ledger.record_units(units, labels, problem, 0)
    else:
        ledger.record_units(units, labels, problem, 0, encoder=encoder)


def test_a_birth_row_carries_the_encoder_its_caller_names(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    _batch(ledger, "percept.next_category", encoder=PERCEPT_ENCODER)
    rows = ledger.units()
    assert len(rows) == 9
    assert {r["encoder"] for r in rows} == {PERCEPT_ENCODER}


def test_a_caller_that_names_no_encoder_still_gets_the_text_encoder(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    _batch(ledger, "xor")
    assert {r["encoder"] for r in ledger.units()} == {ENCODER}
    assert ENCODER == "text_features n_in=52"


def test_a_batch_whose_encoder_is_not_a_non_empty_str_is_refused_before_any_write(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    for bad in (None, "", 7):
        with pytest.raises(LedgerError):
            _batch(ledger, "percept.next_category", encoder=bad, explicit=True)
    assert ledger.units() == []
