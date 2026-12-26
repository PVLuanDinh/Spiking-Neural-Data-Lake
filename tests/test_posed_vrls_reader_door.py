"""T131 vrls r1 red 14 (door parity): the G9 posed door reds re-run with every bind through
Brain.bind_part_d_reader carrying `reader_code = event.v3/vrls160` (some reds also build unmarked
incumbent controls directly), the door's default arm RSTDP_BRAIN bound as RSTDP_D (the one arm
the online ridge read takes: RSTDP_BRAIN teaches by a scalar reward, which has no ridge target).
Reds whose form the marker refuses, or that read the incumbent's spike-timing weights, are
excluded by name (EXCLUDED, with the measured reason); every other door red must pass."""

import pytest
import test_g9_posed_actor as _door
from test_g9_posed_actor import *  # noqa: F403  (re-collect the door reds under this module's fixture)

from snn_data_lake.engine.brain import Brain
from snn_data_lake.readout import posed_problem

#: door reds not re-run with the marker, and why (filled from the measured run, design r1 red 14)
EXCLUDED = {
    "test_readout_and_return_masks_freeze_actual_weights": (
        "measured 2026-12-21: its partial neuron mask is refused by VRLS_MASK before anything is "
        "remembered (one teach moves every label's row); test_posed_vrls_reader.py's partial-mask "
        "red pins the refusal"
    ),
    "test_learned_return_changes_brains_own_next_answer_untrained_and_random_do_not": (
        "measured 2026-12-21: return rows move exactly 0 in arm RSTDP_D; the incumbent bound "
        "RSTDP_D without the marker fails the same assert (lens C, 2026-12-22), so the arm is the "
        "cause; R-PLAIN-INERT on a vrls actor (red 11) pins it"
    ),
}

for _name in EXCLUDED:
    globals().pop(_name, None)


@pytest.fixture(autouse=True)
def _marked_binds(monkeypatch):
    real = Brain.bind_part_d_reader

    def marked(self, factory):
        arm = "RSTDP_D" if factory.get("arm") == "RSTDP_BRAIN" else factory.get("arm")
        return real(self, {**factory, "reader_code": posed_problem.READER_CODE_VRLS, "arm": arm})

    monkeypatch.setattr(Brain, "bind_part_d_reader", marked)


def test_a_learner_that_no_longer_behaves_as_saved_is_refused_with_its_files_unchanged(
    monkeypatch,
):
    """The door's behaviour red with the reader's own score rule changed (VrlsLearner answers by
    `_label_drives`; the door's patch of the incumbent's `_drive` does not reach it)."""
    from test_g9_posed_actor import _private_brain, _saved_one_actor

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.online_ridge import VrlsLearner

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        drives = VrlsLearner._label_drives
        monkeypatch.setattr(
            VrlsLearner,
            "_label_drives",
            lambda self, *a, **k: [2.0 * v for v in drives(self, *a, **k)],
        )
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def test_a_teach_rule_that_changed_is_refused_with_its_files_unchanged(monkeypatch):
    """The door's teach-leg red with the reader's own solve step doubled (VrlsLearner never calls
    the incumbent's `_deposit`, so the door's patch of it does not reach the reader)."""
    from test_g9_posed_actor import _private_brain, _saved_one_actor

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.online_ridge import VrlsLearner

    interact = VrlsLearner.interact

    def doubled(self, *a, **k):
        before = self._vrls["w"]
        out = interact(self, *a, **k)
        after = self._vrls["w"]
        self._vrls["w"] = [
            [b + 2.0 * (x - b) for b, x in zip(rb, rx, strict=True)]
            for rb, rx in zip(before, after, strict=True)
        ]
        return out

    with _private_brain() as (brain, _):
        _saved_one_actor(brain)
        monkeypatch.setattr(VrlsLearner, "interact", doubled)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def test_the_probe_runs_at_checkpoint_write_and_never_per_event(monkeypatch):
    """The door's red without its producer-arm line: the online ridge read binds on RSTDP_D, which
    has no producer, so the check is that every flushed carrier is bound (its digest written)."""
    from test_g9_posed_actor import _bind, _private_brain, _saved, _teach

    calls, real = [], posed_problem.behaviour_digest

    def counted(reader):
        calls.append(reader.problem_id)
        return real(reader)

    monkeypatch.setattr(posed_problem, "behaviour_digest", counted)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _bind(brain, origin="constructed", problem_id="ii.twin", first=10)
        for _ in range(3):
            _teach(brain, actor)
        assert calls == []
        assert brain._flush_interaction_learner()
        assert sorted(calls) == ["ii.twin", "ii.xor"]
        assert actor.reader.producer is None  # RSTDP_D: nothing to bind but the digest
        for pid in calls:
            assert _saved(pid)[1]["reader"]["items"]["behaviour"]["items"]["digest"]


def test_the_door_module_is_the_one_re_run():
    assert _door.__name__ == "test_g9_posed_actor"
