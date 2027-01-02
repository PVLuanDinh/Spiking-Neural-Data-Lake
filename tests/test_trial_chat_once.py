"""Ruling 4D's place of checking (A+B 2026-12-28): a trial checks the chat learner and WHICH saved
states it holds around every op, and the saved states' CONTENTS after the first op of a kind, after
an admission, before the exam, and before a commit or a discard. Constructed fixtures only."""

import copy
import hashlib
import json
import marshal
from types import SimpleNamespace

import pytest
import test_core_wiring as cw
from test_core_wiring import ONE, SEED, THREE, TWO, ready  # noqa: F401
from test_core_wiring import few_exam_texts as few_exam_texts  # noqa: PLC0414
from test_core_wiring import small as small  # noqa: PLC0414
from test_core_wiring import small_brain as small_brain  # noqa: PLC0414
from test_g9_posed_actor import _bind
from test_g9_trial_door import _commit_body, _posed_events, _teach_value
from test_r2_replay_hydration import _private_brain

from snn_data_lake.engine import brain as brain_module
from snn_data_lake.engine.learner_records import chat_snapshot, share_plan
from snn_data_lake.instruments import replay_hydration
from snn_data_lake.readout.posed_problem import PosedRefused

pytestmark = pytest.mark.pool


def _plant(brain, monkeypatch, at, harm):
    """`harm()` runs inside the trial's op number `at` (0 = the first)."""
    real, n = brain._g9_door, iter(range(10**6))

    def door(value, *, ticket=None, mode):
        answer = real(value, ticket=ticket, mode=mode)
        if mode == "trial" and next(n) == at:
            harm()
        return answer

    monkeypatch.setattr(brain, "_g9_door", door)


def _in_place(brain):
    chat = brain.brain._ixn
    return lambda: chat._g9_carriers["ii.xor"].__setitem__("clock", "moved")


def _void(brain, rows, call, *args):
    with pytest.raises(PosedRefused, match="G9_TRIAL_VOID"):
        call(*args)
    assert brain._r2_fault is not None and brain._g9_trial is None
    assert len(_posed_events()) == rows


@pytest.fixture
def opened():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        brain._g9_trial_open("ii.xor")
        yield brain, _teach_value(actor), len(_posed_events())


def test_a_later_lesson_reads_no_saved_state(opened, monkeypatch):
    brain, lesson, _ = opened
    brain._g9_trial_apply(lesson)
    states, real, seen = brain.brain._ixn._g9_carriers, brain._g9_sha, []
    monkeypatch.setattr(brain, "_g9_sha", lambda tree: seen.append(tree) or real(tree))
    brain._g9_trial_apply(lesson)
    assert seen and not any(tree is state for tree in seen for state in states.values())
    assert not any("ii.xor" in json.dumps(tree, default=repr) for tree in seen)
    seen.clear()
    brain._g9_trial_check_states()
    assert any(tree is states["ii.xor"] for tree in seen)


def test_the_first_op_of_a_kind_that_edits_a_saved_state_is_void_at_once(opened, monkeypatch):
    brain, lesson, rows = opened
    _plant(brain, monkeypatch, 0, _in_place(brain))
    _void(brain, rows, brain._g9_trial_apply, lesson)


@pytest.mark.parametrize("change", ["replaced", "removed", "added"])
def test_an_op_that_changes_which_states_there_are_is_void_at_once(opened, monkeypatch, change):
    brain, lesson, rows = opened
    states = brain.brain._ixn._g9_carriers

    def harm():
        if change == "replaced":
            states["ii.xor"] = copy.deepcopy(states["ii.xor"])
        elif change == "removed":
            del states["ii.xor"]
        else:
            states["ii.new"] = {}

    _plant(brain, monkeypatch, 1, harm)
    brain._g9_trial_apply(lesson)
    _void(brain, rows, brain._g9_trial_apply, lesson)


@pytest.mark.parametrize("end", ["commit", "discard", "exam", "chat"])
def test_a_later_in_place_edit_is_void_before_any_row(opened, monkeypatch, end):
    """Also when a chat lesson puts new states there first: the old ones are read before that."""
    brain, lesson, rows = opened
    _plant(brain, monkeypatch, 1, _in_place(brain))
    brain._g9_trial_apply(lesson)
    brain._g9_trial_apply(lesson)
    if end == "commit":
        _void(brain, rows, brain._g9_trial_commit, _commit_body())
    elif end == "discard":
        _void(brain, rows, brain._g9_trial_discard)
    elif end == "exam":
        _void(brain, rows, brain._g9_trial_check_states)
    else:
        brain.brain._ixn._g9_carriers = brain._g9_carrier_map(brain._g9_actors)
        _void(brain, rows, brain._g9_trial_apply, lesson)


def test_new_states_from_a_chat_lesson_keep_the_trial(opened):
    brain, lesson, _ = opened
    brain._g9_trial_apply(lesson)
    brain.brain._ixn._g9_carriers = brain._g9_carrier_map(brain._g9_actors)
    brain._g9_trial_apply(lesson)
    brain._g9_trial_commit(_commit_body())
    assert brain._r2_fault is None


def test_a_trial_without_a_reference_is_refused(opened):
    brain, lesson, _ = opened
    del brain._g9_trial["chat"]
    with pytest.raises(PosedRefused, match="G9_NO_REFERENCE"):
        brain._g9_trial_apply(lesson)


def test_the_live_repeat_and_the_recheck_look_at_the_states_too(opened, monkeypatch):
    brain, lesson, rows = opened
    brain._g9_trial_discard()
    _plant(brain, monkeypatch, 1, _in_place(brain))
    _void(brain, rows, brain._g9_live_repeat, "ii.xor", ("ii.xor",), [lesson, lesson])


# ---- practice in pieces: ticks inside an op and between two ops of a commit's rehearsal ----
def _tick(brain, seen=None):
    """What a tick with a chat lesson leaves: new saved states with the committed contents."""

    def rest():
        brain.brain._ixn._g9_carriers = brain._g9_carrier_map(brain._g9_actors)
        if seen is not None:
            seen.append(brain._g9_trial["chat"])

    return rest


@pytest.mark.parametrize("harm", [None, "edited", "replaced"])
def test_a_stop_inside_an_op_takes_the_ticks_states_but_not_the_ops(opened, monkeypatch, harm):
    brain, lesson, rows = opened
    states = brain.brain._ixn._g9_carriers
    brain._practice_rest = _tick(brain, seen := [])

    def inside():
        if harm == "edited":
            states["ii.xor"]["clock"] = "moved"
        elif harm == "replaced":
            states["ii.xor"] = copy.deepcopy(states["ii.xor"])
        brain._g9_rest_inside()

    _plant(brain, monkeypatch, 1, inside)
    brain._g9_trial_apply(lesson)
    if harm is not None:
        _void(brain, rows, brain._g9_trial_apply, lesson)
        return
    brain._g9_trial_apply(lesson)
    assert len(seen) == 1 and brain._g9_trial["chat"] is not seen[0]
    brain._g9_trial_commit(_commit_body())
    assert brain._r2_fault is None


@pytest.mark.parametrize("harm", [None, "edited", "replaced", "raises"])
@pytest.mark.parametrize("at", [2, 3])
def test_a_rehearsal_is_checked_before_the_commits_first_row(opened, monkeypatch, harm, at):
    """The trial's two lessons are ops 0 and 1, the rehearsal's are 2 and 3; ticks follow each."""
    brain, lesson, rows = opened
    brain._practice_rest = _tick(brain)

    def plant():
        states = brain.brain._ixn._g9_carriers
        if harm == "replaced":
            states["ii.xor"] = copy.deepcopy(states["ii.xor"])
        elif harm is not None:
            states["ii.xor"]["clock"] = "moved"
        if harm == "raises":
            raise RuntimeError("planted")

    _plant(brain, monkeypatch, at, plant)
    brain._g9_trial_apply(lesson)
    brain._g9_trial_apply(lesson)
    brain._practice_rest()  # a tick during the exam, before the rehearsal
    if harm is None:
        brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is None
    else:
        _void(brain, rows, brain._g9_trial_commit, _commit_body())


def test_an_edit_before_a_tick_after_the_last_lesson_is_void_before_the_first_row(opened):
    brain, lesson, rows = opened
    brain._practice_rest = _tick(brain)
    brain._g9_trial_apply(lesson)
    brain._g9_trial_apply(lesson)
    brain.brain._ixn._g9_carriers["ii.xor"]["clock"] = "moved"
    brain._practice_rest()  # its new states cover the edit; the trial still holds the old ones
    _void(brain, rows, brain._g9_trial_commit, _commit_body())


def test_a_rehearsals_edit_shows_when_no_stop_brings_new_states(opened, monkeypatch):
    brain, lesson, rows = opened
    states = brain.brain._ixn._g9_carriers
    brain._practice_rest = lambda: None
    _plant(brain, monkeypatch, 3, lambda: states["ii.xor"].update(clock="moved"))
    brain._g9_trial_apply(lesson)
    brain._g9_trial_apply(lesson)
    _void(brain, rows, brain._g9_trial_commit, _commit_body())


# ---- whole problems ----
@pytest.mark.parametrize("error", [PosedRefused, RuntimeError, MemoryError])
def test_an_edit_before_a_lesson_that_raises_is_void_too(opened, monkeypatch, error):
    """Reviewer F: a raise inside an op drops the trial, so no discard would read the states."""
    brain, lesson, rows = opened
    _plant(brain, monkeypatch, 1, _in_place(brain))
    brain._g9_trial_apply(lesson)
    brain._g9_trial_apply(lesson)
    actor = brain._g9_trial["actors"]["ii.xor"]
    monkeypatch.setattr(actor, "apply", lambda *a, **kw: (_ for _ in ()).throw(error("planted")))
    _void(brain, rows, brain._g9_trial_apply, lesson)


def test_a_lesson_that_raises_with_every_state_whole_keeps_its_own_error(opened, monkeypatch):
    brain, lesson, _ = opened
    actor = brain._g9_trial["actors"]["ii.xor"]
    monkeypatch.setattr(actor, "apply", lambda *a, **kw: (_ for _ in ()).throw(ValueError("mine")))
    with pytest.raises(ValueError, match="mine"):
        brain._g9_trial_apply(lesson)
    assert brain._r2_fault is None and brain._g9_trial is None


def test_an_edit_in_the_middle_of_an_attempt_is_void_before_its_exam(ready, monkeypatch):  # noqa: F811
    """A second problem's first trial; its fifth lesson edits the solved problem's saved state."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    exams, real, chat = [], Adapter.exam, ready.brain._ixn
    monkeypatch.setattr(Adapter, "exam", lambda self: exams.append(self.problem.id) or real(self))
    _plant(ready, monkeypatch, 4, lambda: chat._g9_carriers[ONE].__setitem__("clock", "moved"))
    assert cw.teach(ready, TWO, SEED).reason == "refused"
    assert "edited a saved problem" in ready._r2_fault["cause"]
    assert exams == [] and cw._rows(ready) == []


def test_no_writer_edits_a_saved_state_in_place(ready, monkeypatch):  # noqa: F811
    """What makes the check right: whoever changes a saved state puts a new object there. Every map
    the chat learner is given in the life of three problems, with chat, keeps its contents."""
    learner, held = type(ready.brain._ixn), []

    class Watched:
        def __get__(self, chat, owner=None):
            return self if chat is None else chat.__dict__["_g9_carriers"]

        def __set__(self, chat, value):
            chat.__dict__["_g9_carriers"] = value
            if chat is ready.brain._ixn:
                held.extend((s, ready._g9_sha(s)) for s in value.values())

    monkeypatch.setattr(learner, "_g9_carriers", Watched(), raising=False)
    ready.brain.teach("a chat lesson", "GREET")
    assert cw.teach(ready, TWO, SEED).state == "SOLVED"
    ready.brain.teach("another", "GREET")
    assert cw.teach(ready, THREE, SEED, core=cw.CORE).state == "SOLVED"
    ready.brain._ixn._g9_carriers = ready.brain._ixn._g9_carriers
    assert len(held) > 6 and all(ready._g9_sha(s) == was for s, was in held)


def test_a_void_discard_still_settles_the_held_ticket(monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    def void():
        raise PosedRefused("G9_TRIAL_VOID: planted")

    trial, settled = object(), []
    owner = SimpleNamespace(_g9_trial=trial, _g9_trial_discard=void)
    adapter = object.__new__(Adapter)
    adapter._trial, adapter._engine_binding = trial, {"owner": owner}
    monkeypatch.setattr(Adapter, "_settle_ticket", lambda self: settled.append(1))
    with pytest.raises(PosedRefused, match="planted"):
        adapter.trial_discard()
    assert adapter._trial is None and settled == [1]


def _swapped(bound):
    """Another plan in the place of the bound one, which refuses an edit: two epochs swapped."""
    plan = bound["schedule"]
    with pytest.raises(TypeError, match="never edited"):
        plan[0], plan[1] = plan[1], plan[0]
    bound["schedule"] = [list(plan[1]), list(plan[0]), *plan[2:]]
    share_plan({"engine_binding": bound})
    assert type(bound["schedule"]) is type(plan) and bound["schedule"] != plan


@pytest.mark.parametrize("change", ["plan saved", "plan live", "projections"])
def test_another_plan_or_an_edited_projection_voids_the_trial(ready, change):  # noqa: F811
    """The chat learner holds the live actor's own plan and projections, and a trial looks at them
    there: at the plan by the digest it carries, at everything else in full."""
    brain = ready
    brain._g9_trial_open(ONE)
    live = brain._g9_actors[ONE].factory["engine_binding"]
    saved = brain.brain._ixn._g9_carriers[ONE]["factory"]["engine_binding"]
    assert saved["schedule"] is live["schedule"] and saved["projections"] is live["projections"]
    brain._g9_trial_check_states()
    if change == "projections":
        live["projections"].update(probe=1)
    else:
        _swapped(saved if change == "plan saved" else live)
    with pytest.raises(PosedRefused, match="G9_TRIAL"):
        brain._g9_trial_commit(_commit_body(ONE))


def test_no_check_of_a_trial_reads_a_bound_plan_again(ready, monkeypatch):  # noqa: F811
    """Each remembered problem's plan is over nine tenths of its saved state (2027-01-02)."""
    from snn_data_lake.readout import posed_problem as pp

    brain, real, sizes = ready, marshal.dumps, []
    plan = brain._g9_actors[ONE].factory["engine_binding"]["schedule"]
    assert plan.digest == hashlib.sha256(repr(json.loads(json.dumps(plan))).encode()).hexdigest()
    found = []

    def dumps(tree, *version):
        found.append(_holds(tree, plan))
        sizes.append(1)
        return real(tree, *version)

    for module in (brain_module, pp):
        monkeypatch.setattr(module, "marshal", SimpleNamespace(dumps=dumps))
    brain._g9_trial_open(ONE)
    brain._g9_trial_check_states()
    brain._g9_trial_discard()
    assert len(sizes) > 5 and not any(found)


def test_the_chat_learner_goes_back_in_a_brain_that_holds_a_bound_plan(ready):  # noqa: F811
    brain = ready
    chat = brain.brain._ixn
    plan = chat._g9_carriers[ONE]["factory"]["engine_binding"]["schedule"]
    was, before = json.dumps(chat_snapshot(chat)), brain._r2_snapshot(chat)
    brain.brain.teach("a chat lesson", "GREET")
    assert json.dumps(chat_snapshot(chat)) != was
    brain._r2_restore(chat, before)
    assert json.dumps(chat_snapshot(brain.brain._ixn)) == was
    back = brain.brain._ixn._g9_carriers[ONE]["factory"]["engine_binding"]["schedule"]
    assert back is plan is brain._g9_actors[ONE].factory["engine_binding"]["schedule"]
    probe = replay_hydration._bout_probe(brain)  # a bout's witness reads such a learner too
    assert replay_hydration._bout_check(brain, probe, None)["cache_equal"]


def _holds(tree, plan):
    if tree is plan:
        return True
    parts = tree.values() if type(tree) is dict else tree if type(tree) in (list, tuple) else ()
    return any(_holds(x, plan) for x in parts)


def _epochs(value):
    return len(value["factory"]["engine_binding"]["schedule"])


def test_a_bind_value_with_another_plan_is_checked_again(ready, monkeypatch):  # noqa: F811
    from snn_data_lake.readout import posed_problem as pp

    factory = copy.deepcopy(ready._g9_actors[ONE].factory)
    value = {"op": "bind", "problem_id": ONE, "factory": factory}
    checked, real = [], pp.posed_source
    monkeypatch.setattr(pp, "_BOUND", {})
    monkeypatch.setattr(pp, "_PLANS", {})
    monkeypatch.setattr(pp, "posed_source", lambda v: checked.append(_epochs(v)) or real(v))
    pp._bind_checked(value), pp._bind_checked(value)
    whole = _epochs(value)
    assert checked == [whole] and whole > 1
    other = {**value, "factory": {**factory, "seed": factory["seed"] + 1}}
    pp._bind_checked(other)  # new content beside a plan that passed: read with its first epoch
    assert checked == [whole, 1] and _epochs(other) == whole
    with pytest.raises(PosedRefused, match="an int factory seed"):
        pp._bind_checked({**value, "factory": {**factory, "seed": "9"}})
    checked.clear()
    _swapped(factory["engine_binding"])
    pp._bind_checked(value), pp._bind_checked(value)
    assert checked == [whole]  # another plan: in full
    bad = [["no turn"]]
    for plan in ([bad], [list(factory["engine_binding"]["schedule"][0]), bad]):
        factory["engine_binding"]["schedule"] = plan
        share_plan(factory)
        for _ in range(2):  # a plan that was refused is not known the second time (reviewer E)
            with pytest.raises(PosedRefused, match="typed frozen engine schedule"):
                pp._bind_checked(value)


def test_a_slice_digest_is_the_full_texts_with_the_plan_written_once(ready, monkeypatch):  # noqa: F811
    """Its value goes into a commit's open row. One lesson that differs moves it."""
    import zlib

    actors, population = dict(ready._g9_actors), ready._g9_population
    bound, packed, real = actors[ONE].factory["engine_binding"], [], zlib.compress
    plan = bound["schedule"]

    def whole():
        tree = {p: ready._g9_renamed_state(a, {}) for p, a in actors.items()}
        tree["__population__"] = None if population is None else population.state()
        text = json.dumps(tree, sort_keys=True, separators=(",", ":"), default=repr)
        return hashlib.sha256(text.encode()).hexdigest()

    monkeypatch.setattr(zlib, "compress", lambda x, n: packed.append(x) or real(x, n))
    ready.__dict__.pop("_g9_slice_texts", None)
    seen = [ready._g9_slice_digest(actors, population)]
    assert seen[0] == whole()
    text = json.dumps(plan, sort_keys=True, separators=(",", ":")).encode()
    assert packed.count(text) == 1
    actors[ONE].reader.learner._last_drawn = ["x:0"]
    seen.append(ready._g9_slice_digest(actors, population))
    assert seen[1] == whole() and packed.count(text) == 1  # the same plan: not written out again
    epoch = [*plan[0][:-1], [["a word", *plan[0][-1][0][1:]], *plan[0][-1][1:]]]
    bound["schedule"] = [epoch, *plan[1:]]
    share_plan(actors[ONE].factory)
    seen.append(ready._g9_slice_digest(actors, population))
    assert seen[2] == whole()
    bound["schedule"] = plan
    _swapped(bound)
    seen.append(ready._g9_slice_digest(actors, population))
    assert seen[3] == whole() and len(set(seen)) == 4


def test_beside_a_bound_plan_every_other_field_is_still_read(ready, monkeypatch):  # noqa: F811
    from snn_data_lake.readout import posed_problem as pp

    saved = ready.brain._ixn._g9_carriers[ONE]
    chat, checked = ready._g9_chat_reference(), []
    monkeypatch.setattr(pp, "_BOUND", {})
    monkeypatch.setattr(pp, "posed_source", lambda v: checked.append(1))
    pp._bind_checked(saved), pp._bind_checked(saved)
    assert len(checked) == 1 and not ready._g9_chat_edited(chat)
    for n, (holder, name) in enumerate(((saved["factory"], "seed"), (saved, "clock")), 2):
        with monkeypatch.context() as m:
            m.setitem(holder, name, holder[name] + 1)
            pp._bind_checked(saved)
            assert len(checked) == n and ready._g9_chat_edited(chat), name
        assert not ready._g9_chat_edited(chat)


@pytest.mark.parametrize("part", ["schedule", "projections"])
def test_a_part_changed_between_two_trials_is_in_the_next_trials_digest(ready, part):  # noqa: F811
    """A commit's row never gives an older plan or projection."""
    brain = ready

    def opened_digest():
        brain._g9_trial_open(ONE)
        pids = brain._g9_trial["slice"]
        tree = {p: brain._g9_renamed_state(brain._g9_actors[p], {}) for p in pids}
        tree["__population__"] = brain._g9_population and brain._g9_population.state()
        text = json.dumps(tree, sort_keys=True, separators=(",", ":"), default=repr)
        assert brain._g9_trial["open_digest"] == hashlib.sha256(text.encode()).hexdigest()
        digest = brain._g9_trial["open_digest"]
        brain._g9_trial = None
        return digest

    before = opened_digest()
    bound = brain._g9_actors[ONE].factory["engine_binding"]
    _swapped(bound) if part == "schedule" else bound[part].update(probe=1)
    assert opened_digest() != before


def test_after_a_reopening_reader_and_saved_state_hold_one_plan(ready):  # noqa: F811
    """So the first trial of a new process sees another one too."""
    from test_r2_replay_hydration import _close_for_restart

    from snn_data_lake.instruments import growth_confirm as gc

    _close_for_restart(ready)
    brain = gc.make(SEED)
    try:
        for part in ("schedule", "projections"):
            live = brain._g9_actors[ONE].factory["engine_binding"][part]
            assert brain.brain._ixn._g9_carriers[ONE]["factory"]["engine_binding"][part] is live
        brain._g9_trial_open(ONE)
        brain._g9_trial_check_states()
        _swapped(brain.brain._ixn._g9_carriers[ONE]["factory"]["engine_binding"])
        with pytest.raises(PosedRefused, match="G9_TRIAL_VOID"):
            brain._g9_trial_commit(_commit_body(ONE))
    finally:
        _close_for_restart(brain)
