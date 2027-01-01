"""Decision 2 of docs/handoff/FULL-HISTORY-REFIT-BUILD-1211.md ("no archived answer may change"),
as built 2026-12-15 (reviewers A code-as-built + B never-forget; owner's standing rule of Dec 11).

INVARIANT (narrowed by A+B 2026-12-15): for every archived pair that the model in service before
the refit answers CORRECTLY (answer == label), the answer of the refit's FINAL model (W/b after the
prune, beta after the full-history solve, same signs) is unchanged; a change to an abstention counts
as a change, and a wrong or abstaining answer may change. It is checked before admission("post")
and before any durable write; a refit that cannot meet it adopts nothing (rung c, "answer_flip").

The "before" answers are read after the T5 commit (`commit_percept`), i.e. from the model in
service when the refit itself starts; the commit's own change is measured apart."""

import hashlib
import random
import sys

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


#: the abstention marker of these tests: never a class (labels are beta columns, >= 0)
ABSTAIN = -1


def _labels(lake, n):
    return [c for _, c in lake.pairs(n)]


def _answers(m, lake, n):
    """`decide` over the first n archived pairs, without touching the model's counters; a row that
    carries no answer (silent, or every score tied: `decide` answers the prior) reads ABSTAIN."""
    X = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(n)], dtype=torch.float32)
    keep = (m.last_abstentions_, m.last_unanswerable_, m.last_tied_)
    S = m._rates(X, m.W, m.b)
    pred = m.decide(S)
    m.last_abstentions_, m.last_unanswerable_, m.last_tied_ = keep
    scores = S @ m.beta
    none = (S.abs().sum(dim=1) == 0) | (scores == scores[:, :1]).all(dim=1)
    return torch.where(none, torch.full_like(pred, ABSTAIN), pred).tolist()


def _moves(before, after, labels):
    """Decision 2 as narrowed (A+B 2026-12-15): `changed` counts pairs answered correctly before and
    any other way after (abstention included); the rest is logged, never refused."""
    out = {"changed": 0, "corrected": 0, "wrong_to_wrong": 0, "abstain_to_wrong": 0}
    for a, b, y in zip(before, after, labels, strict=True):
        if a == b:
            continue
        if a == y:
            out["changed"] += 1
        elif b == y:
            out["corrected"] += 1
        elif a == ABSTAIN:
            out["abstain_to_wrong"] += int(b != ABSTAIN)
        else:
            out["wrong_to_wrong"] += int(b != ABSTAIN)
    return out


def _sweep_one(eseed, monkeypatch, chunks=5):
    """The R-MONO stream (stream seed 3) on engine seed `eseed`: answers over the archived pairs
    from the model in service at each refit's start, against the model after it. Returns the summed
    `_moves` of the adopted refits (and, under `commit_changed`, of the T5 commits), the number of
    refits compared, the answer_flip refusals, and the answers after every tick (persistence)."""
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, eseed, lake)
    snap, commit_changed = {}, []
    real_commit = GR.commit_percept

    def commit(engine):
        mine = engine is e and engine._model is not None and engine._n_evicted
        pre = _answers(engine._model, lake, engine._n_evicted) if mine else None
        out = real_commit(engine)
        if mine:
            post = _answers(engine._model, lake, engine._n_evicted)
            labels = _labels(lake, engine._n_evicted)
            commit_changed.append(_moves(pre, post, labels)["changed"])
            snap["n"] = engine._n_evicted
            snap["model"] = engine._model
            snap["ans"] = post
        return out

    monkeypatch.setattr(GR, "commit_percept", commit)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    tot = {"changed": 0, "corrected": 0, "wrong_to_wrong": 0, "abstain_to_wrong": 0}
    compared, history = 0, []
    for _ in range(chunks):
        prev = _teach(e, [2, 3], 20, rng, prev)
        snap.clear()
        e.tick()
        if snap and e._model is not snap["model"]:
            after = _answers(e._model, lake, snap["n"])
            for k, v in _moves(snap["ans"], after, _labels(lake, snap["n"])).items():
                tot[k] += v
            compared += 1
        n = e._n_evicted
        history.append((_answers(e._model, lake, n), _labels(lake, n)))
    refused = sum(1 for r in e.refit_records if r["cause"] == "answer_flip")
    return {
        **tot,
        "compared": compared,
        "refused": refused,
        "commit_changed": sum(commit_changed),
        "history": history,
    }


_SWEEP = {}


def _sweep(monkeypatch):
    out = {s: _sweep_one(s, monkeypatch) for s in range(1, 21)}
    _SWEEP.clear()
    _SWEEP.update(out)
    return out


#: The sweep's counts are values of ONE platform, keyed by `trace_compare.platform_key()` (the
#: pin rule; an unknown key FAILS). Linux: measured 2026-12-15 on the narrowed rule (R-MONO
#: stream, engine seeds 1..20, 100 refits), rungs a/b/c: 61/34/5 (before the narrowing
#: 59/31/10: seeds 5: 3, 8: 2, 16: 5 refused); all 39 corrected were abstentions (seeds 2, 5,
#: 13, 16).
#: re-pinned 2026-12-15 win32 key 23899e6d3eb6 on fd7255c2a (refit_seed, oracle fix row step 3):
#: Luan's PC (c2_pins.txt, CPython 3.15.3t, torch 2.15.0+cu132), from the test's own printed
#: line "refused={} corrected=39 wrong_to_wrong=0 abstain_to_wrong=12 compared=100" (changed and
#: commit_changed 0: the only red was the refusals). CROSS-PLATFORM FINDING, not absorbed: no
#: refit is refused on win32 (linux refuses 5), and 12 abstentions move to a wrong answer there
#: (0 on linux); see test_rung_c_refuses_and_writes_nothing.
SWEEP_PINS = {
    # carried 2026-12-16 to the build key 9928c813e5e4 (ORACLE ROUTE R3): the sweep runs the
    # landing row (landing_growth_live), where the build key reads the 23899e6d3eb6 values (the
    # d1893bdd1 re-key capture on landing flags equalled them: flag-off shas and goldens).
    "win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2": {
        "REFUSED": {},
        "CORRECTED": 39,
        "WRONG_TO_WRONG": 0,
        "ABSTAIN_TO_WRONG": 12,
    },
    "linux|native:62bb43d42ca5|blas:scipy-openblas 0.3.34.237.2": {
        "REFUSED": {5: 3, 8: 2},
        "CORRECTED": 39,  # wrong or abstaining -> correct
        "WRONG_TO_WRONG": 0,
        "ABSTAIN_TO_WRONG": 0,
    },
    "win32|native:23899e6d3eb6|blas:scipy-openblas 0.3.34.237.2": {
        "REFUSED": {},
        "CORRECTED": 39,
        "WRONG_TO_WRONG": 0,
        "ABSTAIN_TO_WRONG": 12,
    },
}


def _sweep_pin(name):
    from trace_compare import keyed_pin

    return keyed_pin(SWEEP_PINS, name)


def _sweep_red(out):
    """The sweep's reds, by name; an empty list is green."""
    red = []
    if sum(o["compared"] for o in out.values()) < 20:
        red.append("the sweep reaches fewer than 20 adopted refits")
    if any(o["changed"] for o in out.values()):
        red.append("a correct archived answer changed at a refit")
    if any(o["commit_changed"] for o in out.values()):
        red.append("a correct archived answer changed at a T5 commit")
    if {s: o["refused"] for s, o in out.items() if o["refused"]} != _sweep_pin("REFUSED"):
        red.append("rung-c refusals differ from the pin")
    if sum(o["corrected"] for o in out.values()) != _sweep_pin("CORRECTED"):
        red.append("corrected count differs from the pin")
    return red


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_r_no_archived_answer_changes_seed_sweep(monkeypatch):
    """Decision 2 as narrowed (A+B 2026-12-15): 0 correct archived answers changed, at refits and
    at T5 commits; wrong answers may be corrected (pinned) or move to another wrong one (logged)."""
    out = _sweep(monkeypatch)
    w2w = sum(o["wrong_to_wrong"] for o in out.values())
    a2w = sum(o["abstain_to_wrong"] for o in out.values())
    corrected = sum(o["corrected"] for o in out.values())
    print(
        f"refused={ {s: o['refused'] for s, o in out.items() if o['refused']} } "
        f"corrected={corrected} wrong_to_wrong={w2w} abstain_to_wrong={a2w} "
        f"compared={sum(o['compared'] for o in out.values())}"
    )
    assert _sweep_red(out) == [], {
        s: {k: v for k, v in o.items() if k != "history"} for s, o in out.items()
    }
    assert corrected > 0  # the narrowing's point: growth corrects archived pairs
    assert (w2w, a2w) == (_sweep_pin("WRONG_TO_WRONG"), _sweep_pin("ABSTAIN_TO_WRONG"))


def _mutant_mask(monkeypatch, mask):
    monkeypatch.setattr(NE, "_decision2_rows", staticmethod(mask))
    return _sweep_red({s: _sweep_one(s, monkeypatch) for s in range(1, 21)})


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_planted_mutant_without_the_mask_fails_the_sweep(monkeypatch):
    """Every archived answer judged (the rule before the narrowing): growth stops, pins go red."""
    red = _mutant_mask(monkeypatch, lambda a, y: torch.ones_like(a, dtype=torch.bool))
    assert red, red


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_planted_mutant_masking_the_wrong_answers_fails_the_sweep(monkeypatch):
    red = _mutant_mask(monkeypatch, lambda a, y: a != y)
    assert "a correct archived answer changed at a refit" in red, red


def _first_flip(monkeypatch):
    for s in range(1, 21):
        f = _sweep_one(s, monkeypatch)["changed"]
        if f:
            return s, f
    return None


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_planted_mutant_check_disabled_fails_the_sweep(monkeypatch):
    monkeypatch.setattr(NE, "_answer_flips", lambda self, *a, **k: False)
    assert _first_flip(monkeypatch) is not None


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_planted_mutant_old_beta_judging_fails_the_sweep(monkeypatch):
    """The defect as found: the candidate judged under the OLD beta (prev's rows, new rows zero),
    not under the beta the full-history solve installs. Before the narrowing it let archived
    answers flip (the sweep's red then)."""
    real = NE._answer_flips

    def old_beta(self, prev, cand, beta):
        keep = getattr(cand, "last_keep", None) or range(int(cand.W.shape[0]))
        nb = torch.zeros(len(keep), int(prev.beta.shape[1]), dtype=prev.beta.dtype)
        for r, i in enumerate(keep):
            if i < int(prev.beta.shape[0]):
                nb[r] = prev.beta[i]
        return real(self, prev, cand, nb)

    monkeypatch.setattr(NE, "_answer_flips", old_beta)
    # under the narrowed rule it no longer lets a correct answer change: it refuses refits the final
    # model would take (measured 2026-12-15: 29 of 100 adopted), so the sweep's pins go red
    red = _sweep_red({s: _sweep_one(s, monkeypatch) for s in range(1, 21)})
    assert "corrected count differs from the pin" in red, red


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_a_pair_corrected_at_refit_k_stays_correct_at_k1_and_k2(monkeypatch):
    """Multi-refit persistence: once a refit answers an archived pair correctly, the next two refits
    (and the commits between them) keep it correct."""
    out = _SWEEP or _sweep(monkeypatch)
    followed = 0
    for s, o in out.items():
        h = o["history"]
        for k in range(1, len(h) - 2):
            (a0, _), (a1, y1) = h[k - 1], h[k]
            corrected = [i for i in range(len(a0)) if a0[i] != y1[i] and a1[i] == y1[i]]
            for j in (k + 1, k + 2):
                aj = h[j][0]
                assert all(aj[i] == y1[i] for i in corrected), (s, k, j)
            followed += len(corrected)
    assert followed > 0  # the fixture reaches pairs corrected with two refits after them


def _two_phase_refit(monkeypatch):
    """`_two_phase` (cap 60, eseed 3); answers from the model in service at refit 2's start."""
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 80, rng, prev)
    snap, real_commit = {}, GR.commit_percept

    def commit(engine):
        out = real_commit(engine)
        snap.update(model=engine._model, n=engine._n_evicted)
        snap["ans"] = _answers(engine._model, lake, engine._n_evicted)
        return out

    monkeypatch.setattr(GR, "commit_percept", commit)
    e.tick()
    return e, lake, snap


def test_two_phase_refit_is_adopted_and_corrects_the_class_2_3_pairs(monkeypatch):
    e, lake, snap = _two_phase_refit(monkeypatch)
    assert e.refit_records[-1]["cause"] != "answer_flip" and e._model is not snap["model"]
    assert e.answer_rungs["c"] == 0
    labels = _labels(lake, snap["n"])
    after = _answers(e._model, lake, snap["n"])
    late = [i for i, y in enumerate(labels) if y in (2, 3)]
    fixed = [i for i in late if snap["ans"][i] != labels[i] and after[i] == labels[i]]
    assert len(fixed) == 19, (len(late), fixed)
    assert _moves(snap["ans"], after, labels)["changed"] == 0


def _two_phase_prev():
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 80, rng, prev)
    return e, lake


def _x(lake, n, m):
    X = torch.tensor([unpack_percept(t) for t, _ in lake.pairs(n)], dtype=torch.float32)
    return X, m.W, m.b


def _silencing(prev, row):
    """A planted candidate: prev itself, except archived pair `row` fires no unit (it abstains)."""
    cand = NE._candidate(prev)

    def rates(X, W, b, _real=prev._rates):
        S = _real(X, W, b).clone()
        S[row] = 0
        return S

    cand._rates = rates
    return cand


def test_correct_to_abstain_is_refused():
    """A correct answer that becomes an abstention is a change, even where `decide` answers the
    prior and the prior IS the label (the marker is never a class)."""
    e, lake = _two_phase_prev()
    m, n = e._model, e._n_evicted
    assert n <= NE.REREAD_CHUNK  # one chunk: `row` indexes it
    ans, labels = _answers(m, lake, n), _labels(lake, n)
    # a correct pair whose label is the prior: `decide`'s value for it is the same once silenced
    right = [i for i in range(n) if ans[i] == labels[i] == m.prior_class_]
    wrong = [i for i in range(n) if ans[i] != labels[i]]
    assert right and wrong
    assert not e._answer_flips(m, NE._candidate(m), m.beta)  # control: the same model
    cand = _silencing(m, right[0])
    # `decide` itself answers every pair as before: only the abstention marker sees the change
    plain = NE._quiet_decide(m, m._rates(*_x(lake, n, m)), m.beta)
    assert torch.equal(NE._quiet_decide(cand, cand._rates(*_x(lake, n, cand)), m.beta), plain)
    assert e._answer_flips(m, cand, m.beta)
    # a wrong answer silenced is allowed to change
    assert not e._answer_flips(m, _silencing(m, wrong[0]), m.beta)


# ---- flag-off byte identity, pinned at 30725d8af BEFORE the ladder was built ---------------------
#: sha256(growth_state_bytes + repr(trajectory)) after 5 refits, full_history=False, keyed by
#: `trace_compare.platform_key()` (pin rule; an unknown key FAILS). Linux: cloud box (python
#: 3.14t, the precheck venv), generated on the base commit before any source change.
#: re-pinned 2026-12-15 win32 key 23899e6d3eb6 on fd7255c2a (refit_seed, oracle fix row step 3):
#: Luan's PC (c2_pins.txt, CPython 3.15.3t, torch 2.15.0+cu132), each sha the full "+" value of
#: its own test id's failure.
FLAG_OFF_CASES = [(1, False), (1, True), (2, False), (2, True), (3, False), (3, True)]
FLAG_OFF_PINS = {
    # re-pinned 2026-12-16 win32 build key 9928c813e5e4 on bf01e2b4f (ORACLE ROUTE R3; the
    # flag-off path is production's, so all six move): tests/capture_win32_pins_1215.py, both lanes.
    "win32|build:9928c813e5e4|blas:scipy-openblas 0.3.34.237.2": {
        (1, False): "1c8eb5cfe4f222ece42cbc5ca8cc804982eeaab408fcfe481bb690301e4d664e",
        (1, True): "aa17b4fa9993864a90236f7f998fc94100a7435c59ad2e1a58a81c1806fe374f",
        (2, False): "e8251bfb0ebc003144ea9de7696b77d51aa0d753b85d4697f1c3cd4b4265c1b7",
        (2, True): "b8fd5cb5902e258270c815e0cb5faca5b9958c6ac8374d4a97691b1bdbf6f4ed",
        (3, False): "2ddd7adf9022c75e1dcb26bd66b299ebce7c6b659f764f2f53059a8193002381",
        (3, True): "b8faff894ce561499f6904e13449c3c93cd772675c3c354c18e1bfd900d90789",
    },
    "linux|native:62bb43d42ca5|blas:scipy-openblas 0.3.34.237.2": {
        (1, False): "9d0f045995373f24eeb601d9ebe9ece533f6b08942a96c41f3a7375a60e5c0db",
        (1, True): "d26208059b76680a13c3c464e8da014eb8b9e61eb4554e32ca448adcb1f63d3c",
        (2, False): "6d0b11ac9e271e3aaeaebd664eb697eb2d7798b9f5817c9154e5da862ba41617",
        (2, True): "67b570c640b7db491595c1a59aa6b349e08483f7d6d44db97d4cfa68e70af235",
        (3, False): "f02b36e829641bcc4fca09d42aabaf165149c75e1f552569a23c6185e881bfae",
        (3, True): "a728ed9bf6a6466c74532b05b9a52f774268e9713bd3dc28f89c42462b26f43c",
    },
    "win32|native:23899e6d3eb6|blas:scipy-openblas 0.3.34.237.2": {
        (1, False): "3baa6ee2c39ab4cbbbec7909d3b87967e9c9e5495270678bfccf2583984c6511",
        (1, True): "50f11d958cbee2a8dda9de85c16ca52928337de6074e2f8695cf941801840ff5",
        (2, False): "0290a03316f9608d4a65ab9d8180cdd023e4026b59f56cf9fc20d7df4d2e5506",
        (2, True): "139726c10bb205155408dff12b19764a4bdff4719afff79be031c8752d9ceb52",
        (3, False): "83f43bd073ae0bac9d8159d72009d96c7f603c74d3caa2b3c403d83de9908371",
        (3, True): "abcb736c77700c2fcf403e643a4c7b549545a3136b5861aac2b3ca1c06b48127",
    },
}


def flag_off_digest(eseed, signed, monkeypatch):
    """The flag-off sha the pin compares (shared with tests/capture_win32_pins_1215.py)."""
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
    return h.hexdigest()


@pytest.mark.usefixtures("absolute_growth_stop")
@pytest.mark.parametrize(("eseed", "signed"), FLAG_OFF_CASES)
def test_flag_off_growth_state_and_trajectory_are_byte_identical(eseed, signed, monkeypatch):
    from trace_compare import keyed_pin

    want = keyed_pin(FLAG_OFF_PINS, (eseed, signed))
    assert flag_off_digest(eseed, signed, monkeypatch) == want


# ---- rung c: even the no-prune candidate flips an archived answer: the refit adopts nothing ----
def _model_bytes(m):
    return b"".join(t.detach().cpu().numpy().tobytes() for t in (m.W, m.b, m.beta))


@pytest.mark.xfail(
    sys.platform == "win32",
    strict=True,
    reason="CROSS-PLATFORM FINDING (2026-12-15, a1d2f9ee8; again landing-batch-r3-1216): "
    "the natural fixture (engine seed 5, fourth refit) has no rung c on win32 (rung b keeps "
    "every archived answer: calls [True, False]); rung c is exercised on linux. A win32 "
    "fixture is owed with the full_history row",
)
@pytest.mark.usefixtures("landing_growth_live")  # R3: the dormant row, switched on
def test_rung_c_refuses_and_writes_nothing(tmp_path, monkeypatch):
    """Natural fixture (measured 2026-12-15, decision 2 as narrowed): engine seed 5 on the R-MONO
    stream, its fourth refit (third [2, 3] chunk). Every candidate (rung a pruned, rung b every
    inherited row kept) changes an archived answer the model in service gives correctly, so the
    refit is refused. (Seed 16, the fixture before the narrowing, only moved wrong answers.)"""
    from snn_data_lake.growth.growth_loop import Ledger

    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 5, lake)
    e.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    for _ in range(2):
        prev = _teach(e, [2, 3], 20, rng, prev)
        e.tick()
    assert e.answer_rungs["c"] == 0
    _teach(e, [2, 3], 20, rng, prev)
    calls, real_flips = [], NE._answer_flips

    in_ladder, real_ladder = {"on": False}, NE._answer_ladder

    def spy(self, p, cand, beta):
        out = real_flips(self, p, cand, beta)
        if in_ladder["on"]:  # not the T5 commit's joint check (`_commit_flips`), which runs first
            calls.append(out)
        return out

    def ladder(self, *a, **k):
        in_ladder["on"] = True
        try:
            return real_ladder(self, *a, **k)
        finally:
            in_ladder["on"] = False

    monkeypatch.setattr(NE, "_answer_flips", spy)
    monkeypatch.setattr(NE, "_answer_ladder", ladder)
    seen = {}
    real_commit = GR.commit_percept

    def commit(self):
        # the state the refit's fit starts from: after tick's sleep-mark row and the T5 commit (it
        # runs inside `_refit_once` and may drop pending units on its own authority, as here)
        out = real_commit(self)
        seen.update(
            ids=list(self._unit_ids),
            rows=len(self.unit_ledger.rows()),
            cursor=self._batch_cursor(),
            model=_model_bytes(self._model),
            arch=None if self._arch is None else self._arch["G"].tobytes(),
            placement=list(self._placement),
            pending=dict(self._pending),
        )
        return out

    monkeypatch.setattr(GR, "commit_percept", commit)
    e.tick()
    assert calls == [True, True], calls  # rung a and rung b both flip: the premise of rung c
    assert seen, "the T5 commit ran"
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
