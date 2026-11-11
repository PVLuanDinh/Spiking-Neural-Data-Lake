"""D14 commits (a)-(b) and the fold: the brain-owned reservoir, its projection P, its seed
range, its lake record and its counted refusals (D14 PREREG C1-C2, A1.2, A1.4-A1.6, A2.2, A2.3).

R1 (the default tick reaches the kernel, RED on the base) lives in
test_default_tick_kernel_reach.py, which imports no D14 module so it can run, and fail, on the
base tree.

Run: python -I -B -m pytest tests/test_brain_reservoir.py -p no:cacheprovider --no-cov
(from the worktree root; pyproject's pythonpath puts THIS tree's src first)."""

import ast
from pathlib import Path

import numpy as np
import pytest

import snn_data_lake
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.grower import Grower
from snn_data_lake.readout import posed_problem
from snn_data_lake.reservoir import brain_reservoir as br
from snn_data_lake.reservoir import recurrent_pool as rp

ROOT = Path(__file__).resolve().parents[1]
MAX_TICKS = 240  # a brain with an engine feeds on most awake ticks


def test_the_tests_run_on_this_trees_src():
    # the editable install points at the MAIN checkout's src; a wrong-tree import reads green
    # against the wrong code (REACH-PROBE-PLAN P1)
    assert Path(snn_data_lake.__file__).resolve().is_relative_to(ROOT / "src")
    assert Path(br.__file__).resolve().is_relative_to(ROOT / "src")


def _ticks_until(brain, condition, limit=MAX_TICKS):
    for _ in range(limit):
        brain.tick()
        if condition():
            return
    raise AssertionError("VOID: the condition never held inside the tick budget")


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


def test_the_seed_that_reaches_make_pool_is_the_recording_seed_and_the_witness(monkeypatch):
    seen = {}
    real = br.make_pool

    def spy(candidate, config, seed, form="carried", **kwargs):
        seen.update(candidate=candidate, config=config, seed=seed, form=form, kwargs=kwargs)
        return real(candidate, config, seed, form, **kwargs)

    monkeypatch.setattr(br, "make_pool", spy)
    br.BrainReservoir(3)
    assert (seen["candidate"], seen["seed"], seen["form"]) == ("lsm", br.SEED_BASE + 3, "carried")
    assert seen["config"] == rp.R_B3_WITNESS["lsm"] and seen["kwargs"] == {"window": 0}


# ---- the seed derivation and its disjointness (A1.5) ---------------------------------------------
def test_recording_seed_is_offset_and_refuses_outside_the_range():
    assert br.recording_seed(0) == 1_000_003 and br.recording_seed(999_999) == 2_000_002
    for bad in (-1, 1_000_000, 1.5, "7", None, True):
        with pytest.raises(ValueError, match="REFUSED"):
            br.recording_seed(bad)


def test_in_recording_range_is_exact_at_both_edges_and_refuses_non_ints():
    lo, hi = br.SEED_BASE, br.SEED_BASE + br.SEED_MAX
    assert (
        br.in_recording_range(lo)
        and br.in_recording_range(hi)
        and br.in_recording_range(np.int64(lo))
    )
    for outside in (lo - 1, hi + 1, rp.DEV_SEED, rp.DIAG_SEED, 0, True, 1.5e6, "1000003", None):
        assert not br.in_recording_range(outside), outside


def _literal_ints(node):
    try:
        value = ast.literal_eval(node)
    except Exception:  # not a literal: nothing to enumerate
        return []
    stack, out = [value], []
    while stack:
        v = stack.pop()
        if isinstance(v, bool):
            continue
        if isinstance(v, int):
            out.append(v)
        elif isinstance(v, (list, tuple, set, frozenset)):
            stack.extend(v)
        elif isinstance(v, dict):
            stack.extend(v.values())
    return out


def _registered_seeds():
    """Every module-level `*SEED*` name in src whose value is an int literal or a container."""
    found = {}
    for path in sorted((ROOT / "src").rglob("*.py")):
        if path.name == "brain_reservoir.py":  # its constants DEFINE the range
            continue
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            targets = (
                node.targets
                if isinstance(node, ast.Assign)
                else [node.target]
                if isinstance(node, ast.AnnAssign) and node.value
                else []
            )
            for target in targets:
                if isinstance(target, ast.Name) and "SEED" in target.id.upper():
                    for value in _literal_ints(node.value):
                        found[
                            f"{path.relative_to(ROOT / 'src').as_posix()}:{target.id}={value}"
                        ] = value
    return found


def test_the_recording_seed_range_is_disjoint_from_every_registered_seed_in_src():
    lo, hi = br.SEED_BASE, br.SEED_BASE + br.SEED_MAX
    found = _registered_seeds()
    values = set(found.values())
    assert rp.DEV_SEED in values and rp.DIAG_SEED in values  # the enumeration is live, not empty
    print(f"enumerated {len(found)} registered seed constants across src")
    assert not [k for k, v in found.items() if lo <= v <= hi], found


def test_a_posed_reader_on_a_seed_in_the_brain_range_is_refused_at_construction():
    from snn_data_lake.instruments import g5_part_d_cells as cells
    from snn_data_lake.instruments import taught_problems as tp

    problem, arm = next(iter(tp.PROBLEMS.values())), next(iter(cells.LABEL_ARMS))
    for seed in (br.SEED_BASE, br.SEED_BASE + 12345, br.SEED_BASE + br.SEED_MAX):
        with pytest.raises(posed_problem.PosedRefused, match="recording-seed range"):
            posed_problem.OwnedPartDReader(problem, ["a", "b"], seed, arm)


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
    # regression pin (self-derived: guards drift, not correctness), seed 0, d = 12
    assert res.record()["crc32"] == 895577782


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
    with pytest.raises(ValueError, match="recorded width"):  # the explicit guard, not drive()'s
        res.project(np.full(8, 0.3))
    assert np.array_equal(res.proj, before) and res.d == 7
    res.refuse()
    assert res.refusals == 1
    for bad in (np.array([0.1, np.nan, 0.2, 0.3, 0.4, 0.5, 0.6]), np.zeros((7, 1))):
        with pytest.raises(ValueError, match="REFUSED"):
            res.project(bad)


def test_the_module_self_check_passes():
    assert br._self_check() == 0


# ---- the counted refusals and faults, through the brain's own wake tick (reviewer #11184 B2) ----
def test_a_width_change_through_the_wake_tick_is_a_counted_refusal_on_state():
    brain = make_brain(seed=0, persist=False)
    res = brain._reservoir
    _ticks_until(brain, lambda: res.d is not None)
    assert (res.refusals, res.faults) == (0, 0)  # a clean run counts nothing
    res.d += 1  # the next percept now disagrees with the recorded width
    _ticks_until(brain, lambda: res.refusals >= 1)
    state = brain.state()["reservoir"]
    assert state["refusals"] == res.refusals >= 1 and state["faults"] == 0
    brain.close()


def test_a_raising_pool_is_a_fault_apart_from_a_refusal_and_the_grower_is_still_fed(monkeypatch):
    brain = make_brain(seed=0, persist=False)
    res = brain._reservoir
    fed = {"n": 0}
    real_observe = Grower.observe

    def observe(self, *a, **k):
        fed["n"] += 1
        return real_observe(self, *a, **k)

    def boom(self, x):
        raise RuntimeError("kernel fault")

    monkeypatch.setattr(Grower, "observe", observe)
    monkeypatch.setattr(rp._Pool, "percept", boom)
    _ticks_until(brain, lambda: res.faults >= 2)
    assert res.refusals == 0 and brain.state()["reservoir"]["faults"] == res.faults
    assert fed["n"] >= 2  # the pool failing never starves the grower
    brain.close()


# ---- commit (b): the lake record, its restore and flush, surfaced on state() (A2.2, A1.2) ------
def _stub_home(monkeypatch, stored=None, raise_on_load=False):
    """A fake lake: `stored` is a JSON-able value, raw bytes (served as is), or None (absent)."""
    import json

    from snn_data_lake.substrate import home

    calls = {"saved": []}

    def load_named_state(name, path=None):
        if raise_on_load:
            raise OSError("lake unreadable")
        if stored is None or isinstance(stored, bytes):
            return stored
        return json.dumps(stored).encode("ascii")

    def save_state(name, obj):
        calls["saved"].append((name, obj))
        return True

    monkeypatch.setattr(home, "load_named_state", load_named_state)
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
    with pytest.raises(ValueError, match="recorded width"):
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


def test_state_surfaces_the_width_refusals_faults_clips_and_the_restore_note():
    brain = make_brain(seed=0, persist=False)
    state = brain.state()["reservoir"]
    assert set(state) == {
        "d",
        "refusals",
        "faults",
        "flush_failures",
        "zero_tails",
        "clips",
        "growth_widen_failures",
        "restore",
        "blocked",
    }
    assert state["d"] is None and state["restore"] == "not restored" and state["blocked"] is False
    brain._reservoir.refuse()
    brain._reservoir.fault()
    assert (brain.state()["reservoir"]["refusals"], brain.state()["reservoir"]["faults"]) == (1, 1)
    brain.close()


# ---- D-489: building a Brain needs the two lineage baselines; a missing one REFUSES, by name ---
@pytest.mark.parametrize(
    ("module", "attr", "command"),
    [
        (
            "snn_data_lake.gates.determinism_gate",
            "BASELINE",
            "python -m snn_data_lake.gates.determinism_gate --measure",
        ),
        (
            "snn_data_lake.reservoir.kernel_tick",
            "PARTITION_BASELINE",
            "python -m snn_data_lake.reservoir.kernel_tick --derive-p",
        ),
    ],
)
def test_make_brain_refuses_without_a_lineage_baseline_naming_the_path_and_the_command(
    monkeypatch, tmp_path, module, attr, command
):
    import importlib

    gone = tmp_path / "absent_baseline.json"
    monkeypatch.setattr(importlib.import_module(module), attr, gone)
    with pytest.raises(ValueError, match="REFUSED") as exc:
        make_brain(seed=0, persist=False)
    assert str(gone) in str(exc.value) and command in str(exc.value)
    with pytest.raises(ValueError, match="REFUSED"):
        br.BrainReservoir(0)  # the module's own constructor refuses the same way


def test_a_failed_flush_is_counted_surfaced_and_retried(monkeypatch):
    from snn_data_lake.substrate import home

    def boom(name, obj):
        raise OSError("lake full")

    monkeypatch.setattr(home, "save_state", boom)
    res = br.BrainReservoir(0)
    res.project(np.full(12, 0.5))
    assert res.flush(True) is False and res.flush_failures == 1
    assert res.state()["flush_failures"] == 1
    assert (
        res.record() != res._flushed
    )  # nothing was recorded as written, so the next flush retries
    calls = []
    monkeypatch.setattr(home, "save_state", lambda name, obj: calls.append(obj) or True)
    assert res.flush(True) is True and calls == [res.record()]


def test_the_crc_is_little_endian_float64_in_the_writer_and_the_reader():
    import zlib

    res = br.BrainReservoir(0)
    res.project(np.full(12, 0.5))
    expected = zlib.crc32(res.proj.astype("<f8").tobytes())
    assert res.record()["crc32"] == expected == br._crc(res.proj)
    assert zlib.crc32(res.proj.astype(">f8").tobytes()) != expected  # the byte order is observable


def test_a_present_record_that_does_not_decode_is_refused_kept_and_never_overwritten(monkeypatch):
    # reviewer-b #11223 B1: non-JSON bytes and JSON null used to read as ABSENT and be overwritten
    for label, raw in {
        "non-JSON bytes": bytes([0xFF, 0xFE]) + b" not json",
        "non-ascii text": bytes([0x64, 0xC3, 0xA9, 0x6A]),  # "déj" in UTF-8
        "JSON null": b"null",
        "JSON string": b'"a string"',
        "JSON number": b"12",
        "empty object": b"{}",
    }.items():
        calls = _stub_home(monkeypatch, stored=raw)
        res = br.BrainReservoir(0)
        note = res.restore()
        assert note.startswith("refused") and res.blocked and res.proj is None, label
        res.project(np.full(12, 0.5))
        assert res.flush(True) is False and calls["saved"] == [], label


def test_the_max_d_guard_refuses_before_any_projection_is_drawn(monkeypatch):
    # reviewer-b #11223 B2: without the guard a wide d reached draw_projection (an allocation)
    good = _recorded(12)
    _stub_home(monkeypatch, stored={**good, "d": br.MAX_D + 1})

    def never(*args, **kwargs):
        raise AssertionError("draw_projection was called for an oversize record")

    monkeypatch.setattr(br, "draw_projection", never)
    res = br.BrainReservoir(0)
    assert res.restore() == "refused: malformed record" and res.blocked and res.proj is None
    _stub_home(monkeypatch, stored={**good, "d": 10**12})
    assert br.BrainReservoir(0).restore() == "refused: malformed record"


def test_a_false_save_is_not_a_flush_unless_the_lake_holds_the_record(monkeypatch):
    """t1110-reviewer-b #11334 B2: save_state returns False for an unchanged blob AND when the lake
    did not take the record. flush used to mark the record flushed on any False, so a record the
    lake never took was never retried or counted. After a False the lake is read back: only a lake
    that holds exactly this record is a flush; anything else is a counted failure, retried later."""
    import json

    from snn_data_lake.substrate import home

    lake = {"blob": None}
    saves = []

    def save_state(name, obj):
        saves.append(obj)
        return False  # the lake did not take a new record

    monkeypatch.setattr(home, "save_state", save_state)
    monkeypatch.setattr(home, "load_named_state", lambda name, path=None: lake["blob"])
    res = br.BrainReservoir(0)
    res.project(np.full(12, 0.5))
    assert res.flush(True) is False and res.flush_failures == 1  # RED on c5: counted 0
    assert res.flush(True) is False and len(saves) == 2  # retried. RED on c5: never asked again
    assert res.flush_failures == 2 and res.state()["flush_failures"] == 2
    lake["blob"] = json.dumps(res.record()).encode(
        "ascii"
    )  # now the lake holds exactly this record
    assert res.flush(True) is False and len(saves) == 3 and res.flush_failures == 2  # no failure
    assert res.flush(True) is False and len(saves) == 3  # flushed: nothing more is written
    other = br.BrainReservoir(0)
    other.project(np.full(12, 0.5))
    lake["blob"] = json.dumps({**other.record(), "d": 13}).encode("ascii")  # another record
    assert other.flush(True) is False and other.flush_failures == 1
    lake["blob"] = b"\xff not json"  # an unreadable record is not this record either
    assert other.flush(True) is False and other.flush_failures == 2


def test_a_true_save_marks_the_record_flushed_so_nothing_is_written_twice(monkeypatch):
    """t1110-reviewer #11388 finding (a): deleting `self._flushed = record` on a True save survived
    every test (it healed through the read-back one tick later). A True save alone marks the record
    flushed: the next flush asks the lake for nothing, neither a save nor a read-back."""
    from snn_data_lake.substrate import home

    saves, loads = [], []

    def save_state(name, obj):
        saves.append(obj)
        return True

    def load_named_state(name, path=None):
        loads.append(name)
        return None

    monkeypatch.setattr(home, "save_state", save_state)
    monkeypatch.setattr(home, "load_named_state", load_named_state)
    res = br.BrainReservoir(0)
    res.project(np.full(12, 0.5))
    assert res.flush(True) is True and res._flushed == res.record()
    assert res.flush(True) is False and len(saves) == 1 and loads == []  # RED under the mutant
    assert res.flush_failures == 0
