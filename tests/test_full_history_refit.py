"""Reds of design row docs/handoff/DELTA-REFIT-NO-FORGET-ROW-1211.md r1.1 (owner 2026-12-11:
"Readout that forgets by design is not acceptable"). `full_history=True` solves the refit's
readout over every pair ever buffered (float64 statistics of evicted pairs + the window), re-
reads evicted pairs from the lake when the unit set changes, and protects any unit an archived
answer needs. The flag is off by default."""

import copy
import random
import shutil
import tempfile

import numpy as np
import pytest
import torch

from snn_data_lake.growth.neurogenesis_engine import (
    FullHistoryStatePresent,
    NeurogenesisSelfImprove,
    pack_percept,
    unpack_percept,
)
from snn_data_lake.growth.ng_snn import _bounded_solve, marginal_holdout, refit_holdout


@pytest.fixture(autouse=True)
def _t4_signed_on(monkeypatch):
    """DATED 2026-12-12 (FINDING T4-ORACLE, A+B): the T4 sign draw is dormant by default
    (neurogenesis_engine.T4_SIGN_LIVE = False). These reds' subject is the SIGNED path (the bounded
    solve and what rides on it), so they switch it on for the test only; never a live setting."""
    from snn_data_lake.growth import neurogenesis_engine as _ne

    monkeypatch.setattr(_ne, "T4_SIGN_LIVE", True)


WIDTH = 32


def _pattern(k, rng):
    v = [0.0] * WIDTH
    for j in range(8):
        v[(k * 8 + j) % WIDTH] = 1.0
    return [x + rng.uniform(-0.1, 0.1) for x in v]


class _Lake:
    """The journal: every observed percept as stored bytes, in order (the transition sink)."""

    def __init__(self):
        self.log = []

    def sink(self, feats, cat):
        self.log.append((pack_percept(feats), int(cat)))
        return True

    def pairs(self, n):  # pair i = (percept i, category i+1): what the buffer holds
        return [(self.log[i][0], self.log[i + 1][1]) for i in range(len(self.log) - 1)][:n]

    def reader(self):  # the archive_reader contract: every pair in order, read as the log grows
        i = 0
        while i + 1 < len(self.log):
            yield self.log[i][0], self.log[i + 1][1]
            i += 1


def _engine(cap, full_history, eseed=3, lake=None, root=None):
    e = NeurogenesisSelfImprove(
        refit_every=1,
        buffer_cap=cap,
        device="cpu",
        seed=eseed,
        eps_tol=0.05,
        full_history=full_history,
    )
    e.count_store_root = root or tempfile.mkdtemp(prefix="fh-store-")
    if lake is not None:
        e.transition_sink = lake.sink
        e.archive_reader = lake.reader
    return e


def _filled(e):
    """The model rows of the filled units, in the statistics' order."""
    return e._rows(e._arch["ids"])


def _teach(e, classes, n, rng, prev):
    for _ in range(n):
        k = rng.choice(classes)
        e.observe(_pattern(k, rng), k if prev is None else prev)
        prev = k
    return prev


def _acc(e, k, rng, n=40):
    m = e._model
    rates = m._rates(torch.tensor([_pattern(k, rng) for _ in range(n)]), m.W, m.b)
    return float((m.decide(rates) == k).float().mean())


def _two_phase(cap, full_history, seed=3, eseed=3, n1=50, n2=80):
    rng, lake = random.Random(seed), _Lake()
    e = _engine(cap, full_history, eseed, lake)
    prev = _teach(e, [0, 1], n1, rng, None)
    e.tick()
    before = (_acc(e, 0, rng), _acc(e, 1, rng))
    _teach(e, [2, 3], n2, rng, prev)
    e.tick()
    return e, lake, before, (_acc(e, 0, rng), _acc(e, 1, rng))


def _window_train(e):
    tr, _ = marginal_holdout(e._buf_y, refit_holdout(len(e._buf_x)))
    return torch.tensor([e._buf_x[i] for i in tr]), [e._buf_y[i] for i in tr]


def _window_train_tensors(e):
    xt, yt = _window_train(e)
    return xt, torch.tensor(yt)


def _direct_reference(e, lake, drop=0):
    """sign_resolve's objective over every evicted pair + the window's training rows, from rows."""
    m, rows = e._model, _filled(e)
    ev = lake.pairs(e._n_evicted)[drop:]
    xs = torch.tensor([unpack_percept(t) for t, _ in ev] + _window_train(e)[0].tolist())
    ys = [c for _, c in ev] + _window_train(e)[1]
    S = m._rates(xs, m.W, m.b).double()[:, rows]
    Y = torch.zeros(len(ys), int(m.beta.shape[1]), dtype=torch.float64)
    Y[torch.arange(len(ys)), torch.tensor(ys)] = 1.0
    gamma = m.c1 * torch.exp(-m.k * S.mean(dim=0)) + m.c0
    beta = _bounded_solve(S, Y, gamma, [m.signs[r] for r in rows]).numpy()
    G = (S.T @ S).numpy() + np.diag(gamma.numpy())
    return beta, G, (S.T @ Y).numpy()


def _objective(beta, A, H):
    return np.array(
        [beta[:, c] @ A @ beta[:, c] - 2 * H[:, c] @ beta[:, c] for c in range(H.shape[1])]
    )


def _stats_beta(e):
    """The engine's own float64 statistics solve (archive + window), before the float32 cast."""
    from snn_data_lake.growth.ng_snn import bounded_solve_gram

    m, a, rows = e._model, e._arch, _filled(e)
    xt, yt = _window_train(e)
    S = m._rates(xt, m.W, m.b).double().numpy()[:, rows]
    H = np.zeros((S.shape[1], int(m.beta.shape[1])))
    H[:, : a["H"].shape[1]] = a["H"]
    for c in set(yt):
        H[:, c] += S[np.array(yt) == c].sum(axis=0)
    mu = (a["u"] + S.sum(axis=0)) / (a["n"] + len(yt))
    gamma = m.c1 * np.exp(-m.k * mu) + m.c0
    return bounded_solve_gram(a["G"] + S.T @ S, H, gamma, [m.signs[r] for r in rows])


def test_r_f1_capped_full_history_keeps_old_classes():
    e, _, before, after = _two_phase(60, True)
    _, _, _, full = _two_phase(10**6, False)
    _, _, _, window = _two_phase(60, False)
    assert before == (1.0, 1.0), before
    assert all(a >= f - 0.1 for a, f in zip(after, full, strict=True)), (after, full)
    assert window == (0.0, 0.0), window  # the red is reachable: the window refit forgets here
    assert e._n_evicted == 69


def test_r_exact_statistics_solve_equals_the_direct_full_history_solve():
    e, lake, _, _ = _two_phase(60, True)
    ref, A, H = _direct_reference(e, lake)
    got = _stats_beta(e)
    assert np.array_equal(ref == 0, got == 0)  # identical active set (bound-hit pattern)
    o_ref, o_got = _objective(ref, A, H), _objective(got, A, H)
    assert np.allclose(o_got, o_ref, rtol=1e-9, atol=0), (o_got, o_ref)
    tol = 1e-12 * np.linalg.cond(A)
    assert np.max(np.abs(got - ref)) <= tol * max(1.0, np.max(np.abs(ref))), np.max(
        np.abs(got - ref)
    )
    # the stored beta is float32: its gap to the float64 solve is reported separately
    assert not e._filling and len(rows := _filled(e)) == e._model.n_units  # every unit filled here
    assert float((e._model.beta[rows].double() - torch.tensor(got)).abs().max()) < 1e-6
    # plant: one evicted pair missing from the archive -> the direct solve no longer matches
    ref_d, A_d, H_d = _direct_reference(e, lake, drop=1)
    assert not np.allclose(
        _objective(got, A_d, H_d), _objective(ref_d, A_d, H_d), rtol=1e-9, atol=0
    )


def test_r_immut_pre_existing_units_unchanged_and_a_stale_unit_forces_a_rebuild():
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    old = {u: e._unit_crc(e._model, i) for i, u in enumerate(e._unit_ids)}
    prev = _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    for i, u in enumerate(e._unit_ids):
        if u in old:
            assert e._unit_crc(e._model, i) == old[u], u
    # spot check: a column recomputed from the lake equals the stored one (float order: rel 1e-12)
    m, rows = e._model, _filled(e)
    xs = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(e._n_evicted)])
    S = m._rates(xs, m.W, m.b).double().numpy()[:, rows]
    assert np.allclose(e._arch["G"][:, 0], (S.T @ S)[:, 0], rtol=1e-12, atol=0)
    # plant: write one existing W entry. The grower's own guard 2 already refuses the next refit;
    # the archive's own check is the second line, hit directly: never solved on, rebuilt
    with torch.no_grad():
        e._model.W[0, 0] += 0.5
    assert e._fh_gate() == "archive_stale" and e.arch_stale == 1
    assert e.store_rebuilds[-1] == "stale" and e._stage["kind"] == "rebuild"
    while e._stage is not None:
        e._fh_advance()
    S2 = e._model._rates(xs, e._model.W, e._model.b).double().numpy()[:, _filled(e)]
    assert np.allclose(e._arch["G"], S2.T @ S2, rtol=1e-12, atol=1e-12)


def test_r_reread_x_is_byte_equal_to_the_evicted_x():
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    evicted = []
    fold = e._archive_evicted
    e._archive_evicted = lambda x, y: (evicted.append((list(x), y)), fold(x, y))
    _teach(e, [0, 1, 2], 100, rng, None)
    reread = [(unpack_percept(t), c) for t, c in lake.pairs(e._n_evicted)]
    assert reread == evicted and len(evicted) == 39
    # plant: a re-encoded percept (float32 round trip) is not the stored bytes
    planted = [list(np.float32(x)) for x, _ in evicted[:1]]
    assert [float(v) for v in planted[0]] != evicted[0][0]


def test_r_mono_old_classes_hold_as_pairs_past_the_cap_arrive():
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    accs = [(_acc(e, 0, rng), _acc(e, 1, rng))]
    for _ in range(5):
        prev = _teach(e, [2, 3], 20, rng, prev)
        e.tick()
        accs.append((_acc(e, 0, rng), _acc(e, 1, rng)))
    drops = [max(a0 - b0, a1 - b1) for (a0, a1), (b0, b1) in zip(accs, accs[1:], strict=False)]
    assert max(drops) <= 0.1, (accs, drops)  # 0.1 = capacity allowance, not tolerated forgetting


def test_r_grow_mid_stream_growth_and_a_class_first_seen_after_evictions():
    rng, lake = random.Random(3), _Lake()
    e = _engine(30, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)  # 20 evicted before classes 2 and 3 exist
    e.tick()
    n0 = e._model.n_units
    _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    assert e._model.n_units > n0 and e.arch_rereads >= 1  # the birth stage's journal pass
    ev_classes = {c for _, c in lake.pairs(e._n_evicted)}
    for c in range(e._arch["H"].shape[1]):
        if c not in ev_classes:
            assert np.all(e._arch["H"][:, c] == 0.0)  # Y widening: exact zeros from evicted pairs
    ref, A, H = _direct_reference(e, lake)
    got = _stats_beta(e)
    assert np.array_equal(ref == 0, got == 0)
    assert np.allclose(_objective(got, A, H), _objective(ref, A, H), rtol=1e-9, atol=0)


def _three_sleeps(full_history, probe=None, guard=None):
    """Sleep 1 grows units for classes 0 and 1 (PENDING, T5); sleep 2 widens to 2 and 3; sleep 3's
    T5 commit judges the sleep-1 units on post-birth rows, which hold only classes 2 and 3."""
    rng = random.Random(3)
    e = _engine(60, full_history, 3, _Lake())
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    prev = _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    _teach(e, [2, 3], 30, rng, prev)
    needed = [e._unit_ids[j] for j in e._answer_protect(e._model, len(e._unit_ids))]
    e.retention_probe = probe
    if guard is not None:
        e._answer_protect = guard
    e.tick()
    return e, needed, (_acc(e, 0, rng), _acc(e, 1, rng))


def test_r_prune_keeps_a_unit_an_evicted_class_relies_on():
    e, needed, old = _three_sleeps(True)
    assert needed, "fixture: some unit carries an archived answer"
    assert set(needed) <= set(e._unit_ids)
    assert min(old) >= 0.9, old  # measured 2026-12-11: (0.95, 1.0)
    # plant: the same stream with the flag off; the T5 commit prunes them and the old classes go
    f, _, old_off = _three_sleeps(False)
    assert not set(needed) <= set(f._unit_ids)
    assert old_off == (0.0, 0.0), old_off


def test_r_seed_refit_seed_sequence_is_unchanged(monkeypatch):
    seen = {True: [], False: []}
    cursor = NeurogenesisSelfImprove._batch_cursor
    for flag in (False, True):
        monkeypatch.setattr(
            NeurogenesisSelfImprove,
            "_batch_cursor",
            lambda self, _f=flag: seen[_f].append(cursor(self)) or seen[_f][-1],
        )
        _two_phase(60, flag)
    assert seen[True] == seen[False] and seen[True]


def test_r_restart_statistics_round_trip_byte_exact():
    e, lake, _, _ = _two_phase(60, True)
    blob = e.growth_state_bytes()
    r = _engine(60, True, 3, lake, root=e.count_store_root)
    assert r.restore_growth_state(blob)
    assert r._fh_gate() is None and not r.store_rebuilds  # the store vouches for itself
    for k in ("G", "H", "u"):
        assert r._arch[k].tobytes() == e._arch[k].tobytes()
    assert (r._arch["n"], r._arch["ids"], r._arch["crc"]) == (
        e._arch["n"],
        e._arch["ids"],
        e._arch["crc"],
    )
    assert r._n_evicted == e._n_evicted
    # a flag-off restore REFUSES, loudly, a blob that carries an archive (never dropped, and the
    # engine never boots ungrown beside it: A+B 2026-12-11)
    with pytest.raises(FullHistoryStatePresent, match="switch-off path not built"):
        _engine(60, False, 3, lake).restore_growth_state(blob)


def test_a_save_flushes_the_store_so_it_vouches_for_the_saved_count():
    """Found by the real-Brain chain red (2026-12-11): pending store rows were not flushed by a
    save, so every restart's store open failed ("rows") and rebuilt. A save now flushes first."""
    from snn_data_lake.growth.neurogenesis_engine import CountStore

    e, lake, _, _ = _two_phase(60, True)
    _teach(e, [0, 1], 5, random.Random(4), lake.log[-1][1])  # evictions pend in the store
    assert e._store._pend_k
    e.growth_state_bytes()
    a = e._arch
    st, why = CountStore.open(
        e.count_store_root,
        T=e._T,
        rows=e._n_evicted,
        units=dict(zip(a["ids"], a["crc"], strict=True)),
    )
    assert st is not None, why


def test_r_off_flag_off_writes_no_archive_and_holds_the_buffer_as_today():
    e, _, _, _ = _two_phase(60, False)
    blob = e.growth_state_bytes()
    import io

    assert not [k for k in np.load(io.BytesIO(blob)).files if k.startswith("arch_")]
    assert e._arch is None and e._n_evicted == 0 and len(e._buf_x) == 60


def test_refit_refused_without_an_archive_reader():
    rng = random.Random(3)
    e = _engine(60, True, 3, None)
    _teach(e, [0, 1], 70, rng, None)
    n = len(e.trajectory)
    e.tick()
    assert len(e.trajectory) == n and e.refit_records[-1]["cause"] == "archive_reader"


def _refuse(*_a, **_k):
    raise AssertionError("the decision-2 hook ran")


def test_hook_commits_a_candidate_an_archived_answer_needs():
    e, needed, _ = _three_sleeps(True)
    assert e.last_commit["retention_ok"] and set(needed) <= set(e._unit_ids)
    assert e.last_commit["kept"] >= len(needed)


def test_hook_is_skipped_when_the_retention_probe_failed():
    # the probe prunes every judged candidate on its own authority; the hook must not undo it
    e, needed, _ = _three_sleeps(True, probe=lambda kept: False)
    assert e.last_commit["retention_ok"] is False and e.last_commit["kept"] == 0
    assert not set(needed) <= set(e._unit_ids)


def test_hook_never_runs_with_the_flag_off():
    f, _, old = _three_sleeps(False, guard=_refuse)  # commit_percept's flag-off path: untouched
    assert old == (0.0, 0.0)


def test_rescue_is_refused_when_the_final_set_breaches_retention():
    # G3 LOW: kept passes the probe, kept + rescued breaches it -> the rescue is refused and counted
    calls = []

    def probe(units):
        calls.append(list(units))
        return len(calls) == 1  # the first call (kept alone) passes, the final-set call breaches

    e, needed, _ = _three_sleeps(True, probe=probe)
    assert len(calls) == 2 and set(calls[1]) > set(calls[0])
    assert e.rescue_refused == 1 and not set(needed) <= set(e._unit_ids)


def test_rescue_stands_when_the_final_set_passes_retention():
    calls = []
    e, needed, _ = _three_sleeps(True, probe=lambda units: calls.append(list(units)) or True)
    assert len(calls) == 2 and e.rescue_refused == 0 and set(needed) <= set(e._unit_ids)


# ---- reviewer B's real-scale item: the archive read streams the journal in two passes ----------
def _pev(session, seq, pseq, cat, rng, *, boot, flushed, split="train", event_id=None):
    return {
        "kind": "percept",
        "event_id": event_id or f"{session}-{seq}",
        "stream": "wake",
        "session": str(session),
        "seq": str(seq),
        "schema": "r2.v1",
        "valid": "1",
        "split": split,
        "x": pack_percept([rng.random() for _ in range(8)]),
        "category": str(cat),
        "n_protos": "9",
        "proto_boot": str(boot),
        "proto_flushed": str(flushed),
        "pseq": str(pseq),
        "provenance": "self",
        "encoder": "arm.percept gained width=8",
    }


def _fuzz_events(seed):
    """Percept streams with every refusal the pairing rule has: pseq gaps, heldout endpoints,
    repeated ids, seq regressions, stale prototypes (unflushed tails), boot and flush conflicts."""
    rng, out, seq = random.Random(seed), [], 0
    for session in range(1, rng.randint(2, 6)):
        boot = rng.randint(1, 6)
        flushed, pseq = boot, 0
        for _ in range(rng.randint(0, 25)):
            seq += 1
            pseq += 1 if rng.random() > 0.1 else 2  # a failed write leaves a gap
            flushed += rng.random() < 0.15
            b, f = boot, flushed
            r = rng.random()
            if r < 0.03:
                b = boot + 1  # boot conflict: the whole session is refused
            elif r < 0.06:
                f = max(0, flushed - 2)  # decreasing flush: the whole session is refused
            ev = _pev(session, seq, pseq, rng.randint(0, 9), rng, boot=b, flushed=f)
            if rng.random() < 0.05:
                ev["split"] = "heldout"
            out.append(ev)
            if rng.random() < 0.04:
                out.append(dict(ev))  # a repeated id
            if rng.random() < 0.03:
                out.append(
                    dict(ev, event_id=f"{session}-{seq - 1}", seq=str(seq - 1))
                )  # regression
    return out


def test_streamed_journal_pairs_equal_hydrate_transitions_on_fuzzed_journals():
    from snn_data_lake.growth.neurogenesis_engine import (
        hydrate_transitions,
        stream_transition_pairs,
    )

    total = refused = 0
    for seed in range(200):
        events = _fuzz_events(seed)
        last = max((int(e["session"]) for e in events), default=0)
        for current in (None, last + 1):
            kw = {"width": 8, "n_units": 9, "current_session": current}
            full = hydrate_transitions(events, buffer_cap=10**9, **kw)
            want = [(pack_percept(x), y) for x, y in zip(full["x"], full["y"], strict=True)]
            got = list(stream_transition_pairs(lambda e=events: iter(e), **kw))
            assert got == want, (seed, current)
            total += len(want)
            refused += sum(full["refusals"].values())
    assert total > 1000 and refused > 300  # the fuzz reaches pairs and refusals both


def test_journal_archive_reader_streams_a_throwaway_home(tmp_path):
    from snn_data_lake.growth.neurogenesis_engine import (
        hydrate_transitions,
        journal_archive_reader,
    )
    from snn_data_lake.substrate.home import load_episodes, save_episode

    path = tmp_path / "lake.bin"
    for ev in _fuzz_events(7) + _fuzz_events(8):
        save_episode(ev, path=path)
    events = load_episodes(path=path, all_kinds=True)
    full = hydrate_transitions(events, width=8, n_units=9, buffer_cap=10**9)
    want = [(pack_percept(x), y) for x, y in zip(full["x"], full["y"], strict=True)]
    read = journal_archive_reader(path, width=8, n_units=9)
    assert want and [p for p in read() if p is not None] == want
    assert [p for p in read() if p is not None] == want  # again, from the cached proof fold
    assert sum(read.tally.values()) > 0  # refusals are counted, by reason
    # the live wiring passes the learner's CURRENT unit count: a count that grows re-folds the
    # proofs and reads what a boot at that count hydrates (a count frozen at boot read 0 pairs)
    n = [2]
    live = journal_archive_reader(path, width=8, n_units=lambda: n[0])
    small = [p for p in live() if p is not None]
    n[0] = 9
    assert [p for p in live() if p is not None] == want and len(small) < len(want)


# ---- r2 (design row section 9, A+B rulings and folds of 2026-12-11) -----------------------------
def test_r2_a_refit_with_no_new_unit_makes_no_journal_pass():
    e, lake, _, _ = _two_phase(60, True)
    assert not e._filling and e._stage is None
    rng = random.Random(9)
    _teach(e, [0, 1, 2, 3], 30, rng, None)

    def no_journal():
        raise AssertionError("a refit read the journal")

    e.archive_reader, e._l_max = no_journal, e._model.n_units  # the fit can add no unit
    passes, n = e.arch_rereads, len(e.trajectory)
    e.tick()
    assert len(e.trajectory) == n + 1 and e.refit_records[-1]["cause"] is None
    assert e.arch_rereads == passes == 1  # only the earlier birth stage read the journal


def test_r2_byte_reproduction_stored_count_over_T_is_the_full_models_rate():
    e, lake, _, _ = _two_phase(60, True)
    m, ids = e._model, e._arch["ids"]
    C = e._store.counts(ids, 0, e._store.rows)
    xs = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(e._n_evicted)])
    full = m._rates(xs, m.W, m.b)[:, e._rows(ids)]
    stored = torch.from_numpy(C).float() / e._T
    assert stored.numpy().tobytes() == full.numpy().tobytes()  # bit for bit, every pair and unit


def test_r2_saturation_refuses_never_clips(tmp_path):
    from snn_data_lake.growth.neurogenesis_engine import CountStore, CountStoreRefused

    st = CountStore.create(tmp_path / "s", 15)
    with pytest.raises(CountStoreRefused):
        st.append(1, np.array([256]))
    with pytest.raises(CountStoreRefused):
        CountStore.create(tmp_path / "t", 256)  # T past uint8: refused at the door
    e = NeurogenesisSelfImprove(
        refit_every=1, buffer_cap=60, device="cpu", T=256, full_history=True
    )
    e.count_store_root, e.archive_reader = tmp_path / "e", _Lake().reader
    assert e._fh_gate() == "count_store_width" and "uint8" in e.archive_refused


def _birth_fixture(monkeypatch, lake=None, root=None):
    """A birth stage over ~70 archived pairs, cut into chunks of one 8-pair batch."""
    monkeypatch.setattr(NeurogenesisSelfImprove, "_STAGE_BATCH", 8)
    monkeypatch.setattr(NeurogenesisSelfImprove, "BIRTH_CHUNK_S", 0.0)
    rng, lake = random.Random(3), lake or _Lake()
    e = _engine(60, True, 3, lake, root=root)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    while e._stage is not None:
        e._fh_advance()
    _teach(e, [2, 3], 80, rng, prev)
    e.tick()  # births: their stage takes one chunk inside the refit, the rest on later ticks
    return e, lake


def test_r2_stage_killed_at_every_chunk_boundary_equals_the_unkilled_twin(monkeypatch):
    twin, lake = _birth_fixture(monkeypatch)
    assert twin._stage is not None and twin._filling, "fixture: a stage spans several chunks"
    blob, chunks = twin.growth_state_bytes(), 0
    import shutil

    snap = tempfile.mkdtemp(prefix="fh-snap-")
    shutil.copytree(twin.count_store_root, snap, dirs_exist_ok=True)
    while twin._stage is not None:
        twin._fh_advance()
        chunks += 1
    assert chunks >= 3
    for k in range(chunks):
        root = tempfile.mkdtemp(prefix="fh-kill-")
        shutil.copytree(snap, root, dirs_exist_ok=True)
        e = _engine(60, True, 3, lake, root=root)
        assert e.restore_growth_state(blob)
        for _ in range(k):
            e._fh_advance()
        killed = _engine(60, True, 3, lake, root=root)  # the process dies at this boundary
        assert killed.restore_growth_state(blob)  # the stage restarts from pair 0
        while killed._stage is not None or killed._filling:
            killed._fh_advance()
        assert killed._arch["ids"] == twin._arch["ids"] and not killed.store_rebuilds
        for key in ("G", "H", "u"):
            assert killed._arch[key].tobytes() == twin._arch[key].tobytes(), (k, key)
        ids = twin._arch["ids"]
        assert np.array_equal(
            killed._store.counts(ids, 0, killed._store.rows),
            twin._store.counts(ids, 0, twin._store.rows),
        )


def test_r2_filling_then_pending_never_both_and_never_skipped(monkeypatch):
    from snn_data_lake.growth.grower import commit_percept

    e, _ = _birth_fixture(monkeypatch)
    went_through = set(e._arch["ids"])  # filled by the first sleep's stage
    filling = set(e._filling)
    assert filling and not filling & set(e._pending)
    commit = e._stage_commit

    def watched():
        went_through.update(e._stage["targets"])
        commit()

    e._stage_commit = watched
    e._sleep_n += 5  # every pending candidate is due: a filling one must still not be judged
    e._pending.update({u: {"sleep": 0, "mark": 0} for u in filling})  # a restore-like overlap
    while e._stage is not None or e._filling:
        e._fh_advance()
        assert not set(e._filling) & set(e._pending)  # never both
    commit_percept(e)
    assert set(e._pending) <= went_through  # no unit became pending without being filled


def test_r2_a_filling_unit_is_never_judged_by_the_t5_commit(monkeypatch):
    from snn_data_lake.growth.grower import commit_percept

    e, _ = _birth_fixture(monkeypatch)
    filling = set(e._filling)
    e._sleep_n += 5
    commit_percept(e)
    assert filling <= set(e._unit_ids) and filling <= set(e._filling)


@pytest.mark.parametrize("damage", ["crc", "missing", "version"])
def test_r2_a_damaged_store_is_rebuilt_never_read_or_patched(damage, monkeypatch):
    import json
    import shutil
    from pathlib import Path

    from snn_data_lake.growth.neurogenesis_engine import CountStore

    e, lake, _, _ = _two_phase(60, True)
    e._store.flush()
    blob, root = e.growth_state_bytes(), Path(e.count_store_root)
    if damage == "crc":
        col = root / f"u{e._arch['ids'][0]}.u8"
        b = bytearray(col.read_bytes())
        b[3] ^= 1
        col.write_bytes(bytes(b))
    elif damage == "missing":
        shutil.rmtree(root)
    else:
        meta = json.loads((root / "meta.json").read_text())
        meta["version"] = 0
        (root / "meta.json").write_text(json.dumps(meta))
    reads = []
    real = CountStore.counts
    monkeypatch.setattr(CountStore, "counts", lambda st, *a: reads.append(id(st)) or real(st, *a))
    r = _engine(60, True, 3, lake, root=str(root))
    assert r.restore_growth_state(blob)  # boot is never stopped by the sidecar
    r.tick()
    assert r.store_rebuilds == [damage]
    while r._stage is not None:
        r._fh_advance()
    assert r._fh_gate() is None and set(reads) <= {id(r._store)}  # only the rebuilt store is read
    ids = e._arch["ids"]
    assert r._arch["ids"] == ids
    assert np.array_equal(
        r._store.counts(ids, 0, r._store.rows), e._store.counts(ids, 0, e._store.rows)
    )
    assert np.allclose(r._arch["G"], e._arch["G"], rtol=1e-12, atol=1e-12)


def test_r2_reader_refuses_a_non_canonical_id_and_names_an_older_home():
    from snn_data_lake.growth.neurogenesis_engine import ArchiveReadRefused, stream_transition_pairs

    events = _fuzz_events(1)
    events[3] = dict(events[3], event_id="legacy-7")
    with pytest.raises(ArchiveReadRefused, match="older home"):
        list(stream_transition_pairs(lambda: iter(events), width=8, n_units=9))


def test_r2_a_failed_write_and_retry_is_not_refused():
    # the brain's retry pattern: a failed write consumes a pseq (a gap), the next write is a new
    # (session, seq) with a canonical id; a byte-identical repeat is a refused repeat, not a fault
    from snn_data_lake.growth.neurogenesis_engine import (
        hydrate_transitions,
        stream_transition_pairs,
    )

    rng = random.Random(4)
    ev = [_pev(1, 1, 1, 0, rng, boot=9, flushed=9), _pev(1, 2, 3, 1, rng, boot=9, flushed=9)]
    ev += [_pev(1, 3, 4, 2, rng, boot=9, flushed=9), dict(ev[1])]
    full = hydrate_transitions(ev, width=8, n_units=9, buffer_cap=10**9)
    got = list(stream_transition_pairs(lambda: iter(ev), width=8, n_units=9))
    assert got == [(pack_percept(x), y) for x, y in zip(full["x"], full["y"], strict=True)]
    assert len(got) == 1


def test_r2_reader_memory_does_not_grow_with_the_journal():
    import tracemalloc

    from snn_data_lake.growth.neurogenesis_engine import stream_transition_pairs

    def peak(n):
        def events():
            rng = random.Random(0)
            for i in range(n):
                yield _pev(1 + i // 5000, i + 1, i + 1, rng.randint(0, 8), rng, boot=9, flushed=9)

        tracemalloc.start()
        for _ in stream_transition_pairs(events, width=8, n_units=9):
            pass
        top = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        return top

    assert peak(20000) - peak(2000) < 256 * 1024  # no per-event term (the id set is gone)


def test_r2_a_store_out_of_line_with_the_journal_is_rebuilt(monkeypatch):
    # plant: the lake's first archived percept differs from what the store keyed at eviction
    monkeypatch.setattr(NeurogenesisSelfImprove, "_STAGE_BATCH", 8)
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 70, rng, None)
    e.tick()
    while e._stage is not None:
        e._fh_advance()
    lake.log[0] = (pack_percept([0.5] * WIDTH), lake.log[0][1])
    _teach(e, [2, 3], 80, rng, prev)
    e.tick()  # the births' stage reads pair 0 from the lake: its key no longer matches
    assert e.store_rebuilds == ["keys"] and e._stage["kind"] == "rebuild"


def test_r2_a_store_past_its_disk_share_refuses_births_loudly(monkeypatch, capsys):
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()  # the first births fit (nothing evicted yet)
    filled = list(e._arch["ids"])
    assert filled and not e.births_refused
    monkeypatch.setattr(NeurogenesisSelfImprove, "STORE_MAX_FREE_SHARE", 1e-12)
    _teach(e, [2, 3], 80, rng, prev)
    n = len(e.trajectory)
    e.tick()  # new units are born; the guard refuses their stage
    refused = set(e.births_refused)
    assert refused and "births refused, nothing evicted" in e.birth_refusal
    assert "births refused" in capsys.readouterr().err  # loud
    assert len(e.trajectory) == n + 1 and e.archive_refused is None  # growth goes on
    assert refused <= set(e._filling) and not refused & set(e._pending)
    rows = e._rows(sorted(refused))
    assert float(e._model.beta[rows].abs().sum()) == 0.0  # out of every solve
    assert e._arch["ids"] == [u for u in filled if u in e._arch["ids"]]  # never filled
    # A (2026-12-11): stuck filling is COUNTED, report only, in every full-history refit record
    _teach(e, [2, 3], 10, rng, prev)
    e.tick()
    rec = e.refit_records[-1]
    assert rec["births_refused"] == len(e.births_refused) >= len(refused)
    assert rec["filling"] >= len(refused) and rec["filling_max_age"] >= 1, rec


def test_r2_a_slow_batch_keeps_the_hold_within_budget_plus_one_batch(monkeypatch):
    import time as _time

    monkeypatch.setattr(NeurogenesisSelfImprove, "_STAGE_BATCH", 8)
    monkeypatch.setattr(NeurogenesisSelfImprove, "BIRTH_CHUNK_S", 0.05)
    real = NeurogenesisSelfImprove._counts

    def slow(self, model, rows, X):  # plant: every batch's LIF takes 30 ms
        _time.sleep(0.03)
        return real(self, model, rows, X)

    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 80, rng, prev)
    monkeypatch.setattr(NeurogenesisSelfImprove, "_counts", slow)
    n0 = len(e.stage_splits)
    e.tick()
    while e._stage is not None:
        e._fh_advance()
    sp = e.stage_splits[n0:]
    assert len(sp) >= 3 and all(s["lif"] >= 0.03 for s in sp)
    for s in sp:  # the budget is checked between batches: at most one batch past it
        assert s["hold"] <= 0.05 + s["batch_max"] + s["commit"] + 0.01, s
    parts = ("read", "lif", "fold", "store", "commit")
    assert all(
        sum(s[k] for k in parts) <= s["hold"] + 1e-6 for s in sp
    )  # the split is inside the hold


def _hydrated(e, lake, root):
    """A restart: a fresh engine restores `blob`-less state from `e`'s save, then holds what
    hydration gives (the last `cap` journal pairs; the reader/hydration parity is pinned above)."""
    blob = e.growth_state_bytes()
    r = _engine(e.buffer_cap, True, 3, lake, root=root)
    assert r.restore_growth_state(blob)
    return r


def _hydrate(r, lake):
    pairs = lake.pairs(len(lake.log) - 1)
    tail = pairs[-r.buffer_cap :]
    r._buf_x = [list(unpack_percept(t)) for t, _ in tail]
    r._buf_y = [c for _, c in tail]
    return len(pairs)


_BASE_UNRESTORED = (
    "_prev_cat",
    "live_n",
    "live_correct",
    "live_persist",
    "transitions_buffered",
    "_unit_labels",
    "last_admission",
    "_sleep_n",
    "_appended",
    "_pending",
    "last_commit",
    "refit_records",
    "_prev",
    "observed",
    "baselines",
    "_heldout_n",
    "_zero_rows",
    "_sign_solve_s",
    "_pruned",
)


def test_r2_c7_restart_hydrated_buffer_and_next_refit_equal_the_uninterrupted_twin():
    """A's R2-c7 with full history on: killed at a save, the restart's hydrated buffer, archive and
    next refit equal the uninterrupted twin's byte for byte, and the archive state rides in
    growth_state_bytes (no rebuild: the store vouches for itself)."""
    e, lake, _, _ = _two_phase(60, True)
    while e._stage is not None:
        e._fh_advance()
    assert e._n_evicted > 0, "the bar must cover evicted pairs"
    root = tempfile.mkdtemp(prefix="fh-c7-")
    shutil.copytree(e.count_store_root, root, dirs_exist_ok=True)
    r = _hydrated(e, lake, root)
    total = _hydrate(r, lake)
    assert r.reconcile_archive(total) == e._n_evicted and not r._need_rebuild
    assert r._buf_x == [list(map(float, x)) for x in e._buf_x] and r._buf_y == e._buf_y
    r._categories = set(e._categories)
    # The BASE engine does not restore these (flag off too: its next refit differs from the twin's,
    # and the Brain-level R2-c7 red fails on the base head; owed to G3, not this row). Copied from
    # the twin so the bar reads what full history adds: its archive, store and solve.
    for k in _BASE_UNRESTORED:
        setattr(r, k, copy.deepcopy(getattr(e, k)))
    e.tick(), r.tick()
    assert not r.store_rebuilds
    for k in ("W", "b", "beta"):
        assert getattr(r._model, k).numpy().tobytes() == getattr(e._model, k).numpy().tobytes(), k
    assert r.trajectory[-1] == e.trajectory[-1]
    for k in ("G", "H", "u"):
        assert r._arch[k].tobytes() == e._arch[k].tobytes(), k


def test_r2_c7_pairs_evicted_after_the_save_are_backfilled_never_skipped():
    """Killed AFTER more pairs were evicted than the last save counts: the journal's count wins, a
    rebuild backfills them (one pass, bounded chunks), and the statistics then equal the twin's."""
    e, lake, _, _ = _two_phase(60, True)
    while e._stage is not None:
        e._fh_advance()
    blob_n = e._n_evicted
    r = _hydrated(e, lake, tempfile.mkdtemp(prefix="fh-c7b-"))
    _teach(e, [0, 1, 2, 3], 30, random.Random(9), lake.log[-1][1])  # evicts 30 more, no refit
    assert e._n_evicted == blob_n + 30
    total = _hydrate(r, lake)
    assert r.reconcile_archive(total) == e._n_evicted and r._catchup_to == e._n_evicted
    # the empty store cannot vouch for the saved rows: the catch-up falls back to a full backfill
    assert r._fh_gate() == "count_store_rebuild"  # no refit on an archive it cannot vouch for
    while r._stage is not None:
        r._fh_advance()
    assert r.store_rebuilds == ["backfill"] and r._arch["n"] == e._arch["n"]
    for k in ("G", "H", "u"):
        np.testing.assert_allclose(r._arch[k], e._arch[k], rtol=1e-12, atol=1e-12, err_msg=k)
