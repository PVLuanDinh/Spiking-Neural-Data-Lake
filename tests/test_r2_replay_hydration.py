"""R2 (specs/022 T103): sleep replay hydrated from typed lake records -- the R2-c5 boundary
checks, the in-process restart equality (K2-shaped: a checkpoint, then post-watermark turns,
then a "crash"), and the constructed reds that must make it fail. The confirmatory
multi-process campaign is instruments/replay_hydration.py; these are its pytest-sized twins.
Every test runs on its own NORD_HOME (tests/conftest.py)."""

import gc
from contextlib import contextmanager

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.engine.live_brain import _IXN_INTENTS
from snn_data_lake.readout import interaction_learning as ixn
from snn_data_lake.substrate import home
from snn_data_lake.substrate import learner_events as le

#: per-process runtime fields that are not continuation state (never compared across a restart)
_RUNTIME = ("_redo_count", "_hydrated", "_hydration_refusals")


@pytest.fixture(autouse=True)
def release_brain_cycles():
    yield
    gc.collect()


@contextmanager
def brain(persist=True, seed=15001):
    instance = make_brain(seed=seed, persist=persist)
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


def _schedule_then_crash(b):
    """Turns, a correction, the night boundary's checkpoint, then post-watermark turns (one of
    them a re-correction of a ring utterance) -- the K2 shape. The caller never closes `b` (the
    "crash")."""
    for u in _lines(10):
        b.respond(u, human=False)
    b.correct(_lines(1)[0], "MEMORY")
    b._enter_wake()  # the declared boundary: writes the r2.v1 checkpoint
    for u in _lines(4, start=10):
        b.respond(u, human=False)
    b.correct(_lines(1, start=2)[0], "GOAL")
    b.correct(_lines(1)[0], "GOAL")  # re-correction of an utterance already in the ring


def _replay_draws(learner, k=8):
    learner.replay(k=k)
    return list(learner._last_drawn), learner.weights()


# ---- R2-c1 (in-process) and its reds ------------------------------------------------------------


def test_restart_after_mid_wake_crash_equals_the_uninterrupted_learner():
    twin = make_brain(seed=15001, persist=True)  # never closed: the crash
    _schedule_then_crash(twin)
    with brain() as restored:
        r, t = restored.brain._ixn, twin.brain._ixn
        report = restored._ixn_restore
        assert report["checkpoint"] == "r2.v1" and report["hydration"]["redone"] == 6
        assert _walk(r) == _walk(t)
        assert r._replay_ids == t._replay_ids and all(r._replay_ids)
        assert _replay_draws(r) == _replay_draws(t)
        assert restored._step == 0 and restored._nights == 0  # hydration ticks nothing
    twin.close()


@pytest.mark.parametrize("fault", ["O_hyd", "O_wm"])
def test_constructed_reds_fire(monkeypatch, fault):
    """O_hyd: no hydration (empty ring, no redo). O_wm: the watermark dropped (every event redone on
    top of a checkpoint that already holds the pre-watermark deposits). Each must differ."""
    twin = make_brain(seed=15001, persist=True)
    _schedule_then_crash(twin)
    real = ixn.SpikingInteractionLearner.hydrate

    def faulted(self, events, *, redo=True):
        if fault == "O_hyd":
            self._hydrated = True
            return {"redone": 0}
        self._cursor = None
        return real(self, events, redo=redo)

    monkeypatch.setattr(ixn.SpikingInteractionLearner, "hydrate", faulted)
    with brain() as restored:
        r, t = restored.brain._ixn, twin.brain._ixn
        assert _walk(r) != _walk(t)
        assert _replay_draws(r) != _replay_draws(t)
    twin.close()


def _clock(b):
    neuro = getattr(b, "neuro", None)
    return (b._step, b._nights, getattr(neuro, "observed", None), getattr(neuro, "live_n", None))


@pytest.fixture
def motor_calls(monkeypatch):
    """Counts every call reaching So101Arm.apply() in this process (an in-memory wrapper on the
    class attribute; no envelope file is opened for writing). Returns a one-element list:
    [count]."""
    from snn_data_lake.brainstem.so101_arm import So101Arm

    real, count = So101Arm.apply, [0]

    def counted(arm, *a, **kw):
        count[0] += 1
        return real(arm, *a, **kw)

    monkeypatch.setattr(So101Arm, "apply", counted)
    return count


def _poke_motor():
    """A constructed actuator reach: the call is COUNTED by the wrapper before the (dummy) arm
    refuses it, which is all the positive control needs."""
    from snn_data_lake.brainstem.so101_arm import So101Arm

    try:
        So101Arm.apply(object(), "HOME")
    except Exception:  # noqa: BLE001 - a dummy arm; the count is the point
        pass


@pytest.mark.parametrize(
    "fault", [None, "hydration_ticks", "hydration_motor", "replay_ticks", "replay_motor"]
)
def test_hydration_redo_and_replay_advance_no_clock_and_reach_no_actuator(
    monkeypatch, motor_calls, fault
):
    """cp3 #11 / R2-c5: construction (restore + hydration + redo) leaves a fresh clock -- `_step`,
    `_nights`, the grower's `observed` and `live_n` -- and makes zero apply() calls; a replay call
    changes none of them either. Each constructed fault must make its check fire."""
    from snn_data_lake.engine.brain import Brain

    twin = make_brain(seed=15001, persist=True)
    _schedule_then_crash(twin)
    if fault == "hydration_motor":
        real = Brain._restore_interaction_learner

        def faulted(self):
            real(self)
            _poke_motor()

        monkeypatch.setattr(Brain, "_restore_interaction_learner", faulted)
    with brain() as b:
        if fault == "hydration_ticks":
            # Brain.__init__ creates _step/_nights AFTER the restore runs, so a tick INSIDE
            # hydration cannot happen; the reachable red is the instrument's CHRONO construction
            # -- the restored brain ticks once before the construction clock is read.
            b.tick()
        fresh = (0, 0, None, None) if getattr(b, "neuro", None) is None else (0, 0, 0, 0)
        construct_ok = _clock(b) == fresh and motor_calls[0] == 0
        assert b._ixn_restore["hydration"]["redone"] == 6  # the redo really ran inside construction
        lrn = b.brain._ixn
        if fault in ("replay_ticks", "replay_motor"):
            real_replay = lrn.replay

            def faulted_replay(k=8):
                n = real_replay(k=k)
                if fault == "replay_ticks":
                    b._nights += 1
                else:
                    _poke_motor()
                return n

            lrn.replay = faulted_replay
        before, m0 = _clock(b), motor_calls[0]
        assert lrn.replay(k=8) == 8
        replay_ok = _clock(b) == before and motor_calls[0] == m0
    twin.close()
    if fault is None:
        assert construct_ok and replay_ok
    elif fault.startswith("hydration"):
        assert not construct_ok, fault  # the construction check fires
    else:
        assert construct_ok and not replay_ok, fault  # the replay check fires


def test_comparator_flags_one_ulp_and_a_swapped_ring_entry():
    import math

    with brain(persist=False) as b:
        for u in _lines(6):
            b.respond(u, human=False)
        lrn = b.brain._ixn
        base = _walk(lrn)
        w = lrn.neurons[0].w
        w[0] = math.nextafter(w[0], math.inf)
        assert _walk(lrn) != base
        w[0] = math.nextafter(w[0], -math.inf)
        assert _walk(lrn) == base
        lrn._replay[0], lrn._replay[1] = lrn._replay[1], lrn._replay[0]
        assert _walk(lrn) != base


# ---- R2-c5 boundary checks ----------------------------------------------------------------------


def test_nonpersisting_brain_writes_no_event_and_no_checkpoint():
    with brain(persist=False) as b:
        for u in _lines(3):
            b.respond(u, human=False)
        b.correct(_lines(1)[0], "GOAL")
        b._enter_wake()
        assert b._session is None
    assert home.load_state("interaction_learner.json") is None
    assert home.load_episodes(all_kinds=True) == []


def test_every_turn_is_journaled_before_its_deposit_with_one_session():
    with brain() as b:
        for u in _lines(3):
            b.respond(u, human=False)
        b.correct(_lines(1)[0], "GOAL")
        events, refusals = le.read_learner_events(("teach", "turn"))
        assert refusals == {}
        assert [e["kind"] for e in events] == ["turn", "turn", "turn", "teach"]
        assert {e["session"] for e in events} == {str(b._session)}
        assert [e["seq"] for e in events] == ["1", "2", "3", "4"]
        assert b.brain._ixn._cursor == (b._session, 4)
        assert b.brain._ixn._replay_ids == [e["event_id"] for e in events]


def test_second_hydration_in_one_process_is_refused():
    with brain() as b:
        lrn = b.brain._ixn
        assert lrn._hydration_refusals == 0
        with pytest.raises(RuntimeError, match="construction-only"):
            lrn.hydrate([])
        with pytest.raises(RuntimeError, match="construction-only"):
            lrn.hydrate([])
        assert lrn._hydration_refusals == 2  # D5: each refusal counted (cp3 #13)


def test_load_episodes_default_returns_only_autobiographical_episodes():
    lived = {"kind": "visit", "who": "someone", "session": "1"}
    home.save_episode(lived)
    with brain() as b:
        b.respond(_lines(1)[0], human=False)
        b.correct(_lines(1)[0], "GOAL")
    lived_now = home.load_episodes()
    assert lived in lived_now and all(home.is_autobiographical_episode(e) for e in lived_now)
    events, _ = le.read_learner_events(("teach", "turn"))
    assert len(events) == 2 and all(not home.is_autobiographical_episode(e) for e in events)


def test_legacy_g0c_checkpoint_upcasts_with_the_ring_dropped_and_counted(capsys):
    legacy = ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001)
    for u in _lines(5):
        legacy.learn_turn(u, "GREET")
    state = legacy.state_dict()
    tree = state["tree"]
    attrs = {
        k: v
        for k, v in tree["attrs"].items()
        if k
        not in (
            "_replay_ids",
            "_replay_counts",
            "_replay_total",
            "_last_drawn",
            "_cursor",
            "_unjournaled_refused",
            "_redo_count",
        )
    }
    attrs["_replay"] = ixn._encode_state(legacy._replay)
    target = ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001)
    report = target.load_state_dict({"schema": "g0c.v1", "tree": {**tree, "attrs": attrs}})
    assert report == {"schema": "g0c.v1", "ring_dropped": 5}
    assert target._replay == [] and target._cursor is None
    assert target.weights() == legacy.weights()


def test_unknown_checkpoint_schema_leaves_a_fresh_learner_and_says_so(capsys):
    home.save_state("interaction_learner.json", {"schema": "r9.v9", "tree": {}})
    with brain() as b:
        assert b._ixn_restore["checkpoint"] == "refused"
        assert b._ixn_restore["hydration"]["redo"] is False
    assert "restore refused; learner stays fresh" in capsys.readouterr().err


def test_a_malformed_rewirer_refuses_the_whole_checkpoint_atomically(capsys):
    """cp3 #2: a valid learner tree beside a malformed rewirer must install NEITHER carrier -- the
    learner stays exactly fresh and the rewirer absent -- and the refusal is reported."""
    with brain() as b:
        for u in _lines(4):
            b.respond(u, human=False)
        b._enter_wake()
        saved = home.load_state("interaction_learner.json")
    saved["rewirer"] = {"fmt": "structural_rewiring.v1", "rng": "not a state"}
    home.save_state("interaction_learner.json", saved)
    clean = make_brain(seed=15001, persist=False)
    try:
        fresh_state = clean.brain._ixn.state_dict()
    finally:
        clean.close()
    with brain() as b:
        assert b._ixn_restore["checkpoint"] == "refused"
        assert b._rewirer is None
        lrn = b.brain._ixn
        assert lrn._cursor is None and lrn._replay == []
        assert lrn.state_dict() == fresh_state  # nothing of the refused checkpoint was installed
    assert "restore refused; learner stays fresh" in capsys.readouterr().err


def test_failed_event_write_then_later_turn_then_restart_equals_the_twin(monkeypatch):
    """FAILWRITE (Codex 2), in-process: a correction whose write fails, a later successful turn
    on the same key, the checkpoint, a restart. Under the write-ahead rule the restart equals
    the twin."""
    real = home.save_episode
    fail = {"on": False}

    def flaky(episode, path=None):
        if fail["on"]:
            raise OSError("constructed lake write failure")
        return real(episode, path)

    monkeypatch.setattr(home, "save_episode", flaky)
    twin = make_brain(seed=15001, persist=True)
    for u in _lines(6):
        twin.respond(u, human=False)
    fail["on"] = True
    twin.correct(_lines(1)[0], "MEMORY")
    fail["on"] = False
    twin.respond(_lines(1)[0], human=False)
    twin._enter_wake()
    assert twin.brain._ixn._unjournaled_refused == 1
    with brain() as restored:
        assert _walk(restored.brain._ixn) == _walk(twin.brain._ixn)
    twin.close()


# ---- the one boot session (Codex 13; dated amendment 2026-10-04 with R1's D8) --------------------


def test_a_boot_writing_only_lived_episodes_still_advances_the_session():
    home.save_episode({"kind": "visit", "who": "a", "session": "1"})
    with brain() as b:
        assert b._session == 2
        b.respond(_lines(1)[0], human=False)
        home.save_episode({"kind": "visit", "who": "b", "session": str(b._session)})
        b.respond(_lines(1, start=1)[0], human=False)
        sessions = {e["session"] for e in home.load_episodes(all_kinds=True)[1:] if "session" in e}
        assert sessions == {"2"}  # learner event, lived episode, learner event: one session


def _turn(seq, **kw):
    e = {
        "kind": "turn",
        "event_id": f"1-{seq}",
        "stream": "chat",
        "session": "1",
        "seq": str(seq),
        "source": f"line number {seq}",
        "target": "GREET",
        "provenance": "self",
        "encoder": "text_features n_in=52",
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
    }
    e.update(kw)
    return e


@pytest.mark.parametrize(
    "roles, redone, refused",
    [
        (
            None,
            2,
            {"grown_version_unreconstructible": 1},
        ),  # no G3 port: that event refused, counted
        ({"memory"}, 1, {"memory_unit_unreconstructible": 2}),  # Codex 14: exact recovery STOPS
        ({"capacity"}, 3, {}),  # stimulus-pure capacity units keep the claim: redone
    ],
)
def test_the_grown_segment_gate_is_role_aware(roles, redone, refused):
    """cp3 #10: the frozen gate (2.1 + 2.12 Codex 14), not a blanket stop on any grown_version."""
    lrn = ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001)
    if roles is not None:
        lrn.unit_roles = lambda version: roles
    report = lrn.hydrate([_turn(1), _turn(2, grown_version="v1"), _turn(3)])
    assert report["redone"] == redone and report["refused"] == refused


#: what the stub's step() reports and its sleep event carries: the digests and the progress slots
_SLEEP_SLOTS = {
    **{k: "a" * 64 for k in le.SLEEP_DIGESTS},
    "drawn": "none",
    "presentations_spent": "0",
}


class _SleepHook:
    """A stand-in night-redo hook whose step() really mutates the learner (an RNG draw and an
    authority write) before it ends in the chosen way, so a missing rollback is visible."""

    def __init__(self, lrn, mode):
        self.lrn, self.mode, self.restored, self.state = lrn, mode, 0, []

    def snapshot(self):
        return list(self.state)

    def restore(self, snap):
        self.state[:] = snap
        self.restored += 1

    def step(self):
        self.lrn.rng.random()
        self.lrn._authority["slept"] = "GREET"
        self.state.append("ran")
        if self.mode == "raise":
            raise ValueError("non-finite checkpoint float")
        if self.mode == "empty":
            return {}
        return _SLEEP_SLOTS


@pytest.mark.parametrize(
    "mode, refused",
    [
        ("raise", "step_error"),  # panel M1: an exception inside the night
        ("empty", "bad_digests"),  # panel m1: a digest dict that checks nothing
        ("match", None),  # control: the same hook with matching digests IS redone
    ],
)
def test_a_failing_sleep_redo_rolls_back_the_whole_night(mode, refused):
    """Panel M1 + m1 (2026-10-07): any failure while re-executing a sleep tick -- an exception in
    the step or its digests, or a digest set that is not exactly SLEEP_DIGESTS -- takes the same
    atomic rollback as a mismatch: learner and hook back to before the first sleep event."""
    ref = ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001)
    ref.hydrate([_turn(1)])
    lrn = ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001)
    hook = _SleepHook(lrn, mode)
    sleep_event = {"kind": "sleep", "event_id": "1-2", **_SLEEP_SLOTS}
    report = lrn.hydrate([_turn(1), sleep_event, _turn(3)], sleep=hook)
    if refused is None:
        assert report["sleep_redone"] == 1 and report["sleep_refused"] == {} and hook.restored == 0
        assert lrn.rng.getstate() != ref.rng.getstate()  # the step's draw stands: not vacuous
        return
    assert report["sleep_redone"] == 0 and report["redone"] == 1
    assert report["sleep_refused"] == {refused: 1, "unprocessed": 1}
    assert hook.restored == 1 and hook.state == []
    assert "slept" not in lrn._authority
    assert lrn.rng.getstate() == ref.rng.getstate()
    assert _walk(lrn) == _walk(ref)


def _stacked_learner():
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    stack = PlasticityRuleStack(n_neurons=len(_IXN_INTENTS), seed=15001)  # as Brain attaches it
    return ixn.SpikingInteractionLearner(list(_IXN_INTENTS), 52, seed=15001, stack=stack), stack


def test_a_rolled_back_night_returns_lazily_built_cells_to_absent():
    """Panel M4 (2026-10-07): a cell the plasticity stack builds lazily AFTER the snapshot (a
    response first taught during the night) must go back to absent on rollback; the loader used to
    refuse it ("checkpoint object replaced by null") in the middle of the restore."""
    lrn, stack = _stacked_learner()
    before = _walk(lrn)
    snap = lrn._snapshot()
    stack._meta._ensure(3)  # the real lazy builder: a cell the snapshot did not have
    assert stack._meta._bcm[3] is not None
    lrn._restore_snapshot(snap)
    assert stack._meta._bcm[3] is None
    assert _walk(lrn) == before


def test_a_checkpoint_that_nulls_a_non_lazy_object_is_still_refused():
    """Control for M4's fix: only the declared lazy classes may return to absent. Nulling any other
    object -- here the BCM meta gate itself -- is still a corrupt checkpoint and is refused."""
    lrn, _ = _stacked_learner()
    state = lrn.state_dict()
    assert _null_first(state, "_BCMMetaGate")  # the planted corruption really landed
    with pytest.raises(ValueError, match="replaced by null"):
        lrn.load_state_dict(state)


def _null_first(node, cls_suffix):
    """Replace the first encoded object whose class ends with `cls_suffix` (a dict value or a list
    element) by null in the checkpoint tree. True if one was planted."""
    items = (
        node.items()
        if isinstance(node, dict)
        else enumerate(node)
        if isinstance(node, list)
        else ()
    )
    for key, value in list(items):
        if isinstance(value, dict) and str(value.get("__cls__", "")).endswith(cls_suffix):
            node[key] = None
            return True
        if _null_first(value, cls_suffix):
            return True
    return False


def test_a_checkpoint_that_nulls_a_synapse_inside_a_built_cascade_is_refused():
    """Fold panel F2 (2026-10-07): only a BCM cell is legitimately absent. A Benna-Fusi cascade ROW
    is lazy (None until built, and a row's list -> None already passes), but the synapses inside a
    built row never are: nulling one is a corrupt checkpoint, refused -- not accepted and left to
    crash the next relax()."""
    lrn, stack = _stacked_learner()
    stack._cons._ensure(0, list(lrn.neurons[0].w))  # the real lazy builder: one built row
    state = lrn.state_dict()
    assert _null_first(state, "BennaFusiSynapse")  # one synapse inside that row
    with pytest.raises(ValueError, match="replaced by null"):
        lrn.load_state_dict(state)


def test_a_null_synapse_is_refused_even_when_the_destination_row_is_cold():
    """Fold panel 2, F2 (2026-10-07): the refusal must not depend on the destination. Restoring the
    same corrupt row into a fresh stack whose _cas[0] was never built (a restart's case) is refused
    too -- not accepted and left to crash relax()/consolidate()."""
    built, stack = _stacked_learner()
    stack._cons._ensure(0, list(built.neurons[0].w))
    state = built.state_dict()
    assert _null_first(state, "BennaFusiSynapse")
    cold, cold_stack = _stacked_learner()
    assert cold_stack._cons._cas[0] is None  # the destination row really is cold
    with pytest.raises(ValueError, match="replaced by null"):
        cold.load_state_dict(state)


def test_allow_instrument_is_refused_through_an_alias_of_the_production_lake(tmp_path, monkeypatch):
    """cp3 #12: a junction (or symlink) alias of the production lake must not bypass the
    allow_instrument refusal. The 'production' lake here is a stand-in under tmp_path; the live lake
    is never touched."""
    import os
    import sys

    real_dir = tmp_path / "prod"
    real_dir.mkdir()
    (real_dir / "brain_lake.bin").write_bytes(b"")
    alias = tmp_path / "alias"
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(real_dir), str(alias))
    else:
        os.symlink(real_dir, alias, target_is_directory=True)
    monkeypatch.setattr(
        le, "_production_lake", lambda: os.path.normcase(str(real_dir / "brain_lake.bin"))
    )
    with pytest.raises(ValueError, match="production"):
        le.read_learner_events(
            ("turn",), path=str(real_dir / "brain_lake.bin"), allow_instrument=True
        )
    with pytest.raises(ValueError, match="production"):
        le.read_learner_events(("turn",), path=str(alias / "brain_lake.bin"), allow_instrument=True)
    other = tmp_path / "other.bin"
    other.write_bytes(b"")
    assert le.read_learner_events(("turn",), path=str(other), allow_instrument=True) == ([], {})


@pytest.mark.parametrize("slot", ["session", "seq"])
def test_a_unicode_digit_identity_is_refused_not_fatal(slot):
    """cp3 #3: '²' passes str.isdigit() but int() refuses it. A planted event with such a session or
    seq must be ONE refusal (bad_identity), the boot counter must ignore it, and a brain must start
    and journal turns."""
    good = {
        "kind": "turn",
        "event_id": "1-1",
        "stream": "chat",
        "session": "1",
        "seq": "1",
        "source": "a line",
        "target": "GREET",
        "provenance": "self",
        "encoder": "text_features n_in=52",
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
    }
    home.save_episode(good)
    bad = dict(good, source="another line", **{slot: "²"})
    bad["event_id"] = f"{bad['session']}-{bad['seq']}"
    home.save_episode(bad)
    events, refusals = le.read_learner_events(("turn",))
    assert [e["event_id"] for e in events] == ["1-1"] and refusals == {"bad_identity": 1}
    assert home.next_session() == 2
    with brain() as b:
        assert b._session == 2
        b.respond(_lines(1)[0], human=False)
        assert b.brain._ixn._unjournaled_refused == 0


def test_red_counting_learner_events_only_reuses_a_lived_boot():
    """The red arm of the check above: a counter over learner events alone gives boot 2 the number
    a lived-episodes-only boot 1 already used."""
    home.save_episode({"kind": "visit", "who": "a", "session": "1"})
    learner_only = 1 + max(
        (
            int(e["session"])
            for e in home.load_episodes(all_kinds=True)
            if e.get("kind") in home.LEARNER_EVENT_KINDS
        ),
        default=0,
    )
    assert learner_only == 1 and home.next_session() == 2


def test_red_calling_next_session_per_write_splits_one_boot():
    with brain() as b:
        b.respond(_lines(1)[0], human=False)
        assert home.next_session() == b._session + 1  # a per-write call would have moved on


def test_the_campaign_scorer_fires_its_own_reds():
    """The instrument's scorer (instruments/replay_hydration.py) on synthetic records: equal records
    compare equal; a 1-ulp weight, a swapped ring entry and a dirty chronology are flagged; an I_K2
    equal to its twin marks that seed INVALID; a red that never fires reds R2-c3."""
    from snn_data_lake.instruments import replay_hydration as rh

    rh._selfcheck()


_DIGEST = "ab" * 32


def _ctxread(seq, **kw):
    e = _turn(seq, kind="ctxread", episode_id="1", turn_index="0", grown_version="123")
    for slot in ("source", "target", "provenance"):
        del e[slot]
    e.update(encoded_ranks_digest=_DIGEST)
    e.update(kw)
    return e


def test_ctxread_rows_share_the_boot_counter_and_never_enter_replay_or_recall():
    """G3's context-read journal (g3-growth-loop.md state-branch amendment): one row per stepped
    turn, written through the brain's sink with the boot's session and the one learner counter.
    The teach/turn reader never returns it, and the lake's default episode load never shows it."""
    with brain() as b:
        b.respond(_lines(1)[0], human=False)
        eid = b._record_ctxread("1", "0", _DIGEST, "123")
        b.respond(_lines(2)[1], human=False)
        assert eid == f"{b._session}-2"
        rows, refusals = le.read_learner_events(("ctxread",))
        assert refusals == {} and [r["event_id"] for r in rows] == [eid]
        assert (rows[0]["split"], rows[0]["valid"], rows[0]["session"]) == (
            "train",
            "1",
            str(b._session),
        )
        events, _ = le.read_learner_events(("teach", "turn"))
        assert [e["seq"] for e in events] == ["1", "3"]
        assert all(e.get("kind") != "ctxread" for e in home.load_episodes())
        assert not home.is_autobiographical_episode(rows[0])


@pytest.mark.parametrize(
    "bad, reason",
    [
        ({"encoded_ranks_digest": "AB" * 32}, "bad_identity"),
        ({"encoded_ranks_digest": "ab" * 31}, "bad_identity"),
        ({"turn_index": "x"}, "bad_identity"),
        ({"grown_version": "\u00b2"}, "bad_identity"),
        ({"episode_id": ""}, "missing_slot"),
        ({"split": "heldout"}, "heldout"),
        ({"valid": "0"}, "invalid"),
    ],
)
def test_ctxread_reader_refuses_each_planted_defect_and_returns_the_clean_row(bad, reason):
    with home.throwaway_home():
        for e in (_ctxread(1), _ctxread(2, **bad)):
            assert home.save_episode(e)
        rows, refusals = le.read_learner_events(("ctxread",))
        assert [r["event_id"] for r in rows] == ["1-1"]
        assert refusals == {reason: 1}


def test_ctxread_missing_digest_slot_is_refused():
    with home.throwaway_home():
        e = _ctxread(1)
        del e["encoded_ranks_digest"]
        assert home.save_episode(e)
        rows, refusals = le.read_learner_events(("ctxread",))
        assert rows == [] and refusals == {"missing_slot": 1}
