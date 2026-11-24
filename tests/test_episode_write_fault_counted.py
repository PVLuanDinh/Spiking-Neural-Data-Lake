"""N6: a durable episode write that RAISES is counted and surfaced, never swallowed silently.

RED on base: state() has no "episode_write_faults" key (KeyError). The control and the generic
exception test share the same drive. Throwaway NORD_HOME comes from the autouse conftest fixture.
"""

import gc

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLogRepairDeferred

MAX_TICKS = 300


@pytest.fixture
def persist_brain():
    b = make_brain(seed=100, persist=True)
    b._session = "7"  # the R2 boot gives a session; the write path only needs one to exist
    try:
        yield b
    finally:
        b.close()
        del b
        gc.collect()


def _spy(monkeypatch, exc=None):
    calls = []
    real = home.save_episode

    def fake(ep, *a, **k):
        calls.append(ep)
        if exc is not None:
            raise exc
        return real(ep, *a, **k)

    monkeypatch.setattr(home, "save_episode", fake)
    return calls


def _run(b, calls, want=1):
    for _ in range(MAX_TICKS):
        assert b.tick() in ("awake", "asleep")
        if sum("kind" not in c for c in calls) >= want:
            break
    n = sum("kind" not in c for c in calls)
    assert n >= want, f"instrument: only {n} tick episode writes attempted, wanted {want}"


@pytest.mark.parametrize(
    "exc, name",
    [
        (BinLogRepairDeferred("torn tail, holder alive"), "BinLogRepairDeferred"),
        (RuntimeError("boom"), "RuntimeError"),
    ],
)
def test_a_raising_episode_write_is_counted(persist_brain, monkeypatch, exc, name):
    b = persist_brain
    before = list(b._episode_window)
    calls = _spy(monkeypatch, exc)
    _run(b, calls, want=2)  # two attempts, so a constant-1 mutant cannot pass
    st = b.state()
    # tick episodes carry who/what/where/when; R2 learner events carry "kind" (second call site)
    eps = [c for c in calls if "kind" not in c]
    assert len(eps) >= 2, "instrument: fewer than 2 tick episode writes attempted"
    assert st["episode_write_faults"] == len(eps)
    if any(c.get("kind") == "percept" for c in calls):
        # the R2 percept writer surfaces its own failure through the R2 fault, not the N6 count
        assert b._r2_fault is not None
        assert b._r2_fault["phase"] == "percept_append"
    assert st["episode_write_fault_last"].startswith(name + ": ")
    assert str(exc) in st["episode_write_fault_last"]
    assert b._episode_window == before, "a failed write must not enter the recall window"


def test_without_a_fault_nothing_is_counted_and_an_episode_is_saved(persist_brain, monkeypatch):
    b = persist_brain
    calls = _spy(monkeypatch)
    _run(b, calls)
    st = b.state()
    assert st["episode_write_faults"] == 0
    assert st["episode_write_fault_last"] is None
    assert len(b._episode_window) >= 1


PUSH_LINE = "durable episode write failed"


def test_first_episode_write_fault_prints_once_with_type(persist_brain, monkeypatch, capsys):
    # Mutants: always-print gives 2+ lines (reds "exactly once"); never-print gives 0 (reds it too).
    b = persist_brain
    calls = _spy(monkeypatch, RuntimeError("boom"))
    _run(b, calls, want=2)
    assert b.state()["episode_write_faults"] >= 2, "instrument: needs a repeating fault"
    lines = [x for x in capsys.readouterr().err.splitlines() if PUSH_LINE in x]
    assert len(lines) == 1, lines
    assert "RuntimeError" in lines[0]
    assert "boom" in lines[0]
    assert 'state()["episode_write_faults"]' in lines[0]


def test_control_run_prints_no_episode_write_fault_line(persist_brain, monkeypatch, capsys):
    # Mutant: always-print reds this (a line with no fault). never-print passes it by design.
    b = persist_brain
    calls = _spy(monkeypatch)
    _run(b, calls, want=2)
    assert b.state()["episode_write_faults"] == 0
    assert PUSH_LINE not in capsys.readouterr().err
