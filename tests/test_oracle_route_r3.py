"""ORACLE ROUTE R3 (A+B 2026-12-16; ORACLE-ROUTE-R3-1216.md): production's percept engine runs
main 697c0961b's path -- refit seed = engine seed, main's float32 topk admit order, no T5
candidate -- and the landing rows stay reachable, switched on, through `landing_growth_live`."""

import pytest
import torch

from snn_data_lake.growth import candidate_lifecycle as LC
from snn_data_lake.growth import grower as GR
from snn_data_lake.growth import neurogenesis_engine as NE
from snn_data_lake.growth import ng_snn
from snn_data_lake.growth.growth_loop import Ledger
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)

SEED = 9000


def _engine(ledger=None):
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    eng.unit_ledger = ledger
    return eng


def _fits(monkeypatch):
    """Every NGSNN the engine builds: (seed, admit_order)."""
    seen = []
    real = ng_snn.NGSNN.__init__

    def spy(self, *a, **k):
        real(self, *a, **k)
        seen.append((k.get("seed"), self.admit_order))

    monkeypatch.setattr(ng_snn.NGSNN, "__init__", spy)
    return seen


def test_production_defaults_are_main_parity_with_t5_off():
    assert NE.PERCEPT_MAIN_PARITY is True and NE.T5_COMMIT_LIVE is False
    eng = _engine()
    assert eng._main_parity is True and eng._t5_live is False


def test_under_parity_every_refit_seeds_with_the_engine_seed_and_admits_in_legacy_order(
    monkeypatch,
):
    seen = _fits(monkeypatch)
    SyntheticPerceptStream(seed=SEED).drive(_engine(), 300)
    assert seen, "no refit ran"
    assert set(seen) == {(SEED, "legacy")}


@pytest.mark.usefixtures("landing_growth_live")
def test_the_landing_row_switched_on_seeds_by_refit_seed_and_admits_lexicographically(
    monkeypatch,
):
    seen = _fits(monkeypatch)
    SyntheticPerceptStream(seed=SEED).drive(_engine(), 300)
    assert seen and {o for _, o in seen} == {"lex"}
    assert SEED not in {s for s, _ in seen}


def test_an_unknown_admit_order_is_refused():
    with pytest.raises(ValueError):
        ng_snn.NGSNN(device="cpu", admit_order="topk")


class _Pool:
    def __init__(self, score, passes):
        self.score = torch.tensor(score, dtype=torch.float32)
        self.passes = torch.tensor(passes)
        self.zero = torch.zeros(len(score), dtype=torch.bool)


def test_legacy_select_block_is_mains_1e12_bonus_rank_and_lex_is_not():
    """Discriminating (lens A 3a): a FAILING candidate scored 2e12 outranks every passing one under
    main's float32 `score + passes * 1e12` rank (1e12 + 0.9 < 2e12), so legacy takes it first; lex
    ranks every passing candidate ahead of every failing one and never reaches it."""
    pool = _Pool([0.9, 2e12, 0.5, 0.3], [True, False, True, True])
    assert LC.select_block(pool, 2, 10, 1, legacy=True)[0] == 1
    assert LC.select_block(pool, 2, 10, 1) == [0, 2]


@pytest.mark.parametrize("live", [False, True])
def test_ngsnn_fit_passes_legacy_to_both_lifecycle_calls_exactly_under_parity(monkeypatch, live):
    """Lens A 3b: the wiring inside NGSNN.fit (a mutant dropping `**legacy` fails here)."""
    if live:
        monkeypatch.setattr(NE, "PERCEPT_MAIN_PARITY", False)
    calls = []
    for name in ("draw_and_score", "select_block"):
        real = getattr(LC, name)

        def spy(*a, _real=real, _name=name, **k):
            calls.append((_name, k.get("legacy", False)))
            return _real(*a, **k)

        monkeypatch.setattr(LC, name, spy)
    SyntheticPerceptStream(seed=SEED).drive(_engine(), 200)
    assert {n for n, _ in calls} == {"draw_and_score", "select_block"}
    assert {lg for _, lg in calls} == {not live}


def test_under_t5_off_nothing_is_pending_the_commit_judges_nothing_and_the_prune_is_pre_t5(
    tmp_path, monkeypatch
):
    seen = []
    real = LC.heldout_prune

    def spy(S, Y, y, solve, tol=0.0, eligible=None, **kw):
        seen.append(eligible)
        return real(S, Y, y, solve, tol, eligible=eligible, **kw)

    monkeypatch.setattr(LC, "heldout_prune", spy)
    led = Ledger(str(tmp_path / "ledger.bin"), None)
    eng = _engine(led)
    commits = []
    real_commit = GR.commit_percept
    monkeypatch.setattr(GR, "commit_percept", lambda e: commits.append(real_commit(e)))
    SyntheticPerceptStream(seed=SEED).drive(eng, 600)
    assert eng._unit_ids, "the positive control admitted no unit"
    assert eng._pending == {}
    assert all(c is None for c in commits)
    assert seen and all(e is None for e in seen), "a refit prune ran with a protected set"


def test_a_landing_era_blob_with_pending_candidates_restores_none_under_t5_off(
    tmp_path, monkeypatch
):
    """Lens A 3c: the blob is written with the T5 row ON (pending non-empty); restored under
    production flags, no candidate is pending."""
    led = Ledger(str(tmp_path / "ledger.bin"), None)
    with monkeypatch.context() as m:
        m.setattr(NE, "PERCEPT_MAIN_PARITY", False)
        m.setattr(NE, "T5_COMMIT_LIVE", True)
        eng = _engine(led)
        stream = SyntheticPerceptStream(seed=SEED)
        for _ in range(400):
            eng.observe(*stream.next())
            eng.tick()
            if eng._pending:
                break
        assert eng._pending, "the positive control drew no candidate"
        blob = eng.growth_state_bytes()
    dst = _engine(led)
    assert dst._t5_live is False
    assert dst.restore_growth_state(blob)
    assert dst._pending == {}


@pytest.mark.xfail(
    strict=True,
    reason="R3 DEBT (ORACLE-ROUTE-R3-1216.md): under parity every refit re-draws one candidate "
    "stream (refit seed = engine seed), the redraw c2418a746/a271c38f4 closed; returns with the "
    "refit_seed row and its own block",
)
def test_debt_distinct_refits_draw_distinct_candidate_streams(monkeypatch):
    seen = _fits(monkeypatch)
    SyntheticPerceptStream(seed=SEED).drive(_engine(), 300)
    assert len(seen) >= 2, "the control needs two refits"
    assert len({s for s, _ in seen}) == len(seen)
