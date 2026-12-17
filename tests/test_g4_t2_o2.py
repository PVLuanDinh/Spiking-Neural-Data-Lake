"""PC-X's O2 readout arm (SELECTIVE-GROWN-READOUT r2, sections 6, 10-12): reds R-SEL-0..R-SEL-6.

Fixture checks only. Learner-level checks use G4 dev seeds 10584-10591 (mechanics, as in
test_g4_t2_cascade), never the registered 10410-10417, the r6 dev block 10592-10599 or the
fixture block 10580-10583.
"""

import json
import pathlib
import random

import pytest

from snn_data_lake.instruments import g4_t2_cascade as x

ROOT = pathlib.Path(__file__).resolve().parents[1]
NULL = ROOT / "specs/022-unified-brain-arc/evidence/g4-t2-cascade/o2-null-1217/null-400k.json"
DEV = x.DEV_SEEDS


class _Fake:
    """The smallest learner the gate accepts (stack and naca OFF, a label list) behind a reader."""

    def __init__(self, n_labels=2, stack=None, naca=None):
        self.stack, self.naca = stack, naca
        self.responses = [f"L{k}" for k in range(n_labels)]


class _Reader:
    def __init__(self, unit):
        self.unit = unit

    def teach(self, turns, label):
        return None


def _gate(mode="o2", n_labels=2, turns=32, theta=x.O2_THETA, cap=1000, cls=x.O2Gate):
    reader = _Reader(_Fake(n_labels))
    return cls(reader, 0, mode, 1, theta=theta, cap_epochs=cap, turns_per_epoch=turns)


# ---- R-SEL-1: the planted XOR {p, q, AND} plus a decoy (G4-local, "not O2 5.1") ----
# Labels: 0 = same (x == y), 1 = differ. p fires on x, q on y, AND on x & y, the decoy on a
# fair coin. The learner's pred (model): before any adoption it answers 0; once AND is adopted
# on label 0 it answers 0 when AND fires and 1 otherwise. Predicted order, written before
# running (section 11 (f)): AND earns first; p and q earn in an extension round or are pruned
# (both reported); the decoy never earns.
P, Q, AND, DECOY = 0, 1, 2, 3
ATTEMPT = 640  # taught turns an attempt: after the warm-up (256) every first window closes


def _xor_run(cls=x.O2Gate, mode="o2", seed=0, attempts=4):
    g = _gate(mode, cls=cls, turns=ATTEMPT)
    for uid in (P, Q, AND, DECOY):
        g.admit(uid)
    rng = random.Random(seed)
    for _ in range(attempts):
        for _ in range(ATTEMPT):
            a, b = rng.random() < 0.5, rng.random() < 0.5
            spikes = {P: a, Q: b, AND: a and b, DECOY: rng.random() < 0.5}
            target = int(a != b)
            pred = (0 if spikes[AND] else 1) if g.units[AND]["earned"] == [0] else 0
            g.turn(spikes, target, pred)
        g.review()
    return g


class _TargetOnly(x.O2Gate):
    """The mutant (section 12 (f)): the trace with e replaced by the target indicator alone
    (no -pred term, no centring). It must fail R-SEL-1's decoy line or its order line."""

    def _signal(self, target, pred):
        e, _ = super()._signal(target, pred)
        return e, [float(k == target) for k in range(self.n_labels)]


def _order_holds(g):
    first = g.reviews[0]
    return (
        first["adopted"] == [AND]
        and g.units[AND]["earned"] == [0]
        and all(g.units[u]["state"] in ("adopted", "pruned") for u in (P, Q))
        and g.units[DECOY]["state"] != "adopted"
        and all(DECOY not in r["adopted"] for r in g.reviews)
    )


FIXTURES = range(200)  # synthetic coin streams, not seeds of any block


def test_r_sel_1_xor_and_earns_first_and_the_decoy_never():
    # stated before the r6 run: the order holds on >= 0.9 of the fixtures (a fully informative
    # unit's power at window close is a rate, not a certainty); the decoy never earns, and p
    # and q never earn before AND
    runs = [_xor_run(seed=s) for s in FIXTURES]
    assert sum(_order_holds(g) for g in runs) >= 180
    for g in runs:
        assert g.units[DECOY]["state"] != "adopted"
        assert not {P, Q, DECOY} & set(g.reviews[0]["adopted"])
        if g.reviews[0]["adopted"] == [AND]:
            assert {P, Q, DECOY} <= set(g.reviews[0]["extended"])  # extended because AND adopted


def test_r_sel_1_the_target_only_mutant_fails():
    assert sum(_order_holds(_xor_run(cls=_TargetOnly, seed=s)) for s in FIXTURES) == 0


# ---- R-SEL-2: the null bound behind theta ----
def test_r_sel_2_theta_is_the_committed_null_and_every_bound_holds():
    d = json.loads(NULL.read_text())
    assert d["theta"] == x.O2_THETA and d["N"] == 400_000 and d["conf"] == 0.99
    assert (d["T"], d["W"], d["windows"], d["n_min"]) == (x.O2_T, x.O2_W, x.O2_WINDOWS, x.O2_T)
    assert d["P_max"] == pytest.approx(0.01 / (9 * 3))
    assert len(d["runs"]) == 16 and all(r["cp99_upper"] <= d["P_max"] for r in d["runs"])


def test_r_sel_2_the_gate_trace_earns_no_independent_decoy():
    # the gate's own trace on 300 label-independent decoys at spike rate 1/2, start configuration
    g = _gate(n_labels=2, turns=64)
    for uid in range(300):
        g.admit(uid)
    rng = random.Random(7)
    for _ in range(3):
        for _ in range(2 * x.O2_W * 2):
            g.turn({u: rng.random() < 0.5 for u in range(300)}, int(rng.random() < 0.5), 0)
        g.review()
    assert sum(u["state"] == "adopted" for u in g.units.values()) == 0


# ---- R-SEL-3: refused on a stack-ON or naca-ON learner, and with unfrozen values ----
def test_r_sel_3_refuses_stack_or_naca_on_and_unfrozen_values():
    for fake in (_Fake(stack=object()), _Fake(naca=object())):
        with pytest.raises(x.O2Refused):
            x.O2Gate(_Reader(fake), 0, "o2", 1, theta=0.3, cap_epochs=5, turns_per_epoch=32)
    for theta, cap in ((None, 5), (0.3, None), (0, 5), (0.3, 0), (1, 5), (0.3, 5.0)):
        with pytest.raises(x.O2Refused):
            x.O2Gate(_Reader(_Fake()), 0, "o2", 1, theta=theta, cap_epochs=cap, turns_per_epoch=32)
    with pytest.raises(x.O2Refused):
        x.O2Gate(_Reader(_Fake()), 0, "naive", 1, theta=0.3, cap_epochs=5, turns_per_epoch=32)
    with pytest.raises(x.O2Refused):
        x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout="O2")


def test_r_sel_3_a_counted_o2_row_refuses_while_the_cap_is_unfrozen():
    if x.O2_CAP_EPOCHS is not None:
        pytest.skip("the epoch cap is frozen")
    with pytest.raises(x.O2Refused):
        x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout="o2")


# ---- R-SEL-4: only g4_t2_cascade reaches the arm (static scan) ----
def test_r_sel_4_no_other_src_module_reaches_the_o2_arm():
    hits = []
    for f in (ROOT / "src").rglob("*.py"):
        text = f.read_text(encoding="utf-8")
        if any(s in text for s in ("O2Gate", '"o2_sham"', '"o2_permsham"', 'readout="o2"')):
            hits.append(f.relative_to(ROOT).as_posix())
    assert hits == ["src/snn_data_lake/instruments/g4_t2_cascade.py"]


# ---- R-SEL-5: the counted sham is label-blind ----
def test_r_sel_5_the_turn_shift_sham_earns_nothing_on_the_xor_fixture():
    for s in FIXTURES:
        assert not any(r["adopted"] for r in _xor_run(mode="o2_sham", seed=s).reviews)


def test_r_sel_5_the_sham_pairs_turn_i_error_with_turn_i_plus_lag_spike_of_the_same_epoch():
    seen = []

    class _Spy(x.O2Gate):
        def _trace(self, spikes, target, pred):
            seen.append((spikes["s"], target, pred))

    g = _gate("o2_sham", turns=8, cls=_Spy)
    for i in range(8):
        g.turn({"s": i}, i % 2, 100 + i)
        assert seen == [] or i == 7
    assert seen == [((i + g.lag) % 8, i % 2, 100 + i) for i in range(8)]
    seen.clear()
    g = _gate("o2_permsham", turns=8, cls=_Spy)
    for i in range(8):
        g.turn({"s": i}, i, 100 + i)
    assert seen == [(i, (i + g.lag) % 8, 100 + i) for i in range(8)]
    assert 1 <= g.lag <= 7


# ---- R-SEL-0 and R-SEL-6 on a real learner ----
def test_r_sel_0_readout_none_is_todays_row():
    a = x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1)
    b = x.run_cell(DEV[0], "PORT", x.planted_record(), budget=1, epochs=1, readout=None)
    assert a == b and not {"o2", "attempts", "blocked_attempts"} & set(a)


def test_r_sel_6_o2_state_never_reaches_the_learner_state():
    from snn_data_lake.readout import taught_problems as tp

    plain = tp.canonical_incumbent(DEV[0])
    plain.stack = None
    learner = tp.canonical_incumbent(DEV[0])
    learner.stack = None
    reader = tp.Reader(learner)
    g = x.O2Gate(reader, 0, "o2", DEV[0], theta=0.3, cap_epochs=5, turns_per_epoch=32)
    g.admit(0)
    g.units[0]["earned"] = [1]
    assert reader.teach == g._teach and type(reader).teach is not g._teach  # this reader only
    assert "teach" not in vars(tp.Reader(plain)) and "interact" not in vars(learner)
    from types import SimpleNamespace

    turn = [SimpleNamespace(text="hello there", label=None)]
    reader.teach(turn, learner.responses[0])
    tp.Reader(plain).teach(turn, plain.responses[0])
    a, b = learner.state_dict(), plain.state_dict()
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_o2_cell_runs_end_to_end_with_fixture_values():
    r = x.run_cell(
        DEV[0],
        "PORT",
        x.planted_record(),
        budget=1,
        epochs=1,
        readout="o2",
        o2_theta=0.3,
        o2_cap_epochs=1,
    )
    o2 = r["o2"]
    assert o2["o2_label"] == x.O2_LABEL and o2["readout"] == "o2" and o2["admitted"] == 1
    assert r["attempts"] >= 1 and r["blocked_attempts"] == r["attempts"] - 1
    assert o2["adopted"] + o2["pruned"] + o2["on_probation"] == 1
