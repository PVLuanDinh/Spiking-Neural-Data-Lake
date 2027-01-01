"""Chat answers a solved problem of several lines, and one that combines two solved problems.

The line is "<problem id>: <line 1> / <line 2>"; a combined problem takes its parts' lines in order.
Fixture units: the reads are real, but whether an answer is right is not tested here."""

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS
from test_posed_compose_guards_real import _parts, _q
from test_r1_solved_line_set import _solve
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import taught_problems as tp

CUED = "i.S0C0"


def _taught(brain, pid):
    seed = brain._g9_actors[pid].factory["seed"]
    return next(iter(tp.PROBLEMS[pid].teach_epochs(seed, 1)))


def _bare(episode):
    return [[t.text, t.role, None] for t in episode]


def _line(pid, *episodes):
    return f"{pid}: {' / '.join(t.text for episode in episodes for t in episode)}"


def _combined(brain, *solved):
    _parts(brain)
    brain.bind_part_d_reader(_q(brain, "cq.and"))
    for pid in solved:
        _solve(brain, pid)


def test_a_problem_of_several_lines_is_read_as_one_episode():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, problem_id=CUED)
        _solve(brain, CUED)
        before = actor.state_dict()
        for episode in _taught(brain, CUED):
            want = f"{CUED}: {actor.read_held(_bare(episode))}."
            assert brain._posed_answer(_line(CUED, episode))[0] == want
        assert actor.state_dict() == before


def test_the_cue_line_reaches_the_reader(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, problem_id=CUED)
        _solve(brain, CUED)
        seen = []
        monkeypatch.setattr(actor, "read_held", lambda turns, **kw: seen.append(turns) or "GOAL")
        episode = _taught(brain, CUED)[0]
        brain._posed_answer(_line(CUED, episode))
        assert seen == [_bare(episode)]


def test_a_missing_line_a_swapped_line_and_a_new_word_are_not_guessed():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=CUED)
        _solve(brain, CUED)
        texts = [t.text for t in _taught(brain, CUED)[0]]

        def says(*lines):
            return brain._posed_answer(f"{CUED}: {' / '.join(lines)}")[0]

        assert f"{CUED} takes 3 lines" in says(texts[-1])
        assert "I was never taught" in says(texts[-1], *texts[:-1])
        assert says(*texts[:-1], "zebra") == f"I was never taught these words in {CUED}: zebra."


@pytest.mark.pool
def test_a_combined_problem_answers_from_its_parts_own_answers():
    with _private_brain() as (brain, _):
        _combined(brain, *PARTS, "cq.and")
        q, parts = brain._g9_actors["cq.and"], [brain._g9_actors[p] for p in PARTS]
        before = [a.state_dict() for a in (q, *parts)]
        cue = _bare(_taught(brain, "cq.and")[0])
        for item in tp.PROBLEMS["cq.and"].items_in_order(q.factory["seed"], "teach", epochs=1):
            episodes = [tp.part_episode(p, x) for p, x in tp.PROBLEMS["cq.and"].part_items(item)]
            answers = [a.read_held(_bare(e)) for a, e in zip(parts, episodes, strict=True)]
            want = f"cq.and: {q.read_held(cue, parts=answers)}."
            assert brain._posed_answer(_line("cq.and", *episodes))[0] == want
        assert [a.state_dict() for a in (q, *parts)] == before


@pytest.mark.pool
def test_a_combined_problem_hears_the_answers_its_parts_give(monkeypatch):
    with _private_brain() as (brain, _):
        _combined(brain, *PARTS, "cq.and")
        heard, said = [], dict(zip(PARTS, ("GOAL", "GREET"), strict=True))
        for p in PARTS:
            monkeypatch.setattr(brain._g9_actors[p], "read_held", lambda turns, _p=p: said[_p])
        monkeypatch.setattr(
            brain._g9_actors["cq.and"],
            "read_held",
            lambda turns, parts: heard.append(parts) or "GREET",
        )
        episodes = [_taught(brain, p)[0] for p in PARTS]
        assert brain._posed_answer(_line("cq.and", *episodes))[0] == "cq.and: GREET."
        assert heard == [["GOAL", "GREET"]]


@pytest.mark.pool
def test_a_combined_problem_with_a_lost_part_or_a_wrong_line_is_not_guessed():
    with _private_brain() as (brain, _):
        _combined(brain, *PARTS, "cq.and")
        episodes = [_taught(brain, p)[0] for p in PARTS]
        line = _line("cq.and", *episodes)
        assert "cq.and takes 2 lines" in brain._posed_answer(_line("cq.and", episodes[0]))[0]
        wrong = brain._posed_answer(f"cq.and: zebra / {episodes[1][-1].text}")[0]
        assert wrong == f"I was never taught these words in {PARTS[0]}: zebra."
        del brain._g9_actors[PARTS[1]]
        assert f"what I learned of {PARTS[1]} is not here" in brain._posed_answer(line)[0]


@pytest.mark.pool
def test_a_combined_problem_with_a_part_that_is_not_solved_is_not_answered():
    with _private_brain() as (brain, _):
        _combined(brain, *PARTS, "cq.and")
        brain._g9_actors[PARTS[1]].reader.solved = None
        line = _line("cq.and", *[_taught(brain, p)[0] for p in PARTS])
        want = f"I cannot read cq.and: I have not solved {PARTS[1]}."
        assert brain._posed_answer(line)[0] == want


def test_empty_lines_and_marks_inside_a_line_are_refused_in_words():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=CUED)
        _solve(brain, CUED)
        texts = [t.text for t in _taught(brain, CUED)[0]]
        for line, why in (
            ("", "takes 3 lines"),
            (" / ".join([*texts, texts[-1]]), "takes 3 lines"),
            (" / ".join([texts[0], "", texts[-1]]), "I was never taught a line of 0 words"),
            (" / ".join([*texts[:-1], texts[-1] + ":"]), "I was never taught these words"),
        ):
            assert why in brain._posed_answer(f"{CUED}: {line}")[0]
        assert brain._posed_answer(f"i.unknown: {texts[-1]}") is None  # as any other chat line


def test_every_episode_of_a_problem_has_the_same_roles():
    # chat gives a line the role it has in the first taught episode
    for pid in [*tp.PROBLEMS, *tp.GS_PROBLEMS]:
        # sealed: its labels are the scorer's; the owner's own: its labels are lines on a ledger
        if pid != "hx.draw" and not pid.endswith(f".{tp.GS_OWN}"):
            (epoch,) = tp.growth_problem(pid).teach_epochs(9900, 1)
            assert len({tuple(t.role for t in episode) for episode in epoch}) == 1, pid
