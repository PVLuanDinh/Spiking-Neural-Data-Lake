"""LEARNED AGAIN, part 3 (docs/handoff/relearn-1228/DESIGN-1229-r7.md section 7): unsolved problems
and problems that were given another problem's units. Eight taught and eight exam texts a problem,
exposed fixture seeds, exam verdicts set by the test: bookkeeping, not a measure of learning."""

import pytest
import test_g3_shared_home as small
import test_g10_set_steps as sets
from test_combined_skill import NEW as BOTH
from test_combined_skill import OLD as NIGHT
from test_combined_skill import again as opened
from test_combined_skill import ready, right  # noqa: F401
from test_g3_shared_home import ONE, SEED, TWO, Stop
from test_g9_posed_actor import _tamper_behaviour, _teach
from test_g10_feed_path import Q, _bound, _gg, _marked, _private_brain, _teach_gg
from test_g10_set_grant import THREE
from test_g10_set_steps import brain, start  # noqa: F401
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _twin_episode, _two
from test_night_practice import _made, _night
from test_r2_replay_hydration import _close_for_restart
from test_relearn_posed import _ops, _rows

from snn_data_lake.engine.brain import Brain, make_brain
from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.taught_problems import PROBLEMS
from snn_data_lake.substrate import home

NEW = sets.NEW


def _exams(monkeypatch, passes):
    """As `small._exams`, but a failed exam keeps the wrong answers it really had on record."""
    read = small._exams(monkeypatch, passes)
    scripted = Adapter.exam

    def exam(self):
        said = scripted(self)
        true = read[-1][1]
        assert true or not said["wrong"], (
            "the fixture's readers are never fully right before they pass"
        )
        return {**said, "wrong": true if said["wrong"] else []}

    monkeypatch.setattr(Adapter, "exam", exam)
    return read


def _killed(made, pid):
    """The process dies and its last save no longer restores `pid`; the next one."""
    made._r2_close("killed", RuntimeError("a killed program saves nothing as it ends"))
    _close_for_restart(made)
    _tamper_behaviour(pid)
    after = gc.make(SEED)
    assert list(after._g9_refused) == [pid] and after._r2_fault is None
    return after


def _state(actor):
    """All of a reader but the mark that it was learned again."""
    state = actor.state_dict()
    return {**state, "factory": {k: v for k, v in state["factory"].items() if k != "relearned"}}


def _tuned(monkeypatch):
    """The teaching rule of these problems never moves a return weight, so each lesson moves its
    problem's own ones here by a fixed step."""
    monkeypatch.setattr(Brain, "_g9_return_learns", staticmethod(lambda factory: True))
    real = pp.PosedActor.effect

    def effect(self, value, **kw):
        out = real(self, value, **kw)
        if value["op"] == "teach":
            own, back = set(self.segment_ids()), self.population.learned
            for k, row in enumerate(back.rows if back is not None else ()):
                if row["target"] in own:
                    back.weights[k] *= 0.99
        return out

    monkeypatch.setattr(pp.PosedActor, "effect", effect)


def _lesson(made, pid):
    """One lesson of `pid` straight into its reader, without a trial."""
    actor = made._g9_actors[pid]
    made.learn_part_d_episode(
        pid,
        next(iter(tp.GS_PROBLEMS[pid].teach_epochs(SEED, 1)))[0],
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=actor.open_rows(),
        return_neutered=False,
    )


def _heard_by_three(monkeypatch):
    """The units that TWO grows drive THREE's reader too."""
    real = Adapter.birth_extra

    def extra(self, units):
        rows = real(self, units)
        if self.problem.id == TWO:
            rows = {u: {**row, "scope": sorted({*row["scope"], THREE})} for u, row in rows.items()}
        return rows

    monkeypatch.setattr(Adapter, "birth_extra", extra)


def _end(made, pid):
    actor = made._g9_actors[pid]
    record = made.grower.ledger.ledger(pid)
    weights = pp.reader_weights_digest(actor.reader.learner.neurons)
    return record.state, record.spend_units, actor.teaches, weights, actor.population.state()


def _grown(monkeypatch, passes, stop=None):
    """The problems of `passes` grown one after the other: (how the last ends, its exams as read).
    With `stop` the last one is stopped there, refused at the next start and learned again."""
    pid = list(passes)[-1]
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m:
                read = _exams(m, passes)
                if stop is not None:
                    with m.context() as at, pytest.raises(Stop):
                        small._stop(at, stop[0], pid, stop[1])
                        for p in passes:
                            sh.teach(made, p, SEED)
                    was = _state(made._g9_actors[pid])
                    people = made._g9_actors[pid].population.state()
                    made = _killed(made, pid)
                    row = made.relearn_posed(pid)
                    on_record, in_journal, last = row["open"]
                    assert on_record in (0, in_journal, in_journal - 1)
                    assert last == (stop[0] == "in a trial")
                    assert row["check"] is None and not made._g9_refused
                    now = made._g9_actors[pid]
                    assert now.reader.solved is None and _state(now) == was
                    assert now.population.state() == people
                for p in passes:
                    sh.teach(made, p, SEED)
            return _end(made, pid), read
        finally:
            made.close()


@pytest.mark.parametrize(
    "stop, passes",
    [
        (("mid lessons", 8 * 2 + 3), {ONE: 9}),  # in the third attempt; the save is from the first
        (("before the exam", 2), {ONE: 9}),  # one more attempt in the journal than on record
        (("before the row", 1), {ONE: 9}),
        (("after a batch", 0), {ONE: 9}),
        (("mid lessons", 8 * 4 + 3), {ONE: 9}),  # with units of its own already
        # beside a solved problem each attempt is a trial, and one that was stopped leaves nothing
        (("in a trial", 8 * 2 + 3), {ONE: 9, TWO: 9}),
        (("in a trial", 8 * 5 + 3), {ONE: 9, TWO: 18}),
        (("before the row", 1), {ONE: 9, TWO: 9}),
    ],
)
def test_an_unsolved_problem_comes_back_and_is_solved_as_if_nothing_had_happened(
    monkeypatch, stop, passes
):
    small._small(monkeypatch)
    _tuned(monkeypatch)
    whole, read = _grown(monkeypatch, passes)
    assert whole[0] == "SOLVED"
    end, again = _grown(monkeypatch, passes, stop)
    assert end == whole
    assert [r for k, r in enumerate(again) if r not in again[:k]] == read


@pytest.mark.parametrize("what", ["none wrong", "another text"])
def test_another_wrong_answer_than_on_record_refuses_it_once(monkeypatch, what):
    small._small(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m, pytest.raises(Stop):
                _exams(m, {ONE: 99})
                small._stop(m, "mid lessons", ONE, 8 * 2 + 3)
                sh.teach(made, ONE, SEED)
            made = _killed(made, ONE)
            ledger = type(made.grower.ledger)
            rows = ledger._problem_rows

            def other(self, pid):
                out = [dict(r) for r in rows(self, pid)]
                first = next(r for r in out if r["op"] == "attempt")
                (_, *rest), *more = first["check"]["wrong"]
                wrong = [] if what == "none wrong" else [["another text", *rest], *more]
                first["check"] = {**first["check"], "wrong": wrong}
                return out

            before = made._relearn_state()
            with monkeypatch.context() as m:
                m.setattr(ledger, "_problem_rows", other)
                with pytest.raises(pp.PosedRefused, match="RELEARN_ATTEMPTS"):
                    made.relearn_posed(ONE)
            assert "RELEARN_ATTEMPTS" in _rows(ONE)[-1]["why"]
            assert made._relearn_state() == before and list(made._g9_refused) == [ONE]
            with pytest.raises(pp.PosedRefused, match="RELEARN_SAME_AGAIN"):
                made.relearn_posed(ONE)
        finally:
            made.close()


@pytest.mark.parametrize("moved", [False, True])
def test_units_that_joined_after_the_last_good_save_join_without_their_reader(monkeypatch, moved):
    """The start used to stop altogether here (SHARED_ADMIT_REPLAY_OWNER_REFUSED)."""
    small._small(monkeypatch)
    _tuned(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m:
                _exams(m, {ONE: 9, TWO: 18})
                sh.teach(made, ONE, SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "in a trial", TWO, 8 * 2 + 3)
                    sh.teach(made, TWO, SEED)
                assert made._flush_interaction_learner()
                _close_for_restart(made)
                kept = home.load_state("interaction_learner.json")
                made = gc.make(SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "before the row", TWO, 3)
                    sh.teach(made, TWO, SEED)
                assert "admit" in _ops(TWO)
                people = made._g9_population.state()
                was = _state(made._g9_actors[TWO])
                one = small._answers(made, ONE)
                _back(made, kept, TWO)
                made = gc.make(SEED)
                assert made._r2_fault is None and list(made._g9_refused) == [TWO]
                now = made._g9_population.state()
                assert now["units"] == people["units"] and now["scopes"] == people["scopes"]
                assert now["learned"]["rows"] == people["learned"]["rows"]
                assert small._answers(made, ONE) == one
                # reviewer F: an error before the row takes the new return weights out again
                before = made._relearn_state()
                assert now["learned"]["weights"] != people["learned"]["weights"]
                real = Brain._g9_mark_append

                def failing(self, value):
                    if value["op"] == "relearn":
                        assert self._relearn_state() != before
                        raise OSError("the disk")
                    return real(self, value)

                with m.context() as at, pytest.raises(OSError, match="the disk"):
                    at.setattr(Brain, "_g9_mark_append", failing)
                    made.relearn_posed(TWO)
                assert made._relearn_state() == before and list(made._g9_refused) == [TWO]
                if moved:  # ONE answers otherwise beside the new return weights
                    read, asked = Brain.held_output_record, []

                    def other(self, pid, *a, **k):
                        asked.append(pid)
                        out = read(self, pid, *a, **k)
                        return {**out, "digest": "another"} if len(asked) == 2 else out

                    m.setattr(Brain, "held_output_record", other)
                    with pytest.raises(pp.PosedRefused, match="RELEARN_FAILED"):
                        made.relearn_posed(TWO)
                    row = _rows(TWO)[-1]
                    assert asked == [ONE, ONE] and row["groups"] == [ONE]
                    assert row["why"] == "RELEARN_HEARD" and made._relearn_state() == before
                    return
                made.relearn_posed(TWO)
                assert made._g9_population.state() == people
                assert _state(made._g9_actors[TWO]) == was
                assert sh.teach(made, TWO, SEED).state == "SOLVED"
        finally:
            made.close()


def _back(made, kept, pid):
    """The process dies, the older save `kept` is what is left, and `pid`'s reader fails in it."""
    made._r2_close("killed", RuntimeError("killed"))
    _close_for_restart(made)
    name = "interaction_learner.json"  # unchanged if nothing was saved since
    assert home.save_state(name, kept) or home.load_state(name) == kept
    _tamper_behaviour(pid)


@pytest.mark.parametrize(
    "then",
    ["nothing", "more units", "another lesson", "a lesson without them", "a recorded refusal"],
)
def test_an_old_save_from_before_the_units_and_the_solve(monkeypatch, then):
    """Reviewer B: the solved problem's own return weights are in no save, so they come from its
    lessons. Another problem that hears those units and was taught later stops the whole start."""
    small._small(monkeypatch)
    _tuned(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m:
                units = (
                    27 if then == "more units" else 9
                )  # D: later rows name the first batch again
                _exams(m, {ONE: 9, TWO: units, THREE: 9})
                sh.teach(made, ONE, SEED)
                if then == "another lesson":
                    _heard_by_three(m)
                if then in ("another lesson", "a lesson without them"):
                    sh.pose(made, THREE, SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "in a trial", TWO, 8 * 2 + 3)
                    sh.teach(made, TWO, SEED)
                assert made._flush_interaction_learner()
                _close_for_restart(made)
                kept = home.load_state("interaction_learner.json")
                made = gc.make(SEED)
                assert sh.teach(made, TWO, SEED).state == "SOLVED"
                people = made._g9_population.state()
                was = made._g9_actors[TWO]._learner_mark()
                if then in ("another lesson", "a lesson without them"):
                    with m.context() as at, pytest.raises(Stop):
                        small._stop(at, "in a trial", THREE, 8 + 3)
                        sh.teach(made, THREE, SEED)
                _back(made, kept, TWO)
                if then == "a recorded refusal":  # apply takes no admission after one
                    real = Brain._g9_replay_event

                    def recorded(self, *a, **k):
                        self._g9_refused_logged |= set(self._g9_refused)
                        return real(self, *a, **k)

                    m.setattr(Brain, "_g9_replay_event", recorded)
                made = gc.make(SEED)
                if then in ("another lesson", "a recorded refusal"):
                    said = {
                        "another lesson": "SHARED_ADMIT_REPLAY_OWNER_REFUSED",
                        "a recorded refusal": "a shared admit row after the recorded refusal",
                    }
                    assert said[then] in str(made._r2_fault)
                    return
                assert made._r2_fault is None and list(made._g9_refused) == [TWO]
                m.setattr(pp, "relearn_check", lambda *_: (8, 0))  # its verdict was set by the test
                row = made.relearn_posed(TWO)
                assert _ops(TWO).count("admit") == units // 9
                assert "open" not in row and row["same_as_solved"] and row["not_asked"] == []
                assert made._g9_actors[TWO]._learner_mark() == was
                assert then == "a lesson without them" or made._g9_population.state() == people
        finally:
            made.close()


@pytest.mark.parametrize("then", ["taught before", "taught after this start", "not saved"])
def test_skipped_lessons_without_an_admission_stop_it_too(monkeypatch, then):
    """Reviewers A, B, E: an unsolved problem's units are in the save, its later lessons are not.
    The lessons of another that hears those units and was taught later can't be repeated. D: what is
    taught after such a start is taught beside the old weights. They were saved, so the next start
    repeats nothing. B: if they can't be saved, nothing is taught."""
    small._small(monkeypatch)
    _tuned(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m:
                _exams(m, {ONE: 9, TWO: 18, THREE: 9})
                _heard_by_three(m)
                sh.teach(made, ONE, SEED)
                sh.pose(made, THREE, SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "before the row", TWO, 4)
                    sh.teach(made, TWO, SEED)
                assert "admit" in _ops(TWO) and made._flush_interaction_learner()
                _close_for_restart(made)
                kept, admits = home.load_state("interaction_learner.json"), _ops(TWO).count("admit")
                made = gc.make(SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "before the row", TWO, 1)
                    sh.teach(made, TWO, SEED)
                assert _ops(TWO).count("admit") == admits
                if then == "taught before":
                    with m.context() as at, pytest.raises(Stop):
                        small._stop(at, "in a trial", THREE, 8 + 3)
                        sh.teach(made, THREE, SEED)
                _back(made, kept, TWO)
                if then == "not saved":
                    m.setattr(Brain, "_flush_interaction_learner", lambda self: False)
                made = gc.make(SEED)
                if then == "taught before":
                    assert "SHARED_ADMIT_REPLAY_OWNER_REFUSED" in str(made._r2_fault)
                    return
                if then == "not saved":
                    assert "SKIPPED_LESSONS_NOT_SAVED" in str(made._r2_fault)
                    rows = len(_ops(THREE))
                    with pytest.raises(pp.PosedRefused, match="latch is closed"):
                        _lesson(made, THREE)
                    assert len(_ops(THREE)) == rows
                    return
                assert made._r2_fault is None and list(made._g9_refused) == [TWO]
                assert set(made._g9_unlearned) == {TWO}
                _lesson(made, THREE)
                was = _state(made._g9_actors[THREE])
                made._r2_close("killed", RuntimeError("killed"))
                _close_for_restart(made)
                made = gc.make(SEED)
                assert made._r2_fault is None and not made._g9_unlearned
                assert _state(made._g9_actors[THREE]) == was
        finally:
            made.close()


def test_a_save_from_before_new_return_weights_stops_when_another_was_taught(monkeypatch):
    """Reviewer B: that problem's lessons would be repeated beside the old weights."""
    small._small(monkeypatch)
    _tuned(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            with monkeypatch.context() as m:
                _exams(m, {ONE: 9, TWO: 18, THREE: 9})
                _heard_by_three(m)
                sh.teach(made, ONE, SEED)
                sh.pose(made, THREE, SEED)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "in a trial", TWO, 8 * 6 + 3)
                    sh.teach(made, TWO, SEED)
                made = _killed(made, TWO)
                assert made._flush_interaction_learner()
                kept = home.load_state("interaction_learner.json")
                assert "not_asked" in made.relearn_posed(TWO)
                with m.context() as at, pytest.raises(Stop):
                    small._stop(at, "in a trial", THREE, 8 + 3)
                    sh.teach(made, THREE, SEED)
                made._r2_close("killed", RuntimeError("killed"))
                _close_for_restart(made)
                assert home.save_state("interaction_learner.json", kept)
                made = gc.make(SEED)
                assert "SHARED_ADMIT_REPLAY_OWNER_REFUSED" in str(made._r2_fault)
        finally:
            made.close()


def _all_right(monkeypatch):
    """The exam verdicts are planned in this fixture, so the check is too."""
    monkeypatch.setattr(pp, "relearn_check", lambda *_: (8, 0))
    monkeypatch.setattr(pp, "relearn_reads", lambda *_: [("GOAL", "GOAL")] * 8)
    monkeypatch.setattr(pp, "exam_texts", lambda *_: ["a text"] * 8)


def test_a_problem_solved_with_another_one_s_units_comes_back(brain, monkeypatch):  # noqa: F811
    sets._plan(monkeypatch, sets.KEPT)
    assert sets._teach(brain).state == "SOLVED"
    was, lists = brain._g9_actors[NEW]._learner_mark(), dict(brain._g9_population.scopes)
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    _tamper_behaviour(NEW)
    after = gc.make(SEED)
    try:
        assert list(after._g9_refused) == [NEW]
        _all_right(monkeypatch)
        row = after.relearn_posed(NEW)
        assert row["attempts"] == [False, True, True, True] and "open" not in row
        assert after._g9_actors[NEW]._learner_mark() == was
        assert after._g9_population.scopes == lists
        old = sets.OLD[0]  # a problem whose units were given comes back too
        assert after._flush_interaction_learner()
        mark = after._g9_actors[old]._learner_mark()
        _close_for_restart(after)
        _tamper_behaviour(old)
        after = gc.make(SEED)
        assert list(after._g9_refused) == [old]
        after.relearn_posed(old)
        assert after._g9_actors[old]._learner_mark() == mark
    finally:
        after.close()


def test_a_later_solve_row_resets_no_return_weight_that_was_frozen_before(brain):  # noqa: F811
    """A solve row names every unit that fires on its texts, also units of the problem that is
    learned again. Today's weights of those may lack its last lessons."""
    first = sets.OLD[0]
    own = set(sets._units(brain, first))
    later = [v for p in sets.OLD[1:] for v in _rows(p) if v["op"] == "solved"]
    assert any(own & set(v["frozen"]) for v in later)
    today = brain._g9_population.state()
    want = [
        w
        for r, w in zip(today["learned"]["rows"], today["learned"]["weights"], strict=True)
        if r["target"] in own
    ]
    today["learned"]["weights"] = [w / 2 for w in today["learned"]["weights"]]
    stand = brain._relearn_stand_in(brain._g9_birth_records())
    stand._relearn_lessons(first, brain._relearn_rows(first), today)
    back = stand._g9_population.learned
    got = [w for r, w in zip(back.rows, back.weights, strict=True) if r["target"] in own]
    assert got == want and want


def test_a_kept_set_without_its_solve_row_comes_back_and_is_solved(brain, monkeypatch):  # noqa: F811
    with monkeypatch.context() as m:
        _, to_come, _ = sets._run_to(
            m, brain, "after the commit", KeyboardInterrupt()
        )  # the journal has the units and lessons, and no solve
    assert _ops(NEW)[-1] != "solved" and "grant" in _ops(NEW)
    was = brain._g9_actors[NEW]._learner_mark()
    after = _killed(brain, NEW)
    try:
        with monkeypatch.context() as m:
            _all_right(m)
            assert after.relearn_posed(NEW)["open"]
        assert after._g9_actors[NEW]._learner_mark() == was
        left = sets._plan(monkeypatch, to_come)
        assert sets._teach(after).state == "SOLVED", sets._end(after)
        assert not left
    finally:
        after.close()


def test_every_set_given_at_once_and_no_attempt_yet(brain, monkeypatch):  # noqa: F811
    """Reviewer E: that commit's report names no exam."""
    sh.mark_report_only(brain)
    with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
        sets._plan(m, [*small.FOUR, *sets.FAIL2 * 3])
        m.setattr(sets, "STOPPED", [KeyboardInterrupt()])
        sets._units_in_the_trial(m, brain)
        sets._teach(brain, pick_sets=pp.PICK_EVERY_SET)
    assert [op for op in _ops(NEW) if op in ("bind", "admit", "grant")][-1] == "grant"
    was = brain._g9_actors[NEW]._learner_mark()
    after = _killed(brain, NEW)
    try:
        assert after.relearn_posed(NEW)["open"][0] == 0
        assert after._g9_actors[NEW]._learner_mark() == was
    finally:
        after.close()


def test_a_group_that_a_night_was_still_teaching_comes_back(ready, monkeypatch):  # noqa: F811
    plan = sh.night_practice([BOTH], SEED, combine=True, **NIGHT)
    made = opened(ready, plan)
    left, real = [30], made.learn_part_d_episode

    def lesson(*a, **k):
        left[0] -= 1
        if left[0] < 0:
            raise Stop
        return real(*a, **k)

    made.learn_part_d_episode = lesson
    with pytest.raises(Stop):
        _night(made)
    was = made._g9_actors[BOTH]._learner_mark()
    assert made._g9_actors[BOTH].teaches == 30 and made._flush_interaction_learner()
    _close_for_restart(made)
    _tamper_behaviour(BOTH)
    made = ready[0] = _made(plan)
    assert list(made._g9_refused) == [BOTH]
    assert made.relearn_posed(BOTH)["open"]
    assert made._g9_actors[BOTH]._learner_mark() == was
    _night(made)
    assert made.state()["night_practice"] == {"fault": None}
    assert made.grower.ledger.ledger(BOTH).state == "SOLVED" and all(right(made))
    assert made._g9_actors[BOTH].teaches == 25 * 8
    # neither a grown problem's lessons nor those of a group that a night built move a return weight
    assert not any(Brain._g9_return_learns(made._g9_bound_factory(p)) for p in (ONE, BOTH))


@pytest.mark.parametrize("then", ["nothing", "another lesson"])
def test_return_weights_that_learned_for_real_come_back(then):
    """Reviewer E: under the older reward rule a lesson does move return weights. Nothing is set by
    the test: six lessons are in the save, six are not, and the weights come out to the bit."""
    with _port_brain() as (made, _):
        _two(made, solve=False)
        assert Brain._g9_return_learns(made._g9_bound_factory("ii.xor"))
        lessons = [ep for epoch in PROBLEMS["ii.xor"].teach_epochs(0, 3) for ep in epoch]
        start = list(made._g9_population.learned.weights)
        for ep in lessons[:6]:
            _teach(made, made._g9_actors["ii.xor"], ep)
        assert made._flush_interaction_learner()
        middle = list(made._g9_population.learned.weights)
        for ep in lessons[6:12]:
            _teach(made, made._g9_actors["ii.xor"], ep)
        people = made._g9_population.state()
        assert len({tuple(start), tuple(middle), tuple(people["learned"]["weights"])}) == 3
        was = _state(made._g9_actors["ii.xor"])
        if then == "another lesson":
            _teach(made, made._g9_actors["ii.twin"], _twin_episode())
        made._r2_close("killed", RuntimeError("killed"))
        _close_for_restart(made)
        _tamper_behaviour("ii.xor")
        made = make_brain(seed=0, persist=True, multi_problem_port=True)
        try:
            if then == "another lesson":
                assert "SHARED_ADMIT_REPLAY_OWNER_REFUSED" in str(made._r2_fault)
                return
            assert made._r2_fault is None and list(made._g9_refused) == ["ii.xor"]
            assert made._g9_population.learned.weights == middle
            row = made.relearn_posed("ii.xor")
            assert row["open"] == [0, 0, False] and row["not_asked"] == []
            assert made._g9_population.state() == people
            assert _state(made._g9_actors["ii.xor"]) == was
        finally:
            made.close()


def test_a_group_with_unit_credit_moves_return_weights_under_a_gated_rule():
    """Reviewers A and E: the group has the credit mark and no `answer`."""
    with _private_brain() as (made, _):
        a, b, group = _bound(made, _marked(made, w_target=0.8))
        factory = made._g9_bound_factory(Q)
        assert factory["reader_teach"] in pp.READER_TEACH_GATED and "answer" not in factory
        _gg(a, b)
        was = list(group.port._learned.weights)
        for _ in range(6):
            _teach_gg(made, group)
        assert group.port._learned.weights != was and Brain._g9_return_learns(factory)
