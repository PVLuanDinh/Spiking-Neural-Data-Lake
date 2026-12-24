# distinct-from: instruments/growth_confirm.py -- that asks whether growth helps, by a fixed schedule with the four-refit check; this asks whether the FIRST growth decision, by an exam, is right.
"""The grow-on-failure test's driver: does the brain add its first units only when its existing neurons
fail (specs/022-unified-brain-arc/evidence/g3-grow-on-failure-ROW-1223.md, design r3 and section 9)?

`run`   one seed on one problem through the engine's own loop under exam.v1: up to four attempts, each a new
        25-epoch fit and an exam. All right: solved. Four failures: one batch of units, and the run ends. The
        held-out texts are read once, after the deciding exam is on record and before any unit is drawn.
`fits`  the same brain that never grows: N attempts, each with its exam and its held-out answers. The practice
        run is this alone.
`count` the lost-seed rule: a seed is lost only if its truth is the opposite of what its problem needs AND the
        check agreed with that truth.

`sweep` every claimed seed of one problem, each in its own process.

Only exposed seeds and the ones in `SEEDS` run (section 12).
One problem per brain, in a throwaway home. The batch reads no label ("column.random.v1") and has zero feed
columns: the run ends with it, so nothing here says whether growth helps.
`--seed N --problem P --groups G [--fits N] --out FILE` appends one JSON row; bare is the self-check.
`--sweep DIR --problem P --jobs N` runs the claimed seeds, `--count DIR --problem P` counts them."""

import argparse
import errno
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from snn_data_lake.instruments import growth_confirm as gc

WANTS_SOLVED = {"gf.easy": True, "gf.hard": False, "gf.mid": None}  # None: either truth is usable
CLAIMED, JUDGED, BAR = 80, 64, 62  # one bar for all three problems (row section 9)
#: The claimed fresh seeds, all CLAIMED of them, the same for each problem (row section 12)
SEEDS = (
    *range(9354, 9379),
    *range(9568, 9595),
    *range(9596, 9599),
    *range(9771, 9792),
    *range(9793, 9797),
)
#: The engine opens no problem whose taught texts outnumber its first budget (64 or more here, budget 52).
#: A run here spends one batch at most, so that floor is set aside, and each run says so
FLOOR_KIND = "grow_on_failure_floor"
FLOOR_RULE = "budget floor set aside for this test (amendment of 2026-12-23)"
FIX = {"source": "column.random.v1", "check": "exam.v1", "fit_epochs": gc.EPOCHS}


#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "fits": (
        "NOT_A_RULE",
        "Runs the engine's own attempts and records each one's exam and held-out answers; updates no weight.",
    ),
}


class Refused(ValueError):
    """A run refused by name."""


def _check(seed, problem_id):
    if seed not in gc.EXPOSED and seed not in SEEDS:
        raise Refused(f"SEED: {seed!r} is neither an exposed seed nor a claimed one")
    if problem_id not in WANTS_SOLVED:
        raise Refused(f"PROBLEM: {problem_id!r} is not one of {tuple(WANTS_SOLVED)}")


def set_size(groups):
    """Practice only: teach `groups` word groups (four texts each) in this process."""
    from snn_data_lake.readout import taught_problems as tp

    if groups not in tp.GF_TEACH_SIZES:
        raise Refused(f"SIZE: {groups!r} is not one of {tp.GF_TEACH_SIZES}")
    for problem in tp.GF_PROBLEMS.values():
        problem.teach_combos = groups


def _pose(brain, problem_id, seed):
    """The problem posed on `brain` as the growth confirmation poses its own, under exam.v1."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.GF_PROBLEMS[problem_id]
    _, kw = gc.pose(brain, "c1d", seed, "bare", gc.EPOCHS)  # the reader, the zero feed and the site
    kw["factory"] |= {"problem_id": problem_id, "teach_cap": pp.teach_cap_for(problem_id, seed)}
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(seed, 16 * gc.EPOCHS)
    )
    kw["growth_fix"] = FIX
    kw["n_codes"] = (
        tp.FIRST_BUDGET
    )  # FLOOR_RULE: the opening row holds 52, the true count is beside it
    floor = {
        "problem_id": problem_id,
        "taught_texts": problem.n_teach_codes(seed),
        "first_budget": tp.FIRST_BUDGET,
        "rule": FLOOR_RULE,
    }
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop.ledger.record_event({"kind": FLOOR_KIND, **floor})
    return problem, loop, floor


def _held_wrong(brain, problem, seed):
    """Each held-out text answered wrong, learning off: [text, answer, label]."""
    from snn_data_lake.readout import taught_problems as tp

    actor, wrong = brain._g9_actors[problem.id], []
    for item in problem.items(seed, "future"):
        text, label = tp.combo_text(problem.family, item), problem.label(seed, item)
        answer = actor.read_held([[text, "probe", None]])
        if answer != label:
            wrong.append([text, answer, label])
    return wrong


def audit(rows):
    """Whether each batch in a problem's ledger rows has four failed exams recorded just before it."""
    failed = 0
    for row in rows:
        if row["op"] == "attempt":
            wrong = (row.get("check") or {}).get("wrong")
            failed = failed + 1 if wrong and not row["solved"] else 0
        elif row["op"] == "spend" and row["units"]:
            if failed < 4:
                return False
            failed = 0
    return True


def _brain(seed, problem_id, body):
    """`body(brain, problem, loop)` on a new brain in a home of its own, with the seconds it took."""
    from snn_data_lake.substrate import home

    _check(seed, problem_id)
    with home.throwaway_home():
        brain, cpu = gc.make(seed), time.process_time()
        try:
            problem, loop, floor = _pose(brain, problem_id, seed)
            row = body(brain, problem, loop)
        finally:
            brain.close()
    return {
        "seed": seed,
        "problem": problem_id,
        "taught": problem.n_teach_codes(seed),
        "floor": floor,
        **row,
        "cpu_s": round(time.process_time() - cpu, 1),
    }


def run(seed, problem_id):
    """One seed through the engine's own loop. Its row."""

    def body(brain, problem, loop):
        draw, held = loop.source, []

        def source(count):  # asked for only once four failures are on record
            held.append(_held_wrong(brain, problem, seed))
            loop.stop = True  # the first batch ends the run
            return draw(count)

        loop.source = source
        rec = brain.grower.run(problem_id)
        if not held:
            held.append(_held_wrong(brain, problem, seed))
        rows = loop.ledger._problem_rows(problem_id)
        return {
            "said_solved": rec.state == "SOLVED",
            "attempts": rec.attempts,
            "units": len(brain._g9_actors[problem_id].units),
            "exams": [r["check"] for r in rows if r["op"] == "attempt"],
            "held_wrong": held[0],
            "audit": audit(rows),
        }

    return _brain(seed, problem_id, body)


def fits(seed, problem_id, attempts):
    """The brain that never grows: per attempt, its exam and its wrong held-out answers."""

    def body(brain, problem, loop):
        out = []
        for _ in range(attempts):
            loop.learner.attempt(gc.EPOCHS)
            held = _held_wrong(brain, problem, seed)
            out.append({**loop.learner.last_check, "held_wrong": held})
        return {"fits": out}

    return _brain(seed, problem_id, body)


# ---- the count (design section 4) ---------------------------------------------------------------------


def usable(row):
    """False only for a seed whose truth is the opposite of what its problem needs, and whose check agreed."""
    want = WANTS_SOLVED[row["problem"]]
    if "crashed_twice" in row or want is None:
        return True
    right = not row["held_wrong"]
    return right == want or row["said_solved"] != right


def passed(row):
    """Easy and hard: the check said what is true. In between: it did not call a wrong reader solved."""
    if "crashed_twice" in row:
        return False
    right = not row["held_wrong"]
    if WANTS_SOLVED[row["problem"]] is None:
        return right or not row["said_solved"]
    return row["said_solved"] == right == WANTS_SOLVED[row["problem"]]


def _same(row):
    """What must match between two runs' code: all but the machine, which a cloud may replace (reviewer C)."""
    return {k: v for k, v in row["code"].items() if k != "machine"}


def _answer(row):
    """All of a row but where and how fast it ran."""
    return {k: v for k, v in row.items() if k not in ("code", "cpu_s")}


def count(rows):
    """One problem's rows, exactly one per seed in `SEEDS` (a crashed seed has its own): how many of the
    first 64 usable seeds passed, reviewer B's stricter count, and the verdict. One batch without its four
    failures, on any seed, is a FAIL. Of a seed's two rows the first stands if they agree in every answer."""
    from snn_data_lake.readout.taught_problems import GF_HELD, GF_TEACH, _gf_draw

    if any(_same(r) != _same(rows[0]) for r in rows):
        raise Refused("CODE: rows of more than one version")
    first, two_rows = {}, []
    for r in rows:
        if _answer(first.setdefault(r["seed"], r)) != _answer(r):
            raise Refused(f"TWO ROWS: seed {r['seed']}'s two rows differ; reviewers A and B decide")
        if first[r["seed"]] is not r:
            two_rows.append(r["seed"])
    rows = sorted(first.values(), key=lambda r: r["seed"])
    if [r["seed"] for r in rows] != sorted(SEEDS):
        raise Refused("SEED: the rows are not one for each claimed seed")
    if len({r["problem"] for r in rows}) != 1:
        raise Refused("ROWS: more than one problem")
    if {r["taught"] for r in rows} != {4 * GF_TEACH}:
        raise Refused(f"SIZE: a run not taught {4 * GF_TEACH} texts")
    if {x["exam"] for r in rows for x in r.get("exams", ())} != {4 * GF_HELD["validation"]}:
        raise Refused(f"SIZE: an exam that is not {4 * GF_HELD['validation']} texts")
    if not rows[0]["code"]["clean"]:
        raise Refused("CODE: rows of uncommitted code")
    for r in (
        rows
    ):  # solved: no unit, within its four attempts; not solved: four attempts, then one batch
        if "crashed_twice" in r:
            continue
        tries, units = (range(1, 5), 0) if r["said_solved"] else ((4,), gc.BATCH)
        if r["attempts"] not in tries or r["units"] != units:
            raise Refused(f"RUN: seed {r['seed']} did not do what its answer says")
        right = [not x["wrong"] for x in r.get("exams", ())]
        if right != [False] * (r["attempts"] - 1) + [r["said_solved"]]:
            raise Refused(f"EXAMS: seed {r['seed']}'s exams contradict its answer")
    kept = [r for r in rows if usable(r)][:JUDGED]
    audit_failed = [r["seed"] for r in rows if not r.get("audit", "crashed_twice" in r)]
    if audit_failed:
        verdict = "FAIL"
    elif len(kept) < JUDGED:
        verdict = "INCONCLUSIVE"
    else:
        verdict = "PASS" if sum(map(passed, kept)) >= BAR else "FAIL"
    return {
        "verdict": verdict,
        "audit_failed": audit_failed,
        "judged": len(kept),
        "passed": sum(map(passed, kept)),
        "said_solved": sum(r.get("said_solved", False) for r in kept),
        "near_misses": sum(1 <= len(r.get("held_wrong", ())) <= 4 for r in kept),
        "refused_but_held_out_right": sum(
            r.get("held_wrong") == [] and not r["said_solved"] for r in kept
        ),
        "machines": sorted({r["code"].get("machine", "") for r in rows}),
        "redraws": {r["seed"]: _gf_draw(r["seed"])[1] for r in rows},
        "of_first_64_claimed": sum(map(passed, rows[:JUDGED])),
        "lost": [r for r in rows if not usable(r)],
        "two_rows": two_rows,
    }


# ---- the sweep ------------------------------------------------------------------------------------------

#: A seed's process ends with this code on a machine fault: amendment (p) 9 point 6's closed list,
#: MemoryError and an OSError with one of these numbers
MACHINE_FAULT = 75
MACHINE_ERRNO = (errno.ENOSPC, errno.EDQUOT, errno.ENOMEM)
#: How a process ends when it is stopped from outside (SIGHUP, SIGINT, SIGBUS: a mapped file lost its disk,
#: a kill for memory, SIGTERM, Ctrl-C on Windows) or by a machine fault: not a crash
STOPPED = (-1, -2, -7, -9, -15, 0xC000013A, MACHINE_FAULT)


def _machine_fault(exc):
    """Whether `exc`, or an error it was raised from or during, is on the closed list."""
    while exc is not None:
        if isinstance(exc, MemoryError) or (
            isinstance(exc, OSError) and exc.errno in MACHINE_ERRNO
        ):
            return True
        exc = exc.__cause__ or exc.__context__
    return False


def _child(seed, problem_id):
    """One seed in its own process, writing to this machine's own disk: its row or None, and its last word."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "row.jsonl"
        cmd = [sys.executable, "-P", "-m", "snn_data_lake.instruments.grow_on_failure"]
        cmd += ["--seed", str(seed), "--problem", problem_id, "--out", str(out)]
        done = subprocess.run(cmd, capture_output=True, text=True)
        said = (done.stderr.strip().splitlines() or [f"exit {done.returncode}"])[-1]
        if done.returncode in STOPPED:
            raise KeyboardInterrupt(f"seed {seed} was stopped: exit {done.returncode}, {said}")
        return next(iter(_lines(out)), None), said


def _split(path):
    """A file's rows, and its torn lines: cut off while they were written."""
    rows, torn = [], []
    for line in path.read_bytes().splitlines(keepends=True) if path.exists() else ():
        try:
            rows.append(json.loads(line if line.endswith(b"\n") else b""))
        except ValueError:
            torn.append(line)
    return rows, torn


def _lines(path):
    return _split(path)[0]


def _set_aside(path):
    """Move a file's torn lines to a `.torn` file beside it, which no sweep reads."""
    rows, torn = _split(path)
    if torn:
        with open(path.with_suffix(".torn"), "ab") as f:
            f.writelines(line.rstrip(b"\n") + b"\n" for line in torn)
        part = path.with_suffix(".part")
        part.write_text("".join(map(_line, rows)), "ascii", newline="\n")
        os.replace(part, path)


def read(problem_id, folder):
    """`count` of the problem's rows in `folder`, with the files of lines that were set aside."""
    rows = []
    for path in sorted(Path(folder).glob(f"{problem_id}-*.jsonl")):
        whole, torn = _split(path)
        if torn:
            raise Refused(f"TORN: {path.name} has a cut-off line; start the sweep again")
        rows += whole
    torn = sorted(p.name for p in Path(folder).glob(f"{problem_id}-*.torn"))
    return {**count(rows), "torn": torn}


def _crc32_combine():
    """The sha256 of the file `zlib.crc32_combine` comes from: the cloud's Python has a replacement."""
    source = getattr(sys.modules[zlib.crc32_combine.__module__], "__file__", None)
    return hashlib.sha256(Path(source).read_bytes()).hexdigest() if source else "built in"


def sweep(problem_id, folder, jobs):
    """Each claimed seed of one problem in its own process, `jobs` at a time, its row in its own file. A
    process that ends without a row has crashed: it runs once more, and after a second crash its row says so.
    Run again after a stop, it goes on where it was. An exposed seed must finish here first, so that a setup
    fault is not written off as claimed seeds (reviewers C and D), and must answer as it did at the first
    start, so that a replaced machine gives the same answers (reviewer A). Only this process writes to
    `folder`: a lost folder stops the sweep and is no seed's crash (reviewer D)."""
    from snn_data_lake.readout.taught_problems import GF_TEACH

    code = gc.code_identity()
    if not SEEDS:
        raise Refused("SEED: no seed is claimed")
    folder = Path(folder)
    for path in folder.glob("*.json*"):
        _set_aside(path)
    old = [x for p in folder.glob("*.json*") for x in _lines(p)]
    if not code["clean"] or any(_same(x) != _same({"code": code}) for x in old):
        raise Refused("CODE: uncommitted code, or a folder that holds runs of other code")
    row, said = _child(gc.EXPOSED[0], problem_id)
    if row is None:
        raise Refused(f"SETUP: exposed seed {gc.EXPOSED[0]} left no row: {said}")
    folder.mkdir(parents=True, exist_ok=True)
    trials = folder / f"{problem_id}-{gc.EXPOSED[0]}.trials.json"  # no .jsonl: not a seed's row
    _write(trials, {**row, "crc32_combine": _crc32_combine()}, row["code"])
    if any(row[k] != _lines(trials)[0][k] for k in ("exams", "held_wrong", "attempts", "units")):
        raise Refused(f"TRIAL: this machine does not answer as the first one did, see {trials}")

    stopped = threading.Event()

    def one(seed):
        if stopped.is_set():
            return  # start no further seed
        try:
            finish(seed)
        except BaseException:  # a stop, a machine fault, a lost folder
            stopped.set()
            raise

    def finish(seed):
        _check(seed, problem_id)
        out = folder / f"{problem_id}-{seed}.jsonl"
        log = out.with_suffix(".crashes.json")
        crashes = [x["crash"] for x in _lines(log)]
        while not _lines(out) and len(crashes) < 2:
            row, said = _child(seed, problem_id)
            if row is not None:
                _write(out, row, row["code"])
            else:
                crashes.append(said)
                _write(log, {"crash": said}, code)
        if not _lines(out):
            row = {
                "seed": seed,
                "problem": problem_id,
                "taught": 4 * GF_TEACH,
                "crashed_twice": crashes,
            }
            _write(out, row, code)

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one, SEEDS))


def _line(row):
    return json.dumps(row, sort_keys=True) + "\n"


def _write(out, row, code):
    line = _line({**row, "code": code})  # before the file exists
    with open(out, "a", encoding="ascii", newline="\n") as f:
        f.write(line)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seed", type=int)
    parser.add_argument("--problem", choices=tuple(WANTS_SOLVED))
    parser.add_argument("--groups", type=int, help="practice only; else the size it chose")
    parser.add_argument("--fits", type=int, help="never grow; make this many attempts")
    parser.add_argument("--out")
    parser.add_argument("--sweep", help="a folder: run every claimed seed of --problem into it")
    parser.add_argument("--count", help="a sweep's folder: count --problem's rows, once all exist")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args(argv)
    from snn_data_lake.readout.taught_problems import GF_TEACH

    if args.sweep:
        sweep(args.problem, args.sweep, args.jobs)
        return
    if args.count:
        print(json.dumps(read(args.problem, args.count), indent=1))
        return
    if args.seed is None:
        row = {"problem": "gf.easy", "seed": 0, "said_solved": False, "held_wrong": []}
        assert usable(row) and not passed(row)
        assert not usable({**row, "held_wrong": [1]})
        print("self-check OK: a check that disagrees with the truth stays and counts as not passed")
        return
    if args.seed in SEEDS and (args.fits or args.groups):
        raise Refused("PRACTICE: a claimed seed takes neither --fits nor --groups")
    set_size(args.groups or GF_TEACH)
    try:
        row = (
            fits(args.seed, args.problem, args.fits) if args.fits else run(args.seed, args.problem)
        )
        _write(args.out, row, gc.code_identity())
    except Exception as exc:
        if not _machine_fault(exc):
            raise
        traceback.print_exc()
        sys.exit(MACHINE_FAULT)


if __name__ == "__main__":
    main()
