"""T131 vrls r1: the online ridge read behind the posed `reader_code` marker "event.v3/vrls160"
(design docs/handoff/readout-encoding/ONLINE-RIDGE-READ-R1-DESIGN-1221.md, reds 1-13 and 16; red 14
is test_posed_vrls_reader_door.py, red 15 the A/B vrls-r1/ab.py.txt). Fixtures only: every reader
code is refused on the live home (READER_CODE_LIVE).

Dated line 2026-12-26 (VRLS160-DESIGN-1226.md r1): the solve starts at P = I/160, not I, under the
new code name; reds 17-19 are that change's own."""

import ast
import copy
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import pytest
from test_g9_posed_actor import _bind, _saved_one_actor, _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.readout import _IXN_INTENTS, online_ridge, posed_problem
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, widen_lines
from snn_data_lake.readout.online_ridge import EPS, VrlsLearner

LABELS = list(_IXN_INTENTS)
GREET, GOAL = LABELS.index("GREET"), LABELS.index("GOAL")


def _stream(n=24, count=80, seed=3):
    """GREET/GOAL items on n lines of unequal scale and mean; the other seven stay untaught."""
    rng = random.Random(seed)
    xs, ys = [], []
    for _ in range(count):
        x = [rng.gauss(0.0, 1.0) for _ in range(n)]
        ys.append("GREET" if x[0] - x[1] + 0.3 * rng.gauss(0.0, 1.0) > 0.0 else "GOAL")
        xs.append([v * (1.0 + i % 3) + 0.5 * i for i, v in enumerate(x)])
    return xs, ys


def _taught(xs, ys):
    lr = VrlsLearner(LABELS, len(xs[0]), seed=0)
    for x, y in zip(xs, ys, strict=True):
        lr.interact(x, y, _record=False)
    return lr


def _reference(xs, ys, *, first=True, ddof=0, lam=160.0, bias=False, forget=1.0):
    """The frozen gate's rls() (vrls_gate.py.txt, sha256 e0a62adc...): Welford with the percept
    counted first, population sd, z = (x - m)/(s + 1e-9), RLS with P0 = I/lam, no bias, no
    forgetting (the gate ran lam 1, the start before 2026-12-26; vrls160 is lam 160); copied, with
    each plant as a switch. Returns the final statistics, P and W."""
    n = len(xs[0])
    m, m2 = np.zeros(n), np.zeros(n)
    P, W, T = np.eye(n + bias) / lam, np.zeros((len(LABELS), n + bias)), np.eye(len(LABELS))
    for t, (x, y) in enumerate(zip(xs, ys, strict=True), 1):
        x = np.array(x)
        if not first:  # plant: z from the statistics before this percept is counted
            z = (x - m) / (np.sqrt(m2 / max(t - 1, 1)) + EPS)
        d = x - m
        m += d / t
        m2 += d * (x - m)
        if first:
            z = (x - m) / (np.sqrt(m2 / max(t - ddof, 1)) + EPS)
        if bias:
            z = np.append(z, 1.0)
        pz = P @ z
        g = pz / (forget + z @ pz)
        W += np.outer(T[LABELS.index(y)] - W @ z, g)
        P = (P - np.outer(g, pz)) / forget
    return m, np.sqrt(m2 / max(len(xs) - ddof, 1)) + EPS, P, W


def _ref_answers(m, sd, W, probes, taught, *, every_label=False):
    """r0's first_max over the taught labels (or, as a plant, over all nine)."""
    out = []
    for x in probes:
        z = (np.array(x) - m) / sd
        s, a = W @ z, np.abs(W) @ np.abs(z)
        pool = range(len(LABELS)) if every_label else sorted(taught)
        top, tol = max(s[j] for j in pool), 1e-9 * max(a[j] for j in pool)
        out.append(LABELS[next(j for j in pool if s[j] >= top - tol)])
    return out


def _scores_hex(lr, probes):
    return [[v.hex() for v in lr._label_drives(lr.encode(x))] for x in probes]


def test_1_exactness_equals_the_frozen_rule_and_every_plant_fails():
    """P and W equal the gate's rls() within 1e-12 relative, the answers are equal, and each plant
    (counted after, ddof 1, the old start lambda 1, a bias line, forgetting 0.999, an all-9 argmax)
    differs."""
    xs, ys = _stream()
    lr = _taught(xs, ys)
    m, sd, P, W = _reference(xs, ys)
    got_w, got_p = np.array(lr._vrls["w"]), np.array(lr._vrls["p"])
    assert np.allclose(got_w, W, rtol=1e-12, atol=1e-12 * np.abs(W).max())
    assert np.allclose(got_p, P, rtol=1e-12, atol=1e-12 * np.abs(P).max())
    probes = _stream(seed=4)[0] + [list(-np.array(x)) for x in xs[:20]]
    answers = [lr.respond(x) for x in probes]
    assert answers == _ref_answers(m, sd, W, probes, {GREET, GOAL})
    for plant in ({"first": False}, {"ddof": 1}, {"lam": 1.0}, {"bias": True}, {"forget": 0.999}):
        _, _, _, plant_w = _reference(xs, ys, **plant)
        assert plant_w.shape != got_w.shape or not np.allclose(got_w, plant_w, rtol=1e-6), plant
    nine = _ref_answers(m, sd, W, probes, {GREET, GOAL}, every_label=True)
    assert any(a not in ("GREET", "GOAL") for a in nine), (
        "the all-9 plant answers no untaught label"
    )


def test_2_statistics_count_the_percept_first_and_a_read_moves_nothing():
    lr = VrlsLearner(LABELS, 6, seed=0)
    x = [0.5 * i - 1.0 for i in range(6)]
    lr.interact(x, "GOAL", _record=False)
    v = lr._vrls
    # counted first: the first teach standardizes to z = 0, so it moves neither W nor P
    assert v["mean"] == x and v["m2"] == [0.0] * 6 and v["taught"][GOAL] == 1
    assert v["w"] == [[0.0] * 6] * len(LABELS) and v["p"] == (np.eye(6) / 160).tolist()
    y = [1.0, -2.0, 0.25, 3.0, 0.0, 1.5]
    lr.interact(y, "GREET", _record=False)
    mean, sd = lr._stats()
    both = np.array([x, y])
    assert np.allclose(mean, both.mean(0), rtol=0, atol=1e-15)
    assert np.allclose(sd, both.std(0), rtol=1e-15, atol=0)  # population sd (ddof 0)
    before = json.dumps(lr._vrls)
    lr.respond([3.0] * 6)
    assert lr.accuracy([([0.0] * 6, "GOAL"), (y, "GREET")]) >= 0.0
    assert json.dumps(lr._vrls) == before


def test_3_the_answer_is_a_taught_label_and_ties_go_to_the_lowest_index():
    lr = VrlsLearner(LABELS, 4, seed=0)
    assert lr.respond([0.3, -0.2, 0.1, 0.0]) == "GREET"  # before any teach: the first label
    greet = VrlsLearner(LABELS, 4, seed=0)
    for i in range(5):
        greet.interact([float(i), 1.0 - i, 0.5 * i, -i], "GREET", _record=False)
    assert greet.respond([9.0, -9.0, 1.0, 2.0]) == greet.respond([-3.0, 3.0, 0.0, 0.0]) == "GREET"
    xs, ys = _stream()
    lr = _taught(xs, ys)
    mean, _ = lr._stats()
    assert lr.respond(mean.tolist()) == "GREET"  # z = 0: an exact tie among the taught labels
    probes = _stream(seed=4)[0] + [list(-np.array(x)) for x in xs[:20]]
    negative = []
    for x in probes:
        s = lr._label_drives(lr.encode(x))
        if s[GREET] < 0.0 and s[GOAL] < 0.0:
            negative.append(x)
    assert negative, "the red needs a percept whose taught scores are both negative"
    assert all(lr.respond(x) in ("GREET", "GOAL") for x in negative)


def _near_tie(margin, scale):
    """A constructed state: GREET and GOAL taught once each, mean 0 and population sd 1 on both
    lines, GOAL's row `margin` (relative) above GREET's, both rows times `scale`."""
    lr = VrlsLearner(LABELS, 2, seed=0)
    v = lr._vrls
    v["taught"][GREET] = v["taught"][GOAL] = 1
    v["m2"] = [2.0, 2.0]
    v["w"][GREET] = [scale, 0.0]
    v["w"][GOAL] = [scale * (1.0 + margin), 0.0]
    return lr


def test_3_a_near_tie_inside_the_tolerance_goes_to_the_lowest_index_and_both_plants_fail(
    monkeypatch,
):
    """Lens C MED-1: the 1e-9 tie tolerance is relative and has its own red. GOAL above GREET by
    1e-11 is a tie (GREET, the lower index); by 1e-7 it is not (GOAL); the same at scale 1e6, where
    an absolute 1e-9 would not tie. Planted tolerances 0 and 1e-3 each fail it."""

    def answers():
        return [
            _near_tie(margin, scale).respond([1.0, 0.0])
            for scale in (1.0, 1e6)
            for margin in (1e-11, 1e-7)
        ]

    assert answers() == ["GREET", "GOAL", "GREET", "GOAL"]
    for plant, want in ((0.0, ["GOAL"] * 4), (1e-3, ["GREET"] * 4)):
        monkeypatch.setattr(online_ridge, "EPS", plant)
        assert answers() == want, plant


def test_4_bits_do_not_depend_on_the_thread_count_and_the_module_has_no_blas_call():
    """The thread half is a smoke check: on this host even the gate's BLAS RLS is bit-equal at 1
    and 4 threads (lens D D3), so the AST half carries the claim, numpy 2's vecdot, matvec and
    vecmat included."""
    from threadpoolctl import threadpool_limits

    xs, ys = _stream(n=40)

    def run():
        lr = _taught(xs, ys)
        return json.dumps(lr._vrls), _scores_hex(lr, xs[:10])

    with threadpool_limits(1):
        one = run()
    with threadpool_limits(4):
        four = run()
    assert one == four
    tree = ast.parse(Path(online_ridge.__file__).read_text(encoding="utf-8"))
    banned = {"dot", "einsum", "matmul", "linalg", "inner", "vdot", "tensordot", "solve", "lstsq"}
    banned |= {"vecdot", "matvec", "vecmat"}
    nodes = list(ast.walk(tree))
    assert not any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.MatMult) for n in nodes)
    assert not any(isinstance(n, ast.Attribute) and n.attr in banned for n in nodes)
    assert not any(isinstance(n, ast.Name) and n.id in banned for n in nodes)


def test_5_the_learner_refuses_by_name():
    from snn_data_lake.growth.capacity_certificate import item_ranks

    lr = VrlsLearner(LABELS, 4, seed=0)
    with pytest.raises(ValueError, match="VRLS_REWARD"):
        lr.interact([0.0] * 4, 1.0)
    lr._g9_neuron_mask = [True] * (len(LABELS) - 1) + [False]
    with pytest.raises(ValueError, match="VRLS_MASK"):
        lr.interact([0.0] * 4, "GREET")
    lr._g9_neuron_mask = None
    with pytest.raises(ValueError, match="VRLS_NO_DRIVE"):
        lr._drive(lr.neurons[0], [0.0] * 4)
    with pytest.raises(ValueError, match="VRLS_NO_DEPOSIT"):
        lr._deposit(0, [0.0] * 4, 1.0)
    with pytest.raises(ValueError, match="VRLS_NO_REPLAY"):
        lr.replay()
    with pytest.raises(ValueError, match="online ridge"):
        widen_lines(lr, 2)
    with pytest.raises(posed_problem.PosedRefused, match="no deposit kernel"):
        posed_problem.reader_d1(lr)
    with pytest.raises(ValueError, match="rank code only"):
        item_ranks(lr, ["dog cat"])
    before = (json.dumps(lr._vrls), len(lr._replay))
    with pytest.raises(ValueError, match="VRLS_WIDTH"):  # reviewer D low 1: named
        lr.interact([0.0] * 3, "GREET")
    with pytest.raises(ValueError, match="VRLS_PERCEPT"):
        lr.interact([0.0, float("nan"), 0.0, 0.0], "GREET")
    with pytest.raises(ValueError, match="VRLS_PERCEPT"):  # lens D D5: four rows of three
        lr.interact([[0.1, 0.2, 0.3]] * 4, "GREET")
    assert (json.dumps(lr._vrls), len(lr._replay)) == before  # refused before the ring or a teach


def test_7_a_checkpoint_round_trips_rolls_back_and_a_malformed_block_is_refused_whole():
    xs, ys = _stream()
    lr = _taught(xs[:60], ys[:60])
    snap = lr._snapshot()
    twin = VrlsLearner(LABELS, len(xs[0]), seed=0)
    twin._restore_snapshot(snap)
    assert _scores_hex(twin, xs) == _scores_hex(lr, xs) and twin._vrls == lr._vrls
    before = _scores_hex(lr, xs)
    lr.interact(xs[60], ys[60])
    assert _scores_hex(lr, xs) != before
    lr._restore_snapshot(snap)
    assert _scores_hex(lr, xs) == before  # rollback: the pre-teach scores come back

    def block(s):
        return s["state"]["tree"]["attrs"]["_vrls"]["items"]

    plants = {
        "wrong shape": lambda b: b["mean"].pop(),
        "negative m2": lambda b: b["m2"].__setitem__(0, -1.0),
        "asymmetric P": lambda b: b["p"][0].__setitem__(1, b["p"][0][1] + 1e-12),
        "zero diagonal": lambda b: b["p"][2].__setitem__(2, 0.0),
        "state at zero teaches": lambda b: b["taught"].__setitem__(slice(None), [0] * len(LABELS)),
        "a float count": lambda b: b["taught"].__setitem__(0, 1.0),
    }
    fresh = VrlsLearner(LABELS, len(xs[0]), seed=0)
    kept = json.dumps(fresh._snapshot())
    for name, plant in plants.items():
        bad = copy.deepcopy(snap)
        plant(block(bad))
        with pytest.raises(ValueError, match="VRLS_STATE"):
            fresh._restore_snapshot(bad)
        assert json.dumps(fresh._snapshot()) == kept, name  # refused whole: nothing changed
    no_block = copy.deepcopy(snap)
    del no_block["state"]["tree"]["attrs"]["_vrls"]
    with pytest.raises(ValueError, match="VRLS_STATE"):
        fresh._restore_snapshot(no_block)


def test_7_the_rows_copied_whole_are_what_the_incumbents_codec_writes_and_refuses():
    from snn_data_lake.readout.interaction_learning import _encode_state

    xs, ys = _stream()
    lr = _taught(xs[:60], ys[:60])
    saved = lr.state_dict()
    assert json.dumps(saved) == json.dumps({"schema": "r2.v1", "tree": _encode_state(lr)})
    kept = json.dumps(saved)
    fresh = VrlsLearner(LABELS, len(xs[0]), seed=0)
    fresh.load_state_dict(saved)
    assert json.dumps(fresh.state_dict()) == kept
    fresh.interact(xs[60], ys[60])
    fresh._vrls["p"][0][0] = fresh._vrls["taught"][0] = 7  # neither holds a row of the other's
    assert json.dumps(saved) == kept == json.dumps(lr.state_dict())
    for bad in (float("inf"), float("nan"), np.float64(0.5)):
        sick = _taught(xs[:60], ys[:60])
        sick._vrls["w"][1][2] = bad
        with pytest.raises(ValueError, match="checkpoint"):
            sick.state_dict()
        broken = copy.deepcopy(saved)
        broken["tree"]["attrs"]["_vrls"]["items"]["w"][1][2] = bad
        with pytest.raises(ValueError, match="VRLS_STATE"):
            lr.load_state_dict(broken)
    wrapped = copy.deepcopy(saved)
    wrapped["tree"]["attrs"]["_vrls"]["__kind__"] = "tuple"
    with pytest.raises(ValueError, match="VRLS_STATE"):
        lr.load_state_dict(wrapped)
    assert json.dumps(lr.state_dict()) == kept


def test_17_the_solve_is_the_ridge_of_160_over_the_standardized_teaches():
    """W equals the closed-form ridge solve W (Z'Z + 160 I) = Y'Z over the running-z sequence; the
    same solve with ridge 1 (the start before 2026-12-26) does not."""
    xs, ys = _stream()
    lr = _taught(xs, ys)
    x = np.array(xs)
    z = np.array([(x[t] - x[: t + 1].mean(0)) / (x[: t + 1].std(0) + EPS) for t in range(len(xs))])
    y = np.eye(len(LABELS))[[LABELS.index(a) for a in ys]]
    solve = {
        lam: np.linalg.solve(z.T @ z + lam * np.eye(z.shape[1]), z.T @ y).T for lam in (160, 1)
    }
    got = np.array(lr._vrls["w"])
    assert np.allclose(got, solve[160], rtol=0, atol=1e-10)
    assert not np.allclose(got, solve[1], rtol=0, atol=1e-3)


def test_18_a_zero_lesson_block_restores_and_one_with_the_old_start_is_refused():
    fresh = VrlsLearner(LABELS, 6, seed=0)
    snap = fresh._snapshot()
    twin = VrlsLearner(LABELS, 6, seed=0)
    twin._restore_snapshot(snap)
    assert twin._vrls == fresh._vrls and twin._vrls["p"] == (np.eye(6) / 160).tolist()
    old = copy.deepcopy(snap)
    old["state"]["tree"]["attrs"]["_vrls"]["items"]["p"] = np.eye(6).tolist()
    with pytest.raises(ValueError, match="VRLS_STATE"):
        twin._restore_snapshot(old)


def test_18_a_taught_block_that_started_at_the_old_identity_is_refused(monkeypatch):
    """Reviewer D, 2026-12-26: a teach only lowers P's diagonal, so an entry above the start says
    that the block began somewhere else."""
    xs, ys = _stream(count=3)
    snap = _taught(xs, ys)._snapshot()
    twin = VrlsLearner(LABELS, len(xs[0]), seed=0)
    twin._restore_snapshot(snap)
    with monkeypatch.context() as m:
        m.setattr(online_ridge, "P0", 1.0)
        old = _taught(xs, ys)._snapshot()
    with pytest.raises(ValueError, match="VRLS_STATE"):
        twin._restore_snapshot(old)


def test_12_a_learner_with_an_event_sink_refuses_a_teach_outside_the_r2_boundary():
    lr = VrlsLearner(LABELS, 4, seed=0)
    lr.event_sink = lambda *a: None
    with pytest.raises(RuntimeError, match="common R2 boundary"):
        lr.interact([1.0, 0.0, 0.0, 0.0], "GREET")
    assert lr._vrls["taught"] == [0] * len(LABELS)


#: SpikingInteractionLearner(["A","B","C"], 48, seed=13), 3 epochs of the stream below, taken on
#: the base (PR 141 4595bccc7 + the r1 design commits, before the `_pick` seam), Python 3.15.0b4t,
#: 2026-12-21
INCUMBENT_WEIGHTS = "178b5d42b60185bf198a63e35b83eecd9c918380bee55119fa73f64645cedd26"
INCUMBENT_GIVEN = "ea18ebc8d3759e14fc8d0f7477c001457ecbae9d864c1e762f0c8220001e5627"
INCUMBENT_READS = "CACCCCBCAACCCCCCCACCCABCAACAABACBCCACCABCBCCACBACCCBCCCCCCAA"


def test_13_the_incumbent_answers_and_weights_equal_the_pins_taken_before_the_seam():
    rng = random.Random(13)
    xs = [[rng.random() for _ in range(48)] for _ in range(60)]
    ys = [rng.choice("ABC") for _ in xs]
    lr = SpikingInteractionLearner(["A", "B", "C"], 48, seed=13)
    pairs = list(zip(xs, ys, strict=True)) * 3
    given = [lr.interact(x, y, _record=False) for x, y in pairs]
    w = json.dumps([[float(v).hex() for v in n.w] for n in lr.neurons])
    assert hashlib.sha256(w.encode()).hexdigest() == INCUMBENT_WEIGHTS
    assert hashlib.sha256("".join(given).encode()).hexdigest() == INCUMBENT_GIVEN
    assert "".join(lr.respond(x) for x in xs) == INCUMBENT_READS


def _bind_vrls(brain, monkeypatch, **extra):
    real = brain.bind_part_d_reader

    def marked(factory):
        return real(
            {**factory, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D", **extra}
        )

    monkeypatch.setattr(brain, "bind_part_d_reader", marked)
    return _bind(brain)


@pytest.mark.pool
def test_8_a_marked_actor_reads_teaches_and_survives_a_real_restart(monkeypatch):
    """A bind carrying event.v3/vrls160 teaches and reads through VrlsLearner (its stamp names the
    rule) and its carrier survives a restart in a new process with the same semantic state."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        lr = actor.reader.learner
        assert type(lr) is VrlsLearner and lr.n_in == 256 and lr.t_post == 256.0
        assert actor.reader.line_stamp()["rule"] == posed_problem.READER_CODE_VRLS
        _teach(brain, actor)
        assert sum(actor.reader.learner._vrls["taught"]) == 1
        assert brain._flush_interaction_learner()
        _teach(brain, actor)
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected


@pytest.mark.pool
def test_19_a_new_bind_under_the_old_code_name_is_refused(monkeypatch):
    with _private_brain() as (brain, _):
        with pytest.raises(ValueError, match="reader_code"):
            _bind_vrls(brain, monkeypatch, reader_code="event.v3/vrls")


@pytest.mark.pool
def test_19_a_home_saved_under_the_old_code_name_is_refused_at_restart(monkeypatch):
    """The class name did not change with the start, so the bind row's code is what tells an old
    saved solve (started at P = I) from this one. The row's own check refuses the unknown code, and
    a refused row stops the home's whole learner replay, not this one actor (true of any code a
    build does not know). No live home can hold one: READER_CODE_LIVE."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    old = "event.v3/vrls"
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        with monkeypatch.context() as m:  # the old build's name, for the save only
            m.setattr(posed_problem, "READER_CODE_VRLS", old)
            m.setattr(posed_problem, "READER_CODES", (*posed_problem.READER_CODES, old))
            m.setattr(VrlsLearner, "CODE_RULE", old)
            m.setattr(
                brain,
                "bind_part_d_reader",
                lambda f: real({**f, "reader_code": old, "arm": "RSTDP_D"}),
            )
            _saved_one_actor(brain)
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
        bound = [json.loads(e["source"]) for e in rows if e["kind"] == "posed_problem"][0]
        assert bound["factory"]["reader_code"] == old
        with pytest.raises(ValueError, match="reader_code: only"):
            posed_problem.posed_source(bound)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault["phase"] == "reconcile" and "ii.xor" not in again._g9_actors
        finally:
            again.close()


def _held_reads(actor, monkeypatch):
    """Every held episode of ii.xor seed 0: (answer, the reader's scores as float hex)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    seen, drives = [], VrlsLearner._label_drives
    with monkeypatch.context() as m:
        m.setattr(
            VrlsLearner,
            "_label_drives",
            lambda self, *a, **k: (lambda d: (seen.append([v.hex() for v in d]), d)[1])(
                drives(self, *a, **k)
            ),
        )
        out = []
        for ep in PROBLEMS["ii.xor"].episodes(0, "future"):
            seen.clear()
            answer = actor.read_held([[t.text, t.role, None] for t in ep])
            out.append((json.dumps(answer, sort_keys=True, default=str), seen[-1]))
    return out


@pytest.mark.pool
def test_8_held_answers_and_scores_are_bit_equal_after_a_restart(monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D"}),
        )
        _saved_one_actor(brain)
        before = _held_reads(brain._g9_actors["ii.xor"], monkeypatch)
        assert before and all(d for _, d in before)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            actor = again._g9_actors["ii.xor"]
            assert type(actor.reader.learner) is VrlsLearner
            assert _held_reads(actor, monkeypatch) == before
        finally:
            again.close()


@pytest.mark.pool
@pytest.mark.parametrize(
    "extra, why",
    [
        ({"arm": "RSTDP_BRAIN"}, "VRLS_BIND"),
        ({"reader_teach": posed_problem.READER_TEACH_RULE}, "VRLS_BIND"),
        ({"reader_band": {"form": "ratchet_v1", "w_max": 1.0}}, "VRLS_BIND"),
        ({"answer": "out_v1"}, "answer: out_v1"),
        ({"teach_key": "cold_v1"}, "reader_code"),
        ({"composite": {"parts": ["ii.twin"], "offsets": [0]}}, "reader_code"),
    ],
)
def test_5_the_bind_refuses_every_form_off_the_design(monkeypatch, extra, why):
    with _private_brain() as (brain, _):
        with pytest.raises(Exception, match=why):
            _bind_vrls(brain, monkeypatch, **extra)
        assert "ii.xor" not in brain._g9_actors


@pytest.mark.pool
def test_5_a_return_row_with_a_delay_is_refused(monkeypatch):
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader

        def delayed(factory):
            rows = [{**r, "delay": 2} for r in factory["attachments"]]
            return real({**factory, "attachments": rows})

        monkeypatch.setattr(brain, "bind_part_d_reader", delayed)
        with pytest.raises(Exception, match="reader_code"):
            _bind_vrls(brain, monkeypatch)


@pytest.mark.pool
def test_5_the_actor_refuses_a_partial_mask_and_gate_10_keys(monkeypatch):
    """A partial neuron mask is refused before the writer appends (VRLS_MASK); posed_keys refuses
    the class (GATE10_REFUSED)."""
    from test_g9_posed_actor import _episode

    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        event = actor.last_event_id
        mask = [True] * (len(LABELS) - 1) + [False]
        with pytest.raises(Exception, match="VRLS_MASK"):
            brain.learn_part_d_episode(
                "ii.xor",
                _episode(),
                neuron_mask=mask,
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
        assert brain._r2_fault is None and actor.last_event_id == event
        with pytest.raises(posed_problem.PosedRefused, match="GATE10_REFUSED"):
            actor.posed_keys([[[t.text, t.role, None] for t in _episode()]])


@pytest.mark.pool
def test_5_a_refused_percept_is_refused_before_the_append(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        event = actor.last_event_id
        real = actor.reader.learner.encode

        def nan(stimulus):
            return real([float("nan")] + list(stimulus)[1:])

        with monkeypatch.context() as m:
            m.setattr(actor.reader.learner, "encode", nan)
            with pytest.raises(Exception, match="READER_CODE_PERCEPT"):
                _teach(brain, actor)
        assert brain._r2_fault is None and actor.last_event_id == event


@pytest.mark.pool
def test_5_after_a_join_an_open_reader_is_refused_by_name_and_a_solved_one_reads_its_lines(
    monkeypatch,
):
    """Reviewer D low 1, measured: a pool grown by a join never reaches VRLS_WIDTH on the posed
    path. `lines` refuses an open reader by name (G9_POOL_WIDTH_CHANGED, nothing applied) and
    cuts a solved reader's read to the 256 lines it was solved at (the incumbent's R1 red is in
    test_r1_solved_line_set.py)."""
    from test_r1_solved_line_set import _join_one, _read, _reset, _solve

    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        _teach(brain, actor)
        _join_one(brain)
        _reset(brain)
        before = (brain._r2_seq, json.dumps(actor.reader.learner._vrls))
        for op in (_teach, _read):
            with pytest.raises(posed_problem.PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
                op(brain, actor)
        assert (brain._r2_seq, json.dumps(actor.reader.learner._vrls)) == before
        assert brain._r2_fault is None

    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        _teach(brain, actor)
        _solve(brain)
        _join_one(brain)
        _reset(brain)
        assert brain.reservoir.n == 257
        widths, encode = [], VrlsLearner.encode
        monkeypatch.setattr(
            VrlsLearner, "encode", lambda self, s: widths.append(len(s)) or encode(self, s)
        )
        assert _read(brain, actor) in actor.reader.labels
        assert widths and set(widths) == {256}


@pytest.mark.pool
def test_6_the_live_home_refuses_the_marker_on_all_three_routes(monkeypatch):
    """READER_CODE_LIVE: a bind at apply, the replay of a journaled bind row, a carrier at boot."""
    from snn_data_lake.engine.brain import Brain, make_brain
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate.binlog import unpack_episode

    with _private_brain() as (brain, _):
        with monkeypatch.context() as m:
            m.setattr(type(brain), "_g9_on_live_home", lambda self: True)
            with pytest.raises(Exception, match=r"READER_CODE_LIVE.*event\.v3/vrls160"):
                _bind_vrls(brain, monkeypatch)
    with _private_brain() as (brain, _):
        _bind_vrls(brain, monkeypatch)
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
        event = [e for e in rows if e["kind"] == "posed_problem"][-1]
        assert json.loads(event["source"])["factory"]["reader_code"] == "event.v3/vrls160"
        with monkeypatch.context() as m:
            m.setattr(type(brain), "_g9_on_live_home", lambda self: True)
            actors = {}
            with pytest.raises(posed_problem.PosedRefused, match="READER_CODE_LIVE"):
                brain._g9_replay_event(brain.brain._ixn, actors, event, False)
            assert actors == {}
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D"}),
        )
        _saved_one_actor(brain)
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        again = make_brain(seed=0, persist=True)
        try:
            assert "ii.xor" not in again._g9_actors
            entry = again._g9_refused["ii.xor"]
            assert entry["reason"].startswith("READER_CODE_LIVE") and entry["carrier"]
        finally:
            again.close()


@pytest.mark.pool
def test_9_the_behaviour_digest_binds_the_rule_and_the_saved_statistics(monkeypatch):
    """A planted forgetting factor 1 + 1e-12 restores as G9_BEHAVIOUR_CHANGED; a 1e-12 change in a
    saved statistic moves the digest."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D"}),
        )
        _saved_one_actor(brain)
        reader = brain._g9_actors["ii.xor"].reader
        digest = posed_problem.behaviour_digest(reader)
        assert posed_problem.behaviour_digest(reader) == digest
        mean = reader.learner._vrls["mean"]
        mean[0] = mean[0] * (1.0 + 1e-12) if mean[0] else 1e-12
        assert posed_problem.behaviour_digest(reader) != digest
        teach = VrlsLearner.interact

        def forgetting(self, *a, **k):
            teach(self, *a, **k)
            self._vrls["p"] = [[v / (1.0 + 1e-12) for v in row] for row in self._vrls["p"]]

        monkeypatch.setattr(VrlsLearner, "interact", forgetting)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def _all_nine(self, drives):
    """Plant: the incumbent's argmax over all nine labels (design r1, lens C H1)."""
    return max(range(len(drives)), key=lambda k: drives[k])


def _lowest_taught(self, drives):
    """Plant: the lowest score among the taught labels."""
    taught = [k for k, c in enumerate(self._vrls["taught"]) if c]
    return min(taught, key=lambda k: drives[k]) if taught else 0


@pytest.mark.pool
@pytest.mark.parametrize("plant", [_all_nine, _lowest_taught])
def test_9_an_edited_answer_rule_restores_as_behaviour_changed(monkeypatch, plant):
    """Lens D D1: the digest reads the answer rule, so a carrier saved under it is refused when
    `_pick` changes, with the source receipt equal."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(
            brain,
            "bind_part_d_reader",
            lambda f: real({**f, "reader_code": posed_problem.READER_CODE_VRLS, "arm": "RSTDP_D"}),
        )
        _saved_one_actor(brain)
        monkeypatch.setattr(VrlsLearner, "_pick", plant)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and sorted(again._g9_refused) == ["ii.xor"]
            assert "G9_BEHAVIOUR_CHANGED" in again._g9_refused["ii.xor"]["reason"]
        finally:
            again.close()


def test_9_the_source_receipt_names_the_reader_module():
    """Lens D D2: an edit of online_ridge.py crosses every saved posed carrier's receipt."""
    assert "snn_data_lake.readout.online_ridge" in posed_problem._source_receipt()


@pytest.mark.pool
def test_10_the_percept_is_the_forks_membrane_v_after_the_last_turn(monkeypatch):
    """G5 need 1: a posed teach's percept is the fork's float v after the last turn's read, not the
    spike features that read returned (a plant reading spikes fails this red)."""
    from snn_data_lake.readout import part_d as cells

    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        spikes, seen = [], []
        features = cells.pool_features
        monkeypatch.setattr(
            cells,
            "pool_features",
            lambda *a, **k: (lambda f: (spikes.append(f.tolist()), f)[1])(features(*a, **k)),
        )
        teach = VrlsLearner.interact

        def spy(self, stimulus, *a, **k):
            seen.append((list(stimulus), actor.reader.drive._pool.v.tolist()))
            return teach(self, stimulus, *a, **k)

        monkeypatch.setattr(VrlsLearner, "interact", spy)
        _teach(brain, actor)
        assert len(seen) == 1
        percept, v = seen[0]
        assert percept == v[:256] and len(percept) == 256
        assert percept != spikes[-1][:256]  # the spike plant reads another vector


@pytest.mark.pool
def test_11_r_plain_inert_label_teaches_move_no_return_weight(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, actor = _bind_vrls(brain, monkeypatch)
        before = list(actor.port.weights)
        for _ in range(6):
            _teach(brain, actor)
        assert sum(actor.reader.learner._vrls["taught"]) == 6
        assert list(actor.port.weights) == before


#: the reader's own three files may name the vrls code (definition, dispatch, digest, emission and
#: the widen refusal); a bind is a caller in any file
_VRLS_FILES = {
    "readout/online_ridge.py",
    "readout/posed_problem.py",
    "readout/interaction_learning.py",
    "readout/posed_path.py",
}
_VRLS_NAMES = {"READER_CODE_VRLS", "VrlsLearner", "online_ridge"}
_VRLS_MODULES = {f.split("/")[-1].removesuffix(".py") for f in _VRLS_FILES}
_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
_PASS = {"list", "tuple", "set", "frozenset", "sorted", "reversed", "iter", "next", "min", "max"}
_VIEWS = {"items", "keys", "values", "copy"}
#: every node of the reader's own three files that names the code, counted per enclosing def or
#: class ("" = module level; lens C low, dated 2026-12-22): a new one, an alias's source or a helper
#: that takes the code by position included, turns red 16 until it is re-pinned here by a dated line
_VRLS_PIN = {
    "readout/interaction_learning.py": {"widen_lines": 1},
    "readout/online_ridge.py": {"": 1, "main": 1},
    # 2026-12-28, G9's path arms (PR 246): refuses the code for a changed reservoir path, no bind
    "readout/posed_path.py": {"check_path": 1},
    "readout/posed_problem.py": {
        "": 3,
        # 2026-12-28, G5 correction rule: two reads of the bound code, no bind (names as of PR 257)
        "PosedActor._correct_texts.lesson": 1,
        "PosedActor._correctable": 1,
        "PosedActor._effect_read_teach": 1,
        "PosedActor._turn_features": 1,
        "PosedActor.validate_effect": 1,
        "_reader_learner": 3,
        "behaviour_digest": 1,
        "posed_source": 1,
        "reader_d1": 1,
    },
}


def _names(node):
    """Whether one node names the vrls code: the literal, the constant, the reader's class or
    module, or an import of one."""
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        parts = {q for a in node.names for q in a.name.split(".")}
        return bool(_VRLS_NAMES & (parts | set((getattr(node, "module", "") or "").split("."))))
    return (
        (isinstance(node, ast.Constant) and node.value == posed_problem.READER_CODE_VRLS)
        or (isinstance(node, ast.Name) and node.id in _VRLS_NAMES)
        or (isinstance(node, ast.Attribute) and node.attr in _VRLS_NAMES)
    )


def _hits(tree, aliases, exported):
    """Whether a subtree names the code, one of its module's aliases of it, or (as an attribute) a
    module-level alias of the reader's own three files."""
    return any(
        _names(n)
        or (isinstance(n, ast.Name) and n.id in aliases)
        or (isinstance(n, ast.Attribute) and n.attr in aliases | exported)
        for n in ast.walk(tree)
    )


def _carries(node, aliases, exported):
    """Whether an expression's value can be the code itself or a container that holds it: a naming
    of it or of an alias, a literal holding one, a branch, a subscript, a comprehension, or a
    pass-through builtin or dict view of one. A comparison, arithmetic or any other call yields
    something else, so a flag such as `vrls = code == READER_CODE_VRLS` is no alias."""
    if (
        _names(node)
        or (isinstance(node, ast.Name) and node.id in aliases)
        or (isinstance(node, ast.Attribute) and node.attr in aliases | exported)
    ):
        return True
    parts = []
    if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
        parts = node.elts
    elif isinstance(node, ast.Dict):
        parts = [k for k in node.keys if k is not None] + node.values
    elif isinstance(node, ast.IfExp):
        parts = [node.body, node.orelse]
    elif isinstance(node, ast.BoolOp):
        parts = node.values
    elif isinstance(node, (ast.Subscript, ast.Starred, ast.NamedExpr)):
        parts = [node.value]
    elif isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)):
        parts = [node.elt]
    elif isinstance(node, ast.DictComp):
        parts = [node.key, node.value]
    elif isinstance(node, ast.Call) and getattr(node.func, "id", None) in _PASS:
        parts = node.args
    elif isinstance(node, ast.Call) and getattr(node.func, "attr", None) in _VIEWS:
        parts = [node.func.value]
    return any(_carries(q, aliases, exported) for q in parts)


def _bound(target):
    """The names an assignment target binds: a name, an attribute, a subscript's base, and each of
    these inside a tuple, a list or a star."""
    if isinstance(target, ast.Name):
        return {target.id}
    if isinstance(target, ast.Attribute):
        return {target.attr}
    if isinstance(target, (ast.Subscript, ast.Starred)):
        return _bound(target.value)
    if isinstance(target, (ast.Tuple, ast.List)):
        return set().union(*map(_bound, target.elts))
    return set()


def _aliases(tree, exported=frozenset()):
    """Every name a module binds to a value that can carry the code (`_carries`), to a fixed point
    (lens C low, dated 2026-12-22): assignment, walrus and loop targets, and the binding name of an
    import of the code, of the reader's module, or of a module-level alias of the reader's own
    three files (`exported`). An over-reach (a table holding the code, a class picked from one)
    only widens what the bind check sees."""
    out = set()
    while True:
        new = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.NamedExpr)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                if node.value is not None and _carries(node.value, out, exported):
                    new |= set().union(*map(_bound, targets))
            elif isinstance(node, (ast.For, ast.AsyncFor, ast.comprehension)):
                if _carries(node.iter, out, exported):
                    new |= _bound(node.target)
            elif isinstance(node, ast.ImportFrom):
                mod = (node.module or "").split(".")[-1]
                new |= {
                    a.asname or a.name
                    for a in node.names
                    if mod == "online_ridge"
                    or a.name in _VRLS_NAMES
                    or (mod in _VRLS_MODULES and a.name in exported)
                }
            elif isinstance(node, ast.Import):
                new |= {
                    a.asname
                    for a in node.names
                    if a.asname and _VRLS_NAMES & set(a.name.split("."))
                }
        if new <= out:
            return out
        out |= new


def _exported():
    """The module-level aliases of the reader's own three files (a table that holds the code, the
    reader module's CODE_RULE): an import of one, or an attribute of that name, carries the code."""
    root = Path(posed_problem.__file__).resolve().parents[1]
    tops = [
        ast.Module(
            [
                s
                for s in ast.parse((root / f).read_text(encoding="utf-8")).body
                if not isinstance(s, _DEFS)
            ],
            [],
        )
        for f in sorted(_VRLS_FILES)
    ]
    return frozenset().union(*map(_aliases, tops))


def _vrls_sites(tree, exported=frozenset()):
    """(line, kind) for every place a module names the vrls code ("name": the literal, the
    constant, the reader's class or module, or an import of one) and every reader_code bind whose
    value names it or an alias of it ("bind": a `reader_code=` keyword or default, a "reader_code"
    dict key, a `x["reader_code"] = v` store, or a call taking "reader_code" as an argument such as
    setdefault; `get`/`pop` reads are not binds)."""
    aliases = _aliases(tree, exported)
    key = "reader_code"
    for node in ast.walk(tree):
        if _names(node):
            yield node.lineno, "name"
        values = []
        if isinstance(node, ast.keyword) and node.arg == key:
            values = [node.value]
        elif isinstance(node, ast.arguments):
            pos = node.posonlyargs + node.args
            pairs = zip(pos[len(pos) - len(node.defaults) :], node.defaults, strict=True)
            values = [d for a, d in pairs if a.arg == key]
            values += [
                d for a, d in zip(node.kwonlyargs, node.kw_defaults, strict=True) if a.arg == key
            ]
        elif isinstance(node, ast.Dict):
            values = [
                v
                for k, v in zip(node.keys, node.values, strict=True)
                if isinstance(k, ast.Constant) and k.value == key
            ]
        elif isinstance(node, ast.Assign):
            values = [
                node.value
                for t in node.targets
                if isinstance(t, ast.Subscript)
                and isinstance(t.slice, ast.Constant)
                and t.slice.value == key
            ]
        elif isinstance(node, ast.Call) and len(node.args) > 1:
            fn = getattr(node.func, "attr", getattr(node.func, "id", ""))
            first = node.args[0]
            if isinstance(first, ast.Constant) and first.value == key and fn not in ("get", "pop"):
                values = [node.args[1]]
        for v in values:
            if v is not None and _hits(v, aliases, exported):
                yield v.lineno, "bind"


def _vrls_census(tree):
    """{enclosing def or class ("" = module level): how many nodes in it name the code}."""
    out = {}

    def visit(node, qual):
        for child in ast.iter_child_nodes(node):
            q = f"{qual}.{child.name}".lstrip(".") if isinstance(child, _DEFS) else qual
            if _names(child):
                out[q] = out.get(q, 0) + 1
            visit(child, q)

    visit(tree, "")
    return out


def test_16_only_the_pinned_src_caller_binds_the_vrls_code():
    """Reviewer D item 1 (P3, PR 150's form): but for the first src caller, pinned at the end, no
    module under src/ binds reader_code event.v3/vrls160, by name or through an alias (lens C low,
    2026-12-22: an assignment, loop or import chain, or a module-level alias of the reader's own
    three files such as READER_CODES); no module outside those three files names the code at all;
    and inside them every naming is pinned per def, so a new one turns this red too.
    Not seen: a code built from strings or read from data, and getattr by a string."""
    root = Path(posed_problem.__file__).resolve().parents[1]
    exported = _exported()
    found, census = [], {}
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for line, kind in _vrls_sites(tree, exported):
            if kind == "bind" or rel not in _VRLS_FILES:
                found.append(f"{rel}:{line} {kind}")
        if rel in _VRLS_FILES:
            census[rel] = _vrls_census(tree)
    # 2026-12-28, the first caller: G5's D2 instrument names the code once and binds it on scratch
    # brains only.
    # 2026-12-29: ticks4 is gone, so vrls160 is also that instrument's default: one name, one bind
    # (compose_dev), still on scratch brains only. A third place turns this red.
    sites = [f.split(":")[0] + " " + f.split()[-1] for f in found]
    d2 = "instruments/g5_part_d2.py"
    assert sorted(sites) == [f"{d2} bind", f"{d2} name"], found
    assert census == _VRLS_PIN


@pytest.mark.parametrize(
    "src,kind",
    [
        ("bind({'reader_code': 'event.v3/vrls160'})", "bind"),
        ("def f(pp):\n    return dict(reader_code=pp.READER_CODE_VRLS)", "bind"),
        ("def f(fac):\n    fac['reader_code'] = READER_CODE_VRLS", "bind"),
        ("def f(fac):\n    fac.setdefault('reader_code', VrlsLearner.CODE_RULE)", "bind"),
        ("def f(*, reader_code=online_ridge.CODE_RULE):\n    return reader_code", "bind"),
        ("g = lambda: make(**{'reader_code': 'event.v3/vrls160'})", "bind"),
        ("_V = READER_CODE_VRLS\ndef f(fac):\n    fac['reader_code'] = _V", "bind"),
        ("A = 'event.v3/vrls160'\nB = A\nbind(reader_code=B)", "bind"),
        (
            "def f(self, fac):\n    self._c = pp.READER_CODE_VRLS\n"
            "    fac['reader_code'] = self._c",
            "bind",
        ),
        ("if (c := pp.READER_CODE_VRLS):\n    bind(reader_code=c)", "bind"),
        (
            "from snn_data_lake.readout.online_ridge import CODE_RULE\nbind(reader_code=CODE_RULE)",
            "bind",
        ),
        (
            "from snn_data_lake.readout import online_ridge as orr\n"
            "bind(reader_code=orr.CODE_RULE)",
            "bind",
        ),
        ("for code in pp.READER_CODES:\n    bind(reader_code=code)", "bind"),
        (
            "from snn_data_lake.readout.posed_problem import READER_CODES\n"
            "codes = [c for c in READER_CODES]\nbind(reader_code=codes[-1])",
            "bind",
        ),
        ("CODE = 'event.v3/vrls160'", "name"),
        ("from snn_data_lake.readout.posed_problem import READER_CODE_VRLS as CODE", "name"),
        ("from snn_data_lake.readout.online_ridge import CODE_RULE", "name"),
        ("import snn_data_lake.readout.online_ridge", "name"),
    ],
)
def test_16_the_dormancy_red_sees_each_form(src, kind):
    assert kind in {k for _line, k in _vrls_sites(ast.parse(src), _exported())}, src


@pytest.mark.parametrize(
    "src",
    [
        "def f(fac, reader_code=None):\n    fac['reader_code'] = reader_code",
        "bind({'reader_code': READER_CODE_EVENT})",
        "def f(fac):\n    return fac.get('reader_code') == 'event.v1/raw'",
        "MSG = 'READER_CODE_LIVE: reader_code (event.v3/vrls160) has no live caller'",
        "for code in (READER_CODE_EVENT, None):\n    bind(reader_code=code)",
        "from snn_data_lake.readout.event_code import CODE_RULE\nbind(reader_code=CODE_RULE)",
    ],
)
def test_16_the_dormancy_red_passes_another_code_and_a_forwarded_parameter(src):
    assert list(_vrls_sites(ast.parse(src), _exported())) == [], src


def test_16_the_pin_sees_a_helper_that_takes_the_code_by_position():
    """Lens C low: inside the reader's own files a helper may take the code by position and bind
    its own parameter, which no bind check sees; planted, it moves the pinned count."""
    src = Path(posed_problem.__file__).read_text(encoding="utf-8")
    pin = _VRLS_PIN["readout/posed_problem.py"]
    assert _vrls_census(ast.parse(src)) == pin
    plant = "\n\ndef _plant(fac):\n    _forward(fac, READER_CODE_VRLS)\n"
    assert _vrls_census(ast.parse(src + plant)) == {**pin, "_plant": 1}
