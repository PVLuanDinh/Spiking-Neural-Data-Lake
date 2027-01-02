"""An old problem that lost answers it had, while its reader is still here. It ends no new problem
for good. On its owner's words it is set aside, and may be learned again. Owed by section 6 of
hidden-step-DESIGN-1229-r2.
Constructed homes, planted damage: bookkeeping, not a measure of learning."""

import pytest
from test_combined_skill import AFTER, NEW, OLD, ONE, SEED, TWO, ready  # noqa: F401
from test_night_practice import _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth.grower import SOLVE_SNAPSHOT_KIND
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import corrections
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.readout.saved_reads import SavedReadsMissed
from snn_data_lake.substrate import home

SAID = f"{ONE} gives wrong answers."


def _damage(brain, pid=ONE):
    """Turns its answer weights around; again: back."""
    actor = brain._g9_actors[pid]
    for neuron in actor.reader.learner.neurons:
        neuron.w[:] = neuron.w[::-1]
    brain._g9_publish_context(actor)
    brain._answers_mark([pid])  # as after an act: damage that the save guard doesn't see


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


def test_all_that_are_damaged_are_named_at_once(damaged):
    """B 2026-12-29: before the owner is asked about one, and reads that the others are well."""
    brain = damaged[0]
    _damage(brain, TWO)
    with pytest.raises(LedgerError, match=f"^SHARED_OLD_BROKEN: {ONE} no longer .*; {TWO} no"):
        sh.teach(brain, AFTER, SEED, **OLD)


def test_a_missing_solve_record_ends_no_new_problem(ready, monkeypatch):  # noqa: F811
    """A 2026-12-29: the pose refuses the brain for it, for good."""
    brain = ready[0]
    ledger = brain.grower.ledger
    kept = [
        r
        for r in ledger.events()
        if (r.get("kind"), r.get("problem_id")) != (SOLVE_SNAPSHOT_KIND, ONE)
    ]
    assert len(kept) < len(ledger.events())
    monkeypatch.setattr(ledger, "events", lambda: list(kept))
    monkeypatch.setattr(ledger, "record_event", lambda row: pytest.fail(f"wrote {row}"))
    with pytest.raises(LedgerError, match=f"^SHARED_OLD_BROKEN: {ONE} was solved .* is missing"):
        sh.teach(brain, AFTER, SEED, **OLD)


@pytest.fixture
def limited(ready):  # noqa: F811
    """A home of its own, taught with the limited check of saved answers."""
    with home.throwaway_home():
        held = [_made(None)]
        sh.mark(held[0].grower.ledger)
        assert sh.teach(held[0], ONE, SEED, saved=True, **OLD).state == "SOLVED"
        yield held
        held[0].close()


def test_the_limited_check_leaves_nothing_out(limited):
    """A 2026-12-29: at the second problem of a process its own full read isn't due."""
    brain = limited[0]
    rows = len(brain.grower.ledger.events())
    _damage(brain)
    with pytest.raises(LedgerError, match=f"^SHARED_OLD_BROKEN: {ONE} no longer has its saved"):
        sh.teach(brain, AFTER, SEED, saved=True, **OLD)
    assert len(brain.grower.ledger.events()) == rows and AFTER not in brain._g9_actors
    with pytest.raises(PosedRefused, match=f"^ASIDE_ALONE: {ONE} is the only problem solved"):
        brain.set_aside(ONE, SAID)  # E: "the shared units are missing", though nothing is
    _damage(brain)  # mended
    assert sh.teach(brain, AFTER, SEED, saved=True, **OLD).state == "SOLVED"


@pytest.mark.parametrize("saved", [True, False])
def test_what_the_limited_check_missed_over_a_stop_is_reported_first(limited, saved):
    """Its report is how A and B learn that it let something through, also if it is off by now."""
    assert sh.teach(limited[0], TWO, SEED, saved=True, **OLD).state == "SOLVED"
    assert ONE in limited[0]._g9_saved_rows()[-1]["held"]  # from the second problem on
    _damage(limited[0])
    brain = _again(limited)
    rows = len(brain.grower.ledger.events())
    with pytest.raises(SavedReadsMissed):
        sh.teach(brain, AFTER, SEED, saved=saved, **OLD)
    assert ONE in brain._g9_saved_report().read_text()
    assert len(brain.grower.ledger.events()) == rows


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
        == f"ANSWERS_LOST: its saved texts {row['broke']['changed']} are no longer right; "
        "there is no kept save"
    )
    assert row["broke"]["changed"] and list(brain._g9_refused) == [ONE]
    night(brain)
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    brain = _again(damaged)
    assert brain._r2_fault is None and list(brain._g9_refused) == [ONE]
    assert set(brain._g9_actors) == {TWO, AFTER} and not brain._g9_waiting()


def test_beside_it_a_new_problem_is_not_tried_as_a_group(damaged, monkeypatch):
    """D 2026-12-29: the try would hear its wrong answers, and one try is all a problem gets, so
    after the mend it would be grown."""
    brain = damaged[0]
    ledger = brain.grower.ledger
    night = sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD)
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    with pytest.raises(LedgerError, match=f"^SHARED_OLD_BROKEN: {ONE} no longer has its saved"):
        night(brain)
    assert not [r for r in ledger.events() if r.get("problem_id") == NEW]
    _damage(brain)  # mended
    night(brain)
    assert ledger.ledger(NEW).state == "SOLVED" and "composite" in brain._g9_actors[NEW].factory


@pytest.mark.parametrize("group", [False, True])
def test_what_is_set_aside_while_the_look_rests_is_passed_over(ready, group):  # noqa: F811
    brain = ready[0]
    if group:
        _close_for_restart(brain)
        brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
        _night(brain)
    lost = NEW if group else TWO
    _damage(brain, lost)
    asked = [lost]

    def rest(long=False):
        if asked:
            brain.set_aside(asked.pop(), f"{lost} gives wrong answers.")

    brain._practice_rest = rest
    try:
        assert sh.teach(brain, AFTER, SEED, **OLD).state == "SOLVED"
    finally:
        brain._practice_rest = None
    assert not asked and set(brain._g9_actors) >= {ONE, AFTER} and lost not in brain._g9_actors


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
    with pytest.raises(LedgerError, match=f"^SHARED_GROUP_BROKEN: .*{NEW}: .*; {ONE} no longer"):
        sh.teach(brain, AFTER, SEED, **OLD)  # both by name: which one first is told below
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


def test_the_look_at_an_old_group_stops_after_each_text(ready):  # noqa: F811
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
        texts = len(brain._g9_actors[NEW].first_round())
        # before anything is written; one group of full size takes about a minute
        assert stops[: texts + 1] == [(False, 0)] * texts + [(True, 0)]
        stops.clear()
        assert brain._g9_marked_groups_moved([NEW], {}) is None and not stops  # as inside a trial
        # the owner may set the next group aside at a stop (D 2026-12-29)
        group = brain._g9_actors[NEW]
        brain._practice_rest = lambda long=False: long and brain._g9_actors.pop(NEW, None)
        assert brain._g9_marked_groups_moved([NEW, NEW], {}, rest=True) is None
        brain._g9_actors[NEW] = group
    finally:
        brain._practice_rest = None
