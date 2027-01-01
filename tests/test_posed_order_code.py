"""The two order-carrying posed codes, `event.v2/ticks2` and `event.v2/ticks4`, are deleted
(docs/handoff/readout-encoding/TICKS2-OUT-0101.md and TICKS4-OUT-1229.md): a home saved with one is
refused by name, its lessons stay in its journal, and the build that saved it still opens it.
"""

import contextlib
import json

import pytest
from test_g9_posed_actor import _saved_one_actor
from test_posed_event_reader import _held_reads
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import event_code, posed_problem

GONE = posed_problem.READER_CODES_GONE


@contextlib.contextmanager
def _a_build_that_had(code, monkeypatch):
    """A stand-in for a build that knew `code`: the event reader under that name. How many ticks the
    real one read does not matter here: only the name decides the refusal."""
    name = "TickCodeLearner"
    body = {"CODE_RULE": code, "__module__": event_code.__name__, "__qualname__": name}
    old = type(name, (event_code.EventCodeLearner,), body)
    real = posed_problem._reader_learner

    def learner(labels, seed, got):
        return old(list(labels), 256, seed=seed) if got == code else real(labels, seed, got)

    with monkeypatch.context() as m:
        m.setattr(event_code, name, old, raising=False)
        m.setattr(posed_problem, "READER_CODES", (*posed_problem.READER_CODES, code))
        m.setattr(posed_problem, "_reader_learner", learner)
        yield m


def test_the_two_readers_left_are_the_event_reader_and_the_ridge_reader():
    assert posed_problem.READER_CODES == ("event.v1/raw", "event.v3/vrls160")
    assert GONE == ("event.v2/ticks2", "event.v2/ticks4")
    assert not hasattr(event_code, "TickCodeLearner")


@pytest.mark.parametrize("code", GONE)
def test_a_deleted_code_is_refused_by_name_and_the_text_says_what_can_still_open_it(code):
    with pytest.raises(
        posed_problem.PosedRefused,
        match=f"got {code} .deleted; open this home with the build that saved it",
    ):
        posed_problem._reader_learner(["A", "B"], 3, code)


def test_an_unknown_code_is_refused_without_the_word_deleted():
    with pytest.raises(posed_problem.PosedRefused, match="reader_code: only") as other:
        posed_problem._reader_learner(["A", "B"], 3, "event.v2/raw")
    assert "event.v2/raw" in str(other.value) and "deleted" not in str(other.value)


@pytest.mark.pool
@pytest.mark.parametrize("code", GONE)
def test_a_home_saved_with_a_deleted_code_is_refused_by_name_and_keeps_its_lessons(
    monkeypatch, code
):
    """The refused boot says why and changes no lesson: every journal row is still there, and the
    build that had the reader opens the same home afterwards with the same answers and drives."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    def rows():
        return [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]

    with _private_brain() as (brain, _):
        with _a_build_that_had(code, monkeypatch) as m:
            real = brain.bind_part_d_reader
            m.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": code}))
            _saved_one_actor(brain)
            before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        saved = rows()
        posed = [json.loads(e["source"]) for e in saved if e["kind"] == "posed_problem"]
        assert posed[0]["factory"]["reader_code"] == code and "teach" in {v["op"] for v in posed}
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault["phase"] == "reconcile" and "ii.xor" not in again._g9_actors
            assert f"got {code} (deleted; open this home with" in again._r2_fault["cause"]
        finally:
            again.close()
        assert rows()[: len(saved)] == saved
        with _a_build_that_had(code, monkeypatch):
            old = make_brain(seed=0, persist=True)
            try:
                assert old._r2_fault is None and not old._g9_refused
                assert _held_reads(old._g9_actors["ii.xor"], monkeypatch) == before
            finally:
                old.close()
