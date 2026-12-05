r"""G10 pre-registration (DRAFT), section 8a: STAGE 0 of the pilot (UNCERTIFIED; reads no claim contrast).

One generation per seed on a throwaway home. It reads four things and nothing else: the PRICE of the pieces,
the A/A difference (the same settings on both sides of a keep comparison), whether the readout learning rate
MOVES the KEEP cost between the two ends of its pinned range, and which problems this learner solves at all.

Every number is STAGE 0: nothing here is pinned into the campaign, the A/A margin is provisional, and the
liveness reading does NOT satisfy the pre-registration's live-knob gate (that needs the campaign's own stream
and the planted shift). Sittings teach the bare learner with no growth, so every price is a lower bound. The
eleven taught problems are exposed for G10 once this has run. Seeds are claimed on the board first.

    python -m snn_data_lake.instruments.g10_stage0 run OUT.jsonl SEED [SEED ...]

A bare invocation is the self-check of the summary rule on planted rows (no brain).
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_engine_binder as gb
from snn_data_lake.readout import taught_problems as tp

# pinned by section 8a BEFORE the run
RATE_RANGE, RATE_START = (0.02, 0.20), 0.06
TRAIN, FORK_TRAIN, KEEP, EXAM = "i.S0C1", "i.S1C1", ("i.S0C0", "i.S1C0", "ii.twin"), "U"
CAP = 320  # the scorer's presentation cap, and the tick budget B at one tick per taught episode
G = 10_000  # loose


class BareArm:
    """Teaches the brain's own learner through the taught-problem reader, with no grown segment (the same
    arm as the engine driver's test fixture). This is why every stage 0 price is a lower bound."""

    def __init__(self, learner, problem, seed):
        self.problem, self.seed, self.reader = problem, seed, tp.Reader(learner)
        (epoch,) = problem.teach_epochs(seed, 1)
        self.texts = tuple(self.reader.text(e) for e in epoch)
        self._schedule = problem.teach_epochs(seed, 10**6)
        self.epochs_taught, self.attempts, self.segment = 0, [], ()

    def attempt(self, epochs):
        for _ in range(epochs):
            for episode in next(self._schedule):
                self.reader.teach(episode, episode[-1].label)
            self.epochs_taught += 1
        reads = tp.read_split(self.problem, self.seed, "validation", self.reader.route)
        solved = tp.solved(self.problem, self.seed, "validation", reads)
        self.attempts.append({"epochs": epochs, "solved": solved})
        return solved


def one_seed(root, seed, cap=CAP):
    """Stage 0 for one seed under `root` (a throwaway home's directory). Returns its row."""
    initial = {gb.RATE: RATE_START}
    kw = {
        "bind": BareArm,
        "B": cap,
        "G": G,
        "teach_ticks": 1,
        "fresh_process": False,
        "settings": dict(initial),
        "apply_settings": gb.HOOK,
    }
    clock, t = {}, time.perf_counter()

    def lap(name):
        nonlocal t
        now = time.perf_counter()
        clock[name], t = round(now - t, 3), now

    with eg.carried_lake_engine(Path(root) / "arm", seed, "CARRIED", **kw) as e:
        fork_or_train = {0: [TRAIN], 1: [FORK_TRAIN]}
        b = gb.EngineBinder(
            e,
            Path(root) / "scores",
            f"STAGE0:{seed}",
            lambda g: fork_or_train[g],
            lambda g: list(KEEP),
            lambda g: [EXAM],
            cap,
            initial,
        )
        b.begin(initial, 0)
        lap("generation_and_one_exam_sitting_s")
        with e.exam_copy(0):
            pass
        lap("home_copy_and_two_hashes_s")
        aa = b.aa_read(initial, 0)
        lap("aa_comparison_s")
        low, high = ({gb.RATE: r} for r in RATE_RANGE)
        live = b._compare("live", low, high, 0)
        lap("live_comparison_s")
        home = e.home(0)
        size = sum(f.stat().st_size for f in home.rglob("*") if f.is_file())
        totals = e.totals()
    return {
        "stage": 0,
        "seed": seed,
        "aa_diff": aa,
        "live_diff": abs(live["cost"]["before"] - live["cost"]["after"]),
        "live_cost": dict(
            zip(RATE_RANGE, (live["cost"]["before"], live["cost"]["after"]), strict=True)
        ),
        "price": dict(clock, home_bytes=size),
        "training": [{k: r[k] for k in ("problem", "solved", "ticks")} for r in b.training],
        "sittings": [
            {
                k: r.get(k)
                for k in ("role", "problem", "solved", "presentations", "taught", "examinee_cpu_s")
            }
            for r in b.sittings
        ],
        "forks": b.forks,
        "totals": totals,
    }


def summary(rows):
    """The stage 0 reading, by the rules of section 8a: the provisional A/A margin, and on how many seeds
    the rate moved the KEEP cost by more than it."""
    margin = gb.aa_margin([r["aa_diff"] for r in rows])
    moved = [r["seed"] for r in rows if r["live_diff"] > margin]
    return {
        "stage": 0,
        "seeds": len(rows),
        "aa_margin_provisional": margin,
        "rate_moved_keep_cost_on": moved,
        "report_at_once": not moved,  # no seed moved: the design returns to both reviewers
        "satisfies_live_knob_gate": False,  # never: that gate needs the stream and the planted shift
    }


def run(out, seeds):
    from snn_data_lake.substrate import home as H

    sb._SETTINGS[gb.RATE] = RATE_RANGE  # in this process only; the code's list stays unpinned
    rows = []
    with open(out, "a", encoding="ascii", newline="\n") as f:
        for seed in seeds:
            with H.throwaway_home() as root:
                row = one_seed(root, int(seed))
            rows.append(row)
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
            print(f"STAGE 0 seed {seed}: price {row['price']}", flush=True)
        f.write(json.dumps(summary(rows), sort_keys=True) + "\n")
    print(f"STAGE 0 summary (provisional, pins nothing): {summary(rows)}")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["run"]:
        return run(argv[1], argv[2:])
    tie = [{"seed": s, "aa_diff": 0.0, "live_diff": d} for s, d in ((1, 0.0), (2, 4.0))]
    got = summary(tie)
    assert got["aa_margin_provisional"] == 0.0 and got["rate_moved_keep_cost_on"] == [2]
    noisy = [{"seed": s, "aa_diff": 5.0, "live_diff": 4.0} for s in (1, 2)]
    assert summary(noisy)["report_at_once"] and not summary(noisy)["satisfies_live_knob_gate"]
    print(
        "g10_stage0 OK: summary rule on planted rows (a tie A/A, and a rate that moves nothing); no brain"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
