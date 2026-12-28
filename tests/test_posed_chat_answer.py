"""Row P11b, the settled default: a chat line that names a solved posed problem gets its answer.

The line is "<problem id>: <text>". Every other line keeps the learned route."""

import copy

from test_g9_posed_actor import _bind, _episode, _teach
from test_r1_solved_line_set import _solve
from test_r2_replay_hydration import _close_for_restart, _private_brain

PID = "ii.xor"


def _solved_brain(brain):
    _, _, actor = _bind(brain)
    _teach(brain, actor)
    _solve(brain)
    return actor


def _held(actor, text):
    return actor.read_held([[text, "probe", None]])


def test_a_line_that_names_a_solved_problem_gets_its_reader_answer():
    with _private_brain() as (brain, _):
        actor = _solved_brain(brain)
        text = _episode()[-1].text
        out = brain.respond(f"{PID}: {text}", human=True)
        assert out["reply"].startswith(f"{PID}: {_held(actor, text)}.")
        assert out["route"] == f"posed reader ({PID})"


def test_the_answer_leaves_the_reader_and_the_posed_journal_unchanged():
    with _private_brain() as (brain, _):
        actor = _solved_brain(brain)
        before = copy.deepcopy(actor.state_dict())
        brain._posed_answer(f"{PID}: {_episode()[-1].text}")
        assert actor.state_dict() == before


def test_an_unsolved_problem_is_named_as_unsolved_and_not_guessed():
    with _private_brain() as (brain, _):
        _bind(brain)
        text = _episode()[-1].text
        assert brain._posed_answer(f"{PID}: {text}")[0] == f"I have not solved {PID} yet."


def test_a_text_with_an_untaught_word_is_not_guessed():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        core = brain._posed_answer(f"{PID}: {_episode()[-1].text} zebra")[0]
        assert core == f"I was never taught these words in {PID}: zebra."


def test_a_line_that_names_no_problem_keeps_the_learned_route():
    with _private_brain() as (brain, _):
        assert brain._posed_answer(f"{PID}: anything") is None  # no posed reader at all
        _solved_brain(brain)
        for line in (_episode()[-1].text, "note: hello", PID, f"about {PID}: x"):
            assert brain._posed_answer(line) is None


def test_a_restarted_brain_still_answers():
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _solved_brain(brain)
        line = f"{PID}: {_episode()[-1].text}"
        before = brain._posed_answer(line)
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._posed_answer(line) == before
        finally:
            again.close()


def test_a_problem_of_several_lines_says_how_many_it_takes():
    pid = "i.S0C0"
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=pid)
        _solve(brain, pid)
        assert f"{pid} takes 3 lines" in brain._posed_answer(f"{pid}: elm fox")[0]


def test_an_open_trial_is_not_read():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        brain._g9_trial = {}
        try:
            assert "right now" in brain._posed_answer(f"{PID}: {_episode()[-1].text}")[0]
        finally:
            brain._g9_trial = None


def test_chat_reads_no_posed_reader_on_the_live_home(monkeypatch):
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
        assert "CHAT_POSED_LIVE:" in brain._posed_answer(f"{PID}: {_episode()[-1].text}")[0]


def test_an_arm_command_that_names_a_problem_stays_a_command():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        out = brain.respond(f"{PID}: stop the arm", human=True)
        assert out["route"] == "act (gated arm/lake command)"


def test_a_line_of_an_untaught_length_is_not_guessed():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        text = _episode()[-1].text
        for line, n in (("", 0), (text.split()[0], 1), (f"{text} {text}", 8)):
            core = brain._posed_answer(f"{PID}: {line}")[0]
            assert core == f"I was never taught a line of {n} words in {PID}."


def test_a_problem_that_could_not_be_restored_is_named_so():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        brain._g9_refused = {PID: {}}
        del brain._g9_actors[PID]
        assert "could not be restored" in brain._posed_answer(f"{PID}: anything")[0]


def test_a_taught_word_at_an_untaught_place_is_not_guessed():
    with _private_brain() as (brain, _):
        _solved_brain(brain)
        words = _episode()[-1].text.split()
        for line in (" ".join(reversed(words)), " ".join(words[:1] * len(words))):
            core = brain._posed_answer(f"{PID}: {line}")[0]
            assert "at that place" in core
