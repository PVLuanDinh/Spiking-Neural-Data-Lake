"""G3 O4 (gate10-amendment-DESIGN-1215.md O4, A+B joint; build design o4-scoped-train-DESIGN-1215.md
r0, A+B BUILD WITH CONDITIONS): a TRAIN pose on a multi-problem port Brain declares a scope
{"train": [...], "served": [...]}; every birth is stamped with the owner plus the declared ids still
unsolved; the door validates a new birth's scope (typed, owner in it, no solved member); the
grower's backstop skips a held id the unit's scope excludes; a served join is refused when a scoped
unit excludes the served id. Gate 10 is unamended: solved ids are unexposed by structure
(scoped_feed).
PLANTED, disclosed: taught_problems.solved -> True and BETA = 4 (test_posed_trial_grower's
`planted`). Reds' intents, committed before the build; throwaway homes; nothing measured."""

import contextlib
import gc
import re

import pytest
from test_one_grower_t6b import BRAIN_SEED
from test_posed_trial_grower import _args, planted  # noqa: F401

from snn_data_lake.growth.grower import BACKSTOP_KIND, Held
from snn_data_lake.readout.posed_problem import PosedRefused

SCOPE_TWIN = {"train": ["ii.twin"], "served": []}


@contextlib.contextmanager
def _port(port=True):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home() as d:
        brain = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=port)
        try:
            assert brain._r2_fault is None
            yield brain, d
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()
            del brain
            gc.collect()


def _loud(brain, pid, kw):
    """Non-zero feed columns so a scoped unit's read is not vacuous. Since the F5 lift (12-15) a
    non-zero table is drawn by join_law_ordinal.v1 and carries its law block (hand +-0.05 columns
    before it)."""
    from snn_data_lake.growth import feed_readout as fr
    from snn_data_lake.growth.grower import unit_batch

    batch = unit_batch(kw["unit_arm"], kw["k"])
    kw["projections"], kw["feed_law"] = fr.apply_feed_law(
        brain.reservoir, kw["factory"]["seed"], pid, batch, kw["projections"]
    )
    return kw


def _xor_solved(brain):
    g = brain.grower
    problem, kw = _args(brain, "ii.xor")
    adapter = g.pose_taught(brain, problem, **kw).learner
    assert g.run("ii.xor").state == "SOLVED"
    h = adapter.as_held()
    return g, {"held": {"ii.xor": Held(h.read, h.texts, True)}, "report": lambda: {"n": 1}}


def _births(brain, pid):
    return [r for r in brain.grower.ledger.units() if r["problem_id"] == pid]


# ---- R-O4-1: bind refusals -----------------------------------------------------------------------


@pytest.mark.parametrize(
    "scope,match",
    [
        ({"train": ["ii.xor"], "served": []}, "owner"),
        ({"train": ["ii.twin"]}, "served"),
        ({"train": "ii.twin", "served": []}, "malformed"),
        ({"train": ["ii.twin", "ii.twin"], "served": []}, "malformed"),
        ({"train": ["ii.twin"], "served": [], "x": 1}, "malformed"),
    ],
)
def test_r_o4_1_a_malformed_or_ownerless_scope_is_refused_at_bind(planted, scope, match):  # noqa: F811
    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.twin")
        with pytest.raises(ValueError, match=f"O4_SCOPE_REFUSED.*{match}"):
            brain.grower.pose_taught(brain, problem, **kw, scope=scope)
        assert "ii.twin" not in brain._g9_actors


def test_r_o4_1_a_scope_off_the_port_is_refused(planted):  # noqa: F811
    with _port(port=False) as (brain, _):
        problem, kw = _args(brain, "ii.twin")
        with pytest.raises(ValueError, match="O4_SCOPE_REFUSED.*port"):
            brain.grower.pose_taught(brain, problem, **kw, scope=SCOPE_TWIN)


def test_r_o4_1_a_declared_solved_id_is_refused_at_bind(planted):  # noqa: F811
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        with pytest.raises(ValueError, match="O4_SCOPE_REFUSED.*solved"):
            g.pose_taught(
                brain, problem, **kw, **held, scope={"train": ["ii.twin", "ii.xor"], "served": []}
            )


def test_r_o4_1_the_scope_is_in_the_binding_config_and_absent_scope_is_byte_identical(planted):  # noqa: F811
    import json

    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.twin")
        adapter = brain.grower.pose_taught(brain, problem, **kw, scope=SCOPE_TWIN).learner
        cfg = json.loads(adapter._engine_binding["config"])
        assert cfg["scope"] == SCOPE_TWIN
    with _port() as (brain, _):
        problem, kw = _args(brain, "ii.twin")
        adapter = brain.grower.pose_taught(brain, problem, **kw).learner
        assert "scope" not in json.loads(adapter._engine_binding["config"])
        assert adapter.birth_extra(()) is None


# ---- R-O4-2/4/5: stamp, P4b through the real grower path, scope-aware backstop -------------------


def test_r_o4_4_a_scoped_twin_grows_beside_solved_xor_and_xor_is_untouched(planted):  # noqa: F811
    """The same pose unscoped is refused (GATE10 or the backstop: test below); scoped away from the
    solved ii.xor it is admitted, no backstop row names ii.xor, every birth carries scope
    ['ii.twin'], and ii.xor's held_out.v1 record and held items are byte-unchanged."""
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        rec, items = brain.held_output_record("ii.xor"), brain._g9_actors["ii.xor"].reader.solved
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held, scope=SCOPE_TWIN)
        g.run("ii.twin")
        births = _births(brain, "ii.twin")
        assert births and all(r["scope"] == ["ii.twin"] for r in births)
        assert not [e for e in g.ledger.events() if e.get("kind") == BACKSTOP_KIND]
        assert brain.held_output_record("ii.xor") == rec
        assert brain._g9_actors["ii.xor"].reader.solved == items
        assert g._held["ii.twin"]["backstop_scope_skips"] > 0
        # owed item (lens R5): the skip count is persisted, row-only, on the commit rows
        from snn_data_lake.growth.grower import COMMIT_KIND

        commits = [e for e in g.ledger.events() if e.get("kind") == COMMIT_KIND]
        twin = [e for e in commits if e["problem_id"] == "ii.twin"]
        assert (
            twin and twin[-1]["backstop_scope_skips"] == g._held["ii.twin"]["backstop_scope_skips"]
        )
        assert all("backstop_scope_skips" not in e for e in commits if e["problem_id"] == "ii.xor")


def test_r_o4_6_the_column_reaches_a_declared_unsolved_id_and_not_the_solved_one(
    planted,  # noqa: F811
):
    """c1d grows with scope [c1d, ii.twin]; ii.twin (bound, unsolved) takes a NON-ZERO column from
    c1d's units, ii.xor (solved) takes zero (scoped_feed), on join_law_ordinal.v1 columns.
    STRUCTURAL only (the column reaches); behavioural carry at the law's amplitude is NULL
    (test_g3_f5_feed_law F5_NULL_CARRY); relabelled after lens A3 (2026-12-15)."""
    from snn_data_lake.readout.posed_problem import scoped_feed

    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw, **held)  # bound, not run: unsolved
        problem, kw = _args(brain, "c1d")
        scope = {"train": ["c1d", "ii.twin"], "served": []}
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held, scope=scope)
        g.run("c1d")
        births = {r["unit_id"] for r in _births(brain, "c1d")}
        assert births and all(r["scope"] == ["c1d", "ii.twin"] for r in _births(brain, "c1d"))
        pop = brain._g9_population
        cols = [j for j, u in enumerate(pop.units) if u.unit_id in births]
        scopes = pop.unit_scopes()
        twin = scoped_feed(pop.feed, scopes, "ii.twin")
        xor = scoped_feed(pop.feed, scopes, "ii.xor")
        assert any(row[j] for row in twin for j in cols)
        assert not any(row[j] for row in xor for j in cols)


def test_r_o4_4_the_same_pose_unscoped_is_refused(planted):  # noqa: F811
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held)
        with pytest.raises(Exception, match="GATE10_HELD_SILENCE|backstop"):
            g.run("ii.twin")
            raise AssertionError("ran")


def test_r_o4_5_the_backstop_skip_reads_the_units_scope_not_a_blanket_off(planted, monkeypatch):  # noqa: F811
    """A planted scope CONTAINING the solved id keeps the backstop live (a skip-all mutant dies)."""
    from snn_data_lake.growth import growth_loop as gl

    real = gl.CanonicalGrowthAdapter.birth_extra
    monkeypatch.setattr(
        gl.CanonicalGrowthAdapter,
        "birth_extra",
        lambda self, units: (
            None
            if real(self, units) is None
            else {
                u: {"scope": sorted({*r["scope"], "ii.xor"})} for u, r in real(self, units).items()
            }
        ),
    )
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held, scope=SCOPE_TWIN)
        # lens F1: the backstop itself, not the door
        with pytest.raises(
            Exception, match="backstop"
        ):  # lens F1: the backstop itself, not the door
            g.run("ii.twin")
            raise AssertionError("ran")
        rows = [e for e in g.ledger.events() if e.get("kind") == BACKSTOP_KIND]
        assert rows and all(e["held"] == "ii.xor" for e in rows)


# ---- R-O4-3: the door validates a new birth's scope ---------------------------------------------


def _scoped_admit(brain, scope, monkeypatch):
    """test_g10_shared_admit's admit value with the new unit's BIRTH ROW (in the lake) carrying
    `scope` (the door compares value births with the lake's)."""
    from test_g10_shared_admit import _live_true, _unit, _value_and_ticket
    from test_multi_problem_port_2di import _two

    from snn_data_lake.growth.growth_loop import Ledger

    _two(brain)
    _live_true(monkeypatch)
    real = Ledger.record_units
    monkeypatch.setattr(
        Ledger,
        "record_units",
        lambda self, units, *a, **k: real(
            self, units, *a, extra={u.unit_id: {"scope": scope} for u in units}, **k
        ),
    )
    value, ticket = _value_and_ticket(brain, "ii.twin", _unit(12))
    monkeypatch.setattr(Ledger, "record_units", real)
    return value, ticket


@pytest.mark.parametrize(
    "scope,match",
    [
        ("ii.twin", "O4_SCOPE_MALFORMED"),
        (["ii.xor"], "O4_SCOPE_MALFORMED"),  # the admitting owner is not in it
        (["ii.twin", "ii.xor"], "O4_SCOPE_NAMES_SOLVED"),
        ([], "O4_SCOPE_MALFORMED"),
    ],
)
def test_r_o4_3_the_door_refuses_a_bad_new_scope_before_any_write(scope, match, monkeypatch):
    from test_multi_problem_port_2b import _port_brain

    with _port_brain() as (brain, _):
        value, ticket = _scoped_admit(brain, scope, monkeypatch)
        n = len(brain._g9_population.units)
        with pytest.raises(PosedRefused, match=match):
            brain._g9_apply_source(value, ticket=ticket)
        assert len(brain._g9_population.units) == n and not ticket.consumed


# ---- R-O4-8: cascade pinned both ways ------------------------------------------------------------


def test_r_o4_8_port_sources_are_str_and_an_int_sourced_attachment_is_refused():
    from snn_data_lake.readout.posed_problem import SCOPED_CASCADE_REFUSED, refuse_scoped_cascade

    refuse_scoped_cascade({5: ("a",)}, [5], [{"source": "GREET"}, {"source": "p:GREET"}])
    with pytest.raises(PosedRefused, match=re.escape(SCOPED_CASCADE_REFUSED)):
        refuse_scoped_cascade({5: ("a",)}, [5], [{"source": 5}])


# ---- R-O4-9: the served pin ----------------------------------------------------------------------


def test_r_o4_9_a_served_bind_is_refused_when_a_scoped_unit_excludes_the_served_id():
    """Static half (the e2e half runs with the served sitting reds): the refusal names the code."""
    import inspect

    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    assert "O4_SERVED_EXCLUDED" in inspect.getsource(CanonicalGrowthAdapter.bind_engine)


def test_r_o4_2_the_stamp_shrinks_after_a_solve_and_scopes_survive_a_restart(planted):  # noqa: F811
    """Lens F2: birth_extra is owner + declared ids unsolved NOW (ii.twin drops out once it solves);
    earlier birth rows are byte-unchanged; scopes and the feed are rebuilt equal on reopen."""
    import json

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            g, held = _xor_solved(brain)
            problem, kw = _args(brain, "ii.twin")
            g.pose_taught(brain, problem, **kw, **held)  # bound, unsolved
            problem, kw = _args(brain, "c1d")
            scope = {"train": ["c1d", "ii.twin"], "served": []}
            adapter = g.pose_taught(
                brain, problem, **_loud(brain, problem.id, kw), **held, scope=scope
            ).learner
            g.run("c1d")
            rows = json.dumps(_births(brain, "c1d"), sort_keys=True)
            probe = brain._g9_population.units[:1]
            assert adapter.birth_extra(probe)[probe[0].unit_id]["scope"] == ["c1d", "ii.twin"]
            brain._g9_apply_source({"op": "solved", "problem_id": "ii.twin"})
            assert adapter.birth_extra(probe)[probe[0].unit_id]["scope"] == ["c1d"]
            assert json.dumps(_births(brain, "c1d"), sort_keys=True) == rows
            scopes = dict(brain._g9_population.scopes)
            feed = [list(r) for r in brain._g9_population.feed]
            assert scopes and brain._flush_interaction_learner()
        finally:
            brain.close()
            del brain
            gc.collect()
        again = make_brain(seed=BRAIN_SEED, persist=True, multi_problem_port=True)
        try:
            assert again._r2_fault is None and again._g9_refused == {}
            assert dict(again._g9_population.scopes) == scopes
            assert [list(r) for r in again._g9_population.feed] == feed
        finally:
            again.close()


# ---- owed before G10 use (o4 design sec 7): R-O4-7 adapter tripwire, R-O4-10 later solve -------


def test_r_o4_7_a_planted_scope_leak_is_refused_on_the_adapter_path(planted, monkeypatch):  # noqa: F811
    """test_unit_source_scoped_admit's planted leak (scoped_feed bypassed) re-aimed onto the REAL
    adapter + grower path: the scoped ii.twin pose beside solved ii.xor admits nothing and ii.xor's
    held_out.v1 record and held items are byte-unchanged."""
    from test_unit_source_scoped_admit import _leak

    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        rec, items = brain.held_output_record("ii.xor"), brain._g9_actors["ii.xor"].reader.solved
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held, scope=SCOPE_TWIN)
        _leak(monkeypatch)
        with pytest.raises(PosedRefused, match="G9_SCOPE_LEAK: ii.xor"):
            g.run("ii.twin")
        born = {r["unit_id"] for r in _births(brain, "ii.twin")}
        assert born and not born & {u.unit_id for u in brain._g9_population.units}
        monkeypatch.undo()
        assert brain.held_output_record("ii.xor") == rec
        assert brain._g9_actors["ii.xor"].reader.solved == items


def test_r_o4_10_a_later_solve_of_an_in_scope_member_freezes_its_cold_firing_units(planted):  # noqa: F811
    """c1d grows scoped [c1d, ii.twin] on non-zero columns; ii.twin then solves (door op): every c1d
    unit that fires on ii.twin's taught texts is in ii.twin's freeze set (non-empty) and the c1d
    pose's stamp drops ii.twin. (c1d is SOLVED by then under `planted`, so the "next admit" half
    is the door red below; lens A/B 2026-12-15.)"""
    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        g.pose_taught(brain, problem, **kw, **held)  # bound, not run: unsolved
        problem, kw = _args(brain, "c1d")
        scope = {"train": ["c1d", "ii.twin"], "served": []}
        adapter = g.pose_taught(
            brain, problem, **_loud(brain, problem.id, kw), **held, scope=scope
        ).learner
        g.run("c1d")
        first = {r["unit_id"] for r in _births(brain, "c1d")}
        pop, twin = brain._g9_population, brain._g9_actors["ii.twin"]
        mine = [u for u in pop.units if u.unit_id in first]
        cold = set(twin.fires_on_taught(mine))
        assert cold
        brain._g9_apply_source({"op": "solved", "problem_id": "ii.twin"})
        assert cold <= set(pop.frozen_by["ii.twin"])
        assert adapter.birth_extra(mine[:1])[mine[0].unit_id]["scope"] == ["c1d"]


def _door_admit(brain, uid, scope, monkeypatch):
    from test_g10_shared_admit import _unit, _value_and_ticket

    from snn_data_lake.growth.growth_loop import Ledger

    real = Ledger.record_units
    if scope is not None:
        monkeypatch.setattr(
            Ledger,
            "record_units",
            lambda self, units, *a, **k: real(
                self, units, *a, extra={u.unit_id: {"scope": scope} for u in units}, **k
            ),
        )
    value, ticket = _value_and_ticket(brain, "ii.twin", _unit(uid, loud=True))
    monkeypatch.setattr(Ledger, "record_units", real)
    return value, ticket


@pytest.mark.parametrize("scope", [None, ["ii.twin"]])
def test_r_o4_10_after_an_in_scope_member_solves_the_next_admit_is_judged_on_it(scope, monkeypatch):
    """Door path (ii.xor solved; ii.twin and c1d bound, unsolved): a loud ii.twin unit U scoped
    [c1d, ii.twin] is admitted; c1d solves and its freeze set holds U; the NEXT loud ii.twin unit is
    refused by gate 10 naming c1d when unscoped, and admitted when its scope excludes c1d."""
    from test_g10_shared_admit import _live_true
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _bind_b, _two

    with _port_brain() as (brain, _):
        _two(brain)
        _bind_b(brain, first=50, problem_id="c1d")
        _live_true(monkeypatch)
        value, ticket = _door_admit(brain, 60, ["c1d", "ii.twin"], monkeypatch)
        brain._g9_apply_source(value, ticket=ticket)
        assert ticket.consumed
        brain._g9_apply_source({"op": "solved", "problem_id": "c1d"})
        assert 60 in brain._g9_population.frozen_by["c1d"]
        rec = brain.held_output_record("c1d")
        value, ticket = _door_admit(brain, 61, scope, monkeypatch)
        if scope is None:
            with pytest.raises(PosedRefused, match=r"GATE10_HELD_SILENCE.*'c1d': \[61\]"):
                brain._g9_apply_source(value, ticket=ticket)
            assert not ticket.consumed
        else:
            brain._g9_apply_source(value, ticket=ticket)
            assert ticket.consumed and brain._g9_population.scopes[61] == ("ii.twin",)
        assert brain.held_output_record("c1d") == rec


def test_o4_item_5_a_real_scoped_pose_declares_its_served_list_on_the_binding(planted):  # noqa: F811
    """Lens A2/B3 fold: the receipt's `declared_served` comes from a REAL scoped pose's binding
    (not only the stub): ii.twin declares served ['gen.x']; births carry it; the field reads it."""
    from snn_data_lake.instruments.engine_generation import scoped_units_field

    with _port() as (brain, _):
        g, held = _xor_solved(brain)
        problem, kw = _args(brain, "ii.twin")
        scope = {"train": ["ii.twin"], "served": ["gen.x"]}
        g.pose_taught(brain, problem, **_loud(brain, problem.id, kw), **held, scope=scope)
        g.run("ii.twin")
        births = _births(brain, "ii.twin")
        assert births and all(r["scope"] == ["gen.x", "ii.twin"] for r in births)
        got = scoped_units_field(brain._g9_actors, "ii.xor")
        assert got == {"count": len(births), "declared_served": ["gen.x"]}
