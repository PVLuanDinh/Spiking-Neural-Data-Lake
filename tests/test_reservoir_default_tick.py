"""D14 (README deciding path step 1): the brain's default wake tick drives the liquid reservoir.

Exact counts, each against a control on the same brain: every wake percept is one reservoir percept;
sleep ticks and reflex ticks (unit None) drive nothing; a bad percept is counted, never silent, and
leaves the pool's whole continuation state untouched.
"""

import numpy as np
import pytest

from snn_data_lake.substrate.home import throwaway_home


@pytest.fixture(scope="module")
def brain():
    with throwaway_home():
        from snn_data_lake.engine.brain import make_brain

        b = make_brain(seed=0, persist=False)
        yield b
        b.close()


def _force(b, phase, n):
    out = []
    for _ in range(n):
        b.clock.phase = phase
        out.append(b.tick())
    return out


def test_every_wake_percept_ticks_the_reservoir_once(brain):
    seen = []
    orig = brain.brain.tick

    def spy(*a, **k):
        res = orig(*a, **k)
        if res.get("unit") is not None:
            seen.append(np.asarray(res["percept"], float).copy())
        return res

    brain.brain.tick = spy
    try:
        modes = _force(brain, 0.25, 12)
    finally:
        brain.brain.tick = orig
    st = brain.state()
    assert modes.count("awake") == 12 and len(seen) == 12
    assert st["reservoir_ticks"] == 12 and st["reservoir_refusals"] == 0
    assert brain.reservoir.count == 12
    # the pool saw exactly those percepts: a fresh pool fed the recorded stream lands on its state
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import make_pool

    twin = make_pool("lsm", PD_POOL_CONFIG, 0, "carried", window=0)
    for x in seen:
        twin.percept(x)
    assert twin.fingerprint() == st["reservoir_fingerprint"]


def test_sleep_and_reflex_ticks_do_not_drive_it(brain):
    before = brain.state()
    modes = _force(brain, 0.75, 6)
    assert modes.count("asleep") == 6
    orig = brain.brain.tick

    def reflex(*a, **k):  # the reflex path returns unit None: a stop is not a percept
        res = dict(orig(*a, **k))
        res.update(unit=None, reflex=True)
        return res

    brain.brain.tick = reflex
    try:
        assert _force(brain, 0.25, 3).count("awake") == 3
    finally:
        brain.brain.tick = orig
    after = brain.state()
    assert after["reservoir_ticks"] == before["reservoir_ticks"]
    assert after["reservoir_fingerprint"] == before["reservoir_fingerprint"]


@pytest.mark.parametrize("bad", [np.full(64, np.nan), np.ones(9)])
def test_a_bad_percept_is_counted_and_changes_nothing(brain, bad):
    before = brain.state()
    brain._drive_reservoir(bad)
    after = brain.state()
    assert after["reservoir_refusals"] == before["reservoir_refusals"] + 1
    assert after["reservoir_ticks"] == before["reservoir_ticks"]
    assert after["reservoir_fingerprint"] == before["reservoir_fingerprint"]
