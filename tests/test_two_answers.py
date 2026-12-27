"""A group of neurons hears two answers and learns any rule over them (composite form pairs.v1).

Design: specs/022-unified-brain-arc/evidence/two-answers-group-DESIGN-1227.md. The units are placed
by hand here, on a throwaway home. Nothing live builds such a group.
"""

import copy
import itertools
import math
import random

import pytest
from test_g10_alpha_route import PARTS, Q, _q_factory
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3, ordinal_law_column
from snn_data_lake.growth.grown_code import latencies
from snn_data_lake.readout.posed_problem import (
    COMPOSITE_OFFSETS,
    COMPOSITE_PAIRS,
    PAIRS_THRESHOLD,
    READER_CODE_EVENT,
    READER_TEACH_RULE,
    PosedActor,
    PosedRefused,
    _reader_learner,
    reader_d1,
    teach_cap_for,
)
from snn_data_lake.readout.taught_problems import LABELS, PROBLEMS

RULES = {
    "exactly one": lambda a, b: a ^ b,
    "both": lambda a, b: a & b,
    "first yes, second no": lambda a, b: a & (1 - b),  # the one that shows a change of places
}


@pytest.fixture(scope="module")
def brain():
    with _private_brain() as (brain, _):
        yield brain


def pairs_factory(brain, n=36):
    """`n` units placed by hand: each hears one answer of each part, the four pairs in turn."""
    f = _q_factory(brain)
    labels, blank = f["labels"], f["units"][0]
    seen = list(itertools.islice(itertools.cycle(itertools.product(LABELS, LABELS)), n))
    feed = [ordinal_law_column(brain.reservoir, 0, Q, j, 9, JOIN_LAW_ORDINAL_V3) for j in range(n)]
    return {
        **f,
        "arm": "RSTDP_D",
        "units": [
            {
                **blank,
                "unit_id": j,
                "threshold": PAIRS_THRESHOLD,
                "sign": -1 if j % 9 == 8 else 1,
            }
            for j in range(n)
        ],
        "w_feed": [list(row) for row in zip(*feed, strict=True)],
        "out_eligible": [[False] * len(labels) for _ in range(n)],
        "attachments": [
            {
                "source": f"{part}:{label}",
                "target": j,
                "sign": 1,
                "weight": 1.0,
                "delay": 0,
                "receipt": "3" * 64,
            }
            for j, pair in enumerate(seen)
            for part, label in zip(PARTS, pair, strict=True)
        ],
        "composite": {**f["composite"], "form": COMPOSITE_PAIRS},
        "reader_code": READER_CODE_EVENT,
        "reader_teach": READER_TEACH_RULE,
        "trace": "per_event",
        "m_r": reader_d1(_reader_learner(labels, 0, READER_CODE_EVENT)),
        "teach_cap": teach_cap_for(Q, 0),
    }


def make(brain, factory=None):
    return PosedActor(copy.deepcopy(factory or pairs_factory(brain)), {}, brain._reservoir_of)


def teach(actor, event_id, text, heard, label):
    actor.effect(
        {
            "op": "teach",
            "problem_id": Q,
            "turns": [[text, "probe", LABELS[label]]],
            "shifted_label": None,
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": [True] * len(actor.port.rows),
            "return_neutered": False,
            "delivered": [
                [f"{part}:{LABELS[a]}", at]
                for part, a, at in zip(PARTS, heard, COMPOSITE_OFFSETS, strict=True)
            ],
            "part_events": ["a", "b"],
            "part_solved": [True, True],
        },
        event_id=event_id,
    )


def ask(actor, text, heard):
    return actor.read_held([[text, "probe", None]], parts=[LABELS[a] for a in heard])


def texts():
    """(16 taught texts, 64 others), each with its two answers, every pair equally often."""
    words = "jar pen cup hat key map net owl pig rug sun toy van web yak zip".split()
    rng = random.Random(9900)
    all_texts = rng.sample([" ".join(p) for p in itertools.permutations(words, 3)], 80)
    rows = [(t, (k // 2 % 2, k % 2)) for k, t in enumerate(all_texts)]
    return rows[:16], rows[16:]


def learned(brain, rule, heard=lambda pair, k: pair):
    """A group taught `rule` on 16 texts, and how many of 64 other texts it gets wrong."""
    actor = make(brain)
    taught, others = texts()
    for n in range(12):
        for k, (text, pair) in enumerate(taught):
            teach(actor, f"{n}-{k}", text, heard(pair, k), rule(*pair))
    wrong = sum(
        ask(actor, text, heard(pair, k)) != LABELS[rule(*pair)]
        for k, (text, pair) in enumerate(others)
    )
    return actor, wrong


@pytest.mark.parametrize("rule", RULES)
def test_a_group_learns_a_rule_over_two_answers_from_lessons(brain, rule):
    before = make(brain)
    actor, wrong = learned(brain, RULES[rule])
    assert wrong <= 1, wrong
    assert actor.port.weights == before.port.weights and actor.units == before.units


def test_with_answers_that_belong_to_other_texts_it_can_only_guess(brain):
    rng = random.Random(1)
    _, wrong = learned(
        brain, RULES["exactly one"], heard=lambda pair, k: (rng.randrange(2), rng.randrange(2))
    )
    assert wrong >= 16, wrong


def test_the_threshold_is_the_written_number_between_one_arrival_and_two():
    assert abs(PAIRS_THRESHOLD - 1.5 * math.exp(-1 / 8)) < 1e-15


def broken(f):
    """(what is wrong, the factory with that one thing wrong[, what refuses it])."""

    def bad(**change):
        return {**f, **change}

    def unit(**change):
        return bad(units=[{**f["units"][0], **change}, *f["units"][1:]])

    def row(at=0, **change):
        rows = copy.deepcopy(f["attachments"])
        rows[at] |= change
        return bad(attachments=rows)

    rows, labels = f["attachments"], f["labels"]
    other = next(label for label in labels if label not in LABELS)
    yield "a unit hears a word", unit(w_in=[0.1] + [0.0] * 51)
    yield "a unit fires on one answer", unit(threshold=PAIRS_THRESHOLD / 2)
    yield "a unit is switched off", unit(active=False)
    yield "a unit votes", unit(out=[0.1] + [0.0] * (len(labels) - 1))
    yield (
        "a unit may learn to vote",
        bad(out_eligible=[[True] * len(labels), *f["out_eligible"][1:]]),
    )
    yield "a unit hears one part only", bad(attachments=rows[1:])
    yield "a unit hears one part twice", row(source=f"{PARTS[1]}:{LABELS[1]}")
    yield "a unit hears its own problem's answer", row(source=LABELS[0])
    yield "a connection is weaker", row(weight=0.9)
    yield "a connection is late", row(delay=1), "reader_code"
    yield "a third answer", row(source=f"{PARTS[0]}:{other}")
    yield (
        "one pair is missing",
        {
            **f,
            "units": f["units"][:3],
            "w_feed": [r[:3] for r in f["w_feed"]],
            "out_eligible": f["out_eligible"][:3],
            "attachments": rows[:6],
        },
    )
    yield "another form", bad(composite={**f["composite"], "form": "pairs.v2"}), "reader_code"
    yield "no reader code", {k: v for k, v in f.items() if k != "reader_code"}
    yield "another reader code", bad(reader_code="event.v2/ticks2")
    rule = ("reader_teach", "m_r", "teach_cap")
    yield "no teaching rule", {k: v for k, v in f.items() if k not in rule}
    yield "unit credit", bad(credit="unit_error_v1")
    yield (
        "today's composite with the reader code",
        bad(composite={k: v for k, v in f["composite"].items() if k != "form"}),
        "reader_code",
    )


def test_each_rule_of_the_group_is_checked(brain):
    f = pairs_factory(brain)
    make(brain, f)
    names = []
    for name, factory, *by in broken(f):
        names.append(name)
        with pytest.raises(PosedRefused, match=(by or ["COMPOSITE_PAIRS"])[0]):
            make(brain, factory)
            pytest.fail(f"accepted: {name}")
    assert len(names) == 18


def test_a_unit_fires_on_its_own_pair_of_answers_and_on_nothing_less(brain):
    actor = make(brain)

    def fired(*delivered):
        heard = actor.port.context(
            actor.units,
            0.0,
            delivered=[[s, at] for s, at in zip(delivered, COMPOSITE_OFFSETS, strict=False)],
        )
        at = latencies(actor.units, (0.0,) * 52, 8.0, afferents=heard)
        return {k for k, t in enumerate(at) if t is not None}

    a, b = ([f"{part}:{label}" for label in LABELS] for part in PARTS)
    for j, (first, second) in enumerate(itertools.product(a, b)):
        assert fired(first, second) == set(range(j, 36, 4))
        assert fired(first) == fired(second) == set()


def test_the_living_brain_refuses_such_a_group(brain, monkeypatch):
    monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
    with pytest.raises(PosedRefused, match="READER_CODE_LIVE"):
        brain.bind_part_d_reader(pairs_factory(brain))


def test_it_binds_at_the_brains_own_door_on_a_throwaway_home():
    from test_g9_posed_actor import _bind

    with _private_brain() as (brain, _):
        for part, first in zip(PARTS, (0, 10), strict=True):
            _bind(brain, problem_id=part, first=first, origin="constructed")
        f = pairs_factory(brain)
        f["units"] = [{**u, "unit_id": u["unit_id"] + 40} for u in f["units"]]
        f["attachments"] = [{**r, "target": r["target"] + 40} for r in f["attachments"]]
        brain.bind_part_d_reader(f)
        assert brain._r2_fault is None and Q in brain._g9_actors


def test_the_problems_used_here_exist():
    assert {Q, *PARTS} <= set(PROBLEMS)
