"""The growth confirmation's runner (tools/growth_confirm_run.py), on a stand-in driver."""

import importlib.util
import json
import sys
import threading
import time
from pathlib import Path

import pytest
import test_growth_confirm as t
from test_growth_confirm import claimed  # noqa: F401  (a fixture)

from snn_data_lake.instruments import growth_confirm as gc

PATH = Path(__file__).resolve().parents[1] / "tools" / "growth_confirm_run.py"
spec = importlib.util.spec_from_file_location("growth_confirm_run", PATH)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

#: Counts to 20 in its own ticks file, then writes its rows; seeds in `bad` end without a file.
FAKE = """
import json, pathlib, sys, time
seed, problem, out, ticks, bad, code = json.loads(sys.argv[1])
ticks = pathlib.Path(ticks) / str(seed)
for _ in range(20):
    with open(ticks, "a") as f: f.write(".")
    time.sleep(0.05)
if seed in bad: sys.exit(3)
row = [{"seed": seed, "code": code}]
(pathlib.Path(out) / f"{problem}-{seed}.json").write_text(json.dumps(row))
"""


@pytest.fixture
def fake(claimed, monkeypatch, tmp_path):  # noqa: F811
    """The stand-in's settings: `bad` seeds crash; `ticks` holds how far each start came."""
    settings = {"bad": [], "ticks": tmp_path / "ticks", "out": tmp_path / "out"}
    settings["ticks"].mkdir()
    settings["out"].mkdir()

    def command(problem, seed, out, admission, arms):
        said = [seed, problem, str(out), str(settings["ticks"]), settings["bad"], t.CODE]
        return [sys.executable, "-c", FAKE, json.dumps(said)]

    monkeypatch.setattr(runner, "command", command)
    monkeypatch.setattr(runner, "POLL", 0.05)
    return settings


def _write(out, stage, rows):
    folder = runner.folder_of(out, stage, "gc.m1")
    folder.mkdir(parents=True, exist_ok=True)
    for seed in {r["seed"] for r in rows}:
        own = [r for r in rows if r["seed"] == seed]
        (folder / f"gc.m1-{seed}.json").write_text(json.dumps(own), encoding="utf-8")


def _ticks(fake):
    return sum(len(p.read_text()) for p in fake["ticks"].iterdir())


def _until(ok):
    end = time.monotonic() + 30
    while not ok():
        assert time.monotonic() < end
        time.sleep(0.02)


def test_every_seed_ends_in_the_folder_and_a_second_start_runs_nothing(fake):
    assert runner.run("admission", "gc.m1", fake["out"], 4) == []
    folder = runner.folder_of(fake["out"], "admission", "gc.m1")
    assert sorted(p.name for p in folder.iterdir()) == [f"gc.m1-{s}.json" for s in range(200, 208)]
    before = _ticks(fake)
    assert runner.run("admission", "gc.m1", fake["out"], 4) == []
    assert _ticks(fake) == before == 8 * 20


def test_a_crashed_seed_runs_once_more_and_is_then_named(fake):
    fake["bad"].append(203)
    assert runner.run("admission", "gc.m1", fake["out"], 8) == [203]
    log = (fake["out"] / "runs.log").read_text(encoding="utf-8")
    assert log.count("CRASH") == 2 and log.count("start gc.m1 203") == 2
    assert not (runner.folder_of(fake["out"], "admission", "gc.m1") / "gc.m1-203.json").exists()


def test_pause_freezes_the_running_seeds_and_run_goes_on(fake):
    control = fake["out"] / "control.txt"
    done = []
    thread = threading.Thread(
        target=lambda: done.append(runner.run("admission", "gc.m1", fake["out"], 2))
    )
    thread.start()
    _until(lambda: _ticks(fake) >= 4)
    control.write_text("pause")
    _until(lambda: "paused" in (fake["out"] / "runs.log").read_text(encoding="utf-8"))
    time.sleep(0.3)
    frozen = _ticks(fake)
    time.sleep(1.0)
    assert _ticks(fake) == frozen < 40
    control.write_text("run")
    thread.join(60)
    assert done == [[]] and _ticks(fake) == 8 * 20


def test_hold_lets_the_running_seeds_finish_and_starts_no_other(fake):
    control = fake["out"] / "control.txt"
    done = []
    thread = threading.Thread(
        target=lambda: done.append(runner.run("admission", "gc.m1", fake["out"], 2))
    )
    thread.start()
    _until(lambda: _ticks(fake) >= 4)
    control.write_text("hold")
    _until(lambda: _ticks(fake) == 40)
    time.sleep(0.5)
    assert len(list(fake["ticks"].iterdir())) == 2
    control.write_text("8")
    thread.join(60)
    assert done == [[]] and _ticks(fake) == 8 * 20


def test_the_control_file_reads_words_and_numbers(tmp_path):
    path = tmp_path / "control.txt"
    assert runner.control(path, 12) == (12, False)
    for word, want in {
        "run": (12, False),
        "HOLD\n": (0, False),
        "pause": (0, True),
        "3": (3, False),
        "no such word": (0, False),
    }.items():
        path.write_text(word)
        assert runner.control(path, 12) == want


@pytest.mark.parametrize("codec", ["utf-8", "utf-8-sig", "utf-16"])
def test_the_control_file_may_come_from_any_windows_shell(tmp_path, codec):
    path = tmp_path / "control.txt"
    path.write_bytes("pause\r\n".encode(codec))
    assert runner.control(path, 12) == (0, True)


def test_a_control_file_that_cannot_be_read_keeps_the_last_setting(tmp_path, monkeypatch):
    path = tmp_path / "control.txt"
    for broken in (b"", b"\xff\xfe\x00", b"\x80\x81"):  # just emptied, or half written
        path.write_bytes(broken)
        assert runner.control(path, 12, last=(0, True)) == (0, True)
    path.write_bytes(b"run")

    def locked(self):
        raise PermissionError(13, "in use")

    monkeypatch.setattr(Path, "read_bytes", locked)
    assert runner.control(path, 12, last=(3, False)) == (3, False)


def _fails_first(monkeypatch, owner, name, times, when=lambda *a: True):
    """`owner.name` raises OSError the first `times` times that `when` holds, then works."""
    real, left = getattr(owner, name), [times]

    def call(*args, **kw):
        if left[0] and when(*args):
            left[0] -= 1
            raise OSError(5, "the folder is away")
        return real(*args, **kw)

    monkeypatch.setattr(owner, name, call)
    return left


@pytest.mark.parametrize("name", ["copyfile", "replace"])
def test_a_finished_seed_is_moved_again_when_the_folder_was_away(fake, monkeypatch, name):
    owner = {"copyfile": runner.shutil, "replace": runner.os}[name]
    left = _fails_first(monkeypatch, owner, name, 3)
    assert runner.run("admission", "gc.m1", fake["out"], 4) == []
    assert left == [0] and _ticks(fake) == 8 * 20  # no seed ran twice
    assert len(list(runner.folder_of(fake["out"], "admission", "gc.m1").glob("*.json"))) == 8


def test_a_log_that_cannot_be_written_stops_no_seed_and_loses_no_line(fake, monkeypatch):
    def is_log(path, *_):
        return Path(path).name == "runs.log" or Path(path).parent.name == "logs"

    left = [5]

    def flaky(path, *args, **kw):
        if left[0] and is_log(path):
            left[0] -= 1
            raise OSError(5, "the folder is away")
        return open(path, *args, **kw)

    monkeypatch.setattr(runner, "open", flaky, raising=False)
    assert runner.run("admission", "gc.m1", fake["out"], 4) == []
    log = (fake["out"] / "runs.log").read_text(encoding="utf-8")
    assert left == [0] and log.count("begin") == 1
    assert log.count(" start ") == log.count(" done ") == 8 and _ticks(fake) == 8 * 20


def test_a_stop_kills_every_seed_even_when_the_log_is_lost(fake, monkeypatch):
    procs, popen = [], runner.subprocess.Popen

    def record(*args, **kw):
        procs.append(popen(*args, **kw))
        return procs[-1]

    def stop(_):
        if len(procs) == 3:
            monkeypatch.setattr(runner, "open", lost, raising=False)
            raise KeyboardInterrupt

    def lost(*args, **kw):
        raise OSError(5, "the folder is away")

    monkeypatch.setattr(runner.subprocess, "Popen", record)
    monkeypatch.setattr(runner.time, "sleep", stop)
    with pytest.raises(KeyboardInterrupt):
        runner.run("admission", "gc.m1", fake["out"], 3)
    assert len(procs) == 3 and all(p.returncode is not None for p in procs)


def test_a_seed_that_waits_for_the_folder_is_moved_at_a_stop(fake, monkeypatch):
    left = _fails_first(monkeypatch, runner.shutil, "copyfile", 1)
    real = time.sleep

    def stop(seconds):
        if not left[0]:
            raise KeyboardInterrupt
        real(seconds)

    monkeypatch.setattr(runner.time, "sleep", stop)
    with pytest.raises(KeyboardInterrupt):
        runner.run("admission", "gc.m1", fake["out"], 1)
    folder = runner.folder_of(fake["out"], "admission", "gc.m1")
    assert [p.name for p in folder.glob("*.json")] == ["gc.m1-200.json"]


def test_a_process_that_may_not_be_touched_is_passed_over(monkeypatch):
    class Gone:
        def suspend(self):
            raise runner.psutil.AccessDenied(1)

    monkeypatch.setattr(runner, "tree", lambda proc: [Gone(), Gone()])
    runner.each(None, "suspend")


def test_a_decision_is_written_to_the_log(fake, monkeypatch):
    monkeypatch.setattr(runner, "others_running", list)
    monkeypatch.setattr(runner.psutil.Process, "nice", lambda *a: None)
    _write(fake["out"], "admission", t._admission())
    assert runner.main(["admission", "--out", str(fake["out"])]) == 0
    _write(fake["out"], "first", t._rows(42, {"learned": 5, "none": 4}))
    assert runner.main(["first", "--out", str(fake["out"])]) == 0
    log = (fake["out"] / "runs.log").read_text(encoding="utf-8")
    assert " ADMITTED gc.m1" in log and " LOOK: STOP gc.m1" in log


def test_a_folder_of_other_code_is_refused(fake, monkeypatch):
    _write(fake["out"], "admission", t._admission()[:3])
    monkeypatch.setattr(gc, "code_identity", lambda: {**t.CODE, "machine": "other"})
    with pytest.raises(runner.Refused, match="CODE"):
        runner.run("admission", "gc.m1", fake["out"], 1)


def test_main_seeds_wait_for_admission_and_the_rest_for_the_look(claimed, tmp_path):  # noqa: F811
    with pytest.raises(runner.Refused, match="MISSING"):
        runner.may_start("first", "gc.m1", tmp_path)
    _write(tmp_path, "admission", t._admission(planted=6))
    with pytest.raises(runner.Refused, match="ORDER"):
        runner.may_start("first", "gc.m1", tmp_path)
    _write(tmp_path, "admission", t._admission())
    runner.may_start("first", "gc.m1", tmp_path)
    with pytest.raises(runner.Refused, match="MISSING"):
        runner.may_start("rest", "gc.m1", tmp_path)
    _write(tmp_path, "first", t._rows(42, {"learned": 5, "none": 4}))
    with pytest.raises(runner.Refused, match="LOOK"):
        runner.may_start("rest", "gc.m1", tmp_path)
    _write(tmp_path, "first", t._rows(42, {"learned": 20, "none": 4}))
    runner.may_start("rest", "gc.m1", tmp_path)


def test_the_reserve_problem_waits_until_the_main_one_failed(claimed, tmp_path):  # noqa: F811
    _write(tmp_path, "admission", t._admission())
    with pytest.raises(runner.Refused, match="ORDER"):
        runner.may_start("admission", "gc.u", tmp_path)
    _write(tmp_path, "admission", t._admission(planted=6))
    runner.may_start("admission", "gc.u", tmp_path)


def test_the_two_halves_are_the_claimed_seeds_in_order(claimed):  # noqa: F811
    first, rest = (runner.seeds_of(s, "gc.m1") for s in ("first", "rest"))
    assert len(first) == len(rest) == 42 and first + rest == claimed["main"]


def test_nothing_starts_before_the_freeze(claimed, monkeypatch):  # noqa: F811
    monkeypatch.setattr(gc, "FROZEN", None)
    with pytest.raises(runner.Refused, match="SEEDS"):
        runner.seeds_of("admission", "gc.m1")


def test_the_driver_gets_the_admission_folder_and_only_a_rehearsal_names_arms():
    cmd = runner.command("gc.m1", 5, "o", "a", None)
    assert cmd[-2:] == ["--admission", "a"] and "--arms" not in cmd
    assert runner.command("gc.m1", 9900, "o", None, "none,planted")[-2:] == [
        "--arms",
        "none,planted",
    ]
