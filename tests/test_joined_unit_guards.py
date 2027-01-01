"""What stays of PR 223's guards for a unit that joined THE reservoir, in a brain with solved
problems (docs/handoff/JOIN-TEST-BRAIN-DESIGN-1228.md section 10; the join at the solve is gone).
Eight taught and eight exam texts per problem and scripted exams, as test_g3_shared_home: these
check the bookkeeping, not learning. Throwaway homes, an exposed seed."""

import numpy as np
import pytest
from test_g3_shared_home import FOUR, ONE, SEED, TWO, _answers, _script, _small, _solve_first

from snn_data_lake.engine.brain import RESERVOIR_POOL_TAG
from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home


@pytest.fixture
def solved(monkeypatch):
    """A brain that solved ONE with nine units."""
    _small(monkeypatch)
    with home.throwaway_home():
        brain = gc.make(SEED)
        sh.mark(brain.grower.ledger)
        _solve_first(brain, monkeypatch)
        try:
            yield brain
        finally:
            brain.close()


def _join(brain, then=lambda: None):
    """ONE's first unit joins THE reservoir through the one step; `then` runs after its rows."""
    actor = brain._g9_actors[ONE]
    unit = min(actor.segment_units(), key=lambda u: u.unit_id)

    def change(pool, ledger):
        fr.join_sleep_batch(
            pool,
            np.asarray(actor.segment_feed()),
            actor.segment_units(),
            {unit.unit_id: fr.inherited_encoder_row(unit, pool)},
            ledger,
            pool_tag=RESERVOIR_POOL_TAG,
            read_held=lambda p, left: {ONE: (True,)},
            readers=pp.pool_readers(brain),
        )
        then()

    brain.change_reservoir(change)
    assert brain.reservoir._unit_ids == {256: unit.unit_id}
    return unit.unit_id


def test_a_change_is_taken_up_by_the_solved_reader_also_when_it_raises_late(solved, monkeypatch):
    """Learning stays open, so solved readers and held grid readers go on with the grown pool."""
    before, bound = _answers(solved, ONE), []
    reader = solved._g9_actors[ONE].reader
    monkeypatch.setattr(solved, "rebind_grid_held", bound.append)

    def late():
        raise RuntimeError("after the join")

    with pytest.raises(RuntimeError, match="after the join"):
        _join(solved, then=late)
    assert solved.reservoir.n == 257 and solved._r2_fault is None and bound == [None]
    now = reader.state_dict()
    reader.load_state_dict(now)  # what a restored copy of it, a boot's or a trial's, holds
    assert reader.state_dict() == now and _answers(solved, ONE) == before


def test_a_unit_with_a_live_pool_line_is_not_retired(solved):
    unit = _join(solved)
    got = solved.retire_posed_unit(ONE, unit, ledger=solved.grower.ledger)
    assert got["reason"].startswith("JOINED: ") and unit in solved._g9_actors[ONE].segment_ids()


def _law_columns(brain):
    loops = {str(k): {"feed": None, "return": []} for k in range(9)}
    return fr.apply_feed_law(
        brain.reservoir, SEED, TWO, gc.BATCH, loops, name="join_law_ordinal.v3"
    )[0]


def test_a_join_moves_no_later_feed_column(solved):
    columns = _law_columns(solved)
    _join(solved)
    assert _law_columns(solved) == columns


def test_an_admission_on_another_pool_than_the_law_was_drawn_on_is_refused(solved, monkeypatch):
    """Owed since 2026-12-05: the feed law's pool is checked at every admission too."""
    loop = sh.pose(solved, TWO, SEED)
    _script(monkeypatch, loop, [*FOUR, "pass"])
    real = type(loop.learner).admit

    def moved(self, units, labels, ticket):
        with monkeypatch.context() as m:
            m.setattr(solved.reservoir, "params_fingerprint", lambda: 1)
            return real(self, units, labels, ticket)

    monkeypatch.setattr(loop.learner, "admit", moved.__get__(loop.learner))
    with pytest.raises(pp.PosedRefused, match="FEED_LAW_POOL"):
        solved.grower.run(TWO)
    assert not solved._g9_actors[TWO].segment_units()


def test_a_bind_row_with_pool_lines_is_refused(solved):
    """The practice brains' field is no field any more: their homes don't open as something else."""
    factory = sh._start_factory(solved, TWO, SEED)[0]
    with pytest.raises(pp.PosedRefused):
        pp.PosedActor({**factory, "pool_lines": [1]}, {}, solved._reservoir_of)
