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
    # moved at G2's registration (COMPOSE-GUARDS-1215.md): exactly the registered compose ids
    # (2026-12-21: + G2 2.20's cq.projx/projt/nand, all kind "compose"; G10 X1's
    # hx.draw joins with landing C)
    assert {p for p in tp.PROBLEMS if posed_problem.is_compose(p)} == {
        "cq.and",
        "cq.null",
        "cq.projx",
        "cq.projt",
        "cq.nand",
    }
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


# The engine-pairing refusals of 944165948 (COMPOSE_PAIRING_REFUSED) retired with the compose-aware
# pairing (claude/compose-pairing-1215): its reds run on the real ids in
# tests/test_posed_compose_guards_real.py; a planted kind has no compose items to pair.
