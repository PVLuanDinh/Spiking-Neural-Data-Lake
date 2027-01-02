"""G9's screen driver (sign-off text r9, S5): the lock, the poses, void rows, the reading.

Throwaway homes, problem c1d and the exposed fixture seed 9900 only.
"""

import json
from pathlib import Path

import pytest
import test_module_home_isolation

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.instruments import g9_arms, g9_pilot, growth_confirm
from snn_data_lake.instruments import g9_screen as sc
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes

CODE = {"clean": True, "digest": "x"}
CLAIMED = sc.SEEDS  # numbers only: no brain is built on one here
PASS = {"name": "PASS", "learned": 68, "no_units": 12, "record": "planted"}


@pytest.fixture
def lifted(monkeypatch):
    """The lock with a passing verdict filled in."""
    monkeypatch.setattr(sc, "VERDICT", PASS)
    monkeypatch.setattr(sc, "BOARD_LINE", 999)
    monkeypatch.setattr(sc, "perception", lambda: {"tier": "eprop-snn", "assets": sc.PERCEPTION})
    for name, value in sc.MATH.items():
        monkeypatch.setenv(name, value)
    monkeypatch.setattr(growth_confirm, "code_identity", lambda: CODE)


def test_the_screen_ships_locked():
    assert {*sc.VERDICT.values(), sc.BOARD_LINE} == {None}
    for seed in (*CLAIMED, 9901, 0):
        with pytest.raises(sc.ScreenRefused, match="^HOLD"):
            sc.check_run(seed, "gc.m1", sc.EPOCHS)
    with pytest.raises(sc.ScreenRefused, match="^PROBLEM"):
        sc.check_run(9900, "gc.m1", 1)
    sc.check_run(9900, "c1d", 1)


def test_the_screens_seeds_are_eight_of_g9s_own_and_registered_for_the_driver():
    from snn_data_lake.growth.growth_loop import G9_BLOCK, check_spacing
    from snn_data_lake.instruments.g9_recut_run import SEEDS

    assert len(set(sc.SEEDS)) == sc.SEEDS_WANTED and sc.PROBLEM == "gc.m1"
    for seed in sc.SEEDS:
        check_spacing(seed, G9_BLOCK)
        assert SEEDS[seed].startswith("G9's screen")
    assert set(SEEDS) == {0, 9900, 672000, *sc.SEEDS, *g9_pilot.SEEDS}


@pytest.mark.parametrize(
    "verdict, why",
    [
        ({"name": "NOT SHOWN"}, "NOT SHOWN"),
        ({"name": "FAIL"}, "FAIL"),
        ({"name": "VOID"}, "VOID"),
        ({"learned": 46}, "46 of 84"),
        ({"no_units": 47}, "net lead 21"),
        ({"learned": None}, "not filled in"),
        ({"record": None}, "not filled in"),
    ],
)
def test_the_hold_stands_unless_the_growth_test_passed_clear_of_its_stop_rule(
    lifted, monkeypatch, verdict, why
):
    assert sc.hold() is None
    monkeypatch.setattr(sc, "VERDICT", {**PASS, **verdict})
    assert why in sc.hold()
    with pytest.raises(sc.ScreenRefused, match="^HOLD"):
        sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)


def test_a_pass_without_the_boards_claim_starts_nothing(lifted, monkeypatch):
    monkeypatch.setattr(sc, "BOARD_LINE", None)
    with pytest.raises(sc.ScreenRefused, match="^HOLD: the seed board"):
        sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)


def test_the_stop_rules_edges_let_the_screen_start(lifted, monkeypatch):
    monkeypatch.setattr(sc, "VERDICT", {**PASS, "learned": 47, "no_units": 25})  # net lead 22
    assert sc.hold() is None


def test_a_claimed_seed_writes_to_the_one_folder_only(lifted, tmp_path, monkeypatch):
    args = ["--seed", str(CLAIMED[0]), "--out", str(tmp_path)]
    with pytest.raises(sc.ScreenRefused, match="^OUT"):
        sc.main(args)
    assert not list(tmp_path.glob("*.jsonl"))
    monkeypatch.setattr(sc, "OUT", str(tmp_path))
    monkeypatch.setattr(sc, "fixture_digest", lambda: sc.FIXTURE)
    monkeypatch.setattr(sc, "run_seed", lambda *a: None)
    assert sc.main(args) == 0 and len(list(tmp_path.glob("*.jsonl"))) == 1


def test_the_command_line_refuses_a_seed_before_it_writes_anything(tmp_path):
    with pytest.raises(sc.ScreenRefused, match="^HOLD"):
        sc.main(["--seed", str(CLAIMED[0]), "--out", str(tmp_path)])
    assert not list(tmp_path.glob("*.json*"))


def test_a_run_that_broke_off_is_never_run_again(tmp_path, monkeypatch):
    def broken(*a):
        raise RuntimeError("planted")

    monkeypatch.setattr(sc, "run_seed", broken)
    args = ["--seed", "9900", "--epochs", "1", "--out", str(tmp_path)]
    with pytest.raises(RuntimeError, match="planted"):
        sc.main(args)
    with pytest.raises(sc.ScreenRefused, match="^DONE"):
        sc.main(args)
    assert [r["void"][:11] for r in sc.load(tmp_path / "c1d-9900.jsonl")] == ["G9_ARM_LOST"] * 4


def _cut(folder, monkeypatch, error, rows=1):
    """A seed's run that broke off with `error` after `rows` arms."""

    def broken(seed, problem_id, epochs, keep):
        for arm in sc.ARMS[:rows]:
            keep({"seed": seed, "arm": arm, "void": None, "read": {"right": 40, "cpu_s": 1.0}})
        raise error

    monkeypatch.setattr(sc, "run_seed", broken)
    with pytest.raises(type(error)):
        sc.main(["--seed", "9900", "--epochs", "1", "--out", str(folder)])


def _whole_run(right, cpu_s):
    def run_seed(seed, problem_id, epochs, keep):
        for arm in sc.ARMS:
            keep({"seed": seed, "arm": arm, "void": None, "read": {"right": right, "cpu_s": cpu_s}})

    return run_seed


AGAIN = ["--seed", "9900", "--epochs", "1", "--again", "signal 9", "--out"]


def test_a_seed_stopped_from_outside_is_repeated_whole_and_the_stop_is_kept(tmp_path, monkeypatch):
    _cut(tmp_path, monkeypatch, MemoryError())
    monkeypatch.setattr(sc, "run_seed", _whole_run(40, 2.0))  # only the clock differs
    assert sc.main([*AGAIN, str(tmp_path)]) == 0
    path = tmp_path / "c1d-9900.jsonl"
    assert [r["void"] for r in sc.load(path)] == [None] * 4
    head = json.loads(path.read_text().splitlines()[0])
    assert head["again"] == "signal 9" and head["start"] == 2
    (part,) = (tmp_path / "parts").iterdir()
    assert part.name == "c1d-9900.1.jsonl" and len(part.read_text().splitlines()) == 2
    sc.compare(path)
    with pytest.raises(sc.ScreenRefused, match="^DONE"):  # it finished: never again
        sc.main([*AGAIN, str(tmp_path)])


def test_a_reading_step_the_machine_killed_leaves_the_seed_cut_not_void(tmp_path, monkeypatch):
    """Reviewer F, 2026-12-28: through the real `run_seed` and `run_arm`."""
    from snn_data_lake.instruments import g9_recut_run

    def killed(*a, **k):
        raise g9_recut_run.G9StoppedOutside("signal 9: planted")

    monkeypatch.setattr(g9_recut_run, "run_row", killed)
    monkeypatch.setattr(sc, "code_named", lambda: CODE)
    with pytest.raises(g9_recut_run.G9StoppedOutside):
        sc.main(["--seed", "9900", "--epochs", "1", "--out", str(tmp_path)])
    path = tmp_path / "c1d-9900.jsonl"
    assert [r["void"][:11] for r in sc.load(path)] == ["G9_ARM_LOST"] * 4
    assert json.loads(path.read_text().splitlines()[-1]) == {"outside": "signal 9: planted"}
    monkeypatch.setattr(sc, "run_seed", _whole_run(40, 1.0))
    assert sc.main([*AGAIN, str(tmp_path)]) == 0


def test_a_repeat_stopped_before_its_file_keeps_the_count_of_starts(tmp_path, monkeypatch):
    _cut(tmp_path, monkeypatch, MemoryError())
    assert sc.set_aside(tmp_path / "c1d-9900.jsonl") == 2  # and the machine stops here
    assert sc.set_aside(tmp_path / "c1d-9900.jsonl") == 2
    with pytest.raises(sc.ScreenRefused, match="^DONE: .* started before"):
        sc.main([x for x in AGAIN if x not in ("--again", "signal 9")] + [str(tmp_path)])
    with pytest.raises(sc.ScreenRefused, match="^AGAIN"):
        sc.set_aside(tmp_path / "c1d-9901.jsonl")


def test_a_repeat_that_gives_another_row_is_refused(tmp_path, monkeypatch):
    _cut(tmp_path, monkeypatch, MemoryError())
    monkeypatch.setattr(sc, "run_seed", _whole_run(41, 1.0))
    sc.main([*AGAIN, str(tmp_path)])
    with pytest.raises(sc.ScreenRefused, match="^REPEAT: .* N0"):
        sc.compare(tmp_path / "c1d-9900.jsonl")


def test_a_seed_that_failed_by_its_own_error_is_never_repeated(tmp_path, monkeypatch):
    _cut(tmp_path, monkeypatch, RuntimeError("planted"))
    with pytest.raises(sc.ScreenRefused, match="^FAILED: RuntimeError: planted"):
        sc.main([*AGAIN, str(tmp_path)])
    assert [bool(r["void"]) for r in sc.load(tmp_path / "c1d-9900.jsonl")] == [False] + [True] * 3
    for reason in ("looked wrong", "signal 6", "signal 11", "killed"):  # a closed list, no crash
        with pytest.raises(SystemExit):
            sc.main(["--seed", "9900", "--again", reason, "--out", str(tmp_path)])


def test_the_reading_takes_two_containers_but_not_two_builds(lifted):
    rows = _rows({"N0": 0, "N0R": 0, "A0": 8, "A5": 8})
    for row in rows:
        row["code"] = {**CODE, "machine": str(row["seed"]), "processor": str(row["seed"])}
    assert sc.reading(rows)["reading"] == "GO"
    rows[0]["code"] = {**CODE, "machine": "x"}  # one arm of a seed on another machine
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        sc.reading(rows)
    rows[0]["code"] = {**rows[1]["code"], "native": "other"}
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        sc.reading(rows)


def test_a_rows_code_names_the_build_the_processor_and_the_perception_tier():
    named = sc.code_named()
    assert len(named["native"]) == 64 and named["processor"]
    assert named["perception"]["tier"] and len(named["perception"]["assets"]) == 4
    assert set(named["math"]) == set(sc.MATH)


def test_a_claimed_seed_needs_one_thread_and_the_perception_files(lifted, monkeypatch):
    sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "4")
    with pytest.raises(sc.ScreenRefused, match="^MATH"):
        sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)
    monkeypatch.setenv("OPENBLAS_NUM_THREADS", "1")
    for sha in (None, "0" * 64):  # a missing file, and another file under the same name
        assets = {**sc.PERCEPTION, "SNN_EPROP_CKPT": sha}
        monkeypatch.setattr(sc, "perception", lambda assets=assets: {"assets": assets})
        with pytest.raises(sc.ScreenRefused, match="^PERCEPTION: .*SNN_EPROP_CKPT"):
            sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)


def test_a_container_runs_a_claimed_seed_only_after_the_fixture_seed_reads_as_the_reference(
    lifted, tmp_path, monkeypatch
):
    """Reviewer B, 2026-12-28: seed 9900's four arms, clocks aside, equal one reference."""
    out = tmp_path / "out"
    out.mkdir()
    monkeypatch.setattr(sc, "OUT", str(out))
    monkeypatch.setattr(sc, "run_seed", lambda *a: None)
    args = ["--seed", str(CLAIMED[0]), "--out", str(out)]
    monkeypatch.setattr(sc, "fixture_digest", lambda: "f" * 64)
    with pytest.raises(sc.ScreenRefused, match="^FIXTURE"):
        sc.main(args)
    assert not list(out.iterdir())
    monkeypatch.setattr(sc, "fixture_digest", lambda: sc.FIXTURE)
    assert sc.main(args) == 0


def test_the_fixture_digest_is_that_of_the_rehearsals_file_clocks_aside(monkeypatch):
    def child(command, **k):
        assert command[-6:-1] == ["--seed", "9900", "--epochs", "1", "--out"] and k["check"]
        rows = [{"arm": a, "void": None, "right": right, "cost": cost} for a in sc.ARMS]
        text = "".join(json.dumps(r) + "\n" for r in [{"seed": 9900}, *rows])
        (Path(command[-1]) / "c1d-9900.jsonl").write_text(text)

    monkeypatch.setattr(sc.subprocess, "run", child)
    right, cost = 48, 1.0
    first = sc.fixture_digest()
    cost = 2.0
    assert len(first) == 64 and sc.fixture_digest() == first
    right = 47
    assert sc.fixture_digest() != first


def test_too_few_right_a0_seeds_name_the_machine_as_the_first_suspect(lifted):
    """Reviewer A, 2026-12-28: the count with under 5% chance at A0's planned rate."""
    assert sc.machine_alarm(67) == 3  # planned at .75: 3 or fewer of 8 has chance .027, 4 has .114
    assert sc.machine_alarm(59) == 2
    few, enough = (dict(N0=0, N0R=0, A0=k, A5=8) for k in (2, 6))
    assert sc.reading(_rows(few))["machine_suspect"] is True
    assert sc.reading(_rows(enough))["machine_suspect"] is False


def test_a_failure_in_a5_keeps_the_three_finished_arms(tmp_path, monkeypatch):
    first = {"N0": [1], "N0R": [1], "A0": [1]}

    def run_arm(seed, problem_id, arm_id, epochs, size=None):
        if arm_id == "A5":
            raise RuntimeError("planted")
        row = {"seed": seed, "arm": arm_id, "void": None, "first_answers": first[arm_id]}
        return {**row, "taught": {"unit_ids": [7]}}

    def voids(folder):
        folder.mkdir()
        with pytest.raises(RuntimeError, match="planted"):
            sc.main(["--seed", "9900", "--epochs", "1", "--out", str(folder)])
        rows = sc.load(folder / "c1d-9900.jsonl")
        assert [r["arm"] for r in rows] == list(sc.ARMS)
        assert rows[3]["code"] == rows[0]["code"] and rows[3]["rehearsal"]
        return [r["void"] and r["void"].split(":")[0] for r in rows]

    monkeypatch.setattr(sc, "run_arm", run_arm)
    assert voids(tmp_path / "a") == [None, None, None, "G9_ARM_LOST"]
    path = tmp_path / "a" / "c1d-9900.jsonl"
    whole = path.read_text()
    path.write_text(whole[: whole.index('{"failed"')][:-5])  # power lost in the middle of A0's row
    assert [bool(r["void"]) for r in sc.load(path)] == [False, False, True, True]
    first["N0"] = [2]
    assert voids(tmp_path / "b") == ["G9_FIRST_ATTEMPT_DIFFERS"] * 3 + ["G9_ARM_LOST"]


def test_after_the_hold_only_the_registered_run_starts(lifted, monkeypatch):
    sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)
    for name, args in {
        "SEED": (672128, "gc.m1", sc.EPOCHS),
        "PROBLEM": (CLAIMED[0], "c1d", sc.EPOCHS),
        "EPOCHS": (CLAIMED[0], "gc.m1", 1),
    }.items():
        with pytest.raises(sc.ScreenRefused, match=f"^{name}"):
            sc.check_run(*args)
    monkeypatch.setattr(growth_confirm, "code_identity", lambda: {**CODE, "clean": False})
    with pytest.raises(sc.ScreenRefused, match="^CODE"):
        sc.check_run(CLAIMED[0], "gc.m1", sc.EPOCHS)


def test_the_arms_differ_only_where_the_signed_text_says():
    pose, kw = sc.pose_for("c1d", 9900, 1), {}
    with home.throwaway_home():
        brain = make_brain(seed=9900, persist=True)
        try:
            for arm_id in sc.ARMS:
                kw[arm_id] = pose(brain, None, arm_id)
        finally:
            brain.close()
    for k in kw.values():
        assert k["attempt_first"] and k["fixed_schedule"] and "scope" not in k
        assert len(k["teach_schedule"]) == sc.ATTEMPTS
        assert "check" not in k["growth_fix"]
    same = set(kw["A0"]) - {"growth_fix", "projections", "feed_law"}
    built = {"factory", "admission"}  # new objects on every call
    assert all(kw[a][x] == kw["A0"][x] for a in sc.ARMS for x in same - built)
    assert {a: set(kw[a]) - set(kw["A0"]) for a in sc.ARMS if a != "A0"} == {
        "N0": set(),
        "N0R": set(),
        "A5": {"presize"},
    }
    source = kw["A0"]["growth_fix"]["source"]
    restart = {"source": source, "restart": "start_weights.v1"}
    assert kw["A0"]["growth_fix"] == kw["N0R"]["growth_fix"] == restart
    assert kw["N0"]["growth_fix"] == kw["A5"]["growth_fix"] == {"source": source}
    for arm_id in ("N0", "N0R"):
        assert "feed_law" not in kw[arm_id]
        assert not any(any(e["feed"]) for e in kw[arm_id]["projections"].values())
    assert kw["A5"]["projections"] == kw["A0"]["projections"]


def test_a_short_run_is_a_void_row_and_a_wrong_pose_stops_the_driver(monkeypatch):
    from snn_data_lake.instruments import g9_recut_run

    def refuse(name):
        def run_row(*a, **k):
            raise g9_arms.G9ArmRefused(f"{name}: planted")

        monkeypatch.setattr(g9_recut_run, "run_row", run_row)

    for name in sc.SHORT:
        refuse(name)
        assert sc.run_arm(9900, "c1d", "A0", 1)["void"].startswith(name)

    def unread(*a, **k):
        raise g9_recut_run.G9RunRefused("G9_FRESH_READ_FAILED: planted")

    monkeypatch.setattr(g9_recut_run, "run_row", unread)
    assert sc.run_arm(9900, "c1d", "A5", 1, 135)["void"].startswith("G9_FRESH_READ_FAILED")
    refuse("G9_FEED_ZERO")
    with pytest.raises(g9_arms.G9ArmRefused, match="^G9_FEED_ZERO"):
        sc.run_arm(9900, "c1d", "A0", 1)


def test_an_a0_row_whose_silenced_read_was_refused_is_void(monkeypatch):
    from snn_data_lake.instruments import g9_recut_run

    off = {"problem": "c1d", "refused": "ValueError: planted"}

    def run_row(order, arm, *, seed):
        arm.after_attempt(None, "c1d")
        arm.taught.append({"unit_ids": [7]})
        reads = [{"right": 48, "n": 48}]
        return {"void": None, "return_signals": 0, "reads": reads, "silenced_reads": [off]}

    monkeypatch.setattr(g9_recut_run, "learning_off", lambda digest, read: (["GOAL"], []))
    monkeypatch.setattr(g9_recut_run, "run_row", run_row)
    row = sc.run_arm(9900, "c1d", "A0", 1)
    assert row["void"].startswith("G9_SILENCED_READ_REFUSED") and row["solved"]
    assert sc.run_arm(9900, "c1d", "A5", 1, 135)["void"] is None  # reported only
    off = {"right": 48, "n": 48}
    assert sc.run_arm(9900, "c1d", "A0", 1)["void"] is None


def test_the_first_answers_are_those_of_the_first_attempt(monkeypatch):
    from snn_data_lake.instruments import g9_recut_run

    answers = iter([["GOAL"], ["GREET"], ["GREET"]])

    def run_row(order, arm, *, seed):
        for _ in range(3):
            arm.after_attempt(None, "c1d")
        arm.taught.append({"unit_ids": [7]})
        return {"void": "planted", "return_signals": 0}

    monkeypatch.setattr(g9_recut_run, "learning_off", lambda digest, read: (next(answers), []))
    monkeypatch.setattr(g9_recut_run, "run_row", run_row)
    assert sc.run_arm(9900, "c1d", "A0", 1)["first_answers"] == ["GOAL"]


def test_code_that_changes_during_a_seed_stops_it_before_the_row_is_kept(monkeypatch):
    now, rows = [CODE], []

    def run_arm(seed, problem_id, arm_id, epochs, size=None):
        now[0] = {**CODE, "digest": "y"}
        return {"seed": seed, "arm": arm_id, "void": None}

    monkeypatch.setattr(growth_confirm, "code_identity", lambda: now[0])
    monkeypatch.setattr(sc, "run_arm", run_arm)
    with pytest.raises(PermissionError, match="VOID"):
        sc.run_seed(9900, "c1d", 1, rows.append)
    assert rows == []


def test_a_non_fixture_seeds_poses_pass_the_arms_own_checks():
    """9900 is a fixture seed, where those checks are off (reviewer D). Posed here, never taught."""
    from snn_data_lake.readout.taught_problems import resolve

    seed = 672000  # G9's block, tests only: never claimed for a run
    pose = sc.pose_for("c1d", seed, 1)
    with home.throwaway_home():
        brain = make_brain(seed=seed, persist=True)
        try:
            for arm_id in sc.ARMS:
                sized = {"presize": 135} if arm_id == "A5" else {}
                full = lambda *a, sized=sized: {**pose(*a), **sized}  # noqa: E731
                kw = g9_arms.G9Arm(arm_id, pose=full, sleep_ticks=1)._pose(brain, resolve("c1d"))
                assert kw["factory"]["seed"] == seed
        finally:
            brain.close()


def test_a0_and_the_n0_forms_must_agree_after_the_first_attempt():
    def rows(**first):
        return [{"arm": a, "void": None, "first_answers": f} for a, f in first.items()]

    same = rows(N0=[1, 2], N0R=[1, 2], A0=[1, 2], A5=[2, 2])
    assert all(r["void"] is None for r in sc.void_first_attempts(same))
    off = sc.void_first_attempts(rows(N0=[1, 2], N0R=[1, 1], A0=[1, 2], A5=[2, 2]))
    assert [bool(r["void"]) for r in off] == [True, True, True, False]


def _rows(solved, reach=1, void=()):
    """`solved[arm]` of 8 seeds solved; silencing A0's units loses items on `reach` of them."""
    rows = []
    for i, seed in enumerate(CLAIMED):
        for arm in sc.ARMS:
            row = {"seed": seed, "arm": arm, "problem": "gc.m1", "epochs": sc.EPOCHS, "code": CODE}
            row.update(rehearsal=False, void=None)
            if (seed, arm) in void:
                rows.append({**row, "void": "G9_SCHEDULE_SHORT: planted"})
                continue
            right = 48 if i < solved[arm] else 30
            off = 30 if arm == "A0" and i < reach else right
            row.update(read={"right": right, "n": 48}, silenced={"right": off, "n": 48})
            row.update(solved=right == 48, first_right=i == 7, taught={"passed": [False]})
            rows.append(row)
    return rows


@pytest.mark.parametrize(
    ("solved", "reach", "name"),
    [
        (dict(N0=2, N0R=2, A0=6, A5=0), 1, "GO"),
        (dict(N0=0, N0R=0, A0=8, A5=8), 1, "GO"),
        (dict(N0=3, N0R=0, A0=8, A5=0), 1, "STOP: this problem cannot test need"),
        (dict(N0=0, N0R=3, A0=0, A5=0), 0, "STOP: this problem cannot test need"),
        (dict(N0=0, N0R=0, A0=5, A5=8), 1, "STOP: engine floor"),
        (dict(N0=0, N0R=0, A0=8, A5=8), 0, "STOP: growth did not reach"),
    ],
)
def test_the_reading_follows_the_signed_rule(lifted, solved, reach, name):
    out = sc.reading(_rows(solved, reach))
    assert out["reading"].startswith(name) and out["solved"] == solved


def test_a_void_row_in_a_gating_arm_goes_back_and_in_a5_does_not(lifted):
    solved = dict(N0=0, N0R=0, A0=8, A5=8)
    for arm in sc.GATES:
        out = sc.reading(_rows(solved, void={(CLAIMED[0], arm)}))
        assert out["reading"].startswith("BACK TO C AND D") and out["valid"][arm] == 7
        assert out["void"] == [[CLAIMED[0], arm, "G9_SCHEDULE_SHORT: planted"]]
    assert sc.reading(_rows(solved, void={(CLAIMED[0], "A5")}))["reading"] == "GO"


def test_the_reading_of_the_files_takes_a_lost_arm_as_void(lifted, tmp_path, capsys):
    def read(lost):
        rows = [{**r, "first_answers": [1]} for r in _rows(dict(N0=0, N0R=0, A0=8, A5=0))]
        for seed in CLAIMED:
            head = {"seed": seed, "problem": "gc.m1", "epochs": sc.EPOCHS, "rehearsal": False}
            kept = [r for r in rows if r["seed"] == seed and (seed, r["arm"]) != lost]
            text = "".join(json.dumps(r) + "\n" for r in [{**head, "code": CODE}, *kept])
            (tmp_path / f"gc.m1-{seed}.jsonl").write_text(text)
        sc.main(["--read", str(tmp_path)])
        return json.loads(capsys.readouterr().out)

    assert read(None)["reading"] == "GO"
    assert read((CLAIMED[3], "A5"))["reading"] == "GO"
    out = read((CLAIMED[3], "A0"))
    assert out["reading"].startswith("BACK TO C AND D")
    assert [v[:2] for v in out["void"]] == [[CLAIMED[3], "A0"]]
    (tmp_path / f"gc.m1-{CLAIMED[3]}.jsonl").unlink()
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        sc.main(["--read", str(tmp_path)])


def test_right_first_and_wrong_at_the_end_is_counted_as_harm(lifted):
    assert sc.reading(_rows(dict(N0=0, N0R=0, A0=7, A5=0)))["harm_by_growth"] == 1
    assert sc.reading(_rows(dict(N0=0, N0R=0, A0=8, A5=0)))["harm_by_growth"] == 0


@pytest.mark.parametrize(
    "change",
    [
        {"epochs": 1},
        {"rehearsal": True},
        {"problem": "c1d"},
        {"code": {"clean": True, "digest": "y"}},
        {"seed": 672128},
        {"arm": "A5"},
    ],
)
def test_one_row_of_another_run_is_refused(lifted, change):
    rows = _rows(dict(N0=0, N0R=0, A0=8, A5=0))
    rows[0] = {**rows[0], **change}
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        sc.reading(rows)
    with pytest.raises(sc.ScreenRefused, match="^ROWS"):
        sc.reading(rows[1:])


def test_a_seed_runs_every_arm_and_a5_takes_a0s_size(monkeypatch):
    short, sizes = set(), {}

    def run_arm(seed, problem_id, arm_id, epochs, size=None):
        sizes[arm_id] = size
        row = {"seed": seed, "arm": arm_id, "void": None}
        if arm_id in short:
            return {**row, "void": "G9_UNITS_SHORT: planted"}
        return {**row, "first_answers": [1], "taught": {"unit_ids": [7, 8, 9]}}

    monkeypatch.setattr(sc, "run_arm", run_arm)
    rows = []
    sc.run_seed(9900, "c1d", 1, rows.append)
    assert [r["arm"] for r in rows] == list(sc.ARMS) and all(r["code"] for r in rows)
    assert sizes == {"N0": None, "N0R": None, "A0": None, "A5": 3}
    short.add("A0")
    rows = []
    sc.run_seed(9900, "c1d", 1, rows.append)
    assert [bool(r["void"]) for r in rows] == [False, False, True, True]
    assert rows[-1]["void"].startswith("G9_A5_UNSIZED")


def test_the_drive_share_counts_the_winning_labels_lines():
    """S2's condition 4: of the lines that spoke for the answer, how many carry 95% of its drive."""
    from snn_data_lake.readout.event_code import EventCodeLearner

    learner = EventCodeLearner(["A", "B"], 5, seed=0)
    for neuron, w in zip(learner.neurons, ([9.0, 9.0, -1.0, 0.5, 90.0], [1.0] * 5), strict=True):
        neuron.w[:] = w
    with sc.drive_lines() as lines:
        learner.respond([1.0, 1.0, 1.0, 1.0, 0.0])  # A wins; its heaviest line is silent
        learner.respond([0.0, 0.0, 1.0, 1.0, 0.0])  # B wins on two equal lines
    (a, b) = lines
    assert (a["spoke"], a["lines95"]) == (4, 3) and (b["spoke"], b["lines95"]) == (2, 2)
    assert a["effective"] == pytest.approx(19.5**2 / 163.25) and b["effective"] == pytest.approx(2)
    learner.respond([1.0] * 5)
    assert len(lines) == 2  # only while open


def test_a_real_arm_keeps_its_first_answers_and_every_check():
    """One epoch an attempt: the pipeline only, not a score."""
    row = sc.run_arm(9900, "c1d", "A0", 1)
    assert row["void"] is None and row["rehearsal"]
    assert len(row["taught"]["passed"]) == sc.ATTEMPTS
    assert len(row["taught"]["unit_ids"]) == growth_confirm.UNITS
    # 12 held-out texts: asked once after the first attempt, in 4 passes at the end
    assert 4 * len(row["first_answers"]) == row["read"]["n"] == row["silenced"]["n"] == 48
    assert row["solved"] == (row["read"]["right"] == row["read"]["n"])
    assert len(row["drive_lines"]) == 12  # one held-out text each, after the last attempt
    assert all(0 < x["lines95"] <= x["spoke"] <= 256 for x in row["drive_lines"])
