"""G3 growth fix (2026-12-23; the confirmation plan's section 10, reviewers A and B): the
equal-strength feed law join_law_ordinal.v3, the learned column source, the reader restart and the
four-refit check, each behind a pose setting that is off by default, and the test problems of the
growth confirmation.

Intents committed before the build (bc3fe56d2). Exposed fixture seed 9900 and throwaway homes only;
nothing here is measured. `attempt` is stubbed or cut to one epoch where teaching is not needed."""

import copy
import gc
import hashlib
import inspect

import pytest
from test_one_grower_t6b import _admission

from snn_data_lake.growth import feed_law as fl
from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
V1, V3 = "join_law_ordinal.v1", "join_law_ordinal.v3"
FIX = {"source": "column.v1", "restart": "start_weights.v1", "check": "four_refits.v1"}


def _brain(port=False):
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=SEED, persist=True, multi_problem_port=port)


@pytest.fixture(autouse=True)
def release_brain_cycles():
    """Closed brains stay in memory until their loops are cleared: they piled up in every worker."""
    yield
    gc.collect()


@pytest.fixture
def brain():
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = _brain()
        try:
            yield b
        finally:
            if not getattr(b, "_r2_draft_closed", False):
                b.close()


def _pose(brain, pid="c1d", law=V3, fix=None, t_post_g=13.0, epochs=1, **loop):
    """The growth test's pose on fixture seed 9900: event reader, margin rule, 135 ordinals."""
    problem, labels = tp.PROBLEMS[pid], list(brain.brain._ixn.responses)
    code = "event.v1/raw"
    factory = {
        "problem_id": pid,
        "labels": labels,
        "seed": SEED,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": t_post_g,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
        "reader_code": code,
        "reader_teach": pp.READER_TEACH_RULE,
        "m_r": pp.reader_d1(pp._reader_learner(labels, SEED, code)),
        "teach_cap": pp.teach_cap_for(pid, SEED),
        "reader_band": {
            "form": pp.READER_BAND_FORM,
            "w_max": pp.canonical_out_w_max(len(labels), SEED),
        },
    }
    back = [{"source": x, "sign": 1, "weight": 0.2, "delay": 0} for x in labels]
    projections = {str(i): {"feed": [0.0] * 256, "return": back} for i in range(135)}
    kw = {}
    if law is not None:
        named = {} if law == V1 else {"name": law}
        projections, kw["feed_law"] = fr.apply_feed_law(
            brain.reservoir, SEED, pid, 9, projections, **named
        )
    if fix is not None:
        kw["growth_fix"] = fix
    return problem, dict(
        factory=factory,
        teach_schedule=tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, 16 * epochs)
        ),
        projections=projections,
        unit_arm="BATCH9",
        k=8,
        diagnosis=False,
        epochs=epochs,
        admission=_admission(SEED),
        **kw,
        **loop,
    )


def _grown(brain, pid="c1d", batches=1, **kw):
    """`pid` posed and `batches` batches admitted, with no attempt. Returns its loop and actor."""
    problem, kw = _pose(brain, pid, **kw)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop._ran = True
    loop.ledger.open_problem(pid, loop.n_codes)
    for _ in range(batches):
        assert loop._grow()
    return loop, brain._g9_actors[pid]


def _weights(actor):
    return [list(n.w) for n in actor.reader.learner.neurons]


def _drive(actor, text):
    """The feed drive the posed read hands the pool on `text`, taken at the read's own call."""
    from snn_data_lake.readout import part_d as cells

    got, real = [], cells.pool_features

    def spy(pool, t, *, feed):
        got.append(list(feed))
        return real(pool, t, feed=feed)

    cells.pool_features = spy
    try:
        pool = copy.deepcopy(actor.reader.drive._pool)
        pool.reset_carriers()
        pool.count = 0
        actor._turn_features(pool, [(text, "probe", None)], actor.reader.learner.tau, {})
    finally:
        cells.pool_features = real
    return got[-1]


# ---- the feed law (L1-L7 of its design) ----------------------------------------------------------


def test_l1_v3_is_v1_times_the_pools_gain_entry_by_entry(brain):
    pool = brain.reservoir
    assert fl.ordinal_gain(pool) == 2 * pool.THR / pool.config["w"] == 8.0
    for o in (0, 8, 40):
        v1 = fl.ordinal_law_column(pool, SEED, "c1d", o, 9)
        assert fl.ordinal_law_column(pool, SEED, "c1d", o, 9, V3) == [8.0 * w for w in v1]


@pytest.mark.parametrize(
    "how", ["gain", "pulse", "no_pulse", "v3_table_v1_block", "v1_table_v3_block", "v2"]
)
def test_l1_a_wrong_gain_pulse_or_mixed_table_is_refused_at_bind(brain, how):
    problem, kw = _pose(brain, law=V1 if how == "v1_table_v3_block" else V3)
    _, other = _pose(brain, law=V3 if how == "v1_table_v3_block" else V1)
    if how == "gain":
        kw["feed_law"]["gain"] = 4.0
    elif how == "pulse":
        kw["feed_law"]["pulse"] = "fading"
    elif how == "no_pulse":
        del kw["feed_law"]["pulse"]
    elif how == "v2":
        kw["feed_law"]["name"] = "join_law_ordinal.v2"
    else:
        kw["feed_law"] = other["feed_law"]
    with pytest.raises(pp.PosedRefused, match="FEED_LAW_"):
        brain.grower.pose_taught(brain, problem, **kw)
    assert "c1d" not in brain._g9_actors


def _two_units(actor, flat):
    """Two constructed units on `actor`, feeding lines 0 and 1; `flat` = ids under v3's pulse."""
    zero = (0.0,) * len(actor.reader.labels)
    actor.units = tuple(GrownUnit(i, (1.0,) * 52, 0.5, 12, 1, zero) for i in (0, 1))
    actor.feed = [[1.0, 0.0], [0.0, 1.0]] + [[0.0, 0.0] for _ in range(254)]
    actor.population.equal_pulse = frozenset(flat)


@pytest.mark.parametrize("flat", [(1,), (0, 1)])
def test_l2_l7_each_unit_delivers_by_its_own_law(brain, monkeypatch, flat):
    """A v3 unit delivers 1 whatever its step; a v1 unit beside it in the same pool still fades."""
    from snn_data_lake.growth import grown_code as gcode

    _, actor = _grown(brain, batches=0, law=None)
    _two_units(actor, flat)
    steps = {0: 1, 1: 12}
    monkeypatch.setattr(
        gcode, "kept_latencies", lambda units, *a, **k: [steps[u.unit_id] for u in units]
    )
    drive = _drive(actor, "awl bee cab dip")
    fades = [gcode._psp(13.0 - steps[u], actor.reader.learner.tau) for u in (0, 1)]
    assert fades[0] != fades[1]
    assert drive[:2] == [1.0 if u in flat else fades[u] for u in (0, 1)]
    steps[1] = None  # did not fire: delivers nothing under either law
    assert _drive(actor, "awl bee cab dip")[1] == 0.0


def test_l3_a_v1_actor_carries_no_new_field(brain):
    loop, actor = _grown(brain, law=V1)
    assert not actor.population.equal_pulse
    assert "equal_pulse" not in actor.population.state()
    assert all("feed_law" not in r for r in loop.ledger.units())
    assert set(actor.factory["engine_binding"]) == {"schedule", "projections", "feed_law"}
    assert set(actor.factory["engine_binding"]["feed_law"]) == fl._FEED_LAW_KEYS


def test_the_bound_lesson_plan_is_carried_by_reference_and_everything_else_is_copied(brain):
    """Every taught text copies each actor's state several times. The schedule and projections are
    fixed at the bind, so a copy carries the same lists; any other edit stays in the copy."""
    _, actor = _grown(brain)
    bound = actor.factory["engine_binding"]
    for state in (actor.state_dict(), actor.snapshot()):
        assert state["factory"] == actor.factory and state["factory"] is not actor.factory
        copied = state["factory"]["engine_binding"]
        assert copied is not bound
        assert copied["schedule"] is bound["schedule"]
        assert copied["projections"] is bound["projections"]
        copied["feed_law"]["added"] = 1
        copied["schedule"] = []
        assert "added" not in bound["feed_law"] and bound["schedule"]


def test_a_lesson_never_writes_out_the_bound_lesson_plan_again(brain, monkeypatch):
    """The copy that a live lesson, or a trial's commit, takes for its rollback holds each posed
    carrier by reference: a carrier is a saved state already. At 1,600 epochs the lesson plan alone
    took nine tenths of a lesson (G10's thread, 2026-12-25)."""
    from snn_data_lake.engine import learner_records as records
    from snn_data_lake.readout import interaction_learning as il

    _, actor = _grown(brain)
    plan = actor.factory["engine_binding"]["schedule"]
    written, real, carriers = [], il._encode_state, records.encode_carriers
    monkeypatch.setattr(
        il, "_encode_state", lambda obj: (written.append(obj == plan), real(obj))[1]
    )
    monkeypatch.setattr(
        records, "encode_carriers", lambda c: (written.append("c1d" in c), carriers(c))[1]
    )
    _teach(brain, n=1)
    learner = brain._g9_actors["c1d"].reader.learner
    (episode, *_), *_ = tp.PROBLEMS["c1d"].teach_epochs(SEED, 1)
    brain._g9_trial_open("c1d")
    brain._g9_trial_apply(
        {
            "op": "teach",
            "problem_id": "c1d",
            "turns": [list(turn) for turn in episode],
            "shifted_label": None,
            "neuron_mask": [True] * len(learner.neurons),
            "return_mask": [True] * len(actor.port.rows),
            "return_neutered": False,
        }
    )
    body = {"problem_id": "c1d", "unit_ids": [], "epochs": 1, "solved": False, "report": {}}
    brain._g9_trial_commit({**body, "held_gained": {}, "held_gained_then_lost": {}})
    assert brain._g9_actors["c1d"].teaches == 2
    assert written and not any(written)
    records.chat_snapshot(brain.brain._ixn)  # a checkpoint still writes it
    assert sum(written) == 1


def test_l3_a_v3_unit_is_stamped_at_birth_and_survives_a_restart():
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = _brain()
        loop, actor = _grown(b, batches=2)
        ids = {u.unit_id for u in actor.units}
        assert len(ids) == 18 and actor.population.equal_pulse == ids
        assert all(r["feed_law"] == V3 for r in loop.ledger.units())
        text = tp.combo_text("c1d", (0, 0, 0, 0))
        before = _drive(actor, text)
        b.close()
        b = _brain()
        try:
            again = b._g9_actors["c1d"]
            assert again.population.equal_pulse == ids and _drive(again, text) == before
        finally:
            b.close()


def test_l3_a_birth_row_and_law_block_that_disagree_are_refused(brain):
    """The gain without the pulse would be the withdrawn v2: an actor refuses it by name."""
    loop, actor = _grown(brain)
    born = {u: dict(r) for u, r in brain._g9_birth_records().items()}
    for r in born.values():
        del r["feed_law"]
    factory = copy.deepcopy(actor.factory)
    for r in factory["birth_rows"]:
        del r["feed_law"]
    with pytest.raises(pp.PosedRefused, match="FEED_LAW_PULSE"):
        pp.PosedActor(factory, born, brain._reservoir_of)


#: sha256 of grown_code.segment_psp's source on batch 4 (the capacity record holds it too)
SEGMENT_PSP = "fe4f530d5b6f38956442e8ec769178d35cf3db01cf6c6b2f0da19815fed1d0c0"


def test_l4_the_fading_pulse_and_the_capacity_record_are_untouched(brain, monkeypatch):
    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.instruments import capacity_family as cf

    assert hashlib.sha256(inspect.getsource(segment_psp).encode()).hexdigest() == SEGMENT_PSP
    assert cf.pin_faults() == []
    _, actor = _grown(brain)
    seen, real = [], pp.PosedActor._turn_features

    def spy(self, *a, **k):
        seen.append(self)
        return real(self, *a, **k)

    monkeypatch.setattr(pp.PosedActor, "_turn_features", spy)
    actor.read_held(
        [[tp.combo_text("c1d", (0, 0, 0, 0)), "probe", None]]
    )  # what the door judges by
    assert seen and all(a is actor for a in seen)


def test_l5_a_read_time_inside_a_units_window_is_refused(brain):
    with pytest.raises(pp.PosedRefused, match="read time"):
        _grown(brain, t_post_g=2.0)


def test_l6_the_live_home_refuses_v3_and_the_fix(brain, monkeypatch):
    from snn_data_lake.engine.brain import Brain

    _, plain = _pose(brain, law=None, fix=FIX)
    _, fed = _pose(brain)
    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
    for kw, name in ((fed, "FEED_COLUMN_LIVE"), (plain, "GROWTH_FIX_LIVE")):
        with pytest.raises(pp.PosedRefused, match=name):
            gl.CanonicalGrowthAdapter.for_brain(
                brain,
                tp.PROBLEMS["c1d"],
                factory=kw["factory"],
                teach_schedule=kw["teach_schedule"],
                projections=kw["projections"],
                feed_law=kw.get("feed_law"),
                growth_fix=kw.get("growth_fix"),
                lifetime_batch=9,
            )
    monkeypatch.undo()
    _grown(brain)
    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
    with pytest.raises(RuntimeError, match="FEED_COLUMN_LIVE"):
        brain._g9_refuse_live_feed_columns()


# ---- the settings --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fix", [{}, {"source": "x"}, {"restart": True}, {"check": None}, {"other": "column.v1"}, "all"]
)
def test_an_unknown_setting_is_refused_before_anything_is_bound(brain, fix):
    problem, kw = _pose(brain, fix=fix)
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_UNKNOWN"):
        brain.grower.pose_taught(brain, problem, **kw)
    assert "c1d" not in brain._g9_actors


# ---- the column source ---------------------------------------------------------------------------


def _taught(pid="c1d"):
    """(texts, labels) of the first teach epoch."""
    (epoch,) = tp.PROBLEMS[pid].teach_epochs(SEED, 1)
    return [e[-1].text for e in epoch], [e[-1].label for e in epoch]


def _spec(u):
    return (tuple(i for i, w in enumerate(u.w_in) if w), u.threshold, u.window, u.sign)


@pytest.mark.parametrize("kind", ["column.v1", "column.random.v1", "column.shuffled.v1"])
def test_a_batch_shares_its_word_positions_and_only_its_last_unit_inhibits(kind):
    texts, labels = _taught()
    for ordinal in (0, 9, 18):
        units, evals = gl.column_batch(texts, labels, SEED, "c1d", ordinal, 9, kind, 9)
        assert len(units) == 9 and [u.sign for u in units] == [1] * 8 + [-1]
        assert {w for u in units for w in u.w_in} == {0.0, 1.0} and not any(
            any(u.out) for u in units
        )
        sizes = {sum(u.w_in) for u in units}
        assert len(sizes) == 1 and 1 <= sizes.pop() <= 4
        assert all(1 < u.window + 1 <= 5 for u in units)
        assert evals == (1 if kind == "column.random.v1" else 20) * 9 * len(texts)
        again, _ = gl.column_batch(texts, labels, SEED, "c1d", ordinal, 9, kind, 9)
        assert again == units


def test_the_learned_source_reads_labels_and_the_random_one_does_not():
    texts, labels = _taught()
    other = [tp.LABELS[1 - tp.LABELS.index(x)] if i % 3 else x for i, x in enumerate(labels)]

    def batches(kind, y):
        return [
            [_spec(u) for u in gl.column_batch(texts, y, SEED, "c1d", o, 9, kind, 9)[0]]
            for o in range(0, 45, 9)
        ]

    assert batches("column.random.v1", labels) == batches("column.random.v1", other)
    assert batches("column.v1", labels) != batches("column.v1", other)
    assert batches("column.v1", labels) != batches("column.shuffled.v1", labels)


def test_the_source_reads_no_validation_or_held_out_label(brain, monkeypatch):
    """Every label outside the taught split is planted wrong; the drawn units do not change."""
    loop, actor = _grown(brain, fix={"source": "column.v1"})
    first = [_spec(u) for u in actor.units]
    taught = {t for t in _taught()[0]}
    real = tp.combo_label
    asked = []

    def planted(family, item):
        text = tp.combo_text(family, item)
        if text not in taught:
            asked.append(text)
            return "PLANTED"
        return real(family, item)

    monkeypatch.setattr(tp, "combo_label", planted)
    adapter = gl.CanonicalGrowthAdapter(tp.canonical_incumbent(SEED), tp.PROBLEMS["c1d"], seed=SEED)
    units, _ = gl.column_batch(
        adapter._texts, adapter._labels, SEED, "c1d", 0, 9, "column.v1", len(actor.reader.labels)
    )
    assert [_spec(u) for u in units] == first and not asked


# ---- the restart ---------------------------------------------------------------------------------


def _teach(brain, pid="c1d", n=6):
    (epoch,) = tp.PROBLEMS[pid].teach_epochs(SEED, 1)
    actor = brain._g9_actors[pid]
    for episode in epoch[:n]:
        brain.learn_part_d_episode(
            pid,
            episode,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
            return_neutered=False,
        )


@pytest.mark.parametrize("restart", [True, False])
def test_an_admission_restarts_an_unsolved_reader_only_under_the_setting(brain, restart):
    loop, actor = _grown(brain, batches=0, fix={"restart": FIX["restart"]} if restart else None)
    start = _weights(actor)
    _teach(brain)
    taught = _weights(actor)
    assert taught != start and actor.teaches == 6
    assert loop._grow()
    now = brain._g9_actors["c1d"]
    assert _weights(now) == (start if restart else taught)
    assert now.teaches == 6  # the record and the schedule's place stand
    fresh = pp._reader_learner(now.reader.labels, SEED, now.reader.code)
    if restart:  # the whole learner, not only its weights: no trace of the last attempt
        assert now.reader.learner._snapshot()["state"] == fresh._snapshot()["state"]


def test_a_solved_reader_is_never_restarted(brain, monkeypatch):
    loop, actor = _grown(brain, fix={"restart": FIX["restart"]})
    _teach(brain)
    taught = _weights(actor)
    actor.reader.solved = actor.reader.line_stamp()  # planted
    monkeypatch.setattr(pp, "held_silence", lambda *a, **k: ({}, {}, {}))  # else gate 10 refuses
    assert loop._grow()
    assert len(brain._g9_actors["c1d"].units) == 18
    assert _weights(brain._g9_actors["c1d"]) == taught


def test_a_restarted_reader_replays_the_same_from_the_journal():
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = _brain()
        loop, _ = _grown(b, batches=1, fix={"restart": FIX["restart"]})
        _teach(b)
        loop._grow()
        _teach(b, n=3)
        was = _weights(b._g9_actors["c1d"])
        b.close()
        b = _brain()
        try:
            assert _weights(b._g9_actors["c1d"]) == was
        finally:
            b.close()


# ---- the check -----------------------------------------------------------------------------------


def test_the_folds_deal_the_eight_taught_cells_into_four_pairs():
    import random

    folds = tp.check_folds(tp.PROBLEMS["c1d"], SEED)
    cells = sorted(tp.combo_partition("c1d", SEED)[0]["teach"])
    random.Random(f"cv:{SEED}").shuffle(cells)
    want = [
        {tp.combo_text("c1d", (p, q, *c)) for c in cells[f::4] for p, q in tp.PQ} for f in range(4)
    ]
    assert [set(f) for f in folds] == want
    assert set().union(*folds) == set(_taught()[0]) and sum(map(len, folds)) == 32


def test_the_check_writes_nothing_and_never_reads_a_held_out_item(brain, monkeypatch):
    loop, actor = _grown(brain, fix=FIX)
    _teach(brain, n=32)
    before = (
        actor.state_dict(),
        len(loop.ledger.events()),
        brain._g9_chat_digest(),
        brain.reservoir.fingerprint(),
    )
    seen, real = [], pp.PosedActor._turn_features

    def spy(self, pool, turns, *a, **k):
        seen.append((self, turns[-1][0]))
        return real(self, pool, turns, *a, **k)

    monkeypatch.setattr(pp.PosedActor, "_turn_features", spy)
    schedule = [[tuple(e) for e in ep] for ep in tp.PROBLEMS["c1d"].teach_epochs(SEED, 1)]
    right = loop.learner.four_refits(schedule)
    assert len(right) == 4 and all(0 <= r <= 8 for r in right)
    assert {t for _, t in seen} == set(_taught()[0])  # taught texts only
    assert all(a is not actor for a, _ in seen)  # scratch copies only
    assert before == (
        actor.state_dict(),
        len(loop.ledger.events()),
        brain._g9_chat_digest(),
        brain.reservoir.fingerprint(),
    )


@pytest.mark.parametrize(
    "val, refits, solved",
    [(True, [8] * 4, True), (True, [8, 8, 7, 8], False), (False, [8] * 4, False)],
)
def test_an_attempt_passes_only_when_validation_and_all_four_refits_are_right(
    brain, monkeypatch, val, refits, solved
):
    monkeypatch.setattr(tp, "solved", lambda *a: val)
    ran = []
    monkeypatch.setattr(
        gl.CanonicalGrowthAdapter, "four_refits", lambda self, s: ran.append(len(s)) or refits
    )
    problem, kw = _pose(brain, fix=FIX, attempt_first=True)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop.ledger.open_problem("c1d", loop.n_codes)
    loop._ran = True
    assert loop._attempt() is solved
    assert ran == ([1] if val else [])  # the refits run only behind a right validation set
    row = [r for r in loop.ledger.rows() if r.get("op") == "attempt"][-1]
    assert row["check"] == {"validation": val, "refits": refits if val else None}


def test_the_check_needs_a_problem_with_cells(brain):
    problem, kw = _pose(brain, "ii.xor", law=None, fix={"check": FIX["check"]})
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_CHECK"):
        brain.grower.pose_taught(brain, problem, **kw)


# ---- the loop: one attempt first, and one schedule for every arm ---------------------------------


@pytest.mark.parametrize("fed", [True, False])
def test_every_arm_attempts_sixteen_times_with_nine_units_before_each_after_the_first(
    brain, monkeypatch, fed
):
    sizes = []
    monkeypatch.setattr(
        gl.CanonicalGrowthAdapter, "attempt", lambda self, e: sizes.append(len(self.segment))
    )
    problem, kw = _pose(brain, law=V3 if fed else None, fix=FIX, attempt_first=True)
    g = brain.grower
    g.pose_taught(brain, problem, **kw)
    for budget in range(3):
        if budget:
            g.ledger.new_teaching("c1d")
        g.run("c1d")
    assert sizes == list(range(0, 136, 9))


# ---- the test problems ---------------------------------------------------------------------------

RULES = {
    "gc.m1": lambda p, q, a, b: (p & q) ^ (a & 1),
    "gc.u": lambda p, q, a, b: p ^ q ^ (b & 1),
    "gc.easy": lambda p, q, a, b: p,
    "gc.m1x6": lambda p, q, a, b: (p & q) ^ (a & 1),
}


@pytest.mark.parametrize("pid", sorted(RULES))
def test_a_test_problem_labels_by_its_rule_on_c1ds_split(pid):
    problem = tp.PROBLEMS[pid]
    parts, _ = tp.combo_partition("c1d", SEED)
    for split in ("teach", "validation", "future"):
        items = problem.items(SEED, split)
        assert items == tp.combo_items(parts[split])  # held out from every problem on these texts
        for it in items:
            text, label = problem._episode(it, problem.label(SEED, it))[0][::2]
            assert label == tp.LABELS[RULES[pid](*it)]
            words = text.split()
            assert " ".join(words[:4]) == tp.combo_text("c1d", it)
            assert len(words) == (6 if pid == "gc.m1x6" else 4)
    texts = {problem._episode(it, None)[0].text for it in tp.combo_items(tp.COMBOS)}
    assert len(texts) == 64


def test_the_six_word_family_spreads_its_two_added_words_evenly():
    """Every added word meets every value of the third and of the fourth word once, and is taught on
    every seed, so no held-out text carries an untaught word."""
    rows = [tp.combo_text("m1x6", (0, 0, a, b)).split() for a, b in tp.COMBOS]
    for i, j in ((2, 4), (2, 5), (3, 4), (3, 5), (4, 5)):
        assert len({(r[i], r[j]) for r in rows}) == 16
    for seed in range(9900, 9908):
        taught = {
            w
            for it in tp.PROBLEMS["gc.m1x6"].items(seed, "teach")
            for w in tp.combo_text("m1x6", it).split()
        }
        assert len(taught) == 20


def test_the_six_word_texts_pass_the_construction_check():
    from snn_data_lake.instruments.delayed_cue import check_b1

    f = tp.GROWTH_FAMILIES["m1x6"]
    words = [w for k in ("P", "Q", "R1", "R2", "X1", "X2") for w in f[k]]
    got = check_b1(words, [tp.combo_text("m1x6", it) for it in tp.combo_items(tp.COMBOS)])
    assert got["ok"], got


def test_the_test_problems_pose_through_their_own_closed_list(brain):
    assert gl.CANONICAL_PROBLEMS == ("ii.xor", "ii.twin", "c1d")
    assert gl.CONFIRM_PROBLEMS == ("gc.m1", "gc.u", "gc.easy", "gc.m1x6")
    for pid in gl.CONFIRM_PROBLEMS:
        with pytest.raises(ValueError, match="registered ii.xor/ii.twin/c1d problem required"):
            gl.CanonicalGrowthAdapter(tp.canonical_incumbent(SEED), tp.PROBLEMS[pid], seed=SEED)
    with pytest.raises(ValueError, match="growth confirmation problem required"):
        gl.ConfirmGrowthAdapter(tp.canonical_incumbent(SEED), tp.PROBLEMS["c1d"], seed=SEED)
    loop, actor = _grown(brain, "gc.m1", fix=FIX)
    assert type(loop.learner) is gl.ConfirmGrowthAdapter and len(actor.units) == 9


def test_the_test_problems_reader_refuses_c1ds_units():
    """On a shared population c1d's units are born scoped to c1d: they fire on the test problem's
    texts and carry v3 columns, yet give its reader no drive."""
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = _brain(port=True)
        try:
            scope = {"train": ["c1d"], "served": []}
            _grown(b, "c1d", t_post_g=15.0, fix={"source": "column.v1"}, scope=scope)
            _, actor = _grown(b, "gc.m1", batches=0, t_post_g=15.0)
            assert len(actor.units) == 9
            text = tp.combo_text("c1d", tp.PROBLEMS["c1d"].items(SEED, "teach")[0])
            assert any(_drive(b._g9_actors["c1d"], text)) and not any(_drive(actor, text))
        finally:
            b.close()


# ---- reviewer C's five cases (2026-12-23): each red under the plant it names -------------------


@pytest.mark.parametrize("port", [False, True])
def test_a_refit_with_nothing_held_out_is_the_restarted_attempt(monkeypatch, port):
    """Plant: refits that start from the learned weights."""
    from snn_data_lake.substrate import home

    fix = {"source": FIX["source"], "restart": FIX["restart"]}
    t = 15.0 if port else 13.0
    with home.throwaway_home():
        b = _brain(port=port)
        try:
            loop, _ = _grown(b, batches=0, fix=fix, t_post_g=t)
            loop.learner.attempt(1)
            assert loop._grow()
            if port:  # a second problem joins: the actor's population is now shared
                _grown(b, "gc.m1", batches=0, t_post_g=t)
            schedule = loop.learner._require_engine()[0]["schedule"]
            twins, real = [], pp.PosedActor.effect

            def spy(self, value, *, event_id):
                twins.extend([] if self in twins else [self])
                return real(self, value, event_id=event_id)

            learned = b._g9_actors["c1d"].reader.learner
            with monkeypatch.context() as m:
                m.setattr(tp, "check_folds", lambda *a: [frozenset()])
                m.setattr(pp.PosedActor, "effect", spy)
                loop.learner.four_refits(schedule[1:2])
            assert len(twins) == 1 and twins[0].reader.learner is not learned
            loop.learner.attempt(1)
            assert b._g9_actors["c1d"].shared is port
            assert _weights(b._g9_actors["c1d"]) == _weights(twins[0])
            again = []
            with monkeypatch.context() as m:  # from the start weights even after teaching
                m.setattr(tp, "check_folds", lambda *a: [frozenset()])
                twins.clear()
                m.setattr(pp.PosedActor, "effect", spy)
                loop.learner.four_refits(schedule[1:2])
                again = _weights(twins[0])
            assert again == _weights(b._g9_actors["c1d"])
        finally:
            b.close()


def test_each_refit_is_never_taught_the_texts_it_is_read_on(brain, monkeypatch):
    """Plant: the fold is taught too."""
    loop, _ = _grown(brain, fix=FIX)
    taught, read = {}, {}
    effect, held = pp.PosedActor.effect, pp.PosedActor.read_held

    def teach(self, value, *, event_id):
        taught.setdefault(id(self), (self, []))[1].append(value["turns"][-1][0])
        return effect(self, value, event_id=event_id)

    def answer(self, turns, **kw):
        read.setdefault(id(self), []).append(turns[-1][0])
        return held(self, turns, **kw)

    monkeypatch.setattr(pp.PosedActor, "effect", teach)
    monkeypatch.setattr(pp.PosedActor, "read_held", answer)
    schedule = [[tuple(e) for e in ep] for ep in tp.PROBLEMS["c1d"].teach_epochs(SEED, 1)]
    loop.learner.four_refits(schedule)
    assert len(taught) == 4 and set(taught) == set(read)
    for k in taught:
        assert len(taught[k][1]) == 24 and len(read[k]) == 8
        assert not set(taught[k][1]) & set(read[k])


def test_a_shared_admission_restarts_the_admitting_reader_only():
    """Plants: every reader restarts; no reader restarts; the new pulse is lost, or not saved."""
    from snn_data_lake.substrate import home

    fix = {"source": FIX["source"], "restart": FIX["restart"]}
    with home.throwaway_home():
        b = _brain(port=True)
        try:
            _grown(b, "c1d", t_post_g=15.0, fix=fix)
            _teach(b, "c1d")
            other = _weights(b._g9_actors["c1d"])
            loop, actor = _grown(b, "gc.m1", batches=0, t_post_g=15.0, fix=fix)
            start = _weights(actor)
            _teach(b, "gc.m1")
            assert _weights(b._g9_actors["gc.m1"]) != start
            assert loop._grow()
            assert _weights(b._g9_actors["c1d"]) == other
            assert _weights(b._g9_actors["gc.m1"]) == start
            population = b._g9_population
            ids = {u.unit_id for u in population.units}
            text = tp.combo_text("c1d", (0, 0, 0, 0))
            drives = [_drive(b._g9_actors[p], text) for p in ("c1d", "gc.m1")]
            assert population.equal_pulse == ids
            b.close()
            b = _brain(port=True)  # a shared population's pulses come back from its saved state
            assert b._g9_population.equal_pulse == ids
            assert drives == [_drive(b._g9_actors[p], text) for p in ("c1d", "gc.m1")]
        finally:
            b.close()


def test_a_presized_arm_attempts_as_often_as_a_grown_one(brain, monkeypatch):
    """Plant: the presized loop without its extra first attempt (15, not 16)."""
    sizes = []
    monkeypatch.setattr(
        gl.CanonicalGrowthAdapter, "attempt", lambda self, e: sizes.append(len(self.segment))
    )
    problem, kw = _pose(brain, fix=FIX, attempt_first=True, presize=135)
    g = brain.grower
    g.pose_taught(brain, problem, **kw)
    for budget in range(3):
        if budget:
            g.ledger.new_teaching("c1d")
        g.run("c1d")
    assert sizes == [135] * 16


def test_v3_refuses_a_pool_of_another_kind():
    """The gain is read off the plain pool's threshold: slow units and other kinds are refused."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.growth.neuron_zoo import NeuronSpec

    assert fl.ordinal_gain(make_reservoir(SEED)) == 8.0
    slow = make_reservoir(SEED, slow_units={"frac": 0.25, "decay": 0.99})
    mixed = make_reservoir(SEED, neuron_models=NeuronSpec(("lif", "alif"), "mixed_r"))
    for pool in (slow, mixed):
        with pytest.raises(ValueError, match="plain KernelLsmPool"):
            fl.ordinal_gain(pool)


def test_a_growth_fix_pose_never_boots_as_the_live_home(brain, monkeypatch):
    """With no feed at all: the setting alone closes the live boot, as it closes the bind."""
    _grown(brain, law=None, fix=FIX)
    brain._g9_refuse_live_feed_columns()
    monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
    with pytest.raises(RuntimeError, match="GROWTH_FIX_LIVE"):
        brain._g9_refuse_live_feed_columns()
