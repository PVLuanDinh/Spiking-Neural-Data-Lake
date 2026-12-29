"""G6 / T114 part (e): short, medium and long nights, each beside nights of equal work, the order of its stages
shuffled, and a night stopped and gone on with in a new process. Design: docs/handoff/G6-SOLVE-SLEEP-DESIGN-1228.md section 3.

PRACTICE ONLY: R3's exposed dev seeds, no verdict table, no claim. Teaching, held-out lines, scoring, the scratch-home
guards and the fresh-process evaluation are R3's own (`sleep_plasticity_ab`), which keeps the one campaign.

Per length: STAGED; FLAT, as many presentations, all teaching; FLATN, as many TEACHING presentations as STAGED
(a `rem` one teaches nothing); SHUFFLED, STAGED's own stages in another order. STAGED against FLATN shows what
`rem` adds, against FLAT whether stages pay. A longer night replays more, so "longer is better" may only be
read as "more replay is better". STAGED-MEDIUM-ONEBOUT is the medium night uncut: what cutting does.

One arm = one scratch home: a process teaches, runs the night and closes; a -STOPPED or -KILLED arm ends after
the night's first part and a second process runs the rest; the last process restores and scores, learning off.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.sleep_length_arms            (self-check)
  ... sleep_length_arms run --out DIR [--seeds 16000 ...] [--arms STAGED-SHORT ...]
  ... sleep_length_arms read --out DIR
"""

import argparse
import json
import os
import random
import sys
import time
from unittest.mock import patch

from snn_data_lake.engine.staged_sleep_bout import (
    night_parts,
    run_bout,
    run_night,
    stages_total,
)
from snn_data_lake.instruments import sleep_plasticity_ab as ab
from snn_data_lake.substrate.home import lake_snapshot, live_lake_untouched

# distinct-from: instruments/sleep_plasticity_ab.py -- its F5 runs ONE bout of one length per process and its F4
#   lengths drove the retired replay tick; reused here for everything but the nights. Site read.
CYCLE = (("nrem", 32), ("rem", 16), ("nrem", 32))
LENGTHS = {"SHORT": 1, "MEDIUM": 4, "LONG": 16}  # cycles
KINDS = ("STAGED", "FLAT", "FLATN", "SHUFFLED")
ONE_BOUT = "STAGED-MEDIUM-ONEBOUT"
TWO_PROCESSES = ("STOPPED", "KILLED")
ARMS = (
    "NONE",
    *(f"{kind}-{length}" for length in LENGTHS for kind in KINDS),
    *(f"STAGED-{length}-{end}" for length in LENGTHS for end in TWO_PROCESSES),
    ONE_BOUT,
)


def stages_of(arm, seed):
    """The arm's night as the runner's stage list. FLAT and FLATN have one stage per STAGED part; SHUFFLED is
    STAGED's own stages in another order, `nrem` first (a `rem` before any replay would starve)."""
    if arm == "NONE":
        return []
    kind, length = arm.split("-")[:2]
    night = list(CYCLE) * LENGTHS[length]
    if kind == "SHUFFLED":
        rng, staged = random.Random(f"g6.order:{length}:{seed}"), list(night)
        while night == staged or night[0][0] != "nrem":
            rng.shuffle(night)
    stages = [(name, {"presentations": n, "structural_candidates": None}) for name, n in night]
    if kind.startswith("FLAT"):
        sizes = [
            stages_total(s for s in part if kind == "FLAT" or s[0] == "nrem")
            for part, _ in night_parts(stages, seed)
        ]
        stages = [("flat", {"presentations": n, "structural_candidates": None}) for n in sizes]
    return stages


def rem_pools(parts):
    """For each `rem` stage, how many replays it could recombine: those before it in its own part."""
    out = []
    for part, _ in parts:
        replayed = 0
        for name, budget in part:
            if name == "rem":
                out.append(replayed)
            else:
                replayed += budget["presentations"]
    return out


def run_process(arm, seed, first):
    """One process of an arm: the first teaches and starts the night; a second goes on with it."""
    from snn_data_lake.engine.brain import make_brain

    ab.require_scratch_home()
    brain = make_brain(seed=seed)
    ixn, stages = brain.brain._ixn, stages_of(arm, seed)
    parts = [(stages, seed)] if arm == ONE_BOUT else night_parts(stages, seed)
    if first:
        *_, teach_a, teach_b, _oracle = ab.split_and_order(seed)
        for rep in teach_a + teach_b:
            for line, label in rep:
                ixn.learn_turn(line, firewall_intent=label)
    # a taught presentation answered wrongly writes twice (the right answer up, the wrong one down), so equal
    # work is counted in presentations and the writes are only reported
    calls = {"forward": "_argmax_label", "taught": "interact", "writes": "_deposit"}
    work = dict.fromkeys(calls, 0)

    def counted(name, call):
        def run(self, *args, **kwargs):
            work[name] += self is ixn  # the bout's preview learner is another object
            return call(self, *args, **kwargs)

        return run

    before, weights = ab.weights_digest(ixn), ixn.weights()
    wall, cpu, asked = time.perf_counter(), time.process_time(), []

    def record(done):
        moved = sum(abs(a - b) for x, y in zip(weights, ixn.weights()) for a, b in zip(x, y))
        return {
            **work,
            "moved": moved,
            "before": before,
            "after": ab.weights_digest(ixn),
            "parts": [done, len(parts)],
            "rem_pools": rem_pools(parts),
            "wall_s": round(time.perf_counter() - wall, 3),
            "cpu_s": round(time.process_time() - cpu, 3),
        }

    def stop():
        """Asked before each part: true once the first is saved."""
        asked.append(1)
        if len(asked) == 1:
            return False
        if arm.endswith("KILLED"):  # no close: only what the lake holds goes on
            print(json.dumps(record(1)), flush=True)
            os._exit(0)
        return True

    done = len(parts)
    counters = {method: counted(name, getattr(type(ixn), method)) for name, method in calls.items()}
    with patch.multiple(type(ixn), **counters):
        if arm == ONE_BOUT:
            run_bout(brain, stages, rng_seed=seed)
        elif stages:
            cut = first and arm.endswith(TWO_PROCESSES)
            _, done, _ = run_night(brain, stages, rng_seed=seed, stop=stop if cut else None)
    out = record(done)
    brain.close()
    return out


def run_arm(out, arm, seed):
    """One arm on one seed, start to end, in its own scratch home; a finished record is never run again."""
    from snn_data_lake.substrate.home import throwaway_home

    ab.guard_out(out)
    path = os.path.join(out, f"{arm}_{seed}.json")
    if os.path.exists(path):
        with open(path, encoding="ascii") as f:
            return json.load(f)
    homes = os.path.join(out, "homes")
    os.makedirs(homes, exist_ok=True)
    live, err = lake_snapshot(ab.LIVE_LAKE), path[:-5] + ".stderr.txt"
    with throwaway_home(live_home=ab.LIVE_LAKE, parent=homes) as home:
        processes = [
            ab._child(
                ["night", arm, str(seed), which],
                home,
                err_path=err,
                module="sleep_length_arms",
            )
            for which in (("first", "rest") if arm.endswith(TWO_PROCESSES) else ("first",))
        ]
        rec = {"arm": arm, "seed": seed, "processes": processes}
        rec.update(ab._child(["evaluate", str(seed), ""], home, err_path=err))
    ok, changed = live_lake_untouched(ab.LIVE_LAKE, live)
    if not ok:
        raise RuntimeError(f"the live lake changed during {arm} {seed}: {changed[:5]}")
    with open(path + ".new", "w", encoding="ascii") as f:
        json.dump(rec, f)
    os.replace(path + ".new", path)
    return rec


def faults(recs):
    """What makes a set of records unusable: work other than the plan's, an unfinished night, another start, a
    stopped night that ended elsewhere than the uninterrupted one, or an evaluation that learned."""
    by, out = {(r["arm"], r["seed"]): r for r in recs}, []
    for (arm, seed), r in sorted(by.items()):
        runs, base = r["processes"], by.get((arm.rpartition("-")[0], seed))
        stages = stages_of(arm, seed)
        want = [stages_total(stages), stages_total(s for s in stages if s[0] != "rem")]
        if [sum(p[k] for p in runs) for k in ("forward", "taught")] != want:
            out.append(f"WORK {arm} {seed}")
        if runs[-1]["parts"][0] != runs[-1]["parts"][1]:
            out.append(f"UNFINISHED {arm} {seed}")
        if len({x["processes"][0]["before"] for (_, s), x in by.items() if s == seed}) != 1:
            out.append(f"START {arm} {seed}")
        if r["eval_before"] != r["eval_after"]:
            out.append(f"EVALUATION {arm} {seed}")
        if arm.endswith(TWO_PROCESSES):
            if runs[0]["parts"][0] != 1 or runs[1]["before"] != runs[0]["after"]:
                out.append(f"STOP {arm} {seed}")
            if base is None or (runs[-1]["after"], r["restored"], r["margin"]) != (
                base["processes"][-1]["after"],
                base["restored"],
                base["margin"],
            ):
                out.append(f"CONTINUED {arm} {seed}")
    return out


def carrier(recs, seeds):
    """A and B, 2026-12-28, fixed before the run: (c)'s night is the shortest length whose night beats NONE on
    held-out right answers (R3's superiority rule over the 8 seeds), FLAT unless STAGED beats it; None = no
    length does and (c) ends REFUSED. A choice made on practice seeds: its gain is never quoted as a result."""
    right = {(r["arm"], r["seed"]): sum(r["restored"]) for r in recs}

    def against(arm, other):
        return ab.verdict(
            f"{arm} > {other}", [right[arm, s] - right[other, s] for s in seeds], seeds
        )

    read = [against(f"{kind}-{n}", "NONE") for n in LENGTHS for kind in ("FLAT", "STAGED")]
    read += [
        against(f"STAGED-{n}", f"{k}-{n}") for n in LENGTHS for k in ("FLAT", "FLATN", "SHUFFLED")
    ]
    met = {v.name for v in read if v.met}
    for n in LENGTHS:
        staged = f"STAGED-{n} > NONE" in met and f"STAGED-{n} > FLAT-{n}" in met
        if staged or f"FLAT-{n} > NONE" in met:
            return f"{'STAGED' if staged else 'FLAT'}-{n}", read
    return None, read


def main():
    for seed in (0, 1):
        for length, cycles in LENGTHS.items():
            staged, flat, flatn, shuffled = (stages_of(f"{k}-{length}", seed) for k in KINDS)
            assert sorted(map(str, staged)) == sorted(map(str, shuffled)) and staged != shuffled
            assert staged[0][0] == shuffled[0][0] == "nrem"
            sizes = [[stages_total(p) for p, _ in night_parts(s, 0)] for s in (staged, flat, flatn)]
            assert sizes[0] == sizes[1] and [len(x) for x in sizes] == [cycles + 1] * 3
            assert (sum(sizes[0]), sum(sizes[2])) == (80 * cycles, 64 * cycles)
    print("sleep_length_arms self-check OK: 80, 320 and 1280 presentations, 64, 256 and 1024 of them "
          "teaching; flat nights cut as the staged ones; shuffled nights hold the same stages")  # fmt: skip


def _cli(argv):
    if argv[0] == "night":
        print(json.dumps(run_process(argv[1], int(argv[2]), argv[3] == "first")))
        return
    p = argparse.ArgumentParser(prog="sleep_length_arms")
    p.add_argument("cmd", choices=["run", "read"])
    p.add_argument("--out", required=True)
    p.add_argument("--seeds", nargs="*", type=int, default=list(ab.SEED_SETS["dev"]))
    p.add_argument("--arms", nargs="*", default=list(ARMS), choices=ARMS)
    a = p.parse_args(argv)
    if not set(a.seeds) <= {*ab.SEED_SETS["dev"], *ab.RED_SEEDS}:
        raise SystemExit("refused: practice reads R3's exposed dev seeds only")
    if a.cmd == "run":
        for seed in a.seeds:
            for arm in a.arms:
                r = run_arm(a.out, arm, seed)
                print(arm, seed, f"{sum(r['restored'])}/{len(r['restored'])}", flush=True)
        return
    recs = []
    for arm in a.arms:
        for seed in a.seeds:
            path = os.path.join(a.out, f"{arm}_{seed}.json")
            if os.path.exists(path):
                with open(path, encoding="ascii") as f:
                    recs.append(json.load(f))
    bad = faults(recs)
    print("PRACTICE, never a verdict. faults:", bad or "none")
    for arm in a.arms:
        rows = [r for r in recs if r["arm"] == arm]
        if rows:
            right, runs = [sum(r["restored"]) for r in rows], [r["processes"] for r in rows]
            f, t, w, moved, wall, cpu = (
                sum(p[k] for ps in runs for p in ps) / len(rows)
                for k in ("forward", "taught", "writes", "moved", "wall_s", "cpu_s")
            )
            pools = runs[0][0]["rem_pools"]
            pool = f"{len(pools)} rem of {min(pools)}-{max(pools)}" if pools else "no rem"
            print(
                f"{arm:22s} right {right} of {len(rows[0]['restored'])}, margin "
                f"{sum(r['margin'] for r in rows) / len(rows):.4f}; forward {f:.0f}, taught {t:.0f}, writes "
                f"{w:.0f}, weight moved {moved:.2f} (per process, summed), parts {runs[0][0]['parts'][1]}, {pool}, wall {wall:.2f} s, cpu {cpu:.2f} s"
            )
    if {r["arm"] for r in recs} >= set(ARMS) and len(recs) == len(ARMS) * ab.S:
        if bad:
            print("no carrier: the records are faulty")
            return
        chosen, read = carrier(recs, a.seeds)
        for v in read:
            print(f"{v.name:32s} mean {v.mean:+.3f} sd {v.sd:.3f} of 20, met {v.met}")
        print(
            "carrier for (c):",
            chosen or "none, (c) ends REFUSED for this workload and these lengths",
        )


if __name__ == "__main__":
    _cli(sys.argv[1:]) if len(sys.argv) > 1 else main()
