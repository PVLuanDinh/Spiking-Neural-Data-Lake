"""The switch `short_rows`: a lesson's row names how many return connections were open, not one
`true` for each. The brain learns the same, and a process without the switch replays the rows.
Tiny problems."""

import json

import pytest
from test_g3_shared_home import ONE, SEED, TWO, _exams, _small
from test_g9_posed_actor import _bind
from test_g9_trial_door import _teach_value
from test_live_core import _spare
from test_night_practice import OLD, PASSES, _result
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home


def _made(short):
    home.require_isolated_home()
    return make_brain(seed=SEED, persist=True, multi_problem_port=True, short_rows=short)


def _rows():
    rows = [json.loads(e["source"]) for e in home.iter_episodes(kinds=("posed_problem",))]
    return [r for r in rows if r["op"] in ("teach", "read")]


def _digests(brain):
    return [_result(brain, pid)[2:] for pid in (ONE, TWO)]


@pytest.mark.parametrize("core", [None, "many_brains.v2", "many_brains.v3"])
def test_a_brain_with_short_rows_learns_the_same_and_opens_without_the_switch(monkeypatch, core):
    _small(monkeypatch)
    _exams(monkeypatch, PASSES)
    _spare(monkeypatch)
    settings = {**OLD, "exam": "exam.v2", "core": core} if core else OLD
    ends, rows = [], []
    for short in (True, False):
        with home.throwaway_home():
            brain = _made(short)
            try:
                sh.mark(brain.grower.ledger)
                for pid in (ONE, TWO):  # the second one through trials and their commits
                    if (
                        short and pid == TWO
                    ):  # nothing is saved from here: the start replays these rows
                        monkeypatch.setattr(
                            brain, "_flush_interaction_learner", lambda *a, **k: True
                        )
                    assert sh.teach(brain, pid, SEED, **settings).state == "SOLVED"
                ends.append([_result(brain, pid) for pid in (ONE, TWO)])
                rows.append(_rows())
                if short:  # another process, which writes full rows, reads the short ones
                    before = _digests(brain)
                    _close_for_restart(brain)
                    brain = _made(False)
                    assert brain._r2_fault is None and not brain._g9_refused
                    assert _digests(brain) == before
            finally:
                brain.close()
    assert ends[0] == ends[1]
    short, full = rows
    assert any(type(r["return_mask"]) is int for r in short)
    assert all(type(r["return_mask"]) is list for r in full)
    assert not any(type(r["return_mask"]) is list and r["return_mask"] for r in short)
    assert [{**r, "return_mask": pp.open_mask(r["return_mask"])} for r in short] == full


ROW = {
    "op": "teach",
    "problem_id": "x",
    "turns": [["a", "probe", "GOAL"]],
    "shifted_label": None,
    "neuron_mask": [True, True],
    "return_mask": [True, True, True],
    "return_neutered": False,
}


def test_only_a_wholly_open_mask_is_shortened():
    assert pp.short_row(ROW)["return_mask"] == 3 and ROW["return_mask"] == [True] * 3
    assert json.loads(pp.posed_source(pp.short_row(ROW))) == pp.short_row(ROW)
    for mask in ([], [True, False], 3):
        assert pp.short_row({**ROW, "return_mask": mask})["return_mask"] == mask
    assert "return_mask" not in pp.short_row({"op": "solved"})


@pytest.mark.parametrize("bad", [0, -1, True, 2.0, "3", None])
def test_another_mask_is_no_row(bad):
    with pytest.raises(pp.PosedRefused, match="actual circuit masks"):
        pp.posed_source({**ROW, "return_mask": bad})


@pytest.mark.parametrize("wrong", [1, 10**12])
def test_a_wrong_number_is_refused_by_name_and_never_written_out(wrong):
    """RED: a list made from the number before its length is compared; 10**12 fills the machine."""
    with _private_brain() as (brain, _):
        _bind(brain)
        actor = brain._g9_actors["ii.xor"]
        assert len(actor.port.rows) > 1
        row = pp.short_row(_teach_value(actor))
        actor.validate_effect(row)
        with pytest.raises(pp.PosedRefused, match="complete actual readout"):
            actor.validate_effect({**row, "return_mask": wrong})
