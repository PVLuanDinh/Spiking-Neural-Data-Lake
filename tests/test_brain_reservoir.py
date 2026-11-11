"""D14 commit (a): the default tick reaches the kernel, carrying the projection P (D14 PREREG R1,
A1.2, A1.4, A1.5, A2.3; REACH-PROBE-PLAN KP1 in miniature).

RED FIRST: on the base (f93f94f9) `Brain` has no reservoir, so the R1 reach test reads 0 percept
calls and 0 `KernelTick.tick` calls and fails; the module's pure tests are green on their own.

Run: python -I -B -m pytest tests/test_brain_reservoir.py -p no:cacheprovider --no-cov
(from the worktree root; pyproject's pythonpath puts THIS tree's src first)."""

import sys
from pathlib import Path

import numpy as np
import pytest

import snn_data_lake
from snn_data_lake.engine.brain import Brain, make_brain
from snn_data_lake.growth.grower import Grower
from snn_data_lake.readout import posed_problem
from snn_data_lake.reservoir import brain_reservoir as br
from snn_data_lake.reservoir import kernel_tick
from snn_data_lake.reservoir import recurrent_pool as rp

ROOT = Path(__file__).resolve().parents[1]
MAX_TICKS = 240  # a brain with an engine feeds on most awake ticks; the loop stops at WANT_FEEDS
WANT_FEEDS = 4


def test_the_tests_run_on_this_trees_src():
    # the editable install points at the MAIN checkout's src; a wrong-tree import reads green
    # against the wrong code (REACH-PROBE-PLAN P1)
    assert Path(snn_data_lake.__file__).resolve().is_relative_to(ROOT / "src")
    assert Path(br.__file__).resolve().is_relative_to(ROOT / "src")


# ---- R1: the default tick reaches the kernel (red on the base) -------------------------------
def _count_feed_and_kernel(monkeypatch):
    seen = {"feeds": 0, "percepts": 0, "kernel": 0}
    real_observe, real_percept, real_tick = (
        Grower.observe,
        rp._Pool.percept,
        kernel_tick.KernelTick.tick,
    )

    def observe(self, *a, **k):
        if sys._getframe(1).f_code.co_name == "_wake_tick":  # the brain's own wake-tick feed
            seen["feeds"] += 1
        return real_observe(self, *a, **k)

    def percept(self, x):
        seen["percepts"] += 1
        return real_percept(self, x)

    def tick(self, *a, **k):
        seen["kernel"] += 1
        return real_tick(self, *a, **k)

    monkeypatch.setattr(Grower, "observe", observe)
    monkeypatch.setattr(rp._Pool, "percept", percept)
    monkeypatch.setattr(kernel_tick.KernelTick, "tick", tick)
    return seen


def test_r1_the_default_wake_tick_drives_the_pool_through_the_kernel(monkeypatch):
    brain = make_brain(seed=0, persist=False)
    assert brain.neuro is not None, "VOID: no engine, so no feed tick can exist on this host"
    seen = _count_feed_and_kernel(monkeypatch)
    for _ in range(MAX_TICKS):
        brain.tick()
        if seen["feeds"] >= WANT_FEEDS:
            break
    assert seen["feeds"] >= WANT_FEEDS, "VOID: the brain made too few feed ticks to read"
    # exactly one percept per feed tick, eight kernel ticks per percept (T_in = 8): KT == 8 x P
    assert seen["percepts"] == seen["feeds"]
    assert seen["kernel"] == 8 * seen["percepts"]
    brain.close()


def test_a_brain_with_no_engine_ticks_no_pool(monkeypatch):
    monkeypatch.setattr(Brain, "_make_neuro", lambda self, seed, device: None)
    brain = make_brain(seed=0, persist=False)
    assert brain.neuro is None and brain.grower is None
    seen = _count_feed_and_kernel(monkeypatch)
    for _ in range(60):
        brain.tick()
    assert seen["percepts"] == 0 and seen["kernel"] == 0  # A1.4: no engine, no pool tick
    brain.close()


# ---- the pool is the existing constructor, window 0, final at construction --------------------
def test_the_brain_owns_one_window_0_carried_lsm_pool_on_the_recording_seed():
    brain = make_brain(seed=3, persist=False)
    res = brain._reservoir
    assert res.recording_seed == br.SEED_BASE + 3
    pool = res.pool
    assert type(pool).__name__ == "KernelLsmPool"
    assert (pool.window, pool.form, pool.n, pool.t_in) == (0, "carried", 256, 8)
    twin = br.BrainReservoir(3).pool  # the params are seed-derived, so a restart rebuilds them
    assert pool.params_fingerprint() == twin.params_fingerprint()
    brain.close()


# ---- the seed derivation (A1.5) ------------------------------------------------------------------
def test_recording_seed_is_offset_and_refuses_outside_the_range():
    assert br.recording_seed(0) == 1_000_003 and br.recording_seed(999_999) == 2_000_002
    for bad in (-1, 1_000_000, 1.5, "7", None, True):
        with pytest.raises(ValueError, match="REFUSED"):
            br.recording_seed(bad)


def test_the_recording_seed_range_is_disjoint_from_every_seed_constant_in_the_pool_modules():
    lo, hi = br.SEED_BASE, br.SEED_BASE + br.SEED_MAX
    found = {}
    for module in (rp, kernel_tick, posed_problem):
        for name, value in vars(module).items():
            if "SEED" in name.upper() and isinstance(value, int) and not isinstance(value, bool):
                found[f"{module.__name__}.{name}"] = value
    assert (
        rp.DEV_SEED in found.values() and rp.DIAG_SEED in found.values()
    )  # the enumeration is live
    print("enumerated seeds:", dict(sorted(found.items())))
    assert not [k for k, v in found.items() if lo <= v <= hi], found


# ---- P (A1.2, A2.3) ----------------------------------------------------------------------------
def test_p_is_non_negative_with_rows_summing_to_one_and_clip_free_on_the_unit_cube():
    p = br.draw_projection(br.SEED_BASE, 20)
    assert p.shape == (64, 20) and (p >= 0).all() and np.allclose(p.sum(axis=1), 1.0, atol=1e-12)
    res = br.BrainReservoir(0)
    rng = np.random.default_rng(5)
    for _ in range(50):
        u = res.project(rng.random(20))
        assert u.shape == (64,) and ((u >= 0) & (u <= 1)).all()
    assert res.clips == 0  # x in [0,1]^d maps into [0,1]^64, so the guard never fires


def test_p_is_deterministic_and_its_crc_is_pinned():
    a, b = br.draw_projection(br.SEED_BASE, 12), br.draw_projection(br.SEED_BASE, 12)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, br.draw_projection(br.SEED_BASE + 1, 12))
    res = br.BrainReservoir(0)
    res.project(np.full(12, 0.5))
    assert res.record() == {
        "d": 12,
        "crc32": res.record()["crc32"],
        "recording_seed": br.SEED_BASE,
        "format_version": 1,
    }
    assert (
        res.record()["crc32"] == 895577782
    )  # regression pin (self-derived: guards drift, not correctness), seed 0, d = 12


def test_p_stream_differs_from_the_encoder_and_the_realization_streams():
    # A2.3: a SeedSequence spawn key, never an integer offset that could collide at some INDEX
    rs = br.SEED_BASE
    p_first = np.random.default_rng(
        np.random.SeedSequence(entropy=rs, spawn_key=(br.P_SPAWN_KEY,))
    ).random(64)
    w_in_first = np.random.default_rng(rs * 31 + 7).random(64)
    for index in range(len(rp.INDEX)):
        real_first = np.random.default_rng(rs * 31 + 11 + index).random(64)
        assert not np.array_equal(p_first, real_first)
    assert not np.array_equal(p_first, w_in_first)


def test_a_width_change_refuses_and_never_redraws_p():
    res = br.BrainReservoir(0)
    res.project(np.full(7, 0.3))
    before = res.proj.copy()
    with pytest.raises(ValueError, match="REFUSED"):
        res.project(np.full(8, 0.3))
    assert np.array_equal(res.proj, before) and res.d == 7
    res.refuse()
    assert res.refusals == 1
    for bad in (np.array([0.1, np.nan, 0.2, 0.3, 0.4, 0.5, 0.6]), np.zeros((7, 1))):
        with pytest.raises(ValueError, match="REFUSED"):
            res.project(bad)


def test_the_module_self_check_passes():
    assert br._self_check() == 0


# ---- commit (b): the lake record, its restore and flush, surfaced on state() (A2.2, A1.2) ------
def _stub_home(monkeypatch, stored=None, raise_on_load=False):
    from snn_data_lake.substrate import home

    calls = {"saved": []}

    def load_state(name, default=None):
        if raise_on_load:
            raise OSError("lake unreadable")
        return default if stored is None else stored

    def save_state(name, obj):
        calls["saved"].append((name, obj))
        return True

    monkeypatch.setattr(home, "load_state", load_state)
    monkeypatch.setattr(home, "save_state", save_state)
    return calls


def _recorded(width=12, seed=0):
    res = br.BrainReservoir(seed)
    res.project(np.full(width, 0.5))
    return res.record()


def test_restore_with_no_record_is_a_fresh_brain(monkeypatch):
    _stub_home(monkeypatch)
    res = br.BrainReservoir(0)
    assert res.restore().startswith("absent") and res.proj is None and res.blocked is False


def test_restore_adopts_a_valid_record_and_a_width_change_then_refuses(monkeypatch):
    rec = _recorded(12)
    _stub_home(monkeypatch, stored=rec)
    res = br.BrainReservoir(0)
    assert res.restore() == "restored: d=12" and res.d == 12 and res.record() == rec
    res.project(np.full(12, 0.2))  # the recorded width is accepted
    with pytest.raises(ValueError, match="REFUSED"):
        res.project(np.full(13, 0.2))  # a restored brain refuses another width at its FIRST percept


def test_restore_refuses_every_bad_record_and_blocks_the_flush(monkeypatch):
    good = _recorded(12)
    bad_records = {
        "foreign seed": {**good, "recording_seed": good["recording_seed"] + 1},
        "crc differs": {**good, "crc32": good["crc32"] + 1},
        "other version": {**good, "format_version": 2},
        "d zero": {**good, "d": 0},
        "d too wide": {**good, "d": br.MAX_D + 1},
        "d a bool": {**good, "d": True},
        "missing key": {k: v for k, v in good.items() if k != "crc32"},
        "extra key": {**good, "x": 1},
        "not a dict": [1, 2, 3],
    }
    for label, rec in bad_records.items():
        calls = _stub_home(monkeypatch, stored=rec)
        res = br.BrainReservoir(0)
        note = res.restore()
        assert note.startswith("refused") and res.blocked and res.proj is None, label
        res.project(np.full(12, 0.5))  # it can still run: P is drawn at the first percept
        assert res.flush(True) is False and calls["saved"] == [], label  # never overwritten
    _stub_home(monkeypatch, raise_on_load=True)
    res = br.BrainReservoir(0)
    assert res.restore().startswith("refused: restore raised") and res.blocked


def test_flush_writes_only_a_persisted_unblocked_brain_that_has_a_projection(monkeypatch):
    calls = _stub_home(monkeypatch)
    res = br.BrainReservoir(0)
    assert res.flush(True) is False and calls["saved"] == []  # no P yet
    res.project(np.full(12, 0.5))
    assert res.flush(False) is False and calls["saved"] == []  # not persisted
    assert res.flush(True) is True and calls["saved"] == [(br.STATE_NAME, res.record())]
    res.blocked = True
    assert res.flush(True) is False and len(calls["saved"]) == 1


def test_state_surfaces_the_width_refusals_clips_and_the_restore_note():
    brain = make_brain(seed=0, persist=False)
    state = brain.state()["reservoir"]
    assert set(state) == {"d", "refusals", "clips", "restore", "blocked"}
    assert state["d"] is None and state["restore"] == "not restored" and state["blocked"] is False
    brain._reservoir.refuse()
    assert brain.state()["reservoir"]["refusals"] == 1
    brain.close()
