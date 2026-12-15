"""G10 N39 B2 (prereg section 28, docs PR 92 db0d693d1; A's route, ruled round 2): one named G10 run
block, dated and board-claimed (SEEDS.md line 170, 880000-880999), registered in `seed_block`'s
allowlist and accepted only when `pose_taught` is handed it as `allowed_block` (passed on to
`for_brain`; JOIN_CONTRAST precedent). G3's own callers keep SEED_BLOCK and refuse a G10 seed. The
admission seed stays in SEED_BLOCK (make_admission's default). Reds' intents, committed first."""

import pytest
from test_g3_served_sitting import (
    ADMISSION,
    JOB,
    _gen_id,
    _items_script,
    _no_items,
    _opened,
    _play,
    _served_pose,
)

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

G10_SEED = 880_123


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield d


def test_the_g10_run_block_is_the_board_claimed_range():
    assert gl.G10_RUN_BLOCK == (880_000, 881_000)
    assert gl.G10_BOARD_CLAIM == {
        "file": "memory/archive/sndl-board-live/SEEDS.md",
        "line": 170,
        "time": "2026-12-15T14:38:27Z",
        "sha256": "3ff8fad7aaf714694b3badb3cb068e296102e47782763bef7661df9a89c2d5d6",
    }
    assert gl.seed_block(gl.G10_RUN_BLOCK) == gl.G10_RUN_BLOCK
    assert gl.seed_block() == gl.SEED_BLOCK  # the default stays G3's
    for other in ((880_000, 880_500), (9000, 881_000), (100, 200)):
        with pytest.raises(ValueError, match="not a registered seed block"):
            gl.seed_block(other)


def test_g3_default_callers_refuse_a_g10_seed():
    with pytest.raises(ValueError, match="block"):
        gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=G10_SEED,
        )
    with pytest.raises(ValueError, match="SEED_BLOCK"):
        gl.CanonicalGrowthAdapter(None, None, seed=G10_SEED)


def _g10_pose(brain, problem, seed, admission_seed):
    return {**_served_pose(brain, problem, seed, admission_seed), "allowed_block": gl.G10_RUN_BLOCK}


def _sit_at(root, monkeypatch, boot, pose):
    from test_engine_generation import TeachArm

    from snn_data_lake.instruments import engine_generation as eg

    script = _items_script(_gen_id(), 9900, epochs=1)
    kw = {"bind": TeachArm, "B": 400, "G": 10_000, "teach_ticks": 1, "wake_ticks": 3}
    with eg.carried_lake_engine(
        root, boot, "CARRIED", sleep_ticks=3, fresh_process=False, **kw
    ) as e:
        e.make_learner()
        e.finish()
        with e.exam_copy(0) as copy:
            h = eg.saved_harness(root)
            out = []
            served = {
                "problem_id": _gen_id(),
                "job": JOB,
                "pose": pose,
                "admission_seed": ADMISSION,
            }
            _no_items(monkeypatch)
            receipt = eg.examinee_session(
                copy, boot, 400, 1, {}, None, None, out, _play(script), h, served=served
            )
            return receipt, out, script


def test_a_served_sitting_booted_in_the_g10_block_binds_when_the_pose_names_it(root, monkeypatch):
    """R8: the factory seed is the boot seed and lies in the G10 block; pose_taught hands the block
    to for_brain; the admission seed stays in SEED_BLOCK."""
    seen = []
    real = gl.ServedGrowthAdapter.for_brain.__func__

    def spy(cls, owner, problem, **kw):
        seen.append((kw["factory"]["seed"], kw.get("allowed_block")))
        return real(cls, owner, problem, **kw)

    monkeypatch.setattr(gl.ServedGrowthAdapter, "for_brain", classmethod(spy))
    _opened(monkeypatch)
    receipt, out, script = _sit_at(root, monkeypatch, G10_SEED, "test_g3_n39_seed_block:_g10_pose")
    assert seen == [(G10_SEED, gl.G10_RUN_BLOCK)]
    assert receipt["admission_seed"] == ADMISSION and len(out) == len(script)


def test_a_served_sitting_booted_in_the_g10_block_without_the_block_is_refused(root, monkeypatch):
    """R8: a run seed in the G10 block with G3's default block refuses (no silent widening)."""
    _opened(monkeypatch)
    with pytest.raises(ValueError, match="SEED_BLOCK"):
        _sit_at(root, monkeypatch, G10_SEED, "test_g3_served_sitting:_served_pose")


def test_a_g3_seed_with_the_g10_block_named_is_refused(root, monkeypatch):
    """R8: the G10 block names G10's seeds only: a G3 boot seed under it refuses, naming the block
    it checked (lens A fold)."""
    _opened(monkeypatch)
    with pytest.raises(ValueError, match="seed block 880000-880999"):
        _sit_at(root, monkeypatch, 9900, "test_g3_n39_seed_block:_g10_pose")


def test_make_admission_refuses_the_g10_run_block():
    """Lens A fold (R8): the admission seed stays in SEED_BLOCK; make_admission never takes the run
    block, even when a caller names it."""
    with pytest.raises(ValueError, match="admission seed stays in SEED_BLOCK"):
        gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=G10_SEED,
            allowed_block=gl.G10_RUN_BLOCK,
        )
