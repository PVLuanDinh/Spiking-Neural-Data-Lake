"""Shared driver: read length by reset (READ-LENGTH-RESET-PREDATA-DRAFT-1205.md, PR 48) and the
join thread's answers re-read (ANSWERS-REREAD-PREDATA-DRAFT-1205.md, PR 31). One teach-until-solved
loop for both texts. Run from a DETACHED checkout of the pinned posed code (PYTHONPATH=<it>/src);
the commit is read from that tree. Throwaway home only; one fresh scratch brain per unit.

    python drive.py run <brain_seed> <out_dir> [--stage 1|2] [--only R2,K1] [--problems a,b]
                                               [--learners 0,1,2,3]
    python drive.py selfcheck          # planted reds; fixture seed 0 and census seed 100 only

Pinned: `run` refuses a brain seed outside SEEDS, a dirty tree, and any posed code but READER's.
The T4 re-cut named no reader (VOID); C and D bound today's posed reader as built. A file cannot
hold its own commit, so the pin is READER_SRC, the git tree of `src/` at READER: any commit whose
`src/` is that tree runs the same posed code. E_max is 100.
Restart-safe: one JSON file per unit, written by rename; a unit whose file exists is skipped, so a
killed job is resumed by launching the same command again. Stage 1 = the four cells on every unit
plus encoder-zero on learner seed 0. Stage 2 (cause suffix only, same seeds, no new label) = the
taught zeroed twins and the order-shuffled carried reruns, for the cells named by --only.

Unit = (problem, brain seed, learner seed, cell, pool arm, shuffled). Cells: R1 as built, R2 two
ticks, K1 event-carried, K2 both. Pool arms: intact, ZERO (taught on zeroed recurrence), ENC0.
Two driver-side shims, no source line edited: T_in 2 overrides this actor's own pool source with a
two-tick deepcopy; event-carried swaps posed_problem.reservoir_fork for one held fork whose
reset_carriers does nothing, and restores it. R1 intact loads no shim at all.
"""

import copy
import hashlib
import json
import random
import subprocess
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reach_run as rr  # noqa: E402  the join thread's driver (bind, arm_pool), copied at 379e2caf

CELLS = {"R1": (1, False), "R2": (2, False), "K1": (1, True), "K2": (2, True)}
E_MAX = 100
SEEDS = tuple(range(48745, 48753))  # SEEDS.md line 98, shared with the answers re-read
READER = "6da37b9b0b1b2b0ac0a838269eb184e79a0b1dcf"  # PR 48 commit whose posed code is pinned
READER_SRC = "8d7c3636b388a88cbe16f4e390a42bcf0fdd1e62"  # git rev-parse READER:src
#: read-only arms on the taught learner of every reset-cell intact unit (R1: all; R2: ZERO, SAME)
JOIN1 = tuple((s, 1) for s in range(7, 13))  # the six single joins of the census
JOIN8 = tuple((s, 1 if s % 2 else -1) for s in range(1, 9))
READ_SPLIT, HELD_SPLIT = "validation", "future"
#: (cell, pool arm, shuffled) taught per (problem, brain seed, learner seed), by stage
STAGE1 = tuple((c, "intact", False) for c in CELLS)
ENC0_LEARNER = 0  # the encoder-zero control runs on this learner seed only (stage 1)
STAGE2 = (*((c, "ZERO", False) for c in CELLS), ("K1", "intact", True), ("K2", "intact", True))
MIN_DISCORDANT, MIN_MARGIN, MIN_BRAINS = 5, 3, 3


def _strip(ep):
    from snn_data_lake.readout.taught_problems import Turn

    return tuple(Turn(t.text, t.role, None) for t in ep)


def unit(
    pid,
    brain_seed,
    learner_seed,
    cell,
    arm="intact",
    shuffled=False,
    e_max=E_MAX,
    force_stamp=False,
):  # force_stamp: selfcheck only, never passed by `run`
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home

    t_in, carried = CELLS[cell]
    problem = tp.PROBLEMS[pid]
    row = {
        "problem": pid,
        "brain": brain_seed,
        "learner": learner_seed,
        "cell": cell,
        "arm": arm,
        "shuffled": shuffled,
        "solved": [],
        "acc": [],
    }
    real_fork = pp.reservoir_fork
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=brain_seed, persist=True)
        try:
            actor = rr.bind(brain, problem, learner_seed)
            base = brain.reservoir
            base_fp, base_t = base.params_fingerprint(), base.t_in
            shim = (cell, arm) != ("R1", "intact")
            if shim:

                def source():
                    p = rr.arm_pool(base, None if arm == "intact" else arm)
                    p.t_in = t_in
                    return p

                planted = source()
                if arm == "ZERO":  # the plant took, or the twin is a void zero
                    assert planted.params_fingerprint() != base_fp, "ZERO plant did not take"
                if arm == "ENC0":  # the fingerprint does not cover the encoder
                    assert base.w_in.any() and not planted.w_in.any(), "ENC0 plant did not take"
                actor.reader.reservoir_of = source
                actor.reader.drive._pool = real_fork(planted)
            held = {}
            if carried:
                teach_fork = actor.reader.drive._pool
                # _effect also zeroes pool.count on every event; kept (inert at window 0, which
                # reservoir_fork requires). selfcheck reproduces the census's C1 count through it.
                teach_fork.reset_carriers = lambda: None
                held["f"] = teach_fork
                pp.reservoir_fork = lambda _reservoir: held["f"]
            levels = set()
            if t_in == 2:
                cut = actor.reader.lines

                def rec(features):
                    levels.update(round(float(v), 3) for v in features)
                    return cut(features)

                actor.reader.lines = rec

            def read(split):
                eps = list(problem.episodes(brain_seed, split))
                if carried:  # reads run back to back on a copy; the teaching fork is not advanced
                    held["f"] = copy.deepcopy(teach_fork)
                try:
                    return [(actor.read_held(_strip(ep)), ep[-1].label) for ep in eps]
                finally:
                    if carried:
                        held["f"] = teach_fork
                        actor.reader.drive._pool = teach_fork

            masks = dict(
                neuron_mask=[True] * len(actor.reader.learner.neurons),
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
            for k, epoch in enumerate(problem.teach_epochs(brain_seed, e_max)):
                if shuffled:
                    key = zlib.crc32(f"{brain_seed}:{learner_seed}:{k}".encode())
                    epoch = random.Random(key).sample(epoch, len(epoch))
                for ep in epoch:
                    brain.learn_part_d_episode(pid, ep, **masks)
                reads = read(READ_SPLIT)
                row["solved"].append(bool(tp.solved(problem, brain_seed, READ_SPLIT, reads)))
                row["acc"].append(sum(a == b for a, b in reads) / len(reads))
                assert actor.reader.drive._pool.t_in == t_in, "the cell's read length was lost"
                if tp.solves_stably(row["solved"]):
                    # as the live growth loop does on a stable solve: stamp the line set, so a
                    # wider (joined) copy reads the born lines instead of refusing
                    brain._g9_apply_source({"op": "solved", "problem_id": pid})
                    break
            if force_stamp and actor.reader.solved is None:
                brain._g9_apply_source({"op": "solved", "problem_id": pid})
            future = read(HELD_SPLIT)
            row["held_acc"] = sum(a == b for a, b in future) / len(future)
            if arm == "intact" and not carried:  # read-only arms on the taught learner
                row["ro"] = read_only_arms(actor, problem, brain_seed, base, t_in, cell, reads)
            row["levels"] = sorted(levels)[:4]
            row["state_mark"] = actor.reader.state_mark()
            row["fault"] = None if brain._r2_fault is None else str(brain._r2_fault)[:200]
            assert (base.params_fingerprint(), base.t_in) == (base_fp, base_t), "brain pool edited"
            assert t_in == 1 or 0.5 in levels, "two-tick setting was ignored (no 0.5 feature)"
        finally:
            pp.reservoir_fork = real_fork
            brain.close()
    return row


def read_only_arms(actor, problem, brain_seed, base, t_in, cell, reads):
    """Answers changed against the stop's intact read, per read-only arm. Every plant is asserted
    to have taken before it is read (a discarded compile once read as a void zero). A refusal by
    the posed path is recorded for that arm by name; host faults propagate."""
    eps = [_strip(ep) for ep in problem.episodes(brain_seed, READ_SPLIT)]
    base_fp = base.params_fingerprint()
    pools = {"SAME": None, "ZERO": rr.arm_pool(base, "ZERO")}
    if cell == "R1":
        pools["NEG"] = rr.arm_pool(base, "NEG")
        pools["ENC0"] = rr.arm_pool(base, "ENC0")
        for s, sign in JOIN1:
            pools[f"JOIN1.{s}"] = rr.joined_pool(base, [(s, sign)])
        pools["JOIN8"] = rr.joined_pool(base, JOIN8)
    out, probe_lines = {}, []
    cut = actor.reader.lines

    def rec(features):
        probe_lines.append([float(v) for v in features])
        return cut(features)

    def read_on(pool):
        probe_lines.clear()
        actor.reader.lines = rec
        try:
            got = [actor.read_held(ep, pool=pool) for ep in eps]
        finally:
            actor.reader.lines = cut
        k = len(probe_lines) // len(eps)  # one cut per turn; the probe's is the last
        return got, [probe_lines[i * k + k - 1] for i in range(len(eps))]

    same_lines = None
    for name, pool in pools.items():
        if pool is not None:
            pool.t_in = t_in
            if name in ("ZERO", "NEG"):
                assert pool.params_fingerprint() != base_fp, f"{name} plant did not take"
            elif name == "ENC0":
                assert base.w_in.any() and not pool.w_in.any(), "ENC0 plant did not take"
            else:
                assert pool.n > base.n, f"{name}: the pool did not grow"
        try:
            got, lines = read_on(pool)
        except (MemoryError, OSError):
            raise
        except Exception as exc:
            out[name] = {"refused": f"{type(exc).__name__}: {exc}"[:200]}
            continue
        if name == "SAME":
            same_lines = lines
        n = len(same_lines[0])  # born lines only: a joined copy's extra lines lie beyond them
        out[name] = {
            "changed": sum(a != b[0] for a, b in zip(got, reads, strict=True)),
            "lines_moved": sum(
                x != y
                for a, b in zip(lines, same_lines, strict=True)
                for x, y in zip(a[:n], b, strict=True)
            ),
        }
    return out


def stable_by(solved, cap):
    """Stably solved within the first `cap` epoch-end reads."""
    from snn_data_lake.readout.taught_problems import solves_stably

    return any(solves_stably(solved[: i + 1]) for i in range(min(cap, len(solved))))


def label(pairs):
    """The signed count rule. pairs: (brain seed, solved in R1, solved in the cell) per unit."""
    gain = [b for b, r1, c in pairs if c and not r1]
    loss = [b for b, r1, c in pairs if r1 and not c]
    out = {"gain": len(gain), "loss": len(loss), "ties": len(pairs) - len(gain) - len(loss)}
    if len(gain) + len(loss) < MIN_DISCORDANT:
        out["label"] = "NO SIGNAL (unpowered)"
    elif gain and loss:
        out["label"] = "MIXED"
    elif len(set(gain + loss)) < MIN_BRAINS:
        out["label"] = f"MIXED ({len(set(gain + loss))} brain seeds)"
    elif len(gain) - len(loss) >= MIN_MARGIN:
        out["label"] = "CANDIDATE EFFECT"
    elif len(loss) - len(gain) >= MIN_MARGIN:
        out["label"] = "CANDIDATE HARM"
    else:
        out["label"] = "MIXED"
    return out


def _tree():
    import snn_data_lake

    tree = Path(snn_data_lake.__file__).resolve().parents[2]

    def git(*a):
        return subprocess.run(
            ["git", "-C", str(tree), *a], capture_output=True, text=True, check=True
        ).stdout.strip()

    dirty = bool(git("status", "--porcelain", "--untracked-files=no"))
    return git("rev-parse", "HEAD"), dirty, git("rev-parse", "HEAD:src")


def _env():
    """What the src-tree pin does not cover: the untracked native module (copied into src in the
    cloud, ignored by git) and the interpreter and numpy versions."""
    import numpy as np

    import snn_data_lake

    pkg = Path(snn_data_lake.__file__).resolve().parent
    native = {
        f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(pkg.glob("_native*"))
    }
    return {"native": native, "python": sys.version, "numpy": np.__version__}


def run(argv):
    seed, out = int(argv[0]), Path(argv[1])

    def opt(name, default):
        return argv[argv.index(name) + 1] if name in argv else default

    problems = opt("--problems", ",".join(rr.PROBLEM_IDS)).split(",")
    learners = [int(x) for x in opt("--learners", "0,1,2,3").split(",")]
    e_max = E_MAX
    commit, dirty, src = _tree()
    env = _env()
    if seed not in SEEDS:
        raise SystemExit(f"refused: brain seed {seed} is not in the claimed block {SEEDS}")
    if dirty:
        raise SystemExit("refused: the posed code tree is dirty")
    if src != READER_SRC:
        raise SystemExit(f"refused: posed code {src} at {commit} is not the pinned {READER_SRC}")
    stage = int(opt("--stage", 1))
    only = opt("--only", ",".join(CELLS)).split(",")
    # line endings differ by checkout, so the hash is taken over LF-normalised bytes
    source = Path(__file__).read_bytes().replace(bytes([13, 10]), bytes([10]))
    driver = hashlib.sha256(source).hexdigest()
    out.mkdir(parents=True, exist_ok=True)
    for pid in problems:
        for learner in learners:
            units = [u for u in (STAGE1 if stage == 1 else STAGE2) if u[0] in only]
            if stage == 1 and learner == ENC0_LEARNER:
                units.append(("R1", "ENC0", False))
            for cell, arm, shuffled in units:
                name = f"{pid}-b{seed}-l{learner}-{cell}-{arm}{'-shuf' if shuffled else ''}"
                path = out / f"{name}.json"
                if path.exists():  # done marker: the unit's own file
                    continue
                try:
                    row = unit(pid, seed, learner, cell, arm, shuffled, e_max)
                except (MemoryError, OSError):
                    raise  # a host fault is not a result: no file, so a relaunch retries it
                except Exception as exc:  # NOT BOUND / NOT READ by name, never hidden
                    row = {
                        "problem": pid,
                        "brain": seed,
                        "learner": learner,
                        "cell": cell,
                        "arm": arm,
                        "shuffled": shuffled,
                        "error": f"{type(exc).__name__}: {exc}"[:300],
                    }
                row.update(
                    commit=commit,
                    dirty=dirty,
                    driver=driver,
                    e_max=e_max,
                    stage=stage,
                    src=src,
                    env=env,
                )
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(row, indent=1, sort_keys=True))
                tmp.replace(path)
                print(path.name, row.get("error") or len(row["solved"]), flush=True)


def census_c1(seed=100, pid="ii.xor"):
    """D's check: lines moved under NEG through THIS driver's event-carried shim, on the census's
    read material (the first teach epoch, label-free, back to back). Census C1 at seed 100: 81."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home

    problem, real_fork, seen = tp.PROBLEMS[pid], pp.reservoir_fork, {}
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            actor = rr.bind(brain, problem)
            n, cut = actor.reader.learner.n_in, actor.reader.lines
            eps = [_strip(ep) for ep in next(iter(problem.teach_epochs(seed, 1)))]
            for arm in (None, "NEG"):
                fork = real_fork(rr.arm_pool(brain.reservoir, arm))
                fork.reset_carriers = lambda: None
                pp.reservoir_fork = lambda _r, fork=fork: fork
                rows = seen.setdefault(arm, [])

                def rec(f, rows=rows):
                    rows.append([float(v) for v in f][:n])
                    return cut(f)

                actor.reader.lines = rec
                for ep in eps:
                    actor.read_held(ep)
        finally:
            pp.reservoir_fork = real_fork
            brain.close()
    k = len(seen[None]) // len(eps)  # one cut per turn; the probe's is the last
    return sum(
        a != b
        for i in range(len(eps))
        for a, b in zip(seen[None][i * k + k - 1], seen["NEG"][i * k + k - 1], strict=True)
    )


def selfcheck():
    def b(n, r1, c, seeds=(1, 2, 3, 4, 5, 6)):
        return [(seeds[i % len(seeds)], r1, c) for i in range(n)]

    tie = b(20, True, True) + b(7, False, False)
    assert label(tie + b(5, False, True))["label"] == "CANDIDATE EFFECT"
    assert label(tie + b(5, True, False))["label"] == "CANDIDATE HARM"
    assert label(tie + b(4, False, True))["label"] == "NO SIGNAL (unpowered)"  # red: 4 is not 5
    assert label(tie + b(5, False, True) + b(1, True, False))["label"] == "MIXED"  # red: one loss
    assert label(tie + b(6, False, True, seeds=(1, 2)))["label"].startswith("MIXED (2")  # 2 pools
    assert label(tie)["label"] == "NO SIGNAL (unpowered)"
    assert stable_by([False] * 3 + [True] * 10, 13) and not stable_by([False] * 3 + [True] * 10, 12)
    # real path, fixture seed 0, 3 epochs: R1 carries no shim (same mark as the plain path twice),
    # every cell binds, and the encoder-zero control cannot solve
    plain = unit("ii.xor", 0, 0, "R1", e_max=3)
    assert plain["state_mark"] == unit("ii.xor", 0, 0, "R1", e_max=3)["state_mark"]  # SAME
    ro = plain["ro"]
    assert ro["SAME"] == {"changed": 0, "lines_moved": 0}, ro
    arms = {"SAME", "ZERO", "NEG", "ENC0", "JOIN8", *(f"JOIN1.{s}" for s in range(7, 13))}
    assert set(ro) == arms, ro
    assert all(("changed" in v) or ("refused" in v) for v in ro.values()), ro
    assert set(unit("ii.xor", 0, 0, "R2", e_max=2)["ro"]) == {"SAME", "ZERO"}
    # an open learner refuses a wider copy (R2 held); a stamped one reads it, and the grown
    # copy is asserted to have grown before it is read
    assert all("refused" in ro[k] for k in ro if k.startswith("JOIN")), ro
    ro = unit("i.S1C0", 0, 0, "R1", e_max=2, force_stamp=True)["ro"]
    assert all("changed" in ro[k] for k in ro if k.startswith("JOIN")), ro
    assert ro["NEG"]["lines_moved"] > 0 and ro["SAME"] == {"changed": 0, "lines_moved": 0}, ro
    marks = {plain["state_mark"]}
    for cell in ("R2", "K1", "K2"):
        row = unit("ii.xor", 0, 0, cell, e_max=3)
        assert row["fault"] is None and len(row["solved"]) == 3, row
        marks.add(row["state_mark"])
    assert len(marks) == 4, "a cell taught the same learner as another: a shim did nothing"
    assert unit("ii.xor", 0, 0, "K1", shuffled=True, e_max=3)["state_mark"] not in marks
    enc0 = unit("ii.xor", 0, 0, "R1", "ENC0", e_max=3)
    assert not any(enc0["solved"]), "encoder-zero solved: the measure is blind"
    assert unit("i.S1C0", 0, 1, "R2", "ZERO", e_max=2)["fault"] is None
    moved = census_c1()
    assert moved == 81, f"event-carried shim does not reproduce the census C1 count: {moved} != 81"
    print("selfcheck ok")


if __name__ == "__main__":
    {"run": lambda: run(sys.argv[2:]), "selfcheck": selfcheck}[sys.argv[1]]()
