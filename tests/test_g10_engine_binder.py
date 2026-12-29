"""G10 engine binder: real sealed sittings (three processes) on copies of a throwaway brain home."""

import json
import os
from pathlib import Path

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_arms as ga
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import taught_problems as tp
from tests.test_engine_generation import TeachArm  # the engine driver's own fixture arm

SEED = 9900  # the exposed fixture seed the engine driver's own tests use; not a claimed seed
NAME = "readout.learning_rate"
INITIAL = {NAME: 0.1, "selfbuild.select_lr": 0.02, "selfbuild.step_size": 0.05}
# pinned to the eleven pre-compose ids (g2 2.19.7 item 7): IDS[5] must stay what TRAIN(1) teaches
IDS = sorted(
    ("i.S0C0", "i.S1C0", "i.S0C1", "i.S1C1", "c1d", "ac1d", "ii.xor", "ii.twin", "aii", "U", "U_S")
)
assert set(IDS) <= set(tp.PROBLEMS)
assert len(IDS) >= 7


def TRAIN(g):
    return [IDS[4 + g]]


@pytest.fixture
def root(monkeypatch):
    from snn_data_lake.substrate import home as H

    for k, v in ga.FIXTURE_RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)
    with H.throwaway_home() as d:
        yield Path(d)


def _engine(root, **kw):
    kw = {
        "bind": TeachArm,
        "B": 400,
        "G": 100,
        "teach_ticks": 1,
        "wake_ticks": 3,
        "sleep_ticks": 3,
        "fresh_process": False,
        "settings": dict(INITIAL),
        "apply_settings": gb.HOOK,
        **kw,
    }
    return eg.carried_lake_engine(root / "arm", SEED, "CARRIED", **kw)


def _cap(pid):
    return 2 * tp.STABLE * len(tp.PROBLEMS[pid].items(SEED, "teach"))


def _binder(e, root, keep, exam, **kw):
    cap = max(_cap(p) for p in IDS[:4])
    return gb.EngineBinder(e, root / "scores", "LOOP:t", TRAIN, keep, exam, cap, INITIAL, **kw)


def test_exam_before_the_decision_then_keep_and_an_aa_read_on_fresh_copies(root, monkeypatch):
    read = se.read_scores  # red (T6b P): neither the scorer's row nor the receipt can set the count

    def forged(*a, **k):
        return [dict(r, units_admitted=7, units_retired=7) for r in read(*a, **k)]

    monkeypatch.setattr(se, "read_scores", forged)
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        assert gb.recorded(e.home(0)) == INITIAL  # the initial values are the record's first rows
        assert b.n40_path is None
        b.begin(INITIAL, 0)
        # reviewer D: a fixture pose is told apart from N40 (no digest, and not on the N40 path)
        assert b.n40_path is False and b.gen0_population_digest is None
        home = eg.home_digest(e.home(0))
        after = dict(INITIAL, **{NAME: 0.2})
        kept = b.keep(INITIAL, after, 0)
        diff = b.aa_read(INITIAL, 0)
        cost = b.cost(after, 0)  # the exam sat at begin, whatever was decided since
        assert eg.home_digest(e.home(0)) == home  # sittings and forks never touch the arm's home
        assert not list(e.root.glob(".exam-*")) + list(e.root.glob(".sit-*"))  # copies discarded
        # red: once decision 0 is in the arm's record, a new exam copy is refused
        sb.record_setting(
            {"kind": "setting", "target": NAME, "value": 0.2}, 0.1, 0, "LOOP", str(b.archive)
        )
        with pytest.raises(gb.BinderRefused, match="later decision"):
            b._sit_exam(0, INITIAL)
    assert kept is False and diff == 0  # the hook applies nothing: both sides tie
    assert gb.aa_margin([diff]) == 0.0
    roles = [(r["role"], r["problem"]) for r in b.sittings]
    assert roles == [
        ("exam", IDS[1]),
        ("keep-before", IDS[0]),
        ("keep-after", IDS[0]),
        ("aa-before", IDS[0]),
        ("aa-after", IDS[0]),
    ]
    exam = b.sittings[0]
    assert exam["trained_under"] == exam["examined_under"] == INITIAL and exam["taught"] > 0
    assert [r["settings_from"] for r in b.sittings] == ["record"] + ["argument"] * 4
    assert 0 < cost <= b.cap and all(r["examinee_children"] == 0 for r in b.sittings)
    assert [r["problem"] for r in b.training] == [IDS[4]]  # generation 0 taught its TRAIN problem
    assert [(f["kind"], f["side"]) for f in b.forks] == [
        ("keep", "before"),
        ("keep", "after"),
        ("aa", "before"),
        ("aa", "after"),
    ]
    assert len({str(f["ticks"]) for f in b.forks}) == 1 and b.forks[0]["ticks"]
    assert [d["kind"] for d in b.decisions] == ["keep", "aa"]
    rows = se.read_scores(root / "scores")
    assert len(rows) == 10 and not se.void_sittings(rows)
    # T6b P: each sitting row carries the driver's count; 0 BY CONSTRUCTION (no grower in a sitting)
    for r in b.sittings:
        got = (r["units_admitted"], r["units_retired"], r["units_unmatched"])
        assert got == (0, 0, 0) and all(type(x) is int for x in got)
        assert r["units_admitted_basis"] == gb.BASIS_NOT_SHOWN


def test_the_margin_decides_a_keep(root):
    with _engine(root) as e:
        b = _binder(e, root, None, None, margin=2.0)
        b._ran = 0

        # 2026-12-15: keep takes the examinee's raw (returncode, stdout, stderr) from sit since
        # e99b80a6f, so the binder scores from its own sittings: stub one sitting per side.
        def fake_keep(g, problems, before, after, sit, mini):
            for settings in (before, after):
                sit(None, settings, "q", ())
            return {"fork": {}}

        def fake_sit(role, g, problem, copy, settings, raw=None):
            raw.update(returncode=0, stderr="")
            return {"presentations": settings.get("p", 10), "solved": settings.get("s", True)}

        e.keep, b._sit = fake_keep, fake_sit
        b._problems = {"train": lambda g: [], "keep": lambda g: []}
        assert b.keep({}, {"p": 7, "s": True}, 0) is True
        assert (
            b.keep({}, {"p": 8, "s": True}, 0) is False
        )  # a gain of exactly the margin is not kept
        assert b.keep({}, {"p": 1, "s": False}, 0) is False  # fewer solved is never kept
        with pytest.raises(gb.BinderRefused, match="no single keep decision"):
            b.redraw_read({}, {"p": 7, "s": True}, 0)
        b.decisions[:] = b.decisions[:1]  # generation 0's one decision: kept
        b._problems["redraw"] = lambda g: []
        assert b.redraw_read({}, {"p": 7, "s": True}, 0) is False  # the redraw agrees
        assert b.redraw_read({}, {"p": 9, "s": True}, 0) is True  # the redraw reverses it


def test_red_refusals(root, monkeypatch):
    with _engine(root) as e:
        with pytest.raises(se.Unsealed, match="disjoint"):
            gb.EngineBinder(e, e.root / "scores", "t", None, None, None, 1, INITIAL)
        b = _binder(e, root, lambda g: ["ii.twin"], None)
        with pytest.raises(gb.BinderRefused, match="asked after"):
            b.begin(INITIAL, 1)
        with pytest.raises(gb.BinderRefused, match="not begun"):
            b.keep(INITIAL, INITIAL, 0)
        with pytest.raises(gb.BinderRefused, match="not sat before"):
            b.cost(INITIAL, 0)
        # red (reviewer B): a candidate written to the record with no verdict voids the seed
        cand = {"kind": "setting", "target": NAME, "value": 0.2}
        sb.record_setting(cand, 0.1, 0, "LOOP", str(b.archive))
        rows = sb.fold_settings(str(b.archive))[1]
        assert [r["after"] for r in gb.unjudged(rows, {})] == [0.2]
        assert gb.unjudged(rows, {0: True}) == []  # judged and kept
        assert gb.unjudged(rows, {0: False}) != []  # rejected but never written back
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 0)
        sb.record_setting(dict(cand, value=0.1), 0.2, 0, "revert", str(b.archive))
        rows = sb.fold_settings(str(b.archive))[1]
        assert gb.unjudged(rows, {0: False}) == [] and gb.unjudged(rows, {0: True}) != []
        b._ids("keep", 0)
        with pytest.raises(gb.BinderRefused, match="already used"):
            b._ids("keep", 1)
        with pytest.raises(gb.BinderRefused, match="not a setting"):
            gb.apply_recorded(None, {"growth.k_max": 3})
        # red: an exam sitting whose command line disagrees with the home's own record is refused
        monkeypatch.setenv("NORD_HOME", str(e.home(0)))
        with pytest.raises(gb.BinderRefused, match="differ from the home's own record"):
            gb.apply_recorded(None, {gb.FROM_RECORD: True, **dict(INITIAL, **{NAME: 0.2})})
    # its own root: a second engine on the first root's arm is refused by design
    # (3ed439bac, a harness is written only by a new run), which would hide the
    # hook refusal this red is for
    other = root / "hook"
    with pytest.raises(gb.BinderRefused, match="hook"):
        with _engine(other, apply_settings="tests.test_engine_generation:_note_settings") as e:
            gb.EngineBinder(e, other / "scores", "t", None, None, None, 1, INITIAL)


def test_each_generation_and_fork_carries_its_price(root):
    """G10 E6.1 (design 7 B3): one price row per generation, fork and sitting CPU, peak memory."""
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[g]], lambda g: [IDS[2 + g]])
        b.begin(INITIAL, 0)
        home = eg.home_digest(e.home(0))
        live = b.live_read(dict(INITIAL, **{NAME: 0.02}), dict(INITIAL, **{NAME: 0.2}), 0)
        assert eg.home_digest(e.home(0)) == home
        b.begin(INITIAL, 1)
    assert [r["generation"] for r in b.prices] == [0, 1]
    for r in b.prices:
        for k in (
            "train_wall_s",
            "train_cpu_s",
            "exam_wall_s",
            "copy_and_two_hashes_s",
            "home_bytes",
        ):
            assert r[k] > 0, k
        assert r["ticks"] == 6 and r["tick_cpu_s"] >= r["replay_cpu_s"] >= 0  # 3 wake + 3 sleep
        assert r["peak_rss"] > 10**6 and r["replay_asked"] >= r["replay_steps"] >= 0
    assert live["kind"] == "live" and set(live["cost"]) == {"before", "after"}
    assert [f["kind"] for f in b.forks] == ["live", "live"] and all(f["cpu_s"] > 0 for f in b.forks)
    assert all(s["examinee_peak_rss"] > 10**6 and s["wall_s"] > 0 for s in b.sittings)
    assert b.verdicts() == {}  # a live comparison writes no verdict


def test_an_e8_sitting_is_the_same_on_two_fresh_homes_and_one_per_binder(root):
    """N35.7's red: the same (seed, world, problem) on a fresh home gives an identical row."""
    rows = []
    for name in ("one", "two"):
        with _engine(root / name) as e:
            b = _binder(e, root / name, lambda g: [], lambda g: [])
            rows.append(b.fresh_home(IDS[1], INITIAL)())
            assert b.training == [] and rows[-1]["role"] == "e8"
            with pytest.raises(gb.BinderRefused, match="a home of its own"):
                b.fresh_home(IDS[2], INITIAL)
    keys = ("problem", "presentations", "solved", "taught", "ticks", "units_admitted")
    assert {k: rows[0][k] for k in keys} == {k: rows[1][k] for k in keys}


def test_red_a_dead_examinee_is_no_unsolved_e8_sitting(root, monkeypatch):
    """Reviewer E, PR 277: a dead examinee's row is closed at the cap; it is a fault."""
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [], lambda g: [])
        sit = b.fresh_home(IDS[1], INITIAL)
        dies = ["-c", "import sys; sys.stdin.readline(); sys.exit(7)"]
        argv = e.examinee_argv
        monkeypatch.setattr(e, "examinee_argv", lambda *a: [argv(*a)[0], *dies])
        with pytest.raises(eg.EngineRefused, match="examinee crashed"):
            sit()


def test_red_a_dead_examinee_is_no_unsolved_exam_sitting(root, monkeypatch):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [], lambda g: [IDS[1]])
        dies = ["-c", "import sys; sys.stdin.readline(); sys.exit(7)"]
        argv = e.examinee_argv
        monkeypatch.setattr(e, "examinee_argv", lambda *a: [argv(*a)[0], *dies])
        with pytest.raises(eg.EngineRefused, match="examinee crashed"):
            b.begin(INITIAL, 0)


def test_run_arm_drives_generations_through_the_engine_binder(root):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[g]], lambda g: [IDS[2 + g]])
        rows = ga.run_arm("LOOP", 2, b, str(b.archive), INITIAL, 2.0, 7)
    assert [r["id"] is None for r in rows] == [False, True]  # the last generation makes no decision
    assert rows[0]["kept"] is b.decisions[0]["kept"] and rows[1]["values"] == rows[0]["values"]
    assert len(e.receipts) == 2  # one engine generation per arm generation
    assert [r["role"] for r in b.sittings] == ["exam", "keep-before", "keep-after", "exam"]
    assert [r["problem"] for r in b.training] == IDS[4:6] and len(b.forks) == 2


def test_red_a_sitting_that_touches_the_carried_home_is_refused(root, monkeypatch):
    """Prereg red 13 (dated 2026-12-05): a sitting is taught on a COPY and the carried home is
    byte-identical after it. Planted: the binder's sitting hands the examinee the arm's own home;
    the engine's exam-copy guard (the one mechanism) refuses it."""
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        b.begin(INITIAL, 0)  # as built: the exam sat on a copy, no refusal
        argv = e.examinee_argv
        monkeypatch.setattr(e, "examinee_argv", lambda copy, settings: argv(e.home(0), settings))
        with pytest.raises(eg.EngineRefused, match="changed during an exam sitting"):
            with e.exam_copy(0) as copy:
                b._sit("exam", 0, IDS[2], copy, {gb.FROM_RECORD: True, **INITIAL})


def test_red_a_void_engine_seed_is_refused_at_the_next_generation(root):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        e.void = {"kind": "taught_refusal", "rolled_back": False}
        with pytest.raises(gb.BinderRefused, match="SEED VOID: taught_refusal not rolled back"):
            b.begin(INITIAL, 0)


def test_train_ids_resolve_through_the_generator(root, monkeypatch):
    from snn_data_lake.readout import problem_generator_pure as pg

    seen = []
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [], lambda g: [])
        b._problems["train"] = lambda g: ["gen.sep4.v1.w0.i0"]
        monkeypatch.setattr(e, "bind", lambda ixn, problem, seed: seen.append(problem.id))
        monkeypatch.setattr(e, "runner", lambda arm, _x: {"solved": True})
        b.begin(INITIAL, 0)
    assert seen == ["gen.sep4.v1.w0.i0"] and pg.is_generated(seen[0])


# ---- T6b piece P (g10-t6b-in-sitting-growth-DESIGN-1215.md sec 4): units_admitted ----
PID = "gen.cap4r.v1.w100.i1"


def _lake(root):
    from snn_data_lake.growth.learning_progress import GoalStore

    copy = root / "copy"
    copy.mkdir()
    store = GoalStore(str(copy / gb.LAKE))
    store.append_event({"kind": "problem", "problem_id": "old", "seq": 0, "op": "open"})
    return copy, store


def _birth(uid, pid=PID, **drop):
    from snn_data_lake.growth.grower import TAUGHT_BIRTH_FIELDS

    row = {"kind": "unit", "problem_id": pid, **{f: 0 for f in TAUGHT_BIRTH_FIELDS}}
    row["unit_id"] = uid
    return {k: v for k, v in row.items() if k not in drop}


def _spend(units, pid=PID):
    return {
        "kind": "problem",
        "problem_id": pid,
        "seq": 1,
        "op": "spend",
        "units": units,
        "evals": 1,
    }


def test_units_admitted_counts_paid_births_of_the_sitting_problem_only(root):
    from snn_data_lake.growth.grower import PERCEPT_PROBLEM

    copy, store = _lake(root)
    store.append_event(_birth(0))  # before the baseline: not this sitting's
    store.append_event(_spend(1))
    base = gb.lake_baseline(copy)
    assert gb.units_admitted(copy, PID, base) == {
        "units_admitted": 0,
        "units_unmatched": 0,
        "units_retired": 0,
        "units_admitted_basis": gb.BASIS_NOT_SHOWN,
    }
    for row in (
        _birth(1),
        _birth(2),
        _birth(2),  # the same unit_id twice is one unit
        _birth(3, pid="other"),  # another problem's birth
        _birth(4, pid=PERCEPT_PROBLEM),
        _birth(5, sign=None),  # lacks a birth field
        _spend(2),
        _spend(5, pid="other"),  # another problem's spend pays for nothing here
        _spend(5, pid=PERCEPT_PROBLEM),
        {"kind": "unit_retire", "problem_id": PID, "unit_id": 1},
    ):
        store.append_event(row)
    assert gb.units_admitted(copy, PID, base) == {
        "units_admitted": 2,
        "units_unmatched": 0,
        "units_retired": 1,  # recorded beside, never subtracted
        "units_admitted_basis": gb.BASIS_NOT_SHOWN,
    }
    assert gb.units_admitted(copy, PERCEPT_PROBLEM, base)["units_admitted"] == 0


def test_births_beyond_the_units_paid_are_unmatched(root):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    for row in (_birth(1), _birth(2), _birth(3), _spend(2)):
        store.append_event(row)
    got = gb.units_admitted(copy, PID, base)
    assert (got["units_admitted"], got["units_unmatched"]) == (2, 1)


@pytest.mark.parametrize("units", [-1, True, 1.0])
def test_red_a_malformed_spend_row_refuses(root, units):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    store.append_event(_birth(1))
    store.append_event(_spend(units))
    with pytest.raises(gb.BinderRefused, match="malformed spend row"):
        gb.units_admitted(copy, PID, base)


def test_red_a_taught_refusal_not_rolled_back_voids_the_sitting(root):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    store.append_event({"kind": "taught_refusal", "problem_id": PID, "rolled_back": False})
    with pytest.raises(gb.BinderRefused, match="SEED VOID"):
        gb.units_admitted(copy, PID, base)


def test_red_a_planted_birth_with_no_spend_row_is_not_counted(root):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    store.append_event(_birth(9))
    got = gb.units_admitted(copy, PID, base)
    assert got["units_admitted"] == 0 and got["units_unmatched"] == 1


def test_red_a_rewritten_or_missing_lake_refuses_and_is_never_zero(root):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    path = copy / gb.LAKE
    data = bytearray(path.read_bytes())
    data[-1] ^= 1
    path.write_bytes(bytes(data))
    with pytest.raises(gb.BinderRefused, match="pre-sitting lake changed"):
        gb.units_admitted(copy, PID, base)
    path.unlink()
    with pytest.raises(gb.BinderRefused, match="unreadable"):
        gb.units_admitted(copy, PID, base)
    with pytest.raises(gb.BinderRefused, match="unreadable"):
        gb.lake_baseline(copy)


def test_red_a_dense_capacity_id_refuses_while_t6b_is_not_shown(root, monkeypatch):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: ["gen.cap4d.v1.w0.i0"], None)
        with pytest.raises(gb.BinderRefused, match="waits on T6b"):
            b._ids("keep", 0)
        monkeypatch.setattr(gb, "T6B_SHOWN", True)
        assert b._ids("keep", 0) == ["gen.cap4d.v1.w0.i0"]


def test_begin_hands_a_taught_pose_the_grower_ledger(root, monkeypatch):
    """T6b design sec 4: begin passed ledger=None, which _run_taught refuses for a TaughtPose."""
    seen, mine = [], object()
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [], lambda g: [])
        monkeypatch.setattr(e, "_bind_arg", eg.TaughtPose(lambda *a: {}))
        monkeypatch.setattr(e, "make_ledger", lambda g: mine)
        monkeypatch.setattr(e, "bind", lambda ixn, problem, seed: problem.id)
        monkeypatch.setattr(e, "runner", lambda arm, ledger: seen.append(ledger) or {})
        b.begin(INITIAL, 0)
    assert seen == [mine]


def test_a_forked_generation_resolves_a_generated_train_id(root, monkeypatch):
    """T6b design sec 4: fork_generation read tp.PROBLEMS[pid]: a generated id raised KeyError."""
    seen = []
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [], lambda g: [])
        b.begin(INITIAL, 0)
        monkeypatch.setattr(eg.CarriedLakeEngine, "runner", lambda self, arm, _x: {"solved": True})
        monkeypatch.setattr(e, "_bind_arg", lambda ixn, problem, seed: seen.append(problem.id))
        with e.exam_copy(0) as copy:
            e.fork_generation(copy, None, [("gen.sep4.v1.w0.i0", SEED)])
    assert seen == ["gen.sep4.v1.w0.i0"]


# ---- N38.4 witness (G3 rate-path design r1 F3, 2026-12-15): examinee_reader_lr ----
DENSE = "gen.cap4d.v1.w0.i0"


def test_red_reader_rate_witness_must_equal_the_rate_in_force():
    on = {
        NAME: 0.1 + 0.2
    }  # a non-terminating value: equality is exact float64, as through JSON and argv
    assert gb.check_reader_rate(IDS[0], on, {}) is False  # an older examinee on a taught id
    assert gb.check_reader_rate(IDS[0], {}, {gb.WITNESS: None}) is True
    assert gb.check_reader_rate(IDS[0], on, {gb.WITNESS: 0.1 + 0.2}) is True
    assert gb.check_reader_rate(DENSE, on, {gb.WITNESS: 0.30000000000000004}) is True
    for bad in (0.3, None, True, "0.3", float("nan"), 1):
        for pid in (IDS[0], DENSE):
            with pytest.raises(gb.BinderRefused, match="SEED VOID: .*rate in force"):
                gb.check_reader_rate(pid, on, {gb.WITNESS: bad})
    with pytest.raises(gb.BinderRefused, match="rate in force is None"):
        gb.check_reader_rate(IDS[0], {}, {gb.WITNESS: 0.1})  # a bound rate nobody set
    with pytest.raises(gb.BinderRefused, match="no examinee_reader_lr"):
        gb.check_reader_rate(DENSE, on, {})
    with pytest.raises(gb.BinderRefused, match="no examinee_reader_lr"):
        gb.check_reader_rate(IDS[0], on, {}, witnessed=True)  # no mixed examinees in one run
    with pytest.raises(gb.BinderRefused, match="dense capacity sitting without"):
        gb.check_reader_rate(DENSE, {}, {gb.WITNESS: None})
    with pytest.raises(gb.BinderRefused, match="dense capacity sitting without"):
        gb.check_reader_rate(DENSE, {NAME: None}, {})
    with pytest.raises(gb.BinderRefused, match="no examinee_reader_lr"):
        gb.check_reader_rate(IDS[0], {}, {}, witnessed=True)  # mixed examinees with no rate set too
    with pytest.raises(gb.BinderRefused, match="held 1,"):
        gb.check_reader_rate(IDS[0], {NAME: 1.0}, {gb.WITNESS: 1})  # an int is not the float sent


def _witnessing(monkeypatch, value):
    """The examinee writes `value` as the witness on its OWN stderr receipt line; the driver's
    receipt is a different dict and is never read for it."""
    admin = se.administer

    def examinee(*a, raw=None, **k):
        out = admin(*a, raw=raw, **k)
        lines = raw["stderr"].splitlines()
        last = max(i for i, ln in enumerate(lines) if ln.startswith(eg.RECEIPT_PREFIX))
        got = json.loads(lines[last][len(eg.RECEIPT_PREFIX) :])
        lines[last] = eg.RECEIPT_PREFIX + json.dumps(dict(got, **{gb.WITNESS: value}))
        raw["stderr"] = "\n".join(lines) + "\n"
        return out

    monkeypatch.setattr(se, "administer", examinee)


def test_a_sitting_whose_examinee_held_the_rate_in_force_passes(root, monkeypatch):
    _witnessing(monkeypatch, INITIAL[NAME])
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        b.begin(INITIAL, 0)
        assert b._witnessed and b.void is None and len(b.sittings) == 1


def test_red_a_sitting_whose_reader_held_another_rate_voids_the_seed(root, monkeypatch):
    _witnessing(monkeypatch, 0.3)
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        with pytest.raises(gb.BinderRefused, match="SEED VOID: .*rate in force"):
            b.begin(INITIAL, 0)
        assert b.sittings == [] and b.void
        for call in (
            lambda: b.begin(INITIAL, 0),  # the same generation again: not a silent return
            lambda: b.begin(INITIAL, 1),  # durable: no later generation runs on a voided seed
            lambda: b.cost(INITIAL, 0),
            lambda: b.aa_read(INITIAL, 0),
        ):
            with pytest.raises(gb.BinderRefused, match="SEED VOID"):
                call()


def test_red_a_keep_sitting_with_a_wrong_witness_voids_the_seed(root, monkeypatch):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        b.begin(INITIAL, 0)  # no witness: an older examinee, passes
        _witnessing(monkeypatch, 0.3)
        with pytest.raises(gb.BinderRefused, match="SEED VOID: .*rate in force"):
            b.keep(INITIAL, dict(INITIAL, **{NAME: 0.2}), 0)
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 1)


def test_red_an_unparseable_examinee_receipt_voids_the_seed(root, monkeypatch):
    admin = se.administer

    def garbled(*a, raw=None, **k):
        out = admin(*a, raw=raw, **k)
        raw["stderr"] = raw["stderr"].replace(eg.RECEIPT_PREFIX + "{", eg.RECEIPT_PREFIX + "{{")
        return out

    monkeypatch.setattr(se, "administer", garbled)
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            b.begin(INITIAL, 0)
        assert b.void


def test_red_a_cap4d_sitting_off_the_menu_refuses_before_anything_binds():
    gb.check_cap4d_menu(DENSE, {NAME: 0.2, "selfbuild.step_size": 0.1, gb.FROM_RECORD: True})
    gb.check_cap4d_menu(
        IDS[0], {NAME: True, "growth.batch_size": 4}
    )  # not a dense id: not this rule
    with pytest.raises(gb.BinderRefused, match="off the cap4d menu: \\['growth.batch_size'\\]"):
        gb.check_cap4d_menu(DENSE, {NAME: 0.2, "growth.batch_size": 4})
    for bad in (True, 1, None, "0.2"):
        with pytest.raises(gb.BinderRefused, match="must be a float"):
            gb.check_cap4d_menu(DENSE, {NAME: bad})


# ---- G3 (m) served sitting adopted by G10 (2026-12-15): argv, job HMAC, growth_evals, m_r ----
def _served_self(**kw):
    """A binder's state without an engine run: `_sit` reads only these (real sittings need G3's
    served examinee, whose fixture lives in test_g3_served_sitting)."""
    import os
    import types

    engine = types.SimpleNamespace(
        seed=SEED,
        teach_ticks=2,
        examinee_argv=lambda copy, settings: ["examinee", str(copy)],
        scorer_homes=lambda: [],
    )
    base = dict(
        engine=engine,
        store="unused",
        tag="LOOP:t",
        cap=10,
        served_pose=gb.SERVED_POSE,
        _job_key=os.urandom(32),
        _admission=(K0, CLAIM),
        _admission_log=_key_log(K0, CLAIM),
        _witnessed=False,
        void=None,
        sittings=[],
        growth_evals={"selection": 0, "exam": 0},
        _start_rate=0.2,  # N40.6 item 4: the rate the binder started at (ON)
        _train_rate={0: 0.2},  # generation 0's TRAIN ran at ON's rate
        _port_rule_lr=gb._UNPINNED,  # no N40 founder here: generation 0's EXAM pins it
    )
    me = types.SimpleNamespace(**{**base, **kw})
    me._frozen = types.MethodType(gb.EngineBinder._frozen, me)
    me._check_rates = types.MethodType(gb.EngineBinder._check_rates, me)
    return me


def _serve(monkeypatch, receipt_of, rc=0):
    """administer stub: the examinee's stderr receipt is `receipt_of(job, argv)`; argv is kept."""
    seen = {}

    def administer(store, homes, job, argv, raw=None):
        seen.update(job=job, argv=list(argv))
        line = eg.RECEIPT_PREFIX + json.dumps(receipt_of(job, argv))
        raw.update(returncode=rc, stderr=line + "\n")
        return 3, {"rows": 1, "head": "h", "examinee_cpu_s": 0.5}

    monkeypatch.setattr(se, "administer", administer)
    monkeypatch.setattr(se, "read_scores", lambda *a, **k: [{"taught": 3, "presentations": 9}])
    monkeypatch.setattr(gb, "lake_baseline", lambda copy: (0, "", 0))
    monkeypatch.setattr(
        gb,
        "units_admitted",
        lambda copy, problem, base: {"units_admitted": 4, "units_unmatched": 0, "units_retired": 0},
    )
    return seen


ON = {NAME: 0.2, gb.FROM_RECORD: True}


K0, CLAIM = bytes(32), (9500, 9614)  # N39 test values (HMAC range 9500-9599): never a run's
ADMISSION_GOLDEN = 9521  # N37.2 formula at K0, DENSE, CLAIM (pinned at build)


_KEY_DIR = None


def _key_log(key, claim):
    """A run log holding K's sha256 line (N39.4 item 3), as RunAdmission writes it; one temp dir per
    session, removed at exit."""
    import atexit
    import hashlib
    import shutil
    import tempfile

    global _KEY_DIR
    if _KEY_DIR is None:
        _KEY_DIR = tempfile.mkdtemp(prefix="g10-keylog-")
        atexit.register(shutil.rmtree, _KEY_DIR, True)
    path = os.path.join(_KEY_DIR, f"{hashlib.sha256(key).hexdigest()}-{claim[0]}-{claim[1]}.log")
    with open(path, "w", encoding="ascii") as f:
        f.write(gb.key_line(0, key, claim) + "\n")
    return path


def _good(evals=7, **over):
    def receipt_of(job, argv):
        served = json.loads(argv[-1])
        return {
            "admission_seed": served["admission_seed"],
            "acked": 3,
            "ticks": 6,
            "growth_evals": evals,
            "served_job": served["job"],
            "state": "CLOSED_SERVED",
            "units_admitted": 4,
            "port_control": "C16g, stack OFF",
            "budget_rule": "flat budget (n), not beta",
            gb.WITNESS: 0.2,
            "port_rule_lr": 0.1,  # G3 rate lever: the founder's port rate
            **over,
        }

    return receipt_of


def test_a_served_sitting_sends_the_job_hmac_never_the_key_and_counts_after_the_check(monkeypatch):
    me = _served_self()
    seen = _serve(monkeypatch, _good())
    row = gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    served = json.loads(seen["argv"][-1])
    assert served == {
        "problem_id": DENSE,
        "job": eg.served_job_digest(me._job_key, seen["job"]),
        "pose": gb.SERVED_POSE,
        "admission_seed": gb.admission_seed(K0, DENSE, CLAIM),
    }
    assert seen["argv"][:-1] == ["examinee", "copy"]  # the served JSON is the only addition
    assert row["growth_evals"] == 7 and row["served_state"] == "CLOSED_SERVED"
    assert row["ticks"] == 3 * 2  # growth_evals is never charged to ticks or B (N37.3, G3 R8)
    assert row["units_admitted"] == 4 and row["served_units_admitted"] == 4
    assert me.sittings == [row] and me.void is None
    assert me.growth_evals == {"selection": 0, "exam": 7}
    gb.EngineBinder._sit(me, "keep-after", 0, DENSE, "copy", dict(ON))
    assert me.growth_evals == {
        "selection": 7,
        "exam": 7,
    }  # N37.3a: KEEP growth is selection compute


def test_red_a_served_receipt_for_another_job_or_without_growth_evals_voids(monkeypatch):
    forged = lambda job, argv: {**_good()(job, argv), "served_job": "0" * 64}  # noqa: E731
    for receipt_of in (
        forged,
        _good(evals=None),
        _good(evals=-1),
        _good(evals=True),
        _good(evals=1.0),
    ):
        me = _served_self()
        _serve(monkeypatch, receipt_of)
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
        assert me.sittings == [] and me.void


def test_red_a_served_sitting_that_crashed_or_voided_is_a_seed_void(monkeypatch):
    for rc in (1, eg.EXIT_VOID):
        me = _served_self()
        _serve(monkeypatch, _good(), rc=rc)
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
        assert me.sittings == []


def test_red_a_crossing_in_the_arms_own_exam_is_a_durable_seed_void(monkeypatch):
    """Reviewer C, 2026-12-29: as in `keep`. A plain crash stays the fault it was."""
    from contextlib import nullcontext
    from types import SimpleNamespace as NS

    monkeypatch.setattr(gb, "recorded", lambda copy: {"x": 1})
    for rc, error in ((eg.EXIT_VOID, gb.BinderRefused), (1, eg.EngineRefused)):

        def sit(*a, raw, rc=rc, **k):
            raw.update(returncode=rc, stderr=eg.VOID_PREFIX + "crossed")
            return {}

        me = NS(
            _ids=lambda role, g: ["p"],
            engine=NS(exam_copy=lambda g: nullcontext("copy")),
            _sit=sit,
            void=None,
        )
        with pytest.raises(error, match="SEED VOID: p: crossed" if rc == eg.EXIT_VOID else None):
            gb.EngineBinder._sit_exam(me, 0, {"x": 1})
        assert me.void == ("SEED VOID: p: crossed" if rc == eg.EXIT_VOID else None)


def test_red_a_dense_sitting_without_a_served_pose_refuses_before_the_examinee(monkeypatch):
    seen = _serve(monkeypatch, _good())
    with pytest.raises(gb.BinderRefused, match="needs a served pose"):
        gb.EngineBinder._sit(_served_self(served_pose=None), "exam", 0, DENSE, "copy", dict(ON))
    assert seen == {}


def test_a_taught_sitting_sends_no_served_argument(monkeypatch):
    seen = _serve(monkeypatch, lambda job, argv: {"acked": 3, "ticks": 6, gb.WITNESS: 0.2})
    row = gb.EngineBinder._sit(_served_self(), "exam", 0, IDS[0], "copy", dict(ON))
    assert seen["argv"] == ["examinee", "copy"] and "growth_evals" not in row


def test_pose_m_r_is_the_bound_m_r_at_the_rate_the_door_stamps_and_equal_across_arms():
    """N37.0 condition (b), per-arm parity: one rate gives every arm one m_r."""
    import types

    from snn_data_lake.readout import posed_problem as pp

    labels, seed = ["A", "B"], SEED

    def brain(rate):
        return types.SimpleNamespace(posed_reader_lr=lambda: rate)

    arms = [gb.pose_m_r(brain(0.2), labels, seed) for _ in ("LOOP", "FROZEN", "CHOOSER-SHAM")]
    assert len(set(arms)) == 1 and arms[0] == pp.bound_m_r(labels, seed, 0.2)
    assert gb.pose_m_r(brain(0.3), labels, seed) != arms[0]
    assert gb.pose_m_r(brain(None), labels, seed) == pp.bound_m_r(labels, seed, None)


def test_red_served_labels_state_and_units_must_be_exact(monkeypatch):
    for over in (
        {"port_control": "C16g, stack ON"},
        {"budget_rule": None},
        {"state": "SOLVED"},
        {"units_admitted": True},
        {"units_admitted": 5},  # the lake shows 4 paid and 0 unpaid births on this copy
    ):
        me = _served_self()
        _serve(monkeypatch, _good(**over))
        with pytest.raises(gb.BinderRefused, match="SEED VOID"):
            gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
        assert me.sittings == [] and me.void


def test_the_g10_path_never_charges_growth_evals():
    """N37.3a red (G3 R8): no CHARGE message and no charge of growth_evals on the binder."""
    import inspect

    src = inspect.getsource(gb)
    assert "CHARGE" not in src and ".charge(" not in src


def test_a_real_binder_holds_its_own_32_byte_job_key(root):
    with _engine(root) as e:
        a = _binder(e, root, lambda g: [], lambda g: [], **SERVED_KW)
        b = _binder(e, root, lambda g: [], lambda g: [])
        assert len(a._job_key) == 32 and a._job_key != b._job_key
        assert a.served_pose == gb.SERVED_POSE and b.served_pose is None
        assert a.growth_evals == {"selection": 0, "exam": 0}


SERVED_KW = dict(
    served_pose=gb.SERVED_POSE,
    admission_key=K0,
    admission_claim=CLAIM,
    admission_log=_key_log(K0, CLAIM),
)


def _bind_at(e, root, cap, **kw):
    args = (e, root / "s", "LOOP:t", TRAIN, list, list, cap, INITIAL)
    return gb.EngineBinder(*args, **{**SERVED_KW, **kw})


def test_red_n39_r4_a_presentation_cap_above_the_served_teach_cap_refuses_the_run(root):
    with _engine(root) as e:
        with pytest.raises(gb.BinderRefused, match="R4"):
            _bind_at(e, root, 1601)
        _bind_at(e, root, 1600)  # 1600 = TEACH_CAP_V1 x cap4d's 4 served items: accepted


def test_red_n39_r1_the_binder_refuses_any_other_served_pose_before_any_sitting(root):
    with _engine(root) as e:
        for other in ("test_g3_served_sitting:_served_pose", "m:f"):
            with pytest.raises(gb.BinderRefused, match="R1"):
                _bind_at(e, root, 10, served_pose=other)


def test_red_n39_r7_the_board_claim_holds_every_batch_seed_and_k_is_32_bytes(root):
    with _engine(root) as e:
        bad = (
            (8999, 9100),
            (9500, 9514),
            (9990, 10005),
            (9500.0, 9614),
            [9500, 9614],
            (True, 9614),
        )
        for claim in bad:
            with pytest.raises(gb.BinderRefused, match="R7"):
                _bind_at(e, root, 10, admission_claim=claim)
        _bind_at(
            e, root, 10, admission_claim=(9985, 10000)
        )  # one admission seed: 9985 (+14 = 9999)
        for key in (None, bytes(31), "0" * 32):
            with pytest.raises(gb.BinderRefused, match="32 bytes"):
                _bind_at(e, root, 10, admission_key=key)


def test_n37_2_admission_seed_golden_and_range():
    """N37.2 golden: K = 32 zero bytes, DENSE, [9500, 9600); pinned at build (2026-12-15)."""
    import hashlib
    import hmac

    mac = hmac.new(bytes(32), DENSE.encode("ascii"), hashlib.sha256).digest()
    assert (
        gb.admission_seed(K0, DENSE, CLAIM) == 9500 + int.from_bytes(mac[:8], "big") % 100
    )  # [9500, 9600)
    assert gb.admission_seed(K0, DENSE, CLAIM) == ADMISSION_GOLDEN
    seeds = {gb.admission_seed(K0, f"gen.cap4d.v1.w0.i{i}", CLAIM) for i in range(200)}
    assert min(seeds) >= 9500 and max(seeds) < 9600 and len(seeds) > 1  # + 14 < 9614 = b


def test_red_n39_r5_a_receipt_echoing_another_admission_seed_is_a_seed_void(monkeypatch):
    me = _served_self()
    _serve(monkeypatch, _good(admission_seed=9501))
    with pytest.raises(gb.BinderRefused, match="SEED VOID"):
        gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    assert me.sittings == [] and me.void


@pytest.mark.xfail(
    strict=True,
    raises=gb.BinderRefused,
    reason="BLOCKED (2026-12-15, after the flip joined): the scorer now opens cap4d, but the "
    "served examinee refuses in tp.growth_problem: no C16g PASS is recorded for cap4d (G3 "
    "amendment (l) 4). A child process cannot be monkeypatched; flip when C16G_PASSED names "
    "cap4d's table",
)
def test_n39_c_a_served_keep_runs_end_to_end_through_the_real_pose(root, monkeypatch):
    """N39 (c): a cap4d KEEP pair on a G10 boot seed sits SERVED through the real examinee and the
    real pose (N39), both sides, with the job HMAC, the admission seed echo, the receipt labels
    and the unit count all checked by the binder; growth_evals is tallied as selection, never
    charged."""
    from test_g3_n39_seed_block import G10_SEED

    monkeypatch.setattr(gb, "T6B_SHOWN", True)
    with eg.carried_lake_engine(
        root / "arm",
        G10_SEED,
        "CARRIED",
        **{
            "bind": TeachArm,
            "B": 400,
            "G": 100,
            "teach_ticks": 1,
            "wake_ticks": 3,
            "sleep_ticks": 3,
            "fresh_process": False,
            "settings": dict(INITIAL),
            "apply_settings": gb.HOOK,
        },
    ) as e:
        args = (e, root / "scores", "LOOP:t", lambda g: [], lambda g: [DENSE], lambda g: [], 40)
        b = gb.EngineBinder(*args, INITIAL, **SERVED_KW)
        b.begin(INITIAL, 0)
        b.keep(
            INITIAL, dict(INITIAL, **{"selfbuild.step_size": 0.1}), 0
        )  # plumbing only, not a lever
    assert b.void is None
    rows = [r for r in b.sittings if r["role"].startswith("keep")]
    assert [(r["role"], r["problem"]) for r in rows] == [
        ("keep-before", DENSE),
        ("keep-after", DENSE),
    ]
    for r in rows:
        assert r["served_state"] in gb.SERVED_STATES
        assert type(r["growth_evals"]) is int and r["growth_evals"] >= 0
        assert r["served_units_admitted"] == r["units_admitted"] + r["units_unmatched"]
        assert 0 < r["presentations"] <= b.cap
    assert b.growth_evals == {"selection": sum(r["growth_evals"] for r in rows), "exam": 0}


# ---- N39.4 item 3: the run's admission key K (RunAdmission) ----
def test_run_admission_logs_sha256_k_first_and_shares_k_across_every_binder_of_the_run(tmp_path):
    import hashlib

    log = tmp_path / "run.log"
    ra = gb.RunAdmission(880_123, CLAIM, log)
    assert len(ra.key) == 32 and ra.key != K0
    (line,) = log.read_text(encoding="ascii").splitlines()
    assert (
        line
        == f"{gb.KEY_LINE} {hashlib.sha256(ra.key).hexdigest()} run_seed 880123 claim 9500 9614"
    )
    assert ra.key.hex() not in line
    arms = [ra.binder_kw() for _ in ("LOOP", "FROZEN", "CHOOSER-SHAM", "keep-before", "aa")]
    assert all(kw == arms[0] for kw in arms) and arms[0]["served_pose"] == gb.SERVED_POSE
    seeds = {gb.admission_seed(kw["admission_key"], DENSE, kw["admission_claim"]) for kw in arms}
    assert len(seeds) == 1  # common random numbers across arms, sides and forks
    assert gb.RunAdmission(880_124, CLAIM, log).key != ra.key  # a new run seed, a new K
    with pytest.raises(gb.BinderRefused, match="never re-drawn"):
        gb.RunAdmission(880_123, CLAIM, log)  # K cannot be re-chosen
    assert len(log.read_text(encoding="ascii").splitlines()) == 2
    with pytest.raises(gb.BinderRefused, match="R7"):
        gb.RunAdmission(880_125, (9500, 9514), tmp_path / "x.log")
    assert not (tmp_path / "x.log").exists()  # a refused claim logs nothing


def test_run_admission_stores_k_once_after_the_run_and_stops_every_binder_holding_it(
    monkeypatch, tmp_path
):
    ra = gb.RunAdmission(880_123, CLAIM, tmp_path / "run.log")
    me = _served_self(_admission=(ra.key, CLAIM), _admission_log=ra.run_log)
    _serve(monkeypatch, _good())
    gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))  # live before the store
    path = ra.store(tmp_path / "store")
    row = json.loads(path.read_text(encoding="ascii"))
    assert bytes.fromhex(row["key"]) == ra.key and row["claim"] == list(CLAIM)
    with pytest.raises(gb.BinderRefused, match="already stored"):
        ra.store(tmp_path / "store")
    with pytest.raises(gb.BinderRefused, match="K was stored"):
        ra.binder_kw()
    with pytest.raises(gb.BinderRefused, match="sha256"):  # a binder built before the store stops
        gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    again = gb.RunAdmission.replay(tmp_path / "store", 880_123, ra.run_log)
    assert again.key == ra.key and again.stored
    row["key"] = bytes(32).hex()
    path.write_text(json.dumps(row), encoding="ascii")
    with pytest.raises(gb.BinderRefused, match="not the logged one"):
        gb.RunAdmission.replay(tmp_path / "store", 880_123, ra.run_log)


def test_red_a_served_sitting_without_the_k_line_in_the_run_log_refuses_before_the_examinee(
    monkeypatch, tmp_path
):
    seen = _serve(monkeypatch, _good())
    bad = tmp_path / "latin.log"
    bad.write_bytes(b"\xff" + (gb.key_line(0, K0, CLAIM) + "\n").encode("ascii"))
    for log in (
        None,
        tmp_path / "missing.log",
        _key_log(bytes([1]) * 32, CLAIM),  # another K
        _key_log(K0, (9500, 9615)),  # the right K under another claim
        bad,  # not ascii
    ):
        with pytest.raises(gb.BinderRefused, match="sha256"):
            me = _served_self(_admission_log=log)
            gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    assert seen == {}


def test_red_k_reaches_no_argv_receipt_row_or_verdict(monkeypatch, tmp_path):
    ra = gb.RunAdmission(880_123, CLAIM, tmp_path / "run.log")
    me = _served_self(_admission=(ra.key, CLAIM), _admission_log=ra.run_log)
    seen = _serve(monkeypatch, _good())
    row = gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    wire = json.dumps(seen["argv"]) + json.dumps(row, default=str)
    for form in (ra.key.hex(), ra.key.hex().upper(), repr(ra.key)):
        assert form not in wire


# ---- N40 (prereg sec 29, 2026-12-15): the cap4d TRAIN pose; T6, port-off, family, carry, rate ----
def _train_pose(tmp_path):
    ra = gb.RunAdmission(880_200, CLAIM, tmp_path / "run.log")
    return ra, gb.train_pose(ra)


def test_n40_t6_a_train_pose_without_a_live_k_line_or_after_store_refuses(tmp_path):
    import types

    ra, pose = _train_pose(tmp_path)
    port = types.SimpleNamespace(_g9_port_mode=True)
    ra.run_log = tmp_path / "other.log"  # no K line there
    with pytest.raises(gb.BinderRefused, match="live, unstored K line"):
        pose(port, object(), 1)
    ra.run_log = tmp_path / "run.log"
    ra.stored = True
    with pytest.raises(gb.BinderRefused, match="live, unstored K line"):
        pose(port, object(), 1)


def test_n40_a_train_pose_refuses_off_the_port_and_off_the_served_families(tmp_path):
    import types

    _, pose = _train_pose(tmp_path)
    for brain in (types.SimpleNamespace(), types.SimpleNamespace(_g9_port_mode=1)):
        with pytest.raises(gb.BinderRefused, match="port-on home only"):
            pose(brain, types.SimpleNamespace(id=DENSE), 1)
    with pytest.raises(gb.BinderRefused, match="no served family"):
        pose(types.SimpleNamespace(_g9_port_mode=True), types.SimpleNamespace(id="ii.xor"), 1)
    assert pose.n40_train is True  # begin() checks the carry substrate only under this pose


def test_n40_carry_substrate_needs_a_population_a_learned_half_and_a_unit():
    import types

    ns = types.SimpleNamespace

    def brain(pop):
        return ns(_g9_actors={DENSE: ns(population=pop)})

    assert not gb.carry_substrate(ns(_g9_actors={}), DENSE)  # never bound
    assert not gb.carry_substrate(brain(None), DENSE)
    assert not gb.carry_substrate(brain(ns(learned=None, units=[1])), DENSE)
    assert not gb.carry_substrate(brain(ns(learned=object(), units=[])), DENSE)
    assert gb.carry_substrate(brain(ns(learned=object(), units=[1])), DENSE)


def test_n40_the_rate_is_frozen_on_a_dense_sitting_before_the_examinee():
    def boom(*a, **k):
        raise AssertionError("the examinee started")

    me = _served_self()
    me.engine.examinee_argv = boom
    for rate in (0.3, 0.2 + 1e-12):
        with pytest.raises(gb.BinderRefused, match="SEED VOID: N40: the rate is frozen"):
            gb.EngineBinder._sit(
                me, "keep-after", 0, DENSE, "copy", {NAME: rate, gb.FROM_RECORD: True}
            )


# ---- N40.7 item 4 (a): condition (i) in the driver, on G3's rate lever (PR 102 431010e21) ----
def test_n40_a_served_receipt_off_the_train_rate_or_off_generation_0s_port_rate_voids(
    monkeypatch,
):
    for over, why in (
        ({"port_rule_lr": 0.2}, "port rate 0.2 is not generation 0's 0.1"),
        ({"port_rule_lr": None}, "port rate None"),
        ({"port_rule_lr": 1}, "port rate 1 "),
    ):
        me = _served_self(_port_rule_lr=0.1)  # the founder's recorded rate wins over any receipt
        _serve(monkeypatch, _good(**over))
        with pytest.raises(gb.BinderRefused, match=f"SEED VOID: .*{why}"):
            gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
        assert me.void.startswith("SEED VOID")
    me = _served_self(_train_rate={0: 0.1})  # generation 0's TRAIN ran at another rate
    _serve(monkeypatch, _good())
    with pytest.raises(gb.BinderRefused, match="reader rate 0.2 is not the TRAIN rate 0.1"):
        gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    me = _served_self()  # no N40 founder: generation 0's EXAM pins, every later sitting matches
    _serve(monkeypatch, _good())
    gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(ON))
    assert me._port_rule_lr == 0.1
    _serve(monkeypatch, _good(port_rule_lr=0.30000000000000004))
    with pytest.raises(gb.BinderRefused, match="port rate"):
        gb.EngineBinder._sit(me, "keep-after", 0, DENSE, "copy", dict(ON))
    me = _served_self()  # with nothing pinned, no fork side may pin
    _serve(monkeypatch, _good())
    with pytest.raises(gb.BinderRefused, match="no generation-0 port rate before a keep-after"):
        gb.EngineBinder._sit(me, "keep-after", 0, DENSE, "copy", dict(ON))


def test_n40_a_fork_side_reads_its_own_train_rate_an_exam_reads_its_generations(monkeypatch):
    side = {NAME: 0.3, gb.FROM_RECORD: True}
    me = _served_self(_port_rule_lr=0.1)  # _train_rate {0: 0.2}: generation 0 ran at 0.2
    me._frozen = lambda *v: None  # the freeze lifted (A+B, later): only the rate check stands
    _serve(monkeypatch, _good(**{gb.WITNESS: 0.3}))
    gb.EngineBinder._sit(me, "keep-after", 0, DENSE, "copy", dict(side))  # the fork trained at 0.3
    with pytest.raises(gb.BinderRefused, match="reader rate 0.3 is not the TRAIN rate 0.2"):
        gb.EngineBinder._sit(me, "exam", 0, DENSE, "copy", dict(side))


# ---- reviewer C PR 103 (2026-12-21): durable sitting refusals (O2), engine VOID (O1), L2
def test_red_c_o2_a_sitting_refusal_after_the_examinee_or_off_the_menu_is_a_durable_seed_void(
    root, monkeypatch
):
    def lake_moved(copy, problem, baseline):  # the older wording, unprefixed: still a SEED VOID
        raise gb.BinderRefused(f"units admitted refused on {problem}: planted")

    monkeypatch.setattr(gb, "units_admitted", lake_moved)
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        with pytest.raises(gb.BinderRefused, match="^SEED VOID: units admitted refused on"):
            b.begin(INITIAL, 0)
        assert b.void.startswith("SEED VOID: units admitted refused on")
        with pytest.raises(gb.BinderRefused, match="^SEED VOID"):  # durable: keep refuses
            b.keep(INITIAL, INITIAL, 0)

    def off_menu(problem, settings):
        raise gb.BinderRefused(f"{problem}: off the cap4d menu: planted")

    monkeypatch.setattr(gb, "check_cap4d_menu", off_menu)
    with _engine(root / "menu") as e:
        b = _binder(e, root / "menu", lambda g: [IDS[0]], lambda g: [IDS[1]])
        with pytest.raises(gb.BinderRefused, match="^SEED VOID: .*off the cap4d menu"):
            b.begin(INITIAL, 0)
        assert b.void and "off the cap4d menu" in b.void


def test_red_c_o2_units_admitted_seed_level_refusals_carry_the_seed_void_prefix(root):
    copy, store = _lake(root)
    base = gb.lake_baseline(copy)
    store.append_event(_spend(-1))
    with pytest.raises(gb.BinderRefused, match="^SEED VOID: units admitted refused on .*malformed"):
        gb.units_admitted(copy, PID, base)
    (copy / gb.LAKE).unlink()
    with pytest.raises(gb.BinderRefused, match="^SEED VOID: units admitted unreadable"):
        gb.units_admitted(copy, PID, base)


def test_red_c_o1_the_engines_void_in_keep_is_a_durable_seed_void_keeping_its_text(
    root, monkeypatch
):
    assert gb.seed_void(eg.EngineRefused("VOID seed 9: generation 0: X")) == (
        "SEED VOID: VOID seed 9: generation 0: X"
    )
    assert gb.seed_void(eg.EngineRefused("a sitting row must carry its 'ticks'")) is None
    assert gb.seed_void(ValueError("VOID seed 9: not the engine's")) is None
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        b.begin(INITIAL, 0)

        def fault(*a, **k):
            raise eg.EngineRefused("a sitting row must carry its 'ticks' and 'cpu_s'")

        monkeypatch.setattr(e, "keep", fault)
        with pytest.raises(eg.EngineRefused, match="must carry"):  # a fault stays a fault
            b.keep(INITIAL, INITIAL, 0)
        assert b.void is None

        def void(*a, **k):
            raise eg.EngineRefused(f"VOID seed {SEED}: generation 0: an examinee VOID, planted")

        monkeypatch.setattr(e, "keep", void)
        want = f"SEED VOID: VOID seed {SEED}: generation 0: an examinee VOID, planted"
        with pytest.raises(gb.BinderRefused) as got:
            b.keep(INITIAL, INITIAL, 0)
        assert str(got.value) == want and b.void == want  # the original text, after the prefix


def test_red_c_l2_a_refused_train_bind_or_runner_leaves_no_boot_open(root, monkeypatch):
    with _engine(root) as e:
        b = _binder(e, root, lambda g: [IDS[0]], lambda g: [IDS[1]])
        seen = {}

        def refused(ixn, problem, seed):
            seen["open"] = e.brain is not None  # the generation's boot is open at the bind
            raise gb.BinderRefused("planted refused bind")

        monkeypatch.setattr(e, "bind", refused)
        with pytest.raises(gb.BinderRefused, match="planted refused bind"):
            b.begin(INITIAL, 0)
        assert seen["open"] and e.brain is None and b.void is None  # closed; not seed-level

    with _engine(root / "runner") as e:
        b = _binder(e, root / "runner", lambda g: [IDS[0]], lambda g: [IDS[1]])

        def void(arm, ledger):
            raise eg.EngineRefused(f"VOID seed {SEED}: taught_refusal not rolled back: planted")

        monkeypatch.setattr(e, "runner", void)
        with pytest.raises(gb.BinderRefused, match="^SEED VOID: VOID seed"):
            b.begin(INITIAL, 0)
        assert e.brain is None and b.void.startswith("SEED VOID: VOID seed")
