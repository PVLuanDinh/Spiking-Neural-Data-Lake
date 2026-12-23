"""T131 order code K=4 door parity (ORDER-CODE-K4-DESIGN-R0-1215.md, lens D R2): the K=2 door
re-run (same 2 named exclusions, same behaviour red) with every bind carrying event.v2/ticks4."""

import pytest
from test_posed_order_code_door import *  # noqa: F403

from snn_data_lake.engine.brain import Brain
from snn_data_lake.readout import posed_problem


@pytest.fixture(autouse=True)
def _marked_binds(monkeypatch):
    real = Brain.bind_part_d_reader

    def marked(self, factory):
        return real(self, {**factory, "reader_code": posed_problem.READER_CODE_TICKS4})

    monkeypatch.setattr(Brain, "bind_part_d_reader", marked)


@pytest.mark.pool
def test_the_door_binds_here_carry_ticks4():
    """The override above is the fixture in force: a door bind builds the K=4 learner."""
    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout.event_code import Tick4CodeLearner

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        assert type(actor.reader.learner) is Tick4CodeLearner
