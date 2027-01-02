"""The sleep install of a posed reader (`Brain.consolidate_posed`) is gone (2027-01-02). It was
never switched on: at sleep it could write a solver's separator into a reader that had not learned
it. A home that holds its row, or a saved reader that carries its mark, is refused BY NAME; nothing
is skipped."""

import gc
import json

import pytest
from test_g9_posed_actor import _bind
from test_g10_composite_port import Q, _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.readout import posed_problem as pp

TWIN, XOR = "ii.twin", "ii.xor"
#: the row as the removed code wrote it (its checker wanted exactly these fields)
ROW = {
    "op": "consolidate",
    "problem_id": TWIN,
    "consolidate_v": "certificate_install_v1",
    "night": 1,
    "rows": [[0.5] * 256] * 6,
    "certificate": {"kind": "SEPARABLE_IN_CONE"},
    "guards": {},
    "overwritten": {"digest": "0" * 64, "replay_position": None},
}
SOLVED = {
    "op": "solved",
    "problem_id": TWIN,
    "provenance": "certificate-installed, not learned",
}


@pytest.mark.parametrize("row", [ROW, SOLVED], ids=["install", "its solve"])
def test_the_rows_of_the_install_are_refused_by_name(row):
    with pytest.raises(pp.PosedRefused, match="POSED_INSTALL_RETIRED"):
        pp.posed_source(row)
    with pytest.raises(pp.PosedRefused, match="POSED_INSTALL_RETIRED"):
        pp.posed_source({**row, "bracket": "b"})


@pytest.mark.parametrize("saved_after", [False, True], ids=["row after save", "save after row"])
def test_a_home_that_holds_an_install_opens_closed_to_learning_and_says_why(
    monkeypatch, saved_after
):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _bind(brain, problem_id=TWIN, origin="constructed", arm="RSTDP_D")
        if not saved_after:
            assert brain._flush_interaction_learner()
        with monkeypatch.context() as m:  # as the older build's writer
            line = json.dumps(ROW, sort_keys=True, separators=(",", ":"))
            slots = {"source": line, "target": TWIN, "provenance": "posed"}
            m.setattr(pp, "posed_source", lambda v: line)
            assert brain._append_learner_event("posed_problem", slots)
        if saved_after:
            brain._flush_interaction_learner()
        n = len(_sources())
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert "POSED_INSTALL_RETIRED" in again._r2_fault["cause"]
            assert len(_sources()) == n and _sources()[-1]["op"] == "consolidate"  # row is kept
        finally:
            again.close()
            del again
            gc.collect()


def test_a_saved_reader_that_carries_the_mark_is_refused_by_name():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=TWIN, origin="constructed", arm="RSTDP_D")
        brain._g9_copy_slice((TWIN,))  # the codec round trip works without the mark
        brain._g9_actors[TWIN].factory["installed"] = {"night": 1}
        with pytest.raises(pp.PosedRefused, match="POSED_INSTALL_RETIRED"):
            brain._g9_copy_slice((TWIN,))


# ---- kept from test_posed_sleep_install.py: they hold for code that stays ----------------------
@pytest.mark.parametrize("mark", pp.POST_BIND_MARKS)
def test_a_bind_row_carrying_a_post_bind_mark_is_refused(mark):
    """The marks arrive only through their own rows; a live or replayed bind row carrying one is
    refused (the bind check reads the plain factory field set)."""
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=TWIN, origin="constructed", arm="RSTDP_D")
        factory = {**brain._g9_actors[TWIN].factory, mark: {"planted": True}}
        with pytest.raises(pp.PosedRefused, match="factory fields"):
            pp.posed_source({"op": "bind", "problem_id": TWIN, "factory": factory})
        with pytest.raises(pp.PosedRefused, match="factory fields"):
            brain._g9_apply_source({"op": "bind", "problem_id": XOR, "factory": factory})


def test_codec_copies_of_really_taught_and_solved_actors_read_byte_equal():
    """On a port Brain, codec copies (`_g9_copy_slice`) of a really taught and solved ii.xor, a
    solved ii.twin and a solved composite read held_out byte-equal to the live actors, staged one at
    a time and all together. Nothing planted."""
    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        _teach(brain, a)
        _bind_q(brain, w_target=0.9)
        for pid in (XOR, TWIN, Q):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        assert "composite_solved" in brain._g9_actors[Q].factory
        live = {p: brain.held_output_record(p)["digest"] for p in brain._g9_actors}
        copies, _ = brain._g9_copy_slice(brain._g9_slice_pids(Q))
        assert set(copies) == {XOR, TWIN, Q}
        staged_all = {**brain._g9_actors, **copies}
        assert {p: brain.held_output_record(p, staged_all)["digest"] for p in live} == live
        for one in copies:
            staged = {**brain._g9_actors, one: copies[one]}
            assert {p: brain.held_output_record(p, staged)["digest"] for p in live} == live
