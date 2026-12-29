# distinct-from: instruments/growth_confirm.py -- that asks whether growth helps; this asks whether a faster training core gives the engine's own bytes.
"""Does a new training core give the same answers as today's engine? (specs/022-unified-brain-arc/evidence/
training-core-same-answers-RULE-1227.md.) "Same" is byte-identical: one differing byte is a fail.

`record`   one attempt of the engine, as it is: start state, lesson order, masks, answers, end weights. Exposed seeds only.
`made_up`  small brains run by the engine's own code, with every kind of choice at and beside its tie; `thin` refuses a
           set that holds too few of any kind.
`judge`    a core against both, alone, in batches, cut in two, and twice.

A core is an object with
  lessons(w, mask, order, target, length, step, c, m_r, band) -> (w1, answer, up, down, gap)
    w      f64 [B, L, n]   mask u8 [B, T, n]   order i32 [B, S]   target i32 [B, T]   length i32 [B]
    step, c, m_r, band     f64 [B]: lr*e of one deposit, the spike kernel, the margin per active line, the weight cap
    answer i8 [B, S]: the answer before the lesson    up i8: 1 if the target was strengthened, else 0
    down   i8: the label weakened, or -1              gap f64: the smallest distance to a tie, reported only
    (lessons at or past `length` read -1, 0, -1)
  forward(cases) -> one mask u8 [T, n] per case, side by side in one batch. Keys of a case: `_case`, "forward".
  A case handed to `forward` holds only `FORWARD_INPUTS` and the constants in "meta", never an answer.
A core may have one of the two.

NOT judged here, though the rule asks for them: first-spike steps, the exam's answers, and every saved field but the
reader's weights. "SAME" never covers them.

`--record PROBLEM --seed N --units bare|few|many --out DIR` records; `--judge MODULE:NAME --cases DIR` judges; bare is
the self-check."""

import argparse
import contextlib
import importlib
import json
import math
import random
import sys
import time
import zlib
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

#: Every design choice of the growth work was made on these; no other seed is ever recorded here
EXPOSED = range(9900, 9908)
ARMS = {"bare": "bare", "few": "learned", "many": "start"}
MADE_UP = 1000
#: Rule section 4: at least this many of each kind of choice in a made-up set
ENOUGH = 100
NEAR = 1e-9  # the guard's floor
#: All that `forward` is given of a case, besides these constants of its "meta"
FORWARD_INPUTS = ("ranks", "unit_w", "unit_threshold", "unit_window", "unit_active", "unit_flat",
                  "feed_line", "feed_unit", "feed_value", "base")  # fmt: skip
FORWARD_CONSTANTS = ("tau", "t_post_g", "g", "frac_bits", "pool_threshold")
LESSON_KINDS = (
    "label: exact tie",
    "label: near tie",
    "label: a plain sum picks another",
    "margin: exact",
    "margin: near, over",
    "margin: near, under",
    "band: capped",
    "wide: exact tie",
    "wide: near tie",
    "wide: a plain sum is over 1e-14 off and picks another",
    "wide: margin, near or exact",
    "wide: a plain margin decides otherwise",
)
WIDE = 64  # active lines from here on count as wide: real brains reach about 110
FORWARD_KINDS = (
    "unit: exact",
    "unit: near, over",
    "unit: near, under",
    "unit: a plain sum decides otherwise",
    "line: exact half",
    "line: near, over",
    "line: near, under",
    "line: a plain feed sum decides otherwise",
)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "EngineCore.lessons": (
        "NOT_A_RULE",
        "Calls the engine's own learner and teaching step on given masks; holds no rule of its own.",
    ),
    "made_up": ("NOT_A_RULE", "Draws random test brains and asks EngineCore for their answers."),
}


class Refused(ValueError):
    """Refused by name."""


class Different(AssertionError):
    """The first byte that is not the engine's."""


# ---- the engine's own learner as a core ---------------------------------------------------------------


class EngineCore:
    """The engine's reader and its teaching step (`MarginTeacher`: one body with the posed path), brain by brain."""

    def __init__(self):
        self.kinds = Counter()

    def lessons(self, w, mask, order, target, length, step, c, m_r, band):
        from snn_data_lake.readout.event_code import EventCodeLearner
        from snn_data_lake.readout.posed_problem import MarginTeacher

        shape = order.shape
        w1, gap = np.array(w, dtype=np.float64), np.full((*shape, 2), np.inf)
        answer, up, down = (np.full(shape, v, np.int8) for v in (-1, 0, -1))
        for b in range(shape[0]):
            learner = EventCodeLearner([str(k) for k in range(w.shape[1])], w.shape[2])
            n0 = learner.neurons[0]
            if step[b] != n0.lr * 1.0 * (n0.a_plus * math.exp(-1.0 / n0.tau_plus)):
                raise Refused("STEP: not the engine reader's own deposit")
            if c[b] != learner.kernel:
                raise Refused("KERNEL: not the engine reader's own")
            for neuron, row in zip(learner.neurons, w[b], strict=True):
                neuron.w = [float(x) for x in row]
            teacher = MarginTeacher(learner, cap=int(length[b]) or 1)
            teacher.m_r, learner._g9_reader_band = float(m_r[b]), float(band[b])
            xs = [[float(v) for v in row] for row in mask[b]]
            for s in range(int(length[b])):
                t = int(order[b, s])
                y, k = int(target[b, t]), int(mask[b, t].sum())
                drives, need = learner._label_drives(learner.encode(xs[t])), float(m_r[b]) * k
                gap[b, s] = gaps = tie_gaps(drives, y, need)
                self._count(learner, mask[b, t], drives, y, gaps)
                clipped = learner._g9_reader_clipped
                a = int(teacher.teach_one(xs[t], str(y)))
                self.kinds["band: capped"] += learner._g9_reader_clipped > clipped
                answer[b, s] = a
                up[b, s], down[b, s] = not (a == y and gaps[1] >= 0.0), -1 if a == y else a
            w1[b] = [n.w for n in learner.neurons]
        return w1, answer, up, down, gap

    def _count(self, learner, mask, drives, y, gaps):
        (lead, over), k, kinds = gaps, int(mask.sum()), self.kinds
        near = max(
            NEAR, guard(k, learner.kernel * max(max(map(abs, n.w)) for n in learner.neurons))
        )
        top, wide = drives.index(max(drives)), k >= WIDE
        asked = top == y and abs(over) < near  # only a right answer is asked for its margin
        if lead >= near and not asked:
            return
        plain = []
        for n in learner.neurons:
            v = 0.0
            for i in np.flatnonzero(mask).tolist():
                v += n.w[i] * learner.kernel
            plain.append(v)
        other = plain.index(max(plain)) != top
        kinds["label: exact tie"] += lead == 0.0
        kinds["label: near tie"] += 0.0 < lead < near
        kinds["label: a plain sum picks another"] += lead < near and other
        kinds["wide: exact tie"] += wide and lead == 0.0
        kinds["wide: near tie"] += wide and 0.0 < lead < near
        kinds["wide: a plain sum is over 1e-14 off and picks another"] += (
            wide and lead < near and other and tie_gaps(plain, y, 0.0)[0] > 1e-14
        )
        if asked:
            kinds["margin: exact"] += over == 0.0
            kinds["margin: near, over"] += over > 0.0
            kinds["margin: near, under"] += over < 0.0
            kinds["wide: margin, near or exact"] += wide
            need = drives[y] - max(_others(drives, y)) - over
            kinds["wide: a plain margin decides otherwise"] += wide and (
                (tie_gaps(plain, y, need)[1] >= 0.0) != (over >= 0.0)
            )


def _others(drives, y):
    return [v for i, v in enumerate(drives) if i != y]


def tie_gaps(drives, y, need):
    """A lesson's two choices: the top label's lead over the next, and the target's lead over the rest less `need`."""
    top = sorted(drives, reverse=True)
    return top[0] - top[1], drives[y] - max(_others(drives, y)) - need


def guard(k, biggest):
    """The rule's section 3: a choice nearer to its tie than this must be redone with exact sums."""
    return 4.0 * k * k * 2.0**-53 * biggest


# ---- cases --------------------------------------------------------------------------------------------


def _constants():
    from snn_data_lake.readout.event_code import EventCodeLearner

    n = EventCodeLearner(["a", "b"], 2)
    e = n.neurons[0]
    return n.lr * 1.0 * (e.a_plus * math.exp(-1.0 / e.tau_plus)), n.kernel


def _exact_margin(drives, y, k):
    """The per-line margin that makes `lead >= m * k` an exact equality, or None."""
    lead = drives[y] - max(_others(drives, y))
    m = lead / k
    for x in (m, math.nextafter(m, 0.0), math.nextafter(m, math.inf)):
        if lead > 0.0 and x * k == lead:
            return x
    return None


def _drives(w, mask):
    from snn_data_lake.readout.event_code import EventCodeLearner

    probe = EventCodeLearner([str(k) for k in range(len(w))], w.shape[1])
    for neuron, row in zip(probe.neurons, w, strict=True):
        neuron.w = [float(x) for x in row]
    return probe._label_drives(probe.encode([float(v) for v in mask]))


def made_up(count=MADE_UP, seed=1227):
    """(`count` small brains and as many `wide` ones with the engine's end weights, how many choices of each kind they
    hold). A wide one has 256 lines, up to 128 of them active, and weights up to the cap, as real brains do. The first lesson
    of each holds its kind's choice: two labels whose weights are one list in two orders tie exactly under the
    engine's sums and seldom under a plain one."""
    rng, (step, c), out, oracle = random.Random(seed), _constants(), [], EngineCore()
    for j in range(2 * count):
        wide = j >= count
        kind = (
            "tied",
            "near",
            "margin",
            "tied" if wide else "band",
            "near",
            "margin" if wide else "plain",
        )[j % 6]
        n_lab, n = rng.randint(2, 6), 256 if wide else rng.choice((4, 16, 33, 64))
        texts, lessons = rng.randint(2, 8), rng.randint(1, 8 if wide else 30)
        mask = np.zeros((texts, n), np.uint8)
        for t in range(texts):  # one-line masks included
            mask[t, rng.sample(range(n), rng.choice((1, 1 + n // 8, n // 2)))] = 1
        w = np.array([[0.3 + rng.uniform(-0.05, 0.05) for _ in range(n)] for _ in range(n_lab)])
        target = [rng.randrange(n_lab) for _ in range(texts)]
        order = [rng.randrange(texts) for _ in range(lessons)]
        m_r, band, first = 0.06 * c * c, 4.0, order[0]
        if wide:
            mask[first] = 0
            mask[first, rng.sample(range(n), rng.randint(WIDE, 128))] = 1
            w = np.array([[rng.uniform(-3.7, 3.7) for _ in range(n)] for _ in range(n_lab)])
        if kind in ("tied", "near"):
            if not wide:
                mask[first] = 0
                mask[first, rng.sample(range(n), max(2, n // 2))] = 1
            on = np.flatnonzero(mask[first]).tolist()
            a, b = rng.sample(range(n_lab), 2)
            if wide:  # the two highest: their inputs lean to the top
                w[a, on] = [rng.uniform(-1.0, 3.7) for _ in on]
            else:
                w[[a, b]] += 0.2
            w[b, on] = w[a, rng.sample(on, len(on))]
            if kind == "near":
                for i in rng.sample(on, 2):
                    if wide:  # one rounding step of a weight is lost in a drive this large
                        w[b, i] += rng.choice((-1.0, 1.0)) * 10.0 ** rng.uniform(-14.0, -12.0)
                    else:
                        w[b, i] = math.nextafter(w[b, i], rng.choice((0.0, 1.0)))
        elif kind == "margin":  # the lead is the margin itself, or one rounding step beside it
            d = _drives(w, mask[first])
            target[first] = d.index(max(d))
            exact = _exact_margin(d, target[first], int(mask[first].sum()))
            if exact is None and wide:  # no margin per line gives an equality: the closest one
                exact = tie_gaps(d, target[first], 0.0)[1] / int(mask[first].sum())
            if exact is not None:
                m_r = (exact, math.nextafter(exact, 0.0), math.nextafter(exact, 1.0))[j // 6 % 3]
        elif kind == "band":  # some start past the cap, some reach it
            band = 0.33
            w[:, :: rng.randint(2, 4)] *= -1.0
        case = {
            "name": f"made-up-{seed}-{j}-{kind}",
            "w0": w,
            "mask": mask,
            "order": np.array(order, np.int32),
            "target": np.array(target, np.int32),
            "step": step,
            "c": c,
            "m_r": m_r,
            "band": band,
        }
        w1, answer, up, down, gap = oracle.lessons(*batch([case]))
        case |= {"w1": w1[0], "answer": answer[0], "up": up[0], "down": down[0], "gap": gap[0]}
        out.append(case)
    return out, {k: int(oracle.kinds[k]) for k in LESSON_KINDS}


def _nudged(f, x, goal, tries=64):
    """`x` moved by rounding steps until f(x) == goal, or the closest reached; f grows or falls with x."""
    best = x
    for _ in range(tries):
        if f(x) == goal:
            return x
        up = (f(x) < goal) == (f(x + 1e-9) > f(x))
        x = math.nextafter(x, math.inf if up else -math.inf)
        if abs(f(x) - goal) < abs(f(best) - goal):
            best = x
    return best


def made_up_forward(count=MADE_UP, seed=1228, pool_seed=EXPOSED[0], equal_pulse_only=False):
    """(`count` brains' units and feeds with the masks the engine's own `_turn_features` gives, the count of each kind).
    Half have unit thresholds at a step's own drive or one rounding step off it; half have pool lines whose fed drive
    lands on the half that decides `rint` to the threshold, or beside it. Each unit has
    its own window, its own pulse (all of them equal for a core that covers no other) and may be silenced."""
    from types import SimpleNamespace

    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.growth.grown_code import GrownUnit, _drive, _psp, segment_psp
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.reservoir.recurrent_pool import N_IN, drive

    rng, kinds, out = random.Random(seed), Counter(), []
    pool, tau = make_reservoir(pool_seed), 8.0
    half = 2.0**pool.frac_bits * pool.THR - 0.5  # rint(x) reaches the threshold from here on
    scale = pool.g * 2**pool.frac_bits
    for j in range(count):
        kind, flat = ("unit", "line")[j % 2], set()
        t_post = (6, 54)[
            j // 4 % 2
        ]  # at 6 a late first spike delivers nothing, at 54 every step does
        texts = [
            " ".join(f"w{rng.randrange(10**6)}" for _ in range(rng.randint(2, 5))) for _ in range(2)
        ]
        ranks = [ip.ranks(t) for t in texts]
        units = []
        for u in range(rng.randint(2, 9) if j % 3 else rng.randint(10, 20)):
            window = rng.choice((3, 4, 9, 15, 24, 53))
            if equal_pulse_only or rng.random() < 0.5:
                flat.add(u)
            w = [rng.uniform(-0.2, 1.0) if rng.random() < 0.5 else 0.0 for _ in ranks[0]]
            unit = GrownUnit(u, tuple(w), 1.0, window, 1, (0.0,), active=rng.random() < 0.9)
            seen = [_drive(unit, ranks[0], tau, t) for t in range(1, window + 1)]
            at = rng.randrange(window)
            theta = max(max(seen[: at + 1]), 1e-3)
            units.append(replace(unit, threshold=(theta, math.nextafter(theta, 9.0), math.nextafter(theta, 0.0))[u % 3]
                                 if kind == "unit" else theta * 0.9))  # fmt: skip
        codes = np.zeros((2, N_IN))
        for i, t in enumerate(texts):
            codes[i, : len(im.code(t))] = im.code(t)
        base = np.stack([drive(pool.w_in, x) for x in codes])
        phi = segment_psp(units, ranks[0], tau, t_post)
        phi = [float(p > 0.0) if k in flat else p for k, p in enumerate(phi)]
        feed = np.zeros((pool.n, len(units)))
        for line in rng.sample(range(pool.n), 40):
            feed[line] = [rng.uniform(-1.0, 1.0) for _ in units]
            hot = [k for k, p in enumerate(phi) if p]
            if kind == "line" and hot:
                last, row = hot[-1], [float(v) for v in feed[line]]

                def reached(v, row=row, last=last, line=line, hot=hot, phi=phi, base=base):
                    total = sum(((v if k == last else row[k]) * phi[k] for k in hot), 0.0)
                    return float((pool.g * (base[0, line] + total)) * 2**pool.frac_bits)

                v = (half / scale - base[0, line] - sum(row[k] * phi[k] for k in hot[:-1])) / phi[
                    last
                ]
                v = _nudged(reached, v, half)
                feed[line, last] = v + rng.choice((0.0, 0.0, 1e-15, -1e-15, 1e-14, -1e-14))
        stand_in = SimpleNamespace(
            units=tuple(units),
            population=SimpleNamespace(equal_pulse=frozenset(flat), scopes=None),
            feed=feed.tolist(),
            factory={"t_post_g": t_post, "problem_id": "made-up"},
            reader=SimpleNamespace(code="event.v1/raw", ticks=1, lines=list),
            _path=lambda: None,  # no changed path (a G9 arm)
        )
        masks, steps = [], []
        for t in texts:
            pool.reset_carriers()
            pool.count = 0
            features, _, crossing = PosedActor._turn_features(
                stand_in, pool, [(t, "probe", None)], tau, {}
            )
            masks.append(features)
            steps.append([crossing[u.unit_id] or -1 for u in units])
        line, unit = np.nonzero(feed)
        case = {
            "name": f"made-up-forward-{seed}-{j}-{kind}",
            "mask": np.array(masks).astype(np.uint8),
            "ranks": np.array(ranks, np.int32),
            "unit_w": np.array([u.w_in for u in units]),
            "unit_threshold": np.array([u.threshold for u in units]),
            "unit_window": np.array([u.window for u in units], np.int32),
            "unit_active": np.array([u.active for u in units], np.uint8),
            "unit_flat": np.array([u.unit_id in flat for u in units], np.uint8),
            "unit_step": np.array(steps, np.int32),
            "feed_line": line.astype(np.int32),
            "feed_unit": unit.astype(np.int32),
            "feed_value": feed[line, unit],
            "base": base,
            "meta": {"tau": tau, "t_post_g": t_post, "g": float(pool.g), "frac_bits": pool.frac_bits,
                     "pool_threshold": float(pool.THR)},
        }  # fmt: skip
        for u in (
            u for u in units if u.active
        ):  # up to its first crossing: later steps decide nothing
            for t in range(1, (steps[0][u.unit_id] if steps[0][u.unit_id] > 0 else u.window) + 1):
                d, plain = _drive(u, ranks[0], tau, t), 0.0
                if abs(d - u.threshold) < NEAR:
                    for w, r in zip(u.w_in, ranks[0], strict=True):
                        plain += w * _psp(t - r, tau)
                    side = (
                        "exact"
                        if d == u.threshold
                        else "near, over"
                        if d > u.threshold
                        else "near, under"
                    )
                    kinds[f"unit: {side}"] += 1
                    kinds["unit: a plain sum decides otherwise"] += (plain >= u.threshold) != (
                        d >= u.threshold
                    )
        phi = segment_psp(units, ranks[0], tau, t_post)
        phi = [float(p > 0.0) if k in flat else p for k, p in enumerate(phi)]
        for i in range(pool.n):
            terms, plain = [float(feed[i, k]) * p for k, p in enumerate(phi) if p], 0.0
            x = float((pool.g * (base[0, i] + sum(terms, 0.0))) * 2**pool.frac_bits)
            if abs(x - half) < NEAR * scale:
                for v in terms:
                    plain += v
                side = "exact half" if x == half else "near, over" if x > half else "near, under"
                kinds[f"line: {side}"] += 1
                other = float((pool.g * (base[0, i] + plain)) * 2**pool.frac_bits)
                kinds["line: a plain feed sum decides otherwise"] += (other >= half) != (x >= half)
        out.append(case)
    return out, {k: int(kinds[k]) for k in FORWARD_KINDS}


def thin(kinds, enough=ENOUGH):
    """Refuse a made-up set with fewer than `enough` choices of any kind: what it does not hold it does not test."""
    short = {k: v for k, v in kinds.items() if v < enough}
    if short:
        raise Refused(f"THIN: fewer than {enough} of {short}")
    return kinds


def batch(cases):
    """The arguments of `lessons` for these cases side by side, the short ones padded."""
    size = [
        max(c[k].shape[a] for c in cases)
        for k, a in (("w0", 0), ("w0", 1), ("mask", 0), ("order", 0))
    ]
    n_lab, n, texts, lessons = size
    if any(c["w0"].shape != (n_lab, n) for c in cases):
        raise Refused("SHAPE: one batch holds one reader shape")
    b = len(cases)
    w = np.stack([c["w0"] for c in cases]).astype(np.float64)
    mask, target = np.zeros((b, texts, n), np.uint8), np.zeros((b, texts), np.int32)
    order = np.zeros((b, lessons), np.int32)
    for i, c in enumerate(cases):
        mask[i, : len(c["mask"])], target[i, : len(c["target"])] = c["mask"], c["target"]
        order[i, : len(c["order"])] = c["order"]
    length = np.array([len(c["order"]) for c in cases], np.int32)
    return (w, mask, order, target, length) + tuple(
        np.array([c[k] for c in cases], np.float64) for k in ("step", "c", "m_r", "band")
    )


# ---- the judge ----------------------------------------------------------------------------------------


def compare(case, got, where=""):
    """Raise `Different` at the first lesson, then the first weight, that is not the engine's."""
    w1, answer, up, down = got[:4]
    s = len(case["order"])
    for name, mine in (("answer", answer), ("up", up), ("down", down)):
        bad = np.flatnonzero(np.asarray(mine)[:s].astype(np.int64) != case[name].astype(np.int64))
        if bad.size:
            at = int(bad[0])
            raise Different(
                f"{case['name']}{where}: {name} at lesson {at} is {int(mine[at])}, "
                f"the engine's is {int(case[name][at])} (its two gaps to a tie: {case['gap'][at].tolist()})"
            )
    w1 = np.asarray(w1)
    if w1.dtype != np.float64 or w1.shape != case["w1"].shape:
        raise Different(f"{case['name']}{where}: weights are {w1.dtype} {w1.shape}")
    bad = np.argwhere(w1.view(np.uint64) != case["w1"].astype(np.float64).view(np.uint64))
    if bad.size:
        i, k = (int(x) for x in bad[0])
        raise Different(
            f"{case['name']}{where}: {len(bad)} weights differ, first label {i} line {k}: "
            f"{float(w1[i, k]).hex()}, the engine's {float(case['w1'][i, k]).hex()}"
        )


def _run(core, cases):
    args = batch(cases)
    kept = [a.copy() for a in args]
    out = [np.asarray(x) for x in core.lessons(*args)]
    if any(a.tobytes() != k.tobytes() for a, k in zip(args, kept, strict=True)):
        raise Different("INPUT: the core changed its own inputs")
    return [tuple(x[i] for x in out) for i in range(len(cases))]


def _forward(core, cases):
    """The core's masks, from copies that hold no answer."""
    given = [
        {k: c[k].copy() for k in FORWARD_INPUTS}
        | {"meta": {k: c["meta"][k] for k in FORWARD_CONSTANTS}}
        for c in cases
    ]
    before = [{k: g[k].tobytes() for k in FORWARD_INPUTS} | g["meta"] for g in given]
    masks = [np.array(m) for m in core.forward(given)]
    if before != [{k: g[k].tobytes() for k in FORWARD_INPUTS} | g["meta"] for g in given]:
        raise Different("INPUT: the core changed its own inputs")
    return masks


def _cut(core, case, at):
    """The attempt stopped before lesson `at` and gone on with from the returned weights."""
    first = {**case, "order": case["order"][:at]}
    a = _run(core, [first])[0]
    b = _run(core, [{**case, "w0": a[0], "order": case["order"][at:]}])[0]
    return (b[0], *(np.concatenate([a[k][:at], b[k]]) for k in (1, 2, 3)))


def _largest(taught, fed, shapes, size):
    """The rule's section 4: a pass holds up to these sizes and no further."""

    def top(values):
        return max(values, default=0)

    return {
        "units": top(len(c["unit_w"]) for c in fed),
        "lines": top([c["w0"].shape[1] for c in taught] + [c["base"].shape[1] for c in fed]),
        "active lines": top(int(c["mask"].sum(1).max()) for c in taught),
        "labels": top(len(c["w0"]) for c in taught),
        "texts": top([len(c["mask"]) for c in taught + fed]),
        "lessons": top(len(c["order"]) for c in taught),
        "brains per lesson batch": top(min(size, len(g)) for g in shapes.values()),
        "brains per forward batch": min(size, len(fed)),
    }


def judge(core, cases, *, size=32, seed=0):
    """Every check of the rule's sections 3 and 4 on these cases. Returns the counts; raises at the first difference."""
    rng, shapes = random.Random(seed), {}
    taught = [c for c in cases if "order" in c] if hasattr(core, "lessons") else []
    fed = [c for c in cases if "ranks" in c] if hasattr(core, "forward") else []
    if not taught and not fed:
        raise Refused("NOTHING: no case this core has a function for")
    lessons = batches = 0
    for case in taught:
        shapes.setdefault(case["w0"].shape, []).append(case)
        compare(case, _run(core, [case])[0], " alone")
        lessons += len(case["order"])
        if len(case["order"]) > 1:
            compare(case, _cut(core, case, rng.randrange(1, len(case["order"]))), " cut in two")
    for group in shapes.values():
        for _ in range(2):  # two different sets of neighbours, and the same work a second time
            rng.shuffle(group)
            for i in range(0, len(group), size):
                part = group[i : i + size]
                for case, got in zip(part, _run(core, part), strict=True):
                    compare(case, got, f" in a batch of {len(part)}")
                batches += 1
    for step in (1, size):
        rng.shuffle(fed)
        for i in range(0, len(fed), step):
            part = fed[i : i + step]
            for case, mask in zip(part, _forward(core, part), strict=True):
                if mask.shape != case["mask"].shape:
                    raise Different(f"{case['name']}: masks are {mask.shape}")
                bad = np.argwhere(mask.astype(np.int64) != case["mask"].astype(np.int64))
                if bad.size:
                    raise Different(
                        f"{case['name']} in a batch of {len(part)}: {len(bad)} mask lines differ, "
                        f"first text {bad[0][0]} line {bad[0][1]}"
                    )
    return {
        "lesson_cases": len(taught),
        "lessons": lessons,
        "lesson_batches": batches,
        "forward_cases": len(fed),
        "recorded_attempts": sum("state0" in c for c in {id(c): c for c in taught + fed}.values()),
        "largest": _largest(taught, fed, shapes, size),
    }


# ---- recording the engine -----------------------------------------------------------------------------


class _Stop(Exception):
    """The attempt asked for is on record."""


@contextlib.contextmanager
def _watch(problem_id, want, out):
    """Record attempts of `problem_id` until `want` of them are in `out`. Reads only: the engine's methods run as they are."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter
    from snn_data_lake.readout.posed_problem import PosedActor

    attempt, step, refits = Adapter.attempt, PosedActor._effect_read_teach, Adapter.four_refits
    now = {}

    def seen(actor, value, event_id, features, ranks, crossing, tau, afferents, delivered):
        rec = now.get("rec")
        if rec is None or value["problem_id"] != problem_id:
            return step(
                actor, value, event_id, features, ranks, crossing, tau, afferents, delivered
            )
        learner, text = actor.reader.learner, value["turns"][-1][0]
        if len(value["turns"]) != 1 or any((afferents or {}).values()):
            raise Refused("RECORD: more than one turn, or a felt return arrival")
        if value["op"] != "teach":
            answer = step(
                actor, value, event_id, features, ranks, crossing, tau, afferents, delivered
            )
            rec["reads"].append((text, [int(v) for v in features], answer))
            return answer
        if not rec["lessons"]:
            rec["w0"] = np.array([n.w for n in learner.neurons])
            rec["actor"] = actor
        y = learner.responses.index(value["turns"][-1][2])
        old = rec["texts"].setdefault(text, (tuple(features), tuple(ranks), dict(crossing), y))
        if old != (tuple(features), tuple(ranks), dict(crossing), y):
            raise Refused("RECORD: one text gave two masks in one attempt")
        drives = learner._label_drives(learner.encode(features))
        before = [n.w[:] for n in learner.neurons]
        answer = step(actor, value, event_id, features, ranks, crossing, tau, afferents, delivered)
        moved = [i for i, n in enumerate(learner.neurons) if n.w != before[i]]
        a = max(range(len(drives)), key=lambda k: drives[k])
        gap = tie_gaps(drives, y, actor.factory["m_r"] * sum(1 for v in features if v))
        # taught by the engine's own test, not by movement: at the band a taught label may not move
        up = not (a == y and gap[1] >= 0.0)
        band = learner._g9_reader_band
        full = band is not None and all(before[y][i] >= band for i, v in enumerate(features) if v)
        if (y in moved) != (up and not full) or set(moved) - {y, a}:
            raise Refused("RECORD: the weights that moved are not the ones this lesson should move")
        crc = zlib.crc32(np.array([n.w for n in learner.neurons]).tobytes())
        rec["lessons"].append((text, a, int(up), a if a != y else -1, gap, crc))
        rec["last"] = actor
        return answer

    def recorded(adapter, epochs):
        if adapter.problem.id != problem_id:
            return attempt(adapter, epochs)
        actor = adapter._require_engine()[1]
        now["rec"] = rec = {"lessons": [], "texts": {}, "reads": [], "state0": actor.state_dict()}
        t = time.process_time()
        try:
            right = attempt(adapter, epochs)
        finally:
            now["rec"] = None
        rec["cpu_s"] = time.process_time() - t
        rec["right"] = bool(right)
        out.append(_case(rec, adapter))
        if len(out) >= want:
            raise _Stop
        return right

    def unwatched(
        adapter, *a, **k
    ):  # the four refits teach scratch copies: not this attempt's lessons
        rec, now["rec"] = now.get("rec"), None
        if rec is not None:
            rec["state1"] = rec["last"].state_dict()
        try:
            return refits(adapter, *a, **k)
        finally:
            now["rec"] = rec

    Adapter.attempt, PosedActor._effect_read_teach, Adapter.four_refits = recorded, seen, unwatched
    try:
        yield
    finally:
        Adapter.attempt, PosedActor._effect_read_teach, Adapter.four_refits = attempt, step, refits


def _case(rec, adapter):
    """One recorded attempt as arrays, with everything `forward` needs."""
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.posed_problem import scoped_feed
    from snn_data_lake.reservoir.recurrent_pool import N_IN, drive

    actor, texts = rec["last"], list(rec["texts"])
    learner, pool = actor.reader.learner, actor.reader.drive._pool
    n0, units = learner.neurons[0], sorted(actor.units, key=lambda u: u.unit_id)
    if pool.t_in != 1 or pool._left_idx.size or learner.naca or learner.stack:
        raise Refused("RECORD: outside the core's scope (T_in, a left unit, naca or a stack)")
    if [u.unit_id for u in units] != [u.unit_id for u in actor.units] or any(u.pre for u in units):
        raise Refused("RECORD: units out of order or linked")
    feed = actor.feed
    if actor.population.scopes:
        feed = scoped_feed(feed, actor.population.unit_scopes(), actor.factory["problem_id"])
    dense = np.zeros((pool.n, len(units)))
    dense[: len(feed)] = np.array(feed, dtype=np.float64).reshape(len(feed), len(units))
    line, unit = np.nonzero(dense)
    codes = np.zeros((len(texts), N_IN))
    for i, text in enumerate(texts):
        code = im.code(text)
        codes[i, : len(code)] = code
    crossing = [[rec["texts"][t][2][u.unit_id] for u in units] for t in texts]
    flat = actor.population.equal_pulse
    meta = {
        "problem": actor.factory["problem_id"],
        "seed": actor.factory["seed"],
        "units": len(units),
        "labels": list(learner.responses),
        "texts": texts,
        "right": rec["right"],
        "cpu_s": rec["cpu_s"],
        "exam": adapter.last_check if isinstance(adapter.last_check, dict) else None,
        "tau": learner.tau,
        "t_post_g": actor.factory["t_post_g"],
        "g": float(pool.g),
        "frac_bits": pool.frac_bits,
        "pool_threshold": float(pool.THR),
    }
    out = {
        "w0": rec["w0"],
        "w1": np.array([n.w for n in learner.neurons]),
        "mask": np.array([rec["texts"][t][0] for t in texts]).astype(np.uint8),
        "target": np.array([rec["texts"][t][3] for t in texts], np.int32),
        "order": np.array([texts.index(row[0]) for row in rec["lessons"]], np.int32),
        "answer": np.array([row[1] for row in rec["lessons"]], np.int8),
        "up": np.array([row[2] for row in rec["lessons"]], np.int8),
        "down": np.array([row[3] for row in rec["lessons"]], np.int8),
        "gap": np.array([row[4] for row in rec["lessons"]]),
        "weights_crc": np.array([row[5] for row in rec["lessons"]], np.uint32),
        "step": n0.lr * 1.0 * (n0.a_plus * math.exp(-1.0 / n0.tau_plus)),
        "c": learner.kernel,
        "m_r": actor.factory["m_r"],
        "band": learner._g9_reader_band if learner._g9_reader_band is not None else math.inf,
        # forward
        "ranks": np.array([rec["texts"][t][1] for t in texts], np.int32),
        "unit_w": np.array([u.w_in for u in units], np.float64).reshape(
            len(units), len(rec["texts"][texts[0]][1])
        ),
        "unit_threshold": np.array([u.threshold for u in units], np.float64),
        "unit_window": np.array([u.window for u in units], np.int32),
        "unit_active": np.array([u.active for u in units], np.uint8),
        "unit_flat": np.array([u.unit_id in flat for u in units], np.uint8),
        "unit_step": np.array(
            [[-1 if x is None else x for x in row] for row in crossing], np.int32
        ).reshape(len(texts), len(units)),
        "feed_line": line.astype(np.int32),
        "feed_unit": unit.astype(np.int32),
        "feed_value": dense[line, unit],
        "base": np.stack([drive(pool.w_in, x) for x in codes]),
        # the exam: every text read with learning off, on the end weights
        "exam_mask": np.array([m for _, m, _ in rec["reads"]], np.uint8).reshape(-1, learner.n_in),
        "exam_answer": np.array([learner.responses.index(a) for _, _, a in rec["reads"]], np.int8),
        "meta": meta,
        "state0": rec["state0"],
        "state1": rec.get("state1") or actor.state_dict(),
    }
    return out


def record(problem_id, seed, units, want=1):
    """`want` whole attempts of the engine on an exposed seed, in a throwaway home."""
    from snn_data_lake.instruments import grow_on_failure as gof
    from snn_data_lake.instruments import growth_confirm as gc
    from snn_data_lake.substrate import home

    if seed not in EXPOSED:
        raise Refused(f"SEED: {seed!r} is not an exposed seed")
    if units not in ARMS or (units == "bare") != (problem_id in gof.WANTS_SOLVED):
        raise Refused(f"ARM: {problem_id!r} with {units!r} units is not recorded")
    out = []
    with home.throwaway_home():
        brain = gc.make(seed)
        try:
            with _watch(problem_id, want, out), contextlib.suppress(_Stop):
                if units == "bare":
                    loop = gof._pose(brain, problem_id, seed)[1]
                    while True:
                        loop.learner.attempt(gc.EPOCHS)
                gc.teach(brain, problem_id, seed, ARMS[units], gc.EPOCHS)
        finally:
            brain.close()
    for k, case in enumerate(out):
        case["name"] = f"{problem_id}-{seed}-{case['meta']['units']}units-attempt{k + 1}"
    return out


def save(case, folder):
    path = Path(folder) / f"{case['name']}.npz"
    path.parent.mkdir(parents=True, exist_ok=True)
    text = {k: json.dumps(case[k], sort_keys=True) for k in ("meta", "state0", "state1")}
    arrays = {k: v for k, v in case.items() if k not in text and k != "name"}
    np.savez_compressed(path, **arrays, **{k: np.array(v) for k, v in text.items()})
    return path


def load(path):
    with np.load(path, allow_pickle=False) as z:
        case = {k: z[k] for k in z.files}
    for k in ("meta", "state0", "state1"):
        case[k] = json.loads(str(case[k]))
    for k in ("step", "c", "m_r", "band"):
        case[k] = float(case[k])
    return {**case, "name": Path(path).stem}


# ---- self-check ---------------------------------------------------------------------------------------


class _Planted(EngineCore):
    """The engine's own step with its answer to one brain spoiled by one rounding step."""

    def lessons(self, w, *rest):
        out = super().lessons(w, *rest)
        out[0][-1, 0, 0] = np.nextafter(out[0][-1, 0, 0], np.inf)
        return out


def self_check():
    cases, kinds = made_up(60)
    fed, more = made_up_forward(48)
    counts = judge(EngineCore(), cases)
    assert counts["lesson_cases"] == 120 and all(thin(kinds | more, 1).values()), (
        counts,
        kinds,
        more,
    )
    try:
        judge(_Planted(), cases)
    except Different:
        pass
    else:
        raise AssertionError("one weight off by one rounding step was not caught")
    try:
        record("gf.mid", 9354, "bare")
    except Refused:
        pass
    else:
        raise AssertionError("a seed that is not exposed was recorded")
    return counts


def main(argv=None):
    p = argparse.ArgumentParser(description="same answers as the engine?")
    p.add_argument("--record", metavar="PROBLEM")
    p.add_argument("--seed", type=int)
    p.add_argument("--units", choices=sorted(ARMS))
    p.add_argument("--want", type=int, default=1)
    p.add_argument("--out")
    p.add_argument("--judge", metavar="MODULE:NAME")
    p.add_argument("--cases")
    p.add_argument("--size", type=int, default=32, help="brains per batch")
    a = p.parse_args(argv)
    if a.record:
        for case in record(a.record, a.seed, a.units, a.want):
            path = save(case, a.out)
            print(path.name, len(case["order"]), "lessons,", int(case["up"].sum()), "taught, closest",
                  f"{np.abs(case['gap']).min():.3g},", "passed" if case["meta"]["right"] else "failed")  # fmt: skip
        return 0
    if a.judge:
        module, _, name = a.judge.partition(":")
        core = getattr(importlib.import_module(module), name)()
        try:
            taught, kinds = made_up() if hasattr(core, "lessons") else ([], {})
            equal = bool(getattr(core, "equal_pulse_only", False))
            fed, more = (
                made_up_forward(equal_pulse_only=equal) if hasattr(core, "forward") else ([], {})
            )
            print("choices tested:", json.dumps(thin(kinds | more)))
            print("made up:", judge(core, taught + fed, size=a.size))
            if a.cases:
                print(
                    "recorded:",
                    judge(
                        core, [load(f) for f in sorted(Path(a.cases).glob("*.npz"))], size=a.size
                    ),
                )
        except Different as exc:
            print("NOT THE SAME:", exc)
            return 1
        print("SAME on these cases" + ", equal-pulse units only" * equal, "up to the sizes printed. Not judged:",
              "first-spike steps, exam answers, saved fields other than the reader's weights")  # fmt: skip
        return 0
    print("training_core_check self-check OK:", self_check())
    return 0


if __name__ == "__main__":
    sys.exit(main())
