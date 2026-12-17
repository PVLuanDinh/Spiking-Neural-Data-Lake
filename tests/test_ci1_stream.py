"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408): the class-incremental task stream and the
in-stream front-end fit (instruments/ci1_stream.py). Synthetic labels and frames only."""

import random
import zlib

import numpy as np
import pytest

from snn_data_lake.instruments import ci1_stream as cs


def test_class_order_is_ci_in_rule_and_tasks_partition_the_20_classes():
    for seed in (741_001, 742_123, 743_999):
        want = random.Random(zlib.crc32(f"s_class_order:{seed}".encode())).sample(range(20), 20)
        assert cs.class_order(seed) == want
        tasks = [cs.task_classes(seed, t) for t in range(1, 11)]
        assert [c for t in tasks for c in t] == want
    with pytest.raises(ValueError, match="REFUSED"):
        cs.task_classes(741_001, 11)


def test_seed_blocks_are_inside_the_brain_cap_and_refuse_everything_else():
    assert [cs.seed_block(s) for s in (741_001, 741_004, 742_000, 742_999, 743_000, 743_999)] == [
        "calibration",
        "calibration",
        "counted",
        "counted",
        "reserve",
        "reserve",
    ]
    for bad in (741_000, 741_005, 744_000, 4_100_001, 4_200_000):
        with pytest.raises(ValueError, match="REFUSED"):
            cs.seed_block(bad)
    assert max(cs.CALIBRATION) < 1_000_000 and cs.RESERVE_BASE + cs.BLOCK <= 1_000_000


def test_task_recordings_are_learner_speakers_only_and_shared_across_arms():
    rng = np.random.default_rng(1)
    labels, speakers = rng.integers(0, 20, 2000), rng.choice([0, 1, 2, 3, 6, 7, 8, 9, 10, 11], 2000)
    for t in (1, 5, 10):
        rec = cs.task_recordings(labels, speakers, 742_000, t)
        assert set(labels[rec]) <= set(cs.task_classes(742_000, t))
        assert set(speakers[rec]) <= set(cs.LEARN_SPEAKERS) and len(rec) > 0
        assert np.array_equal(rec, cs.task_recordings(labels, speakers, 742_000, t))
    assert set(speakers[cs.dev_recordings(speakers)]) == {10, 11}


def test_front_end_fit_reaches_the_operating_norm_and_reads_only_the_given_recordings():
    frames = {
        r: np.random.default_rng(r).poisson(0.3, size=(100, 700)).astype(float) for r in range(6)
    }
    P = cs.projection_matrix(741_001)
    mean, sd, c, reached = cs.fit_front_end(frames.__getitem__, [0, 1, 2], P)
    assert reached == cs.TARGET_NORM and 0 < c < 1e9
    rows = np.concatenate([frames[r] for r in (0, 1, 2)])
    assert np.allclose(mean, rows.mean(0)) and np.allclose(sd, rows.std(0))
    other = cs.fit_front_end(frames.__getitem__, [3, 4, 5], P)
    assert not np.allclose(other[0], mean)  # planted: a different recording set changes N
    assert np.array_equal(P, cs.projection_matrix(741_001)) and P.shape == (64, 700)


def test_v7_caps_are_class_balanced_and_the_dev_subset_is_fixed():
    rng = np.random.default_rng(2)
    labels, speakers = rng.integers(0, 20, 8000), rng.choice([0, 1, 2, 3, 6, 7, 8, 9, 10, 11], 8000)
    rec = cs.task_recordings(labels, speakers, 742_000, 3)
    a, b = cs.task_classes(742_000, 3)
    assert len(rec) == cs.TASK_CAP
    assert (labels[rec] == a).sum() == (labels[rec] == b).sum() == cs.TASK_CAP // 2
    dev = cs.dev_recordings(speakers, labels)
    assert len(dev) == cs.DEV_CAP and set(speakers[dev]) <= {10, 11}
    assert np.bincount(labels[dev], minlength=20).tolist() == [cs.DEV_CAP // 20] * 20
    assert np.array_equal(dev, cs.dev_recordings(speakers, labels))  # seed-independent
    assert len(cs.dev_recordings(speakers)) > cs.DEV_CAP  # uncapped form unchanged
