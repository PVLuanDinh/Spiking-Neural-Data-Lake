"""Runs the growth confirmation's seeds, several at a time, on the PC or in the cloud, and can pause.

    python tools/growth_confirm_run.py STAGE --out DIR [--problem gc.m1] [--jobs 12]

Stages, in the plan's order (plan r4 of 2026-12-23, sections 7 and 9):
  practice   exposed seed 9900, no units and planted units: how fast is this machine?
  admission  the problem's 8 admission seeds, then: admitted or not
  first      the first 42 main seeds, only after admission, then the one look: stop or go on
  rest       the other 42 main seeds, only if the look did not say stop
  report     the six-word case (--problem gc.m1x6), then its counts
  verdict    reads the 84 main seeds; runs nothing

Every decision is the driver's own (`instruments/growth_confirm.py`). This file only starts its processes.

DIR/control.txt steers a run while it goes on; it is read every two seconds:
  run        go on (also: no file); an empty or unreadable file keeps the last setting
  hold       start no further seed; the running ones finish
  pause      also freeze the running ones where they are; they keep their memory
  a number   at most so many seeds at once

A seed that ends without a result has crashed. It is run once more, whole; after a second crash it is left
out and named at the end. The next command gives it two more starts, and the log keeps every crash. Every
start and end goes to DIR/runs.log. A seed counts as done once its file is in DIR, so the same command goes
on after a stop. Ctrl+C ends the running seeds; they start again whole. While DIR cannot be written, the
seeds run on, and their files and the log's lines are written when it is back."""

import argparse
import contextlib
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import psutil

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from snn_data_lake.instruments import growth_confirm as gc  # noqa: E402

DRIVER = "snn_data_lake.instruments.growth_confirm"
USE = {"admission": "admission", "first": "main", "rest": "main", "report": "report"}
POLL = 2.0


class Refused(SystemExit):
    """This run may not start; the message says why."""


def command(problem, seed, out, admission, arms):
    cmd = [sys.executable, "-P", "-m", DRIVER, "--seed", str(seed), "--problem", problem]
    cmd += ["--out", str(out)]
    cmd += ["--arms", arms] if arms else []
    return cmd + (["--admission", str(admission)] if admission else [])


def seeds_of(stage, problem):
    if stage == "practice":
        return (gc.EXPOSED[0],)
    seeds = tuple(gc.CLAIMED.get(problem, {}).get(USE[stage], ()))
    if not seeds or gc.FROZEN is None:
        raise Refused(f"SEEDS: none is claimed for {problem}, {USE[stage]}")
    look = gc.SEEDS_LOOK
    return {"first": seeds[:look], "rest": seeds[look:]}.get(stage, seeds)


def rows_of(folder, problem, seeds):
    """Every row of these seeds; a seed without its file is refused by name."""
    paths = [folder / f"{problem}-{s}.json" for s in seeds]
    missing = [p.name for p in paths if not p.exists()]
    if missing:
        raise Refused(f"MISSING: {', '.join(missing)}")
    return [row for p in paths for row in json.loads(p.read_text(encoding="utf-8"))]


def folder_of(out, stage, problem):
    return out / ("practice" if stage == "practice" else f"{problem}-{USE[stage]}")


def may_start(stage, problem, out):
    """The plan's order. The driver itself checks admission again for each main seed."""

    def admitted(p):
        seeds = seeds_of("admission", p)
        return gc.admitted(rows_of(folder_of(out, "admission", p), p, seeds))

    if stage == "admission" and problem == "gc.u" and admitted("gc.m1"):
        raise Refused("ORDER: the reserve problem runs only after gc.m1 failed its admission")
    if stage in ("first", "rest") and not admitted(problem):
        raise Refused(f"ORDER: {problem} did not pass its admission")
    if stage == "rest":
        first = rows_of(folder_of(out, "first", problem), problem, seeds_of("first", problem))
        if gc.futility(first):
            raise Refused("LOOK: the look after 42 seeds said stop")


def others_running():
    """Processes of another run of this script or of the driver (this process and its parents aside)."""
    me = {os.getpid(), *(p.pid for p in psutil.Process().parents())}
    found = []
    for p in psutil.process_iter(["pid", "cmdline"]):
        line = p.info["cmdline"] or []
        runner = any(Path(a).name == Path(__file__).name for a in line[1:3])
        if p.info["pid"] not in me and (DRIVER in line or runner):
            found.append(p.info["pid"])
    return found


def tree(proc):
    """A child and everything under it: on Windows a venv's python.exe starts the real one below itself."""
    try:
        top = psutil.Process(proc.pid)
        return [top, *top.children(recursive=True)]
    except psutil.NoSuchProcess:
        return []


def each(proc, action):
    for p in tree(proc):
        try:
            getattr(p, action)()
        except psutil.Error:  # it has just ended, or is ending
            pass


def control(path, jobs, last=None):
    """(how many seeds may run at once, whether the running ones are frozen). An unknown word holds. A file
    that is empty, half written or in use says nothing yet: `last` stays."""
    try:
        raw = path.read_bytes()
        word = raw.decode("utf-16" if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig")
    except FileNotFoundError:
        return jobs, False
    except (OSError, UnicodeError):
        return last or (jobs, False)
    word = word.strip().lower()
    if not word:
        return last or (jobs, False)
    if word == "run":
        return jobs, False
    return (int(word) if word.isdecimal() else 0), word == "pause"


class Log:
    """Prints a line and adds it to the file. Lines the file does not take wait for the next call."""

    def __init__(self, path):
        self.path, self.owed = path, []

    def __call__(self, text):
        line = f"{datetime.datetime.now(datetime.UTC):%Y-%m-%dT%H:%M:%SZ} {text}"
        self.owed.append(line + "\n")
        with contextlib.suppress(OSError, ValueError):  # a closed console
            print(line, flush=True)
        self.flush()

    def flush(self):
        with contextlib.suppress(OSError):
            if self.owed:
                with open(self.path, "a", encoding="utf-8") as f:
                    f.write("".join(self.owed))
                self.owed = []


def run(stage, problem, out, jobs):
    """Run every seed of the stage that has no file yet. Returns the seeds that crashed twice."""
    seeds, folder = seeds_of(stage, problem), folder_of(out, stage, problem)
    folder.mkdir(parents=True, exist_ok=True)
    logs, note = out / "logs", Log(out / "runs.log")
    logs.mkdir(exist_ok=True)
    admission = folder_of(out, "admission", problem) if stage in ("first", "rest") else None
    arms = "none,planted" if stage == "practice" else None
    env = {**os.environ, "SNDL_LIVE_HOME_GUARD": "1", "OMP_NUM_THREADS": "1"}
    env["PYTHONPATH"] = os.pathsep.join(filter(None, [str(SRC), env.get("PYTHONPATH")]))

    code = gc.code_identity()
    for path in folder.glob("*.json"):
        if json.loads(path.read_text(encoding="utf-8"))[0]["code"] != code:
            raise Refused(f"CODE: {path.name} is from other code or another machine")
    waiting = [s for s in seeds if not (folder / f"{problem}-{s}.json").exists()]
    crashes, running, was, away = dict.fromkeys(waiting, 0), {}, None, None

    def end(seed, proc, tmp):
        """What a seed that has ended leaves behind: its file in the folder, or a crash on the log."""
        name = f"{problem}-{seed}.json"
        if proc.returncode == 0 and (tmp / name).exists():
            shutil.copyfile(tmp / name, folder / (name + ".part"))
            os.replace(folder / (name + ".part"), folder / name)
            note(f"done {problem} {seed}")
        else:
            crashes[seed] += 1
            note(f"CRASH {crashes[seed]} {problem} {seed}: exit {proc.returncode}")
            if crashes[seed] < 2:
                waiting.append(seed)
        del running[seed]
        shutil.rmtree(tmp, ignore_errors=True)

    def start(seed, own):
        tmp = Path(tempfile.mkdtemp(prefix=f"{seed}-", dir=own))
        with open(logs / f"{problem}-{seed}.log", "ab") as f:
            proc = subprocess.Popen(
                command(problem, seed, tmp, admission, arms),
                stdout=f,
                stderr=subprocess.STDOUT,
                env=env,
                cwd=own,
            )
        running[seed] = proc, tmp
        waiting.remove(seed)
        note(f"start {problem} {seed}")

    note(f"begin {stage} {problem}: {len(waiting)} of {len(seeds)} seeds to run, {jobs} at once")
    # Each seed writes to this machine's own disk; only a finished file is moved into the folder.
    with tempfile.TemporaryDirectory(prefix="growth-confirm-", ignore_cleanup_errors=True) as own:
        env["NORD_HOME"] = str(Path(own) / "home")
        os.mkdir(env["NORD_HOME"])
        env["TMPDIR"] = env["TEMP"] = env["TMP"] = own
        try:
            while waiting or running:
                most, frozen = control(out / "control.txt", jobs, was)
                if (most, frozen) != was:
                    was = most, frozen
                    for proc, _ in running.values():
                        each(proc, "suspend" if frozen else "resume")
                    note(f"control: at most {most} at once{', paused' if frozen else ''}")
                try:
                    for seed, (proc, tmp) in list(running.items()):
                        if proc.poll() is not None:
                            end(seed, proc, tmp)
                    while waiting and len(running) < most and not frozen:
                        start(waiting[0], own)
                    away = None
                except OSError as e:  # the folder is away: try again at the next look
                    if str(e) != away:
                        away = str(e)
                        note(f"DISK: {away}")
                note.flush()
                time.sleep(POLL)
        finally:
            ended = [seed for seed, (proc, _) in running.items() if proc.poll() is not None]
            for proc, _ in running.values():
                each(proc, "kill")
            for seed, (proc, tmp) in list(running.items()):
                proc.wait()
                if seed in ended:  # its file was still waiting for the folder
                    with contextlib.suppress(OSError):
                        end(seed, proc, tmp)
                if seed in running:
                    note(f"stopped {problem} {seed}")
    return [s for s, n in crashes.items() if n > 1]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("stage", choices=("practice", *USE, "verdict"))
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--problem", default="gc.m1", choices=gc.CONFIRM)
    ap.add_argument("--jobs", type=int, default=12)
    args = ap.parse_args(argv)
    stage, problem, out = args.stage, args.problem, args.out.resolve()
    if (problem == "gc.m1x6") != (stage == "report"):
        raise Refused("PROBLEM: the six-word case, gc.m1x6, is for `report` and nothing else")
    if stage == "verdict":
        folder = folder_of(out, "first", problem)
        rows = rows_of(folder, problem, seeds_of("first", problem) + seeds_of("rest", problem))
        print(json.dumps(gc.verdict(rows), indent=1))
        return 0
    if others := others_running():
        raise Refused(f"RUNNING: an earlier run is still there, processes {others}")
    may_start(stage, problem, out)
    # the seeds' processes inherit it
    psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS if os.name == "nt" else 10)
    if lost := run(stage, problem, out, args.jobs):
        raise Refused(f"CRASHED TWICE: {lost}; nothing is decided")
    seeds = seeds_of(stage, problem)
    rows, note = rows_of(folder_of(out, stage, problem), problem, seeds), Log(out / "runs.log")
    if stage == "practice":
        print({r["arm"]: round(r["cost"]["cpu_s"] / 60, 1) for r in rows}, "core-minutes")
    elif stage == "admission":
        note(f"{'ADMITTED' if gc.admitted(rows) else 'NOT ADMITTED'} {problem}")
    elif stage == "first":
        note(f"LOOK: {'STOP' if gc.futility(rows) else 'GO ON'} {problem}")
    elif stage == "report":
        print(json.dumps(gc.report(rows), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
