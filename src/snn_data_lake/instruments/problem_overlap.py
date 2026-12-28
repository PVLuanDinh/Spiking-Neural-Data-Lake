# distinct-from: instruments/shared_home.py, instruments/growth_confirm.py -- they teach the problems and are called here; this asks what teaching one did to the others
"""Does learning one problem disturb the solved ones that share its sentences? (row P5b of the engine
design of 2026-12-10; specs/022-unified-brain-arc/evidence/overlap-guard-PLAN-1228.md)

One seed on one fixture, each phase in a process of its own, throwaway homes only:
  old      two or three problems are taught, one after the other. Those that pass are read: every sentence of
           theirs and of the new problem, the answer, the lines it drives in the reader, and a digest of
           what the reader learned.
  new      on a copy of that home, one more problem is taught. It shares taught sentences with the others
           and wants other answers for some of them. The solved ones are read again.
  restart  the brain is opened once more from disk and the solved ones are read.
  leak     on a copy, in memory only: the solved readers are let hear the new problem's units.
  retaught on a copy, in memory only: one solved reader is taught the new problem's answers.
The last two are planted disturbances. A run whose reading does not see both of them says nothing.

The engine has guards of its own: it reads every solved problem's taught sentences when units are admitted,
and a solved reader takes no lesson. This reading is apart from them: the exam and kept sentences too, after
the lessons, and after a restart.

Fixtures: `five`, the five-word family of the shared brain (every kept lesson was tried on a copy first and
the held problems read there); `four`, the growth confirmation's four-word family (lessons are not tried on
a copy; its new problem grows units written by hand, which read no label).

`--seed N --fixture F --out DIR` runs every phase not yet written and prints the verdict; `--read` only
prints it. The bare module is the self-check. It takes the practice seeds 9900 to 9907 and the run's `SEEDS`."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback

from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.instruments.grow_on_failure import MACHINE_FAULT, _machine_fault

FIXTURES = {
    "five": {"old": ("gs.t0.q3.9", "gs.t1.p5.4", "gs.t2.q4.3"), "new": "gs.t3.q5.7"},
    "four": {"old": ("c1d", "gc.easy"), "new": "gc.u"},
}
FOUR_ARMS = {"c1d": "learned", "gc.easy": "bare", "gc.u": "planted"}
FIVE_SETTING = {"exam": "exam.v2", "source": "column.v2", "floor": "floor99.v1"}
#: the training core, for speed: it teaches the first problems (v2). For the new one it only teaches the tries on
#: a copy (v1); each kept lesson is the engine's own, because what those do to the solved problems is the question
OLD_CORE, NEW_CORE = "many_brains.v2", "many_brains.v1"
SPLITS = ("teach", "validation", "future")
PLANTS = ("leak", "retaught")
PHASES = ("old", "new", "restart", *PLANTS)
#: exits that say "stopped from outside": SIGINT, SIGKILL, SIGTERM, memory or disk run out. Every other end
#: without a reading, a crash in compiled code too, is the brain's own failure (reviewer A, 2026-12-28)
OUTSIDE = (-2, -9, -15, MACHINE_FAULT)
TRIES = 2  # a phase that fails by itself is tried once more
MIN_OLD = 2  # solved problems, or there is no "several"
#: The run's seeds, both fixtures, in this order. All were spent by the grow-on-failure sweep of 2026-12-24
#: (`grow_on_failure.SEEDS`), as was every seed up to S + 14 that places units here. Reviewer B, 2026-12-28:
#: the outcome is fixed by construction, so fresh seeds would buy nothing.
SEEDS = (*range(9354, 9363, 2), *range(9568, 9581, 2), *range(9771, 9778, 2))


def _need(ok, why):
    if not ok:
        raise ValueError(why)


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


def sentences(pid, seed, splits=SPLITS):
    """{sentence: right answer} of one problem."""
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.resolve(pid)
    return {
        tp.combo_text(problem.family, item): problem.label(seed, item)
        for split in splits
        for item in problem.items(seed, split)
    }


def overlap(old, new, seed):
    """[sentences taught to both, those with another answer in the new problem]."""
    a, b = (sentences(pid, seed, ("teach",)) for pid in (old, new))
    both = a.keys() & b.keys()
    return [len(both), sum(a[t] != b[t] for t in both)]


# ---- reading ----------------------------------------------------------------------------------------


def read(brain, pids, new, seed):
    """Every sentence of each problem and of the new one, learning off: {problem: {answers, lines,
    reader, port}}. `reader` holds a digest of the learner's state and solved mark, and the units frozen
    for the problem; `port` a digest of each unit's return weights. Refuses a read that moved anything a lesson would move."""
    from snn_data_lake.instruments.g9_recut_run import learning_digest
    from snn_data_lake.readout.posed_problem import reservoir_fork

    before, out = learning_digest(brain), {}
    for pid in pids:
        actor, answers, lines = brain._g9_actors[pid], {}, {}
        for text in {**sentences(pid, seed), **sentences(new, seed)}:
            answers[text] = actor.read_held([[text, "probe", None]])
            pool = reservoir_fork(actor.reader.reservoir_of())
            turn = [(text, "probe", None)]
            drives = actor._turn_features(pool, turn, actor.reader.learner.tau, {})[0]
            lines[text] = _digest([float(x).hex() for x in drives])
        port = [] if actor.port is None else [_digest(row) for row in actor.port.weights]
        reader = _digest([actor.reader.learner._snapshot(), actor.reader.solved])
        frozen = actor.population.frozen_by.get(pid)
        out[pid] = {"answers": answers, "lines": lines, "reader": [reader, frozen], "port": port}
    _need(learning_digest(brain) == before, "READ_TAUGHT: the reading itself changed the brain")
    return out


def compare(then, now, truth):
    """What changed for one solved problem. `lost`: answers to its own sentences
    that were right and are wrong now. The rest counts the new problem's sentences too."""

    def moved(part):
        return [t for t in then[part] if then[part][t] != now[part][t]]

    changed, port = moved("answers"), len(then["port"])
    return {
        "lost": sum(then["answers"][t] == truth.get(t) for t in changed),
        "answers": len(changed),
        "lines": len(moved("lines")),
        # every new unit adds a row of starting weights to every port: only the rows of before count
        "reader": then["reader"] != now["reader"] or then["port"] != now["port"][:port],
    }


def breadth(brain, old, new, seed):
    """How far the new problem's units reach into a solved one: [units, those that fire on one of its
    sentences or more, its sentences, those that make a new unit fire]. Firing is not disturbing: a
    unit's private list decides whether the solved reader hears it."""
    from snn_data_lake.growth.grown_code import latencies
    from snn_data_lake.readout import inseparable_problem as ip

    actor = brain._g9_actors[new]
    units, tau = actor.segment_units(), actor.reader.learner.tau
    fired = [
        {u.unit_id for u, t in zip(units, cross, strict=True) if t is not None}
        for cross in (
            latencies(units, ip.ranks(text), tau, afferents={}) for text in sentences(old, seed)
        )
    ]
    return [len(units), len(set().union(*fired)), len(fired), sum(map(bool, fired))]


# ---- planted disturbances: in memory, on a copy of the home ------------------------------------------


def leak(brain, old, new, seed):
    """Every solved reader hears the new problem's units, as if their private lists had failed."""
    population = brain._g9_actors[new].population
    for unit in brain._g9_actors[new].segment_units():
        population.scopes[unit.unit_id] = tuple(sorted({*old, new}))


def retaught(brain, old, new, seed):
    """The first solved reader gets one attempt's lessons of the new problem, as if both shared a reader.
    The engine refuses a lesson to a solved reader (G9_SOLVED_FROZEN), so its solved mark is taken off."""
    from snn_data_lake.readout import taught_problems as tp

    actor = brain._g9_actors[old[0]]
    actor.reader.solved = None
    epochs = tp.resolve(new).teach_epochs(seed, gc.EPOCHS)
    for i, episode in enumerate(e for epoch in epochs for e in epoch):
        actor.effect(
            {
                "op": "teach",
                "problem_id": old[0],
                "turns": [[t.text, t.role, t.label] for t in episode],
                "shifted_label": None,
                "neuron_mask": [True] * len(actor.reader.learner.neurons),
                "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
                "return_neutered": False,
            },
            event_id=f"{10**15}-{i}",
        )


# ---- one seed ---------------------------------------------------------------------------------------


def teach(brain, pid, seed, fixture):
    """Teach one problem; {solved, units, attempts, cpu_s, ...}."""
    start = time.process_time()
    if fixture == "five":
        core = OLD_CORE if pid in FIXTURES["five"]["old"] else NEW_CORE
        rec = sh.teach(brain, pid, seed, core=core, **FIVE_SETTING)
        out = sh.outcome(brain, pid)
        more = {k: out[k] for k in ("result", "restarts")}
    else:
        rec = gc.teach(brain, pid, seed, FOUR_ARMS[pid], gc.EPOCHS)[1]
        end = rec.reason or f"not solved within {rec.spend_units} units"
        more = {"result": "passed" if rec.state == "SOLVED" else end}
    rows = brain.grower.ledger._problem_rows(pid)
    by = [(r.get("check") or {}).get("taught_by", "engine") for r in rows if r["op"] == "attempt"]
    return {
        "taught_by": {who: by.count(who) for who in sorted(set(by))},
        "solved": rec.state == "SOLVED",
        "attempts": rec.attempts,
        "units": rec.spend_units,
        "cpu_s": round(time.process_time() - start, 1),
        **more,
    }


def _open(brain, seed, fixture):
    """The ledger's budget marker, written once before the first problem."""
    ledger = brain.grower.ledger
    if fixture == "four":
        gc.open_first(brain, seed, (*FIXTURES["four"]["old"], FIXTURES["four"]["new"]))
    elif ledger.flat_rule() is None:
        sh.mark(ledger)


def phase(name, seed, fixture, rows):
    """Run one phase on the current home; its row."""
    old, new = FIXTURES[fixture]["old"], FIXTURES[fixture]["new"]
    brain = gc.make(seed)
    try:
        row = {"phase": name, "tier": brain.state().get("perception_tier")}
        if name == "old":
            _open(brain, seed, fixture)
            row["taught"] = {pid: teach(brain, pid, seed, fixture) for pid in old}
            solved = [pid for pid in old if row["taught"][pid]["solved"]]
            row["overlap"] = {pid: overlap(pid, new, seed) for pid in solved}
        else:
            solved = list(rows["old"]["read"])
        if name == "new":
            row["taught"] = {new: teach(brain, new, seed, fixture)}
            row["breadth"] = {pid: breadth(brain, pid, new, seed) for pid in solved}
        if name in PLANTS:
            {"leak": leak, "retaught": retaught}[name](brain, solved, new, seed)
        start = time.process_time()
        row["read"] = read(brain, solved, new, seed)
        row["read_cpu_s"] = round(time.process_time() - start, 1)
        return row
    finally:
        brain.close()


def verdict(rows, seed):
    """(word, details). A change counts before anything else; HELD needs a whole run and both plants seen: the leak by the lines, the lessons by a lost answer."""
    codes = [row["code"] for row in rows.values() if "code" in row]
    broken = {
        name: f"{name} failed {TRIES} times: {row['why']}"
        for name, row in rows.items()
        if "read" not in row and row["failed"] >= TRIES
    }
    once = [
        f"{name}: {row['why']}" for name, row in rows.items() if "read" in row and row["failed"]
    ]
    rows = {name: row for name, row in rows.items() if "read" in row}
    if "old" not in rows:
        return f"NOT READ: no solved problem was read {broken.get('old', '')}".rstrip(), {}
    first = rows["old"]["read"]
    found = {
        name: {
            pid: compare(first[pid], row["read"][pid], sentences(pid, seed)) for pid in row["read"]
        }
        for name, row in rows.items()
        if name != "old"
    }
    hurt = [
        f"{pid} ({name}): {c['lost']} right answers lost, {c['answers']} answers, {c['lines']} line patterns"
        + (" and what the reader learned" * c["reader"])
        + " changed"
        for name in ("new", "restart")
        for pid, c in found.get(name, {}).items()
        if any(c.values())
    ]
    # a brain that no longer runs or opens after the new problem is the worst disturbance there is
    hurt += [broken[name] for name in ("new", "restart") if name in broken]
    if any(code != codes[0] for code in codes):
        return "NOT READ: the phases ran on different code", found
    taught = {p: t for n in ("old", "new") if n in rows for p, t in rows[n]["taught"].items()}
    void = [pid for pid, t in taught.items() if t["result"] == sh.CORE_VOID]
    void = "".join(f"; VOID: a fault of the training core on {pid}" for pid in void)
    if hurt:
        return "DISTURBED: " + "; ".join(hurt) + void, found
    if void:
        return "NOT READ" + void, found
    missing = [name for name in PHASES if name not in rows]
    if missing:
        return f"NOT READ: not run: {', '.join(broken.get(n, n) for n in missing)}", found
    if len(first) < MIN_OLD:
        return f"NOT READ: {len(first)} old problems solved, {MIN_OLD} needed", found
    if not all(other for _, other in rows["old"]["overlap"].values()):
        return "NOT READ: a solved problem shares no sentence with another answer", found
    (new,) = rows["new"]["taught"].values()
    spent = (
        new["result"] == f"not solved within {gc.UNITS} units"
    )  # the one end a spent budget leaves
    heard = any(firing for _, firing, *_ in rows["new"]["breadth"].values())
    if not new["solved"] and not (spent and heard):
        return (
            "NOT READ: the new problem was neither learned nor taught to the end of its budget",
            found,
        )
    # one plant for each sensor (A and B, 2026-12-28): `leak` for the lines, `retaught` for the answers
    if not all(c["lines"] for c in found["leak"].values()):
        return "NOT READ: `leak` moved no line pattern of a solved problem", found
    if not any(c["lost"] for c in found["retaught"].values()):
        return "NOT READ: `retaught` took no right answer", found
    took = ", ".join(f"{c['lost']} of {pid}" for pid, c in found["leak"].items())
    how = "learned" if new["solved"] else "NOT learned, its whole budget spent"
    word = (
        f"HELD: {len(first)} solved problems unchanged, also after a restart; the new one was {how}"
    )
    word += f". The planted leak moved the lines of each and took these right answers: {took}"
    return word + "; A FIRST TRY FAILED, name the cause: " * bool(once) + "; ".join(once), found


def load(path):
    """{phase: row}; a line cut by a stop is left out and its phase runs again. A failed phase's row
    has no reading. `failed` counts them and `why` stays, also when a later try works. `starts` counts
    every start, so one that left nothing else was stopped from outside."""
    rows = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                known = rows.setdefault(row["phase"], {"starts": 0, "failed": 0})
                if "start" in row:
                    known["starts"] += 1
                    continue
                known.update(row)
                known["failed"] += "read" not in row
    return rows


def stops(rows):
    """{phase: how often it was stopped from outside}, for the report."""
    left = {n: row["starts"] - row["failed"] - ("read" in row) for n, row in rows.items()}
    return {name: n for name, n in left.items() if n > 0}


def _write(path, row):
    with open(path, "a", encoding="utf-8") as f:
        f.write("\n" + json.dumps(row) + "\n")


def _prepare(homes, name):
    """The phase's home, made again from the finished one before it: a stopped phase is never gone on with."""
    own = os.path.join(homes, name)
    if name == "restart":
        return os.path.join(homes, "new")
    shutil.rmtree(own, ignore_errors=True)
    if name == "old":
        os.makedirs(own)
    else:
        shutil.copytree(os.path.join(homes, "old" if name == "new" else "new"), own)
    return own


def _code():
    return {k: v for k, v in gc.code_identity().items() if k != "machine"}


def run(seed, fixture, folder):
    """Every phase not yet written, each in its own process. The rows. A phase that fails by itself is
    tried once more and then ends the seed; one stopped from outside stops the run, and the next call starts it again."""
    from snn_data_lake.substrate.home import assert_not_live_home

    _need(
        seed in gc.EXPOSED or seed in SEEDS,
        f"SEED: {seed} is neither a practice seed nor one of the run",
    )
    path = os.path.join(folder, f"{fixture}-{seed}.jsonl")
    homes = os.path.join(folder, "homes", f"{fixture}-{seed}")
    os.makedirs(homes, exist_ok=True)
    for name in PHASES:
        while "read" not in (row := load(path).get(name, {})):
            failed = row.get("failed", 0)  # a crash in compiled code writes no row: written below
            if failed >= TRIES:
                return load(path)
            own = _prepare(homes, name)
            assert_not_live_home(own)
            env = {**os.environ, "NORD_HOME": own, "SNDL_LIVE_HOME_GUARD": "1"}
            args = ["--seed", str(seed), "--fixture", fixture, "--out", folder, "--phase", name]
            _write(path, {"phase": name, "start": True})
            done = subprocess.run([sys.executable, "-m", __spec__.name, *args], env=env)
            if done.returncode in OUTSIDE:
                done.check_returncode()
            now = load(path)[name]
            if "read" not in now and now["failed"] == failed:
                _write(path, {"phase": name, "why": f"exit {done.returncode}", "code": _code()})
    return load(path)


def self_check():
    truth = {"a": "x", "b": "y"}
    base = {
        "answers": {"a": "x", "b": "x"},
        "lines": {"a": "1", "b": "2"},
        "reader": "w",
        "port": ["p"],
    }
    assert not any(compare(base, {**base, "port": ["p", "q"]}, truth).values())
    now = {**base, "answers": {"a": "y", "b": "y"}}
    assert compare(base, now, truth) == {"lost": 1, "answers": 2, "lines": 0, "reader": False}
    for f in (
        FIXTURES.values()
    ):  # every held problem meets the new one on a sentence with another answer
        assert all(overlap(pid, f["new"], 9900)[1] for pid in f["old"])
    print("self-check OK: one lost answer is told from one that was wrong, every fixture overlaps")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int)
    ap.add_argument("--fixture", choices=tuple(FIXTURES))
    ap.add_argument("--out", help="folder for the rows and the homes; run again to go on")
    ap.add_argument("--read", action="store_true", help="only print the verdict")
    ap.add_argument("--phase", choices=PHASES, help="one phase on the NORD_HOME set by the parent")
    args = ap.parse_args(argv)
    if args.seed is None:
        return self_check()
    if args.fixture is None or args.out is None:
        ap.error("--seed needs --fixture and --out")
    path = os.path.join(args.out, f"{args.fixture}-{args.seed}.jsonl")
    if args.phase:
        code = gc.code_identity()
        try:
            row = phase(args.phase, args.seed, args.fixture, load(path))
        except Exception as error:
            traceback.print_exc()
            if _machine_fault(error):
                return MACHINE_FAULT
            row = {"phase": args.phase, "why": repr(error)[:300]}
        gc._same_code(code)
        code.pop("machine")
        _write(path, {**row, "code": code})
        return int("why" in row)
    rows = load(path) if args.read else run(args.seed, args.fixture, args.out)
    word, found = verdict(rows, args.seed)
    print(json.dumps({"changes": found, "stopped from outside": stops(rows)}))
    print(word)
    return 0


if __name__ == "__main__":
    sys.exit(main())
