"""G1C-NEW real-pool arms, POOL-IR and ENCODER-IR (PREREG-NEW v26, frozen sha256
555fe10d...20e8, sections 0a, 4, 6).

Synthetic drive only, from a test-only TAG (9001): no CI-IN recording, no registered red TAG
(202/212/222/232/242, their re-runs, 303/313/1313) and no section-8 position is read here, so no
test draw counts as a datum or a red draw.
"""

import numpy as np
import pytest

from snn_data_lake.instruments import g1c_real_pool as rp
from snn_data_lake.instruments.pool_ir import FRAMES
from snn_data_lake.sensorimotor.eprop_shd import EncoderInput, EpropAudioEncoder, EpropAudioNet


def _u(i=1):
    rng = np.random.default_rng(np.random.SeedSequence([9001, i, 1]))
    return np.clip(rng.random((rp.RECORDING_FRAMES, rp.N_IN)) - 0.6, 0.0, 1.0)


def _frames(i=1, n=12):
    rng = np.random.default_rng(np.random.SeedSequence([9001, i, 2]))
    return (rng.random((n, 700)) < 0.05).astype(float)


def _encoder():
    enc = EpropAudioEncoder(EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=11))
    return EncoderInput(enc, np.zeros(700), np.ones(700), 0.5)


def test_the_arms_are_one_network_in_two_forms():
    c, s = rp.make_arm("carried"), rp.make_arm("settled")
    assert np.array_equal(c.w_in, s.w_in)
    assert all(
        np.array_equal(a, b) for a, b in zip(c.params().values(), s.params().values(), strict=True)
    )
    assert (c.form, s.form, c.window, s.window) == ("carried", "settled", 0, 0)


def test_an_off_pin_pool_is_refused():
    pool = rp.make_arm("carried")
    pool.t_in = 8
    with pytest.raises(ValueError, match="REFUSED"):
        rp._pinned(pool)


def test_red_i_identical_arms_refuse_at_window_256():
    u = _u()
    carried = rp.arm_features(u, "carried")
    assert np.array_equal(carried, rp.arm_features(u, "settled", window=256))
    with pytest.raises(ValueError, match="REFUSED"):
        rp.refuse_identical_arms(carried, rp.arm_features(u, "settled", window=256))
    assert rp.refuse_identical_arms(carried, rp.arm_features(u, "settled"))


def test_red_ii_every_settled_row_is_the_independent_derivation():
    u = _u()
    settled = rp.arm_features(u, "settled")
    for i in (0, 1, 37, 99):
        assert np.array_equal(settled[i], rp.settled_row_independent(u, i))


def test_red_ii_catches_a_settled_that_keeps_history():
    u = _u()
    carried = rp.arm_features(u, "carried")  # the mutant: no reset before each percept
    assert any(
        not np.array_equal(carried[i], rp.settled_row_independent(u, i)) for i in range(1, 100)
    )


@pytest.mark.parametrize("driven", [False, True])
@pytest.mark.parametrize("warmed", [False, True])
def test_the_no_impulse_twin_reads_zero_in_all_four_readings(driven, warmed):
    u = _u()
    warm = rp.warm_sequence(_u(2), _u(3)) if warmed else None
    d, v = rp.impulse_pair(
        u, rp.impulse_frame(u), driven=driven, warm=warm, impulse=np.zeros(rp.N_IN)
    )
    assert float(d.max()) == 0.0 and max(v) == 0


def test_an_impulse_shows_at_lag_zero_and_the_pair_is_deterministic():
    u = _u()
    k = rp.impulse_frame(u)
    a, _ = rp.impulse_pair(u, k, driven=True)
    b, _ = rp.impulse_pair(u, k, driven=True)
    assert np.array_equal(a, b) and a.shape == (FRAMES + 1,) and a[0] > 0


def test_leak_only_zero_drive_has_no_trace_after_the_impulse_frame():
    u = _u()
    d, _ = rp.impulse_pair(u, rp.impulse_frame(u), driven=False, form="norec")
    assert d[0] > 0 and float(d[1:].max()) == 0.0


def test_the_warmed_start_carries_state_the_zero_start_does_not():
    u = _u()
    k = rp.impulse_frame(u)
    zero, _ = rp.impulse_pair(u, k, driven=True)
    warm, _ = rp.impulse_pair(u, k, driven=True, warm=rp.warm_sequence(_u(2), _u(3)))
    assert not np.array_equal(zero, warm)


def test_impulse_frame_is_the_first_nonzero_drive():
    u = np.zeros((100, rp.N_IN))
    assert rp.impulse_frame(u) is None
    u[7, 3] = 0.1
    u[9, 0] = 1.0
    assert rp.impulse_frame(u) == 7


def test_the_warm_up_is_33_then_100_frames():
    w = rp.warm_sequence(_u(2), _u(3))
    assert w.shape == (133, rp.N_IN)
    assert np.array_equal(w[:33], _u(2)[-33:]) and np.array_equal(w[33:], _u(3))
    with pytest.raises(ValueError, match="REFUSED"):
        rp.warm_sequence(_u(2)[:10], _u(3))


def test_reading_applies_the_trace_rule():
    d = np.zeros(FRAMES + 1)
    d[1:4] = 0.05
    assert rp.reading([d] * 16 + [np.zeros(FRAMES + 1)] * 4) == {
        "lags": [1, 2, 3],
        "l_ir": 3,
        "spread": {1: 16, 2: 16, 3: 16},
    }
    assert rp.reading([d] * 15 + [np.zeros(FRAMES + 1)] * 5)["lags"] == []


def test_drive_sequence_resets_the_encoder_per_recording():
    enc, f = _encoder(), _frames()
    a = rp.drive_sequence(enc, f)
    b = rp.drive_sequence(enc, f)
    assert np.array_equal(a, b) and a.shape == (12, 64)


def test_encoder_ir_twin_is_zero_and_a_frame_shows():
    enc, f = _encoder(), _frames()
    f = f.copy()
    f[0] = 1.0  # a strong frame so the encoder answers
    d = rp.encoder_ir(enc, f, 0)
    assert d.shape == (FRAMES + 1,) and d[0] > 0
    twin = f.copy()
    twin[0] = enc.mean  # the normalised-zero input in both copies
    assert float(rp.encoder_ir(enc, twin, 0).max()) == 0.0


# ---- section 5's synthetic recordings and D (mechanics only; test-only TAG 9004) ----------------
def test_synthetic_recordings_follow_the_registered_draw_order():
    from snn_data_lake.instruments import ci_in_readout as cr

    for i in (1, 2):
        cats, frames = rp.synthetic_recording(9004, i, 3)
        assert cats == cr.plant_categories(9004, i, 3)  # categories drawn first, same stream
        cats, frames = rp.synthetic_recording(9004, i)
        assert cats == cr.iid_categories(9004, i)
        assert [
            cr.frame_category(f) for f in frames
        ] == cats  # the category recomputes from the frame
        assert frames.shape == (100, 700) and set(frames.sum(axis=1)) == {20.0}


def test_the_planted_look_ahead_shift_gives_row_t_the_target_frame():
    u = _u()
    feats = rp.arm_features(u, "carried")
    shifted = np.vstack([feats[1:], feats[-1:]])
    assert np.array_equal(shifted[5], feats[6])  # the row read at frame 6 is the row after frame 6


def test_shuffle_perm_is_the_registered_three_element_key():
    want = np.random.default_rng(np.random.SeedSequence([303, 17, 2])).permutation(100)
    assert np.array_equal(rp.shuffle_perm(17, 2), want)
    assert not np.array_equal(rp.shuffle_perm(17, 2), rp.shuffle_perm(17, 3))


def test_readable_drive_is_one_block_per_category_at_any_width():
    for n_in in (64, 700):
        u = rp.readable_drive(list(range(21)), n_in)
        assert u.shape == (21, n_in) and set(np.unique(u)) == {0.0, 1.0}
        assert (u.sum(axis=0) == 1).all()  # blocks are disjoint and cover every element
        assert len({tuple(r) for r in u}) == 21 and (u.sum(axis=1) >= n_in // 21).all()
    with pytest.raises(ValueError, match="REFUSED"):
        rp.readable_drive([0], 20)

