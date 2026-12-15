"""T131 order code K=4 `event.v2/ticks4` (ORDER-CODE-K4-DESIGN-R0-1215.md): the K=2 reader over
four per-tick masks (tick 1 = the fork's percept, ticks 2-4 on one scratch copy of the fork).
Fixtures only; READER_CODE_LIVE refuses it on the live home.
"""

import copy

import numpy as np
import pytest
from test_g9_posed_actor import _bind, _saved_one_actor, _teach
from test_posed_event_reader import _held_reads
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.event_code import CODE_RULE_TICKS4, Tick4CodeLearner, TickCodeLearner

V4 = posed_problem.READER_CODE_TICKS4


def _bind_v4(brain, monkeypatch):
    real = brain.bind_part_d_reader
    monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V4}))
    return _bind(brain)


def test_k4_names_its_ticks_width_and_keeps_the_event_d1():
    assert V4 == CODE_RULE_TICKS4 and posed_problem.READER_CODES[V4] == 4
    lr = posed_problem._reader_learner(["A", "B"], 3, V4)
    assert type(lr) is Tick4CodeLearner and lr.n_in == 4 * 256
    two = posed_problem._reader_learner(["A", "B"], 3, posed_problem.READER_CODE_TICKS)
    assert type(two) is TickCodeLearner
    one = posed_problem._reader_learner(["A", "B"], 3, posed_problem.READER_CODE_EVENT)
    assert posed_problem.reader_d1(lr) == posed_problem.reader_d1(one)


@pytest.mark.pool
def test_a_k4_actor_reads_four_ticks_on_one_scratch_copy_and_leaves_the_fork(monkeypatch):
    from snn_data_lake.instruments import g5_readout_cells as cells
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.reservoir.recurrent_pool import N_IN, drive

    with _private_brain() as (brain, _):
        _, _, actor = _bind_v4(brain, monkeypatch)
        stamp = actor.reader.line_stamp()
        assert (stamp["born"], stamp["ticks"], stamp["rule"]) == (256, 4, V4)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        turns = [["cat dog sun sky", "probe", None]]
        pool = posed_problem.reservoir_fork(actor.reader.reservoir_of())
        twin = copy.deepcopy(pool)
        feed_seen = []
        real_pf = cells.pool_features

        def spy(p, text, *, feed=None):
            feed_seen.append(list(feed))
            return real_pf(p, text, feed=feed)

        with monkeypatch.context() as m:
            m.setattr(cells, "pool_features", spy)
            features, _, _ = actor._turn_features(pool, turns, actor.reader.learner.tau, {})
        assert len(features) == 1024 and set(features) <= {0.0, 1.0}
        assert len(feed_seen) == 4  # tick 1 + three scratch calls, one feed each (lens D N6)
        one = copy.deepcopy(twin)
        assert features[:256] == real_pf(one, turns[-1][0], feed=feed_seen[0]).tolist()[:256]
        assert pool.count == one.count and pool.fingerprint() == one.fingerprint()
        x = np.zeros(N_IN)
        code = im.code(turns[-1][0])
        x[: len(code)] = code
        u = drive(one.w_in, x) + np.asarray(feed_seen[0])
        later = [np.asarray(one.step(u), dtype=float).tolist()[:256] for _ in range(3)]
        assert features[256:] == [v for t in later for v in t]


@pytest.mark.pool
def test_k4_held_answers_and_drives_are_bit_equal_after_a_restart(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V4}))
        _saved_one_actor(brain)
        before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        assert before and all(len(d) for _, d in before)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            actor = again._g9_actors["ii.xor"]
            assert type(actor.reader.learner) is Tick4CodeLearner
            assert _held_reads(actor, monkeypatch) == before
        finally:
            again.close()


@pytest.mark.pool
def test_a_live_home_k4_bind_is_refused(monkeypatch):
    with _private_brain() as (brain, _):
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(Exception, match="READER_CODE_LIVE"):
            _bind_v4(brain, monkeypatch)


def test_widen_lines_refuses_k4():
    from snn_data_lake.readout.interaction_learning import widen_lines

    with pytest.raises(ValueError, match="per-tick layout"):
        widen_lines(posed_problem._reader_learner(["A", "B"], 0, V4), 4)
