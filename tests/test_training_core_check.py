"""The training core's judge (evidence/training-core-same-answers-RULE-1227.md section 4): a second,
separately written exact core passes, and every planted fault is caught."""

import math
from fractions import Fraction

import numpy as np
import pytest

from snn_data_lake.instruments import training_core_check as tcc


def plain(terms):
    v = 0.0
    for x in terms:
        v += x
    return v


def exp_off(x):
    """One last place too high; numpy's exp is math.exp itself on a machine without AVX-512."""
    return math.nextafter(math.exp(x), math.inf)


class Core:
    """The lesson loop and the forward pass written again from the rule, with one fault to plant."""

    def __init__(self, fault=None):
        self.fault, self.kept = fault, None

    def lessons(self, w, mask, order, target, length, step, c, m_r, band):
        f, out = self.fault, w.copy()
        answer, up, down = (np.full(order.shape, v, np.int8) for v in (-1, 0, -1))
        add = math.fsum if f != "plain sums" else plain
        for b in range(len(w)):
            rows = (
                w[b].tolist()
                if f != "weights kept from the last call" or self.kept is None
                else self.kept
            )
            if f == "weights kept from the last call" and len(rows[0]) != w.shape[2]:
                rows = w[b].tolist()
            todo = order[b, : length[b] if f != "padding taught" else None].tolist()
            if f == "two lessons swapped" and len(todo) > 1:
                todo[0], todo[1] = todo[1], todo[0]
            for s, t in enumerate(todo):
                on = np.flatnonzero(mask[b - 1 if f == "a neighbour's mask" else b, t]).tolist()
                if not on:  # only a wrong neighbour or padding gets here
                    continue
                z, y = [add([r[i] * c[b] for i in on]) for r in rows], int(target[b, t])
                a = z.index(max(z))
                if f == "exact sums only within 1e-14":
                    rough = [plain([r[i] * c[b] for i in on]) for r in rows]
                    top = sorted(rough)
                    if top[-1] - top[-2] > 1e-14:
                        z, a = rough, rough.index(max(rough))
                if f == "ties to the higher label":
                    a = len(z) - 1 - z[::-1].index(max(z))
                lead, need = z[y] - max(v for i, v in enumerate(z) if i != y), m_r[b] * len(on)
                right = a == y and (lead > need if f == "> at the margin" else lead >= need)
                if f == "an exact difference":
                    exact = [sum(Fraction(r[i] * c[b]) for i in on) for r in rows]
                    a = exact.index(max(exact))
                    rest = max(v for i, v in enumerate(exact) if i != y)
                    right = a == y and exact[y] - rest >= Fraction(m_r[b]) * len(on)
                if s < order.shape[1]:
                    answer[b, s], up[b, s], down[b, s] = a, not right, -1 if a == y else a
                if right:
                    continue
                before = rows[y][:]
                for label, d in [(y, 1.0)] + ([(a, -1.0)] if a != y else []):
                    for i in range(len(rows[label])) if f == "silent lines taught" else on:
                        old = rows[label][i]
                        new = old + d * step[b]
                        if f == "the step from an exp one last place off":
                            new = old + d * (0.06 * exp_off(-1.0 / 8.0))
                        if f == "fused multiply-add":
                            new = math.fma(0.06 * d, math.exp(-1.0 / 8.0), old)
                        cap = band[b] if f == "a hard cap" else max(band[b], abs(old))
                        if abs(new) > cap and f != "no cap":
                            new = math.copysign(cap, new)
                        rows[label][i] = float(np.float32(new)) if f == "float32 weights" else new
                if f == "taught told by movement":
                    up[b, s] = rows[y] != before
            out[b], self.kept = rows, rows
        return out, answer, up, down

    def forward(self, cases):
        return [self._one(c) for c in cases]

    def _one(self, c):
        f, m, out = self.fault, c["meta"], np.zeros(c["base"].shape, np.uint8)
        add = plain if f in ("a plain sum over a unit's inputs", "plain sums") else sum

        def psp(dt):
            exp = exp_off if f == "a unit's drive from an exp one last place off" else math.exp
            return float(exp(-dt / m["tau"])) if dt > 0 else 0.0

        for t, ranks in enumerate(c["ranks"].tolist()):
            phi = []
            for u, w in enumerate(c["unit_w"].tolist()):
                last, theta = int(c["unit_window"][u]), c["unit_threshold"][u]
                if f == "a window of 15 for all":
                    last = 15
                if not c["unit_active"][u] and f != "a silenced unit heard":
                    phi.append(0.0)
                    continue
                hit = None
                for k in range(1, last + (f != "the last step missing")):
                    d = add([x * psp(k - r) for x, r in zip(w, ranks, strict=True) if x != 0.0])
                    if d > theta or (d == theta and f != "> at a unit's threshold"):
                        hit = k
                        break
                flat = (
                    c["unit_flat"][0 if f == "unit 0's pulse for all" else u]
                    and f != "the pulse not equal"
                )
                p = 0.0 if hit is None else psp(m["t_post_g"] - hit)
                late = f == "a late equal pulse delivered" and hit is not None
                phi.append(1.0 if flat and (p > 0.0 or late) else p)
            terms = [[] for _ in range(out.shape[1])]
            for line, u, v in zip(c["feed_line"], c["feed_unit"], c["feed_value"], strict=True):
                if phi[u]:
                    terms[line].append(float(v) * phi[u])
            total = plain if f in ("a plain feed sum", "plain sums") else lambda x: sum(x, 0.0)
            fed = np.array([total(x) for x in terms])
            x = m["g"] * (c["base"][t] + fed) * 2 ** m["frac_bits"]
            q = np.ceil(x - 0.5) if f == "a half rounded down" else np.rint(x)
            out[t] = q >= m["pool_threshold"] * 2 ** m["frac_bits"]
        return out


@pytest.fixture(scope="module")
def taught():
    return tcc.made_up()


@pytest.fixture(scope="module")
def fed():
    return tcc.made_up_forward()


def test_the_made_up_sets_hold_enough_of_every_choice(taught, fed):
    kinds = tcc.thin(taught[1] | fed[1])
    assert set(kinds) == set(tcc.LESSON_KINDS + tcc.FORWARD_KINDS)
    with pytest.raises(tcc.Refused, match="THIN"):
        tcc.thin(kinds | {"margin: exact": 99})


def test_a_second_exact_core_passes(taught, fed):
    counts = tcc.judge(Core(), taught[0] + fed[0])
    assert counts["recorded_attempts"] == 0 and counts["largest"] == {
        "units": 20,
        "lines": 256,
        "active lines": 128,
        "labels": 6,
        "texts": 8,
        "lessons": 30,
        "brains per lesson batch": 32,
        "brains per forward batch": 32,
    }
    assert (counts["lesson_cases"], counts["forward_cases"]) == (2000, 1000)


@pytest.mark.parametrize(
    "fault",
    [
        "plain sums",
        "exact sums only within 1e-14",
        "float32 weights",
        "fused multiply-add",
        "the step from an exp one last place off",
        "ties to the higher label",
        "> at the margin",
        "an exact difference",
        "no cap",
        "a hard cap",
        "a neighbour's mask",
        "two lessons swapped",
        "padding taught",
        "silent lines taught",
        "weights kept from the last call",
        "taught told by movement",
    ],
)
def test_a_planted_lesson_fault_is_caught(taught, fault):
    with pytest.raises(tcc.Different):
        tcc.judge(Core(fault), taught[0])


@pytest.mark.parametrize(
    "fault",
    [
        "a plain sum over a unit's inputs",
        "> at a unit's threshold",
        "the last step missing",
        "a window of 15 for all",
        "unit 0's pulse for all",
        "a silenced unit heard",
        "the pulse not equal",
        "a late equal pulse delivered",
        "a plain feed sum",
        "a unit's drive from an exp one last place off",
        "a half rounded down",
    ],
)
def test_a_planted_forward_fault_is_caught(fed, fault):
    with pytest.raises(tcc.Different):
        tcc.judge(Core(fault), fed[0])


def test_a_core_for_equal_pulse_units_only_gets_a_full_set_of_its_own():
    cases, kinds = tcc.made_up_forward(equal_pulse_only=True)
    assert len(tcc.thin(kinds)) == len(tcc.FORWARD_KINDS) and all(
        c["unit_flat"].all() for c in cases
    )
    assert tcc.judge(Core(), cases)["forward_cases"] == 1000
    with pytest.raises(tcc.Different):
        tcc.judge(Core("a late equal pulse delivered"), cases)


def test_a_core_that_changes_its_inputs_is_caught(taught, fed):
    class Writes(Core):
        def lessons(self, w, *rest):
            out = super().lessons(w, *rest)
            w += 1.0
            return out

        def forward(self, cases):
            out = super().forward(cases)
            cases[0]["base"] += 1.0
            return out

    for cases in (taught[0][:5], fed[0][:5]):
        with pytest.raises(tcc.Different, match="INPUT"):
            tcc.judge(Writes(), cases)


def test_a_core_is_never_handed_an_answer(fed):
    seen = {}

    class Looks(Core):
        def forward(self, cases):
            seen.update(cases[0])
            return super().forward(cases)

    tcc.judge(Looks(), fed[0][:2])
    assert set(seen) == {*tcc.FORWARD_INPUTS, "meta"}
    assert set(seen["meta"]) == set(tcc.FORWARD_CONSTANTS)


def test_only_exposed_seeds_are_recorded_and_an_empty_judgement_is_refused(taught):
    with pytest.raises(tcc.Refused, match="SEED"):
        tcc.record("gf.mid", 9354, "bare")
    with pytest.raises(tcc.Refused, match="NOTHING"):
        tcc.judge(object(), taught[0][:5])


def test_a_saved_case_reads_back_byte_for_byte(taught, tmp_path):
    case = taught[0][0] | {"meta": {}, "state0": {}, "state1": {}}
    back = tcc.load(tcc.save(case, tmp_path))
    assert set(back) == set(case)
    for k in ("w0", "w1", "mask", "order", "gap"):
        assert back[k].tobytes() == case[k].tobytes() and back[k].dtype == case[k].dtype


def test_a_recording_hands_the_engine_its_own_answer_back(monkeypatch):
    from types import SimpleNamespace as N

    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.readout.event_code import EventCodeLearner
    from snn_data_lake.readout.posed_problem import PosedActor

    monkeypatch.setattr(PosedActor, "_effect_read_teach", lambda *a: "b")
    learner = EventCodeLearner(["a", "b"], 2)
    learner.neurons[0].w, learner.neurons[1].w = [1.0, 1.0], [0.0, 0.0]  # right: nothing is to move
    actor = N(reader=N(learner=learner), factory={"m_r": 0.0}, state_dict=dict)
    value = {"problem_id": "p", "op": "teach", "turns": [["text", "probe", "a"]]}
    got = []

    def attempt(adapter, epochs):  # the wrapped teaching step is what an attempt calls
        got.append(PosedActor._effect_read_teach(actor, value, 1, [1, 0], (1,), {}, 8.0, {}, None))
        raise tcc._Stop

    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", attempt)
    adapter = N(problem=N(id="p"), _require_engine=lambda: (None, actor))
    with tcc._watch("p", 1, []), pytest.raises(tcc._Stop):
        CanonicalGrowthAdapter.attempt(adapter, 1)
    assert got == ["b"]
