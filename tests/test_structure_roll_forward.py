"""T117a, owed before the first live join (R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md section 13): a join
or leave row written before a kill, whose change never reached the reservoir's record, is applied by
the next boot (or the boot stops learning by name), and a change to THE reservoir goes through one
step that saves it. Scratch homes only."""

import copy

import pytest
from test_g9_posed_actor import _bind, _teach
from test_join_leave import ADMISSION, NO_SOLVED, VALUES, _feed, _row
from test_r1_solved_line_set import _reset
from test_r2_live_widening import _live
from test_r2_replay_hydration import _private_brain

from snn_data_lake.engine import brain as B
from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import Ledger

TAG = B.RESERVOIR_POOL_TAG
IDS = (940, 941, 942)


def _admitted(brain):
    """Three born units of problem "p" on the brain's own ledger, their feed columns with them."""
    ledger = Ledger._over_owner_store(brain._g9_store, VALUES)
    batch = tuple(
        GrownUnit(uid, (0.0,) * 52, 1.0, 12, -1 if uid == IDS[-1] else 1, (0.0,)) for uid in IDS
    )
    labels, _ = ADMISSION(batch, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False)
    ledger.record_units(batch, labels, "p", 0)
    return ledger, batch


def _join(pool, ledger, batch, uid):
    w = _feed(256, batch)
    w = fr.np.vstack([w, fr.np.zeros((pool.n - 256, len(batch)))])
    return fr.join_fed_unit(pool, w, batch, uid, _row(pool), ledger, pool_tag=TAG, coin=False)[2]


def _leave(pool, ledger, uid):
    fr.leave_joined_unit(pool, uid, ledger, pool_tag=TAG, read_held=NO_SOLVED, readers=())


def _kill_and_boot(brain):
    brain._r2_draft_closed = True  # a kill: the first brain is never closed
    return B.make_brain(seed=0, persist=True)


def _structure(brain, kind):
    return [r["unit_id"] for r in brain._g9_store.events() if r.get("kind") == kind]


def test_rows_written_before_a_kill_are_applied_once_at_boot():
    with _private_brain() as (brain, _):
        ledger, batch = _admitted(brain)
        assert brain._flush_interaction_learner() and brain._flush_reservoir()
        twin = copy.deepcopy(brain.reservoir)  # the rows only: THE reservoir never took them
        _join(twin, ledger, batch, 940)
        _join(twin, ledger, batch, 941)
        _leave(twin, ledger, 940)
        again = _kill_and_boot(brain)
        try:
            assert again._r2_fault is None, again._r2_fault
            assert again.reservoir.fingerprint() == twin.fingerprint()
            assert again.reservoir._unit_ids == {256: 940, 257: 941}
            assert again.reservoir.left_unit_ids() == [940]
            assert _structure(again, "join") == [940, 941]
            note = again.state()["reservoir_restore"]
            assert "3 unsaved structure row(s)" in note and "941" in note
            assert again._flush_interaction_learner()  # the next checkpoint saves the pool first
        finally:
            again.close()
        third = B.make_brain(seed=0, persist=True)
        try:
            assert third._r2_fault is None and third.state()["reservoir_restore"] is None
            assert third.reservoir.n == 258 and third.reservoir.left_unit_ids() == [940]
        finally:
            third.close()


def test_a_kill_during_the_repair_leaves_the_next_boot_the_same_repair(monkeypatch):
    """Reviewer D: a kill between the row and the save, a second one part way through the repair.
    The third boot's pool equals, byte for byte, the pool of a brain that was never killed."""
    applied = []

    class Killed(BaseException):
        pass

    with _private_brain() as (brain, _):
        ledger, batch = _admitted(brain)
        assert brain._flush_interaction_learner() and brain._flush_reservoir()
        twin = copy.deepcopy(brain.reservoir)
        _join(twin, ledger, batch, 940)
        _join(twin, ledger, batch, 941)
        rows = len(brain._g9_store.events())
        real = type(twin).apply_join

        def killed(self, record, **kw):
            if len(applied) == 1:
                raise Killed
            applied.append(record["unit_id"])
            return real(self, record, **kw)

        with monkeypatch.context() as patched, pytest.raises(Killed):
            patched.setattr(type(twin), "apply_join", killed)
            _kill_and_boot(brain)
        assert applied == [940]
        third = _kill_and_boot(brain)
        try:
            assert third._r2_fault is None, third._r2_fault
            assert len(third._g9_store.events()) == rows
            assert third.reservoir.fingerprint() == twin.fingerprint()
            assert third.reservoir._unit_ids == twin._unit_ids
        finally:
            third.close()


def test_a_saved_home_without_structure_rows_boots_with_no_note_and_learning_open():
    """Reviewer A: today's homes hold a reservoir record and no join or leave row."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner() and brain._flush_reservoir()
        again = _kill_and_boot(brain)
        try:
            assert again._r2_fault is None and again.state()["reservoir_restore"] is None
            assert again.reservoir.fingerprint() == brain.reservoir.fingerprint()
        finally:
            again.close()


def test_a_home_with_no_reservoir_record_takes_its_rows_too():
    with _private_brain() as (brain, _):
        ledger, batch = _admitted(brain)
        assert brain._flush_interaction_learner()
        twin = copy.deepcopy(brain.reservoir)
        _join(twin, ledger, batch, 940)
        again = _kill_and_boot(brain)
        try:
            assert again._r2_fault is None and again.reservoir._unit_ids == {256: 940}
            assert again.reservoir.params_fingerprint() == twin.params_fingerprint()
        finally:
            again.close()


def test_lessons_after_an_unsaved_join_replay_as_they_were_taught(monkeypatch):
    """Lens B's red: a join row, a posed teach on the widened pool, then a kill before any save.
    The boot's reader equals the reader that was killed."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        ledger, batch = _admitted(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner() and brain._flush_reservoir()
        _join(brain.reservoir, ledger, batch, 940)
        actor.reader.widen_for_join(940, "p")
        _reset(brain)
        _teach(brain, actor)
        want = brain._g9_actors["ii.xor"].reader
        again = _kill_and_boot(brain)
        try:
            assert again._r2_fault is None and not again._g9_refused, again._r2_fault
            got = again._g9_actors["ii.xor"].reader
            assert got.joined == [[940, "live"]] == want.joined
            assert got.learner._snapshot() == want.learner._snapshot()
        finally:
            again.close()


def test_a_lesson_between_the_checkpoint_and_the_row_stops_learning_by_name():
    """That lesson was taught on the pool before the join, and the boot would replay it on the pool
    after it: neither pool is right for every lesson, so nothing is applied and learning closes."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        ledger, batch = _admitted(brain)
        assert brain._flush_interaction_learner() and brain._flush_reservoir()
        _teach(brain, actor)
        _join(copy.deepcopy(brain.reservoir), ledger, batch, 940)
        again = _kill_and_boot(brain)
        try:
            assert "taught after the last checkpoint and before" in again._r2_fault["cause"]
            assert again.reservoir.n == 256
        finally:
            again.close()


def test_a_record_the_ledger_does_not_know_stops_learning_by_name():
    with _private_brain() as (brain, _):
        pool = brain.reservoir
        row = dict(pool.draw_join(1, 940, _row(pool), coin=False), unit_id=940, pool=TAG)
        pool.apply_join(dict(row, repoint=fr.REPOINT_RULE))
        assert brain._flush_reservoir()
        again = _kill_and_boot(brain)
        try:
            assert "structure row 0" in again._r2_fault["cause"]
        finally:
            again.close()


def test_the_step_saves_the_change_it_makes():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _, batch = _admitted(brain)
        _teach(brain, actor)  # not checkpointed: the step does that first
        applied = brain.change_reservoir(lambda pool, ledger: _join(pool, ledger, batch, 940))
        assert applied["unit_id"] == 940 and brain._r2_fault is None
        again = _kill_and_boot(brain)
        try:
            assert again.state()["reservoir_restore"] is None  # nothing was left to roll forward
            assert again.reservoir._unit_ids == {256: 940}
        finally:
            again.close()


@pytest.mark.parametrize("point", ["row", "save"])
def test_a_step_that_cannot_finish_closes_learning_and_the_boot_repairs_it(monkeypatch, point):
    with _private_brain() as (brain, _):
        _, batch = _admitted(brain)

        def change(pool, ledger):
            if point == "save":
                monkeypatch.setattr(brain, "_flush_reservoir", lambda: False)
                return _join(pool, ledger, batch, 940)
            _join(copy.deepcopy(pool), ledger, batch, 940)
            raise MemoryError("after the row")

        with pytest.raises((RuntimeError, MemoryError)):
            brain.change_reservoir(change)
        assert brain._r2_fault["phase"] == "reservoir_structure"
        with pytest.raises(RuntimeError, match="learning is closed"):
            brain.change_reservoir(change)
        again = _kill_and_boot(brain)
        try:
            assert again._r2_fault is None and again.reservoir._unit_ids == {256: 940}
        finally:
            again.close()


def test_a_refused_change_leaves_learning_open():
    with _private_brain() as (brain, _):
        _, batch = _admitted(brain)
        with pytest.raises(ValueError, match="no birth row"):
            brain.change_reservoir(
                lambda pool, ledger: fr.join_fed_unit(
                    pool, _feed(256, batch), batch, 999, _row(pool), ledger, pool_tag=TAG, coin=True
                )
            )
        assert brain._r2_fault is None and brain.reservoir.n == 256


def test_the_step_never_runs_on_the_live_home(monkeypatch):
    with _private_brain() as (brain, _):
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
        with pytest.raises(RuntimeError, match="RESERVOIR_CHANGE_LIVE"):
            brain.change_reservoir(lambda pool, ledger: pytest.fail("it ran"))


def test_a_unit_in_the_pool_never_joins_again():
    with _private_brain() as (brain, _):
        ledger, batch = _admitted(brain)
        pool = copy.deepcopy(brain.reservoir)
        _join(pool, ledger, batch, 940)
        with pytest.raises(ValueError, match="already in the pool"):
            _join(pool, ledger, batch, 940)
        assert _structure(brain, "join") == [940]


def test_an_ordinary_boot_reads_no_lake_for_this(monkeypatch):
    monkeypatch.setattr(B, "_posed_row_between", lambda *a: pytest.fail("walked the lake"))
    with _private_brain() as (brain, _):
        assert brain._r2_fault is None
