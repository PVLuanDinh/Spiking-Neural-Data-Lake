"""Guard 1 means "the unit set is final" (A+B ruled 2026-12-10, compose of the G3 stack onto main).

A fit is admitted when it was pruned, or when the engine declares CI0's scoped_refit (constructed
with prune=False); the birth rows record `prune: scoped_no_prune`. Under scopes units only
accumulate: a no-prune-admitted unit is final, so a later prune of it is refused.
"""

import random

import pytest

from snn_data_lake.growth import grower as GR
from snn_data_lake.growth.growth_loop import Ledger
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

W, SEED = 8, 750_070


def _feed(eng, classes, n, seed):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.choice(classes)
        eng.observe([float(c == k) + 0.3 * rng.random() for k in range(W)], c)


def _scoped(tmp_path, **kw):
    eng = NeurogenesisSelfImprove(
        refit_every=5, seed=SEED, device="cpu", task_scope=1, prune=False, **kw
    )
    eng.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    return eng


def test_ci0_scoped_refit_installs_and_records_the_mode(tmp_path):
    eng = _scoped(tmp_path, scoped_refit=True)
    _feed(eng, [5, 6], 150, SEED)
    eng._refit()
    assert eng._model is not None and eng.last_admission["prune"] == "scoped_no_prune"
    births = [r for r in eng.unit_ledger.units() if r.get("problem_id") == GR.PERCEPT_PROBLEM]
    assert births and all(r["prune"] == "scoped_no_prune" for r in births)
    assert all("birth_sleep" not in r for r in births)  # never a T5 candidate
    assert eng._final_units == set(eng._unit_ids) and not eng._pending


def test_an_unpruned_plain_fit_is_still_refused(tmp_path):
    eng = _scoped(tmp_path, scoped_refit=False)
    _feed(eng, [5, 6], 150, SEED)
    with pytest.raises(GR.AdmissionRefused, match="adoption before the earn-your-place prune"):
        eng._refit()
    assert eng._model is None


def test_control_a_pruned_fit_records_pruned_and_is_pending(tmp_path):
    eng = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu")
    eng.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    _feed(eng, [0, 1, 2], 150, SEED)
    eng._refit()
    assert eng.last_admission["prune"] == "pruned" and not eng._final_units
    births = eng.unit_ledger.units()
    assert births and all(r["prune"] == "pruned" and "birth_sleep" in r for r in births)


def test_a_planted_prune_after_a_no_prune_admission_is_refused(tmp_path):
    eng = _scoped(tmp_path, scoped_refit=True)
    _feed(eng, [5, 6], 150, SEED)
    eng._refit()
    final = sorted(eng._final_units)
    assert final
    # the T5 commit: plant a final unit as a due candidate
    eng._pending = {final[0]: {"sleep": -1, "mark": 0}}
    with pytest.raises(GR.AdmissionRefused, match="prune after a no-prune admission"):
        GR.commit_percept(eng)
    # a pruned refit that drops a final unit
    eng._pending = {}
    eng._prune, eng._scoped_refit = True, False
    real = type(eng._model).prune_unearned

    def drop_first(self, x, y, protect=()):
        out = real(self, x, y, protect=protect)
        keep = [i for i in range(int(self.W.shape[0])) if i != 0]
        self.W, self.b, self.beta = self.W[keep], self.b[keep], self.beta[keep]
        if getattr(self, "signs", None) is not None:
            self.signs = [self.signs[i] for i in keep]
        self.last_keep, self.pruned = keep, True
        return out

    type(eng._model).prune_unearned = drop_first
    try:
        _feed(eng, [5, 6], 40, SEED + 1)
        with pytest.raises(GR.AdmissionRefused, match="no-prune admission would retire final"):
            eng._refit()
    finally:
        type(eng._model).prune_unearned = real


def test_a_build_refuses_a_prune_mode_it_does_not_know():
    births = {7: {"prune": "scoped_no_prune"}, 8: {"prune": "pruned"}, 9: {}}
    assert GR._fold_final(births, [7, 8, 9]) == {7}
    with pytest.raises(GR.AdmissionRefused, match="unknown prune mode 'a_newer_mode'"):
        GR._fold_final({7: {"prune": "a_newer_mode"}}, [7])
