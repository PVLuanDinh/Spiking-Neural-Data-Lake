r"""G10 pre-registration (DRAFT), section 3: the ENGINE BINDER for the arm runners (UNCERTIFIED, no claim).

`g10_arms.run_arm` asks a binder two things: `keep(before, after, generation)` and `cost(values, generation)`.
This binder answers both with SEALED SITTINGS (`sealed_exam.administer`: scorer, examinee and driver are three
processes) on discarded copies of the arm's home (`engine_generation.CarriedLakeEngine.exam_copy`).

A GENERATION here: boot under the values in force, wake, teach that generation's TRAIN problems through the
engine's bind and runner, sleep, close. A KEEP verdict: two copies of that closed state, one per settings; on
each the engine first runs a forked mini-generation on the NEXT generation's TRAIN problems (the same for both
sides, never a KEEP or EXAM problem), then the KEEP problems are sat. Nothing returns to the arm but the
verdict; the fork's ticks are kept in `forks` and are owed equally to every selecting arm.

PINNED HERE: one FRESH copy per problem. Each sitting gets its own copy of the state it starts from (for KEEP,
the forked copy; the engine driver makes it), so no sitting sees another's teaching and the order of the problems cannot matter. (The
other choice, one shared copy in a fixed order, is cheaper by a home copy per problem.)

WHAT A SITTING MEASURES TODAY, and no more: the examinee teaches the bare learner on the structure the brain
already has, with no growth, so B inside a sitting is a presentation cap and the compute limit that binds is the
generation's G. Every sitting row still carries `units_admitted` (T6b design sec 4, piece P; G10 N36.3), counted
by this driver from the copy's own lake after the examinee exits: today an honest 0 BY CONSTRUCTION (no grower
in the examinee; T6b NOT SHOWN; not a growth measurement), so the pilot's positive control reads NOT READABLE.
A capacity-family dense id (cap4d: the shift check, N31, N32) is refused while `T6B_SHOWN` is False.

THE KEEP RULE (both reviewers, 2026-12-05): kept iff the mean KEEP cost falls by MORE than `margin` and no
fewer KEEP problems are solved. The margin comes from the pilot's A/A read (`aa_read`: the same settings on
both sides; `aa_margin`: zero if every pair ties, else the 0.90 quantile of the absolute differences).

THE EXAM of generation g is sat at `begin(values, g)`, BEFORE decision g is written. The settings record lives
in the arm's home (`archive`), so every copy carries it; an exam sitting passes `FROM_RECORD`, and the
examinee refuses unless the copy's own record folds to exactly the values on its command line. The driver
makes the same check on the copy first, which is the red for "the copy was taken before the decision".

The score store must lie outside the engine's whole root (checked against the ROOT, not one home). A problem
id is used by one generation only, for KEEP or for EXAM, never both. Throwaway homes only: the engine and the
settings archive both refuse the live home.
"""

from __future__ import annotations

import copy
import hashlib
import hmac
import inspect
import json
import math
import os
import time
from pathlib import Path

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import g10_arms as ga
from snn_data_lake.instruments import sealed_exam as se
from snn_data_lake.readout import problem_generator_pure as pg
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

SPLIT = "validation"
SIDES = ("before", "after")
SETTINGS_FILE = "g10_settings.bin"
FROM_RECORD = "from_record"  # on an exam sitting's command line: fold the copy's record and compare
HOOK = "snn_data_lake.instruments.g10_engine_binder:apply_recorded"
#: T6b design sec 4 P5 (G10 N36): growth inside a sitting is not built (piece G, G3's lane). While False, a
#: dense capacity id (pg.DENSE: cap4d) is refused for every role, and every units_admitted is 0 by construction.
T6B_SHOWN = False
LAKE = "brain_lake.bin"
#: the label every sitting row carries while T6B_SHOWN is False (T6b design r1 sec 4 P5)
BASIS_NOT_SHOWN = (
    "0 BY CONSTRUCTION (no grower in the examinee); T6b NOT SHOWN; not a growth measurement"
)

GRADIENT_CLAIM = {
    "train_pose": (
        "NOT_A_RULE",
        "Builds the keyword arguments of a cap4d TRAIN pose (seeds, schedule, scope, feed columns) and refuses by name; no weight is updated here. Declared on landing batch 4 (2026-12-22).",
    ),
}


class BinderRefused(RuntimeError):
    pass


def _mean(xs):
    return sum(xs) / len(xs)


def recorded(home):
    """The settings the record in `home` folds to (the initial rows included)."""
    return sb.fold_settings(str(Path(home) / SETTINGS_FILE))[0]


RATE = "readout.learning_rate"
#: the rate a learner holds before any harness boot: its constructor's default
CONSTRUCTOR_RATE = inspect.signature(SpikingInteractionLearner.__init__).parameters["lr"].default


def allowed_saved_rates(home, settings):
    """What the learner's SAVED rate may be at this boot (prereg 2b (a)): the record's current fold; the
    fold before its latest decision; and, on a boot whose settings come by argument (keep forks and their
    sittings), the argument's own value."""
    rows = sb.fold_settings(str(Path(home) / SETTINGS_FILE))[1]
    rates = [r["after"] for r in rows if r["name"] == RATE]
    allowed = set(rates[-1:])
    last = [r for r in rows if r["name"] == RATE][-1:]
    allowed.update(r["before"] for r in last)
    if not settings.get(FROM_RECORD) and RATE in settings:
        allowed.add(settings[RATE])
    return allowed


WITNESS = "examinee_reader_lr"  # G3 (m) examinee: its posed reader's bound rate (None when no rate is set)


def _dense(problem):
    return pg.is_generated(problem) and pg.parse(problem)[0] in pg.DENSE


def check_cap4d_menu(problem, settings):
    """N38.6 (G3 F4 condition (d), 2026-12-15): a dense capacity sitting carries only the rate and the
    chooser values, checked BEFORE the examinee starts, so a sitting that binds nothing is covered too. The
    rate must be a float: the posed door turns a bool into a float, so a bool is refused here, upstream."""
    if not _dense(problem):
        return
    off = sorted(
        k for k in settings if k not in (RATE, FROM_RECORD) and not k.startswith("selfbuild.")
    )
    if off:
        raise BinderRefused(f"SEED VOID: {problem}: settings off the cap4d menu: {off}")
    if type(settings.get(RATE)) is not float:
        raise BinderRefused(
            f"SEED VOID: {problem}: {RATE} must be a float, got {settings.get(RATE)!r}"
        )


def check_reader_rate(problem, settings, receipt, witnessed=False):
    """N38.4 witness (G3 rate-path design r1 F3, 2026-12-15). `receipt` is the EXAMINEE's own receipt (its
    stderr line), not the driver's. The bound rate must equal the rate in force exactly (both are float64
    through JSON and argv; an int, a bool or NaN refuses); with no rate in force it must be None, or absent
    before any witness was seen. A dense capacity id must carry the rate and the witness; on other ids a
    missing witness refuses once an earlier sitting of this binder carried one (no mixed examinees).
    Returns whether this receipt carried a witness."""
    rate = settings.get(RATE)
    if _dense(problem) and rate is None:
        raise BinderRefused(f"SEED VOID: {problem}: a dense capacity sitting without {RATE}")
    if WITNESS not in receipt:
        if _dense(problem) or witnessed:  # a G3 examinee always writes the key, None included
            raise BinderRefused(
                f"SEED VOID: {problem}: the receipt has no {WITNESS} (a dense id, or after a witness)"
            )
        return False
    got = receipt[WITNESS]
    if rate is None:
        ok = got is None
    else:
        ok = type(got) is float and got == rate  # an int, a bool or NaN never passes
    if not ok:
        raise BinderRefused(
            f"SEED VOID: {problem}: the examinee's reader held {got!r}, the rate in force is {rate!r}"
        )
    return True


SERVED_STATES = frozenset({"CLOSED_SERVED", "SOLVED_SERVED"})


def check_served_receipt(problem, mine):
    """N37.3a / N37.6 on a served receipt (after its job was checked): growth_evals and units_admitted
    non-negative ints, the L9 port control and the (n) label exactly, a served state."""
    for name in ("growth_evals", "units_admitted"):
        if type(mine.get(name)) is not int or mine[name] < 0:
            raise BinderRefused(f"SEED VOID: {problem}: {name} {mine.get(name)!r}")
    for name, value in (
        ("port_control", eg.SERVED_PORT_CONTROL),
        ("budget_rule", eg.FLAT_FIRST_LABEL),
    ):
        if mine.get(name) != value:
            raise BinderRefused(f"SEED VOID: {problem}: {name} {mine.get(name)!r} is not {value!r}")
    if mine.get("state") not in SERVED_STATES:
        raise BinderRefused(f"SEED VOID: {problem}: served state {mine.get('state')!r}")


#: G10 E5.10 (routing-record design r1; prereg N41 DRAFT): a read with any of these flags names no set
ROUTING_FLAGS = (
    "baseline_mismatch",
    "joint_only",
    "joint_residual",
    "joint_cancel",
    "composite",
    "no_capture",
)
ROUTING_NOT_MEASURABLE = "NOT MEASURABLE"
#: the keys every unflagged read row carries (design r1 sec 3)
ROUTING_ROW_KEYS = (
    "read",
    "units_present",
    "baseline_mismatch",
    "crossed",
    "path",
    "linked",
    "touch",
)


def routing_used(routing, window, carried):
    """E5.10 design r1 sec 2.3 / N41: the scorer's `used` for one solved EXAM sitting. `routing` is the
    row's copied receipt field; `window` the read indices of the solve window (a pure function of the
    sealed transcript and the frozen solve criterion, chosen by the caller); `carried` the grown unit
    ids the carried home held before the sitting. Returns {"status", "used", "carried", "in_sitting",
    "why", "sha256"}: status NOT MEASURABLE (never FAIL) on a missing or malformed record, a window
    read missing or flagged, a linked unit, or an empty CARRIED set ("no reused unit named")."""

    def nm(why):
        return {"status": ROUTING_NOT_MEASURABLE, "why": why, "used": None}

    if not window:
        return nm("unsolved: no solve window")
    if type(routing) is not dict or routing.get("schema") != "g10.routing.v1":
        return nm("routing missing or malformed")
    reads = routing.get("reads")
    if type(reads) is not list or any(type(r) is not dict or "read" not in r for r in reads):
        return nm("routing missing or malformed")
    if len({r["read"] for r in reads}) != len(
        reads
    ):  # N41 r1 (A3): a later row may not replace one
        return nm("routing malformed: two rows carry the same read index")
    by = {r["read"]: r for r in reads}
    used = set()
    for k in window:
        r = by.get(k)
        if r is None:
            return nm(f"read {k} has no routing row")
        flags = [f for f in ROUTING_FLAGS if r.get(f)]
        if flags or r.get("linked"):
            return nm(f"read {k}: {', '.join(flags) or 'linked units ' + str(r['linked'])}")
        # lens B fold 5 / N41 r1 (A2): a row missing any key of the schema is malformed, never read as empty
        if any(key not in r for key in ROUTING_ROW_KEYS) or type(r["touch"]) is not list:
            return nm(f"read {k}: routing row malformed")
        used |= set(r["touch"])
    carried = set(carried)
    out = {
        "used": sorted(used),
        "carried": sorted(used & carried),
        "in_sitting": sorted(used - carried),
    }
    if not out["carried"]:
        return {"status": ROUTING_NOT_MEASURABLE, "why": "no reused unit named", **out}
    out["sha256"] = _used_sha(out)
    return {"status": "NAMED", "why": None, **out}


def _used_sha(used):
    part = {k: used[k] for k in ("used", "carried", "in_sitting")}
    return hashlib.sha256(json.dumps(part, sort_keys=True).encode()).hexdigest()


def solve_window(read_ids, ends):
    """N41 r1 (A4): THE window rule, a pure function of the sealed transcript and the frozen solve
    criterion. `ends` = the sitting's epoch-end solved reads in order, `read_ids` = their routing read
    indices. Solved (`tp.solves_stably`): the last STABLE epoch-end reads, the run that met the
    criterion. Unsolved: () (no `used`)."""
    from snn_data_lake.readout import taught_problems as tp

    if len(read_ids) != len(ends):
        raise ValueError("one routing read index per epoch-end read")
    return tuple(read_ids[-tp.STABLE :]) if tp.solves_stably(list(ends)) else ()


def _logged(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        return []


def _used_key(seed, generation, problem_id):
    return {"seed": seed, "generation": generation, "problem_id": problem_id}


def log_used(path, seed, generation, problem_id, used):
    """A fold 1 / N41 r1 (A4): `used` and its sha256 are logged before any 13b re-sit runs or is scored,
    to an append-only file (one JSON line per (seed, generation, EXAM problem), fsynced) that is
    committed before re-sit code runs. N43 r1 (B3): keyed by (seed, generation, problem_id), so each
    generation's 13b read has its own entry."""
    key = _used_key(seed, generation, problem_id)
    if any(all(e.get(k) == v for k, v in key.items()) for e in _logged(path)):
        raise BinderRefused(f"ROUTING: {key} already has a logged used set")
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps({**key, **copy.deepcopy(used)}, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def require_logged_used(path, seed, generation, problem_id):
    """The 13b re-sit's first call: refused unless this (seed, generation, problem_id)'s `used` was
    logged first, NAMED, and its logged set still hashes to its logged sha256 (N41 r1 A4, N43 r1 B3)."""
    key = _used_key(seed, generation, problem_id)
    rows = [e for e in _logged(path) if all(e.get(k) == v for k, v in key.items())]
    if not rows:
        raise BinderRefused(f"ROUTING: no logged used set for {key}: the 13b re-sit is refused")
    row = rows[0]
    if row["status"] != "NAMED":
        raise BinderRefused(f"ROUTING: {key} is {row['status']}: {row['why']}")
    if _used_sha(row) != row.get("sha256"):
        raise BinderRefused(f"ROUTING: {key}: logged used set does not match its sha256")
    return row


def shuffled_twin_labels(seed, generation, problem_id, items):
    """13a SHUFFLED-TWIN (N43.2 item 3): the fixed label map of one TRAIN problem. `items` = {item id: label};
    `generation` = the generation the id was first served as TRAIN (a later re-teach keeps it). The labels in
    sorted item-id order are ONE `rng.shuffle`d list L and item i gets L[i]: label counts are unchanged. Used
    for every epoch, KEEP or REDRAW re-teach of that id; EXAM labels are never shuffled."""
    import random

    ids = sorted(items)
    labels = [items[i] for i in ids]
    random.Random(f"g10.shuffled-twin:{seed}:{generation}:{problem_id}").shuffle(labels)
    return dict(zip(ids, labels))


def twin_yoke(frozen_train, generation, train_ids):
    """13a's yoke (N43.2 item 4): per TRAIN problem of `generation`, in `train_ids` order, FROZEN's closed
    `taught` and lake `units_admitted` from its TRAIN rows (same seed). The twin teaches exactly `taught`
    episodes and grows at most `units` (fewer is recorded, never padded). A missing, repeated or malformed
    source row makes the twin generation VOID ("yoke source missing")."""
    rows = [r for r in frozen_train if r.get("generation") == generation]
    out = []
    for p in train_ids:
        mine = [r for r in rows if r.get("problem") == p]
        vals = [mine[0].get(f) for f in ("taught", "units_admitted")] if len(mine) == 1 else [None]
        if any(type(v) is not int or v < 0 for v in vals):
            return {"status": "VOID", "why": f"yoke source missing: generation {generation} {p!r}"}
        out.append({"problem": p, "taught": vals[0], "units": vals[1]})
    return {"status": "YOKED", "yoke": out}


def twin_pose(train, generation, yoke):
    """13a (N43.2 items 3, 4): `train` (a `train_pose`) with the TRAIN labels shuffled. The schedule is cut to
    FROZEN's `taught` lessons, growth reads the shuffled labels too and stops at FROZEN's units. All else,
    the admission seed included, is `train`'s. The attempt is still judged on the problem's true labels."""
    mine = {y["problem"]: y for y in yoke}

    def pose(brain, problem, seed):
        kw = dict(train(brain, problem, seed))
        schedule, y = kw["teach_schedule"], mine[problem.id]
        epochs, rest = divmod(y["taught"], len(schedule[0]))
        if rest or not 0 < epochs <= len(schedule):
            raise BinderRefused(f"13a: {problem.id}: {y['taught']} lessons are no whole epochs")
        true = {e[-1].text: e[-1].label for e in schedule[0]}
        labels = shuffled_twin_labels(seed, generation, problem.id, true)
        kw["teach_schedule"] = tuple(
            tuple((*e[:-1], e[-1]._replace(label=labels[e[-1].text])) for e in epoch)
            for epoch in schedule[:epochs]
        )
        kw["twin"] = {"labels": labels, "units": y["units"]}
        return kw

    return pose


def grown_units(home):
    """The taught problems' units a closed home carries, from its lake: born, never retired; sorted ids."""
    from snn_data_lake.growth.grower import PERCEPT_PROBLEM, TAUGHT_BIRTH_FIELDS

    _, rows = _lake_rows(home, "carried units")
    born = {
        r["unit_id"]
        for r in rows
        if r.get("kind") == "unit"
        and r.get("problem_id") != PERCEPT_PROBLEM
        and all(f in r for f in TAUGHT_BIRTH_FIELDS)
    }
    return sorted(born - {r.get("unit_id") for r in rows if r.get("kind") == "unit_retire"})


def silence_draws(pool, r, D, key):
    """13b (N43.3 item 2): D equal-count sets of `r` units from `pool` (carried grown ids not reused). If
    C(|pool|, r) <= D: every r-subset of sorted(pool), lexicographic (N41 item 4). Else repeat
    `sorted(rng.sample(pool, r))` from ONE `random.Random(key)`, keeping new sets, until D distinct sets."""
    import itertools
    import math
    import random

    pool = sorted(pool)
    if math.comb(len(pool), r) <= D:
        return [list(c) for c in itertools.combinations(pool, r)]
    rng, out = random.Random(key), []
    while len(out) < D:
        draw = sorted(rng.sample(pool, r))
        if draw not in out:
            out.append(draw)
    return out


# 13b's claim draw count (OWED, prereg 14b): set by the dated line that fixes it; the read then refuses a
# smaller D (reviewer D).
D_CLAIM = None


def silencing_resits(log, seed, generation, problem_id, start, segment, sit, D):
    """13b EQUAL-COUNT SILENCING (N41, N43.3) on one seed's EXAM problem. `start` = the state the EXAM sitting
    started from (its grown ids are `carried`); `segment(state)` its grown segment; `sit(state, units)` re-sits
    the EXAM problem on `state` with `units` as its grown segment for the whole sitting and returns
    presentations, unsolved censored at the cap. `D` is the claim's draw count (OWED, 14b; a parameter).

    Order: `require_logged_used` first; the equal-count check; every draw, before any re-sit opens; then the
    re-sits, each on its own fresh deepcopy of `start`, never chained, silenced by the grown segment's
    `active` flag (`silence_units`; a W/beta model is refused). Nothing returns to the arm. Returns the
    reused re-sit's and each draw's presentations and cost = reused minus the draws' median."""
    import statistics

    from snn_data_lake.growth.candidate_lifecycle import silence_units

    used = require_logged_used(log, seed, generation, problem_id)
    units = segment(start)
    if hasattr(units, "beta") and hasattr(units, "W"):
        raise BinderRefused(
            "13b silences by the grown-segment active flag; beta-zeroing is refused"
        )
    reused = used["carried"]
    if D_CLAIM is not None and D < D_CLAIM:
        raise BinderRefused(f"13b: D={D} is below the pre-registered D={D_CLAIM} (14b)")
    ids = {u.unit_id for u in units}
    if (
        not set(reused) <= ids
    ):  # reviewer D: a reused id that left the segment breaks the equal count
        return {
            "status": ROUTING_NOT_MEASURABLE,
            "why": "a reused unit is not in the start segment",
        }
    pool = sorted(ids - set(reused))
    if len(pool) < len(reused):
        return {"status": ROUTING_NOT_MEASURABLE, "why": "no equal-count unused set"}
    key = f"g10.silence-draw:{seed}:{generation}:{problem_id}:{used['sha256']}"
    draws = silence_draws(pool, len(reused), D, key)

    def resit(ids):
        state = copy.deepcopy(start)
        return sit(state, silence_units(segment(state), ids))

    mine, theirs = resit(reused), [resit(d) for d in draws]
    return {
        "status": "MEASURED",
        "reused": reused,
        "draws": draws,
        "presentations": {"reused": mine, "draws": theirs},
        "cost": mine - statistics.median(theirs),
    }


def pose_m_r(brain, labels, seed):
    """N37.0 condition (b) (G3 (m) vi): the m_r a G10 pose puts in a gated posed bind's factory, at the
    rate the Brain's door will stamp (`posed_reader_lr`, None = the constructor's). Every arm's pose takes
    m_r from here, so arms under the same rate carry the same m_r (parity red)."""
    from snn_data_lake.readout.posed_problem import bound_m_r

    return bound_m_r(labels, seed, brain.posed_reader_lr())


#: N39.0 (2026-12-15): the ONE served pose; the binder refuses any other (R1)
SERVED_POSE = "snn_data_lake.instruments.g10_engine_binder:served_pose"
SERVED_UNIT_ARM, SERVED_K = "BATCH9", 8  # N39.1 item 4 (CHOICE): G3's campaign default, batch 9


#: N39 R7 (G3 B4; N39.4): a cap4d problem admits at most 135 / 9 = 15 batches (N39.1 item 4), whose
#: placement seeds are the admission seed + its own batch ordinal (0-14). So the BOARD claim is [a, b) and
#: the HMAC range is [a, b - 14): every batch seed lies in the board claim.
ADMISSION_BATCHES = 15


def admission_seed(key, problem, claim):
    """N37.2 (range per N39.4): a served sitting's admission seed, lo + HMAC-SHA256(K, pid)[:8]
    (big-endian) mod (hi - lo), with [lo, hi) = [a, b - 14) for the board claim `claim` = [a, b). K is
    the run seed's key (shared by every arm, both KEEP sides and the A/A forks), never the job key."""
    lo, hi = claim[0], claim[1] - (ADMISSION_BATCHES - 1)
    mac = hmac.new(key, problem.encode("ascii"), hashlib.sha256).digest()
    return lo + int.from_bytes(mac[:8], "big") % (hi - lo)


def check_admission_claim(key, claim):
    """N37.2 + N39.4: K is 32 bytes; the board claim [a, b) lies in G3's SEED_BLOCK and holds at least
    one admission seed plus its 14 later batch seeds (b - a >= 15)."""
    from snn_data_lake.growth.growth_loop import SEED_BLOCK

    if type(key) is not bytes or len(key) != 32:
        raise BinderRefused("N37.2: the admission key K is 32 bytes")
    ok = type(claim) is tuple and len(claim) == 2 and all(type(v) is int for v in claim)
    if not ok or not SEED_BLOCK[0] <= claim[0] <= claim[1] - ADMISSION_BATCHES < SEED_BLOCK[1]:
        raise BinderRefused(
            f"N39 R7: board claim {claim!r} must be [a, b) with {SEED_BLOCK[0]} <= a, "
            f"b - a >= {ADMISSION_BATCHES} and b <= {SEED_BLOCK[1]}"
        )
    if claim[1] > SEED_BLOCK[1]:
        raise BinderRefused(f"N39 R7: board claim {claim!r} leaves SEED_BLOCK")


KEY_LINE = "N37.2 admission key sha256"  # the run log's line, written before the first sitting
STORED_LINE = "N37.2 admission key stored"  # written when K is stored: every binder of that K stops


def key_line(run_seed, key, claim, head=KEY_LINE):
    return (
        f"{head} {hashlib.sha256(key).hexdigest()} run_seed {run_seed} claim {claim[0]} {claim[1]}"
    )


def _log_lines(run_log):
    if run_log is None:
        return None
    try:
        return Path(run_log).read_text(encoding="ascii").splitlines()
    except (OSError, ValueError):  # missing, unreadable or not ascii: no line
        return None


def _append(run_log, line):
    run_log.parent.mkdir(parents=True, exist_ok=True)
    with open(run_log, "a", encoding="ascii", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


class RunAdmission:
    """N37.2 + N39.4 item 3: the admission key K of ONE run seed. K is drawn here (`secrets`), never
    chosen; its sha256 goes to the run log at once, before any binder can take K, and a run seed whose
    line is already in the log is refused (K cannot be re-chosen). Every arm's, sham's and control's
    binder of that run seed takes the same K and board claim (`binder_kw`), so KEEP sides, A/A forks
    and redraws share admission noise. K is written to the store only after the run (`store`), which
    also logs a stored line: from then on every binder holding K refuses its served sittings."""

    def __init__(self, run_seed, claim, run_log, *, _key=None):
        import secrets

        self.run_seed, self.claim, self.run_log = run_seed, claim, Path(run_log)
        key = secrets.token_bytes(32) if _key is None else _key
        check_admission_claim(key, claim)
        if _key is None:
            mine = f" run_seed {run_seed} claim "
            if any(KEY_LINE in ln and mine in ln for ln in _log_lines(self.run_log) or []):
                raise BinderRefused(
                    f"N37.2: run seed {run_seed} already has its K (never re-drawn)"
                )
            _append(self.run_log, key_line(run_seed, key, claim))
        self.key, self.stored = key, False

    @classmethod
    def replay(cls, store, run_seed, run_log):
        """The stored K of a finished run, for replay: it must match its stored sha256 and the run log's
        line; no K is ever accepted from anywhere else."""
        row = json.loads(
            (Path(store) / f"admission_key.{run_seed}.json").read_text(encoding="ascii")
        )
        key, claim = bytes.fromhex(row["key"]), tuple(row["claim"])
        lines = _log_lines(run_log) or []
        if (
            hashlib.sha256(key).hexdigest() != row["sha256"]
            or key_line(run_seed, key, claim) not in lines
        ):
            raise BinderRefused(f"N37.2: the stored K of run seed {run_seed} is not the logged one")
        me = cls(run_seed, claim, run_log, _key=key)
        me.stored = True
        return me

    declaration = None  # N40.8 item 1: the run seed's O4 declaration, once `declare` logged it
    posed = False  # set by train_pose's first pose: no declaration after any bind

    def declare(self, family, world, g_last):
        """N40.8 item 1: the run seed's O4 declaration from `pg.ids` over generations 0..g_last (g_last fixed
        pre-data by the stream's amendment), logged with its sha256 beside K's line before the first bind.
        Every arm, sham and control of the run seed shares this object, so the declaration is equal across
        them; a second, different declaration for the run seed is refused."""
        if self.posed:
            raise BinderRefused("N40.8 item 1: the declaration comes before the first TRAIN bind")
        decl = o4_declaration(family, world, g_last)
        line = declaration_line(self.run_seed, decl)
        mine = f"{DECL_LINE} run_seed {self.run_seed} "
        logged = [ln for ln in _log_lines(self.run_log) or [] if ln.startswith(mine)]
        if self.declaration is not None or logged:
            if logged != [line] or self.declaration not in (None, decl):
                raise BinderRefused(
                    f"N40.8: run seed {self.run_seed} already declared another O4 scope"
                )
        else:
            _append(self.run_log, line)
        self.declaration = decl
        return decl

    def binder_kw(self):
        if self.stored:
            raise BinderRefused("N37.2: the run is over: K was stored")
        return {
            "served_pose": SERVED_POSE,
            "admission_key": self.key,
            "admission_claim": self.claim,
            "admission_log": self.run_log,
        }

    def store(self, store):
        """After the run (for replay): K beside its sha256, once (O_EXCL), then the stored line."""
        if self.stored:
            raise BinderRefused(f"N37.2: K for run seed {self.run_seed} is already stored")
        path = Path(store) / f"admission_key.{self.run_seed}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        row = {"run_seed": self.run_seed, "claim": list(self.claim), "key": self.key.hex()}
        row["sha256"] = hashlib.sha256(self.key).hexdigest()
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL)
        except FileExistsError:
            raise BinderRefused(
                f"N37.2: K for run seed {self.run_seed} is already stored"
            ) from None
        with os.fdopen(fd, "w", encoding="ascii", newline="\n") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
        _append(self.run_log, key_line(self.run_seed, self.key, self.claim, STORED_LINE))
        self.stored = True
        return path


DECL_LINE = "N40.8 O4 declaration"  # the run log's line: run seed, sha256, the sorted JSON
#: N40.8 item 5: no scope is passed and no row runs under one until G3's owed door items are built (the
#: door's served pin at `_g9_port_join`, a birth's scope within the binding's declared scope, the door
#: refusing a scope on the live home, `check_engine_binding` refusing a dict scope without "served"), a
#: zero-column null arm is built beside every carry figure, and lenses A+B rule on the as-built code and
#: lift N40.7 item 5. Until then N40.7 item 5 stands: no carry across TRAIN ids.
N40_8_IN_USE = False
#: N40.8 item 4 + G3's corrected F5 label (2026-12-15 22:31Z): every row bound under a declaration carries it
O4_F5_LABEL = (
    "O4: carry only to ids declared and unsolved at each unit's birth; solved ids structurally unexposed; "
    "gate 10 unamended (o4-scoped-train-DESIGN-1215.md sec 4). F5: feed columns by join_law_ordinal.v1; "
    "reader features moved vs the zero arm on some fixtures, null on ii.xor->ii.twin at BRAIN_SEED "
    "(F5-NULL-CARRY, fixture-scoped; G3 lens B correction 2026-12-15 22:31Z); zero arm beside every "
    "figure; features moving is reach, not a benefit claim; no carry claim. G2 bias line (N40.5 item 8); "
    "only rung 1 readable, rate lever BLOCKED (N40.7 item 4); retention guard OFF (B7): backstop counts "
    "read zero, reported, never evidence; not_retention"
)


def o4_declaration(family, world, g_last):
    """N40.8 item 1: {"train": TRAIN ids, "served": KEEP + REDRAW + EXAM ids} of generations 0..g_last,
    from `pg.ids` (ids that fail to draw are skipped there), each sorted and unique. Never from data."""
    if type(g_last) is not int or g_last < 0:
        raise BinderRefused(f"N40.8: g_last {g_last!r} is a generation count fixed pre-data")
    train, served = set(), set()
    for g in range(g_last + 1):
        by = pg.ids(family, world, g)
        train.update(by.get("train", ()))
        for role in ("keep", "redraw", "exam"):
            served.update(by.get(role, ()))
    return {"train": sorted(train), "served": sorted(served)}


def declaration_line(run_seed, decl):
    text = json.dumps(decl, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(text.encode("ascii")).hexdigest()
    return f"{DECL_LINE} run_seed {run_seed} sha256 {digest} {text}"


def o4_scope(brain, decl):
    """N40.8 item 2: the declaration minus the ids solved on this home at this bind."""

    def unsolved(p):
        actor = brain._g9_actors.get(p)
        if actor is not None and getattr(actor, "reader", None) is None:
            raise BinderRefused(f"N40.8: actor {p!r} has no reader to read its solve from")
        return actor is None or actor.reader.solved is None

    return {k: [p for p in v if unsolved(p)] for k, v in decl.items()}


def o4_report(brain, problem_id):
    """N40.8 items 4 + 6 (R-O4-11), read before close: the pose's last taught_commit row's
    `backstop_scope_skips` (LAST ROW WINS, never a sum) and its taught_backstop rows. Reported only,
    never evidence: while B7 is open no `held` is passed and both read zero."""
    from snn_data_lake.growth import grower as gr

    rows = [r for r in brain.grower.ledger.rows() if r.get("problem_id") == problem_id]
    commits = [r for r in rows if r.get("kind") == gr.COMMIT_KIND]
    return {
        "backstop_scope_skips": commits[-1].get("backstop_scope_skips", 0) if commits else 0,
        "taught_backstop_rows": sum(r.get("kind") == gr.BACKSTOP_KIND for r in rows),
        "backstop_reading": "reported, never evidence (B7 open)",
    }


O4_NAMES = ("O4_SCOPE_", "O4_SERVED_EXCLUDED")


def o4_void(why):
    """N40.8 item 3: an O4 refusal on a TRAIN or fork bind is a SEED VOID (named), never a crash.
    Reviewer C F1 (2026-12-21): on a non-served fork the examinee's VOID reaches here as the engine's
    keep wording, "VOID seed N: generation g: O4_...": still this SEED VOID, the original text kept
    whole after the prefix so the O4 name survives. FEED_LAW_* stays a crash (a fault), either way."""
    text = str(why)
    if text.startswith(O4_NAMES):
        return f"SEED VOID: N40.8: {text}"
    if isinstance(why, eg.EngineRefused) and text.startswith("VOID seed "):
        inner = text.split(": ", 2)[-1]  # after "VOID seed N: generation g: "
        if inner.startswith(O4_NAMES):
            return f"SEED VOID: N40.8: {text}"
    return None


def logged_key(run_log, key, claim):
    """True iff the run log holds K's sha256 line for this claim and no stored line for that K."""
    lines = _log_lines(run_log)
    if lines is None:
        return False
    digest, tail = hashlib.sha256(key).hexdigest(), f" claim {claim[0]} {claim[1]}"
    if any(ln.startswith(f"{STORED_LINE} {digest} ") for ln in lines):
        return False
    return any(
        ln.startswith(f"{KEY_LINE} {digest} run_seed ") and ln.endswith(tail) for ln in lines
    )


def served_pose(brain, problem, seed, admission_seed):
    """N39 (prereg sec 28): the keywords `Grower.pose_taught` takes for a served `cap4d` sitting, equal for
    every arm, sham and control apart from the seeds. `seed` is the boot seed (the factory seed, in the
    G10 run block, B2); `admission_seed` is N37.2's HMAC value, sent by the binder beside it (B1)."""
    from snn_data_lake.readout import posed_problem as pp

    if type(admission_seed) is not int:
        raise BinderRefused("N39 B1: a served pose needs the admission seed beside the boot seed")
    family = pg.parse(problem.id)[0] if pg.is_generated(problem.id) else None
    if family not in pp.SERVED_N_CODES:
        raise BinderRefused(f"N39: {problem.id!r} is of no served family")
    return _n39_kw(
        brain,
        problem,
        seed,
        admission_seed,
        pp.SERVED_N_CODES[family],
        pp.served_teach_cap(problem.id),
    )


def _n39_kw(brain, problem, seed, admission_seed, n_codes, teach_cap):
    """N39.1 items 1, 2 (m_r), 4-7 for one pose (served or TRAIN, N40.1 item 1)."""
    from snn_data_lake.growth import grower as gr
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
    from snn_data_lake.readout import _IXN_INTENTS
    from snn_data_lake.readout import posed_problem as pp

    labels = list(_IXN_INTENTS)
    # item 4: the table's size the way pose_taught computes it, never a typed 52
    values, batch = gr.taught_values(), gr.unit_batch(SERVED_UNIT_ARM, SERVED_K)
    budget = brain.grower.ledger.budget_for(problem.id, n_codes, values)
    ret = [{"source": lab, "sign": 1, "weight": 0.0, "delay": 0} for lab in labels]
    return {
        "factory": {
            "problem_id": problem.id,
            "labels": labels,
            "seed": seed,
            "arm": "RSTDP_D",
            "population_origin": "born",
            "units": [],
            "birth_rows": [],
            "w_feed": [[] for _ in range(256)],
            "t_post_g": 15.0,
            "source_signs": dict.fromkeys(labels, 1),
            "attachments": [],
            "out_eligible": [],
            "reader_teach": pp.READER_TEACH_RULE,
            "reader_band": {
                "form": pp.READER_BAND_FORM,
                "w_max": pp.canonical_out_w_max(len(labels), seed),
            },
            "m_r": pose_m_r(brain, labels, seed),
            "teach_cap": teach_cap,
        },
        "projections": {
            str(i): {"feed": [0.0] * 256, "return": ret}
            for i in range(values.k_max * batch * int(budget // batch))
        },
        "unit_arm": SERVED_UNIT_ARM,
        "k": SERVED_K,
        "admission": gl.make_admission(
            site=gr.PERCEPT_SITE,
            centre_um=gr.PERCEPT_CENTRE_UM,
            density_per_mm2=DENSITY_ASSUMED_PER_MM2,
            seed=admission_seed,
            per_problem_ledger=brain.grower.ledger,  # B4: the problem's own batch ordinal
        ),
        "allowed_block": gl.G10_RUN_BLOCK,  # B2: the boot (factory) seed lies in the G10 run block
    }


TRAIN_EPOCHS = 400  # N40.1 item 3 (CHOICE): the schedule ends with TEACH_CAP_V1, the door's cap


def train_pose(run_admission):
    """N40 (prereg sec 29): the `pose(brain, problem, seed)` that `TaughtPose` calls for a cap4d TRAIN id
    on the arm's carried (port-on) home: N39.1's values, teach_cap_for, a 400-epoch frozen schedule, and
    the admission seed HMAC(K, pid) over the run's claim. K stays in the driver's process (N40.0)."""
    import copy

    from snn_data_lake.readout import posed_problem as pp

    ra = run_admission

    def pose(brain, problem, seed):
        if ra.stored or not logged_key(ra.run_log, ra.key, ra.claim):  # N40.5 item 5 (T6)
            raise BinderRefused("N40: a TRAIN pose needs a live, unstored K line in the run log")
        if getattr(brain, "_g9_port_mode", False) is not True:  # N40.5 item 4 (N37.6)
            raise BinderRefused("N40: a cap4d TRAIN pose runs on a port-on home only")
        if not pg.is_generated(problem.id) or pg.parse(problem.id)[0] not in pp.SERVED_N_CODES:
            raise BinderRefused(f"N40: {problem.id!r} is of no served family")
        kw = _n39_kw(
            brain,
            problem,
            seed,
            admission_seed(ra.key, problem.id, ra.claim),
            problem.n_teach_codes(seed),
            pp.teach_cap_for(problem.id, seed),
        )
        if problem.id in brain._g9_actors:  # a re-pose after a restart takes the restored factory
            kw["factory"] = copy.deepcopy(brain._g9_actors[problem.id].factory)
        kw["teach_schedule"] = tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(seed, TRAIN_EPOCHS)
        )
        kw.update(diagnosis=False, epochs=1)
        declared = any(
            ln.startswith(f"{DECL_LINE} run_seed {ra.run_seed} ")
            for ln in _log_lines(ra.run_log) or []
        )
        if ra.declaration is None and (declared or N40_8_IN_USE):
            raise BinderRefused(
                f"N40.8 item 1: run seed {ra.run_seed} poses only under its logged declaration"
            )
        ra.posed = True
        if ra.declaration is not None:  # N40.8: O4 scope + the F5 law's feed columns
            if not N40_8_IN_USE:
                raise BinderRefused(
                    "N40.8 item 5: no scope is passed until G3's door items are built and A+B lift "
                    "N40.7 item 5"
                )
            from snn_data_lake.growth import grower as gr

            # owed (reviewer D): import apply_feed_law from growth.feed_law (G3's file; agree w/ G3)
            from snn_data_lake.growth.feed_readout import apply_feed_law

            frozen = kw["factory"].get("engine_binding")
            if frozen is not None:  # a re-pose takes the frozen binding (bind refuses any drift)
                if "scope" not in frozen or "feed_law" not in frozen:
                    raise BinderRefused(
                        f"N40.8: {problem.id!r}'s restored binding predates the declaration"
                    )
                kw["scope"] = copy.deepcopy(frozen["scope"])
                # reviewer C F2 (2026-12-21): the frozen feed table and law block, never recomputed on
                # today's reservoir; the bind's check_feed_law refuses them if the pool has moved
                kw["projections"] = copy.deepcopy(frozen["projections"])
                kw["feed_law"] = copy.deepcopy(frozen["feed_law"])
            else:
                kw["scope"] = o4_scope(brain, ra.declaration)
                kw["projections"], kw["feed_law"] = apply_feed_law(
                    brain.reservoir,
                    seed,
                    problem.id,
                    gr.unit_batch(SERVED_UNIT_ARM, SERVED_K),
                    kw["projections"],
                )
        return kw

    pose.n40_train = True  # begin() checks the carry substrate only under this pose
    pose.run_admission = ra  # begin() labels a declared run's TRAIN rows
    return pose


_UNPINNED = object()  # N40.7 item 4 (a): no generation-0 port rate recorded yet


class NoCarrySubstrate(Exception):
    """N40.6 item 2: the run seed's generation-0 founder committed no unit (a seed-level outcome, never a
    SEED VOID and never a cost; the seed leaves every keep contrast and counts toward the 2-of-4 stop).
    Not a BinderRefused, so no `except BinderRefused` can score it as a SEED VOID; the binder keeps it in
    `outcome`, never in `void`."""


def carry_substrate(brain, problem):
    """N40.6 item 2: the founder `problem` holds a population with a learned half and committed units."""
    actor = brain._g9_actors.get(problem)
    pop = None if actor is None else actor.population
    return pop is not None and pop.learned is not None and len(pop.units) > 0


def population_digest(state):
    """Engine thread ask (d), 2026-12-21: sha256 over a population's saved state (GrownPopulation.state():
    units, feed, the learned half, frozen_by), canonical JSON. The binder keeps it for the generation-0
    founder as `gen0_population_digest`, so the arms of one run seed can be checked equal at generation
    0. A value JSON cannot carry refuses (TypeError), never a repr that could hide a difference."""
    text = json.dumps(state, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(text.encode()).hexdigest()


VERDICTS = "verdicts.jsonl"  # beside the scores, outside the arm's root: one line per keep verdict


def unjudged(rows, verdicts):
    """Brain-setting candidates in the record that nobody judged, or whose rejection was never written back
    (reviewer B): the candidate row is written BEFORE its keep comparison, and the fold takes every row,
    so a kill in between would put an unjudged value in force. `verdicts` maps generation -> kept. Any
    row returned here makes the SEED VOID for every arm, like a killed sitting; it is never repaired."""
    bad = []
    for i, r in enumerate(rows):
        if r["source"] in ("initial", "revert") or r["name"] in ga.CHOOSER_VALUES:
            continue
        g, later = r["generation"], rows[i + 1 :]
        reverted = any(
            x["source"] == "revert" and x["name"] == r["name"] and x["generation"] == g
            for x in later
        )
        if g not in verdicts or (not verdicts[g] and not reverted) or (verdicts[g] and reverted):
            bad.append(r)
    return bad


def apply_recorded(brain, settings):
    """The settings hook (`HOOK`), run at every boot of an arm, a fork or an examinee. With `FROM_RECORD`
    set, the values on the command line must equal what the home's own record folds to. Then the brain
    adopts the values (`Brain.adopt_harness_settings`): today one site reads them, the readout learning
    rate. A learner never booted under a harness holds its constructor's rate; the record's first row for
    the rate names that as its `before`, which is what lets the first boot pass."""
    values = {k: v for k, v in settings.items() if k != FROM_RECORD}
    unknown = sorted(set(values) - set(sb._SETTINGS))
    if unknown:
        raise BinderRefused(f"not a setting: {unknown}")
    home = os.environ["NORD_HOME"]
    if settings.get(FROM_RECORD) and recorded(home) != values:
        raise BinderRefused("the command line's settings differ from the home's own record")
    return brain.adopt_harness_settings(values, allowed_saved_rates(home, settings))


def _lake_rows(copy, what):
    """(bytes, goal-view rows) of the copy's lake by explicit path; any read failure is a named refusal.
    Cost: the whole copy lake is read, hashed and replayed, twice per sitting (fine at copy sizes)."""
    from snn_data_lake.growth.learning_progress import GoalStore

    path = Path(copy) / LAKE
    try:
        return path.read_bytes(), GoalStore(str(path)).events()
    except Exception as exc:  # noqa: BLE001 -- refused by name, never read as 0
        raise BinderRefused(f"SEED VOID: units admitted unreadable ({what}): {exc!r}") from None


def seed_void(why):
    """Reviewer C O1 (2026-12-21): the durable text of a seed-level refusal, or None. The engine's own VOID
    ("VOID seed N: ...", a crossing or an examinee's VOID in keep, a taught_refusal in the runner) keeps its
    original text after the "SEED VOID: " prefix the pilot's seed classifier reads; a SEED VOID stays as it
    is. Anything else is not seed-level (a fault, or a configuration refusal) and is None."""
    text = str(why)
    if text.startswith("SEED VOID"):
        return text
    if isinstance(why, eg.EngineRefused) and text.startswith("VOID seed "):
        return f"SEED VOID: {text}"
    return None


def close_open(engine):
    """Reviewer C L2 (2026-12-21): close a generation whose TRAIN bind or runner refused. The brain is
    closed (no sleep, no generation receipt: the generation did not run) so no boot is left open; a close
    fault is noted on the refusal being raised, never raised over it."""
    brain, engine.brain = engine.brain, None
    if brain is not None:
        brain.close()


def lake_baseline(copy):
    """The copy's lake before a sitting: (byte length, sha256 of those bytes, rows in the goal view)."""
    data, rows = _lake_rows(copy, "baseline")
    return len(data), hashlib.sha256(data).hexdigest(), len(rows)


def units_admitted(copy, problem, baseline):
    """T6b piece P: units admitted on `copy` for `problem` since `baseline` (`lake_baseline`), read by the
    driver from the copy's lake by explicit path after the examinee exited. GROSS by unit_id: births of this
    problem (never the percept problem) carrying every TAUGHT_BIRTH_FIELDS, counted up to the units the
    problem's new spend rows paid for, POOLED per problem (spend rows carry no unit or batch id): a birth no
    spend pays for is `units_unmatched`, never counted. Retirements are recorded beside as `units_retired`,
    never subtracted. This differs from the engine runner's `admitted` (len(segment) delta: NET of retired
    and rolled-back units, and not scoped to one problem on a TRAIN generation); no examinee-side delta
    exists today, and both are 0 by construction. Refuses (never 0) if the lake cannot be read, its
    pre-sitting bytes changed, a spend row's units are not a non-negative int, or a taught_refusal not
    rolled back is among the new rows (it voids the seed, as `_run_taught` does)."""
    from snn_data_lake.growth.grower import PERCEPT_PROBLEM, REFUSAL_KIND, TAUGHT_BIRTH_FIELDS

    n, sha, rows = baseline
    data, events = _lake_rows(copy, problem)
    if len(data) < n or hashlib.sha256(data[:n]).hexdigest() != sha:
        raise BinderRefused(
            f"SEED VOID: units admitted refused on {problem}: the copy's pre-sitting lake changed"
        )
    new = events[rows:]
    void = [r for r in new if r.get("kind") == REFUSAL_KIND and r.get("rolled_back") is False]
    if void:
        raise BinderRefused(f"SEED VOID: taught_refusal not rolled back in a sitting: {void[0]}")
    mine = [r for r in new if r.get("problem_id") == problem and problem != PERCEPT_PROBLEM]
    spends = [r for r in mine if r.get("kind") == "problem" and r.get("op") == "spend"]
    bad = [r for r in spends if type(r.get("units")) is not int or r["units"] < 0]
    if bad:
        raise BinderRefused(
            f"SEED VOID: units admitted refused on {problem}: a malformed spend row {bad[0]}"
        )
    born = {
        r["unit_id"]
        for r in mine
        if r.get("kind") == "unit" and all(f in r for f in TAUGHT_BIRTH_FIELDS)
    }
    counted = min(len(born), sum(r["units"] for r in spends))
    retired = {r.get("unit_id") for r in mine if r.get("kind") == "unit_retire"}
    out = {
        "units_admitted": counted,
        "units_unmatched": len(born) - counted,
        "units_retired": len(retired),
    }
    if not T6B_SHOWN:
        out["units_admitted_basis"] = BASIS_NOT_SHOWN
    return out


def aa_margin(diffs):
    """The keep margin from the pilot's A/A differences: zero if every pair ties, else their 0.90 quantile."""
    diffs = sorted(abs(d) for d in diffs)
    if not diffs:
        raise ValueError("no A/A pair was read")
    return 0.0 if diffs[-1] == 0 else diffs[math.ceil(0.9 * len(diffs)) - 1]


class EngineBinder:
    """`begin`, `keep` and `cost` for `g10_arms.run_arm` over a CARRIED `engine` whose brain is closed.

    `train_problems(g)` / `keep_problems(g)` / `exam_problems(g)` give that generation's problem ids; `cap`
    is the scorer's fixed presentation cap; `tag` names the arm and run; `initial` is written to `archive`
    (pass `str(binder.archive)` to run_arm as its lake). Rows kept: `sittings` (one per sealed sitting, with
    the driver's CPU reads), `training` (the runner's row per taught TRAIN problem), `forks` (ticks by kind
    and CPU per forked mini-generation), `decisions` (one per keep, A/A, redraw or live comparison), `prices`
    (one per generation begun: E6.1's wall, CPU, copy, hash, size and memory reads)."""

    def __init__(
        self,
        engine,
        store,
        tag,
        train_problems,
        keep_problems,
        exam_problems,
        cap,
        initial,
        margin=0.0,
        redraw_problems=None,
        judged=True,
        served_pose=None,
        admission_key=None,
        admission_claim=None,
        admission_log=None,
    ):
        if engine.mode != "CARRIED" or engine.apply_settings != HOOK:
            raise BinderRefused(f"the binder needs a CARRIED engine built with the hook {HOOK}")
        se.check_sealed(store, engine.scorer_homes())
        self.engine, self.store, self.tag, self.cap, self.margin = engine, store, tag, cap, margin
        self._problems = {
            "train": train_problems,
            "keep": keep_problems,
            "exam": exam_problems,
            "redraw": redraw_problems,
        }
        self._used, self._ran, self._exam = {}, -1, {}
        self.sittings, self.training, self.forks, self.decisions = [], [], [], []
        self.prices = []  # E6.1 PRICE (design 7 B3): one row per generation begun
        self.judged = judged  # False only for an arm whose verdicts are never applied (SHAM-RANDOM)
        # G3 (m) adopted (2026-12-15): a dense id sits SERVED with G10's pose ("module:function"); the job
        # key is random, held only by this driver, and never on the examinee's argv (only its HMAC)
        self.served_pose, self._job_key = served_pose, os.urandom(32)
        if served_pose is not None:
            from snn_data_lake.readout.posed_problem import SERVED_N_CODES, TEACH_CAP_V1

            if served_pose != SERVED_POSE:  # N39 R1, before any sitting
                raise BinderRefused(
                    f"N39 R1: the served pose is {SERVED_POSE}, not {served_pose!r}"
                )
            if cap > TEACH_CAP_V1 * SERVED_N_CODES["cap4d"]:  # N39 R4 (item 2's served_teach_cap)
                raise BinderRefused(f"N39 R4: presentation cap {cap} exceeds the served teach cap")
            check_admission_claim(admission_key, admission_claim)
            if type(initial.get(RATE)) is not float:  # N40.6 item 4: the frozen rate is a float
                raise BinderRefused(f"N40: a served binder starts at a float {RATE}")
        self._admission = (admission_key, admission_claim)
        self.initial = dict(initial)
        self._start_rate = initial.get(RATE)  # N40.6 item 4: the run seed's starting rate
        self._admission_log = admission_log
        self.growth_evals = {
            "selection": 0,
            "exam": 0,
        }  # N37.3a: guarded beside ticks, never in them
        self.void, self._witnessed = None, False  # N38.4: a witness refusal voids the seed
        self.outcome = None  # N40.6 item 2: a seed-level outcome (NO CARRY SUBSTRATE), never a VOID
        self._train_rate, self._port_rule_lr = {}, _UNPINNED  # N40.7 item 4 (a)
        self.gen0_population_digest = None  # ask (d): the founder population at gen 0 close
        self.n40_path = None  # reviewer D: set at gen 0; tells a None digest off N40 apart
        self.archive = engine.home(0) / SETTINGS_FILE
        if not sb.fold_settings(str(self.archive))[1]:
            for name, value in initial.items():
                row = {"kind": sb.SETTING_KIND, "target": name, "value": value}
                before = CONSTRUCTOR_RATE if name == RATE else value
                sb.record_setting(row, before, -1, "initial", str(self.archive))

    def _check_rates(self, role, g, settings, problem, mine):
        """N39.6 (i) as rebuilt on G3's rate lever (PR 102 431010e21, N40.7 item 4 (a)). The examinee cannot
        check this: its copy holds every generation's TRAIN actors.
        - Reader half: the rate the copy's newest TRAIN ran under (generation g's for an EXAM; the side's own
          for a fork, which trained g+1 under it). This only cross-checks the record: check_reader_rate
          already compares the witness to the rate in force, which equals that TRAIN rate by construction.
        - Port half (the real check): the return port's rate is generation 0's, fixed. It is recorded from
          the N40 founder; with no founder only generation 0's EXAM receipt may pin it (None included)."""
        trained = self._train_rate[g] if role == "exam" else settings.get(RATE)
        got = mine.get(WITNESS)
        if type(got) is not float or got != trained:
            raise BinderRefused(
                f"SEED VOID: {problem}: reader rate {got!r} is not the TRAIN rate {trained!r}"
            )
        port = mine.get("port_rule_lr")
        if self._port_rule_lr is _UNPINNED:
            if (role, g) not in (("exam", 0), ("e8", 0)):  # an E8 sitting has its own fresh home
                raise BinderRefused(
                    f"SEED VOID: {problem}: no generation-0 port rate before a {role} sitting"
                )
            self._port_rule_lr = port
        if (port is not None and type(port) is not float) or port != self._port_rule_lr:
            raise BinderRefused(
                f"SEED VOID: {problem}: port rate {port!r} is not generation 0's "
                f"{self._port_rule_lr!r}"
            )

    def _live(self):
        if self.outcome:
            raise NoCarrySubstrate(self.outcome)
        if self.void:
            raise BinderRefused(self.void)

    def _frozen(self, *values):
        """N40.6 item 4: on the cap4d port stream the rate is frozen at the run seed's; checked before
        anything runs (TRAIN binds, forks, sittings). A change is a protocol fault: SEED VOID."""
        if self.served_pose is None:
            return
        for v in values:
            if v.get(RATE) != self._start_rate:
                self.void = (
                    f"SEED VOID: N40: the rate is frozen at the run seed's {self._start_rate!r} "
                    f"on the port stream, got {v.get(RATE)!r}"
                )
                raise BinderRefused(self.void)

    def _ids(self, role, g):
        from snn_data_lake.readout.taught_problems import solo_home

        ids = list(self._problems[role](g))
        for p in ids:
            why = solo_home(
                [u for u in self._used if u != p], p
            )  # c1dw r1 fold 2: one home per run
            if why is not None:
                raise BinderRefused(why)
            if not T6B_SHOWN and pg.is_generated(p) and pg.parse(p)[0] in pg.DENSE:
                raise BinderRefused(
                    f"{p}: a dense capacity id waits on T6b (T6B_SHOWN is False, N36)"
                )
            if self._used.setdefault(p, (role, g)) != (role, g):
                raise BinderRefused(f"problem {p} was already used as {self._used[p]}")
        return ids

    def _sit(self, role, g, problem, copy, settings, raw=None, silenced=None):
        job = {
            "tag": f"{self.tag}:g{g}:{role}",
            "problem": problem,
            "seed": self.engine.seed,
            "split": SPLIT,
            "cap": self.cap,
        }
        try:  # before the examinee starts; reviewer C O2: a menu refusal in a sitting voids the seed
            check_cap4d_menu(problem, settings)
        except BinderRefused as why:
            self.void = seed_void(why) or f"SEED VOID: {why}"
            raise BinderRefused(self.void) from why
        if _dense(problem):  # N40.6 item 4: backstop; begin and _compare check before anything runs
            self._frozen(settings)
        argv = self.engine.examinee_argv(copy, settings)
        served = _dense(problem)
        if served:
            if self.served_pose is None:
                raise BinderRefused(f"{problem}: a dense capacity sitting needs a served pose")
            if not logged_key(self._admission_log, *self._admission):  # N39.4 item 3
                raise BinderRefused(f"{problem}: N37.2: no live sha256(K) line in the run log")
            digest = eg.served_job_digest(self._job_key, job)
            admit = admission_seed(self._admission[0], problem, self._admission[1])
            argv.append(
                json.dumps(
                    {
                        "problem_id": problem,
                        "job": digest,
                        "pose": self.served_pose,
                        "admission_seed": admit,  # N39 B1, beside the boot seed; K never on argv
                        **({} if silenced is None else {"silenced": silenced}),  # 13b
                    }
                )
            )
        baseline = lake_baseline(
            copy
        )  # before the examinee starts (a KEEP copy holds the fork's growth)
        raw = (
            {} if raw is None else raw
        )  # the examinee's stderr holds its own receipt (the witness)
        wall0 = time.perf_counter()
        _, receipt = se.administer(self.store, self.engine.scorer_homes(), job, argv, raw=raw)
        wall = time.perf_counter() - wall0
        mine = {}
        # a non-served VOID or crash is classified as it always was; a served one is a SEED VOID here
        if raw["returncode"] == 0 or served:
            try:
                mine = eg.examinee_result(raw["returncode"], raw["stderr"])
                if not isinstance(mine, dict):
                    raise BinderRefused(f"SEED VOID: {problem}: the examinee receipt is not a dict")
                if served:  # before anything is read from it (G3 (m) v): this driver's job
                    eg.check_served_job(self._job_key, job, mine)
                    if mine.get("admission_seed") != admit:  # N39 R5: transport, as received
                        raise BinderRefused(
                            f"SEED VOID: {problem}: admission seed {mine.get('admission_seed')!r}"
                        )
                    if mine.get("silenced") != silenced:
                        raise BinderRefused(f"SEED VOID: {problem}: another set was silenced")
                self._witnessed |= check_reader_rate(problem, settings, mine, self._witnessed)
                if served:
                    check_served_receipt(problem, mine)
                    self._check_rates(role, g, settings, problem, mine)
            except (BinderRefused, eg.EngineRefused, ValueError) as why:
                # durable for this binder: begin, keep, aa_read and cost refuse from here on
                self.void = str(why) if str(why).startswith("SEED VOID") else f"SEED VOID: {why}"
                raise BinderRefused(self.void) from why
        try:  # the examinee has exited; the copy is not gone. Reviewer C O2: durable like the rest
            grown = units_admitted(copy, problem, baseline)
        except BinderRefused as why:
            self.void = seed_void(why) or f"SEED VOID: {why}"
            raise BinderRefused(self.void) from why
        if served and mine["units_admitted"] != grown["units_admitted"] + grown["units_unmatched"]:
            # both read this copy's lake: the examinee counts every birth, piece P paid + unpaid ones
            self.void = (
                f"SEED VOID: {problem}: examinee units {mine['units_admitted']} != lake {grown}"
            )
            raise BinderRefused(self.void)
        closed = se.read_scores(self.store, {k: receipt[k] for k in ("rows", "head")})[-1]
        source = "record" if settings.get(FROM_RECORD) else "argument"
        row = dict(closed, role=role, generation=g, settings=dict(settings), settings_from=source)
        row.update({k: receipt[k] for k in receipt if k.startswith("examinee_")})
        # the driver's selection totals: counted OUTSIDE the examinee (scorer's taught count, psutil's CPU)
        row.update(
            ticks=closed["taught"] * self.engine.teach_ticks,
            cpu_s=receipt["examinee_cpu_s"],
            wall_s=wall,
        )
        if served:  # reported beside; growth_evals is never charged to B or to ticks (N37.3, G3 R8)
            kind = "exam" if role == "exam" else "selection"  # N37.3a: KEEP growth is selection
            self.growth_evals[kind] += mine["growth_evals"]
            row.update(
                growth_evals=mine["growth_evals"],
                served_state=mine.get("state"),
                served_units_admitted=mine.get("units_admitted"),
                routing=mine.get("routing"),  # G10 E5.10: copied as given; read by routing_used
                port_control=mine.get("port_control"),
                budget_rule=mine.get("budget_rule"),
            )
        row.update(grown)  # last: no scorer or examinee field can set it
        self.sittings.append(row)
        return row

    def _sit_exam(self, g, values):
        """EXAM sittings of generation g, one fresh copy each. Refuses a copy whose record does not fold to
        `values`: the copy was taken after the decision was written. A dead examinee is refused too: its row
        reads abandoned at the cap."""
        rows = []
        for p in self._ids("exam", g):
            with self.engine.exam_copy(g) as copy:
                if recorded(copy) != values:
                    raise BinderRefused(f"generation {g}: the exam copy holds a later decision")
                raw = {}
                row = self._sit("exam", g, p, copy, {FROM_RECORD: True, **values}, raw=raw)
                try:
                    eg.examinee_result(raw["returncode"], raw["stderr"])
                except eg.CrossingVoid as why:  # as in `keep`: the run's VOID, durable
                    self.void = f"SEED VOID: {p}: {why}"
                    raise BinderRefused(self.void) from why
                row.update(trained_under=dict(values), examined_under=dict(values))
                self.engine._count_sitting(row)
                rows.append(row)
        return rows

    def begin(self, values, generation):
        """Run generation `generation` under the values entering it (boot, wake, TRAIN problems, sleep,
        close), then sit its EXAM. run_arm calls this before the generation's decision is written."""
        self._live()
        if generation == self._ran:
            return
        if generation != self._ran + 1:
            raise BinderRefused(f"generation {generation} asked after generation {self._ran}")
        bad = unjudged(sb.fold_settings(str(self.archive))[1], self.verdicts())
        if bad and self.judged:
            raise BinderRefused(
                f"SEED VOID: an unjudged or unreverted candidate is in the record: {bad}"
            )
        e = self.engine
        if e.void:  # T6c: the engine found a taught_refusal row that was not rolled back
            raise BinderRefused(f"SEED VOID: taught_refusal not rolled back: {e.void}")
        self._frozen(values)  # before generation g's TRAIN binds (N40.6 item 4)
        train = self._ids("train", generation)
        n40 = isinstance(e._bind_arg, eg.TaughtPose) and getattr(
            e._bind_arg.pose, "n40_train", False
        )
        if isinstance(e._bind_arg, eg.TaughtPose) and not n40 and any(map(_dense, train)):
            raise BinderRefused("N40: a dense TRAIN id binds only under train_pose (n40_train)")
        if generation == 0:
            self.n40_path = n40
        if n40 and generation == 0 and len(train) != 1:  # N40.5 item 2: one founder per home
            raise BinderRefused(f"N40: generation 0 founds with ONE TRAIN id, got {train}")
        started, meter = (time.perf_counter(), time.process_time()), dict(e.meter)
        e.settings = {FROM_RECORD: True, **values}
        self._train_rate[generation] = values.get(RATE)
        ixn = e.make_learner()
        # T6b design sec 4: a taught pose runs on the grower's own ledger (None refused it at _run_taught)
        ledger = e.make_ledger(generation) if isinstance(e._bind_arg, eg.TaughtPose) else None
        for p in train:
            taught = ledger is not None  # a taught pose: the grower writes the home's lake
            base = lake_baseline(e.home(generation)) if taught else None  # N43.2 item 4
            try:
                row = e.runner(e.bind(ixn, e.problem_for(p), e.seed), ledger)
                row = dict(row, generation=generation, problem=p)
                if (
                    taught
                ):  # N43.2 item 4: the yoke's lake count, from the home's lake after the runner
                    row.update(units_admitted(e.home(generation), p, base))
            except BaseException as why:  # reviewer C L2 / PR 112 F3: no boot is left open
                try:
                    close_open(e)
                except Exception as exc:  # noqa: BLE001 -- noted on the refusal, never raised over it
                    why.add_note(f"close after the refusal faulted: {type(exc).__name__}: {exc}")
                # N40.8 item 3: an O4 refusal voids the seed, named; reviewer C O1: the engine's VOID
                void = (o4_void(why) or seed_void(why)) if isinstance(why, Exception) else None
                if void is None or isinstance(why, BinderRefused) and self.void == str(why):
                    raise  # not seed-level, or this binder's own durable SEED VOID already
                self.void = void
                raise BinderRefused(self.void) from why
            if n40 and e._bind_arg.pose.run_admission.declaration is not None:
                row.update(o4_report(e.brain, p), label=O4_F5_LABEL)  # read before close (R-O4-11)
            self.training.append(row)
        if generation == 0 and n40 and not carry_substrate(e.brain, train[0]):  # N40.6 item 2
            try:  # finish first: a finish fault is a SEED VOID, never masked as the outcome (D)
                e.finish()
            except Exception as exc:
                self.void = f"SEED VOID: generation 0 finish faulted: {type(exc).__name__}: {exc}"
                raise BinderRefused(self.void) from exc
            self.outcome = (
                f"NO CARRY SUBSTRATE: generation 0 founder {train[0]!r} committed no unit"
            )
            raise NoCarrySubstrate(self.outcome)
        if (
            generation == 0 and n40
        ):  # the founder's port rate, before any sitting (N40.7 item 4 (a))
            port = e.brain._g9_actors[train[0]].port
            if port is None:  # carry_substrate passed, so a learned half (and its port) exists
                raise BinderRefused(f"SEED VOID: N40: founder {train[0]!r} has no return port")
            self._port_rule_lr = float(port.factory["rule"]["lr"])
            founder = e.brain._g9_actors[train[0]].population  # before finish closes the brain
            self.gen0_population_digest = population_digest(founder.state())
        e.finish()
        trained = (time.perf_counter(), time.process_time())
        self._ran = generation
        self._exam[generation] = self._sit_exam(generation, dict(values))
        self.prices.append(self._price(generation, started, trained, meter))

    def _price(self, g, started, trained, meter):
        """E6.1 PRICE (design 7 B3) of the generation just begun; reads only, nothing here steers a run.
        TRAIN is boot, wake, the TRAIN problems, sleep and close; EXAM the sealed sittings and their copies.
        `*_cpu_s` is this process's CPU (an examinee's own is on its sitting row; the scorer's is not read).
        The home is hashed once and copied once more (`exam_copy`: one copy, two hashes, the removal)."""
        exam, e = (time.perf_counter(), time.process_time()), self.engine
        home = e.home(g)
        t0 = time.perf_counter()
        eg.home_digest(home)
        t1 = time.perf_counter()
        with e.exam_copy(g):
            pass
        t2 = time.perf_counter()
        closed = e.receipts[-1]
        refused = sum(r["steps"] for r in closed["replay_refused"])
        return {
            "generation": g,
            "train_wall_s": trained[0] - started[0],
            "train_cpu_s": trained[1] - started[1],
            "exam_wall_s": exam[0] - trained[0],
            "exam_cpu_s": exam[1] - trained[1],
            "hash_s": t1 - t0,
            "copy_and_two_hashes_s": t2 - t1,
            "home_bytes": sum(f.stat().st_size for f in home.rglob("*") if f.is_file()),
            "peak_rss": se.peak_rss(os.getpid()),  # of the process so far: never falls between arms
            "replay_asked": closed["gen_ticks"].get("replay", 0) + refused,
            **{k: e.meter[k] - meter[k] for k in meter},
        }

    def fresh_home(self, problem, values):
        """Make this binder's untaught home ready for ONE E8 sitting of `problem` at `values` (N35.1): booted,
        put to sleep and closed like any generation. Returns the sitting, to be called once. A binder that has
        run anything refuses: every E8 sitting has its own home."""
        self._live()
        if self._ran != -1 or self.sittings or self.training:
            raise BinderRefused("an E8 sitting needs a binder and a home of its own")
        self._problems["e8"] = lambda g: [problem]
        self._ids("e8", 0)
        self._frozen(values)
        e = self.engine
        e.settings = {FROM_RECORD: True, **values}
        e.make_learner()
        e.finish()
        self._ran = 0

        def sit():
            raw = {}
            with e.exam_copy(0) as copy:
                row = self._sit("e8", 0, problem, copy, {FROM_RECORD: True, **values}, raw=raw)
                # a dead examinee's row reads abandoned at the cap: refused here, never an unsolved sitting
                eg.examinee_result(raw["returncode"], raw["stderr"])
                e._count_sitting(row)
            return row

        return sit

    def twin_price(self, frozen_train):
        """13c: the seconds of ONE shuffled-twin generation, generation 0, on this binder's own unused home,
        yoked to FROZEN's TRAIN rows of the same seed. No EXAM sits and nothing is scored."""
        self._live()
        if self._ran != -1 or self.sittings or self.training:
            raise BinderRefused("13c: the twin's generation needs a binder and a home of its own")
        e = self.engine
        train = getattr(e._bind_arg, "pose", None)
        if not getattr(train, "n40_train", False):
            return {"status": "NOT RECORDED", "why": "this stream's TRAIN has no taught pose"}
        ids = self._ids("train", 0)
        got = twin_yoke(frozen_train, 0, ids)
        if got["status"] == "VOID":
            return {"status": "NOT RECORDED", "why": got["why"]}
        self._ran, rows = 0, []
        wall, cpu = time.perf_counter(), time.process_time()
        e.settings = {FROM_RECORD: True, **self.initial}
        bind = eg.TaughtPose(twin_pose(train, 0, got["yoke"])).attach(e)
        try:
            ixn, ledger = e.make_learner(), e.make_ledger(0)
            for p in ids:
                base = lake_baseline(e.home(0))
                row = e.runner(bind(ixn, e.problem_for(p), e.seed), ledger)
                rows.append({"taught": row["taught"], **units_admitted(e.home(0), p, base)})
        except BaseException:
            close_open(e)
            raise
        e.finish()
        return {
            "status": "PRICED",
            "wall_s": time.perf_counter() - wall,
            "cpu_s": time.process_time() - cpu,
            "yoke": got["yoke"],
            "rows": rows,
        }

    def silenced_price(self):
        """13c: the seconds of ONE sitting with silenced units (13b's mechanics): the newest generation's
        first EXAM problem again, on a fresh copy of the state its sitting started from, with every
        carried unit silent. Its row is dropped and nothing returns to the arm. The scorer's store keeps the
        scored sitting under the role "silenced"; nobody opens it. `ordinary`: the arm's own sitting of it."""
        self._live()
        e, g = self.engine, self._ran
        if g < 0:
            raise BinderRefused("13c: a silenced sitting needs a generation that has closed")
        problem, ids = self._problems["exam"](g)[0], grown_units(e.home(g))
        if not _dense(problem) or not ids:
            why = "carries no grown unit" if _dense(problem) else "has no served EXAM sitting"
            return {"status": "NOT RECORDED", "why": f"generation {g} {why}"}
        arms = self._exam[g][0]
        values = arms["trained_under"]
        raw, kept, evals = {}, len(self.sittings), dict(self.growth_evals)
        try:
            with e.exam_copy(g) as copy:
                if recorded(copy) != values:
                    raise BinderRefused(f"generation {g}: the exam copy holds a later decision")
                settings = {FROM_RECORD: True, **values}
                row = self._sit("silenced", g, problem, copy, settings, raw=raw, silenced=ids)
                eg.examinee_result(raw["returncode"], raw["stderr"])
        finally:
            del self.sittings[kept:]
            self.growth_evals = evals
        return {
            "status": "PRICED",
            "wall_s": row["wall_s"],
            "cpu_s": row["cpu_s"],
            "generation": g,
            "units": len(ids),
            "ordinary": {k: arms[k] for k in ("wall_s", "cpu_s")},
        }

    def _compare(self, kind, before, after, g, role="keep"):
        self._live()
        self._frozen(before, after)  # before e.keep forks g+1's TRAIN (N40.6 item 4)
        if g != self._ran:
            raise BinderRefused(f"generation {g} was not begun before its {kind} comparison")
        before, after = dict(before), dict(after)  # two objects, so the sides can be told apart
        e, sides, state = self.engine, iter(SIDES), {"copy": None, "side": None}
        scored = {s: [] for s in SIDES}

        # 2026-12-15: since e99b80a6f (C+D) the engine's keep takes the examinee's RAW (returncode, stdout,
        # stderr) from `sit` and reads it itself (VOID / crash / receipt); this sit had kept the older
        # contract (a scored row) and keep refused it. The scored rows are kept here instead; stdout was the
        # exam channel, relayed to the scorer, so none is left to hand over.
        def sit(copy, settings, problem, homes):
            if settings is not state["copy"]:  # the engine passes each side's own settings object
                state.update(copy=settings, side=next(sides))
            raw = {}
            row = self._sit(f"{kind}-{state['side']}", g, problem, copy, settings, raw=raw)
            scored[state["side"]].append(row)
            return raw["returncode"], "", raw["stderr"]

        mini, wall0 = [(p, e.seed) for p in self._ids("train", g + 1)], time.perf_counter()
        try:
            got = e.keep(g, self._ids(role, g), before, after, sit, mini=mini)
        except Exception as why:  # N40.8 item 3 (O4, named) and reviewer C O1 (the engine's VOID)
            void = o4_void(why) or seed_void(why)
            if void is None or isinstance(why, BinderRefused) and self.void == str(why):
                raise  # not seed-level, or a sitting's durable SEED VOID already (its cause kept)
            self.void = void
            raise BinderRefused(self.void) from why
        for side, fork in got["fork"].items():
            ticks = fork["receipt"]["gen_ticks"]
            row = {"generation": g, "kind": kind, "side": side, "ticks": ticks}
            self.forks.append(dict(row, cpu_s=fork["cpu_s"]))
        cost = {s: _mean([r["presentations"] for r in scored[s]]) for s in SIDES}
        solved = {s: sum(r["solved"] for r in scored[s]) for s in SIDES}
        kept = cost["before"] - cost["after"] > self.margin and solved["after"] >= solved["before"]
        row = {"generation": g, "kind": kind, "cost": cost, "solved": solved, "kept": kept}
        row["wall_s"] = time.perf_counter() - wall0  # both forks and every sitting of both sides
        self.decisions.append(row)
        return row

    def verdicts(self):
        """{generation: kept} for this arm, from the verdict file beside the scores."""
        path = Path(self.store) / VERDICTS
        lines = path.read_text(encoding="ascii").splitlines() if path.exists() else []
        rows = [json.loads(x) for x in lines]
        return {r["generation"]: r["kept"] for r in rows if r["tag"] == self.tag}

    def keep(self, before, after, generation):
        """Kept iff the mean KEEP cost falls by more than the margin and no fewer problems are solved. The
        verdict is written beside the scores before it is returned (see `unjudged`)."""
        kept = self._compare("keep", before, after, generation)["kept"]
        Path(self.store).mkdir(parents=True, exist_ok=True)
        with open(Path(self.store) / VERDICTS, "a", encoding="ascii", newline="\n") as f:
            f.write(json.dumps({"tag": self.tag, "generation": generation, "kept": kept}) + "\n")
        return kept

    def aa_read(self, values, generation):
        """Pilot only: the same settings on both sides. Returns the absolute difference in mean KEEP cost."""
        row = self._compare("aa", values, values, generation)
        return abs(row["cost"]["before"] - row["cost"]["after"])

    def redraw_read(self, before, after, generation):
        """Pilot only: the same comparison on REDRAWN KEEP problems (`redraw_problems(g)`, used nowhere
        else). Returns True if its verdict reverses the generation's keep decision; the rate of that over
        the pilot is the lock-in check's planted noise rate."""
        first = [d for d in self.decisions if d["generation"] == generation and d["kind"] == "keep"]
        if len(first) != 1:
            raise BinderRefused(f"generation {generation} has no single keep decision to redraw")
        again = self._compare("redraw", before, after, generation, role="redraw")
        return again["kept"] != first[0]["kept"]

    def live_read(self, low, high, generation):
        """Pilot only, E6.4: the same comparison between the two ends of a setting's range (`before` = low),
        on the arm's own closed state and the generation's KEEP problems. A report: no verdict is written."""
        return self._compare("live", low, high, generation)

    def cost(self, values, generation):
        """Mean presentations (unsolved censored at the cap) on the generation's EXAM, as sat at `begin`."""
        self._live()
        if generation not in self._exam:
            raise BinderRefused(f"generation {generation}'s exam was not sat before its decision")
        return _mean([r["presentations"] for r in self._exam[generation]])


def main():
    """Bare self-check (no brain): the refusals and the margin rule that need no engine process."""

    class _E:
        mode, apply_settings, root = "AMNESIC", HOOK, "."

        def scorer_homes(self):
            return (self.root,)

    args = ("t", None, None, None, 1, {})
    try:
        EngineBinder(_E(), "store", *args)
        raise AssertionError("red: an AMNESIC engine was bound")
    except BinderRefused:
        pass
    _E.mode = "CARRIED"
    try:
        EngineBinder(_E(), "./scores", *args)
        raise AssertionError("red: a score store under the engine's root was accepted")
    except se.Unsealed:
        pass
    assert aa_margin([0, 0, 0]) == 0.0 and aa_margin(range(1, 11)) == 9
    print(
        "g10_engine_binder OK: AMNESIC refused, store under the root refused, A/A margin rule (no brain)"
    )
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
