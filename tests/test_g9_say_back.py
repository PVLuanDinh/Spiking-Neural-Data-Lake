"""`say.back` (G9 A4 and A4-shuf): a second text that only the brain's own last answer can answer.

Design: /mnt/project-files/g9/return-problem-1228/DESIGN-1228-r4.md. Throwaway homes and G3's
spent fixture seed 9900 only; no campaign seed is read.
"""

import copy
import itertools

import pytest
import test_module_home_isolation
from test_one_grower_t6b import _owner

from snn_data_lake.engine.brain import Brain
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import AdmissionRefused
from snn_data_lake.growth.grown_code import GrownReturnPort
from snn_data_lake.instruments import g9_arms, g9_screen
from snn_data_lake.instruments import g9_recut_run as rr
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.growth_confirm import RETURN_LABEL
from snn_data_lake.readout import posed_path as path_of
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes

SEED, PID = 9900, "say.back"
PROBLEM = tp.BACK_PROBLEMS[PID]
ITEMS = PROBLEM.items(SEED, "teach")
FIRSTS = list(tp.TEXTS_AII.values())
SECONDS = list(tp.TEXTS_BACK.values())


def _probe(text):
    return [[text, "probe", None]]


# ---- the problem and the mask: no brain --------------------------------------------------------


def test_an_epoch_is_eight_whole_pairs_and_a_second_text_has_no_answer_of_its_own():
    (one, two) = PROBLEM.teach_epochs(SEED, 2)
    assert one != two and len(one) == len(two) == 16
    turns = [episode[0] for episode in one]
    assert all(len(episode) == 1 for episode in one)
    pairs = list(zip(turns[::2], turns[1::2], strict=True))
    assert len({(a.text, b.text) for a, b in pairs}) == 8
    for a, b in pairs:
        assert a.text in FIRSTS and b.text in SECONDS
        assert a.label == (tp.GREET if a.text.startswith("ram") else tp.GOAL)
        assert (a.label == b.label) == (b.text == tp.TEXTS_BACK[0])
    for text in SECONDS:  # each answer is right in exactly half of the text's pairs
        assert sorted(b.label for _, b in pairs if b.text == text) == [tp.GOAL] * 2 + [tp.GREET] * 2
    assert PROBLEM.n_teach_codes(SEED) == 6


def test_the_problem_stays_out_of_every_other_list():
    assert PID not in tp.PROBLEMS and PID not in tp.EXAM_PROBLEMS and PID not in tp.MEMORY_PROBLEMS
    assert tp.resolve(PID) is tp.growth_problem(PID) is PROBLEM
    assert tp.growth_refusal(PID) is None and tp.is_growth_problem(PROBLEM)
    assert not tp.is_growth_problem(copy.copy(PROBLEM))
    for other in ("ii.xor", "gs.t0.p3.0"):
        assert "SOLO_HOME" in tp.solo_home([other], PID)
        assert "SOLO_HOME" in tp.solo_home([PID], other)
    assert tp.solo_home([PID], PID) is None  # a restart poses it again
    with pytest.raises(ValueError, match="read in pairs"):
        PROBLEM.episodes(SEED, "validation")
    assert PROBLEM.kind in pp.CORRECT_KINDS_REFUSED


def _most_right(mask):
    """`posed_path.ceiling` written again from the task's own words, over the texts and labels."""
    best, labels = 0, (tp.GREET, tp.GOAL)
    asked = [(text, said) for text in SECONDS for said in labels]
    for firsts in itertools.product(labels, repeat=4):
        first = dict(zip(tp.TEXTS_AII, firsts, strict=True))
        for answers in itertools.product(labels, repeat=4):
            reply, right = dict(zip(asked, answers, strict=True)), 0
            for item in ITEMS:
                (a,), (b,) = PROBLEM.pair(item)
                said = first[item[0]]
                sent = labels[1 - labels.index(said)] if item in mask else said
                right += said == a.label and reply[b.text, sent] == b.label
            best = max(best, right)
    return best


def test_no_reader_passes_half_of_the_pairs_when_the_answers_sent_are_shuffled():
    masks = set()
    for seed in range(32):
        path = {"hook": "return", "change": "shuffled", "seed": seed, "block": 16}
        mask = path_of.turned({"path": path}, ITEMS)
        masks.add(mask)
        for flip, u in itertools.product((0, 1), (0, 1)):  # one true, one turned
            assert len({((u, v), flip) for v in (0, 1)} & mask) == 1
        assert _most_right(mask) == path_of.ceiling(ITEMS, mask) == 4
    assert len(masks) > 1
    assert _most_right(frozenset()) == path_of.ceiling(ITEMS, frozenset()) == 8
    planted = frozenset(i for i in ITEMS if i[1] == 0)  # one second text all turned: no control
    assert _most_right(planted) == path_of.ceiling(ITEMS, planted) == 8
    for factory in ({}, {"path": {"hook": "return", "change": "off"}}):
        assert path_of.turned(factory, ITEMS) == frozenset()


def test_the_adapter_takes_lessons_and_only_whole_pairs():
    whole = gl.BackGrowthAdapter._whole_set
    texts = [e[0].text for e in next(iter(PROBLEM.teach_epochs(SEED, 1)))]
    assert whole(PROBLEM, SEED, texts)
    assert not whole(PROBLEM, SEED, texts[1:] + texts[:1])  # second before first
    assert not whole(PROBLEM, SEED, texts[2:] + texts[2:4])  # one pair twice, one missing
    assert not gl.CanonicalGrowthAdapter._whole_set(PROBLEM, SEED, texts)
    with pytest.raises(ValueError):
        gl.BackGrowthAdapter._identity_check(copy.copy(PROBLEM))
    with pytest.raises(ValueError):
        gl.BackGrowthAdapter._identity_check(tp.PROBLEMS["ii.xor"])


def test_a_control_past_half_voids_the_row_and_only_this_problem_may_have_return_signals():
    def reads(right):
        return [{"problem": PID, "right": right, "n": 8}]

    for arm_id in ("A4", "A4-shuf"):
        assert rr.pair_leak(arm_id, reads(4)) is None
        assert rr.pair_leak(arm_id, reads(5)).startswith("G9_PAIR_LEAK")
    assert rr.pair_leak("A0", reads(8)) is None and rr.pair_leak("A4", None) is None
    assert rr.pair_leak("A4", [{"problem": "c1d", "right": 8, "n": 8}]) is None
    assert rr.signal_void(9080, 3, (PID,)) is None
    assert rr.signal_void(9080, 3, (PID,), "A4-shuf") is None
    for seed in (SEED, 9080):  # A4's return is off: one signal is a leak, on a fixture seed too
        assert rr.signal_void(seed, 1, (PID,), "A4").startswith("G9_RETURN_SIGNAL")
        assert rr.signal_void(seed, 0, (PID,), "A4") is None
    assert rr.signal_void(SEED, 3, ("c1d",), "A4") is None
    assert rr.signal_void(9080, 3, ("c1d",)).startswith("G9_RETURN_SIGNAL")


def test_the_return_rows_are_this_problems_own_and_no_others():
    signed = {str(i): {"return": [g9_screen.back_row(i)]} for i in range(4)}
    off = {"0": {"return": [{"source": RETURN_LABEL, "sign": 1, "weight": 0.2, "delay": 0}]}}
    c1d = tp.PROBLEMS["c1d"]
    g9_arms._check_return_rows(signed, PROBLEM)
    g9_arms._check_return_rows(off, c1d)
    for rows, problem in ((off, PROBLEM), (signed, c1d)):
        with pytest.raises(G9ArmRefused, match="^G9_RETURN_ROWS"):
            g9_arms._check_return_rows(rows, problem)
    for change in ({"weight": 0.2}, {"delay": 3}, {"source": tp.GOAL}):
        weak = {"0": {"return": [{**g9_screen.back_row(0), **change}]}}
        with pytest.raises(G9ArmRefused, match="^G9_RETURN_ROWS"):
            g9_arms._check_return_rows(weak, PROBLEM)
    assert [g9_screen.back_row(i)["source"] for i in range(3)] == [tp.GREET, tp.GOAL, tp.GREET]


def test_the_practice_seeds_are_this_problems_alone():
    for seed in rr.BACK_SEEDS:
        rr._check_seed(seed, (PID,))
        for order in ((), ("c1d",), (PID, "c1d")):
            with pytest.raises(rr.G9RunRefused, match="^G9_SEED_UNREGISTERED"):
                rr._check_seed(seed, order)


# ---- a real brain with grown units -------------------------------------------------------------


def _pose(brain, problem, arm_id):
    kw = g9_screen.pose_for(PID, SEED, 1)(brain, problem, arm_id)
    del kw["fixed_schedule"]  # `_two_attempts` ends the run early
    return kw


@pytest.fixture
def two_attempts(monkeypatch):
    """Real lessons and one real batch of units, ended after the second attempt."""
    real, done = gl.CanonicalGrowthAdapter.attempt, []

    def attempt(self, epochs):
        real(self, epochs)
        done.append(epochs)
        return len(done) % 2 == 0

    monkeypatch.setattr(gl.CanonicalGrowthAdapter, "attempt", attempt)


def _grown(brain, arm_id):
    G9Arm(arm_id, pose=_pose, sleep_ticks=3).teach(brain, PID)
    actor = brain._g9_actors[PID]
    assert len(actor.units) == 9
    return actor


def _heard(actor, monkeypatch, first, second, answer=None, **kw):
    """What the second read of a pair starts from: its arrivals and the reader's lines. `answer`:
    the learner's answer to everything, planted."""
    seen, real = [], type(actor)._turn_features

    def turn_features(self, pool, turns, tau, afferents):
        out = real(self, pool, turns, tau, afferents)
        seen.append(copy.deepcopy((afferents, list(out[0]), list(out[1]), out[2])))
        return out

    with monkeypatch.context() as m:
        m.setattr(type(actor), "_turn_features", turn_features)
        if answer is not None:
            m.setattr(type(actor.reader.learner), "respond", lambda self, features: answer)
        actor.read_pair(_probe(first), _probe(second), **kw)
    return seen[-1]


@pytest.mark.parametrize("arm_id", ["A0", "A4"])
def test_only_the_answer_crosses_to_the_second_text(arm_id, monkeypatch, two_attempts):
    with home.throwaway_home(), _owner() as brain:
        actor = _grown(brain, arm_id)
        for second in SECONDS:
            greet, goal = (
                _heard(actor, monkeypatch, FIRSTS[0], second, a) for a in (tp.GREET, tp.GOAL)
            )
            if arm_id == "A4":  # nothing comes back: one and the same input after either answer
                assert greet == goal and not any(greet[0].values())
            else:
                assert greet[0] != goal[0] and any(greet[0].values()) and any(goal[0].values())
            for first in FIRSTS[1:]:  # another first text, the same answer: bit for bit the same
                assert _heard(actor, monkeypatch, first, second, tp.GREET) == greet
            turned = _heard(actor, monkeypatch, FIRSTS[0], second, tp.GOAL, opposite=True)
            assert turned == greet  # the opposite of GOAL is what GREET would have sent


def test_a_lesson_hears_what_a_judged_read_hears(monkeypatch, two_attempts):
    """A first text hears nothing, a second one the first's answer alone: no older answer."""
    seen, real = [], pp.PosedActor._turn_features

    def turn_features(self, pool, turns, tau, afferents, *rest):
        seen.append((turns[-1][0], [list(got) for got in afferents.values() if got]))
        return real(self, pool, turns, tau, afferents, *rest)

    monkeypatch.setattr(pp.PosedActor, "_turn_features", turn_features)
    with home.throwaway_home(), _owner() as brain:
        _grown(brain, "A0")
    assert {text for text, _ in seen} == {*FIRSTS, *SECONDS}
    assert not any(heard for text, heard in seen if text in FIRSTS)
    after = [heard for text, heard in seen if text in SECONDS]
    assert any(after) and all(len(got) == 1 for heard in after for got in heard)


def test_an_attempt_reports_its_last_lessons(monkeypatch, two_attempts):
    """Report only: the last epoch's lessons, first and second texts apart, beside the pairs."""
    said, real = [], Brain.learn_part_d_episode

    def learn(self, problem_id, episode, **kw):
        answer = real(self, problem_id, episode, **kw)
        said.append(answer == episode[-1].label)
        return answer

    judged, held = [], gl.held_items

    def held_items(*args, **kw):
        judged.append(held(*args, **kw))
        return judged[-1]

    monkeypatch.setattr(Brain, "learn_part_d_episode", learn)
    with home.throwaway_home(), _owner() as brain:
        monkeypatch.setattr(gl, "held_items", held_items)
        G9Arm("A0", pose=_pose, sleep_ticks=3).teach(brain, PID)
        rows = [r for r in brain.grower.ledger.rows() if r.get("op") == "attempt"]
    assert len(rows) == 2 and rows[0]["check"]["pairs"] == [sum(judged[0]), 8]
    assert rows[1]["check"] == {
        "pairs": [sum(judged[1]), 8],
        "lessons": [[sum(said[-16::2]), 8], [sum(said[-15::2]), 8]],
    }


def _state(brain):
    actor = brain._g9_actors[PID]
    return (
        rr.learning_digest(brain),
        rr.state_binding(brain),
        actor.held_digest(),
        copy.deepcopy(actor.port.state_dict()),
        (actor.clock, actor.last_event_id, actor.reads, actor.teaches, actor.units),
    )


def test_a_pair_read_leaves_no_trace_and_silences_for_itself_alone(monkeypatch, two_attempts):
    with home.throwaway_home(), _owner() as brain:
        actor = _grown(brain, "A0")
        assert actor.port.pending  # the last lesson's answer is still under way
        before, ids = _state(brain), tuple(u.unit_id for u in actor.units)
        rows = pp.pair_reads(actor)
        assert _state(brain) == before and pp.pair_reads(actor) == rows
        assert [r["item"] for r in rows] == ITEMS and not any(r["turned"] for r in rows)
        assert all(r["right"] == (r["said"] == r["truth"]) for r in rows)
        # the first answer is the cold held one: a pair read starts from a reset state
        assert all(
            r["said"][0] == actor.read_held(_probe(tp.TEXTS_AII[r["item"][0]])) for r in rows
        )
        silent = _heard(actor, monkeypatch, FIRSTS[0], SECONDS[0], tp.GREET, silenced=ids)
        assert not any(silent[0].values())  # no unit there to hear it
        assert _state(brain) == before and "_send_opposite" not in vars(actor)
        with pytest.raises(pp.PosedRefused, match="G9_SILENCED_OUTSIDE_SEGMENT"):
            actor.read_pair(_probe(FIRSTS[0]), _probe(SECONDS[0]), silenced=(max(ids) + 1000,))
        with monkeypatch.context() as m:  # a fault in the second read is rolled back too
            real, calls = GrownReturnPort.apply, []

            def apply(self, **kw):
                calls.append(1)
                if len(calls) == 2:
                    raise RuntimeError("planted")
                return real(self, **kw)

            m.setattr(GrownReturnPort, "apply", apply)
            with pytest.raises(RuntimeError, match="planted"):
                actor.read_pair(_probe(FIRSTS[0]), _probe(SECONDS[0]))
        assert _state(brain) == before
        rights = [r["right"] for r in rows]
        assert list(gl.held_items(brain, PROBLEM, SEED)) == rights
        assert pp.relearn_check(actor) == (8, rights.count(False))
        with pytest.raises(gl.LedgerError, match="BACK_POOL"):
            gl.held_items(brain, PROBLEM, SEED, left_units=ids[:1])


@pytest.mark.parametrize("arm_id", ["A4", "A4-shuf"])
def test_the_controls_get_at_most_half(arm_id, two_attempts):
    with home.throwaway_home(), _owner() as brain:
        actor = _grown(brain, arm_id)
        rows = pp.pair_reads(actor)
        assert sum(r["right"] for r in rows) <= 4
        assert sum(r["turned"] for r in rows) == (4 if arm_id == "A4-shuf" else 0)


@pytest.mark.pool  # spawns a brain child per arm
@pytest.mark.parametrize("arm_id", ["A0", "A4", "A4-shuf"])
def test_a_fresh_process_gives_the_same_answers(arm_id, two_attempts):
    told = []

    class Arm(G9Arm):
        def sleep(self, brain):
            super().sleep(brain)
            told.append([list(r["said"]) for r in pp.pair_reads(brain._g9_actors[PID])])

    row = rr.run_row((PID,), Arm(arm_id, pose=_pose, sleep_ticks=3), seed=SEED)
    assert row["void"] is None
    (read,) = row["reads"]
    assert read["answers"] == told[-1] and read["n"] == 8 and len(read["second_cold"]) == 2
    assert read["right"] <= sum(read["second_right"].values()) <= 8
    assert (row["return_signals"] > 0) == (arm_id != "A4")


def _lesson(brain, episode):
    actor = brain._g9_actors[PID]
    brain.learn_part_d_episode(
        PID,
        episode,
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=[True] * len(actor.port.rows),
        return_neutered=False,
    )


@pytest.mark.pool  # boots a second brain on the same home
def test_a_restart_inside_a_pair_goes_on_as_if_there_was_none(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    class Stop(Exception):
        """The run ends after its second attempt with the problem open: a solved one takes none."""

    real, done = gl.CanonicalGrowthAdapter.attempt, []

    def attempt(self, epochs):
        real(self, epochs)
        done.append(epochs)
        if len(done) % 2 == 0:
            raise Stop
        return False

    monkeypatch.setattr(gl.CanonicalGrowthAdapter, "attempt", attempt)
    first, second = PROBLEM.pair(ITEMS[0])
    ends = []
    for restart in (False, True):
        with home.throwaway_home(), _owner() as brain:
            with pytest.raises(Stop):
                G9Arm("A0", pose=_pose, sleep_ticks=3).teach(brain, PID)
            actor = brain._g9_actors[PID]
            assert len(actor.units) == 9 and actor.reader.solved is None
            _lesson(brain, first)
            waiting = copy.deepcopy(brain._g9_actors[PID].port.pending)
            assert waiting
            if restart:
                brain.close()
                brain = make_brain(seed=SEED, persist=True)
            try:
                actor = brain._g9_actors[PID]
                assert actor.port.pending == waiting
                _lesson(brain, second)
                learned = actor.reader.learner.weights()
                # no digest here: it holds the event ids, and those name the session
                sent = list(actor.port.weights), list(actor.port.pending)
                ends.append((learned, sent, pp.pair_reads(actor)))
            finally:
                if restart:
                    brain.close()
    assert ends[0] == ends[1]


# ---- refusals ----------------------------------------------------------------------------------


def test_what_the_pose_refuses(monkeypatch):
    with home.throwaway_home(), _owner() as brain:
        kw = _pose(brain, PROBLEM, "A0")

        def refused(error, match, **change):
            with pytest.raises(error, match=match):
                brain.grower.pose_taught(brain, PROBLEM, **{**kw, **change})
            assert PID not in brain._g9_actors

        cold = {**kw["factory"], "teach_key": "cold"}
        refused(pp.PosedRefused, "BACK_COLD_TEACH", factory=cold)
        fix = {**kw["growth_fix"], "check": "four_refits.v1"}
        refused(pp.PosedRefused, "GROWTH_FIX_CHECK", growth_fix=fix)
        with monkeypatch.context() as m:
            m.setattr(type(brain), "_g9_on_live_home", lambda self: True)
            refused((pp.PosedRefused, AdmissionRefused), "LIVE")
        brain.grower.pose_taught(brain, PROBLEM, **kw)
        c1d = tp.PROBLEMS["c1d"]
        with pytest.raises(AdmissionRefused, match="SOLO_HOME"):
            brain.grower.pose_taught(
                brain, c1d, **g9_screen.pose_for("c1d", SEED, 1)(brain, c1d, "A0")
            )
