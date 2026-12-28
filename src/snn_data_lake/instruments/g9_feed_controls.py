# distinct-from: growth/grown_feed.py::random_feed -- redraws a unit's feed COLUMN at the same L2 norm, which (d3) rules report-only because the law's column is random already; A2 here swaps the UNITS that drive the columns
# distinct-from: instruments/g9_arms.py::G9Arm -- teaches and sleeps an arm; these are four arms' switches and their checks, run through its `Control` hook
"""G9's feed and source controls: A2, A6, A9 and A0-shuf (g9-campaign-prereg-DRAFT.md sections 2.1, 2.2).

An instrument, not a mechanism; nothing here runs unless a caller names one of the four arms.

Two are taught, each A0's pose with one key changed, the growth source (`growth_loop.MATCHED_SOURCES`):

  * A6  random growth at the matched budget: every batch's word positions are drawn at random, as many
        as A0's search kept, so each unit has as many inputs as A0's at the same ordinal. Units, inputs
        and growth events match. When A0 keeps every word there is one set of that size, and the batches
        differ only in which word combinations they hold: the row counts those batches
        (`every_word_batches`), and if they are most of them a null for "the search matters" is
        INCONCLUSIVE (reviewer D, 2026-12-28).
  * A2  the feed neutered, "driven by norm-matched random units": each unit is swapped for a random one
        that fires on as many taught texts. The feed columns stay A0's (a column depends on the seed,
        the problem and the ordinal alone), and under join_law_ordinal.v3 a unit that fires delivers 1,
        so a unit's drive norm over the taught texts is its column's norm times the square root of that
        count: equal unit by unit. Units that fire together are not matched, so the row gives the whole
        feed's norm per text for both arms, and the share of units that are not A0's (a count only one
        combination has returns A0's own unit). A2 DECIDES NOTHING: g3-growth-loop.md (d3) rules the zero feed, built
        as N0R, the deciding feed cut and a norm-matched random feed a reported number.

Both read the taught labels through one number per batch or unit (the kept set's size; the firing count),
which a matched budget has to take from A0. It can only help the random arm, so A0 winning stays fair; a
tie must name it as a possible reason (reviewer C, 2026-12-28).
Section 2's R1.20 applies to them as to A7: NOT READ on the three-turn families.

Two are TWINS, never taught: A0's own saved brain, read again in the fresh process with the reader's
weights changed for those reads alone and put back after them (`g9_recut_run.run_row(..., twins=)`).
Topology, units, feed and pool are therefore A0's exactly, and the pair costs no second teaching:

  * A9       untrained: the reader's weights at their seeded start values. The reader is all that learns
             on this path; a return row or a unit output that moved refuses `G9_<ARM>_OTHER_WEIGHTS`.
  * A0-shuf  each label neuron's trained weights permuted over the lines active on a taught text, each
             neuron by its own draw from the stream the row names; the other lines, which never learned,
             stay (reviewer D, 2026-12-28: a learned weight on a line no text uses would only make the
             reader quiet). Each neuron keeps its weights and loses their places.

The label neurons have no threshold: the largest drive answers. So the row counts, per twin, the reads in
which no label neuron had a positive drive (`undriven`), and the taught texts' active lines.

A switch that did not take refuses by the arm's name.
"""

import contextlib
import copy
import math
import random
from unittest import mock

from snn_data_lake.instruments.g9_arms import FEED_LAW, SOURCE, Control, G9ArmRefused

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "twin": (
        "NOT_A_RULE",
        "swaps a reader's weight lists for start or permuted ones around reads and puts them back",
    ),
}

RANDOM_SOURCE = {"A6": "column.random.v2", "A2": "unit.random.v1"}
LABELS_THROUGH = {"A6": "words per batch of A0's search", "A2": "taught texts A0's unit fires on"}


def _need(ok, msg):
    if not ok:
        raise G9ArmRefused(msg)


# ---- A2 and A6: another growth source -----------------------------------------------------------------


def matched_source(source):
    """A `Control.pose` that changes the growth source to `source` and nothing else."""

    def pose(brain, problem, kw):
        fix = kw.get("growth_fix") or {}
        _need(fix.get("source") == SOURCE, f"G9_CONTROL_SOURCE: A0 grows from {SOURCE}, not {fix}")
        return {**kw, "growth_fix": {**fix, "source": source}}

    return pose


def _fires(units, texts):
    """Per unit, per taught text: whether it fires."""
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.growth.growth_loop import COLUMN_TAU
    from snn_data_lake.readout import inseparable_problem as ip

    ranks = [ip.ranks(t) for t in texts]
    return [[latency(u, r, COLUMN_TAU) is not None for r in ranks] for u in units]


def _firing(units, texts):
    """Per unit, how many of the taught texts it fires on."""
    return [sum(row) for row in _fires(units, texts)]


def _text_norms(units, columns, texts):
    """Per taught text, the norm of the whole feed: the summed columns of the units that fire on it."""
    return [
        math.hypot(*(sum(c) for c in zip(*(c for c, on in zip(columns, fired) if on), strict=True)))
        for fired in zip(*_fires(units, texts), strict=True)
    ]


def _shape(u):
    return (tuple(u.w_in), u.threshold, u.window, u.sign)


def source_check(arm_id):
    """A `Control.check` for A2 and A6: the units the brain holds are the arm's own source's, they match
    the units A0's source draws at the same ordinals, and they are not those units."""

    def check(brain, pid, kw):
        from snn_data_lake.growth.growth_loop import column_batch

        actor, batch = brain._g9_actors[pid], brain.grower.posed[pid]["batch"]
        turns = [episode[-1] for episode in kw["teach_schedule"][0]]
        texts, labels = [t.text for t in turns], [t.label for t in turns]
        born = [r["unit_id"] for r in brain.grower.ledger.units() if r["problem_id"] == pid]
        at = {u.unit_id: (j, u) for j, u in enumerate(actor.units)}
        _need(born and all(i in at for i in born), f"G9_{arm_id}_NO_UNITS: {pid}: {len(born)} born")
        units = [at[i][1] for i in born]

        def drawn(source):
            return [
                u
                for start in range(0, len(born), batch)
                for u in column_batch(
                    *(texts, labels, actor.reader.seed, pid, start, batch, source), 0
                )[0]
            ]

        mine, a0 = drawn(RANDOM_SOURCE[arm_id]), drawn(SOURCE)
        _need(
            [_shape(u) for u in units] == [_shape(u) for u in mine],
            f"G9_{arm_id}_NOT_ITS_SOURCE: {pid}: the units are not {RANDOM_SOURCE[arm_id]}'s",
        )
        inputs = [[sum(map(bool, u.w_in)) for u in x] for x in (units, a0)]
        moved = sum(_shape(u) != _shape(v) for u, v in zip(units, a0, strict=True))
        _need(moved, f"G9_{arm_id}_SAME_AS_A0: {pid}: every unit is A0's")
        row = {"units": len(units), "batches": len(units) // batch, "not_a0s": moved}
        row.update(share_not_a0s=moved / len(units), labels_read_through=LABELS_THROUGH[arm_id])
        row.update(inputs=sum(inputs[0]), a0_inputs=sum(inputs[1]))
        if arm_id == "A6":
            words = len(texts[0].split())
            row["every_word_batches"] = sum(n == words for n in inputs[1][::batch])
            _need(inputs[0] == inputs[1], f"G9_A6_BUDGET: {pid}: {row}: inputs per unit differ")
            return row
        law = (kw.get("feed_law") or {}).get("name")
        flat = actor.population.equal_pulse or ()  # the units that deliver 1 when they fire
        _need(
            law == FEED_LAW and all(i in flat for i in born),
            f"G9_A2_UNFED: {pid}: equal drive needs {FEED_LAW} on every unit, not {law!r}",
        )
        fired = _firing(units, texts), _firing(a0, texts)
        held = [[r[at[i][0]] for r in actor.feed] for i in born]
        a0s = [kw["projections"][str(k)]["feed"] for k in range(len(born))]
        norms = [
            [math.hypot(*column) * math.sqrt(n) for column, n in zip(columns, count, strict=True)]
            for columns, count in zip((held, a0s), fired, strict=True)
        ]
        row.update(
            text_norms=_text_norms(units, held, texts), a0_text_norms=_text_norms(a0, a0s, texts)
        )
        row.update(drive_norm=math.hypot(*norms[0]), a0_drive_norm=math.hypot(*norms[1]))
        _need(
            norms[0] == norms[1] and all(norms[0]),
            f"G9_A2_NORM: {pid}: {row}: a unit's drive norm is not its A0 unit's, or is zero",
        )
        return row

    return check


# ---- A9 and A0-shuf: A0's saved brain, read with other reader weights ----------------------------------


def _untaught(arm_id):
    def refuse(*_):
        raise G9ArmRefused(f"G9_{arm_id}_READ_ONLY: a twin read of A0's saved brain, never taught")

    return refuse


def _active_lines(actor, pid):
    """The reader's input lines that carry a spike on at least one taught text, read cold."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    learner, active = actor.reader.learner, set()
    (epoch,) = PROBLEMS[pid].teach_epochs(actor.reader.seed, 1)
    for episode in epoch:
        pool = copy.deepcopy(actor.reader.drive._pool)
        pool.reset_carriers()
        turns = [(t.text, t.role, t.label) for t in episode]
        code = learner.encode(actor._turn_features(pool, turns, learner.tau, {})[0])
        active |= {i for i, t in enumerate(code) if t is not None}
    return sorted(active)


@contextlib.contextmanager
def _drives(learner):
    """The label neurons' drives at each answer. On the class: the learning digest holds every attribute
    of the learner itself, so nothing may be set there during a read."""
    cls, seen = type(learner), []
    real = cls._label_drives

    def watched(self, code):
        drives = real(self, code)
        if self is learner:
            seen.append(list(drives))
        return drives

    with mock.patch.object(cls, "_label_drives", watched):
        yield seen


def _start_weights(actor, pid, lines):
    return [list(n.w) for n in actor._start_learner().neurons], {}


def _shuffled(actor, pid, lines):
    stream = f"g9:a0-shuf:{actor.reader.seed}:{pid}"
    rng = random.Random(stream)
    weights = []
    for n in actor.reader.learner.neurons:
        w = list(n.w)
        for i, j in zip(lines, rng.sample(lines, len(lines)), strict=True):
            w[i] = n.w[j]
        weights.append(w)
    return weights, {"stream": stream}


def twin(arm_id, weights_of):
    """A `Control.read`: every posed reader holds `weights_of(actor, pid, lines)`'s weights inside the block and
    its own again after it. Yields what was measured, per problem."""

    @contextlib.contextmanager
    def read(brain):
        from snn_data_lake.readout.posed_problem import _reader_learner, reader_weights_digest

        kept, rows = [], {}
        try:
            for pid, actor in sorted(brain._g9_actors.items()):
                neurons, port = actor.reader.learner.neurons, actor.port
                _need(
                    not any(any(u.out) for u in actor.units)
                    and (port is None or port.weights == [r["weight"] for r in port.rows]),
                    f"G9_{arm_id}_OTHER_WEIGHTS: {pid}: weights outside the reader were learned",
                )
                seeded = _reader_learner(actor.reader.labels, actor.reader.seed, actor.reader.code)
                row = {"changed": "reader weights", "trained": reader_weights_digest(neurons)}
                row["seeded"] = reader_weights_digest(seeded.neurons)
                _need(
                    row["trained"] != row["seeded"],
                    f"G9_{arm_id}_UNTRAINED: {pid}: A0's reader is at its start weights",
                )
                lines = _active_lines(actor, pid)
                weights, named = weights_of(actor, pid, lines)
                for n, w in zip(neurons, weights, strict=True):
                    _need(len(w) == len(n.w), f"G9_{arm_id}_WIDTH: {pid}")
                    kept.append((n, n.w))
                    n.w = w
                row.update(named, twin=reader_weights_digest(neurons))
                row.update(lines=len(neurons[0].w), active_lines=len(lines))
                if arm_id == "A9":
                    _need(row["twin"] == row["seeded"], f"G9_A9_NOT_SEEDED: {pid}: {row}")
                else:
                    trained = [w for _, w in kept[-len(neurons) :]]
                    _need(
                        row["twin"] != row["trained"]
                        and [sorted(n.w) for n in neurons] == [sorted(w) for w in trained]
                        and all(
                            n.w[i] == w[i]
                            for n, w in zip(neurons, trained, strict=True)
                            for i in set(range(len(w))) - set(lines)
                        ),
                        f"G9_A0-shuf_NOT_A_SHUFFLE: {pid}: {row}",
                    )
                rows[pid] = row
            with contextlib.ExitStack() as watch:
                seen = {
                    pid: watch.enter_context(_drives(actor.reader.learner))
                    for pid, actor in brain._g9_actors.items()
                }
                yield rows
            for pid, drives in seen.items():
                rows[pid]["undriven"] = sum(max(d) <= 0 for d in drives)
        finally:
            for n, w in kept:
                n.w = w

    return read


CONTROLS = {
    **{
        a: Control(pose=matched_source(s), changes={"growth_fix"}, check=source_check(a))
        for a, s in RANDOM_SOURCE.items()
    },
    **{
        a: Control(pose=_untaught(a), check=_untaught(a), read=twin(a, w))
        for a, w in (("A9", _start_weights), ("A0-shuf", _shuffled))
    },
}


# ---- self-check -----------------------------------------------------------------------------------


def planted_brain(taught=True, moved_row=False):
    """A stand-in for a saved A0: one posed problem whose real event reader is trained or not."""
    from types import SimpleNamespace as Bag

    from snn_data_lake.readout.posed_problem import _reader_learner

    def start():
        return _reader_learner(["YES", "NO"], 9900, "event.v1/raw")

    learner = start()
    if taught:
        learner.interact([float(i % 6 == 0) for i in range(learner.n_in)], "NO", _record=False)
    percept = [float(i % 3 == 0) for i in range(learner.n_in)]  # a third of the lines ever spike
    pool = Bag(reset_carriers=lambda: None)
    port = Bag(weights=[0.3 if moved_row else 0.2], rows=[{"weight": 0.2}])
    reader = Bag(learner=learner, labels=["YES", "NO"], seed=9900, code="event.v1/raw")
    reader.drive = Bag(_pool=pool)
    actor = Bag(reader=reader, port=port, units=[Bag(out=(0.0, 0.0))], _start_learner=start)
    actor._turn_features = lambda *_: (percept, None, None)
    return Bag(_g9_actors={"c1d": actor})


def planted_checks():
    """{what must hold: whether it does}."""

    def refused(fn, name):
        try:
            fn()
        except G9ArmRefused as e:
            return str(e).startswith(name)
        return False

    def run(arm_id, **planted):
        brain = planted_brain(**planted)
        neurons = brain._g9_actors["c1d"].reader.learner.neurons
        before = [list(n.w) for n in neurons]
        with CONTROLS[arm_id].read(brain) as rows:
            inside = [list(n.w) for n in neurons]
        return before, inside, [list(n.w) for n in neurons], rows["c1d"]

    checks = {}
    for a in ("A9", "A0-shuf"):
        before, inside, after, row = run(a)
        checks[f"{a} changes the weights and puts them back"] = before == after != inside
        checks[f"{a} is refused as a taught arm"] = refused(
            lambda a=a: CONTROLS[a].pose(None, None, {}), f"G9_{a}_READ_ONLY"
        )
        checks[f"{a} on a reader never taught refuses"] = refused(
            lambda a=a: run(a, taught=False), f"G9_{a}_UNTRAINED"
        )
        checks[f"{a} beside a return row that learned refuses"] = refused(
            lambda a=a: run(a, moved_row=True), f"G9_{a}_OTHER_WEIGHTS"
        )
    checks["A0-shuf leaves the lines no taught text uses"] = all(
        w[i] == v[i] for w, v in zip(before, inside, strict=True) for i in range(len(w)) if i % 3
    )
    checks["A0-shuf names its stream"] = row["stream"] == "g9:a0-shuf:9900:c1d"
    checks["A2 on a pose that is not A0's source refuses"] = refused(
        lambda: CONTROLS["A2"].pose(None, None, {"growth_fix": {"source": "column.random.v1"}}),
        "G9_CONTROL_SOURCE",
    )
    return checks


def main():
    checks = planted_checks()
    for name, ok in checks.items():
        print(f"{'OK' if ok else 'FAIL'} {name}")
    print(f"g9_feed_controls self-check: {sum(checks.values())}/{len(checks)}")
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    import sys

    sys.exit(main())
