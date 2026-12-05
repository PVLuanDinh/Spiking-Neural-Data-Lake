"""F32 measure-first probe (owner ruling 2026-12-05 04:56Z, item 3): on a per-episode
copy.deepcopy(brain.reservoir) fork, does the posed reader do better when the fork KEEPS the brain's
live ongoing state (CARRIED) or resets it first (RESET)? Exploratory, one run, nothing frozen.

REGISTERED BEFORE THE FIRST RUN (this header is the rule; it is not edited after data):
- Live pool: make_reservoir(seed), the brain's own factory. Between posed episodes it receives
  K_WAKE wake percepts (uniform [0,1) N_IN vectors from rng(seed)), standing in for the live tick.
- Arms (each episode, teach and held-out alike, walked by the same per-turn pool_features):
    RESET   fork = deepcopy(live); fork.reset_carriers(); walk.   (today's semantics on THE pool)
    CARRIED fork = deepcopy(live); walk (no reset).
- Outcome: RSTDP_D held-out accuracy (g5_part_d_cells._run_label_arm, unchanged), per (seed, cell).
- Decision: CARRIED is preferred only if its paired mean accuracy gain over RESET across all
  (seed, cell) pairs exceeds 2 standard errors of the paired difference. Otherwise RESET is built
  (it also needs no event-time state recorded for replay).
- Controls, each must hold or the run is VOID:
    C1 twin: a second CARRIED run from the same seed reproduces every feature bit for bit.
    C2 live untouched: after all forked episodes, the live pool's fingerprint equals a twin live pool
       that received only the wake percepts.
    C3 red (reachable): driving the live pool itself for one episode changes its fingerprint vs C2's twin.
    C4 ungrown identity: a RESET fork's features equal a fresh make_reservoir(seed) reset copy's.
Run: PYTHONPATH=src python research/f32_carried_vs_reset_probe.py
"""

import copy
import math
import sys

import numpy as np

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.instruments import g5_part_d_cells as pdc
from snn_data_lake.instruments.g5_readout_cells import pool_features
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.reservoir.recurrent_pool import N_IN

SEEDS = range(9100, 9106)
CELLS = tuple(pdc.PD_CELLS)
K_WAKE = 10
EPOCHS = pdc.PD_EPOCHS


def _walk(pool, episode):
    last = len(episode) - 1
    turns = [
        pdc.Turn(t.text, [float(v) for v in pool_features(pool, t.text)], i == last, None)
        for i, t in enumerate(episode)
    ]
    turns[-1].label = episode[-1].label
    return turns


def _wake(pool, rng):
    for _ in range(K_WAKE):
        pool.percept(rng.random(N_IN))


def paths(seed, problem, teach, held, mode):
    """mode: 'reset' | 'carried' (forks) | 'live' (drive the live pool itself: the red)."""
    live, rng = make_reservoir(seed), np.random.default_rng(seed)
    out = []
    for stream in (teach, held):
        walked = []
        for ep in stream:
            _wake(live, rng)
            if mode == "live":
                walked.append(_walk(live, ep))
                continue
            fork = copy.deepcopy(live)
            if mode == "reset":
                fork.reset_carriers()
            walked.append(_walk(fork, ep))
        out.append(walked)
    return out, live


def wake_only_twin(seed, n_episodes):
    live, rng = make_reservoir(seed), np.random.default_rng(seed)
    for _ in range(n_episodes):
        _wake(live, rng)
    return live


def main():
    diffs, rows, void = [], [], []
    for seed in SEEDS:
        for cell in CELLS:
            problem = tp.PROBLEMS[pdc.PD_CELLS[cell]]
            teach = pdc._teach_stream(problem, seed, EPOCHS)
            held = list(problem.episodes(seed, "future"))
            labels = sorted({ep[-1].label for ep in teach})
            acc = {}
            for mode in ("reset", "carried"):
                p, live = paths(seed, problem, teach, held, mode)
                reads = pdc._run_label_arm(seed, "RSTDP_D", p, labels, None)
                acc[mode] = sum(a == b for a, b in reads) / len(reads)
                if mode == "carried":
                    p2, _ = paths(seed, problem, teach, held, mode)  # C1
                    if [[t.x for t in e] for s in p for e in s] != [
                        [t.x for t in e] for s in p2 for e in s
                    ]:
                        void.append((seed, cell, "C1 twin differs"))
                twin = wake_only_twin(seed, len(teach) + len(held))  # C2
                if live.fingerprint() != twin.fingerprint():
                    void.append((seed, cell, f"C2 live pool changed under {mode} forks"))
            if cell == CELLS[0]:
                ep = teach[0]
                live = make_reservoir(seed)  # C3: the red, one episode on the live pool itself
                twin = make_reservoir(seed)
                _walk(live, ep)
                if live.fingerprint() == twin.fingerprint():
                    void.append((seed, cell, "C3 red did not fire"))
                f1, f2 = copy.deepcopy(make_reservoir(seed)), make_reservoir(seed)  # C4
                _wake(f1, np.random.default_rng(seed))
                f1.reset_carriers(), f2.reset_carriers()
                if _walk(f1, ep)[-1].x != _walk(f2, ep)[-1].x:
                    void.append((seed, cell, "C4 reset fork != fresh factory reset"))
            d = acc["carried"] - acc["reset"]
            diffs.append(d)
            rows.append((seed, cell, acc["reset"], acc["carried"], d))
            print(
                f"seed {seed} {cell:5s} reset {acc['reset']:.3f} carried {acc['carried']:.3f} diff {d:+.3f}",
                flush=True,
            )
    n = len(diffs)
    mean = sum(diffs) / n
    se = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1) / n) if n > 1 else float("nan")
    print(f"pairs {n}  mean(carried-reset) {mean:+.4f}  SE {se:.4f}  2SE {2 * se:.4f}")
    for c in CELLS:
        ds = [r[4] for r in rows if r[1] == c]
        print(f"  {c:5s} mean diff {sum(ds) / len(ds):+.4f}")
    if void:
        print("VOID:", void)
        return 2
    print("DECISION:", "CARRIED" if mean > 2 * se else "RESET")
    return 0


if __name__ == "__main__":
    sys.exit(main())
