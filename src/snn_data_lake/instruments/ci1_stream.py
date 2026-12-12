# distinct-from: instruments/memory_diagnostic.py -- G1(a)'s causal stream recorder/replayer for experiment fixtures; this pins CI1's class-incremental task stream over SHD indices
"""CI1's class-incremental task stream and its in-stream front-end fit (CI1 PREREG v6, frozen sha256 1ee6d48e...d408).

Pure functions over the SHD train-split labels and speakers (the caller loads them; the SHD test split is never used, s2):
- class order (0b item 4, CI-IN's rule): order(seed) = random.Random(crc32(b"s_class_order:<seed>")).sample(range(20), 20);
  task t (1..10) = classes order[2(t-1)], order[2(t-1)+1].
- learner recordings (s2): speakers {0, 1, 2, 3, 7, 8}; dev (the test at every boundary, s3.2): speakers {10, 11};
  validation {6, 9} is never read by CI1 (AGN r1 spent one read there).
- seeds (0b 8b): calibration 741_001-741_004, counted 742_000 + r, reserve 743_000 + r (r < 1,000), all inside the brain's
  [0, 999_999]; `seed_block` refuses anything else.
- the PROJ front end (0b item 1): N (mean, sd) and c fit by ONE pass over task 1's recordings BEFORE task 1's first wake tick,
  then frozen; P is a seeded N(0, 1/64) 64 x 700 draw (r5's projection), so the map is
  EncoderInput.projection(P, mean, sd, c).
"""

import random
import zlib

import numpy as np

TASKS, PER_TASK, CLASSES = 10, 2, 20
LEARN_SPEAKERS, DEV_SPEAKERS, VALIDATION_SPEAKERS = (0, 1, 2, 3, 7, 8), (10, 11), (6, 9)
CALIBRATION = tuple(range(741_001, 741_005))
TASK_CAP, DEV_CAP = (
    100,
    300,
)  # v7 size caps (owner 2026-12-04, option 1): per task, and the fixed dev subset
COUNTED_BASE, RESERVE_BASE, BLOCK = 742_000, 743_000, 1_000
TARGET_NORM = 1.73  # r5.1's map-g operating point
GRADIENT_CLAIM = {
    "fit_front_end": (
        "NOT_A_RULE",
        "one pass of per-channel mean/sd plus a bisection for the map's scale c; fixed preprocessing statistics, "
        "no weight update and no gradient",
    ),
}


def refuse_test_split(path):
    """R-D1 (s2, D-340): the SHD TEST split is spent; any path naming it is refused BEFORE it is opened."""
    import os

    if "test" in os.path.basename(str(path)).lower():
        raise ValueError(f"R-D1: refused to open the spent SHD test split ({path})")
    return path


def class_order(seed):
    return random.Random(zlib.crc32(f"s_class_order:{seed}".encode())).sample(
        range(CLASSES), CLASSES
    )


def task_classes(seed, t):
    if not 1 <= t <= TASKS:
        raise ValueError(f"REFUSED: task {t} outside 1..{TASKS}")
    order = class_order(seed)
    return tuple(order[PER_TASK * (t - 1) : PER_TASK * t])


def seed_block(seed):
    """'calibration', 'counted' or 'reserve'; anything else is REFUSED (0b 8b)."""
    if seed in CALIBRATION:
        return "calibration"
    for name, base in (("counted", COUNTED_BASE), ("reserve", RESERVE_BASE)):
        if base <= seed < base + BLOCK:
            return name
    raise ValueError(f"REFUSED: seed {seed} is in no CI1 block (0b 8b)")


def _sub(name, seed):
    return zlib.crc32(f"{name}:{seed}".encode())


def task_recordings(labels, speakers, seed, t):
    """Task t's learner recordings (its two classes, learner speakers), in a seeded order shared by every arm."""
    labels, speakers = np.asarray(labels), np.asarray(speakers)
    idx = np.where(np.isin(labels, task_classes(seed, t)) & np.isin(speakers, LEARN_SPEAKERS))[0]
    order = np.random.default_rng(_sub(f"s_task_order:{t}", seed)).permutation(idx)
    return _per_class_head(order, labels, TASK_CAP // 2)


def dev_recordings(speakers, labels=None):
    """The dev split; with labels, the fixed seed-independent DEV_CAP subset (DEV_CAP // CLASSES per class)."""
    idx = np.where(np.isin(np.asarray(speakers), DEV_SPEAKERS))[0]
    if labels is None:
        return idx
    order = np.random.default_rng(zlib.crc32(b"ci1_dev_subset")).permutation(idx)
    return np.sort(_per_class_head(order, np.asarray(labels), DEV_CAP // CLASSES))


def _per_class_head(order, labels, k):
    """The first k recordings of each class in `order`, keeping `order` (CI1 PREREG v7's size caps, owner 2026-12-04)."""
    seen, keep = {}, []
    for r in order:
        c = int(labels[r])
        if seen.get(c, 0) < k:
            seen[c] = seen.get(c, 0) + 1
            keep.append(r)
    return np.asarray(keep, dtype=np.asarray(order).dtype)


def projection_matrix(seed):
    return np.random.default_rng(_sub("s_P", seed)).normal(0.0, 1.0 / 8.0, size=(64, 700))


def fit_front_end(frames_of, recordings, P):
    """(mean, sd, c) from ONE pass over `recordings` (task 1's, before its first wake tick): per-channel mean/sd of the raw
    frames, then c with mean ||clip(c * max(P x_n, 0), 0, 1)|| == 1.73 by bisection (r5's solve_c rule; the max-norm c
    with its shortfall if unreachable)."""
    rows = np.concatenate([np.asarray(frames_of(r), np.float64) for r in recordings])
    mean, sd = rows.mean(0), rows.std(0)
    xn = np.where(sd > 0, (rows - mean) / np.where(sd > 0, sd, 1.0), 0.0)
    R = np.maximum(xn @ np.asarray(P).T, 0.0)
    norm = lambda c: float(np.linalg.norm(np.clip(c * R, 0.0, 1.0), axis=1).mean())  # noqa: E731
    ceiling = float(np.sqrt((R > 0).sum(axis=1)).mean())
    if ceiling < TARGET_NORM:
        return mean, sd, 1e9, ceiling
    lo, hi = 0.0, 1.0
    while norm(hi) < TARGET_NORM:
        hi *= 2.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if norm(mid) < TARGET_NORM else (lo, mid)
    return mean, sd, 0.5 * (lo + hi), TARGET_NORM


def main() -> int:
    """Self-check on synthetic labels (no SHD read)."""
    seed = CALIBRATION[0]
    seen = [c for t in range(1, TASKS + 1) for c in task_classes(seed, t)]
    assert sorted(seen) == list(range(CLASSES)) and len(set(seen)) == CLASSES
    assert task_classes(seed, 1) == tuple(class_order(seed)[:2])
    assert seed_block(742_999) == "counted" and seed_block(743_000) == "reserve"
    for bad in (741_000, 744_000, 4_100_001):
        try:
            seed_block(bad)
            raise AssertionError(f"seed {bad} accepted")
        except ValueError:
            pass
    rng = np.random.default_rng(0)
    labels, speakers = rng.integers(0, 20, 600), rng.choice([0, 1, 6, 9, 10, 11], 600)
    rec = task_recordings(labels, speakers, seed, 1)
    assert set(labels[rec]) <= set(task_classes(seed, 1)) and not set(speakers[rec]) & {
        6,
        9,
        10,
        11,
    }
    assert np.array_equal(rec, task_recordings(labels, speakers, seed, 1))
    print(
        "ci1_stream: 10 disjoint tasks cover 20 classes, seed blocks refuse outside, learner-only recordings OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
