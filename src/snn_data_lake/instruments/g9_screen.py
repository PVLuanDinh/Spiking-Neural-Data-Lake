# distinct-from: instruments/growth_confirm.py -- that asks whether learned units beat random ones on saved brains; this asks whether G9's need question can be put to one problem, on G9's own arms
"""G9's screen (sign-off text r9, S5; signed by reviewers C and D 2026-12-23): 8 seeds, uncounted, 4 arms.

Per seed, each arm in its own throwaway home through `g9_recut_run.run_row`:
  N0   no growth effect, its reader never restarts     gates
  N0R  no growth effect, restarts as the engine does   gates
  A0   the engine                                      gates
  A5   A0's units from the start                       reported only

Every arm runs all 16 attempts and is scored once, by the fresh process's held-out read. The held-out
items are also read after the first attempt: by then A0 and both N0 forms have had the same teaching and
no unit, so an answer that differs is a fault and voids their rows.

LOCKED while `VERDICT` or `BOARD_LINE` is blank. `hold` refuses every seed but the exposed fixture seed until the growth
confirmation has passed and its stop rule does not apply. Filling them in is a dated commit that C
and D review, never an argument or an environment variable. A claimed seed writes to the one folder
`OUT`: "a seed is read once" holds per folder. A seed stopped from outside (`OUTSIDE`, a closed list) is
repeated whole with `--again`; its cut file is kept in `parts/` and must equal the repeat, clocks aside.
A seed that failed by its own error is never repeated.

Bare invocation is the self-check. `--seed 9900 --epochs 1 --out DIR` is a rehearsal on c1d.
"""

import argparse
import contextlib
import errno
import glob
import hashlib
import importlib.util
import json
import os
import platform
import subprocess
import sys
import tempfile

from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import G9StoppedOutside

#: the growth confirmation's verdict on its 84 main seeds of `PROBLEM`, copied from its own record:
#: the verdict's name, the seeds its `learned` and `none` arms got right, the record's sha256
VERDICT = {"name": None, "learned": None, "no_units": None, "record": None}
LEARNED_STOP, LEAD_STOP = 46, 21  # the stop rule: at or under either, no screen (sign-off r9, HOLD)
PROBLEM = "gc.m1"  # S3: M1, whose verdict lifts the hold
#: S9: the first 8 of the clean list in g9-seed-block-PROPOSAL-1224.md
SEEDS = (672064, 672192, 672256, 672320, 672448, 672512, 672576, 672640)
BOARD_LINE = (
    None  # the seed board's line that claims these 8, written by the keeper after the verdict
)
OUT = "/mnt/project-files/g9/screen-1228"  # the one folder of the claimed seeds' files
REHEARSAL_SEED, REHEARSAL_PROBLEM = 9900, "c1d"

ARMS = ("N0", "N0R", "A0", "A5")  # A0 before A5, whose size is A0's
GATES = ("N0", "N0R", "A0")
EPOCHS, ATTEMPTS, SLEEP_TICKS = 25, 16, 10
SEEDS_WANTED, N0_MOST, A0_LEAST = 8, 2, 6
#: S4: a run that fell short, or whose end read failed, is a VOID row. Every other refusal is a wrong
#: pose and stops the driver
SHORT = (
    "G9_FRESH_READ_FAILED",
    "G9_SCHEDULE_SHORT",
    "G9_UNITS_SHORT",
    "G9_N0_SHORT",
    "G9_A5_SHORT",
    "G9_A5_GREW",
    "G9_BLOCK_BATCH:",  # a brain that ran past its seed's own numbers midway
)


#: a run stopped by one of these says nothing about the seed (reviewers C and D, 2026-12-28). A crash
#: (signal 6 or 11) is not one of them
OUTSIDE = (
    "signal 1",
    "signal 2",
    "signal 9",
    "signal 15",
    "out of memory",
    "disk full",
    "container lost",
)
#: set before Python starts, for a claimed seed: one thread and one kernel set, on any cloud processor
MATH = {
    "OMP_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_CORETYPE": "Haswell",
}
CLOCKS = ("cost", "cpu_s", "code")  # what may differ between a cut run and its repeat


#: the files a brain perceives with, the same four in every container (reviewer A, 2026-12-28)
PERCEPTION = {
    "SNN_EPROP_CKPT": "9b471619e39acfa03731b5817e324218ec2eac525844ab9dd528dc2f872cf9d3",
    "SNN_PERCEPTION_PACK": "9863a50ead6190ae94673c9687284b834a3e2de8aea2cb0c2c8d60faf06d385d",
    "SNN_EPROP_AUDIO_CKPT": "6b32f9eb38beeca391e8e95cfa3f3821f1213e1a286f2301066d6816f04b97d5",
    "SNN_SHD_PACK": "295eef1755e2993ab5a77dcfb8f7f8cf3624181b50772d1fe4ca1bfc66e87c3a",
}
#: `fixture_digest` of the reference run (reviewer B, 2026-12-28): a container whose rehearsal rows
#: differ from it runs no claimed seed. Taken again 2027-01-01 on main f9fccb6de: every value of 2026-12-28 is
#: the same, and the reads have the new `taught_*` fields
FIXTURE = "a0d36056db3d98af2c4ecb3d0bbbcdbd17f38a7eeca0f572a32041750f13f8c9"


class ScreenRefused(ValueError):
    """A run or a reading refused by name (the message starts with the name)."""


def _need(ok, why):
    if not ok:
        raise ScreenRefused(why)


def hold():
    """Why no claimed seed may run (sign-off text r9, HOLD and its stop rule), or None."""
    if None in VERDICT.values():
        return "the growth confirmation's verdict is not filled in"
    if VERDICT["name"] != "PASS":
        return f"the growth confirmation says {VERDICT['name']}"
    learned, lead = VERDICT["learned"], VERDICT["learned"] - VERDICT["no_units"]
    if learned <= LEARNED_STOP or lead <= LEAD_STOP:
        return f"growth helps, but too weakly for G9: {learned} of 84 right, net lead {lead}"
    if BOARD_LINE is None:
        return "the seed board does not claim the screen's seeds yet"
    return None


def check_run(seed, problem_id, epochs):
    """Refuse what this run may not touch, before anything is built."""
    if seed == REHEARSAL_SEED:
        _need(
            problem_id == REHEARSAL_PROBLEM,
            f"PROBLEM: a rehearsal runs on {REHEARSAL_PROBLEM}, not {problem_id!r}",
        )
        return
    why = hold()
    _need(why is None, f"HOLD: {why}")
    _need(seed in SEEDS, f"SEED: {seed!r} is not claimed for the screen")
    check_claimed(problem_id, epochs)


def check_claimed(problem_id, epochs):
    """What every claimed seed needs, the screen's and the pilot's (`g9_pilot`)."""
    from snn_data_lake.instruments.growth_confirm import code_identity

    _need(problem_id == PROBLEM, f"PROBLEM: {problem_id!r}")
    _need(epochs == EPOCHS, f"EPOCHS: a claimed seed runs {EPOCHS}")
    _need(code_identity()["clean"], "CODE: a claimed seed runs on committed code only")
    _need({k: os.environ.get(k) for k in MATH} == MATH, f"MATH: a claimed seed runs under {MATH}")
    assets = perception()["assets"]
    other = [k for k, sha in PERCEPTION.items() if assets.get(k) != sha]
    _need(not other, f"PERCEPTION: {other} in models/ missing or not the registered file")


def back_row(ordinal):
    """The one return row of `say.back`'s unit `ordinal` (A and B, 2026-12-28): GREET and GOAL in turn, at
    the weight `pairs_group` already uses. The 0.2 of every other pose is too weak to change a spike."""
    from snn_data_lake.readout.taught_problems import LABELS

    return {"source": LABELS[ordinal % 2], "sign": 1, "weight": 1.0, "delay": 0}


def pose_for(problem_id, seed, epochs):
    """`G9Arm`'s pose (S1, S4, Q5): the growth confirmation's `learned` arm on G9's schedule."""
    from snn_data_lake.growth.growth_loop import G9_BLOCK
    from snn_data_lake.instruments import growth_confirm as gc
    from snn_data_lake.readout.taught_problems import BACK_PROBLEMS

    block = None if seed == REHEARSAL_SEED else G9_BLOCK

    def pose(brain, problem, arm_id):
        arm = "start" if arm_id == "A5" else "learned"
        _, kw = gc.pose(brain, problem_id, seed, arm, epochs, allowed_block=block)
        kw.pop("scope", None)  # one problem, on a brain without the multi-problem port
        fix = {"source": kw["growth_fix"]["source"]}  # the engine's own check: S4 names no other
        if arm_id not in ("N0", "A5"):
            fix["restart"] = "start_weights.v1"
        kw.update(growth_fix=fix, attempt_first=True, fixed_schedule=True)
        if arm_id in ("N0", "N0R"):
            del kw["feed_law"]
            zero = [0.0] * brain.reservoir.n
            kw["projections"] = {k: {**e, "feed": zero} for k, e in kw["projections"].items()}
        if problem_id in BACK_PROBLEMS:  # this problem alone sends the answers back
            kw["projections"] = {
                k: {**e, "return": [back_row(int(k))]} for k, e in kw["projections"].items()
            }
        return kw

    return pose


@contextlib.contextmanager
def drive_lines():
    """S2's condition 4, reported only: for each read while open, the lines that spoke for the winning
    label, how many carry 95% of its drive, and their effective count (`widening_runs`' measures)."""
    from snn_data_lake.instruments.widening_runs import eff, lines95
    from snn_data_lake.readout.event_code import EventCodeLearner

    real, rows = EventCodeLearner._label_drives, []

    def recorded(self, code):
        drives = real(self, code)
        weights = self.neurons[drives.index(max(drives))].w
        shares = [abs(weights[i]) for i, t in enumerate(code) if t is not None]
        rows.append({"spoke": len(shares), "lines95": lines95(shares), "effective": eff(shares)})
        return drives

    EventCodeLearner._label_drives = recorded
    try:
        yield rows
    finally:
        EventCodeLearner._label_drives = real


def run_arm(seed, problem_id, arm_id, epochs, size=None):
    """One arm's row. `size`: A5's presize, the units A0 ended with on this seed."""
    from snn_data_lake.growth.growth_loop import SeedBlockSpent
    from snn_data_lake.instruments import g9_recut_run as rr
    from snn_data_lake.instruments.growth_confirm import held_answers
    from snn_data_lake.readout.taught_problems import PROBLEMS

    first, last, done, problem = [], [], [], PROBLEMS[problem_id]
    truth = [problem.label(seed, item) for item in problem.items(seed, "future")]

    def after_attempt(brain, pid):
        """Held-out answers after the first attempt, and the reader's lines after the last; they
        decide nothing in the run."""

        def read():
            with drive_lines() as rows:
                answers = held_answers(brain, pid, seed)
            return answers, rows[:: len(rows) // len(answers)]  # the reader is asked twice a read

        done.append(pid)
        if len(done) in (1, ATTEMPTS):
            answers, rows = rr.learning_off(lambda: rr.learning_digest(brain), read)
            if not first:
                first.append(answers)
            last[:] = rows

    pose = pose_for(problem_id, seed, epochs)
    if arm_id == "A5":
        base = pose
        pose = lambda *a: {**base(*a), "presize": size}  # noqa: E731
    arm = G9Arm(arm_id, pose=pose, sleep_ticks=SLEEP_TICKS, after_attempt=after_attempt)
    row = {"seed": seed, "problem": problem_id, "arm": arm_id, "epochs": epochs}
    row["rehearsal"] = seed == REHEARSAL_SEED
    try:
        run = rr.run_row((problem_id,), arm, seed=seed)
    except (G9ArmRefused, rr.G9RunRefused, SeedBlockSpent) as e:
        if not str(e).startswith(SHORT):
            raise
        return {**row, "void": str(e)}
    (taught,), void = arm.taught, run["void"]
    row.update(void=void, taught=taught, slept=arm.slept, return_signals=run["return_signals"])
    row.update(first_answers=first[0], first_right=first[0] == truth, drive_lines=last)
    if void is None:
        (read,), (off,) = run["reads"], run["silenced_reads"]
        row.update(read=read, silenced=off, solved=read["right"] == read["n"])
        if arm_id == "A0" and "right" not in off:  # no reach reading, which is not "no reach"
            row["void"] = f"G9_SILENCED_READ_REFUSED: {off}"
    return row


def void_first_attempts(rows):
    """S5: after the first attempt A0 and both N0 forms agree on every answer, else all three are void."""
    held = [r for r in rows if r["arm"] in GATES and "first_answers" in r]
    if len({tuple(r["first_answers"]) for r in held}) > 1:
        for r in held:
            r["void"] = (
                r["void"] or "G9_FIRST_ATTEMPT_DIFFERS: A0, N0 and N0R had the same teaching"
            )
    return rows


def perception():
    """The perception tier and files a brain boots with here, as the brain itself names them."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        brain = make_brain(seed=REHEARSAL_SEED, persist=True)
        try:
            return {k: brain._perception_boot[k] for k in ("tier", "real", "audio", "assets")}
        finally:
            brain.close()


def _processor():
    try:
        with open("/proc/cpuinfo", encoding="utf-8") as f:
            return next(x.split(":", 1)[1].strip() for x in f if x.startswith("model name"))
    except (OSError, StopIteration):
        return platform.processor()


def code_named():
    """The code of a row: `growth_confirm.code_identity`, the native build's own bytes, and what else
    could move a number: the processor, the math library's settings and the perception files."""
    from snn_data_lake.instruments.growth_confirm import code_identity

    with open(importlib.util.find_spec("snn_data_lake._native").origin, "rb") as f:
        native = hashlib.sha256(f.read()).hexdigest()
    return {
        **code_identity(),
        "native": native,
        "processor": _processor(),
        "math": {k: os.environ.get(k) for k in MATH},
        "perception": perception(),
    }


def run_seed(seed, problem_id, epochs, keep, arms=ARMS, check=check_run):
    """All arms of one seed; `keep(row)` saves each as it finishes. A5 needs A0's size, so it is
    void when A0's run fell short."""
    from snn_data_lake.instruments.growth_confirm import _same_code, code_identity

    check(seed, problem_id, epochs)
    code, named, rows = code_identity(), code_named(), []
    for arm_id in arms:
        size = None
        if arm_id == "A5":
            a0 = rows[arms.index("A0")]
            if "taught" not in a0:
                keep({**a0, "arm": "A5", "void": "G9_A5_UNSIZED: A0's run fell short"})
                continue
            size = len(a0["taught"]["unit_ids"])
        rows.append(run_arm(seed, problem_id, arm_id, epochs, size))
        _same_code(code)
        rows[-1]["code"] = named
        keep(rows[-1])


def load(path, arms=ARMS):
    """One seed's rows from its file. An arm the driver never finished is a VOID row, by name."""
    with open(path, encoding="utf-8") as f:
        head, *lines = f.read().split("\n")
    done = [json.loads(line) for line in lines[:-1]]  # the last piece is empty or cut off
    rows = {r["arm"]: r for r in done if "arm" in r}
    why = next((r["failed"] for r in done if "failed" in r), "the driver stopped before its row")
    lost = {**json.loads(head), "void": f"G9_ARM_LOST: {why}"}
    return void_first_attempts([rows.get(a, {**lost, "arm": a}) for a in arms])


def _parts(path):
    folder, name = os.path.split(path)
    return sorted(
        glob.glob(os.path.join(folder, "parts", f"{name.removesuffix('.jsonl')}.*.jsonl"))
    )


def set_aside(path, arms=ARMS):
    """Move a cut seed's file to `parts/` before its repeat, and return the number of the new start."""
    start = len(_parts(path)) + 1
    if start > 1 and not os.path.exists(path):  # a repeat that stopped before its file
        return start
    _need(os.path.exists(path), f"AGAIN: {path} was never started")
    rows = load(path, arms)
    with open(path, encoding="utf-8") as f:
        failed = [json.loads(x)["failed"] for x in f.read().split("\n")[1:-1] if '"failed": ' in x]
    _need(not failed, f"FAILED: {''.join(failed)}; a seed's own error is never repeated")
    _need(
        any(str(r["void"]).startswith("G9_ARM_LOST") for r in rows),
        f"DONE: {path} is whole; a seed is read once",
    )
    stem = os.path.basename(path).removesuffix(".jsonl")
    parts = os.path.join(os.path.dirname(path), "parts")
    os.makedirs(parts, exist_ok=True)
    os.rename(path, os.path.join(parts, f"{stem}.{start}.jsonl"))
    return start + 1


def _timeless(value):
    if isinstance(value, dict):
        return {k: _timeless(v) for k, v in value.items() if k not in CLOCKS}
    return [_timeless(v) for v in value] if isinstance(value, list) else value


def compare(path, arms=ARMS):
    """Every whole row of a seed's cut runs equals the finished file's, clocks aside."""
    name = os.path.basename(path)
    now = {r["arm"]: _timeless(r) for r in load(path, arms)}
    for part in _parts(path):
        for row in load(part, arms):
            if not str(row["void"]).startswith("G9_ARM_LOST"):
                same = _timeless(row) == now[row["arm"]]
                _need(same, f"REPEAT: {part} and {name} differ on {row['arm']}")


def fixture_digest():
    """The rehearsal's four rows, run here in a process of its own, as one hash, clocks aside."""
    with tempfile.TemporaryDirectory() as out:
        command = [sys.executable, "-m", "snn_data_lake.instruments.g9_screen"]
        command += ["--seed", str(REHEARSAL_SEED), "--epochs", "1", "--out", out]
        subprocess.run(command, check=True)
        rows = load(os.path.join(out, f"{REHEARSAL_PROBLEM}-{REHEARSAL_SEED}.jsonl"))
    return hashlib.sha256(json.dumps(_timeless(rows), sort_keys=True).encode()).hexdigest()


def machine_alarm(learned):
    """The most A0 seeds right of 8 that still has under 5% chance at A0's planned rate, the one-sided
    80% lower limit of the confirmation's `learned` of 84 (S7). At or under it, the machine is the first
    suspect, and the screen goes to A and B before any size is fixed (reviewer A, 2026-12-28)."""
    from snn_data_lake.instruments.aii_o6_design import cp_lower, tail_ge

    p = cp_lower(learned, 84, 0.8)
    return max(k for k in range(-1, SEEDS_WANTED) if 1 - tail_ge(SEEDS_WANTED, p, k + 1) < 0.05)


def _reached(row):
    """Silencing the grown units lowers the right count."""
    return row["silenced"]["right"] < row["read"]["right"]


def check_rows(rows, seeds, arms_of):
    """`rows` hold each arm of each claimed seed once, on the registered problem, from one build."""
    want = {(s, a) for s in seeds for a in arms_of(s)}
    _need(
        len(rows) == len(want) and {(r["seed"], r["arm"]) for r in rows} == want,
        f"ROWS: want one row for each arm {ARMS} on each of the {len(seeds)} claimed seeds",
    )
    # containers may differ between seeds, never within one (C, 2026-12-28); the code never
    own = {"machine": None, "processor": None}
    one = {json.dumps([r["problem"], {**r["code"], **own}], sort_keys=True) for r in rows}
    _need(
        len(one) == 1
        and len({(r["seed"], r["code"].get("machine")) for r in rows}) == len(seeds)
        and rows[0]["problem"] == PROBLEM
        and rows[0]["code"]["clean"]
        and all(r["epochs"] == EPOCHS and not r["rehearsal"] for r in rows),
        f"ROWS: want the registered problem, one committed code version, {EPOCHS} epochs, no rehearsal",
    )


def reading(rows):
    """S5's reading of the whole screen: the first rule that applies. No stop is a null about growth."""
    table = {(r["seed"], r["arm"]): r for r in rows}
    seeds = sorted(SEEDS)
    check_rows(rows, seeds, lambda seed: ARMS)
    valid = {a: [table[s, a] for s in seeds if table[s, a]["void"] is None] for a in ARMS}
    solved = {a: sum(r["solved"] for r in valid[a]) for a in ARMS}
    reach = sum(r["solved"] and _reached(r) for r in valid["A0"])
    if min(len(valid[a]) for a in GATES) < SEEDS_WANTED:
        name = "BACK TO C AND D: fewer than 8 valid rows in a gating arm"
    elif max(solved["N0"], solved["N0R"]) > N0_MOST:
        name = "STOP: this problem cannot test need"
    elif solved["A0"] < A0_LEAST:
        name = "STOP: engine floor on dev seeds"
    elif not reach:
        name = "STOP: growth did not reach the answers"
    else:
        name = "GO"
    learned = VERDICT["learned"]
    return {
        "reading": name,
        "solved": solved,
        "valid": {a: len(valid[a]) for a in ARMS},
        "void": [[r["seed"], r["arm"], r["void"]] for r in rows if r["void"] is not None],
        "a0_solved_and_reached": reach,
        "machine_suspect": None if learned is None else solved["A0"] <= machine_alarm(learned),
        # right on all 12 at first, not on all 48 at the end: one slip in 48 answers counts as harm
        "harm_by_growth": sum(r["first_right"] and not r["solved"] for r in valid["A0"]),
        "first_attempt_right": {a: sum(r["first_right"] for r in valid[a]) for a in ARMS},
        "checks_passed": {a: [r["taught"]["passed"] for r in valid[a]] for a in ARMS},
    }


# ---- self-check and command line --------------------------------------------------------------------


def _refuses(fn, name):
    try:
        fn()
    except ScreenRefused as e:
        return str(e).startswith(name)
    return False


def self_check():
    checks = {
        "an unclaimed seed is refused, by the hold while it stands": _refuses(
            lambda: check_run(9080, "gc.m1", EPOCHS), ("HOLD", "SEED")
        ),
        "a rehearsal on the confirmation's problem is refused": _refuses(
            lambda: check_run(REHEARSAL_SEED, "gc.m1", 1), "PROBLEM"
        ),
        "a missing row is refused": _refuses(lambda: reading([]), "ROWS"),
    }
    for name, ok in checks.items():
        print(f"{'OK' if ok else 'FAIL'} {name}")
    return 0 if all(checks.values()) else 1


def start_seed(args, problem_id, out, arms, run):
    """One seed into its own new file, through `run(seed, problem_id, epochs, keep)`."""
    _need(
        args.seed == REHEARSAL_SEED or os.path.abspath(args.out) == out,
        f"OUT: a claimed seed's file goes to {out}",
    )
    path = os.path.join(args.out, f"{problem_id}-{args.seed}.jsonl")
    if args.seed != REHEARSAL_SEED:
        _need(
            fixture_digest() == FIXTURE, "FIXTURE: seed 9900 reads differently here; A and B first"
        )
    start = 1 if args.again is None else set_aside(path, arms)
    _need(not os.path.exists(path), f"DONE: {path} exists; a seed is read once")
    _need(args.again or not _parts(path), f"DONE: {path} was started before; see --again")

    head = {"seed": args.seed, "problem": problem_id, "epochs": args.epochs}
    head.update(rehearsal=args.seed == REHEARSAL_SEED, code=code_named())
    head.update(start=start, again=args.again)
    with open(path, "x", encoding="utf-8") as f:  # a run that broke off: see `set_aside`

        def keep(row):
            f.write(json.dumps(row) + "\n")
            f.flush()
            os.fsync(f.fileno())
            if "arm" in row:
                print(json.dumps({k: row[k] for k in ("seed", "arm", "void")}), flush=True)

        keep(head)
        try:
            run(args.seed, problem_id, args.epochs, keep)
        except G9StoppedOutside as e:
            keep({"outside": str(e)})
            raise
        except Exception as e:
            if not isinstance(e, MemoryError) and getattr(e, "errno", None) != errno.ENOSPC:
                keep({"failed": f"{type(e).__name__}: {e}"})
            raise


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--epochs", type=int, default=EPOCHS, help="for a rehearsal only")
    ap.add_argument("--out", help="folder for the seed's file; an existing file is never replaced")
    ap.add_argument("--again", choices=OUTSIDE, help="repeat a seed stopped from outside, by what")
    ap.add_argument("--read", metavar="DIR", help="print the reading of the claimed seeds' files")
    args = ap.parse_args(argv)
    if args.read is not None:
        paths = [os.path.join(args.read, f"{PROBLEM}-{s}.jsonl") for s in SEEDS]
        _need(all(map(os.path.exists, paths)), "ROWS: a claimed seed has no file")
        for path in paths:
            compare(path)
        print(json.dumps(reading([row for p in paths for row in load(p)])))
        return 0
    if args.seed is None:
        return self_check()
    if args.out is None:
        ap.error("--seed needs --out")
    problem_id = REHEARSAL_PROBLEM if args.seed == REHEARSAL_SEED else PROBLEM
    check_run(args.seed, problem_id, args.epochs)
    start_seed(args, problem_id, OUT, ARMS, run_seed)
    return 0


if __name__ == "__main__":
    sys.exit(main())
