"""An old problem that lost answers it had, while its reader is still here. It ends no new problem
for good. On its owner's words it is set aside, and may be learned again. Owed by section 6 of
hidden-step-DESIGN-1229-r2.
Constructed homes, planted damage: bookkeeping, not a measure of learning."""

import pytest
from test_combined_skill import AFTER, NEW, OLD, ONE, SEED, TWO, ready  # noqa: F401
from test_night_practice import _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import corrections
from snn_data_lake.readout.posed_problem import PosedRefused

SAID = f"{ONE} gives wrong answers."


def _damage(brain, pid=ONE):
    """Turns its answer weights around; again: back."""
    for neuron in brain._g9_actors[pid].reader.learner.neurons:
        neuron.w[:] = neuron.w[::-1]


def _again(held):
    assert held[0]._flush_interaction_learner()
    _close_for_restart(held[0])
    held[0] = _made(None)
    return held[0]


@pytest.fixture
def damaged(ready):  # noqa: F811
    _damage(ready[0])
    return ready


def test_it_ends_no_new_problem_and_nothing_is_written(damaged):
    brain = damaged[0]
    ledger, rows = brain.grower.ledger, len(brain.grower.ledger.events())
    with pytest.raises(LedgerError, match=f"^SHARED_OLD_BROKEN: {ONE} no longer has its saved"):
        sh.teach(brain, AFTER, SEED, **OLD)
    assert len(ledger.events()) == rows and AFTER not in brain._g9_actors
    _damage(brain)  # mended
    assert sh.teach(brain, AFTER, SEED, **OLD).state == "SOLVED"


def test_a_night_stops_by_name_and_goes_on_once_it_is_set_aside(damaged, monkeypatch):
    brain = _again(damaged)  # the damage was saved: nothing refuses it at a start
    assert not brain._g9_refused
    night = sh.night_practice([ONE, TWO, AFTER], SEED, **OLD)
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    with pytest.raises(LedgerError, match="^SHARED_OLD_BROKEN"):
        night(brain)
    row = brain.set_aside(ONE, SAID)
    assert (
        row["last"]
        == f"ANSWERS_LOST: its saved texts {row['broke']['changed']} are no longer right"
    )
    assert row["broke"]["changed"] and list(brain._g9_refused) == [ONE]
    night(brain)
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    brain = _again(damaged)
    assert brain._r2_fault is None and list(brain._g9_refused) == [ONE]
    assert set(brain._g9_actors) == {TWO, AFTER} and not brain._g9_waiting()


def test_it_is_learned_again_after_its_row(damaged):
    brain = damaged[0]
    brain.set_aside(ONE, SAID)
    brain.relearn_posed(ONE)
    assert not brain._g9_refused and brain.state()["set_aside"][ONE]["on"] is False
    with pytest.raises(PosedRefused, match="ASIDE_NOT_REFUSED"):  # it answers as it did
        brain.set_aside(ONE, SAID)
    brain = _again(damaged)
    assert brain._r2_fault is None and ONE in brain._g9_actors


def test_a_group_that_hears_it_goes_first(ready, monkeypatch):  # noqa: F811
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    _damage(brain)
    with pytest.raises(PosedRefused, match=f"ASIDE_GROUP.*{NEW}"):
        brain.set_aside(ONE, SAID)
    assert brain.set_aside(NEW, f"{NEW} gives wrong answers.")["last"].startswith("GROUP_BROKEN")
    assert brain.set_aside(ONE, SAID)["last"].startswith("ANSWERS_LOST")


def test_its_owner_hears_how_many_answers_it_lost(damaged):
    brain = damaged[0]
    assert corrections._aside_cost(ONE, brain).startswith(f"If {ONE} still answers, but not as it")
    said = {"line": f"set aside {ONE}: {corrections.KNOWN}", "at": "now", "teacher": "owner"}
    reply = corrections._set_aside(brain, said, ONE)
    gone = brain._g9_refused[ONE]["reason"].count(",") + 1
    assert f"It lost {gone} of its own saved answers. It has not been learned again yet" in reply
    assert "learned again yet" not in corrections._aside_cost(ONE, brain)  # it is lost by now


def test_the_look_at_old_groups_stops_after_each(ready):  # noqa: F811
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    rows, stops = len(brain.grower.ledger.events()), []

    def rest(long=False):
        stops.append((long, len(brain.grower.ledger.events()) - rows))

    brain._practice_rest = rest
    try:
        assert sh.teach(brain, AFTER, SEED, **OLD).state == "SOLVED"
        assert stops[0] == (True, 0)  # before anything is written
        stops.clear()
        assert brain._g9_marked_groups_moved([NEW], {}) is None and not stops  # as inside a trial
    finally:
        brain._practice_rest = None
