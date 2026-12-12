"""Reds of grower-gram-bvls-DESIGN-1211.md r1 (section 7.1; A+B 2026-12-11): the grower's signed
refit solved in Gram form behind `gram_refit` (default off, byte-identical), gated by float64
cond(A) <= COND_CAP with fallback."""

import io
import pathlib
import platform
import random
import re
import sys
import zlib

import numpy as np
import pytest
import torch
from scipy.optimize import lsq_linear

from snn_data_lake.growth import ng_snn
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.growth.ng_snn import COND_CAP, _bounded_solve, project_to_signs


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


def _engine(gram=None):
    kw = {} if gram is None else {"gram_refit": gram}
    e = NeurogenesisSelfImprove(
        refit_every=1, buffer_cap=200, device="cpu", seed=3, eps_tol=0.05, **kw
    )
    e._signed = (
        True  # DATED 2026-12-12 (T4-ORACLE): the fixture is the signed refit (dormant by default)
    )
    rng, prev = random.Random(3), None
    for _ in range(120):
        k = rng.choice([0, 1, 2, 3])
        e.observe(_pattern(k, rng), k if prev is None else prev)
        prev = k
    e.tick()
    return e


@pytest.fixture(scope="module")
def refit_inputs():
    """The engine refit fixture's own solve inputs: S on the buffered rows, one-hot Y,
    `_solve_beta`'s gamma, signs."""
    e = _engine()
    m = e._model
    assert m.signs is not None and any(m.signs)
    x = torch.tensor(e._buf_x, dtype=torch.float32)
    S = m._rates(x, m.W, m.b)
    Y = torch.zeros(len(e._buf_y), int(m.beta.shape[1]))
    Y[torch.arange(len(e._buf_y)), torch.tensor(e._buf_y)] = 1.0
    gamma = m.c1 * torch.exp(-m.k * S.mean(dim=0)) + m.c0
    return S, Y, gamma, list(m.signs)


def _raw(S, Y, gamma, signs):
    """Today's path written out: BVLS per column on [S; sqrt(diag gamma)] b = [Y_c; 0], then the
    projection."""
    A = np.vstack([S.detach().double().numpy(), np.diag(np.sqrt(gamma.detach().double().numpy()))])
    lb = np.array([0.0 if v > 0 else -np.inf for v in signs])
    ub = np.array([0.0 if v < 0 else np.inf for v in signs])
    Yn, z = Y.detach().double().numpy(), np.zeros(int(S.shape[1]))
    cols = [
        lsq_linear(A, np.concatenate([Yn[:, c], z]), bounds=(lb, ub), method="bvls").x
        for c in range(Yn.shape[1])
    ]
    return project_to_signs(torch.tensor(np.stack(cols, axis=1), dtype=S.dtype), signs)


def _objective(b, S, Y, gamma):
    b, S, Y, g = (np.asarray(v, dtype=np.float64) for v in (b, S, Y, gamma))
    return float(((S @ b - Y) ** 2).sum() + (g[:, None] * b * b).sum())


def _bars(on, off, S, Y, gamma):
    """Section 3: |db| <= 1e-9 x max(1, max|b|); relative objective <= 1e-12; zero pattern equal
    where |b| > 1e-12."""
    on, off = on.double().numpy(), off.double().numpy()
    assert np.abs(on - off).max() <= 1e-9 * max(1.0, float(np.abs(off).max()))
    o_on, o_off = _objective(on, S, Y, gamma), _objective(off, S, Y, gamma)
    assert abs(o_on - o_off) <= 1e-12 * abs(o_off)
    big = (np.abs(on) > 1e-12) | (np.abs(off) > 1e-12)
    assert ((on[big] == 0) == (off[big] == 0)).all()


def _counts():
    return {"gram": 0, "fallback": 0}


def test_F0_flag_off_byte_identical_to_lsq_linear(refit_inputs):
    S, Y, gamma, signs = refit_inputs
    got = _bounded_solve(S, Y, gamma, signs)
    assert got.numpy().tobytes() == _raw(S, Y, gamma, signs).numpy().tobytes()


def test_E1_flag_on_equivalent_on_the_refit_fixture(refit_inputs):
    S, Y, gamma, signs = refit_inputs
    c = _counts()
    on = _bounded_solve(S, Y, gamma, signs, gram=True, counts=c)
    assert c == {"gram": 1, "fallback": 0}
    _bars(on, _bounded_solve(S, Y, gamma, signs), S, Y, gamma)


def _planted(target, seed=11, n=60, L=12, m=3, g=1e-4):
    """S with singular values chosen so cond(S'S + g I) == target (smin = 0):
    (smax^2 + g) / g = target."""
    rng = np.random.default_rng(seed)
    U, _ = np.linalg.qr(rng.standard_normal((n, L)))
    V, _ = np.linalg.qr(rng.standard_normal((L, L)))
    s = np.linspace(0.0, np.sqrt((target - 1.0) * g), L)
    S = torch.tensor(U @ np.diag(s) @ V.T, dtype=torch.float64)
    Y = torch.tensor(np.eye(m)[rng.integers(0, m, n)], dtype=torch.float64)
    gamma = torch.full((L,), g, dtype=torch.float64)
    signs = [1, -1, 0] * (L // 3)
    Sd = S.numpy()
    return S, Y, gamma, signs, float(np.linalg.cond(Sd.T @ Sd + np.diag(gamma.numpy())))


def test_C1_just_under_the_cap_takes_gram_and_holds_the_bars():
    S, Y, gamma, signs, cond = _planted(0.9 * COND_CAP)
    assert 0.5 * COND_CAP < cond <= COND_CAP
    c = _counts()
    on = _bounded_solve(S, Y, gamma, signs, gram=True, counts=c)
    assert c == {"gram": 1, "fallback": 0}
    _bars(on, _bounded_solve(S, Y, gamma, signs), S, Y, gamma)


def test_C2_just_above_the_cap_falls_back_byte_identical():
    S, Y, gamma, signs, cond = _planted(1.1 * COND_CAP)
    assert COND_CAP < cond < 2 * COND_CAP
    c = _counts()
    on = _bounded_solve(S, Y, gamma, signs, gram=True, counts=c)
    assert c == {"gram": 0, "fallback": 1}
    assert on.numpy().tobytes() == _bounded_solve(S, Y, gamma, signs).numpy().tobytes()


def test_C3_gate_cond_is_float64(refit_inputs, monkeypatch):
    S, Y, gamma, signs = refit_inputs
    assert S.dtype == torch.float32  # rates are float32 here: the gate must still read float64
    seen, real = [], np.linalg.cond

    def spy(a, *k, **kw):
        seen.append(a.dtype)
        return real(a, *k, **kw)

    monkeypatch.setattr(np.linalg, "cond", spy)
    _bounded_solve(S, Y, gamma, signs, gram=True, counts=_counts())
    assert seen == [np.float64]


def test_C4_cholesky_failure_falls_back(refit_inputs, monkeypatch):
    S, Y, gamma, signs = refit_inputs

    def boom(_):
        raise np.linalg.LinAlgError("planted")

    monkeypatch.setattr(np.linalg, "cholesky", boom)
    c = _counts()
    on = _bounded_solve(S, Y, gamma, signs, gram=True, counts=c)
    assert c == {"gram": 0, "fallback": 1}
    assert on.numpy().tobytes() == _raw(S, Y, gamma, signs).numpy().tobytes()


def test_D1_engine_threads_the_flag():
    off = _engine()
    assert off.gram_refit is False and off._model.gram_refit is False
    assert off._model.gram_counts == {"gram": 0, "fallback": 0}
    on = _engine(gram=True)
    assert on._model.gram_refit is True
    assert sum(on._model.gram_counts.values()) >= 1


def test_gate_constant_is_inside_the_bar():
    """The cap stays inside the 1e-9 bar: eps x COND_CAP <= 1e-9 (A+B's 4.5e6 bound)."""
    assert np.finfo(np.float64).eps * COND_CAP <= 1e-9
    assert ng_snn.COND_CAP == 1e6


#: crc32 of the flag-off refit fixture's growth_state_bytes BEFORE the Gram build, keyed by platform
#: (port-golden rule: float bytes are platform-keyed; an unpinned platform skips, disclosed).
#: RE-PINNED 2026-12-12 (A+B option (a), condition 3): moved by T4 (a) e50b20b9f (`decide`: an
#: exact all-tie fired row answers the prior; ties from T4 10bd17fc0 signs). Only acc.npy and
#: traj_acc.npy differ (1.0 -> 0.97435898): one held-out row the column-0 tie had answered
#: correctly now answers the prior. Every other blob member is byte-equal; the gram flag stays OFF.
#: EQUIVALENCE (A, 2026-12-12): the S1 fixture is the direct (flag-off) path; on the same data the
#: direct path and the Gram path (gram_counts gram 1, fallback 0) both read acc 0.97435898 with 1
#: abstention (decide_tied 1) of 39 held-out rows, and both read 1.0 with 0 at 968a849e5: the move
#: is decide's, not the Gram side's. Old values, NOT carried over: linux 2774131907 (611850094 /
#: 853dae324), win32 2588457307 (d61846e5a / 395550a31). linux/x86_64 below is PR 23's cloud
#: measurement; win32/AMD64 measured on Luan's machine 2026-12-11 22:00 CST at 2fb8df4a1
#: (.venv-lake, CPython 3.14.6 free-threading, torch 2.11.0+cu128, native 918dabe93a8c).
PRE_BUILD_BLOB_CRC = {("linux", "x86_64"): 2278838076, ("win32", "AMD64"): 3099923108}


@pytest.mark.skipif(
    (sys.platform, platform.machine()) not in PRE_BUILD_BLOB_CRC,
    reason="no pre-build crc pinned for this platform (float bytes are platform-keyed)",
)
def test_S1_flag_off_state_bytes_equal_pre_build():
    pin = PRE_BUILD_BLOB_CRC[(sys.platform, platform.machine())]
    assert zlib.crc32(_engine().growth_state_bytes()) == pin


def test_S2_gram_state_is_not_persisted():
    """gram_refit and gram_counts are NOT in the growth blob: a restart starts the counters at
    zero and the flag comes from the constructor."""
    with np.load(io.BytesIO(_engine(gram=True).growth_state_bytes()), allow_pickle=False) as z:
        assert not [k for k in z.files if "gram" in k]


#: Names the full-history row (a31304583) adds and this landing tree must NOT carry: only its pure
#: helper bounded_solve_gram was ported (A+B, 12-11). Measured absent from src at 395550a31.
_FULL_HISTORY_ONLY = re.compile(
    r"\b(full_history|archive_reader|_full_history_solve|backfill_archive|evicted_reader"
    r"|_archive_evicted|_n_evicted|arch_rereads|arch_stale|arch_crc|_arch_dirty)\b"
)


def test_L1_no_full_history_only_name_in_src():
    src = pathlib.Path(__file__).resolve().parents[1] / "src"
    hits = [
        f"{f.relative_to(src)}:{m.group(0)}"
        for f in sorted(src.rglob("*.py"))
        for m in _FULL_HISTORY_ONLY.finditer(f.read_text(encoding="utf-8"))
    ]
    assert hits == []


def test_L1_red_the_check_fires_on_the_full_history_row():
    """Positive control: a31304583's own engine lines are caught."""
    planted = "        self.full_history = bool(full_history)\n        self.archive_reader = None\n"
    assert _FULL_HISTORY_ONLY.search(planted)
