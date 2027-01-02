"""One-grower T4's sign draw was removed on 2027-01-02 (A+B, 2027-01-01; dormant since 2026-12-12,
FINDING T4-ORACLE). A growth blob whose readout was solved under it is refused by name, never
installed as if it were an unsigned one. Grown percept units therefore do not obey Dale's rule in
their output: the placement sign is a record only."""

import io

import numpy as np
import pytest

pytest.importorskip("torch")

from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)

SEED = 4100


def _blob(**extra):
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(400):
        eng.observe(*stream.next())
        eng.tick()
    with np.load(io.BytesIO(eng.growth_state_bytes()), allow_pickle=False) as z:
        members = {k: z[k] for k in z.files}
    assert int(members["blob_format"]) == 4 and "beta_signed" not in members
    signs, beta = members["place_sign"], members["beta"]
    assert ((signs[:, None] * beta) < 0).any(), "no row off its placement side: T4 is still binding"
    out = io.BytesIO()
    np.savez(out, **members, **extra)
    return out.getvalue()


def test_a_blob_solved_under_the_sign_draw_is_refused_by_name_and_nothing_is_installed():
    blob = _blob(beta_signed=np.array(1, dtype=np.int64))
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    with pytest.raises(ValueError, match="BETA_SIGNED_RETIRED"):
        eng._restore_growth_state(blob)
    assert eng.restore_growth_state(blob) is False
    assert eng._model is None and not eng._placement


def test_an_unsigned_blob_of_the_same_format_still_restores():
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    assert eng.restore_growth_state(_blob()) is True
    assert eng._model is not None and eng._placement


def test_a_signed_blob_on_a_ledger_with_units_closes_growth_and_names_the_cause(tmp_path):
    from test_gap4_step11_resync import _Run

    run = _Run(tmp_path).drive(100)
    with np.load(io.BytesIO(run.eng.growth_state_bytes()), allow_pickle=False) as z:
        members = {k: z[k] for k in z.files}
    out = io.BytesIO()
    np.savez(out, **members, beta_signed=np.array(1, dtype=np.int64))
    fresh = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    fresh.unit_ledger = run.led
    assert fresh.restore_growth_state(out.getvalue()) is False
    assert "BETA_SIGNED_RETIRED" in str(fresh.growth_refused)
