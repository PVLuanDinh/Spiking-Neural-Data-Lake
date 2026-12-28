"""The never-forget check covers how a neuron is heard (its pulse, and which readers hear it).

A posed problem's held digest hashed the units but not `population.equal_pulse`: a hand-placed unit
lost its pulse at a restart, its problem answered differently, and the digest was the same
(2026-12-27). Text: specs/022-unified-brain-arc/evidence/held-digest-pulse-DESIGN-1228.md.
Hand-placed units and throwaway homes only."""

import hashlib
import json

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, Q
from test_g10_composite_port import _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.taught_problems import PROBLEMS

PID = "ii.xor"


@pytest.fixture
def placed():
    """(brain, its actor): three units with a feed, all under the equal pulse, set by hand."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, n=3, feed=0.5)
        assert not actor.shared
        actor.population.equal_pulse = frozenset(u.unit_id for u in actor.units)
        yield brain, actor


def _restarted(brain, actor):
    return pp.PosedActor.restore(
        actor.state_dict(), brain._g9_birth_records(), actor.reader.reservoir_of
    )


def _drives(actor):
    (epoch,) = PROBLEMS[PID].teach_epochs(0, 1)
    return actor.held_output([[[t.text, t.role, None] for t in ep] for ep in epoch])


def _old_digest(actor):
    """The digest as builds before 2026-12-28 wrote it, spelled out."""
    pool = pp.reservoir_fork(actor.reader.reservoir_of())
    pool.reset_carriers()
    pool.count = 0
    units = pp.unit_rows(actor.units)
    parts = [actor.reader.state_mark(), units, actor.feed, pool.fingerprint()]
    return hashlib.sha256(json.dumps(parts, sort_keys=True).encode()).hexdigest()


def test_a_changed_or_lost_path_moves_the_digest(placed):
    """A G9 arm changes one path of the read; the bind row names it, and so must the digest (landing
    batch 18's join of PRs 244 and 246)."""
    _, actor = placed
    plain, seen = actor.factory, {actor.held_digest()}
    for change in ("removed", "sham"):
        actor.factory = {**plain, "path": {"hook": "reservoir", "change": change}}
        assert pp.held_digest_check(actor, actor.held_digest()) == pp.HELD_OUT_HELD
        seen.add(actor.held_digest())
    assert len(seen) == 3


def test_a_pulse_lost_at_a_restart_moves_the_digest(placed):
    brain, actor = placed
    again = _restarted(brain, actor)
    assert not again.population.equal_pulse  # the loss itself: nothing rebuilds a hand-set pulse
    assert _drives(again) != _drives(actor)  # and it is heard
    assert _old_digest(again) == _old_digest(actor)  # what went unnoticed
    assert again.held_digest() != actor.held_digest()


def test_one_unit_that_changes_its_pulse_moves_the_digest(placed):
    _, actor = placed
    before = actor.held_digest()
    actor.population.equal_pulse = frozenset({actor.units[0].unit_id})
    assert actor.held_digest() != before


def test_a_lost_scope_moves_the_digest_too(placed):
    """The same gap: another problem's unit is heard here once its scope is lost."""
    brain, actor = placed
    actor.population.scopes = {u.unit_id: ("another",) for u in actor.units}
    again = _restarted(brain, actor)
    again.population.equal_pulse = actor.population.equal_pulse
    assert not again.population.scopes and _drives(again) != _drives(actor)
    assert again.held_digest() != actor.held_digest()


def test_a_restart_that_loses_nothing_keeps_the_digest(placed):
    brain, actor = placed
    actor.population.equal_pulse = frozenset()
    assert _restarted(brain, actor).held_digest() == actor.held_digest()


def test_a_unit_that_is_gone_is_not_in_the_digest(placed):
    """A retire leaves the unit's number in the pulse list; a rebuilt brain has no such number."""
    _, actor = placed
    before = actor.held_digest()
    actor.population.equal_pulse |= {999}
    actor.population.scopes = {999: (PID,)}
    assert actor.held_digest() == before


def test_a_new_seal_says_held_or_moved(placed):
    brain, actor = placed
    seal = actor.held_digest()
    assert seal.startswith(pp.HELD_DIGEST_V)
    assert pp.held_digest_check(actor, seal) == "held"
    assert pp.held_digest_check(_restarted(brain, actor), seal) == "moved"


def test_an_old_seal_is_never_a_silent_pass_and_never_a_false_alarm(placed):
    """An old seal can't say whether the pulse was there when it was written. All else the same:
    "unread", with the pulse and without it. Anything else changed: "moved", as before."""
    brain, actor = placed
    seal = _old_digest(actor)
    assert pp.held_digest_check(actor, seal) == "unread"
    assert pp.held_digest_check(_restarted(brain, actor), seal) == "unread"
    assert pp.held_digest_check(actor, "0" * 64) == "moved"
    actor.feed = [[2 * v for v in row] for row in actor.feed]
    assert pp.held_digest_check(actor, seal) == "moved"


def test_a_seal_of_a_later_build_is_unread(placed):
    _, actor = placed
    assert pp.held_digest_check(actor, "v3:" + "0" * 64) == "unread"


def test_born_units_keep_their_pulse_and_their_seal_over_a_restart():
    from test_g3_growth_fix import _brain, _grown

    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = _brain()
        _, actor = _grown(brain, batches=1)
        assert actor.population.equal_pulse
        new, old = actor.held_digest(), _old_digest(actor)
        brain.close()
        brain = _brain()
        try:
            again = brain._g9_actors["c1d"]
            assert pp.held_digest_check(again, new) == "held"
            assert pp.held_digest_check(again, old) == "unread"
        finally:
            brain.close()


@pytest.mark.pool
@pytest.mark.parametrize("old", [True, False])
def test_a_brain_saved_with_an_old_solve_row_opens_and_its_seals_read(monkeypatch, old):
    """The lake keeps the row as it was written, with its outputs record."""
    from snn_data_lake.engine.brain import make_brain

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain, w_target=0.9)
        with monkeypatch.context() as m:
            if old:
                m.setattr(pp.PosedActor, "held_digest", _old_digest)
            for pid in (*PARTS, Q):
                brain._g9_apply_source({"op": "solved", "problem_id": pid})
            row = brain._g9_actors[Q].factory["composite_solved"]
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            assert not again._g9_refused and again._r2_fault is None
            assert again._g9_actors[Q].factory["composite_solved"] == row
            for p in PARTS:
                seal = row["parts"][p]["digest"]
                assert (":" in seal) is not old
                got = pp.held_digest_check(again._g9_actors[p], seal)
                assert got == ("unread" if old else "held")
                stored = row["held_out_records"][row["parts"][p]["held_out"]]
                assert pp.held_out_check(again, p, stored) == "held"
        finally:
            again.close()


def test_the_outputs_record_of_a_shared_population_already_hears_the_pulse():
    with _port_brain() as (brain, _):
        _bind(brain, n=3, feed=0.5)
        actor = brain._g9_actors[PID]
        actor.population.equal_pulse = frozenset(u.unit_id for u in actor.units)
        before = brain.held_output_record(PID)
        actor.population.equal_pulse = frozenset()
        assert pp.held_out_check(brain, PID, before) == "moved"
