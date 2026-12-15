"""The posed-path compose guard reds (tests/test_posed_compose_guards.py, PR 93 944165948) re-run
on the REAL registered ids cq.and / cq.null (G2 2.19), with nothing planted: that file planted the
kind on c1d because the kind was not registered yet."""

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, _q_factory
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused, composite_sources

CQ = ("cq.and", "cq.null")


def test_the_registered_kind_matches_what_the_guards_read():
    for pid in CQ:
        assert tp.PROBLEMS[pid].kind == "compose"
        assert tuple(tp.PROBLEMS[pid].parts) == tuple(PARTS) == ("ii.xor", "ii.twin")


def _parts(brain):
    _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
    _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")


def _q(brain, pid, parts=PARTS):
    """alpha route's Q factory under `pid`, with its keyed sources rebuilt for `parts`."""
    factory = _q_factory(brain)
    labels, row = factory["labels"], factory["attachments"][0]
    keyed = composite_sources(list(parts), labels)
    factory["problem_id"] = pid
    factory["source_signs"] = {s: 1 for s in (*labels, *keyed)}
    factory["attachments"] = [{**row, "source": s, "weight": 0.0} for s in keyed]
    factory["composite"] = {**factory["composite"], "parts": list(parts)}
    return factory


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_binds_over_its_own_parts_and_its_pairing_refuses(pid):
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, pid))
        assert brain._r2_fault is None and pid in brain._g9_actors
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain.held_output_record(pid)
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain._g9_composite_probe(pid, {})


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_bound_solo_is_refused(pid):
    with _private_brain() as (brain, _):
        # composed with G3's ledger guards (PR 23 60bb8ea15) the ledger refuses first, before the
        # posed check: either refusal holds the line and nothing is bound
        with pytest.raises((PosedRefused, LedgerError), match="COMPOSE_(COMPOSITE_ONLY|SOLO)"):
            _bind(brain, problem_id=pid, first=40, origin="constructed")
        assert pid not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_over_its_parts_reversed_is_refused(pid):
    with _private_brain() as (brain, _):
        _parts(brain)
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            brain.bind_part_d_reader(_q(brain, pid, list(reversed(PARTS))))
        assert pid not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_as_a_part_is_refused(pid):
    with _private_brain() as (brain, _):
        _parts(brain)
        with pytest.raises(PosedRefused, match="COMPOSE_NOT_A_PART"):
            brain.bind_part_d_reader(_q(brain, "c1d", ["ii.xor", pid]))
        assert "c1d" not in brain._g9_actors


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_q_cannot_be_solve_marked_until_the_pairing_lands(pid, monkeypatch):
    with _private_brain() as (brain, _):
        _parts(brain)
        brain.bind_part_d_reader(_q(brain, pid))
        for part in PARTS:
            monkeypatch.setattr(brain._g9_actors[part].reader, "solved", {"planted": True})
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain._g9_composite_solved({"op": "solved", "problem_id": pid})


@pytest.mark.pool
@pytest.mark.parametrize("pid", CQ)
def test_a_real_compose_id_bound_solo_is_refused_by_the_posed_guard_alone(pid, monkeypatch):
    """Lens B round 2: with G3's ledger guards off, the bind path itself refuses, exactly."""
    from snn_data_lake.growth.growth_loop import Ledger

    monkeypatch.setattr(Ledger, "_compose_parts", staticmethod(lambda p: None))
    with _private_brain() as (brain, _):
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            _bind(brain, problem_id=pid, first=40, origin="constructed")
        assert pid not in brain._g9_actors
