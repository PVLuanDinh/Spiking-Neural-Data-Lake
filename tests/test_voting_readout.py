"""D8 (D-352): k voting readout cells per class on the engine's readout (NGSNN.beta / decide /
OnlineReadout.learn). PREREG lanes/tickets/DESIGN-ROWS-1106/D8/PREREG.md (+ A1-A5), section 6 tests.

T1 k=1 is bit-identical to the int3 incumbent (pinned fingerprints of L1c's chain, taken on 2f5a9c22's
code before D8). T5 head-local learning. T6 k* derived (P1). T7 the growth record carries vote_k; an old
blob restores as k=1. T8 the ported capabilities. T9 determinism. T10 prune keeps heads valid. T11 one
`decide`, one `learn`. T2/T3/T4/T12 live beside the harness (lanes/tickets/DESIGN-ROWS-1106/D8)."""

import hashlib
import io
import pathlib

import pytest

torch = pytest.importorskip("torch")
np = pytest.importorskip("numpy")

from snn_data_lake.growth import ng_snn as ng  # noqa: E402
from snn_data_lake.growth.ng_snn import NGSNN, _make_task  # noqa: E402
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove  # noqa: E402
from snn_data_lake.readout import online_readout as orr  # noqa: E402
from snn_data_lake.readout.online_readout import ClosingGate, OnlineReadout  # noqa: E402

SRC = pathlib.Path(ng.__file__).resolve().parents[1]

# T1 pins: the int3 incumbent (2f5a9c22 code, D10-stacked HEAD d2d2ae16, src untouched by D8), measured
# 2026-11-07 00:13 CST (log mtime) by D8/draft/d8_pin_incumbent.py (log D8/pin_incumbent.log, replayed byte-identical):
# sha256[:16] over W, b, beta, batch_beta (float32 LE), the refit trajectory and the live counters, after
# L1c's `_run` chain (n=600, refit_every=1, cpu, 1 thread). Incumbent final L: 5 / 13 / 2 / 7.
PINS = {
    (0, "closed"): "13bdb56a050255e7",
    (0, "open"): "1e98fa1cbfb2855f",
    (1, "closed"): "f73ddda9bf7c24b2",
    (1, "open"): "b0c47d25e1f66172",
}


def _digest(eng):
    h = hashlib.sha256()
    for t in (eng._model.W, eng._model.b, eng._model.beta, eng._batch_beta):
        h.update(t.detach().cpu().contiguous().numpy().astype("<f4").tobytes())
    h.update(repr([(t, u, round(float(a), 12)) for t, u, a in eng.trajectory]).encode())
    h.update(repr((eng.live_n, eng.live_correct, eng.live_persist)).encode())
    return h.hexdigest()[:16]


# ---- T1 ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("seed", [0, 1])
def test_T1_k1_is_bit_identical_to_the_incumbent(seed, monkeypatch):
    torch.set_num_threads(1)
    monkeypatch.setattr(NGSNN, "_select_vote_k", lambda self, *a, **k: 1)
    closed = orr._run(seed, OnlineReadout("delta"), ClosingGate(3))
    open_ = orr._run(seed, OnlineReadout("delta"))
    assert closed._model.vote_k == 1 and open_._model.vote_k == 1
    assert _digest(closed) == PINS[(seed, "closed")]
    assert _digest(open_) == PINS[(seed, "open")]


# ---- helpers ----------------------------------------------------------------------------------
def _redundant_rates(seed, n, m=4, noisy=0.35):
    """L=8: even units (head 0 at k=2) carry a clean class code, odd units a noisy copy."""
    g = torch.Generator().manual_seed(seed)
    y = torch.randint(0, m, (n,), generator=g)
    code = torch.nn.functional.one_hot(y, m).float() * 0.8 + 0.1
    S = torch.zeros(n, 2 * m)
    S[:, 0::2] = (code + 0.02 * torch.randn(n, m, generator=g)).clamp(0, 1)
    S[:, 1::2] = (code + noisy * torch.randn(n, m, generator=g)).clamp(0, 1)
    return S, y


def _solver(y, m):
    model = NGSNN(device="cpu", seed=0)
    yl = y.tolist()
    model.prior_class_ = max(set(yl), key=yl.count)
    model.m = m
    return model


def _vote_model(L=8, m=4, k=2, seed=0):
    S, y = _redundant_rates(seed, 120, m)
    S = S[:, :L]
    model = _solver(y, m)
    model.vote_k = k
    model.beta = model._solve_heads(S, torch.nn.functional.one_hot(y, m).float(), k)
    return model, S, y


# ---- T5 ---------------------------------------------------------------------------------------
def _shared_error_learn(model, s, cat, mu=1.0):
    """PLANTED shared-error rule (the red): one aggregate soft-vote error broadcast to every head."""
    beta = model.beta
    head = NGSNN.heads(int(beta.shape[0]), model.vote_k)
    p = model.scores(s.unsqueeze(0))[0]
    p = p / p.sum()
    p[cat] -= 1.0
    for h in range(model.vote_k):
        idx = torch.nonzero(head == h).flatten()
        sh = s[idx]
        beta[idx] += -(mu / (float(sh @ sh) + 1.0)) * torch.outer(sh, p)


def test_T5_learn_is_head_local():
    torch.set_num_threads(1)
    a, S, y = _vote_model()
    b, _, _ = _vote_model()
    head = NGSNN.heads(8, 2)
    u0, u1 = head == 0, head == 1
    b.beta[u1] = b.beta[u1] * 3.0 + 0.5  # the OTHER head's weights differ
    s = S[0].clone()
    before_a, before_b = a.beta.clone(), b.beta.clone()
    OnlineReadout("delta").learn(a, s, 1)
    OnlineReadout("delta").learn(b, s, 1)
    da, db = a.beta - before_a, b.beta - before_b
    assert float(da[u0].abs().sum()) > 0.0
    assert torch.equal(da[u0], db[u0])  # head 0's update does not read head 1's weights
    # a silent head does not move
    c, _, _ = _vote_model()
    s2 = s.clone()
    s2[u1] = 0.0
    before_c = c.beta.clone()
    OnlineReadout("delta").learn(c, s2, 1)
    assert torch.equal(c.beta[u1], before_c[u1])


def test_T5_red_a_shared_error_rule_is_not_head_local():
    a, S, y = _vote_model()
    b, _, _ = _vote_model()
    head = NGSNN.heads(8, 2)
    u0, u1 = head == 0, head == 1
    b.beta[u1] = b.beta[u1] * 3.0 + 0.5
    s = S[0].clone()
    before_a, before_b = a.beta.clone(), b.beta.clone()
    _shared_error_learn(a, s, 1)
    _shared_error_learn(b, s, 1)
    assert not torch.equal((a.beta - before_a)[u0], (b.beta - before_b)[u0])


# ---- T6 ---------------------------------------------------------------------------------------
def test_T6_fewer_than_four_units_gives_k1():
    S, y = _redundant_rates(0, 200)
    S = S[:, :3]
    model = _solver(y, 4)
    Y = torch.nn.functional.one_hot(y, 4).float()
    assert model._select_vote_k(S[:150], Y[:150], S[150:], y[150:]) == 1


def test_T6_redundant_planted_rates_select_k_above_one_and_the_trace_is_consistent():
    torch.set_num_threads(1)
    S, y = _redundant_rates(1, 400)
    model = _solver(y, 4)
    Y = torch.nn.functional.one_hot(y, 4).float()
    k = model._select_vote_k(S[:300], Y[:300], S[300:], y[300:])
    assert k > 1
    trace = model.vote_k_trace_
    assert sorted(trace) == [2, 3, 4]  # every candidate 2..floor(L/2) was scored
    adopted = [kk for kk, r in trace.items() if r["adopt"]]
    assert k == max(adopted, key=lambda kk: (trace[kk]["G"], -kk))


def test_T6_fit_derives_k_out_of_sample_on_both_split_paths():
    torch.set_num_threads(1)
    Xtr, ytr, _, _ = _make_task("cpu", seed=0)
    for l_max in (None, 12):
        m = NGSNN(device="cpu", seed=0, l_max=l_max).fit(Xtr, ytr)
        assert isinstance(m.vote_k, int) and m.vote_k >= 1
        assert m.vote_k == 1 or m.n_units >= 2 * m.vote_k
        assert hasattr(m, "vote_k_trace_")


# ---- T7 ---------------------------------------------------------------------------------------
def _engine_with(model):
    eng = NeurogenesisSelfImprove(seed=0, device="cpu")
    eng._model = model
    eng._batch_beta = model.beta.detach().clone()
    eng._n_units = model.n_units
    eng._acc = 0.5
    return eng


def _fitted_vote_model(k=2):
    Xtr, ytr, Xte, _ = _make_task("cpu", seed=0)
    model = NGSNN(device="cpu", seed=0, l_max=8).fit(Xtr, ytr)
    S = model._rates(Xtr, model.W, model.b)
    model.vote_k = k
    model.beta = model._solve_heads(S, torch.nn.functional.one_hot(ytr, model.m).float(), k)
    return model, Xte


def test_T7_record_round_trip_carries_vote_k_and_an_old_blob_restores_as_k1():
    torch.set_num_threads(1)
    model, Xte = _fitted_vote_model(2)
    eng = _engine_with(model)
    blob = eng.growth_state_bytes()
    fresh = NeurogenesisSelfImprove(seed=0, device="cpu")
    assert fresh.restore_growth_state(blob)
    assert fresh._model.vote_k == 2
    assert torch.equal(fresh._model.predict(Xte), model.predict(Xte))
    assert torch.equal(fresh._batch_beta, eng._batch_beta)  # the instrument survives (T8)
    # an old blob: no vote_k member -> k = 1, identical to an explicit k=1 model
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        old = {key: z[key] for key in z.files if key != "vote_k"}
    buf = io.BytesIO()
    np.savez(buf, **old)
    legacy = NeurogenesisSelfImprove(seed=0, device="cpu")
    assert legacy.restore_growth_state(buf.getvalue())
    assert legacy._model.vote_k == 1
    ref = NGSNN(device="cpu", seed=0)
    ref.W, ref.b, ref.beta = legacy._model.W, legacy._model.b, legacy._model.beta
    ref.prior_class_, ref.m = legacy._model.prior_class_, legacy._model.m
    S = ref._rates(Xte, ref.W, ref.b)
    assert torch.equal(legacy._model.decide(S), ref.decide(S))


def test_T7_an_invalid_vote_k_is_refused():
    model, _ = _fitted_vote_model(2)
    blob = _engine_with(model).growth_state_bytes()
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        d = {key: z[key] for key in z.files}
    d["vote_k"] = np.array(5)  # 8 units cannot hold 5 heads of >= 2
    buf = io.BytesIO()
    np.savez(buf, **d)
    assert not NeurogenesisSelfImprove(seed=0, device="cpu").restore_growth_state(buf.getvalue())


# ---- T8 ---------------------------------------------------------------------------------------
def test_T8_abstain_to_prior_under_voting():
    model, S, y = _vote_model()
    S0 = torch.zeros(3, 8)
    pred = model.decide(S0)
    assert pred.tolist() == [model.prior_class_] * 3 and model.last_abstentions_ == 3


def test_T8_widen_preserves_old_logits_per_head():
    model, S, y = _vote_model()
    head = NGSNN.heads(8, 2)
    s = S[0]
    old = [s[head == h] @ model.beta[head == h] for h in range(2)]
    OnlineReadout("delta", mu=0.0).widen(model, 6)
    new = [s[head == h] @ model.beta[head == h] for h in range(2)]
    for o, n in zip(old, new):
        assert torch.allclose(n[:4], o, atol=1e-6) and bool((n[4:] == 0).all())


def test_T8_mu0_is_a_bit_identical_neuter_and_sign_flip_moves_the_other_way():
    model, S, y = _vote_model()
    before = model.beta.clone()
    OnlineReadout("delta", mu=0.0).learn(model, S[0], 2)
    assert torch.equal(model.beta, before)
    head = NGSNN.heads(8, 2)
    up, _, _ = _vote_model()
    dn, _, _ = _vote_model()
    OnlineReadout("delta").learn(up, S[0], 2)
    OnlineReadout("delta", sign=-1.0).learn(dn, S[0], 2)
    for h in range(2):
        idx = head == h
        base = (S[0][idx] @ before[idx])[2]
        assert (S[0][idx] @ up.beta[idx])[2] > base
        assert (S[0][idx] @ dn.beta[idx])[2] < base


# ---- T9 ---------------------------------------------------------------------------------------
def test_T9_deterministic_and_thread_invariant_decisions():
    out = []
    for threads in (1, 1, 2):
        torch.set_num_threads(threads)
        model, S, y = _vote_model()
        for i in range(20):
            OnlineReadout("delta").learn(model, S[i], int(y[i]))
        out.append((model.beta.clone(), model.decide(S)))
    torch.set_num_threads(1)
    assert torch.equal(out[0][0], out[1][0]) and torch.equal(out[0][1], out[1][1])
    assert torch.equal(out[0][1], out[2][1])


# ---- T10 --------------------------------------------------------------------------------------
def test_T10_prune_keeps_heads_valid_and_synapses_equal():
    torch.set_num_threads(1)
    Xtr, ytr, Xte, _ = _make_task("cpu", seed=0)
    model = NGSNN(device="cpu", seed=0, l_max=10).fit(Xtr, ytr)
    S = model._rates(Xtr, model.W, model.b)
    model.vote_k = 2
    model.beta = model._solve_heads(S, torch.nn.functional.one_hot(ytr, model.m).float(), 2)
    model.prune_unearned(Xtr, ytr, tol=1.0)  # a permissive tol forces drops
    L = model.n_units
    assert model.beta.shape[0] == L
    assert model.vote_k == 1 or L >= 2 * model.vote_k
    head = NGSNN.heads(L, model.vote_k)
    assert int(head.max()) < model.vote_k and int(head.min()) >= -1
    unused = head < 0
    assert bool((model.beta[unused] == 0).all())  # remainder units carry no synapses
    model.predict(Xte)  # no stale / out-of-range head index
    S2 = model._rates(Xte, model.W, model.b)
    OnlineReadout("delta").learn(model, S2[0], 1)


# ---- T11 --------------------------------------------------------------------------------------
def test_T11_one_decide_and_one_learn_survive():
    ngs = (SRC / "growth" / "ng_snn.py").read_text(encoding="utf-8")
    olr = (SRC / "readout" / "online_readout.py").read_text(encoding="utf-8")
    assert ngs.count("def decide(") == 1
    assert olr.count("def learn(") == 1
