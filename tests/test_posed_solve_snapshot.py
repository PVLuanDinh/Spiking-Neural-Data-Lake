"""The posed solve snapshot (A+B 2026-12-06 02:53Z): a loop solve on the posed path writes the
per-item read of the problem's taught items, learning off, through PosedActor.read_held (cold:
reset return context), as the held baseline; the same row and rule as the arm path's snapshot.
Fixtures and throwaway homes only."""

from test_one_grower_t6b import BRAIN_SEED, PID, _pose_args
from test_one_grower_t6b import _owner as _t6b_owner

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import SOLVE_SNAPSHOT_KIND, SOLVE_SNAPSHOT_READER
from snn_data_lake.readout import taught_problems as tp


def test_the_held_digest_ignores_a_held_read_and_moves_with_teaching():
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _t6b_owner() as brain:
        problem, kw = _pose_args(brain)
        loop = brain.grower.pose_taught(brain, problem, **kw)
        adapter = loop.learner
        before = adapter.held_digest()
        items = adapter.held_read()
        assert adapter.held_digest() == before  # the read moved nothing it depends on
        (epoch,) = problem.teach_epochs(BRAIN_SEED, 1)
        assert len(items) == len(epoch) and all(type(x) is bool for x in items)
        adapter.attempt(1)  # real teaching moves the learner
        assert adapter.held_digest() != before


def test_a_posed_loop_solve_writes_the_snapshot_through_the_held_read(monkeypatch):
    """PLANTED (disclosed): the solve decision (`taught_problems.solved` -> True); teaching, the
    validation read and the snapshot's held read are real. The snapshot row comes before the solving
    attempt row, is written by the loop route, and its items equal a held read taken right after."""
    from snn_data_lake.substrate import home

    monkeypatch.setattr(tp, "solved", lambda *a, **k: True)
    with home.throwaway_home(), _t6b_owner() as brain:
        problem, kw = _pose_args(brain)
        g = brain.grower
        loop = g.pose_taught(brain, problem, **kw)
        assert loop.on_solve is not None
        rec = g.run(PID)
        assert rec.state == "SOLVED"
        events = g.ledger.events()
        (pose,) = [r for r in events if r.get("kind") == "taught_pose"]
        assert pose["solve_snapshot"] is True
        (snap,) = [r for r in events if r.get("kind") == SOLVE_SNAPSHOT_KIND]
        assert snap["problem_id"] == PID and snap["route"] == "loop"
        assert snap["reader"] == SOLVE_SNAPSHOT_READER and len(snap["digest"]) == 67  # "v2:" and 64
        assert list(gl.held_items(brain, problem, BRAIN_SEED)) == snap["items"]
        assert snap["items_false"] == snap["items"].count(False)  # disclosed per row (A 02:59Z)
        assert g._solve_snapshots() == {PID: tuple(snap["items"])}
        # order (growth_loop.py `_attempt`): on_solve runs before record_attempt, so the snapshot
        # is durable before the solving attempt row; its digest is the pre-"solved" learner
        assert any(r.get("op") == "attempt" and r["solved"] for r in g.ledger._problem_rows(PID))
