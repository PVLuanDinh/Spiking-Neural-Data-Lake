"""Reds of design row docs/handoff/DELTA-REFIT-NO-FORGET-ROW-1211.md r1.1 (owner 2026-12-11:
"Readout that forgets by design is not acceptable"). `full_history=True` solves the refit's
readout over every pair ever buffered (float64 statistics of evicted pairs + the window), re-
reads evicted pairs from the lake when the unit set changes, and protects any unit an archived
answer needs. The flag is off by default."""

import random

import numpy as np
import pytest
import torch

from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    pack_percept,
    unpack_percept,
)
from snn_data_lake.growth.ng_snn import marginal_holdout, refit_holdout

# ORACLE ROUTE R3 (2026-12-16): these rows are dormant in production; tested switched on
pytestmark = pytest.mark.usefixtures("landing_growth_live")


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


def _engine(cap, full_history, eseed=3, lake=None):
    e = NeurogenesisSelfImprove(
        refit_every=1,
        buffer_cap=cap,
        device="cpu",
        seed=eseed,
        eps_tol=0.05,
        full_history=full_history,
    )
    if lake is not None:
        e.transition_sink = lake.sink
        e.archive_reader = lake.pairs
    return e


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


#: 2027-01-02: seed 3 -> 5 when T4's sign draw was removed. These fixtures ran on the signed
#: readout; on the unsigned one the answer ladder refuses seed 3's second refit, so it reached
#: nothing below.
#: On linux 16 of the seeds 1..20 have that refit adopted.
SEED = 5


def _adopted(e):
    """How many refits put a new model in service (a refused one leaves only a record)."""
    return sum(r["cause"] is None for r in e.refit_records)


def _two_phase(cap, full_history, seed=SEED, eseed=SEED, n1=50, n2=80):
    rng, lake = random.Random(seed), _Lake()
    e = _engine(cap, full_history, eseed, lake)
    prev = _teach(e, [0, 1], n1, rng, None)
    e.tick()
    before = (_acc(e, 0, rng), _acc(e, 1, rng))
    _teach(e, [2, 3], n2, rng, prev)
    e.tick()
    assert _adopted(e) == 2, "fixture: the second refit was refused, so nothing below is tested"
    return e, lake, before, (_acc(e, 0, rng), _acc(e, 1, rng))


def _window_train(e):
    tr, _ = marginal_holdout(e._buf_y, refit_holdout(len(e._buf_x)))
    return torch.tensor([e._buf_x[i] for i in tr]), [e._buf_y[i] for i in tr]


def _window_train_tensors(e):
    xt, yt = _window_train(e)
    return xt, torch.tensor(yt)


def _direct_reference(e, lake, drop=0):
    """The ridge objective over every evicted pair + the window's training rows, from rows."""
    m = e._model
    ev = lake.pairs(e._n_evicted)[drop:]
    xs = torch.tensor([unpack_percept(t) for t, _ in ev] + _window_train(e)[0].tolist())
    ys = [c for _, c in ev] + _window_train(e)[1]
    S = m._rates(xs, m.W, m.b).double()
    Y = torch.zeros(len(ys), int(m.beta.shape[1]), dtype=torch.float64)
    Y[torch.arange(len(ys)), torch.tensor(ys)] = 1.0
    gamma = m.c1 * torch.exp(-m.k * S.mean(dim=0)) + m.c0
    rows = torch.cat([S, torch.diag(torch.sqrt(gamma))])
    beta = torch.linalg.lstsq(rows, torch.cat([Y, torch.zeros(len(gamma), Y.shape[1])])).solution
    beta = beta.numpy()
    G = (S.T @ S).numpy() + np.diag(gamma.numpy())
    return beta, G, (S.T @ Y).numpy()


def _objective(beta, A, H):
    return np.array(
        [beta[:, c] @ A @ beta[:, c] - 2 * H[:, c] @ beta[:, c] for c in range(H.shape[1])]
    )


def _stats_beta(e):
    """The engine's own float64 statistics solve (archive + window), before the float32 cast."""
    m, a = e._model, e._arch
    xt, yt = _window_train(e)
    S = m._rates(xt, m.W, m.b).double().numpy()
    H = np.zeros((S.shape[1], int(m.beta.shape[1])))
    H[:, : a["H"].shape[1]] = a["H"]
    for c in set(yt):
        H[:, c] += S[np.array(yt) == c].sum(axis=0)
    mu = (a["u"] + S.sum(axis=0)) / (a["n"] + len(yt))
    gamma = m.c1 * np.exp(-m.k * mu) + m.c0
    return np.linalg.solve(a["G"] + S.T @ S + np.diag(gamma), H)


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
    assert float((e._model.beta.double() - torch.tensor(got)).abs().max()) < 1e-6
    # plant: one evicted pair missing from the archive -> the direct solve no longer matches
    ref_d, A_d, H_d = _direct_reference(e, lake, drop=1)
    assert not np.allclose(
        _objective(got, A_d, H_d), _objective(ref_d, A_d, H_d), rtol=1e-9, atol=0
    )


def test_r_immut_pre_existing_units_unchanged_and_stale_archive_is_reread():
    rng, lake = random.Random(SEED), _Lake()
    e = _engine(60, True, SEED, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    old = {u: e._unit_crc(e._model, i) for i, u in enumerate(e._unit_ids)}
    prev = _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    assert _adopted(e) == 2  # a refused refit changes nothing by itself
    for i, u in enumerate(e._unit_ids):
        if u in old:
            assert e._unit_crc(e._model, i) == old[u], u
    # spot check: a column recomputed from the lake equals the stored one (float order: rel 1e-12)
    m = e._model
    xs = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(e._n_evicted)])
    S = m._rates(xs, m.W, m.b).double().numpy()
    assert np.allclose(e._arch["G"][:, 0], (S.T @ S)[:, 0], rtol=1e-12, atol=0)
    # plant: write one existing W entry. The grower's own guard 2 already refuses the next refit
    # (growth closes, nothing is solved); the archive's own check is the second line, hit directly
    rereads = e.arch_rereads
    with torch.no_grad():
        e._model.W[0, 0] += 0.5
    e._full_history_solve(e._model, *_window_train_tensors(e))
    assert e.arch_stale == 1 and e.arch_rereads > rereads
    S2 = e._model._rates(xs, e._model.W, e._model.b).double().numpy()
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
    assert _adopted(e) > 1, "every later refit was refused: nothing could drop"
    assert max(drops) <= 0.1, (accs, drops)  # 0.1 = capacity allowance, not tolerated forgetting


def test_r_grow_mid_stream_growth_and_a_class_first_seen_after_evictions():
    rng, lake = random.Random(3), _Lake()
    e = _engine(30, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)  # 20 evicted before classes 2 and 3 exist
    e.tick()
    n0 = e._model.n_units
    _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    assert e._model.n_units > n0 and e.arch_rereads >= 1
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
    rng = random.Random(SEED)
    e = _engine(60, full_history, SEED, _Lake())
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
    r = _engine(60, True, SEED, lake)
    assert r.restore_growth_state(blob)
    for k in ("G", "H", "u"):
        assert r._arch[k].tobytes() == e._arch[k].tobytes()
    assert (r._arch["n"], r._arch["ids"], r._arch["crc"]) == (
        e._arch["n"],
        e._arch["ids"],
        e._arch["crc"],
    )
    assert r._n_evicted == e._n_evicted
    # a flag-off restore refuses a blob that carries an archive (the archive is never dropped)
    assert not _engine(60, False, SEED, lake).restore_growth_state(blob)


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
                out.append(dict(ev, event_id=f"r{seq}", seq=str(seq - 1)))  # a regression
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
    assert want and list(read(len(want))) == want
    assert list(read(3)) == want[:3]  # the first n pairs, in order
