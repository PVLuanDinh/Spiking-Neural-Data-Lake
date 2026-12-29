"""The night's look at sealed recipes (old-answers amendment of 2026-12-27, section 6): an old problem
is asked again when its seal changed. Eight texts per problem, exposed seed 9900: bookkeeping, not
learning."""

import gc
from types import SimpleNamespace

import pytest
from test_g3_shared_home import ONE, SEED, TWO, _exams, _small
from test_night_practice import OLD, PASSES, _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home


@pytest.fixture(autouse=True)
def small(monkeypatch):
    _small(monkeypatch)
    _exams(monkeypatch, PASSES)
    monkeypatch.setattr(sh, "SEAL_SPOT", 0)
    yield
    gc.collect()


@pytest.fixture
def asked(monkeypatch):
    """The problems that were asked again, in order."""
    out, real = [], gl.held_items

    def held_items(brain, problem, *a, **kw):
        out.append(problem.id)
        return real(brain, problem, *a, **kw)

    monkeypatch.setattr(gl, "held_items", held_items)
    return out


def _practice(**kw):
    return sh.night_practice([ONE, TWO], SEED, seals=True, **OLD, **kw)


def _taught(**kw):
    """A brain that has solved both problems and has nothing new to learn."""
    brain = _made(_practice(**kw))
    sh.mark(brain.grower.ledger)
    for pid in (ONE, TWO):
        sh.teach(brain, pid, SEED, **OLD)
    return brain


def _look(brain, asked):
    asked.clear()
    _night(brain)
    return sorted(asked)


def _kept():
    return home.load_state(sh.SEALS_STATE)


def test_only_a_problem_whose_seal_changed_is_asked_again(asked, monkeypatch):
    with home.throwaway_home():
        brain = _taught()
        try:
            assert _look(brain, asked) == sorted([ONE, TWO])  # never asked before
            assert _look(brain, asked) == [] and _kept()["nights"] == 2
            weights = brain._g9_actors[ONE].reader.learner.neurons[0].w
            weights[0] += 1e-12
            assert _look(brain, asked) == [ONE]
            assert _look(brain, asked) == []
            monkeypatch.setattr(sh, "SEAL_SPOT", 1)  # one of the unbroken ones all the same
            assert len(_look(brain, asked)) == 1
            assert brain.state()["night_practice"] == {"fault": None}
            monkeypatch.setattr(sh, "SEAL_SPOT", 0)
            source = {**pp.seal_source(), pp.SEAL_FILES[0]: "another version"}
            monkeypatch.setattr(pp, "seal_source", lambda: source)
            assert _look(brain, asked) == sorted([ONE, TWO])
        finally:
            brain.close()


def test_a_seal_holds_over_a_restart(asked):
    with home.throwaway_home():
        brain = _taught()
        assert _look(brain, asked) == sorted([ONE, TWO])
        _close_for_restart(brain)
        again = _made(_practice())
        try:
            assert _look(again, asked) == []
        finally:
            again.close()


@pytest.mark.parametrize("spot, fault", [(0, "OLD_ANSWERS_LOST"), (2, "OLD_ANSWERS_SEAL")])
def test_an_answer_that_is_gone_or_moved_stops_practice_by_name(asked, monkeypatch, spot, fault):
    with home.throwaway_home():
        brain = _taught()
        try:
            had = brain.grower._solve_snapshots()
            if spot:  # asked once, and under the same seal one text is read otherwise
                _look(brain, asked)
                had = {p: [False] * len(x) for p, x in had.items()}
                monkeypatch.setattr(brain.grower, "_solve_snapshots", lambda: had)
                monkeypatch.setattr(sh, "SEAL_SPOT", spot)
            real = gl.held_items

            def other(*a, **kw):
                items = real(*a, **kw)
                return (not items[0], *items[1:]) if spot else (False,) * len(items)

            assert spot or any(had[ONE])
            monkeypatch.setattr(gl, "held_items", other)
            before = _kept()
            _night(brain)
            assert fault in brain.state()["night_practice"]["fault"]
            assert ((_kept() or {}).get("asked") or {}).get(ONE) == (
                before["asked"][ONE] if before else None
            )
        finally:
            brain.close()


def test_in_pieces_the_brain_lives_on_while_it_is_asked(asked):
    with home.throwaway_home():
        brain = _taught(piece=1)
        try:
            ticks = 0
            while not ((_kept() or {}).get("nights")):
                brain.tick()
                ticks += 1
                assert brain._practice_fault is None and ticks < 3000, brain._practice_fault
            assert sorted(asked) == sorted([ONE, TWO]) and sorted(_kept()["asked"]) == sorted(asked)
        finally:
            brain.close()


def test_a_groups_seal_breaks_with_its_parts_and_the_code_it_ran_on():
    def actor(digest, parts=None, **comp):
        factory = {} if parts is None else {"composite": {"parts": parts, **comp}}
        return SimpleNamespace(
            held_digest=lambda: digest, reader=SimpleNamespace(code=None), factory=factory
        )

    def seal(b="b", source="one", **comp):
        actors = {"a": actor("a"), "b": actor(b), "g": actor("g", ["a", "b"], **comp)}
        return pp.answer_seal(actors, "g", source)

    assert seal() == seal() != seal(b="other") and seal() != seal(source="two")
    web = {"g": actor("g", ["said 1", "said 2"], web={})}
    assert pp.answer_seal(web, "g", "one").startswith(pp.SEAL_V)
