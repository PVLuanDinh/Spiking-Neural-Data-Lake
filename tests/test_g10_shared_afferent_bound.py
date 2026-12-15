"""Shared-admit owed item (reach filter r1 Q4; A+B 09:18Z): `afferent_bound`'s premise restated
for a shared population. The bound assumes a row's successive arrivals are at least 1.0 apart, and
its docstring says that spacing is ONE actor's clock. On a shared population two actors teach onto
rows of one learned half, so this red pins that (a) each actor's return queue is its own (another
actor's events never enter it), (b) on every actor's queue each row's arrivals stay at least 1.0
apart under interleaved teaching, and (c) a held read starts from the reset context whatever the
other actor did. The reach filter's gate (`posed_problem.REACH_FILTER_GATE`) names this test."""

import pytest
from test_g9_posed_actor import _teach
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _twin_episode, _two

from snn_data_lake.readout.taught_problems import PROBLEMS


def _gaps(port):
    by_row = {}
    for k, arrival in port.pending:
        by_row.setdefault(k, []).append(arrival)
    return [b - a for v in by_row.values() for a, b in zip(v, v[1:], strict=False)]


@pytest.mark.pool
def test_shared_population_queues_are_per_actor_and_arrivals_stay_one_apart():
    xor_episode = next(iter(PROBLEMS["ii.xor"].teach_epochs(0, 1)))[0]
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        a, b = brain._g9_actors["ii.xor"], brain._g9_actors["ii.twin"]
        assert a.population is b.population and a.port is not b.port
        gaps = []
        for _ in range(4):
            _teach(brain, brain._g9_actors["ii.xor"], xor_episode)
            before = list(brain._g9_actors["ii.xor"].port.pending)
            _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
            # (a) the other actor's events never enter this actor's queue
            assert brain._g9_actors["ii.xor"].port.pending == before
        for pid in ("ii.xor", "ii.twin"):
            g = _gaps(brain._g9_actors[pid].port)
            gaps += g
            assert not g or min(g) >= 1.0, (pid, min(g))  # (b)
        assert gaps  # rows really repeat on at least one queue
        # (c) a held read starts from the reset context, whatever ii.twin did just before
        a = brain._g9_actors["ii.xor"]
        a.read_held([[t.text, t.role, None] for t in xor_episode])
        empty = a.last_held_afferents
        _teach(brain, brain._g9_actors["ii.twin"], _twin_episode())
        a = brain._g9_actors["ii.xor"]
        a.read_held([[t.text, t.role, None] for t in xor_episode])
        assert a.last_held_afferents == empty
