"""The night's look at sealed recipes (old-answers amendment, section 6): an old problem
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
            brain._g9_publish_context(brain._g9_actors[ONE])
            brain._answers_mark([ONE])  # as after an act: else the save guard puts it back
            assert _look(brain, asked) == [ONE]
            assert _look(brain, asked) == []
            monkeypatch.setattr(sh, "SEAL_SPOT", 1)  # one of the unbroken ones all the same
            assert len(_look(brain, asked)) == 1
            assert brain.state()["night_practice"] == {"fault": None}
        finally:
            brain.close()


def test_the_seal_names_the_code_that_runs_and_not_the_files_of_the_night(asked, monkeypatch):
    """A pull under a running brain: the new code is asked after the restart, not taken as asked."""
    with home.throwaway_home():
        brain = _taught()
        assert _look(brain, asked) == sorted([ONE, TWO])
        code = {**pp.seal_source(), pp.SEAL_FILES[0]: "another version"}
        monkeypatch.setattr(pp, "seal_source", lambda: code)
        assert _look(brain, asked) == []
        _close_for_restart(brain)
        again = _made(_practice())
        try:
            assert _look(again, asked) == sorted([ONE, TWO])
        finally:
            again.close()


def test_the_seal_covers_the_code_a_held_read_runs_through():
    """By name (reviewer E): the pool's tick, the memory cells, the generated problems."""
    from snn_data_lake.growth import neuron_zoo as zoo

    names = {name.removeprefix("snn_data_lake.") for name in pp.seal_source()}
    assert {"reservoir.kernel_tick", "reservoir.kernel_state", "reservoir.recurrent_pool"} <= names
    assert {f"growth.{kind.split('.')[0]}_neuron" for kind in zoo.MEMORY_KINDS} <= names
    assert {"growth.neuron_zoo", "growth.grown_code", "readout.posed_problem"} <= names
    assert {"readout.problem_generator_pure", "readout.taught_problems"} <= names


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
            want = {**before["asked"][ONE], "moved": True} if before else None
            assert _kept()["asked"].get(ONE) == want
        finally:
            brain.close()


def test_a_fault_under_the_seal_is_asked_every_night_until_it_agrees(asked, monkeypatch):
    """One new seal and one such fault in the same night: the next night's draw can't miss it."""
    with home.throwaway_home():
        brain = _taught()
        try:
            _look(brain, asked)
            kept = _kept()
            del kept["asked"][TWO]  # as if TWO was solved since
            right = kept["asked"][ONE]["items"]
            kept["asked"][ONE]["items"] = [not right[0], *right[1:]]
            home.save_state(sh.SEALS_STATE, kept)
            monkeypatch.setattr(sh, "SEAL_SPOT", 1)
            assert _look(brain, asked) == sorted([ONE, TWO])
            assert f"OLD_ANSWERS_SEAL: {ONE}" in brain._practice_fault
            monkeypatch.setattr(sh, "SEAL_SPOT", 0)
            for _ in range(2):  # as after a restart
                brain._practice_fault = None
                assert _look(brain, asked) == [ONE]
                assert "OLD_ANSWERS_SEAL" in brain._practice_fault
            kept = _kept()
            assert kept["asked"][ONE]["moved"] and TWO in kept["asked"]
            kept["asked"][ONE]["items"] = right  # they agree again
            home.save_state(sh.SEALS_STATE, kept)
            brain._practice_fault = None
            assert _look(brain, asked) == [ONE] and brain._practice_fault is None
            assert "moved" not in _kept()["asked"][ONE] and _look(brain, asked) == []
        finally:
            brain.close()


def test_a_loss_that_a_random_draw_finds_is_asked_again_every_night(asked, monkeypatch):
    with home.throwaway_home():
        brain = _taught()
        try:
            _look(brain, asked)
            real, had = gl.held_items, brain.grower._solve_snapshots()
            pid = ONE if any(had[ONE]) else TWO
            assert any(had[pid])

            def lost(brain, problem, *a, **kw):
                items = real(brain, problem, *a, **kw)
                return (False,) * len(items) if problem.id == pid else items

            monkeypatch.setattr(gl, "held_items", lost)
            for spot, want in ((2, sorted([ONE, TWO])), (0, [pid])):
                monkeypatch.setattr(sh, "SEAL_SPOT", spot)
                brain._practice_fault = None
                assert _look(brain, asked) == want
                assert f"OLD_ANSWERS_LOST: {pid}" in brain._practice_fault
                assert _kept()["asked"][pid]["moved"]
        finally:
            brain.close()


def test_a_solved_problem_without_a_solve_record_is_named(asked, monkeypatch):
    with home.throwaway_home():
        brain = _taught()
        try:
            had = brain.grower._solve_snapshots()
            monkeypatch.setattr(brain.grower, "_solve_snapshots", lambda: {ONE: had[ONE]})
            assert _look(brain, asked) == [ONE] and _kept()["no_solve_record"] == [TWO]
            told = {"fault": None, "answers_not_checked": [TWO]}
            assert brain.state()["night_practice"] == told
        finally:
            brain.close()


def test_in_pieces_the_brain_lives_on_while_it_is_asked(asked):
    with home.throwaway_home():
        brain = _taught(piece=1)
        asked.clear()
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
