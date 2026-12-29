r"""G10: the driver for a full engine generation on a carried lake (DRAFT, UNCERTIFIED, NOT TO MERGE).

`generation_twin.run_stream` runs sittings over injected hooks. This module supplies those hooks for a REAL
brain whose home is persisted between generations:

  boot      make_brain(seed, persist=True) in the generation's home, then `wake_ticks` wake ticks
  sitting   the injected `bind` builds the arm; `runner` teaches it under a tick budget B
  between   `sleep_ticks` sleep ticks, close, a fresh-process re-read of the home, an in-process reboot
            (CARRIED) or a fresh home (AMNESIC)

THE DRIVER OWNS THE STEPPING (G10 text, PR 28 24f9461: budget B in ticks, fixed and external, counted by the
driver including sleep replay steps; a problem not solved inside B is unsolved). Every brain tick goes through
`step`, which charges a `TickBudget` BEFORE it calls `brain.tick()`; the count is the driver's own count of its
calls, never a number the brain reports, so a brain that under-reports its ticks is still stopped at B.
Every sleep replay step (the episode consolidator's `replay(steps)`, the value buffer's `replay(batch)`; the
METERED_SITES, listed in every receipt) is charged before it runs; a replay the budget cannot pay is not run and
the refusal is recorded. A meter that cannot charge (a moved signature, a replay outside a metered step, as in
close()) is recorded and the driver refuses after that tick or at close. Generation wake and sleep run under a
second fixed allowance G per generation, the same for every arm. G must cover the fixed wake and sleep ticks, which
are set aside first (they always run, so the sleep that saves is never starved); only replay draws on the rest, and
replay it cannot pay for is not run and is recorded. The rule for setting G belongs to the test plan.
A tick is ONE call: other sleep work inside it (grower judging and refit, attractor replay, nightly skills) costs
one tick however much it does, and is what the CPU and admitted-units records guard. Owed once settings are bound:
the replay setting's binding site is a metered call. `teach_ticks` and "one replay step = one tick" are authored
exchange rates (prices, not measurements) that the pre-registration must pin. Teaching is not a
brain tick today: each taught episode is charged `teach_ticks`, a value the G10 pre-registration owes (design
rule 1); nothing here picks it. A sitting stopped at B is censored (unsolved). Each sitting also records the
process CPU seconds (`time.process_time`, the whole process: this driver runs in the brain's process) and the
units admitted; the CPU reading excludes child processes (the fresh-process read). These sittings run in the
arm's own home; the exam through the sealed scorer on a discarded copy is the other driver's job (owed, with the
red that the arm is unchanged after a sitting). The fresh-process read boots on a discarded copy of the home, so
it cannot write to the carried home. Interleaving the two arms of a seed on one machine is the campaign scheduler's job (one
process per arm, alternating), not this driver's.

WHAT CARRIES. The learner's weights and caches carry through the brain's own R2 journal (every `learn_turn`
on the brain's learner is journaled) and are re-read in a fresh process at every `between`. The grown
segment does NOT carry through G3's arm adapter: the brain refuses a learner event while `_g9_context` names a
problem no posed actor owns (measured 2026-12-05: PosedRefused "live context lacks its real owner actor"), so
`bind` has no default and must be injected. Unit keys go through `unit_key`, a stand-in until R-KEY-UNIQUE.

NOT ON PATH (recorded in every receipt, never faked): see NOT_ON_PATH.

WHAT GROWS. It depends on `bind`. A bare arm teaches the learner alone: no unit is grown, the units-admitted
record reads zero and B is only a presentation cap (teach_ticks x presentations). `TaughtPose` grows under the
grower's posed loop. `SharedPose` grows several five-word `gs.` problems in one brain (`shared_home.teach`), one
after another, and `grow_stream` carries the brain with everything it grew from generation to generation.
`keep` forks one mini-generation per copy (wake, sittings, sleep under the same G
and B), equally for before and after; that compute is
counted and owed equally to every selecting arm, shams included; each KEEP problem then sits on its own fresh
copy of the forked state. Training and selection CPU and ticks are kept apart (`totals`). `exam_copy` hashes the whole home twice per copy,
which grows with the lake (a pilot price line). The scorer is given the ROOT (`scorer_homes`), not one home.

Scaffolding under P0's guard: no campaign calls it and it claims no capability. Throwaway homes only.
"""

import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from snn_data_lake.growth.growth_loop import (
    FLAT_FIRST_LABEL,
    FLAT_FIRST_RULE,
    BudgetValues,
    Ledger,
    LedgerError,
)
from snn_data_lake.instruments.generation_twin import MODES
from snn_data_lake.readout import taught_problems as tp

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "CarriedLakeEngine": (
        "NOT_A_RULE",
        "steps the brain, counts ticks and restarts it between generations; teaching runs in the injected arm",
    ),
}

#: Engine stages a generation would use that are not built (or not landed) on this base.
GRADIENT_CLAIM = {
    "CarriedLakeEngine.make_learner": (
        "NOT_A_RULE",
        "boots the brain on the arm's throwaway home (run_stream's make_learner hook); learns nothing itself",
    ),
    "learner_digest": (
        "NOT_A_RULE",
        "a sha256 of the learner's R2 snapshot (key-sorted JSON); reads state, changes no weight",
    ),
}

NOT_ON_PATH = {
    "grown_segment_carry": "G3 ArmLearner refused on the brain's learner; give a TaughtPose or a SharedPose",
    "reservoir_feed": "no grown unit drives Brain.reservoir (posed units feed the posed 256 pool)",
    "time_cell_restore": "B8 (PR 32): restart restores time cells by default, not landed",
    "grown_pool_restore": "PR 34: restore of a grown reservoir pool, not landed",
    "t117a_join": "join_fed_unit live caller blocked (PR 31)",
    "transport": "G9 transport stage unbuilt",
    "readout_return_path": "G9 readout return path unbuilt",
    "unit_key": "R-KEY-UNIQUE built on PR 18 (9416996a), not under this stack yet",
}

WAKE, SLEEP = 0.25, 0.75  # clock phases (engine.brain._force's convention)

#: The metered replay sites and the real signatures their size readers assume (parameter names after self).
#: A boot refuses if a site is missing or a signature moved (reviewers A+B on PR 40: a meter must not fail
#: silently inside the brain's exception-swallowing sleep tick).
METERED_SITES = {
    "episode_consolidator.replay": ("_episode_consolidator", ("steps",), lambda steps=100: steps),
    "buffer.replay": (
        "buffer",
        ("q", "lr", "batch", "mod"),
        lambda q, lr, batch=16, mod=1.0: batch,
    ),
}


def site_signature(obj):
    """The parameter names of a bound replay method (self excluded)."""
    import inspect

    return tuple(inspect.signature(obj.replay).parameters)


class BudgetSpent(RuntimeError):
    """The next charge would pass B: nothing was stepped or taught."""


class EngineRefused(RuntimeError):
    """The driver refuses to go on (a refused boot, a missing hook, a fresh-process mismatch)."""


class StreamEnded(EngineRefused):
    """This brain's stream is over (`grow_stream`): it forgot, a fresh process read it otherwise, it was
    lost or it is void. Never run on."""


class TickBudget:
    """A fixed external budget in ticks. `charge` refuses BEFORE the spend that would pass the limit."""

    def __init__(self, limit):
        if type(limit) is not int or limit <= 0:
            raise ValueError(f"B must be a positive int tick count, got {limit!r}")
        self.limit, self.spent, self.by_kind, self.exhausted = limit, 0, {}, None

    @property
    def left(self):
        return self.limit - self.spent

    def charge(self, n, kind):
        if type(n) is not int or n < 0:
            raise ValueError(f"a charge is a non-negative int, got {n!r}")
        if self.spent + n > self.limit:
            self.exhausted = f"{kind}: {n} ticks with {self.left} of {self.limit} left"
            raise BudgetSpent(self.exhausted)
        self.spent += n
        self.by_kind[kind] = self.by_kind.get(kind, 0) + n


def unit_key(seed, problem_id, ordinal):
    """A grown candidate's stream key under R-KEY-UNIQUE (PR 18 9416996a): "g9:candidate:<seed>:<problem_id>:
    <ordinal>", ordinal = the candidate's index among this problem's own candidates, continuing across passes
    and restarts. The unit_id itself is a lake-unique int minted at draw time (max of the source's counter and
    Ledger.next_unit_id(), from the lake's immortal birth rows), so on a carried home ids continue across
    generations; a fresh (AMNESIC) home starts again. Limits carried from PR 18: paired arms draw the same
    candidates only when the problem's prior births match between their lakes; the journaled draw counter for
    refused batches is owed. This only formats until PR 18 is under this stack."""
    if type(ordinal) is not int or ordinal < 0:
        raise ValueError(f"an ordinal is a non-negative int, got {ordinal!r}")
    if type(problem_id) is not str or not problem_id or ":" in problem_id:
        raise ValueError(f"a problem id is a non-empty str without ':', got {problem_id!r}")
    return f"g9:candidate:{int(seed)}:{problem_id}:{ordinal}"


def _plain(x):
    tolist = getattr(x, "tolist", None)  # numpy arrays and scalars, torch tensors: every element
    if callable(tolist):
        return tolist()
    if isinstance(x, (set, frozenset)):
        return sorted(x, key=repr)
    raise TypeError(f"learner_digest cannot canonicalize {type(x).__name__}")


def _digest(obj):
    text = json.dumps(obj, sort_keys=True, default=_plain, allow_nan=True)
    return hashlib.sha256(text.encode()).hexdigest()


def posed_digest(brain):
    """sha256 of every posed actor's saved state (the posed door's grown segments), {} included."""
    return _digest({pid: a.state_dict() for pid, a in sorted(brain._g9_actors.items())})


def learner_digest(ixn):
    """sha256 of the learner's whole learned/RNG state and lake-derived caches (its R2 snapshot), as
    key-sorted JSON: a restored snapshot rebuilds its dicts in another key order (measured), so a pickle
    digest differs on equal state."""
    return _digest(ixn._snapshot())


#: the run's saved harness sha (C+D, rule D's first production caller): written once under the
#: run's root at generation 0, before the first boot, and read back at every boot of the run
HARNESS_FILE = "run-harness.json"


def crossing_facts(brain):
    """What `growth_campaign.void_on_crossing` reads off a restored brain, as plain JSON: refused posed
    actors and each kept actor's crossing count, changed files and probe. The fresh-process child sends
    these to the parent, which applies the guard (the decision is made in the process that reads)."""
    return {
        "refused": {pid: str(e["reason"]) for pid, e in sorted(brain._g9_refused.items())},
        "actors": {
            pid: {
                "code_crossings": a.reader.code_crossings,
                "code_changed": list(a.reader.code_changed or ()),
                "probe": a.reader.probe,
            }
            for pid, a in sorted(brain._g9_actors.items())
        },
    }


def void_on_crossing_facts(facts, saved_harness):
    """`growth_campaign.void_on_crossing` over `crossing_facts` from another process (same checks)."""
    from types import SimpleNamespace

    from snn_data_lake.instruments.growth_campaign import void_on_crossing

    owner = SimpleNamespace(
        _g9_refused={pid: {"reason": r} for pid, r in facts["refused"].items()},
        _g9_actors={
            pid: SimpleNamespace(reader=SimpleNamespace(**r)) for pid, r in facts["actors"].items()
        },
    )
    void_on_crossing(owner, saved_harness)


def saved_harness(root):
    """The harness sha saved under the run's `root`; refused if the run never recorded one."""
    path = Path(root) / HARNESS_FILE
    if not path.is_file():
        raise EngineRefused(f"no saved harness sha under {root}: the run did not record one")
    return json.loads(path.read_text("utf-8"))["harness_sha"]


_CHILD = """
import json, os
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.instruments.engine_generation import crossing_facts, home_port, learner_digest, posed_digest
b = make_brain(seed={seed}, persist=True, multi_problem_port=home_port(os.environ["NORD_HOME"]))
try:
    print("ENGINE CROSSING " + json.dumps(crossing_facts(b)), flush=True)
    print("ENGINE CHILD " + json.dumps({{"fault": b._r2_fault, "learner": learner_digest(b.brain._ixn), "posed": posed_digest(b)}}), flush=True)
finally:
    b.close()
"""


#: G10 N39 B3: the scratch home's port marker ("1" on / "0" off; absent = off, a legacy home) and the
#: discarded exam copy's marker. CarriedLakeEngine is their only writer (static red).
PORT_MARKER, EXAM_COPY_MARKER = ".multi_problem_port", ".exam_copy"


def home_port(home):
    """The multi-problem port setting of scratch `home`, read off its marker (A+B P3 amendment 2026-12-15:
    the only value any src boot passes as `multi_problem_port`). The live home is refused; a home bound
    against its marker is refused at replay (MULTI_PROBLEM_PORT_MISMATCH)."""
    from snn_data_lake.substrate.home import assert_not_live_home

    path = Path(assert_not_live_home(str(home))) / PORT_MARKER
    if not path.exists():
        return False
    value = path.read_text("utf-8")
    if value not in ("0", "1"):
        raise EngineRefused(f"the home's multi_problem_port marker holds {value!r}, not 0 or 1")
    return value == "1"


def _require_exam_copy(home):
    """G10 N39 B3 (design r2 D5'): a served sitting runs only on a discarded exam copy."""
    if not (Path(home) / EXAM_COPY_MARKER).is_file():
        raise EngineRefused(
            "SERVED: a served sitting runs only on an exam copy (no .exam_copy marker)"
        )


def fresh_process_read(home, seed, timeout=900):
    """Boot the brain over `home` in a NEW interpreter and return its R2 fault and learner digest."""
    env = dict(os.environ, NORD_HOME=str(home), NORD_PERSIST="1")
    out = subprocess.run(
        [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", _CHILD.format(seed=int(seed))],
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=timeout,
    )
    lines = out.stdout.splitlines()
    facts = [i for i, ln in enumerate(lines) if ln.startswith(b"ENGINE CROSSING ")]
    rows = [i for i, ln in enumerate(lines) if ln.startswith(b"ENGINE CHILD ")]
    if len(facts) != 1 or (rows and rows[0] < facts[0]):  # C+D (c): facts before any number
        raise EngineRefused(
            f"fresh-process read gave no crossing facts before its numbers: rc {out.returncode}"
        )
    if out.returncode != 0 or len(rows) != 1:
        raise EngineRefused(
            f"fresh-process read failed: rc {out.returncode}: {out.stderr[-400:]!r}"
        )
    child = json.loads(lines[rows[0]][len(b"ENGINE CHILD ") :])
    child["crossing"] = json.loads(lines[facts[0]][len(b"ENGINE CROSSING ") :])
    return child


def apply_settings(brain, settings, dotted):
    """The hook that applies the folded settings at each boot (in the driver and in the examinee):
    `dotted` = "module:function", called as function(brain, settings). None/None applies nothing."""
    if dotted is None:
        return
    import importlib

    mod, _, fn = dotted.partition(":")
    getattr(importlib.import_module(mod), fn)(brain, settings)


def home_digest(path, *, exam_copy=False):
    """sha256 over every file's relative path and bytes under `path` (the arm's home). exam_copy=True
    (G10 N39 B3): `path` is an exam copy, which must hold the `.exam_copy` marker; the marker alone is
    left out, so the copy's digest equals its arm's."""
    skip = None
    if exam_copy:
        skip = Path(path) / EXAM_COPY_MARKER
        if not skip.is_file():
            raise EngineRefused("home_digest(exam_copy=True): no .exam_copy marker")
    h = hashlib.sha256()
    for f in sorted(p for p in Path(path).rglob("*") if p.is_file() and p != skip):
        h.update(str(f.relative_to(path)).encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def refuse_selfmod():
    """Checked BEFORE make_brain (driver and examinee): NORD_SELFMOD=1 runs self-build in a child."""
    if os.environ.get("NORD_SELFMOD") == "1":
        raise EngineRefused(
            "NORD_SELFMOD=1 runs self-build in a child process: refused for a G10 sitting"
        )


def in_process_growth():
    """The positive half of the child-process guard: refuse the self-build switch, and make the growth
    backend's reference child (brian2_backend) refuse inside this process. Not every child path is
    covered: Grower._code_commit runs git when legacy rows are written, and a child that starts and exits
    mid-sitting elsewhere is NOT seen by the end-of-sitting child count; the driver's outside reading is
    the backstop for what it can see."""
    refuse_selfmod()
    from snn_data_lake.growth import brian2_backend

    def refused(*_a, **_k):
        raise EngineRefused("the growth backend asked for a child process (brian2 reference child)")

    previous = brian2_backend._reference_result
    if getattr(previous, "__name__", "") != "refused":
        brian2_backend._reference_result = refused
    return previous


def restore_growth_backend(previous):
    from snn_data_lake.growth import brian2_backend

    if previous is not None:
        brian2_backend._reference_result = previous


def children():
    """Live child processes of this process (psutil)."""
    import psutil

    return len(psutil.Process().children(recursive=True))


#: the examinee's last stderr line: RECEIPT_PREFIX + JSON {"acked", "ticks", "cpu_s"}
RECEIPT_PREFIX = "EXAMINEE-RECEIPT "
#: an examinee that VOIDs on a crossing prints VOID_PREFIX + reason on stderr and exits EXIT_VOID
VOID_PREFIX, EXIT_VOID = "EXAMINEE-VOID ", 3


class CrossingVoid(EngineRefused):
    """Rule D in another process: the examinee's boot found a crossing (never a crash, never a pass)."""


def examinee_result(returncode, stderr):
    """What `sit` must do with the examinee process's exit status and stderr (text): the receipt
    {"acked", "ticks", "cpu_s"} on exit 0; CrossingVoid on EXIT_VOID with its marker; any other
    exit, or exit 0 without a receipt, is refused as a crash (never counted as a sitting)."""
    lines = stderr.splitlines()
    voids = [ln[len(VOID_PREFIX) :] for ln in lines if ln.startswith(VOID_PREFIX)]
    if returncode == EXIT_VOID and voids:
        raise CrossingVoid(voids[-1])
    receipts = [ln[len(RECEIPT_PREFIX) :] for ln in lines if ln.startswith(RECEIPT_PREFIX)]
    if returncode != 0 or voids or not receipts:
        raise EngineRefused(f"examinee crashed: rc {returncode}: {stderr[-400:]!r}")
    return json.loads(receipts[-1])


def examinee_session(
    home, seed, B, teach_ticks, settings, dotted, inp, out, take, harness, served=None
):
    """The examinee: boot the brain on `home` (a COPY), apply the settings, refuse any child process, then
    `take(inp, out, route, teach, stop=(BudgetSpent,))` (sealed_exam.take) with a teach that charges
    `teach_ticks` to a fresh budget B before it teaches, so B stops the sitting and the scorer closes it
    censored. Returns {"acked", "ticks", "cpu_s"} (the examinee's own process CPU, for keep's totals).
    On a served sitting cpu_s includes the G10 E5.10 routing re-reads (1 + |path| + up to 2 per scored
    read), which run inside the examinee: instrument overhead, not the learner's own cost.
    `harness` is the run's saved harness sha: a crossing VOIDs the sitting before any exam is read.
    G3 (m): with `served` = {"problem_id", "job", "pose", "admission_seed"} the sitting is served
    (`_served_sitting`): the POSED actor answers and is taught, growth runs on this copy, and the
    receipt adds the (m) fields."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments.growth_campaign import void_on_crossing
    from snn_data_lake.substrate.home import assert_not_live_home

    os.environ["NORD_HOME"] = assert_not_live_home(str(home))
    if served is not None:
        _require_exam_copy(home)
    cpu0 = time.process_time()
    previous = None
    refuse_selfmod()
    brain = make_brain(seed=int(seed), persist=True, multi_problem_port=home_port(home))
    try:
        if brain._r2_fault is not None:
            raise EngineRefused(f"examinee boot refused R2: {brain._r2_fault}")
        if served is not None and brain._g9_refused:  # design r2 D7': e.g. a port mismatch by actor
            raise EngineRefused(f"a posed actor was refused at boot: {sorted(brain._g9_refused)}")
        try:
            void_on_crossing(brain, harness)
        except PermissionError as exc:
            raise CrossingVoid(str(exc)) from exc
        apply_settings(brain, settings, dotted)
        previous = in_process_growth()
        if children():
            raise EngineRefused("the examinee holds a child process at boot")
        if served is not None:
            got = _served_sitting(
                brain, int(seed), TickBudget(B), teach_ticks, served, inp, out, take
            )
            if children():
                raise EngineRefused("the examinee holds a child process at the end")
            return {**got, "cpu_s": round(time.process_time() - cpu0, 3)}
        reader, budget = tp.Reader(brain.brain._ixn), TickBudget(B)

        def teach(turns):
            if turns[-1].label is None:
                return None
            budget.charge(teach_ticks, "teach")
            return reader.teach(turns, turns[-1].label)

        acked = take(inp, out, reader.route, teach, stop=(BudgetSpent,))
        if children():
            raise EngineRefused("the examinee holds a child process at the end")
        return {
            "acked": acked,
            "ticks": budget.spent,
            "cpu_s": round(time.process_time() - cpu0, 3),
        }
    finally:
        restore_growth_backend(previous)
        brain.close()


WITNESS = "examinee_reader_lr"  # G10 N38.4: the posed reader's bound rate on the examinee's receipt


def reader_witness(actor):
    """The examinee's receipt field for the posed `actor` it answers through (G3 (m)): the rate its reader
    was given at bind, as stamped (None when no rate was bound). The served examinee is (m)'s build."""
    from snn_data_lake.readout.posed_problem import bound_reader_lr

    return {WITNESS: bound_reader_lr(actor)}


class _Abandoned(Exception):
    """The main thread posted ABANDON: the worker lets `take` end (never caught by take's `stop`)."""


class ServedFeed:
    """G3 (m) r2 point 3, r3 R7-R9: `take` runs on a DAEMON worker thread that never touches the brain.
    Worker -> main: ("teach", turns) after the worker charged a labelled final turn to B, ("read", turns),
    ("spent",) when B refused a charge (take then tells the scorer), and always one terminal
    ("closed", end) in a `finally`. Main -> worker: an answer, or ABANDON. Every charge is the worker's."""

    def __init__(self, take, inp, out, budget, teach_ticks):
        import queue
        import threading

        self._take, self._inp, self._out = take, inp, out
        self._budget, self._teach_ticks = budget, teach_ticks
        self._up, self._down = queue.Queue(), queue.Queue()
        self.acked = self.error = self.end = None
        self.worker = threading.Thread(target=self._work, name="served-scorer", daemon=True)

    def start(self):
        self.worker.start()

    def join(self, timeout=None):
        self.worker.join(timeout)

    def pull(self):
        return self._up.get()

    def reply(self, answer):
        self._down.put(("answer", answer))

    def abandon(self):
        self._down.put(("abandon", None))

    def _ask(self, kind, turns):
        self._up.put((kind, tuple(turns)))
        what, answer = self._down.get()
        if what == "abandon":
            raise _Abandoned()
        return answer

    def _work(self):
        def teach(turns):
            if turns[-1].label is not None:
                try:
                    self._budget.charge(self._teach_ticks, "teach")
                except BudgetSpent:
                    self._up.put(("spent",))
                    raise
            return self._ask("teach", turns)

        def route(turns):
            return self._ask("read", turns)

        try:
            self.acked = self._take(self._inp, self._out, route, teach, stop=(BudgetSpent,))
            self.end = "done"
        except _Abandoned:
            self.end = "abandoned"
        except BaseException as exc:
            self.error, self.end = exc, f"error: {exc!r}"
        finally:
            self._up.put(("closed", self.end))


class ServedSitting:
    """G3 (m) r4 R4': a served sitting's arm (per_epoch = the family's n_codes). It runs only inside
    `examinee_session`; the driver's runner refuses it."""

    def __init__(self, loop, problem_id, *, n_codes):
        self.loop, self.problem_id, self.per_epoch = loop, problem_id, n_codes


#: L9 (G3 (l) r2): what a served sitting's port control was; the sitting never claims another
SERVED_PORT_CONTROL = "C16g, stack OFF"


def served_job_digest(key, job):
    """G3 (m) r3 R5: the DRIVER's HMAC-SHA256 of the job (canonical JSON) under a random key that never
    leaves the driver. The examinee is given the digest only (argv) and echoes it on its receipt."""
    import hmac

    if type(key) is not bytes or len(key) < 32:
        raise ValueError("the job key is at least 32 random bytes")
    body = json.dumps(job, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hmac.new(key, body, hashlib.sha256).hexdigest()


def check_served_job(key, job, receipt):
    """The driver's check before a served row is counted: the receipt's `served_job` is this job's HMAC."""
    import hmac

    got = receipt.get("served_job")
    if type(got) is not str or not hmac.compare_digest(got, served_job_digest(key, job)):
        raise EngineRefused(f"served_job {got!r} is not the HMAC of the job this driver sent")


def served_receipt_fields(actor, ledger, *, job, state, units_admitted):
    """The (m) receipt fields: the job digest as given, the loop's state, the units admitted in THIS
    sitting on the discarded copy (N4: never summed with the carried home's), L9's port control, the
    (n) label on a marked ledger, and the N38 witness of the actor that answered (bound this sitting)."""
    fields = {
        "served_job": job,
        "state": state,
        "units_admitted": units_admitted,
        "port_control": SERVED_PORT_CONTROL,
    }
    if ledger.flat_first():
        fields["budget_rule"] = FLAT_FIRST_LABEL
    fields.update(reader_witness(actor))
    # G10 N40 rate lever: the return port's deposit rate (the population's founder rate, immutable)
    fields["port_rule_lr"] = float(actor.port.factory["rule"]["lr"]) if actor.port else None
    return fields


def scoped_units_field(actors, pid):
    """G3 O4 item 5: the served actor's population's scoped-unit count, plus the union (sorted) of
    every other actor's binding-declared served list."""
    declared = set()
    for p, a in actors.items():
        binding = a.factory.get("engine_binding")
        if p != pid and type(binding) is dict and "scope" in binding:
            declared |= set(binding["scope"]["served"])
    return {"count": len(actors[pid].population.scopes), "declared_served": sorted(declared)}


def silence_carried(brain, ids):
    """G10 13b (N43.3 item 4): the carried units `ids` stop firing for the rest of this process, by the
    grown segment's `active` flag (`silence_units`), and in each older actor's own rows, which an admission
    compares with the population. Only on a discarded exam copy (the caller's check)."""
    from snn_data_lake.growth.candidate_lifecycle import silence_units

    if type(ids) is not list or not ids or any(type(i) is not int for i in ids):
        raise EngineRefused(f"13b: a list of unit ids is silenced, got {ids!r}")
    population = brain._g9_population
    if population is None and len(brain._g9_actors) == 1:  # one problem: its own population
        (only,) = brain._g9_actors.values()
        population = only.population
    if population is None:
        raise EngineRefused("13b: this home carries no shared population to silence")
    population.units = silence_units(population.units, ids)
    for actor in brain._g9_actors.values():
        for row in actor.factory["units"]:
            if row["unit_id"] in ids:
                row["active"] = False


def _served_sitting(brain, seed, budget, teach_ticks, served, inp, out, take):
    """G3 (m): one served sitting on this copy. The scorer's turns come through `ServedFeed`; the pose
    values come from G10's `served["pose"]` ("module:function", called (brain, problem, seed,
    admission_seed): `seed` is the boot seed (the factory keeps it; the canonical adapter checks it),
    `admission_seed` is G10's N37.2 value, which G10's pose hands to `make_admission`); the loop
    runs with diagnosis OFF, then every remaining served turn is answered (drain). Any error ABANDONs:
    the worker lets `take` end and the process exits, so the scorer records the sitting abandoned."""
    import importlib

    from snn_data_lake.growth.growth_loop import SEED_BLOCK, ScorerSchedule
    from snn_data_lake.readout import problem_generator_pure as pg
    from snn_data_lake.readout.posed_problem import SERVED_N_CODES

    if set(served) - {"silenced"} != {"problem_id", "job", "pose", "admission_seed"}:
        raise EngineRefused(
            f"a served sitting names problem_id, job, pose and admission_seed, got {sorted(served)}"
        )
    # G10 N39 B1 / N37.2: the admission seed comes beside the boot seed, never in its place
    admission_seed = served["admission_seed"]
    if type(admission_seed) is not int or not SEED_BLOCK[0] <= admission_seed < SEED_BLOCK[1]:
        raise EngineRefused(
            f"SERVED: the admission seed must be an exact int in SEED_BLOCK {SEED_BLOCK}, "
            f"got {admission_seed!r}"
        )
    pid, job = served["problem_id"], served["job"]
    problem = tp.growth_problem(pid)
    mod, _, fn = served["pose"].partition(":")
    kw = dict(getattr(importlib.import_module(mod), fn)(brain, problem, seed, admission_seed))
    if {"teach_schedule", "diagnosis", "epochs", "served"} & set(kw):
        raise EngineRefused("the served pose names no schedule, diagnosis, epochs or served")
    ledger = brain.grower.ledger
    silenced = served.get("silenced")
    if silenced is not None:  # G10 13b: before the pose, so no read of this sitting hears them
        silence_carried(brain, silenced)
    feed = ServedFeed(take, inp, out, budget, teach_ticks)
    schedule = ScorerSchedule(job=job, n_codes=SERVED_N_CODES[pg.parse(pid)[0]], feed=feed)
    feed.start()
    try:
        loop = brain.grower.pose_taught(
            brain, problem, teach_schedule=schedule, diagnosis=False, epochs=1, **kw
        )
        sitting = ServedSitting(loop, pid, n_codes=schedule.n_codes)
        state = brain.grower.run(sitting.problem_id).state
        sitting.loop.learner.drain()
    except BaseException:
        feed.abandon()
        feed.join(timeout=5)
        raise
    feed.join(timeout=60)  # the scorer closed: take returns at once
    if feed.worker.is_alive():
        raise EngineRefused("the served scorer worker did not end after the scorer closed")
    if feed.error is not None:
        raise EngineRefused(f"the served scorer worker failed: {feed.error!r}") from feed.error
    units = sum(u["problem_id"] == pid for u in ledger.units())  # N9: all born this sitting
    if silenced is not None:
        actors = brain._g9_actors.values()
        still = {u.unit_id for a in actors for u in a.population.units if not u.active}
        if not set(silenced) <= still:
            raise EngineRefused(f"13b: silenced units woke: {sorted(set(silenced) - still)}")
    return {
        **({} if silenced is None else {"silenced": silenced}),
        "acked": feed.acked,
        "ticks": budget.spent,
        "growth_evals": ledger.ledger(pid).spend_evals,  # r2 point 5: reported, never charged here
        "admission_seed": admission_seed,  # N39 R5: as received (transport); its use is the pose's
        "multi_problem_port": brain._g9_port_mode,  # N39 B3: the driver checks N37.6's port pin
        # N39 B3 (design r2 D5'): the other actors this sitting's admissions were NOT judged against
        "judge_skipped": sorted(p for p in brain._g9_actors if p != pid)
        if brain._g9_port_mode
        else [],
        "scoped_units": scoped_units_field(brain._g9_actors, pid),  # G3 O4 item 5
        "routing": sitting.loop.learner.routing(units),  # G10 E5.10: per scored read, unit ids only
        # F5 lift (A's condition): after a served admit the other actors on the copy may move unjudged;
        # their reads on this copy are not retention evidence
        "not_retention": sorted(p for p in brain._g9_actors if p != pid)
        if brain._g9_port_mode
        else [],
        **served_receipt_fields(
            brain._g9_actors[pid], ledger, job=job, state=state, units_admitted=units
        ),
    }


def mark_flat_first(ledger):
    """G3 amendment (n): mark `ledger` `flat_first_gen_v1` (every admitted generated problem at `first`; beta
    never enters). The one writer (static red, tests/test_g3_flat_first_budget.py). Refused on the live home."""
    from snn_data_lake.substrate.home import assert_not_live_home

    assert_not_live_home(os.path.dirname(os.path.realpath(ledger._store._bin.path)))
    ledger.mark_flat_first_gen()


class TaughtPose:
    """The real binding (one-grower T6b): each sitting's problem is posed on the generation's brain by
    `brain.grower.pose_taught(brain, problem, **pose(brain, problem, seed))` -- the owner-binding line, on the
    grower's own ledger (`make_ledger` hands it out), refused on the live home. `pose` returns pose_taught's
    keywords (factory, teach_schedule, projections, unit_arm, k, admission, loop options): values owed by the
    G10 pre-registration. With beta unset (`taught_values`), only the FIRST spending taught problem on a home
    can grow; once a positive-spend problem is SOLVED, `pose_taught` RAISES BETA_UNSET for every later
    growing problem (it does not run growth-free; T6b design r1 sec 4, G3's budget amendment owed). Nothing
    here calls `Grower.accept_values`."""

    def __init__(self, pose):
        self.pose = pose

    def attach(self, engine):
        def bind(ixn, problem, seed):
            brain = engine.brain
            if brain is None or ixn is not brain.brain._ixn:
                raise EngineRefused("a taught pose binds the generation's own brain")
            loop = brain.grower.pose_taught(brain, problem, **self.pose(brain, problem, seed))
            return TaughtSitting(loop, problem.id)

        return bind


class TaughtSitting:
    """run_stream's arm for the taught binding: the posed loop plus the counters run_stream reads."""

    def __init__(self, loop, problem_id):
        self.loop, self.problem_id = loop, problem_id
        schedule = loop.learner._require_engine()[0]["schedule"]
        if type(schedule) is not tuple:  # G3 (m) r4 R4': a served schedule is ServedSitting's
            raise EngineRefused(
                "a taught sitting needs the pre-frozen schedule (a tuple of epochs)"
            )
        if len({len(epoch) for epoch in schedule}) != 1:
            raise EngineRefused(
                "the taught schedule's epochs differ in length: the charge per epoch is owed"
            )
        self.per_epoch = len(
            schedule[0]
        )  # episodes taught per attempt epoch (the pre-frozen schedule)
        self.epochs_taught, self.attempts = 0, []

    @property
    def segment(self):
        return tuple(self.loop.learner.segment)


GENERATIONS_FILE = "shared_generations.jsonl"  # one row per closed generation of `grow_stream`


class SharedPose:
    """Generations that grow: each problem is a `gs.` problem taught by `shared_home.teach(brain, id, seed,
    **setting)` on the carried home, which is marked on its first boot (amendment (p)). `teach` keeps its own
    allowance, restarts and exam; nothing here chooses units, sets or limits. `setting` names every choice of
    `teach` and is the same for the whole stream. Throwaway homes with the multi-problem port only."""

    def __init__(self, **setting):
        self.setting = setting

    def attach(self, engine):
        if engine.mode != "CARRIED" or not engine.port:
            raise EngineRefused("a SharedPose needs a CARRIED engine with port=True")

        def bind(ixn, problem, seed):
            if engine.brain is None or ixn is not engine.brain.brain._ixn:
                raise EngineRefused("a shared pose binds the generation's own brain")
            if tp.GS_PROBLEMS.get(problem.id) is not problem:
                raise EngineRefused(f"{problem.id!r} is no gs. problem")
            return SharedSitting(problem, seed)

        return bind


class SharedSitting:
    """One `gs.` problem of a growing generation; `CarriedLakeEngine.runner` teaches it."""

    def __init__(self, problem, seed):
        self.problem, self.problem_id, self.seed = problem, problem.id, seed


def grown(brain):
    """{gs. problem: {"solved": bool, "units": its reader's unit ids, "answers": what a solved one says to its
    saved texts, by a held read that changes nothing}} of everything this brain has learned."""
    out = {}
    with brain._r2_lock:
        for p, a in sorted(brain._g9_actors.items()):
            if p in tp.GS_PROBLEMS:
                solved = a.reader.solved is not None
                items = a.held_output(a.saved_episodes()) if solved else []
                out[p] = {
                    "solved": solved,
                    "units": sorted(a.segment_ids()),
                    "answers": [answer for answer, _ in items],
                }
    return out


def _stream_log(path):
    """The rows of GENERATIONS_FILE. A line cut short by a stop is no row and is taken out."""
    text = path.read_text(encoding="ascii") if path.exists() else ""
    whole = text[: text.rfind("\n") + 1]
    if whole != text:
        mended = path.with_name(path.name + ".new")
        with open(mended, "w", encoding="ascii", newline="\n") as f:
            f.write(whole)
            f.flush()
            os.fsync(f.fileno())
        os.replace(mended, path)
    return [json.loads(x) for x in whole.splitlines()]


def grow_stream(engine, stream):
    """Run `stream` (one list of `gs.` ids per generation, no id twice) on a `SharedPose` engine: boot, wake,
    teach the generation's problems, sleep, close, start again from the saved home. One row per closed
    generation: {"generation", "problems", "carried", "rows", "after", "starts", "reboot_same", "receipt"};
    `carried` and `after` are `grown` at the boot and before the close.

    The brain must keep what it learned. Every problem it ever solved is compared at each boot and before each
    close: solved, on the same units, with the same answers to its saved texts. And a generation's first boot
    must have the learner and the posed readers of the last close, digest for digest (`between`'s rule), as
    must the fresh process that reads each closed home. Otherwise a row "ended" names what was lost and the
    stream is over: that brain failed, it is not left out. (The row holds the fresh process's fault: look
    at it before you count it, a full disk is the machine's and not the brain's.) Nor is one whose boot is refused, at every start
    alike: that leaves a "start" row and no "ended" one. A stop between a failed comparison of a first boot and
    its "ended" row loses that finding: the next start has "reboot_same" None. A problem solved in a start that
    was then lost is in no row, so its answers are not compared at the next boot; `teach` tells a reader again
    that it is solved (a stop may have come before that) and writes what its exam says then ("solved_exam").

    GENERATIONS_FILE holds the stream, one row before every start and the rows. A run that was stopped goes on
    with an engine built with `resume=True`: the open generation starts again, with one more wake, and after a
    stop between its close and its row one more sleep; "starts" says how often, and "reboot_same" is None when
    the digests could not be compared because the brain had moved on. `teach` leaves an ended problem alone and
    goes on with the one that was cut. The CPU seconds of a lost start are in no row. `seen` may be raised
    between two starts (`teach`'s hold after silent stops); every other choice stays."""
    if not isinstance(engine._bind_arg, SharedPose):
        raise EngineRefused("grow_stream runs a SharedPose engine")
    stream = [list(ids) for ids in stream]
    ids = [p for g in stream for p in g]
    unknown = sorted(set(ids) - set(tp.GS_PROBLEMS))
    if unknown or len(set(ids)) != len(ids) or not all(stream):
        raise EngineRefused(f"a stream names each gs. problem once, no empty generation: {unknown}")
    path = engine.root / GENERATIONS_FILE
    setting = dict(engine._bind_arg.setting)
    seen = setting.pop("seen", 0)
    ticks = ("B", "G", "teach_ticks", "wake_ticks", "sleep_ticks")
    setting.update({k: getattr(engine, k) for k in ticks})
    head = {"what": "stream", "stream": stream, "seed": engine.seed, "setting": setting}
    head = json.loads(
        json.dumps(head)
    )  # as read back: a tuple in the setting is a list in the file
    log = _stream_log(path)
    if not log and (engine.root / "carried").exists():
        raise EngineRefused(f"{engine.root} holds a brain, but {path.name} names no stream")
    if log and log[0] != head:
        raise EngineRefused(f"{path.name} belongs to another stream: {log[0]}")
    if log and log[-1]["what"] == "ended":
        raise StreamEnded(f"this stream is over: {log[-1]}")
    rows, ever = [x for x in log if x["what"] == "row"], {}

    def held(now):
        """The solved problems that `now` lacks or holds otherwise; the newly solved ones join them."""
        gone = sorted(p for p, was in ever.items() if now.get(p) != was)
        ever.update({p: x for p, x in now.items() if x["solved"] and p not in ever})
        return gone

    for row in rows:
        held(row["after"])
    with open(path, "a", encoding="ascii", newline="\n") as f:

        def keep(what, **row):
            row = json.loads(json.dumps({"what": what, **row}, sort_keys=True))  # as read back
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
            return row

        if not log:
            log.append(keep(**head))
        for g in range(len(rows), len(stream)):
            starts = 1 + sum(x["what"] == "start" and x["generation"] == g for x in log)
            log.append(keep("start", generation=g, seen=seen))
            try:
                ixn, same = engine._boot(g), None
                if rows and starts == 1:
                    last = rows[-1]["receipt"]
                    same = (engine.boot_digest, engine.boot_posed) == (
                        last["closed"],
                        last["posed"],
                    )
                    if not same:
                        raise StreamEnded(f"generation {g}: the restart changed the learner")
                carried = grown(engine.brain)
                if gone := held(carried):
                    raise StreamEnded(f"generation {g}: {gone} did not carry over the restart")
                ledger = engine.make_ledger(g)
                taught = [
                    engine.runner(engine.bind(ixn, tp.GS_PROBLEMS[p], engine.seed), ledger)
                    for p in stream[g]
                ]
                after = grown(engine.brain)
                gone = held(after)  # and what the ledger calls solved, but no reader is
                gone += [
                    p for p in stream[g] if ledger.ledger(p).state == "SOLVED" and p not in ever
                ]
                if gone:
                    raise StreamEnded(f"generation {g}: {gone} did not stay while it learned")
                receipt = engine._close_generation(g)
            except StreamEnded as exc:
                keep("ended", generation=g, why=str(exc))
                raise
            row = {"generation": g, "problems": stream[g], "carried": carried, "rows": taught}
            row.update(after=after, starts=starts, reboot_same=same)
            rows.append(keep("row", **row, receipt=receipt))
    return rows


class CarriedLakeEngine:
    """The hooks `run_stream` takes, over a real brain in homes under `root` (a throwaway home's dir).

    CARRIED: one home for the whole stream, restarted at every `between`. AMNESIC: a fresh home per
    generation. `bind(learner, problem, seed)` builds the sitting's arm (required: see the module note).
    `B` is the per-sitting tick budget; generation wake/sleep ticks are counted on `generation_ticks`."""

    def __init__(
        self,
        root,
        seed,
        mode,
        *,
        bind,
        B,
        teach_ticks,
        wake_ticks=10,
        sleep_ticks=10,
        G,
        epochs=1,
        sitting_sleep=0,
        fresh_process=True,
        settings=None,
        apply_settings=None,
        home=None,
        selector=None,
        resume=False,
        budget_rule=None,
        port=False,
    ):
        if mode not in MODES:
            raise ValueError(f"unknown mode {mode!r}; one of {MODES}")
        if bind is None:
            raise EngineRefused("no bind: " + NOT_ON_PATH["grown_segment_carry"])
        if budget_rule not in (None, FLAT_FIRST_RULE):
            raise ValueError(f"unknown budget_rule {budget_rule!r}")
        if budget_rule is not None and not isinstance(bind, TaughtPose):
            raise EngineRefused(
                "budget_rule marks the grower's own ledger: the taught binding only"
            )
        # AMNESIC boots a fresh home per generation: no later generation's ledger is ever marked
        if budget_rule is not None and mode == "AMNESIC":
            raise EngineRefused("budget_rule: AMNESIC boots an unmarked home every generation")
        self.budget_rule = budget_rule
        if type(teach_ticks) is not int or teach_ticks <= 0:
            raise ValueError("teach_ticks is owed by the G10 pre-registration: a positive int")
        TickBudget(B)  # validates B
        TickBudget(
            G
        )  # G: the per-generation allowance (wake + generation sleep), same for every arm
        if G < wake_ticks + sleep_ticks:
            raise ValueError(
                f"G {G} must cover the fixed wake + sleep ticks ({wake_ticks} + {sleep_ticks})"
            )
        self.root, self.seed, self.mode = Path(root), int(seed), mode
        # G10 N39 B3 (design r2 D6'): the port setting each home carries as its marker, read at every boot
        self.port = port is True
        self._bind_arg = (
            bind  # as given: a fork is built with it, never with this engine's bound one
        )
        self._shared = isinstance(bind, SharedPose)
        if isinstance(bind, (TaughtPose, SharedPose)):
            if sitting_sleep:
                raise ValueError(
                    "the taught binding's loop owns its attempts: sitting_sleep must be 0"
                )
            bind = bind.attach(self)
        self.bind, self.B, self.G, self.teach_ticks = bind, B, G, teach_ticks
        self.wake_ticks, self.sleep_ticks, self.epochs = wake_ticks, sleep_ticks, epochs
        self.sitting_sleep = sitting_sleep
        self.fresh_process = fresh_process
        if (settings is None) != (apply_settings is None):
            raise ValueError("settings and apply_settings ('module:function') come together")
        self.settings, self.apply_settings = settings, apply_settings
        self._exam_n, self._growth_backend = 0, None
        self._home_fixed = None if home is None else Path(home)  # a fork's exam copy
        self.selector = selector  # selector(engine, g): runs between close and reboot (e.g. keep)
        # reviewers A+B: training and selection compute read separately, every tick reported
        self.cpu = {"training": 0.0, "selection": 0.0}
        self.ticks = {"training": 0, "selection": 0}
        # G10 E6.1 PRICE: brain ticks and the replay steps inside them, with their CPU (a tick's holds its replay's)
        self.meter = {"ticks": 0, "tick_cpu_s": 0.0, "replay_steps": 0, "replay_cpu_s": 0.0}
        self.brain, self.generation, self.budget = None, 0, None
        self.calls = 0  # the driver's own count of brain.tick() calls, whatever the brain reports
        self._active, self.gen_base, self.gen_budget = None, None, None
        self.meter_faults, self.replay_refused = [], []
        self.void = None  # a taught_refusal row not rolled back (T6c) or a crossing (rule D): VOID
        self.generation_ticks, self.receipts = {}, []
        self._prev_home = os.environ.get("NORD_HOME")
        if resume or self._home_fixed is not None:  # C+D (a): never written fresh on a resume
            saved_harness(self.root)
            outputs = [p.name for p in self.root.glob("carried")] + [
                p.name for p in self.root.glob("amnesic-*")
            ]
            # C+D: never restart the numbering at 0 under the same run (`grow_stream` keeps its own rows)
            if resume and outputs and not self._shared:
                raise EngineRefused(
                    f"resume past generation 0 is not built: {self.root} holds {sorted(outputs)}"
                )
        else:
            from snn_data_lake.instruments.growth_campaign import harness_sha

            self.root.mkdir(parents=True, exist_ok=True)
            try:
                with open(self.root / HARNESS_FILE, "x", encoding="utf-8") as fh:
                    fh.write(json.dumps({"harness_sha": harness_sha()}))
            except FileExistsError:
                raise EngineRefused(
                    f"{self.root} already holds a run's harness sha: resume it with resume=True"
                ) from None

    # ---- homes and the brain ----
    def home(self, g):
        if self._home_fixed is not None:  # a forked mini-generation on an exam copy
            return self._port_marked(self._home_fixed)
        name = "carried" if self.mode == "CARRIED" else f"amnesic-{g}"
        path = self.root / name
        path.mkdir(parents=True, exist_ok=True)
        return self._port_marked(path)

    def _port_marked(self, path):
        """Write this engine's port marker on `path` (explicit "1"/"0"), or refuse a home already marked
        otherwise (design r2 B4: one value per home, never repaired)."""
        marker = path / PORT_MARKER
        if marker.exists():
            if home_port(path) != self.port:
                raise EngineRefused(
                    f"the home {path.name} is marked multi_problem_port={home_port(path)}, this "
                    f"engine {self.port}"
                )
        else:
            marker.write_text("1" if self.port else "0", "utf-8")
        return path

    def _void_on_crossing(self, g, check):
        """Rule D (C+D): a crossing VOIDs the run with its reason; no generation row is written."""
        try:
            check(saved_harness(self.root))
        except PermissionError as exc:
            self.void = f"generation {g}: {exc}"
            raise EngineRefused(f"VOID seed {self.seed}: {self.void}") from exc

    def _boot(self, g):
        from snn_data_lake.engine.brain import make_brain
        from snn_data_lake.instruments.growth_campaign import void_on_crossing
        from snn_data_lake.substrate.home import assert_not_live_home

        home = self.home(g)
        os.environ["NORD_HOME"] = assert_not_live_home(str(home))
        if self._home_fixed is None and (home / EXAM_COPY_MARKER).exists():  # design r2 B6
            raise EngineRefused(f"the arm home {home.name} holds an .exam_copy marker")
        refuse_selfmod()
        self.brain = make_brain(seed=self.seed, persist=True, multi_problem_port=home_port(home))
        if self.brain._r2_fault is not None:
            raise EngineRefused(f"boot refused R2: {self.brain._r2_fault}")
        if self.brain._g9_refused:  # design r2 D7' at every boot
            raise EngineRefused(f"boot refused posed actor(s) {sorted(self.brain._g9_refused)}")
        try:
            self._void_on_crossing(g, lambda saved: void_on_crossing(self.brain, saved))
        except EngineRefused:  # the run stops here: close the brain, write no generation row
            self.brain.close()
            self.brain = None
            raise
        if self._shared:
            try:
                self._mark_shared(g)
            except BaseException:  # the run stops here: close the brain, no generation row
                self.brain.close()
                self.brain = None
                raise
        if self.budget_rule is not None:
            try:  # a refused or corrupt marker stops the run here: close the brain, no generation row
                if self.brain.grower.ledger.flat_rule() != FLAT_FIRST_RULE:
                    if g != 0:  # amendment (n): written before any problem row, on the first boot
                        raise EngineRefused(
                            f"budget_rule: generation {g}'s ledger was never marked"
                        )
                    mark_flat_first(self.brain.grower.ledger)
            except EngineRefused:
                self.brain.close()
                self.brain = None
                raise
            except LedgerError as exc:  # FLAT_FIRST_LATE or a refused marker write
                self.brain.close()
                self.brain = None
                raise EngineRefused(f"budget_rule: {exc}") from exc
            except BaseException:  # any other failure of the marker step: the brain is closed too
                self.brain.close()
                self.brain = None
                raise
        self.generation = g
        apply_settings(self.brain, self.settings, self.apply_settings)
        previous = in_process_growth()
        if self._growth_backend is None:
            self._growth_backend = previous
        # reviewer A: the fixed wake and sleep ticks are set aside first; only replay draws on the rest
        self.gen_base = TickBudget(max(self.wake_ticks + self.sleep_ticks, 1))
        self.gen_budget = TickBudget(max(self.G - self.wake_ticks - self.sleep_ticks, 1))
        self._meter_replay()
        self.boot_digest = learner_digest(self.brain.brain._ixn)  # before this generation's wake
        self.boot_posed = posed_digest(self.brain)
        self._generation_step(WAKE, self.wake_ticks, "wake")
        return self.brain.brain._ixn

    def _mark_shared(self, g):
        """Amendment (p): a shared home's ledger is marked on its first boot, before any problem's row."""
        from snn_data_lake.growth.growth_loop import BUDGET_RULE_KIND
        from snn_data_lake.instruments import shared_home as sh
        from snn_data_lake.substrate.home import require_isolated_home

        require_isolated_home()
        ledger = self.brain.grower.ledger
        if not any(r.get("kind") == BUDGET_RULE_KIND for r in ledger.events()):
            if g != 0:
                raise EngineRefused(f"generation {g}'s ledger was never marked for shared problems")
            sh.mark(ledger)

    def _meter_replay(self):
        """Charge every sleep replay step to the active budget BEFORE it runs: the episode consolidator's
        `replay(steps)` and the value buffer's `replay(batch)`, wrapped on this boot's instances. A replay the
        budget cannot pay is not run; `step` stops the sitting when the tick returns (the brain's sleep tick
        swallows exceptions from replay, so the stop cannot ride on one)."""
        engine = self

        def metered(site, real, size_of):
            def call(*args, **kw):
                budget = engine._active
                if (
                    budget is None
                ):  # e.g. inside close(): not run, not charged, so the driver refuses
                    engine.meter_faults.append(f"{site}: replay outside a metered step")
                    return None
                try:
                    n = size_of(*args, **kw)
                except TypeError as exc:
                    engine.meter_faults.append(
                        f"{site}: call does not fit the metered signature: {exc}"
                    )
                    return None
                try:
                    budget.charge(n, "replay")
                except BudgetSpent:
                    engine.replay_refused.append(
                        {"site": site, "steps": n, "why": budget.exhausted}
                    )
                    return None
                cpu0 = time.process_time()
                try:
                    return real(*args, **kw)
                finally:
                    engine.meter["replay_steps"] += n
                    engine.meter["replay_cpu_s"] += time.process_time() - cpu0

            return call

        for site, (attr, params, size_of) in METERED_SITES.items():
            obj = getattr(self.brain, attr, None)
            if obj is None:
                raise EngineRefused(f"metered site {site} is missing on this brain")
            if site_signature(obj) != params:
                raise EngineRefused(f"metered site {site} moved: {site_signature(obj)} != {params}")
            obj.replay = metered(site, obj.replay, size_of)

    def step(self, phase, n, kind, budget=None, replay_budget=None):
        """Drive the brain `n` ticks at clock `phase`, charging `budget` (default: the sitting's) ONE tick
        before each call and every replay step inside it. The count is the driver's own; the brain's
        counters are never read. Raises BudgetSpent (after the tick, if a replay was refused). Returns
        the modes."""
        budget = self.budget if budget is None else budget
        if budget is None:
            raise EngineRefused("step outside a sitting needs an explicit budget")
        modes, cpu0 = [], time.process_time()
        self._active = budget if replay_budget is None else replay_budget
        try:
            for _ in range(n):
                budget.charge(1, kind)
                self.brain.clock.phase = phase
                self.calls += 1
                self.meter["ticks"] += 1
                modes.append(self.brain.tick())
                self._check_meters()
                if budget.exhausted:
                    raise BudgetSpent(budget.exhausted)
        finally:
            self._active = None
            self.meter["tick_cpu_s"] += time.process_time() - cpu0
        return modes

    def _check_meters(self):
        if self.meter_faults:
            raise EngineRefused(f"a replay meter failed: {self.meter_faults}")

    def _generation_step(self, phase, n, kind):
        """Generation wake/sleep: the ticks come out of the reserved base (they always run); replay draws on
        the rest of G, and replay it cannot pay is not run and is recorded, never raised."""
        cpu0 = time.process_time()
        self.step(phase, n, kind, budget=self.gen_base, replay_budget=self.gen_budget)
        self._cpu("training", cpu0)
        self.generation_ticks[self.generation] = self._gen_ticks()

    def _run_taught(self, sitting, ledger):
        """A sitting on the real binding: the grower runs the posed loop (growth, diagnosis and attempts are
        the loop's own); every attempt is charged `teach_ticks` per taught episode BEFORE it teaches, so B
        stops it like any sitting (censored). The grower's ledger must be this sitting's ledger."""
        if ledger is not self.brain.grower.ledger or sitting.loop.ledger is not ledger:
            raise EngineRefused("the taught sitting must run on the grower's own ledger")
        adapter, size0, cpu0 = sitting.loop.learner, len(sitting.segment), time.process_time()
        real = adapter.attempt

        def charged(epochs):
            self.budget.charge(sitting.per_epoch * epochs * self.teach_ticks, "teach")
            solved = real(epochs)
            sitting.epochs_taught += epochs
            sitting.attempts.append({"epochs": epochs, "solved": solved})
            return solved

        from snn_data_lake.growth.grower import AdmissionRefused

        adapter.attempt, state, refused = charged, None, None
        try:
            state = self.brain.grower.run(sitting.problem_id).state
        except BudgetSpent:
            pass
        except AdmissionRefused as exc:  # e.g. taught guard 2: the batch is out, the problem closed
            state, refused = "REFUSED", str(exc)
        finally:
            del adapter.attempt
        self._void_on_refusal(ledger, EngineRefused)
        solved = state == "SOLVED"
        out = {
            "solved": solved,
            "censored": state is None and self.budget.exhausted is not None,
            "state": state or "CENSORED",
            "refused": refused,
            "ticks": self.budget.spent,
            "by_kind": dict(self.budget.by_kind),
            "B": self.B,
            "cpu_s": self._cpu("training", cpu0),
            "admitted": len(sitting.segment) - size0,
            # N43.2 item 4 (2026-12-21): episodes actually taught; a charge that hit B never taught
            "taught": sitting.per_epoch * sitting.epochs_taught,
        }
        self.ticks["training"] += self.budget.spent
        self.budget = None
        return out

    def _void_on_refusal(self, ledger, error):
        """T6c (A+B): a taught_refusal row that was NOT rolled back voids this seed in every instrument."""
        from snn_data_lake.growth.grower import REFUSAL_KIND

        for r in ledger.events():
            if r.get("kind") == REFUSAL_KIND and r.get("rolled_back") is False:
                self.void = r
                raise error(f"VOID seed {self.seed}: taught_refusal not rolled back: {r}")

    def _run_shared(self, sitting, ledger):
        """One `gs.` problem to its end under `shared_home.teach`, which has its own allowance: B must cover
        it whole, so B never cuts a lesson and says nothing. Both lesson counts are the problem's whole, over all
        its starts: "taught" (and `ticks`) are the ones kept in the brain, "given" are those of every finished
        attempt, also of a trial that was dropped. In both, `quiet.v1`'s rest counts as taught; the exam rows give
        the epochs. What a stop made the brain learn again is in the outcome's "taught_again". A brain that is
        lost or void ends its stream."""
        from snn_data_lake.instruments import shared_home as sh

        brain, pid, cpu0 = self.brain, sitting.problem_id, time.process_time()
        if ledger is not brain.grower.ledger:
            raise EngineRefused("the shared sitting must run on the grower's own ledger")
        an_epoch = len(next(iter(sitting.problem.teach_epochs(sitting.seed, 1))))
        whole = tp.GS_ATTEMPTS * tp.GS_FIT_EPOCHS * an_epoch * self.teach_ticks
        if self.B < whole:
            raise EngineRefused(
                f"{pid}: B {self.B} does not cover its whole allowance of {whole} ticks"
            )

        rec = sh.teach(brain, pid, sitting.seed, **self._bind_arg.setting)
        self._void_on_refusal(ledger, StreamEnded)
        out = sh.outcome(brain, pid)
        if out["result"] == sh.CORE_VOID:
            self.void = f"{pid}: {sh.CORE_VOID}"
            raise StreamEnded(f"VOID seed {self.seed}: {self.void}")
        if out["result"] == sh.BRAIN_LOST:
            raise StreamEnded(f"{pid}: {sh.BRAIN_LOST}")
        actor = brain._g9_actors.get(pid)
        taught = 0 if actor is None else actor.teaches
        self.budget.charge(taught * self.teach_ticks, "teach")
        row = {
            "problem": pid,
            "solved": rec.state == "SOLVED",
            "censored": False,
            "state": rec.state,
            "attempts": rec.attempts,
            "outcome": out,
            "ticks": self.budget.spent,
            "by_kind": dict(self.budget.by_kind),
            "B": self.B,
            "cpu_s": self._cpu("training", cpu0),
            "admitted": sum(u["problem_id"] == pid for u in ledger.units()),
            "taught": taught,
            "given": rec.attempts * tp.GS_FIT_EPOCHS * an_epoch,
        }
        self.ticks["training"] += self.budget.spent
        self.budget = None
        return row

    def _gen_ticks(self):
        return {**self.gen_base.by_kind, **self.gen_budget.by_kind}

    # ---- run_stream's hooks ----
    def make_learner(self):
        if self.brain is not None:  # AMNESIC: between() already slept and closed the last brain
            raise EngineRefused("make_learner with a brain still open")
        return self._boot(0 if not self.receipts else self.generation + 1)

    def make_ledger(self, g):
        from snn_data_lake.substrate.home import knowledge_path

        if isinstance(
            self._bind_arg, (TaughtPose, SharedPose)
        ):  # the real bindings: the grower's OWN ledger (T6b)
            return self.brain.grower.ledger
        return Ledger(knowledge_path(), BudgetValues(first=tp.FIRST_BUDGET, beta=None))

    def runner(self, arm, ledger):
        """One sitting under a fresh budget B: attempts of `epochs` (each charged `teach_ticks` per taught
        episode BEFORE it is taught), with `sitting_sleep` sleep ticks (and their replay steps) after each
        failed attempt, until solved or B is spent; a sitting stopped at B is censored (unsolved). Records
        the process CPU seconds and the units admitted in the sitting."""
        if isinstance(arm, ServedSitting):
            raise EngineRefused("a served sitting runs only inside examinee_session (G3 (m))")
        self.budget = TickBudget(self.B)
        if isinstance(arm, TaughtSitting):
            return self._run_taught(arm, ledger)
        if isinstance(arm, SharedSitting):
            return self._run_shared(arm, ledger)
        per_epoch = len(arm.texts) * self.teach_ticks
        size0, cpu0 = len(arm.segment), time.process_time()
        solved = False
        try:
            while True:
                self.budget.charge(per_epoch * self.epochs, "teach")
                if arm.attempt(self.epochs):
                    solved = True
                    break
                self.step(SLEEP, self.sitting_sleep, "sleep")
        except BudgetSpent:
            pass
        out = {
            "solved": solved,
            "censored": not solved and self.budget.exhausted is not None,
            "ticks": self.budget.spent,
            "by_kind": dict(self.budget.by_kind),
            "B": self.B,
            "cpu_s": self._cpu("training", cpu0),
            "admitted": len(arm.segment) - size0,
        }
        self.ticks["training"] += self.budget.spent
        self.budget = None
        return out

    def _cpu(self, kind, since):
        spent = time.process_time() - since
        self.cpu[kind] += spent
        return round(spent, 3)

    def between(self, g, learner, ledger):
        receipt = self._close_generation(g)
        if self.selector is not None:  # selection runs on the closed state, before the next boot
            receipt["selection"] = self.selector(self, g)
        if self.mode == "AMNESIC":
            self.brain = None
            return learner, ledger  # run_stream makes the fresh learner and ledger itself
        ixn = self._boot(g + 1)
        receipt["reboot"], receipt["reboot_posed"] = self.boot_digest, self.boot_posed
        if (receipt["reboot"], receipt["reboot_posed"]) != (receipt["closed"], receipt["posed"]):
            raise EngineRefused(f"generation {g}: the in-process reboot lost learner state")
        return ixn, self.make_ledger(g + 1)

    # ---- the exam side (G10: sittings on a discarded copy of the arm's home) ----
    @contextlib.contextmanager
    def exam_copy(self, g):
        """A copy of home(g), discarded afterwards; refuses while a brain holds the home, and refuses if the
        arm's home changed while the copy was in use (red: the arm is unchanged after a sitting).

        The `.exam_copy` marker (EXAM_COPY_MARKER) convention (reviewer D3, 2026-12-21): this method
        is its only writer, on the copy alone, after the copytree; it means "a discarded copy" to
        the brain door (`Brain._g9_exam_copy_home`, which only reads it), to `_require_exam_copy`
        and to `home_digest(exam_copy=True)`. An arm home holding one refuses to boot. The writer
        census in tests/test_g3_n39_served_port.py pins this set."""
        if self.brain is not None:
            raise EngineRefused("an exam copy needs the arm's brain closed (between generations)")
        home = self.home(g)
        before = home_digest(home)
        self._exam_n += 1
        copy = self.root / f".exam-{home.name}-{g}-{self._exam_n}"
        shutil.copytree(home, copy)
        (copy / EXAM_COPY_MARKER).write_text("", "utf-8")  # N39 B3: the door's limited-judge guard
        try:
            yield copy
        finally:
            shutil.rmtree(copy, ignore_errors=True)
        if home_digest(home) != before:
            raise EngineRefused(f"the arm's home {home.name} changed during an exam sitting")

    def examinee_argv(self, copy, settings=None):
        """The examinee command for `sealed_exam.administer`, booting on `copy` with `settings` (default:
        this engine's) under this engine's B and teach_ticks."""
        settings = self.settings if settings is None else settings
        return [
            sys.executable,
            "-X",
            "gil=0",
            "-m",
            __spec__.name if __spec__ else "snn_data_lake.instruments.engine_generation",
            "examinee",
            str(copy),
            str(self.seed),
            str(self.B),
            str(self.teach_ticks),
            json.dumps(settings),
            self.apply_settings or "-",
            saved_harness(self.root),
        ]

    def problem_for(self, pid):
        """The Problem a TRAIN or fork sitting binds: a taught pose takes G3's growth resolver (registered or
        (l)-admitted ids only); any other bind takes the generator's resolver, as `begin` does (G10 lens B)."""
        if isinstance(self._bind_arg, TaughtPose):
            return tp.growth_problem(pid)
        from snn_data_lake.readout import problem_generator_pure as pg

        return pg.resolve(pid)

    def fork_generation(self, copy, settings, sittings):
        """One forked mini-generation on an exam `copy` with that copy's `settings`: wake, the `sittings`
        ((problem_id, seed) pairs) through the same bind and runner, then generation sleep, under the same
        G and B as training (reviewers A+B on PR 40: a sitting alone only teaches, so settings that act
        through sleep, replay or growth would always read "no gain"). Returns its rows and receipt; the
        compute is counted there and must be given equally to every arm that selects, shams included."""
        if self._shared:
            raise EngineRefused(
                "no fork of a shared generation: a gs. problem has no sealed sitting yet"
            )
        cpu0 = time.process_time()
        fork = CarriedLakeEngine(
            self.root,
            self.seed,
            "CARRIED",
            bind=self._bind_arg,
            B=self.B,
            G=self.G,
            teach_ticks=self.teach_ticks,
            wake_ticks=self.wake_ticks,
            sleep_ticks=self.sleep_ticks,
            epochs=self.epochs,
            sitting_sleep=self.sitting_sleep,
            fresh_process=False,
            settings=settings,
            apply_settings=self.apply_settings if settings is not None else None,
            home=copy,
            port=self.port,
        )
        with fork:
            ixn = fork._boot(0)
            # the FORK's bind and ledger (a taught pose binds the fork's own brain and grower ledger)
            ledger = fork.make_ledger(0) if isinstance(self._bind_arg, TaughtPose) else None
            rows = [
                fork.runner(fork.bind(ixn, self.problem_for(pid), sd), ledger)
                for pid, sd in sittings
            ]
        receipt = dict(fork.receipts[0], fork=True, source_generation=self.generation)
        receipt.pop("generation", None)
        ticks = fork.ticks["training"]
        self.ticks["selection"] += ticks
        return {
            "rows": rows,
            "receipt": receipt,
            "calls": fork.calls,
            "ticks": ticks,
            "cpu_s": self._cpu("selection", cpu0),
        }

    def scorer_homes(self):
        """What the scorer's disjointness check must be given: the ROOT (it holds the arm's homes and every
        exam copy), so the score store sits outside everything the arm can reach."""
        return (self.root,)

    def keep(self, g, problems, before, after, sit, mini=()):
        """KEEP problems under `before` and `after` settings from the SAME state (two copies of home(g)).
        On each side a forked mini-generation (`mini` sittings, see fork_generation) runs once on a copy,
        then each problem sits on its OWN fresh copy of that forked state (PR 28's one fresh copy per
        problem), via `sit(copy, settings, problem, homes)`; `homes` is `scorer_homes()`, for the scorer's
        check_sealed. `sit` returns the examinee process's RAW result (returncode, stdout, stderr) and keep
        itself reads it through `examinee_result` (C+D: structural, no sit can skip it): exit EXIT_VOID with
        its marker makes the run VOID with no row; any other failure is refused. Each row is {"problem",
        "stdout", "ticks", "cpu_s", "acked"}: the teach ticks and examinee CPU the examinee printed after
        RECEIPT_PREFIX; keep adds them to selection, beside its own CPU, so `totals()` holds every KEEP and
        EXAM sitting (reviewers A+B).
        Returns {"before": [...], "after": [...], "fork": {"before": ..., "after": ...}}."""
        out = {"fork": {}}
        for name, settings in (("before", before), ("after", after)):
            with self.exam_copy(g) as forked:
                out["fork"][name] = self.fork_generation(forked, settings, mini)
                cpu0 = time.process_time()
                out[name] = []
                for p in problems:  # PR 28: one fresh copy per problem, of the forked state
                    self._exam_n += 1
                    copy = self.root / f"{forked.name}-sit-{self._exam_n}"
                    shutil.copytree(forked, copy)
                    try:
                        raw = sit(copy, settings, p, self.scorer_homes())
                        try:
                            rc, stdout, stderr = raw
                        except (TypeError, ValueError):
                            raise EngineRefused(
                                "sit must return the examinee's (returncode, stdout, stderr)"
                            ) from None
                        try:
                            row = {"problem": p, "stdout": stdout, **examinee_result(rc, stderr)}
                        except CrossingVoid as exc:  # rule D: the examinee's VOID is the run's
                            self.void = f"generation {g}: {exc}"
                            raise EngineRefused(f"VOID seed {self.seed}: {self.void}") from exc
                        self._count_sitting(row)
                        out[name].append(row)
                    finally:
                        shutil.rmtree(copy, ignore_errors=True)
                self._cpu("selection", cpu0)
        return out

    def _count_sitting(self, row):
        """A KEEP/EXAM sitting runs in its own process: its teach ticks and examinee CPU are counted in
        selection from the examinee's receipt; a receipt without them is refused, never counted as zero."""
        try:
            ticks, cpu = row["ticks"], row["cpu_s"]
        except (KeyError, TypeError):
            raise EngineRefused("a sitting row must carry its 'ticks' and 'cpu_s'") from None
        if type(ticks) is not int or ticks < 0 or not isinstance(cpu, (int, float)) or cpu < 0:
            raise EngineRefused(f"a sitting's ticks/cpu_s are malformed: {ticks!r}, {cpu!r}")
        self.ticks["selection"] += ticks
        self.cpu["selection"] += float(cpu)

    def totals(self):
        """Every tick and CPU second this arm spent, training and selection apart, for the rung 2
        contrast's compute line (reviewer B). Selection holds: the forked mini-generations' ticks and this
        process's CPU for them; every KEEP/EXAM sitting's teach ticks and its examinee process's CPU (from
        the row `sit` returns); this process's CPU around the sittings (copies). Not included: the scorer's
        own CPU and the disk copies' I/O wait."""
        return {"ticks": dict(self.ticks), "cpu_s": {k: round(v, 3) for k, v in self.cpu.items()}}

    def finish(self):
        """Sleep and close the last generation (run_stream calls no `between` after it)."""
        if self.brain is not None:
            self._close_generation(self.generation)
            self.brain = None

    def _close_generation(self, g):
        self._generation_step(SLEEP, self.sleep_ticks, "sleep")
        closed, posed = learner_digest(self.brain.brain._ixn), posed_digest(self.brain)
        home = self.home(g)
        self.brain.close()
        self.brain = None
        self._check_meters()  # a replay attempted during close() was not run: refuse
        receipt = {
            "generation": g,
            "mode": self.mode,
            "home": home.name,
            "closed": closed,
            "posed": posed,
            "G": self.G,
            "gen_ticks": self._gen_ticks(),
            "gen_refused": self.gen_budget.exhausted,
            "replay_refused": list(self.replay_refused),
            "metered_sites": sorted(METERED_SITES),
        }
        self.replay_refused.clear()
        self.ticks["training"] += self.gen_base.spent + self.gen_budget.spent
        if self.fresh_process:
            # the read boots a persisting brain, which writes: run it on a discarded copy of the home
            copy = self.root / f".fresh-read-{home.name}-{g}"
            shutil.copytree(home, copy)
            try:
                child = fresh_process_read(copy, self.seed)
            finally:
                shutil.rmtree(copy, ignore_errors=True)
            self._void_on_crossing(
                g, lambda saved: void_on_crossing_facts(child["crossing"], saved)
            )
            receipt["child"], receipt["child_posed"] = child["learner"], child["posed"]
            if child["fault"] is not None or (child["learner"], child["posed"]) != (closed, posed):
                raise StreamEnded(f"generation {g}: fresh process differs: {child}")
        off = set(NOT_ON_PATH) - ({"grown_segment_carry"} if self._shared else set())
        receipt["not_on_path"] = sorted(off)
        self.receipts.append(receipt)
        return receipt

    def close(self):
        try:
            self.finish()
        finally:
            restore_growth_backend(self._growth_backend)
            self._growth_backend = None
            if self._prev_home is None:
                os.environ.pop("NORD_HOME", None)
            else:
                os.environ["NORD_HOME"] = self._prev_home

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if exc[0] is not None and self.brain is not None:
            self.brain.close()
            self.brain = None
        self.close()


def main():
    """Bare self-check (no Brain): B refuses before the passing spend, a refused replay marks the budget
    exhausted, keys are formatted and refused, and the driver refuses without bind or teach_ticks."""
    b = TickBudget(5)
    b.charge(5, "teach")
    try:
        b.charge(1, "replay")
        raise AssertionError("red: B was passed")
    except BudgetSpent:
        pass
    assert b.spent == 5 and b.exhausted.startswith("replay")
    assert unit_key(9900, "ii.xor", 3) == "g9:candidate:9900:ii.xor:3"
    for bad in (-1, 1.0):
        try:
            unit_key(9900, "ii.xor", bad)
            raise AssertionError("red: a bad unit id was keyed")
        except ValueError:
            pass
    try:
        CarriedLakeEngine(".", 9900, "CARRIED", bind=None, B=1, G=1, teach_ticks=1)
        raise AssertionError("red: no bind ran")
    except EngineRefused:
        pass
    print(
        f"engine_generation OK: B refused at {b.limit}, keys checked, no-bind refused; {len(NOT_ON_PATH)} stages not on path"
    )
    return 0


def carried_lake_engine(root, seed, mode, **kw):
    """The approved entry point: a `CarriedLakeEngine` whose hooks plug into `run_stream`:

    with carried_lake_engine(root, seed, mode, bind=..., B=..., teach_ticks=...) as e:
        rows = run_stream(gens, mode, e.make_learner, e.make_ledger, e.runner,
                          between=e.between, bind=e.bind)
    """
    return CarriedLakeEngine(root, seed, mode, **kw)


def _examinee_main(argv):
    def take(*a, **k):  # imported after the boot's crossing check, so a VOID never waits on it
        from snn_data_lake.instruments.sealed_exam import take  # G10's exam (PR 28)

        return take(*a, **k)

    home, seed, B, teach_ticks, settings, dotted, harness, *rest = argv
    if len(rest) > 1:
        raise SystemExit("examinee: one optional served-sitting JSON argument at most")
    try:
        receipt = examinee_session(
            home,
            int(seed),
            int(B),
            int(teach_ticks),
            json.loads(settings),
            None if dotted == "-" else dotted,
            sys.stdin,
            sys.stdout,
            take,
            harness,
            served=json.loads(rest[0]) if rest else None,
        )
    except CrossingVoid as exc:  # C+D (b): a distinct status and marker the parent checks
        print(VOID_PREFIX + str(exc), file=sys.stderr, flush=True)
        return EXIT_VOID
    except (
        Exception
    ) as exc:  # G10 N40.8 item 3: an undeclared served id is a SEED VOID, not a crash
        if not str(exc).startswith("O4_SERVED_EXCLUDED"):
            raise
        print(VOID_PREFIX + str(exc), file=sys.stderr, flush=True)
        return EXIT_VOID
    # stdout is the exam channel; the receipt (ticks, CPU) goes to stderr as one last line for `sit`
    print(RECEIPT_PREFIX + json.dumps(receipt, sort_keys=True), file=sys.stderr)
    return 0


if __name__ == "__main__":
    if sys.argv[1:2] == ["examinee"]:
        sys.exit(_examinee_main(sys.argv[2:]))
    sys.exit(main())
