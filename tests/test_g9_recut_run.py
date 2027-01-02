"""G9 re-cut run driver (LIFTING-AMENDMENT-1214 s3, s5): width red, E-RET reds, fresh read.

Constructed arms on make_brain's nondeciding fixture seed 0; no campaign seed is read.
"""

import pytest
import test_module_home_isolation
from test_g9_posed_actor import _bind, _episode, _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain

_post_test_homes = test_module_home_isolation.post_test_homes


def _join(pool):
    pool.join(1, 1, [0.0] * pool.w_in.shape[1], coin=True)


def test_one_join_on_a_pool_whose_posed_learners_are_all_solved_refuses_by_name():
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, pool_width_row

    with _private_brain() as (brain, _):
        ledger, factory, actor = _bind(brain)
        _teach(brain, actor)
        ledger.set_state(factory["problem_id"], "SOLVED")
        assert ledger.ledger(factory["problem_id"]).state == "SOLVED"
        assert pool_width_row(brain.reservoir) == {"n": 256, "n0": 256, "joins": 0}
        _join(brain.reservoir)
        with pytest.raises(G9RunRefused, match="^G9_POOL_WIDTH_CHANGED"):
            pool_width_row(brain.reservoir)


def test_a_teaching_read_refuses_and_the_posed_read_path_does_not_teach():
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, eret_read

    with _private_brain() as (brain, _):
        _, factory, actor = _bind(brain)
        _teach(brain, actor)
        pid = factory["problem_id"]
        row = eret_read(brain, pid, 0)
        assert row["kind"] == "recall" and row["split"] == "validation"
        assert row["n"] == 16 and 0 <= row["right"] <= row["n"]
        read = brain.read_part_d_episode

        def teaching_read(problem_id, episode, **masks):
            from snn_data_lake.readout.taught_problems import Turn

            taught = tuple(Turn(t.text, t.role, "GREET") for t in episode)
            brain.learn_part_d_episode(problem_id, taught, **masks)
            return read(problem_id, episode, **masks)

        brain.read_part_d_episode = teaching_read
        with pytest.raises(G9RunRefused, match="^E_RET_TAUGHT"):
            eret_read(brain, pid, 0)

        def port_moving_read(problem_id, episode, **masks):
            actor.port.weights[0] += 1.0
            return read(problem_id, episode, **masks)

        brain.read_part_d_episode = port_moving_read
        with pytest.raises(G9RunRefused, match="^E_RET_TAUGHT"):
            eret_read(brain, pid, 0)
        with pytest.raises(G9RunRefused, match="^G9_SEED_MISMATCH"):
            eret_read(brain, pid, 1)


def test_a_fresh_pool_never_passes_the_pool_check():
    from snn_data_lake.instruments.g9_recut_run import eret_pool_void, pool_binding

    with _private_brain() as (brain, _):
        # first boot of an empty lake: the pool was built from the seed, not restored
        assert brain._reservoir_restore_note is not None
        assert eret_pool_void(pool_binding(brain), brain).startswith("E_RET_VOID_POOL")


@pytest.mark.pool  # restarts a real brain
@pytest.mark.parametrize("change", ["one value", "two rows exchanged"])
def test_an_input_row_changed_across_a_restart_voids_the_read(change):
    """Reviewer C, 2026-12-28: `params_fingerprint` leaves the input rows out."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments import g9_recut_run as g9

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        g9._save(brain)
        saved, bound = g9.pool_binding(brain), g9.state_binding(brain)
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert g9.eret_pool_void(saved, again) is None and g9.state_binding(again) == bound
            pools = again.reservoir, *(a.reader.drive._pool for a in again._g9_actors.values())
            for pool in pools:
                before, rows = pool.w_in, pool.w_in.copy()
                if change == "one value":
                    rows[3, 0] += 1.0
                else:
                    rows[[3, 4]] = rows[[4, 3]]
                assert (rows != before).any()
                pool.w_in = rows
                assert g9.state_binding(again) != bound
                if pool is again.reservoir:
                    assert g9.eret_pool_void(saved, again).startswith("E_RET_VOID_POOL")
                pool.w_in = before
            assert g9.state_binding(again) == bound
        finally:
            again.close()


def test_unregistered_seed_and_bad_order_refuse_before_any_brain():
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, run_row

    with pytest.raises(G9RunRefused, match="^G9_SEED_UNREGISTERED"):
        run_row(("ii.xor",), None, seed=12345)
    with pytest.raises(G9RunRefused, match="^G9_ORDER"):
        run_row(("ii.xor", "ii.xor"), None)


class _Arm:
    """A constructed arm: binds and teaches one fixture episode; its sleep may plant a join."""

    def __init__(self, *, join_at_sleep=False):
        self.join_at_sleep = join_at_sleep

    def teach(self, brain, pid):
        assert pid == "ii.xor"
        _, _, actor = _bind(brain)
        _teach(brain, actor)

    def sleep(self, brain):
        if self.join_at_sleep:
            _join(brain.reservoir)


@pytest.mark.pool  # spawns a brain child python
def test_run_row_reads_the_first_problem_in_a_fresh_process():
    from snn_data_lake.instruments.g9_recut_run import run_row

    row = run_row(("ii.xor",), _Arm())
    assert row["widths"] == [{"n": 256, "n0": 256, "joins": 0}] * 2
    assert row["fresh_width"] == {"n": 256, "n0": 256, "joins": 0}
    assert row["void"] is None, row["void"]
    assert [r["problem"] for r in row["reads"]] == ["ii.xor"] and row["reads"][0]["n"] == 16


@pytest.mark.pool  # spawns a brain child python
def test_run_row_voids_a_fresh_pool_that_differs_from_the_saved_one(monkeypatch):
    from snn_data_lake.instruments import g9_recut_run as g9

    real = g9.pool_binding
    monkeypatch.setattr(g9, "pool_binding", lambda b: {**real(b), "params": real(b)["params"] ^ 1})
    row = g9.run_row(("ii.xor",), _Arm())
    assert row["void"].startswith("E_RET_VOID_POOL") and row["reads"] is None


def _child_ends(monkeypatch, code, stderr=b""):
    """The fresh process ends with `code`; everything before it is real."""
    from snn_data_lake.instruments import g9_recut_run as g9

    real = g9.subprocess.run

    def run(command, **k):
        if "--read" not in command:
            return real(command, **k)
        return g9.subprocess.CompletedProcess(command, code, b"", stderr)

    monkeypatch.setattr(g9.subprocess, "run", run)
    return g9


@pytest.mark.parametrize(
    "code, stderr, why",
    [
        (-9, b"", "signal 9"),
        (-15, b"", "signal 15"),
        (1, b"Traceback\nMemoryError\n", "out of memory"),
        (1, b"numpy._core._exceptions._ArrayMemoryError: Unable to allocate\n", "out of memory"),
        (1, b"OSError: [Errno 28] No space left on device\n", "disk full"),
    ],
)
def test_a_fresh_process_stopped_from_outside_is_no_result(monkeypatch, code, stderr, why):
    """Reviewer F, 2026-12-28: it says nothing about the seed, so it is no refusal by name."""
    g9 = _child_ends(monkeypatch, code, stderr)
    with pytest.raises(g9.G9StoppedOutside, match=f"^{why}"):
        g9.run_row(("ii.xor",), _Arm())
    assert not issubclass(g9.G9StoppedOutside, ValueError)


@pytest.mark.parametrize("code, stderr", [(-11, b""), (-6, b""), (1, b"ValueError: MemoryError\n")])
def test_a_fresh_process_that_crashed_is_the_seeds_own_failure(monkeypatch, code, stderr):
    g9 = _child_ends(monkeypatch, code, stderr)
    with pytest.raises(g9.G9RunRefused, match="^G9_FRESH_READ_FAILED"):
        g9.run_row(("ii.xor",), _Arm())


def test_a_save_that_failed_on_a_full_disk_was_stopped_from_outside(monkeypatch):
    from snn_data_lake.instruments import g9_recut_run as g9

    def unsaved(brain):
        raise g9.G9RunRefused("G9_SAVE_FAILED: planted")

    monkeypatch.setattr(g9, "_save", unsaved)
    with pytest.raises(g9.G9RunRefused, match="^G9_SAVE_FAILED"):
        g9.run_row(("ii.xor",), _Arm())
    monkeypatch.setattr(g9, "_disk_full", lambda folder: True)
    with pytest.raises(g9.G9StoppedOutside, match="^disk full"):
        g9.run_row(("ii.xor",), _Arm())


def test_the_disk_probe_writes_and_leaves_nothing(tmp_path, monkeypatch):
    import errno

    from snn_data_lake.instruments import g9_recut_run as g9

    assert g9._disk_full(tmp_path) is False and not list(tmp_path.glob("*probe*"))

    def full(fd):
        raise OSError(errno.ENOSPC, "planted")

    monkeypatch.setattr(g9.os, "fsync", full)
    assert g9._disk_full(tmp_path) is True


def test_run_row_refuses_a_join_at_sleep():
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, run_row

    with pytest.raises(G9RunRefused, match="^G9_POOL_WIDTH_CHANGED"):
        run_row(("ii.xor",), _Arm(join_at_sleep=True))


def test_combo_eret_split_is_future_and_refuses_a_partition_that_leaks(monkeypatch):
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, eret_split
    from snn_data_lake.readout.taught_problems import PROBLEMS

    assert eret_split(PROBLEMS["c1d"], 0) == ("future", "held-out")
    assert eret_split(PROBLEMS["ac1d"], 0) == ("future", "held-out")
    assert eret_split(PROBLEMS["ii.xor"], 0) == ("validation", "recall")
    real = dc.combo_partition

    def leaking(family, seed):
        parts, draws = real(family, seed)
        return {**parts, "future": parts["teach"][:1] + parts["future"][1:]}, draws

    monkeypatch.setattr(dc, "combo_partition", leaking)
    with pytest.raises(G9RunRefused, match="^G9_ERET_NOT_HELD_OUT"):
        eret_split(PROBLEMS["c1d"], 0)


def test_state_mark_moves_on_teaching_and_on_the_return_port_only():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        assert actor.reader.return_port is actor.port
        before = actor.reader.state_mark()
        _teach(brain, actor)
        taught = actor.reader.state_mark()
        assert taught != before
        from snn_data_lake.readout.taught_problems import Turn

        brain.read_part_d_episode(
            actor.factory["problem_id"],
            tuple(Turn(t.text, t.role, None) for t in _episode()),
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * len(actor.port.rows),
            return_neutered=False,
        )
        assert actor.reader.state_mark() == taught
        actor.port.weights[0] += 1.0
        assert actor.reader.state_mark() != taught


def test_a_clean_combo_read_is_held_out_through_learning_off():
    from snn_data_lake.instruments.g9_recut_run import eret_read
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        labels = list(brain.brain._ixn.responses)
        brain.bind_part_d_reader(
            {
                "problem_id": "c1d",
                "labels": labels,
                "seed": 0,
                "arm": "RSTDP_BRAIN",
                "population_origin": "born",
                "units": [],
                "birth_rows": [],
                "w_feed": [[] for _ in range(256)],
                "t_post_g": 15.0,
                "source_signs": {label: 1 for label in labels},
                "attachments": [],
                "out_eligible": [],
            }
        )
        actor = brain._g9_actors["c1d"]
        episode = next(iter(PROBLEMS["c1d"].teach_epochs(0, 1)))[0]
        brain.learn_part_d_episode(
            "c1d",
            episode,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[],
            return_neutered=False,
        )
        row = eret_read(brain, "c1d", 0)
        assert (row["split"], row["kind"]) == ("future", "held-out") and row["n"] > 0
