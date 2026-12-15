"""Red for the 2026-12-11 ruling ("Readout that forgets by design is not acceptable"; reviewers A+B:
the incumbent DELTA refit's buffer_cap window forgets by design). Teach classes 0 and 1, then
more than buffer_cap pairs of classes 2 and 3, then refit: the answers for 0 and 1 must hold. On
today's code the refit re-solves beta from the last buffer_cap pairs only, so this red is
expected to FAIL (strict xfail) until the non-forgetting refit lands. The control (same stream,
buffer larger than the stream) shows the window, not interference, is the cause."""

import random

import pytest
import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

WIDTH, CAP = 32, 60


def _pattern(k, rng):
    v = [0.0] * WIDTH
    for j in range(8):
        v[(k * 8 + j) % WIDTH] = 1.0
    return [x + rng.uniform(-0.1, 0.1) for x in v]


def _teach(engine, classes, n, rng, prev=None):
    """Each pair is (pattern of class k, k): observe's next category labels the previous percept."""
    for _ in range(n):
        k = rng.choice(classes)
        engine.observe(_pattern(k, rng), k if prev is None else prev)
        prev = k
    return prev


def _accuracy(engine, k, rng, n=40):
    m = engine._model
    hits = 0
    for _ in range(n):
        rates = m._rates(torch.tensor([_pattern(k, rng)]), m.W, m.b)
        hits += int(m.decide(rates)[0]) == k
    return hits / n


def _run(buffer_cap):
    rng = random.Random(1)
    engine = NeurogenesisSelfImprove(refit_every=1, buffer_cap=buffer_cap, device="cpu", seed=3)
    prev = _teach(engine, [0, 1], 50, rng)
    engine.tick()
    before = (_accuracy(engine, 0, rng), _accuracy(engine, 1, rng))
    _teach(engine, [2, 3], CAP + 20, rng, prev)
    engine.tick()
    after = (_accuracy(engine, 0, rng), _accuracy(engine, 1, rng))
    return before, after


@pytest.mark.xfail(
    strict=True,
    reason="2026-12-11 ruling: the incumbent DELTA refit's buffer_cap window forgets by design; "
    "flips when the non-forgetting refit lands "
    "(measured 2026-12-11: capped after (0.0, 0.0), full history (1.0, 0.8))",
)
def test_refit_past_buffer_cap_matches_full_history():
    before, after = _run(CAP)
    _, full = _run(10**6)  # the same stream, nothing dropped: the full-history refit
    assert before == (1.0, 1.0), before  # the setup taught 0 and 1
    assert all(a >= f - 0.1 for a, f in zip(after, full, strict=True)), (after, full)


def test_control_buffer_larger_than_stream_keeps_old_classes():
    before, after = _run(10**6)
    assert before == (1.0, 1.0), before
    assert min(after) >= 0.75, after  # chance is 0.25 over four classes
