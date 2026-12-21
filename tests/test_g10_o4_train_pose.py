"""G10 N40.8 (prereg sec 29): the O4 scope and the F5 law's feed columns on the cap4d TRAIN pose.

Reds owed with the build (N40.8 item 6): the declaration is logged before the first bind and
equal across arms (a changed one refuses); each pose's scope is the declaration minus the solved
ids and a re-pose takes the frozen scope; a served id missing from the declaration voids the seed
through EXIT_VOID; and nothing is passed while N40_8_IN_USE is False (item 5)."""

import contextlib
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
    # reviewer C F1: the engine's keep wording of an examinee's VOID keeps the O4 name, whole
    engine = eg.EngineRefused("VOID seed 7: generation 0: O4_SERVED_EXCLUDED: unit 3's scope")
    assert gb.o4_void(engine) == f"SEED VOID: N40.8: {engine}"
    assert gb.o4_void(eg.EngineRefused("VOID seed 7: generation 0: FEED_LAW_MISMATCH: x")) is None
    assert gb.o4_void(ValueError("VOID seed 7: generation 0: O4_SERVED_EXCLUDED: x")) is None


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
        assert e.brain is None  # reviewer C L2 / F3: the refused bind left no boot open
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
        check_feed_law(
            kw["feed_law"], kw["projections"], e.brain.reservoir, FOUNDER, G10_SEED, batch=batch
        )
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
        with monkeypatch.context() as m:  # reviewer C F2: the re-pose never recomputes the table
            from snn_data_lake.growth import feed_readout

            def recomputed(*a, **k):
                raise AssertionError("a re-pose recomputed apply_feed_law")

            m.setattr(feed_readout, "apply_feed_law", recomputed)
            again = gb.train_pose(ra)(e.brain, e.problem_for(FOUNDER), e.seed)
        assert again["scope"] == decl and again["feed_law"] == kw["feed_law"]
        assert again["projections"] == binding["projections"] == kw["projections"]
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


# ---- reviewer D (2026-12-21): the REAL door's O4 refusals reach the binder, named ----------------
# Red (a) lifts N40_8_IN_USE with a monkeypatched gate FOR THE TEST ONLY (item 5 stands in the
# code): the door's scope check runs only under a passed scope.


def test_real_door_a_declared_scope_naming_an_id_since_solved_voids_the_binder(
    root, tmp_path, monkeypatch
):
    """b.begin -> e.runner(e.bind(...)) -> train_pose -> pose_taught -> G3's _check_o4_scope,
    unstubbed: the scope still names an id solved since it was computed; the door's
    O4_SCOPE_REFUSED reaches the binder as the named N40.8 SEED VOID."""
    _ranges(monkeypatch)
    monkeypatch.setattr(gb, "N40_8_IN_USE", True)  # test only (see above)
    ra = gb.RunAdmission(880_307, CLAIM, tmp_path / "run.log")
    decl = ra.declare("cap4d", 0, 1)
    assert decl["train"] == [FOUNDER, SECOND]  # generation 1's TRAIN id is declared
    planted = SimpleNamespace(reader=SimpleNamespace(solved=3))

    def stale(brain, d):  # SECOND solved after the scope was read: the scope still names it
        brain._g9_actors[SECOND] = planted
        return {k: list(v) for k, v in d.items()}

    monkeypatch.setattr(gb, "o4_scope", stale)
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = _binder(e, ra, tmp_path)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40.8: O4_SCOPE_REFUSED") as why:
            b.begin(INITIAL, 0)
        assert isinstance(why.value.__cause__, pp.PosedRefused)  # the door's own refusal
        named = f"O4_SCOPE_REFUSED: declared ids already solved {[SECOND]}"
        assert b.void == f"SEED VOID: N40.8: {named}"
        assert b.training == []
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 0)  # durable
        assert e.brain is None  # reviewer C F3: the refused bind closed generation 0's boot


def test_real_door_a_served_id_excluded_at_a_fork_voids_the_binder_with_its_name(
    root, tmp_path, monkeypatch
):
    """The real served pin's O4_SERVED_EXCLUDED (G3's served-port setup: TRAIN units scoped
    ['ii.xor'], the served id undeclared) is carried through the real _examinee_main, the binder's
    _sit, e.keep and b.keep. Simulated: only the process boundary (se.administer runs the examinee
    in-process, its examinee_session re-raising the door's captured refusal)."""
    from test_g3_n39_served_port import SEED as G3_SEED
    from test_g3_n39_served_port import _engine as g3_engine
    from test_g3_n39_served_port import _sitting, _train_scoped
    from test_g3_served_sitting import _gen_id, _items_script, _no_items

    from snn_data_lake.instruments import sealed_exam as se

    _opened(monkeypatch)
    script = _items_script(_gen_id(), G3_SEED, epochs=3)  # read before the served path closes items
    g3_root = root / "g3"
    g3_root.mkdir()
    with g3_engine(g3_root) as g3:  # 1. the door refuses, for real
        g3.make_learner()
        _train_scoped(g3.brain, ["ii.xor"], monkeypatch)
        g3.finish()
        with g3.exam_copy(0) as copy:
            with monkeypatch.context() as m:
                _no_items(m)
                with pytest.raises(Exception, match="O4_SERVED_EXCLUDED") as door:
                    _sitting(copy, script)
    door = door.value
    assert str(door).startswith("O4_SERVED_EXCLUDED") and _gen_id() in str(door)

    _ranges(monkeypatch)  # 2. the binder's fork sitting meets it
    ra = gb.RunAdmission(880_308, CLAIM, tmp_path / "run.log")
    keep = "gen.cap4d.v1.w200.i1"  # a served cap4d KEEP id (stream world 200)
    trains = (lambda g: [FOUNDER] if g == 0 else [SECOND], lambda g: [keep])
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = gb.EngineBinder(
            e, tmp_path / "s", "LOOP:t", *trains, lambda g: [EXAM], 40, INITIAL, **ra.binder_kw()
        )
        monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: True)
        monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
        b.begin(INITIAL, 0)
        sessions = []

        def session(*a, served=None, **k):
            sessions.append(served)
            raise door

        def administer(store, homes, job, argv, raw=None):  # the process boundary, in-process
            monkeypatch.setattr(eg, "examinee_session", session)
            monkeypatch.setattr("sys.stdin", io.StringIO(""))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = eg._examinee_main(argv[argv.index("examinee") + 1 :])
            raw.update(returncode=rc, stderr=err.getvalue())
            return 0, {"rows": 0, "head": "", "examinee_cpu_s": 0.0}

        monkeypatch.setattr(se, "administer", administer)
        with pytest.raises(gb.BinderRefused, match="O4_SERVED_EXCLUDED") as why:
            b.keep(INITIAL, INITIAL, 0)
        assert sessions and sessions[0]["problem_id"] == keep  # a served KEEP sitting at the fork
        assert isinstance(why.value.__cause__, eg.CrossingVoid)
        assert b.void == f"SEED VOID: {door}"  # the door's text, prefix intact
        assert b.decisions == []
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 1)  # durable


def test_red_c_f1_an_undeclared_served_id_on_a_non_served_fork_voids_with_its_name(
    root, tmp_path, monkeypatch
):
    """Reviewer C F1 (2026-12-21): a NON-served KEEP sitting whose examinee exits VOID with the
    door's O4_SERVED_EXCLUDED reaches the binder as the engine's keep wording ("VOID seed N:
    generation g: ..."); the binder keeps it as the named N40.8 SEED VOID, the original text whole,
    durably. Before the fold o4_void missed the name and the run crashed. Simulated: the process
    boundary only."""
    from snn_data_lake.instruments import sealed_exam as se

    door = pp.PosedRefused("O4_SERVED_EXCLUDED: unit 0's scope ['ii.xor'] excludes the served id")
    _ranges(monkeypatch)
    ra = gb.RunAdmission(880_309, CLAIM, tmp_path / "run.log")
    keep = "ii.xor"  # a taught id: not a served id (no served argument)
    trains = (lambda g: [FOUNDER] if g == 0 else [SECOND], lambda g: [keep])
    with _engine(root, ra, settings=dict(INITIAL), apply_settings=gb.HOOK) as e:
        b = gb.EngineBinder(
            e, tmp_path / "s", "LOOP:t", *trains, lambda g: [EXAM], 40, INITIAL, **ra.binder_kw()
        )
        assert not gb._dense(keep)
        monkeypatch.setattr(gb, "carry_substrate", lambda brain, problem: True)
        monkeypatch.setattr(b, "_sit_exam", lambda g, values: [])
        b.begin(INITIAL, 0)
        sessions = []

        def session(*a, served=None, **k):
            sessions.append(served)
            raise door

        def administer(store, homes, job, argv, raw=None):  # the process boundary, in-process
            monkeypatch.setattr(eg, "examinee_session", session)
            monkeypatch.setattr("sys.stdin", io.StringIO(""))
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                rc = eg._examinee_main(argv[argv.index("examinee") + 1 :])
            raw.update(returncode=rc, stderr=err.getvalue())
            return 0, {"rows": 0, "head": "", "examinee_cpu_s": 0.0}

        monkeypatch.setattr(se, "administer", administer)
        monkeypatch.setattr(
            se, "read_scores", lambda *a, **k: [{"presentations": 1, "solved": 0, "taught": 0}]
        )
        with pytest.raises(gb.BinderRefused) as why:
            b.keep(INITIAL, INITIAL, 0)
        assert sessions == [None]  # a non-served sitting: no served argument
        assert isinstance(why.value.__cause__, eg.EngineRefused)
        assert isinstance(why.value.__cause__.__cause__, eg.CrossingVoid)
        engine = str(why.value.__cause__)
        assert engine.startswith(f"VOID seed {e.seed}: generation 0: O4_SERVED_EXCLUDED")
        assert b.void == str(why.value) == f"SEED VOID: N40.8: {engine}"  # the name, whole
        assert b.decisions == []
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40.8: VOID seed"):
            b.begin(INITIAL, 1)  # durable
