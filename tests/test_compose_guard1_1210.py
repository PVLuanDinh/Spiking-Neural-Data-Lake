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
    assert eng._model is not None and eng.last_admission is not None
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
    assert not eng._final_units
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


# ---- DEVIATION (A+B 2026-12-10): the one-way-door marker -------------------------------------
# Measured on the old builds (record in the commit and on GROWTH_FORMAT_FINAL): 3426012c3 restored
# a v1 home holding a no-prune birth as COMMITTED, and a planted prune then journalled unit_retire
# for that final unit; main 6380fd807 restored its row with no identity at all. Both refuse a tag
# they do not name, so the marker is the tag. The reds below stand in for an old, v1-only reader.


class _V1OnlyReader(NeurogenesisSelfImprove):
    # what every pre-compose build accepts
    GROWTH_FORMATS = (NeurogenesisSelfImprove.GROWTH_FORMAT,)


def _fmt(blob):
    import io

    import numpy as np

    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        return str(z["fmt"])


def test_a_home_with_a_final_unit_is_tagged_v2_final_and_a_pruned_home_stays_v1(tmp_path):
    eng = _scoped(tmp_path, scoped_refit=True)
    _feed(eng, [5, 6], 150, SEED)
    eng._refit()
    assert _fmt(eng.growth_state_bytes()) == NeurogenesisSelfImprove.GROWTH_FORMAT_FINAL
    ctl = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu")
    ctl.unit_ledger = Ledger(str(tmp_path / "ctl.bin"), None)
    _feed(ctl, [0, 1, 2], 150, SEED)
    ctl._refit()
    assert _fmt(ctl.growth_state_bytes()) == NeurogenesisSelfImprove.GROWTH_FORMAT


def test_the_marker_survives_the_lake_and_this_build_restores_it(tmp_path):
    from snn_data_lake.substrate.home import load_growth, save_growth

    eng = _scoped(tmp_path, scoped_refit=True)
    _feed(eng, [5, 6], 150, SEED)
    eng._refit()
    lake = str(tmp_path / "brain_lake.bin")
    assert save_growth(eng.growth_state_bytes(), path=lake)
    blob = load_growth(path=lake)
    assert _fmt(blob) == NeurogenesisSelfImprove.GROWTH_FORMAT_FINAL
    again = NeurogenesisSelfImprove(
        refit_every=5, seed=SEED, device="cpu", task_scope=1, prune=False
    )
    again.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    assert again.restore_growth_state(blob) is True
    assert again._final_units == eng._final_units and again.growth_refused is None


def test_red_an_old_reader_refuses_the_marked_home_and_closes_growth(tmp_path):
    eng = _scoped(tmp_path, scoped_refit=True)
    _feed(eng, [5, 6], 150, SEED)
    eng._refit()
    blob = eng.growth_state_bytes()
    old = _V1OnlyReader(refit_every=5, seed=SEED, device="cpu")
    old.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    assert old.restore_growth_state(blob) is False
    assert old.growth_refused == (
        "guard 2: the growth record is missing or unreadable; the ledger holds active units"
    )
    # reachable: with the tag forced back to v1 the same reader accepts the home (the tag is all
    # an old build checks; 3426012c3 then reads the unit as committed and may prune it, measured)
    eng._final_units, keep = set(), set(eng._final_units)
    unmarked = eng.growth_state_bytes()
    eng._final_units = keep
    old2 = _V1OnlyReader(refit_every=5, seed=SEED, device="cpu")
    old2.unit_ledger = Ledger(str(tmp_path / "ledger.bin"), None)
    assert old2.restore_growth_state(unmarked) is True and old2.growth_refused is None


@pytest.fixture(autouse=True)
def _t5_live():
    """These tests exercise the T5 commit path, which ships DORMANT (grower.T5_COMMIT_LIVE)."""
    from snn_data_lake.growth import grower

    shipped = grower.T5_COMMIT_LIVE
    grower.T5_COMMIT_LIVE = True
    yield
    grower.T5_COMMIT_LIVE = shipped
