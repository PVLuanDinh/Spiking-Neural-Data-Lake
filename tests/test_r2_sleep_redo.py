"""R2 (specs/022 T103) part P2: the resumable night. A `sleep` learner event is appended after
every learner-affecting sleep tick; a restart re-executes the completed night ticks in order, each
VERIFIED against its event's digests, so a brain killed mid-night equals its never-killed twin.
Each test drives a persisting brain on its own NORD_HOME (tests/conftest.py); the "crash" is a
brain never closed, the restart a new brain on the same home. The campaign twin of these is
instruments/replay_hydration.py."""

import copy
import gc
import os
from contextlib import contextmanager

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.readout import interaction_learning as ixn
from snn_data_lake.substrate import home
from snn_data_lake.substrate import learner_events as le

_RUNTIME = ("_redo_count", "_hydrated", "_hydration_refusals")
_SEED = 15001


#: every Brain _brain() built in the running test, in creation order (panel m6)
_OPEN = []


@pytest.fixture(autouse=True)
def release_brain_cycles():
    before = home._APPEND_OBSERVER
    yield
    while _OPEN:  # newest first: each close() restores the observer the previous brain installed
        _OPEN.pop().close()  # idempotent, so brains the test already closed are fine
    gc.collect()
    assert home._APPEND_OBSERVER is before, "a brain's append observer outlived its test (m6)"


def _brain():
    """Every Brain here is built through this: NORD_HOME must be conftest's private tmp home. A test
    that undoes ALL its monkeypatches also undoes that env var, and the next persisting Brain would
    then open (and on close() append to) the live lake -- so refuse before constructing."""
    home_dir = os.environ.get("NORD_HOME") or ""
    live = os.path.normcase(os.path.realpath(os.path.expanduser("~/.snn_data_lake")))
    assert home_dir and os.path.normcase(os.path.realpath(home_dir)) != live, "NORD_HOME is live"
    assert "nord_home" in home_dir, f"NORD_HOME is not the conftest tmp home: {home_dir!r}"
    instance = make_brain(seed=_SEED, persist=True)
    _OPEN.append(instance)
    return instance


@contextmanager
def restored_brain():
    instance = _brain()
    try:
        yield instance
    finally:
        instance.close()
        del instance
        gc.collect()


def _lines(n, start=0):
    return [u for u, _ in ixn._conv_flat(ixn._CONV_TRAIN)][start : start + n]


def _walk(learner):
    tree = ixn._g0c_walk(learner)
    for name in _RUNTIME:
        tree["fields"].pop(name, None)
    return tree


def _rewirer(brain):
    return None if brain._rewirer is None else copy.deepcopy(brain._rewirer.state_dict())


def _sleep_observables(brain):
    """The per-tick sleep observables state() reports (panel m2: a rollback must restore them)."""
    return (
        brain._sleep_replayed,
        brain._sleep_consolidate_calls,
        brain._plastic_relaxed,
        copy.deepcopy(brain._structural_report),
    )


def _day(b, n=10):
    for u in _lines(n):
        b.respond(u, human=False)
    b.correct(_lines(1)[0], "MEMORY")


def _night(b, ticks):
    for _ in range(ticks):
        b._sleep_tick()


def _sleep_events():
    events, refusals = le.read_learner_events(("sleep",))
    assert refusals == {}, refusals
    return events


def _plant(n, **kw):  # n, not seq: a planted defect overrides "seq" through kw
    e = {
        "kind": "sleep",
        "event_id": f"1-{n}",
        "stream": "chat",  # the production writer's identity slot (panel m5)
        "session": "1",
        "seq": str(n),
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
        "sleep_id": "1-n0",
        "night": "0",
        "tick": str(n),
        "stage_index": "0",
        "stage_name": "night",
        "presentations_spent": "8",
        "drawn": "1-1,1-2",
        "rng_digest": "a" * 64,
        "weights_digest": "b" * 64,
        "rewirer_digest": "c" * 64,
        "pending": "none",
        "applied_mask_digest": "none",
        "encoder": "text_features n_in=52",
    }
    e.update(kw)
    return e


def test_a_learner_affecting_sleep_tick_writes_one_event_on_the_shared_counter():
    b = _brain()
    _day(b)
    assert b._plasticity is not None
    _night(b, 3)
    assert b._sleep_replayed > 0  # the night really replayed: the events below are not vacuous
    events = _sleep_events()
    assert [e["tick"] for e in events] == ["0", "1", "2"]
    assert {e["sleep_id"] for e in events} == {f"{b._session}-n{b._nights}"}
    assert [int(e["seq"]) for e in events] == [12, 13, 14]  # 10 turns + 1 teach, then the night
    assert all(e["event_id"] == f"{b._session}-{e['seq']}" for e in events)
    assert all(e["drawn"] and len(e["drawn"].split(",")) == 8 for e in events)
    assert all(len(e[s]) == 64 for e in events for s in ("rng_digest", "weights_digest"))
    assert all(e["applied_mask_digest"] == "none" for e in events)
    assert b.brain._ixn._cursor == (b._session, 14)
    b.close()


def test_a_non_persisting_brain_writes_no_sleep_event_and_still_sleeps():
    with home.throwaway_home():
        b = make_brain(seed=_SEED, persist=False)  # under throwaway_home(): never the live lake
        for u in _lines(10):
            b.respond(u, human=False)
        _night(b, 2)
        assert b._sleep_replayed > 0
        assert home.load_episodes(all_kinds=True) == []
        b.close()


def test_restart_mid_night_equals_the_uninterrupted_twin():
    """K3: killed after k = 3 completed learner-affecting ticks of a night, no checkpoint since."""
    twin = _brain()  # never closed: the crash
    _day(twin)
    _night(twin, 3)
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_redone"] == 3 and report["redone"] == 11, report
        assert _walk(restored.brain._ixn) == _walk(twin.brain._ixn)
        assert _rewirer(restored) == _rewirer(twin) and _rewirer(twin) is not None
        assert restored.brain._ixn.replay(k=8) == twin.brain._ixn.replay(k=8)
        assert restored.brain._ixn._last_drawn == twin.brain._ixn._last_drawn
    twin.close()


def test_k4_killed_between_the_last_progress_event_and_the_checkpoint_equals_the_twin(monkeypatch):
    twin = _brain()
    _day(twin)
    _night(twin, 2)

    def killed(*a, **k):
        raise OSError("constructed kill: the checkpoint write never happens")

    with monkeypatch.context() as scoped:  # never undo() all: that drops conftest's NORD_HOME too
        scoped.setattr(home, "save_state", killed)
        twin._enter_wake()  # the boundary; its flush dies (reported, never raised)
    with restored_brain() as restored:
        assert restored._ixn_restore["checkpoint"] is None
        assert restored._ixn_restore["hydration"]["sleep_redone"] == 2
        assert _walk(restored.brain._ixn) == _walk(twin.brain._ixn)
        assert _rewirer(restored) == _rewirer(twin)
    twin.close()


def test_a_checkpoint_that_covers_the_night_redoes_nothing():
    twin = _brain()
    _day(twin)
    _night(twin, 2)
    twin._enter_wake()
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_redone"] == 0 and report["redone"] == 0, report
        assert _walk(restored.brain._ixn) == _walk(twin.brain._ixn)
        assert _rewirer(restored) == _rewirer(twin)
    twin.close()


def test_a_chat_turn_between_two_sleep_ticks_is_redone_in_seq_order():
    """O_interleave's honest arm: respond() between two tick()s is reachable (no lock)."""
    twin = _brain()
    _day(twin)
    _night(twin, 1)
    twin.respond(_lines(1, start=12)[0], human=False)
    _night(twin, 1)
    with restored_brain() as restored:
        assert restored._ixn_restore["hydration"]["sleep_redone"] == 2
        assert _walk(restored.brain._ixn) == _walk(twin.brain._ixn)
        assert _rewirer(restored) == _rewirer(twin)
    twin.close()


@pytest.mark.parametrize("fault", ["O_sleepskip", "O_cursor", "O_interleave"])
def test_constructed_reds_fire(monkeypatch, fault):
    """O_sleepskip: the night is not redone. O_cursor: the watermark is ignored on a checkpoint that
    already covers the night, so night N is applied twice. O_interleave: sleep events redone after
    every turn instead of in seq order. Each must differ from the twin."""
    twin = _brain()
    _day(twin)
    _night(twin, 1)
    twin.respond(_lines(1, start=12)[0], human=False)
    _night(twin, 1)
    if fault == "O_cursor":
        twin._enter_wake()
    real = ixn.SpikingInteractionLearner.hydrate

    def faulted(self, events, *, redo=True, **kw):
        if fault == "O_sleepskip":
            events = [e for e in events if e["kind"] != "sleep"]
        elif fault == "O_cursor":
            self._cursor = None
        else:
            events = [e for e in events if e["kind"] != "sleep"] + [
                e for e in events if e["kind"] == "sleep"
            ]
        return real(self, events, redo=redo, **kw)

    monkeypatch.setattr(ixn.SpikingInteractionLearner, "hydrate", faulted)
    with restored_brain() as restored:
        assert _walk(restored.brain._ixn) != _walk(twin.brain._ixn)
    twin.close()


def test_a_digest_mismatch_refuses_visibly_and_leaves_the_pre_night_state(monkeypatch):
    twin = _brain()
    _day(twin)
    pre_walk, pre_rewirer = copy.deepcopy(_walk(twin.brain._ixn)), _rewirer(twin)
    pre_obs = _sleep_observables(twin)  # before any night
    _night(twin, 2)
    assert _sleep_observables(twin) != pre_obs  # the night really reported work (not vacuous)
    real = le.sleep_digests
    monkeypatch.setattr(
        le, "sleep_digests", lambda *a, **k: dict(real(*a, **k), rng_digest="0" * 64)
    )
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_refused"] == {"digest_mismatch": 1, "unprocessed": 1}
        assert report["sleep_redone"] == 0
        assert (
            _walk(restored.brain._ixn) == pre_walk
        )  # atomic: the day's events, nothing of the night
        assert _rewirer(restored) == pre_rewirer
        assert _sleep_observables(restored) == pre_obs  # panel m2: no telemetry of reverted work
    twin.close()


def test_a_brain_left_open_by_its_test_is_still_released():
    """Panel m6 (2026-10-07): a test that ends before closing its brain -- any failed assertion
    does -- must not leave that brain's append observer installed process-wide. The fixture closes
    every brain the test built, newest first, and then checks the observer is what it found."""
    b = _brain()
    assert home._APPEND_OBSERVER is not None  # the brain really installed one (not vacuous)
    assert not b._closed


def test_a_journaled_progress_slot_that_the_redo_does_not_reproduce_is_refused(monkeypatch):
    """Panel m3 (2026-10-07): `drawn` and `presentations_spent` are journaled, so a redo verifies
    them like the digests; an event whose progress slot the re-executed tick does not reproduce is
    refused (slot_mismatch) and the night rolled back, not redone."""
    twin = _brain()
    _day(twin)
    pre_walk = copy.deepcopy(_walk(twin.brain._ixn))
    real = home.save_episode

    def corrupt_sleep(episode, path=None):
        if episode.get("kind") == "sleep":
            episode = dict(episode, presentations_spent="999999")
        return real(episode, path=path)

    with monkeypatch.context() as scoped:
        scoped.setattr(home, "save_episode", corrupt_sleep)
        _night(twin, 1)
    assert [e["presentations_spent"] for e in _sleep_events()] == ["999999"]  # planted
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_refused"] == {"slot_mismatch": 1, "unprocessed": 0}
        assert report["sleep_redone"] == 0
        assert _walk(restored.brain._ixn) == pre_walk
    twin.close()


def test_a_tick_whose_event_never_reached_the_lake_is_not_redone(monkeypatch):
    """O_nopreevent: killed after the replay, before the event append. The restored learner equals
    the twin as of the last JOURNALED tick (G6's rollback agrees: nothing after the last event
    exists)."""
    twin = _brain()
    _day(twin)
    _night(twin, 1)
    journaled, journaled_rewirer = copy.deepcopy(_walk(twin.brain._ixn)), _rewirer(twin)
    real = home.save_episode
    killed = {}

    def drop_sleep(episode, path=None):
        if episode.get("kind") == "sleep":
            killed["walk"] = copy.deepcopy(_walk(twin.brain._ixn))  # the state at the kill point
            raise OSError("constructed kill: the progress event is never written")
        return real(episode, path=path)

    with monkeypatch.context() as scoped:
        scoped.setattr(home, "save_episode", drop_sleep)
        _night(twin, 1)
    # Non-vacuity at the kill point (after the step, before the append): the tick really changed
    # the learner. (Since panel M2 a SURVIVING process rolls such a tick back; a killed one cannot.)
    assert killed["walk"] != journaled
    with restored_brain() as restored:
        assert restored._ixn_restore["hydration"]["sleep_redone"] == 1
        assert _walk(restored.brain._ixn) == journaled
        assert _rewirer(restored) == journaled_rewirer
    twin.close()


def test_a_tick_whose_event_fails_to_append_is_rolled_back(monkeypatch):
    """Panel M2 (2026-10-07): a sleep tick whose event is not written must leave no learner effect
    in the SURVIVING process (prereg 2.1's invariant: the weights, authority and ring are a pure
    function of the journaled events). Otherwise the next journaled tick's digests are computed on
    state no restart can rebuild, and the restart refuses the whole night."""
    twin = _brain()
    _day(twin)
    _night(twin, 1)  # tick A, journaled
    before = copy.deepcopy(_walk(twin.brain._ixn)), _rewirer(twin)
    obs_a = _sleep_observables(twin)
    real = home.save_episode

    def drop_sleep(episode, path=None):
        if episode.get("kind") == "sleep":
            raise OSError("constructed append failure")
        return real(episode, path=path)

    with monkeypatch.context() as scoped:
        scoped.setattr(home, "save_episode", drop_sleep)
        _night(twin, 1)  # tick B: stepped, its event refused
    assert (_walk(twin.brain._ixn), _rewirer(twin)) == before  # B rolled back
    assert _sleep_observables(twin) == obs_a  # panel m2: B's telemetry rolled back with it
    _night(twin, 1)  # tick C, journaled on top of A alone
    final = copy.deepcopy(_walk(twin.brain._ixn)), _rewirer(twin)
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_refused"] == {} and report["sleep_redone"] == 2
        assert (_walk(restored.brain._ixn), _rewirer(restored)) == final
    twin.close()


def test_episode_landed_confirms_only_the_lakes_last_frame():
    """F1's instrument, its own reds: True for the frame just written; False for a frame never
    written, and False once another writer's frame follows ours (unconfirmable: treated absent)."""
    with home.throwaway_home():
        first, second = _plant(1), _plant(2)
        assert not home.episode_landed(first)  # nothing written yet
        assert home.save_episode(first)
        assert home.episode_landed(first)
        assert not home.episode_landed(second)  # never written
        assert home.save_episode(second)
        assert home.episode_landed(second) and not home.episode_landed(first)


def test_a_tick_whose_event_landed_before_the_append_raised_is_kept(monkeypatch):
    """Fold panel F1 (2026-10-07): BinLog.append writes and flushes the whole frame BEFORE fsync, so
    an append can raise after its row is durable. That tick is journaled -- a restart redoes it --
    so the surviving brain must keep it (M2's rollback is for a row that is confirmed absent)."""
    twin = _brain()
    _day(twin)
    _night(twin, 1)  # tick A, journaled
    before = copy.deepcopy(_walk(twin.brain._ixn))
    real = home.save_episode

    def landed_then_raise(episode, path=None):
        wrote = real(episode, path=path)
        if episode.get("kind") == "sleep":
            raise OSError("constructed fsync failure after the frame was written")
        return wrote

    with monkeypatch.context() as scoped:
        scoped.setattr(home, "save_episode", landed_then_raise)
        _night(twin, 1)  # tick B: its row is in the lake, the append raised
    assert len(_sleep_events()) == 2  # B's row really landed
    assert _walk(twin.brain._ixn) != before  # ...and the survivor kept B
    _night(twin, 1)  # tick C, journaled on top of A and B
    final = copy.deepcopy(_walk(twin.brain._ixn)), _rewirer(twin)
    with restored_brain() as restored:
        report = restored._ixn_restore["hydration"]
        assert report["sleep_refused"] == {} and report["sleep_redone"] == 3
        assert (_walk(restored.brain._ixn), _rewirer(restored)) == final
    twin.close()


@pytest.mark.parametrize(
    "bad, reason",
    [
        ({"event_id": "1-1", "seq": "1"}, "duplicate_id"),  # the second row repeats the first
        ({"tick": "1"}, "duplicate_id"),  # a new id, the first row's redo key (sleep_id, tick)
        ({"event_id": "1-0", "seq": "0"}, "seq_regression"),  # before the last accepted one
        ({"rng_digest": ""}, "missing_slot"),
        ({"split": "heldout"}, "heldout"),
    ],
)
def test_the_reader_refuses_each_planted_sleep_defect(bad, reason):
    with home.throwaway_home():
        for e in (_plant(1), _plant(2, **bad)):
            assert home.save_episode(e)
        rows, refusals = le.read_learner_events(("sleep",))
        assert [r["event_id"] for r in rows] == ["1-1"]
        assert refusals == {reason: 1}
