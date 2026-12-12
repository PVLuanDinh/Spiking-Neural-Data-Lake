"""Switch-off path r0 (row section 10; A+B 2026-12-11): SUSPEND is read-only and RESUME folds only
the pairs evicted while suspended. Engine level, on the full-history fixtures."""

import copy
import hashlib
import io
import random
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pytest
from test_full_history_refit import _BASE_UNRESTORED, _engine, _hydrate, _Lake, _teach, _two_phase

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


def _saved():
    """A flag-on engine past evictions, its stages drained, and its save (blob + store copy)."""
    e, lake, _, _ = _two_phase(60, True)
    while e._stage is not None:
        e._fh_advance()
    assert e._n_evicted > 0
    e._store.flush()
    root = tempfile.mkdtemp(prefix="fh-sus-")
    shutil.copytree(e.count_store_root, root, dirs_exist_ok=True)
    return e, lake, e.growth_state_bytes(), root


def _boot(mode, blob, lake, root, prev=None, online=None):
    """A restart in `mode` (True or "suspend"): restore, hydrate from the journal, reconcile. The
    base engine's unrestored fields come from the previous process (owed to G3; the c7 red)."""
    r = NeurogenesisSelfImprove(
        refit_every=1,
        buffer_cap=60,
        device="cpu",
        seed=3,
        eps_tol=0.05,
        full_history=mode,
        online_readout=online,
    )
    r.count_store_root, r.transition_sink, r.archive_reader = root, lake.sink, lake.reader
    assert r.restore_growth_state(blob)
    total = _hydrate(r, lake)
    if prev is not None:
        r._categories = set(prev._categories)
        for k in _BASE_UNRESTORED:
            setattr(r, k, copy.deepcopy(getattr(prev, k)))
    r.reconcile_archive(total)
    return r


def _arch_members(blob):
    z = np.load(io.BytesIO(blob))
    return {
        k: z[k].tobytes() for k in z.files if k.startswith("arch_") and k != "arch_suspended_since"
    }


def _model_bytes(e):
    return {k: getattr(e._model, k).numpy().tobytes() for k in ("W", "b", "beta")}


def _tree(root):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(root).iterdir()}


def _fork(lake):
    twin = _Lake()
    twin.log = list(lake.log)
    return twin


def test_suspend_is_read_only_and_carries_the_archive_forward(monkeypatch):
    e, lake, blob, root = _saved()
    s = _boot("suspend", blob, _fork(lake), root, prev=e, online="delta")
    assert s.full_history_status().startswith("full-history suspended since ")
    assert s.state()["full_history"].endswith("readout frozen, not learning")
    learned = []
    monkeypatch.setattr(type(s.online_readout), "learn", lambda *a, **k: learned.append(1) or 0.0)
    before, files, n = _model_bytes(s), _tree(root), s._n_evicted
    _teach(s, [0, 1, 2, 3], 30, random.Random(5), e._prev_cat)  # evicts 30 while suspended
    for _ in range(3):
        s.tick()
    assert not learned  # the online readout is frozen
    assert [r["cause"] for r in s.refit_records[-3:]] == ["fh_suspended"] * 3
    assert _model_bytes(s) == before and s._n_evicted == n and s._stage is None
    assert _tree(root) == files  # the store is never written while suspended
    assert _arch_members(s.growth_state_bytes()) == _arch_members(blob)  # carried, unchanged
    assert len(s._buf_x) == 60  # the buffer still turns over: the journal keeps every pair


def test_suspend_then_resume_with_no_evictions_equals_never_suspending():
    e, lake, blob, root = _saved()
    s = _boot("suspend", blob, _fork(lake), root, prev=e)
    s.tick()  # refused: read-only
    r = _boot(True, s.growth_state_bytes(), _fork(lake), root, prev=e)
    assert r._catchup_to is None and not r._need_rebuild and r.fh_suspended_since is None
    e.tick(), r.tick()
    assert not r.store_rebuilds and _model_bytes(r) == _model_bytes(e)
    for k in ("G", "H", "u"):
        assert r._arch[k].tobytes() == e._arch[k].tobytes(), k
    assert "arch_suspended_since" not in np.load(io.BytesIO(r.growth_state_bytes())).files


@pytest.mark.parametrize("k", [1, 30])
def test_resume_after_k_evictions_equals_the_twin_that_stayed_on(k):
    """Exact: the catch-up folds each pair evicted while suspended as the twin folded it."""
    e, lake, blob, root = _saved()
    e0 = copy.deepcopy({f: getattr(e, f) for f in (*_BASE_UNRESTORED, "_categories")})
    slake = _fork(lake)
    s = _boot("suspend", blob, slake, root)
    for f, v in e0.items():
        setattr(s, f, copy.deepcopy(v))
    _teach(e, [0, 1, 2, 3], k, random.Random(5), e._prev_cat)  # the twin folds each eviction
    _teach(s, [0, 1, 2, 3], k, random.Random(5), s._prev_cat)  # suspended: counted by none
    assert slake.log == lake.log and s._n_evicted == e._n_evicted - k
    r = _boot(True, s.growth_state_bytes(), slake, root, prev=s)
    assert r._catchup_to == e._n_evicted
    assert r._fh_gate() == "archive_catchup"  # no refit until the catch-up lands
    while r._catchup_to is not None:
        r._fh_advance()
    assert not r.store_rebuilds and r._n_evicted == e._n_evicted
    for f in ("G", "H", "u"):
        assert r._arch[f].tobytes() == e._arch[f].tobytes(), f
    r._categories = set(e._categories)
    for f in _BASE_UNRESTORED:  # the twin's live counters (base fields, owed to G3)
        setattr(r, f, copy.deepcopy(getattr(e, f)))
    e.tick(), r.tick()
    assert _model_bytes(r) == _model_bytes(e)


def test_a_plain_flag_off_boot_still_refuses():
    from snn_data_lake.growth.neurogenesis_engine import FullHistoryStatePresent

    e, lake, blob, root = _saved()
    with pytest.raises(FullHistoryStatePresent):
        _engine(60, False, 3, lake).restore_growth_state(blob)


def test_lake_compaction_keeps_every_percept_event_while_suspended(tmp_path):
    """A+B: no compaction or prune of the pairs evicted while suspended. The lake's one compaction
    (KnowledgeLog.consolidate, the sleep-time rewrite) keeps every non-fact record byte for byte;
    percept events are episodes, so the pairs resume needs are never dropped."""
    from snn_data_lake.substrate.home import _T_EPISODE, KnowledgeLog, _log, save_episode

    path = str(tmp_path / "lake.bin")
    for i in range(40):  # percept-shaped events (the journal's pairs)
        assert save_episode({"kind": "percept", "seq": str(i), "x": f"p{i}", "c": str(i % 3)}, path)
    kl = KnowledgeLog(path)
    kl.append({"text": "a fact", "src": "test"})
    events = [p for p in _log(path).replay() if p[:1] == _T_EPISODE]
    kl.consolidate(list(kl.replay()))  # the sleep-time rewrite (it may never drop a learned fact)
    after = [p for p in _log(path).replay() if p[:1] == _T_EPISODE]
    assert after == events and len(after) == 40


def test_live_evictions_during_the_catch_up_are_folded_in_journal_order():
    """The brain keeps observing while a resume catches up: an eviction that lands mid catch-up is
    journaled already, so it extends the catch-up and is folded in order, never ahead of the gap."""
    e, lake, blob, root = _saved()
    e0 = copy.deepcopy({f: getattr(e, f) for f in (*_BASE_UNRESTORED, "_categories")})
    slake = _fork(lake)
    s = _boot("suspend", blob, slake, root)
    for f, v in e0.items():
        setattr(s, f, copy.deepcopy(v))
    rng_e, rng_s = random.Random(5), random.Random(5)
    _teach(e, [0, 1, 2, 3], 20, rng_e, e._prev_cat)
    _teach(s, [0, 1, 2, 3], 20, rng_s, s._prev_cat)
    r = _boot(True, s.growth_state_bytes(), slake, root, prev=s)
    r.BIRTH_CHUNK_S = 0.0  # one pair per chunk, so live pairs land mid catch-up
    steps = 0
    while r._catchup_to is not None:
        r._fh_advance()
        steps += 1
        if steps <= 10:  # the same live pair reaches both
            _teach(e, [0, 1, 2, 3], 1, rng_e, e._prev_cat)
            _teach(r, [0, 1, 2, 3], 1, rng_s, r._prev_cat)
    assert steps > 10 and not r.store_rebuilds and r._n_evicted == e._n_evicted
    for f in ("G", "H", "u"):
        assert r._arch[f].tobytes() == e._arch[f].tobytes(), f
    r._store.flush(), e._store.flush()
    assert r._store.keys(0, r._n_evicted).tobytes() == e._store.keys(0, e._n_evicted).tobytes()


def test_an_abandoned_refit_under_full_history_leaves_the_archive_as_the_twin():
    """G3's refit E-STOP yield (PR 23 0392c72d) with full history on: an abandoned refit keeps
    what the engine had, and the next refit equals a twin's that never abandoned."""
    e, lake, blob, root = _saved()
    twin = _boot(True, blob, _fork(lake), tempfile.mkdtemp(prefix="fh-y-"), prev=e)
    shutil.copytree(root, twin.count_store_root, dirs_exist_ok=True)
    _teach(e, [2, 3], 15, random.Random(8), e._prev_cat)
    _teach(twin, [2, 3], 15, random.Random(8), twin._prev_cat)
    before = (_model_bytes(e), {f: e._arch[f].tobytes() for f in ("G", "H", "u")})
    calls = []
    e.abort_check = lambda: calls.append(1) or True
    e.tick()
    assert calls and e.refit_abandoned == 1
    assert (_model_bytes(e), {f: e._arch[f].tobytes() for f in ("G", "H", "u")}) == before
    e.abort_check = None
    e.tick(), twin.tick()
    assert _model_bytes(e) == _model_bytes(twin)
    for f in ("G", "H", "u"):
        assert e._arch[f].tobytes() == twin._arch[f].tobytes(), f
