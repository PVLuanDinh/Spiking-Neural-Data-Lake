# distinct-from: instruments/engine_generation.py::TaughtPose -- G10's sitting binding under a tick budget; these are G9's per-problem arms for the re-cut driver's run_row
"""G9 re-cut arms: how a problem is taught and how the brain sleeps, per arm (prereg sections 2.1, 2.3).

An instrument, not a mechanism. `g9_recut_run.run_row(order, arm, seed)` calls `arm.teach(brain, pid)`,
then `arm.sleep(brain)`, then saves, for each problem in the registered order. This module builds those
two calls on the real posed path:

  * teach: the problem is posed on the brain's own grower (`Grower.pose_taught`, the owner-binding
    line) and its grow-attempt loop runs to SOLVED or to its pause (`Grower.run`): growth and attempts
    are the loop's own; an UNSOLVED (paused) problem draws its next budget by `Ledger.new_teaching`
    and runs again, up to k_max budgets (R1.11 B(a)). A counted pose passes diagnosis=False (gate 10: `pose_taught` refuses diagnosis
    on unless uncounted=True). What the loop is posed with (factory, teaching schedule, projections,
    unit arm, k, admission, loop options, `held=`) is the campaign pre-registration's (section 6 item
    4), per arm, so it comes in as `pose(brain, problem, arm_id)`; no value is picked here. A7 needs
    its own projections and schedule (more births and attempts at batch 1). Each taught row records
    whether `held=` was passed (G3's grow-time trial, not decision 2's sleep trial; rows that differ
    are not comparable).
  * sleep: `sleep_ticks` real `Brain.tick` calls at the sleep phase, then one at the wake phase (the
    brain is first settled awake, so the sleep is entered, never resumed). Every arm's sleep is forced
    by the clock phase: no arm sleeps on its own circadian schedule, so "as built" means as built under
    a forced sleep. The count is the pre-registration's; none is picked here. Posed growth runs in
    `Grower.run`, never at sleep; a sleep tick's growth is the percept grower's (`_sleep_tick`).

Built arms (each refuses by name when its switch did not take):
  * A0   the engine as built. It is neither A0c nor A0a: no transport-form switch exists on the posed
         path, and it is not the registered reference until section 6 item 14a is ruled.
  * A5   growth OFF at A0's final size (presized; lifting amendment section 6, leg L2): A0's pose
         plus `presize=N`, N = len(A0's `unit_ids`) on that seed and problem (A0 runs first), never
         with `held=` (`G9_A5_HELD`). The units come from the same grown source A0 draws from, so L2
         isolates growth interleaved with attempts, not which units growth picks. The loop's first run
         admits N units by whole batches before any attempt, then never grows; each budget gets the
         attempts a growing budget could make (`GrowthLoop._run_presized`). Red: a unit admitted after
         the presize refuses `G9_A5_GREW`; fewer than N refuses `G9_A5_SHORT` (a partial presize already
         refuses `G9_A5_PRESIZE_PARTIAL` at the loop's next run). Its
         control (SC-012b's equal-count silencing) is read in the fresh process: `g9_recut_run.sc012b`.
  * A7   A0 with single-neuron growth (`unit_arm="SINGLE"`) at the same budget. Built; NOT READ until a
         unit source that reads history exists (R1.20).
  * A10  sleep OFF: the same ticks with the consolidation gate answering False (`sleep_pressure.gate_from`,
         reused). Red: any sleep tick refuses `G9_A10_SLEPT`.
  * A10T A10's transparency twin: the same harness passing the clock's own gate through.
A0 and A10T refuse `G9_SLEEP_DID_NOT_RUN` if a sleep entered nothing (the positive control). The count
is of tick-mode edges, which equal `_enter_sleep` calls (Brain.tick); "over the run" is the sum of the
`slept` rows, valid because teaching never ticks the brain. A sleep-path fault swallowed by the brain
(`_sleep_faults`) refuses `G9_SLEEP_FAULTED`. Under A10 the forced-night ticks run as wake ticks.

Leg C-COST (lifting amendment section 6) is collected, never read here: each taught row carries
`cost` (process CPU, all threads, and wall seconds of the pose and its runs; per unit = cpu_s /
len(unit_ids)) and
each fresh read carries `cpu_s` (per answer = cpu_s / n; `g9_recut_run.eret_read`). Its metric and
direction are the pre-registration's (values draft, item C-COST); same machine only.

Every other arm the plan names refuses `G9_ARM_UNBUILT` with what it lacks (`UNBUILT`).
"""

import contextlib
import os
import time

from snn_data_lake.engine.brain import _force
from snn_data_lake.instruments.sleep_pressure import gate_from

WAKE, SLEEP = 0.25, 0.75  # clock phases (engine.brain._force's convention)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "G9Arm": (
        "NOT_A_RULE",
        "poses a problem on the grower and ticks the brain; learning is the grower loop's own",
    ),
}

#: The plan's arms (sections 2.1-2.3) this module does not build, and what each lacks on the posed path.
UNBUILT = {
    "A0c": "no transport-form switch on the posed path (section 6 item 14a)",
    "A0a": "no transport-form switch on the posed path (section 6 item 14a)",
    "A1": "no switch removes the reservoir from the posed read (R-ONE-POOL ledger, item 15)",
    "A2": "no norm-matched random feed source",
    "A3c": "no encoder swap on THE reservoir (R1.15)",
    "A3a": "no time-shuffled brain drive",
    "A4": "the bound adapter's attempt fixes return_neutered=False; no time-shuffled return control",
    "A6": "pose_taught fixes the adapter's grown_source; no budget-matched random source",
    "A8-imp": "no imposed-column wiring arm",
    "A8-rand": "no random-attachment wiring arm",
    "A9": "no untrained twin at the engine's final topology",
    "A0-shuf": "no weight-shuffled twin",
    "A11": "no composed whole-engine freeze",
    "A11-planted": "no planted-change twin (needs A11)",
    "O3-sham": "per path (one per neuter arm and workspace row); no sham hooks",
}


class G9ArmRefused(ValueError):
    """A G9 arm refused by name (the message starts with the name)."""


def _posed_marks(brain):
    """Every posed reader's `state_mark` (learner, solved stamp, return port): what a sleep must not move."""
    actors = getattr(brain, "_g9_actors", None) or {}
    return {pid: repr(a.reader.state_mark()) for pid, a in sorted(actors.items())}


def _entries(was_asleep, modes):
    """Sleep entries in a run of tick modes that started from `was_asleep`."""
    n, prev = 0, was_asleep
    for mode in modes:
        asleep = mode == "asleep"
        n += asleep and not prev
        prev = asleep
    return n


def _kept(ledger, pid):
    """The problem's born units with no `unit_retire` row: A0's final N is their count (A5's presize
    reads it from A0's row on the same seed and problem); SC-012b's silencing reads their ids."""
    gone = {
        r["unit_id"]
        for r in ledger.events()
        if r.get("kind") == "unit_retire" and r.get("problem_id") == pid
    }
    return sorted(
        r["unit_id"] for r in ledger.units() if r["problem_id"] == pid and r["unit_id"] not in gone
    )


def _check_presized(ledger, pid, n):
    """A5's red: every unit was admitted presized, before the first attempt, and they number `n`."""
    rows = [r for r in ledger.rows() if r.get("kind") == "problem" and r.get("problem_id") == pid]
    spent = [(i, r) for i, r in enumerate(rows) if r["op"] == "spend" and r.get("units")]
    first = next((i for i, r in enumerate(rows) if r["op"] == "attempt"), len(rows))
    if any(not r.get("presized") or i > first for i, r in spent):
        raise G9ArmRefused(f"G9_A5_GREW: {pid}: a unit was admitted after the presize")
    got = sum(r["units"] for _, r in spent)
    if got != n:
        raise G9ArmRefused(f"G9_A5_SHORT: {pid}: {got} units admitted, presize {n}")


class G9Arm:
    """One built arm: `teach(brain, pid)` and `sleep(brain)` for `run_row`, with a record per call."""

    def __init__(self, arm_id, *, pose, sleep_ticks):
        if arm_id in UNBUILT:
            raise G9ArmRefused(f"G9_ARM_UNBUILT: {arm_id}: {UNBUILT[arm_id]}")
        if arm_id not in BUILT:
            raise G9ArmRefused(f"G9_ARM_UNKNOWN: {arm_id!r}")
        if type(sleep_ticks) is not int or sleep_ticks <= 0:
            raise G9ArmRefused(f"G9_SLEEP_TICKS: a positive int, got {sleep_ticks!r}")
        self.id, self.pose, self.sleep_ticks = arm_id, pose, sleep_ticks
        self.taught, self.slept, self._brain = [], [], None

    def _rows_for(self, brain):
        if brain is not self._brain:  # a new run_row: the records are this row's alone
            self.taught, self.slept, self._brain = [], [], brain

    def _pose(self, brain, problem):
        kw = dict(self.pose(brain, problem, self.id))
        if self.id == "A7":
            if kw.get("unit_arm") == "SINGLE":
                raise G9ArmRefused(
                    "G9_A7_SAME_AS_A0: the reference pose already grows single neurons"
                )
            kw["unit_arm"] = "SINGLE"
        if self.id == "A5":
            if type(kw.get("presize")) is not int or kw["presize"] <= 0:
                raise G9ArmRefused("G9_A5_UNSIZED: A5's pose names its presize (A0's final N)")
            if "held" in kw:  # one trial would hold all N presized units (reviewer D 2026-12-17)
                raise G9ArmRefused("G9_A5_HELD: A5 is posed without held=")
        elif "presize" in kw:
            raise G9ArmRefused(f"G9_PRESIZE_NOT_A5: only A5 is presized, not {self.id}")
        return kw

    def teach(self, brain, pid):
        from snn_data_lake.readout.taught_problems import PROBLEMS

        self._rows_for(brain)
        grower = brain.grower
        kw = self._pose(brain, PROBLEMS[pid])
        if type(kw.get("epochs")) is not int or kw["epochs"] <= 0:
            raise G9ArmRefused("G9_EPOCHS_UNREGISTERED: the pose names its epochs per attempt")
        cpu0, wall0 = time.process_time(), time.perf_counter()  # C-COST: pose + every run
        grower.pose_taught(brain, PROBLEMS[pid], **kw)
        if self.id == "A7" and grower.posed[pid]["batch"] != 1:
            raise G9ArmRefused(f"G9_A7_NOT_SINGLE: posed batch {grower.posed[pid]['batch']}")
        # R1.11 B(a): up to k_max fresh budgets, each drawn by new teaching before its re-run (a
        # re-run on a spent budget would add one no-growth retry attempt instead)
        budgets = []
        rec = grower.run(pid)
        budgets.append({"state": rec.state, "spend": rec.spend_since_teach, "runs": rec.attempts})
        while rec.state == "UNSOLVED" and rec.budgets_drawn < grower.ledger.values.k_max:
            grower.ledger.new_teaching(pid)
            rec = grower.run(pid)
            budgets.append(
                {"state": rec.state, "spend": rec.spend_since_teach, "runs": rec.attempts}
            )
        cost = {"cpu_s": time.process_time() - cpu0, "wall_s": time.perf_counter() - wall0}
        if self.id == "A5":
            _check_presized(grower.ledger, pid, kw["presize"])
        self.taught.append(
            {
                "problem": pid,
                "state": rec.state,
                "spend_units": rec.spend_units,
                "attempts": rec.attempts,
                "epochs": kw["epochs"],
                "budgets": budgets,
                "held": "held" in kw,
                "cost": cost,
                "unit_ids": _kept(grower.ledger, pid),
                **({"presize": kw["presize"]} if "presize" in kw else {}),
                **grower.posed[pid],
            }
        )

    def _gate(self, brain):
        if self.id == "A10":
            return gate_from(brain, lambda: False)
        if self.id == "A10T":
            clock = brain.clock
            return gate_from(brain, lambda: type(clock).consolidation_gate(clock))
        return contextlib.nullcontext()

    def sleep(self, brain):
        if os.environ.get("NORD_SELFMOD") == "1":  # _enter_wake could run a self-build mid-arm
            raise G9ArmRefused("G9_SELFMOD_ON: unset NORD_SELFMOD for a G9 arm")
        self._rows_for(brain)
        was, faults0 = brain._was_asleep, dict(brain._sleep_faults)
        posed0 = _posed_marks(brain)
        with self._gate(brain):
            modes = _force(brain, WAKE, 1) if was else []
            modes += _force(brain, SLEEP, self.sleep_ticks) + _force(brain, WAKE, 1)
        row = {"entered": _entries(was, modes), "asleep_ticks": modes.count("asleep")}
        faults = {k: v - faults0.get(k, 0) for k, v in brain._sleep_faults.items()}
        faults = {k: v for k, v in faults.items() if v}
        self.slept.append({**row, "faults": faults})
        if faults:
            raise G9ArmRefused(f"G9_SLEEP_FAULTED: {self.id} {faults}")
        if (
            _posed_marks(brain) != posed0
        ):  # joins off, consolidate_posed dormant: checked, not assumed
            raise G9ArmRefused(f"G9_SLEEP_MOVED_POSED: {self.id} a sleep moved a posed learner")
        if self.id == "A10" and row["asleep_ticks"]:
            raise G9ArmRefused(f"G9_A10_SLEPT: {row}")
        if self.id != "A10" and not row["entered"]:
            raise G9ArmRefused(f"G9_SLEEP_DID_NOT_RUN: {self.id} {row}")


BUILT = ("A0", "A5", "A7", "A10", "A10T")


# ---- self-check -----------------------------------------------------------------------------------


class _Clock:
    phase = 0.0

    def consolidation_gate(self, phase=None):
        return self.phase >= 0.5


class _Brain:
    """A planted stand-in for `sleep`: ticks answer the clock's gate unless `leak` ignores it."""

    def __init__(self, leak=False, asleep=False, never=False):
        self.clock, self.leak, self._was_asleep = _Clock(), leak, asleep
        self._sleep_faults = {}
        if never:  # a gate that never opens
            self.clock.consolidation_gate = lambda phase=None: False

    def tick(self):
        asleep = self.clock.phase >= 0.5 if self.leak else self.clock.consolidation_gate()
        self._was_asleep = asleep
        return "asleep" if asleep else "awake"


def _entered(arm, brain):
    arm.sleep(brain)
    return arm.slept[-1]["entered"]


def planted_checks():
    """(name, expected refusal, got) for every planted case and its clean twin."""

    def refuses(fn, name):
        try:
            fn()
        except G9ArmRefused as e:
            return str(e).startswith(name)
        return False

    def arm(arm_id):
        return G9Arm(arm_id, pose=None, sleep_ticks=3)

    checks = [
        (f"{a} refuses as unbuilt", True, refuses(lambda a=a: arm(a), "G9_ARM_UNBUILT"))
        for a in UNBUILT
    ]
    checks += [
        ("unknown arm refuses", True, refuses(lambda: arm("A99"), "G9_ARM_UNKNOWN")),
        ("A0 sleeps", False, refuses(lambda: arm("A0").sleep(_Brain()), "G9_SLEEP_DID_NOT_RUN")),
        (
            "A0 on a brain that boots asleep enters once",
            True,
            _entered(arm("A0"), _Brain(asleep=True)) == 1,
        ),
        (
            "A0 on a gate that never opens refuses",
            True,
            refuses(lambda: arm("A0").sleep(_Brain(never=True)), "G9_SLEEP_DID_NOT_RUN"),
        ),
        (
            "A10T sleeps",
            False,
            refuses(lambda: arm("A10T").sleep(_Brain()), "G9_SLEEP_DID_NOT_RUN"),
        ),
        ("A10 does not sleep", False, refuses(lambda: arm("A10").sleep(_Brain()), "G9_A10_SLEPT")),
        (
            "A10 on a brain that ignores the gate refuses",
            True,
            refuses(lambda: arm("A10").sleep(_Brain(leak=True)), "G9_A10_SLEPT"),
        ),
    ]

    def ledger(*ops):
        rows = [{"kind": "problem", "problem_id": "p", "op": op, **f} for op, f in ops]
        return type("_L", (), {"rows": lambda self: rows})()

    pre, att = ("spend", {"units": 9, "presized": True}), ("attempt", {})
    checks += [
        (
            f"A5 {name}",
            want,
            refuses(lambda led=led: _check_presized(led, "p", 18), want or "G9_A5_"),
        )
        for name, want, led in (
            ("presized then attempts", False, ledger(pre, pre, att, att)),
            ("grows after an attempt", "G9_A5_GREW", ledger(pre, att, pre)),
            ("grows untagged", "G9_A5_GREW", ledger(pre, ("spend", {"units": 9}), att)),
            ("short of its presize", "G9_A5_SHORT", ledger(pre, att)),
        )
    ]
    checks = [(n, bool(w), g) for n, w, g in checks]
    return checks


def main():
    bad, checks = 0, planted_checks()
    for name, want, got in checks:
        ok = want == got
        bad += not ok
        print(f"{'OK' if ok else 'FAIL'} {name}: refused={got} expected={want}")
    print(f"g9_arms self-check: {len(checks) - bad}/{len(checks)}")
    return 1 if bad else 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
