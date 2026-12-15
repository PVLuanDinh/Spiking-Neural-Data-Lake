# reuses: instruments/memory_diagnostic.py::ReferenceReadout (G1B 2.2's online ridge; P2: one mechanism) -- this module adds only the registered rounded argmax, Gate 1's pool-free e1/e2 and the oracle known answers
# reuses: instruments/paired_contrast.py::paired_t (the plain one-sided paired t, P2: one mechanism) -- only the registered SD = 0 rule (0 for a zero mean, +/- infinity by sign) is local, because the helper returns 0.0 there
"""G1C-NEW reference readout, Gate 1 and the pool-free known answers.

PREREG-NEW.md (frozen, sha256 555fe10d...20e8 (v26)) sections 1b, 3 and 5. Pool-free: everything here reads the
CATEGORY sequence of a recording (21 classes: the index of the channel group with the largest spike count,
20 for an all-zero frame), never the pool.

The reference readout IS memory_diagnostic.ReferenceReadout (G1B 2.2's online ridge: a solve every 20th
pair, an unpenalized bias, W's columns fixed at the last solve), FRESH for every recording and arm. The ONE
registered change (PREREG 1b) is RoundedReadout.predict: the argmax over scores rounded to 9 decimals, the
lowest category winning a tie (a prediction before the first solve is a miss, as in the parent).
"""

import math

import numpy as np

from snn_data_lake.instruments import paired_contrast
from snn_data_lake.instruments.memory_diagnostic import ReferenceReadout

CATEGORIES, GROUPS, FRAMES = 21, 20, 100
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


class RoundedReadout(ReferenceReadout):
    """ReferenceReadout with the registered rounded argmax and nothing else changed."""

    def predict(self):
        if self.x is None or self.w is None:
            return None
        return self.classes[argmax_rounded(self.x @ self.w)]


def frame_accuracy(feats, cats) -> float:
    """hits / 99 for a FRESH RoundedReadout over per-frame features: feats[t] (no bias) is what is known after
    frame t and predicts c_{t+1}; the scored predictions are frames 1..99."""
    readout = RoundedReadout()
    hits = 0
    for t, (phi, c) in enumerate(zip(feats, cats)):
        if t >= 1:
            hits += readout.predict() == c
        readout.observe(phi, c)
    return hits / (len(cats) - 1)


def _onehot(c: int) -> np.ndarray:
    v = np.zeros(CATEGORIES)
    v[c] = 1.0
    return v


def _lagged(cats, t: int, lag: int) -> np.ndarray:
    return _onehot(cats[t - lag]) if t - lag >= 0 else np.zeros(CATEGORIES)


def e1_feats(cats) -> np.ndarray:
    """Gate 1's e1: after frame t the feature is onehot_21(c_t) and it predicts c_{t+1}, i.e. the
    registered x = [onehot_21(c_{t-1}), 1] at the scored frame."""
    return np.array([_lagged(cats, t, 0) for t in range(len(cats))])


def e2_feats(cats) -> np.ndarray:
    """Gate 1's e2: [onehot_21(c_t), onehot_21(c_{t-1})] (the c_{t-1} block is zero at t = 0)."""
    return np.array(
        [np.concatenate([_lagged(cats, t, 0), _lagged(cats, t, 1)]) for t in range(len(cats))]
    )


def oracle_feats(cats, lag: int) -> np.ndarray:
    """The oracle: after frame t the feature is onehot_21(c_{t+1-lag}), zero when t + 1 - lag < 0, so it
    predicts c_{t+1} from c_{t+1-lag}: the registered x = [onehot_21(c_{t-lag}), 1] at the scored frame."""
    return np.array([_lagged(cats, t, lag - 1) for t in range(len(cats))])


def paired_t(diffs) -> float:
    """One-sided paired t of the differences; SD = 0 gives 0 for a zero mean and +/- infinity by sign."""
    diffs = np.asarray(diffs, dtype=np.float64)
    mean = float(diffs.mean())
    if float(np.ptp(diffs)) == 0.0:
        return 0.0 if mean == 0.0 else math.copysign(math.inf, mean)
    return paired_contrast.paired_t([float(d) for d in diffs])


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
        diffs.append(frame_accuracy(e2_feats(cats), cats) - frame_accuracy(e1_feats(cats), cats))
    return paired_t(diffs)


def oracle_control_t(lag: int) -> float:
    """The oracle against e1 on the TAG 202 plant at L_plant = lag, over recordings 1..26."""
    diffs = []
    for i in range(1, GATE2_RECORDINGS + 1):
        cats = plant_categories(PLANT_TAG, i, lag)
        diffs.append(
            frame_accuracy(oracle_feats(cats, lag), cats) - frame_accuracy(e1_feats(cats), cats)
        )
    return paired_t(diffs)


def oracle_iid_t(lag: int) -> float:
    """The oracle's reachable red: the same contrast on an iid plant (TAG 242), which must read NOT MET."""
    diffs = []
    for i in range(1, GATE2_RECORDINGS + 1):
        cats = iid_categories(ORACLE_IID_TAG, i)
        diffs.append(
            frame_accuracy(oracle_feats(cats, lag), cats) - frame_accuracy(e1_feats(cats), cats)
        )
    return paired_t(diffs)


def main() -> int:
    """Brain-free self-check on the readout rule (the three known answers are pinned by tests/test_ci_in_readout.py)."""
    assert frame_category(np.zeros(700, dtype=int)) == 20
    assert argmax_rounded([0.5, 0.5 + 1e-12, 0.1]) == 0 and argmax_rounded([0.5, 0.5 + 1e-6]) == 1
    assert paired_t([0.0, 0.0]) == 0.0 and paired_t([0.1, 0.1, 0.1]) == math.inf
    cats = gate1_control_categories(1)
    assert all(cats[t] == (cats[t - 2] + 1) % 20 for t in range(2, FRAMES))
    # the first 20 predictions precede the first solve, then a constant target is always hit
    assert frame_accuracy(np.ones((100, 1)), [3] * 100) == 79 / 99
    print(
        "ci_in_readout: category, rounded argmax, SD = 0 rule, control recurrence and the fresh ridge OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
