"""G5 / T113: the two relational readings on the taught path, by layer and by learned coupling between answers.

PLAN-FINAL G5 names two "relational" readings, each ablated on its own: anatomical (read the grown units placed in
Layer 5 or Layer 6 with sign +1) and categorical (answers coupled by what the reader confuses with what). Design,
history and the pass marks: docs/handoff/g5-relational-1228/DESIGN-1228.md. In short:

  * by layer (Part C) was never built. Today a grown unit's layer is drawn independently of its weights, so on a
    brain grown today this reading equals a random subset of the same size: it is NOT READ until layer carries function.
  * coupling (Part B) was built on 2026-10-04 on the category stream, missed its counted test and was deleted
    (e9c8aab7f). `CoupledReading` brings back the same coupling matrix for one other place only: a SOLVED reader
    whose weights no longer move, on a taught problem with three or more answers. The old result stands for the old
    place, and practice says the same of any reader that is still learning (design section 3).

Both reuse `DeltaAdaptor` (OnlineReadout("delta")'s own rule); neither adds a learning rule.

    LayerReading    learns and answers from the L5/L6 sign +1 units' lines only. `shuffled_layers` is its control:
                    the same number of +1 units, their layer names shuffled.
    CoupledReading  the plain reader until `hold()`; from then on its weights stay and C[i, j] counts the lessons on
                    which it answered i and the teacher said j. K = (C + I) / (row sums + 1); the answer is
                    argmax_j sum_i softmax(scores)_i K[i, j]. No counts: K = I, the plain reader's answer.
                    mode "marg" keeps only the counts' totals (a diagonal K): the control that is not the method.

P3 DISPOSITION (2026-12-28): off. Nothing in src/ builds either one; they expire 2027-02-28 (design section 6).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.relational_readings
"""

import random

from snn_data_lake.growth.placement import labels_by
from snn_data_lake.readout.g5_part_d_adaptors import AdaptorError, DeltaAdaptor, _digest

GRADIENT_CLAIM = {
    "LayerReading.learn": (
        "LOCAL",
        "Drops the lines of units outside L5/L6 sign +1, then delegates to DeltaAdaptor.learn (OnlineReadout's "
        "output-local delta rule); no hidden error or transported weight.",
    ),
    "CoupledReading.learn": (
        "LOCAL",
        "Delegates to DeltaAdaptor.learn until the reader is held; then only counts (own answer, teacher's answer), an "
        "outcome tally and not an error signal.",
    ),
}

READ_LAYERS = ("Layer 5", "Layer 6")
MODES = ("full", "marg")


def layer_lines(records):
    """The positions, in `records`' order, of the units placed in Layer 5 or Layer 6 with sign +1."""
    by_layer = labels_by(records, "layer")
    deep = {uid for layer in READ_LAYERS for uid in by_layer.get(layer, ())}
    return [k for k, r in enumerate(records) if r["unit_id"] in deep and r["sign"] == 1]


def shuffled_layers(records, seed):
    """The control: copies of `records` with the layer names shuffled among the sign +1 units, so the reading
    keeps its size and its signs and loses only which units are really in Layer 5 or 6."""
    plus = [k for k, r in enumerate(records) if r["sign"] == 1]
    names = [records[k]["layer"] for k in plus]
    random.Random(f"g5.layer-shuffle:{seed}").shuffle(names)
    out = [dict(r) for r in records]
    for k, name in zip(plus, names, strict=True):
        out[k]["layer"] = name
    return out


class LayerReading(DeltaAdaptor):
    """The delta reader over the L5/L6 sign +1 units. `records` are the units' birth records, one per line of x."""

    def __init__(self, labels, records, mu=None):
        self.lines = layer_lines(records)
        if not self.lines:
            raise AdaptorError("no unit in Layer 5 or 6 with sign +1: nothing to read")
        self.n_units = len(records)
        super().__init__(labels, len(self.lines), mu=mu)

    def _read(self, x):
        if len(x) != self.n_units:
            raise AdaptorError(f"stimulus has {len(x)} dims, expected {self.n_units} units")
        return [x[k] for k in self.lines]

    def learn(self, x, label):
        return super().learn(self._read(x), label)

    def respond(self, x):
        return super().respond(self._read(x))

    def state(self):
        return {**super().state(), "adaptor": "layer", "lines": list(self.lines)}


class CoupledReading(DeltaAdaptor):
    """The delta reader; once held (solved, its weights no longer move) its answers are coupled by the confusions
    that later lessons show."""

    def __init__(self, labels, n_in, mode="full", mu=None):
        if mode not in MODES:
            raise AdaptorError(f"mode must be one of {MODES}, got {mode!r}")
        if len(labels) < 3:
            raise AdaptorError("two answers have one possible confusion: nothing to couple")
        super().__init__(labels, n_in, mu=mu)
        self.mode = mode
        self.held = False
        self._ready = True  # online, also while held: there is nothing to settle
        self.counts = self._torch.zeros(self.m, self.m, dtype=self._torch.float64)

    def hold(self):
        self.held = True

    def _scores(self, x):
        s = self._torch.as_tensor(x, dtype=self._torch.float32).reshape(-1)
        scores = (s @ self.beta).double()
        if not bool(self._torch.isfinite(scores).all()):
            raise AdaptorError("a score is not finite: refused, never counted")
        return scores

    def coupling(self):
        rows = self.counts.sum(dim=1)
        if self.mode == "marg":
            return self._torch.diag((self.counts.sum(dim=0) + 1.0) / (rows + 1.0))
        return (self.counts + self._torch.eye(self.m, dtype=self._torch.float64)) / (
            rows + 1.0
        ).reshape(-1, 1)

    def learn(self, x, label):
        self._check(x)
        self._check_label(label)
        if not self.held:
            return super().learn(x, label)
        self.counts[int(self._scores(x).argmax()), self.labels.index(label)] += 1.0
        return 0.0

    def _answer(self, x):
        q = self._torch.softmax(self._scores(x), dim=0)
        return self.labels[int((q @ self.coupling()).argmax())]

    def state(self):
        return {
            **super().state(),
            "adaptor": "coupled",
            "mode": self.mode,
            "held": self.held,
            "beta_sha": _digest(
                self.beta.reshape(-1).tolist()
            ),  # shows that a held reader stayed still
            "counts": self.counts.tolist(),
        }


# --------------------------------------------------------------------------------------------------
# The planted cases (fixture RNG only): each reading has one it must solve and one it must fail
# --------------------------------------------------------------------------------------------------
LABELS4 = ("a", "b", "c", "d")
LAYER_P, LAYER_ROWS, LAYER_TAUGHT = 0.9, 600, 400  # noisy enough for the shuffled control to lose


def score(reader, rows):
    return sum(reader.respond(x) == y for x, y in rows) / len(rows)


def planted_records():
    """48 units, 8 per layer, 6 of each 8 with sign +1: 12 of them are in Layer 5 or 6 with sign +1."""
    return [
        {"unit_id": 100 + k, "layer": f"Layer {k // 8 + 1}", "sign": 1 if k % 8 < 6 else -1}
        for k in range(48)
    ]


def planted_rows(seed, lines, n=240, width=48, p=0.95):
    """`lines` carry which of four answers is right (one group of lines per answer, on with chance
    `p` for the right answer and 1 - `p` for the others); every other line is noise."""
    g = random.Random(f"g5.relational:{seed}")
    out = []
    for _ in range(n):
        y = g.randrange(4)
        x = [float(g.random() < 0.5) for _ in range(width)]
        for k, line in enumerate(lines):
            x[line] = float(g.random() < (p if k % 4 == y else 1.0 - p))
        out.append((x, LABELS4[y]))
    return out


def layer_case(seed, lines):
    """-> held-out share right for (the layer reading, its shuffled control, all units), when `lines` carry the
    answer."""
    records = planted_records()
    rows = planted_rows(seed, lines, n=LAYER_ROWS, p=LAYER_P)
    readers = (
        LayerReading(LABELS4, records),
        LayerReading(LABELS4, shuffled_layers(records, seed)),
        DeltaAdaptor(LABELS4, len(records)),
    )
    for r in readers:
        for x, y in rows[:LAYER_TAUGHT]:
            r.learn(x, y)
    return tuple(score(r, rows[LAYER_TAUGHT:]) for r in readers)


def coupling_case(seed, merge):
    """A solved reader is held, then what it hears changes: a text of answer y now looks like the old answer
    y + 1's (`merge` False: every answer still looks different), or a's and b's texts both look like the old b's, told
    apart only by a line the held reader gives no weight (`merge` True). -> held-out share right for (coupled, totals
    only, held reader, a reader that goes on learning); `merge` True scores the a and b texts only."""
    clean = [([*x, 0.0], y) for x, y in planted_rows(seed, range(16), width=16)]
    readers = (
        CoupledReading(LABELS4, 17),
        CoupledReading(LABELS4, 17, mode="marg"),
        CoupledReading(LABELS4, 17),
        DeltaAdaptor(LABELS4, 17),
    )
    for r in readers:
        for x, y in clean[:120]:
            r.learn(x, y)
    for r in readers[:3]:
        r.hold()
    after = {"a": "b", "b": "b", "c": "c", "d": "d"} if merge else dict(zip("dabc", "abcd"))
    pool = {}
    for x, y in clean[120:]:
        pool.setdefault(y, []).append(x)
    g = random.Random(f"g5.relational-after:{seed}")
    rows = []
    for _ in range(320):
        y = LABELS4[g.randrange(4)]
        x = list(g.choice(pool[after[y]]))
        x[16] = float(merge and y == "a")
        rows.append((x, y))
    for r in (readers[0], readers[1], readers[3]):
        for x, y in rows[:200]:
            r.learn(x, y)
    held_out = [(x, y) for x, y in rows[200:] if not merge or y in ("a", "b")]
    return tuple(score(r, held_out) for r in readers)


def main():
    deep = layer_lines(planted_records())
    upper = [k for k in range(48) if k % 8 < 6 and k // 8 in (1, 2)]
    print("layer reading, answer in L5/L6:", layer_case(0, deep), "in L2/L3:", layer_case(0, upper))
    print("coupling, relabelled:", coupling_case(0, False), "merged:", coupling_case(0, True))
    assert layer_case(0, deep)[0] >= 0.9 and layer_case(0, upper)[0] <= 0.5
    assert coupling_case(0, False)[0] >= 0.9 and coupling_case(0, True)[0] <= 0.75
    print("relational_readings self-check OK")


if __name__ == "__main__":
    main()
