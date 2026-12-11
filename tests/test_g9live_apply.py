"""G9LIVE step 7 (DESIGN-G9-LIVE-HOME.md sections 4 and 6): RED 4 and RED 3 on a declared-live home.

`Brain._g9_apply_source` no longer calls `require_isolated_home()`: a pose append lands on a live
home through the ONE existing episode writer. Every test builds its own persist Brain on the
temp home declared live (conftest `live_x`, tests/g9live_support.py). The metered read (RED 3
stage 2) is a mid-arc pin until the meter branch asks the owner for the handle.
"""

import os

import pytest
from g9live_support import _lake, _live_brain, unarmed
from test_fcc_e2b_pieces import SEED, _bind, _factory  # COUPLING: helpers of test_fcc_e2b_pieces

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home
from snn_data_lake.substrate.home import LiveHomeRefused


def _posed_rows():
    """Every posed_problem event in the episode fold (read unarmed: the real home is X)."""
    from snn_data_lake.substrate.binlog import unpack_episode

    with unarmed():
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [e for e in rows if e["kind"] == "posed_problem"]


@pytest.fixture
def rule_off_live(monkeypatch):
    """DATED 2026-12-11 (A+B 23:00Z). The posed-reader rule (PR 57 item 3) refuses EVERY new posed
    bind on the live home while dormant (READER_RULE_LIVE unmarked, READER_RULE_DORMANT marked;
    pinned in test_posed_reader_rule). So that step 7's apply logic stays exercised, the three
    tests below read `_g9_on_live_home()` as False -- the answer a scratch home that is NOT declared
    live gives -- while the declared-live home X, the guard, the latch and the owner append path
    stay exactly as before (CONTROL A still meets LiveHomeRefused from home() itself). Disclosed:
    the live-home-only posed checks keyed on `_g9_on_live_home` are not exercised here; the live
    refusal itself is pinned by test_a_declared_live_home_bind_is_refused_and_appends_nothing."""
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: False)


def test_a_declared_live_home_bind_is_refused_and_appends_nothing(live_x):
    """A+B 23:00Z: while the reader rule is dormant, a bind on the declared live home is refused
    (READER_RULE_*), nothing is appended, lake size and _r2_seq are unchanged, no actor exists."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _live_brain(SEED) as brain:
        factory = _factory(brain, "ii.xor")
        size, seq = os.path.getsize(_lake(live_x)), brain._r2_seq
        with unarmed():
            with pytest.raises(PosedRefused, match="READER_RULE_"):
                brain.bind_part_d_reader(factory)
        assert os.path.getsize(_lake(live_x)) == size and brain._r2_seq == seq
        assert "ii.xor" not in brain._g9_actors and _posed_rows() == []


def test_a_pose_append_lands_on_a_declared_live_home_only_through_the_owner(live_x, rule_off_live):
    """RED 4. RED on base: _g9_apply_source's require_isolated_home() raises LiveHomeRefused
    before any append. GREEN leg (runs FIRST): the born bind with an empty population appends one
    posed_problem row whose source is exactly posed_source(value), and the prefix digest advances.
    CONTROL A (after, because it LATCHES the brain): the SAME kind of bind with the guard armed
    raises LiveHomeRefused from home() inside save_episode, after _r2_seq += 1; the phase is
    g9_append; no bytes land and no actor is installed. CONTROL B (same latched brain): a further
    pose raises PosedRefused through _need before anything, _r2_seq unchanged."""
    from snn_data_lake.readout.posed_problem import PosedRefused, posed_source

    with _live_brain(SEED) as brain:
        factory = _factory(brain, "ii.xor")
        digest = brain._r2_prefix_digest
        with unarmed():
            brain.bind_part_d_reader(factory)
        assert brain._r2_fault is None and "ii.xor" in brain._g9_actors
        value = {"op": "bind", "problem_id": "ii.xor", "factory": factory}
        rows = _posed_rows()
        # DATED (2026-12-06, eligibility row r1): the live door adds the trace marker to every bind
        marked = {**value, "factory": {**value["factory"], "trace": "per_event"}}
        assert [r["source"] for r in rows] == [posed_source(marked)]
        assert brain._r2_prefix_digest != digest
        # CONTROL A: armed
        twin, size, seq = _factory(brain, "ii.twin"), os.path.getsize(_lake(live_x)), brain._r2_seq
        with pytest.raises(LiveHomeRefused):
            brain.bind_part_d_reader(twin)
        assert brain._r2_seq == seq + 1
        assert brain._r2_fault["phase"] == "g9_append"
        assert os.path.getsize(_lake(live_x)) == size
        assert "ii.twin" not in brain._g9_actors
        # CONTROL B: the latch is closed
        seq = brain._r2_seq
        with pytest.raises(PosedRefused, match="latch is closed"):
            brain.bind_part_d_reader(twin)
        assert brain._r2_seq == seq and os.path.getsize(_lake(live_x)) == size


def test_a_bound_adapter_can_exist_on_a_declared_live_home(live_x, rule_off_live):
    """RED 3 STAGE 1. RED on base: the bind raises LiveHomeRefused at _g9_apply_source's guard,
    so no bound adapter can exist on a live home. Green at step 7."""
    with _live_brain(SEED) as brain:
        with unarmed():
            _bind(brain, "ii.twin")
            adapter = _bind(brain)
        assert brain._r2_fault is None
        assert adapter._engine_binding["owner"] is brain


def test_the_metered_final_read_consumes_once_on_a_declared_live_home(
    live_x, monkeypatch, rule_off_live
):
    """RED 3 STAGE 2 (NOT red on base: unreachable there). The first read consumes through the
    lent handle; a rebound adapter with a fresh Meter is refused BY THE RECORD. CONTROL: after the
    owner is gone a from-disk fold holds EXACTLY ONE retention_final row for the key."""
    from snn_data_lake.instruments.joint_mask_search import Meter

    with _live_brain(SEED) as brain:
        with unarmed():
            _bind(brain, "ii.twin")
            adapter = _bind(brain)
            rebound = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        meter, fresh = Meter(object()), Meter(object())
        meter.freeze((True,))
        fresh.freeze((True,))
        assert adapter.read_retention("ii.twin", meter=meter)
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
            rebound.read_retention("ii.twin", meter=fresh)
    monkeypatch.setattr(home, "_LOG_CACHE", {})
    with unarmed():
        rows = [r for r in GoalStore(_lake(live_x)).events() if r["kind"] == "retention_final"]
    assert [(r["problem_id"], tuple(r["winner"])) for r in rows] == [("ii.twin", (True,))]
