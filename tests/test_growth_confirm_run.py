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
