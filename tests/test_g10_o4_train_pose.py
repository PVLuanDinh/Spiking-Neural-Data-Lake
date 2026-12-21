"""G10 N40.8 (prereg sec 29): the O4 scope and the F5 law's feed columns on the cap4d TRAIN pose.

Reds owed with the build (N40.8 item 6): the declaration is logged before the first bind and
equal across arms (a changed one refuses); each pose's scope is the declaration minus the solved
ids and a re-pose takes the frozen scope; a served id missing from the declaration voids the seed
through EXIT_VOID; and nothing is passed while N40_8_IN_USE is False (item 5)."""

import io
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_g3_n39_seed_block import G10_SEED
from test_g3_served_sitting import _opened
from test_g10_train_pose import (
    CLAIM,
    EXAM,
    FOUNDER,
    INITIAL,
    SECOND,
    _binder,
    _engine,
    _pose_spy,
    _ranges,
    _train,
)

from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import problem_generator_pure as pg


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield Path(d)


def test_the_declaration_is_pg_ids_sorted_unique_and_never_from_data():
    decl = gb.o4_declaration("cap4d", 0, 1)
    want_t, want_s = set(), set()
    for g in (0, 1):
        by = pg.ids("cap4d", 0, g)
        want_t |= set(by["train"])
        want_s |= {p for r in ("keep", "redraw", "exam") for p in by.get(r, ())}
    assert decl == {"train": sorted(want_t), "served": sorted(want_s)}
    assert FOUNDER in decl["train"] and SECOND in decl["train"]
    for bad in (-1, 1.0, None):
        with pytest.raises(gb.BinderRefused, match="g_last"):
            gb.o4_declaration("cap4d", 0, bad)


def test_the_declaration_is_logged_once_and_a_changed_one_refuses(tmp_path):
    log = tmp_path / "run.log"
    ra = gb.RunAdmission(880_301, CLAIM, log)
    decl = ra.declare("cap4d", 0, 1)
    lines = log.read_text().splitlines()
    assert lines[-1] == gb.declaration_line(880_301, decl) and gb.KEY_LINE in lines[0]
    assert ra.declare("cap4d", 0, 1) == decl  # the same declaration again: no second line
    assert log.read_text().splitlines() == lines
    with pytest.raises(gb.BinderRefused, match="another O4 scope"):
        ra.declare("cap4d", 0, 2)
    other = gb.RunAdmission.__new__(gb.RunAdmission)  # a second binder of the same run seed and log
    other.run_seed, other.run_log = 880_301, log
    with pytest.raises(gb.BinderRefused, match="another O4 scope"):
        other.declare("cap4d", 0, 0)
    assert other.declare("cap4d", 0, 1) == decl  # equal across arms: the logged one


def test_the_scope_is_the_declaration_minus_the_solved_ids():
    decl = {"train": ["a", "b", "c"], "served": ["x", "y"]}

    def actor(solved):
        return SimpleNamespace(reader=SimpleNamespace(solved=solved))

    brain = SimpleNamespace(_g9_actors={"a": actor(None), "b": actor(3), "y": actor(0)})
    assert gb.o4_scope(brain, decl) == {"train": ["a", "c"], "served": ["x"]}


def test_o4_refusals_are_named_seed_voids_and_others_are_not():
    for why in ("O4_SCOPE_REFUSED: declared ids already solved ['a']", "O4_SERVED_EXCLUDED: x"):
        assert gb.o4_void(pp.PosedRefused(why)) == f"SEED VOID: N40.8: {why}"
    for why in ("FEED_LAW_MISMATCH: x", "GATE10: x"):  # a law fault stays a crash, never a void
        assert gb.o4_void(pp.PosedRefused(why)) is None


def test_an_o4_refusal_on_a_train_or_fork_bind_voids_the_binder(root, tmp_path, monkeypatch):
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_304, CLAIM, tmp_path / "run.log")
    why = "O4_SCOPE_REFUSED: declared ids already solved ['x']"

    def refuse(*a, **k):
        raise pp.PosedRefused(why)

    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        monkeypatch.setattr(e, "runner", refuse)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40.8: O4_SCOPE_REFUSED"):
            b.begin(INITIAL, 0)
        assert b.void == f"SEED VOID: N40.8: {why}" and b.training == []
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 0)  # durable
        e.finish()  # the refused bind left generation 0's boot open
        monkeypatch.undo()
        _ranges(monkeypatch)
        trains = (lambda g: [FOUNDER] if g == 0 else [SECOND], lambda g: [EXAM])
        b = gb.EngineBinder(
            e, tmp_path / "s2", "LOOP:t", *trains, lambda g: [EXAM], 40, INITIAL, **ra.binder_kw()
        )
        monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: True)
        monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
        b.begin(INITIAL, 0)
        monkeypatch.setattr(e, "keep", refuse)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40.8: O4_SCOPE_REFUSED"):
            b.keep(INITIAL, INITIAL, 0)
        assert b.void == f"SEED VOID: N40.8: {why}"
        e.finish()


def test_an_undeclared_served_id_exits_void_from_the_examinee(monkeypatch, capsys):
    def boom(*a, **k):
        raise pp.PosedRefused("O4_SERVED_EXCLUDED: unit 7's scope ['x'] excludes the served id 'y'")

    monkeypatch.setattr(eg, "examinee_session", boom)
    monkeypatch.setattr("sys.stdin", io.StringIO(""))
    argv = ["home", "1", "1", "1", "{}", "-", "h", json.dumps({"job": 1})]
    assert eg._examinee_main(argv) == eg.EXIT_VOID
    err = capsys.readouterr().err
    with pytest.raises(eg.CrossingVoid, match="O4_SERVED_EXCLUDED"):
        eg.examinee_result(eg.EXIT_VOID, err)
    monkeypatch.setattr(
        eg, "examinee_session", lambda *a, **k: (_ for _ in ()).throw(pp.PosedRefused("GATE10"))
    )
    with pytest.raises(pp.PosedRefused):  # any other refusal stays a crash
        eg._examinee_main(argv)


def test_no_pose_outside_the_logged_declaration_and_no_declaration_after_a_pose(
    root, tmp_path, monkeypatch
):
    _opened(monkeypatch)
    log = tmp_path / "run.log"
    ra = gb.RunAdmission(880_305, CLAIM, log)
    with _engine(root, ra) as e:
        e.make_learner()
        problem = e.problem_for(FOUNDER)
        gb.train_pose(ra)(e.brain, problem, e.seed)  # no declaration, flag off: today's pose
        with pytest.raises(gb.BinderRefused, match="before the first TRAIN bind"):
            ra.declare("cap4d", 0, 1)
        fresh = gb.RunAdmission(880_306, CLAIM, log)
        fresh.declare("cap4d", 0, 1)
        twin = gb.RunAdmission.__new__(gb.RunAdmission)  # e.g. replay: same run seed, no declare
        twin.run_seed, twin.run_log, twin.claim = 880_306, log, CLAIM
        twin.key, twin.stored = fresh.key, False
        with pytest.raises(gb.BinderRefused, match="only under its logged declaration"):
            gb.train_pose(twin)(e.brain, problem, e.seed)
        monkeypatch.setattr(gb, "N40_8_IN_USE", True)
        with pytest.raises(gb.BinderRefused, match="only under its logged declaration"):
            gb.train_pose(ra)(e.brain, problem, e.seed)
        e.finish()


def test_no_scope_is_passed_while_n40_8_is_not_in_use(root, tmp_path, monkeypatch):
    _opened(monkeypatch)
    ra = gb.RunAdmission(880_302, CLAIM, tmp_path / "run.log")
    ra.declare("cap4d", 0, 1)
    with _engine(root, ra) as e:
        e.make_learner()  # the port-on boot
        with pytest.raises(gb.BinderRefused, match="N40.8 item 5"):
            gb.train_pose(ra)(e.brain, e.problem_for(FOUNDER), e.seed)
        e.finish()


@pytest.mark.slow
def test_a_scoped_train_pose_stamps_births_and_binds_the_law_feed(root, tmp_path, monkeypatch):
    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth.feed_readout import apply_feed_law, check_feed_law

    _opened(monkeypatch)
    monkeypatch.setattr(gb, "N40_8_IN_USE", True)
    ra = gb.RunAdmission(880_303, CLAIM, tmp_path / "run.log")
    decl = ra.declare("cap4d", 0, 1)
    seen = _pose_spy(monkeypatch)
    with _engine(root, ra) as e:
        row = _train(e, FOUNDER, 0)
        assert row["refused"] is None and row["admitted"] > 0
        _pid, kw = seen[0]
        assert kw["scope"] == gb.o4_scope(e.brain, decl) == decl  # nothing solved at the first bind
        batch = gr.unit_batch(gb.SERVED_UNIT_ARM, gb.SERVED_K)
        bare = {k: {**v, "feed": [0.0] * 256} for k, v in kw["projections"].items()}
        assert (kw["projections"], kw["feed_law"]) == apply_feed_law(
            e.brain.reservoir, G10_SEED, FOUNDER, batch, bare
        )
        check_feed_law(kw["feed_law"], kw["projections"], e.brain.reservoir, FOUNDER, G10_SEED)
        assert any(any(p["feed"]) for p in kw["projections"].values())  # non-zero by the law
        founder = e.brain._g9_actors[FOUNDER]
        binding = founder.factory["engine_binding"]
        assert binding["scope"] == decl and binding["feed_law"] == kw["feed_law"]
        assert founder.population.scopes and all(
            FOUNDER in s and set(s) <= {*decl["train"], *decl["served"]}
            for s in founder.population.scopes.values()
        )
        e.finish()
        e.make_learner()  # restart: the re-pose takes the frozen scope, whatever the declaration
        ra.declaration = {"train": [FOUNDER], "served": []}
        again = gb.train_pose(ra)(e.brain, e.problem_for(FOUNDER), e.seed)
        assert again["scope"] == decl and again["feed_law"] == kw["feed_law"]
        assert gb.o4_report(e.brain, FOUNDER) == {
            "backstop_scope_skips": 0,
            "taught_backstop_rows": 0,
            "backstop_reading": "reported, never evidence (B7 open)",
        }
        del e.brain._g9_actors[FOUNDER].factory["engine_binding"][
            "scope"
        ]  # a binding from before the declaration
        with pytest.raises(gb.BinderRefused, match="predates the declaration"):
            gb.train_pose(ra)(e.brain, e.problem_for(FOUNDER), e.seed)
        e.finish()
