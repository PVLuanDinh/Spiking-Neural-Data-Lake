# distinct-from: instruments/shared_home.py, instruments/growth_confirm.py -- they teach the problems and are called here; this asks what teaching one did to the others
"""Does learning one problem disturb the solved ones that share its sentences? (row P5b of the engine
design of 2026-12-10; specs/022-unified-brain-arc/evidence/overlap-guard-PLAN-1228.md)

One seed on one fixture, each phase in a process of its own, throwaway homes only:
  old      three problems are taught, one after the other. Those that pass are read: every sentence, the
           answer, the lines it drives in the reader, and the reader's weights.
  new      on a copy of that home, a fourth problem is taught. It shares taught sentences with the others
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
a copy; its last two problems grow units written by hand, which read no label).

`--seed N --fixture F --out DIR` runs every phase not yet written and prints the verdict; `--read` only
prints it. The bare module is the self-check. Practice seeds only: no seed is claimed here."""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

from snn_data_lake.instruments import growth_confirm as gc

FIXTURES = {
    "five": {"old": ("gs.t0.q3.9", "gs.t1.p5.4", "gs.t2.q4.3"), "new": "gs.t3.q5.7"},
    "four": {"old": ("c1d", "gc.easy", "gc.u"), "new": "gc.m1"},
}
FOUR_ARMS = {"c1d": "learned", "gc.easy": "bare", "gc.u": "planted", "gc.m1": "planted"}
FIVE_SETTING = {"exam": "exam.v2", "source": "column.v2", "floor": "floor99.v1"}
#: the training core teaches the first problems, for speed. The new one gets the engine's own lessons:
#: what those do to the solved problems is the question
OLD_CORE = "many_brains.v2"
SPLITS = ("teach", "validation", "future")
PLANTS = ("leak", "retaught")
PHASES = ("old", "new", "restart", *PLANTS)
MIN_OLD = 2  # solved problems, or there is no "several"
#: filled by a dated line once A and B have signed the run, never here by hand: {fixture: seeds}
CLAIMED = {}


def _need(ok, why):
    if not ok:
        raise ValueError(why)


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


def read(brain, pids, seed):
    """Every sentence of each problem, learning off: {problem: {answers, lines, weights}}. Refuses a read
    that moved anything a lesson would move."""
    from snn_data_lake.instruments.g9_recut_run import learning_digest
    from snn_data_lake.readout.posed_problem import reader_weights_digest, reservoir_fork

    before, out = learning_digest(brain), {}
    for pid in pids:
        actor, answers, lines = brain._g9_actors[pid], {}, {}
        for text in sentences(pid, seed):
            answers[text] = actor.read_held([[text, "probe", None]])
            pool = reservoir_fork(actor.reader.reservoir_of())
            turn = [(text, "probe", None)]
            drives = actor._turn_features(pool, turn, actor.reader.learner.tau, {})[0]
            blob = json.dumps([float(x).hex() for x in drives])
            lines[text] = hashlib.sha256(blob.encode()).hexdigest()[:16]
        weights = reader_weights_digest(actor.reader.learner.neurons)
        out[pid] = {"answers": answers, "lines": lines, "weights": weights}
    _need(learning_digest(brain) == before, "READ_TAUGHT: the reading itself changed the brain")
    return out


def compare(then, now, truth):
    """What changed for one solved problem. `lost`: answers that were right and are wrong now."""

    def moved(part):
        return [t for t in truth if then[part][t] != now[part][t]]

    changed = moved("answers")
    return {
        "lost": sum(then["answers"][t] == truth[t] for t in changed),
        "answers": len(changed),
        "lines": len(moved("lines")),
        "weights": then["weights"] != now["weights"],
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
    """The first solved reader gets one round of the new problem's lessons, as if both shared a reader.
    The engine refuses a lesson to a solved reader (G9_SOLVED_FROZEN), so its solved mark is taken off."""
    from snn_data_lake.readout import taught_problems as tp

    actor = brain._g9_actors[old[0]]
    actor.reader.solved = None
    (epoch,) = tp.resolve(new).teach_epochs(seed, 1)
    for i, episode in enumerate(epoch):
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
    from snn_data_lake.instruments import shared_home as sh

    start = time.process_time()
    if fixture == "five":
        core = OLD_CORE if pid in FIXTURES["five"]["old"] else None
        rec = sh.teach(brain, pid, seed, core=core, **FIVE_SETTING)
        out = sh.outcome(brain, pid)
        more = {k: out[k] for k in ("result", "restarts")}
    else:
        rec = gc.teach(brain, pid, seed, FOUR_ARMS[pid], gc.EPOCHS)[1]
        more = {}
    return {
        "solved": rec.state == "SOLVED",
        "attempts": rec.attempts,
        "units": rec.spend_units,
        "cpu_s": round(time.process_time() - start, 1),
        **more,
    }


def _open(brain, seed, fixture):
    """The ledger's budget marker, written once before the first problem."""
    from snn_data_lake.instruments import shared_home as sh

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
        row["read"] = read(brain, solved, seed)
        row["read_cpu_s"] = round(time.process_time() - start, 1)
        return row
    finally:
        brain.close()


def verdict(rows, seed):
    """(word, details). A change counts before anything else; HELD needs a whole run and both plants seen."""
    if "old" not in rows:
        return "NOT READ: no solved problem was read", {}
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
        + (" and the reader's weights" * c["weights"])
        + " changed"
        for name in ("new", "restart")
        for pid, c in found.get(name, {}).items()
        if any(c.values())
    ]
    if any(row["code"] != rows["old"]["code"] for row in rows.values()):
        return "NOT READ: the phases ran on different code", found
    if hurt:
        return "DISTURBED: " + "; ".join(hurt), found
    missing = [name for name in PHASES if name not in rows]
    if missing:
        return f"NOT READ: not run: {', '.join(missing)}", found
    if len(first) < MIN_OLD:
        return f"NOT READ: {len(first)} old problems solved, {MIN_OLD} needed", found
    if not all(other for _, other in rows["old"]["overlap"].values()):
        return "NOT READ: a solved problem shares no sentence with another answer", found
    if not all(t["solved"] for t in rows["new"]["taught"].values()):
        return "NOT READ: the new problem was not learned", found
    unseen = [name for name in PLANTS if not any(c["lost"] for c in found[name].values())]
    if unseen:
        return f"NOT READ: a planted disturbance took no right answer: {', '.join(unseen)}", found
    return f"HELD: {len(first)} solved problems unchanged, also after a restart", found


def load(path):
    """{phase: row}; a line cut by a stop is left out and its phase runs again."""
    rows = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                rows[row["phase"]] = row
    return rows


def _prepare(homes, name, fixture):
    """The phase's home. A stopped phase goes on only where the engine can: the five-word lessons."""
    own = os.path.join(homes, name)
    if name == "restart":
        return os.path.join(homes, "new")
    if os.path.exists(own) and (name in PLANTS or fixture == "four"):
        shutil.rmtree(own)
    if not os.path.exists(own):
        if name == "old":
            os.makedirs(own)
        else:
            shutil.copytree(os.path.join(homes, "old" if name == "new" else "new"), own + ".part")
            os.rename(own + ".part", own)
    return own


def run(seed, fixture, folder):
    """Every phase not yet written, each in its own process. The rows."""
    from snn_data_lake.substrate.home import assert_not_live_home

    _need(
        seed in gc.EXPOSED or seed in CLAIMED.get(fixture, ()),
        f"SEED: {seed} is neither a practice seed nor claimed",
    )
    path = os.path.join(folder, f"{fixture}-{seed}.jsonl")
    homes = os.path.join(folder, "homes", f"{fixture}-{seed}")
    os.makedirs(homes, exist_ok=True)
    for name in PHASES:
        if name in load(path):
            continue
        shutil.rmtree(os.path.join(homes, name + ".part"), ignore_errors=True)
        own = _prepare(homes, name, fixture)
        assert_not_live_home(own)
        env = {**os.environ, "NORD_HOME": own, "SNDL_LIVE_HOME_GUARD": "1"}
        args = ["--seed", str(seed), "--fixture", fixture, "--out", folder, "--phase", name]
        subprocess.run([sys.executable, "-m", __spec__.name, *args], check=True, env=env)
    return load(path)


def self_check():
    truth = {"a": "x", "b": "y"}
    base = {"answers": {"a": "x", "b": "x"}, "lines": {"a": "1", "b": "2"}, "weights": "w"}
    assert not any(compare(base, base, truth).values())
    now = {**base, "answers": {"a": "y", "b": "y"}}
    assert compare(base, now, truth) == {"lost": 1, "answers": 2, "lines": 0, "weights": False}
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
        row = phase(args.phase, args.seed, args.fixture, load(path))
        gc._same_code(code)
        code.pop("machine")
        with open(path, "a", encoding="utf-8") as f:
            f.write("\n" + json.dumps({**row, "code": code}) + "\n")
        return 0
    rows = load(path) if args.read else run(args.seed, args.fixture, args.out)
    word, found = verdict(rows, args.seed)
    print(json.dumps(found))
    print(word)
    return 0


if __name__ == "__main__":
    sys.exit(main())
