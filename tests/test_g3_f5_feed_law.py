"""G3 F5 lift (f5-feed-column-lift-DESIGN-1215.md r0, A+B BUILD WITH CONDITIONS, route (c)): a
grown unit's feed column may be non-zero on scratch, instrument and exam-copy homes, drawn by ONE
pre-data src law, join_law_ordinal.v1 (feed_readout's join law keyed by (seed, problem id, ordinal),
Dale sign by the lifetime batch), carried as a law block in the hashed binding and recomputed at
bind. The live home refuses non-zero columns at bind (FEED_COLUMN_LIVE, fail-closed) and at boot.
A non-zero table with no law block, or any entry off the law, is refused by name.
PLANTED, disclosed: taught_problems.solved -> True and BETA = 4 (`planted`), the door reds' held
items (`_live_true`). Reds. intents, committed before the build; throwaway homes; none measured."""

import contextlib
import gc
import inspect

import pytest
from test_g3_o4_scoped_train import _births, _port, _xor_solved
from test_one_grower_t6b import BRAIN_SEED
from test_posed_trial_grower import _args, planted  # noqa: F401

from snn_data_lake.readout.posed_problem import PosedRefused


def _law(brain, pid, kw):
    """kw with every projection ordinal's feed drawn by join_law_ordinal.v1 and its law block."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth.grower import unit_batch

    batch = unit_batch(kw["unit_arm"], kw["k"])
    kw["projections"], kw["feed_law"] = fr.apply_feed_law(
        brain.reservoir, kw["factory"]["seed"], pid, batch, kw["projections"]
    )
    return kw


@contextlib.contextmanager
def _plain(persist=True):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home() as d:
        brain = make_brain(seed=BRAIN_SEED, persist=persist)
        try:
            yield brain, d
        finally:
            brain.close()
            del brain
            gc.collect()


def _bind_direct(brain, pid, kw):
    """CanonicalGrowthAdapter.for_brain straight (pose_taught has its own live-home fence)."""
    from snn_data_lake.growth.grower import unit_batch
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    return CanonicalGrowthAdapter.for_brain(
        brain,
        _args(brain, pid)[0],
        factory=kw["factory"],
        teach_schedule=kw["teach_schedule"],
        projections=kw["projections"],
        feed_law=kw.get("feed_law"),
        lifetime_batch=unit_batch(kw["unit_arm"], kw["k"]),  # D2: the binder names the batch
    )


# ---- the law itself -----------------------------------------------------------------------------


def test_the_law_is_keyed_by_problem_and_ordinal_and_signed_by_the_lifetime_batch():
    from snn_data_lake.growth import feed_readout as fr

    assert fr.JOIN_LAW_ORDINAL == "join_law_ordinal.v1"
    assert fr.ordinal_unit_key("ii.xor", 3) == fr.ordinal_unit_key("ii.xor", 3)
    assert fr.ordinal_unit_key("ii.xor", 3) != fr.ordinal_unit_key("ii.twin", 3)
    assert [fr.ordinal_sign(o, 9) for o in range(18)] == ([1] * 8 + [-1]) * 2
    assert "chosen, not derived" in fr.FEED_LAW_LABEL


def test_r_f5_pool_the_law_draws_on_the_pool_the_posed_reader_reads(planted):  # noqa: F811
    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.xor")
        brain.grower.pose_taught(brain, problem, **_law(brain, "ii.xor", kw))
        fork = brain._g9_actors["ii.xor"].reader.drive._pool  # the actor's fork of THE reservoir
        assert [fork.n, fork.params_fingerprint()] == kw["feed_law"]["pool_fingerprint"]


# ---- R-F5-L1/L2/L3: the live home ----------------------------------------------------------------


def test_r_f5_l1_a_live_home_refuses_a_non_zero_table_and_binds_a_zero_one_as_today(monkeypatch):
    """Decoy live home (test_g9_live_home_boot pattern, launcher opt-in, no PYTEST env)."""
    import os

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    live = os.environ["NORD_HOME"]
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)
    monkeypatch.setattr(home, "_default_live_home", lambda: live)
    monkeypatch.delenv("SNDL_LIVE_HOME_GUARD", raising=False)
    monkeypatch.setenv(home.LIVE_HOME_OK, "1")
    brain = make_brain(seed=BRAIN_SEED, persist=True)
    try:
        assert brain._g9_on_live_home()
        _, kw = _args(brain, "ii.xor")
        zero = dict(kw)
        with pytest.raises(PosedRefused, match="FEED_COLUMN_LIVE"):
            _bind_direct(brain, "ii.xor", _law(brain, "ii.xor", kw))
        assert "ii.xor" not in brain._g9_actors
        with pytest.raises(PosedRefused) as other:  # a zero table passes this fence (other live
            _bind_direct(brain, "ii.xor", zero)  # refusals of a posed bind stand, unchanged)
        assert "FEED_COLUMN_LIVE" not in str(other.value)
    finally:
        brain.close()
        del brain
        gc.collect()


def test_r_f5_l1_a_zero_table_binds_in_todays_form_with_no_law_block():
    with _plain() as (brain, _):
        _, kw = _args(brain, "ii.xor")
        _bind_direct(brain, "ii.xor", kw)
        binding = brain._g9_actors["ii.xor"].factory["engine_binding"]
        assert set(binding) == {"schedule", "projections"}


def test_r_f5_l2_a_raising_live_check_counts_as_live(monkeypatch):
    from snn_data_lake.substrate import home

    with _plain() as (brain, _):
        _, kw = _args(brain, "ii.xor")

        def boom(*a, **k):
            raise RuntimeError("planted: the live check cannot resolve")

        monkeypatch.setattr(home, "assert_not_live_home", boom)
        with pytest.raises(PosedRefused, match="FEED_COLUMN_LIVE"):
            _bind_direct(brain, "ii.xor", _law(brain, "ii.xor", kw))


@pytest.mark.parametrize("non_zero", [True, False])
def test_r_f5_l3_a_lake_holding_a_law_bound_table_refuses_to_boot_as_live(non_zero, monkeypatch):
    from snn_data_lake.engine.brain import Brain, make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=BRAIN_SEED, persist=True)
        try:
            _, kw = _args(brain, "ii.xor")
            _bind_direct(brain, "ii.xor", _law(brain, "ii.xor", kw) if non_zero else kw)
        finally:
            brain.close()
            del brain
            gc.collect()
        again = make_brain(seed=BRAIN_SEED, persist=True)  # scratch: boots
        again.close()
        del again
        gc.collect()
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        if non_zero:
            with pytest.raises(Exception, match="FEED_COLUMN_LIVE"):
                make_brain(seed=BRAIN_SEED, persist=True)
        else:
            b = make_brain(seed=BRAIN_SEED, persist=True)
            b.close()


def test_r_f5_l3_census_no_src_caller_draws_a_law_table():
    """Census: apply_feed_law has no src caller (tests and instruments named later only); bind is
    the one place a law block is checked."""
    import pathlib

    import snn_data_lake

    root = pathlib.Path(snn_data_lake.__file__).parent
    callers = sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*.py")
        if "apply_feed_law(" in p.read_text(encoding="utf-8")
    )
    # named instrument: G10 N40.8 (prereg sec 29) train_pose, gated by N40_8_IN_USE
    # and the growth confirmation's driver (2026-12-23), whose poses run in throwaway homes only
    # and the shared brain's driver (2026-12-24), in throwaway homes only too
    assert callers == [
        "growth/feed_readout.py",
        "instruments/g10_engine_binder.py",
        "instruments/growth_confirm.py",
        "instruments/shared_home.py",
    ]


# ---- R-F5-NP: not pytest-only --------------------------------------------------------------------


def test_r_f5_np_no_pytest_env_on_a_scratch_port_home_binds_admits_and_reads_the_law_column(
    planted,  # noqa: F811
):
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    assert "PYTEST_CURRENT_TEST" not in inspect.getsource(CanonicalGrowthAdapter.bind_engine)
    planted.delenv("PYTEST_CURRENT_TEST", raising=False)
    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.xor")
        kw = _law(brain, "ii.xor", kw)
        brain.grower.pose_taught(brain, problem, **kw)
        brain.grower.run("ii.xor")
        births = sorted(_births(brain, "ii.xor"), key=lambda r: r["unit_id"])
        assert births
        pop = brain._g9_actors["ii.xor"].population
        ids = [u.unit_id for u in pop.units]
        for o, r in enumerate(births):
            j = ids.index(r["unit_id"])
            col = [row[j] for row in pop.feed]
            want = fr.ordinal_law_column(brain.reservoir, kw["factory"]["seed"], "ii.xor", o, 9)
            assert col == want and any(col)
        assert brain._g9_actors["ii.xor"].factory["engine_binding"]["feed_law"] == kw["feed_law"]


# ---- R-F5-LAW: refusals by name; restart rebuilds the same columns -------------------------------


def _tamper(kw, how):
    import copy

    kw = copy.deepcopy(kw)
    if how == "entry":
        kw["projections"]["0"]["feed"][kw["projections"]["0"]["feed"].index(0.0)] = 0.25
    elif how == "missing":
        kw.pop("feed_law")
    elif how == "seed":
        kw["feed_law"]["seed"] += 1
    elif how == "problem":
        kw["feed_law"]["problem_id"] = "ii.twin"
    elif how == "pool":
        kw["feed_law"]["pool_fingerprint"][1] += 1
    elif how == "name":
        kw["feed_law"]["name"] = "join_law_ordinal.v0"
    elif how == "zero_entry":
        kw["projections"]["0"]["feed"] = [0.0] * 256
    return kw


@pytest.mark.parametrize(
    "how,match",
    [
        ("entry", "FEED_LAW_MISMATCH"),
        ("missing", "FEED_LAW_MISSING"),
        ("seed", "FEED_LAW_MISMATCH"),
        ("problem", "FEED_LAW_MISMATCH"),
        ("pool", "FEED_LAW_POOL"),
        ("name", "FEED_LAW_MISMATCH"),
        ("zero_entry", "FEED_LAW_MISMATCH"),
    ],
)
def test_r_f5_law_an_off_law_table_or_block_is_refused_at_bind(how, match):
    with _plain() as (brain, _):
        _, kw = _args(brain, "ii.xor")
        bad = _tamper(_law(brain, "ii.xor", kw), how)
        with pytest.raises(PosedRefused, match=match):
            _bind_direct(brain, "ii.xor", bad)
        assert "ii.xor" not in brain._g9_actors


def test_r_f5_law_a_wrong_sign_batch_is_refused_at_pose_before_any_birth(planted):  # noqa: F811
    """Dale by ordinal is fixed by the lifetime batch: a law block naming another batch (every
    sign at the wrong ordinals) is refused at pose_taught, before the binding and any birth."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth.grower import AdmissionRefused

    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.xor")
        kw["projections"], kw["feed_law"] = fr.apply_feed_law(
            brain.reservoir, kw["factory"]["seed"], "ii.xor", 8, kw["projections"]
        )
        with pytest.raises(AdmissionRefused, match="FEED_LAW_BATCH"):
            brain.grower.pose_taught(brain, problem, **kw)
        assert "ii.xor" not in brain._g9_actors and not _births(brain, "ii.xor")


def test_r_f5_law_restart_rebuilds_the_same_columns(planted):  # noqa: F811
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            problem, kw = _args(brain, "ii.xor")
            brain.grower.pose_taught(brain, problem, **_law(brain, "ii.xor", kw))
            brain.grower.run("ii.xor")
            feed = [list(r) for r in brain._g9_actors["ii.xor"].population.feed]
            assert any(any(r) for r in feed) and brain._flush_interaction_learner()
        finally:
            brain.close()
            del brain
            gc.collect()
        again = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert [list(r) for r in again._g9_actors["ii.xor"].population.feed] == feed
        finally:
            again.close()


# ---- R-F5-CARRY: non-vacuous on the non-pytest path; the zero arm is the null --------------------


def _features(actor, episodes):
    """The posed read's features on each episode (posed_keys' cold conditions: a deep-copied fork,
    carriers reset, empty arrivals)."""
    import copy

    out = []
    pool = copy.deepcopy(actor.reader.drive._pool)
    for episode in episodes:
        pool.reset_carriers()
        pool.count = 0
        turns = [[t.text, t.role, None] for t in episode]
        out.append(actor._turn_features(pool, turns, actor.reader.learner.tau, {})[0])
    return out


F5_NULL_CARRY = (
    "FINDING F5-NULL-CARRY (2026-12-15, build): at join_law_ordinal.v1's frozen amplitude (B2"
    " law: |U(0, w)|/g, w 0.25, g 4; max entry ~0.06) the feed drive col . phi (phi ~0.2) is "
    "below the pool's spiking threshold, so ii.twin's features are byte-identical with and "
    "without the columns; x10 moves them. A gain is a new pre-data law choice (A+B design), "
    "not taken here"
)


@pytest.mark.parametrize(
    "non_zero",
    [
        pytest.param(
            True, marks=pytest.mark.xfail(strict=True, raises=AssertionError, reason=F5_NULL_CARRY)
        ),
        False,
    ],
)
def test_r_f5_carry_an_unsolved_readers_features_move_with_the_law_columns_and_not_at_zero(
    non_zero,
    planted,  # noqa: F811
):
    """ii.xor grows UNSCOPED on law columns (or zero columns: the F5 null arm); ii.twin then binds
    (unsolved) onto the population. ii.twin's posed features on its taught episodes differ from the
    same read with ii.xor's columns zeroed on at least one episode; the zero arm reads identical."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    planted.delenv("PYTEST_CURRENT_TEST", raising=False)
    with _port() as (brain, _):
        g = brain.grower
        problem, kw = _args(brain, "ii.xor")
        g.pose_taught(brain, problem, **(_law(brain, "ii.xor", kw) if non_zero else kw))
        g.run("ii.xor")
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw)  # bound, not run: unsolved
        twin = brain._g9_actors["ii.twin"]
        xor_ids = {r["unit_id"] for r in _births(brain, "ii.xor")}
        (epoch,) = PROBLEMS["ii.twin"].teach_epochs(BRAIN_SEED, 1)
        with_cols = _features(twin, epoch)
        ids = [u.unit_id for u in sorted(twin.units, key=lambda u: u.unit_id)]
        kept = twin.feed
        twin.feed = [[0.0 if ids[j] in xor_ids else w for j, w in enumerate(row)] for row in kept]
        try:
            zeroed = _features(twin, epoch)
        finally:
            twin.feed = kept
        assert xor_ids <= set(ids)
        assert (with_cols != zeroed) is non_zero


# ---- R-F5-P4b: the protections bite at non-zero columns ------------------------------------------


def test_r_f5_p4b_1_a_law_column_unit_loud_on_a_solved_actor_is_refused(planted):  # noqa: F811
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        rec = brain.held_output_record("ii.xor")
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **_law(brain, "ii.twin", kw), **held)
        with pytest.raises(Exception, match="GATE10_HELD_SILENCE|backstop"):
            g.run("ii.twin")
            raise AssertionError("ran")
        assert brain.held_output_record("ii.xor") == rec


@pytest.mark.parametrize(
    "gain",
    [
        pytest.param(
            1,
            marks=pytest.mark.xfail(
                strict=True, raises=(AssertionError, pytest.fail.Exception), reason=F5_NULL_CARRY
            ),
        ),
        100,  # PLANTED magnitude (x100 the law's column, through the door): step 3's teeth
        0,
    ],
)
def test_r_f5_p4b_2_step_3_bites_at_non_zero_columns_and_was_vacuous_at_zero(gain, monkeypatch):
    """Mutant: gate 10's silence stubbed empty. A loud ii.twin unit next to solved ii.xor: with a
    non-zero column the staged step 3 refuses (held_out moved); with a zero column the same mutant
    admits (step 3 had nothing to see). At the law's own amplitude: F5_NULL_CARRY (strict xfail)."""
    from test_g10_shared_admit import _live_true, _unit, _value_and_ticket
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.readout import posed_problem

    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        rec = brain.held_output_record("ii.xor")
        monkeypatch.setattr(posed_problem, "held_silence", lambda *a, **k: ({}, {}, {}))
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12, loud=True))
        if gain:
            col = [gain * w for w in fr.ordinal_law_column(brain.reservoir, 0, "ii.twin", 0, 9)]
            value["w_feed"] = [row[:-1] + [w] for row, w in zip(value["w_feed"], col, strict=True)]
            with pytest.raises(PosedRefused, match="held_out moved|lost"):
                brain._g9_apply_source(value, ticket=ticket)
            assert not ticket.consumed
        else:
            brain._g9_apply_source(value, ticket=ticket)
            assert ticket.consumed
        assert brain.held_output_record("ii.xor") == rec


def test_r_f5_p4b_3_and_4_scoped_law_columns_leak_trips_and_held_out_stays_exact(
    planted,  # noqa: F811
    monkeypatch,
):
    """P4b-4: xor solved; twin scoped [twin] and c1d scoped [c1d] grow on LAW columns; xor's
    held_out.v1 is exact after each, and after restart. At the law's amplitude this exactness is
    VACUOUS for feed (F5_NULL_CARRY); the structural fence (scoped_feed + tripwire) is what
    bites. P4b-3: the same twin pose with scoped_feed bypassed (mutant) raises G9_SCOPE_LEAK."""
    from test_unit_source_scoped_admit import _leak

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            g, held = _xor_solved(brain)
            rec = brain.held_output_record("ii.xor")
            for pid in ("ii.twin", "c1d"):
                problem, kw = _args(brain, pid)
                scope = {"train": [pid], "served": []}
                g.pose_taught(brain, problem, **_law(brain, pid, kw), **held, scope=scope)
                g.run(pid)
                assert _births(brain, pid)
                assert brain.held_output_record("ii.xor") == rec
            assert brain._flush_interaction_learner()
        finally:
            brain.close()
            del brain
            gc.collect()
        again = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            assert again.held_output_record("ii.xor") == rec
        finally:
            again.close()
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        scope = {"train": ["ii.twin"], "served": []}
        g.pose_taught(brain, problem, **_law(brain, "ii.twin", kw), **held, scope=scope)
        _leak(monkeypatch)
        with pytest.raises(PosedRefused, match="G9_SCOPE_LEAK: ii.xor"):
            g.run("ii.twin")


def test_f5_null_carry_is_sub_threshold_drive_not_silence(planted):  # noqa: F811
    """Pins F5_NULL_CARRY's numbers (lens A2/B8): ii.xor's law-column units FIRE on ii.twin's taught
    texts (phi > 0), the columns are non-zero, ii.twin's features are byte-identical to the zeroed
    read at the law's amplitude, and a PLANTED x10 gain moves them (the null is the amplitude)."""
    from snn_data_lake.growth.grown_code import segment_psp
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _port() as (brain, _):
        g = brain.grower
        problem, kw = _args(brain, "ii.xor")
        g.pose_taught(brain, problem, **_law(brain, "ii.xor", kw))
        g.run("ii.xor")
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw)
        twin = brain._g9_actors["ii.twin"]
        xor_ids = {r["unit_id"] for r in _births(brain, "ii.xor")}
        units = sorted(twin.units, key=lambda u: u.unit_id)
        ids = [u.unit_id for u in units]
        (epoch,) = PROBLEMS["ii.twin"].teach_epochs(BRAIN_SEED, 1)
        tau, t_post = twin.reader.learner.tau, twin.factory["t_post_g"]
        phi = [segment_psp(units, ip.ranks(ep[-1].text), tau, t_post) for ep in epoch]
        assert any(p > 0 for row in phi for p, i in zip(row, ids, strict=True) if i in xor_ids)
        kept = twin.feed
        assert any(w for row in kept for j, w in enumerate(row) if ids[j] in xor_ids)

        def read(gain):
            twin.feed = [
                [gain * w if ids[j] in xor_ids else w for j, w in enumerate(row)] for row in kept
            ]
            try:
                return _features(twin, epoch)
            finally:
                twin.feed = kept

        zero = read(0.0)
        assert read(1.0) == zero  # the null at the law's amplitude
        assert read(10.0) != zero  # PLANTED x10: the read moves


def test_f5_the_door_refuses_a_non_zero_column_on_the_live_home(monkeypatch):
    """Lens A4/B6: door admits take caller columns, so the live fence is at the door too."""
    from test_g10_shared_admit import _live_true, _unit, _value_and_ticket
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        value["w_feed"] = [row[:-1] + [0.01] for row in value["w_feed"]]
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="FEED_COLUMN_LIVE"):
            brain._g9_apply_source(value, ticket=ticket)
        assert not ticket.consumed and 12 not in {u.unit_id for u in brain._g9_population.units}


def test_f5_the_boot_scan_reads_door_admitted_columns_not_only_binding_tables(monkeypatch):
    """Lens A4: the live boot scan (`_g9_refuse_live_feed_columns`, run after the R2 boot) reads
    the actors' feed. On a port lake MULTI_PROBLEM_PORT_LIVE refuses the live boot first; the scan
    is called directly here on a scratch brain holding a door-admitted non-zero column."""
    from test_g10_shared_admit import _live_true, _unit, _value_and_ticket
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    from snn_data_lake.engine.brain import Brain

    with _port_brain() as (brain, _):
        _two(brain)
        _live_true(monkeypatch)
        brain._g9_refuse_live_feed_columns()  # scratch: nothing to refuse
        value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
        value["w_feed"] = [row[:-1] + [0.01] for row in value["w_feed"]]
        brain._g9_apply_source(value, ticket=ticket)
        assert all(
            "feed_law" not in a.factory.get("engine_binding", {}) for a in brain._g9_actors.values()
        )
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(RuntimeError, match="FEED_COLUMN_LIVE"):
            brain._g9_refuse_live_feed_columns()


# ---- PR 102 reviewer D2 (2026-12-21): the law's batch is the problem's LIFETIME batch ----------
# pose_taught refuses FEED_LAW_BATCH before the bind, but check_feed_law (the bind's own check)
# accepted any positive batch, so a direct for_brain bind with a self-consistent law at another
# batch passed. Reds' intents, committed before the build.


def _law_at(brain, pid, kw, batch):
    from snn_data_lake.growth import feed_readout as fr

    kw["projections"], kw["feed_law"] = fr.apply_feed_law(
        brain.reservoir, kw["factory"]["seed"], pid, batch, kw["projections"]
    )
    return kw


def test_d2_check_feed_law_refuses_a_law_at_another_batch_than_the_lifetime_batch():
    from snn_data_lake.growth.feed_law import check_feed_law
    from snn_data_lake.growth.grower import unit_batch

    with _plain() as (brain, _):
        _, kw = _args(brain, "ii.xor")
        lifetime = unit_batch(kw["unit_arm"], kw["k"])
        kw = _law_at(brain, "ii.xor", kw, lifetime + 1)
        seed = kw["factory"]["seed"]
        args = (kw["feed_law"], kw["projections"], brain.reservoir, "ii.xor", seed)
        with pytest.raises(PosedRefused, match="FEED_LAW_BATCH"):
            check_feed_law(*args, batch=lifetime)
        with pytest.raises(PosedRefused, match="FEED_LAW_BATCH"):
            check_feed_law(*args, batch=None)  # a law block with no lifetime batch named
        check_feed_law(*args, batch=lifetime + 1)  # the law at its own lifetime batch binds


def test_d2_a_direct_bind_with_a_self_consistent_law_at_another_batch_is_refused():
    """The direct door (for_brain, no pose): a law drawn consistently at a batch other than the
    lifetime batch the binder names is refused, and so is a law block with no lifetime batch."""
    from snn_data_lake.growth.grower import unit_batch
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    with _plain() as (brain, _):
        _, kw = _args(brain, "ii.xor")
        kw = _law_at(brain, "ii.xor", kw, unit_batch(kw["unit_arm"], kw["k"]) + 1)
        with pytest.raises(PosedRefused, match="FEED_LAW_BATCH"):
            _bind_direct(brain, "ii.xor", kw)  # names the lifetime batch (unit_batch)
        assert "ii.xor" not in brain._g9_actors
        with pytest.raises(PosedRefused, match="FEED_LAW_BATCH"):
            CanonicalGrowthAdapter.for_brain(  # names none
                brain,
                _args(brain, "ii.xor")[0],
                factory=kw["factory"],
                teach_schedule=kw["teach_schedule"],
                projections=kw["projections"],
                feed_law=kw["feed_law"],
            )
        assert "ii.xor" not in brain._g9_actors


class _Rows:
    def __init__(self, rows):
        self._rows = rows

    def events(self):
        return list(self._rows)


def test_d2_pose_rows_that_disagree_on_the_batch_are_refused_by_name():
    """Reviewer D (2026-12-21): the lifetime batch is the problem's pose row; one or more rows that
    agree fix it, rows that disagree are refused by name (never first or last wins), and no row
    leaves the binder's named batch."""
    from snn_data_lake.growth.grower import POSE_KIND
    from snn_data_lake.growth.growth_loop import _pose_batch

    def row(pid, batch):
        return {"kind": POSE_KIND, "problem_id": pid, "batch": batch}

    assert _pose_batch(_Rows([]), "ii.xor", 3) == 3
    assert _pose_batch(_Rows([row("ii.xor", 1), row("c1d", 5)]), "ii.xor", 3) == 1
    assert _pose_batch(_Rows([row("ii.xor", 1), row("ii.xor", 1)]), "ii.xor", None) == 1
    with pytest.raises(PosedRefused, match="FEED_LAW_BATCH_ROWS"):
        _pose_batch(_Rows([row("ii.xor", 1), row("ii.xor", 2)]), "ii.xor", 1)


def test_d2_a_pose_row_without_a_batch_is_refused_by_name():
    """Reviewer D r3 (2026-12-21): a pose row that names no batch is refused by name, never a bare
    KeyError."""
    from snn_data_lake.growth.grower import POSE_KIND
    from snn_data_lake.growth.growth_loop import _pose_batch

    rows = _Rows([{"kind": POSE_KIND, "problem_id": "ii.xor"}])
    with pytest.raises(PosedRefused, match="FEED_LAW_BATCH_ROWS"):
        _pose_batch(rows, "ii.xor", 1)
