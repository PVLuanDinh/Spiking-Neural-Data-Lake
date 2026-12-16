"""AMENDMENT-CI0v3-CI1v6-1210 (A and B confirmed 2026-12-10): the unscoped CI1 control arms declare
their no-prune mode (control_no_prune), fixed at the engine's construction; a bare prune=False stays
refused by guard 1. Planted streams only; nothing here reads a home or is a measurement."""

import hashlib
import io
import json
import random

import numpy as np
import pytest

from snn_data_lake.growth import grower as GR
from snn_data_lake.growth.growth_loop import Ledger
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.instruments import ci1_arms as ca

W, SEED = 8, 750_090
ENGINE_KEYS = ("task_scope", "scoped_refit", "prune", "presize", "l_max")


def _feed(eng, n=150, seed=SEED, classes=(0, 1, 2, 3)):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.choice(classes)
        eng.observe([float(c == k) + 0.3 * rng.random() for k in range(W)], c)


def _engine(tmp_path, name, **kw):
    eng = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu", **kw)
    eng.unit_ledger = Ledger(str(tmp_path / f"{name}.bin"), None)
    return eng


def _arm_kwargs(arm, t=1):
    return {k: v for k, v in ca.grower_kwargs(arm, t, 4).items() if k in ENGINE_KEYS}


# ---- the arm list is DERIVED, not typed -------------------------------------------------------
def test_the_control_set_is_exactly_the_frozen_unscoped_prune_false_arms():
    frozen = {
        arm
        for arm in ca.ARMS
        for t in range(1, 11)
        if ca.frozen_kwargs(arm, t, 4)["prune"] is False
        and not ca.frozen_kwargs(arm, t, 4).get("scoped_refit", False)
    }
    declared = {
        arm
        for arm in ca.ARMS
        for t in range(1, 11)
        if getattr(ca.grower_kwargs(arm, t, 4)["prune"], "mode", None) == "control_no_prune"
    }
    assert ca.CONTROL_NO_PRUNE_ARMS == frozen == declared
    assert {"E_DEFAULT", "P_DEFAULT"} <= ca.CONTROL_NO_PRUNE_ARMS  # checked by name (A+B)
    for arm in ca.ARMS:  # every other arm keeps the frozen bare value, unchanged
        for t in range(1, 11):
            got, frz = ca.grower_kwargs(arm, t, 4), ca.frozen_kwargs(arm, t, 4)
            if arm not in ca.CONTROL_NO_PRUNE_ARMS:
                assert got == frz
            else:
                assert not got["prune"] and {**got, "prune": False} == frz


# ---- R-P8b / R-P8c ----------------------------------------------------------------------------
def test_r_p8b_a_bare_prune_false_on_an_unscoped_engine_is_refused_by_name(tmp_path):
    eng = _engine(tmp_path, "bare", prune=False)
    _feed(eng)
    with pytest.raises(GR.AdmissionRefused, match="adoption before the earn-your-place prune"):
        eng._refit()


def test_r_p8c_the_mode_planted_after_construction_is_refused(tmp_path):
    with pytest.raises(ValueError, match="only for the unscoped no-prune arms"):
        ca.ControlNoPrune("E_SCOPED")
    eng = _engine(tmp_path, "plant", prune=False)  # built outside ci1_arms
    eng._prune_mode = "control_no_prune"  # a flag anyone can set
    eng._prune_token = ca.ControlNoPrune("E_REFIT")  # a real token, handed over late: no seal
    other = _engine(tmp_path, "other", task_scope=1, prune=ca.ControlNoPrune("E_REFIT"))
    _feed(eng)
    with pytest.raises(GR.AdmissionRefused, match="adoption before the earn-your-place prune"):
        eng._refit()
    eng._prune_token, eng._prune_seal = other._prune_token, "f" * 32  # a forged seal
    with pytest.raises(GR.AdmissionRefused, match="adoption before the earn-your-place prune"):
        eng._refit()
    with pytest.raises(ValueError, match="UNSCOPED"):
        NeurogenesisSelfImprove(
            task_scope=1, scoped_refit=True, prune=ca.ControlNoPrune("E_REFIT"), device="cpu"
        )


def test_r_p8c_a_look_alike_token_or_another_arms_keys_is_refused(tmp_path):
    class LookAlike:  # every field the real token has, not the real class
        mode = "control_no_prune"

        def __bool__(self):
            return False

        def seal(self, **kw):
            return "s"

        def issued(self, seal):
            return True

    eng = _engine(tmp_path, "alike", prune=LookAlike())
    _feed(eng)
    with pytest.raises(GR.AdmissionRefused, match="adoption before the earn-your-place prune"):
        eng._refit()
    # a REAL token on an engine whose keys are not its arm's frozen keys: refused at construction
    with pytest.raises(ValueError, match="frozen keys"):  # E_REFIT is scoped by token, unsized
        NeurogenesisSelfImprove(device="cpu", prune=ca.ControlNoPrune("E_REFIT"))
    with pytest.raises(ValueError, match="frozen keys"):  # P_NAIVE's sizes on E_REFIT's token
        NeurogenesisSelfImprove(
            device="cpu", task_scope=1, presize=4, l_max=4, prune=ca.ControlNoPrune("E_REFIT")
        )
    with pytest.raises(ValueError, match="frozen keys"):  # E_DEFAULT carries no scope token
        NeurogenesisSelfImprove(device="cpu", task_scope=1, prune=ca.ControlNoPrune("E_DEFAULT"))
    with pytest.raises(ValueError, match="frozen keys"):  # P_DEFAULT's presize must equal l_max
        NeurogenesisSelfImprove(
            device="cpu", presize=4, l_max=5, prune=ca.ControlNoPrune("P_DEFAULT")
        )


# ---- the mode's births ------------------------------------------------------------------------
def _fmt(blob):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        return str(z["fmt"])


@pytest.mark.parametrize("arm", ["E_REFIT", "E_DEFAULT"])
def test_control_births_are_final_never_t5_candidates_and_the_home_is_v2_final(tmp_path, arm):
    eng = _engine(tmp_path, arm, **_arm_kwargs(arm))
    _feed(eng)
    eng._refit()
    births = [r for r in eng.unit_ledger.units() if r.get("problem_id") == GR.PERCEPT_PROBLEM]
    assert births and all(r["prune"] == "control_no_prune" for r in births)
    assert all("birth_sleep" not in r for r in births)
    assert not eng._pending and eng._final_units == set(eng._unit_ids)
    assert _fmt(eng.growth_state_bytes()) == NeurogenesisSelfImprove.GROWTH_FORMAT_FINAL
    eng._pending = {min(eng._final_units): {"sleep": -1, "mark": 0}}  # planted: a T5 candidate
    with pytest.raises(GR.AdmissionRefused, match="prune after a no-prune admission"):
        GR.commit_percept(eng)
    again = _engine(tmp_path, arm, **_arm_kwargs(arm))  # restart on the same ledger
    assert again.restore_growth_state(eng.growth_state_bytes()) is True
    assert again._final_units == eng._final_units


# ---- A4: the amendment relabels; it changes no byte of any control arm's fit ---------------------
def _digest(eng):
    m = eng._model
    return hashlib.sha256(
        json.dumps(
            {
                "W": m.W.tolist(),
                "b": m.b.tolist(),
                "beta": m.beta.tolist(),
                "trajectory": eng.trajectory,
                "ids": eng._unit_ids,
            },
            sort_keys=True,
            default=repr,
        ).encode()
    ).hexdigest()


@pytest.mark.parametrize("arm", sorted(ca.CONTROL_NO_PRUNE_ARMS))
def test_a4_each_control_arm_fits_byte_identically_to_the_frozen_bare_kwargs(
    tmp_path, monkeypatch, arm
):
    """Two tasks. The amended engine (token) against the frozen kwargs (bare prune=False) admitted
    under the pre-amendment reading (guard 1 told to accept the bare engine): every byte equal."""
    runs = {}
    for label in ("amended", "frozen"):
        engs = []
        for t in (1, 2):
            if label == "amended":
                kw = _arm_kwargs(arm, t)
            else:
                kw = {k: v for k, v in ca.frozen_kwargs(arm, t, 4).items() if k in ENGINE_KEYS}
            eng = _engine(tmp_path, f"{label}{t}", **kw)
            if engs:  # the next task reopens on the previous task's substrate
                eng.unit_ledger = engs[-1].unit_ledger
                assert eng.restore_growth_state(engs[-1].growth_state_bytes()) is True
            if label == "frozen":
                monkeypatch.setattr(GR, "_control_sealed", lambda e: not e._prune)
            _feed(eng, seed=SEED + t, classes=(2 * t - 2, 2 * t - 1))
            eng._refit()
            monkeypatch.undo()
            engs.append(eng)
        runs[label] = [_digest(e) for e in engs]
        assert all(e._pruned == 0 for e in engs)  # v6: prune OFF for every CI1 arm, in every task
    assert runs["amended"] == runs["frozen"], arm


@pytest.fixture(autouse=True)
def _t5_live():
    """These tests exercise the T5 commit path, which ships DORMANT (grower.T5_COMMIT_LIVE)."""
    from snn_data_lake.growth import grower

    shipped = grower.T5_COMMIT_LIVE
    grower.T5_COMMIT_LIVE = True
    yield
    grower.T5_COMMIT_LIVE = shipped
