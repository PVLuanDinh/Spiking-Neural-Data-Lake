"""Stack-ON carried certificate (DESIGN stack-on-carried-certificate-DESIGN-1206.md r1).

A+B confirmed for build 2026-12-06 03:06Z. Fixtures only (seed 9900, C16's control seed)."""

import copy
import hashlib
import inspect

import numpy as np
import pytest
from scipy.optimize import linprog

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import text_features

SEED = 9900


def _arm():
    return gc.ArmLearner(tp.canonical_incumbent(SEED), tp.PROBLEMS["c1d"], SEED)


def _teach(learner, texts, labels, rounds, *, relax_every=0):
    for r in range(rounds):
        for text, label in zip(texts, labels, strict=True):
            learner.interact(text_features(text, learner.n_in), label)
        if relax_every and r % relax_every == 0:
            for li in range(len(learner.neurons)):
                settled = learner.stack.relax(li, 3)
                if settled is not None:
                    learner.neurons[li].w = list(settled)


def _in_reach(target, basis_k, elig_k, signs):
    """L1 distance from `target` to {sum b U + c E: b >= 0, sum b <= 1, c in the cone}."""
    nb, nc, n = len(basis_k), len(elig_k), len(target)
    m = np.hstack([basis_k.T, elig_k.T, np.eye(n), -np.eye(n)])
    cost = np.r_[np.zeros(nb + nc), np.ones(2 * n)]
    bounds = [(0, None)] * nb + [(0, None) if s > 0 else (None, 0) for s in signs]
    bounds += [(0, None)] * (2 * n)
    a_ub = np.r_[np.ones(nb), np.zeros(nc + 2 * n)][None, :]
    res = linprog(cost, A_ub=a_ub, b_ub=[1.0], A_eq=m, b_eq=target, bounds=bounds, method="highs")
    assert res.status == 0
    return res.fun


def test_r_span_real_deposits_and_rests_stay_in_the_reachable_set():
    """Soundness (section 3): from a mid-teaching state (cascades built, levels apart), more real
    teaching and rests through the REAL _deposit and stack end inside R_k of the start state."""
    arm = _arm()
    learner = arm.learner
    _teach(learner, arm.texts, arm.labels, 3, relax_every=1)
    basis, log = cc.stack_basis(learner)
    assert basis is not None, log
    assert log["levels"] > 1  # cascades exist: the U rows are not all w0
    codes = [learner.encode(text_features(t, learner.n_in)) for t in arm.texts]
    ys = [learner.responses.index(lab) for lab in arm.labels]
    _teach(learner, arm.texts, arm.labels, 6, relax_every=2)
    cons = learner.stack._cons
    assert all(abs(lv) < cons._w_max for c in cons._cas if c for s in c for lv in s.u)  # no clip
    for k, neuron in enumerate(learner.neurons):
        elig = cc._eligibility_rows(learner, k, codes)
        # the cone: + on the item's own label neuron, - on any other (a wrong answer's depression)
        signs = [1 if y == k else -1 for y in ys]
        assert _in_reach(np.array(neuron.w), basis[k], elig, signs) < 1e-8


def test_r_a_the_cascade_matrix_from_its_constants_is_non_negative_and_row_stochastic():
    learner = _arm().learner
    learner.interact(text_features("hello there", learner.n_in), learner.responses[0])
    cas = next(c for c in learner.stack._cons._cas if c is not None)
    a = np.array(cc.cascade_matrix(cas[0]))
    assert np.all(a >= 0) and np.allclose(a.sum(axis=1), 1.0, atol=1e-12)
    u = np.array([0.3, -0.2, 0.1, 0.0, 0.5, -0.4])[: cas[0].n]
    syn = copy.deepcopy(cas[0])
    syn.u = list(u)
    syn.diffuse(1)
    assert np.allclose(syn.u, a @ u, atol=1e-15)  # the matrix IS the diffusion as built


@pytest.mark.parametrize("plant", ["short_floor", "meta_floor", "ei_negative"])
def test_r_a_a_failed_sign_premise_is_refused(plant, monkeypatch):
    learner = _arm().learner
    stack = learner.stack
    if plant == "short_floor":
        stack._short.floor = 0.0
    elif plant == "meta_floor":
        stack._meta._floor = 0.0
    else:
        monkeypatch.setattr(stack._ei._ctrl[0], "mean_w", lambda: -0.1)
    basis, log = cc.stack_basis(learner)
    assert basis is None and ("premise" in log["why"] or "E/I" in log["why"])


def test_r_clip_a_level_at_the_clip_now_is_refused_and_a_recovered_level_reads():
    """A+B DECIDED P (03:19Z): refused only while a level sits at +/- w_max at the diagnosis; once
    diffusion has pulled it in, the state reads (past clips are inside U)."""
    arm = _arm()
    learner = arm.learner
    _teach(learner, arm.texts, arm.labels, 1)
    cons = learner.stack._cons
    k = next(i for i, c in enumerate(cons._cas) if c is not None)
    cons._cas[k][0].u[1] = cons._w_max  # PLANTED: a deep level at the clip
    basis, log = cc.stack_basis(learner)
    assert basis is None and "clip" in log["why"]
    cons.relax(k, 50)  # diffusion pulls it in
    learner.neurons[k].w = [s.u[0] for s in cons._cas[k]]
    assert all(abs(lv) < cons._w_max for s in cons._cas[k] for lv in s.u)
    basis, log = cc.stack_basis(learner)
    assert basis is not None, log


def test_r_restore_a_rebuilt_cascade_object_reads_the_same_basis():
    """No restart rule (A+B 03:19Z; replaces R-COPY): an object rebuilt from its saved fields, as a
    checkpoint restore builds it, reads the same basis and digest as the original."""
    arm = _arm()
    learner = arm.learner
    _teach(learner, arm.texts, arm.labels, 1)
    before, log0 = cc.stack_basis(learner)
    cons = learner.stack._cons
    fresh = object.__new__(type(cons))
    fresh.__dict__.update(copy.deepcopy(vars(cons)))
    learner.stack._cons = fresh
    after, log1 = cc.stack_basis(learner)
    assert log1["cascade_digest"] == log0["cascade_digest"]
    assert all(np.array_equal(a, b) for a, b in zip(before, after, strict=True))


def test_r_unknown_an_unknown_stack_class_is_refused():
    learner = _arm().learner

    class OtherStack(type(learner.stack)):
        pass

    learner.stack.__class__ = OtherStack
    basis, log = cc.stack_basis(learner)
    assert basis is None and "unknown stack" in log["why"]


def test_r_ip_intrinsic_plasticity_never_reaches_the_readout():
    """A's change 4: perturbing the IP state moves neither _drive nor route_text."""
    arm = _arm()
    learner = arm.learner
    code = learner.encode(text_features(arm.texts[0], learner.n_in))
    drives = [learner._drive(n, code) for n in learner.neurons]
    reads = [learner.route_text(t) for t in arm.texts]
    for ip in learner.stack._intr._ip:
        for name, value in list(vars(ip).items()):
            if isinstance(value, float):
                setattr(ip, name, value * 3.0 + 1.0)
    assert [learner._drive(n, code) for n in learner.neurons] == drives
    assert [learner.route_text(t) for t in arm.texts] == reads


def test_r_stale_a_cascade_write_after_the_reading_voids_it():
    """A+B change 3: the cascade digest is a staleness key."""
    arm = _arm()
    learner = arm.learner
    _teach(learner, arm.texts, arm.labels, 1)
    _, log = cc.stack_basis(learner)
    d = cc.Diagnosis("SEPARABLE", 0, log={"cascade_digest": log["cascade_digest"]})
    assert not cc.stack_stale(d, learner)
    learner.stack.adopt_structural(0, learner.neurons[0].w, [0])  # a re-anchor
    learner.stack._cons._cas[0][0].u[1] += 0.01
    assert cc.stack_stale(d, learner)


#: the rule forms section 2 derived (A+B re-check red tied to G2's repair): any change re-opens the
#: derivation before any counted read
FORMS = (
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:_ShortTermGain.stabilize",
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:_HomeostaticScaling.stabilize",
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:_IntrinsicPlasticity.stabilize",
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:HomeostaticPlasticityStack.pre_gain",
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:HomeostaticPlasticityStack.stabilize",
    "snn_data_lake.plasticity.homeostatic_plasticity_stack:HomeostaticPlasticityStack._post_ctx",
    "snn_data_lake.plasticity.homeostatic_scaling:HomeostaticNeuron.stabilize",
    "snn_data_lake.plasticity.plasticity_rule_stack:_BCMMetaGate.gate",
    "snn_data_lake.plasticity.plasticity_rule_stack:_EIBalance.apply",
    "snn_data_lake.plasticity.plasticity_rule_stack:_BennaFusiConsolidation.consolidate",
    "snn_data_lake.plasticity.plasticity_rule_stack:_BennaFusiConsolidation.relax",
    "snn_data_lake.plasticity.plasticity_rule_stack:PlasticityRuleStack.pre_gain",
    "snn_data_lake.plasticity.plasticity_rule_stack:PlasticityRuleStack.stabilize",
    "snn_data_lake.plasticity.plasticity_rule_stack:PlasticityRuleStack._compose",
    "snn_data_lake.plasticity.benna_fusi:BennaFusiSynapse.deposit",
    "snn_data_lake.plasticity.benna_fusi:BennaFusiSynapse.diffuse",
    "snn_data_lake.plasticity.r_stdp:RSTDPNeuron.reward",
    "snn_data_lake.readout.interaction_learning:SpikingInteractionLearner._deposit",
)
# DATED 2026-12-11 (PR 23, landing compose report; A+B to confirm): re-pinned b38645c5 -> ca565629.
# The ONLY form that moved since f14fb5e29 is SpikingInteractionLearner._deposit, by the
# posed-reader band ratchet (426f85046, g10-posed-reader-band-DESIGN-1207.md sec 9): the new lines
# run only when learner._g9_reader_band is set (opt-in bind marker reader_band ratchet_v1,
# READER_BAND_LIVE dormant). With the band unset the deposit is the derived form unchanged, so
# section 2's derivation holds for every stack-ON read without a reader band; a read WITH a band
# re-opens section 2 for that ratchet.
# DATED 2026-12-15 (PR 93, T131 event reader, UNCERTIFIED; C+D read 15c889d6): re-pinned ca565629 ->
# bbe55099. The ONLY form that moved is SpikingInteractionLearner._deposit: a None line (the event
# reader's silent line) delivers no pre spike, adds 0.0 activity. Before it `float(None)` raised,
# so no input that reached the old form contains None: for every read section 2 derived the deposit
# is the same arithmetic. The new branch runs only on an event-code reader (reader_code, dormant on
# the live home: READER_CODE_LIVE).
# DATED 2026-12-21 (PR 125, G2 freeze battery red; A+B to re-open section 2 and confirm): re-pinned
# ca565629 -> 9288bb20. Cause: G2's O-16 fold-6 one-composition refactor (09a68ecf9) moved the rule
# bodies out of the pinned stabilize methods into HomeostaticPlasticityStack._post_ctx and
# PlasticityRuleStack._compose; both are now in FORMS so the pin still covers the rule text. On the
# live path the derivation is unchanged: stabilize = _post_ctx then E/I, Benna-Fusi, meta observe,
# the same steps in the same order. learning_step (not in FORMS) now composes through _compose;
# its parity with stabilize is pinned by tests/test_plasticity_one_composition.py.
# DATED 2026-12-22 (landing batch 3: both changes above in one tree; C+D to confirm): 7a059d06. Read
# form by form: _deposit is PR 139's (af0370f0), the two stabilize forms, _post_ctx and _compose are
# PR 125's, every other form is as before. The two changes share no form, so both notes hold.
FORMS_DIGEST = "7a059d06b0a1492f0d5e77108fdd7848ef6e78e9ab33db810d350300b10e9f66"


def _forms_digest():
    import importlib

    h = hashlib.sha256()
    for spec in FORMS:
        mod, path = spec.split(":")
        obj = importlib.import_module(mod)
        for part in path.split("."):
            obj = getattr(obj, part)
        h.update(inspect.getsource(obj).encode())
    return h.hexdigest()


def test_r_form_the_derived_rule_forms_are_unchanged():
    assert _forms_digest() == FORMS_DIGEST, "a stack rule changed form: re-open section 2"


def _witnessed_arm(stack_on):
    """The c1d witness installed as in R5 (moved from the retired P3 pin)."""
    learner = tp.canonical_incumbent(SEED)
    if not stack_on:
        learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS["c1d"], SEED)
    off = tp.canonical_incumbent(SEED)
    off.stack = None
    arm._install(gc.c16_units(gc.ArmLearner(off, tp.PROBLEMS["c1d"], SEED), "WITNESS", "c1d"))
    return arm


def test_r_c16_and_r_off_the_stacked_witness_is_read_and_the_stack_off_reading_is_unchanged():
    """R-C16 (replaces the P3 pin tests/test_g3_stack_on_unresolved.py at this build): the c1d
    witness on the stacked learner is READ by the stack-ON reader, no point-7 refusal; reported at
    the build: SEPARABLE, margin 1.0 (cascades not yet built: one basis row per neuron). R-OFF: the
    stack-OFF reading is the same kind with the OFF config and no stack keys."""
    off = _witnessed_arm(False)
    assert off.diagnose() == "SEPARABLE"
    assert off.last_diagnosis.log["reader_config"] == {"stack": "OFF"}
    on = _witnessed_arm(True)
    kind = on.diagnose()
    log = on.last_diagnosis.log
    assert "point 7" not in str(log.get("why"))
    assert log["reader_config"]["stack"] == "ON" and log["reader_config"]["stack_fingerprint"]
    assert kind == "SEPARABLE" and log["margin"] == 1.0  # the build's reading, reported
    assert log["margin_at_cap"] is True  # 1.0 is the reader's margin cap (READER["margin_cap"])
    assert log["label"] == cc.STACK_LABEL and log["accepted"] == cc.STACK_ACCEPTED


def test_branch_4_on_a_stacked_learner_reads_through_r_k_and_stack_off_keeps_the_free_witness():
    """A+B question 1 (03:06Z): with no units and a stack, branch 4 searches R_k (log branch 4) and
    refuses on a failed premise (planted clip); stack OFF keeps the unbounded witness (no log)."""
    arm = gc.ArmLearner(tp.canonical_incumbent(SEED), tp.PROBLEMS["ii.twin"], SEED)
    learner = arm.learner
    d = cc.diagnose(learner, arm.texts, arm.labels)
    assert d.kind == "SEPARABLE" and d.log["reader_config"]["branch"] == 4
    assert d.log["label"] == cc.STACK_LABEL and d.log["accepted"] == cc.STACK_ACCEPTED
    learner.interact(text_features(arm.texts[0], learner.n_in), arm.labels[0])
    cons = learner.stack._cons
    k = next(i for i, c in enumerate(cons._cas) if c is not None)
    cons._cas[k][0].u[1] = cons._w_max  # PLANTED: a level at the clip now
    d = cc.diagnose(learner, arm.texts, arm.labels)
    assert d.kind == "UNRESOLVED" and "clip" in d.log["why"] and d.log["limit"] == cc.STACK_LIMIT
    off = gc.ArmLearner(tp.canonical_incumbent(SEED), tp.PROBLEMS["ii.twin"], SEED).learner
    off.stack = None
    d = cc.diagnose(off, arm.texts, arm.labels)
    assert d.kind == "SEPARABLE" and d.log == {}
