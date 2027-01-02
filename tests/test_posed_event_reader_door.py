"""T131 pre-data r1 bar 3 (door parity): the G9 posed door reds re-run with every bind carrying
`reader_code = event.v1/raw` (E.S1). Reds whose bind form the marker refuses by construction are
excluded by name (EXCLUDED, with the reason); every other door red must pass with the marker on."""

import pytest
import test_g9_posed_actor as _door
from test_g9_posed_actor import *  # noqa: F403  (re-collect the door reds under this module's fixture)

from snn_data_lake.engine.brain import Brain
from snn_data_lake.readout import posed_problem

#: door reds not re-run with the marker, and why (filled from the measured run, pre-data r1 bar 3)
EXCLUDED = {
    "test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not": (
        "return rows move exactly 0 on a marked actor (the marker requires delay 0; dated line on "
        "posed-plain-return-inert-RULING-1215.md); R-PLAIN-INERT on a marked actor pins it"
    ),
}

for _name in EXCLUDED:
    globals().pop(_name, None)


@pytest.fixture(autouse=True)
def _marked_binds(monkeypatch):
    real = Brain.bind_part_d_reader

    def marked(self, factory):
        return real(self, {"reader_code": posed_problem.READER_CODE_EVENT, **factory})

    monkeypatch.setattr(Brain, "bind_part_d_reader", marked)


def test_a_learner_that_no_longer_behaves_as_saved_is_refused_with_its_files_unchanged(
    monkeypatch,
):
    """The door's behaviour red with E.S1's own drive rule changed (E.S1 overrides `_drive` and
    `_label_drives`, so the door's patch of the incumbent's `_drive` does not reach it)."""
    from test_g9_posed_actor import _private_brain, _saved_one_actor

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.event_code import EventCodeLearner

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        drive, drives = EventCodeLearner._drive, EventCodeLearner._label_drives
        monkeypatch.setattr(
            EventCodeLearner, "_drive", lambda self, *a, **k: 2.0 * drive(self, *a, **k)
        )
        monkeypatch.setattr(
            EventCodeLearner,
            "_label_drives",
            lambda self, *a, **k: [2.0 * v for v in drives(self, *a, **k)],
        )
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


@pytest.mark.pool
@pytest.mark.parametrize("code", [posed_problem.READER_CODE_EVENT, posed_problem.READER_CODE_VRLS])
def test_a_judged_read_does_not_depend_on_carried_arrivals(monkeypatch, code):  # noqa: F811
    """The door's red for every coded reader, with return weights of 1.0. At the door's 0.2 an
    arrival 12 steps old was too weak to change which pool neurons fire, so event.v1/raw's control
    saw the same input with and without it (the gap left open on 2026-12-15, closed 2027-01-01)."""
    bind = Brain.bind_part_d_reader

    def stronger(self, factory):
        rows = [{**r, "weight": 1.0} for r in factory["attachments"]]
        arm = {"arm": "RSTDP_D"} if code == posed_problem.READER_CODE_VRLS else {}
        return bind(self, {**factory, "attachments": rows, "reader_code": code, **arm})

    monkeypatch.setattr(Brain, "bind_part_d_reader", stronger)
    _door.test_a_judged_read_does_not_depend_on_carried_arrivals(monkeypatch)


def test_the_door_module_is_the_one_re_run():
    assert _door.__name__ == "test_g9_posed_actor"
