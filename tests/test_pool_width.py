"""PREREG-RIW r1 s7: pool input width and size are construction parameters, default unchanged."""

import zlib

import numpy as np
import pytest

from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.reservoir import recurrent_pool as rp


def _crc(a):
    return zlib.crc32(np.ascontiguousarray(a).tobytes())


# crc32 literals measured on the PARENT sha a7b52b6e (numpy 2.5.1), not on this code.
PARENT = {"w_in": 2302516884, "w_in_300": 986937014, "pre": 3078456851, "w": 999186026}
PARENT_PHI = 745505359  # 20 percepts of default_rng(11).random(64) through make_pool(seed 5)


def test_defaults_match_crcs_taken_on_the_parent_sha():
    assert _crc(rp.w_in(5)) == PARENT["w_in"]
    assert _crc(rp.w_in(5, 300)) == PARENT["w_in_300"]
    for pool in (
        rp.make_pool("lsm", PD_POOL_CONFIG, 5, "carried", window=0),
        rp.make_pool("lsm", PD_POOL_CONFIG, 5, "carried", window=0, n=rp.N, n_in=rp.N_IN),
    ):
        assert _crc(pool.w_in) == PARENT["w_in"]
        assert (_crc(pool.pre), _crc(pool.w)) == (PARENT["pre"], PARENT["w"])
        rng = np.random.default_rng(11)
        phis = [np.asarray(pool.percept(rng.random(64))) for _ in range(20)]
        assert _crc(np.stack(phis)) == PARENT_PHI


def test_fixed_fan_in_rows_and_prefix_stability():
    w = rp.w_in(7, 40, n_in=700, k_in=64)
    assert w.shape == (40, 700)
    assert all(np.count_nonzero(row) == 64 for row in w)
    assert np.array_equal(rp.w_in(7, 20, n_in=700, k_in=64), w[:20])  # born rows kept
    dense = rp.w_in(7, 40, n_in=700)  # kept entries are the dense draw's own values
    assert np.array_equal(w[w != 0], dense[w != 0])
    assert len({tuple(np.flatnonzero(r)) for r in w}) > 1  # columns differ per row


def test_a_wide_join_row_is_refused_before_any_write():
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, 9, "carried", window=0, n=64, n_in=700, k_in=64)
    before = (pool.n, pool.pre.copy(), pool.w.copy())
    with pytest.raises(ValueError, match="encoder row is not 700"):  # 64 wide, 700-wide pool
        pool.join(1, 3, encoder_row=[0.1] * 64)
    assert pool.n == before[0] and np.array_equal(pool.pre, before[1])


def test_wide_pool_runs_and_refuses_other_widths():
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, 9, "carried", window=0, n=512, n_in=700, k_in=64)
    assert pool.w_in.shape == (512, 700) and pool.n == 512
    phi = np.asarray(pool.percept(np.full(700, 0.05)))
    assert phi.shape[0] == 512 and np.all(np.isfinite(phi))
    with pytest.raises(ValueError):
        pool.percept(np.zeros(64))
    pool.replace_encoder(rp.w_in(1, 512, n_in=700))  # its own width is accepted
    with pytest.raises(ValueError):
        pool.replace_encoder(rp.w_in(1, 512))  # 64 wide is not this pool's width


def test_k_in_refusals():
    with pytest.raises(ValueError):
        rp.w_in(0, 4, n_in=10, k_in=11)
    with pytest.raises(ValueError):
        rp.w_in(0, 4, n_in=10, k_in=0)


def test_kept_column_drive_is_bit_identical_to_the_dense_drive():
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, 4, "carried", window=0, n=300, n_in=700, k_in=64)
    assert pool._drive(np.zeros(700)) is not None and pool._kept[1] is not None  # sparse path taken
    rng = np.random.default_rng(2)
    for _ in range(5):
        x = rng.random(700) - 0.3
        assert pool._drive(x).tobytes() == rp.drive(pool.w_in, x).tobytes()
    dense = rp.make_pool("lsm", PD_POOL_CONFIG, 4, "carried", window=0)
    dense._drive(np.zeros(64))
    assert dense._kept[1] is None  # the default pool keeps the dense drive


def test_brain_reservoir_shape_binds_and_refuses_another_shape():
    from snn_data_lake.engine import brain as B

    default = B.make_reservoir(0)
    assert "shape" not in B._reservoir_binding(default, 0)  # today's record schema is unchanged
    assert B.make_reservoir(0, [rp.N, rp.N_IN, None]).w_in.tobytes() == default.w_in.tobytes()
    wide = B.make_reservoir(0, [300, 700, 64])
    assert wide.w_in.shape == (300, 700) and B._reservoir_binding(wide, 0)["shape"] == [
        300,
        700,
        64,
    ]
    wide.percept(np.full(700, 0.05))
    rec = B.reservoir_carrier(wide, 0, 1)
    pool, ticks = B.restore_reservoir(rec, 0, [300, 700, 64])
    assert ticks == 1 and pool.fingerprint() == wide.fingerprint()
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, 0)  # a default brain never adopts a widened pool
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(B.reservoir_carrier(default, 0, 0), 0, [300, 700, 64])
    with pytest.raises(ValueError, match="REFUSED"):
        B.make_reservoir(0, [300, 700, 701])
