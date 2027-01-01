"""T131 order-carrying posed code `event.v2/ticks2` (POSED-ORDER-CODE-DESIGN-R0-1215.md r1, lenses
C+D): the reader reads the last turn's tick-1 fired mask (the fork's own percept) and tick 2 read on
a scratch copy of the fork, concatenated. Fixtures only; READER_CODE_LIVE refuses it on the live
home.
"""

import contextlib
import copy
import json

import pytest
from test_g9_posed_actor import _bind, _saved_one_actor, _teach
from test_posed_event_reader import _held_reads
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import event_code, posed_problem
from snn_data_lake.readout.event_code import CODE_RULE_TICKS, TickCodeLearner

V2 = posed_problem.READER_CODE_TICKS


def _state(pool):
    """The fork's full continuation state (lens D R2: fingerprint) and the percept count."""
    return pool.count, pool.fingerprint()


def _bind_v2(brain, monkeypatch, **extra):
    real = brain.bind_part_d_reader
    monkeypatch.setattr(
        brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V2, **extra})
    )
    return _bind(brain)


def test_the_code_names_its_ticks_and_its_d1_is_the_event_readers():
    assert V2 == CODE_RULE_TICKS and posed_problem.READER_CODES[V2] == 2
    lr = posed_problem._reader_learner(["A", "B"], 3, V2)
    assert type(lr) is TickCodeLearner and lr.n_in == 2 * 256
    one = posed_problem._reader_learner(["A", "B"], 3, posed_problem.READER_CODE_EVENT)
    assert posed_problem.reader_d1(lr) == posed_problem.reader_d1(one)


@pytest.mark.pool
def test_a_v2_actor_reads_two_ticks_and_leaves_the_fork_as_a_one_tick_read_does(monkeypatch):
    """The stamp names (born 256, ticks 2); a teach and a read run; the last turn's features are
    tick 1 = the fork's own percept and tick 2 = the pool's `step` on a copy under the same drive;
    the fork after `_turn_features` equals the fork after the one-tick path (scratch never written
    back)."""
    from snn_data_lake.instruments import g5_readout_cells as cells

    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        stamp = actor.reader.line_stamp()
        assert (stamp["born"], stamp["ticks"], stamp["rule"]) == (256, 2, V2)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        turns = [["cat dog sun sky", "probe", None]]
        pool = posed_problem.reservoir_fork(actor.reader.reservoir_of())
        twin = copy.deepcopy(pool)
        features, _, _ = actor._turn_features(pool, turns, actor.reader.learner.tau, {})
        assert len(features) == 512 and set(features) <= {0.0, 1.0}
        # the one-tick path on the twin: the same pool_features call, nothing more
        feed_seen = []
        real_pf = cells.pool_features

        def spy(p, text, *, feed=None):
            feed_seen.append(list(feed))
            return real_pf(p, text, feed=feed)

        with monkeypatch.context() as m:
            m.setattr(cells, "pool_features", spy)
            check = copy.deepcopy(twin)
            actor._turn_features(check, turns, actor.reader.learner.tau, {})
        tick1 = real_pf(twin, turns[-1][0], feed=feed_seen[0]).tolist()
        assert features[:256] == tick1[:256]
        assert _state(twin) == _state(pool)
        step2 = copy.deepcopy(twin)
        import numpy as np

        from snn_data_lake.instruments import inseparable_mapping as im
        from snn_data_lake.reservoir.recurrent_pool import N_IN, drive

        x = np.zeros(N_IN)
        code = im.code(turns[-1][0])
        x[: len(code)] = code
        u = drive(step2.w_in, x) + np.asarray(feed_seen[0])
        assert features[256:] == np.asarray(step2.step(u), dtype=float).tolist()[:256]


@pytest.mark.pool
def test_a_scratch_tick_written_back_into_the_fork_is_caught(monkeypatch):
    """Mutation red: a variant that reads tick 2 on the fork itself (no copy) leaves the fork in
    another state than the one-tick path does."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        actor = brain._g9_actors["ii.xor"]
        turns = [["cat dog sun sky", "probe", None]]
        base = posed_problem.reservoir_fork(actor.reader.reservoir_of())
        a, b = copy.deepcopy(base), copy.deepcopy(base)
        actor._turn_features(a, turns, actor.reader.learner.tau, {})

        monkeypatch.setattr(
            type(actor),
            "_scratch_ticks",
            lambda self, pool, read: [read(pool)],
        )
        actor._turn_features(b, turns, actor.reader.learner.tau, {})
        assert _state(a) != _state(b)


@pytest.mark.pool
def test_v2_held_answers_and_drives_are_bit_equal_after_a_restart(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V2}))
        _saved_one_actor(brain)
        before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        assert before and all(len(d) for _, d in before)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            actor = again._g9_actors["ii.xor"]
            assert type(actor.reader.learner) is TickCodeLearner
            assert _held_reads(actor, monkeypatch) == before
        finally:
            again.close()


@pytest.mark.pool
def test_a_live_home_v2_bind_is_refused(monkeypatch):
    with _private_brain() as (brain, _):
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(Exception, match="READER_CODE_LIVE"):
            _bind_v2(brain, monkeypatch)


V4 = "event.v2/ticks4"  # deleted on 2026-12-29 (TICKS4-OUT-1229.md)


@contextlib.contextmanager
def _the_build_that_had_ticks4(monkeypatch):
    """The deleted reader as it was: ticks2's rule over four ticks, under its own names."""
    body = {"CODE_RULE": V4, "__module__": event_code.__name__, "__qualname__": "Tick4CodeLearner"}
    old = type("Tick4CodeLearner", (TickCodeLearner,), body)
    real = posed_problem._reader_learner

    def learner(labels, seed, code):
        return old(list(labels), 4 * 256, seed=seed) if code == V4 else real(labels, seed, code)

    with monkeypatch.context() as m:
        m.setattr(event_code, "Tick4CodeLearner", old, raising=False)
        m.setitem(posed_problem.READER_CODES, V4, 4)
        m.setattr(posed_problem, "_reader_learner", learner)
        yield m


def test_ticks4_is_refused_by_name_and_the_text_says_what_can_still_open_it():
    assert V4 not in posed_problem.READER_CODES
    with pytest.raises(
        posed_problem.PosedRefused,
        match="ticks4 .deleted; open this home with the build that saved it",
    ):
        posed_problem._reader_learner(["A", "B"], 3, V4)
    with pytest.raises(posed_problem.PosedRefused, match="reader_code: only") as other:
        posed_problem._reader_learner(["A", "B"], 3, "event.v2/raw")
    assert "event.v2/raw" in str(other.value) and "deleted" not in str(other.value)


@pytest.mark.pool
def test_a_home_saved_with_ticks4_is_refused_by_name_and_keeps_its_lessons(monkeypatch):
    """The refused boot says why and changes no lesson: every journal row is still there, and the
    build that had the reader opens the same home afterwards with the same answers and drives."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    def rows():
        return [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]

    with _private_brain() as (brain, _):
        with _the_build_that_had_ticks4(monkeypatch) as m:
            real = brain.bind_part_d_reader
            m.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V4}))
            _saved_one_actor(brain)
            before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        saved = rows()
        posed = [json.loads(e["source"]) for e in saved if e["kind"] == "posed_problem"]
        assert posed[0]["factory"]["reader_code"] == V4 and "teach" in {v["op"] for v in posed}
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault["phase"] == "reconcile" and "ii.xor" not in again._g9_actors
            assert "got event.v2/ticks4 (deleted; open this home with" in again._r2_fault["cause"]
        finally:
            again.close()
        assert rows()[: len(saved)] == saved
        with _the_build_that_had_ticks4(monkeypatch):
            old = make_brain(seed=0, persist=True)
            try:
                assert old._r2_fault is None and not old._g9_refused
                assert _held_reads(old._g9_actors["ii.xor"], monkeypatch) == before
            finally:
                old.close()


def test_the_capacity_certificate_refuses_the_order_code():
    from snn_data_lake.growth.capacity_certificate import item_ranks

    with pytest.raises(ValueError, match="rank code only"):
        item_ranks(posed_problem._reader_learner(["A", "B"], 0, V2), ["dog cat"])


@pytest.mark.pool
def test_after_a_join_an_open_v2_learner_is_refused_and_a_solved_one_reads_its_born_ticks(
    monkeypatch,
):
    """Lens D R1: on a joined (257-unit) pool an open v2 learner is refused; a solved one reads
    256 born lines per tick, 512 in all (never 2 x 257), and its stamp still says (256, 2)."""
    from test_r1_solved_line_set import _join_one, _read, _reset, _solve

    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        _teach(brain, actor)
        _join_one(brain)
        assert brain.reservoir.n == 257
        _reset(brain)
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            _teach(brain, actor)

    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        _teach(brain, actor)
        _solve(brain)
        stamp = dict(actor.reader.solved)
        assert (stamp["born"], stamp["ticks"]) == (256, 2)
        _join_one(brain)
        _reset(brain)
        seen, encode = [], TickCodeLearner.encode
        monkeypatch.setattr(
            TickCodeLearner,
            "encode",
            lambda self, f: seen.append((self.n_in, len(f))) or encode(self, f),
        )
        actor = brain._g9_actors["ii.xor"]
        assert _read(brain, actor) in actor.reader.labels
        assert seen and set(seen) == {(512, 512)}
        assert actor.reader.solved == stamp


@pytest.mark.pool
def test_a_pool_observer_on_the_fork_refuses_the_scratch_ticks(monkeypatch):
    """Lens D N1: ORDER_CODE_OBSERVER."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        pool = posed_problem.reservoir_fork(actor.reader.reservoir_of())
        pool.observer = lambda *a: None
        with pytest.raises(posed_problem.PosedRefused, match="ORDER_CODE_OBSERVER"):
            actor._turn_features(
                pool, [["cat dog sun sky", "probe", None]], actor.reader.learner.tau, {}
            )


@pytest.mark.pool
def test_the_gate10_key_read_refuses_a_v2_actor(monkeypatch):
    """Lens D N3: posed_keys names the rank code only."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        with pytest.raises(posed_problem.PosedRefused, match="GATE10_REFUSED"):
            actor.posed_keys([[["cat dog sun sky", "probe", None]]])


def test_widen_lines_refuses_the_order_code():
    """Lens D N2: appended lines would break the per-tick layout."""
    from snn_data_lake.readout.interaction_learning import widen_lines

    with pytest.raises(ValueError, match="per-tick layout"):
        widen_lines(posed_problem._reader_learner(["A", "B"], 0, V2), 4)


def test_a_solved_order_code_carrier_restores(monkeypatch):
    """Landing batch 3 (2026-12-22): an order code's solved stamp carries `ticks`; the restore's
    field check must accept it, or a solved v2 actor is refused at every restart."""
    from test_r1_solved_line_set import _solve

    from snn_data_lake.readout.posed_problem import PosedRefused, _stamp_digest

    with _private_brain() as (brain, _):
        _, _, actor = _bind_v2(brain, monkeypatch)
        _teach(brain, actor)
        _solve(brain)
        reader = actor.reader
        saved, stamp = reader.state_dict(bind=True), dict(reader.solved)
        assert saved["behaviour"] and stamp["ticks"] == 2
        reader.load_state_dict(saved)
        assert reader.solved == stamp
        cut = {k: v for k, v in stamp.items() if k not in ("ticks", "digest")}
        saved["solved"] = {**cut, "digest": _stamp_digest(cut)}
        with pytest.raises(PosedRefused, match="READOUT_LINE_MAP_MISMATCH"):
            reader.load_state_dict(saved)


def test_a_solved_order_code_actor_retires_a_unit_and_keeps_its_stamp(monkeypatch):
    """The restore's field check also runs in every restage (expanded, admitted_onto, retired,
    retired_onto): a solved v2 actor gives up a unit and keeps its reader and solved stamp."""
    from test_one_grower_t6b import PID, _owner, _pose_args
    from test_r1_solved_line_set import _solve

    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        real = brain.bind_part_d_reader
        monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": V2}))
        problem, kw = _pose_args(brain)
        brain.grower.pose_taught(brain, problem, **kw)
        brain.grower.run(PID)
        _solve(brain, PID)
        actor = brain._g9_actors[PID]
        ids, stamp = [u.unit_id for u in actor.units], dict(actor.reader.solved)
        assert stamp["ticks"] == 2 and len(ids) >= 2
        staged = actor.retired({"unit_id": ids[0]}, brain._g9_birth_records())
        assert [u.unit_id for u in staged.units] == ids[1:]
        assert staged.reader.solved == stamp
        assert staged.reader.learner._snapshot() == actor.reader.learner._snapshot()
