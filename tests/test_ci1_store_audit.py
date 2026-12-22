"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) s3.8: the runtime store-audit census on a ticking
CI1 brain finds its known positives, lists no store without a row, and has no OWED row left (the
nine found rows carry the builder's proposed dispositions, acked in the CI1 A-section J1). Seed
741_001, synthetic frames."""

import os
import random

import numpy as np

from snn_data_lake.instruments import ci1_arms as ca
from snn_data_lake.instruments import ci1_store_audit as sa


def test_the_census_on_a_ticking_ci1_brain(tmp_path, monkeypatch):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    P = np.random.default_rng(1).normal(0.0, 1.0 / 8.0, size=(64, 700))
    pmap = EncoderInput.projection(P, np.zeros(700), np.ones(700), 0.5)
    rng = random.Random(0)
    b = make_brain(
        seed=741_001,
        **ca.brain_kwargs(
            "E_SCOPED",
            1,
            input_map=pmap,
            percept_source=lambda: [float(rng.randint(0, 2)) for _ in range(700)],
        ),
    )
    try:
        b.break_chain()
        b.set_class_target(3)
        for _ in range(60):
            b.tick()
        g = np.random.default_rng(5)
        for _round in range(2):  # the gate is consulted from the SECOND fit on (a model exists)
            for i in range(40):
                b.neuro.observe(list(g.poisson(0.5, 700).astype(float)), 3 + i % 2)
            b.neuro._refit()
        out = sa.audit(b, after_refit=True)
        assert out["missing_positives"] == [], out
        assert out["unlisted"] == [], out
        assert out["owed"] == [], (
            out
        )  # the nine 2026-12-04 rows now carry proposed dispositions (A-section J1)
    finally:
        b.close()


# ---- compose 2026-12-10 (A+B): the two stores the census found on the composed head ------------


def _scoped_engine(tmp_path, name="ledger.bin"):
    from snn_data_lake.growth.growth_loop import Ledger
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    eng = NeurogenesisSelfImprove(
        refit_every=5, seed=750_070, device="cpu", task_scope=1, prune=False, scoped_refit=True
    )
    eng.unit_ledger = Ledger(str(tmp_path / name), None)
    return eng


def _grown(tmp_path):
    eng = _scoped_engine(tmp_path)
    rng = random.Random(750_070)
    for _refit in range(3):  # three refits over six classes grow several units (16 measured)
        for _ in range(150):
            c = rng.choice(range(6))
            eng.observe([float(c == k) + 0.3 * rng.random() for k in range(8)], c)
        eng._refit()
    assert len(eng._unit_ids) > 1 and eng.refit_records
    return eng


def _with_ids(blob, ids):
    import io

    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    arrays["unit_ids"] = np.array(ids, dtype=np.int64)
    buf = io.BytesIO()
    np.savez(buf, **arrays)
    return buf.getvalue()


def test_unit_ids_persist_restore_and_a_duplicate_is_refused(tmp_path):
    eng = _grown(tmp_path)
    blob = eng.growth_state_bytes()
    again = _scoped_engine(tmp_path)
    assert again.restore_growth_state(blob) is True
    assert again._unit_ids == eng._unit_ids  # the rebuild after a restart equals the live value
    # red (guard 2, the key-unique check): a blob naming one unit id on two rows is refused by name
    ids = list(eng._unit_ids)
    bad = _scoped_engine(tmp_path)
    assert bad.restore_growth_state(_with_ids(blob, [ids[0]] + ids[:-1])) is False
    assert "a unit id appears on two active rows" in (bad.growth_refused or "")


def test_refit_records_are_ephemeral_and_restore_never_reads_them(tmp_path):
    eng = _grown(tmp_path)
    blob = eng.growth_state_bytes()

    class _Untouchable(list):
        def _boom(self, *a, **k):
            raise AssertionError("restore read refit_records")

        __iter__ = __len__ = __getitem__ = __contains__ = __bool__ = _boom

    again = _scoped_engine(tmp_path)
    again.refit_records = _Untouchable()
    assert again.restore_growth_state(blob) is True  # replay never reads it
    fresh = _scoped_engine(tmp_path)
    assert fresh.restore_growth_state(blob) is True
    assert list.__len__(fresh.refit_records) == 0  # never persisted: a restart starts it empty
