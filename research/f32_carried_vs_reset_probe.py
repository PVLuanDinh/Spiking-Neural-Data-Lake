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

ADDENDUM 1, 2026-12-05 08:55Z, REGISTERED BEFORE ITS RUN (nothing above is edited; the first run is
reproducible at commit a292a585 and its log is evidence/f32-carried-vs-reset-1205.log):
- DISCLOSURE (reviewer C): the first run's seeds 9100-9105 lie inside G3's CONFIRMATORY_SEEDS
  (9100-9107, instruments/growth_campaign.py), a block that is "read once". Exposed at those seeds:
  the Part D cells' teach and future episodes, and RSTDP_D held-out accuracy on reset and carried
  forks of make_reservoir(seed). No G3 arm ran, no unit was grown and no R(arm, s) was computed.
  The first run's DECISION is not relied on; whether G3 re-claims its block is G3's own amendment.
- The first run recomputed with the SEED as the unit (reviewer B; exposed data, used only to size
  this rerun): d_s = mean over the 5 cells of (carried - reset); n 6, mean -0.1156, SD 0.0694,
  SE 0.0283, 2SE 0.0566.
- RERUN on DEV seeds 9060-9070 (growth_campaign.DEV_SEEDS, "exposed: design measurements"). S = 11
  from that measured SD: one-sided .05, power .8, for HALF the first run's effect (0.058; d 0.83).
- UNIT: the seed. CARRIED only if mean_s(d_s) > 2 SE over seeds; otherwise RESET. The
  (seed, cell)-pair figure is printed for reference and decides nothing.
- THIRD ARM, FACTORY (the P2 A/B owed before the posed-door factory pool retires): pd_pool(seed,
  "carry"), reset_carriers() before each episode, walked by the same _walk. e_s = mean over cells of
  (reset fork - factory). The retirement proceeds unless mean_s(e_s) < -2 SE over seeds (the fork of
  THE reservoir is worse); then nothing retires and the figure goes to the coordinator. Both pools
  are make_pool("lsm", PD_POOL_CONFIG, <recording seed>, "carried", window=0); only the recording
  seed differs, so no systematic difference is expected and equality of means is not claimed.
- C5 (else VOID): FACTORY's features through _walk equal pdc._path(seed, "carry", ...) bit for bit.
- Printed, no rule (reviewer A's scale point): copy.deepcopy(pool) seconds at this pool size.

ADDENDUM 2, 2026-12-05, WRITTEN AFTER ADDENDUM 1's RUN (a result note; nothing above is edited; the log is
evidence/f32-addendum1-dev-seeds-1205.log, commit dc3d7394):
- DECISION RESET. By seed, n 11: mean(carried - reset) -0.1205, SE 0.0210, 2SE 0.0421. No control voided
  (C1-C5). It agrees with the first run (exposed seeds 9100-9105: -0.1156, SE 0.0283).
- SCOPE: an ungrown pool, and ten uniform random percepts between episodes standing in for live state.
  RESET is decided for that case only; a grown pool and the real tick's percepts are not read here.
- RETIREMENT A/B. By seed, n 11: mean(fork - factory) -0.0227, SE 0.0434, 2SE 0.0867. The registered rule
  (stop only below -2 SE) reads PROCEED. That is "no regression shown", a DESCRIPTIVE reading: the interval
  -0.1094 to +0.0640 spans -0.05, so against a 0.05 margin it is INCONCLUSIVE, and "no worse" is not
  claimed (reviewers C and D). dc3d7394's subject line overstated it. The retirement (760d40c8) rests on
  the structural argument and the identical-input mechanism A/B in that commit, not on this figure.
- deepcopy(pool) at N=256: 0.00315 s.
"""

import copy
import math
import sys
import time

import numpy as np

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.instruments import g5_part_d_cells as pdc
from snn_data_lake.instruments.g5_readout_cells import pd_pool, pool_features
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.reservoir.recurrent_pool import N_IN

SEEDS = range(9060, 9071)  # addendum 1; the first run: range(9100, 9106)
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


def factory_paths(seed, teach, held):
    """The retiring posed-door pool, by the same walk: reset at each episode boundary."""
    pool, out = pd_pool(seed, "carry"), []
    for stream in (teach, held):
        walked = []
        for ep in stream:
            pool.reset_carriers()
            walked.append(_walk(pool, ep))
        out.append(walked)
    return out


def _by_seed(rows, col):
    """(n, mean, SE) of the per-seed means of `col`: the seed is the unit."""
    seeds = sorted({r[0] for r in rows})
    ds = [sum(r[col] for r in rows if r[0] == s) / sum(r[0] == s for r in rows) for s in seeds]
    n, mean = len(ds), sum(ds) / len(ds)
    return n, mean, math.sqrt(sum((x - mean) ** 2 for x in ds) / (n - 1) / n)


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
            fp = factory_paths(seed, teach, held)
            reads = pdc._run_label_arm(seed, "RSTDP_D", fp, labels, None)
            acc["factory"] = sum(a == b for a, b in reads) / len(reads)
            if cell == CELLS[0]:
                ref = pdc._path(seed, "carry", problem, teach, held)  # C5
                if [[t.x for t in e] for s in fp for e in s] != [
                    [t.x for t in e] for s in ref for e in s
                ]:
                    void.append((seed, cell, "C5 factory walk != pdc._path"))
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
            e = acc["reset"] - acc["factory"]
            rows.append((seed, cell, acc["reset"], acc["carried"], d, e))
            print(
                f"seed {seed} {cell:5s} reset {acc['reset']:.3f} carried {acc['carried']:.3f} "
                f"diff {d:+.3f}  factory {acc['factory']:.3f} fork-factory {e:+.3f}",
                flush=True,
            )
    n = len(diffs)
    mean = sum(diffs) / n
    se = math.sqrt(sum((x - mean) ** 2 for x in diffs) / (n - 1) / n) if n > 1 else float("nan")
    print(f"pairs {n}  mean(carried-reset) {mean:+.4f}  SE {se:.4f}  2SE {2 * se:.4f}")
    for c in CELLS:
        ds = [r[4] for r in rows if r[1] == c]
        print(f"  {c:5s} mean diff {sum(ds) / len(ds):+.4f}")
    t0 = time.perf_counter()
    for _ in range(20):
        copy.deepcopy(live)
    print(f"deepcopy(pool) at N={live.n}: {(time.perf_counter() - t0) / 20:.5f} s")
    n_s, d_mean, d_se = _by_seed(rows, 4)
    _, e_mean, e_se = _by_seed(rows, 5)
    print(f"BY SEED n {n_s}  mean(carried-reset) {d_mean:+.4f}  SE {d_se:.4f}  2SE {2 * d_se:.4f}")
    print(f"BY SEED n {n_s}  mean(fork-factory) {e_mean:+.4f}  SE {e_se:.4f}  2SE {2 * e_se:.4f}")
    if void:
        print("VOID:", void)
        return 2
    print("DECISION:", "CARRIED" if d_mean > 2 * d_se else "RESET")
    print("RETIREMENT A/B:", "REGRESSION, do not retire" if e_mean < -2 * e_se else "PROCEED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
