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


@pytest.fixture
def fresh_brain():
    """Its own brain: the shared module brain's counts depend on which tests ran before (the PC's
    selected battery ran the bad-percept cases first, 2026-12-14: refusals 5, not 0)."""
    with throwaway_home():
        from snn_data_lake.engine.brain import make_brain

        b = make_brain(seed=0, persist=False)
        yield b
        b.close()


def test_every_wake_percept_ticks_the_reservoir_once(fresh_brain):
    brain = fresh_brain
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

    # recording seed 1_000_003 + brain seed 0, written out (not via the brain's helper)
    twin = make_pool("lsm", PD_POOL_CONFIG, 1_000_003, "carried", window=0)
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
    wrong_width = bad.shape != (64,)
    assert after["reservoir_width_refusals"] == before["reservoir_width_refusals"] + wrong_width
    if wrong_width:
        assert after["reservoir_width_refused"] == [9]


def test_a_wrong_width_wake_percept_is_refused_by_name_on_the_tick(brain):
    """The width refusal on the real wake path: the arm loop hands over a 65-wide percept."""
    before = brain.state()
    orig = brain.brain.tick

    def wide(*a, **k):
        res = dict(orig(*a, **k))
        if res.get("unit") is not None:
            res["percept"] = list(res["percept"]) + [0.5]
        return res

    brain.brain.tick = wide
    try:
        assert _force(brain, 0.25, 3).count("awake") == 3
    finally:
        brain.brain.tick = orig
    after = brain.state()
    assert after["reservoir_width_refusals"] == before["reservoir_width_refusals"] + 3
    assert after["reservoir_width_refused"] == [65]
    assert after["reservoir_ticks"] == before["reservoir_ticks"]
    assert after["reservoir_fingerprint"] == before["reservoir_fingerprint"]


def test_an_encoder_of_another_width_refuses_construction(monkeypatch):
    from snn_data_lake.engine import brain as B
    from snn_data_lake.reservoir import recurrent_pool as rp

    monkeypatch.setattr(rp, "w_in", lambda seed, n=rp.N: rp.np.zeros((n, 63)))
    with pytest.raises(ValueError, match="REFUSED: reservoir encoder width 63"):
        B.make_reservoir(0)


# ---- the recording seed (ported from claude/d14-build, its PREREG A1.5) --------------------------
def test_recording_seed_is_offset_and_refuses_outside_the_range():
    from snn_data_lake.engine import brain as B

    assert B.reservoir_recording_seed(0) == 1_000_003
    assert B.reservoir_recording_seed(999_999) == 2_000_002
    for bad in (-1, 1_000_000, 1.5, "7", None, True):
        with pytest.raises(ValueError, match="REFUSED"):
            B.reservoir_recording_seed(bad)


def _literal_ints(node):
    import ast

    try:
        value = ast.literal_eval(node)
    except Exception:  # not a literal: nothing to enumerate
        return []
    stack, out = [value], []
    while stack:
        v = stack.pop()
        if isinstance(v, bool):
            continue
        if isinstance(v, int):
            out.append(v)
        elif isinstance(v, (list, tuple, set, frozenset)):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.values())
    return out


def _registered_seeds():
    """Every module-level `*SEED*` name in src whose value is an int literal or a container of
    them, except the two constants that DEFINE the brain's range."""
    import ast
    from pathlib import Path

    src = Path(__file__).resolve().parents[1] / "src"
    found = {}
    for path in sorted(src.rglob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign):
                targets = node.targets
            elif isinstance(node, ast.AnnAssign) and node.value:
                targets = [node.target]
            else:
                continue
            for t in targets:
                if not (isinstance(t, ast.Name) and "SEED" in t.id.upper()):
                    continue
                if t.id in ("RESERVOIR_SEED_BASE", "RESERVOIR_SEED_MAX"):
                    continue
                for v in _literal_ints(node.value):
                    found[f"{path.relative_to(src).as_posix()}:{t.id}={v}"] = v
    return found


def test_the_recording_seed_range_is_disjoint_from_every_registered_seed_in_src():
    from snn_data_lake.engine import brain as B
    from snn_data_lake.reservoir import recurrent_pool as rp

    lo, hi = B.RESERVOIR_SEED_BASE, B.RESERVOIR_SEED_BASE + B.RESERVOIR_SEED_MAX
    found = _registered_seeds()
    values = set(found.values())
    assert rp.DEV_SEED in values and rp.DIAG_SEED in values  # the enumeration is live, not empty
    assert not [k for k, v in found.items() if lo <= v <= hi], found
    # the red: a planted seed constant inside the range is caught by the same predicate
    planted = {**found, "planted:SEED=1000003": 1_000_003}
    assert [k for k, v in planted.items() if lo <= v <= hi] == ["planted:SEED=1000003"]


def test_a_brain_seed_outside_the_range_refuses_construction():
    with throwaway_home():
        from snn_data_lake.engine.brain import make_brain

        with pytest.raises(ValueError, match="REFUSED: the brain seed"):
            make_brain(seed=1_000_000, persist=False)
