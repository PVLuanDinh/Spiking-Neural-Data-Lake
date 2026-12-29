"""G9 Brain-owned Part D reader and typed continuation.

Composes Part D's real driver/reader/producer. Existing pd_cell/read_d1 remain
the deciding rule/control path; this owner wrapper cannot choose a winning rule.
"""

import copy
import functools
import hashlib
import importlib
import itertools
import json
import marshal
import math
import re
from contextlib import contextmanager
from pathlib import Path
from weakref import WeakValueDictionary

GRADIENT_CLAIM = {
    "_relearn_ok": (
        "NOT_A_RULE",
        "Checks the fields of a journal row; it reads no error signal and moves no weight.",
    ),
    "relearn_reads": (
        "NOT_A_RULE",
        "A finished reader's held answers on its check texts beside the right ones; it moves no weight.",
    ),
    "relearn_check": (
        "NOT_A_RULE",
        "Counts a finished reader's wrong answers on its check texts; it moves no weight.",
    ),
    "_reader_learner": (
        "NOT_A_RULE",
        "T131 reader_code: constructs the posed reader's label learner (the incumbent, an E.S1 event reader or the online ridge read); it reads no error or reward and moves no weight.",
    ),
    "PosedActor._learner_mark": (
        "NOT_A_RULE",
        "Correction rule: a digest of the reader's own learner, compared before an undo; it reads the weights and writes none.",
    ),
    "consolidate_certificate": (
        "NOT_A_RULE",
        "Sleep install: computes a fresh branch K certificate (an LP over the actor's posed keys) and returns the diagnosis and record; it reads the reader's weights for digests and writes none. The write is Brain.consolidate_posed's (declared DIRECT_SOLVE).",
    ),
    "PosedActor._consolidate": (
        "NOT_A_RULE",
        "Applies the RECORDED rows of a journaled consolidate event to the reader (replay applies, never re-solves); the solve is consolidate_certificate's.",
    ),
    "PosedActor.consolidate_check": (
        "NOT_A_RULE",
        "Guard: refuses by name unless the reader is plain, unsolved, not installed and at its teach cap; changes nothing.",
    ),
    "PosedActor.stale_trace_learner": (
        "NOT_A_RULE",
        "Predicate: whether a port actor's return rows learn without the per_event trace marker; returns a bool, changes nothing.",
    ),
    "PosedActor._new_fit": (
        "NOT_A_RULE",
        "exam.v1: at the first teach of a new attempt, puts a start-weight reader in the learned one's place; reads no label or error.",
    ),
    "PosedActor._quiet": (
        "NOT_A_RULE",
        "Predicate: whether the problem was posed with the early end of an attempt; changes nothing.",
    ),
    "PosedActor._start_learner": (
        "NOT_A_RULE",
        "Constructs the reader the factory names, with its start weights, band and rate; no update.",
    ),
    "PosedActor._effect": (
        "NOT_A_RULE",
        "Typed source orchestration calls the canonical learner and return port under masks.",
    ),
    "chat_grown_deposit": (
        "LOCAL",
        "Calls canonical accumulate_causal and reward_deltas on each grown output with its own pre/post trace and scalar reward, preserving Dale sign; with the population's out_band ON, the ratchet clip caps each output at max(label band w_max, its prior magnitude).",
    ),
}


#: The arms a Brain-owned posed reader may be built with (g5-readout-variants.md D.2): the incumbent
#: RSTDP_D and the item-9 arm RSTDP_BRAIN. Every other LABEL_ARMS row is a control or a diagnostic
#: (NOTUNE, the time-shuffled arms, PRODNEUTER, BYPASS, the pool resets/neuters, any later label-shift
#: arm): a production reader built on one would learn from contaminated teaching (P8, a control is
#: never the method). Membership in LABEL_ARMS is necessary, not sufficient.
PRODUCTION_ARMS = ("RSTDP_D", "RSTDP_BRAIN")


def reservoir_fork(reservoir):
    """F32 (owner 2026-12-05 04:56Z): one posed episode's pool, a RESET fork of THE reservoir.
    copy.deepcopy keeps every parameter, grown or not (restore_reservoir would re-run the factory);
    the fork's carriers are reset (RESET won the registered probe, 92af39d4), and the live pool is
    never driven, so a posed read neither shifts the brain's ongoing state nor reaches the lake.
    The percept count is zeroed too (reset_carriers keeps it): a fork's continuation depends on
    the pool's structure alone, never on how many live ticks preceded the episode."""
    # A posed carrier saves the structure only, so the fork's continuation must depend on nothing
    # else: window 0 and form "carried" make the percept count inert (no adaptation phase, no
    # boundary crossing), and a lesion (front_end's boundary act) would shift params unjournaled.
    _need(
        reservoir.window == 0 and reservoir.form == "carried" and reservoir.lesion_record is None,
        "G9_POSED_POOL_FORM: a posed fork is a window-0 carried pool with no lesion",
    )
    fork = copy.deepcopy(reservoir)
    fork.reset_carriers()
    fork.count = 0
    fork.posed_fork = True  # every pool a posed door holds carries this tag (G9 R-ONE-POOL)
    _need(
        fork.params_fingerprint() == reservoir.params_fingerprint(),
        "the fork carries the live reservoir's parameters",
    )
    return fork


#: Posed ops that fix or change a learner's line set (readout widening law R1). A consumer checks
#: membership before emitting one. No "reopen": nothing can emit it, and a reopen on a wider pool
#: is a widened learning learner (R2, HELD).
LINE_SET_OPS = ("solved",)
#: eligibility row r1 (A+B 2026-12-06 21:42Z): the bind factory's marker for the one-trace-per-event
#: return rule, and the op that adopts it on a pre-marker port actor with no port history
TRACE_PER_EVENT = "per_event"
TRACE_OPS = ("trace",)
#: amendment (p) 13 (g3-growth-loop.md): the growth setting under which an attempt ends early, and the op
#: that uses up the rest of its lessons.
#: P3 DISPOSITION (2026-12-26): no live caller; expires with exam.v1, 2027-03-31.
QUIET_RULE = "quiet.v1"
QUIET_OPS = ("rest",)
#: CORRECTION RULE, item step (plan row G5, dated 2026-12-11; docs/handoff/g5-correction-1228/DESIGN-1228.md): a
#: teacher gives one saved text of a solved problem a new answer. `correct` is the supersede row (only the reader's
#: own weights move, by its own lesson step); `correct_held` is a correction the trial refused, kept in the journal.
#: P3 DISPOSITION (2026-12-28): no live caller (CORRECT_LIVE); expires 2027-02-28.
CORRECT_OPS = ("correct", "correct_held")
#: the rule step (docs/handoff/rule-correction-1228/DESIGN-1228-r2.md): the teacher names a case by words, and every
#: saved text of it gets the new answer in one row. Same expiry, same lock.
RULE_OPS = ("correct_rule", "correct_rule_held", "correct_rule_undo")
#: LEARNED AGAIN (docs/handoff/relearn-1228/DESIGN-1229-r7.md): a problem whose saved reader was refused at a restart was
#: taught its journaled lessons again (`relearn`), or tried and failed its check (`relearn_failed`). Records, not
#: recipes: boot never repeats the lessons. P3 DISPOSITION (2026-12-28): no live caller (RELEARN_LIVE); expires 2027-02-28.
#: `aside` (docs/handoff/set-aside-1229/DESIGN-1229-r3.md): the owner said that a lost problem no longer holds up new
#: ones (`Brain.set_aside`). No live caller either (ASIDE_LIVE); same expiry.
RELEARN_OPS = ("relearn", "relearn_failed", "aside")
#: k of the plan row: a rule change rests on at least this many saved texts with the same old and new answer
RULE_TEXTS = 3
#: of the never-taught texts outside the case, at most this share may change its answer
RULE_REST = 0.1
#: a rule is judged on at least this many never-taught texts in its case, and this many outside it
RULE_SEEN = (3, 10)
#: the most lessons on the corrected text, and the most passes over the other saved texts, in one correction
CORRECT_LESSONS, CORRECT_PASSES = 1600, 50
#: who may correct: "person:<name>" or "test:<name>". A looked-up page is no teacher until the web test has passed.
CORRECT_TEACHERS = ("person", "test")
#: kinds whose label or text differs by epoch: their first teach epoch is not what was taught
#: ("back": the same text is taught under both labels)
CORRECT_KINDS_REFUSED = ("u", "us", "if", "back")
RANK_RULE = "rank_code v1"
#: R2 live widening (docs/handoff/R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md r1, lenses A+B 2026-12-17): an
#: open reader widens by one line per join, ranked in the block form (born block, joined block). HELD
#: (READOUT-WIDENING-LAW-DESIGN-1205.md R7): while False no reader widens, and join_in_transaction
#: keeps raising JoinWaits. Back with the reviewers on 2026-12-23, as this line asked (no P9e stage-1 adoption line):
#: A and B keep the hold, to 2027-02-28. It lifts only by its own ruling, after (1) a named reader is adopted, (2) the
#: boot replays join and leave rows, with the kill test, (3) there is a rule for open readers with a `reader_code`,
#: and (4) Luan's yes to the first live join. If the adopted reader does not rank, the block form is retired.
R2_LIVE = False
#: the rank rule a learner holding a joined line is stamped with (one-way: a v5 carrier)
BLOCK_RULE = "block_rank v1"
#: the posed reader carrier of a learner in the block form; an older build refuses it by schema
OWNER_SCHEMA_V5 = "g9.part_d.owner.v5"
#: T131 posed reader code marker (design r1 2026-12-15, /mnt/project-files/t131/POSED-READER-INFORMATIVE-DESIGN-
#: R0-1215.md): a bind factory carrying `reader_code` = this reads through readout.event_code's E.S1 learner;
#: an actor without it keeps the incumbent rank reader. One-way (the bind row is the record); plain actors, and
#: the pairs.v1 group below (event.v1/raw alone: it has no unit credit and no out vote, which read the rank code).
READER_CODE_EVENT = "event.v1/raw"
#: the order-carrying code (POSED-ORDER-CODE-DESIGN-R0-1215.md r1): ticks per read by code
READER_CODE_TICKS = "event.v2/ticks2"
#: the online ridge read (ONLINE-RIDGE-READ-R1-DESIGN-1221.md r1): the pool's membrane v after the last turn;
#: started at P = I/160 (VRLS160-DESIGN-1226.md). The start before it was named event.v3/vrls and is refused
READER_CODE_VRLS = "event.v3/vrls160"
#: the longest event on which the slow quarter was read without harm (one turn is one step; PR 311)
SLOW_QUARTER_TURNS = 80
READER_CODES = {
    READER_CODE_EVENT: 1,
    READER_CODE_TICKS: 2,
    READER_CODE_VRLS: 1,
}


def _known_codes(code):
    """The refusal's list of reader codes, and the one it got. ticks4 was deleted on 2026-12-29
    (docs/handoff/readout-encoding/TICKS4-OUT-1229.md); only the build that saved such a home gives its answers back."""
    gone = (
        " (deleted; open this home with the build that saved it: its lessons stay in its journal)"
    )
    return f"only {sorted(READER_CODES)}, got {code}{gone if code == 'event.v2/ticks4' else ''}"


def is_compose(problem_id):
    """G2 2.19: a registered problem of the `compose` kind (posed ONLY as a composite over its parts)."""
    from snn_data_lake.readout import taught_problems as tp

    return getattr(tp.PROBLEMS.get(problem_id), "kind", None) == "compose"


def compose_bind_check(factory):
    """G2 2.19.7 item 3 + 2.19.8 item 1 (posed-path guards): a compose id binds only as a composite
    whose parts equal its problem's `parts`, in order; a compose id is never a composite's part."""
    from snn_data_lake.readout import taught_problems as tp

    comp = factory.get("composite")
    if is_compose(factory["problem_id"]):
        parts = getattr(tp.PROBLEMS[factory["problem_id"]], "parts", None)
        _need(
            comp is not None and parts is not None and tuple(comp["parts"]) == tuple(parts),
            "COMPOSE_COMPOSITE_ONLY: a compose problem binds only as a composite over its own parts",
        )
    _need(
        comp is None or not any(is_compose(q) for q in comp["parts"]),
        "COMPOSE_NOT_A_PART: a compose problem is never a composite's part",
    )


def _reader_learner(labels, seed, code):
    """The posed reader's label learner: the incumbent (code None), an E.S1 event reader or the online ridge read."""
    from snn_data_lake.instruments import g5_part_d_cells as cells

    if code is None:
        return cells._learner(labels, cells.PD_H, seed)
    _need(code in READER_CODES, f"reader_code: {_known_codes(code)}")
    from snn_data_lake.readout.event_code import EventCodeLearner, TickCodeLearner
    from snn_data_lake.readout.online_ridge import VrlsLearner

    cls = {
        READER_CODE_EVENT: EventCodeLearner,
        READER_CODE_TICKS: TickCodeLearner,
        READER_CODE_VRLS: VrlsLearner,
    }[code]
    return cls(list(labels), cells.PD_H * READER_CODES[code], seed=seed)


#: the `trial` of a retire on an UNSOLVED owner (retire guard, C+D 2026-12-05 20:56Z): the retire is
#: the owner's own growth step, journaled with no trial, and its row says so.
RETIRE_UNTRIALED = "untrialed: no loss defined: owner unsolved"
#: SHARED-ADMIT ROW (y) r1 (A+B 2026-12-07 08:35Z): the one-way door on an admit row that grew a
#: multi-problem port's shared population; an older build refuses the row by its field set
SHARED_ADMIT = "shared_v1"
#: gate 10 afferent recording (A+B 2026-12-06 02:29Z): every posed held read (`PosedActor.read_held`:
#: the retire guard's trial reads, `held_items`, the port's binding reads) clears the return context
#: before it reads, so it is read under the EMPTY afferent state; the digest of that state is kept on
#: the actor (`last_held_afferents`). The teaching/validation reads carry afferents across episodes.
HELD_AFFERENTS = "reset: the return context is cleared before every held read"


def afferent_digest(afferents):
    """sha256 of an afferent context ({unit_id: [(arrival, weight)]}), order-stable."""
    return hashlib.sha256(
        json.dumps({str(k): v for k, v in afferents.items()}, sort_keys=True).encode()
    ).hexdigest()


def afferent_bound(units, attachments, tau):
    """Gate 10 warm bound (A, 2026-12-06 02:44Z): the most carried return arrivals can add to each
    unit's drive at any step. Only positive-weight rows onto the unit count.

    KERNEL PREMISE (pinned by test_one_rows_arrivals_are_at_least_one_step_apart_on_real_timing):
    an arrival adds weight * exp(-dt/tau) for dt > 0 (`grown_code._psp`, peak 1); one packet per
    event, emitted at the event's start + t_post; an event lasts more than 1.0 (`_effect`'s `end`);
    so a row's successive arrivals are at least 1.0 apart and they sum to at most
    weight / (1 - exp(-1/tau)). The spacing is ONE actor's clock: on a shared population two actors'
    events could land on one row closer together (restate with a red when shared admit is lifted).
    Weights as they stand at the admission (rows that learn later are not bounded here). The rows
    are the admit's `attachments`: the port is built from exactly these (`PosedActor.__init__`,
    factory["attachments"]); a wiring hook can only drop rows, so the bound never misses one."""
    gain = 1.0 / (1.0 - math.exp(-1.0 / tau))
    return {
        u.unit_id: gain
        * sum(r["weight"] for r in attachments if r["target"] == u.unit_id and r["weight"] > 0)
        for u in units
    }


def held_silence(actors, problem_id, new, attachments):
    """Gate 10 held silence on the admission path (A+B, 2026-12-06 02:44Z). Walks only the actors
    whose population the admitted units reach; every COMPOSITE actor counts as solved here (G10 step
    3, A+B 06:12Z: a composite's held read takes the whole population's feed). Walks only the actors
    whose population the admitted units reach (the owner, and every actor sharing its population).
    Returns (refused, unsolved, bound_only): `refused` = {solved actor: unit ids that may fire on its
    taught texts under any carried afferents} (refuse when non-empty); `unsolved` = {other unsolved
    actor: unit ids that fire on its taught texts cold} (report only: interference may be transfer);
    `bound_only` = the part of `refused` that is silent cold (the bound's over-refusal, counted)."""
    owner = actors[problem_id]
    refused, unsolved, bound_only = {}, {}, {}
    for pid, actor in sorted(actors.items()):
        if actor is not owner and actor.population is not owner.population:
            continue
        # G10 step 3 (A+B 06:12Z): a composite actor is judged like a solved one, solved or not
        if actor.reader.solved is not None or "composite" in actor.factory:
            loud = actor.may_fire_on_taught(
                new, afferent_bound(new, attachments, actor.reader.learner.tau)
            )
            if loud:
                refused[pid] = loud
                cold = set(actor.fires_on_taught(new))
                if any(uid not in cold for uid in loud):
                    bound_only[pid] = [uid for uid in loud if uid not in cold]
        elif actor is not owner:
            loud = actor.fires_on_taught(new)
            if loud:
                unsolved[pid] = loud
    return refused, unsolved, bound_only


#: the sentence every retire row carries (chat leg, C+D 2026-12-05 21:00Z)
RETIRE_RECOVERY = (
    "the unit's learned out weights and feed column leave the carrier and are recoverable only by"
    " deterministic journal replay (the retire value carries only unit_id)"
)


class PosedRefused(ValueError):
    pass


POOL_RETIRED = (
    "POSED_POOL_RETIRED: a posed reader reads THE reservoir through a provider; "
    "it builds no pool of its own"
)


#: posed trial fork (design r1, A+B 2026-12-06): the ops a trial runs and a bracket re-executes;
#: an op inside a bracket carries `bracket` = the open mark's event id (membership by TAG)
TRIAL_OPS = ("teach", "read", "admit", "rest", "grant")
#: the three bracket marks; written only by the door's trial commit and the boot's abandon
BRACKET_MARKS = ("trial_commit_open", "trial_commit_close", "trial_commit_abandoned")
#: the close carries the grower's `taught_commit` row body field for field (R-CLOSE-BODY)
COMMIT_FIELDS = frozenset(
    {"problem_id", "unit_ids", "epochs", "solved", "report", "held_gained", "held_gained_then_lost"}
)


def _count(v):
    return type(v) is int and v >= 0


def _relearn_ok(value):
    """Field shapes of the two rows of `Brain.relearn_posed` and of the one of `Brain.set_aside`."""

    def sha(v):
        return type(v) is str and len(v) == 64 and all(c in "0123456789abcdef" for c in v)

    def part(v):  # [some, of all]
        return type(v) is list and len(v) == 2 and all(map(_count, v)) and v[0] <= v[1] > 0

    if value["op"] == "aside":
        return (
            set(value) == {"op", "problem_id", "said", "last", "population", "counts_for_a_claim"}
            and all(type(value[k]) is str and value[k].strip() for k in ("said", "last"))
            and sha(value["population"])
            and value["counts_for_a_claim"] is False
        )
    keys = {"op", "problem_id", "check", "attempts", "saved"}
    if "not_asked" in value:
        value = dict(value)
        away = value.pop("not_asked")
        if type(away) is not list or not all(type(p) is str for p in away):
            return False
    early = value["op"] == "relearn_failed" and "why" in value  # it ended before its check
    if value["op"] == "relearn" and "open" in value:  # an unsolved problem has passed no check yet
        value = dict(value)
        compared = value.pop(
            "open"
        )  # exams: [on record, in the journal, the last one is on record]
        if (
            type(compared) is not list
            or len(compared) != 3
            or not all(map(_count, compared[:2]))
            or type(compared[2]) is not bool
            or value.get("check", 0) is not None
        ):
            return False
        value["check"] = [0, 1]
    if early:
        value = dict(value)
        if (
            type(value.pop("why")) is not str
            or [value.get("check", 0), value.get("saved", 0)] != [None] * 2
        ):
            return False
        value |= {"check": [0, 1], "saved": [0, 1]}
    if not (
        part(value.get("check"))
        and part(value.get("saved"))
        and type(value.get("attempts")) is list
        and all(type(a) is bool for a in value["attempts"])
    ):
        return False
    if value["op"] == "relearn_failed":
        return (
            set(value) == keys | {"population", "code", "lost", "groups"}
            and all(sha(value[k]) for k in ("population", "code"))
            and type(value["lost"]) is list
            and all(map(_count, value["lost"]))
            and type(value["groups"]) is list
            and all(type(g) is str for g in value["groups"])
        )
    return (
        set(value) == keys | {"was", "reader", "saved_was", "same_as_solved", "failed_before"}
        and (value["was"] is None or sha(value["was"]))
        and sha(value["reader"])
        and (value["saved_was"] is None or _count(value["saved_was"]))
        and value["same_as_solved"] in (True, False, None)
        and _count(value["failed_before"])
    )


def _bracket_mark_ok(value):
    """Field shapes of the three marks (posed_source's exact-set rule; an older build refuses them)."""
    op, keys = value["op"], set(value)
    common = {"op", "problem_id"}
    if op == "trial_commit_open":
        d = value.get("trial_digest_masked")
        return (
            keys == common | {"n_ops", "trial_digest_masked"}
            and _count(value["n_ops"])
            and type(d) is str
            and len(d) == 64
            and all(c in "0123456789abcdef" for c in d)
        )
    tagged = type(value.get("bracket")) is str and value["bracket"]
    if op == "trial_commit_abandoned":
        return keys == common | {"bracket"} and tagged
    c = value.get("commit")

    def held(m):
        return type(m) is dict and all(
            type(k) is str and type(ids) is list and all(_count(i) for i in ids)
            for k, ids in m.items()
        )

    return (
        keys == common | {"bracket", "n_ops", "commit"}
        and tagged
        and _count(value["n_ops"])
        and type(c) is dict
        and set(c) == COMMIT_FIELDS
        and c["problem_id"] == value["problem_id"]
        and type(c["unit_ids"]) is list
        and all(_count(u) for u in c["unit_ids"])
        and _count(c["epochs"])
        and type(c["solved"]) is bool
        and type(c["report"]) is dict
        and held(c["held_gained"])
        and held(c["held_gained_then_lost"])
    )


class BracketScan:
    """The R-BRACKET pre-scan as a stepper (compose of G3 onto main, A+B ruled 2026-12-10): `step`
    takes one boot event at a time, so the strict scan's own pass can carry it (no extra lake walk);
    `result()` is `bracket_scan`'s answer. Refusals raise from `step`, exactly where the list form
    raised."""

    def __init__(self):
        self._current, self._opened, self._ended, self._closed = None, {}, set(), {}
        self._grants = []  # (event id, bracket, value) of every gift row (G10 set grant)
        self._asides = []  # (event id, value) of every row that sets a problem aside or ends that

    def step(self, event):
        if event.get("kind") != "posed_problem":
            return
        value, eid = json.loads(event["source"]), event["event_id"]
        op = value.get("op")
        if op == "trial_commit_open":
            _need(
                self._current is None,
                f"BRACKET_NESTED: {eid} opens inside open bracket {self._current}",
            )
            self._current, self._opened[eid] = eid, value["problem_id"]
        elif op in ("trial_commit_close", "trial_commit_abandoned"):
            b = value["bracket"]
            _need(
                b in self._opened
                and b not in self._ended
                and self._opened[b] == value["problem_id"],
                f"BRACKET_ORPHAN: {op} {eid} names no open bracket of its problem ({b})",
            )
            self._ended.add(b)
            if op == "trial_commit_close":
                self._closed[b] = value["commit"]
            if b == self._current:
                self._current = None
        elif "bracket" in value:
            _need(
                value["bracket"] == self._current,
                f"BRACKET_TAG: {eid} is tagged {value['bracket']} outside that bracket's open span",
            )
            if op == "grant":
                self._grants.append((eid, value["bracket"], value))
        else:
            _need(
                self._current is None,
                f"BRACKET_INCONSISTENT: untagged posed event {eid} after open bracket {self._current} "
                "with no close or abandon row",
            )
            if op in ("aside", "relearn"):
                self._asides.append((eid, value))

    def result(self):
        skip = set(self._opened) - set(self._closed)
        return skip, {b: p for b, p in self._opened.items() if b not in self._ended}, self._closed

    def grants_to(self, cursor):
        """The gifts of closed brackets up to the checkpoint's `cursor`, in journal order."""
        from snn_data_lake.readout.interaction_learning import _event_order

        return [
            value
            for eid, bracket, value in self._grants
            if bracket in self._closed and cursor is not None and _event_order(eid) <= cursor
        ]

    def asides_to(self, cursor):
        """{problem: {"said", "on"}} as of the checkpoint's `cursor` (`Brain._g9_laid_aside`)."""
        from snn_data_lake.readout.interaction_learning import _event_order

        out = {}
        for eid, value in self._asides:
            if cursor is not None and _event_order(eid) <= cursor:
                note_aside(out, value)
        return out


def note_aside(asides, value):
    """An `aside` row sets its problem aside in `asides`; a later `relearn` row ends that, and it stays listed."""
    pid = value["problem_id"]
    if value["op"] == "aside":
        asides[pid] = {"said": value["said"], "on": True}
    elif pid in asides:
        asides[pid]["on"] = False


def bracket_scan(events):
    """R-BRACKET pre-scan (fork r1 sec 3.6, 9 change 4, 12 point 1), over the whole boot event list.

    Membership is by TAG. Returns (skip, open_ids, closed): `skip` = bracket ids whose tagged ops
    replay never applies (open, or abandoned); `open_ids` = {id: problem} with no close and no
    abandon row (the boot writes their abandon row); `closed` = {id: commit body}. Refused, fail
    closed: a nested open, an orphan or repeated close/abandon, a tagged op outside its own open
    span, and an UNTAGGED posed event after an open bracket that has no close or abandon (the door
    lock makes that impossible live, so seeing it means a writer broke the lock). Chat and other
    non-posed events are never skipped, wherever they fall."""
    scan = BracketScan()
    for event in events:
        scan.step(event)
    return scan.result()


def live_read_ok(value):
    """H fold (A+B 2026-12-06): a judged read entering at the LIVE door carries read_v 2. Replay is
    not a door: a journaled pre-H read (no read_v) replays with its carried semantics."""
    return value["op"] != "read" or value.get("read_v") == 2


def _need(ok, reason):
    if not ok:
        raise PosedRefused(reason)


def _source_receipt():
    names = (
        "snn_data_lake.instruments.g5_part_d_cells",
        "snn_data_lake.instruments.g5_readout_cells",
        "snn_data_lake.readout.interaction_learning",
        "snn_data_lake.readout.event_code",  # T131 reader_code (lens C/D fold 2026-12-15)
        "snn_data_lake.readout.online_ridge",  # T131 vrls r1 (lens D H5, lens C H3)
        "snn_data_lake.readout.posed_path",  # G9 path arms (2026-12-28)
        "snn_data_lake.reservoir.recurrent_pool",
        "snn_data_lake.gates.replay_gate",
        "snn_data_lake.growth.grown_code",
        "snn_data_lake.growth.grown_feed",
        "snn_data_lake.plasticity.r_stdp",
    )
    result = {
        name: hashlib.sha256(Path(importlib.import_module(name).__file__).read_bytes()).hexdigest()
        for name in names
    }
    result[__name__] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return result


PROBE_VECTORS = 4  # frozen with carrier item 2; a change is a new carrier schema
#: 0/1 vectors in the pool's own form (T_in = 1 fired mask), one line in ten set: real inputs are
#: these, almost every line ties, and the tie order in rank_code decides the answer
PROBE_MASKS = 2
#: (problem_id, exception type) of the first UNBOUND_CAP carriers saved UNBOUND in this process;
#: tests count it. Capped so an always-on daemon cannot grow it without bound (stderr has all).
UNBOUND_SAVES = []
UNBOUND_CAP = 64


def _probe_host():
    import platform
    import sys

    return [sys.platform, platform.machine(), platform.python_version()]


def behaviour_digest(reader):
    """Carrier binding item 2: what this reader's learner DOES, hashed. Runs on a twin built by
    the factory and loaded from the learner's snapshot, never on the learner that serves. Fixed
    seeded vectors (not pool output) are encoded and driven through every label neuron, one teach
    step is applied in the arm's own form, and the drives and weights after it are read again.

    Necessary, never sufficient. Of the receipt files it exercises interaction_learning (and the
    bound reader-code module, event_code or online_ridge, if any),
    plasticity.r_stdp, g5_part_d_cells (the learner factory) and g5_readout_cells (the outcome
    values; on a producer arm the producer's factor). It does NOT exercise recurrent_pool, replay_gate,
    grown_code, grown_feed, or this file's own turn loop: a change there with these four
    unchanged reads "probe equal" (pinned by a test).

    Two limits, disclosed. The host list carries no numpy or libm version, so a library upgrade
    that moves one float gives a false G9_BEHAVIOUR_CHANGED (fails closed). The twin is built at
    PD_H (PD_H x K for an order code, by `_reader_learner`): once the learner is built wider or the reader's form changes, every save goes UNBOUND
    and every restore raises G9_PROBE_RAISED until this probe is rebuilt (readout encoding row)."""
    import random

    from snn_data_lake.instruments import g5_part_d_cells as cells
    from snn_data_lake.instruments.g5_readout_cells import PD_OUTCOME

    twin = _reader_learner(reader.labels, reader.seed, getattr(reader, "code", None))
    # PD_H for every one-tick reader (the draws are unchanged); PD_H x K for the order code
    width, k = twin.n_in, 0
    if hasattr(reader.learner, "born"):  # R2 live widening r1: the twin takes the block form too
        from snn_data_lake.readout.block_rank import adopt_block_rank, widen_learner

        k = reader.learner.n_in - reader.learner.born
        if k:
            widen_learner(twin, k)
        else:
            adopt_block_rank(twin)
    twin._restore_snapshot(reader.learner._snapshot())
    producer = copy.deepcopy(reader.producer)
    rng = random.Random(f"g9.probe.v3.{cells.PD_H}")
    vectors = [[rng.random() for _ in range(width)] for _ in range(PROBE_VECTORS)]
    vectors += [[float(rng.random() < 0.1) for _ in range(width)] for _ in range(PROBE_MASKS)]
    if k:  # joined lines' values from their own stream, so no unwidened digest moves
        jr = random.Random(f"g9.probe.v3.joined.{cells.PD_H}")
        vectors = [v + [float(jr.random() < 0.5) for _ in range(k)] for v in vectors]
    vrls = getattr(reader, "code", None) == READER_CODE_VRLS  # vrls r1: reads every vector
    if getattr(reader, "code", None) is not None and not vrls:  # the event reader: fired masks only
        vectors = vectors[PROBE_VECTORS:]
    out = []

    def read():
        for v in vectors:
            code = twin.encode(v)
            out.append([-1.0 if t is None else float(t) for t in code])
            if vrls:  # its own scores (no label neuron drives this reader) and the answer its
                # rule picks from them, so an edited answer rule is a changed behaviour (lens D D1)
                drives = twin._label_drives(code)
                out.append([float(x) for x in drives])
                out.append(twin._pick(drives))
            else:
                out.append([float(twin._drive(n, code)) for n in twin.neurons])
        if vrls:  # every taught label below the untaught ones' 0: no probe vector need reach it
            out.append(twin._pick([-1.0 if c else 0.0 for c in twin._vrls["taught"]]))

    read()
    # two teach steps, never chosen by the twin's own answer: the first on a continuous vector,
    # the second on a pool-form mask. "One per outcome (right, wrong)" is exact for the producer
    # and bypass arms only; the label-taught arms take two fixed labels, and NOTUNE takes none.
    # POSED-READER RULE row (A+B 09:28Z fold 3): this probe GATES restores (G9_BEHAVIOUR_CHANGED), so a
    # reader bound with label_margin_v1 is probed in its own form, the label step (its producer is
    # never invoked); every other reader keeps the arm's form, so no saved digest moves
    label_form = getattr(reader, "rule", None) in (READER_TEACH_RULE, READER_TEACH_PA1)
    for i, (outcome, vector) in enumerate(zip(PD_OUTCOME, (vectors[0], vectors[-1]), strict=True)):
        feedback = reader.labels[i % len(reader.labels)]
        if producer is not None and not label_form:
            feedback = float(producer.factor(f"g9.probe.{i}", outcome))
        elif reader.arm == "RSTDP_BYPASS":
            feedback = float(outcome)
        if reader.arm != "RSTDP_NOTUNE":
            twin._g9_neuron_mask = [True] * len(twin.neurons)
            twin.interact(vector, feedback, _record=False)
    read()
    out.append([[float(w) for w in n.w] for n in twin.neurons])
    if vrls:  # the solve's whole state after the two teaches, in a fixed key order (a restored
        # block's dict order is the saved file's, so the dict itself is never dumped)
        keys = ("taught", "mean", "m2", "p", "w", "since")  # `since`: a widened reader only
        out.append([twin._vrls[k] for k in keys if k in twin._vrls])
    return hashlib.sha256(json.dumps(out, separators=(",", ":")).encode()).hexdigest()


class OwnedPartDReader:
    """An actual Brain-owned Part D label reader; no second neural rule or encoder.

    The caller supplies the already registered label order, recording seed and
    Problem. No episodes or scientific schedule are drawn here. Mutable PC/SOM/
    DELTA comparators stay in pd_cell until their OWN full carriers are provided.
    """

    def __init__(self, problem, labels, seed, arm, reservoir_of, code=None):
        from snn_data_lake.instruments import g5_part_d_cells as cells
        from snn_data_lake.instruments.g5_readout_cells import PD_POOL_MODES, BrainProducer
        from snn_data_lake.readout import taught_problems as tp
        from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool, LsmPool

        _need(tp.is_growth_problem(problem), "unknown/custom Problem factory")
        _need(
            type(seed) is int
            and type(arm) is str
            and arm in cells.LABEL_ARMS
            and arm in PRODUCTION_ARMS,
            "unknown reader seed/arm",
        )
        mode = cells.PD_MODES[arm]
        _need(
            mode in PD_POOL_MODES,
            "expansion front-end carrier unbound; use unchanged pd_cell control path",
        )
        _need(
            type(labels) in (list, tuple)
            and bool(labels)
            and all(type(x) is str for x in labels)
            and len(set(labels)) == len(labels),
            "label order must be explicit and unique",
        )
        self.problem_id, self.labels, self.seed, self.arm = problem.id, tuple(labels), seed, arm
        # THE reservoir, through a reset fork (F32). The posed door's own factory pool is
        # retired (owner ruling 2026-12-05): no provider, no reader; never a private pool.
        _need(callable(reservoir_of), POOL_RETIRED)
        _need(mode == "carry", "a reservoir fork serves the carried Part D mode only")
        self.drive = object.__new__(cells._Drive)  # no factory call (P4)
        self.drive.mode, self.drive._front = mode, None
        self.drive._pool = reservoir_fork(reservoir_of())
        # a zero-argument provider of the brain's CURRENT pool (`_restore_reservoir` swaps the
        # object), so each episode's fork is taken from the live reservoir, not a stale one
        self.reservoir_of = reservoir_of
        _need(
            self.drive._pool.unit_decay is None or code == READER_CODE_VRLS,
            f"SLOW_QUARTER_READER: {code or 'the rank reader'} has no no-harm read on the slow quarter; "
            f"only {READER_CODE_VRLS} has one",
        )
        _need(
            isinstance(self.drive._pool, (KernelLsmPool, LsmPool))
            and isinstance(self.drive._pool, KernelLsmPool),
            "noncanonical pool host",
        )
        self.code = code  # T131 reader_code marker: None = the incumbent rank reader
        self.learner = _reader_learner(self.labels, self.seed, code)
        # restores that found the reservoir's structure changed since the save (carrier design
        # note item 3): the actor resumed on a fresh reset fork instead of being refused
        self.structure_resumes = 0
        #: None, or the oldest unresolved resume: {"params": [saved, now], "input": [saved, now]}.
        #: ponytail: nothing clears it yet; the retention read that may is PR 23's, and no
        #: "solved" state exists on a posed actor here for it to gate.
        self.reread_owed = None
        #: receipt files whose hash differed at the last restore (a refusal unless the boot
        #: opted in), and what the behaviour probe said then: None, "equal" or "host changed"
        self.code_changed, self.probe = [], None
        #: restores this actor was KEPT across with a receipt file changed; saved in the carrier,
        #: so a crossing survives the next flush. A campaign driver refuses on non-zero.
        self.code_crossings = 0
        #: None while the problem is open; the line set it was solved at, once solved (R1)
        self.solved = None
        #: an open learner's joined lines, [unit_id, "live" | "left"] in join order (R2, held)
        self.joined = []
        #: an open learner's OWN units that joined (R3 owner mask: no line), in join order
        self.masked = []
        #: True only inside read_held on a staged pool copy (a join's or leave's trial read): the
        #: one place an open learner reads a pool it has not yet widened for (build review A2)
        self._staged_read = frozenset()
        self.producer = None
        #: POSED-READER RULE row: READER_TEACH_RULE when the actor's factory binds it, else None; set by
        #: PosedActor from the bind row (never saved: the bind row is the record); picks the probe form
        self.rule = None
        if arm in ("RSTDP_BRAIN", "RSTDP_BRAIN_SHUF", "RSTDP_BRAIN_PRODNEUTER"):
            self.producer = BrainProducer(seed, neutered=arm == "RSTDP_BRAIN_PRODNEUTER")

    def line_stamp(self):
        """The line set this learner ranks over (R1): its first `n_in` pool lines, the read time
        and the rank rule. While R2 is held a learner is exactly as wide as the pool it was bound
        on, so every line is a born one and the stamp is a function of the learner alone (a replay
        on a later, wider pool stamps the same set). `joined` ([unit_id, "live" | "left"] rows)
        is empty until a widened learner exists."""
        pool, n = self.drive._pool, self.born
        _need(
            pool.n >= n and not any(i in pool._joined for i in range(n)),
            "READOUT_LINE_MAP_MISMATCH: the learner's lines are not the pool's first born lines",
        )
        joined = copy.deepcopy(self.joined)
        rule = RANK_RULE if self.code is None else self.code
        stamp = {
            "born": n,
            "joined": joined,
            "t_post": float(self.learner.t_post),
            "rule": BLOCK_RULE if joined and self.code is None else rule,
        }
        if self.ticks > 1:  # order code: the born width per tick and the tick count
            stamp["ticks"] = self.ticks
        return {**stamp, "digest": _stamp_digest(stamp)}

    def widen_for_join(self, unit_id, owner, *, dry=False):
        """R2 live widening r1 (HELD while R2_LIVE is False): unit `unit_id`, grown by problem
        `owner`, joined the pool. An open learner takes one line for it in the block form (born
        lines ranked among born, joined among joined), so no old drive moves for any value of the
        new line (red W-R5). A coded reader ranks nothing and takes one zero line per tick
        (R2-CODED-READER-WIDENING-1228.md). A solved learner keeps its line set (R1): False. A problem's learner
        takes no line for its own units (R3): recorded in `masked`, False. True when a line was
        added. `dry=True` (build review A1/B1): every refusal, no change; the join site runs it on
        every open reader BEFORE its commit, so nothing can refuse after the commit."""
        from snn_data_lake.readout.block_rank import BlockRankLearner, widen_learner
        from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

        _need(R2_LIVE, "R2_HELD: live readout widening is held (R7); the join waits")
        _need(type(unit_id) is int and unit_id >= 0, "widen: a unit id")
        _need(type(owner) is str, "widen: the unit's owning problem id (its birth row)")
        if self.solved is not None:
            return False
        _need(
            all(row[0] != unit_id for row in self.joined) and unit_id not in self.masked,
            "READOUT_LINE_MAP_MISMATCH: unit already holds a line",
        )
        lr = self.learner
        _need(
            (
                getattr(lr, "CODE_RULE", None) == self.code
                if self.code is not None
                else type(lr) in (SpikingInteractionLearner, BlockRankLearner)  # identity, as adopt
                and float(lr.t_post) == float(self.born)
            )
            and lr.stack is None
            and lr.naca is None
            and lr.delta_sink is None
            and lr._syn_delta is None,
            "widen: no block-form widening for this learner's state",
        )
        if dry:
            return owner != self.problem_id
        if owner == self.problem_id:
            self.masked.append(unit_id)
            return False
        widen_learner(lr, self.ticks)
        self.joined.append([unit_id, "live"])
        return True

    def open_width_ok(self):
        """An open learner may read its pool: exactly as wide (no join yet, today's rule); or, with
        R2 live, every pool line past its born ones is one of its joined lines or a masked own unit
        (the width tripwire, build review A2: a reader that missed a widen refuses
        G9_POOL_WIDTH_CHANGED instead of reading its born prefix). Inside a staged trial read the
        only extra lines allowed are the units under trial: those in the staged copy and not in
        THE reservoir (`_staged_read`, B low 4)."""
        pool = self.drive._pool
        if pool.n == self.born and not self.joined and not self.masked:
            return True
        if not R2_LIVE:
            return False
        held = {u for u, _ in self.joined} | set(self.masked) | set(self._staged_read or ())
        return all(pool._unit_ids.get(i) in held for i in range(self.born, pool.n))

    @property
    def line_map(self):
        """None while the problem is open; once solved, one (unit_id, state) per line in order:
        (None, "live") for a born pool line, (unit_id, "live" | "left") for a joined one."""
        s = self.solved
        return s and ((None, "live"),) * s["born"] + tuple((u, state) for u, state in s["joined"])

    def check_mark_left(self, unit_id):
        """The solved stamp's rows of `unit_id`, after the check mark_left makes before it changes
        anything: a solved reader's own rows and its stamp never disagree (lens B low; an R1
        incumbent-form reader holds no own joined rows, its stamp alone is its line set). The live
        leave calls it on every reader before anything is journaled or left."""
        if self.solved is None:
            return []
        rows = [row for row in self.joined if row[0] == unit_id]
        stamped = [row for row in self.solved.get("joined", ()) if row[0] == unit_id]
        _need(
            not rows or [list(r) for r in rows] == [list(r) for r in stamped],
            f"READOUT_LINE_MAP_MISMATCH: unit {unit_id}'s joined row and the solved stamp disagree",
        )
        return stamped

    def mark_left(self, unit_id):
        """R4: mark joined line `unit_id` left (never removed). True only if it is one of this
        learner's lines; False, and nothing changes, otherwise. A solved reader's line is the
        stamp's: its own joined row and the stamp's row move together, the stamp re-digested
        (lens A low, 2026-12-21: rows are looked up before anything changes); a solved reader
        whose own row and stamp row disagree is REFUSED by name before anything changes (lens B)."""
        rows = [row for row in self.joined if row[0] == unit_id]
        if self.solved is not None:
            stamped = self.check_mark_left(unit_id)
            if not stamped:
                return False
            rows += stamped
        for row in rows:
            row[1] = "left"
        if self.solved is not None:
            stamp = {k: v for k, v in self.solved.items() if k != "digest"}
            self.solved["digest"] = _stamp_digest(stamp)
        return bool(rows)

    def state_mark(self):
        """A digest of every weight this reader's answer depends on, for a caller's retry key:
        the learner's, the solved stamp, and its actor's return port's (it shapes the feed; the
        port's running context is not a weight and is left out, so a read does not move it)."""
        port = getattr(self, "return_port", None)
        blob = json.dumps(
            [self.learner._snapshot(), self.solved, None if port is None else port.weights],
            sort_keys=True,
        )
        return hashlib.sha256(blob.encode()).hexdigest()

    @property
    def ticks(self):
        """Per-tick masks one read gives this learner: 1, or the order code's K."""
        return 1 if self.code is None else READER_CODES[self.code]

    @property
    def born(self):
        """The pool lines one tick gives this learner: the block form's `born`, else its n_in for
        every one-tick code."""
        width = getattr(self.learner, "born", self.learner.n_in)
        _need(width % self.ticks == 0, "the order code's width is born x ticks")
        return width // self.ticks

    def tick_lines(self, ticks):
        """The order code's read: each tick's features cut to the born lines (as `lines`), then
        concatenated in tick order; then each joined unit's ticks, in join order."""
        _need(len(ticks) == self.ticks, "the order code reads exactly its own tick count")
        n, cut = self.born, [self.lines(t) for t in ticks]
        born = [v for row in cut for v in row[:n]]
        return born + [row[j] for j in range(n, len(cut[0])) for row in cut]

    def lines(self, features):
        """`features` (one value per pool unit) cut to this learner's line set. A pool wider than
        the learner is read only by a SOLVED learner, over the set it was solved at; an open one
        is refused (R2, the widened learning learner, is held)."""
        n = self.born
        joined = self.joined if self.solved is None else self.solved["joined"]
        if not hasattr(self.learner, "born"):  # the incumbent form: its first n_in lines, as R1
            joined = ()
        _need(
            self.solved is not None or self.open_width_ok(),
            "G9_POOL_WIDTH_CHANGED: an open learner on a pool of another width (R2 held, or a "
            "join it was not widened for)",
        )
        if not joined:
            if len(features) != n:
                _need(
                    len(features) > n,
                    "G9_POOL_WIDTH_CHANGED: an open learner on a pool of another width (R2 held)",
                )
            return list(features[:n])
        # R2 live widening r1: born lines, then each joined unit's pool line in join order
        index = {u: i for i, u in self.drive._pool._unit_ids.items()}
        _need(
            len(features) >= n
            and all(index.get(u, len(features)) < len(features) for u, _ in joined),
            "READOUT_LINE_MAP_MISMATCH: a joined line's unit is not in the pool read",
        )
        return list(features[:n]) + [features[index[u]] for u, _ in joined]

    def state_dict(self, bind=False):
        """Canonical learner codec + the existing replay gate's kernel carrier.

        `bind=True` (the checkpoint writer only, never per event) stamps the behaviour digest.

        Parameters/encoder are fixed factory inputs in THIS slice. Transferred/
        grown pool tables require their own actual transport carrier extension.
        Never encode a CRC alone as though it contains the weights.
        """
        from snn_data_lake.readout.interaction_learning import _encode_state
        from snn_data_lake.reservoir.recurrent_pool import _crc_arrays

        pool = self.drive._pool
        _need(pool.observer is None, "external pool observer effect has no carrier")
        _need(
            self.learner.naca is None
            and self.learner.readout_zoo is None
            and self.learner.delta_sink is None,
            "optional external reader effect unbound",
        )
        # R2 live widening r1: a learner in the block form writes v5 with its line set; an older
        # build refuses v5 by schema (the one-way door). Every other learner writes v4 unchanged.
        block = hasattr(self.learner, "born") or bool(self.masked)
        v5 = (
            {
                "lines": {
                    "born": self.born,
                    "joined": copy.deepcopy(self.joined),
                    "masked": list(self.masked),
                }
            }
            if block
            else {}
        )
        return {
            # v1 is refused, not upcast: a read-only byte scan of the live lake on 2026-12-05
            # (brain_lake.bin, 3456242033 bytes, mtime 2026-10-15, opened "rb" only) found 0
            # carriers at any posed schema; the same scan found the one carrier on a scratch home.
            # v2 (file-hash equality, no behaviour field) is refused the same way.
            "schema": OWNER_SCHEMA_V5 if block else "g9.part_d.owner.v4",
            **v5,
            "source_receipt": _source_receipt(),
            "behaviour": self._bound() if bind else None,
            "problem_id": self.problem_id,
            "labels": list(self.labels),
            "seed": self.seed,
            "arm": self.arm,
            "learner": self.learner._snapshot(),
            "producer": _encode_state(self.producer),
            # The STRUCTURE the held fork was taken at, never its running state: every teach or
            # read resets the fork's carriers and a `reset` takes a fresh fork, so the running
            # state is reproducible from the structure alone (v1 saved it and refused every
            # carrier after any reservoir change).
            "pool": {
                "params_crc": pool.params_fingerprint(),
                "input_crc": _crc_arrays({"w_in": pool.w_in}),
                "host": [pool.frac_bits, pool.p_parts, pool.threads],
                "n": pool.n,
            },
            "resumes": self.structure_resumes,
            "crossings": self.code_crossings,
            "reread_owed": copy.deepcopy(self.reread_owed),
            "solved": copy.deepcopy(self.solved),
        }

    def _bound(self):
        """The behaviour binding for a checkpoint. A fault in the probe itself must not stop
        checkpointing: the carrier is written UNBOUND and said so, and an unbound carrier is
        refused at restore only if a source file changed."""
        try:
            return {"digest": behaviour_digest(self), "host": _probe_host()}
        except (MemoryError, OSError):  # a host fault is not a probe fault (reviewer C's rule)
            raise
        except Exception as exc:
            import sys

            if len(UNBOUND_SAVES) < UNBOUND_CAP:
                UNBOUND_SAVES.append((self.problem_id, type(exc).__name__))
            print(
                f"posed carrier {self.problem_id} saved UNBOUND, behaviour probe raised: "
                f"{type(exc).__name__}: {exc}",
                file=sys.stderr,
            )
            return None

    def load_state_dict(self, saved, accept_code_change=False, owner_of=None):
        """Stage whole real instances before installing any of them. A changed receipt file
        refuses by default on every home (the restore runs inside the Brain's own boot, so no
        driver check covers every entry); `accept_code_change` is the one named opt-in.
        `owner_of(unit_id)` (R2 live widening r1, W-R2): the problem that grew a unit, so an open
        learner saved before later joins widens over them in pool order at restore."""
        from snn_data_lake.readout import taught_problems as tp
        from snn_data_lake.readout.block_rank import widen_learner
        from snn_data_lake.readout.interaction_learning import _merge_state
        from snn_data_lake.reservoir.recurrent_pool import _crc_arrays

        v5 = type(saved) is dict and saved.get("schema") == OWNER_SCHEMA_V5
        _need(
            type(saved) is dict
            and set(saved)
            == ({"lines"} if v5 else set())
            | {
                "schema",
                "source_receipt",
                "behaviour",
                "problem_id",
                "labels",
                "seed",
                "arm",
                "learner",
                "producer",
                "pool",
                "resumes",
                "crossings",
                "reread_owed",
                "solved",
            },
            "malformed posed carrier",
        )
        lines = saved.get("lines")
        _need(
            not v5
            or type(lines) is dict
            and set(lines) == {"born", "joined", "masked"}
            and type(lines["born"]) is int
            and type(lines["masked"]) is list
            and all(type(u) is int for u in lines["masked"])
            and type(lines["joined"]) is list
            and all(
                type(r) is list and len(r) == 2 and type(r[0]) is int and r[1] in ("live", "left")
                for r in lines["joined"]
            )
            and len({r[0] for r in lines["joined"]}) == len(lines["joined"]),
            "malformed v5 line set",
        )
        _need(
            saved["schema"] in ("g9.part_d.owner.v4", OWNER_SCHEMA_V5)
            and (saved["problem_id"], saved["labels"], saved["seed"], saved["arm"])
            == (self.problem_id, list(self.labels), self.seed, self.arm),
            "posed factory/label identity changed",
        )
        was_files, bound = saved["source_receipt"], saved["behaviour"]
        _need(
            type(was_files) is dict
            and all(type(k) is str and type(v) is str for k, v in was_files.items())
            and (
                bound is None
                or type(bound) is dict
                and set(bound) == {"digest", "host"}
                and type(bound["digest"]) is str
                and type(bound["host"]) is list
            ),
            "malformed code binding",
        )
        now_files = _source_receipt()
        changed = sorted(
            k for k in set(was_files) | set(now_files) if was_files.get(k) != now_files.get(k)
        )
        _need(
            accept_code_change or not changed,
            f"G9_CODE_CHANGED: source files changed since the save ({', '.join(changed)})",
        )
        # an in-process rollback carries no digest and can see no code change; a disk checkpoint
        # always carries one, so stripping it is not a way past a changed file
        _need(
            bound is not None or not changed,
            "G9_CODE_CHANGED_UNBOUND: source files changed and no behaviour digest was saved",
        )
        staged = type(self)(
            tp.growth_problem(self.problem_id),
            self.labels,
            self.seed,
            self.arm,
            self.reservoir_of,
            code=self.code,
        )
        staged.rule = self.rule  # the bound rule picks the probe's form (behaviour_digest)
        staged.learner._g9_reader_band = self.learner._g9_reader_band  # band row: the probe too
        if v5:  # the block form, as wide as it was saved, before its weights are restored
            _need(lines["born"] == staged.born, "READOUT_LINE_MAP_MISMATCH: born width")
            if lines["joined"]:
                widen_learner(staged.learner, len(lines["joined"]) * staged.ticks)
            staged.joined = copy.deepcopy(lines["joined"])
            staged.masked = list(lines["masked"])
        staged.learner._restore_snapshot(saved["learner"])
        _merge_state(staged.producer, saved["producer"])
        probe = None
        if bound is not None:
            try:
                digest = behaviour_digest(staged)
            except (MemoryError, OSError):  # a host fault closes the latch, as at restore
                raise
            except Exception as exc:  # the probe's own fault is named apart from a real change
                raise PosedRefused(f"G9_PROBE_RAISED: {type(exc).__name__}: {exc}") from exc
            if bound["host"] != _probe_host():
                # floats are bit-stable on ONE host only, so the digest cannot be compared.
                # With the files as saved that is a named disposition, counted and printed at
                # boot. With a file changed too, nothing says the learner still behaves as
                # saved: refused, exactly as an unbound carrier is.
                _need(
                    not changed,
                    "G9_HOST_AND_CODE_CHANGED: source files changed and the saved behaviour "
                    "digest is from another host",
                )
                probe = "host changed"
            else:
                _need(
                    digest == bound["digest"],
                    "G9_BEHAVIOUR_CHANGED: the saved learner no longer answers the probe as saved",
                )
                probe = "equal"
        p = saved["pool"]
        _need(
            type(p) is dict
            and set(p) == {"params_crc", "input_crc", "host", "n"}
            and type(saved["resumes"]) is int
            and saved["resumes"] >= 0
            and type(saved["crossings"]) is int
            and saved["crossings"] >= 0,
            "malformed pool carrier",
        )
        owed = saved["reread_owed"]
        _need(
            owed is None
            or type(owed) is dict
            and set(owed) == {"params", "input"}
            and all(
                type(v) is list and len(v) == 2 and all(type(x) is int for x in v)
                for v in owed.values()
            ),
            "malformed re-read record",
        )
        pool = staged.drive._pool  # a fresh reset fork of the CURRENT reservoir
        _need(
            p["host"] == [pool.frac_bits, pool.p_parts, pool.threads],
            "pool host is not reconstructible by this frozen factory",
        )
        solved = saved["solved"]
        _need(
            solved is not None or R2_LIVE or p["n"] == pool.n,
            "G9_POOL_WIDTH_CHANGED: an open learner, R2 is held",
        )
        if solved is None and not staged.open_width_ok():
            # W-R2 (R2 live widening r1): every pool line past the born ones that the learner
            # does not hold (joins after the save, or a crash between a join's commit and its
            # widen) widens it in pool order, owner-masked (R3); a unit already left is marked
            # left. Never narrower.
            _need(
                R2_LIVE and staged.born <= pool.n and callable(owner_of),
                "G9_POOL_WIDTH_CHANGED: an open learner, R2 is held",
            )
            held = {u for u, _ in staged.joined} | set(staged.masked)
            for i in range(staged.born, pool.n):
                uid = pool._unit_ids.get(i)
                _need(uid is not None, "G9_POOL_WIDTH_CHANGED: a later line has no unit id")
                if uid not in held:
                    owner = owner_of(uid)
                    _need(type(owner) is str, f"G9_POOL_WIDTH_CHANGED: unit {uid} has no owner")
                    staged.widen_for_join(uid, owner)
            for uid in pool.left_unit_ids():
                staged.mark_left(uid)
        if solved is None:
            # never narrower (B low 1): every line the carrier holds or masks is in the rebuilt pool
            in_pool = set(pool._unit_ids.values())
            missing = sorted(
                u for u in [r[0] for r in staged.joined] + staged.masked if u not in in_pool
            )
            _need(
                not missing,
                f"READOUT_LINE_MAP_MISMATCH: the carrier's joined units {missing} are not in the "
                "rebuilt pool",
            )
        if solved is not None:
            # R1: never padded or cut. The saved line set must be the leading lines of the pool
            # as rebuilt, with the same digest, read time and rank rule.
            _need(
                type(solved) is dict
                and set(solved)
                == {"born", "joined", "t_post", "rule", "digest"}
                | ({"ticks"} if staged.ticks > 1 else set())  # order code: line_stamp's own key
                and solved["digest"]
                == _stamp_digest({k: solved[k] for k in solved if k != "digest"})
                and solved == staged.line_stamp(),
                "READOUT_LINE_MAP_MISMATCH: the solved line set, its digest, t_post or rank rule "
                "is not this pool's and learner's",
            )
        staged.solved = copy.deepcopy(solved)
        was = [p["params_crc"], p["input_crc"]]
        now = [pool.params_fingerprint(), _crc_arrays({"w_in": pool.w_in})]
        if was != now:
            # A wiring OR an encoder change: what this actor learned was read off the old pool,
            # so it is owed a re-read. The record keeps the OLDEST unresolved saved digests.
            first = was if owed is None else [owed["params"][0], owed["input"][0]]
            owed = {"params": [first[0], now[0]], "input": [first[1], now[1]]}
        staged.structure_resumes = saved["resumes"] + int(was != now)
        staged.reread_owed = owed
        self.structure_resumes, self.reread_owed = staged.structure_resumes, owed
        self.code_changed, self.probe = changed, probe
        self.code_crossings = saved["crossings"] + int(bool(changed))
        self.solved, self.joined, self.masked = staged.solved, staged.joined, staged.masked
        self.drive, self.learner, self.producer = staged.drive, staged.learner, staged.producer

    def snapshot(self):
        """Rollback uses independent real pool copies, preserving every parameter."""
        from snn_data_lake.readout.interaction_learning import _encode_state

        _need(
            callable(getattr(self.learner, "_snapshot", None)),
            "canonical R2 full learner snapshot is not installed",
        )
        return {
            "pool": copy.deepcopy(self.drive._pool),
            "learner": self.learner._snapshot(),
            "producer": _encode_state(self.producer),
            "solved": copy.deepcopy(self.solved),
            "joined": copy.deepcopy(self.joined),
            "masked": list(self.masked),
        }

    def rollback(self, saved):
        from snn_data_lake.readout.interaction_learning import _merge_state

        _need(
            callable(getattr(self.learner, "_restore_snapshot", None)),
            "canonical R2 full learner rollback is not installed",
        )
        self.learner._restore_snapshot(saved["learner"])
        _merge_state(self.producer, saved["producer"])
        # A14 restores this SAME snapshot before and after the set. Installing
        # its pool object directly would mutate the saved pre-read reference.
        self.drive._pool = copy.deepcopy(saved["pool"])
        self.solved = copy.deepcopy(saved["solved"])
        self.joined = copy.deepcopy(saved["joined"])
        self.masked = list(saved["masked"])


def reader_lines(reader):
    """A reader's line map as a tuple; an open reader's None is no lines (PR 48 C+D 19:05Z), except
    the joined lines an open reader holds under R2 live widening (its `joined`, in join order).
    (feed_readout._lines delegates here.)"""
    return tuple(
        reader.line_map
        if reader.line_map is not None
        else (tuple(r) for r in getattr(reader, "joined", ()))
    )


def mark_reader_leaves(reader, left, *, source="row"):
    """One reader's lines brought to the left unit ids `left` (feed_readout.replay_reader_leaves'
    per-reader step; the Brain's boot calls it with THE reservoir's left units): a line marked left
    that is not in `left` is REFUSED before anything is marked (a reader ahead of the pool); every
    unit in `left` the reader still holds live is marked left through its own mark_left. `source`
    names where `left` came from in that refusal (lens B low). Returns
    [(problem_id, unit_id), ...] marked. Here, not in feed_readout, so the posed restore does not
    reach the join seam's module (its dormancy row stays T117a's)."""
    states = dict(reader_lines(reader))
    ahead = [u for u, st in states.items() if st == "left" and u not in left]
    if ahead:
        raise ValueError(
            f"REFUSED: reader {reader.problem_id!r} has lines left with no {source}: {ahead}"
        )
    marked = []
    for u in left:
        if states.get(u) == "live":
            reader.mark_left(u)
            marked.append((reader.problem_id, u))
    return marked


def _stamp_digest(stamp):
    return hashlib.sha256(json.dumps(stamp, sort_keys=True).encode()).hexdigest()


def pool_readers(owner):
    """Every POSED reader of the owner's reservoir, one entry per reader (never per problem).
    Readers that are not posed actors are not here; a caller judging the whole pool names them."""
    return [actor.reader for actor in owner._g9_actors.values()]


def line_owner(owner, unit_id):
    """The problem whose growth made `unit_id` (its birth row), or None. R3: that problem's
    learner takes no line for the unit."""
    row = owner._g9_birth_records().get(unit_id)
    return None if row is None else row["problem_id"]


def correct_teacher(teacher):
    """The kinds of teacher a correction accepts, by name; every other source is refused."""
    kind, _, name = teacher.partition(":") if type(teacher) is str else ("", "", "")
    _need(
        kind in CORRECT_TEACHERS and name,
        f"CORRECT_TEACHER: one of {CORRECT_TEACHERS}, a colon and a name",
    )


_BOUND = {}  # `_bind_checked`: sha256 of each bind value that passed, the last 256


def _bind_checked(value):
    """`posed_source` for a bind value, once for equal contents. Every trial and every admission copies
    every actor of the brain, and the bind check writes the whole factory out as text for each copy. The
    contents are hashed at every call, so a factory edited in place is checked again. The check rests on
    the contents and on tables fixed in a process, but for one: `teach_cap` is held against the
    problem's lessons as they are now, and a picker that narrows them (`Picker._narrow`) lowers it. A
    copy made after that is not refused for its old cap. The door reads every bind row in full, and a
    new process starts with nothing kept (reviewer D, 2026-12-29)."""
    try:
        # version 2: no references, so equal contents give equal bytes (an int, a float and a bool differ)
        seen = hashlib.sha256(marshal.dumps(value, 2)).digest()
    except ValueError:  # not plain values
        seen = None
    if seen is None or seen not in _BOUND:
        posed_source(value)
        if seen is not None:
            _BOUND[seen] = None
            if len(_BOUND) > 256:
                _BOUND.pop(next(iter(_BOUND)), None)


def short_row(value):
    """A teach or read row whose return rows are all open names their number in place of one `true` for each
    (the brain's switch `short_rows`). In a brain with 25 rules those lists were 4.35 of its 6.01 GB (2026-12-29)."""
    mask = value.get("return_mask")
    if type(mask) is not list or not mask or not all(m is True for m in mask):
        return value
    return {**value, "return_mask": len(mask)}


def open_mask(mask):
    """The return mask of a row in either form, as a list."""
    return [True] * mask if type(mask) is int else mask


def posed_source(value):
    """Strict canonical source JSON; no construction, feature extraction or draw."""

    def need(v, m):
        if not v:
            raise PosedRefused(m)

    if type(value) is dict and "bracket" in value and value.get("op") in TRIAL_OPS:
        # fork r1: a tagged trial op is the untagged op plus its bracket id, nothing else
        need(type(value["bracket"]) is str and value["bracket"], "bracket tag")
        posed_source({k: v for k, v in value.items() if k != "bracket"})
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if type(value) is dict and value.get("op") in BRACKET_MARKS:
        need(type(value.get("problem_id")) is str and value["problem_id"], "problem identity")
        need(_bracket_mark_ok(value), f"{value['op']} fields")
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if type(value) is dict and value.get("op") in RELEARN_OPS:
        need(type(value.get("problem_id")) is str and value["problem_id"], "problem identity")
        need(_relearn_ok(value), f"{value['op']} fields")
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    need(
        type(value) is dict
        and value.get("op")
        in {
            "bind",
            "teach",
            "read",
            "reset",
            "admit",
            "retire",
            *LINE_SET_OPS,
            *TRACE_OPS,
            *CONSOLIDATE_OPS,
            *QUIET_OPS,
            "grant",
            *CORRECT_OPS,
            *RULE_OPS,
        },
        "unknown typed posed operation",
    )
    if value["op"] == "solved" and "provenance" in value:
        # POSED SLEEP INSTALL (r2, A 21:15Z): an installed reader's solve row names its provenance;
        # the row is otherwise the plain solve row (one-way door: older builds refuse the field)
        need(value["provenance"] == INSTALLED_PROVENANCE, "solve row provenance")
        posed_source({k: v for k, v in value.items() if k != "provenance"})
        return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    op = value["op"]
    common = {"op", "problem_id"}
    need(type(value.get("problem_id")) is str and value["problem_id"], "problem identity")
    if op == "bind":
        # `population` (port step 2b, A+B 2026-12-05 21:36Z): present, and True, only on a bind made
        # by a Brain constructed with multi_problem_port=True; a flag-off bind row is unchanged
        need(
            set(value) == common | {"factory"}
            or (set(value) == common | {"factory", "population"} and value["population"] is True),
            "bind fields",
        )
        f = value["factory"]
        need(
            type(f) is dict
            and set(f)
            - {"engine_binding", "out_band", "composite", "trace", "credit", "composite_port"}
            - {"answer", "m_out", "out_rule", "out_w_max", "reader_teach", "m_r", "teach_cap"}
            - {
                "reader_band",
                "teach_key",
                "reader_code",
                "out_step",
                "reader_lr",
                "path",
            }
            == {
                "problem_id",
                "labels",
                "seed",
                "arm",
                "units",
                "birth_rows",
                "w_feed",
                "t_post_g",
                "source_signs",
                "attachments",
                "out_eligible",
                "population_origin",
            },
            "factory fields",
        )
        need(f["population_origin"] in {"born", "constructed"}, "named real population origin")
        check_reader_lr(f)  # G3 N37.0: the bound reader rate, typed (a one-way door)
        if "path" in f:  # a G9 path arm: one path of this problem's read is changed
            from snn_data_lake.readout.posed_path import check_path

            need(check_path(f) is None, f"G9_PATH: {check_path(f)}")
        rb = f.get("reader_band")  # POSED-READER BAND row r1: the ratchet marker, exact shape
        need(
            rb is None
            or type(rb) is dict
            and set(rb) == {"form", "w_max"}
            and rb["form"] == READER_BAND_FORM
            and type(rb["w_max"]) is float
            and math.isfinite(rb["w_max"])
            and rb["w_max"] > 0.0,
            "reader_band: {form ratchet_v1, w_max finite float > 0}",
        )
        # G10 step 3: the shared-population marker, on a composite's port bind only, exactly
        need(
            ("composite_port" in f) == ("composite" in f and value.get("population") is True)
            and f.get("composite_port", COMPOSITE_PORT) == COMPOSITE_PORT,
            "composite_port: shared_v1 on a composite's port bind only",
        )
        # grown output band (DESIGN grown-output-band-DESIGN-1206.md 2.3): present only when ON;
        # a bound-OFF factory keeps today's exact field set
        need(f.get("out_band", True) is True, "out_band: present only as True (bound ON)")
        need(
            "credit" not in f or (f["credit"] == COMPOSITE_CREDIT and "composite" in f),
            "credit: unit_error_v1 on a composite factory only (alpha row (b))",
        )
        # unit-to-answer path r1 (A+B 22:57Z): out on Q's posed read, opt-in, with the role margin
        need(
            ("answer" in f) == ("m_out" in f)
            and (
                "answer" not in f
                or f["answer"] == COMPOSITE_ANSWER
                and f.get("credit") == COMPOSITE_CREDIT
                and type(f["m_out"]) is float
                and math.isfinite(f["m_out"])
                and f["m_out"] > 0.0
            ),
            "answer: out_v1 with a finite m_out > 0 on a composite credit factory only",
        )
        # path piece 2 (A+B 23:03Z): the out deposit's arm and band ride with the marker
        need(
            ("answer" in f) == ("out_rule" in f) == ("out_w_max" in f)
            and (
                "answer" not in f
                or f["out_rule"] in OUT_RULES
                and type(f["out_w_max"]) is float
                and math.isfinite(f["out_w_max"])
                and f["out_w_max"] > 0.0
            ),
            "out_v1: out_rule (1a, 1b, plain) and a finite out_w_max > 0 with it",
        )
        # cq.and r3.4 (G10 design r3, docs PR 92 36884a8c5 sec 10): the OUT deposit's step multiplier,
        # tuned on a grid with the reader step held; on an out_v1 composite only
        need(
            "out_step" not in f
            or "answer" in f
            and type(f["out_step"]) is float
            and math.isfinite(f["out_step"])
            and f["out_step"] > 0.0,
            "out_step: a finite float > 0 on an out_v1 composite factory only",
        )
        need(
            "reader_teach" not in f
            or f["reader_teach"] == READER_TEACH_RULE
            or f["reader_teach"] == READER_TEACH_PA1
            or (f["reader_teach"] in (READER_TEACH, READER_TEACH_MARGIN) and "composite" in f),
            "reader_teach: label_margin_v1 or pa1_band_v1 on any factory; label_1a or "
            "label_1a_margin on a composite factory only",
        )
        need(
            "reader_code" not in f
            or (
                f["reader_code"] in READER_CODES
                and "teach_key" not in f
                and (is_pairs(f) or not {"composite", "composite_port"} & set(f))
                and f.get("reader_teach", READER_TEACH_RULE) == READER_TEACH_RULE
                and all(type(r) is dict and r.get("delay") == 0 for r in f["attachments"])
            ),
            f"reader_code: {_known_codes(f.get('reader_code'))}; on a plain actor taught by the arm's own teach "
            f"or reader_teach {READER_TEACH_RULE} (band allowed; no teach_key, composite or other "
            "reader_teach: their rules read the rank code or were never probed) and return rows at "
            "delay 0 (the inert-return ruling's dated line)",
        )
        # T131 vrls r1 (design "Bind"): the online ridge read is taught by label through its own solve, so
        # no reader_teach rule and no band, and the arm is RSTDP_D (RSTDP_BRAIN teaches by a scalar reward,
        # which has no ridge target). An out_v1 answer is composite-only, refused above for every code.
        need(
            f.get("reader_code") != READER_CODE_VRLS
            or (not {"reader_teach", "reader_band"} & set(f) and f["arm"] == "RSTDP_D"),
            "VRLS_BIND: event.v3/vrls160 binds on arm RSTDP_D with no reader_teach or reader_band",
        )
        if f.get("reader_teach") == READER_TEACH_PA1:
            # POSED READER PA-I r1 (A+B 21:04Z): defined on certified keys inside the band, and only
            # where the held read is the reader's own drives (Fold 1: no out term on that read)
            need("reader_band" in f, "PA1_NEEDS_BAND: pa1_band_v1 needs reader_band ratchet_v1")
            need("teach_key" in f, "PA1_NEEDS_COLD_KEY: pa1_band_v1 needs teach_key cold_v1")
            need(
                "composite" not in f and "answer" not in f,
                "PA1_OUT_TERM: pa1_band_v1 is refused where the held read carries an out term "
                "(composite or answer out_v1)",
            )
        # POSED COLD TEACH row r1 (A+B 19:35Z): teach as certified, opt-in at bind, one value, gated
        # readers only (sec 10.5: the reward-path arms keep warm teaching)
        need(f.get("teach_key", TEACH_KEY_COLD) == TEACH_KEY_COLD, "teach_key: cold_v1 only")
        need(
            "teach_key" not in f or f.get("reader_teach") in READER_TEACH_GATED,
            "TEACH_KEY_GATED: teach_key cold_v1 needs a gated reader_teach (label_1a family)",
        )
        # cold teach 14.1 (A+B 2026-12-10): the cold pass's pre/post clears are shown only for the
        # per_event pairing mode; a cold key binds in that mode only (no decay-mode cold teach)
        need(
            "teach_key" not in f or f.get("trace") == TRACE_PER_EVENT,
            "TEACH_KEY_PER_EVENT: teach_key cold_v1 needs trace per_event at bind",
        )
        # POSED-READER RULE row (A+B 09:07Z): label_margin_v1 carries m_r; its value is checked
        # equal to the reader's D1 where the reader exists (PosedActor construction)
        need(
            ("m_r" in f)
            == (f.get("reader_teach") in (READER_TEACH_MARGIN, READER_TEACH_RULE, READER_TEACH_PA1))
            and (
                "m_r" not in f
                or type(f["m_r"]) is float
                and math.isfinite(f["m_r"])
                and f["m_r"] > 0.0
            ),
            "m_r: a finite float > 0, only with reader_teach label_1a_margin, label_margin_v1 or "
            "pa1_band_v1",
        )
        # POSED-READER RULE stop (A+B 11:01Z item 1; per problem 11:14Z): every label_margin_v1 bind
        # carries a teach cap in teach events, at most teach_cap_for(problem, seed); an unsolved
        # reader at its cap is refused at the door
        need(
            ("teach_cap" in f) == (f.get("reader_teach") in (READER_TEACH_RULE, READER_TEACH_PA1))
            and ("teach_cap" not in f or type(f["teach_cap"]) is int and f["teach_cap"] > 0),
            "teach_cap: a positive int, exactly with reader_teach label_margin_v1 or pa1_band_v1",
        )
        if "teach_cap" in f:
            carrier = f.get("engine_binding")
            served = type(carrier) is dict and carrier.get("schedule") == SCORER_V1
            cap = (
                served_teach_cap(f["problem_id"])  # G3 (m) r4 R2': never the problem's items
                if served
                else teach_cap_for(f["problem_id"], f["seed"])
            )
            need(
                f["teach_cap"] <= cap,
                f"teach_cap: at most TEACH_CAP_V1 x the problem's items per epoch ({cap})",
            )
        need(
            f.get("trace", TRACE_PER_EVENT) == TRACE_PER_EVENT,
            "trace: present only as per_event (eligibility row r1)",
        )
        if "engine_binding" in f:
            check_engine_binding(f["engine_binding"])
        need(f["problem_id"] == value["problem_id"] and type(f["seed"]) is int, "factory identity")
        from snn_data_lake.instruments.g5_part_d_cells import LABEL_ARMS, PD_H
        from snn_data_lake.readout import _IXN_INTENTS

        need(
            type(f["labels"]) is list
            and tuple(f["labels"]) == _IXN_INTENTS
            and f["arm"] in LABEL_ARMS
            and f["arm"] in PRODUCTION_ARMS,
            "actual canonical labels/registered arm",
        )
        units_from_rows(f["units"], len(_IXN_INTENTS))
        need(
            type(f["birth_rows"]) is list
            and all(type(r) is dict and type(r.get("unit_id")) is int for r in f["birth_rows"]),
            "birth carrier shape",
        )
        need(
            type(f["w_feed"]) is list
            and len(f["w_feed"]) == PD_H
            and all(
                type(r) is list
                and len(r) == len(f["units"])
                and all(type(w) is float and math.isfinite(w) for w in r)
                for r in f["w_feed"]
            ),
            "G9_POOL256_WIDTH: explicit float64 pool256-by-grown feed; no padding/transposition",
        )
        need(
            type(f["t_post_g"]) is float
            and math.isfinite(f["t_post_g"])
            and f["t_post_g"] > max((u["window"] for u in f["units"]), default=0),
            "source-bound grown read time",
        )
        comp = f.get("composite")
        need(
            comp is None
            or type(comp) is dict
            and set(comp) - ({"web", "lessons"} if is_pairs(f) else set())
            == {"parts", "offsets"} | ({"form"} if is_pairs(f) else set())
            and type(comp["parts"]) is list
            and len(comp["parts"]) == 2
            and all(type(q) is str and q for q in comp["parts"])
            and len(set(comp["parts"])) == 2
            and f["problem_id"] not in comp["parts"]
            and comp["offsets"] == list(COMPOSITE_OFFSETS),
            "composite: two distinct other parts at the pinned offsets (alpha route r1 scope)",
        )
        keyed = () if comp is None else composite_sources(comp["parts"], _IXN_INTENTS)
        need(
            type(f["source_signs"]) is dict
            and set(f["source_signs"]) == set(_IXN_INTENTS) | set(keyed)
            and all(type(v) is int and v in (-1, 1) for v in f["source_signs"].values()),
            "explicit readout source-sign projection contract",
        )
        need(
            type(f["attachments"]) is list and type(f["out_eligible"]) is list,
            "typed attachment and output-mask lists",
        )
        if is_pairs(f):
            need(
                "lessons" not in comp or "web" not in comp and _first_round(comp["lessons"]),
                "COMPOSITE_LESSONS: the group's first round, one labelled text per lesson, each once",
            )
            why = pairs_check(f)
            need(why is None, f"COMPOSITE_PAIRS: {why}")
    elif op in {"teach", "read"}:
        pose = common | {"turns", "shifted_label", "neuron_mask", "return_mask", "return_neutered"}
        # `read_v: 2` = a COLD judged read (RETURN-EPISODE-BOUNDARY, H, A+B 2026-12-06): it starts
        # from an empty-arrival port and leaves the port as it found it. A read without it is the
        # pre-H read and replays with the carried semantics it was journaled under.
        # alpha route: `part_events` (the part events whose answers feed this composite event) and
        # `delivered` (the door's fill from those answers) travel together, or not at all
        # owed line (a) (A+B 22:36Z): the on-demand form carries `part_reads` (provenance of the door's
        # cold part reads) instead of `part_events`; a composite teach also carries `part_solved`
        # a group that hears looked-up facts: `part_said` (the two facts its lesson states) instead
        form = [k for k in ("part_events", "part_reads", "part_said") if k in value]
        composite = "delivered" in value and len(form) == 1
        extra = {"delivered", *form, "part_solved"} if composite else set()
        if op == "read" and "silenced" in value:
            # G9 SC-012b (A5's control, C 2026-12-21): a read with these grown units silenced for
            # the read alone; absent on every other read, so older rows replay unchanged
            extra.add("silenced")
            ids = value["silenced"]
            need(
                type(ids) is list
                and ids
                and all(type(u) is int and not isinstance(u, bool) for u in ids)
                and ids == sorted(set(ids))
                and value.get("read_v") == 2,  # a cold read only: the port is restored after it
                "silenced: a sorted non-empty list of distinct unit ids, on a read_v 2 read",
            )
        if "memory" in value:  # G3 memory units: the digest of the turns they step, before the step
            from snn_data_lake.growth.grown_code import turns_digest

            extra.add("memory")
            need(
                type(value["turns"]) is list
                and all(type(t) is list and len(t) == 3 for t in value["turns"])
                and value["memory"] == turns_digest(value["turns"]),
                "stale_state: the row's turns are not the ones its memory units stepped",
            )
        base = set(value) - extra
        need(
            base == pose
            or op == "read"
            and base == pose | {"read_v"}
            and type(value["read_v"]) is int
            and value["read_v"] == 2
            # POSED COLD TEACH (r1): `teach_v: 2` = a teach on the cold held-read key; a teach
            # without it is the warm teach and replays as journaled (one-way door)
            or op == "teach"
            and base == pose | {"teach_v"}
            and type(value["teach_v"]) is int
            and value["teach_v"] == COLD_TEACH_V,
            "pose fields",
        )
        need(
            not composite
            or (
                type(value["part_events"]) is list
                and len(value["part_events"]) == 2
                and all(type(e) is str and e for e in value["part_events"])
                if form == ["part_events"]
                else op == "teach" and said_facts(value["part_said"])
                if form == ["part_said"]
                else type(value["part_reads"]) is list
                and len(value["part_reads"]) == 2
                and all(
                    # a 4th field = the part's held_out.v1 digest prefix (port Brains; one-way door)
                    type(r) is list and len(r) in (3, 4) and all(type(x) is str and x for x in r)
                    for r in value["part_reads"]
                )
            )
            and (op == "teach") == ("part_solved" in value)
            and (
                "part_solved" not in value
                or type(value["part_solved"]) is list
                and len(value["part_solved"]) == 2
                and all(type(b) is bool for b in value["part_solved"])
            )
            and type(value["delivered"]) is list
            and len(value["delivered"]) == 2
            and all(
                type(d) is list and len(d) == 2 and type(d[0]) is str and type(d[1]) is int
                for d in value["delivered"]
            ),
            "composite pose: two part events, part reads or stated facts, two delivered (source, offset) packets, and "
            "part_solved on a teach",
        )
        turns = value["turns"]
        need(
            type(turns) is list
            and turns
            and all(
                type(t) is list
                and len(t) == 3
                and type(t[0]) is str
                and t[1] in {"context", "probe"}
                for t in turns
            ),
            "typed actual turns",
        )
        need(
            (turns[-1][1] == "probe" or op == "read" and turns[-1][1] == "context")
            and all(t[1] == "context" for t in turns[:-1]),
            "actual teach episode or label-free read_split prefix boundary",
        )
        need(
            all(t[2] is None for t in turns)
            if op == "read"
            else all(t[2] is None for t in turns[:-1]) and type(turns[-1][2]) is str,
            "OFF reads must be label-free; teaching label is probe-only",
        )
        need(
            value["shifted_label"] is None or op == "teach" and type(value["shifted_label"]) is str,
            "shuffle identity",
        )
        masks = [value["neuron_mask"], value["return_mask"]]
        if type(masks[1]) is int and masks[1] > 0:  # `short_row`: that many, all open
            masks.pop()
        need(
            type(value["return_neutered"]) is bool
            and all(type(m) is list and all(type(b) is bool for b in m) for m in masks),
            "actual circuit masks",
        )
    elif op == "admit":
        fields = common | {"units", "birth_rows", "w_feed", "attachments"}
        if "population_admit" in value:  # shared-admit row (y): the staged transaction's record
            trial = value.get("trial")
            need(
                set(value) == fields | {"population_admit", "trial"}
                and value["population_admit"] == SHARED_ADMIT
                and type(trial) is dict
                and set(trial) == {"judged", "items", "lost", "held_out"}
                and type(trial["judged"]) is list
                and all(type(p) is str for p in trial["judged"])
                and type(trial["items"]) is int
                and trial["items"] >= 0
                and type(trial["lost"]) is int
                and trial["lost"] == 0
                and trial["held_out"] == "unchanged",
                "shared admission fields: population_admit shared_v1 + a zero-loss trial",
            )
        else:
            need(set(value) == fields, "admission fields")
    elif op == "grant":  # G10 set grant (g10-set-grant-DESIGN-1224.md section 3)
        ids = value.get("unit_ids")
        need(
            set(value) == common | {"from", "unit_ids", "v"}
            and type(value["from"]) is str
            and value["from"]
            and type(ids) is list
            and ids
            and all(type(u) is int and u >= 0 for u in ids)
            and ids == sorted(set(ids))
            and type(value["v"]) is int
            and value["v"] == 1,
            "grant fields: from, the set's sorted unit ids, v 1",
        )
    elif op == "retire":
        # one-grower T6c piece B (2026-12-05): the unit is named by its ID, never by position.
        # `trial` (retire guard, C+D 2026-12-05 20:56Z): the judged read of a solved owner
        # (zero lost), or UNTRIALED on an unsolved owner, so a later reader tells them apart.
        trial, leg = value.get("trial"), value.get("chat_leg")
        need(
            set(value) == common | {"unit_id", "trial", "chat_leg"}
            and type(value["unit_id"]) is int
            and value["unit_id"] >= 0,
            "retire names one unit by its id",
        )
        need(
            trial == RETIRE_UNTRIALED
            or (
                type(trial) is dict
                and set(trial) == {"judged", "items", "lost"}
                and type(trial["judged"]) is list
                and all(type(p) is str for p in trial["judged"])
                and type(trial["items"]) is int
                and trial["items"] > 0
                and trial["lost"] == 0
                and type(trial["lost"]) is int
            ),
            "retire trial is a zero-loss judged read or untrialed on an unsolved owner",
        )
        need(
            type(leg) is dict
            and set(leg) == {"published", "out_norm", "recovery"}
            and (leg["published"] is None or type(leg["published"]) is str)
            and leg["published"] != value["problem_id"]
            and type(leg["out_norm"]) is float
            and math.isfinite(leg["out_norm"])
            and leg["out_norm"] >= 0.0
            and leg["recovery"] == RETIRE_RECOVERY,
            "retire names the chat leg (published problem, out-weight norm, recovery sentence)",
        )
    elif op == "solved" and "composite_solved" in value:
        # alpha route piece 2 fold (A+B 2026-12-06 21:46Z): a composite's solve row records each part's
        # solved status and held digest, and the composite probe's answers: its retention baseline
        base = value["composite_solved"]
        frozen = value.get("frozen", [])  # step 3: a port Brain's composite solve row also freezes
        need(
            set(value) - {"frozen"} == common | {"composite_solved"}
            and type(frozen) is list
            and all(type(u) is int and u >= 0 for u in frozen)
            and frozen == sorted(set(frozen))
            and type(base) is dict
            and type(base.get("lessons", ""))
            is str  # a web group's own list of lessons, its sha256
            # a group of problems: what its two parts say about each of its own texts
            and (
                "said" not in base
                or "lessons" not in base
                and type(base["said"]) is list
                and type(base.get("probe")) is list
                and len(base["said"]) == len(base["probe"])
                and all(
                    type(pair) is list and [type(a) for a in pair] == [str, str]
                    for pair in base["said"]
                )
            )
            and (
                set(base) - {"lessons", "said"} == {"parts", "probe"}
                # SRC DIGEST ROW one-way door: a port Brain's row names held_out.v1 and its key
                or set(base) - {"lessons", "said"}
                == {"parts", "probe", "digest_v", "held_out_key", "held_out_records"}
                and base["digest_v"] == HELD_OUT_V
                and type(base["held_out_key"]) is str
                and base["held_out_key"]
                # B MEDIUM fold: the full records, named by digest, so a cross-key check can run
                and type(base["held_out_records"]) is dict
                and all(
                    type(d) is str
                    and type(r) is dict
                    and set(r) == {"v", "key", "items"}
                    and r["v"] == HELD_OUT_V
                    and r["key"] == base["held_out_key"]
                    and held_out_digest(r) == d
                    for d, r in base["held_out_records"].items()
                )
            )
            and type(base["parts"]) is dict
            and all(
                type(p) is str
                and type(r) is dict
                and _web_part(r)
                or type(p) is str
                and type(r) is dict
                and set(r)
                == (
                    {"solved", "digest", "held_out"} if "digest_v" in base else {"solved", "digest"}
                )
                and r["solved"] is True
                and type(r["digest"]) is str
                and (
                    "digest_v" not in base
                    or type(r["held_out"]) is str
                    and r["held_out"] in base["held_out_records"]
                )
                for p, r in base["parts"].items()
            )
            and type(base["probe"]) is list
            and all(type(a) is str for a in base["probe"]),
            "composite solve row: every part solved (or a ready web line), its digest, the probe answers",
        )
    elif op == "solved" and "frozen" in value:
        # port step 2b: the freeze set written on the solve row (flag-on Brains only); read, never
        # recomputed, by every later deposit check
        frozen = value["frozen"]
        need(
            set(value) == common | {"frozen"}
            and type(frozen) is list
            and all(type(u) is int and u >= 0 for u in frozen)
            and frozen == sorted(set(frozen)),
            "solve row freeze set: sorted distinct unit ids",
        )
    elif op == "consolidate":  # POSED SLEEP INSTALL r2: the night's install, applied by replay
        rows, cert, guards, over = (
            value.get("rows"),
            value.get("certificate"),
            value.get("guards"),
            value.get("overwritten"),
        )
        need(
            set(value)
            == common | {"consolidate_v", "night", "rows", "certificate", "guards", "overwritten"}
            and value["consolidate_v"] == CONSOLIDATE_V
            and type(value["night"]) is int
            and value["night"] >= 0
            and type(rows) is list
            and rows
            and all(
                type(r) is list and r and all(type(v) is float and math.isfinite(v) for v in r)
                for r in rows
            )
            and type(cert) is dict
            and cert.get("kind") == "SEPARABLE_IN_CONE"
            and type(guards) is dict
            and type(over) is dict
            and set(over) == {"digest", "replay_position"}
            and type(over["digest"]) is str
            and (over["replay_position"] is None or type(over["replay_position"]) is str),
            "consolidate fields",
        )
    elif op == "trace":  # eligibility row r1 (B MEDIUM): the marker row, before a first teach
        need(
            set(value) == common | {"trace"} and value["trace"] == TRACE_PER_EVENT,
            "trace row: the per_event marker only",
        )
    elif op == "rest":  # amendment (p) 13: the lessons an attempt that ends early leaves unused
        need(
            set(value) == common | {"lessons"}
            and type(value["lessons"]) is int
            and value["lessons"] > 0,
            "rest row: the lessons it uses up, a whole number above 0",
        )
    elif op in CORRECT_OPS:
        own = {"lessons"} if op == "correct" else {"fixed", "moved"}
        need(
            set(value) == common | {"turns", "old", "new", "teacher", "time", "never_taught"} | own
            and all(type(value[k]) is str and value[k] for k in ("old", "new", "teacher", "time"))
            and type(value["turns"]) is list
            and value["turns"]
            and all(
                type(t) is list and [type(x) for x in t] == [str, str, type(None)]
                for t in value["turns"]
            ),
            "correction fields: label-free turns, old, new, teacher, time",
        )
        correct_teacher(value["teacher"])
        unseen = value["never_taught"]
        need(
            type(unseen) is dict
            and set(unseen) == {"read", "changed"}
            and type(unseen["read"]) is int
            and type(unseen["changed"]) is list
            and len(unseen["changed"]) <= unseen["read"]
            and all(
                type(e) is list and e and all(type(t) is str for t in e) for e in unseen["changed"]
            ),
            "correction: the never-taught texts read, and those whose answer changed",
        )
        if op == "correct":
            need(
                type(value["lessons"]) is int and value["lessons"] > 0,
                "correct row: the lessons it took, a whole number above 0",
            )
        else:
            need(
                type(value["fixed"]) is bool
                and type(value["moved"]) is list
                and all(type(k) is int and k >= 0 for k in value["moved"])
                and (value["moved"] or not value["fixed"]),
                "correct_held row: why it was refused",
            )
    elif op == "correct_rule_undo":
        need(
            set(value) == common | {"teacher", "time"}
            and all(type(value[k]) is str and value[k] for k in ("teacher", "time")),
            "correct_rule_undo row: teacher, time",
        )
        correct_teacher(value["teacher"])
    elif op in RULE_OPS:
        own = {"lessons"} if op == "correct_rule" else {"missed", "moved"}

        def places(got):
            return type(got) is list and all(type(k) is int and k >= 0 for k in got)

        def words(got):
            return type(got) is list and all(type(w) is str and w for w in got)

        said = value.get("said", [])  # a group: what its two parts say on each saved text
        need(
            type(said) is list and all(words(pair) and len(pair) == 2 for pair in said),
            "rule correction: said, two part answers for each saved text of a group",
        )
        probe = value.get("probe")  # a group of recipes: the questions of its mark (`_rule_probe`)
        need(
            "probe" not in value
            or said
            and type(probe) is dict
            and set(probe) == {"case", "read", "changed", "fixed", "harmed"}
            and all(places(probe[k]) for k in ("case", "changed", "fixed"))
            and len(probe["case"]) == 2
            and places([probe["read"]])
            and type(probe["harmed"]) is dict
            and all(k.isdecimal() and words(v) and len(v) == 2 for k, v in probe["harmed"].items()),
            "rule correction: probe, the mark's questions of a group of recipes: fixed, and harmed [right, now]",
        )
        need(
            set(value) - {"said", "probe"}
            == common | {"words", "texts", "old", "new", "teacher", "time", "case", "rest"} | own
            and words([value[k] for k in ("old", "new", "teacher", "time")])
            and words(value["words"])
            and value["words"]
            and places(value["texts"])
            and len(value["texts"]) >= RULE_TEXTS,
            "rule correction fields: words, saved texts by place, old, new, teacher, time",
        )
        correct_teacher(value["teacher"])
        case, rest = value["case"], value["rest"]
        need(
            places(case)
            and len(case) == 2
            and case[0] <= case[1]
            and type(rest) is dict
            and set(rest) == {"read", "changed"}
            and places([rest["read"]])
            and type(rest["changed"]) is list
            and all(words(e) and e for e in rest["changed"]),
            "rule correction: never-taught texts of the case [now new, read]; of the rest, those that changed",
        )
        if op == "correct_rule":
            need(
                type(value["lessons"]) is int and value["lessons"] > 0,
                "correct_rule row: the lessons it took, a whole number above 0",
            )
        else:
            need(
                places(value["missed"]) and places(value["moved"]),
                "correct_rule_held row: the saved texts that were not fixed, and those that moved",
            )
    else:
        need(set(value) == common, "reset/solved fields")
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


_UNIT_KEYS = frozenset({"unit_id", "w_in", "threshold", "window", "sign", "out", "active"})
#: grown cascade, 2026-12-05: the link keys, written only for a unit with links
_LINK_UNIT_KEYS = frozenset({"pre", "depth", "chain"})


def memory_key(units, turns):
    """What a teach or read of `turns` says beside them where a memory unit is among `units`: the digest of the
    turns that unit will step (g3-growth-loop.md, amendment 2026-12-28). {} without one."""
    from snn_data_lake.growth.grown_code import turns_digest

    return {"memory": turns_digest(turns)} if any(u.cell for u in units) else {}


def unit_rows(units):
    """The saved form: seven keys per unit, plus "pre", "depth" and "chain" ONLY for a unit with links, so every
    unlinked row keeps its bytes (one saved form per unit)."""
    from snn_data_lake.growth.grown_cascade import link_rows

    rows = []
    for u in sorted(units, key=lambda u: u.unit_id):
        row = {
            "unit_id": u.unit_id,
            "w_in": list(u.w_in),
            "threshold": u.threshold,
            "window": u.window,
            "sign": u.sign,
            "out": list(u.out),
            "active": u.active,
        }
        # fail closed: empty links with a depth or chain would save as unlinked and restore different
        _need(u.pre or not (u.depth or u.chain), "unit with depth or chain but no links refused")
        if u.pre:
            row["pre"], row["depth"], row["chain"] = link_rows(u), u.depth, u.chain
        rows.append(row)
    return rows


def units_from_rows(rows, label_count):
    from snn_data_lake.growth.grown_cascade import check_snapshot, links_from_rows
    from snn_data_lake.growth.grown_code import GrownUnit, _check_unit

    _need(type(rows) is list, "actual unit rows required")
    units = []
    for r in rows:
        _need(
            type(r) is dict
            and set(r) in (_UNIT_KEYS, _UNIT_KEYS | _LINK_UNIT_KEYS)
            and type(r["unit_id"]) is int
            and r["unit_id"] >= 0
            and type(r["active"]) is bool,
            "unit carrier fields",
        )
        pre, depth, chain = (), 0, 0
        if "pre" in r:  # one saved form: explicit link keys only for a linked unit
            _need(
                type(r["pre"]) is list
                and r["pre"]
                and type(r["depth"]) is int
                and r["depth"] > 0
                and type(r["chain"]) is int
                and r["chain"] > 0,
                "linked unit rows: non-empty pre, positive depth and chain",
            )
            try:
                pre = links_from_rows(r["pre"])
            except ValueError as exc:
                _need(False, f"linked unit rows: {exc}")
            depth, chain = r["depth"], r["chain"]
        u = GrownUnit(
            r["unit_id"],
            tuple(r["w_in"]),
            r["threshold"],
            r["window"],
            r["sign"],
            tuple(r["out"]),
            r["active"],
            pre=pre,
            depth=depth,
            chain=chain,
        )
        _check_unit(u, u.out)
        _need(
            len(u.w_in) == 52 and len(u.out) == label_count,
            "G9_CHAT52_WIDTH: 52-code/canonical-label unit",
        )
        units.append(u)
    _need(
        [u.unit_id for u in units] == sorted({u.unit_id for u in units}),
        "unit IDs must be distinct and ordered",
    )
    try:  # the cascade module's own checker, against the saved state (a snapshot, not a replay)
        check_snapshot(units)
    except ValueError as exc:
        _need(False, f"linked unit rows: {exc}")
    return tuple(units)


#: an actor carrier on a shared population (step 2d-i P1): its segment and its episode view only
SHARED_ACTOR_SCHEMA = "g9.posed.actor.shared.v1"

# ---- G10 rung C alpha route (DESIGN g10-composition-alpha-route-DESIGN-1206.md r1, A+B confirmed
# 1404bca4 for build): a composite actor Q reads the answers its parts gave, delivered at pinned
# offsets inside its target units' window. Scope (r1 section 10): 2 parts, AND of one shared target
# label, window 12. Opt-in by the factory's `composite` field; every other actor is unchanged.
#: a composite actor's carrier schema; an older build refuses it (and its bind) by exact field set
COMPOSITE_SCHEMA = "g9.posed.actor.composite.v1"
#: a group of units that hears two answers and learns any rule over them (design
#: specs/022-unified-brain-arc/evidence/two-answers-group-DESIGN-1227.md, A+B 2026-12-27)
COMPOSITE_PAIRS = "pairs.v1"
#: a web group's solve row: this part is a question whose line and page reader were the signed ones
WEB_LINE_READY = "web-line"
#: halfway between one arrival's peak and two's (weight 1.0, both at the pinned offset, trace tau 8)
PAIRS_THRESHOLD = (
    1.3237453538768933  # 1.5 * exp(-1/8), written out: a saved group must match it exactly
)
#: alpha row (b) r1 (A+B 2026-12-06 22:15Z): the composite keyed rows' unit-own credit rule, and its
#: margin = the learnability polytope's own m (pinned equal to composite_polytope_misses' default)
COMPOSITE_CREDIT = "unit_error_v1"
COMPOSITE_MARGIN = 0.031
#: unit-to-answer path r1 (A+B 2026-12-06 22:57Z): the grown units' out on Q's posed read; the role
#: margin m_out is the factory's own value (pinned by the row's intents, never a code default)
COMPOSITE_ANSWER = "out_v1"


def out_role(out, m_out):
    """The label index a unit votes for: its LARGEST out, ahead of every other by at least m_out and
    positive. None = no role (no positive out, or a tie within m_out): no credit (B1, B's tie rule)."""
    top = max(range(len(out)), key=lambda k: out[k])  # ties -> lowest index, then refused below
    rest = max((v for k, v in enumerate(out) if k != top), default=float("-inf"))
    if out[top] <= 0.0 or out[top] - rest < m_out:
        return None
    return top


#: the out deposit's arms (path piece 2, A+B 23:03Z): S1's two arms and the neither-arm baseline
OUT_RULES = ("1a", "1b", "plain")
#: feed-path step r1 (A+B 2026-12-07 03:54Z): a composite Q reader's label teaching gated by out_arm_d 1a
READER_TEACH = "label_1a"
#: reader margin row r1 (A+B 04:13Z): the same gate, an answer counting as right only by margin m_r
READER_TEACH_MARGIN = "label_1a_margin"
#: POSED-READER RULE row (DESIGN posed-reader-rule-DESIGN-1207.md r1, A+B confirmed for build
#: 2026-12-07 09:07Z): the one answer-learning rule for EVERY posed problem: the label_1a_margin step
#: with its floor fixed by the reader, m_r = reader_d1(learner). Any factory; one-way door.
READER_TEACH_RULE = "label_margin_v1"
#: POSED-READER BAND row (DESIGN g10-posed-reader-band-DESIGN-1207.md r1, A+B 11:04Z): the reader's
#: ratchet at the canonical w_max; a one-way door on the bind factory
READER_BAND_FORM = "ratchet_v1"
#: POSED READER PA-I (DESIGN posed-reader-pa1-DESIGN-1207.md r1, A+B 21:04Z): a passive-aggressive
#: step to the D1 margin on the cold pre-teach drives, capped at C, projected by the band ratchet
READER_TEACH_PA1 = "pa1_band_v1"
#: the label_1a-family markers (one gate, `_reader_label_1a`); the reward path never runs under them
READER_TEACH_GATED = (READER_TEACH, READER_TEACH_MARGIN, READER_TEACH_RULE, READER_TEACH_PA1)
#: POSED COLD TEACH row (DESIGN posed-cold-teach-DESIGN-1207.md r1, A+B 19:35Z): the bind marker
#: (a teach deposits on its item's cold held-read features) and the teach row's version field
TEACH_KEY_COLD = "cold_v1"
COLD_TEACH_V = 2
#: POSED SLEEP INSTALL (DESIGN posed-sleep-install-DESIGN-1207.md r0 + B sec 9 + A sec 10; Luan's
#: yes to the build 2026-12-07 21:46Z): at sleep, an unsolved reader at its teach cap whose fresh
#: certificate is exactly SEPARABLE_IN_CONE (its 14 signed perturbed reads too), margin >= T, in band, gets the
#: certificate's separator INSTALLED, never learned; dormant (CONSOLIDATE_LIVE)
CONSOLIDATE_OPS = ("consolidate",)
CONSOLIDATE_V = "certificate_install_v1"
#: a night's combined skill (`instruments/combined_skill.py`): the ledger row of a try that passed, with what
#: `grow_pairs` needs, before the first birth; and how many of the 128 exam texts may be wrong
COMBINED_BUILD_KIND, COMBINED_WRONG = "combined_build", 2
INSTALLED_PROVENANCE = "certificate-installed, not learned"
SOLVED_INSTALLED = "SOLVED-INSTALLED"
SOLVED_LEARNED = "SOLVED-LEARNED"
#: Q4 (A+B): one install per night until a timing row sizes it
CONSOLIDATE_PER_NIGHT = 1
#: factory entries written by rows AFTER the bind (never bind fields)
POST_BIND_MARKS = (
    "composite_solved",
    "installed",
    "corrections",
    "rule_undo",
    "rule_probe",
    "path_held",
    "relearned",
)
#: teach_cap's registered source (A+B 2026-12-07 11:05Z item 3 owed line 1; per-problem 11:14Z): 400
#: teach EPOCHS, the L1 cap of amendment A1 (c1040d31, stated before data). The door counts teach
#: EVENTS (one learn_part_d_episode = one item), so a bind's cap is teach_cap_for(problem, seed)
TEACH_CAP_V1 = 400
#: epochs teach_cap_for compares for one item count
TEACH_CAP_EPOCHS_CHECKED = 4


def teach_cap_for(problem_id, seed):
    """A label_margin_v1 bind's teach cap in teach events: TEACH_CAP_V1 epochs x the item count of
    the problem's own first teach epoch from the registered texts, never from the caller. Raised
    only by a dated amendment after the posed-reader band lands."""
    from snn_data_lake.readout import taught_problems as tp

    _need(
        tp.growth_refusal(problem_id) is None,
        "teach_cap: a registered problem, or an (l)-admitted one (its texts give the item count)",
    )
    _need(type(seed) is int, "teach_cap: an int factory seed")
    # A 11:18Z: the cap assumes every epoch has one item count (teach_epochs samples the same item
    # list each epoch); refused if the first TEACH_CAP_EPOCHS_CHECKED epochs disagree
    sizes = {
        len(e) for e in tp.growth_problem(problem_id).teach_epochs(seed, TEACH_CAP_EPOCHS_CHECKED)
    }
    _need(
        len(sizes) == 1,
        f"teach_cap: {problem_id}'s teach epochs differ in item count {sorted(sizes)}",
    )
    if problem_id in tp.GS_PROBLEMS:  # (p) 7: each attempt is a new reader, taught GS_FIT_EPOCHS
        return tp.GS_ATTEMPTS * tp.GS_FIT_EPOCHS * sizes.pop()
    return TEACH_CAP_V1 * sizes.pop()


def reader_d1(learner):
    """D1 = lr x |phi|^2 (design sec 10.2): the drive change one +1 deposit on code i makes on code i,
    and the largest it makes on any code (Cauchy-Schwarz; rank_code is a permutation, so |phi|^2 is a
    constant of the reader). Read from the learner's own kernels: PSP and eligibility.
    The event reader (E.S1, T131 lens ruling 2026-12-15): every active line has the one tick-0 kernel,
    so |phi|^2 = k x the one line's term and depends on the percept's active-line count k. D1 is then
    returned PER ACTIVE LINE (a constant of the reader); `margin_counted` scales it by the percept's k,
    which is the drive change one +1 deposit on that percept makes on that percept."""
    _need(
        getattr(learner, "CODE_RULE", None) != READER_CODE_VRLS,
        "reader_d1: event.v3/vrls160 has no deposit kernel, so no D1",
    )
    n = learner.neurons[0]
    _need(
        all((m.lr, m.a_plus, m.tau_plus) == (n.lr, n.a_plus, n.tau_plus) for m in learner.neurons)
        and float(n.tau_plus) == float(learner.tau)
        and learner.stack is None
        and learner.naca is None,
        "reader_d1: one deposit kernel per reader, eligibility kernel = PSP kernel, no stack/naca",
    )
    if getattr(learner, "CODE_RULE", None) is not None:
        _need(learner.CODE_RULE in READER_CODES, "reader_d1: an unknown code rule")
        dt = learner.t_post - 0.0
        return float(n.lr) * (learner._psp(dt) * (n.a_plus * math.exp(-dt / n.tau_plus)))
    total = 0.0
    for k in range(learner.n_in):
        dt = learner.t_post - k
        if dt > 0.0:
            total += learner._psp(dt) * (n.a_plus * math.exp(-dt / n.tau_plus))
    return float(n.lr) * total


def check_engine_binding(config):
    """A bind factory's `engine_binding` carrier: the pre-frozen form {schedule: epochs of turns,
    projections}, or G3 (m) r3 R4's served form {schedule: "scorer_v1", job: the driver's 64-hex HMAC
    job digest, projections}, and nothing else."""
    if type(config) is dict and config.get("schedule") == SCORER_V1:
        _need(
            set(config) == {"schedule", "job", "projections"}
            and type(config["job"]) is str
            and re.fullmatch(r"[0-9a-f]{64}", config["job"]) is not None,
            "scorer_v1 engine binding: exactly schedule, job (64-hex HMAC) and projections",
        )
        _need(type(config["projections"]) is dict, "typed frozen projection carrier")
        return
    _need(
        type(config) is dict
        and (
            # G3 O4: a TRAIN pose's declared scope (validated at bind: growth_loop._check_o4_scope);
            # F5 lift: a non-zero table's law block (recomputed at bind: feed_readout.check_feed_law)
            {"schedule", "projections"}
            <= set(config)
            <= {"schedule", "projections", "scope", "feed_law", "growth_fix", "pick_sets"}
            and type(config.get("scope", {})) is dict
            and type(config.get("growth_fix", {})) is dict  # checked: growth_loop.check_growth_fix
            and type(config.get("feed_law", {})) is dict
            and config.get("pick_sets", PICK_SETS) in (PICK_SETS, PICK_EVERY_SET)
        ),
        "complete engine binding carrier",
    )
    _need(
        type(config["schedule"]) is list
        and config["schedule"]
        and all(
            type(epoch) is list
            and epoch
            and all(
                type(episode) is list
                and episode
                and all(
                    type(t) is list
                    and len(t) == 3
                    and type(t[0]) is str
                    and t[1] in {"context", "probe"}
                    for t in episode
                )
                for episode in epoch
            )
            for epoch in config["schedule"]
        ),
        "typed frozen engine schedule",
    )
    _need(type(config["projections"]) is dict, "typed frozen projection carrier")


def check_reader_lr(factory):
    """G3 N37.0 (g3-n37-reader-rate-path-DESIGN-1215.md r1): `reader_lr`, when present, is a finite
    float > 0 (stamped by the Brain's door from this boot's harness rate; never a hand value)."""
    if "reader_lr" in factory:
        v = factory["reader_lr"]
        _need(
            type(v) is float and math.isfinite(v) and v > 0.0,
            f"reader_lr: a finite float > 0, got {v!r}",
        )


#: G10 N40 rate lever (g3-n40-rate-lever-and-b7-DESIGN-1215.md sec 1, A+B): the one rule field a port
#: join may differ in, and only for a factory carrying a stamped `reader_lr`. The population's rule
#: is never rewritten: the return port deposits at the FOUNDER's rate; the lever is the reader's rate.
RATE_LEVER_EXEMPT = ("lr",)


def _rule_matches(population_rule, rule, exempt):
    """The port join's rule compare: exact apart from the `exempt` fields."""
    return {k: v for k, v in population_rule.items() if k not in exempt} == {
        k: v for k, v in rule.items() if k not in exempt
    }


def set_reader_rate(learner, rate):
    """G3 N37.0: the ONE site that sets a posed reader learner's rate (at bind; static red,
    tests/test_g10_read_sites.py): the learner and every label neuron, deposit cache rebuilt."""
    learner.lr = float(rate)
    for n in learner.neurons:
        n.lr = learner.lr
    learner._syn_delta = None


#: G3 (m): the served schedule kind, and each served family's item count (a family constant; a served
#: sitting never reads the problem's items, r4 R2')
SCORER_V1 = "scorer_v1"
SERVED_N_CODES = {"cap4d": 4}


def is_served(factory):
    """G10 N39 B3: a posed actor bound for a G3 (m) served sitting (its engine binding is scorer_v1)."""
    eb = factory.get("engine_binding")
    return type(eb) is dict and eb.get("schedule") == SCORER_V1


def served_teach_cap(problem_id):
    """A scorer_v1 bind's teach cap: TEACH_CAP_V1 epochs x the family's served item count."""
    from snn_data_lake.readout import problem_generator_pure as pg
    from snn_data_lake.readout import taught_problems as tp

    _need(tp.growth_refusal(problem_id) is None, "teach_cap: an (l)-admitted generated problem")
    family = pg.parse(problem_id)[0] if pg.is_generated(problem_id) else None
    _need(family in SERVED_N_CODES, f"teach_cap: {problem_id!r} is of no served family")
    return TEACH_CAP_V1 * SERVED_N_CODES[family]


def reader_default_lr():
    """The rate a posed reader learner is built with (its constructor's)."""
    return float(_reader_learner(["A", "B"], 0, None).neurons[0].lr)


def bound_m_r(labels, seed, reader_lr):
    """G3 N37.0 F7: the m_r a label_margin_v1 / pa1_band_v1 bind must carry when its reader is bound at
    `reader_lr` (the Brain's `posed_reader_lr()`; None = the constructor's rate): reader_d1 at that rate."""
    learner = _reader_learner(list(labels), seed, None)
    if reader_lr is not None:
        set_reader_rate(learner, reader_lr)
    return reader_d1(learner)


def check_restored_reader_lr(actor):
    """READER_LR_RESTORE (N37.0 r1 F8): after a restore loads the saved learner, its rate (the learner
    and every neuron) must equal the bind factory's `reader_lr`, when the factory carries one."""
    want = actor.factory.get("reader_lr")
    if want is None:
        return
    learner = actor.reader.learner
    _need(
        {learner.lr} | {n.lr for n in learner.neurons} == {want},
        f"READER_LR_RESTORE: the saved reader rate differs from the bind's reader_lr {want!r}",
    )


def bound_reader_lr(actor):
    """N38 witness (G3 N37.0 r1 F3): the rate this actor's reader was GIVEN at bind -- the factory's
    stamped `reader_lr` itself, never recomputed; None when the bind carried none. READER_LR_WITNESS
    refuses when the learner or any label neuron no longer holds it."""
    got = actor.factory.get("reader_lr")
    if got is not None:
        learner = actor.reader.learner
        _need(
            {learner.lr} | {n.lr for n in learner.neurons} == {got},
            f"READER_LR_WITNESS: the reader no longer holds its bound reader_lr {got!r}",
        )
    return got


def reader_weights_digest(neurons):
    """sha256 of the reader's weights, exact bits (float.hex), row by row (sleep install F3)."""
    blob = json.dumps([[float(v).hex() for v in n.w] for n in neurons], separators=(",", ":"))
    return hashlib.sha256(blob.encode()).hexdigest()


def consolidate_certificate(actor, episodes, labels):
    """Sleep install: a FRESH branch K certificate on the actor's current state (its own posed keys,
    digests, arm and rule; every label neuron taught), decided with its own signed sensitivity rule.
    Returns (diagnosis, record); the record is what the consolidate row carries."""
    from snn_data_lake.growth import capacity_certificate as cc

    learner = actor.reader.learner
    r = actor.posed_keys(episodes)
    d = cc.diagnose_posed(
        learner,
        r["keys"],
        r["turns"],
        tuple(labels),
        units=tuple(actor.units),
        digests=r["digests"],
        arm=actor.reader.arm,
        teach_mask=[True] * len(learner.neurons),
        reader_teach=actor.factory.get("reader_teach"),
    )
    log = d.log or {}
    record = {
        "kind": d.kind,
        "margin": None if log.get("margin") is None else float(log["margin"]),
        "threshold": None if log.get("threshold") is None else float(log["threshold"]),
        "w_max": canonical_out_w_max(len(learner.neurons), learner.seed),
        "digests": dict(r["digests"]),
        "at_resolution": "merged" if d.kind == "CAPACITY_AT_RESOLUTION" else "not merged",
        # A 22:10Z fold: the licence is capacity_certificate's OWN decision (PR 58 exact core: base
        # read + the 14 signed perturbations, weakest kind, any side-crossing UNRESOLVED-SENSITIVE),
        # so one rule decides both growth and install; recorded as that decision reported it
        **{
            k: copy.deepcopy(log[k])
            for k in (
                "why",
                "base_kind",
                "sensitivity_verdict",
                "sensitivity_split",
                "sensitivity_reads_run",
                "exact_seconds",
            )
            if k in log
        },
    }
    return d, record


def margin_counted(learner, features, tgt, m_r):
    """The reader margin test of label_1a_margin / label_margin_v1 (reader margin row r1), for a RIGHT
    answer: `tgt` when the target's drive leads every other label's by at least `m_r`, else -1 (never
    the target, so the arm-1a gate deposits). One body for the posed actor and the P9e S1-M teacher."""
    code = learner.encode(features)
    drives = [learner._drive(n, code) for n in learner.neurons]
    lead = drives[tgt] - max(v for k, v in enumerate(drives) if k != tgt)
    if getattr(learner, "CODE_RULE", None) is not None:  # event reader: m_r is D1 per active line
        m_r = m_r * sum(1 for t in code if t is not None)
    return tgt if lead >= m_r else -1


#: B6 dated line 2026-12-15 (P9e design r1 section 8): S1-M's band is ON, as the incumbent bind: a
#: new posed bind on the live home must carry reader_teach label_margin_v1 AND reader_band ratchet_v1
#: (Brain's READER_BAND_LIVE gate). Part B's runner passes band=S1M_BAND. Red: test_p9e_s1m_gfw B6.
S1M_BAND = True


class MarginTeacher:
    """P9e S1-M (PREREG-P9E-DRAFT s1.1; design r1 sections 3 and 8 B6-B8): label_margin_v1's teach step
    on a bare SpikingInteractionLearner, for the T131 ladder cell (no posed actor around it). One
    `teach_one(x, y)` = one teach EVENT: the pre-teach answer; if it is wrong, or right by less than
    m_r = reader_d1(learner), the learner's label step under an all-True neuron mask. The step IS
    `PosedActor._reader_label_1a` (label_margin_v1 branch), called on a stand-in actor that holds only
    this learner, the marker and m_r: one body, one arm-1a gate (P2). It records into the replay ring
    as the posed path and the ladder's R arm do; the one intended difference from the posed path is
    the ring KEY and event id (no posed turn here: None).
    `cap` = teach events per learner, counted over every task together (B7: the posed cap counts
    events cumulatively; set by a dated line, 400 x items per task on the ladder). At the cap the step
    deposits nothing and sets `cut` (P9-R11: a cut A60 or B60 VOIDs S1-M's read). `band`: False = no
    band (an unbanded posed bind); True = the posed bind's own band, canonical_out_w_max(labels,
    seed). No other band value is accepted. The arm's choice is S1M_BAND (dated line, B6)."""

    def __init__(self, learner, cap, band=False):
        _need(type(cap) is int and cap > 0, "MarginTeacher: cap is a positive int of teach events")
        _need(type(band) is bool, "MarginTeacher: band is True (canonical) or False (none)")
        self.learner, self.cap, self.events, self.cut = learner, cap, 0, False
        self.m_r = reader_d1(learner)
        if band:
            learner._g9_reader_band = canonical_out_w_max(len(learner.neurons), learner.seed)

    def teach_one(self, x, y):
        if self.events >= self.cap:
            self.cut = True
            return None
        self.events += 1
        from types import SimpleNamespace

        lr = self.learner
        answer = lr.respond(x)
        actor = SimpleNamespace(
            _teach_pass=None,
            factory={"reader_teach": READER_TEACH_RULE, "m_r": self.m_r},
            reader=SimpleNamespace(learner=lr),
        )
        value = {"neuron_mask": [True] * len(lr.neurons), "turns": [[None]]}
        PosedActor._reader_label_1a(actor, value, None, x, answer, y)
        return answer


def out_arm_d(arm, *, li, d, target, answer, stats):
    """S1's arm on one label-feedback d (a line-for-line copy of g10_selection_s1.Rule.d, PR 44
    46094d50; disclosed P2 debt: Rule.d imports this once PR 23 and PR 44 meet). `stats` (arm 1b
    only): {li: [sum, n]} of EARLIER d per label, updated in place (causal: the current d excluded)."""
    if arm == "1a":
        return 0.0 if (li == target and answer == target) else d
    if arm == "1b":
        total, n = stats.get(li, (0.0, 0))
        mean = total / n if n else 0.0
        stats[li] = [total + d, n + 1]
        return d - mean
    if arm == "plain":
        return d
    raise ValueError(f"unknown out arm {arm!r}; arms are {OUT_RULES}")


@functools.lru_cache(maxsize=64)
def canonical_out_w_max(n_labels, seed):
    """The out band of an out_v1 actor (A+B 23:03Z Q2): the canonical stack's w_max, read by the one
    accessor (`label_band`) from the stack `canonical_incumbent` attaches. Q's reader gets no stack."""
    from types import SimpleNamespace

    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack

    return label_band(SimpleNamespace(stack=PlasticityRuleStack(n_neurons=n_labels, seed=seed)))


#: the pinned delivery offsets (a_A, a_B) (r1 section 2, A+B Q2), relative to the event start
COMPOSITE_OFFSETS = (2, 2)
#: the window the offsets were gated for (alpha gate, PR 28 ae85d6a8); any other re-runs the gate
COMPOSITE_WINDOW = 12


#: G10 step 3 (DESIGN g10-composite-port-brain-DESIGN-1207.md, A+B 2026-12-07 06:00Z): the one-way
#: door marker a composite bound into a port Brain's shared population carries (older builds refuse
#: the factory by its exact field set)
COMPOSITE_PORT = "shared_v1"
#: SRC DIGEST ROW (A+B 2026-12-07 07:49Z): the retention digest of a port actor is a digest of its held
#: read's OUTPUTS (answer + every label's drive, exact float bits) on its held items, under a
#: platform/BLAS key; never of its state, which on a shared population covers every actor's rows
HELD_OUT_V = "held_out.v1"
#: drives across two KNOWN platform keys agree within this relative tolerance (answers always exact)
HELD_OUT_CROSS_KEY_RTOL = 1e-9


def platform_key():
    """The platform/BLAS key a held_out.v1 record is taken under (machine, Python, numpy, BLAS)."""
    import platform
    import sys

    import numpy as np

    try:
        blas = np.show_config(mode="dicts")["Build Dependencies"]["blas"]["name"]
    except Exception:  # a numpy without the dict form: the version alone keys it
        blas = "unknown-blas"
    v = sys.version_info
    # held_out reads run with BLAS pinned to one thread (B low 2), so the key names that pin
    return f"{platform.machine()}|py{v.major}.{v.minor}|numpy{np.__version__}|{blas}|blas1"


def held_out_digest(record):
    """sha256 of a held_out.v1 record's version, key and items (the digest field excluded)."""
    blob = json.dumps({k: record[k] for k in ("v", "key", "items")}, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def compare_held_out(a, b, known_keys):
    """Q1 (A+B 07:49Z, B's stricter form): same key -> exact equality of answers and drive bits;
    two different keys both in `known_keys` -> answers exact, drives within relative 1e-9; an
    unknown key on either side fails."""
    if a.get("v") != HELD_OUT_V or b.get("v") != HELD_OUT_V:
        return False
    if a["key"] == b["key"]:
        return a["items"] == b["items"]
    if a["key"] not in known_keys or b["key"] not in known_keys:
        return False
    if len(a["items"]) != len(b["items"]):
        return False
    for (ans_a, da), (ans_b, db) in zip(a["items"], b["items"], strict=True):
        if ans_a != ans_b or len(da) != len(db):
            return False
        for x, y in zip(da, db, strict=True):
            fx, fy = float.fromhex(x), float.fromhex(y)
            if abs(fx - fy) > HELD_OUT_CROSS_KEY_RTOL * max(abs(fx), abs(fy)):
                return False
    return True


HELD_OUT_HELD, HELD_OUT_MOVED, HELD_OUT_UNREAD = "held", "moved", "unread"
HELD_OUT_UNREAD_STATUS = "held_out UNREAD: platform key changed"


def held_out_check(brain, problem_id, stored, known_keys=()):
    """B MEDIUM fold (A+B 08:16Z): judge a stored held_out.v1 RECORD (not a bare digest) against the
    actor now. The record is re-taken under the CURRENT key and compared by `compare_held_out`.
    A stored record under another key that is not in `known_keys` (together with the current key)
    reads UNREAD, never "moved": a platform change is not a retention loss."""
    now = brain.held_output_record(problem_id)
    if stored["key"] != now["key"] and not {stored["key"], now["key"]} <= set(known_keys):
        # A 08:28Z: a stall on UNREAD after a machine move is visible, never a silent hang
        # kept apart from _g9_port_counts so spent drivers' rows still replay byte-identical
        counts = brain.__dict__.setdefault("_g9_held_out_unread_session_only", {})
        counts[problem_id] = counts.get(problem_id, 0) + 1
        brain._g9_held_out_status = (
            f"{HELD_OUT_UNREAD_STATUS} ({problem_id}: stored {stored['key']}, now {now['key']})"
        )
        return HELD_OUT_UNREAD
    return HELD_OUT_HELD if compare_held_out(stored, now, known_keys) else HELD_OUT_MOVED


#: `held_digest`'s form, written in front of it. Without it: a build before 2026-12-28, whose digest
#: covered neither the units' pulse nor their scopes
HELD_DIGEST_V = "v2:"


def held_digest_check(actor, stored):
    """Judge a stored `held_digest` against `actor` now: held, moved or unread. An older seal can't
    say whether a pulse or a scope was lost since, so at best it is unread, never held: ask the
    problem again and store a new seal. A form this build doesn't know is unread too."""
    if stored.startswith(HELD_DIGEST_V):
        return HELD_OUT_HELD if stored == actor.held_digest() else HELD_OUT_MOVED
    if ":" not in stored and stored != actor.held_digest(old=True):
        return HELD_OUT_MOVED
    return HELD_OUT_UNREAD


#: What a saved answer's read runs through besides `_source_receipt`'s files: the words' code, the lessons and
#: their right answers, linked units, memory units and their cells, the reader's block form, the pool's own tick
#: (reviewers C and D read this list)
SEAL_FILES = (
    "snn_data_lake.readout.inseparable_problem",
    "snn_data_lake.readout.taught_problems",
    "snn_data_lake.readout.block_rank",
    "snn_data_lake.sensorimotor.rank_order_coding",
    "snn_data_lake.growth.grown_cascade",
    "snn_data_lake.growth.neuron_zoo",
    "snn_data_lake.growth.lif_neuron",
    "snn_data_lake.growth.alif_neuron",
    "snn_data_lake.growth.autapse_neuron",
    "snn_data_lake.growth.dendritic_neuron",
    "snn_data_lake.reservoir.kernel_tick",
    "snn_data_lake.reservoir.kernel_state",
    "snn_data_lake.readout.problem_generator_pure",
)
SEAL_V = "seal.v1:"


def seal_source():
    """The version of the code that a seal covers: {file: sha256}, by name, so that not every landing breaks
    every seal. Taken as a process starts: later the files may be newer than the code that runs."""
    return {
        **_source_receipt(),
        **{
            name: hashlib.sha256(
                Path(importlib.import_module(name).__file__).read_bytes()
            ).hexdigest()
            for name in SEAL_FILES
        },
    }


def answer_seal(actors, problem_id, source):
    """The seal of one solved problem's recipe (old-answers amendment of 2026-12-27, section 6): its `held_digest`,
    and what that leaves out: the reader's code of the pool, `source` (`seal_source`), the machine and
    library versions (`platform_key`), and the seals of the parts it hears. "Same seal, same answers"
    is claimed on one such key only. A web group's parts are words of its lessons and have no seal."""
    actor = actors[problem_id]
    comp = actor.factory.get("composite") or {}
    parts = [] if "web" in comp else comp.get("parts", [])
    blob = json.dumps(
        [
            actor.held_digest(),
            actor.reader.code,
            source,
            platform_key(),
            [[p, answer_seal(actors, p, source)] for p in parts],
        ],
        sort_keys=True,
    )
    return SEAL_V + hashlib.sha256(blob.encode()).hexdigest()


def retention_digest(brain, problem_id):
    """Q3: the digest a retention check compares. A port (shared) actor: its held_out.v1 digest. Any
    other actor: `held_digest`."""
    actor = brain._g9_actors[problem_id]
    if getattr(actor, "shared", False):
        return brain.held_output_record(problem_id)["digest"]
    return actor.held_digest()


#: the keyed-source separator: never inside a plain label or a part id (namespacing, B)
SOURCE_SEP = ":"


def is_pairs(factory):
    """A composite of the pairs.v1 form: a group of units that hears two answers."""
    comp = factory.get("composite")
    return type(comp) is dict and comp.get("form") == COMPOSITE_PAIRS


def bound_round(factory):
    """The first teach epoch a reader was bound with, as lessons (`Turn`s), or None where the program's list is
    all there is. A problem that curiosity's picker chose was taught fewer texts than that list holds,
    and in a new process only this knows which."""
    from snn_data_lake.readout.taught_problems import Turn

    schedule = (factory.get("engine_binding") or {}).get("schedule")
    kept = (factory.get("composite") or {}).get("lessons")  # a group's own
    if not kept and type(schedule) is not list:
        return None
    return [[Turn(*turn) for turn in ep] for ep in kept or schedule[0]]


def _first_round(lessons):
    """Whether a pairs.v1 group's `lessons` (kept when its problem was picked with part of them, 2026-12-28)
    are what `PosedActor.first_round` reads: [[[text, "probe", label]], ...], no text twice."""
    from snn_data_lake.readout.taught_problems import LABELS

    return (
        type(lessons) is list
        and bool(lessons)
        and all(
            type(ep) is list
            and len(ep) == 1
            and type(ep[0]) is list
            and len(ep[0]) == 3
            and type(ep[0][0]) is str
            and ep[0][1] == "probe"
            and ep[0][2] in LABELS
            for ep in lessons
        )
        and len({ep[0][0] for ep in lessons}) == len(lessons)
    )


def pairs_check(f):
    """Why the bind factory `f` is no pairs.v1 group, or None. Every unit hears one answer of each part and
    nothing else, fires only on both, and has no vote; all four pairs of two answers occur. The reader alone
    learns, so the group is a written-out table of the pairs and the lessons say which rows mean yes."""
    from snn_data_lake.readout.taught_problems import LABELS

    if f.get("reader_code") != READER_CODE_EVENT or f.get("reader_teach") != READER_TEACH_RULE:
        return f"read by {READER_CODE_EVENT} and taught by {READER_TEACH_RULE}"
    if "credit" in f:  # an out vote needs it too
        return "no unit credit and no out vote"
    heard = {u["unit_id"]: [] for u in f["units"]}
    for r in f["attachments"]:
        sound = (r.get("sign"), r.get("weight"), r.get("delay")) == (1, 1.0, 0)
        if not sound or r.get("target") not in heard:
            return "every connection to a unit of the group, sign 1, weight 1.0, delay 0"
        heard[r["target"]].append(str(r.get("source")))
    parts = f["composite"]["parts"]
    pairs = {
        tuple(
            composite_sources([part], [label])[0] for part, label in zip(parts, pair, strict=True)
        )
        for pair in itertools.product(LABELS, LABELS)
    }
    if {tuple(sorted(h)) for h in heard.values()} != {tuple(sorted(p)) for p in pairs}:
        return "each unit hears one answer of each part, and all four pairs occur"
    for u in f["units"]:
        if any(u["w_in"]) or any(u["out"]) or u["threshold"] != PAIRS_THRESHOLD:
            return "a unit hears no word, has no vote and fires only on both answers"
        if not u["active"]:
            return "every unit is switched on, or its pair is missing"
    if any(any(row) for row in f["out_eligible"]):
        return "no unit may learn to vote"
    web = f["composite"].get("web")
    if web is not None and not (
        type(web) is dict
        and set(web) == {"lines", "yes"}
        and type(web["lines"]) is list
        and len(web["lines"]) == 2
        and all(type(line) is str and line for line in web["lines"])
        and web["yes"] in LABELS
    ):
        return "web: the two questions, in the parts' order, and the answer that means yes"
    return None


def said_facts(said):
    """What a lesson for a web group states: its two facts, yes or no, in the parts' order."""
    return type(said) is list and len(said) == 2 and all(s in ("yes", "no") for s in said)


def _web_part(row):
    """A web group's solve row holds this for each part: the question's line and the page reader's sha256
    at the mark. Its shape only: a reader that changes later undoes no mark."""
    return (
        set(row) == {"ready", "line", "reader"}
        and row["ready"] == WEB_LINE_READY
        and all(type(row[k]) is str and row[k] for k in ("line", "reader"))
    )


def web_labels(factory, said):
    """Two facts, yes or no, as the answers that a web group's parts deliver."""
    from snn_data_lake.readout.taught_problems import LABELS

    yes = factory["composite"]["web"]["yes"]
    (no,) = set(LABELS) - {yes}
    return [{"yes": yes, "no": no}[fact] for fact in said]


def _stated_problem(factory):
    """A web group's problem: each of its lessons is a text, two facts and a label."""
    from snn_data_lake.readout.taught_problems import growth_problem

    problem = growth_problem(factory["problem_id"])
    _need(
        problem.kind == "stated",
        f"WEB_FACTS_UNSTATED: {problem.id}'s lessons don't state their two facts",
    )
    return problem


def stated_lessons(factory):
    """sha256 of the lessons as the program lists them now, for a web group's mark. Each pair of facts must
    be among them: one that isn't would never be checked."""
    lessons = _stated_problem(factory).items(factory["seed"], "teach")
    pairs = set(itertools.product(("yes", "no"), repeat=2)) - {tuple(row[1:3]) for row in lessons}
    missing = "; ".join(", ".join(pair) for pair in sorted(pairs))
    _need(not pairs, f"WEB_PAIRS_UNSTATED: no lesson of {factory['problem_id']} states {missing}")
    return hashlib.sha256(json.dumps(lessons).encode()).hexdigest()


def stated_answers(factory, seed):
    """What a web group's two parts say on each lesson of its first round: the facts that the lesson itself
    states. Every check of a web group asks this, so none reads the web, a record or the clock. The list
    of lessons lives in the program: a marked group refuses another one than its mark names."""
    problem = _stated_problem(factory)
    mark = factory.get("composite_solved")
    _need(
        mark is None or mark.get("lessons") == stated_lessons(factory),
        f"WEB_LESSONS_CHANGED: {problem.id} was marked on another list of lessons",
    )
    return [web_labels(factory, item[1:3]) for item in problem.items_in_order(seed, "teach", 1)]


def check_source_namespace(names):
    """Keyed sources `part:label` can never collide with a plain label: no name holds the separator."""
    _need(
        all(type(x) is str and SOURCE_SEP not in x for x in names),
        f"SOURCE_NAMESPACE: a plain label or part id holds the keyed separator {SOURCE_SEP!r}",
    )


def composite_sources(parts, labels):
    """The keyed return sources of a composite actor, `part:label`, in part then label order."""
    check_source_namespace(list(parts) + list(labels))
    return tuple(f"{p}{SOURCE_SEP}{label}" for p in parts for label in labels)


def label_free_episode(ep):
    """Owed line (a): a part episode the door may read on demand: a non-empty list of [text, role,
    None] turns. It only REFUSES a label; no label ever reaches a part's answer (R-NO-EXPECTED-LABEL)."""
    return (
        type(ep) is list
        and bool(ep)
        and all(type(t) is list and len(t) == 3 and t[2] is None for t in ep)
    )


def composite_polytope_misses(
    x, *, m=0.031, theta=1.0, tau=8.0, window=COMPOSITE_WINDOW, role="AND", exact=False, tol=0.0
):
    """Learnability INTENTS section 3 (pre-data): the inequalities of the joint feasible polytope at
    the nine shifts of COMPOSITE_OFFSETS (`exact=True`: the pinned shift only, re-run amendment 1),
    frozen drive 0, evaluated at the learned point x = (w_GA, w_GB, w_RA, w_RB), with tolerance `tol`.
    `role` (unit-to-answer path r1): "AND" (a GOAL vote: GG fires, GR/RG/RR silent) or "NOT_AND" (a
    GREET vote: GG silent, GR/RG/RR fire); each single arrival silent in both. Returns the list of
    failed inequalities ([] = inside)."""
    return [
        (name, a, b, t)
        for name, a, b, t, lhs, fires in _composite_lines(x, tau, window, role, exact)
        if (not lhs >= theta + m - tol if fires else not lhs <= theta - m + tol)
    ]


def composite_polytope_margin(
    x, *, theta=1.0, tau=8.0, window=COMPOSITE_WINDOW, role="AND", exact=False
):
    """The achieved margin of x (re-run amendment 1): the largest m' with every inequality holding."""
    return min(
        lhs - theta if fires else theta - lhs
        for _n, _a, _b, _t, lhs, fires in _composite_lines(x, tau, window, role, exact)
    )


def _composite_lines(x, tau, window, role, exact):
    """Every line of the polytope as (name, a, b, t, lhs, fires), in the r2 order."""
    if role not in ("AND", "NOT_AND"):
        raise ValueError(f"role must be AND or NOT_AND, got {role!r}")
    w_ga, w_gb, w_ra, w_rb = x

    def psp(d):
        return math.exp(-d / tau) if d > 0 else 0.0

    combos = (("GG", w_ga, w_gb), ("GR", w_ga, w_rb), ("RG", w_ra, w_gb), ("RR", w_ra, w_rb))
    fire = {"GG"} if role == "AND" else {"GR", "RG", "RR"}
    out = []
    a0, b0 = COMPOSITE_OFFSETS
    shifts = (0,) if exact else (-1, 0, 1)
    for a in (a0 + d for d in shifts):
        for b in (b0 + d for d in shifts):
            f = max(a, b) + 1
            for name, wa, wb in combos:
                if name in fire:
                    out.append((name + " fires", a, b, f, wa * psp(f - a) + wb * psp(f - b), True))
            for t in range(1, window + 1):
                for name, wa, wb in combos:
                    if name not in fire:
                        lhs = wa * psp(t - a) + wb * psp(t - b)
                        out.append((name + " silent", a, b, t, lhs, False))
                for name, w, d in (
                    ("G_A", w_ga, t - a),
                    ("G_B", w_gb, t - b),
                    ("R_A", w_ra, t - a),
                    ("R_B", w_rb, t - b),
                ):
                    out.append((name + " alone silent", a, b, t, w * psp(d), False))
    return out


# ---- unit-source part 2: a2 OWNER-SCOPED output path (DESIGN g3-unit-output-path r1 sec 11) -------
#: G10 set grant (g10-set-grant-DESIGN-1224.md): the bind setting under which a reader may be given one
#: solved problem's units, and the start record that names the sets it may be given
PICK_SETS = "one_set.v1"
#: 5.5's report-only value: this reader may be given every offered set, and units of its own beside them.
#: Only on a home that holds a REPORT_ONLY_KIND record; no judged read takes such a brain
PICK_EVERY_SET = "report_only_many.v1"
REPORT_ONLY_KIND = "report_only_home"
SET_OFFER_KIND = "set_offer"
#: the one reason for which a solved problem's set is left out of the offer (section 5.0)
SET_LEFT_OUT = "a held-out answer was wrong, so this kind was posed again"


def _unit_ids(ids):
    return (
        type(ids) is list
        and bool(ids)
        and all(type(u) is int for u in ids)
        and ids == sorted(set(ids))
    )


def check_own_offer(row):
    """{problem: its unit ids} of a practice list's record: the sets one new problem is offered (5.0's addition
    of 2026-12-29). None is left out: that is a rule of the exam, by answers the brain doesn't have."""
    offered = row.get("offered")
    _need(
        set(row) - {"replaces"} == {"kind", "v", "problem_id", "offered"}
        and row["v"] == 2
        and type(row["problem_id"]) is str
        and type(offered) is dict
        and row["problem_id"] not in offered
        and all(_unit_ids(ids) for ids in offered.values()),
        f"SET_OFFER_FIELDS: {row!r}: one problem, and the solved ones with their unit ids",
    )
    return offered


def check_set_offer(row):
    """({problem: its unit ids} offered, the same for those left out) of a `set_offer` record. It names
    problems and units only: no text and no answer."""
    units = _unit_ids
    offered, left = row.get("offered"), row.get("left_out")
    _need(
        set(row) == {"kind", "v", "offered", "left_out"}
        and row["v"] == 1
        and type(offered) is dict
        and type(left) is dict
        and not set(offered) & set(left)
        and all(units(ids) for ids in offered.values())
        and all(
            type(r) is dict
            and set(r) == {"unit_ids", "reason"}
            and units(r["unit_ids"])
            and r["reason"] == SET_LEFT_OUT
            for r in left.values()
        ),
        f"SET_OFFER_FIELDS: {row!r}: problems with their unit ids, a left-out one with the reason "
        f"{SET_LEFT_OUT!r}",
    )
    return offered, {p: r["unit_ids"] for p, r in left.items()}


def scope_of(birth_row):
    """A unit's scope from its birth row: the tuple of reader ids its column feeds, or None for an
    a1-era row (no scope field: the unit drives every read, as before a2)."""
    scope = birth_row.get("scope")
    return None if scope is None else tuple(scope)


def granted_scopes(scopes, grant):
    """The lists after one `grant`: its reader on the list of each named unit. A NEW dict with new lists
    (`once_for` looks again only at a new object); `scopes` is left as it was."""
    pid, ids = grant["problem_id"], grant["unit_ids"]
    _need(
        all(scopes.get(u) is not None and pid not in scopes[u] for u in ids),
        f"HEARD_TWICE: {pid!r} hears one of units {ids} already",
    )
    return {**scopes, **{u: tuple(sorted((*scopes[u], pid))) for u in ids}}


def replay_scopes(births, grants):
    """11.1.1: every unit's scope rebuilt from birth rows plus grant rows in journal order; nothing else
    can widen a scope."""
    scopes = {b["unit_id"]: scope_of(b) for b in births}
    for g in grants:
        scopes = granted_scopes(scopes, g)
    return scopes


def check_scopes(population, births, grants):
    """Section 6 of the set grant: the lists a checkpoint holds are, unit by unit, those of the birth rows
    and the gifts up to it. A list widened, narrowed or lost would change what every reader hears."""
    record = replay_scopes(births, grants)
    ids = sorted(u.unit_id for u in population.units)
    bad = [u for u in ids if population.scopes.get(u) != record.get(u)]
    _need(not bad, f"SCOPES_DIFFER: the lists of units {bad} are not those of the record")


def scoped_feed(feed, scopes, actor):
    """A2: the feed `actor` reads. Column j (unit j) is zeroed when its scope excludes the actor;
    a None scope (a1-era unit) keeps its column."""
    keep = [s is None or actor in s for s in scopes]
    return [[v if k else 0.0 for v, k in zip(row, keep, strict=True)] for row in feed]


def scoped_afferents(afferents, scopes, *, sources):
    """A2 + PR 45 cascade: an afferent from unit u counts only inside scope(u). Unit d keeps the
    afferent from source u only when u is unscoped, or d's scope lies inside u's."""
    out = {}
    for d, entries in afferents.items():
        kept = []
        for entry, u in zip(entries, sources.get(d, ()), strict=True):
            su, sd = scopes.get(u), scopes.get(d)
            if su is None or (sd is not None and set(sd) <= set(su)):
                kept.append(entry)
        out[d] = tuple(kept)
    return out


#: dormancy line (A+B 2026-12-07 12:47Z): scoped_afferents is not threaded into the read yet, so a
#: scoped population refuses any cascade (a grown unit reading a grown unit) until it is
SCOPED_CASCADE_REFUSED = (
    "G9_SCOPED_CASCADE: a2 scoped units with a grown-to-grown afferent (not threaded)"
)


def refuse_scoped_cascade(scopes, unit_ids, attachments):
    """Fail closed: with any scoped unit present, an attachment whose source is a grown unit id is
    refused by name."""
    if not scopes:
        return
    ids = set(unit_ids)
    bad = [a for a in attachments if a.get("source") in ids]
    if bad:
        raise PosedRefused(f"{SCOPED_CASCADE_REFUSED}: {bad[:3]!r}")


class GrownPopulation:
    """The multi-problem port's population (design PR 30 b86631ef, build steps 1 and 2a): the grown
    units, the pool-by-unit feed and the LEARNED half of the return port (`learned`, a
    grown_code.ReturnLearned: rows and weights), in ONE object. The episode state of the return
    port is the actor's own view (`actor.port`), never here. Each actor still builds its own
    population, with the port's default wiring, so one problem is byte-identical to the build
    before it (R-SINGLE-IDENTICAL); step 2b makes the Brain own one population that every actor
    reads. Nothing here branches on a problem id."""

    #: OUT-OF-TRIAL DEPOSIT GUARD (G3 gap iii; out-of-trial-guard-HAZARDS-1228.md). False = on. True
    #: only on a restored copy (every trial's) until the Brain installs it, and inside `judging`
    judged = False

    def __init__(self):
        self._units, self.feed, self.learned = (), [], None
        #: {problem_id: actor} reading this population, so a solved one's units are known. Never
        #: saved; weak, so a copy of the population does not copy its actors
        self.holders = WeakValueDictionary()
        #: unit ids frozen by solve rows (port step 2b; flag-on Brains only, empty otherwise)
        self.frozen = frozenset()
        #: {problem_id: [ids]} per solve row (step 2d-i); `frozen` is their union
        self.frozen_by = {}
        #: [[new problem, [unsolved problems mid-episode at that bind]]] (step 2d-i, counted)
        self.mid_episode_binds = []
        #: {refused problem: [unit ids]} retires replayed while that problem's carrier was refused
        #: (step 2d-ii, B): its kept carrier predates them, so the port read names them
        self.retired_over = {}
        #: grown output band (DESIGN 2.3): ONE value per population, set once before it holds units
        self._out_band = False
        #: a2 (unit-source part 2): {unit_id: (reader ids)} from birth rows; a unit not named here
        #: is a1-era and drives every read. Empty = the build before a2, byte-identical carrier
        self.scopes = {}
        #: G3 growth fix: ids of the units born under join_law_ordinal.v3 (each delivers 1 when it
        #: fired, not a fading pulse). Empty = the build before it, byte-identical carrier
        self.equal_pulse = frozenset()

    @property
    def units(self):
        return self._units

    @units.setter
    def units(self, value):
        self.refuse_deposit(value)
        self._units = value

    def guarded_ids(self):
        """The units a solved problem relies on: every freeze set, and its own segment."""
        solved = [a.segment_ids() for a in self.holders.values() if a.reader.solved is not None]
        return self.frozen.union(*solved)

    @contextmanager
    def judging(self):
        """The guard is off inside: what is written was already decided (a journaled row's replay)."""
        was, self.judged = self.judged, True
        try:
            yield
        finally:
            self.judged = was

    def refuse_deposit(self, units, leaving=()):
        """Refused, before anything is written: `units` holds a guarded unit with another bit in any
        field but `active` (a silenced read), or lacks one that is not `leaving` (a judged retire)."""
        if self.judged:
            return
        ids = self.guarded_ids().difference(leaving)
        new = {u.unit_id: u for u in units} if ids else {}
        moved = [
            u.unit_id
            for u in self._units
            if u.unit_id in ids
            and new.get(u.unit_id) is not u
            and (u.unit_id not in new or _unit_bits(new[u.unit_id]) != _unit_bits(u))
        ]
        _need(
            not moved,
            f"OUT_OF_TRIAL_DEPOSIT: unit(s) {moved} serve a solved problem; outside a trial they "
            "keep their weights",
        )

    def heard_lists(self, problem_id):
        """The lists as `problem_id`'s held digest takes them: without the OTHER readers a gift added, for
        no answer of this one moves by a gift to them."""
        born = {} if self.learned is None else dict(self.learned.factory["birth_rows"])
        given = {
            u: set(s) - set(born[u]["scope"])
            for u, s in self.scopes.items()
            if (born.get(u) or {}).get("scope") is not None
        }
        return {
            u: [p for p in s if p == problem_id or p not in given.get(u, ())]
            for u, s in self.scopes.items()
        }

    def unit_scopes(self):
        """Per unit in `units` order: its scope tuple or None (a1)."""
        return tuple(self.scopes.get(u.unit_id) for u in self.units)

    @property
    def out_band(self):
        return self._out_band

    @out_band.setter
    def out_band(self, value):
        _need(type(value) is bool, "out_band is a bool")
        _need(
            value == self._out_band or not self.units,
            "out_band is fixed once the population holds units (immutable before any deposit)",
        )
        self._out_band = value

    def freeze(self, problem_id, ids):
        self.frozen_by[problem_id] = list(ids)
        self.frozen = frozenset(u for v in self.frozen_by.values() for u in v)

    def state(self):
        """The ONE population carrier (step 2d-i P1): units, feed, the learned half, frozen_by."""
        learned = self.learned
        saved = {
            "schema": "g9.posed.population.v1",
            "units": unit_rows(self.units),
            "feed": copy.deepcopy(self.feed),
            "learned": None
            if learned is None
            else {
                "factory": copy.deepcopy(learned.factory),
                "rows": copy.deepcopy(learned.rows),
                "weights": list(learned.weights),
            },
            "frozen_by": copy.deepcopy(self.frozen_by),
            "mid_episode_binds": copy.deepcopy(self.mid_episode_binds),
            "retired_over": copy.deepcopy(self.retired_over),
        }
        if self.out_band:  # DESIGN 2.3: bound ON = schema v2, refused by older builds (fail-closed)
            saved.update(schema="g9.posed.population.v2", out_band=True)
        if self.scopes:  # a2: an older build refuses the unknown field (fail-closed, 11.4)
            saved["scopes"] = {str(k): list(v) for k, v in sorted(self.scopes.items())}
        if self.equal_pulse:  # as scopes: an older build refuses the unknown field
            saved["equal_pulse"] = sorted(self.equal_pulse)
        return saved

    @classmethod
    def from_state(cls, saved):
        from snn_data_lake.growth.grown_code import ReturnLearned
        from snn_data_lake.readout import _IXN_INTENTS

        fields = {
            "schema",
            "units",
            "feed",
            "learned",
            "frozen_by",
            "mid_episode_binds",
            "retired_over",
        }
        scopes = saved.get("scopes") if type(saved) is dict else None
        if scopes is not None:
            _need(type(scopes) is dict and scopes, "a2 scopes: a non-empty dict")
            saved = {k: v for k, v in saved.items() if k != "scopes"}
        pulse = saved.get("equal_pulse") if type(saved) is dict else None
        if pulse is not None:
            _need(
                type(pulse) is list and pulse and all(type(u) is int for u in pulse),
                "equal_pulse: a non-empty list of unit ids",
            )
            saved = {k: v for k, v in saved.items() if k != "equal_pulse"}
        _need(
            type(saved) is dict
            and (
                set(saved) == fields
                and saved["schema"] == "g9.posed.population.v1"
                or set(saved) == fields | {"out_band"}
                and saved["schema"] == "g9.posed.population.v2"
                and saved["out_band"] is True
            )
            and type(saved["frozen_by"]) is dict
            and type(saved["mid_episode_binds"]) is list,
            "complete population carrier",
        )
        out = cls()
        out.out_band = saved.get("out_band", False)
        out.units = units_from_rows(saved["units"], len(_IXN_INTENTS))
        out.feed = copy.deepcopy(saved["feed"])
        lr = saved["learned"]
        out.learned = (
            None
            if lr is None
            else ReturnLearned(
                copy.deepcopy(lr["factory"]), copy.deepcopy(lr["rows"]), list(lr["weights"])
            )
        )
        for pid, ids in sorted(saved["frozen_by"].items()):
            out.freeze(pid, ids)
        out.mid_episode_binds = copy.deepcopy(saved["mid_episode_binds"])
        out.retired_over = copy.deepcopy(saved["retired_over"])
        out.scopes = {int(k): tuple(v) for k, v in (scopes or {}).items()}
        out.equal_pulse = frozenset(pulse or ())
        return out

    def restore_in_place(self, saved):
        """Roll the population back to `saved` (a `state()`), keeping the learned half's identity
        (every actor's view holds it)."""
        other = type(self).from_state(saved)
        _need(other.out_band == self.out_band, "out_band is fixed per population")
        self._units, self.feed, self.scopes = other.units, other.feed, other.scopes
        self.equal_pulse = other.equal_pulse
        if self.learned is not None and other.learned is not None:
            self.learned.factory.clear()
            self.learned.factory.update(other.learned.factory)
            self.learned.rows[:] = other.learned.rows
            self.learned.weights[:] = other.learned.weights
        else:
            _need(self.learned is None and other.learned is None, "population learned half")
        self.frozen_by, self.frozen = other.frozen_by, other.frozen
        self.mid_episode_binds = other.mid_episode_binds
        self.retired_over = other.retired_over


def _unit_bits(u):
    """A unit's fields as exact text, `active` left out."""
    floats = [[float(v).hex() for v in x] for x in (u.w_in, u.out, (u.threshold,))]
    return floats, u.window, u.sign, repr(u.pre), u.depth, u.chain


def _without(population, uid):
    """Port step 2d-ii: a NEW population without unit `uid`. Its unit row, feed column, return
    rows (with their weights) and port-factory entries leave together; every other entry keeps its
    bytes and order. `frozen_by` is the solve rows' record and stays as written."""
    out = type(population).from_state(population.state())
    out.judged = population.judged
    ids = [u.unit_id for u in out.units]
    _need(uid in ids, "retire names a unit the population holds, by its id")
    k = ids.index(uid)
    out._units = out.units[:k] + out.units[k + 1 :]  # the judged retire takes the unit out
    out.feed = [row[:k] + row[k + 1 :] for row in out.feed]
    lr = out.learned
    keep = [i for i, r in enumerate(lr.rows) if r["target"] != uid]
    lr.rows[:] = [lr.rows[i] for i in keep]
    lr.weights[:] = [lr.weights[i] for i in keep]
    f = lr.factory
    f["targets"] = [t for t in f["targets"] if t != uid]
    f["birth_rows"] = [p for p in f["birth_rows"] if p[0] != uid]
    f["attachments"] = [a for a in f["attachments"] if a["target"] != uid]
    if "wiring_refused" in f:
        f["wiring_refused"] = [p for p in f["wiring_refused"] if p[1] != uid]
    return out


def _with_units(population, own, new_ids):
    """Shared-admit row (y): a NEW population = `population` plus the units `new_ids` taken from
    `own` (the admitting actor built on its own segment): their unit rows, feed columns, learned
    rows with their weights and port-factory entries, appended after every held entry in `_join`'s
    append order (new ids above every held id). Every held entry keeps its bytes and order."""
    out = type(population).from_state(population.state())
    out.judged = population.judged
    _need(
        min(new_ids) > max((u.unit_id for u in out.units), default=-1),
        "port append: new unit ids must exceed every held id (append order = id order)",
    )
    cols = {u.unit_id: k for k, u in enumerate(own.units)}
    _need(all(i in cols for i in new_ids), "the admitting actor's own build holds the new units")
    _need(len(out.feed) == len(own.feed), "one pool width per population")
    out.units = tuple(out.units) + tuple(own.units[cols[i]] for i in new_ids)
    out.feed = [a + [b[cols[i]] for i in new_ids] for a, b in zip(out.feed, own.feed, strict=True)]
    out.scopes.update({i: own.scopes[i] for i in new_ids if i in own.scopes})  # a2
    out.equal_pulse |= own.equal_pulse & set(new_ids)
    sl, ol, new = out.learned, own.learned, set(new_ids)
    _need(
        set(ol.factory["sources"]) <= set(sl.factory["sources"]),
        "one return source vocabulary per population (a shared admit adds no source)",
    )
    keep = [k for k, r in enumerate(ol.rows) if r["target"] in new]
    sl.rows.extend(copy.deepcopy(ol.rows[k]) for k in keep)
    sl.weights.extend(ol.weights[k] for k in keep)
    for key in ("targets", "birth_rows", "attachments"):
        pick = {
            "targets": lambda t: t in new,
            "birth_rows": lambda p: p[0] in new,
            "attachments": lambda a: a["target"] in new,
        }[key]
        sl.factory[key].extend(copy.deepcopy(x) for x in ol.factory[key] if pick(x))
    return out


def population_prefix_holds(before, population):
    """Guard 2 over the whole population (step 2d-i P5): after an append, every held unit, feed
    column, return row, weight (bit for bit), factory entry and freeze row is unchanged."""
    import struct

    after = population.state()
    n, lb, la = len(before["units"]), before["learned"], after["learned"]
    r = len(lb["rows"])
    grown = ("targets", "birth_rows", "attachments", "sources")  # sources: S1 union, prefix kept
    sb, sa = lb["factory"]["signs"], la["factory"]["signs"]
    _need(
        all(sa.get(k) == v for k, v in sb.items()),
        "guard 2: an append moved a held unit, feed column, row, weight or freeze row",
    )
    _need(
        after["units"][:n] == before["units"]
        and all(a[:n] == b for a, b in zip(after["feed"], before["feed"], strict=True))
        and la["rows"][:r] == lb["rows"]
        and struct.pack(f"{r}d", *la["weights"][:r]) == struct.pack(f"{r}d", *lb["weights"])
        and all(la["factory"][k][: len(lb["factory"][k])] == lb["factory"][k] for k in grown)
        and all(
            la["factory"][k] == v for k, v in lb["factory"].items() if k not in (*grown, "signs")
        )
        and after["frozen_by"] == before["frozen_by"],
        "guard 2: an append moved a held unit, feed column, row, weight or freeze row",
    )


def fixed_parts(factory):
    """A `copy.deepcopy` memo that hands on the bound schedule and projections themselves (see
    `PosedActor._factory_copy`: nothing edits them after the bind)."""
    bound = factory.get("engine_binding") or {}
    return {id(bound[k]): bound[k] for k in ("schedule", "projections") if k in bound}


def _population_field(name):
    return property(
        lambda self: getattr(self.population, name),
        lambda self, value: setattr(self.population, name, value),
    )


class PosedActor:
    """Real pool, Part D reader, actual grown segment/feed and plastic return state."""

    #: G10 E5.10 seam: the served turn handler sets a list here for one scored read; `_pose` hands
    #: the read's start state out through it (never serialized: not in state_dict)
    _g10_routing_capture = None

    #: POSED COLD TEACH r1: which pass of a `teach_v: 2` event is running ("cold", "warm"), else None.
    #: Set only by `_cold_pass_only` / `_warm_pass_only` for the duration of one `_effect`.
    _teach_pass = None

    #: G9 A4-shuf: True while `read_pair` reads a first text whose answer goes back as its opposite.
    _send_opposite = False

    # the actor's units and feed live in its GrownPopulation (port build step 1); its return
    # port is its own EPISODE view whose learned half is `population.learned` (step 2a)
    units = _population_field("units")
    feed = _population_field("feed")

    def __init__(self, factory, birth_records, reservoir_of, population=None, *, attach=False):
        """`population` (multi-problem port step 2d-i, flag-on Brains only): the Brain's shared
        population. The actor is built on its own segment as before, then JOINS it: appended
        (`attach=False`, a bind) or checked already present (`attach=True`, a restore)."""
        import numpy as np

        self.population = GrownPopulation()
        self.population.out_band = factory.get("out_band", False)
        #: True once this actor's segment sits in a population another actor joined (step 2d-i):
        #: its carrier then holds its segment and episode view only (P1), its rollback leaves the
        #: population to the Brain's one snapshot (P3)
        self.shared = False

        from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3
        from snn_data_lake.growth.grown_code import GrownReturnPort
        from snn_data_lake.growth.grown_feed import check_feed
        from snn_data_lake.readout import _IXN_INTENTS
        from snn_data_lake.readout import taught_problems as tp

        _bind_checked(
            {
                "op": "bind",
                "problem_id": factory["problem_id"],
                # a carrier's factory may hold the marks its later rows wrote (a composite's solve
                # row, a sleep install); the bind check reads the bind fields only (sleep install
                # dev-gate finding 2026-12-07: a restore or codec copy of a marked actor refused)
                "factory": {k: v for k, v in factory.items() if k not in POST_BIND_MARKS},
            }
            # step 3: the marker is written only by a port Brain's door, whose journaled bind value
            # carries population True (checked there); this structural re-check mirrors that value
            | ({"population": True} if "composite_port" in factory else {})
        )
        _need(tp.growth_refusal(factory["problem_id"]) is None, "registered problem")
        compose_bind_check(factory)
        self.factory = copy.deepcopy(factory, fixed_parts(factory))
        if self._path() is not None:  # a G9 path arm may change this problem's encoder
            reservoir_of = self._path().carrying(self.factory, reservoir_of)
        self.reader = OwnedPartDReader(
            tp.growth_problem(factory["problem_id"]),
            tuple(factory["labels"]),
            factory["seed"],
            factory["arm"],
            reservoir_of,
            code=factory.get("reader_code"),
        )
        self.population.holders[factory["problem_id"]] = self
        _need(self.reader.labels == tuple(_IXN_INTENTS), "canonical ordered output vocabulary")
        if factory.get("reader_teach") in (READER_TEACH_RULE, READER_TEACH_PA1):
            self.reader.rule = factory["reader_teach"]
        if "reader_band" in factory:  # band row r1: the one accessor's value, never another
            band = canonical_out_w_max(len(factory["labels"]), factory["seed"])
            _need(
                factory["reader_band"]["w_max"] == band,
                f"reader_band: w_max must equal the canonical accessor's ({band})",
            )
            self.reader.learner._g9_reader_band = band
        if "reader_lr" in factory:  # G3 N37.0: bound before the m_r pin is judged
            set_reader_rate(self.reader.learner, factory["reader_lr"])
        _need(
            factory.get("reader_teach") not in (READER_TEACH_RULE, READER_TEACH_PA1)
            or factory["m_r"] == reader_d1(self.reader.learner),
            "m_r: label_margin_v1's / pa1_band_v1's floor must equal the reader's D1 (lr x |phi|^2)",
        )
        check_source_namespace(self.reader.labels)
        self.units = units_from_rows(factory["units"], len(_IXN_INTENTS))
        _need(
            type(factory["out_eligible"]) is list
            and len(factory["out_eligible"]) == len(self.units)
            and all(
                type(m) is list and len(m) == len(_IXN_INTENTS) and all(type(b) is bool for b in m)
                for m in factory["out_eligible"]
            ),
            "complete actual grown-output eligibility mask",
        )
        born = {r["unit_id"]: r for r in factory["birth_rows"]}
        if factory["population_origin"] == "born":
            _need(
                len(born) == len(factory["birth_rows"])
                and set(born) == {u.unit_id for u in self.units}
                and all(birth_records.get(k) == r for k, r in born.items()),
                "actual same-lake IMMORTAL birth rows, not caller assertions",
            )
            _need(
                all(r["problem_id"] == factory["problem_id"] for r in born.values()),
                "wrong posing population",
            )
            from snn_data_lake.gates.unit_label_gate import require_admissible

            require_admissible(
                born.values(),
                resolve_problem=lambda p: tp.growth_refusal(p) is None,
                known_unit=lambda uid: False,
            )
        else:
            _need(not born, "constructed arms are not admissions and carry no birth rows")
            born = {
                u.unit_id: {**row, "origin": "constructed"}
                for u, row in zip(self.units, unit_rows(self.units), strict=True)
            }
        # a2: a birth row's scope (birth + grants rebuild it; no grant exists before S2)
        self.population.scopes = {
            k: scope_of(r) for k, r in sorted(born.items()) if scope_of(r) is not None
        }
        refuse_scoped_cascade(
            self.population.scopes, [u.unit_id for u in self.units], factory["attachments"]
        )
        # G3 growth fix: v3 is a gain AND a pulse; a binding with one and births with the other
        # (either way round) would read under neither law
        law = (factory.get("engine_binding") or {}).get("feed_law") or {}
        v3 = {k for k, r in born.items() if r.get("feed_law") == JOIN_LAW_ORDINAL_V3}
        _need(
            v3 == (set(born) if law.get("name") == JOIN_LAW_ORDINAL_V3 else set()),
            "FEED_LAW_PULSE: the birth rows and the binding name different feed laws",
        )
        if is_pairs(factory):  # the form says how its units are heard, born or placed by hand
            v3 |= {u.unit_id for u in self.units}
        self.population.equal_pulse = frozenset(v3)
        _need(
            all(u.unit_id in v3 for u in self.units if u.cell),
            "MEMORY_PULSE: a memory unit is heard under join_law_ordinal.v3 only",
        )
        feed = np.asarray(factory["w_feed"])
        _need(
            feed.dtype.kind in "fiu"
            and feed.shape == (self.reader.born, len(self.units))
            and self.reader.drive._pool.n >= self.reader.born,
            "real pool x unit feed matrix; no shape coercion",
        )
        check_feed(feed, self.units)
        self.feed = feed.astype(np.float64).tolist()
        _need(
            type(factory["t_post_g"]) is float
            and math.isfinite(factory["t_post_g"])
            and (not self.units or factory["t_post_g"] > max(u.window for u in self.units)),
            "explicit source-bound grown-segment read time",
        )
        self.port = None
        rule = self._return_rule()
        if self.units:
            self.port = GrownReturnPort(
                self.units,
                born,
                self.reader.labels + self.composite_keys(),
                factory["source_signs"],
                factory["attachments"],
                rule,
            )
        else:
            _need(not factory["attachments"], "empty pre-growth segment cannot have return targets")
        if "composite" in factory:  # alpha route r1: scope pins, before the actor exists
            _need(
                self.port is not None
                and all(
                    q in tp.PROBLEMS or q in tp.EXAM_PROBLEMS for q in factory["composite"]["parts"]
                )
                and all(u.window == COMPOSITE_WINDOW for u in self.units),
                "composite: registered parts and target units of the gated window (12)",
            )
            # G10 step 3 (S): a composite joins a port population only under its marker
            _need(
                population is None or factory.get("composite_port") == COMPOSITE_PORT,
                "composite: a shared-population join needs composite_port shared_v1 (step 3)",
            )
        self.population.learned = None if self.port is None else self.port._learned
        if population is not None:
            self._join(population, attach)
        self.reader.return_port = self.port  # state_mark's digest covers the port's weights
        self.clock = 0.0
        self.last_event_id = None
        self.return_neutered = False
        self.last_held_afferents = None  # gate 10: digest of the last held read's afferents
        self.reads = self.teaches = 0
        # the count at the last lesson that made a deposit, or heard or left a waiting return signal
        self.busy = 0
        # path piece 2 (A+B 23:12Z fold 2): S1 arm 1b's per-label sums, LEARNED state (carrier,
        # held digest, snapshot); empty unless an out_v1 actor runs arm 1b
        self.out_stats = {}

    def _return_rule(self):
        """The reader's one Part D local rule profile: the return port's `rule` (one derivation for a
        port the actor builds and for a unit-less actor's declared return spec)."""
        n = self.reader.learner.neurons[0]
        rule = {
            k: float(getattr(n, k))
            for k in ("lr", "a_plus", "a_minus", "tau_plus", "tau_minus", "tau_e")
        }
        _need(
            all(
                {k: float(getattr(other, k)) for k in rule} == rule
                for other in self.reader.learner.neurons
            ),
            "one actual Part D local rule profile",
        )
        return rule

    def declared_return_spec(self):
        """The factory-declared return spec: the sources, signs, rule and wiring the port this actor
        builds would carry (GrownReturnPort's factory fields; PosedActor passes no wiring)."""
        sources = list(self.reader.labels + self.composite_keys())
        return {
            "sources": sources,
            "signs": {x: self.factory["source_signs"][x] for x in sources},
            "rule": self._return_rule(),
        }

    def composite_keys(self):
        """The keyed return sources (`part:label`) of a composite actor; () for every other."""
        comp = self.factory.get("composite")
        return () if comp is None else composite_sources(comp["parts"], self.reader.labels)

    def posed_keys(self, episodes, *, held_check=True):
        """Gate 10 (design gate10-posed-certificate-DESIGN-1206.md r1, sections 2-4): the code the posed
        read actually uses, for each episode (a list of [text, role, target] turns): the reader
        learner's OWN `encode` of the probe turn's features, computed by `_turn_features` (the read's one
        implementation) on a COPY of this actor's fork, reset per episode exactly as an event resets it,
        with every driving unit and an empty-arrival port (ruling H: the cold read's input). Nothing on the actor, its fork or
        its port changes. Returns {"keys", "turns", "digests"}; the digests name every input of the key
        (r1 point 2 + the reader's encoding, A+B 02:16Z), so any change reads STALE."""
        _need(self.reader.reread_owed is None, "GATE10_REFUSED: a structure resume is outstanding")
        _need(
            "composite" not in self.factory,
            "GATE10_REFUSED: composite actor, no composite gate-10 key (alpha route r1, A+B Q4)",
        )
        learner = self.reader.learner
        from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

        _need(
            type(learner) is SpikingInteractionLearner,
            "GATE10_REFUSED: no known encoding for this reader learner class (rank.v0 names "
            "SpikingInteractionLearner only)",
        )
        pool = copy.deepcopy(self.reader.drive._pool)  # the actor's fork is never driven here
        # ruling H (A+B 02:35Z, merged from PR 48): a judged read starts from an empty-arrival port,
        # so the key reads the cold code: no queued arrival reaches it, whatever teaching left.
        # (neutered=True = the port's empty context: same validation, same dict as a cold read)
        afferents = (
            {} if self.port is None else self.port.context(self.units, self.clock, neutered=True)
        )
        keys, turns_out, post_reset = [], [], set()
        for episode in episodes:
            turns = [[t[0], t[1], None] for t in episode]
            pool.reset_carriers()  # as `_effect` resets before every event
            pool.count = 0
            post_reset.add(pool.fingerprint())
            features, _, _ = self._turn_features(pool, turns, learner.tau, afferents)
            keys.append(tuple(int(r) for r in learner.encode(features)))
            turns_out.append(tuple((t[0], t[1]) for t in turns))
        _need(
            len(post_reset) <= 1, "GATE10_REFUSED: the fork's post-reset state differs per episode"
        )
        # cold teach r1 Q4 (A+B 19:35Z): the HELD READ defines the key. Each key is checked against
        # the code `read_held` encodes for the same episode; any difference fails closed by name and
        # is never re-keyed. Nothing on the actor changes (read_held rolls back; its afferent record
        # is put back as it was). `held_check=False`: ONLY `growth_loop.witness_column`, whose staged
        # unit has no return rows, so no held read can be taken on it (2026-12-08 counted-run
        # finding); its column is design-time, and the licence it serves is read with the check on.
        had = "last_held_afferents" in self.__dict__
        kept = self.__dict__.get("last_held_afferents")
        prior = learner.__dict__.get("_g9_key_capture")
        held = []
        try:
            for episode in episodes if held_check else ():
                rows = []
                learner.__dict__["_g9_key_capture"] = rows
                self.read_held([[t[0], t[1], None] for t in episode])
                held.append(rows[-1]["code"] if rows else None)
        finally:
            learner = self.reader.learner
            if prior is None:
                learner.__dict__.pop("_g9_key_capture", None)
            else:
                learner.__dict__["_g9_key_capture"] = prior
            if had:
                self.last_held_afferents = kept
            else:
                self.__dict__.pop("last_held_afferents", None)
        pairs = zip(keys, held, strict=True) if held_check else ()
        bad = [k for k, (x, y) in enumerate(pairs) if tuple(x) != y]
        _need(
            not bad,
            f"GATE10_REFUSED: KEY_MISMATCH on episodes {bad}: posed_keys differs from the held "
            "read's code (the held read defines the key; recorded as a finding, never re-keyed)",
        )

        def digest(value):
            return hashlib.sha256(
                json.dumps(value, sort_keys=True, default=repr).encode()
            ).hexdigest()

        return {
            "keys": keys,
            "turns": turns_out,
            "digests": {
                "fork": digest([sorted(post_reset), sorted(getattr(pool, "_left", ()))]),
                "units": digest(
                    [
                        [
                            u.unit_id,
                            list(u.w_in),
                            u.threshold,
                            u.window,
                            u.sign,
                            list(u.out),
                            u.active,
                            *([u.cell] if u.cell else []),
                        ]
                        for u in sorted(self.units, key=lambda u: u.unit_id)
                    ]
                ),
                "feed": digest(self.feed),
                "afferents": afferent_digest(afferents),
                # A+B 02:26Z: the certificate supplies "rank.v0" for the incumbent class named
                # exactly (refused otherwise, above); OWED: read the learners' ENCODING constant
                # once the reader-adoption build adds it, and drop this default
                "encoding": digest(
                    [
                        "rank.v0",
                        type(learner).__qualname__,
                        learner.n_in,
                        learner.t_post,
                        learner.tau,
                    ]
                ),
            },
        }

    def segment_ids(self):
        """This actor's own units (its factory segment; bookkeeping under the port)."""
        return [r["unit_id"] for r in self.factory["units"]]

    def picks_sets(self):
        """Posed with the setting under which it may be given a solved problem's units (G10)."""
        return "pick_sets" in (self.factory.get("engine_binding") or {})

    def picks_every_set(self):
        """Posed with the report-only setting (5.5): more than one set, and units of its own beside them."""
        binding = self.factory.get("engine_binding") or {}
        return binding.get("pick_sets") == PICK_EVERY_SET

    def open_rows(self):
        """The return mask of this actor's lessons: every row; with `pick_sets` only the rows of units
        whose list is this problem alone (g10-set-grant-DESIGN-1224.md section 4). The training core
        takes no partial mask, so with the setting the engine teaches: equal results, slower."""
        rows, mine = () if self.port is None else self.port.rows, (self.factory["problem_id"],)
        if not self.picks_sets():
            return [True] * len(rows)
        return [self.population.scopes.get(r["target"]) == mine for r in rows]

    def segment_units(self):
        ids = set(self.segment_ids())
        return tuple(u for u in self.units if u.unit_id in ids)

    def segment_feed(self):
        ids = set(self.segment_ids())
        cols = [k for k, u in enumerate(self.units) if u.unit_id in ids]
        return [[row[k] for k in cols] for row in self.feed]

    def _join(self, shared, attach):
        """Step 2d-i P5: every check BEFORE any write; then append (or verify on restore)."""
        from snn_data_lake.growth.grown_code import GrownReturnPort

        own_units, own_feed, own = self.population.units, self.population.feed, self.port
        # N39 B3 r3 (a): a unit-less actor joins on its factory-declared return spec; it appends
        # nothing and reads the population's units through a view of the kind it would build
        _need(
            shared.learned is not None,
            "port actors hold units"
            if own is not None
            else "a unit-less join needs a population with units (F8: no learned half to read yet)",
        )
        _need(own is not None or not own_units, "port actors hold units")
        _need(
            shared.out_band == self.population.out_band,
            "one out_band per population: a join between bound-ON and bound-OFF is refused",
        )
        sl, ol = shared.learned, None if own is None else own._learned
        of = own._learned.factory if own is not None else self.declared_return_spec()
        # G10 step 3 S1 (A+B 06:00Z): the population's vocabulary is the union of the plain labels
        # and every composite's keyed sources (keyed rows exist only on composite targets); the
        # plain prefix, each source's sign, the rule and the wiring stay single
        ss, os_ = sl.factory["sources"], of["sources"]
        plain = [x for x in os_ if SOURCE_SEP not in x]
        _need(
            ss[: len(plain)] == plain
            and [x for x in ss if SOURCE_SEP not in x] == plain
            and all(sl.factory["signs"].get(x, v) == v for x, v in of["signs"].items())
            and _rule_matches(
                sl.factory["rule"],
                of["rule"],
                RATE_LEVER_EXEMPT if "reader_lr" in self.factory else (),
            )
            and sl.factory.get("wiring") == of.get("wiring"),
            "one return source vocabulary, sign set, rule and wiring per population",
        )
        _need(
            not attach or set(os_) <= set(ss), "actor segment differs from the population carrier"
        )
        _need(
            self.factory["t_post_g"] > max((u.window for u in shared.units), default=0),
            "explicit source-bound grown-segment read time (over the population's units)",
        )
        own_ids = [u.unit_id for u in own_units]
        if own is None:
            _need(
                not any(SOURCE_SEP in x for x in os_),
                "a unit-less join adds no keyed source (a composite holds units)",
            )
        elif attach:
            from dataclasses import fields

            def bind_fields(u):
                return {f.name: getattr(u, f.name) for f in fields(u) if f.name != "out"}

            by_id = {u.unit_id: u for u in shared.units}
            col = {u.unit_id: k for k, u in enumerate(shared.units)}
            held = {r["target"] for r in sl.rows}
            # a unit's learned `out` is carrier state (out_v1 deposits move it after bind; the factory
            # keeps the bind out): the segment check compares every other field, and the attaching
            # actor reads the carrier's units (unit-source re-cut dev finding, 2026-12-07: every
            # shared admit refused once a composite's out had learned)
            _need(
                all(
                    u.unit_id in by_id and bind_fields(by_id[u.unit_id]) == bind_fields(u)
                    for u in own_units
                )
                and set(own_ids) <= held
                and self.population.equal_pulse == shared.equal_pulse & set(own_ids)
                and all(r in sl.rows for r in ol.rows)
                and all(
                    [row[col[i]] for i in own_ids] == mine
                    for row, mine in zip(shared.feed, own_feed, strict=True)
                ),
                "actor segment differs from the population carrier",
            )
        else:
            _need(
                min(own_ids) > max((u.unit_id for u in shared.units), default=-1),
                "port append: new unit ids must exceed every held id (append order = id order)",
            )
            _need(len(shared.feed) == len(own_feed), "one pool width per population")
            shared.units = tuple(shared.units) + tuple(own_units)
            shared.feed = [a + b for a, b in zip(shared.feed, own_feed, strict=True)]
            shared.scopes.update(self.population.scopes)  # a2: scopes ride the append
            shared.equal_pulse |= self.population.equal_pulse
            for key in ("targets", "birth_rows", "attachments"):
                sl.factory[key].extend(copy.deepcopy(ol.factory[key]))
            sl.rows.extend(ol.rows)
            sl.weights.extend(ol.weights)
            for x in os_:  # S1: keyed sources append after every held source (prefix kept)
                if x not in sl.factory["signs"]:
                    sl.factory["sources"].append(x)
                    sl.factory["signs"][x] = ol.factory["signs"][x]
        self.population = shared
        shared.holders[self.factory["problem_id"]] = self
        self.port = own.view_on(sl) if own is not None else GrownReturnPort.episode_view(sl)
        self.shared = True

    def grow_view(self):
        """After an append, this actor's episode view spans the new rows (sparse: no memory)."""
        if self.port is not None:
            for v in (self.port.eligibility, self.port.pre, self.port.post):
                v.n = len(self.port.rows)

    def _factory_copy(self):
        """A copy of the factory for a snapshot, a saved state or a restaged actor. The bound schedule
        and projections go in by reference: nothing edits them after the bind, and every taught text
        takes several copies of every actor (G3 growth rehearsal, 2026-12-23: over half the teaching
        time)."""
        return copy.deepcopy(self.factory, fixed_parts(self.factory))

    def snapshot(self):
        if self.shared:  # P3: the population (units, feed, learned half) is the Brain's snapshot
            port = self.port.episode_state()
            units = feed = None
        else:
            port = None if self.port is None else self.port.state_dict()
            units, feed = self.units, copy.deepcopy(self.feed)
        return {
            "shared": self.shared,
            "factory": self._factory_copy(),
            "neutered": self.return_neutered,
            "reader": self.reader.snapshot(),
            "port": port,
            "units": units,
            "feed": feed,
            "clock": self.clock,
            "event": self.last_event_id,
            "reads": self.reads,
            "teaches": self.teaches,
            "busy": self.busy,
            "out_stats": copy.deepcopy(self.out_stats),
        }

    def rollback(self, snap):
        self.factory, self.return_neutered = snap["factory"], snap["neutered"]
        self.out_stats = copy.deepcopy(snap["out_stats"])
        self.reader.rollback(snap["reader"])
        self.shared = snap["shared"]  # a failed join rolls an actor back to its own population
        if self.shared:
            self.port.load_episode_state(snap["port"])
        else:
            if self.port is not None:
                self.port.load_state_dict(snap["port"])
            self.population._units, self.feed = snap["units"], snap["feed"]
        self.clock, self.last_event_id = snap["clock"], snap["event"]
        self.reads, self.teaches = snap["reads"], snap["teaches"]
        self.busy = snap["busy"]

    def apply(self, value, *, owner, event_id):
        """The owner has already admitted the exact canonical source; no second emit."""

        source = posed_source(value)
        _need(
            owner._r2_fault is None
            and owner._g9_actors[self.factory["problem_id"]] is self
            and owner._g9_apply_receipt
            == {
                "event_id": event_id,
                "problem_id": self.factory["problem_id"],
                "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
            },
            "no owner/common-writer admitted-effect binding",
        )
        # the door ran `validate_effect` on this value and this actor just before: read the text once
        return self.effect(value, event_id=event_id, percept_checked=True)

    def _arrivals(self, neutered, delivered):
        """The return arrivals this event's units read with."""
        path = self._path()
        neutered = neutered or path is not None and path.return_off(self.factory)
        got = self.port.context(self.units, self.clock, neutered=neutered, delivered=delivered)
        return got if path is None else path.arrivals(self.factory, got)

    def _path(self):
        """The module that changes one path of this problem's read (a G9 arm), or None."""
        if "path" not in self.factory:
            return None
        from snn_data_lake.readout import posed_path

        return posed_path

    def _event_percept_check(self, value):
        """T131 reader_code (lens D fold 2026-12-15): the E.S1 reader refuses a percept with no fired
        line or a non-0/1 feature. Read here, on a copy of the actor's pool and under the arrivals the
        event will read with, so the refusal comes BEFORE the writer appends (never an unreplayable
        row that closes the latch). Pure: the pool copy is dropped."""
        pool = copy.deepcopy(self.reader.drive._pool)
        pool.reset_carriers()
        pool.count = 0
        cold = value["op"] == "read" and value.get("read_v") == 2
        afferents = (
            {}
            if self.port is None
            else self._arrivals(value["return_neutered"] or cold, value.get("delivered", ()))
        )
        features, _, _ = self._turn_features(
            pool, value["turns"], self.reader.learner.tau, afferents
        )
        try:
            self.reader.learner.encode(features)
        except ValueError as e:
            _need(False, f"READER_CODE_PERCEPT: {e}")

    def validate_effect(self, value, *, percept_checked=False):
        # distinct-from: gates/selfcheck_cache.py -- that reads source-file inputs; this is the
        # pure width/vocabulary refusal of a posed teach/read source against this actor.
        # The owner runs it BEFORE the common writer appends (a deterministic input error must
        # not become an immortal unreplayable event); replay runs it again through `_effect`.
        posed_source(value)
        if value["op"] in ("teach", "read"):
            _need(
                ("memory" in value) == any(u.cell for u in self.units),
                "MEMORY_ROW: a row names its turns' digest exactly when a memory unit is there",
            )
        if (
            self.reader.code is not None
            and value["op"] in ("teach", "read")
            and not percept_checked  # only `apply` says so: the same value, the same actor
        ):
            self._event_percept_check(value)
        if value["op"] == "solved":
            # idempotent on the same line set; a different one never replaces it
            _need(
                self.reader.solved in (None, self.reader.line_stamp()),
                "READOUT_LINE_MAP_MISMATCH: already solved at another line set",
            )
            return
        if value["op"] == "consolidate":
            self.consolidate_check()
            rows = value["rows"]
            learner = self.reader.learner
            _need(
                len(rows) == len(learner.neurons) and all(len(r) == learner.n_in for r in rows),
                "consolidate rows: one row per label neuron, n_in each",
            )
            band = canonical_out_w_max(len(learner.neurons), learner.seed)
            _need(
                max(abs(v) for r in rows for v in r) <= band,
                f"INSTALL_OUT_OF_BAND: an installed weight exceeds w_max {band} (never clipped)",
            )
            _need(
                reader_weights_digest(learner.neurons) == value["overwritten"]["digest"]
                and self.last_event_id == value["overwritten"]["replay_position"],
                "CONSOLIDATE_STALE: the reader is not in the state the row was certified on",
            )
            return
        if value["op"] == "trace":
            _need(
                self.port is not None
                and self.factory.get("trace") != TRACE_PER_EVENT
                and self.teaches == 0,
                "trace row: a pre-marker port actor with no port history only",
            )
            return
        if value["op"] == "rest":
            _need(
                value["lessons"] == self.rest_due(),
                "QUIET_NOT: no whole scheduled epoch of this attempt was quiet, or another lesson count",
            )
            return
        if value["op"] in CORRECT_OPS:
            self.correct_check(value["turns"], value["old"], value["new"])
            return
        if value["op"] == "correct_rule_undo":
            self.undo_check()
            return
        if value["op"] in RULE_OPS:
            texts, old = self.rule_check(value["words"], value["new"], value.get("said"))
            _need(
                [texts, old] == [value["texts"], value["old"]],
                "CORRECT_OLD: the case is not answered now as the row says",
            )
            return
        if value["op"] not in {"teach", "read"}:
            return
        _need(
            value["op"] == "read" or self.reader.solved is None,
            "G9_SOLVED_FROZEN: a solved problem's learner takes no teach",
        )
        _need(  # POSED COLD TEACH r1: a marked actor takes only cold teaches, an unmarked one none
            value["op"] == "read"
            or ("teach_v" in value) == (self.factory.get("teach_key") == TEACH_KEY_COLD),
            "TEACH_V: teach_v 2 exactly on a teach_key cold_v1 actor",
        )
        if value["op"] == "teach" and self._out_v1() and not self.population.judged:
            held = sorted(self.population.guarded_ids().intersection(self.segment_ids()))
            _need(  # here, before the append: a row refused after it could never be replayed
                not held,
                f"OUT_OF_TRIAL_DEPOSIT: this problem's own unit(s) {held} also serve a solved "
                "problem, so it takes no lesson outside a trial and stays open",
            )
        _need(
            value["op"] == "read" or not self.stale_trace_learner(),
            "G9_RETURN_TRACE_PREFIX: return rows would learn under the stale trace (pre-marker "
            "port actor; eligibility row r1)",
        )
        _need(
            self.reader.solved is not None or self.reader.open_width_ok(),
            "G9_POOL_WIDTH_CHANGED: an open learner on a pool of another width (R2 held)",
        )
        mask = value["return_mask"]
        _need(  # a number is compared as it stands: a damaged row's could be too large to write out
            len(value["neuron_mask"]) == len(self.reader.learner.neurons)
            and (mask if type(mask) is int else len(mask))
            == (0 if self.port is None else len(self.port.rows)),
            "complete actual readout and return circuit masks",
        )
        if value["op"] == "teach" and self.picks_sets():
            _need(
                not any(
                    m and not o for m, o in zip(open_mask(value["return_mask"]), self.open_rows())
                ),
                "GRANT_FOREIGN_ROW: this reader's lessons open return rows of its own units only",
            )
        _need(
            set(value.get("silenced", ())) <= set(self.segment_ids()),
            "G9_SILENCED_OUTSIDE_SEGMENT: a silenced read names only this actor's own units",
        )
        off = set(value.get("silenced", ()))
        _need(  # before the append: a silencer that leaves a unit active never reads as silenced
            all(not u.silenced().active for u in self.units if u.unit_id in off),
            "G9_SILENCE_NOT_APPLIED: a listed unit stays active when silenced",
        )
        if off:  # the closed-mask rule, refused before the append (reviewers A+B, 2026-12-23)
            from snn_data_lake.growth.candidate_lifecycle import silence_units

            try:
                silence_units(self.units, off)
            except ValueError as exc:
                raise PosedRefused(f"G9_SILENCED_OPEN_SET: {exc}") from exc
        _need(
            self.reader.code != READER_CODE_VRLS
            or value["op"] == "read"
            or all(value["neuron_mask"]),
            "VRLS_MASK: one teach moves every label's row; a partial neuron mask means nothing here",
        )
        comp = self.factory.get("composite")
        if comp is None:
            _need("delivered" not in value, "delivered packets on a non-composite actor")
        else:  # alpha route r1: one packet per part, keyed to it, at its pinned offset
            _need(
                "delivered" in value
                and [d[0].rpartition(":")[0] for d in value["delivered"]] == comp["parts"]
                and all(d[0].rpartition(":")[2] in self.reader.labels for d in value["delivered"])
                and [d[1] for d in value["delivered"]] == comp["offsets"],
                "COMPOSITE_PART_MISSING: one delivered answer per part, keyed, at the pinned offset",
            )
        # path piece 2 (A+B 23:03Z Q2): the out band is the canonical stack's w_max, nothing else
        _need(
            self.factory.get("answer") != COMPOSITE_ANSWER
            or self.factory["out_w_max"]
            == canonical_out_w_max(len(self.factory["labels"]), self.factory["seed"]),
            "OUT_BAND_MISMATCH: out_w_max is the canonical stack's w_max",
        )
        if value["op"] == "teach":
            label = (
                value["shifted_label"]
                if self.reader.arm == "RSTDP_BRAIN_SHUF"
                else value["turns"][-1][2]
            )
            _need(
                label in self.reader.labels
                and (self.reader.arm == "RSTDP_BRAIN_SHUF" or value["shifted_label"] is None),
                "registered target/shuffle vocabulary",
            )

    def _turn_features(self, pool, turns, tau, afferents, units=None):
        """The posed read's features: every turn of the event in order through `pool` (already reset by
        the caller), the grown units driving it through the feed. ONE implementation, used by the
        effect and by the gate 10 key read (`posed_keys`), so the certified code is the read's code.
        `units` (G10 E5.10 r1, B fold 1): the routing record's silenced copy of `self.units` (same ids,
        same order); None = `self.units`. Returns (the last turn's features, its ranks, its unit
        crossings)."""
        from snn_data_lake.growth.grown_code import _psp, kept_latencies
        from snn_data_lake.growth.neuron_zoo import MemoryCells
        from snn_data_lake.instruments import g5_readout_cells as cells
        from snn_data_lake.readout import inseparable_problem as ip

        _need(
            pool.unit_decay is None or len(turns) <= SLOW_QUARTER_TURNS,
            f"SLOW_QUARTER_EVENT: {len(turns)} turns; the slow quarter is read over at most "
            f"{SLOW_QUARTER_TURNS} from rest",
        )
        units = self.units if units is None else units
        memory = MemoryCells(units)  # new cells: their state starts with the episode
        plain = [u for u in units if not u.cell] if memory.units else units
        features, ranks, crossing = None, None, None
        for text, role, _target in turns:
            lesson = None if _target is None else self.teaches  # a read's turns carry no label
            ranks = ip.ranks(text)
            crossing = dict(
                zip(
                    (u.unit_id for u in plain),
                    kept_latencies(plain, ranks, tau, afferents=afferents),
                    strict=True,
                )
            )
            t_post = self.factory["t_post_g"]  # phi: `segment_psp` on the latencies just taken
            phi = [0.0 if t is None else _psp(t_post - t, tau) for _, t in sorted(crossing.items())]
            if memory.units:  # their one step of this turn; a spike is one equal pulse
                heard = dict(zip(crossing, phi, strict=True))
                fired = memory.step(text, role)
                crossing |= {k: 1 if spike else None for k, spike in fired.items()}
                heard |= {k: float(spike) for k, spike in fired.items()}
                phi = [heard[u.unit_id] for u in units]
            flat = self.population.equal_pulse
            if flat:  # join_law_ordinal.v3: a unit that fired delivers 1, whatever its step
                phi = [
                    float(p > 0.0) if u.unit_id in flat else p
                    for u, p in zip(units, phi, strict=True)
                ]
            rows = self.feed
            _need(all(len(row) == len(phi) for row in rows), "one feed column per unit")
            hot = [j for j, p in enumerate(phi) if p]  # a silent unit adds exactly 0.0
            if self.population.scopes:  # a2: a column feeds only the readers in its unit's scope
                scopes = [self.population.scopes.get(units[j].unit_id) for j in hot]
                (heard,) = scoped_feed([[1.0] * len(hot)], scopes, self.factory["problem_id"])
                hot = [j for j, h in zip(hot, heard, strict=True) if h]  # and so does one not heard
            rows = [[row[j] for j in hot] for row in rows]
            drive = [phi[j] for j in hot]
            feed = [sum((v * p for v, p in zip(row, drive, strict=True)), 0.0) for row in rows]
            # a line joined after this actor's feed was drawn takes no drive from it: the zero
            # row join_fed_unit gives every other feed (growable.grow_rows)
            feed += [0.0] * (pool.n - len(feed))

            def read(
                p, text=text, feed=feed, phi=phi, lesson=lesson
            ):  # the one feed into Q's features (G10 R-FEED)
                def fed():
                    return cells.pool_features(p, text, feed=feed).tolist()

                path = self._path()
                if path is None:
                    return fed()
                return path.pool_read(self.factory, fed, p, feed, phi, text, lesson)

            raw = read(pool)
            # vrls r1: the reader's percept is the membrane v after this turn's read (G5 need 1)
            if self.reader.code == READER_CODE_VRLS:
                raw = pool.v.tolist()
            features = self.reader.lines(raw) if self.reader.ticks == 1 else None
        if self.reader.ticks > 1 and turns:  # order code r1: the last turn's later ticks
            features = self.reader.tick_lines([raw, *self._scratch_ticks(pool, read)])
        return features, ranks, crossing

    def _scratch_ticks(self, pool, read):
        """Order code r1 (lenses C+D): ticks 2..K of the last turn, `read` (the last turn's own
        pool read, same input and feed) on a scratch COPY of the fork; the fork itself advances
        exactly as for any reader."""
        _need(pool.t_in == 1, "ORDER_CODE_T_IN: a tick is one pool step only at T_in 1")
        scratch = copy.deepcopy(pool)
        _need(
            scratch.observer is None, "ORDER_CODE_OBSERVER: a pool observer would see scratch ticks"
        )
        return [read(scratch) for _ in range(self.reader.ticks - 1)]

    def routing_record(self, capture, read):
        """G10 E5.10 (routing-record design r1): which grown units scored read `read` (the served
        turn's 0-based index in the sitting) went through. `capture` is the read's own start state
        from the `_g10_routing_capture` seam (a deep copy of its reset pool, its afferents, turns,
        features). Every re-read runs on a fresh deep copy of that pool and returns nothing: the
        actor is untouched. crossed = units with a latency on the last turn; path = crossed units
        with a non-zero in-scope feed column; touch = path units whose single silencing
        (`silence_units`) changes the read's features (exact compare). Linked units are refused by
        name (never silenced). Holds unit ids and counts only, never a label or an answer."""
        from threadpoolctl import threadpool_limits

        from snn_data_lake.growth.candidate_lifecycle import silence_units

        if (
            self.factory.get("answer") == COMPOSITE_ANSWER
        ):  # sec 2.4: the out-vote route is not in v1
            return {"read": read, "units_present": len(self.units), "composite": True}
        units = tuple(self.units)  # feed column j is units[j] (check_feed)
        ids = [u.unit_id for u in units]
        turns, tau, afferents = capture["turns"], capture["tau"], capture["afferents"]
        learner = self.reader.learner

        def reread(silenced=()):
            # the capture IS the read's own start state (taken after `_pose`'s reset): re-read it
            # as it is, never reset again (reviewer D: a reset would move a non-zero start count)
            pool = copy.deepcopy(capture["pool"])
            use = silence_units(units, silenced) if silenced else units
            return self._turn_features(pool, turns, tau, copy.deepcopy(afferents), units=use)

        def lead(features, tgt):
            code = learner.encode(features)
            drives = [learner._drive(n, code) for n in learner.neurons]
            return drives[tgt] - max(v for k, v in enumerate(drives) if k != tgt)

        with threadpool_limits(limits=1):
            base, _ranks, crossing = reread()
            row = {"read": read, "units_present": len(units), "baseline_mismatch": False}
            if (
                base != capture["features"]
            ):  # A fold 6: a re-read that is not the read names nothing
                row["baseline_mismatch"] = True
                return {
                    **row,
                    "crossed": 0,
                    "path": [],
                    "touch": [],
                    "linked": [],
                    "out_of_scope_crossed": 0,
                }
            raw = rows = self.feed
            if self.population.scopes:
                rows = scoped_feed(rows, self.population.unit_scopes(), self.factory["problem_id"])
            crossed = [i for i in ids if crossing.get(i) is not None]
            column = {i: any(row[j] != 0.0 for row in rows) for j, i in enumerate(ids)}
            path = [i for i in crossed if column[i]]
            # sec 3 (lens A fold 2): crossed units whose column O4's scope removed (report-only)
            unscoped = {i: any(row[j] != 0.0 for row in raw) for j, i in enumerate(ids)}
            row["out_of_scope_crossed"] = sum(unscoped[i] and not column[i] for i in crossed)
            sources = {lk.source for u in units for lk in u.pre}
            linked = [
                i for i, u in zip(ids, units, strict=True) if i in path and (u.pre or i in sources)
            ]
            row.update(crossed=len(crossed), path=path, linked=linked)
            if (
                linked
            ):  # B fold 4: an open-subtree mask is never taken; the seed reads NOT MEASURABLE
                return {**row, "touch": [], "joint_only": False, "joint_residual": False}
            code = learner.encode(base)
            drives = [learner._drive(n, code) for n in learner.neurons]
            tgt = max(range(len(drives)), key=drives.__getitem__)
            touch, dlead = [], {}
            for i in path:
                moved = reread((i,))[0]
                if moved != base:
                    touch.append(i)
                    dlead[str(i)] = float(lead(moved, tgt) - lead(base, tgt))
            joint = reread(tuple(path))[0] != base if path else False
            residual = [i for i in path if i not in touch]
            row.update(
                touch=touch,
                joint_only=bool(joint and not touch),
                joint_residual=bool(touch and residual and reread(tuple(residual))[0] != base),
                dlead=dlead,
                dlead_zero=sum(v == 0.0 for v in dlead.values()),
                # sec 2.5: all of path silenced leaves the read as it was, yet a single unit moved
                # it (exact cancellation): the record cannot name the set; NOT MEASURABLE
                joint_cancel=bool(touch and not joint),
            )
        return row

    def _unit_credit(self, value, ranks, tau, afferents):
        """Alpha row (b) r1: on a composite actor carrying the credit marker, a teach's keyed rows learn
        from each target unit's OWN error: should = its out-weight toward the taught label > 0 (never
        wiring, never the read); peak drive and its EARLIEST step over the window, from the same
        `_drive`, ranks and afferents as the crossing. None = the read-RPE rule (everything else)."""
        from snn_data_lake.growth.grown_code import _drive, label_band

        if self.factory.get("credit") != COMPOSITE_CREDIT or value["op"] != "teach":
            return None
        if self._teach_pass == "warm":  # cold teach r1: the keyed rows learned in the cold pass
            return None
        y = self.factory["labels"].index(value["turns"][-1][2])
        units = {}
        for (
            u
        ) in self.segment_units():  # step 3: the actor's own units (keyed rows target only them)
            drives = [_drive(u, ranks, tau, t, afferents=afferents) for t in range(1, u.window + 1)]
            peak = max(drives)
            if self.factory.get("answer") == COMPOSITE_ANSWER:  # path r1: should = role is y
                role = out_role(u.out, self.factory["m_out"])
                should = None if role is None else role == y
            else:
                should = u.out[y] > 0.0
            units[u.unit_id] = (should, peak, drives.index(peak) + 1, u.threshold)
        keyed = set(self.composite_keys())
        return {
            "rows": tuple(k for k, r in enumerate(self.port.rows) if r["source"] in keyed),
            "units": units,
            "m": COMPOSITE_MARGIN,
            "band": label_band(self.reader.learner),
        }

    def _reader_label_1a(self, value, event_id, features, answer, label):
        """Feed-path step r1 (A+B 03:54Z, O3): this composite Q reader's own label teaching, gated by
        the ONE helper `out_arm_d` (arm 1a): a right pre-teach answer deposits nothing; a wrong one
        runs the learner's existing label step (+1 on the taught neuron, -1 on the wrong answer). No
        reward path, no other reader touched. Reader margin row r1 (`label_1a_margin`): a right answer
        counts as right only if the target's drive leads every other label's by m_r (out term
        excluded); a thin right answer then gets the same label step (+1 on the target only).
        Returns whether it made a deposit (pa1_band_v1, which is not told apart: True)."""
        if self._teach_pass == "warm":  # cold teach r1: the reader learned in the cold pass
            return False
        if self.factory.get("reader_teach") == READER_TEACH_PA1:
            self._pa1_step(value, event_id, features, label)
            return True
        learner = self.reader.learner
        tgt, pred = learner.responses.index(label), learner.responses.index(answer)
        counted = pred
        if pred == tgt and self.factory.get("reader_teach") in (
            READER_TEACH_MARGIN,
            READER_TEACH_RULE,
        ):
            counted = margin_counted(learner, features, tgt, self.factory["m_r"])
        if out_arm_d("1a", li=tgt, d=1.0, target=tgt, answer=counted, stats={}) == 0.0:
            return False
        old_mask = learner._g9_neuron_mask
        learner._g9_neuron_mask = list(value["neuron_mask"])
        try:
            learner.interact(features, label, _key=value["turns"][-1][0], _event_id=event_id)
        finally:
            learner._g9_neuron_mask = old_mask
        return True

    def _pa1_step(self, value, event_id, features, label):
        """POSED READER PA-I r1 (A+B 21:04Z): on this event's (cold) features, loss = max(0, D1 - (z_y -
        z_r)) with r the strongest competitor (lowest index on ties), out term excluded; tau =
        min(C, loss / (2 |phi|^2)), C = w_max / |phi|; +tau phi on y and -tau phi on r through the one
        deposit body (d = +-tau / lr, e = phi), projected by the band ratchet. |phi|^2 = D1 / lr."""
        learner = self.reader.learner
        code = learner.encode(features)
        z = [learner._drive(n, code) for n in learner.neurons]
        y = learner.responses.index(label)
        r = None
        for k, v in enumerate(z):
            if k != y and (r is None or v > z[r]):
                r = k
        d1 = self.factory["m_r"]
        loss = max(0.0, d1 - (z[y] - z[r]))
        if loss == 0.0:
            return
        lr = learner.neurons[0].lr
        phi2 = d1 / lr
        tau = min(learner._g9_reader_band / math.sqrt(phi2), loss / (2.0 * phi2))
        learner._require_effect_boundary()
        learner._remember(features, label, value["turns"][-1][0], event_id)  # as v1's interact
        old_mask = learner._g9_neuron_mask
        learner._g9_neuron_mask = list(value["neuron_mask"])
        try:
            learner._deposit(y, code, tau / lr)
            learner._deposit(r, code, -tau / lr)
        finally:
            learner._g9_neuron_mask = old_mask

    def _out_deposit(self, answer, label, ranks, tau, afferents):
        """Path piece 2 (A+B 23:03Z Q1 (i)): an OUT-ONLY target deposit on the taught label with
        label-feedback d (+1 on it; -1 on the answer when wrong), each through S1's arm, by the one
        deposit body (`grown_out_deposit`) on this event's ranks and afferents, Q's reader neuron's
        own rule constants, the canonical band. The reader neurons are not touched."""
        if self._teach_pass == "warm":  # cold teach r1: the out term learned in the cold pass
            return
        f, labels = self.factory, self.factory["labels"]
        tgt, pred = labels.index(label), labels.index(answer)
        stats = {labels.index(k): list(v) for k, v in self.out_stats.items()}
        # S6 (step 3): the deposit writes only this actor's own units (the segment under the port)
        mine = set(self.segment_ids())
        units = list(self.segment_units())
        for li, d in [(tgt, 1.0)] + ([(pred, -1.0)] if pred != tgt else []):
            d = out_arm_d(f["out_rule"], li=li, d=d, target=tgt, answer=pred, stats=stats)
            if "out_step" in f:  # cq.and r3.4: scales the out deposit only (absent = today's bytes)
                d = d * f["out_step"]
            units = grown_out_deposit(
                units,
                li,
                ranks,
                tau,
                f["t_post_g"],
                afferents,
                f["out_eligible"],
                self.reader.learner.neurons[li],
                d,
                f["out_w_max"],
            )
        # learned out lives in the actor's carrier (`out_table`), never in the bind-time factory: a
        # constructed actor's port provenance is derived from the factory's units at bind
        new = {u.unit_id: u for u in units}
        self.units = tuple(new.get(u.unit_id, u) if u.unit_id in mine else u for u in self.units)
        self.out_stats = {labels[li]: [float(v[0]), v[1]] for li, v in sorted(stats.items())}

    def effect(self, value, *, event_id, percept_checked=False):
        """The router (cold teach r1 sec 10.2): a `teach_v: 2` teach runs its cold and warm passes;
        every other event goes to `_effect` unchanged. The owner path and replay call this."""
        if type(value) is dict and value.get("op") == "teach" and "teach_v" in value:
            return self._cold_teach(value, event_id=event_id)
        if type(value) is dict and value.get("op") == "consolidate":
            return self._consolidate(value, event_id=event_id)
        if type(value) is dict and value.get("op") in CORRECT_OPS:
            return self._correct(value, event_id=event_id)
        if type(value) is dict and value.get("op") in RULE_OPS:
            return self._correct_rule(value, event_id=event_id)
        return self._effect(value, event_id=event_id, percept_checked=percept_checked)

    def consolidate_check(self):
        """Sleep install sec 2 conditions 1-2, by name: unsolved, plain, not installed, at its cap."""
        f = self.factory
        _need(
            "composite" not in f and "answer" not in f, "CONSOLIDATE_COMPOSITE: plain actors only"
        )
        _need(self.reader.solved is None, "CONSOLIDATE_SOLVED: the reader is solved")
        _need("installed" not in f, "CONSOLIDATE_INSTALLED: this reader was installed already")
        _need(
            "teach_cap" in f and self.teaches >= f["teach_cap"],
            "CONSOLIDATE_BELOW_CAP: the learned path first (the reader must reach its teach_cap)",
        )

    def _consolidate(self, value, *, event_id):
        """Sleep install sec 3-4: the recorded rows are written into the reader, nothing else; the
        provenance rides on the factory (carried by state_dict). Replay applies, never re-solves."""
        posed_source(value)
        _need(event_id != self.last_event_id, "duplicate actor event")
        self.validate_effect(value)
        for n, row in zip(self.reader.learner.neurons, value["rows"], strict=True):
            n.w = [float(v) for v in row]
        self.factory = {
            **self.factory,
            "installed": {
                "night": value["night"],
                "provenance": INSTALLED_PROVENANCE,
                "consolidate_v": value["consolidate_v"],
            },
        }
        self.last_event_id = event_id
        return None

    def first_round(self):
        """This problem's first teach epoch at the actor's seed, as lessons (`Turn`s), in teach order: the one it
        was bound with (`bound_round`), else the program's."""
        from snn_data_lake.readout.taught_problems import growth_problem

        if (bound := bound_round(self.factory)) is not None:
            return bound
        (epoch,) = growth_problem(self.factory["problem_id"]).teach_epochs(self.factory["seed"], 1)
        return epoch

    def saved_episodes(self):
        """The saved texts of this problem: its `first_round`, label-free (`held_output_record`'s items)."""
        return [[[t.text, t.role, None] for t in ep] for ep in self.first_round()]

    def never_taught(self, splits=("future",)):
        """The distinct held-out texts of this problem that no lesson taught, label-free."""
        from snn_data_lake.readout.taught_problems import growth_problem

        saved, out = self.saved_episodes(), []
        for split in splits:
            for ep in growth_problem(self.factory["problem_id"]).episodes(
                self.factory["seed"], split
            ):
                turns = [[t.text, t.role, None] for t in ep]
                if turns not in saved and turns not in out:
                    out.append(turns)
        return out

    def newest_label(self, episode):
        """The right answer to a taught episode: its newest correction, else its taught label."""
        turns = [[t.text, t.role, None] for t in episode]
        for row in reversed(self.factory.get("corrections", ())):
            if row["turns"] == turns:
                return row["new"]
        return episode[-1].label

    def correct_check(self, turns, old, new):
        """Which corrections may be tried, by name. Nothing moves."""
        self._correctable()
        _need(
            turns in self.saved_episodes(), "CORRECT_NOT_SAVED: not a taught text of this problem"
        )
        _need(new in self.reader.labels and new != old, "CORRECT_LABEL: another known label")
        _need(self.read_held(turns) == old, "CORRECT_OLD: the reader does not answer `old` now")

    def _correctable(self, group=False):
        """The problems whose answers a teacher may correct, by name. `group`: also a pairs.v1 group."""
        from snn_data_lake.readout.taught_problems import growth_problem

        f = self.factory
        _need(
            ("composite" not in f and "answer" not in f) or (group and is_pairs(f)),
            "CORRECT_COMPOSITE: plain problems only",
        )
        _need(
            growth_problem(f["problem_id"]).kind not in CORRECT_KINDS_REFUSED,
            "CORRECT_KIND: a problem whose texts or answers differ by epoch",
        )
        _need(
            self.reader.solved is not None,
            "CORRECT_UNSOLVED: an open problem is taught, not corrected",
        )
        _need(
            self.reader.code == READER_CODE_VRLS
            or (
                self.reader.code == READER_CODE_EVENT and f.get("reader_teach") == READER_TEACH_RULE
            ),
            "CORRECT_READER: only event.v3/vrls160, or event.v1/raw taught by label_margin_v1",
        )

    @staticmethod
    def in_case(words, turns):
        """Whether every one of `words` stands in this text, as a whole word."""
        return set(words) <= {word for text, _, _ in turns for word in text.split()}

    def rule_check(self, words, new, said=None):
        """The saved texts (by place) that a rule correction gives the answer `new`, and the one answer they
        have now. Refused by name otherwise; nothing moves. A pairs.v1 group: `said` is what its two parts say on
        each saved text, and `words` are the two part answers that name the case."""
        self._correctable(group=True)
        saved, group = self.saved_episodes(), is_pairs(self.factory)
        _need(
            group == (said is not None),
            "RULE_SAID: a group, and only a group, needs its parts' answers",
        )
        if group:
            _need(
                "web" not in self.factory["composite"]
                or new in web_labels(self.factory, ["yes", "no"]),
                "RULE_FACT: the answer of a group that hears facts is yes or no",
            )
            _need(
                len(said) == len(saved) and all(saved.count(ep) == 1 for ep in saved),
                "RULE_SAID: one pair of part answers for each saved text, and no text twice",
            )
            _need(
                len(words) == 2 and set(words) <= set(self.reader.labels),
                "RULE_PAIR: a group's case is named by its two part answers, in the parts' order",
            )
        _need(
            self.reader.code == READER_CODE_EVENT,
            "RULE_READER: only event.v1/raw; new texts did not follow a corrected case on event.v3/vrls160",
        )
        _need(new in self.reader.labels, "CORRECT_LABEL: another known label")
        now = {
            k: self.read_held(e, parts=pair)
            for k, (e, pair) in enumerate(zip(saved, said or [None] * len(saved), strict=True))
            if (list(words) == list(pair) if group else self.in_case(words, e))
        }
        texts = [k for k, answer in now.items() if answer != new]
        _need(
            len(texts) >= RULE_TEXTS,
            f"RULE_FEW: {len(texts)} of {len(now)} saved texts with these words would change; a rule "
            f"needs {RULE_TEXTS}",
        )
        olds = {now[k] for k in texts}
        _need(
            len(olds) == 1, f"RULE_MIXED: these texts have more than one answer now: {sorted(olds)}"
        )
        return texts, olds.pop()

    def _learner_mark(self):
        """This reader's own learner, all that a correction changes. `state_mark` also covers the shared return
        port, which grows with every unit born for another problem."""
        return hashlib.sha256(
            json.dumps(self.reader.learner._snapshot(), sort_keys=True).encode()
        ).hexdigest()

    def undo_check(self):
        """The newest corrected rule can be taken back exactly while the reader is as it left it."""
        self._correctable(group=True)
        undo = self.factory.get("rule_undo")
        _need(undo is not None, "UNDO_NONE: no corrected rule to take back")
        _need(
            undo["mark"] == self._learner_mark(),
            "UNDO_LATER: this problem was corrected or changed again since; correct it instead",
        )

    def _correct_lessons(self, turns, new, event_id):
        """The lessons of a correction of one text."""
        return self._correct_texts([turns], new, event_id)

    def _paired_features(self, turns, pair):
        """What a group's reader sees of one text when its parts say `pair`: `read_held`'s own read."""
        snap = self.snapshot()
        try:
            self.port.reset_context()
            comp = self.factory["composite"]
            delivered = [
                [f"{q}:{a}", o]
                for q, a, o in zip(comp["parts"], pair, comp["offsets"], strict=True)
            ]
            pool = reservoir_fork(self.reader.reservoir_of())
            pool.reset_carriers()
            pool.count = 0
            tau = self.reader.learner.tau
            return self._turn_features(pool, turns, tau, self._arrivals(False, delivered))[0]
        finally:
            self.rollback(snap)

    def _correct_texts(self, texts, new, event_id, settle=False, said=None):
        """The correction itself: lessons on the corrected texts until each reads `new`; if another saved answer
        moved, one pass over the other saved texts with the answers they had, and again. Only the reader learns.
        Returns the lessons taken; whether it worked is judged by the caller's own held reads.
        `settle` (the rule step): then passes over all saved texts until one teaches nothing, that is, until
        every text leads by the teaching rule's own margin. It keeps other never-taught texts as they were."""
        learner, tau = self.reader.learner, self.reader.learner.tau
        saved = self.saved_episodes()
        at = [saved.index(turns) for turns in texts]
        # each text as a held read has it: a reset fork of THE reservoir, no arrivals (`freeze_set`)
        x = [
            self._turn_features(reservoir_fork(self.reader.reservoir_of()), ep, tau, {})[0]
            if said is None
            else self._paired_features(ep, said[k])
            for k, ep in enumerate(saved)
        ]
        want = [learner.respond(v) for v in x]
        for k in at:
            want[k] = new
        mask = [True] * len(learner.neurons)

        def lesson(k):
            if self.reader.code == READER_CODE_VRLS:
                learner.interact(x[k], want[k], _key=saved[k][-1][0], _event_id=event_id)
                return True
            value = {"turns": saved[k], "neuron_mask": mask}
            return self._reader_label_1a(value, event_id, x[k], learner.respond(x[k]), want[k])

        used = own = 0
        for _ in range(CORRECT_PASSES):
            while any(learner.respond(x[k]) != new for k in at):
                for k in at:
                    if learner.respond(x[k]) != new:
                        if own == CORRECT_LESSONS * len(at):
                            return used
                        lesson(k)
                        own, used = own + 1, used + 1
            if all(learner.respond(v) == w for v, w in zip(x, want, strict=True)):
                break
            for k in range(len(saved)):
                if k not in at:
                    lesson(k)
                    used += 1
        for _ in range(CORRECT_PASSES if settle else 0):
            taught = sum(lesson(k) for k in range(len(saved)))
            used += taught
            if not taught:
                break
        return used

    def _correct(self, value, *, event_id):
        """A `correct` row repeats the lessons its trial took and is remembered in the factory (carried by
        state_dict); a `correct_held` row changes nothing."""
        posed_source(value)
        _need(event_id != self.last_event_id, "duplicate actor event")
        self.validate_effect(value)
        if value["op"] == "correct":
            used = self._correct_lessons(value["turns"], value["new"], event_id)
            _need(used == value["lessons"], "CORRECT_REPLAY: not the lessons the trial took")
            row = {k: copy.deepcopy(value[k]) for k in ("turns", "old", "new", "teacher", "time")}
            self.factory = {
                **self.factory,
                "corrections": [*self.factory.get("corrections", ()), row],
            }
        self.last_event_id = event_id
        return None

    def _correct_rule(self, value, *, event_id):
        """`_correct` for a whole case: one row, and each of its texts is remembered as corrected."""
        posed_source(value)
        _need(event_id != self.last_event_id, "duplicate actor event")
        self.validate_effect(value)
        if value["op"] == "correct_rule":
            saved = self.saved_episodes()
            turns = [saved[k] for k in value["texts"]]
            before = json.dumps(self.reader.learner._snapshot())
            used = self._correct_texts(
                turns, value["new"], event_id, settle=True, said=value.get("said")
            )
            _need(used == value["lessons"], "CORRECT_REPLAY: not the lessons the trial took")
            row = {k: value[k] for k in ("old", "new", "teacher", "time")}
            probed = self.factory.get("rule_probe")
            self.factory = {
                **self.factory,
                "corrections": [
                    *self.factory.get("corrections", ()),
                    *({"turns": t, **row} for t in turns),
                ],
                # one string, so that the many copies of a factory cost nothing
                "rule_undo": {
                    "texts": value["texts"],
                    "old": value["old"],
                    "new": value["new"],
                    "mark": self._learner_mark(),
                    "learner": before,
                },
            }
            if "probe" in value:
                self.factory["rule_undo"]["probe"] = probed
                fixed = dict.fromkeys(map(str, value["probe"]["fixed"]), value["new"])
                self.factory["rule_probe"] = {
                    "fixed": {**(probed or {}).get("fixed", {}), **fixed},
                    "harmed": value["probe"]["harmed"],
                }
        if value["op"] == "correct_rule_undo":
            undo, saved = self.factory["rule_undo"], self.saved_episodes()
            self.reader.learner._restore_snapshot(json.loads(undo["learner"]))
            row = {
                "old": undo["new"],
                "new": undo["old"],
                **{k: value[k] for k in ("teacher", "time")},
            }
            rows = [{"turns": saved[k], **row} for k in undo["texts"]]
            self.factory = {
                **{k: v for k, v in self.factory.items() if k != "rule_undo"},
                "corrections": [*self.factory["corrections"], *rows],
            }
            if "probe" in undo:
                self.factory["rule_probe"] = undo["probe"]
                if undo["probe"] is None:
                    del self.factory["rule_probe"]
        self.last_event_id = event_id
        return None

    def _cold_teach(self, value, *, event_id):
        """Fix (a) (B, 19:50Z): the WARM pass first, so the answer this event returns and the Brain
        records (alpha route: a later composite may name it) is the pre-teach warm read, as a warm
        teach's packet is; then the COLD pass. The cold read does not depend on the actor clock: its
        afferents are the delivered packets at their relative offsets (pending is cleared), and the
        pool is reset per event; the clock only stamps the port's interval."""
        before = (self.last_event_id, None if self.port is None else self.port.last_event_id)
        answer = self._warm_pass_only(value, event_id=event_id)
        self._cold_pass_only(value, event_id=event_id, before=before)
        self.teaches -= 1  # one teach event, counted once
        return answer

    def _cold_pass_only(self, value, *, event_id, before=None):
        """Pass 2: the event on the cold held read's context (the read_v 2 block's three clears),
        so every learned term entering the held read learns on its cold features. The episode half
        of the port and the actor clock are restored after; the learned half is kept. `before` = the
        actor's and port's last event ids before this event (the warm pass already took its id)."""
        episode = None if self.port is None else self.port.episode_state()
        clock, last = self.clock, self.last_event_id
        self._teach_pass = "cold"
        try:
            if before is not None:
                self.last_event_id = before[0]
            if self.port is not None:
                if before is not None:
                    self.port.last_event_id = before[1]
                self.port.pending.clear()
                self.port.pre.clear()
                self.port.post.clear()
            self._effect(value, event_id=event_id)
        finally:
            del self._teach_pass
            if episode is not None:
                self.port.load_episode_state(episode)
            self.clock, self.last_event_id = clock, last

    def _warm_pass_only(self, value, *, event_id):
        """Pass 1: today's warm event with the reader step, the out deposit and the keyed credit off,
        so it only advances the episode (arrivals, traces, clock) and gives the pre-teach answer."""
        self._teach_pass = "warm"
        try:
            return self._effect(value, event_id=event_id)
        finally:
            del self._teach_pass

    def stale_trace_learner(self):
        """A port actor without the per_event marker whose return rows learn (eligibility row r1)."""
        return (
            self.port is not None
            and self.factory.get("trace") != TRACE_PER_EVENT
            and self.reader.arm != "RSTDP_NOTUNE"
        )

    def _effect(self, value, *, event_id, percept_checked=False):
        """One effect implementation; live caller admits first, boot caller validates full receipt."""
        posed_source(value)
        _need(event_id != self.last_event_id, "duplicate actor event")
        if value["op"] == "trace":  # eligibility row r1: adopt the marker (factory is carried)
            self.validate_effect(value)
            self.factory = {**self.factory, "trace": TRACE_PER_EVENT}
            self.last_event_id = event_id
            return None
        if value["op"] == "rest":  # amendment (p) 13: the lesson count moves, nothing else
            self.validate_effect(value)
            self.teaches += value["lessons"]
            self.last_event_id = event_id
            return None
        if value["op"] == "grant":  # G10 set grant: the lists change, no unit and no weight
            self.validate_effect(value)
            self.population.scopes = granted_scopes(self.population.scopes, value)
            self.busy = self.teaches  # an epoch that was quiet without the set says nothing now
            self.last_event_id = event_id
            return None
        if value["op"] == "reset":  # the episode boundary
            # a fresh fork per posed episode, never the live pool (F32)
            self.reader.drive._pool = reservoir_fork(self.reader.reservoir_of())
            if self.port is not None:
                self.port.reset_context()
            self.last_event_id = event_id
            return None
        if value["op"] == "solved":
            self.validate_effect(value)
            if "composite_solved" in value:  # piece 2 fold: the recorded baseline, never recomputed
                _need("composite" in self.factory, "composite solve row on a non-composite actor")
                self.factory = {**self.factory, "composite_solved": value["composite_solved"]}
            self.reader.solved = self.reader.line_stamp()
            if "frozen" in value:  # port step 2b: the recorded set, never recomputed
                self.population.freeze(self.factory["problem_id"], value["frozen"])
            self.last_event_id = event_id
            return None
        _need(
            value["op"] in {"teach", "read"}, "bind/admit belongs to owner atomic registry staging"
        )
        self.return_neutered = value["return_neutered"]
        self.validate_effect(value, percept_checked=percept_checked)
        cold = None
        if value["op"] == "read" and value.get("read_v") == 2 and self.port is not None:
            # H: taught episodes carry return arrivals by design; a judged read is cold. It runs on
            # the port with pending, pre and post empty, and the port (weights, eligibility, clock,
            # last event) and the actor clock are restored after, so it neither sees nor leaves carry.
            # Shared population: the episode half is all a read can move (`snapshot` rests on it too).
            port = (
                self.port.episode_state() if self.shared else copy.deepcopy(self.port.state_dict())
            )
            cold = (port, self.clock)
            self.port.pending.clear()
            # merge with port step 2d-i: pre/post are SparseRows; clear() = every row None, same length
            self.port.pre.clear()
            self.port.post.clear()
        units = None
        if value["op"] == "read" and "silenced" in value:  # SC-012b: for this read alone
            units, off = self.units, set(value["silenced"])
            self.units = tuple(u.silenced() if u.unit_id in off else u for u in units)
        try:
            return self._pose(value, event_id=event_id)
        finally:
            if units is not None:  # only a silenced read swaps; a teach's unit updates stand
                self.units = units
            if cold is not None:
                (self.port.load_episode_state if self.shared else self.port.load_state_dict)(
                    cold[0]
                )
                self.clock = cold[1]

    def _pose(self, value, *, event_id):
        """The teach/read body of `_effect` (split out so a cold read can restore around it)."""
        if value["op"] == "teach":
            self._new_fit()
        pool = self.reader.drive._pool
        pool.reset_carriers()  # actual G5 episode reset, return continuation is explicitly separate.
        # reset_carriers keeps the percept count; zeroed so the fork's whole state after an event
        # is a function of structure + this event (a restored carrier continues like its twin).
        # Sound because of the door's turn check (posed_source): every event is a prefix from
        # its episode's FIRST turn, so no event continues another event's carriers.
        pool.count = 0
        tau = self.reader.learner.tau
        delivered = value.get("delivered", ())  # alpha route: the door's recorded fill
        afferents = {} if self.port is None else self._arrivals(value["return_neutered"], delivered)
        _need(
            "teach_v" not in value or self._teach_pass is not None,
            "TEACH_V: a cold teach runs only through PosedActor.effect (its two passes)",
        )
        routing = self._g10_routing_capture
        if routing is not None and value["op"] == "read":  # G10 E5.10: the read's own start state
            routing.append({"pool": copy.deepcopy(pool), "afferents": copy.deepcopy(afferents)})
        features, ranks, crossing = self._turn_features(pool, value["turns"], tau, afferents)
        if routing is not None and value["op"] == "read":
            routing[-1].update(turns=copy.deepcopy(value["turns"]), features=features, tau=tau)
        learner = self.reader.learner
        capture = learner.__dict__.get("_g9_key_capture")
        if capture is not None:  # cold teach r1 key seam: read by reds, posed_keys and the re-test
            capture.append(
                {
                    "pass": self._teach_pass,
                    "code": tuple(int(r) for r in learner.encode(features)),
                    "ranks": tuple(ranks),
                    "afferents": copy.deepcopy(afferents),
                }
            )
        if self.factory.get("answer") == COMPOSITE_ANSWER:  # path r1: out on Q's posed read
            learner.__dict__["_g9_posed_out"] = (
                self.segment_units(),  # step 3 S6: Q's own units only (the segment under the port)
                ranks,
                self.factory["t_post_g"],
                afferents,
            )
        try:
            return self._effect_read_teach(
                value, event_id, features, ranks, crossing, tau, afferents, delivered
            )
        finally:
            learner.__dict__.pop("_g9_posed_out", None)

    def _effect_read_teach(
        self, value, event_id, features, ranks, crossing, tau, afferents, delivered
    ):
        from snn_data_lake.instruments import g5_readout_cells as cells

        learner = self.reader.learner
        busy = self.port is not None and bool(self.port.pending)

        # a teach reaches a joined line that no teach has moved; a read of it is refused
        respond = learner.respond
        if value["op"] == "teach":
            respond = getattr(learner, "teach_answer", respond)
        answer = respond(features)  # out_v1: the pre-teach posed read, out term included
        reward, credit = 0.0, False
        if value["op"] == "teach":
            label = (
                value["shifted_label"]
                if self.reader.arm == "RSTDP_BRAIN_SHUF"
                else value["turns"][-1][2]
            )
            if self.factory.get("reader_teach") in READER_TEACH_GATED:  # READER_TEACH_RULE incl.
                busy |= self._reader_label_1a(value, event_id, features, answer, label)
            elif self.reader.arm != "RSTDP_NOTUNE":
                busy = True
                if self.reader.producer is not None:
                    reward = float(
                        self.reader.producer.factor(
                            value["turns"][-1][0],
                            cells.PD_OUTCOME[0] if answer == label else cells.PD_OUTCOME[1],
                        )
                    )
                elif self.reader.arm == "RSTDP_BYPASS":
                    reward = float(cells.PD_OUTCOME[0] if answer == label else cells.PD_OUTCOME[1])
                old_mask = learner._g9_neuron_mask
                learner._g9_neuron_mask = list(value["neuron_mask"])
                try:
                    learner.interact(
                        features,
                        reward
                        if self.reader.producer is not None or self.reader.arm == "RSTDP_BYPASS"
                        else label,
                        _key=value["turns"][-1][0],
                        _event_id=event_id,
                    )
                finally:
                    learner._g9_neuron_mask = old_mask
            if (
                self.factory.get("reader_teach") in READER_TEACH_GATED
                or self.reader.arm != "RSTDP_NOTUNE"
            ) and self.factory.get("answer") == COMPOSITE_ANSWER:
                credit = self._unit_credit(value, ranks, tau, afferents)  # roles before the deposit
                self._out_deposit(answer, label, ranks, tau, afferents)
            self.teaches += 1
        else:
            self.reads += 1
        answer = respond(features)
        # Existing Part D posts are scheduled at t_post. Emit the selected REAL
        # neuron's post through the existing pre_spike/post_spike operations;
        # no new firing threshold or expected-answer source is introduced.
        li = learner.responses.index(answer)
        # A scheduled readout emission uses the actual R-STDP neuron methods.
        # Learning-OFF may carry return state but never changes reader traces.
        neuron = copy.deepcopy(learner.neurons[li])
        if self.reader.code != READER_CODE_VRLS:  # vrls r1: no spike code (a membrane v is no time)
            code = learner.encode(features)
            for k, t in enumerate(code):
                if t is not None:  # event reader: a silent line delivers nothing
                    neuron.pre_spike(k, float(t))
        neuron.post_spike(learner.t_post)
        neutered, source, path = value["return_neutered"], answer, self._path()
        if path is not None:
            neutered = neutered or path.return_off(self.factory)
            if value["op"] == "teach":
                source, held = path.sent(self.factory, answer, self.teaches)
                if held is not None:
                    self.factory = {**self.factory, "path_held": held}
                if source is None:  # nothing to send yet
                    neutered, source = True, answer
        if self._send_opposite:
            source = self._opposite(answer)
        packet = (source, self.clock + float(neuron.t_post))
        delay = max((r["delay"] for r in self.port.rows), default=0) if self.port else 0
        end = (
            self.clock
            + max(float(learner.t_post) + delay, max((u.window for u in self.units), default=0))
            + 1.0
        )
        if self.port is not None:
            self.port.apply(
                event_id=event_id,
                units=self.units,
                packet=packet,
                target_latencies=crossing,
                start=self.clock,
                end=end,
                reward=reward,
                learn=value["op"] == "teach" and self.reader.arm != "RSTDP_NOTUNE",
                eligible=tuple(
                    m and r["target"] not in self.population.frozen
                    for m, r in zip(open_mask(value["return_mask"]), self.port.rows, strict=True)
                )
                if self.population.frozen
                else tuple(open_mask(value["return_mask"])),
                neutered=neutered,
                delivered=delivered,
                per_event=self.factory.get("trace") == TRACE_PER_EVENT,
                unit_credit=credit
                if credit is not False
                else self._unit_credit(value, ranks, tau, afferents),
            )
            self.port.prune_pending(tau)  # bounded carry: only arrivals a later read can feel
            busy |= bool(self.port.pending)
        if busy and value["op"] == "teach":
            self.busy = self.teaches
        self.clock, self.last_event_id = end, event_id
        return answer

    def freeze_set(self):
        """Port step 2b (A+B 21:22Z; folds 21:52Z): the unit ids that fire on any taught text of
        this problem under the conditions a held read uses, by the same latency function the reads
        use. Pure: no state moves. Written on the solve row; never recomputed.
        - Return context: a held read (`read_held`) calls `port.reset_context()` first, and `_effect`
          reads the afferents ONCE per event, before its turn loop, so every held read runs with
          empty arrivals; `afferents={}` is that condition (pinned by a red that compares this set
          with the crossings recorded inside real held reads).
        - Texts: every epoch of `teach_epochs` is the same teach items in another order (only the
          order, and for U_S the label, changes), so the first epoch holds every distinct taught
          text (pinned by a red over 8 epochs of every registered problem).
        G10 step 3 S4 (A+B 06:00Z): a composite's own units fire only on delivered part answers,
        never under empty arrivals, so its solve row adds its whole segment."""
        fired = self.fires_on_taught(self.units)
        if "composite" in self.factory:
            return sorted(set(fired) | set(self.segment_ids()))
        return fired

    def fires_on_taught(self, units):
        """The ids among `units` that cross on any taught text of this problem under held-read
        conditions (freeze_set's function; also step 2d-i's admission assertion: a second bind's
        units must be silent on every solved problem's taught texts). A memory unit's spike depends on the
        turns before it, so it is stepped through every epoch this problem was taught, a begun one whole:
        a problem with fillers draws new ones in each. No other order of turns is judged here. A
        memory unit's lessons are rebuilt from the seed: the grower refuses to hold a problem bound
        with others (HELD_SCHEDULE)."""
        from snn_data_lake.growth.grown_code import latencies
        from snn_data_lake.growth.neuron_zoo import MemoryCells
        from snn_data_lake.readout import inseparable_problem as ip
        from snn_data_lake.readout import taught_problems as tp

        if not units:
            return []
        problem, seed = tp.growth_problem(self.factory["problem_id"]), self.factory["seed"]
        epoch = self.first_round()
        tau, fired = self.reader.learner.tau, set()
        plain = [u for u in units if not u.cell]
        for text in dict.fromkeys(turn.text for episode in epoch for turn in episode):
            crossing = latencies(plain, ip.ranks(text), tau, afferents={})
            fired |= {u.unit_id for u, t in zip(plain, crossing, strict=True) if t is not None}
        if len(plain) == len(units):
            return sorted(fired)
        epochs = max(1, math.ceil(self.teaches / len(epoch)))
        lessons = (e for taught in problem.teach_epochs(seed, epochs) for e in taught)
        for lesson in dict.fromkeys(tuple((t.text, t.role) for t in e) for e in lessons):
            memory = MemoryCells(units)
            for text, role in lesson:
                fired |= {k for k, spike in memory.step(text, role).items() if spike}
        return sorted(fired)

    def may_fire_on_taught(self, units, bound):
        """Gate 10 warm check (A, 2026-12-06 02:44Z, form (a)): the ids among `units` whose frozen-code
        drive plus `bound[unit_id]` (the most any carried afferents can add, `afferent_bound`) reaches
        threshold at some step of the window on some taught text of this problem. A superset of
        `fires_on_taught` (the bound is >= 0), so it covers cold (judged) and carried reads alike.
        No afferent reaches a memory unit's cell, so `fires_on_taught` itself answers for one.
        Ranks are computed once per distinct text."""
        from snn_data_lake.growth.grown_code import _drive
        from snn_data_lake.readout import inseparable_problem as ip

        epoch = self.first_round()
        texts = dict.fromkeys(turn.text for episode in epoch for turn in episode)
        tau = self.reader.learner.tau
        fired = set(self.fires_on_taught([u for u in units if u.cell]))
        for text in texts:
            ranks = ip.ranks(text)
            for u in units:
                if u.active and not u.cell and u.unit_id not in fired:
                    if any(
                        _drive(u, ranks, tau, t) + bound[u.unit_id] >= u.threshold
                        for t in range(1, u.window + 1)
                    ):
                        fired.add(u.unit_id)
        return sorted(fired)

    def held_digest(self, old=False):
        """Posed solve snapshot (A+B 2026-12-06 02:53Z): a digest of everything a held read's answer
        depends on: the reader's state mark (learner weights, solved stamp, return-port weights),
        the units, the feed, how each unit is heard (its pulse and its scope), and the post-reset
        fingerprint of a fork of THE reservoir (what `read_held` reads through). `old`: the form
        without pulse and scope, only to read a seal written in it (`held_digest_check`). The held
        read's return context is not in it: it is always the reset (empty) context. `read_held`
        rolls everything back, so a held read leaves it unchanged."""
        pool = reservoir_fork(self.reader.reservoir_of())
        pool.reset_carriers()
        pool.count = 0
        parts = [self.reader.state_mark(), unit_rows(self.units), self.feed, pool.fingerprint()]
        if self.factory.get("answer") == COMPOSITE_ANSWER:  # path piece 2: learned 1b sums
            parts.append(self.out_stats)
        if self._path() is not None:  # a G9 path arm: the read's changed path
            parts.append(self.factory["path"])
        if not old:  # by unit: a retired unit's number may stay in both, a rebuilt brain lacks it
            pulse = self.population.equal_pulse
            scopes = self.population.heard_lists(self.factory["problem_id"])
            parts.append(
                [[u.unit_id, u.unit_id in pulse, scopes.get(u.unit_id)] for u in self.units]
            )
        blob = json.dumps(parts, sort_keys=True)
        return ("" if old else HELD_DIGEST_V) + hashlib.sha256(blob.encode()).hexdigest()

    def held_output(self, episodes, parts_list=None):
        """held_out.v1 items: per episode, the held read's answer and every label's drive on that read
        (exact float bits), through `read_held` (learning off, rolled back). The drives are copied
        out of the read by the learner's `_g9_capture` seam, which changes no answer or state."""
        from threadpoolctl import threadpool_limits

        learner = self.reader.learner
        items = []
        learner.__dict__["_g9_capture"] = []  # in the copy, as it is in every read below
        try:
            snap = self.snapshot()  # one for every read: each leaves the actor as it found it
        finally:
            learner.__dict__.pop("_g9_capture", None)
        with threadpool_limits(limits=1):  # B low 2: the key's "blas1"
            for k, turns in enumerate(episodes):
                capture = []
                learner.__dict__["_g9_capture"] = capture
                try:
                    answer = self.read_held(
                        turns, parts=None if parts_list is None else parts_list[k], snap=snap
                    )
                finally:
                    learner.__dict__.pop("_g9_capture", None)
                _need(capture, "held_out.v1: the held read produced no drives")
                items.append([answer, [float(x).hex() for x in capture[-1]]])
        return items

    def read_held(
        self, turns, *, pool=None, left_units=(), return_neutered=False, parts=None, snap=None
    ):
        """R4's read: this actor's answer to one label-free episode with learning OFF, on a
        reset fork of `pool` (a staged copy, e.g. one with a leave applied) or of THE reservoir.
        No event, no journal row; every carrier it touched is rolled back. `left_units` names
        the units the copy has left: the read is taken as if each were already marked left
        (the leave wrapper judges BEFORE it commits mark_left), and the marks roll back too.
        `parts` (alpha route r1 section 4, a composite actor only): the parts' own cold held
        answers, in part order, delivered at the pinned offsets; required on a composite actor.
        `snap`: this actor's `snapshot()` as it stands, for a caller with many reads in a row."""
        snap = self.snapshot() if snap is None else snap
        afferents = None
        try:
            # the units under trial: in the staged copy, not in THE reservoir (B low 4)
            self.reader._staged_read = (
                frozenset()
                if pool is None
                else frozenset(pool._unit_ids.values())
                - frozenset(self.reader.reservoir_of()._unit_ids.values())
            )
            for unit_id in left_units:
                self.reader.mark_left(unit_id)
            if pool is not None and self._path() is not None:
                pool = self._path().carried(self.factory, pool)
            self.reader.drive._pool = reservoir_fork(
                self.reader.reservoir_of() if pool is None else pool
            )
            if self.port is not None:
                self.port.reset_context()
            # gate 10 afferent recording (A+B 02:29Z): the afferent state this held read is read
            # under -- always the RESET return context, by the line above (HELD_AFFERENTS)
            afferents = afferent_digest(
                {}
                if self.port is None
                else self.port.context(self.units, self.clock, neutered=return_neutered)
            )
            value = {
                "op": "read",
                "problem_id": self.factory["problem_id"],
                "turns": [list(t) for t in turns],
                "shifted_label": None,
                "neuron_mask": [True] * len(self.reader.learner.neurons),
                "return_mask": [True] * (0 if self.port is None else len(self.port.rows)),
                "return_neutered": return_neutered,
                **memory_key(self.units, turns),
                "read_v": 2,
            }
            comp = self.factory.get("composite")
            _need((comp is None) == (parts is None), "composite held read needs the parts' answers")
            if comp is not None:
                value["part_events"] = [f"held:{q}" for q in comp["parts"]]
                value["delivered"] = [
                    [f"{q}:{a}", o]
                    for q, a, o in zip(comp["parts"], parts, comp["offsets"], strict=True)
                ]
            return self._effect(value, event_id=f"held-read after {self.last_event_id}")
        finally:
            self.reader._staged_read = frozenset()
            self.rollback(snap)
            self.last_held_afferents = afferents

    def _opposite(self, answer):
        """The other of the problem's two labels; an answer that is neither goes back as it is."""
        from snn_data_lake.readout.taught_problems import growth_problem

        a, b = growth_problem(self.factory["problem_id"]).intents
        return {a: b, b: a}.get(answer, answer)

    def read_pair(self, first, second, *, silenced=(), opposite=False):
        """The answers to two label-free texts in a row, learning off: the first from a reset state, the
        second at once after it, with the first answer still on its way back to the units. Like
        `read_held`: no event, no journal row, all rolled back. `silenced`: these grown units are
        silent for both reads. `opposite` (A4-shuf): the first answer goes back as the other label."""
        ids = {u.unit_id for u in self.units}
        _need(set(silenced) <= ids, "G9_SILENCED_OUTSIDE_SEGMENT: this actor's own units only")
        snap, units, answers = self.snapshot(), self.units, []
        try:
            self.reader.drive._pool = reservoir_fork(self.reader.reservoir_of())
            if self.port is not None:
                self.port.reset_context()
            if silenced:
                self.units = tuple(u.silenced() if u.unit_id in silenced else u for u in units)
            for n, turns in enumerate((first, second)):
                self._send_opposite = opposite and n == 0
                value = {  # no `read_v`: that one empties the port, and the second read must hear it
                    "op": "read",
                    "problem_id": self.factory["problem_id"],
                    "turns": [list(t) for t in turns],
                    "shifted_label": None,
                    "neuron_mask": [True] * len(self.reader.learner.neurons),
                    "return_mask": [True] * (0 if self.port is None else len(self.port.rows)),
                    "return_neutered": False,
                }
                answers.append(self._effect(value, event_id=f"pair-read {n} after {snap['event']}"))
            return tuple(answers)
        finally:
            self.__dict__.pop("_send_opposite", None)
            if silenced:  # a shared population's units are not in the snapshot
                self.units = units
            self.rollback(snap)

    def state_dict(self, bind=False):
        if self.shared:  # step 2d-i P1: segment + episode view; the population rides once beside
            schema, units, feed = SHARED_ACTOR_SCHEMA, self.segment_units(), self.segment_feed()
            port = self.port.episode_state()
        else:
            schema, units, feed = "g9.posed.actor.v1", self.units, copy.deepcopy(self.feed)
            if "composite" in self.factory:  # alpha route r1: its own schema (one-way door)
                schema = COMPOSITE_SCHEMA
            port = None if self.port is None else self.port.state_dict()
        return {
            "schema": schema,
            "factory": self._factory_copy(),
            "units": unit_rows(units),
            "feed": feed,
            "reader": self.reader.state_dict(bind=bind),
            "port": port,
            "clock": self.clock,
            "event": self.last_event_id,
            "neutered": self.return_neutered,
            "reads": self.reads,
            "teaches": self.teaches,
        } | (
            {
                "out_stats": copy.deepcopy(self.out_stats),
                "out_table": [list(u.out) for u in self.segment_units()],
            }
            if self._out_v1()  # a composite's, which never ends early
            else {"quiet": self.busy}
            if self._quiet()
            else {}
        )

    def _quiet(self):
        """Whether this problem was posed with amendment (p) 13's early end, for the reader it is for."""
        f = self.factory
        fix = (f.get("engine_binding") or {}).get("growth_fix") or {}
        return (
            fix.get("quiet") == QUIET_RULE
            and f.get("reader_teach") == READER_TEACH_RULE
            and not {"teach_key", "composite"} & set(f)
        )

    def quiet_epochs(self, start):
        """How many scheduled epochs the attempt that began at lesson `start` needs: up to the end of
        its first one with no busy lesson in or after it, or all."""
        binding = self.factory["engine_binding"]
        sizes = [len(e) for e in binding["schedule"][: binding["growth_fix"]["fit_epochs"]]]
        for k, size in enumerate(sizes, 1):
            if self.busy <= start:
                return k
            start += size
        return len(sizes)

    def rest_due(self):
        """The lessons left of an attempt that may end here, else 0."""
        if not self._quiet() or self.reader.solved is not None:
            return 0
        binding = self.factory["engine_binding"]
        sizes = [len(e) for e in binding["schedule"][: binding["growth_fix"]["fit_epochs"]]]
        used = self.teaches % sum(sizes)
        ends = sum(sizes[: self.quiet_epochs(self.teaches - used)])
        return sum(sizes) - used if used == ends else 0

    def hearing(self):
        """What decides, beside the text, how a lesson is heard when no return signal waits, and the
        return weights: the units and the pool's structure (amendment (p) 13 point 3)."""
        weights = None if self.port is None else list(self.port.weights)
        pool = self.reader.drive._pool.params_fingerprint()
        source = json.dumps([weights, unit_rows(self.units), pool])
        return hashlib.sha256(source.encode()).hexdigest()

    def _out_v1(self):
        return self.factory.get("answer") == COMPOSITE_ANSWER

    def _new_fit(self):
        """Growth setting exam.v1: the first teach of each attempt after the first starts the reader over
        from its start weights. A function of the teach count and the bind row, so a replay repeats it."""
        binding = self.factory.get("engine_binding") or {}
        fit = (binding.get("growth_fix") or {}).get("fit_epochs")
        if fit is None or not self.teaches or self.reader.solved is not None:
            return
        if self.teaches % sum(map(len, binding["schedule"][:fit])):
            return
        _need(
            not self.reader.joined and not self.reader.masked,
            "GROWTH_FIX_EXAM: a reader widened over joined lines has no start weights",
        )
        self.reader.learner = self._start_learner()

    def _start_learner(self):
        """This actor's label learner with its start weights, as its factory names it."""
        f = self.factory
        learner = _reader_learner(self.reader.labels, f["seed"], f.get("reader_code"))
        if "reader_band" in f:
            learner._g9_reader_band = self.reader.learner._g9_reader_band
        if "reader_lr" in f:
            set_reader_rate(learner, f["reader_lr"])
        return learner

    def _hand_reader(self, staged, admitting):
        """An admission hands this actor's reader to `staged` whole. Under the growth_fix restart
        setting the ADMITTING actor's learner starts over instead while the problem is unsolved
        (G3 growth fix 3): `staged`'s own start-weight learner stays, everything else is carried."""
        fix = (self.factory.get("engine_binding") or {}).get("growth_fix") or {}
        start = None
        if admitting and "restart" in fix and self.reader.solved is None:
            _need(
                not self.reader.joined and not self.reader.masked,
                "GROWTH_FIX_RESTART: a reader widened over joined lines has no start weights",
            )
            start = staged.reader.learner
        staged.reader.load_state_dict(self.reader.state_dict())
        if start is not None:
            staged.reader.learner = start

    def expanded(self, value, birth_records):
        """Stage an admission, preserving every old learned weight/trace/pending arrival."""
        _need(
            self.factory["population_origin"] == "born", "constructed control cannot admit growth"
        )
        factory = self.admit_factory(value, [u.unit_id for u in self.units])
        old_ids = [u.unit_id for u in self.units]
        staged = type(self)(factory, birth_records, self.reader.reservoir_of)
        _need(
            unit_rows(staged.units[: len(old_ids)]) == unit_rows(self.units),
            "admission cannot erase old learned outputs, active flags or immutable fields",
        )
        _need(
            all(
                new[: len(old_ids)] == old for new, old in zip(staged.feed, self.feed, strict=True)
            ),
            "admission cannot resample old feed",
        )
        self._hand_reader(staged, True)
        if self.port is not None:
            old_keys = [(r["source"], r["target"]) for r in self.port.rows]
            new_index = {(r["source"], r["target"]): k for k, r in enumerate(staged.port.rows)}
            _need(
                all(
                    key in new_index and staged.port.rows[new_index[key]] == old
                    for key, old in zip(old_keys, self.port.rows, strict=True)
                ),
                "admission cannot replace an old attachment or receipt",
            )
            for old_k, key in enumerate(old_keys):
                new_k = new_index[key]
                for attr in ("weights", "eligibility", "pre", "post"):
                    getattr(staged.port, attr)[new_k] = copy.deepcopy(
                        getattr(self.port, attr)[old_k]
                    )
            staged.port.pending = [(new_index[old_keys[k]], t) for k, t in self.port.pending]
            for attr in ("clock", "last_event_id", "reset_count"):
                setattr(staged.port, attr, getattr(self.port, attr))
            staged.port._validate_state()
        elif staged.port is not None:
            # the first units: their port starts at the actor's own time, or a brain saved before the
            # next lesson is refused at restore (G9_RETURN_CLOCK_JOIN)
            staged.port.clock = self.clock
        staged.clock, staged.last_event_id = self.clock, self.last_event_id
        staged.reads, staged.teaches = self.reads, self.teaches
        staged.busy = self.busy
        staged.return_neutered = self.return_neutered
        return staged

    def admit_factory(self, value, old_ids):
        """The admitting actor's factory after `value` (`old_ids`: its ordered segment): the segment
        fields from the row, every new output circuit eligible (owner1038), old masks kept."""
        from snn_data_lake.readout import _IXN_INTENTS

        factory = self._factory_copy()
        for key in ("units", "birth_rows", "w_feed", "attachments"):
            factory[key] = copy.deepcopy(value[key])
        new_ids = [r["unit_id"] for r in value["units"]]
        _need(
            new_ids[: len(old_ids)] == list(old_ids) and len(new_ids) > len(old_ids),
            "admission extends the actual ordered segment; no old target replacement",
        )
        factory["out_eligible"] += [
            [True] * len(u.out)
            for u in units_from_rows(value["units"], len(_IXN_INTENTS))
            if u.unit_id not in old_ids
        ]
        return factory

    def admitted_onto(self, value, birth_records, population):
        """Shared-admit row (y): this actor restaged on `population` (the population with the
        admitted units appended). The admitting actor's factory takes the row as `expanded` does;
        every actor keeps its reader, its out_stats and its episode entries for every held row,
        matched by (source, target); the new rows start empty, as a join's do."""
        factory = self.factory
        if value["problem_id"] == factory["problem_id"]:
            _need(factory["population_origin"] == "born", "constructed control cannot admit growth")
            factory = self.admit_factory(value, self.segment_ids())
        # a solved composite's solve-row field is not a bind field: the staged actor is built from
        # the bind factory and takes the recorded baseline back, as `_effect` writes it (unit-source
        # re-cut dev finding, 2026-12-07: it refused "factory fields" on every shared admit)
        mark = factory.get("composite_solved")
        staged = type(self)(
            {k: v for k, v in factory.items() if k != "composite_solved"},  # it takes a copy
            birth_records,
            self.reader.reservoir_of,
            population,
            attach=True,
        )
        if mark is not None:
            staged.factory = {**staged.factory, "composite_solved": copy.deepcopy(mark)}
        self._hand_reader(staged, value["problem_id"] == self.factory["problem_id"])
        new_index = {(r["source"], r["target"]): k for k, r in enumerate(staged.port.rows)}
        old_to_new = {}
        for old_k, r in enumerate(self.port.rows):
            new_k = new_index[(r["source"], r["target"])]
            old_to_new[old_k] = new_k
            for attr in ("eligibility", "pre", "post"):
                getattr(staged.port, attr)[new_k] = getattr(self.port, attr)[old_k]
        staged.port.pending = [(old_to_new[i], t) for i, t in self.port.pending]
        for attr in ("clock", "last_event_id", "reset_count"):
            setattr(staged.port, attr, getattr(self.port, attr))
        staged.port._validate_state()
        staged.clock, staged.last_event_id = self.clock, self.last_event_id
        staged.reads, staged.teaches = self.reads, self.teaches
        staged.busy = self.busy
        staged.return_neutered = self.return_neutered
        staged.out_stats = copy.deepcopy(self.out_stats)
        return staged

    def retired(self, value, birth_records):
        """Stage a retire (one-grower T6c piece B): the named unit comes OUT in one step, its unit row,
        its feed column, its output mask and its return-port entries together, so the feed stays
        (pool rows x units). Staged like an admission (the actor's shape changes; `_effect` refuses
        it by its own line). Every other unit keeps its learned outputs, feed column and port state.
        The birth row in the lake is immortal and stays; only the actor's carrier drops it."""
        _need(self.factory["population_origin"] == "born", "constructed control retires nothing")
        uid = value["unit_id"]
        ids = [u.unit_id for u in self.units]
        _need(uid in ids, "retire names a unit this actor holds, by its id")
        k = ids.index(uid)
        factory = copy.deepcopy(self.factory)
        for key in ("units", "birth_rows"):
            factory[key] = [r for r in factory[key] if r["unit_id"] != uid]
        factory["w_feed"] = [row[:k] + row[k + 1 :] for row in factory["w_feed"]]
        factory["attachments"] = [r for r in factory["attachments"] if r["target"] != uid]
        del factory["out_eligible"][k]
        staged = type(self)(factory, birth_records, self.reader.reservoir_of)
        _need(
            unit_rows(staged.units) == [r for r in unit_rows(self.units) if r["unit_id"] != uid]
            and staged.feed == [row[:k] + row[k + 1 :] for row in self.feed],
            "retire removes exactly the named unit; no other learned output or feed column moves",
        )
        staged.reader.load_state_dict(self.reader.state_dict())
        if staged.port is not None:
            old_index = {(r["source"], r["target"]): i for i, r in enumerate(self.port.rows)}
            _need(
                all(
                    self.port.rows[old_index[(r["source"], r["target"])]] == r
                    for r in staged.port.rows
                ),
                "retire cannot replace a kept attachment or receipt",
            )
            new_index = {}
            for new_k, r in enumerate(staged.port.rows):
                old_k = old_index[(r["source"], r["target"])]
                new_index[old_k] = new_k
                for attr in ("weights", "eligibility", "pre", "post"):
                    getattr(staged.port, attr)[new_k] = copy.deepcopy(
                        getattr(self.port, attr)[old_k]
                    )
            staged.port.pending = [
                (new_index[i], t) for i, t in self.port.pending if i in new_index
            ]
            for attr in ("clock", "last_event_id", "reset_count"):
                setattr(staged.port, attr, getattr(self.port, attr))
            staged.port._validate_state()
        staged.clock, staged.last_event_id = self.clock, self.last_event_id
        staged.reads, staged.teaches = self.reads, self.teaches
        staged.busy = self.busy
        staged.return_neutered = self.return_neutered
        return staged

    def retired_onto(self, value, birth_records, population):
        """Port step 2d-ii: this actor restaged on `population` (the population without the retired
        unit). The owner's factory drops the unit exactly as `retired` does; every actor keeps its
        reader and its episode entries for every kept row, matched by (source, target)."""
        uid = value["unit_id"]
        factory = copy.deepcopy(self.factory)
        seg = self.segment_ids()
        if uid in seg:
            _need(factory["population_origin"] == "born", "constructed control retires nothing")
            k = seg.index(uid)
            for key in ("units", "birth_rows"):
                factory[key] = [r for r in factory[key] if r["unit_id"] != uid]
            factory["w_feed"] = [row[:k] + row[k + 1 :] for row in factory["w_feed"]]
            factory["attachments"] = [r for r in factory["attachments"] if r["target"] != uid]
            del factory["out_eligible"][k]
        staged = type(self)(
            factory, birth_records, self.reader.reservoir_of, population, attach=True
        )
        staged.reader.load_state_dict(self.reader.state_dict())
        old_index = {(r["source"], r["target"]): i for i, r in enumerate(self.port.rows)}
        new_index = {}
        for new_k, r in enumerate(staged.port.rows):
            old_k = old_index[(r["source"], r["target"])]
            new_index[old_k] = new_k
            for attr in ("eligibility", "pre", "post"):
                getattr(staged.port, attr)[new_k] = getattr(self.port, attr)[old_k]
        staged.port.pending = [(new_index[i], t) for i, t in self.port.pending if i in new_index]
        for attr in ("clock", "last_event_id", "reset_count"):
            setattr(staged.port, attr, getattr(self.port, attr))
        staged.port._validate_state()
        staged.clock, staged.last_event_id = self.clock, self.last_event_id
        staged.reads, staged.teaches = self.reads, self.teaches
        staged.busy = self.busy
        staged.return_neutered = self.return_neutered
        return staged

    @classmethod
    def restore(cls, saved, birth_records, reservoir_of, accept_code_change=False, population=None):
        """`population` (step 2d-i P2): the restored shared population; the actor ATTACHES to it
        (its segment must already be there) and its carrier must be the shared form, and the
        shared form restores only with one."""

        _need(
            type(saved) is dict
            and set(saved)
            == {
                "schema",
                "factory",
                "units",
                "feed",
                "reader",
                "port",
                "clock",
                "event",
                "neutered",
                "reads",
                "teaches",
            }
            | (
                {"out_stats", "out_table"}
                if type(saved.get("factory")) is dict
                and saved["factory"].get("answer") == COMPOSITE_ANSWER
                else set()
            )
            | ({"quiet"} & set(saved))
            and saved["schema"]
            == (
                SHARED_ACTOR_SCHEMA
                if population is not None
                else COMPOSITE_SCHEMA
                if type(saved.get("factory")) is dict and "composite" in saved["factory"]
                else "g9.posed.actor.v1"
            ),
            "complete actor carrier",
        )
        if population is None:
            staged = cls(saved["factory"], birth_records, reservoir_of)
            if "out_table" in saved:  # path piece 2: the learned out, typed, over the bind units
                table = saved["out_table"]
                _need(
                    type(table) is list
                    and len(table) == len(staged.units)
                    and all(
                        type(row) is list
                        and len(row) == len(u.out)
                        and all(type(v) is float and math.isfinite(v) for v in row)
                        for row, u in zip(table, staged.units, strict=False)
                    ),
                    "out_v1 out_table carrier",
                )
                from dataclasses import replace

                from snn_data_lake.growth.grown_code import _check_unit

                staged.units = tuple(
                    replace(u, out=tuple(row)) for u, row in zip(staged.units, table, strict=True)
                )
                for u in staged.units:
                    _check_unit(u, u.out)  # Dale side, finite
            units, feed = staged.units, staged.feed
        else:
            staged = cls(saved["factory"], birth_records, reservoir_of, population, attach=True)
            units, feed = staged.segment_units(), staged.segment_feed()
        staged.population.judged = True  # a copy, until a Brain installs it
        _need(
            unit_rows(units) == saved["units"] and feed == saved["feed"],
            "admitted population/feed differs from the saved factory",
        )
        staged.reader.load_state_dict(
            saved["reader"],
            accept_code_change=accept_code_change,
            owner_of=lambda u: (birth_records.get(u) or {}).get("problem_id"),
        )
        check_restored_reader_lr(staged)
        _need((staged.port is None) == (saved["port"] is None), "missing actual return carrier")
        if staged.shared:
            staged.port.load_episode_state(saved["port"])
        elif staged.port is not None:
            staged.port.load_state_dict(saved["port"])
        _need(
            type(saved["neutered"]) is bool
            and type(saved["clock"]) is float
            and math.isfinite(saved["clock"])
            and saved["clock"] >= 0
            and all(type(saved[k]) is int and saved[k] >= 0 for k in ("reads", "teaches")),
            "invalid actor clock/counts",
        )
        _need(
            saved["event"] is None or type(saved["event"]) is str and saved["event"],
            "invalid actor continuation identity",
        )
        staged.clock, staged.last_event_id = saved["clock"], saved["event"]
        if "out_stats" in saved:  # path piece 2: learned 1b sums, typed
            labels = staged.factory["labels"]
            _need(
                type(saved["out_stats"]) is dict
                and (staged.factory["out_rule"] == "1b" or not saved["out_stats"])
                and all(
                    k in labels
                    and type(v) is list
                    and len(v) == 2
                    and type(v[0]) is float
                    and math.isfinite(v[0])
                    and type(v[1]) is int
                    and v[1] > 0
                    for k, v in saved["out_stats"].items()
                ),
                "out_v1 out_stats carrier",
            )
            staged.out_stats = copy.deepcopy(saved["out_stats"])
        _need(
            staged.port is None or staged.port.clock == staged.clock,
            "G9_RETURN_CLOCK_JOIN: actor and return carrier differ",
        )
        staged.return_neutered = saved["neutered"]
        staged.reads, staged.teaches = saved["reads"], saved["teaches"]
        # saved without the number: unknown, so a whole epoch is watched from here on
        staged.busy = saved.get("quiet", staged.teaches)
        _need(
            type(staged.busy) is int
            and 0 <= staged.busy <= staged.teaches
            and ("quiet" not in saved or staged._quiet()),
            "quiet: the count at the last lesson that was not quiet, on a problem posed with it",
        )
        _need(
            not (staged.stale_trace_learner() and staged.teaches > 0),
            "G9_RETURN_TRACE_PREFIX: a carrier whose return rows learned under the stale trace "
            "(eligibility row r1: refused, never replayed under the new rule)",
        )
        return staged


def growth_exam(factory):
    """The exam that a problem's binding names ("exam.v1", "exam.v2"), or None."""
    fix = (factory.get("engine_binding") or {}).get("growth_fix") or {}
    return fix["check"] if fix.get("check") in ("exam.v1", "exam.v2") else None


def exam_lessons(factory):
    """How many lessons one attempt of a problem with a growth exam has."""
    binding = factory["engine_binding"]
    return sum(map(len, binding["schedule"][: binding["growth_fix"]["fit_epochs"]]))


def pair_reads(actor, silenced=()):
    """Every pair of a "back" problem read once (`PosedActor.read_pair`), learning off: a row per pair with
    its item, both answers, both right answers, and whether A4-shuf's mask turned the answer sent back.
    A pair is right when both answers are."""
    from snn_data_lake.readout import posed_path
    from snn_data_lake.readout.taught_problems import growth_problem

    problem, seed = growth_problem(actor.factory["problem_id"]), actor.factory["seed"]
    items = problem.items(seed, "validation")
    mask, rows = posed_path.turned(actor.factory, items), []
    for item in items:
        pair = problem.pair(item)
        said = actor.read_pair(
            *([[t.text, t.role, None] for t in episode] for episode in pair),
            silenced=silenced,
            opposite=item in mask,
        )
        truth = tuple(episode[-1].label for episode in pair)
        rows.append(
            {
                "item": item,
                "said": said,
                "truth": truth,
                "turned": item in mask,
                "right": said == truth,
            }
        )
    return rows


def exam_texts(actor):
    """The texts of the growth exam that `actor`'s binding names, in the exam's order."""
    from snn_data_lake.readout import taught_problems as tp

    problem = tp.growth_problem(actor.factory["problem_id"])
    items = tp.exam_items(problem, actor.factory["seed"], growth_exam(actor.factory))
    return [tp.combo_text(problem.family, item) for item in items]


def relearn_reads(actor, said=None, rest=lambda: None):
    """The texts of the check a problem was solved by, as `actor`'s held reads: [answer, right answer] each. The
    growth exam its binding names, else the validation split. `said`: what the two parts of a group say about a
    text; its exam is the validation texts, each once. `rest` is called after each text."""
    from snn_data_lake.readout import taught_problems as tp

    problem, seed = tp.growth_problem(actor.factory["problem_id"]), actor.factory["seed"]

    def read(turns):
        answer = actor.read_held(turns, parts=said(turns) if said else None)
        rest()
        return answer

    if check := growth_exam(actor.factory) or (said and "exam.v1"):
        reads = [
            (
                read([[tp.combo_text(problem.family, item), "probe", None]]),
                problem.label(seed, item),
            )
            for item in tp.exam_items(problem, seed, check)
        ]
    elif problem.kind == "back":
        reads = [(row["said"], row["truth"]) for row in pair_reads(actor)]
        rest()  # its few pairs are read in one go
    else:
        reads = tp.read_split(
            problem,
            seed,
            "validation",
            lambda seen: (
                read([[t.text, t.role, None] for t in seen]) if seen[-1].role == "probe" else None
            ),
        )
    _need(reads, "RELEARN_CHECK: no text to judge this problem on")
    return reads


def relearn_check(actor, said=None, rest=lambda: None):
    """`relearn_reads`, counted: (texts read, wrong ones)."""
    reads = relearn_reads(actor, said, rest)
    return len(reads), sum(answer != label for answer, label in reads)


def actor_context(actor):
    """Primitive learned carrier shared with the ACTUAL 52-input Brain chat learner."""
    _need(
        "composite" not in actor.factory,
        "PUBLISH_COMPOSITE_REFUSED: no chat context of a composite",
    )
    seg = actor.segment_units()  # the operated actor's SEGMENT (port step 2d-i P4; = all, flag off)
    aff = (
        {}
        if actor.port is None
        else actor.port.context(actor.units, actor.clock, neutered=actor.return_neutered)
    )
    aff = {u.unit_id: aff[u.unit_id] for u in seg if u.unit_id in aff}
    context = {
        "problem_id": actor.factory["problem_id"],
        "units": unit_rows(seg),
        "afferents": [[uid, [[t, w] for t, w in aff[uid]]] for uid in sorted(aff)],
        "t_post_g": actor.factory["t_post_g"],
        "out_eligible": copy.deepcopy(actor.factory["out_eligible"]),
    }
    if actor.population.out_band:  # DESIGN 2.3: the key exists only when the bound is ON
        context["out_band"] = True
    return context


def sync_actor_context(ixn, actors):
    """Install actual locally updated out weights; immutable born fields cannot drift."""

    context = ixn._g9_context
    if context is None:
        return
    pid = context["problem_id"]
    _need(pid in actors, "live context lacks its real owner actor")
    actor = actors[pid]
    # backstop (A+B 23:26Z): the chat deposit's write-back never lands on a composite / out_v1 actor
    _need(
        "composite" not in actor.factory and actor.factory.get("answer") != COMPOSITE_ANSWER,
        "PUBLISH_COMPOSITE_REFUSED: the chat deposit never writes a composite actor's out",
    )
    updated = units_from_rows(context["units"], len(ixn.responses))
    seg = actor.segment_units()
    _need(
        len(updated) == len(seg)
        and all(
            (a.unit_id, a.w_in, a.threshold, a.window, a.sign, a.active, a.cell)
            == (b.unit_id, b.w_in, b.threshold, b.window, b.sign, b.active, b.cell)
            for a, b in zip(seg, updated, strict=True)
        ),
        "chat changed immutable population",
    )
    # written back per unit id (port step 2d-i P4; the whole population when the flag is off)
    by_id = {u.unit_id: u for u in updated}
    actor.units = tuple(by_id.get(u.unit_id, u) for u in actor.units)
    actor.factory["units"] = unit_rows(updated)
    if actor.port is not None:
        actor.port.validate_population(actor.units)


def _chat_context(ixn):
    from snn_data_lake.readout import _IXN_INTENTS

    c = ixn._g9_context
    _need(
        type(c) is dict
        and set(c) - {"out_band"}
        == {"problem_id", "units", "afferents", "t_post_g", "out_eligible"}
        and c.get("out_band", True) is True
        and ixn.n_in == 52
        and tuple(ixn.responses) == _IXN_INTENTS,
        "typed Brain chat52/grown return context",
    )
    units = units_from_rows(c["units"], len(ixn.responses))
    ids = [u.unit_id for u in units]
    pairs = c["afferents"]
    _need(
        type(pairs) is list
        and [r[0] for r in pairs] == ids
        and all(type(r) is list and len(r) == 2 and type(r[1]) is list for r in pairs),
        "complete ordered return queue",
    )
    aff = {}
    for uid, values in pairs:
        _need(
            all(
                type(r) is list
                and len(r) == 2
                and all(type(v) is float and math.isfinite(v) for v in r)
                for r in values
            ),
            "finite actual return time/weight pair",
        )
        aff[uid] = [tuple(r) for r in values]
    _need(
        type(c["t_post_g"]) is float
        and math.isfinite(c["t_post_g"])
        and c["t_post_g"] > max((u.window for u in units), default=0),
        "actual grown read time",
    )
    mask = c["out_eligible"]
    _need(
        type(mask) is list
        and len(mask) == len(units)
        and all(
            type(r) is list and len(r) == len(ixn.responses) and all(type(v) is bool for v in r)
            for r in mask
        ),
        "all actual output circuits",
    )
    return c, units, aff


def grown_drives(units, ranks, tau, t_post_g, afferents, n_labels):
    """The grown units' drive toward each label at the read time: sum over units of out[k] x PSP of
    the unit's spike (unit-to-answer path r1: the ONE expression, used by the chat read and by an
    out_v1 actor's posed read through its own ranks and afferents)."""
    from snn_data_lake.growth.grown_code import segment_psp

    phi = segment_psp(units, ranks, tau, t_post_g, afferents=afferents)
    return [sum(u.out[k] * p for u, p in zip(units, phi, strict=True)) for k in range(n_labels)]


def chat_grown_drives(ixn, code):
    if ixn._g9_context is None:
        return [0.0] * len(ixn.responses)
    c, units, aff = _chat_context(ixn)
    return grown_drives(units, code, ixn.tau, c["t_post_g"], aff, len(ixn.responses))


def grown_out_deposit(units, li, ranks, tau, t_post_g, afferents, eligible, neuron, reward, band):
    """The trial-local R-STDP deposit on the grown units' out synapses toward label `li` (the ONE
    body: the chat deposit and an out_v1 actor's posed deposit both call it). Returns the units."""
    from dataclasses import replace

    from snn_data_lake.growth.grown_code import clip_to_sign, latencies
    from snn_data_lake.plasticity.r_stdp import accumulate_causal, reward_deltas

    updated = []
    # once, cascade-aware, exactly as the read (segment_psp) times them: a linked unit's spike
    # includes its links
    ids = sorted(u.unit_id for u in units)
    times = dict(zip(ids, latencies(units, ranks, tau, afferents=afferents)))
    for k, unit in enumerate(units):
        t = times[unit.unit_id]
        if t is None or not eligible[k][li]:
            updated.append(unit)
            continue
        e = [0.0]
        accumulate_causal(e, ((0, t_post_g - t),), neuron.a_plus, neuron.tau_plus)
        delta = reward_deltas(e, float(reward), neuron.lr)[0]
        out = list(unit.out)
        out[li] = clip_to_sign(
            [out[li] + delta], unit.sign, unit.unit_id, band=band, prior=[out[li]]
        )[0]
        updated.append(replace(unit, out=tuple(out)))
    return updated


def chat_grown_deposit(ixn, li, code, reward):
    """The existing trial-local R-STDP deposit extended to actual G3 out synapses."""
    from snn_data_lake.growth.grown_code import label_band

    if ixn._g9_context is None:
        return
    c, units, aff = _chat_context(ixn)
    # grown output band (DESIGN 2.1-2.3): the ratchet clip when the population's bound is ON; NO
    # BAND (no stack consolidation) behaves as OFF
    band = label_band(ixn) if c.get("out_band") else None
    updated = grown_out_deposit(
        units,
        li,
        code,
        ixn.tau,
        c["t_post_g"],
        aff,
        c["out_eligible"],
        ixn.neurons[li],
        reward,
        band,
    )
    c["units"] = unit_rows(updated)


def resource_receipt(actors, engine_arm, ledger, *, silenced=None):
    """RQ1/RQ2/RQ3 of the dated Round 3 brief: actual populations, never profiles.

    G3 2.7 counts every E/I unit; plan G9 compares the final size. SC-012b
    compares equal-count silence using the complete actual inactive population;
    caller-listed subsets cannot discount inactive units from the intervention.
    Evaluations, stored synapses, attachments and
    actual pool ticks/actor intervals are reported, with no equality assertion.
    Logical compute is reported here; this receipt makes no wall-time claim.
    """
    from snn_data_lake.growth.growth_loop import Ledger

    _need(
        type(actors) is dict and engine_arm in actors and actors,
        "G9 resource receipt needs named real arms",
    )
    _need(type(ledger) is Ledger, "G9 resource receipt needs the real ledger")
    _need(
        all(type(a) is PosedActor for a in actors.values()),
        "G9 resource receipt refuses constructed profiles",
    )
    _need(
        actors[engine_arm].factory["population_origin"] == "born",
        "G9 engine arm needs admitted units",
    )
    from snn_data_lake.growth.batch_reconciler import reconcile_batches

    for actor in actors.values():
        if actor.factory["population_origin"] == "born":
            # Accounting is never certified over an unsettled batch; the named refusal stands.
            reconcile_batches(ledger, actor.factory["problem_id"])
    births = ledger.birth_records()
    result = {}
    for name, actor in actors.items():
        ids = tuple(u.unit_id for u in actor.units)
        _need(len(ids) == len(set(ids)), "G9 resource duplicate actual unit")
        if actor.factory["population_origin"] == "born":
            saved = {r["unit_id"]: r for r in actor.factory["birth_rows"]}
            _need(
                set(saved) == set(ids)
                and all(births.get(uid) == row for uid, row in saved.items()),
                "G9 resource actual admission provenance mismatch",
            )
            _need(
                set(ids)
                == {
                    uid
                    for uid, row in births.items()
                    if row["problem_id"] == actor.factory["problem_id"]
                },
                "G9 resource omitted admitted unit",
            )
            evaluations = ledger.ledger(actor.factory["problem_id"]).spend_evals
        else:
            _need(not actor.factory["birth_rows"], "G9 constructed arms are not admissions")
            evaluations = 0  # no candidate search in this actual constructor
        pool = actor.reader.drive._pool
        result[name] = {
            "origin": actor.factory["population_origin"],
            "U": len(ids),
            "E": sum(u.sign == 1 for u in actor.units),
            "I": sum(u.sign == -1 for u in actor.units),
            "unit_ids": list(ids),
            "candidate_evaluations": evaluations,
            "synapses": {
                "grown_input": sum(len(u.w_in) for u in actor.units),
                "grown_output": sum(len(u.out) for u in actor.units),
                "feed": sum(len(r) for r in actor.feed),
                "reader": sum(len(n.w) for n in actor.reader.learner.neurons),
                "pool_recurrent": int(pool.w.size),
                "pool_input": int(pool.w_in.size),
            },
            "attachments": 0 if actor.port is None else len(actor.port.rows),
            "compute": {
                "pool_ticks_since_reset": pool.count,
                "actor_clock": actor.clock,
                "teach_events": actor.teaches,
                "read_events": actor.reads,
            },
        }
    final_u = result[engine_arm]["U"]
    for name, row in result.items():
        _need(
            row["U"] == final_u,
            f"G9_RQ1_UNIT_COUNT_MISMATCH: {name} U={row['U']} engine U={final_u}",
        )
    if silenced is not None:
        _need(
            type(silenced) is dict and set(silenced) <= set(actors) and len(silenced) >= 2,
            "G9 silencing needs named compared arms",
        )
        counts = {}
        for name, ids in silenced.items():
            _need(
                type(ids) is tuple
                and len(ids) == len(set(ids))
                and all(type(uid) is int for uid in ids),
                "G9 actual unique silenced IDs",
            )
            units = {u.unit_id: u for u in actors[name].units}
            _need(
                set(ids) <= set(units) and all(not units[uid].active for uid in ids),
                "G9 silencing receipt lacks actual silenced units",
            )
            inactive = {uid for uid, unit in units.items() if not unit.active}
            _need(
                set(ids) == inactive,
                f"G9_RQ2_UNLISTED_INACTIVE_UNITS: {name} unlisted={sorted(inactive - set(ids))}",
            )
            counts[name] = len(inactive)
        _need(len(set(counts.values())) == 1, "G9_RQ2_SILENCING_COUNT_MISMATCH")
        _need(
            {actors[name].factory["population_origin"] for name in counts}
            == {"born", "constructed"},
            "G9 SC-012b requires grown versus pre-sized silencing",
        )
        for name, count in counts.items():
            result[name]["silenced_N"] = count
    return {
        "schema": "g9.resources.v1",
        "engine_arm": engine_arm,
        "equalized": ["U", "silenced_N"] if silenced is not None else ["U"],
        "reported_only": ["candidate_evaluations", "synapses", "attachments", "compute"],
        "arms": result,
    }


def main():
    """Cheap typed-source/width RED, no Brain, campaign or lake writes."""
    from snn_data_lake.growth.grown_code import GrownUnit

    unit = GrownUnit(1, (0.0,) * 52, 1.0, 12, 1, (0.0,) * 6)
    assert units_from_rows(unit_rows((unit,)), 6) == (unit,)
    broken = unit_rows((unit,))
    broken[0]["w_in"] = [0.0] * 64
    try:
        units_from_rows(broken, 6)
    except PosedRefused as exc:
        assert "52-code" in str(exc)
    else:
        raise AssertionError("G9 width RED failed")
    print("posed_problem self-check OK: typed unit roundtrip and named width RED")


if __name__ == "__main__":
    main()
