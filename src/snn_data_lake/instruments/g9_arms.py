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

A pose with `attempt_first=True` (every non-fixture seed, else `G9_GROWS_FIRST`) attempts once before any
growth step; a problem solved at that attempt with a unit added refuses `G9_GREW_UNASKED`. It also has
`fixed_schedule=True` (else `G9_STOPS_ON_CHECK`): a passed check ends nothing, and an arm that ran less than
its whole schedule refuses `G9_SCHEDULE_SHORT`, one that holds fewer units than its budgets allow
`G9_UNITS_SHORT`. Its growth is the one S1 signed: feed law `join_law_ordinal.v3` (`G9_FEED_LAW`; none in
the N0 arms) and source `column.v1` alone (`G9_GROWTH_FIX`). Its one return row per unit comes from a label
no problem teaches (`G9_RETURN_ROWS`).

Built arms (each refuses by name when its switch did not take):
  * A0   the engine as built. It is neither A0c nor A0a: no transport-form switch exists on the posed
         path, and it is not the registered reference until section 6 item 14a is ruled.
  * N0   no growth effect (reviewer D 2026-12-23): A0's pose with every feed column zero, so its units
         are born and budgeted as A0's are but cannot reach the reader. Red: a fed pose refuses
         `G9_N0_FED`, and an unsolved N0 that stops short of its teaching budget `G9_N0_SHORT`; its
         fresh reads must be the same with its units silenced (`g9_recut_run.n0_void`). Every
         other arm on a non-fixture seed refuses that pose, `G9_FEED_ZERO`. Its reader never restarts.
  * N0R  N0 with the engine's reader restart (reviewer B 2026-12-23): it differs from A0 in its units'
         reach alone. A0 must beat both. Reds: `G9_RESTART` when an arm's pose has the wrong one.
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

The other controls live in their own modules (`CONTROL_MODULES`), each as one `Control`: A0's pose is
checked first, then the control changes only what it declares, runs, and shows that its switch took.
Every other arm the plan names refuses `G9_ARM_UNBUILT` with what it lacks (`UNBUILT`).
"""

import contextlib
import copy
import dataclasses
import importlib
import os
import time
from collections.abc import Callable

from snn_data_lake.engine.brain import _force
from snn_data_lake.instruments.growth_campaign import RED_SEEDS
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
    "O3-sham": "the two workspaces' shams: neither workspace is on the posed path",
    # built 2026-12-28, removed by reviewers A's and B's ruling of 2027-01-02 (prereg R1.24; code: f9fccb6de)
    **dict.fromkeys(
        ("A8-imp", "A8-rand"),
        "wiring between grown units is not tested: no link reaches S1's units in time, and no placement "
        "rule puts a unit where its inputs say",
    ),
}


#: {arm id: the module whose `CONTROLS[arm id]` is its `Control`}
CONTROL_MODULES = {
    arm_id: f"snn_data_lake.instruments.{module}"
    for module, arm_ids in {
        "g9_path_arms": ("A0a", "A0c", "A1", "A3a", "A3a-rand", "A3c", "A4", "A4-shuf"),
        "g9_feed_controls": ("A2", "A6", "A9", "A0-shuf"),
        "g9_wiring_freeze": ("A11", "A11-planted"),
        "g9_shams": [
            f"{a}-{k}" for a in ("A1", "A2", "A3a", "A3c", "A4") for k in ("sham", "planted")
        ],
    }.items()
    for arm_id in arm_ids
}


class G9ArmRefused(ValueError):
    """A G9 arm refused by name (the message starts with the name)."""


def _nothing(*_):
    return contextlib.nullcontext()


@dataclasses.dataclass(frozen=True)
class Control:
    """An arm that is A0 with one thing changed. `check(brain, pid, kw)` runs after the teaching: it
    refuses by name when the switch did not take, else returns what it measured (the row's `control`).
    `read` also wraps the fresh process's reads: a switch the journal does not carry is set there."""

    check: Callable
    pose: Callable = lambda brain, problem, kw: kw
    changes: frozenset = frozenset()  # the pose keywords `pose` may change
    teach: Callable = _nothing  # (brain, pid) -> context around the pose and every run
    sleep: Callable = _nothing  # (brain) -> context around the sleep
    read: Callable = _nothing  # (brain) -> context around every fresh-process read
    #: a whole-engine freeze (A11) teaches and grows nothing by design: the short-schedule and
    #: short-units refusals are off, and its own `check` must show the lessons were heard
    frozen: bool = False


def control_of(module, arm_id):
    """The `Control` named `arm_id` in `module`."""
    return importlib.import_module(module).CONTROLS[arm_id]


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


def _check_return_rows(projections, problem):
    """One return row per unit, from the one label no problem teaches: the return path is off. A problem
    whose second answer needs the first one (`BACK_PROBLEMS`) has exactly its own signed rows instead."""
    from snn_data_lake.instruments.g9_screen import back_row
    from snn_data_lake.instruments.growth_confirm import RETURN_LABEL

    if problem.kind == "back":
        for ordinal, entry in projections.items():
            if entry["return"] != [back_row(int(ordinal))]:
                raise G9ArmRefused(f"G9_RETURN_ROWS: unit {ordinal}: {problem.id}'s own row")
        return
    for ordinal, entry in projections.items():
        if [r["source"] for r in entry["return"]] != [RETURN_LABEL]:
            raise G9ArmRefused(f"G9_RETURN_ROWS: unit {ordinal}: one return row, {RETURN_LABEL}")


class G9Arm:
    """One built arm: `teach(brain, pid)` and `sleep(brain)` for `run_row`, with a record per call."""

    def __init__(self, arm_id, *, pose, sleep_ticks, after_attempt=None):
        if arm_id in UNBUILT:
            raise G9ArmRefused(f"G9_ARM_UNBUILT: {arm_id}: {UNBUILT[arm_id]}")
        module = CONTROL_MODULES.get(arm_id)
        self.control = None if module is None else control_of(module, arm_id)
        if self.control is None and arm_id not in BUILT:
            raise G9ArmRefused(f"G9_ARM_UNKNOWN: {arm_id!r}")
        if type(sleep_ticks) is not int or sleep_ticks <= 0:
            raise G9ArmRefused(f"G9_SLEEP_TICKS: a positive int, got {sleep_ticks!r}")
        self.id, self.pose, self.sleep_ticks = arm_id, pose, sleep_ticks
        self.taught, self.slept, self._brain = [], [], None
        self.after_attempt = (
            after_attempt  # called with (brain, pid) after each attempt; reads only
        )

    def _rows_for(self, brain):
        if brain is not self._brain:  # a new run_row: the records are this row's alone
            self.taught, self.slept, self._brain = [], [], brain

    def _pose(self, brain, problem):
        kw = dict(self.pose(brain, problem, "A0" if self.control else self.id))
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
        # values draft r4: with zero feed columns no grown unit reaches the reader, so growth cannot
        # change an answer. N0 is that pose by design; fixture seeds may still pose the zero table
        counted = kw["factory"]["seed"] not in RED_SEEDS
        if self.id in NO_GROWTH_EFFECT:
            if kw.get("feed_law") is not None or any(
                any(e["feed"]) for e in kw["projections"].values()
            ):
                raise G9ArmRefused(f"G9_N0_FED: {self.id}'s feed columns are all zero, no feed_law")
        elif kw.get("feed_law") is None and counted:
            raise G9ArmRefused("G9_FEED_ZERO: a non-fixture pose carries a feed_law block")
        if kw.get("attempt_first") is not True and counted:
            raise G9ArmRefused("G9_GROWS_FIRST: a non-fixture pose attempts once before any growth")
        if kw.get("fixed_schedule") is not True and counted:
            raise G9ArmRefused("G9_STOPS_ON_CHECK: a non-fixture pose runs its whole schedule")
        restarts = "restart" in (kw.get("growth_fix") or {})
        if restarts and self.id in ("N0", "A5"):
            raise G9ArmRefused(f"G9_RESTART: {self.id}'s reader never restarts")
        if not restarts and (self.id == "N0R" or counted and self.id not in ("N0", "A5")):
            raise G9ArmRefused(f"G9_RESTART: {self.id}'s reader restarts at each admission")
        if counted:
            law = kw.get("feed_law")
            if law is not None and law.get("name") != FEED_LAW:
                raise G9ArmRefused(f"G9_FEED_LAW: S1 signs {FEED_LAW}, not {law.get('name')!r}")
            fix = {k: v for k, v in (kw.get("growth_fix") or {}).items() if k != "restart"}
            if fix != {"source": SOURCE}:
                raise G9ArmRefused(f"G9_GROWTH_FIX: S1 signs source {SOURCE} alone, not {fix}")
            _check_return_rows(kw["projections"], problem)
        return kw if self.control is None else self._controlled(brain, problem, kw)

    def _controlled(self, brain, problem, base):
        """A0's checked pose with the control's own change, and no other."""
        kw = self.control.pose(brain, problem, copy.deepcopy(base))  # an edit in place shows too
        moved = {k for k in {*base, *kw} if k not in base or k not in kw or kw[k] != base[k]}
        if moved - self.control.changes:
            undeclared = sorted(moved - self.control.changes)
            raise G9ArmRefused(f"G9_CONTROL_CHANGED: {self.id} also changed {undeclared}")
        return kw

    def check_batches(self, brain, order):
        """Before the first teach on a seed of G9's block: the batches this brain could need, over all
        its problems and each one's own budget, stay under the 64 numbers its seed holds."""
        from snn_data_lake.growth.grower import taught_values, unit_batch
        from snn_data_lake.growth.growth_loop import G9_BLOCK, G9_SPACING
        from snn_data_lake.readout.taught_problems import PROBLEMS

        ledger, values = brain.grower.ledger, taught_values()
        most = ledger.next_batch_id()
        for pid in order:
            with self.control.teach(brain, pid) if self.control else contextlib.nullcontext():
                kw = self._pose(brain, PROBLEMS[pid])
            if kw.get("allowed_block") != G9_BLOCK:
                return
            codes = PROBLEMS[pid].n_teach_codes(kw["factory"]["seed"])
            budget = ledger.budget_for(pid, codes, values)
            most += values.k_max * int(budget // unit_batch(kw["unit_arm"], kw["k"]))
        if most >= G9_SPACING:
            raise G9ArmRefused(f"G9_BLOCK_BATCHES: {most} batches possible, under {G9_SPACING} fit")

    def teach(self, brain, pid):
        """Teach one problem, under the control's switch when the arm has one."""
        if self.control is None:
            self._teach(brain, pid)
            return
        with self.control.teach(brain, pid):
            kw = self._teach(brain, pid)
        self.taught[-1]["control"] = self.control.check(brain, pid, kw)

    def _teach(self, brain, pid):
        from snn_data_lake.readout.taught_problems import resolve

        self._rows_for(brain)
        grower, problem = brain.grower, resolve(pid)
        kw = self._pose(brain, problem)
        if type(kw.get("epochs")) is not int or kw["epochs"] <= 0:
            raise G9ArmRefused("G9_EPOCHS_UNREGISTERED: the pose names its epochs per attempt")
        cpu0, wall0 = time.process_time(), time.perf_counter()  # C-COST: pose + every run
        loop = grower.pose_taught(brain, problem, **kw)
        if self.after_attempt is not None:
            if loop.after_attempt is not None:  # the grower's own commit on a held pose
                raise G9ArmRefused(
                    "G9_ATTEMPT_READ_HELD: attempts are read on a pose without held="
                )
            loop.after_attempt = lambda *_: self.after_attempt(brain, pid) or True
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
        teaches = brain._g9_actors[pid].teaches
        if kw.get("fixed_schedule") and not (self.control and self.control.frozen):
            full, values = sum(map(len, kw["teach_schedule"])), grower.ledger.values
            if teaches != full:
                raise G9ArmRefused(f"G9_SCHEDULE_SHORT: {pid}: {teaches} teaches of {full}")
            batch = grower.posed[pid]["batch"]
            units = values.k_max * int(rec.budget // batch) * batch
            if rec.spend_units != units:
                raise G9ArmRefused(f"G9_UNITS_SHORT: {pid}: {rec.spend_units} units of {units}")
        if kw.get("attempt_first"):
            solved = rec.state == "SOLVED"
            if self.id != "A5" and solved and rec.attempts == 1 and rec.spend_units:
                raise G9ArmRefused(f"G9_GREW_UNASKED: {pid}: solved at the first attempt, yet grew")
            if (
                self.id in NO_GROWTH_EFFECT
                and not solved
                and teaches < sum(map(len, kw["teach_schedule"]))
            ):
                raise G9ArmRefused(f"G9_N0_SHORT: {pid}: {teaches} teaches, less than its budget")
        self.taught.append(
            {
                "problem": pid,
                "state": rec.state,
                "spend_units": rec.spend_units,
                "attempts": rec.attempts,
                "teaches": teaches,
                "passed": [  # the solved check's result at each attempt
                    r.get("passed", r["solved"])
                    for r in grower.ledger.rows()
                    if r.get("problem_id") == pid and r.get("op") == "attempt"
                ],
                "epochs": kw["epochs"],
                "budgets": budgets,
                "held": "held" in kw,
                "cost": cost,
                "unit_ids": _kept(grower.ledger, pid),
                **({"presize": kw["presize"]} if "presize" in kw else {}),
                **grower.posed[pid],
            }
        )
        return kw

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
        around = self._gate(brain) if self.control is None else self.control.sleep(brain)
        with around:
            modes = _force(brain, WAKE, 1) if was else []
            modes += _force(brain, SLEEP, self.sleep_ticks) + _force(brain, WAKE, 1)
        row = {"entered": _entries(was, modes), "asleep_ticks": modes.count("asleep")}
        faults = {k: v - faults0.get(k, 0) for k, v in brain._sleep_faults.items()}
        faults = {k: v for k, v in faults.items() if v}
        self.slept.append({**row, "faults": faults})
        if faults:
            raise G9ArmRefused(f"G9_SLEEP_FAULTED: {self.id} {faults}")
        if _posed_marks(brain) != posed0:  # joins off: checked, not assumed
            raise G9ArmRefused(f"G9_SLEEP_MOVED_POSED: {self.id} a sleep moved a posed learner")
        if self.id == "A10" and row["asleep_ticks"]:
            raise G9ArmRefused(f"G9_A10_SLEPT: {row}")
        if self.id != "A10" and not row["entered"]:
            raise G9ArmRefused(f"G9_SLEEP_DID_NOT_RUN: {self.id} {row}")


FEED_LAW, SOURCE = "join_law_ordinal.v3", "column.v1"  # sign-off text r9, S1
#: the arms whose units cannot reach the reader
NO_GROWTH_EFFECT = ("N0", "N0R")
BUILT = ("A0", "N0", "N0R", "A5", "A7", "A10", "A10T")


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
