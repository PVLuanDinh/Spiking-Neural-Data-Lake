"""G9LIVE step 7 (DESIGN-G9-LIVE-HOME.md sections 4 and 6): RED 4 and RED 3 on a declared-live home.

`Brain._g9_apply_source` no longer calls `require_isolated_home()`: a pose append lands on a live
home through the ONE existing episode writer. Every test builds its own persist Brain on the
temp home declared live (conftest `live_x`, tests/g9live_support.py). The metered read (RED 3
stage 2) is a mid-arc pin until the meter branch asks the owner for the handle.
"""

import os

import pytest
from g9live_support import _lake, _live_brain, unarmed
from test_fcc_e2b_pieces import SEED, _bind, _factory  # COUPLING: helpers of test_fcc_e2b_pieces

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home
from snn_data_lake.substrate.home import LiveHomeRefused


def _posed_rows():
    """Every posed_problem event in the episode fold (read unarmed: the real home is X)."""
    from snn_data_lake.substrate.binlog import unpack_episode

    with unarmed():
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    return [e for e in rows if e["kind"] == "posed_problem"]


@pytest.fixture
def rule_off_live(monkeypatch):
    """DATED 2026-12-11 (A+B 23:00Z). The posed-reader rule (PR 57 item 3) refuses EVERY new posed
    bind on the live home while dormant (READER_RULE_LIVE unmarked, READER_RULE_DORMANT marked;
    pinned in test_posed_reader_rule). So that step 7's apply logic stays exercised, the three
    tests below read `_g9_on_live_home()` as False -- the answer a scratch home that is NOT declared
    live gives -- while the declared-live home X, the guard, the latch and the owner append path
    stay exactly as before (CONTROL A still meets LiveHomeRefused from home() itself). Disclosed:
    the live-home-only posed checks keyed on `_g9_on_live_home` are not exercised here; the live
    refusal itself is pinned by test_a_declared_live_home_bind_is_refused_and_appends_nothing."""
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: False)


def test_a_declared_live_home_bind_is_refused_and_appends_nothing(live_x):
    """A+B 23:00Z: while the reader rule is dormant, a bind on the declared live home is refused
    (READER_RULE_*), nothing is appended, lake size and _r2_seq are unchanged, no actor exists."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _live_brain(SEED) as brain:
        factory = _factory(brain, "ii.xor")
        size, seq = os.path.getsize(_lake(live_x)), brain._r2_seq
        with unarmed():
            with pytest.raises(PosedRefused, match="READER_RULE_"):
                brain.bind_part_d_reader(factory)
        assert os.path.getsize(_lake(live_x)) == size and brain._r2_seq == seq
        assert "ii.xor" not in brain._g9_actors and _posed_rows() == []


def test_a_pose_append_lands_on_a_declared_live_home_only_through_the_owner(live_x, rule_off_live):
    """RED 4. RED on base: _g9_apply_source's require_isolated_home() raises LiveHomeRefused
    before any append. GREEN leg (runs FIRST): the born bind with an empty population appends one
    posed_problem row whose source is exactly posed_source(value), and the prefix digest advances.
    CONTROL A (after, because it LATCHES the brain): the SAME kind of bind with the guard armed
    raises LiveHomeRefused from home() inside save_episode, after _r2_seq += 1; the phase is
    g9_append; no bytes land and no actor is installed. CONTROL B (same latched brain): a further
    pose raises PosedRefused through _need before anything, _r2_seq unchanged."""
    from snn_data_lake.readout.posed_problem import PosedRefused, posed_source

    with _live_brain(SEED) as brain:
        factory = _factory(brain, "ii.xor")
        digest = brain._r2_prefix_digest
        with unarmed():
            brain.bind_part_d_reader(factory)
        assert brain._r2_fault is None and "ii.xor" in brain._g9_actors
        value = {"op": "bind", "problem_id": "ii.xor", "factory": factory}
        rows = _posed_rows()
        # DATED (2026-12-06, eligibility row r1): the live door adds the trace marker to every bind
        marked = {**value, "factory": {**value["factory"], "trace": "per_event"}}
        assert [r["source"] for r in rows] == [posed_source(marked)]
        assert brain._r2_prefix_digest != digest
        # CONTROL A: armed
        twin, size, seq = _factory(brain, "ii.twin"), os.path.getsize(_lake(live_x)), brain._r2_seq
        with pytest.raises(LiveHomeRefused):
            brain.bind_part_d_reader(twin)
        assert brain._r2_seq == seq + 1
        assert brain._r2_fault["phase"] == "g9_append"
        assert os.path.getsize(_lake(live_x)) == size
        assert "ii.twin" not in brain._g9_actors
        # CONTROL B: the latch is closed
        seq = brain._r2_seq
        with pytest.raises(PosedRefused, match="latch is closed"):
            brain.bind_part_d_reader(twin)
        assert brain._r2_seq == seq and os.path.getsize(_lake(live_x)) == size


def test_a_bound_adapter_can_exist_on_a_declared_live_home(live_x, rule_off_live):
    """RED 3 STAGE 1. RED on base: the bind raises LiveHomeRefused at _g9_apply_source's guard,
    so no bound adapter can exist on a live home. Green at step 7."""
    with _live_brain(SEED) as brain:
        with unarmed():
            _bind(brain, "ii.twin")
            adapter = _bind(brain)
        assert brain._r2_fault is None
        assert adapter._engine_binding["owner"] is brain


def test_the_metered_final_read_consumes_once_on_a_declared_live_home(
    live_x, monkeypatch, rule_off_live
):
    """RED 3 STAGE 2 (NOT red on base: unreachable there). The first read consumes through the
    lent handle; a rebound adapter with a fresh Meter is refused BY THE RECORD. CONTROL: after the
    owner is gone a from-disk fold holds EXACTLY ONE retention_final row for the key."""
    from snn_data_lake.instruments.joint_mask_search import Meter

    with _live_brain(SEED) as brain:
        with unarmed():
            _bind(brain, "ii.twin")
            adapter = _bind(brain)
            rebound = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        meter, fresh = Meter(object()), Meter(object())
        meter.freeze((True,))
        fresh.freeze((True,))
        assert adapter.read_retention("ii.twin", meter=meter)
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
            rebound.read_retention("ii.twin", meter=fresh)
    monkeypatch.setattr(home, "_LOG_CACHE", {})
    with unarmed():
        rows = [r for r in GoalStore(_lake(live_x)).events() if r["kind"] == "retention_final"]
    assert [(r["problem_id"], tuple(r["winner"])) for r in rows] == [("ii.twin", (True,))]


#: B's census (2026-12-11 23:04Z): every reader of `_g9_on_live_home` in src and the red that pins
#: its live-home refusal elsewhere, so `rule_off_live` skips none unpinned. Each line: reader site
#: (engine/brain.py) -> refusal -> covering red.
LIVE_ONLY_CENSUS = {
    "consolidate_posed entry": (
        "CONSOLIDATE_LIVE",
        "test_posed_sleep_install::test_9_the_live_home_refuses",
    ),
    "_g9_door consolidate op": (
        "CONSOLIDATE_LIVE",
        "test_posed_sleep_install::test_9_the_door_refuses_a_hand_made_consolidate_row_on_the_live_home",
    ),
    "_g9_door pa1 marker": (
        "PA1_RULE_LIVE",
        "test_posed_reader_pa1::test_r6_the_live_home_refuses_the_marker",
    ),
    "_g9_door cold teach": (
        "COLD_TEACH_LIVE",
        "test_posed_cold_teach::test_r8_the_live_home_refuses_a_cold_teach_bind",
    ),
    "_g9_door teach cap source": (
        "TEACH_CAP_SOURCE",
        "test_posed_reader_rule::test_r_teach_cap_source_a_live_home_bind_carries_the_registered_cap",
    ),
    "_g9_door dormancy": (
        "READER_RULE_DORMANT",
        "test_posed_reader_rule::test_r_dormant_a_live_home_refuses_a_marked_bind_too",
    ),
    "_g9_trace_marker rule": (
        "READER_RULE_LIVE",
        "test_posed_reader_rule::test_r_live_home_marked_a_live_home_refuses_a_new_bind_without_the_rule",
    ),
    "_g9_trace_marker band": (
        "READER_BAND_LIVE",
        "test_posed_reader_band::test_14_live_home_refuses_a_rule_bind_without_the_band",
    ),
    "_g9_trace_marker out rule": (
        "OUT_RULE_PLAIN_DEV_ONLY",
        "test_g10_unit_answer_path::test_r_plain_is_refused_on_the_live_home",
    ),
    "composite fill event form": (
        "COMPOSITE_EVENT_FORM_DEV_ONLY",
        "test_g10_alpha_fill::test_r_event_form_live_refused_on_the_live_home_accepted_elsewhere",
    ),
    "_g9_door silenced read": (
        "SILENCED_READ_LIVE",
        "test_g9_arms::test_a_silenced_read_on_the_live_home_refuses",
    ),
    "composite fill unsolved part": (
        "PART_UNSOLVED",
        "test_g10_alpha_fill::test_r_part_unsolved_live_refused_on_the_live_home_recorded_elsewhere",
    ),  # 2026-12-15, PR 93 (T131 posed reader_code, UNCERTIFIED): three sites, one refusal name
    "_g9_apply_source reader_code bind": (
        "READER_CODE_LIVE",
        "test_posed_event_reader::test_a_live_home_bind_with_the_marker_is_refused",
    ),
    "_g9_replay_event reader_code bind row": (
        "READER_CODE_LIVE",
        "test_posed_event_reader::test_a_marked_bind_row_replayed_on_the_live_home_is_refused",
    ),
    "_g9_restore_carriers reader_code carrier": (
        "READER_CODE_LIVE",
        "test_posed_event_reader::test_a_saved_marked_carrier_is_refused_alone_on_the_live_home",
    ),
    # grid review folds (Dec 21, reviewer D item 3, E8): carry never keeps a grid reader on the
    # live home; the lake red (rb30) reads the shared guard end to end
    "answer_grid_task carry": (
        "GRID_CARRY_LIVE",
        "test_grid_held_rebind::test_rb29_carry_is_refused_on_the_live_home_and_nothing_is_kept",
    ),
    # dated 2026-12-21 (reviewer C2, PR 102): four sites PR 102 added, each with its live red
    "Brain.__init__ port on the live home": (  # P3 amendment 2026-12-15 (A+B)
        "MULTI_PROBLEM_PORT_LIVE",
        "test_g3_n39_served_port::test_a_live_home_refuses_the_port",
    ),
    "_g9_door admit feed column": (  # F5 lift lens A4/B6: the door takes caller columns
        "FEED_COLUMN_LIVE",
        "test_g3_f5_feed_law::test_f5_the_door_refuses_a_non_zero_column_on_the_live_home",
    ),
    "_g9_exam_copy_home": (  # N39 B3: a marker on the live home is no exam copy
        "SERVED_PORT_EXAM_COPY",
        "test_g3_n39_served_port::test_c2_an_exam_copy_marker_on_the_live_home_is_no_exam_copy",
    ),
    "_g9_refuse_live_feed_columns boot scan": (  # F5 lift condition 5 + lens A4
        "FEED_COLUMN_LIVE",
        "test_g3_f5_feed_law::test_f5_the_boot_scan_reads_door_admitted_columns_not_only_binding_tables",
    ),
    "_posed_answer chat line": (  # row P11b: a chat line that names a posed problem
        "CHAT_POSED_LIVE",
        "test_posed_chat_answer::test_chat_reads_no_posed_reader_on_the_live_home",
    ),
    "change_reservoir join or leave": (  # T117a: the first live join is Luan's
        "RESERVOIR_CHANGE_LIVE",
        "test_structure_roll_forward::test_the_step_never_runs_on_the_live_home",
    ),
    # dated 2026-12-28 (G10 set grant): its first case is the live home
    "_g9_door grant": (
        "GRANT_LIVE_HOME",
        "test_g10_set_grant::test_6_a_refused_gift_has_its_own_name_and_changes_nothing",
    ),
    "_g9_set_offer pose with pick_sets": (
        "PICK_SETS_LIVE",
        "test_g10_set_grant::test_the_live_home_takes_no_pose_with_the_setting",
    ),
    # dated 2026-12-28 (G5 correction rule, item step): no live caller yet
    "correct_posed entry": (
        "CORRECT_LIVE",
        "test_g5_correction::test_what_is_refused_by_name_before_anything_is_written",
    ),
    # 2026-12-28 (G9 path arms): three sites, one refusal name, as reader_code's three
    "_g9_trace_marker path bind": (
        "G9_PATH_LIVE",
        "test_g9_path_arms::test_the_live_home_refuses_a_changed_path",
    ),
    "_g9_replay_event path bind row": (
        "G9_PATH_LIVE",
        "test_g9_path_arms::test_a_changed_path_replayed_on_the_live_home_is_refused",
    ),
    "_g9_restore_carriers path carrier": (
        "G9_PATH_LIVE",
        "test_g9_path_arms::test_a_saved_changed_path_is_refused_alone_on_the_live_home",
    ),
    "saved_reads_on": (  # 2026-12-28 (row G11): the limited check of saved answers
        "SAVED_READS",
        "test_saved_reads::test_the_live_home_refuses_the_limited_check",
    ),
    "relearn_posed": (  # 2026-12-28: a refused problem learned again from its journaled lessons
        "RELEARN_LIVE",
        "test_relearn_posed::test_the_live_home_refuses",
    ),
    "_slow_quarter_home": (  # 2026-12-29 (G5): the first live use is Luan's
        "SLOW_QUARTER_LIVE",
        "test_slow_quarter::test_the_live_home_refuses_it",
    ),
    "set_aside": (  # 2026-12-29: a lost problem no longer holds up new ones
        "ASIDE_LIVE",
        "test_set_aside::test_what_is_refused_by_name_writes_nothing",
    ),
}


def test_the_live_predicate_census_is_complete_and_every_red_exists():
    """B condition 1: src reads `_g9_on_live_home` at exactly 30 call sites in engine/brain.py (the
    census's 32 lines name the refusals those sites gate), every refusal text exists in src, and
    every covering red exists as a test function. (growth_loop.py's two reads are pinned in
    test_only_tests_can_switch_the_live_predicate_off.)"""
    import ast
    import importlib
    import pathlib

    src = pathlib.Path(home.__file__).parents[1]
    brain_src = (src / "engine" / "brain.py").read_text(encoding="utf-8")
    calls = [
        n
        for n in ast.walk(ast.parse(brain_src))
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "_g9_on_live_home"
    ]
    # 2026-12-22, landing batch 3: 9 + the grid carry (PR 108) + the SC-012b silenced read (PR 117)
    # + T131's three reader_code refusals (PR 139)
    # RE-PIN dated 2026-12-21 (reviewer C2 on PR 102; needs A+B to sign): 9 -> 13. The four new
    # sites: Brain.__init__ (MULTI_PROBLEM_PORT_LIVE, the port is refused on the live home),
    # _g9_door admit (FEED_COLUMN_LIVE, a non-zero column through the door), _g9_exam_copy_home
    # (a marker on the live home is no exam copy: SERVED_PORT_EXAM_COPY and the limited judge),
    # _g9_refuse_live_feed_columns (FEED_COLUMN_LIVE at boot); each is a census line above with
    # its red. PR 117 also moves this count (to 10): whichever lands second re-measures.
    # 2026-12-22, landing batch 4: both, measured on the merged tree: 14 + PR 102's four = 18.
    # RE-PIN dated 2026-12-27 (needs A+B to sign): 18 + `_posed_answer` = 19.
    # RE-PIN dated 2026-12-28 (needs A+B to sign): 19 + `change_reservoir` = 20.
    # 2026-12-28, G5 correction rule (landing batch 18): + correct_posed (CORRECT_LIVE) = 21.
    # 2026-12-28 (landing batch 18): + G9_PATH_LIVE's three sites (G9 path arms) = 24.
    # RE-PIN dated 2026-12-28 (needs A+B to sign): 24 + `saved_reads_on` = 25.
    # RE-PIN dated 2026-12-28 (needs A+B to sign): 25 + `relearn_posed` = 26.
    # RE-PIN dated 2026-12-28 (A+B signed 12:54Z): 26 + `_g9_door` grant + `_g9_set_offer` = 28.
    # RE-PIN dated 2026-12-29 (A and B signed 02:28Z, 02:25Z): 28 + `set_aside` = 29.
    # RE-PIN dated 2026-12-29 (needs A+B to sign): 29 + `_slow_quarter_home` = 30.
    assert len(calls) == 30, len(calls)
    for refusal, red in LIVE_ONLY_CENSUS.values():
        assert f"{refusal}:" in brain_src, refusal
        mod, fn = red.split("::")
        assert callable(getattr(importlib.import_module(mod), fn)), red


def test_only_tests_can_switch_the_live_predicate_off():
    """B condition 2 (static): outside tests/ the name `_g9_on_live_home` occurs only in
    engine/brain.py, there only as its one def and as `self._g9_on_live_home()` calls (no
    assignment, setattr, getattr-by-string or other mention), and in growth/growth_loop.py as
    exactly two `owner._g9_on_live_home()` reads (2026-12-21, C3), and in growth/pairs_group.py as
    exactly one `brain._g9_on_live_home()` read (2026-12-27); its body reads no environment
    variable and has no switch: persist flag + the one shared guard only."""
    import ast
    import inspect
    import pathlib

    from snn_data_lake.engine.brain import Brain

    root = pathlib.Path(home.__file__).parents[3]
    hits = sorted(
        p.relative_to(root).as_posix()
        for p in root.rglob("*.py")
        if "tests" not in p.relative_to(root).parts[:1]
        and ".git" not in p.parts
        and "_g9_on_live_home" in p.read_text(encoding="utf-8", errors="replace")
    )
    # dated 2026-12-21 (reviewer C3, PR 102): growth_loop.py READS the predicate on its owner at
    # two bind fences (O4_SCOPE_REFUSED in _check_o4_scope, FEED_COLUMN_LIVE in bind_engine); it
    # switches nothing. Pinned below: exactly those two no-arg `owner._g9_on_live_home()` calls
    # and no other mention (no def, assignment, setattr or string spelling).
    # dated 2026-12-27 (reviewer C, the born pairs group): pairs_group.py reads it once, in
    # `grow_pairs` before the first birth (PAIRS_LIVE), because the bind's door refuses only after
    # the births, and a birth row can never be removed. Pinned the same way.
    assert hits == [
        "src/snn_data_lake/engine/brain.py",
        "src/snn_data_lake/growth/growth_loop.py",
        "src/snn_data_lake/growth/pairs_group.py",
    ], hits

    def walk(node, scope, name, reads):
        for c in ast.iter_child_nodes(node):
            inner = [*scope, c.name] if isinstance(c, (ast.FunctionDef, ast.ClassDef)) else scope
            if (
                isinstance(c, ast.Call)
                and isinstance(c.func, ast.Attribute)
                and c.func.attr == "_g9_on_live_home"
            ):
                ok = isinstance(c.func.value, ast.Name) and c.func.value.id == name
                reads.append((".".join(inner), ok and not c.args and not c.keywords))
            walk(c, inner, name, reads)

    for hit, name, expected in (
        (hits[1], "owner", ["CanonicalGrowthAdapter.bind_engine", "_check_o4_scope"]),
        (hits[2], "brain", ["grow_pairs"]),
    ):
        src, reads = (root / hit).read_text(encoding="utf-8"), []
        walk(ast.parse(src), [], name, reads)
        assert sorted(reads) == [(where, True) for where in expected], reads
        assert src.count("_g9_on_live_home") == len(reads)  # no other mention
    brain_src = (root / hits[0]).read_text(encoding="utf-8")
    tree = ast.parse(brain_src)
    defs = [
        n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "_g9_on_live_home"
    ]
    attrs = [
        n for n in ast.walk(tree) if isinstance(n, ast.Attribute) and n.attr == "_g9_on_live_home"
    ]
    calls = {
        id(n.func)
        for n in ast.walk(tree)
        if isinstance(n, ast.Call)
        and isinstance(n.func, ast.Attribute)
        and n.func.attr == "_g9_on_live_home"
        and isinstance(n.func.value, ast.Name)
        and n.func.value.id == "self"
        and not n.args
    }
    assert len(defs) == 1 and all(id(a) in calls for a in attrs), "a non-call use of the predicate"
    assert brain_src.count("_g9_on_live_home") == len(defs) + len(attrs)  # no string spelling
    body = inspect.getsource(Brain._g9_on_live_home)
    assert "environ" not in body and "getenv" not in body
    names = {
        n.id for n in ast.walk(ast.parse(inspect.cleandoc("\n" + body))) if isinstance(n, ast.Name)
    }
    # dated 2026-12-11 (B MEDIUM): + the OS-profile check (os.path.join, _os_profile_dir, where)
    allowed = {
        "self",
        "assert_not_live_home",
        "home",
        "Exception",
        "os",
        "where",
        "_os_profile_dir",
    }
    assert names <= allowed, names
    from snn_data_lake.engine.brain import _os_profile_dir

    prof = inspect.getsource(_os_profile_dir)
    assert "environ" not in prof and "getenv" not in prof and "expanduser" not in prof


def test_a_decoy_home_env_does_not_switch_the_live_predicate_off(tmp_path, monkeypatch):
    """B MEDIUM (2026-12-11 23:09Z, owed before the first live restart): `_default_live_home` reads
    expanduser("~"), so a decoy HOME/USERPROFILE with NORD_HOME at the REAL live home made the
    predicate read "not live". The OS-resolved profile (never the environment) is checked too.
    Planted: the OS profile is a temp dir P (the real one is never touched); HOME/USERPROFILE point
    at a decoy D; NORD_HOME = P/.snn_data_lake. The predicate must read True."""
    import types

    from snn_data_lake.engine import brain as brain_mod
    from snn_data_lake.engine.brain import Brain

    real, decoy = tmp_path / "profile", tmp_path / "decoy"
    (real / ".snn_data_lake").mkdir(parents=True)
    decoy.mkdir()
    for var in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(var, str(decoy))
    monkeypatch.setenv("NORD_HOME", str(real / ".snn_data_lake"))
    monkeypatch.setattr(brain_mod, "_os_profile_dir", lambda: str(real))
    stub = types.SimpleNamespace(_persist=True)
    assert Brain._g9_on_live_home(stub) is True
    # control: NORD_HOME on a scratch sibling reads not-live under the same decoy
    (tmp_path / "scratch").mkdir()
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "scratch"))
    assert Brain._g9_on_live_home(stub) is False


def test_the_os_profile_ignores_the_home_environment(monkeypatch, tmp_path):
    """The OS profile resolver reads the account database (pwd) / the shell's known folder, never
    HOME or USERPROFILE."""
    from snn_data_lake.engine.brain import _os_profile_dir

    before = _os_profile_dir()
    for var in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(var, str(tmp_path))
    assert _os_profile_dir() == before != str(tmp_path)
