# distinct-from: instruments/pool_selection.py -- G1(b)'s decoder (its own fixed tables and rows); this is the G1C-NEW CI-IN reference ridge, restated from G1B 2.2 with the rounded argmax, plus Gate 1's pool-free e1/e2 and the oracle known answers
# distinct-from: instruments/paired_contrast.py -- a seed-paired t with an exact sign-flip FPR; this is the plain one-sided paired t with the registered t_crit and the SD = 0 rule
"""G1C-NEW reference readout, Gate 1 and the pool-free known answers.

PREREG-NEW.md (frozen, sha256 aa03d0f7...8663) sections 1b, 3 and 5. Pool-free: everything here reads the
CATEGORY sequence of a recording (21 classes: the index of the channel group with the largest spike count,
20 for an all-zero frame), never the pool.

The reference readout is an online ridge, FRESH for every recording and arm: at t >= 1 it predicts c_t from
x = [features_{t-1}, 1] as the argmax over the scores rounded to 9 decimals (the lowest category wins a tie),
over the categories seen at the last refit (a prediction before the first refit is a miss); after predicting
it adds the pair (XtX += outer(x, x), Xty[c_t] += x) in float64 and refits after every 20th pair,
W = solve(XtX + P, [Xty[k] for k in the sorted seen categories]), P = 1.0 I with 0 at the bias.
"""

import math

import numpy as np

CATEGORIES, GROUPS, FRAMES = 21, 20, 100
REFIT_EVERY = 20
T_CRIT = {12: 1.7823, 25: 1.7081}  # one-sided alpha .05, Gate 1's n = 13 and the plant's n = 26
GATE1_RECORDINGS, GATE2_RECORDINGS = 13, 26
GATE1_CONTROL_TAG, PLANT_TAG, ORACLE_IID_TAG = 101, 202, 242


def frame_category(frame) -> int:
    """The index of the channel group with the most spikes (20 consecutive groups of C // 20 channels, the
    remainder to the last group; the lowest index on a tie); an all-zero frame is category 20."""
    frame = np.asarray(frame)
    size = len(frame) // GROUPS
    counts = [int(frame[k * size : (k + 1) * size].sum()) for k in range(GROUPS - 1)]
    counts.append(int(frame[(GROUPS - 1) * size :].sum()))
    return 20 if max(counts) == 0 else int(np.argmax(counts))


def argmax_rounded(scores) -> int:
    """argmax over np.round(scores, 9); the first maximum, i.e. the lowest category, wins a tie."""
    return int(np.argmax(np.round(np.asarray(scores, dtype=np.float64), 9)))


def prequential_accuracy(x, targets) -> float:
    """hits / len(targets) for the fresh online ridge over rows x (one per scored frame) and targets."""
    x = np.asarray(x, dtype=np.float64)
    d = x.shape[1]
    xtx = np.zeros((d, d))
    xty: dict[int, np.ndarray] = {}
    penalty = np.eye(d)
    penalty[-1, -1] = 0.0
    weights, seen, hits = None, [], 0
    for n, (row, target) in enumerate(zip(x, targets), start=1):
        if weights is not None:
            hits += seen[argmax_rounded(row @ weights)] == target
        xtx += np.outer(row, row)
        xty.setdefault(int(target), np.zeros(d))
        xty[int(target)] += row
        if n % REFIT_EVERY == 0:
            seen = sorted(xty)
            weights = np.linalg.solve(xtx + penalty, np.stack([xty[k] for k in seen], axis=1))
    return hits / len(targets)


def _onehot(c: int) -> np.ndarray:
    v = np.zeros(CATEGORIES)
    v[c] = 1.0
    return v


def _lagged(cats, t: int, lag: int) -> np.ndarray:
    return _onehot(cats[t - lag]) if t - lag >= 0 else np.zeros(CATEGORIES)


def e1_rows(cats) -> np.ndarray:
    """Gate 1's e1: x = [onehot_21(c_{t-1}), 1] for t = 1..99."""
    return np.array([np.append(_lagged(cats, t, 1), 1.0) for t in range(1, len(cats))])


def e2_rows(cats) -> np.ndarray:
    """Gate 1's e2: x = [onehot_21(c_{t-1}), onehot_21(c_{t-2}), 1] (the c_{t-2} block is zero at t = 1)."""
    return np.array(
        [
            np.concatenate([_lagged(cats, t, 1), _lagged(cats, t, 2), [1.0]])
            for t in range(1, len(cats))
        ]
    )


def oracle_rows(cats, lag: int) -> np.ndarray:
    """The oracle: x = [onehot_21(c_{t-lag}), 1], zero for t < lag as in e2."""
    return np.array([np.append(_lagged(cats, t, lag), 1.0) for t in range(1, len(cats))])


def accuracy(rows, cats) -> float:
    return prequential_accuracy(rows, list(cats[1:]))


def paired_t(diffs) -> float:
    """One-sided paired t of the differences; SD = 0 gives 0 for a zero mean and +/- infinity by sign."""
    diffs = np.asarray(diffs, dtype=np.float64)
    mean = float(diffs.mean())
    if float(np.ptp(diffs)) == 0.0:
        return 0.0 if mean == 0.0 else math.copysign(math.inf, mean)
    return mean / (float(diffs.std(ddof=1)) / math.sqrt(len(diffs)))


def t_met(t: float, n_minus_one: int) -> bool:
    return t > T_CRIT[n_minus_one]


def _rng(tag: int, i: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence([tag, i]))


def iid_categories(tag: int, i: int) -> list[int]:
    """100 categories iid uniform over 0..19 (the dependency-removed plant and the oracle's iid reading)."""
    return [int(c) for c in _rng(tag, i).integers(0, 20, size=FRAMES)]


def plant_categories(tag: int, i: int, lag: int) -> list[int]:
    """The first `lag` categories uniform over 0..19, then c_t = (c_{t-lag} + 1) mod 20."""
    cats = [int(c) for c in _rng(tag, i).integers(0, 20, size=lag)]
    for t in range(lag, FRAMES):
        cats.append((cats[t - lag] + 1) % 20)
    return cats


def gate1_control_categories(i: int) -> list[int]:
    """Gate 1's positive control: c_0, c_1 uniform and c_t = (c_{t-2} + 1) mod 20 for t >= 2."""
    return plant_categories(GATE1_CONTROL_TAG, i, 2)


def gate1_control_t() -> float:
    """Gate 1's positive control: paired t of accuracy(e2) - accuracy(e1) over synthetic recordings 1..13."""
    diffs = []
    for i in range(1, GATE1_RECORDINGS + 1):
        cats = gate1_control_categories(i)
        diffs.append(accuracy(e2_rows(cats), cats) - accuracy(e1_rows(cats), cats))
    return paired_t(diffs)


def oracle_control_t(lag: int) -> float:
    """The oracle against e1 on the TAG 202 plant at L_plant = lag, over recordings 1..26."""
    diffs = []
    for i in range(1, GATE2_RECORDINGS + 1):
        cats = plant_categories(PLANT_TAG, i, lag)
        diffs.append(accuracy(oracle_rows(cats, lag), cats) - accuracy(e1_rows(cats), cats))
    return paired_t(diffs)


def oracle_iid_t(lag: int) -> float:
    """The oracle's reachable red: the same contrast on an iid plant (TAG 242), which must read NOT MET."""
    diffs = []
    for i in range(1, GATE2_RECORDINGS + 1):
        cats = iid_categories(ORACLE_IID_TAG, i)
        diffs.append(accuracy(oracle_rows(cats, lag), cats) - accuracy(e1_rows(cats), cats))
    return paired_t(diffs)


def main() -> int:
    """Brain-free self-check on the readout rule (the three known answers are pinned by tests/test_ci_in_readout.py)."""
    assert frame_category(np.zeros(700, dtype=int)) == 20
    assert argmax_rounded([0.5, 0.5 + 1e-12, 0.1]) == 0 and argmax_rounded([0.5, 0.5 + 1e-6]) == 1
    assert paired_t([0.0, 0.0]) == 0.0 and paired_t([0.1, 0.1, 0.1]) == math.inf
    cats = gate1_control_categories(1)
    assert all(cats[t] == (cats[t - 2] + 1) % 20 for t in range(2, FRAMES))
    ones = np.ones((99, 2))
    assert (
        prequential_accuracy(ones, [3] * 99) == 79 / 99
    )  # the first 20 predictions precede the first refit
    print(
        "ci_in_readout: category, rounded argmax, SD = 0 rule, control recurrence and the fresh ridge OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
