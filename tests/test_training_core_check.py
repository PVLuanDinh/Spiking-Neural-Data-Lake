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
                        if f == "the step from numpy's exp":
                            new = old + d * (0.06 * float(np.exp(-1.0 / 8.0)))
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
        f, m, out = self.fault, c["meta"], np.zeros_like(c["mask"])
        add = plain if f in ("a plain sum over a unit's inputs", "plain sums") else sum

        def psp(dt):
            exp = np.exp if f == "a unit's drive from numpy's exp" else math.exp
            return float(exp(-dt / m["tau"])) if dt > 0 else 0.0

        for t, ranks in enumerate(c["ranks"].tolist()):
            phi = []
            for u, w in enumerate(c["unit_w"].tolist()):
                last, theta = int(c["unit_window"][u]), c["unit_threshold"][u]
                hit = None
                for k in range(1, last + (f != "the last step missing")):
                    d = add([x * psp(k - r) for x, r in zip(w, ranks, strict=True) if x != 0.0])
                    if d > theta or (d == theta and f != "> at a unit's threshold"):
                        hit = k
                        break
                flat = c["unit_flat"][u] and f != "the pulse not equal"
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
    assert (counts["lesson_cases"], counts["forward_cases"]) == (1000, 1000)


@pytest.mark.parametrize(
    "fault",
    [
        "plain sums",
        "float32 weights",
        "fused multiply-add",
        "the step from numpy's exp",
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
        "the pulse not equal",
        "a late equal pulse delivered",
        "a plain feed sum",
        "a unit's drive from numpy's exp",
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


def test_a_core_that_changes_its_inputs_is_caught(taught):
    class Writes(Core):
        def lessons(self, w, *rest):
            out = super().lessons(w, *rest)
            w += 1.0
            return out

    with pytest.raises(tcc.Different, match="INPUT"):
        tcc.judge(Writes(), taught[0][:5])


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
