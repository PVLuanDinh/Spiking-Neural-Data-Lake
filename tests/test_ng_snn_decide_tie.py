"""`NGSNN.decide` under T4 Dale signs: a fired row whose scores ALL tie answers the prior.

Landing red (win32 battery at PR 23 d7cc09bcb, tests/test_real_percept_stream.py; cloud trace
2026-12-12): a lone unit drawn inhibitory (-1, placement draw, one-grower T4 10bd17fc0) gets an
all-zero readout row -- the bounded solve cannot fit a one-hot target with weights <= 0 -- so the
unit FIRES, the row is not silent, every score ties at 0 and the bare argmax answers column 0 by
tensor layout: the 2026-09-07 scoring-path defect reached through the sign draw. Reviewers A+B
ruled option (a) on 2026-12-12 with conditions (relayed by the coordinator):

  1. EXACT ties only (every score equal, no epsilon): a planted all-zero row answers the prior;
     a 1-ulp near tie still answers by argmax; a mutant that restores argmax column 0 fails.
  2. Tied rows are abstentions (in every denominator), counted apart as `last_tied_` so a reader
     can label them "DEAD (readout-dead: I-signed lone unit)", distinct from no-spike DEAD.
"""

import inspect
import textwrap

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth import ng_snn as NG  # noqa: E402
from snn_data_lake.growth.ng_snn import NGSNN  # noqa: E402


def _fitted(seed=0, n=40, d=6):
    g = torch.Generator(device="cpu").manual_seed(seed)
    X = torch.rand(n, d, generator=g)
    y = torch.tensor([1 + (i % 3) for i in range(n)])  # class 0 is a column, never a target
    m = NGSNN(l_max=4, eps_tol=0.0, T=15, device="cpu", seed=seed)
    m.fit(X, y)
    return m, X, y


def _firing(m, X):
    S = m._rates(X.float(), m.W, m.b)
    S = S[S.abs().sum(dim=1) > 0]
    assert S.shape[0] >= 3, "the red is vacuous unless rows fire"
    return S


def test_a_planted_all_zero_readout_on_a_firing_row_answers_the_prior():
    m, X, _y = _fitted()
    S = _firing(m, X)
    beta0 = torch.zeros_like(m.beta)  # the lone I-signed unit's row after the bounded solve
    assert (S @ beta0).argmax(dim=1).tolist() == [0] * S.shape[0], "the defect must be live"
    assert m.prior_class_ != 0
    got = m.decide(S, beta0)
    assert got.tolist() == [m.prior_class_] * S.shape[0]
    assert m.last_abstentions_ == S.shape[0] and m.last_tied_ == S.shape[0]
    assert m.last_unanswerable_ == 0


def test_a_negative_zero_tie_is_still_a_tie():
    """-0.0 == 0.0 exactly: a projected row (clamp gives -0.0) ties like a zero row."""
    m, X, _y = _fitted()
    S = _firing(m, X)
    beta = torch.zeros_like(m.beta)
    beta[:, 1] = -0.0
    assert m.decide(S, beta).tolist() == [m.prior_class_] * S.shape[0]


def test_a_one_ulp_near_tie_still_answers_by_argmax():
    m, X, _y = _fitted()
    S = _firing(m, X)[:1]
    beta = torch.zeros_like(m.beta)
    beta[:, 0] = 1.0
    beta[:, 3] = torch.nextafter(torch.tensor(1.0), torch.tensor(2.0))  # one ulp above column 0
    sc = S @ beta
    assert not bool((sc == sc[:, :1]).all()), "the near tie must not be an exact tie"
    assert m.decide(S, beta).tolist() == (S @ beta).argmax(dim=1).tolist() == [3]
    assert m.last_abstentions_ == 0 and m.last_tied_ == 0


def test_mixed_rows_move_only_the_tied_and_the_silent_ones():
    m, X, _y = _fitted()
    S = _firing(m, X)[:3]
    S_mix = torch.cat([S, torch.zeros(2, m.n_units)], dim=0)
    beta = m.beta.clone()
    out = m.decide(S_mix, beta)
    assert torch.equal(out[:3], (S @ beta).argmax(dim=1))
    assert out[3:].tolist() == [m.prior_class_] * 2
    assert (m.last_abstentions_, m.last_tied_) == (2, 0)


def test_with_no_prior_a_tied_row_is_unanswerable_not_an_abstention():
    m, X, _y = _fitted()
    S = _firing(m, X)
    m.prior_class_ = None
    m.decide(S, torch.zeros_like(m.beta))
    assert (m.last_abstentions_, m.last_unanswerable_) == (0, S.shape[0])


def test_a_mutant_that_restores_argmax_column_0_fails_the_red():
    """The tie branch is load-bearing: with it switched off the planted red answers column 0."""
    src = textwrap.dedent(inspect.getsource(NGSNN.decide))
    line = "tied = ~silent & (scores == scores[:, :1]).all(dim=1)"
    assert src.count(line) == 1, "the mutant must reach the one tie test"
    ns = dict(vars(NG))
    exec(src.replace(line, "tied = silent & False"), ns)
    m, X, _y = _fitted()
    S = _firing(m, X)
    got = ns["decide"](m, S, torch.zeros_like(m.beta))
    assert got.tolist() == [0] * S.shape[0] != [m.prior_class_] * S.shape[0]


def test_the_engine_reports_the_tied_count_per_refit():
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    eng = NeurogenesisSelfImprove(seed=0, device="cpu")
    m, X, _y = _fitted()
    m.decide(_firing(m, X), torch.zeros_like(m.beta))
    eng._record_decide(m, 7)
    st = eng.state()
    assert st["decide_tied"] == m.last_tied_ and st["decide_abstentions"] == m.last_abstentions_
