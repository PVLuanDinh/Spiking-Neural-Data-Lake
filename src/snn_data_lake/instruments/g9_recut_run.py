# distinct-from: growth/growth_loop.py::CanonicalGrowthAdapter.read_retention -- A14's select read inside one process, rolled back; this is E-RET's one read in a FRESH process, never rolled back
# distinct-from: instruments/sleep_plasticity_ab.py::weights_digest -- the chat learner's weights alone; this digests every posed learner, its return port and the chat learner
"""G9 re-cut run driver: the pilot-row pool-width check and the E-RET read (LIFTING-AMENDMENT-1214).

An instrument, not a mechanism. Three pieces, each owed by the lifting amendment before any G9 pilot:

  * `pool_width_row` (section 3, owed): every pilot row records the pool's join count, which must be 0
    on a born-256 pool (`pool.n == pool.n0 == 256`); anything else refuses the row by the name
    `G9_POOL_WIDTH_CHANGED`. It reads the pool alone, so it refuses a joined pool whose posed learners
    are all solved (PR 31's reader-level refusal only covers an OPEN posed learner on another width).
  * The E-RET validity reds (section 5): (a) `eret_pool_void`: the fresh process's pool must match the
    saved pool's size and params fingerprint AND `Brain._reservoir_restore_note` must be None (a refused
    record boots a fresh pool from the seed, which would pass a size check vacuously), else the read is
    VOID and named; (b) `learning_off`: the learning digest (every posed reader's `state_mark`: its
    learner `_snapshot`, solved stamp and return-port weights; the chat learner's weights; the
    reservoir's size and params) must be byte-equal before and after the read,
    else `E_RET_TAUGHT` refuses it.
  * `run_row`, the E-RET procedure (plan row G9's retention note): the registered problems are taught
    to one scratch brain in the registered order, each followed by the arm's sleep and the brain's
    save; after the last one a FRESH PROCESS answers the FIRST problem with learning OFF, no regrowth
    and no new teaching. The arm (how a problem is taught, how it sleeps) is the caller's; the built
    arms are `instruments/g9_arms.py` (prereg section 6 item 1, partly).

Seeds: no seed is read before the campaign pre-registration carries it (the retention note). This
driver accepts three nondeciding seeds and the screen's eight (`SEEDS`): make_brain's default 0, 9900 from
`growth_campaign.RED_SEEDS` and 672000, G9's own block's test seed; the freeze adds its seeds
by a dated line, never here by hand.

Bare invocation is the self-check: a born pool passes the width row, the same pool after one real join
refuses by name, a planted size or params mismatch and a planted restore note are VOID, a planted
teaching read refuses `E_RET_TAUGHT` and a non-teaching read passes. `--read` is the fresh-process
half of `run_row` (scratch NORD_HOME, armed live-home guard; never the live lake).
"""

import argparse
import contextlib
import errno
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from unittest import mock

BORN_N = 256  # the joins-off pilot pool (amendment section 4: "born 256 pool")
SEEDS = {
    0: "make_brain's nondeciding fixture default; no campaign seed before the freeze",
    9900: "first of growth_campaign.RED_SEEDS (9900-9999, constructed reds and fixtures, never "
    "confirmatory): the real arms (instruments/g9_arms) pose on the canonical adapter, which "
    "takes G3's block by default and G9's own (`growth_loop.G9_BLOCK`) by name",
    672000: "tests only: first number of G9's block, not on its clean list, never claimed for a run. "
    "It is no fixture seed to the arms, so their checks for a counted seed apply",
    **dict.fromkeys(
        (672064, 672192, 672256, 672320, 672448, 672512, 672576, 672640),
        "G9's screen (sign-off text r9, S5 and S9): exposed once, uncounted, only through g9_screen",
    ),
    **dict.fromkeys(
        (672704, 672768, 672832, 672896, 673024, 673088, 673152, 673216, 673280)
        + (673344, 673408, 673472, 673536, 673600, 673664, 673728, 673792),
        "G9's pilot (sign-off text r9, S7 and S9): spends no alpha, only through g9_pilot",
    ),
}
ROW_PREFIX = "G9 ERET "
MODULE = "snn_data_lake.instruments.g9_recut_run"

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "learning_digest": ("NOT_A_RULE", "A sha256 of learner state; updates no weight."),
    "learning_off": ("NOT_A_RULE", "Compares two digests around a read; updates no weight."),
    "planted_checks": (
        "NOT_A_RULE",
        "Self-check; its planted 'teaching read' bumps a local list, never a learner.",
    ),
}


class G9RunRefused(ValueError):
    """A G9 re-cut row refused by name (the message starts with the name)."""


class G9StoppedOutside(RuntimeError):
    """The machine stopped this row, so it says nothing about the seed (reviewer F, 2026-12-28)."""


def _stopped_outside(code, stderr):
    """What outside stop ended a child process, or None. A crash (signal 6 or 11) is its own failure."""
    if code in (-1, -2, -9, -15):
        return f"signal {-code}"
    last = (stderr.strip().splitlines() or [""])[-1]
    if re.match(r"[\w.]*MemoryError\b", last):
        return "out of memory"
    return "disk full" if last.startswith("OSError: [Errno 28]") else None


def _disk_full(folder):
    """True when 16 MiB more can't be written there: the brain's saves report a failure, not its cause."""
    try:
        with tempfile.TemporaryFile(dir=folder) as f:
            f.write(bytes(16 << 20))
            f.flush()
            os.fsync(f.fileno())
    except OSError as e:
        if e.errno != errno.ENOSPC:
            raise
        return True
    return False


def pool_width_row(pool):
    """Amendment section 3: the pilot row's pool record; refuses `G9_POOL_WIDTH_CHANGED` unless the
    pool is the born-256 pool with no join."""
    row = {"n": int(pool.n), "n0": int(pool.n0), "joins": int(pool.n) - int(pool.n0)}
    if row["n0"] != BORN_N or row["joins"] != 0:
        raise G9RunRefused(
            f"G9_POOL_WIDTH_CHANGED: {row}, the pilot pool is born {BORN_N}, 0 joins"
        )
    return row


def _inputs(pool):
    """crc32 of the pool's input rows, which `params_fingerprint` leaves out (reviewer C, 2026-12-28)."""
    from snn_data_lake.reservoir.recurrent_pool import _crc_arrays

    return None if pool.w_in is None else _crc_arrays({"w_in": pool.w_in})


def pool_binding(brain):
    """What E-RET's fresh process must match: the saved pool's size, params fingerprint and inputs."""
    pool = brain.reservoir
    return {"n": int(pool.n), "params": int(pool.params_fingerprint()), "inputs": _inputs(pool)}


def eret_pool_void(saved, brain):
    """E-RET validity (a): None, or the reason this seed's read is VOID."""
    note = brain._reservoir_restore_note
    if note is not None:
        return f"E_RET_VOID_POOL: the reservoir was not restored from the lake ({note})"
    now = pool_binding(brain)
    if now != saved:
        return f"E_RET_VOID_POOL: saved pool {saved}, fresh process pool {now}"
    return None


def _plain(obj):
    if hasattr(obj, "tolist"):
        return obj.tolist()
    raise TypeError(f"learning digest: {type(obj).__name__} has no exact plain form")


def learning_digest(brain):
    """sha256 of every posed reader's `state_mark` (its learner, solved stamp and return-port
    weights), the chat learner's weights and the reservoir's size, params and inputs: what a teaching read
    would move (a read's own counters, clock and port context are not in it)."""
    state = {
        "reservoir": list(pool_binding(brain).values()),
        "chat": brain.brain._ixn.weights(),
        "posed": {pid: a.reader.state_mark() for pid, a in sorted(brain._g9_actors.items())},
    }
    text = json.dumps(state, sort_keys=True, separators=(",", ":"), default=_plain)
    return hashlib.sha256(text.encode()).hexdigest()


def learning_off(digest, read):
    """E-RET validity (b): run `read()`; refuse `E_RET_TAUGHT` if `digest()` moved across it."""
    before = digest()
    result = read()
    after = digest()
    if after != before:
        raise G9RunRefused(
            f"E_RET_TAUGHT: the learning digest moved across the read ({before[:12]} -> {after[:12]})"
        )
    return result


def eret_split(problem, seed):
    """E-RET's split. The combos (c1d, ac1d) read `future`, held-out: G2 partitions the 16 combos
    8/2/3/3 into teach/validation/future/future_d (`delayed_cue.SPLIT_SIZES`, counts only go up),
    so no fifth split fits; teaching never draws `future`, A14 selects on `validation` and keeps
    `future` for its one-shot final judge, and E-RET's read moves no weight (`learning_off`). The
    partition is re-checked here: `future` must be disjoint from teach and validation, else
    `G9_ERET_NOT_HELD_OUT` (true by construction today, one permutation cut four ways; a guard
    against an edited partition, never a runtime finding). The rest read `validation` over the taught items, as recall."""
    if problem.kind != "combo":
        return "validation", "recall"
    from snn_data_lake.instruments import delayed_cue as dc

    parts, _ = dc.combo_partition(problem.family, seed)
    if set(parts["future"]) & (set(parts["teach"]) | set(parts["validation"])):
        raise G9RunRefused(f"G9_ERET_NOT_HELD_OUT: {problem.id} seed {seed} future overlaps")
    return "future", "held-out"


@contextlib.contextmanager
def answer_drives(learner):
    """(the label neurons' drives, the answer) at each pick of `learner`. Watched on the class: the learning
    digest holds every attribute of the learner itself, so nothing may be set there during a read."""
    cls, seen = type(learner), []
    pick = cls._pick

    def watched(self, drives):
        answer = pick(self, drives)
        if self is learner:
            seen.append((list(drives), self.responses[answer]))
        return answer

    with mock.patch.object(cls, "_pick", watched):
        yield seen


def among_taught(problem, seed, names, drives, labels):
    """The read scored again with answers limited to the labels of the problem's TAUGHT texts (reviewers
    A and B, 2026-12-28): only the pick changes. A read with a tie, or with no positive drive, among them
    is a guess and counts 1 / their number."""
    epoch = [e for es in problem.teach_epochs(seed, 1) for e in es]
    taught = {turn.label for episode in epoch for turn in episode if turn.label is not None}
    at, right, guesses = [i for i, name in enumerate(names) if name in taught], 0, 0
    for d, label in zip(drives, labels, strict=True):
        best = max(d[i] for i in at)
        top = [names[i] for i in at if d[i] == best]
        if best <= 0 or len(top) > 1:
            guesses += 1
        else:
            right += top[0] == label
    return {
        "taught_labels": [names[i] for i in at],
        "taught_right": right,
        "taught_guesses": guesses,
        "taught_score": right + guesses / len(at),
    }


def pairs_row(brain, problem_id, silenced=None):
    """`eret_read` for a problem read in pairs (`BACK_PROBLEMS`): `right` counts the pairs with both answers
    right. Beside it the first answers right, the second ones right for each second text, and the
    second texts read cold, one answer each. The pair reads write no event."""
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.readout.posed_problem import pair_reads

    actor, spent = brain._g9_actors[problem_id], []

    def read():
        cpu0 = time.process_time()
        rows = pair_reads(actor, tuple(silenced or ()))
        spent.append(time.process_time() - cpu0)
        return rows, [actor.read_held([[t, "probe", None]]) for t in tp.TEXTS_BACK.values()]

    rows, cold = learning_off(lambda: learning_digest(brain), read)
    second = {
        text: sum(r["said"][1] == r["truth"][1] for r in rows if r["item"][1] == flip)
        for flip, text in tp.TEXTS_BACK.items()
    }
    return {
        "problem": problem_id,
        "split": "validation",
        "kind": "pairs, all taught",
        "right": sum(r["right"] for r in rows),
        "n": len(rows),
        "answers": [list(r["said"]) for r in rows],
        "turned": [r["turned"] for r in rows],
        "first_right": len({r["item"][0] for r in rows if r["said"][0] == r["truth"][0]}),
        "second_right": second,
        "second_cold": cold,
        "taught_score": None,
        "cpu_s": spent[0],
        **({"silenced": len(silenced)} if silenced else {}),
    }


def pair_leak(arm_id, reads):
    """A4 and A4-shuf can't get more than 4 of `say.back`'s 8 pairs right: a brain that does heard its
    answer some other way, and the instrument is broken (A and B, 2026-12-28). The reason, or None."""
    from snn_data_lake.readout.taught_problems import BACK_PROBLEMS

    for r in reads or () if arm_id in ("A4", "A4-shuf") else ():
        if r["problem"] in BACK_PROBLEMS and 2 * r["right"] > r["n"]:
            return (
                f"G9_PAIR_LEAK: {arm_id}: {r['right']} of {r['n']} pairs right, at most half can be"
            )
    return None


def eret_read(brain, problem_id, seed, silenced=None):
    """The one learning-OFF read of `problem_id` through the brain's posed read path. Each read
    journals a durable `posed_problem` read event in the scratch home; it moves no weight. With
    `silenced` (unit ids) those grown units are silenced for this read alone (SC-012b)."""
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.resolve(problem_id)
    actor = brain._g9_actors[problem_id]
    if actor.reader.seed != seed:  # the read's items (a combo's held-out set) follow the seed
        raise G9RunRefused(f"G9_SEED_MISMATCH: taught on {actor.reader.seed}, read on {seed}")
    if problem.kind == "back":
        return pairs_row(brain, problem_id, silenced)
    split, kind = eret_split(problem, seed)

    picks = []

    def route(episode):
        with answer_drives(actor.reader.learner) as seen:
            answer = posed(episode)
        if episode[-1].role == "probe":
            picks.extend(seen[-1:])  # the read is worked out twice (validated, then applied)
        return answer

    def posed(episode):
        return brain.read_part_d_episode(
            problem_id,
            episode,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
            return_neutered=False,
            **({"silenced": silenced} if silenced else {}),
        )

    spent = []

    def read():  # C-COST's per-answer leg (cpu_s / n): the read alone, not the digests around it
        cpu0 = time.process_time()
        out = tp.read_split(problem, seed, split, route)
        spent.append(time.process_time() - cpu0)
        return out

    reads = learning_off(lambda: learning_digest(brain), read)
    names = actor.reader.learner.responses
    _need_run(  # no pick at all: a control that answers without the drives, and has no such score
        not picks or [given for _, given in picks] == [answer for answer, _ in reads],
        f"G9_DRIVES: {problem_id}: the drives kept are not those behind the answers",
    )
    (cpu_s,) = spent
    right = sum(answer == label for answer, label in reads)
    return {
        "problem": problem_id,
        "split": split,
        "kind": kind,
        "right": right,
        "n": len(reads),
        "answers": [answer for answer, _ in reads],
        **(
            among_taught(problem, seed, names, [d for d, _ in picks], [label for _, label in reads])
            if picks
            else {"taught_score": None}
        ),
        "cpu_s": cpu_s,
        **({"silenced": len(silenced)} if silenced else {}),
    }


def sc012b(engine_row, presized_row):
    """A5's control (SC-012b, cross-arm, C 2026-12-21): per problem, the fresh read's right count
    intact and with every kept unit silenced, for A0 (grown units) and A5 (presized units) on the
    same seed. A REPORTED contrast (PLAN-FINAL: engine against presized "gates nothing"); this pairs
    the rows and refuses an unpaired or unequal read, it decides nothing."""
    _need_run(
        engine_row.get("arm") == "A0" and presized_row.get("arm") == "A5",
        "G9_SC012B_ARMS: an A0 row and an A5 row",
    )
    _need_run(engine_row["seed"] == presized_row["seed"], "G9_SC012B_SEED: one seed")
    _need_run(engine_row["order"] == presized_row["order"], "G9_SC012B_ORDER: one order")
    for row in (engine_row, presized_row):
        _need_run(row["void"] is None, f"G9_SC012B_VOID: {row['arm']}: {row['void']}")
    out = {}
    for pid in engine_row["order"]:
        pair = []
        for row in (engine_row, presized_row):
            intact = [r for r in row["reads"] if r["problem"] == pid]
            off = [r for r in row["silenced_reads"] if r["problem"] == pid]
            _need_run(len(intact) == len(off) == 1, f"G9_SC012B_UNREAD: {pid} on {row['arm']}")
            pair.append((intact[0], off[0]))
        (a0, a0_off), (a5, a5_off) = pair
        bad = [r for r in (a0_off, a5_off) if "empty" in r or "refused" in r]
        if bad:  # named per problem, never a silent drop
            out[pid] = {"unread": [r.get("refused", "no kept units") for r in bad]}
            continue
        _need_run(
            a0_off["silenced"] == a5_off["silenced"],
            f"G9_SC012B_COUNT_MISMATCH: {pid} A0 {a0_off['silenced']} A5 {a5_off['silenced']}",
        )
        _need_run(
            a0["n"] == a5["n"] == a0_off["n"] == a5_off["n"],
            f"G9_SC012B_N_MISMATCH: {pid}",
        )
        out[pid] = {
            "silenced": a0_off["silenced"],
            "n": a0["n"],
            "a0_drop": a0["right"] - a0_off["right"],
            "a5_drop": a5["right"] - a5_off["right"],
        }
    return out


def n0_void(row):
    """N0's red (reviewer B 2026-12-23): its units must not reach an answer, so each problem read with
    them present and silenced gives the same answers. The VOID reason, or None."""
    for read, off in zip(row["reads"], row["silenced_reads"], strict=True):
        if off.get("empty"):  # it never grew: nothing to silence
            continue
        if "refused" in off or read["answers"] != off["answers"]:
            return f"G9_N0_UNITS_ANSWER: {read['problem']}: units present and silenced differ"
    return None


def signal_void(seed, signals, order=(), arm_id=None):
    """Sign-off text Q5: the return path is off, so on any non-fixture seed one read or teach that a
    return signal reached voids the row, sleep ticks and fresh reads included. The reason, or None.
    A problem that needs the return (`BACK_PROBLEMS`, alone in its home) is the one exception, and A4,
    whose return is off, is none there: its signal is a leak, on a fixture seed too."""
    from snn_data_lake.instruments.growth_campaign import RED_SEEDS
    from snn_data_lake.readout.taught_problems import BACK_PROBLEMS

    back = bool(set(order) & set(BACK_PROBLEMS))
    if signals and (arm_id == "A4" if back else seed not in RED_SEEDS):
        return f"G9_RETURN_SIGNAL: {signals} reads or teaches had a return signal"
    return None


def _need_run(ok, msg):
    if not ok:
        raise G9RunRefused(msg)


def _check_seed(seed):
    if seed not in SEEDS:
        raise G9RunRefused(
            f"G9_SEED_UNREGISTERED: seed {seed!r}; no seed is read before the campaign "
            "pre-registration carries it"
        )


def state_binding(brain):
    """What the fresh process must boot back to before its read: the learning digest and every
    posed actor's own pool (the posed read runs on it, not on `brain.reservoir`)."""
    pools = {}
    for pid, actor in sorted(brain._g9_actors.items()):
        pool = actor.reader.drive._pool
        pools[pid] = [int(pool.n), int(pool.n0), int(pool.params_fingerprint()), _inputs(pool)]
    return {"learning": learning_digest(brain), "actor_pools": pools}


def _save(brain):
    """The brain's save between problems: close()'s flush sequence without the close. The chat
    learner's checkpoint and the reservoir record must write (posed actors come back from the
    journal at boot); growth, prototypes, circadian and coverage write when they changed."""
    brain._flush_growth()
    brain._flush_prototypes()
    brain._flush_circadian()
    reservoir = brain._flush_reservoir()
    brain._flush_coverage()
    if not (reservoir and brain._flush_interaction_learner()):
        raise G9RunRefused("G9_SAVE_FAILED: a checkpoint or the reservoir record was not written")


def run_row(order, arm, *, seed=0, timeout=1200, twins=()):
    """E-RET for one arm and seed. `arm.teach(brain, pid)` teaches one problem (solved or paused at
    its budget) and `arm.sleep(brain)` is its sleep; the driver saves after each. Returns the row:
    the width row at birth and after every sleep (every posed actor's pool is checked too), the
    saved binding, the fresh process's VOID reason (or None) and its reads, first problem first.
    `twins`: read-only controls of A0 (A9, A0-shuf), read last from the same saved brain (`twin_reads`)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import G9_BLOCK
    from snn_data_lake.instruments.g9_arms import CONTROL_MODULES
    from snn_data_lake.instruments.growth_confirm import return_signals
    from snn_data_lake.substrate import home

    _check_seed(seed)
    _need_run(
        not twins or getattr(arm, "id", None) == "A0" and set(twins) <= set(CONTROL_MODULES),
        f"G9_TWIN_OF_A0: {twins!r} are read from A0's saved brain only, each a named control",
    )
    order = tuple(order)
    if not order or len(set(order)) != len(order):
        raise G9RunRefused(f"G9_ORDER: a registered order of distinct problems, got {order!r}")
    with home.throwaway_home() as private, return_signals() as signals:
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            widths = [pool_width_row(brain.reservoir)]
            if seed >= G9_BLOCK[0]:  # its seeds hold a limited count of batches
                arm.check_batches(brain, order)
            for pid in order:
                arm.teach(brain, pid)
                arm.sleep(brain)
                _save(brain)
                widths.append(pool_width_row(brain.reservoir))
                for actor in brain._g9_actors.values():
                    pool_width_row(actor.reader.drive._pool)
            saved = {**pool_binding(brain), **state_binding(brain)}
        except Exception as e:
            if _disk_full(private):
                raise G9StoppedOutside(f"disk full: {type(e).__name__}: {e}") from e
            raise
        finally:
            brain.close()
        env = dict(os.environ, NORD_HOME=str(private), NORD_PERSIST="1", SNDL_LIVE_HOME_GUARD="1")
        child = [sys.executable, "-B", "-X", "utf8", "-m", MODULE, "--read", ",".join(order)]
        child += ["--seed", str(seed), "--saved", json.dumps(saved)]
        silence = {
            t["problem"]: t["unit_ids"] for t in getattr(arm, "taught", ()) if t.get("unit_ids")
        }
        child += ["--silence", json.dumps(silence)]
        if getattr(arm, "control", None) is not None:  # its switch is set again in the child
            child += ["--control", f"{CONTROL_MODULES[arm.id]}:{arm.id}"]
        if twins:
            child += ["--twins", ",".join(f"{CONTROL_MODULES[t]}:{t}" for t in twins)]
        try:
            done = subprocess.run(
                child, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout
            )
        except subprocess.TimeoutExpired as e:
            # the seed's own failure: a read takes seconds, and no one can say from here why it hung
            raise G9RunRefused(f"G9_FRESH_READ_FAILED: timeout after {timeout} s") from e
        full = _disk_full(private)
    why = "disk full" if full else _stopped_outside(done.returncode, done.stderr.decode())
    if why is not None:
        raise G9StoppedOutside(f"{why}: the fresh process ended with rc {done.returncode}")
    lines = [ln for ln in done.stdout.decode().splitlines() if ln.startswith(ROW_PREFIX)]
    if done.returncode != 0 or len(lines) != 1:
        raise G9RunRefused(
            f"G9_FRESH_READ_FAILED: rc {done.returncode}, {len(lines)} rows; "
            f"stderr tail {done.stderr.decode()[-400:]!r}"
        )
    fresh = json.loads(lines[0][len(ROW_PREFIX) :])
    if getattr(arm, "id", None) in ("N0", "N0R") and fresh["void"] is None:
        fresh["void"] = n0_void(fresh)
    fresh["return_signals"] += signals[0]
    arm_id, signals = getattr(arm, "id", None), fresh["return_signals"]
    fresh["void"] = fresh["void"] or signal_void(seed, signals, order, arm_id)
    fresh["void"] = fresh["void"] or pair_leak(arm_id, fresh["reads"])
    return {
        "seed": seed,
        "arm": getattr(arm, "id", None),
        "order": list(order),
        "widths": widths,
        "saved": saved,
        **fresh,
    }


def fresh_read(order, seed, saved, silence=None, control=None, twins=()):
    """The fresh-process half: boot the saved scratch brain, check (a) and the booted state, read
    every problem once in the registered order with (b) (the first is E-RET's headline), close. A
    control arm's own read switch (`g9_arms.Control.read`) is on for every read. Each of `twins` then
    reads every problem under its own switch, which must leave the brain as it was."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments.g9_arms import control_of
    from snn_data_lake.substrate import home

    _check_seed(seed)
    home.require_isolated_home()
    brain = make_brain(seed=seed, persist=True)
    try:
        width = pool_width_row(brain.reservoir)
        void = None if brain._r2_fault is None else f"E_RET_VOID_R2: {brain._r2_fault}"
        void = void or eret_pool_void({k: saved[k] for k in ("n", "params", "inputs")}, brain)
        if void is None:
            booted = state_binding(brain)
            if booted != {k: saved[k] for k in booted}:
                void = f"E_RET_VOID_STATE: saved {saved}, booted {booted} (regrowth or teaching)"
        switch = None if control is None else control_of(*control.split(":")).read

        def read(*args):
            with contextlib.nullcontext() if switch is None else switch(brain):
                return eret_read(brain, *args)

        reads = None if void is not None else [read(pid, seed) for pid in order]
        # SC-012b: after every intact read (the headline stays the first), each problem with kept
        # units is read again with all of them silenced
        silence = silence or {}
        off = None
        if void is None:
            off = []
            for p in order:
                if not silence.get(p):
                    off.append({"problem": p, "empty": True})
                    continue
                try:  # a refused silenced read is recorded; it never voids the intact headline
                    off.append(read(p, seed, silence[p]))
                except (ValueError, RuntimeError) as e:
                    off.append({"problem": p, "refused": f"{type(e).__name__}: {e}"})
        row = {"fresh_width": width, "void": void, "reads": reads, "silenced_reads": off}
        for name in twins if void is None else ():
            module, twin = name.split(":")
            try:  # as a silenced read: a refusal is recorded and voids no other read
                with control_of(module, twin).read(brain) as did:
                    _need_run(type(did) is dict, f"G9_NOT_A_TWIN: {twin} has no read switch")
                    got = {"control": did, "reads": [eret_read(brain, p, seed) for p in order]}
            except (ValueError, RuntimeError) as e:
                got = {"refused": f"{type(e).__name__}: {e}"}
            _need_run(state_binding(brain) == booted, f"G9_TWIN_MOVED_A0: {twin} left A0 changed")
            row.setdefault("twin_reads", {})[twin] = got
        return row
    finally:
        brain.close()


# ---- self-check -----------------------------------------------------------------------------------


class _Planted:
    """A planted brain stand-in for (a): a pool and a restore note, nothing else."""

    def __init__(self, reservoir, note=None):
        self.reservoir, self._reservoir_restore_note = reservoir, note


def planted_checks():
    """(name, expected refusal/VOID, got) for every planted case and its clean twin."""
    from snn_data_lake.engine.brain import make_reservoir

    def refuses(fn, name):
        try:
            fn()
        except G9RunRefused as e:
            return str(e).startswith(name)
        return False

    pool = make_reservoir(0)
    checks = [
        (
            "born pool passes the width row",
            False,
            refuses(lambda: pool_width_row(pool), "G9_POOL_WIDTH_CHANGED"),
        )
    ]
    saved = pool_binding(_Planted(pool))
    checks.append(
        ("matching pool is not VOID", False, eret_pool_void(saved, _Planted(pool)) is not None)
    )
    checks.append(
        (
            "planted restore note is VOID",
            True,
            eret_pool_void(saved, _Planted(pool, "refused: fresh pool")) is not None,
        )
    )
    checks.append(
        (
            "planted params mismatch is VOID",
            True,
            eret_pool_void({**saved, "params": saved["params"] ^ 1}, _Planted(pool)) is not None,
        )
    )
    # the brain pool has an encoder: one row per join
    pool.join(1, 1, [0.0] * pool.w_in.shape[1], coin=False)
    checks.append(
        (
            "one join refuses the width row",
            True,
            refuses(lambda: pool_width_row(pool), "G9_POOL_WIDTH_CHANGED"),
        )
    )
    checks.append(
        (
            "joined pool against its born record is VOID",
            True,
            eret_pool_void(saved, _Planted(pool)) is not None,
        )
    )
    weights = [0.0]

    def teaching_read():
        weights[0] += 1.0

    def digest():
        return repr(weights)

    checks.append(
        (
            "planted teaching read refuses",
            True,
            refuses(lambda: learning_off(digest, teaching_read), "E_RET_TAUGHT"),
        )
    )
    checks.append(
        (
            "non-teaching read passes",
            False,
            refuses(lambda: learning_off(digest, lambda: None), "E_RET_TAUGHT"),
        )
    )
    checks.append(
        (
            "unregistered seed refuses",
            True,
            refuses(lambda: _check_seed(12345), "G9_SEED_UNREGISTERED"),
        )
    )

    def row(arm, right, off, k=9):  # one problem's intact and all-silenced fresh reads
        read = {"problem": "c1d", "right": right, "n": 10}
        return {
            "arm": arm,
            "seed": 9900,
            "order": ["c1d"],
            "void": None,
            "reads": [read],
            "silenced_reads": [{**read, "right": off, "silenced": k}],
        }

    paired = sc012b(row("A0", 10, 4), row("A5", 9, 9))["c1d"]
    checks += [
        ("SC-012b pairs A0 and A5", True, paired["a0_drop"] == 6 and paired["a5_drop"] == 0),
        (
            "SC-012b unequal silenced counts refuse",
            True,
            refuses(lambda: sc012b(row("A0", 10, 4), row("A5", 9, 9, 18)), "G9_SC012B_COUNT"),
        ),
        (
            "SC-012b wrong arms refuse",
            True,
            refuses(lambda: sc012b(row("A0", 10, 4), row("A7", 9, 9)), "G9_SC012B_ARMS"),
        ),
        (
            "SC-012b unread silenced problem refuses",
            True,
            refuses(
                lambda: sc012b(row("A0", 10, 4), {**row("A5", 9, 9), "silenced_reads": []}),
                "G9_SC012B_UNREAD",
            ),
        ),
        (
            "SC-012b void row refuses",
            True,
            refuses(
                lambda: sc012b(row("A0", 10, 4), {**row("A5", 9, 9), "void": "x", "reads": None}),
                "G9_SC012B_VOID",
            ),
        ),
        (
            "SC-012b void row that kept its reads refuses",
            True,
            refuses(
                lambda: sc012b({**row("A0", 10, 4), "void": "G9_RETURN_SIGNAL"}, row("A5", 9, 9)),
                "G9_SC012B_VOID: A0",
            ),
        ),
        (
            "SC-012b unequal item counts refuse",
            True,
            refuses(
                lambda: sc012b(
                    row("A0", 10, 4),
                    {**row("A5", 9, 9), "reads": [{"problem": "c1d", "right": 9, "n": 11}]},
                ),
                "G9_SC012B_N_MISMATCH",
            ),
        ),
        (
            "SC-012b names a refused silenced read per problem",
            True,
            "unread"
            in sc012b(
                row("A0", 10, 4),
                {**row("A5", 9, 9), "silenced_reads": [{"problem": "c1d", "refused": "x"}]},
            )["c1d"],
        ),
    ]
    return checks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "--read", help="fresh-process half of run_row: the registered order, comma-joined"
    )
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--saved", help="the saved pool binding (JSON)")
    ap.add_argument("--silence", default="{}", help="SC-012b: {problem: unit ids} (JSON)")
    ap.add_argument("--control", help="MODULE:ARM, whose read switch the child sets again")
    ap.add_argument("--twins", default="", help="MODULE:ARM,...: read-only twins, read last")
    a = ap.parse_args(argv)
    if a.read:
        from snn_data_lake.instruments.growth_confirm import return_signals

        with return_signals() as signals:
            row = fresh_read(
                tuple(a.read.split(",")),
                a.seed,
                json.loads(a.saved),
                json.loads(a.silence),
                a.control,
                tuple(filter(None, a.twins.split(","))),
            )
        row["return_signals"] = signals[0]
        print(ROW_PREFIX + json.dumps(row, sort_keys=True), flush=True)
        return 0
    bad, checks = 0, planted_checks()
    for name, want, got in checks:
        ok = want == got
        bad += not ok
        print(f"{'OK' if ok else 'FAIL'} {name}: refused={got} expected={want}")
    print(f"g9_recut_run self-check: {len(checks) - bad}/{len(checks)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
