"""THE SAVE GUARD (docs/handoff/save-guard-0102/DESIGN-r2.md): a solved problem's learner that
changed without an act that may change it never replaces the good one in a save. Constructed homes,
seeds 0 and 9900, planted damage: bookkeeping, not a measure of learning."""

import json

import pytest
from test_g3_shared_home import ONE, SEED, TWO, _exams, _small
from test_g5_correction import FLIP, OTHER, PID, WHO, _answers, _solved
from test_night_practice import OLD, PASSES, _made, _night
from test_r2_replay_hydration import _close_for_restart, _private_brain
from test_r2_sleep_bout import STAGES
from test_relearn_posed import A, _again, _plant, _rows, two  # noqa: F401
from test_rule_correction import RULE, _new
from test_set_aside import _tried

from snn_data_lake.engine import brain as brain_module
from snn_data_lake.engine.staged_sleep_bout import run_bout
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import corrections
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.substrate import home

SAVE, FAULTS = "interaction_learner.json", "answers_put_back.json"


def _damage(actor):
    """Every answer weight turned around, as no act does it."""
    learner = actor.reader.learner
    for neuron in learner.neurons:
        neuron.w[:] = [-x for x in neuron.w]
    if hasattr(learner, "_vrls"):
        learner._vrls["w"] = [[-x for x in row] for row in learner._vrls["w"]]


def _stop(brain):
    brain.close()
    brain._r2_draft_closed = True


def _says(actor):
    return [actor.read_held(ep) for ep in actor.saved_episodes()]


def _saved_weights(saved, pid):
    """The answer weights of `pid` in a save, one list a label, to damage them there."""
    at = saved["tree"]["attrs"]["_g9_carriers"]["items"][pid]
    for key in ("reader", "learner", "state", "tree", "attrs"):
        at = at["items"][key]
    return [n["items"]["attrs"]["items"]["w"] for n in at["items"]["neurons"]]


def _save():
    return json.dumps(home.load_state(SAVE), sort_keys=True)


@pytest.fixture(params=[pp.READER_CODE_EVENT, pp.READER_CODE_VRLS])
def one(request):
    with _private_brain() as (brain, _):
        _solved(brain, PID, request.param)
        yield brain


@pytest.fixture
def nights(monkeypatch):
    """A brain that solved two problems, whose nights ask the old ones again."""
    _small(monkeypatch)
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(_practice())
        sh.mark(brain.grower.ledger)
        for pid in (ONE, TWO):
            sh.teach(brain, pid, SEED, **OLD)
        yield brain
        brain.close()


def _practice(*more):
    return sh.night_practice([ONE, TWO, *more], SEED, seals=True, **OLD)


@pytest.mark.parametrize(
    "sleep",
    [
        "after the save",
        "before it",
        "in stages",
        "after the damage is undone",
        "after a second damage",
    ],
)
def test_a_sleep_near_damage_is_redone_at_the_start_after_a_crash(one, sleep):
    """Another problem's lesson published the damaged learner; a sleep's digest mustn't read it."""
    actor = one._g9_actors[PID]
    good = _says(actor)
    assert one._flush_interaction_learner()
    _damage(actor)
    if sleep == "after a second damage":
        assert one._flush_interaction_learner()
        _damage(actor)
    _solved(one, OTHER, actor.reader.code, first=10)
    if sleep == "after the damage is undone":  # in the learner, not in what was published
        _damage(actor)
    if sleep == "after the save":
        assert one._flush_interaction_learner()
    if sleep == "after a second damage":  # learning closes before the sleep is in the journal
        with pytest.raises(RuntimeError, match="ANSWERS_PUT_BACK.*can't be put back"):
            one._r2_sleep_learning()
        assert not one._flush_interaction_learner()
    else:
        if sleep == "in stages":  # before the save too
            run_bout(one, STAGES, rng_seed=3)
        else:
            one._r2_sleep_learning()
        one._r2_close("killed", RuntimeError("killed"))
    assert one.state()["answers_put_back"]
    _close_for_restart(one)
    brain = _again(one)
    assert brain._r2_fault is None and _says(brain._g9_actors[PID]) == good
    brain.close()


def test_damage_before_a_stop_is_not_in_the_next_start(one):
    actor = one._g9_actors[PID]
    good, was = _says(actor), actor._learner_mark()
    assert one._flush_interaction_learner()
    _damage(actor)
    assert _says(actor) != good
    _stop(one)
    after = _again(one)
    try:
        actor = after._g9_actors[PID]
        assert _says(actor) == good and actor._learner_mark() == was
        (fault,) = after.state()["answers_put_back"]
        assert fault == home.load_state(FAULTS)[0] and fault["problem"] == PID
        assert fault["was"] != fault["now"] and fault["done"] == "put back"
        assert fault["numbers"] > 0 and fault["largest"] > 0
    finally:
        after.close()


@pytest.mark.parametrize("when", ["before the night", "after its question"])
def test_damage_around_a_night_is_not_in_the_next_start(nights, when):
    brain = nights
    good = {p: (_says(a), a._learner_mark()) for p, a in brain._g9_actors.items()}
    _night(brain)  # the first look, and a save at its end
    while brain._asleep:
        brain.tick()
    if when == "before the night":
        _damage(brain._g9_actors[ONE])
        _night(brain)
        assert "OLD_ANSWERS_LOST" in brain._practice_fault
    else:
        _night(brain)
        assert brain._practice_fault is None
        _damage(brain._g9_actors[ONE])
    _stop(brain)
    after = _made(None)
    try:
        assert {p: (_says(a), a._learner_mark()) for p, a in after._g9_actors.items()} == good
        assert [f["problem"] for f in after.state()["answers_put_back"]] == [ONE]
    finally:
        after.close()


def test_the_live_brain_is_healed_too_and_what_others_learned_is_saved(one):
    actor, good = one._g9_actors[PID], _says(one._g9_actors[PID])
    assert one._flush_interaction_learner()
    _solved(one, OTHER, actor.reader.code, first=10)
    other = one._g9_actors[OTHER]
    _damage(actor)
    assert one._flush_interaction_learner() and one._r2_fault is None
    assert _says(one._g9_actors[PID]) == good
    said, mark = _says(other), other._learner_mark()
    _stop(one)
    after = _again(one)
    try:
        assert _says(after._g9_actors[PID]) == good
        assert (_says(after._g9_actors[OTHER]), after._g9_actors[OTHER]._learner_mark()) == (
            said,
            mark,
        )
    finally:
        after.close()


def _relearned(brain, monkeypatch):
    _plant(monkeypatch)
    brain.relearn_posed(A)
    return A


def _corrected(brain):
    actor = brain._g9_actors[PID]
    turns = actor.saved_episodes()[3]
    row = brain.correct_posed(PID, turns, FLIP[_answers(brain, PID)[3]], **WHO)
    assert row["op"] == "correct"


def _keeps(brain, pid, boot):
    """What an act made is slept on and saved as it is, and the next start has it."""
    actor = brain._g9_actors[pid]
    mark = actor._learner_mark()
    assert brain._r2_sleep_learning()
    assert brain._flush_interaction_learner() and actor._learner_mark() == mark
    _stop(brain)
    after = boot()
    try:
        assert after._g9_actors[pid]._learner_mark() == mark
        assert "answers_put_back" not in after.state()
    finally:
        after.close()


def test_a_correction_stays(one):
    assert one._flush_interaction_learner()
    _corrected(one)
    _keeps(one, PID, lambda: _again(one))


@pytest.mark.parametrize("undo", [False, True])
def test_a_corrected_rule_and_its_undo_stay(monkeypatch, undo):
    monkeypatch.setattr(pp, "RULE_REST", 0.2)
    with _private_brain() as (brain, _):
        _solved(brain, PID, pp.READER_CODE_EVENT)
        assert brain._flush_interaction_learner()
        assert brain.correct_rule(PID, RULE, _new(brain), **WHO)["op"] == "correct_rule"
        if undo:
            assert brain._flush_interaction_learner()
            brain.undo_rule(PID, **WHO)
        _keeps(brain, PID, lambda: _again(brain))


def test_what_was_learned_again_stays(two, monkeypatch):  # noqa: F811
    brain, _ = two
    pid = _relearned(brain, monkeypatch)
    _keeps(brain, pid, lambda: _again(brain, multi_problem_port=True))


def test_damage_right_after_a_correction_leaves_the_corrected_answers(one):
    """No save has the corrected learner yet: learning closes and the journal repeats the act."""
    assert one._flush_interaction_learner()
    _corrected(one)
    actor, kept = one._g9_actors[PID], _save()
    good, mark = _says(actor), actor._learner_mark()
    _damage(actor)
    assert not one._flush_interaction_learner() and "ANSWERS_PUT_BACK" in one._r2_fault["cause"]
    assert _save() == kept and home.load_state(FAULTS)[-1]["done"] == "learning closed"
    _stop(one)
    assert _save() == kept
    after = _again(one)
    try:
        assert after._r2_fault is None
        assert (_says(after._g9_actors[PID]), after._g9_actors[PID]._learner_mark()) == (good, mark)
    finally:
        after.close()


def test_damage_before_the_first_save_after_a_solve_is_not_taken_for_good(one):
    """A1: the digest is taken at the solve, not at the first save after it."""
    _damage(one._g9_actors[PID])
    assert not one._flush_interaction_learner() and one._r2_fault is not None


def test_a_healthy_home_is_saved_as_without_the_guard(one, monkeypatch):
    assert one._flush_interaction_learner()
    guarded = _save()
    monkeypatch.setattr(one, "_answers_guard", lambda carriers: carriers)
    assert one._flush_interaction_learner() and _save() == guarded
    assert home.load_state(FAULTS) is None and "answers_put_back" not in one.state()


def test_a_damaged_last_save_closes_learning_and_stays(one):
    assert one._flush_interaction_learner()
    saved = home.load_state(SAVE)
    _saved_weights(saved, PID)[0][0] += 1.0
    home.save_state(SAVE, saved)
    before = _save()
    _damage(one._g9_actors[PID])
    assert not one._flush_interaction_learner() and one._r2_fault is not None
    _stop(one)
    assert _save() == before


def test_the_second_time_closes_learning_and_no_night_practises_after_the_first(nights):
    brain = nights
    _night(brain)
    actor = brain._g9_actors[ONE]
    _damage(actor)
    while brain._asleep:  # it wakes, and saves
        brain.tick()
    assert brain._r2_fault is None and "ANSWERS_PUT_BACK" in brain._practice_fault
    _damage(brain._g9_actors[TWO])
    assert brain._flush_interaction_learner()  # another problem's first time
    _damage(brain._g9_actors[ONE])
    assert not brain._flush_interaction_learner() and brain._r2_fault is not None
    assert [f["done"] for f in home.load_state(FAULTS)] == ["put back"] * 2 + ["learning closed"]
    _stop(brain)
    after = _made(_practice())
    try:
        assert after._r2_fault is None and after._practice_fault is None
        _damage(after._g9_actors[ONE])
        assert after._flush_interaction_learner()  # a new run counts anew
        assert len(after.state()["answers_put_back"]) == 4
    finally:
        after.close()


def test_one_put_back_after_the_look_ends_the_night_before_anything_new(nights, monkeypatch):
    brain = nights
    real = brain.keep_answers

    def keep():
        _damage(brain._g9_actors[ONE])
        real()

    monkeypatch.setattr(brain, "keep_answers", keep)
    begun = []
    monkeypatch.setattr(sh, "teach", lambda *a, **k: begun.append(a[1]))
    monkeypatch.setattr(brain, "_night_practice", _practice("gs.t2.p4.2"))
    _night(brain)
    assert "ANSWERS_PUT_BACK" in brain._practice_fault and not begun
    assert home.load_state(home.KEPT_SAVE) is None


def test_a_damaged_learner_is_put_back_and_not_set_aside(nights):
    brain, actor = nights, nights._g9_actors[ONE]
    good = _says(actor)
    assert brain._flush_interaction_learner()
    _damage(actor)
    with pytest.raises(PosedRefused, match="ASIDE_NOT_REFUSED"):
        brain.set_aside(ONE, f"{ONE}: I know it may stay lost")
    assert _says(brain._g9_actors[ONE]) == good


def _seqs():
    got = [home._unpack_state(p) for p in home._log().replay() if p[:1] == home._T_STATE]
    return [seq for name, seq, _ in got if name == SAVE.encode()]


def test_the_clean_up_keeps_the_save_of_the_last_clean_look(nights):
    brain = nights
    _night(brain)
    first = home.load_state(home.KEPT_SAVE)
    assert first["name"] == SAVE and first["seq"] in _seqs()
    log = home.KnowledgeLog()
    for k in range(3):  # later saves, each with something new
        home.save_state(SAVE, {"later": k})
    log.consolidate(log.replay())
    assert _seqs() == [first["seq"], first["seq"] + 3]
    assert home.load_state_at(SAVE, first["seq"])["tree"]
    home.save_state(home.KEPT_SAVE, {**first, "seq": first["seq"] + 3})
    log.consolidate(log.replay())
    assert _seqs() == [first["seq"] + 3]


def _turned(brain):
    """The running pool's input weights turned around: its readers are misled, and none is damaged.
    (A shared unit can't be damaged unseen: each read checks it against its birth row.)"""
    brain.reservoir.w_in[:] *= -1


def _lost(brain):
    """A problem that lost saved texts its solve had."""
    return next(p for p in (ONE, TWO) if brain._answers_gone(p))


def test_one_that_a_damaged_pool_misleads_is_not_set_aside_while_the_kept_save_answers(
    nights,
):
    brain = nights
    _night(brain)
    kept = home.load_state(home.KEPT_SAVE)
    while brain._asleep:
        brain.tick()
    _turned(brain)
    _night(brain)
    assert "OLD_ANSWERS_LOST" in brain._practice_fault
    assert home.load_state(home.KEPT_SAVE) == kept  # no clean look, so the older one stays
    pid = _lost(brain)
    said = f"{pid}: I know it may stay lost."
    pool = brain.reservoir
    with pytest.raises(PosedRefused, match=f"ASIDE_KEPT_SAVE: .*{pid}.* 0.0 days, 0 lessons"):
        brain.set_aside(pid, said)
    assert brain.reservoir is pool and pid in brain._g9_actors and brain._r2_fault is None
    saved = home.load_state_at(SAVE, kept["seq"])  # and with the kept save damaged too
    for w in _saved_weights(saved, pid):
        w[:] = [-x for x in w]
    home.save_state(SAVE, saved)
    home.save_state(home.KEPT_SAVE, {**kept, "seq": _seqs()[-1]})
    row = brain.set_aside(pid, said)
    assert "the kept save lost them too" in row["last"]


@pytest.mark.parametrize("changed", ["reader", "pool"])
def test_a_kept_save_of_other_code_is_not_called_lost(nights, monkeypatch, changed):
    """Changed source files alone can change the probe's answers (F), or only the saved texts' (E),
    with every weight whole."""
    brain = nights
    _night(brain)
    kept = home.load_state(home.KEPT_SAVE)
    saved = home.load_state_at(SAVE, kept["seq"])
    for pid in (ONE, TWO):
        reader = saved["tree"]["attrs"]["_g9_carriers"]["items"][pid]["items"]["reader"]["items"]
        files = reader["source_receipt"]["items"]
        files[next(f for f in files if "recurrent_pool" in f)] = "0" * 64
        if changed == "reader":
            reader["behaviour"]["items"]["digest"] = "0" * 64
    home.save_state(SAVE, saved)
    home.save_state(home.KEPT_SAVE, {**kept, "seq": _seqs()[-1]})
    _turned(brain)
    pid = _lost(brain)
    says = "doesn't open"
    if changed == "pool":  # which the probe doesn't run
        says = "otherwise under today's code"
        made = brain_module.make_reservoir

        def other(*args, **kw):
            pool = made(*args, **kw)
            pool.w_in[:] *= -1
            return pool

        monkeypatch.setattr(brain_module, "make_reservoir", other)
    with pytest.raises(PosedRefused, match=f"ASIDE_KEPT_SAVE: .*{says}"):
        brain.set_aside(pid, f"{pid}: I know it may stay lost")


def test_one_refused_at_a_start_and_set_aside_holds_the_kept_save(two, monkeypatch):  # noqa: F811
    brain, _ = two
    home.save_state(home.KEPT_SAVE, {"name": SAVE, "seq": 0, "time": 0.0})
    _tried(brain, A, monkeypatch)
    row = brain.set_aside(A, f"{A}: I know it may stay lost")
    assert home.load_state(home.KEPT_SAVE)["held"] == {A: 0}
    assert row["last"].endswith("; the save of 1970-01-01 is kept and wasn't asked")


def test_a_kept_save_that_does_not_open_is_left_only_on_its_owner_s_word(nights):
    """Nobody knows then if the answers are there, so it isn't taken as "lost there too"."""
    brain = nights
    _night(brain)
    kept = home.load_state(home.KEPT_SAVE)
    saved = home.load_state_at(SAVE, kept["seq"])
    for gone in ("~population", TWO):  # and from before the second problem was taught
        del saved["tree"]["attrs"]["_g9_carriers"]["items"][gone]
    home.save_state(SAVE, saved)
    seq = _seqs()[-1]
    home.save_state(home.KEPT_SAVE, {**kept, "seq": seq})
    _turned(brain)
    assert (pid := _lost(brain)) == ONE
    said = f"{pid}: I know it may stay lost"
    later = sum(v["op"] == "teach" for v in _rows(TWO))
    assert later
    says = rf"doesn't open.* {later} lessons, and the solved problems \['{TWO}'\]"
    with pytest.raises(PosedRefused, match=f"ASIDE_KEPT_SAVE: .*{says}"):
        brain.set_aside(pid, said)
    row = brain.set_aside(pid, f"{said}, and the kept save stays unused")
    assert home.load_state(home.KEPT_SAVE)["held"] == {pid: seq} and "unused" in row["last"]


@pytest.mark.parametrize("none", [True, False, "gone"])
def test_without_a_kept_save_that_has_it_the_row_says_so(nights, none):
    brain = nights
    if none == "gone":  # dropped by an older build's clean-up
        home.save_state(home.KEPT_SAVE, {"name": SAVE, "seq": 10**6, "time": 0.0})
    elif not none:  # a save from before anything was solved
        assert brain._flush_interaction_learner()
        saved = home.load_state(SAVE)
        for pid in (ONE, TWO):
            del saved["tree"]["attrs"]["_g9_carriers"]["items"][pid]
        now = home.load_state(SAVE)
        home.save_state(SAVE, saved)
        home.save_state(home.KEPT_SAVE, {"name": SAVE, "seq": _seqs()[-1], "time": 0.0})
        home.save_state(SAVE, now)
    _turned(brain)
    pid = _lost(brain)
    row = brain.set_aside(pid, f"{pid}: I know it may stay lost.")
    why = {
        True: "no kept save",
        False: "kept save is from before its solve",
        "gone": "is gone from",
    }
    assert why[none] in row["last"]


def test_the_owner_may_leave_the_kept_save_unused_and_it_stays(nights):
    """Else a problem that its owner doesn't want back would hold up every new one for good."""
    brain = nights
    _night(brain)
    kept = home.load_state(home.KEPT_SAVE)
    while brain._asleep:
        brain.tick()
    _turned(brain)
    pid = _lost(brain)
    line = f"set aside {pid}: I know it may stay lost"
    assert "kept save stays unused" in corrections.chat(brain, line)
    assert (
        f"{line}, and the kept save stays unused".lower() in corrections.chat(brain, line).lower()
    )
    assert "done: " in corrections.chat(brain, f"{line}, and the kept save stays unused.")
    assert "stays unused" in _rows(pid)[-1]["last"]
    _turned(brain)  # the pool is right again, for the other problem
    _night(brain)
    assert brain._practice_fault is None
    now = home.load_state(home.KEPT_SAVE)
    assert now["seq"] > kept["seq"] and now["held"] == {pid: kept["seq"]}
    log = home.KnowledgeLog()
    log.consolidate(log.replay())
    assert {kept["seq"], now["seq"]} <= set(_seqs())
