"""training/many_brains.py against the engine: the same lessons through `PosedActor.effect`
and through the core must leave the same bytes.
Readers outside the brain, exposed seed 9900 only; no measurement."""

import copy
import math
from dataclasses import replace

import pytest
import torch

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3, ordinal_law_column
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home
from snn_data_lake.training import many_brains as mb

SEED, PID = 9900, "gs.t0.p3.0"


@pytest.fixture(scope="module")
def brain():
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        # binds a reader, whose live fields the readers below take; nothing is taught
        sh.pose(made, PID, SEED)
        try:
            yield made
        finally:
            made.close()


def _lessons(pid, epochs):
    return [
        (e[-1].text, e[-1].label) for x in tp.GS_PROBLEMS[pid].teach_epochs(SEED, epochs) for e in x
    ]


def _exam(pid):
    problem = tp.GS_PROBLEMS[pid]
    items = tuple(problem.items(SEED, "validation"))[:48]
    return [(tp.combo_text(problem.family, i), problem.label(SEED, i)) for i in items]


def _units(pid, batches):
    """The units the engine's own search picks."""
    first = _lessons(pid, 1)
    texts, labels = [t for t, _ in first], [y for _, y in first]
    return [
        replace(u, unit_id=9 * o + u.unit_id)
        for o in range(batches)
        for u in gl.column_batch(texts, labels, SEED, pid, o, 9, "column.v2", 9)[0]
    ]


def _actor(brain, pid, batches):
    bound = brain._g9_actors[PID].factory
    factory = {k: copy.deepcopy(v) for k, v in bound.items() if k != "engine_binding"}
    factory |= sh._start_factory(brain, pid, SEED)[0]
    if not batches:
        return pp.PosedActor(factory, {}, brain._reservoir_of), [], []
    units = _units(pid, batches)
    feeds = [
        ordinal_law_column(brain.reservoir, SEED, pid, j, gc.BATCH, JOIN_LAW_ORDINAL_V3)
        for j in range(len(units))
    ]
    back = {"source": gc.RETURN_LABEL, "sign": 1, "weight": 0.2, "delay": 0, "receipt": "0" * 64}
    built = factory | {
        "population_origin": "constructed",
        "units": pp.unit_rows(units),
        "w_feed": [list(row) for row in zip(*feeds, strict=True)],
        "out_eligible": [[False] * len(factory["labels"]) for _ in units],
        "attachments": [{**back, "target": u.unit_id} for u in units],
    }
    people = pp.PosedActor(built, {}, brain._reservoir_of).population
    people.equal_pulse = frozenset(u.unit_id for u in units)
    people.scopes = {u.unit_id: (pid,) for u in units}
    state = people.state()
    return (
        pp.PosedActor(factory, {}, brain._reservoir_of, pp.GrownPopulation.from_state(state)),
        units,
        feeds,
    )


def _teach(actor, pid, lessons, epoch="0"):
    """The engine's own lessons -> (the answer before each, whether it made a deposit)."""
    learner, seen = actor.reader.learner, []
    kind = type(learner)  # the class: a new attempt puts a new learner in
    name = "teach_answer" if hasattr(kind, "teach_answer") else "respond"  # what a teach asks
    respond = getattr(kind, name)
    for i, (text, label) in enumerate(lessons):
        said = []
        setattr(kind, name, lambda self, x, said=said: said.append(respond(self, x)) or said[-1])
        actor.effect(
            {
                "op": "teach",
                "problem_id": pid,
                "turns": [[text, "probe", label]],
                "shifted_label": None,
                "neuron_mask": [True] * len(learner.neurons),
                "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
                "return_neutered": False,
            },
            event_id=f"{epoch}-{i}",
        )
        setattr(kind, name, respond)
        seen.append((learner.responses.index(said[0]), actor.busy == actor.teaches))
    return seen


def _same(brain, pid, batches, epochs, change=lambda learner: None):
    actor, _, _ = _actor(brain, pid, batches)
    change(actor.reader.learner)
    lessons, exam = _lessons(pid, epochs), _exam(pid)
    b, texts = mb.from_actor(actor, lessons, exam)
    w, answers, trace, refused = mb.run(b)
    seen = _teach(actor, pid, lessons)
    learner = actor.reader.learner
    assert w[0].tolist() == [n.w for n in learner.neurons]
    changed = [(i, a) for i, (a, moved) in enumerate(seen) if moved]
    assert list(zip(trace.lesson[0].tolist(), trace.answer[0].tolist(), strict=True)) == changed
    assert all(b.target[0, b.order[0, i]] == a for i, (a, moved) in enumerate(seen) if not moved)
    names = [learner.responses[k] for k in answers[0].tolist()]
    assert [names[texts.index(t)] for t, _ in exam] == [
        actor.read_held([[t, "probe", None]]) for t, _ in exam
    ]
    assert refused == []
    return b, w, trace


@pytest.mark.parametrize("batches", [0, 1, 5])
def test_the_same_bytes_as_the_engine(brain, batches):
    _, _, trace = _same(brain, PID, batches, 2)
    assert trace.redone == [] and int(trace.count[0]) > 20


def test_the_band_caps_the_same_weights(brain):
    band = 0.4

    def change(learner):
        learner._g9_reader_band = band

    _, w, _ = _same(brain, PID, 1, 2, change)
    assert int((w.abs() == band).sum()) > 20


def test_a_tie_is_redone_exactly(brain):
    def change(learner):  # nine equal readers: the first answer is a tie of all nine
        for n in learner.neurons:
            n.w = [0.3] * len(n.w)

    _, _, trace = _same(brain, PID, 1, 1, change)
    assert trace.redone == [0]


def test_a_brain_whose_units_hear_the_reader_is_refused_alone(brain):
    b, _ = mb.from_actor(_actor(brain, PID, 1)[0], _lessons(PID, 1))
    loud = replace(b, w=b.w.clone())
    loud.w[0, int(b.silent)] += 1.0
    assert mb.run(mb.stack([b, loud, b]))[3] == [1]


def test_brains_of_different_size_in_one_batch_equal_each_alone(brain):
    other = "gs.t1.q4.1"
    ones = [
        mb.from_actor(_actor(brain, PID, 0)[0], _lessons(PID, 3), _exam(PID))[0],
        mb.from_actor(_actor(brain, other, 5)[0], _lessons(other, 2))[0],
        mb.from_actor(_actor(brain, PID, 1)[0], _lessons(PID, 1))[0],
    ]
    w, answers, trace, _ = mb.run(mb.stack(ones))
    for i, b in enumerate(ones):
        alone, said, t, _ = mb.run(b)
        assert torch.equal(w[i], alone[0]) and torch.equal(answers[i, : said.shape[1]], said[0])
        assert trace.lesson[i, : trace.count[i]].tolist() == t.lesson[0].tolist()


def test_units_added_to_a_batch_are_the_engines(brain):
    lessons = _lessons(PID, 1)
    actor, units, feeds = _actor(brain, PID, 1)
    bare, _ = mb.from_actor(_actor(brain, PID, 0)[0], lessons)
    grown, _ = mb.from_actor(actor, lessons)
    assert torch.equal(mb.forward(mb.with_units(bare, units, feeds)), mb.forward(grown))
    assert not torch.equal(mb.forward(bare), mb.forward(grown))


@pytest.mark.parametrize(
    "kind", ["column.v1", "column.random.v1", "column.v2", "column.shuffled.v3"]
)
def test_the_search_picks_the_engines_units(kind):
    first = _lessons(PID, 1)
    texts, labels = [t for t, _ in first], [y for _, y in first]
    picked = mb.columns(texts, labels, SEED, PID, (0, 3), 9, kind, 9)
    assert picked == [gl.column_batch(texts, labels, SEED, PID, o, 9, kind, 9)[0] for o in (0, 3)]


def test_another_rule_is_refused_by_name(brain):
    actor, _, _ = _actor(brain, PID, 1)
    actor.factory["reader_teach"] = pp.READER_TEACH
    with pytest.raises(mb.CoreRefused, match="READER_TEACH"):
        mb.from_actor(actor, _lessons(PID, 1))
    actor, _, _ = _actor(brain, PID, 1)
    actor.population.equal_pulse = frozenset()
    with pytest.raises(mb.CoreRefused, match="PULSE"):
        mb.from_actor(actor, _lessons(PID, 1))
    actor, _, _ = _actor(brain, PID, 1)
    actor.reader.arm = "RSTDP_BRAIN_SHUF"  # taught the shifted label, which the core never sees
    with pytest.raises(mb.CoreRefused, match="arm"):
        mb.from_actor(actor, _lessons(PID, 1))
    actor, _, _ = _actor(brain, PID, 1)
    actor.units = actor.units[::-1]
    with pytest.raises(mb.CoreRefused, match="order"):
        mb.from_actor(actor, _lessons(PID, 1))
    actor, _, _ = _actor(brain, PID, 1)
    actor.factory["path"] = {"hook": "return", "change": "off"}
    with pytest.raises(mb.CoreRefused, match="changed path"):
        mb.from_actor(actor, _lessons(PID, 1))


def test_a_unit_at_its_threshold_and_a_late_one_are_heard_as_the_engine_hears_them(brain):
    """The threshold set to a unit's own peak drive, one float step above, and a late crossing."""
    from snn_data_lake.growth.grown_code import _drive

    lessons = _lessons(PID, 1)
    actor, units, _ = _actor(brain, PID, 1)
    b, texts = mb.from_actor(actor, lessons)
    ranks = [b.ranks[0, i].tolist() for i in range(len(texts))]
    peaks = [
        max(_drive(u, ranks[k], 8.0, t) for t in range(1, u.window + 1))
        for k, u in enumerate(units)
    ]
    edge = [math.nextafter(p, 9.0) if k % 2 else p for k, p in enumerate(peaks)]
    late = [replace(u, w_in=(1.0,) * 52, threshold=2.0 + k, window=40) for k, u in enumerate(units)]
    for made in ([replace(u, threshold=x) for u, x in zip(units, edge, strict=True)], late):
        actor.units = tuple(made)
        core, _ = mb.from_actor(actor, lessons)
        mask = mb.forward(core)[0].tolist()
        for k in range(0, len(texts), 6):
            pool = actor.reader.drive._pool
            pool.reset_carriers()
            heard = actor._turn_features(pool, [[texts[k], "probe", None]], 8.0, {})[0]
            assert mask[k] == heard


def test_a_line_at_the_half_is_read_as_the_engine_rounds_it():
    """One line, three units of feed: a plain sum and the engine's differ in the last bit."""
    zero = torch.zeros((1, 1, 1), dtype=torch.float64)
    f = [0.1, 0.2, 0.3]
    half = 0.5 - sum(f, 0.0)
    for own in (half, math.nextafter(half, 1.0), math.nextafter(half, -1.0), 0.4):
        b = mb.Batch(
            ranks=torch.zeros((1, 1, 1), dtype=torch.int64),
            w_in=torch.ones((1, 3, 1), dtype=torch.float64),
            threshold=torch.full((1, 3), 0.5, dtype=torch.float64),
            window=torch.ones((1, 3), dtype=torch.int64),
            feed_unit=torch.tensor([[0, 1, 2]]),
            feed_line=torch.zeros((1, 3), dtype=torch.int64),
            feed_value=torch.tensor([f], dtype=torch.float64),
            base=zero + own,
            w=zero,
            order=torch.zeros((1, 1), dtype=torch.int64),
            target=torch.zeros((1, 1), dtype=torch.int64),
            silent=torch.tensor([-1]),
            psp=torch.tensor([0.0, 0.9], dtype=torch.float64),
            gain=1.0,
            scale=1.0,
            fire_at=1,
            heard_until=14,
            kernel=0.9,
            step=0.05,
            margin=0.05,
            band=4.0,
        )
        assert bool(mb.forward(b)[0, 0, 0]) == (round(own + sum(f, 0.0)) >= 1)


def test_an_attempt_cut_in_two_and_continued_is_the_uncut_one(brain):
    actor, _, _ = _actor(brain, PID, 1)
    b, _ = mb.from_actor(actor, _lessons(PID, 4))
    mask = mb.forward(b)
    whole, trace = mb.lessons(b, mask)
    count = int(trace.count[0])
    # before any lesson, just before and just after a deposit, and late
    at = [int(trace.lesson[0, k]) + j for k in (0, count // 2, count - 1) for j in (0, 1)]
    for cut in {1, *at} - {0}:
        first, one = mb.lessons(replace(b, order=b.order[:, :cut]), mask)
        second, two = mb.lessons(replace(b, w=first, order=b.order[:, cut:]), mask)
        assert torch.equal(second, whole)
        assert int(one.count[0] + two.count[0]) == count


def test_a_later_attempt_starts_from_the_start_weights(brain):
    """With the engine's own binding, cut to attempts of one epoch."""
    actor, _, _ = _actor(brain, PID, 1)
    bound = brain._g9_actors[PID].factory["engine_binding"]
    fix = {**bound["growth_fix"], "fit_epochs": 1}
    actor.factory["engine_binding"] = {**bound, "growth_fix": fix}
    lessons = _lessons(PID, 1)
    assert [t for t, _ in lessons] == [e[-1][0] for e in bound["schedule"][0]]
    start = mb.from_actor(actor, lessons)[0].w
    _teach(actor, PID, lessons)
    learner = actor.reader.learner
    b, _ = mb.from_actor(actor, lessons)
    assert torch.equal(b.w, start) and actor.reader.learner is learner
    assert start[0].tolist() != [n.w for n in learner.neurons]
    exam = _exam(PID)  # an exam between two attempts reads the reader as the first one left it
    read, texts = mb.from_actor(actor, [], exam)
    assert read.w[0].tolist() == [n.w for n in learner.neurons]
    said = mb.exam(read, read.w, mb.forward(read))[0].tolist()
    assert [learner.responses[said[texts.index(t)]] for t, _ in exam] == [
        actor.read_held([[t, "probe", None]]) for t, _ in exam
    ]
    w = mb.run(b)[0]
    half = len(lessons) // 2
    _teach(actor, PID, lessons[:half], "1")
    with pytest.raises(mb.CoreRefused, match="next attempt"):
        mb.from_actor(actor, lessons)
    rest = mb.run(mb.from_actor(actor, lessons[half:])[0])[0]  # an attempt cut in two goes on
    _teach(actor, PID, lessons[half:], "2")
    now = [n.w for n in actor.reader.learner.neurons]
    assert actor.reader.learner is not learner and w[0].tolist() == rest[0].tolist() == now


def test_brains_with_different_labels_are_not_stacked(brain):
    b, _ = mb.from_actor(_actor(brain, PID, 0)[0], _lessons(PID, 1))
    with pytest.raises(mb.CoreRefused, match="labels"):
        mb.stack([b, replace(b, w=b.w[:, :2])])


def test_a_text_taught_again_leaves_its_last_lesson_in_the_return_rows(brain):
    """A, B, A where both cross one unit: its row keeps the second A's crossing, not B's."""
    taught, made = _actor(brain, PID, 1)[0], _actor(brain, PID, 1)[0]
    texts = list(dict(_lessons(PID, 1)).items())
    heard = mb.attempt(made, texts)[2]
    a, b = next(
        (a, b)
        for i, a in enumerate(texts)
        for b in texts[i + 1 :]
        if any(t is not None and heard[b[0]][1][u] is not None for u, t in heard[a[0]][1].items())
    )
    lessons = [a, b, a]
    _teach(taught, PID, lessons)
    mb.install(made, lessons, [f"0-{i}" for i in range(3)], mb.attempt(made, lessons))
    assert made.port.post == taught.port.post
    assert made.clock == taught.clock
