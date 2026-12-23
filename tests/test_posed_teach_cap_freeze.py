"""Teach cap vs solved freeze (A+B 2026-12-07 14:06Z, relayed): a SOLVED reader that is taught is
refused by the freeze, by name (G9_SOLVED_FROZEN), at the cap as below it. Before the fix the door's
cap check ran first and refused a solved reader at its cap with "POSED_TEACH_CAP: ... is unsolved".
An UNSOLVED reader at its cap is still refused with POSED_TEACH_CAP."""

import pytest
from test_posed_reader_rule import _bind_marked, _epoch
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout.posed_problem import PosedRefused

CAP = 8  # two ii.twin epochs (4 items each)


def _taught_to(brain, cap):
    _, _, a = _bind_marked(brain, problem_id="ii.twin", arm="RSTDP_D", teach_cap=cap)
    for _ in range(CAP // 4):
        _epoch(brain, a, "ii.twin")
    assert a.teaches == CAP
    return a


def _one_more(brain, a):
    from test_posed_reader_rule import _items, _masks

    brain.learn_part_d_episode("ii.twin", _items("ii.twin")[0], **_masks(a))


@pytest.mark.parametrize("cap", [CAP, 100], ids=["at_cap", "below_cap"])
def test_a_solved_reader_taught_is_refused_by_the_freeze_by_name(cap):
    with _private_brain() as (brain, _):
        a = _taught_to(brain, cap)
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.twin"})
        assert a.reader.solved is not None
        with pytest.raises(PosedRefused, match="G9_SOLVED_FROZEN") as exc:
            _one_more(brain, a)
        assert "POSED_TEACH_CAP" not in str(exc.value)
        assert a.teaches == CAP


def test_an_unsolved_reader_at_its_cap_is_still_refused_by_the_cap():
    with _private_brain() as (brain, _):
        a = _taught_to(brain, CAP)
        assert a.reader.solved is None
        with pytest.raises(PosedRefused, match="POSED_TEACH_CAP"):
            _one_more(brain, a)
        assert a.teaches == CAP
