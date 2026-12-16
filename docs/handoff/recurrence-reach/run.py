"""Recurrence reach (pre-data text RECURRENCE-REACH-PREDATA-1205.md): does the brain's recurrent
wiring reach a posed read? Run from a DETACHED checkout of the pinned posed code (PYTHONPATH=<that
checkout>/src); the commit is read from that tree, never from argv. Throwaway home only.

    python run.py <brain_seed> <out_dir> [--teach-epochs E]

One JSON file per seed. Cells: C0 as built (read_held on arm pools, per-event reset, the
problem's own turns), C1 carried (every episode back to back on one fork, no reset), C2 ticks
(T_in 2/4/8, diagnostic), C3 magnitude (recurrent weights x4/x16 vs zero, diagnostic).
"""

import copy
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

PROBLEM_IDS = (
    "ii.xor",
    "ii.twin",
    "aii",
    "c1d",
    "ac1d",
    "i.S0C0",
    "i.S1C0",
    "i.S0C1",
    "i.S1C1",
    "U",
    "U_S",
)
ARMS = ("NEG", "ZERO", "ENC0")
T_INS = (2, 4, 8)
#: D's join-sized cell: the six single joins the steps 6-8 thread used (draw seeds 7-12, sign +1,
#: as tests/test_r1_solved_line_set.py::_join_one) and one 8-join copy
JOIN_DRAWS = tuple((seed, 1) for seed in range(7, 13))
JOIN_CHAIN = 8
SCALES = (4, 16)


def _recompile(pool):
    pool._syn = pool._compile(pool.pre, pool.w)
    pool._start()


def arm_pool(base, arm, *, scale=1.0, t_in=None):
    p = copy.deepcopy(base)
    if arm == "NEG":
        p.w = -p.w
    elif arm == "ZERO":
        p.w = np.zeros_like(p.w)
    elif arm == "ENC0":
        p.w_in = np.zeros_like(p.w_in)
    if scale != 1.0:
        p.w = p.w * scale
    if arm in ("NEG", "ZERO") or scale != 1.0:
        if p._self_w is not None:  # an autapse is a recurrent weight too
            p._self_w = (
                -p._self_w if arm == "NEG" else p._self_w * (0.0 if arm == "ZERO" else scale)
            )
        _recompile(p)
    if t_in is not None:
        p.t_in = int(t_in)
    return p


def joined_pool(base, draws):
    """A copy of THE reservoir with real joins applied by the pool's own draw and apply (the
    encoder row = row 0's, as tests/test_r1_solved_line_set.py::_join_one)."""
    p = copy.deepcopy(base)
    for seed, sign in draws:
        p.apply_join(p.draw_join(sign, seed, p.w_in[0].copy()))
    return p


def _carriers(pool):
    return {k: np.asarray(v).copy() for k, v in pool.carriers().items()}


def _moved(a, b):
    return int(np.count_nonzero(np.asarray(a) != np.asarray(b)))


def episode_reads(pool, episodes, *, reset_each):
    """Per probe: the 256 features and the carriers after it. Mirrors PosedActor._effect's pool
    use (reset_carriers + count 0 per event, turns in order, zero feed = the fixture's w_feed)."""
    from snn_data_lake.instruments import g5_readout_cells as cells

    fork = copy.deepcopy(pool)
    fork.reset_carriers()
    fork.count = 0
    out = []
    for ep in episodes:
        if reset_each:
            fork.reset_carriers()
            fork.count = 0
        for t in ep:
            f = cells.pool_features(fork, t.text)
        out.append((f.copy(), _carriers(fork)))
    return out


def bind(brain, problem):
    """tests/test_g9_posed_actor.py::_bind's born-origin factory (n=2, zero w_feed), copied."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.substrate import home

    labels = tuple(brain.brain._ixn.responses)
    n = 2
    first = 1000 * (1 + list(PROBLEM_IDS).index(problem.id))
    units = tuple(
        GrownUnit(first + i, (0.1,) * 52, 0.5, 12, -1 if i == n - 1 else 1, (0.0,) * len(labels))
        for i in range(n)
    )
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(problem.id, problem.n_teach_codes(0))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
    )
    rows, ticket = admission(
        units,
        problem.id,
        0,
        resolve_problem=lambda p: p == problem.id,
        known_unit=ledger.known_unit,
    )
    ledger.record_units(units, rows, problem.id, 0)
    ledger.record_spend(problem.id, n, 3)
    ticket.consume(rows)
    factory = {
        "problem_id": problem.id,
        "labels": list(labels),
        "seed": 0,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": [
            r for k, r in ledger.birth_records().items() if k in {u.unit_id for u in units}
        ],
        "w_feed": [[0.0] * n for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": [
            {
                "source": lb,
                "target": u.unit_id,
                "sign": 1,
                "weight": 0.2,
                "delay": 0,
                "receipt": "1" * 64,
            }
            for lb in labels
            for u in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    brain.bind_part_d_reader(factory)
    if brain._r2_fault is not None:
        raise RuntimeError(f"bind fault {brain._r2_fault}")
    return brain._g9_actors[problem.id]


def problem_cells(brain, problem, seed, teach_epochs):
    from snn_data_lake.readout.taught_problems import Turn

    actor = bind(brain, problem)
    taught = 0
    for epoch in problem.teach_epochs(seed, teach_epochs):
        for ep in epoch:
            brain.learn_part_d_episode(
                problem.id,
                ep,
                neuron_mask=[True] * len(actor.reader.learner.neurons),
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
            taught += 1
    read_eps = [
        tuple(Turn(t.text, t.role, None) for t in ep)
        for ep in next(iter(problem.teach_epochs(seed, 1)))
    ]
    labels = [ep[-1].label for ep in next(iter(problem.teach_epochs(seed, 1)))]
    base = brain.reservoir
    n = actor.reader.learner.n_in
    respond = actor.reader.learner.respond

    # C0 as built: read_held on each arm pool, lines recorded at the reader's cut
    def held(pool):
        seen, cut = [], actor.reader.lines

        def rec(features):
            out = cut(features)
            seen.append(list(out))
            return out

        actor.reader.lines = rec
        try:
            answers = [actor.read_held(ep, pool=pool) for ep in read_eps]
        finally:
            del actor.reader.lines
        k = len(seen) // len(read_eps)  # one line cut per turn; the probe's is the last
        return answers, [seen[i * k + k - 1] for i in range(len(read_eps))]

    intact_ans, intact_lines = held(base)
    c0 = {
        "intact_correct": sum(a == b for a, b in zip(intact_ans, labels)),
        "probes": len(read_eps),
    }
    pc_intact = episode_reads(base, read_eps, reset_each=True)
    for arm in ARMS:
        p = arm_pool(base, arm)
        ans, lines = held(p)
        pc = episode_reads(p, read_eps, reset_each=True)
        c0[arm] = {
            "params_differ": bool(p.params_fingerprint() != base.params_fingerprint()),
            "lines_moved": sum(_moved(a, b) for a, b in zip(lines, intact_lines)),
            "answers_changed": sum(a != b for a, b in zip(ans, intact_ans)),
            "v_moved": sum(_moved(a[1]["v"], b[1]["v"]) for a, b in zip(pc, pc_intact)),
            "s_moved": sum(_moved(a[1]["s"], b[1]["s"]) for a, b in zip(pc, pc_intact)),
            "pool_features_moved": sum(_moved(a[0], b[0]) for a, b in zip(pc, pc_intact)),
        }
    c0["line_values"] = len(read_eps) * n

    # join-sized report cell (D): born lines only (an open learner reads its first n lines; the
    # joined lines are beyond them), per-event reset as built, answers by the taught learner
    def join_cell(p):
        pc = episode_reads(p, read_eps, reset_each=True)
        return {
            "params_differ": bool(p.params_fingerprint() != base.params_fingerprint()),
            "lines_moved": sum(_moved(a[0][:n], b[0][:n]) for a, b in zip(pc, pc_intact)),
            "answers_changed": sum(
                respond(list(a[0][:n])) != respond(list(b[0][:n])) for a, b in zip(pc, pc_intact)
            ),
        }

    c0["JOIN1"] = {
        f"{seed}{'+' if sign > 0 else '-'}": join_cell(joined_pool(base, [(seed, sign)]))
        for seed, sign in JOIN_DRAWS
    }
    c0["JOIN8"] = join_cell(
        joined_pool(base, [(s, 1 if s % 2 else -1) for s in range(1, JOIN_CHAIN + 1)])
    )

    # C1 carried: one fork, no reset between episodes
    c1_intact = episode_reads(base, read_eps, reset_each=False)
    c1 = {"line_values": len(read_eps) * n}
    for arm in ("NEG", "ZERO"):
        pc = episode_reads(arm_pool(base, arm), read_eps, reset_each=False)
        c1[arm] = {
            "lines_moved": sum(_moved(a[0][:n], b[0][:n]) for a, b in zip(pc, c1_intact)),
            "answers_changed": sum(
                respond(list(a[0][:n])) != respond(list(b[0][:n])) for a, b in zip(pc, c1_intact)
            ),
            "v_moved": sum(_moved(a[1]["v"], b[1]["v"]) for a, b in zip(pc, c1_intact)),
        }

    # C2 ticks (diagnostic): per-event reset, T_in raised, NEG/ZERO vs intact at the same T_in
    c2 = {}
    for t in T_INS:
        ref = episode_reads(arm_pool(base, None, t_in=t), read_eps, reset_each=True)
        c2[str(t)] = {
            arm: sum(
                _moved(a[0][:n], b[0][:n])
                for a, b in zip(
                    episode_reads(arm_pool(base, arm, t_in=t), read_eps, reset_each=True), ref
                )
            )
            for arm in ("NEG", "ZERO")
        }

    # C3 magnitude (diagnostic): recurrent weights x k vs zero, per-event reset, T_in as built
    zero = episode_reads(arm_pool(base, "ZERO"), read_eps, reset_each=True)
    c3 = {}
    for k in SCALES:
        pc = episode_reads(arm_pool(base, None, scale=k), read_eps, reset_each=True)
        c3[str(k)] = sum(_moved(a[0][:n], b[0][:n]) for a, b in zip(pc, zero))

    return {
        "problem": problem.id,
        "turns": len(read_eps[0]),
        "taught_episodes": taught,
        "C0": c0,
        "C1": c1,
        "C2_tin": c2,
        "C3_scale": c3,
    }


def main(argv):
    seed, out = int(argv[0]), Path(argv[1])
    epochs = int(argv[argv.index("--teach-epochs") + 1]) if "--teach-epochs" in argv else 10
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    import snn_data_lake

    tree = Path(snn_data_lake.__file__).resolve().parents[2]
    commit = subprocess.run(
        ["git", "-C", str(tree), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    dirty = subprocess.run(
        ["git", "-C", str(tree), "status", "--porcelain", "--untracked-files=no"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    rows = []
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            cfg = dict(brain.reservoir.config)
            for pid in PROBLEM_IDS:
                latch_before = brain._r2_fault
                try:
                    row = problem_cells(brain, PROBLEMS[pid], seed, epochs)
                except Exception as exc:  # recorded, never hidden: NOT READ by name
                    row = {"problem": pid, "error": f"{type(exc).__name__}: {exc}"}
                # whether an earlier fault closed the brain's latch before this problem
                row["r2_fault_before"] = None if latch_before is None else str(latch_before)
                row["r2_fault_after"] = None if brain._r2_fault is None else str(brain._r2_fault)
                rows.append(row)
        finally:
            brain.close()
    out.mkdir(parents=True, exist_ok=True)
    (out / f"seed-{seed}.json").write_text(
        json.dumps(
            {
                "seed": seed,
                "commit": commit,
                "dirty": bool(dirty),
                "teach_epochs": epochs,
                "pool_config": cfg,
                "rows": rows,
            },
            indent=1,
            sort_keys=True,
            default=str,
        )
    )


if __name__ == "__main__":
    main(sys.argv[1:])
