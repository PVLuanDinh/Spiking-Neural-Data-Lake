"""Decision 2 of docs/handoff/FULL-HISTORY-REFIT-BUILD-1211.md ("no archived answer may change"),
as built 2026-12-15 (reviewers A code-as-built + B never-forget; owner's standing rule of Dec 11).

INVARIANT: for every archived pair, the `decide` answer of the refit's FINAL model (W/b after the
prune, beta after the full-history solve, same signs) equals the answer of the model in service
before the refit. It is checked before admission("post") and before any durable write; a refit that
cannot meet it adopts nothing (rung c, cause "answer_flip").

The "before" answers are read after the T5 commit (`commit_percept`), i.e. from the model in
service when the refit itself starts; the commit's own change is measured apart."""

import hashlib
import random

import pytest
import torch
from test_full_history_refit import _engine, _Lake, _teach

from snn_data_lake.growth import grower as GR
from snn_data_lake.growth import neurogenesis_engine as NE_MOD
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove as NE
from snn_data_lake.growth.neurogenesis_engine import unpack_percept


@pytest.fixture(autouse=True)
def _t4_signed_on(monkeypatch):
    """As tests/test_full_history_refit.py: the subject is the SIGNED path; test-only switch."""
    monkeypatch.setattr(NE_MOD, "T4_SIGN_LIVE", True)


def _answers(m, lake, n):
    """`decide` over the first n archived pairs, without touching the model's counters."""
    X = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(n)], dtype=torch.float32)
    keep = (m.last_abstentions_, m.last_unanswerable_, m.last_tied_)
    S = m._rates(X, m.W, m.b)
    pred = m.decide(S).tolist()
    m.last_abstentions_, m.last_unanswerable_, m.last_tied_ = keep
    return pred


def _sweep_one(eseed, monkeypatch, chunks=5):
    """The R-MONO stream (stream seed 3) on engine seed `eseed`: answers over the archived pairs
    from the model in service at each refit's start, against the model after it. Returns
    (flipped pairs, refits compared, answer_flip refusals, pairs the T5 commit flipped)."""
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, eseed, lake)
    snap, commit_flips = {}, []
    real_commit = GR.commit_percept

    def commit(engine):
        mine = engine is e and engine._model is not None and engine._n_evicted
        pre = _answers(engine._model, lake, engine._n_evicted) if mine else None
        out = real_commit(engine)
        if mine:
            post = _answers(engine._model, lake, engine._n_evicted)
            commit_flips.append(sum(1 for a, b in zip(pre, post, strict=True) if a != b))
            snap["n"] = engine._n_evicted
            snap["model"] = engine._model
            snap["ans"] = _answers(engine._model, lake, engine._n_evicted)
        return out

    monkeypatch.setattr(GR, "commit_percept", commit)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    flips = compared = 0
    for _ in range(chunks):
        prev = _teach(e, [2, 3], 20, rng, prev)
        snap.clear()
        e.tick()
        if snap and e._model is not snap["model"]:
            after = _answers(e._model, lake, snap["n"])
            flips += sum(1 for a, b in zip(snap["ans"], after, strict=True) if a != b)
            compared += 1
    refused = sum(1 for r in e.refit_records if r["cause"] == "answer_flip")
    return flips, compared, refused, sum(commit_flips)


def test_r_no_archived_answer_changes_seed_sweep(monkeypatch):
    out = {s: _sweep_one(s, monkeypatch) for s in range(1, 21)}
    assert sum(o[1] for o in out.values()) >= 20, out  # the sweep reaches adopted refits
    assert {s: o[0] for s, o in out.items() if o[0]} == {}, out
    # the T5 commit's joint check (grower.commit_percept): 8 of 20 seeds flipped pairs before it
    assert {s: o[3] for s, o in out.items() if o[3]} == {}, out
    # growth cost, measured 2026-12-15: seeds 5, 8, 16 refuse at rung c (10 of 100 refits)
    assert {s: o[2] for s, o in out.items() if o[2]} == {5: 3, 8: 2, 16: 5}, out


def _first_flip(monkeypatch):
    for s in range(1, 21):
        f = _sweep_one(s, monkeypatch)[0]
        if f:
            return s, f
    return None


def test_planted_mutant_check_disabled_fails_the_sweep(monkeypatch):
    monkeypatch.setattr(NE, "_answer_flips", lambda self, *a, **k: False)
    assert _first_flip(monkeypatch) is not None


def test_planted_mutant_old_beta_judging_fails_the_sweep(monkeypatch):
    """The defect as found: the candidate judged under the OLD beta (prev's rows, new rows zero),
    not under the beta the full-history solve installs."""
    real = NE._answer_flips

    def old_beta(self, prev, cand, beta):
        keep = getattr(cand, "last_keep", None) or range(int(cand.W.shape[0]))
        nb = torch.zeros(len(keep), int(prev.beta.shape[1]), dtype=prev.beta.dtype)
        for r, i in enumerate(keep):
            if i < int(prev.beta.shape[0]):
                nb[r] = prev.beta[i]
        return real(self, prev, cand, nb)

    monkeypatch.setattr(NE, "_answer_flips", old_beta)
    assert _first_flip(monkeypatch) is not None


# ---- flag-off byte identity, pinned at 30725d8af BEFORE the ladder was built ---------------------
#: sha256(growth_state_bytes + repr(trajectory)) after 5 refits, full_history=False, cloud box
#: (python 3.14t, the precheck venv). Generated on the base commit before any source change.
FLAG_OFF_PINS = {
    (1, False): "9d0f045995373f24eeb601d9ebe9ece533f6b08942a96c41f3a7375a60e5c0db",
    (1, True): "d26208059b76680a13c3c464e8da014eb8b9e61eb4554e32ca448adcb1f63d3c",
    (2, False): "6d0b11ac9e271e3aaeaebd664eb697eb2d7798b9f5817c9154e5da862ba41617",
    (2, True): "67b570c640b7db491595c1a59aa6b349e08483f7d6d44db97d4cfa68e70af235",
    (3, False): "f02b36e829641bcc4fca09d42aabaf165149c75e1f552569a23c6185e881bfae",
    (3, True): "a728ed9bf6a6466c74532b05b9a52f774268e9713bd3dc28f89c42462b26f43c",
}


@pytest.mark.parametrize(("eseed", "signed"), sorted(FLAG_OFF_PINS))
def test_flag_off_growth_state_and_trajectory_are_byte_identical(eseed, signed, monkeypatch):
    monkeypatch.setattr(NE_MOD, "T4_SIGN_LIVE", signed)
    rng, lake = random.Random(eseed + 100), _Lake()
    e = _engine(60, False, eseed, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    for k in range(4):
        prev = _teach(e, [2, 3] if k < 3 else [0, 1, 2, 3], 20, rng, prev)
        e.tick()
    assert len(e.trajectory) == 5
    h = hashlib.sha256(e.growth_state_bytes())
    h.update(repr(e.trajectory).encode())
    assert h.hexdigest() == FLAG_OFF_PINS[(eseed, signed)]


# ---- rung c: even the no-prune candidate flips an archived answer: the refit adopts nothing ----
def _model_bytes(m):
    return b"".join(t.detach().cpu().numpy().tobytes() for t in (m.W, m.b, m.beta))


def test_rung_c_refuses_and_writes_nothing(tmp_path, monkeypatch):
    """Natural fixture (measured 2026-12-15): engine seed 16 on the R-MONO stream. Its first fit
    answers the 9 archived class-0 pairs wrong; every candidate of the second refit (rung a pruned,
    rung b every inherited row kept) answers some of them differently, so the refit is refused."""
    from snn_data_lake.growth.growth_loop import Ledger

    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 16, lake)
    e.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 20, rng, prev)
    calls, real_flips = [], NE._answer_flips

    def spy(self, p, cand, beta):
        out = real_flips(self, p, cand, beta)
        calls.append(out)
        return out

    monkeypatch.setattr(NE, "_answer_flips", spy)
    seen = {}
    real_once = NE._refit_once

    def once(self):  # the state the refit starts from (after tick's own sleep-mark row)
        seen.update(
            ids=list(self._unit_ids),
            rows=len(self.unit_ledger.rows()),
            cursor=self._batch_cursor(),
            model=_model_bytes(self._model),
            arch=None if self._arch is None else self._arch["G"].tobytes(),
            placement=list(self._placement),
            pending=dict(self._pending),
        )
        return real_once(self)

    monkeypatch.setattr(NE, "_refit_once", once)
    e.tick()
    assert calls == [True, True], calls  # rung a and rung b both flip: the premise of rung c
    rec = e.refit_records[-1]
    assert rec["cause"] == "answer_flip" and rec["replaced"] is False and rec["added"] == 0
    assert e.answer_rungs["c"] == 1
    assert e._unit_ids == seen["ids"] and e._placement == seen["placement"]
    assert e._pending == seen["pending"]
    assert len(e.unit_ledger.rows()) == seen["rows"]
    assert e._batch_cursor() == seen["cursor"]
    assert _model_bytes(e._model) == seen["model"]
    assert (None if e._arch is None else e._arch["G"].tobytes()) == seen["arch"]


def test_yield_inside_the_ladder_leaves_nothing_written(monkeypatch):
    """The ladder runs while the yield check is armed: an abort raised from its candidate prune
    rolls the refit back with the live model, ids and archive as they were."""
    from snn_data_lake.growth import ng_snn

    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 20, rng, prev)
    armed = {"on": False}
    e.abort_check = lambda: armed["on"]
    real_ladder = NE._answer_ladder

    def ladder(self, *a, **k):
        armed["on"] = True  # the E-STOP lands while the ladder judges
        return real_ladder(self, *a, **k)

    monkeypatch.setattr(NE, "_answer_ladder", ladder)
    before = (list(e._unit_ids), _model_bytes(e._model), e._arch["G"].tobytes(), e._batch_cursor())
    n_traj = len(e.trajectory)
    e.tick()
    assert e.refit_abandoned == 1
    after = (list(e._unit_ids), _model_bytes(e._model), e._arch["G"].tobytes(), e._batch_cursor())
    assert after == before and len(e.trajectory) == n_traj
    assert e._model.yield_check is None
    assert ng_snn.RefitAbandoned  # the abort type the refit caught
