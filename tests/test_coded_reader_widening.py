"""The widening rule for an open posed reader with a `reader_code`, behind R2_LIVE (held, False):
docs/handoff/R2-CODED-READER-WIDENING-1228.md. Fixtures only."""

import copy
import json
import random

import numpy as np
import pytest
from test_g9_posed_actor import _bind, _teach
from test_r1_solved_line_set import _read, _reset, _solve
from test_r2_live_widening import _births, _join_unit, _live
from test_r2_replay_hydration import _private_brain

import snn_data_lake.readout.posed_problem as pp
from snn_data_lake.readout.event_code import ZeroSpikePercept
from snn_data_lake.readout.online_ridge import P0, VrlsLearner

VRLS = pp.READER_CODE_VRLS
CODES = sorted(pp.READER_CODES)
LABELS = ["A", "B", "C"]


def _percept(rng, code, n):
    if code == VRLS:
        return [rng.gauss(0.2, 1.0) for _ in range(n)]
    return [1.0] + [float(rng.random() < 0.3) for _ in range(n - 1)]


def _taught(code, rng, count=40):
    lr = pp._reader_learner(LABELS, 3, code)
    for i in range(count):
        lr.interact(_percept(rng, code, lr.n_in), LABELS[i % 2])
    return lr


def _scores(lr, percepts):
    return [[v.hex() for v in lr._label_drives(lr.encode(p))] for p in percepts]


@pytest.mark.parametrize("code", CODES)
def test_no_old_score_moves_for_any_value_of_the_new_lines(code):
    rng = random.Random(5)
    lr = _taught(code, rng)
    old = [_percept(rng, code, lr.n_in) for _ in range(12)]
    before, n, k = _scores(lr, old), lr.n_in, pp.READER_CODES[code]
    for step in (1, 2):
        lr.widen(k)
        assert lr.born == n and lr.n_in == n + step * k
        for fill in (0.0, 1.0):
            assert _scores(lr, [p + [fill] * (step * k) for p in old]) == before
    assert all(len(x) == lr.n_in for x, _fb, _key in lr._replay)
    with pytest.raises(ValueError, match="k >= 1"):
        lr.widen(0)


@pytest.mark.parametrize("code", CODES)
def test_a_widened_reader_learns_from_the_new_line(code):
    """Two labels that only the joined line tells apart."""
    rng = random.Random(6)
    lr, k = _taught(code, rng, count=6), pp.READER_CODES[code]
    lr.widen(k)
    base = _percept(rng, code, lr.born)
    pair = [(base + [on] * k, fb) for on, fb in ((0.0, "A"), (1.0, "B"))]
    assert lr.respond(pair[0][0]) == lr.respond(pair[1][0])
    for _ in range(60):
        for x, fb in pair:
            lr.interact(x, fb)
    if code == VRLS:
        assert [lr.respond(x) for x, _ in pair] == ["A", "B"]
    else:  # one of ~80 active lines: its own weights learn which label it belongs to
        a, b = (lr.neurons[i].w[lr.born :] for i in (0, 1))
        assert min(b) > 0.0 >= max(a)


@pytest.mark.parametrize("code", [c for c in CODES if c != VRLS])
def test_a_read_that_only_untaught_joined_lines_reach_is_refused(code):
    rng = random.Random(8)
    lr, k = _taught(code, rng), pp.READER_CODES[code]
    lr.widen(k)
    lone = [0.0] * lr.born + [1.0] * k
    with pytest.raises(ZeroSpikePercept, match="none of them is taught"):
        lr.respond(lone)
    lr.respond([1.0] + lone[1:])  # one born line fires too: answered as before
    lr.interact(lone, "B")
    assert lr.respond(lone) == "B"
    with pytest.raises(ZeroSpikePercept, match="no line fired"):
        lr.respond([0.0] * lr.n_in)


@pytest.mark.pool
@pytest.mark.parametrize("op", ["read", "teach"])
def test_a_posed_teach_reaches_a_lone_joined_line_and_a_posed_read_does_not(monkeypatch, op):
    code = pp.READER_CODE_EVENT
    with _private_brain() as (brain, _):
        actor = _bind_code(brain, monkeypatch, code)
        _teach(brain, actor)
        _live(monkeypatch)
        _join_unit(brain, 901)
        assert actor.reader.widen_for_join(901, "other") is True
        _reset(brain)
        real = actor._turn_features

        def lone(*args, **kw):
            features, ranks, crossing = real(*args, **kw)
            return [0.0] * 256 + [1.0], ranks, crossing

        monkeypatch.setattr(actor, "_turn_features", lone)
        if op == "read":
            with pytest.raises(ZeroSpikePercept, match="none of them is taught"):
                _read(brain, actor)
            return
        _teach(brain, actor)
        assert _read(brain, actor) in actor.reader.labels


def test_a_new_ridge_line_starts_as_a_born_line_does():
    """Its own mean and sd from its own first teach (never the zeros before it joined), so its first
    teach standardizes to 0 and moves nothing of its own, as a born line's first teach does."""
    rng = random.Random(7)
    lr = _taught(VRLS, rng, count=30)
    twin, n = copy.deepcopy(lr), lr.n_in
    lr.widen(1)
    seen = []
    for i in range(3):
        x, v = _percept(rng, VRLS, n), rng.gauss(4.0, 0.1)
        seen.append(v)
        lr.interact([*x, v], LABELS[i % 2])
        twin.interact(x, LABELS[i % 2])
        if i == 0:  # the old lines learned exactly what the unwidened reader learned
            assert [row[:n] for row in lr._vrls["w"]] == twin._vrls["w"]
            assert [row[n] for row in lr._vrls["w"]] == [0.0] * 3 and lr._vrls["p"][n][n] == P0
    mean, sd = lr._stats()
    assert mean[n] == pytest.approx(np.mean(seen)) and sd[n] == pytest.approx(np.std(seen))
    assert lr._vrls["since"] == [0] * n + [30]
    assert lr._vrls["mean"][:n] == twin._vrls["mean"] and "since" not in twin._vrls


@pytest.mark.parametrize(
    "spoil",
    [
        lambda b: b.pop("since"),
        lambda b: b["since"].pop(),
        lambda b: b["since"].__setitem__(0, 1),
        lambda b: b["since"].__setitem__(-1, 99),
        lambda b: b["since"].__setitem__(-1, 1.0),
        lambda b: b["since"].__setitem__(-2, 9),
    ],
)
def test_a_malformed_since_is_refused(spoil):
    lr = VrlsLearner(LABELS, 4, seed=1)
    for i in range(8):
        lr.interact([float(i), 1.0, 2.0, -float(i % 3)], LABELS[i % 2])
    lr.widen(1)
    lr.widen(1)
    lr._check_block(copy.deepcopy(lr._vrls))
    bad = copy.deepcopy(lr._vrls)
    spoil(bad)
    with pytest.raises(ValueError, match="VRLS_STATE"):
        lr._check_block(bad)
    plain = VrlsLearner(LABELS, 4, seed=1)
    with pytest.raises(ValueError, match="VRLS_STATE"):  # an unwidened reader holds no `since`
        plain._check_block({**plain._vrls, "since": [0] * 4})


def _bind_code(brain, monkeypatch, code):
    real = brain.bind_part_d_reader
    extra = {"arm": "RSTDP_D"} if code == VRLS else {}
    monkeypatch.setattr(
        brain, "bind_part_d_reader", lambda f: real({**f, "reader_code": code, **extra})
    )
    return _bind(brain)[2]


@pytest.mark.pool
@pytest.mark.parametrize("code", CODES)
def test_an_open_coded_reader_widens_learns_saves_and_restores(monkeypatch, code):
    with _private_brain() as (brain, _):
        actor = _bind_code(brain, monkeypatch, code)
        _teach(brain, actor)
        reader, answer, ticks = actor.reader, _read(brain, actor), pp.READER_CODES[code]
        with pytest.raises(pp.PosedRefused, match="R2_HELD"):
            reader.widen_for_join(901, "other")
        _live(monkeypatch)
        early = actor.state_dict(bind=True)  # saved before the join, restored after it (W-R2)
        assert reader.widen_for_join(900, reader.problem_id) is False and reader.masked == [900]
        reader.masked.clear()
        _join_unit(brain, 901)
        assert reader.widen_for_join(901, "other", dry=True) is True and reader.joined == []
        assert reader.widen_for_join(901, "other") is True
        assert reader.learner.n_in == 257 * ticks and reader.born == 256
        with pytest.raises(pp.PosedRefused, match="already holds a line"):
            reader.widen_for_join(901, "other")
        behind = pp.PosedActor.restore(early, _births(brain, 901), brain._reservoir_of)
        assert behind.reader.joined == [[901, "live"]]
        assert behind.reader.learner._snapshot() == reader.learner._snapshot()
        _reset(brain)
        assert _read(brain, actor) == answer  # the old answer holds on the wider pool
        _teach(brain, actor)
        saved = json.loads(json.dumps(actor.state_dict(bind=True)))
        assert saved["reader"]["schema"] == pp.OWNER_SCHEMA_V5
        assert saved["reader"]["behaviour"] is not None
        kept = pp.PosedActor.restore(saved, _births(brain, 901), brain._reservoir_of)
        assert kept.reader.probe == "equal" and kept.reader.joined == [[901, "live"]]
        assert kept.reader.learner._snapshot() == actor.reader.learner._snapshot()
        stamp = reader.line_stamp()
        assert stamp["rule"] == code and stamp["joined"] == [[901, "live"]]
        _solve(brain)
        assert reader.line_map[-1] == (901, "live") and len(reader.line_map) == 257
        assert _read(brain, actor) in reader.labels
        assert reader.widen_for_join(902, "other") is False  # solved: its line set is kept


@pytest.mark.pool
def test_the_order_codes_joined_ticks_follow_every_born_tick(monkeypatch):
    """Line order: born x tick 1, born x tick 2, then unit 901's ticks, then unit 902's, so a second
    join moves no line of the first."""
    _live(monkeypatch)
    with _private_brain() as (brain, _):
        reader = _bind_code(brain, monkeypatch, pp.READER_CODE_TICKS).reader
        for unit in (901, 902):
            _join_unit(brain, unit)
            reader.widen_for_join(unit, "other")
        _reset(brain)
        t1, t2 = ([base + i for i in range(258)] for base in (0, 1000))
        got = reader.tick_lines([t1, t2])
        assert got == t1[:256] + t2[:256] + [256, 1256, 257, 1257]
