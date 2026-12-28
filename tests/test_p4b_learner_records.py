"""P4b part 1: each learner's state_dict / load_state_dict pair round-trips exactly through JSON
into a fresh instance (live arrays and one output), and refuses whole; one faulty store never stops
the others at a flush or a restore (plan 7.4 item 1)."""

import ast
import json
import math
import random

import numpy as np
import pytest

from snn_data_lake.faculties.affective_appraisal import AffectiveAppraisal
from snn_data_lake.faculties.counterfactual_sim import CounterfactualSim
from snn_data_lake.faculties.fear_conditioning import Amygdala
from snn_data_lake.faculties.forward_model import ForwardModel
from snn_data_lake.faculties.generalizing_novelty import GeneralizingNovelty
from snn_data_lake.faculties.generative_self_model import GenerativeSelfModel
from snn_data_lake.faculties.jepa_world_model import JepaWorldModel, RewardHeadNotSaved
from snn_data_lake.faculties.learned_attention import LearnedAttention
from snn_data_lake.faculties.learned_evc import LearnedEVC
from snn_data_lake.faculties.percept_surprise import PerceptSurprise
from snn_data_lake.plasticity.valence_stdp import ValenceLearner
from snn_data_lake.readout.laminar_local_readout import LaminarLocalReadout
from snn_data_lake.readout.predictive_coding import PredictiveCodingNetwork

ACTS = ("ENGAGE", "RELEASE", "HOLD")


def _vec(n, seed=3):
    r = random.Random(seed)
    return [r.random() for _ in range(n)]


# ---- one (make, train, live arrays, output) per class ------------------------------------------
def _valence_train(m):
    for i in range(20):
        m.learn(_vec(m.n, i % 3), 1.0)


def _attn_train(m):
    for i in range(10):
        m.attend(_vec(8, i))
        m.learn(1.0)


def _readout_train(m):
    for i in range(10):
        m.observe(_vec(12, i), i % 3)


def _surprise_train(m):
    for i in range(10):
        m.observe(_vec(8, i))


def _pc_train(m):
    for i in range(3):
        m.reset()
        m.infer(_vec(6, i), steps=20, lr=0.05)
        m.learn_step()


def _cfsim_train(m):
    for i in range(10):
        m.learn(_vec(4, i), i % 3, _vec(4, i + 1))


def _appraisal_train(m):
    for i in range(10):
        m.learn(_vec(9, i % 2), -0.7, 0.8)


def _gsm_train(m):
    for i in range(10):
        m.predict(_vec(4, i))
        m.observe(_vec(4, i + 1))


def _evc_train(m):
    for i in range(7):
        m.learn(True, 1.0 if i % 2 else 0.3)


def _fm_train(m):
    for i in range(7):
        m.update(0.1 * i, 0.5, 0.3, 0.5)


def _amyg_train(m):
    for _ in range(6):
        m.pair(_vec(m.n, 1))
        m.pair(_vec(m.n, 2), us_id=7)
    m.extinguish(_vec(m.n, 1))
    m.rest(3.5)


def _novelty_train(m):
    for i in range(30):
        m.bonus(_vec(10, i % 9))


def _jepa_train(m):
    for i in range(10):
        m.train_step(_vec(8, i), ACTS[i % 3], _vec(8, i + 1))


def _gate(m):
    m.attend(_vec(8, 99))
    return m.gate


def _pc_out(m):
    m.reset()
    m.infer(_vec(6, 99), steps=20, lr=0.05)
    return float(m.energy())


def _gsm_out(m):
    m.reset()
    return m.predict(_vec(4, 99))


CASES = {
    "valence": (
        lambda: ValenceLearner(),
        _valence_train,
        lambda m: [m.w],
        lambda m: m.valence(_vec(m.n, 1)),
    ),
    "attention": (
        lambda: LearnedAttention(8, n_bands=4, seed=1),
        _attn_train,
        lambda m: [m.w, m._exp],
        _gate,
    ),
    "readout": (
        lambda: LaminarLocalReadout(12, n_classes=3, n4=16, n23=8, seed=0),
        _readout_train,
        lambda m: [m.W1, m.b1, m.W2, m.b2, m._energy_base],
        lambda m: m.predict([_vec(12, 99)]),
    ),
    "surprise": (
        lambda: PerceptSurprise(8, k=3, seed=0),
        _surprise_train,
        lambda m: [*(n.w for n in m._neurons), m._mu, m._var],
        lambda m: m.surprise_only(_vec(8, 99)),
    ),
    "predictive": (
        lambda: PredictiveCodingNetwork(dims=(6, 4, 2), seed=0),
        _pc_train,
        lambda m: [m.w1, m.w2],
        _pc_out,
    ),
    "simulator": (
        lambda: CounterfactualSim(4, 3, seed=0),
        _cfsim_train,
        lambda m: [m.W, m.b],
        lambda m: m.imagine(_vec(4, 99), 1, 2),
    ),
    "appraisal": (
        lambda: AffectiveAppraisal(9, seed=0),
        _appraisal_train,
        lambda m: [m.w_pos, m.w_neg, m.w_aro],
        lambda m: m.appraise(_vec(9, 0)),
    ),
    "self_model": (
        lambda: GenerativeSelfModel(4, seed=0),
        _gsm_train,
        lambda m: [m.w],
        _gsm_out,
    ),
    "control_value": (
        lambda: LearnedEVC(seed=0),
        _evc_train,
        lambda m: [m._value, m._cost, m._expected],
        lambda m: m.allocate(0.8, 0.6),
    ),
    "forward_model": (
        lambda: ForwardModel(a=0.0, b=0.0, dt=1.0),
        _fm_train,
        lambda m: [m.a_hat, m.b_hat],
        lambda m: m.predict(0.2, 0.4),
    ),
    "amygdala": (
        lambda: Amygdala(seed=0),
        _amyg_train,
        lambda m: [*m.w_exc.values(), *m.w_inh.values(), m.elapsed, sorted(m.w_exc)],
        lambda m: m.threat_by_us(_vec(m.n, 1)),
    ),
    "novelty": (
        lambda: GeneralizingNovelty(n_bits=8, dim=10, seed=1),
        _novelty_train,
        lambda m: [sorted(m._counts.items())],
        lambda m: [m.pseudo_count(_vec(10, i)) for i in range(9)],
    ),
    "jepa": (
        lambda: JepaWorldModel(ACTS, in_dim=8, latent_dim=4, seed=0),
        _jepa_train,
        lambda m: [m.We, m.be, m.Wz, m.Wa, m.b, m.Wt, m.bt],
        lambda m: m.predict(m.encode(_vec(8, 99)), "HOLD"),
    ),
}


def _bits(x):
    """Arrays with dtype and shape, so equality is exact."""
    if isinstance(x, np.ndarray):
        return (str(x.dtype), x.shape, x.tolist())
    if isinstance(x, (list, tuple)):
        return [_bits(v) for v in x]
    return x


def _trained(name):
    make, train, _, _ = CASES[name]
    m = make()
    train(m)
    return m


@pytest.mark.parametrize("name", CASES)
def test_round_trip_through_json_into_a_fresh_instance(name):
    make, _, live, out = CASES[name]
    parent, child = _trained(name), make()
    assert _bits(live(parent)) != _bits(live(child)), "the parent learned nothing -- vacuous"
    rec = json.loads(json.dumps(parent.state_dict(), allow_nan=False))
    assert child.load_state_dict(rec) is True
    assert _bits(live(child)) == _bits(live(parent))
    assert child.state_dict() == rec
    assert _bits(out(child)) == _bits(out(parent))  # last: attend() moves its own expectation


def _poison(v):
    """The same record value with its first number replaced by NaN; None if it holds none."""
    if isinstance(v, float):
        return math.nan
    if isinstance(v, list):
        for i, x in enumerate(v):
            bad = _poison(x)
            if bad is not None:
                return [*v[:i], bad, *v[i + 1 :]]
    if isinstance(v, dict):
        for k, x in v.items():
            bad = _poison(x)
            if bad is not None:
                return {**v, k: bad}
    return None


@pytest.mark.parametrize("name", CASES)
def test_a_bad_record_is_refused_and_the_object_is_unchanged(name):
    make, _, live, _ = CASES[name]
    rec = _trained(name).state_dict()
    bad = [None, {}, [], {**rec, ("format" if name == "jepa" else "fmt"): "other.v0"}]
    for key, value in rec.items():
        if key in ("fmt", "format"):
            continue
        bad.append({k: v for k, v in rec.items() if k != key})
        if isinstance(value, list):
            bad.append({**rec, key: value[:-1]})
        if isinstance(value, int):
            bad.append({**rec, key: value + 1})  # another binding
        nan = _poison(value)
        if nan is not None:
            bad.append({**rec, key: nan})
    child = make()
    before = _bits(live(child))
    for r in bad:
        assert child.load_state_dict(r) is False, r
        assert _bits(live(child)) == before, r


def test_out_of_bounds_values_are_refused():
    attn = _trained("attention")
    rec = attn.state_dict()
    assert not LearnedAttention(8, n_bands=4).load_state_dict({**rec, "w": [9.0, 1.0, 1.0, 1.0]})
    assert not LearnedEVC().load_state_dict(
        {**_trained("control_value").state_dict(), "cost": -1.0}
    )


def test_integer_keys_survive_json():
    amyg = Amygdala()
    assert amyg.load_state_dict(json.loads(json.dumps(_trained("amygdala").state_dict())))
    assert sorted(amyg.w_exc) == sorted(amyg.w_inh) == [0, 7]
    nov = GeneralizingNovelty(n_bits=8, dim=10, seed=1)
    parent = _trained("novelty")
    assert nov.load_state_dict(json.loads(json.dumps(parent.state_dict())))
    assert nov._counts == parent._counts and all(type(k) is int for k in nov._counts)


def test_novelty_refuses_another_seed():
    child = GeneralizingNovelty(n_bits=8, dim=10, seed=2)
    assert not child.load_state_dict(_trained("novelty").state_dict())
    assert child._counts == {}


def test_jepa_binding_reward_head_buffers_and_deep_encoder():
    rec = _trained("jepa").state_dict()
    for other in (
        JepaWorldModel(ACTS[::-1], in_dim=8, latent_dim=4),  # action order
        JepaWorldModel(ACTS, in_dim=9, latent_dim=4),
        JepaWorldModel(ACTS, in_dim=8, latent_dim=4, reward_shaping=True),
    ):
        assert not other.load_state_dict(rec)
    with pytest.raises(RewardHeadNotSaved):
        JepaWorldModel(ACTS, in_dim=8, latent_dim=4, reward_shaping=True).state_dict()
    used = _trained("jepa")
    assert used.load_state_dict(rec) and used._buf == [] and used._prev is None
    deep = JepaWorldModel(ACTS, in_dim=8, latent_dim=4, seed=0)
    hid = [[_vec(8, 1), _vec(8, 2)], [0.1, 0.2]]
    deep.enc_hidden, deep.tgt_hidden = hid, hid
    deep.We = [_vec(2, i) for i in range(4)]
    deep.Wt = [row[:] for row in deep.We]
    served = JepaWorldModel(ACTS, in_dim=8, latent_dim=4, seed=1)
    assert served.load_state_dict(json.loads(json.dumps(deep.state_dict())))
    assert served.encode(_vec(8)) == deep.encode(_vec(8))


def _file_methods(source):
    """The retired defs present, and whether the record methods reach a file (plan 5.4)."""
    defs = {n.name: n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef)}
    opens = any(
        isinstance(n, ast.Call)
        and getattr(n.func, "id", getattr(n.func, "attr", ""))
        in ("open", "write_text", "write_bytes")
        for name in ("state_dict", "load_state_dict")
        for n in ast.walk(defs[name])
    )
    return sorted(set(defs) & {"save_weights", "load_weights"}), opens


def test_the_jepa_file_methods_are_retired():
    import snn_data_lake.faculties.jepa_world_model as mod

    with open(mod.__file__, encoding="utf-8") as f:
        assert _file_methods(f.read()) == ([], False)
    planted = (
        "def state_dict():\n open('x')\ndef load_state_dict():\n pass\ndef save_weights():\n pass"
    )
    assert _file_methods(planted) == (["save_weights"], True)


# ---- plan 7.4 item 1: one faulty store never stops the others ----------------------------------
# Child 1: flush six learned stores, learn more in all of them, plant a raise (affect) and a NaN
# (vis), flush again. Both flushes are read back from the lake.
_FLUSH = r"""
import json, math, os, sys
os.environ["NORD_HOME"] = sys.argv[1]
from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
from snn_data_lake.growth.growing_learner import GrowingLearner
from snn_data_lake.substrate.home import load_state
b = make_brain(seed=7, persist=True)
arm = b.brain.arm
n = 0
while (not arm.learner.n_units or not arm.q) and n < 400:
    b.tick(); n += 1
for attr in ("_vis_learner", "_aud_learner"):
    learner = GrowingLearner(vigilance=0.86, dim=3)
    learner.prototypes = [[1.0, 0.0, 0.0]]
    setattr(b, attr, learner)
b._affect_int.observe(0.9, 0.9)
b._ll.learn_task(0, b._ll_tasks[0]["train"]); b._ll_i = 1
ok1 = b._flush_prototypes()
first = load_state(PROTOTYPES_STATE)
arm.learner.prototypes[0][0] += 0.125
arm.q[next(iter(arm.q))][next(iter(arm.q[next(iter(arm.q))]))] += 0.125
b._aud_learner.prototypes[0][1] = 0.5
b._vis_learner.prototypes[0][1] = math.nan
b._ll_i = 2
def boom():
    raise RuntimeError("planted")
b._affect_int.state_dict = boom
ok2 = b._flush_prototypes()
second = load_state(PROTOTYPES_STATE)
note = b.state()["prototypes_restore"]
faults = [b._prototypes_flush_faults]
b._vis_learner.prototypes[0][1] = 0.0
del b._affect_int.state_dict
row = arm.q[next(iter(arm.q))]
good, act = dict(row), next(iter(row))
row[act] = math.nan
arm.learner.prototypes[0][0] += 0.125
b._flush_prototypes()
third = load_state(PROTOTYPES_STATE)
faults.append(b._prototypes_flush_faults)
row.update(good)
b._flush_prototypes()
faults.append(b._prototypes_flush_faults)
print("FLUSH " + json.dumps({"ok": [ok1, ok2], "first": first, "second": second, "third": third,
    "note": note, "faults": faults, "clean": b.state()["prototypes_restore"]}))
"""

# Child 2: restore that home with a planted raise on the affect load.
_RESTORE = r"""
import json, os, sys
os.environ["NORD_HOME"] = sys.argv[1]
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.faculties.affect_integrator import AffectIntegrator
def boom(self, d):
    raise RuntimeError("planted")
AffectIntegrator.load_state_dict = boom
b = make_brain(seed=7, persist=True)
out = {"arm": b.brain.arm.learner.n_units, "q": len(b.brain.arm.q),
       "vis": b._vis_learner.n_units, "aud": b._aud_learner.n_units,
       "ll": b._ll.n_units, "note": b.state()["prototypes_restore"]}
print("RESTORE " + json.dumps(out))
"""


@pytest.mark.parametrize("bad", [1e6, -0.01, 10**400])
@pytest.mark.parametrize("table", ["w_exc", "w_inh"])
def test_amygdala_refuses_a_weight_outside_its_bounds(table, bad):
    a, b = Amygdala(seed=0), Amygdala(seed=0)
    a.pair([1.0] * a.n)
    d = json.loads(json.dumps(a.state_dict()))
    assert b.load_state_dict(d) and b.threat([1.0] * b.n) > 0.0
    d[table]["0"][0] = bad
    before = b.state_dict()
    assert not b.load_state_dict(d) and b.state_dict() == before


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_one_faulty_store_never_stops_the_others_on_flush_or_restore():
    pytest.importorskip("torch")
    from test_p4b_restart_restore import _home, _run

    home = _home("faulty")
    got = _run(_FLUSH, home, "FLUSH")
    first, second = got["first"], got["second"]
    assert got["ok"] == [True, True], got["ok"]
    for k in ("affect", "vis"):
        assert second[k] == first[k] and first[k], f"{k} lost its last good record"
    for k in ("arm", "q", "aud", "lifelong"):
        assert second[k] != first[k], f"{k} was not written beside the faulty stores"
    assert "flush fault: ['vis', 'affect']" in got["note"], got["note"]
    # q's ids name the arm record written with it: a fault in q holds back all that share them
    assert all(got["third"][k] == second[k] for k in ("arm", "q")), "q was parted from its arm"
    same_ids = ["q", "arm", "arm_gains", "curiosity", "day_buffer"]
    assert got["faults"] == [["vis", "affect"], same_ids, []], got["faults"]
    assert got["clean"] is None, "a clean flush leaves no fault in the note"

    child = _run(_RESTORE, home, "RESTORE")
    assert all(child[k] for k in ("arm", "q", "vis", "aud", "ll")), child
    assert "refused: ['affect']" in child["note"] and "affect: planted" in child["note"], child
