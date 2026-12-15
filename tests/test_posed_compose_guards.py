"""G2 amendment 2.19 (docs PR 92 bb85cc952, g2-taught-problems.md 2.19.7 item 3, 2.19.8 items 1
and 7): the posed-path guards for the `compose` kind. The kind is not registered yet, so a
registered problem is PLANTED as compose (kind + parts) in-process; fixtures only."""

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, Q, _q_factory, _three
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused


def _plant(monkeypatch, pid, parts):
    monkeypatch.setattr(tp.PROBLEMS[pid], "kind", "compose")
    monkeypatch.setattr(tp.PROBLEMS[pid], "parts", tuple(parts), raising=False)


def test_is_compose_reads_the_registered_kind(monkeypatch):
    # moved at G2's registration (COMPOSE-GUARDS-1215.md): exactly the two registered compose ids
    assert {p for p in tp.PROBLEMS if posed_problem.is_compose(p)} == {"cq.and", "cq.null"}
    assert not posed_problem.is_compose("no.such.id")
    _plant(monkeypatch, Q, PARTS)
    assert posed_problem.is_compose(Q)


@pytest.mark.pool
def test_a_compose_q_binds_as_a_composite_over_its_own_parts(monkeypatch):
    _plant(monkeypatch, Q, PARTS)
    with _private_brain() as (brain, _):
        _three(brain)
        assert Q in brain._g9_actors


@pytest.mark.pool
def test_a_solo_compose_bind_is_refused(monkeypatch):
    _plant(monkeypatch, Q, PARTS)
    with _private_brain() as (brain, _):
        # merged with G3's ledger guards (PR 23 60bb8ea15, at the G2 2.19 registration) the ledger
        # refuses a solo compose open first: either refusal holds the line and nothing is bound
        with pytest.raises((PosedRefused, LedgerError), match="COMPOSE_(COMPOSITE_ONLY|SOLO)"):
            _bind(brain, problem_id=Q, first=40, origin="constructed")
        assert Q not in brain._g9_actors


@pytest.mark.pool
def test_a_compose_q_over_other_parts_is_refused(monkeypatch):
    _plant(monkeypatch, Q, list(reversed(PARTS)))  # same parts, other order
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        with pytest.raises(PosedRefused, match="COMPOSE_COMPOSITE_ONLY"):
            brain.bind_part_d_reader(_q_factory(brain))
        assert Q not in brain._g9_actors


@pytest.mark.pool
def test_a_compose_id_as_a_composite_part_is_refused(monkeypatch):
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        _plant(monkeypatch, PARTS[1], ["ii.xor", "c1d"])
        with pytest.raises(PosedRefused, match="COMPOSE_NOT_A_PART"):
            brain.bind_part_d_reader(_q_factory(brain))
        assert Q not in brain._g9_actors


@pytest.mark.pool
def test_engine_pairing_refuses_a_compose_q_and_reads_a_plain_composite(monkeypatch):
    with _private_brain() as (brain, _):
        _three(brain)
        assert brain.held_output_record(Q)["digest"]
        assert brain._g9_composite_probe(Q, {})
        _plant(monkeypatch, Q, PARTS)
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain.held_output_record(Q)
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain._g9_composite_probe(Q, {})


@pytest.mark.pool
def test_a_compose_q_cannot_be_solve_marked_until_the_pairing_lands(monkeypatch):
    """Lens D R1 / lens C 3 (the wide fail-closed effect, pinned): the solve mark reads the
    composite probe, so a compose Q's mark refuses (COMPOSE_PAIRING_REFUSED) with every part solved;
    a plain composite's mark goes through the probe."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        for part in (a, b):
            monkeypatch.setattr(part.reader, "solved", {"planted": True})
        value = {"op": "solved", "problem_id": Q}
        assert "composite_solved" in brain._g9_composite_solved(dict(value))
        _plant(monkeypatch, Q, PARTS)
        with pytest.raises(PosedRefused, match="COMPOSE_PAIRING_REFUSED"):
            brain._g9_composite_solved(dict(value))
