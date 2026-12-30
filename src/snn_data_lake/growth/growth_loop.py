"""specs/022 T111 (G3) P3: the grow-attempt loop, the budget pause, the problem ledger and the unit journal.

Pre-registration: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.4, 2.6, 2.9 C8/C13/C18, 2.12a.
Owner 2026-09-25 (POLICIES P4d): grow only while a problem's solved predicate fails; stop, attempt, repeat; pause
at a budget relative to a persisted running baseline (P1); at the limit report UNSOLVED, stop growing, keep the
problem OPEN to retry after sleep or new teaching; journal units into the lake when grown.

- THE LOOP. Grow one whole batch -> attempt (learning ON, E epochs) -> solved? stop : repeat, until the gate
  refuses the next batch. LITERAL grows before every attempt (the owner's rule); CERTIFICATE-GATED grows only
  while the learner's diagnosis licenses growth (CAPACITY / STATE / STATE+CAPACITY) and otherwise attempts
  without growth, at most A_max = 3 consecutive times, ending LEARNING_RULE_DEFICIT (a separator exists) or
  UNRESOLVED (2.4). DATA grows nothing and attempts nothing (CONTRADICTORY). Every terminal state is a ledger
  row; none reports solved; every one but SOLVED keeps the problem OPEN.
- THE PAUSE is GrowthStop's problem key (one stop rule): grow only while unsolved and the next whole batch fits
  the allowance (D5). A retry with no new teaching draws no fresh budget: it attempts once, without growth.
- THE BUDGET: G3 owns the mechanism, G2's Problem record the VALUES (BudgetValues). The first positive-spend
  problem gets `first` (52, the frozen code's width); afterwards beta x median(spend of SOLVED problems with
  POSITIVE spend), read from the ledger. New teaching draws one FRESH budget (spend under it starts at 0; no
  carry-over of an unspent remainder), at most k_max per problem lifetime.
- THE LEDGER and THE UNIT JOURNAL are event rows on GoalStore's IMMORTAL _T_GOAL class ("problem" and "unit";
  G6's sleep kinds pass through untouched). Every problem row carries a per-problem `seq`; a gap refuses the
  fold (C13: a dropped row is never silently re-derived). A "unit" row is written at admission, BEFORE the
  learner receives the unit (write-ahead), and carries the weights themselves.
- ISOLATION (2.12a): the ledger takes an EXPLICIT lake path and refuses the live home.

A source returns units, or (units, evaluations) when it searches (2.6).
The learner is an adapter with diagnose() / admit(units, labels, ticket) / attempt(epochs); the taught learner's adapter lands
with the grown-segment port after R2's P1.
"""

import copy
import errno
import hashlib
import itertools
import json
import os
import random
import re
import statistics
import zlib
from dataclasses import dataclass, field, replace
from pathlib import Path

from snn_data_lake.gates.unit_label_gate import LABEL_FIELDS, require_admissible
from snn_data_lake.growth.grown_cascade import check_wiring, wiring_um_per_step
from snn_data_lake.growth.grown_code import apply_unit_row
from snn_data_lake.growth.growth_stop import GrowthStop
from snn_data_lake.growth.learning_progress import GoalStore, fold_view
from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2, place_labeled
from snn_data_lake.substrate.home import LiveHomeRefused, assert_not_live_home

GRADIENT_CLAIM = {
    "trace_train": (
        "LOCAL",
        "one capacity candidate's input row, each synapse updated from its OWN PSP eligibility trace times ONE "
        "broadcast scalar L = sum_c B_c (y_c - p_c), with B a FIXED random vector drawn at birth from the seed "
        "and never learned (2.5, 2.9 C7). No error crosses a layer, no forward weight is transported or "
        "transposed, and the pre-registration claims no gradient (it states the update, never that it tracks "
        "one), so there is no cosine to owe; its alignment with the true gradient is neither measured nor "
        "claimed. Re-classify as a claimant, and owe the cosine > 0.5 bar, the day any text says it tracks one. "
        "Two optional arguments, both off by default (retention fresh-block plan, 2026-12-05): `masked` is a "
        "FIXED INPUT MASK on the same rule (those lines start at zero and take no update); `negatives` adds, "
        "after each epoch, a label-free push-down dW_i = -eta * e_i on every listed text the candidate "
        "crosses on. That pass is a LOCAL HEURISTIC and is NOT a gradient of any stated objective",
    ),
    "CanonicalGrowthAdapter.four_refits": (
        "NOT_A_RULE",
        "the solved check's four refits (growth fix 4): scratch copies of the posed actor taught by its own "
        "existing step (`PosedActor.effect`), then read on held-out taught texts. It carries the learn verb "
        "'fit' in its name only; it defines no update, and the copies are dropped",
    ),
}

#: diagnoses that license growth (2.4); every other kind attempts without growth or not at all
GROWTH_KINDS = ("CAPACITY", "STATE", "STATE+CAPACITY")
#: the paused state row's reason when a budget ran out with a concurrent discard (A+B 2026-12-06)
BUDGET_UNDER_CONCURRENCY = "budget spent under concurrency"
A_MAX = 3  # consecutive no-growth attempts per budget (2.6 D3), a disclosed session call
#: BAND-KEYED STOP (DESIGN band-keyed-stop-DESIGN-1206.md r0, A+B CONFIRMED 2026-12-06 19:26Z; G10 rung C
#: step 1): `GrowthLoop(stop_rule="band")` keys the stop on band_margin instead of the box certificate.
#: DATED P3 ROW: an opt-in switch, owner G3, reason "awaiting rung C's first band-stop run and Luan's yes
#: for any live loop", dated 2026-12-06, expires 2027-02-28 (re-dated 2026-12-23, A+B: after the growth
#: confirmation; adopt as default, or delete).
STOP_RULES = ("box", "band")
STOP_RULE_P3_EXPIRES = "2027-02-28"
#: the band kinds a SEPARABLE box read maps to under "band" (DESIGN section 1)
SEPARABLE_IN_BAND, CAPACITY_IN_BAND, BAND_UNREAD = (
    "SEPARABLE_IN_BAND",
    "CAPACITY_IN_BAND",
    "BAND_UNREAD",
)
ENCODER = "text_features n_in=52"


class LedgerError(RuntimeError):
    """A refused ledger operation: a missing or live path, a seq gap, a starved budget, an exhausted retry."""


class SittingClosed(Exception):
    """G3 (m): the scorer's `spent` or `done` reached a served attempt; the sitting ends with no G3 verdict."""


def _int_id(value, what):
    """An id is a non-negative int, never coerced (a 1.5, True or "7" journaled as 1/1/7 while the learner
    holds the original would split the journal's id from the unit's; G7's gate refuses the same types)."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise LedgerError(f"{what} must be a non-negative int, got {value!r}")
    return value


@dataclass(frozen=True)
class BudgetValues:
    first: float  # the first positive-spend problem's budget (G2: 52, the frozen code's width)
    beta: float | None  # None until G3's dated dev amendment; the first problem needs no beta
    k_max: int = 3  # fresh budgets per problem lifetime (O2)


#: GAP4 r21 section 12 step 5 / OD-1, under the OWNER's ruling of 2026-12-05 (Luan: "... counting new
#: teaching on the existing episode with no lifetime cap"; record specs/022-unified-brain-arc/evidence/
#: one-grower-d1-standing-renewal-1205.md section 3): the standing problems, exempt from k_max (O2) on
#: every home. Exactly one id, the percept problem (growth/grower.py PERCEPT_PROBLEM); read ONLY by
#: `Ledger.new_teaching` and, for GAP4 r21 1.2 (no row may write SOLVED), the two SOLVED writers
#: `record_attempt` and `set_state` (static red: tests/test_one_grower_t5_commit.py). Taught problems
#: keep k_max.
#: The dated P3 row of 2026-12-05 ("awaiting GAP4 step 10") is CLOSED, 2026-12-23 (A+B): grower.py's standing slot
#: calls the standing branch of new_teaching; not on the live home until GAP4 step 11.
STANDING_PROBLEMS = frozenset({"percept"})
# G3 amendment (n), 2026-12-15 (A+B): a ledger whose `budget_rule` row precedes every non-standing problem
# row and pose row runs every admitted generated problem at `first`; beta never enters. Loosens (h) 1 and sets
# aside (h) 9 within that scope only. Written only by instruments/engine_generation.py (static red).
BUDGET_RULE_KIND = "budget_rule"
FLAT_FIRST_RULE = "flat_first_gen_v1"
FLAT_FIRST_LABEL = "flat budget (n), not beta"
# G3 amendment (p), 2026-12-24: the same marker for a shared brain's problems (`gs.` ids), whose floor is lifted
# because they open only with exam.v1. Written only by instruments/shared_home.py.
FLAT_SHARED_RULE = "flat_shared_gs_v1"
SHARED_PREFIX = "gs."
# G3 amendment (q), 2026-12-29: the same marker for memory problems beside a solved one (FLAT_MEMORY_PROBLEMS),
# one draw each. Written only by instruments/shared_home.py; no live caller, goes with the memory units (2027-02-28).
FLAT_MEMORY_RULE = "flat_memory_v1"
SHARED_BATCH = 9  # a shared problem's draw is used up when no further batch fits
#: rule -> (the label its open rows carry, the one module that may write its marker)
FLAT_RULES = {
    FLAT_FIRST_RULE: (FLAT_FIRST_LABEL, "snn_data_lake.instruments.engine_generation"),
    FLAT_SHARED_RULE: ("flat budget (p), not beta", "snn_data_lake.instruments.shared_home"),
    FLAT_MEMORY_RULE: ("flat budget (q), not beta", "snn_data_lake.instruments.shared_home"),
}


@dataclass
class ProblemRecord:
    problem_id: str
    state: str = "OPEN"
    open: bool = True
    budget: float = 0.0
    budgets_drawn: int = 0
    spend_units: int = 0  # every unit this problem ever admitted
    spend_since_teach: int = 0  # units admitted under the CURRENT budget (a fresh budget resets it)
    spend_evals: int = 0
    evidence: dict = None  # the terminal row's diagnosis evidence (the separating witness), if the adapter gave any
    runs_this_budget: int = 0  # loop runs started under the CURRENT budget; a second one is a RETRY
    attempts: int = 0
    baseline_at_open: float = None
    n_codes: int = 0
    reason: str = None  # last state row's reason (certificate, BUDGET_UNDER_CONCURRENCY)
    history: list = field(default_factory=list, repr=False, compare=False)

    @property
    def outcome(self):
        """What a reader counts (A+B 2026-12-06): an UNSOLVED whose budget ran out under concurrency
        is its own outcome, never pooled into a plain UNSOLVED count."""
        if self.state == "UNSOLVED" and self.reason == BUDGET_UNDER_CONCURRENCY:
            return "UNSOLVED_UNDER_CONCURRENCY"
        return self.state


def retention_ok(before, after, f_bound):
    """C11's factual check: A's drop in items (before - after, learning OFF) is within F_bound (D7)."""
    return (before - after) <= f_bound


def _refuse_path(path):
    """2.12a: an EXPLICIT lake path, never None (GoalStore would resolve None to the home lake), and
    never inside the live home -- through THE shared guard (R1, lead ruling 16), which raises
    LiveHomeRefused; no row-local live-home check (P2)."""
    if path is None:
        raise LedgerError(
            "the ledger needs an explicit lake path (2.12a): None would resolve to the home lake"
        )
    # the guard resolves strictly (the path must exist). The LEXICAL leaf is resolved first, non-strictly, so
    # a symlink or junction is followed even when DANGLING (a link to the live lake file that does not exist
    # yet: exists() is False, and BinLog would create the live lake through it -- Codex panel BLOCKER). An
    # existing target is guarded itself; a fresh one has only its DIRECTORY guarded and the name kept.
    target = Path(os.path.realpath(path))
    if target.exists():
        return Path(assert_not_live_home(str(target)))
    return Path(assert_not_live_home(str(target.parent))) / target.name


class Ledger:
    """The problem ledger and the unit journal over GoalStore's _T_GOAL rows at an explicit lake path."""

    def __init__(self, path, values):
        self._path = _refuse_path(path)
        self.values = values
        self._store = GoalStore(str(self._path))

    # distinct-from: engine/brain.py -- _model_asset resolves a gitignored model file path; this
    #   builds a Ledger view over an owner-mode GoalStore (the Ledger's second constructor). Read.
    @classmethod
    def _over_owner_store(cls, store, values):
        """The owner's Ledger VIEW over an already-built owner-mode GoalStore (no path, no guard:
        it checks the owner flag, not the home; DESIGN-G9-LIVE-HOME.md section 3(c))."""
        if not getattr(store, "_owner", False):
            raise ValueError(
                "Ledger._over_owner_store takes an owner-mode GoalStore "
                "(GoalStore(path, owner=True))"
            )
        view = cls.__new__(cls)
        view._path = None
        view.values = values
        view._store = store
        return view

    # ---- rows ----------------------------------------------------------------------------------------
    def _append_raw(self, row):
        self._store.append_event(row)

    def events(self):
        """Rows of kinds this ledger does not fold (G6's sleep rows, any later owner's), in lake order."""
        return [r for r in self._store.events() if r.get("kind") not in ("problem", "unit")]

    def units(self):
        return [r for r in self._store.events() if r.get("kind") == "unit"]

    def rows(self):
        """Every row of this ledger's lake class in lake order (one-grower T2's restart fold reads the
        ORDER of births against legacy rows)."""
        return self._store.events()

    def _problem_rows(self, problem_id):
        return [
            r
            for r in self._store.events()
            if r.get("kind") == "problem" and r.get("problem_id") == problem_id
        ]

    def _write(self, problem_id, op, **fields):
        row = {
            "kind": "problem",
            "problem_id": problem_id,
            "seq": len(self._problem_rows(problem_id)),
            "op": op,
        }
        row.update(fields)
        self._append_raw(row)

    # ---- amendment (n): the flat-first marker -----------------------------------------------------------
    def flat_first(self):
        """True iff this ledger carries a flat-budget marker, amendment (n)'s, (p)'s or (q)'s."""
        return self.flat_rule() is not None

    def flat_rule(self):
        """The rule of this ledger's flat-budget marker (a key of FLAT_RULES), or None. The marker's scope is
        its position (N2): one marker, before every non-standing problem row and pose row; any other
        placement is a corrupt ledger, refused on read (FLAT_FIRST_LATE)."""
        from snn_data_lake.growth.grower import PERCEPT_PROBLEM, POSE_KIND

        marked, scoped = None, False
        for r in self._store.events():
            kind = r.get("kind")
            if kind == BUDGET_RULE_KIND:
                if marked or scoped or r.get("rule") not in FLAT_RULES:
                    raise LedgerError(
                        "FLAT_FIRST_LATE: the marker must be the one row before every non-standing "
                        "problem and pose row (amendment (n) N2); this ledger is corrupt"
                    )
                marked = r["rule"]
            elif kind == POSE_KIND or (
                kind == "problem" and r.get("problem_id") != PERCEPT_PROBLEM
            ):
                scoped = True
        return marked

    def mark_flat_first_gen(self):
        """Write amendment (n)'s marker. Only `instruments/engine_generation.py` may call this
        (FLAT_FIRST_WRITER); refused once any non-standing problem row or pose row exists, or a marker
        exists (FLAT_FIRST_ORDER: one-way, never written late)."""
        self._mark_flat(FLAT_FIRST_RULE)

    def mark_flat_shared(self):
        """Write amendment (p)'s marker, under the same two refusals. Only `instruments/shared_home.py`."""
        self._mark_flat(FLAT_SHARED_RULE)

    def mark_flat_memory(self):
        """Write amendment (q)'s marker, under the same two refusals. Only `instruments/shared_home.py`."""
        self._mark_flat(FLAT_MEMORY_RULE)

    def _mark_flat(self, rule):
        import sys

        caller = sys._getframe(2).f_globals.get("__name__")
        if caller != FLAT_RULES[rule][1]:
            raise LedgerError(f"FLAT_FIRST_WRITER: only {FLAT_RULES[rule][1]} marks it ({caller})")
        from snn_data_lake.growth.grower import PERCEPT_PROBLEM, POSE_KIND

        late = [
            r
            for r in self._store.events()
            if r.get("kind") == BUDGET_RULE_KIND
            or r.get("kind") == POSE_KIND
            or (r.get("kind") == "problem" and r.get("problem_id") != PERCEPT_PROBLEM)
        ]
        if late:
            raise LedgerError(
                f"FLAT_FIRST_ORDER: the marker precedes every non-standing problem and pose row "
                f"(found {late[0].get('kind')!r})"
            )
        self._append_raw({"kind": BUDGET_RULE_KIND, "rule": rule})

    def _refuse_flat_first_read(self):
        if self.flat_first():
            raise LedgerError(
                f"FLAT_FIRST_NOT_A_G3_READ: a {self.flat_rule()} ledger is never a G3 read "
                "(no baseline, no positive-solve read; amendments (n), (p) and (q))"
            )

    @staticmethod
    def _flat_first_scope(problem_id):
        """Amendment (n) 2: only generated ids of an (l) family open on a marked ledger."""
        from snn_data_lake.growth.grower import PERCEPT_PROBLEM
        from snn_data_lake.readout import problem_generator_pure as pg
        from snn_data_lake.readout.taught_problems import GENERATED_GROWTH_FAMILIES, growth_refusal

        if problem_id == PERCEPT_PROBLEM:  # the standing problem (the percept id, D1-R7)
            return
        family = None
        if pg.is_generated(problem_id):
            try:
                family = pg.parse(problem_id)[0]
            except pg.Refused:
                family = None
        if family not in GENERATED_GROWTH_FAMILIES:
            raise LedgerError(
                f"FLAT_FIRST_SCOPE: {problem_id!r} is not a generated id of {GENERATED_GROWTH_FAMILIES}"
            )
        why = growth_refusal(problem_id)
        if why is not None:
            raise LedgerError(f"FLAT_FIRST_SCOPE: {problem_id!r} is not (l)-admitted: {why}")

    # ---- the fold ------------------------------------------------------------------------------------
    def ledger(self, problem_id):
        rows = self._problem_rows(problem_id)
        if not rows:
            raise KeyError(f"unknown problem {problem_id!r}")
        rec = ProblemRecord(problem_id)
        for expect, row in enumerate(rows):
            if row.get("seq") != expect:
                raise LedgerError(
                    f"problem {problem_id!r}: ledger row seq {row.get('seq')} where {expect} was due"
                )
            op = row["op"]
            if op == "open":
                rec.budget, rec.baseline_at_open = float(row["budget"]), row["baseline"]
                rec.n_codes, rec.budgets_drawn = int(row["n_codes"]), 1
            elif op == "teach":
                rec.budgets_drawn += 1
                if "budget" in row:  # a standing problem's episode carries its own allowance
                    rec.budget = float(row["budget"])
                rec.spend_since_teach = (
                    0  # one FRESH budget per new teaching episode, no carry-over
                )
                rec.runs_this_budget = 0
            elif op == "run":
                rec.runs_this_budget += 1
            elif op == "spend":
                rec.spend_units += int(row["units"])
                rec.spend_since_teach += int(row["units"])
                rec.spend_evals += int(row["evals"])
            elif op == "attempt":
                rec.attempts += 1
                if row["solved"]:
                    rec.state, rec.open = "SOLVED", False
            elif op == "state":
                rec.state, rec.reason = row["state"], row.get("reason")
                rec.evidence = row.get("evidence", rec.evidence)
            rec.history.append(op)
        return rec

    def problem_ids(self):
        seen = []
        for r in self._store.events():
            if r.get("kind") == "problem" and r.get("op") == "open" and r["problem_id"] not in seen:
                seen.append(r["problem_id"])
        return seen

    def baseline(self):
        """median(spend of SOLVED problems with POSITIVE spend), or None before the first one (P1).
        A composite (g3-composite-budget-DESIGN-1215.md r1 sec 5.7) enters ONCE, as its members' summed
        spend, only when every member is SOLVED; its members never enter one by one."""
        self._refuse_flat_first_read()
        groups = self.composite_groups()
        members = {pid for g in groups for pid in g["members"]}
        spends = []
        for pid in self.problem_ids():
            rec = self.ledger(pid)
            if (
                pid not in members
                and self._compose_parts(pid) is None
                and rec.state == "SOLVED"
                and rec.spend_units > 0
            ):
                spends.append(rec.spend_units)
        for g in groups:
            recs = [self.ledger(pid) for pid in g["members"]]
            # G2 2.19.7 item 2: a compose problem's spend never enters 2.7's baseline
            total = sum(r.spend_units for r in recs if self._compose_parts(r.problem_id) is None)
            if all(r.state == "SOLVED" for r in recs) and total > 0:
                spends.append(total)
        return statistics.median(spends) if spends else None

    def _positive_solve_exists(self):
        """Composite budget r1 sec 5.2: a SOLVED problem with positive spend exists on this ledger,
        composite members included. On a ledger with no composite row this is `baseline() is not None`."""
        self._refuse_flat_first_read()
        return any(
            rec.state == "SOLVED" and rec.spend_units > 0
            for rec in (self.ledger(pid) for pid in self.problem_ids())
        )

    # ---- composite budget (g3-composite-budget-DESIGN-1215.md r1) --------------------------------------
    @staticmethod
    def _compose_parts(problem_id):
        """G2 2.19 (docs PR 92 bb85cc952): a registered `compose` problem's own `parts`, else None."""
        from snn_data_lake.readout.taught_problems import PROBLEMS

        problem = PROBLEMS.get(problem_id)
        if getattr(problem, "kind", None) != "compose":
            return None
        return tuple(problem.parts)

    def composite_groups(self):
        """The composite rows, each checked against the member open rows -> [row]. LedgerError
        COMPOSITE_TORN on a composite row missing a member's open row, or an open row naming a composite
        that has no row or does not list it (fail closed: every later open refuses)."""
        rows = self._store.events()
        groups = [r for r in rows if r.get("kind") == "composite"]
        by_id = {g["composite_id"]: g for g in groups}
        opened = {}
        for r in rows:
            if r.get("kind") == "problem" and r.get("op") == "open":
                opened.setdefault(r["problem_id"], r.get("composite"))
        for g in groups:
            missing = [p for p in g["members"] if opened.get(p, None) != g["composite_id"]]
            if missing:
                raise LedgerError(
                    f"COMPOSITE_TORN: composite {g['composite_id']!r} lacks {missing}"
                )
        for pid, cid in opened.items():
            if cid is not None and (cid not in by_id or pid not in by_id[cid]["members"]):
                raise LedgerError(f"COMPOSITE_TORN: {pid!r} names composite {cid!r} with no row")
        return groups

    def composite(self, composite_id):
        """The composite row whose id is `composite_id` (its Q), or None."""
        for g in self.composite_groups():
            if g["composite_id"] == composite_id:
                return dict(g)
        return None

    def open_composite(self, composite_id, members):
        """Open one composite's problems together at `first` (r1 sec 2 + 5): `members` = ordered
        ((problem_id, n_codes), ...), the parts first, Q = `composite_id` last. Writes the composite row
        FIRST, then one open row per member carrying `composite`. Refused, writing nothing, after any
        positive-spend solve on this ledger, or when a member is open, there are fewer than two parts,
        ids repeat, a member is not a registered taught problem, a composite row exists, or `first` <
        a member's n_codes. Never stands in for beta (amendment (h) point 9). Callers: an allow-list (static red)."""
        if self.flat_first():
            raise LedgerError(f"FLAT_FIRST: no composite on a {self.flat_rule()} ledger")
        members = [(str(p), int(n)) for p, n in members]
        ids = [p for p, _ in members]
        if len(ids) < 3 or ids[-1] != composite_id:
            raise LedgerError("a composite needs at least two parts and Q (its id) last")
        if len(set(ids)) != len(ids):
            raise LedgerError(f"composite members must be distinct: {ids}")
        from snn_data_lake.readout.taught_problems import PROBLEMS

        unknown = [p for p in ids if p not in PROBLEMS]
        if unknown:  # the percept (standing) problem and any unregistered id
            raise LedgerError(
                f"composite members must be registered taught problems (never standing): {unknown}"
            )
        # G2 2.19.7 item 3 (G3's guards): a compose id is only ever Q, over exactly its own parts
        as_part = [p for p in ids[:-1] if self._compose_parts(p) is not None]
        if as_part:
            raise LedgerError(f"COMPOSE_AS_PART: a compose problem is never a part: {as_part}")
        parts = self._compose_parts(composite_id)
        if parts is not None and tuple(ids[:-1]) != parts:
            raise LedgerError(
                f"COMPOSE_PARTS: {composite_id!r} composes {list(parts)}, not {ids[:-1]}"
            )
        if self.composite_groups():
            raise LedgerError("one composite per ledger until amendment (h) sets beta")
        if self._positive_solve_exists():
            raise LedgerError(
                "a composite opens only before any positive-spend solve on this ledger"
            )
        already = [p for p in ids if p in self.problem_ids()]
        if already:
            raise LedgerError(f"composite member already open: {already}")
        starved = [(p, n) for p, n in members if self.values.first < n]
        if starved:
            raise LedgerError(
                f"composite member n_codes above first {self.values.first}: {starved}"
            )
        self._append_raw({"kind": "composite", "composite_id": composite_id, "members": ids})
        for pid, n in members:
            self._write(
                pid,
                "open",
                budget=self.values.first,
                baseline=None,
                n_codes=n,
                composite=composite_id,
            )

    # ---- the API -------------------------------------------------------------------------------------
    def open_problem(self, problem_id, n_codes, exam=False):
        """`exam`: the problem is posed with an exam (amendment (p) 3 opens a shared problem on no other)."""
        if problem_id in self.problem_ids():
            return self.ledger(problem_id)
        rule = self.flat_rule()
        if rule == FLAT_SHARED_RULE and not exam:
            raise LedgerError(f"SHARED_NO_EXAM: {problem_id!r} opens only with an exam (p)")
        if rule is not None:  # amendments (n), (p), (q): no baseline is read or written
            budget = self.budget_for(problem_id, n_codes)
            self._write(
                problem_id,
                "open",
                budget=budget,
                baseline=None,
                n_codes=int(n_codes),
                budget_rule=FLAT_RULES[rule][0],
            )
            return self.ledger(problem_id)
        base = self.baseline()
        budget = self.budget_for(problem_id, n_codes)
        self._write(problem_id, "open", budget=budget, baseline=base, n_codes=int(n_codes))
        return self.ledger(problem_id)

    def budget_for(self, problem_id, n_codes, values=None):
        """The budget `problem_id` runs under: its open row's when open, else the one `open_problem`
        would write now under `values` (default the ledger's own)."""
        if problem_id in self.problem_ids():
            return self.ledger(problem_id).budget
        if self._compose_parts(problem_id) is not None:  # G2 2.19.7 item 3
            raise LedgerError(
                f"COMPOSE_SOLO: {problem_id!r} is a compose problem; it opens only as Q "
                "through open_composite"
            )
        values = self.values if values is None else values
        shared, rule = problem_id.startswith(SHARED_PREFIX), self.flat_rule()
        if (
            rule == FLAT_SHARED_RULE
        ):  # amendment (p): every shared problem at `first`, with no floor
            if not shared:
                raise LedgerError(
                    f"FLAT_FIRST_SCOPE: {problem_id!r} is not a {SHARED_PREFIX} problem"
                )
            return values.first
        if rule is not None:  # amendments (n) and (q): every problem of the rule's scope at `first`
            if rule != FLAT_MEMORY_RULE:
                self._flat_first_scope(problem_id)
            elif problem_id not in FLAT_MEMORY_PROBLEMS:
                raise LedgerError(
                    f"FLAT_FIRST_SCOPE: {problem_id!r} is not one of {FLAT_MEMORY_PROBLEMS} (q)"
                )
            budget = values.first
            if budget < n_codes:
                raise LedgerError(
                    f"problem {problem_id!r}: budget {budget} < {n_codes} distinct taught codes -- a "
                    "construction/budget mismatch, never run with a starved budget (D5)"
                )
            return budget
        if shared:
            raise LedgerError(f"SHARED_UNMARKED: {problem_id!r} opens only on a (p)-marked ledger")
        base = self.baseline()
        if base is None and not self._positive_solve_exists():
            budget = values.first
        elif base is None:
            # composite budget r1 sec 5.2: a member solved with positive spend, its composite not yet
            # whole, so no baseline: never `first`. The unset-beta refusal comes first, by its name
            from snn_data_lake.readout import taught_problems as tp

            if values.beta is None and tp.BETA is None:
                raise ValueError(tp.BETA_UNSET)
            raise LedgerError(
                f"problem {problem_id!r}: a composite member solved but the composite is not whole; "
                "no baseline to scale beta by"
            )
        elif values.beta is None:
            # G3 2.8: SEQUENCE alone needs the source-owned beta. Preserve G2's
            # named refusal BEFORE a new ledger row, never substitute first.
            from snn_data_lake.readout.taught_problems import budget as problem_budget

            budget = problem_budget(None, (base,))
        else:
            budget = values.beta * base
        if budget < n_codes:
            raise LedgerError(
                f"problem {problem_id!r}: budget {budget} < {n_codes} distinct taught codes -- a construction/budget "
                "mismatch reported to G2 and the lead, never run with a starved budget (D5)"
            )
        return budget

    def record_spend(self, problem_id, units, evals, **report):
        """`report`: fields the row carries and no rule reads (the admission assertion's draws used,
        candidates drawn and candidates refused; one-grower-t6-fold-1205.md section 25 point 5)."""
        self._write(problem_id, "spend", units=int(units), evals=int(evals), **report)

    def record_run(self, problem_id):
        self._write(problem_id, "run")

    def record_attempt(self, problem_id, solved, epochs=None, **report):
        if solved and problem_id in STANDING_PROBLEMS:  # GAP4 r21 1.2 / red 5d
            raise LedgerError(f"standing problem {problem_id!r}: no row may write SOLVED")
        # `report`: fields the row carries and no fold reads (the band stop's read, DESIGN section 1)
        self._write(problem_id, "attempt", solved=bool(solved), epochs=epochs, **report)

    def set_state(self, problem_id, state, evidence=None, reason=None, **report):
        if state == "SOLVED" and problem_id in STANDING_PROBLEMS:  # GAP4 r21 1.2 / red 5d: its
            # predicate is read each refit and gates growth; it is never persisted as a closing state
            raise LedgerError(f"standing problem {problem_id!r}: no row may write SOLVED")
        extra = {} if evidence is None else {"evidence": evidence}
        if reason is not None:  # the certificate's own reason (A+B 2026-12-06), report only
            extra["reason"] = reason
        extra.update(report)  # fields the row carries and no fold reads (concurrent_discards)
        self._write(problem_id, "state", state=state, **extra)

    def new_teaching(self, problem_id, *, budget=None, **report):
        """A new teaching episode of the same problem draws one fresh budget, at most k_max per lifetime.

        A STANDING problem (STANDING_PROBLEMS; D-1, owner ruling 2026-12-05) has no lifetime cap: each
        episode passes its own allowance as `budget` (refit_holdout(n) at the opening refit), which the
        row carries and the fold reads; its first episode writes the problem's "open" row. `report` adds
        fields the row carries and no rule reads (C at opening, the restart-mode counts)."""
        if problem_id in STANDING_PROBLEMS:
            if budget is None or not float(budget) > 0:
                raise LedgerError(
                    f"standing problem {problem_id!r}: an episode needs its allowance"
                )
            if problem_id not in self.problem_ids():
                self._write(
                    problem_id, "open", budget=float(budget), baseline=None, n_codes=0, **report
                )
                return
            self._write(problem_id, "teach", budget=float(budget), **report)
            return
        if budget is not None or report:
            raise LedgerError(f"problem {problem_id!r}: a taught problem's budget is fixed at open")
        if self._compose_parts(problem_id) is not None:  # G2 2.19.7 item 2: K does not apply
            raise LedgerError(f"COMPOSE_NO_ATTEMPT: {problem_id!r} draws no fresh budget")
        if self.flat_rule() == FLAT_MEMORY_RULE:
            raise LedgerError(
                f"FLAT_ONE_DRAW: {problem_id!r} has one draw (q); a cut run starts again in a new home"
            )
        rec = self.ledger(problem_id)
        if rec.budgets_drawn >= self.values.k_max:
            raise LedgerError(
                f"problem {problem_id!r}: {self.values.k_max} budgets drawn; growth exhausted, OPEN"
            )
        if (
            self.flat_rule() == FLAT_SHARED_RULE
            and not self.shared_draw_used_up(problem_id)
            and not (
                self._filling(problem_id) and rec.spend_since_teach + SHARED_BATCH > rec.budget
            )
        ):
            raise LedgerError(
                f"SHARED_DRAW_OPEN: {problem_id!r} is {rec.state} with {rec.spend_since_teach} of "
                f"{rec.budget} units spent and {self.failed_exams(problem_id)} failed exams since; "
                "the next draw waits until this one is used up unsolved (p)"
            )
        self._write(problem_id, "teach")
        if rec.state != "SOLVED":
            self.set_state(problem_id, "OPEN")

    def failed_exams(self, problem_id):
        """The attempts recorded without a solve in a row, back to the last batch: exam.v1's each hold a
        wrong answer; under exam.v2 a right one that did not decide counts too (amendment (p) 11)."""
        failed = 0
        for row in reversed(self._problem_rows(problem_id)):
            if row["op"] == "spend" and row["units"]:
                break
            if row["op"] == "attempt":
                check = row.get("check") or {}
                if row["solved"] or not (check.get("wrong") or check.get("rule") == "exam.v2"):
                    break
                failed += 1
        return failed

    def _filling(self, problem_id):
        """Amendment (p) 14: the first growth is begun and not yet FLOOR_UNITS."""
        spent = [r for r in self._problem_rows(problem_id) if r["op"] == "spend" and r["units"]]
        return bool(spent) and "floor" in spent[-1] and sum(r["units"] for r in spent) < FLOOR_UNITS

    def _level_rights(self, problem_id):
        """exam.v2: whether each attempt recorded since the last batch was right, oldest first."""
        rights = []
        for row in self._problem_rows(problem_id):
            if row["op"] == "spend" and row["units"]:
                rights = []
            elif row["op"] == "attempt":
                rights.append(not row["check"]["wrong"])
        return rights

    def run_ended(self, problem_id):
        """Amendment (p) 9: the last run wrote its end row (a run that was cut did not), and no further
        draw was opened since."""
        rows = self._problem_rows(problem_id)
        last = [r for r in rows if r["op"] in ("run", "teach", "state")][-1:]
        return bool(last) and last[0]["op"] == "state" and last[0]["state"] != "OPEN"

    def shared_draw_used_up(self, problem_id):
        """Amendment (p) 2: no further batch fits, and the last one failed its exams too. A run that
        ended early (trials refused or discarded, lessons used up) leaves its draw open."""
        rec = self.ledger(problem_id)
        return (
            rec.state == "UNSOLVED"
            and rec.spend_since_teach + SHARED_BATCH > rec.budget
            and self.failed_exams(problem_id) >= EXAM_TRIES
        )

    def known_unit(self, unit_id):
        """True for EVERY id ever born -- the birth rows are IMMORTAL (_T_GOAL 0x0B), pruned units included."""
        # ponytail: a full scan of the birth rows per call (fixture size); cache the id set if live births get large
        unit_id = _int_id(unit_id, "unit_id")
        return any(r["unit_id"] == unit_id for r in self.units())

    def record_units(self, units, labels, problem_id, batch_id, *, encoder=ENCODER, extra=None):
        """One batch of birth rows, each carrying its unit's G7 LABEL (the journal is the one birth record that
        `classify_restored` and `check_saved` read). A duplicate id (within the batch or already journaled), a
        label that is not this problem's/batch's or a unit sign that is not its label's refuses the WHOLE batch
        before any write (Codex cp5 #5). `encoder` names the input encoder the units were built on and is
        stamped on every birth row (GAP4 verdict J2); the default is the taught text encoder.

        P3 DISPOSITION CLOSED, 2026-12-23 (A+B; was decision row D-702): grower.py's percept admission passes a
        non-default `encoder`.

        `extra` ({unit_id: {field: value}}, optional; one-grower T3) adds fields to a unit's birth row
        (the percept admission's row digest, placement source and placement inputs). A field the row
        already writes is refused, so `extra` can never overwrite the birth record itself."""
        if not isinstance(encoder, str) or not encoder:  # birth rows are immortal
            raise LedgerError(
                f"problem {problem_id!r}: encoder must be a non-empty str, got {encoder!r}"
            )
        batch_id = _int_id(batch_id, "batch_id")
        ids = [_int_id(u.unit_id, "unit_id") for u in units]
        known = {r["unit_id"] for r in self.units()}
        dup = sorted({i for i in ids if ids.count(i) > 1} | (set(ids) & known))
        if dup:
            raise LedgerError(
                f"problem {problem_id!r}: unit ids {dup} are already born or repeated in the batch"
            )
        by_id = {lab["unit_id"]: lab for lab in labels}
        if sorted(by_id) != sorted(ids) or len(by_id) != len(labels):
            raise LedgerError(
                f"problem {problem_id!r}: the label records do not name exactly the batch's unit ids"
            )
        for u in units:
            lab = by_id[u.unit_id]
            if (
                lab["problem_id"] != problem_id
                or lab["batch_id"] != batch_id
                or lab["sign"] != u.sign
            ):
                raise LedgerError(
                    f"unit {u.unit_id}: its label (problem, batch, sign) is not this batch's / this unit's"
                )
        rows = [self._birth_row(u, by_id[u.unit_id], problem_id, batch_id, encoder) for u in units]
        for row in rows:
            add = (extra or {}).get(row["unit_id"], {})
            clash = sorted(set(add) & set(row))
            if clash:
                raise LedgerError(
                    f"unit {row['unit_id']}: extra fields {clash} would overwrite the birth row"
                )
            row.update(add)
        for row in rows:  # every row serialises BEFORE any is appended (the lake is immortal)
            json.dumps(row, allow_nan=False)
        for row in rows:
            self._append_raw(row)

    def unsettled(self, problem_id):
        """Births journaled for `problem_id` minus the admissions its spend rows charged: nonzero after a crash
        between the birth rows and the spend row (amendment (d)); no reconciler exists, so growth refuses."""
        born = sum(1 for r in self.units() if r["problem_id"] == problem_id)
        return born - self.ledger(problem_id).spend_units

    def next_batch_id(self):
        """One past the highest batch id in the immortal birth rows: monotone across loop instances,
        problems and restarts, so `labels_by(records, "batch_id")` never merges two columns."""
        return max((r["batch_id"] for r in self.units()), default=-1) + 1

    def problem_batches(self, problem_id):
        """How many batches `problem_id` has had born on this lake (distinct batch ids in its immortal birth
        rows): the problem's own batch ordinal for its next batch (G10 N39 B4)."""
        return len({r["batch_id"] for r in self.units() if r["problem_id"] == problem_id})

    def next_unit_id(self):
        """One past the highest unit id in the immortal birth rows (pruned units included): a new
        source, loop, problem or process on this lake continues past every unit ever born, so no id
        and no candidate stream key repeats in one lake (G9 R-KEY-UNIQUE)."""
        return max((r["unit_id"] for r in self.units()), default=-1) + 1

    def birth_records(self):
        """{unit_id: birth row} over every unit ever born (immortal, pruned included): classify_restored's journal."""
        return {r["unit_id"]: r for r in self.units()}

    def first_sign(self):
        """{unit_id: the sign written at birth}: check_saved's Dale reference."""
        return {r["unit_id"]: r["sign"] for r in self.units()}

    def _birth_row(self, unit, label, problem_id, batch_id, encoder=ENCODER):
        """The IMMORTAL birth row, appended BEFORE the learner receives the unit (write-ahead)."""
        body = {
            "unit_id": int(unit.unit_id),
            "w_in": [float(x) for x in unit.w_in],
            "threshold": float(unit.threshold),
            "window": int(unit.window),
            "sign": int(unit.sign),
            "out": [float(x) for x in unit.out],
        }
        if (
            unit.pre
        ):  # links live INSIDE the digest, written only when non-empty (grown cascade, 2026-12-05)
            from snn_data_lake.growth.grown_cascade import link_rows

            body["pre"], body["depth"] = link_rows(unit), int(unit.depth)
            body["chain"] = int(unit.chain)
        digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        # the label fields come from the label record (LABEL_FIELDS is G7's tuple, imported, never copied);
        # position is a tuple in the record and a list after the lake's JSON, so it is stored as the list
        born = {k: label[k] for k in LABEL_FIELDS}
        born["position"] = list(label["position"])
        return {
            "kind": "unit",
            **body,
            **born,
            "problem_id": problem_id,
            "batch_id": int(batch_id),
            "origin": "born",
            "encoder": encoder,
            "digest": digest,
        }

    def record_event(self, row):
        """The PUBLIC entry for another owner's row on this lake (G6's sleep_bout / sleep_verdict /
        sleep_mask_prepared / sleep_mask_commit): one writer per lake (P2), no private call and no
        second GoalStore. The ledger's own kinds ("problem", "unit") are refused here -- they have
        their own API -- and GoalStore.append_event refuses goal kinds and NaN."""
        if not isinstance(row, dict):
            raise ValueError(f"record_event takes another owner's row, got {row!r}")
        row = fold_view(dict(row))  # SNAPSHOT, judged as the fold will see it (a subclass can lie)
        if row.get("kind") in ("problem", "unit", BUDGET_RULE_KIND):  # the (n) marker: its own door
            raise ValueError(f"record_event takes another owner's row, got {row!r}")
        self._append_raw(row)

    def record_sleep_save(self, payload):
        """G6's API: one "sleep_save" row on this class (the fold passes it through untouched)."""
        payload = dict(payload)  # SNAPSHOT first: the check and the row use the same plain copy
        if "kind" in payload:
            raise ValueError(
                f"record_sleep_save takes a payload without 'kind', got {payload['kind']!r}"
            )
        self._append_raw(fold_view({"kind": "sleep_save", **payload}))


# distinct-from: growth/function_preserving_growth.py -- its `_eligibility_seed` points a Net2Net/GradMax unit at
#   the MEAN input energy of a window (a disclosed unproven heuristic, no target); this trains a candidate on the
#   multiclass RESIDUAL through a fixed random feedback vector. Disclosed for the panel as a P2 question: if G3's
#   primary family deletes the trace-trained source (P8 clause 5), neither survives as a residual-directed seed.
# distinct-from: faculties/homeostatic_drives.py, engine/brain.py, faculties/wholistic_loop.py,
#   growth/growth_stop.py -- read 2026-10-04 (the duplicate guard's hits): a drive-preference softmax, a table
#   checksum, a metacognitive-signal source and a stop criterion; none trains a candidate unit. The softmax is
#   REUSED from infra/_mathutils.py, not rewritten.
def trace_train(
    w,
    threshold,
    window,
    tau,
    items,
    eta,
    epochs,
    seed,
    *,
    masked=(),
    negatives=(),
    target=None,
    target_form=None,
    clamp=None,
):
    """THE TRACE-TRAINED CANDIDATE SOURCE (2.5; moved here from candidate_lifecycle by cp1 #19: it is the
    PROBLEM consumer's source, so it lives with that consumer, and the live lifecycle no longer
    references grown_code): one capacity candidate's input row trained on the multiclass
    residual with an eligibility trace and a FIXED RANDOM feedback vector -- never a transposed forward weight
    (the e-prop invariant; 2.9 C7).

    `items` = [(ranks, y_onehot, p)] with p = softmax(v / T) of the learner's CURRENT label drives at the
    registered T = 1 drive unit (D4), fixed while the candidate trains (it has no output synapses before
    admission). Per item, e_i = PSP(t_ref - rank_i) at the candidate's membrane, t_ref = its first-spike step
    (the window end when it does not spike), and L = sum_c B_c (y_c - p_c) with B drawn once at the candidate's
    birth from `seed`. The update is the pre-registered dW_i = -eta * L * e_i; B is drawn from a symmetric law
    (B and -B equally likely), so the sign convention does not change the rule's distribution. Returns the
    trained row as a tuple.

    Off by default, the retention fresh-block plan's two source cells (reviewers A and B, 2026-12-05):
    `masked` = input lines held at ZERO from the first step, never updated (a fixed input mask on the same
    rule; cell (a)). `negatives` = rank codes of held TEXTS (never a label): after each epoch, in the given
    order, on every one the candidate crosses inside its window, dW_i = -eta * e_i at its crossing step,
    with the rule's own eta (cell (b); a local heuristic, not a gradient of any stated objective).

    `target` (unit-source row r1, 2026-12-07, A+B 09:07Z): None = the random-feedback form above
    (spent replays and the row's SHAM arm, byte-identical). A tuple tau, one entry per item, = the
    WITNESS form: per item dW_i = +eta * tau * e_i (potentiate the lines before a target item's
    spike, depress them on the other support items; tau 0 = no update); no feedback vector is
    drawn, so `seed` is not consulted and the seeded w0 (`selective_w0`) is the only randomness.

    `target_form` (A+B 2026-12-07 13:28Z, dev-informed, disclosed): None = the forms above, ungated
    (replays). "gated_v1" = the same updates, each applied only when it is needed: a potentiating
    step (tau > 0, or -L > 0 on the random-feedback form) only while the unit is SILENT on that item,
    a depressing step only when it FIRES on it. `clamp` (gated_v1 runs: 4.0 primary, the canonical
    value applied to input weights, chosen): |w_i| <= clamp after every epoch."""
    import math
    import random

    from snn_data_lake.growth.grown_code import GrownUnit, latency

    if target is None:
        rng = random.Random(seed)
        n_labels = len(items[0][1])
        feedback = [
            rng.gauss(0.0, 1.0) for _ in range(n_labels)
        ]  # B: fixed at birth, never learned
    elif len(target) != len(items):
        raise ValueError("trace_train: target needs one tau per item")
    w = [0.0 if i in masked else x for i, x in enumerate(w)]
    free = [i for i in range(len(w)) if i not in masked]
    for _ in range(int(epochs)):
        for x, (ranks, y, p) in enumerate(items):
            unit = GrownUnit(0, tuple(w), threshold, window, 1, ())
            t = latency(unit, ranks, tau)
            t_ref = window if t is None else t
            e = [math.exp(-(t_ref - r) / tau) if t_ref > r else 0.0 for r in ranks]
            if target is None:
                L = sum(b * (yc - pc) for b, yc, pc in zip(feedback, y, p))
            else:
                L = -float(target[x])  # witness form: dW = +eta * tau * e
            if target_form == GATED_V1 and not (
                (L < 0 and t is None) or (L > 0 and t is not None)  # GATE: silent / fires
            ):
                continue
            for i in free:
                w[i] += -eta * L * e[i]
        for ranks in negatives:
            t = latency(GrownUnit(0, tuple(w), threshold, window, 1, ()), ranks, tau)
            if t is not None:
                for i in free:
                    if t > ranks[i]:
                        w[i] -= eta * math.exp(-(t - ranks[i]) / tau)
        if clamp is not None:
            w = [min(max(v, -clamp), clamp) for v in w]
    return tuple(w)


#: trace_train's gated target form (A+B 13:28Z): recorded on the birth row ("source_form")
GATED_V1 = "gated_v1"
#: the gated run's fixed values (A 13:28Z cond. 2: fixed from the dev probe, never re-tuned)
GATED_EPOCHS, GATED_ETA, GATED_CLAMP, GATED_CLAMP_SENSITIVITY = 200, 0.05, 4.0, 2.0
#: A+B 2026-12-07 14:03Z (Dale ruling, outcome-informed, pre-data): the unit-source row's grown units
#: are EXCITATORY in both arms -- a labelled fixture choice, not the live sign rule (owed design row,
#: G3/H01: does a2 lifting need excitatory units, and how the E/I draw meets growth)
SOURCE_SIGN = 1


# ---- unit-source row (DESIGN g3-unit-source-row-DESIGN-1207.md r1; A+B 09:07Z, GO 12:10Z) --------
#: W0 law of a selective candidate (5.3): Gaussian around 0.1, sd 0.05, from its stream key
SELECTIVE_W0 = (0.1, 0.05)
#: jitter (13.3): enumerated 3^|S| cases up to this support size, else sampled and never "robust"
JITTER_ENUMERATED_MAX = 6
JITTER_SAMPLES = 729


def source_licensed(kind):
    """5.1 / R-NO-DRAW-UNLESS-CAPACITY: a draw is licensed only by a CAPACITY kind of the certificate
    on the population as it stands; SEPARABLE (selection's job) and UNRESOLVED never license."""
    return isinstance(kind, str) and kind.startswith("CAPACITY")


def witness_target(support, n_items, assigned):
    """5.2: a one-item detector's tau: +1 on its assigned support item, -1 on the rest of S, 0 off S."""
    if assigned not in support:
        raise ValueError("witness_target: the assigned item must be in the support")
    return tuple(1 if x == assigned else -1 if x in support else 0 for x in range(n_items))


def witness_item(support, key, ordinal):
    """5.2: ordinal j targets the j-th item of S in a crc32-seeded order of its stream key with the
    ordinal stripped (so one problem's candidates walk one permutation of S, cycling past |S|)."""
    base = key.rsplit(":", 1)[0]
    order = sorted(support, key=lambda i: (zlib.crc32(f"{base}:{i}".encode()), i))
    return order[ordinal % len(order)]


def selective_w0(key, n):
    """5.3: the candidate's seeded starting row (Gaussian 0.1 / 0.05 from Random of its key)."""
    rng = random.Random(f"w0:{key}")
    mu, sd = SELECTIVE_W0
    return [rng.gauss(mu, sd) for _ in range(n)]


def judged_lift(recert):
    """13.1: a staged re-certificate lifts only when it is SEPARABLE_IN_CONE at margin >= T AND the
    4-ulp merged read is not a CAPACITY kind. UNRESOLVED never lifts (counted apart). 'y fails' is
    reported beside and never replaces the judged lift."""
    kind, at_res = recert.get("kind"), recert.get("at_resolution")
    if isinstance(at_res, str) and at_res.startswith("CAPACITY"):
        lift, column = False, "capacity_at_resolution"
    elif source_licensed(kind):
        lift, column = False, "capacity"
    elif kind == "SEPARABLE_IN_CONE" and recert.get("margin") is not None:
        lift = recert["margin"] >= recert["T"]
        column = "lift" if lift else "below_T"
    else:
        lift, column = False, "unresolved"
    return {"lift": lift, "column": column, "y_fails": bool(recert.get("y_fails", False))}


def jitter_cases(n_support, key):
    """13.3: one-step timing shifts of the support items. |S| <= 6: all 3^|S| cases ("enumerated").
    Above: the 2|S| single shifts, all -1, all +1, then JITTER_SAMPLES keyed random cases, deduped
    in that order ("sampled (n)", never "robust")."""
    import itertools

    if n_support <= JITTER_ENUMERATED_MAX:
        return list(itertools.product((-1, 0, 1), repeat=n_support)), "enumerated"
    cases = []
    for i in range(n_support):
        for d in (-1, 1):
            cases.append(tuple(d if j == i else 0 for j in range(n_support)))
    cases += [(-1,) * n_support, (1,) * n_support]
    rng = random.Random(f"jitter:{key}")
    cases += [
        tuple(rng.choice((-1, 0, 1)) for _ in range(n_support)) for _ in range(JITTER_SAMPLES)
    ]
    out = list(dict.fromkeys(cases))
    return out, f"sampled ({len(out)})"


def jitter_reading(results, label):
    """13.3: `results` maps a shift case to lift True/False. No lift unshifted -> "no lift"; every case
    lifts -> "robust" (enumerated) or "jitter, sampled (n)"; else "latency-only, not robust"."""
    zero = next(c for c in results if not any(c))
    if not results[zero]:
        return "no lift"
    if all(results.values()):
        return "robust" if label == "enumerated" else f"jitter, {label}"
    return "latency-only, not robust"


def source_caps(n_support):
    """5.4 / R-CAPS: at most |S| admissions and 4|S| draws per problem."""
    return n_support, 4 * n_support


def selective_loop_step(state, recert, *, n_support):
    """5.4 + 13.1 + r1 'no licence, no offer': one checkpoint of the selective loop. A licensed
    (CAPACITY) checkpoint under the caps draws one candidate (state "draws", "offers_licensed");
    the door, not this step, admits. A judged lift stops the problem once; any later unlicensed
    checkpoint reads "no draw licensed" and is never a starvation offer."""
    admits_cap, draws_cap = source_caps(n_support)
    if not source_licensed(recert.get("kind")):
        lift = judged_lift(recert)["lift"]
        if lift and not state.get("stopped"):
            state["stopped"] = "judged lift"
            return {"action": "stop: judged lift"}
        return {"action": "no draw licensed"}
    if state["admitted"] >= admits_cap or state["draws"] >= draws_cap:
        state["stopped"] = DRY_KIND_SOURCE
        return {"action": f"stop: {DRY_KIND_SOURCE}"}
    state["draws"] += 1
    state["offers_licensed"] += 1
    return {"action": "draw"}


#: 5.4: a problem whose caps are spent ends here, never with more units
DRY_KIND_SOURCE = "source exhausted"


@dataclass(frozen=True)
class SelectiveDraw:
    """One selective candidate (the SOURCE's output only; admission is the door's, 5.4 /
    R-DOOR-JUDGES)."""

    problem_id: str
    ordinal: int
    key: str
    arm: str
    item: int | None
    target: tuple | None
    w0: tuple
    row: tuple
    fires_on_support: tuple = ()
    judged: dict | None = None


def source_arm_spec(arm, *, n_support, negatives, seed):
    """13.7 / R-SHAM-SAME: TARGETED (witness form) and SHAM (random-feedback form) share caps,
    negatives, draw count and seed; only the target differs."""
    if arm not in ("TARGETED", "SHAM"):
        raise ValueError(f"source_arm_spec: unknown arm {arm!r}")
    caps = source_caps(n_support)
    return {
        "arm": arm,
        "caps": caps,
        "negatives": tuple(negatives),
        "draws": caps[1],
        "seed": seed,
        "target": "witness" if arm == "TARGETED" else "random_feedback",
        # A+B 13:28Z: one gated form, epochs, eta and clamp for both arms; only the target differs
        "target_form": GATED_V1,
        "epochs": GATED_EPOCHS,
        "eta": GATED_ETA,
        "clamp": GATED_CLAMP,
        "sign": SOURCE_SIGN,  # one sign for both arms (A 14:03Z)
    }


# ---- filtered births (DESIGN g3-filtered-births-DESIGN-1208.md r1, A+B 19:13Z), dormant ----------------
# Only the counted-run driver's FILTERED / POOL arms call these (not in its ARMS). birth_key, survive_pick and
# best_rejected are restored from b7b9f19dc (reverted in 123d58e74) by citation; survival_licence stays out.
SURVIVE_K = (
    4  # k births per draw: CHOSEN (the most draws any cold SHAM run used, 50191: 4), not derived
)
PAIR_FLOOR = (
    0.35  # clause 1 floor: CHOSEN at the smallest cold SHAM learner (50193: 0.3508), not derived
)


def birth_key(key, j):
    """Birth j's own draw stream: the checkpoint's candidate key plus ':b<j>' (design r3 sec 3)."""
    return f"{key}:b{int(j)}"


def survive_pick(staged, arm, key):
    """staged = [(j, refusal_or_None, margin)]. POOL-RANDOM keeps a licensed birth drawn on its own stream.
    None: grow nothing. (b7b9f19dc's SURVIVE branch, the night-licence survivor, is not restored: unused.)"""
    ok = sorted((j, m) for j, code, m in staged if code is None)
    if not ok:
        return None
    if arm == "POOL-RANDOM":
        return random.Random(f"pool-random:{key}").choice(ok)[0]
    raise ValueError(f"survive_pick: unknown arm {arm!r}")


def best_rejected(staged):
    """The best rejected birth for the empty-checkpoint log (r3: no re-draw), or None."""
    bad = [(j, code, m) for j, code, m in staged if code is not None]
    if not bad:
        return None
    j, code, m = min(bad, key=lambda t: (-(t[2] if t[2] is not None else float("-inf")), t[0]))
    return {"j": j, "margin": m, "refusal": code}


def conflicting_pairs(texts, labels):
    """P's conflicting pairs (i < j): the same probe text (last turn), different labels."""
    n = len(texts)
    return [
        (i, j)
        for i in range(n)
        for j in range(i + 1, n)
        if texts[i][-1] == texts[j][-1] and labels[i] != labels[j]
    ]


def stuck_pair(pairs, leads):
    """The conflicting pair holding the lowest-lead item that has a partner (ties: lowest item, then the
    lowest pair); None when no item has one (filtered births r1, A 4 + B 19:12Z)."""
    for x in sorted(range(len(leads)), key=lambda x: (leads[x], x)):
        mine = [p for p in pairs if x in p]
        if mine:
            return mine[0]
    return None


def pair_clauses(pairs, base, staged, stuck, floor=PAIR_FLOOR):
    """Clause 1: the stuck pair reaches `floor` with the candidate (trivial when no stuck pair or no pair is
    below `floor` without it). Clause 2: no other pair falls below its no-candidate |dphi|, exact compare.
    `base` / `staged` map pair -> |dphi|. Returns (clause1, clause2, trivial)."""
    trivial = stuck is None or all(base[p] >= floor for p in pairs)
    c1 = trivial or staged[stuck] >= floor
    c2 = all(staged[p] >= base[p] for p in pairs if p != stuck)
    return c1, c2, trivial


def _cold_port(actor):
    """The staged unit has no return rows before admission; the key build reads the cold (neutered) context,
    which is {unit_id: []} for every unit, as the held port gives."""

    class _Cold:
        clock = actor.port.clock if actor.port is not None else 0.0

        @staticmethod
        def context(units, start, *, neutered=False, delivered=()):
            assert neutered and not delivered
            return {u.unit_id: [] for u in units}

    return _Cold()


def staged_pair_dphi(actor, episodes, pairs, unit=None, col=None):
    """Feature-level |dphi| per pair on the reader's own features (PSP(t_post - rank)), with `unit` and its
    feed column `col` staged on (None: the population as it stands). The actor is restored exactly
    (snapshot / rollback), so the live digest is unchanged (r1 R5)."""
    import math

    learner = actor.reader.learner
    snap = actor.snapshot()
    pop, port = actor.population, actor.port
    units0, feed0 = pop.units, pop.feed
    try:
        actor.port = _cold_port(actor)
        if unit is not None:
            pop.units = tuple(pop.units) + (unit,)
            pop.feed = [row + [c] for row, c in zip(pop.feed, col, strict=True)]
        keys = actor.posed_keys(episodes, held_check=False)["keys"]
    finally:
        actor.port = port
        pop.units, pop.feed = units0, feed0
        actor.rollback(snap)
    phi = [[learner._psp(learner.t_post - t) for t in k] for k in keys]
    return {(i, j): math.dist(phi[i], phi[j]) for i, j in pairs}


# ---- unit-source part 2: THE src column producer (DESIGN g3-unit-output-path r1 sec 4 + 11) ------
COLUMN_RULE, COLUMN_L, COLUMN_F0 = "witness_lines_v1", 8, 0.5
COLUMN_LABEL = "column by witness sensitivity (heuristic); L=8, f0=0.5 chosen, not derived"
#: 11.7's PROJECTIONS_TEST_ONLY (bind_engine's non-zero projections test-only) RETIRED 2026-12-15 by
#: the F5 lift (f5-feed-column-lift-DESIGN-1215.md route c, A+B): a non-zero table is drawn by
#: join_law_ordinal.v1 and recomputed at bind, and the live home refuses it at bind and at boot
FEED_COLUMNS_LIVE_REFUSED = True


def column_from_sensitivity(d, *, n, L=COLUMN_L, f0=COLUMN_F0, dale=None):
    """4.1: column = f0 * sign(d_l) on the L keyed pool lines of largest |d_l| (ties: lower line),
    0 elsewhere. `d` maps pool line -> sensitivity; a label key is the BYPASS arm and refused.
    `dale` (the unit's sign; PROPOSED 2026-12-07, pending A+B): only lines whose d_l sign is the
    unit's Dale sign are eligible, so the column obeys Dale (bind refuses a wrong-sign synapse)."""
    if any(type(k) is not int for k in d):
        raise ValueError("BYPASS refused: a feed column names pool lines, never label neurons")
    ok = [k for k in d if d[k] != 0.0 and (dale is None or (d[k] > 0) == (dale > 0))]
    ranked = sorted(ok, key=lambda k: (-abs(d[k]), k))[:L]
    col = [0.0] * n
    for k in ranked:
        col[k] = f0 if d[k] > 0 else -f0
    return col


def sham_column(key, keyed, *, n, L=COLUMN_L, f0=COLUMN_F0, dale=None):
    """4.3: SHAM's column: L lines drawn from the keyed lines by crc32("sham-lines:" + stream key),
    random signs from the same stream, the same f0 (same law and count as the witness column)."""
    rng = random.Random(zlib.crc32(("sham-lines:" + key).encode()))
    lines = rng.sample(sorted(keyed), min(L, len(keyed)))
    col = [0.0] * n
    for k in lines:
        sgn = rng.choice((-1.0, 1.0))  # drawn either way: the stream is unchanged by `dale`
        col[k] = f0 * (sgn if dale is None else float(dale))
    return col


def y_source(kind):
    """11.3: the column's y comes from the verdict that licensed the draw: band multipliers for
    CAPACITY_IN_BAND / CAPACITY_AT_RESOLUTION, cone multipliers only for CAPACITY_IN_CONE."""
    if kind in ("CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION"):
        return "band"
    if kind == "CAPACITY_IN_CONE":
        return "cone"
    raise ValueError(f"y_source: {kind!r} licenses no draw")


def witness_lagrangian(y, c, rows, deltas):
    """Layer 2 (A+B 12:47Z): the certificate's Lagrangian over its margin rows at FIXED multipliers
    y and FIXED cone coefficients c: L = sum_r y_r (delta_r + rows_r . c). Float, report-only."""
    import numpy as np

    y = np.asarray([float(v) for v in y], float)
    c = np.asarray([float(v) for v in c], float)
    return float(y @ (np.asarray(deltas, float) + np.asarray(rows, float) @ c))


def witness_sensitivity(y, c, base, probe):
    """d_l = L(y, c; probe keys) - L(y, c; base keys), each a (rows, deltas) pair from the
    certificate's own cone build (`capacity_certificate.cone_system`): a column-generation reduced
    cost that sees both the G-column change and the delta change. Labelled heuristic, chosen, not
    derived; SHAM tests it; the judged lift (robust re-certificate) still decides."""
    return witness_lagrangian(y, c, *probe) - witness_lagrangian(y, c, *base)


def licence_multipliers(kind, read, n_rows):
    """(y over the margin rows, c) from the licensing read for `kind` (11.3): band multipliers and the
    band primal for IN_BAND / AT_RESOLUTION, cone multipliers and the step-1 primal for IN_CONE.
    Refused by name when the read does not hold them (fail closed)."""
    src = y_source(kind)
    if src == "band" and "farkas_band" in read and "band_c" in read:
        return list(read["farkas_band"][:n_rows]), list(read["band_c"])
    if src == "cone" and "farkas" in read and "cone_c" in read:
        return list(read["farkas"][:n_rows]), list(read["cone_c"])
    raise ValueError(f"COLUMN_Y_UNAVAILABLE: the licensing read holds no {src} multipliers")


def bind_checked(units, w_feed):
    """B 2026-12-07 14:03Z: a unit enters a planted, probe or k* read only through the bind's own
    validation (sign, finite, Dale on out and on every feed synapse), so a unit the bind would refuse
    can never be read (the de611554 k* rested on a +0.5 synapse on a sign -1 unit)."""
    from snn_data_lake.growth.grown_code import _check_unit
    from snn_data_lake.growth.grown_feed import check_feed

    for u in units:
        _check_unit(u, u.out)
    check_feed(w_feed, units)


def witness_column(
    actor, unit, kind, episodes, labels, *, L=COLUMN_L, f0=COLUMN_F0, dale=None, signed_probe=False
):
    """THE src column producer (part 2 sec 4 + 11, layer 2): on the owner actor with `unit` driving
    (zero column), for each pool line the owner reader keys on (its first n_in lines), add the probe
    column f0 * e_l, rebuild the posed keys and the cone system, and take d_l =
    witness_sensitivity at the licensing read's (y, c); column = column_from_sensitivity(d).
    `episodes` are posed_keys episodes, `labels` each episode's answer. The actor is restored
    exactly (snapshot / rollback). Every probe passes `bind_checked` first. `signed_probe`
    (REPORT-ONLY, A 15:27Z: keeps the inhibitory Dale finding runnable on head): the probe is
    unit.sign * f0, and d_l is reported per +f0 (negated for a -f0 probe, first order). Returns
    (column, d, seconds)."""
    import time

    from snn_data_lake.growth import capacity_certificate as cc

    t0 = time.monotonic()
    learner = actor.reader.learner
    ys = [learner.responses.index(y) for y in labels]
    signs = cc.cone_signs(
        actor.reader.arm, ys, len(learner.neurons), reader_teach=actor.factory.get("reader_teach")
    )

    def system():
        # no held read on the staged unit (no return rows): key check off, here only
        keys = actor.posed_keys(episodes, held_check=False)["keys"]
        return cc.cone_system(learner, keys, ys, signs)

    snap = actor.snapshot()
    pop, port = actor.population, actor.port
    units0, feed0 = pop.units, pop.feed  # a shared actor's snapshot holds no units/feed: kept here
    try:
        actor.port = _cold_port(actor)
        pop.units = tuple(pop.units) + (unit,)
        pop.feed = [row + [0.0] for row in pop.feed]
        rows0, deltas0, inputs = system()
        read = cc.exact_cone_read(**inputs, warm=True)
        y, c = licence_multipliers(kind, read, len(rows0))
        d = {}
        probe = unit.sign * f0 if signed_probe else f0
        for line in range(learner.n_in):
            pop.feed[line][-1] = probe
            bind_checked(pop.units, pop.feed)  # a +f0 probe on a sign -1 unit: Dale refuses it
            rows1, deltas1, _ = system()
            pop.feed[line][-1] = 0.0
            dl = witness_sensitivity(y, c, (rows0, deltas0), (rows1, deltas1))
            d[line] = dl if probe > 0 else -dl
    finally:
        actor.port = port
        pop.units, pop.feed = units0, feed0
        actor.rollback(snap)
    col = column_from_sensitivity(d, n=len(pop.feed), L=L, f0=f0, dale=dale)
    return col, d, time.monotonic() - t0


def label_probabilities(drives):
    """p = softmax(drives / T) at the registered T = 1 drive unit (D4), via the shared helper."""
    from snn_data_lake.infra._mathutils import softmax

    return softmax(list(drives))


#: the posed door's licence labels: which code its certificate read (see CanonicalGrowthAdapter.diagnose)
FROZEN_ONLY_LICENCE = "frozen-only licence"
GROWN_LICENCE = "frozen + grown segment licence"
#: gate 10 (2026-12-06): a bound adapter certifies the code the posed read uses (the actor's reader
#: learner's own encode of its pool features, every driving unit inside the key)
POSED_LICENCE = "posed-code licence (gate 10)"

#: G3's seed block (SEEDS.md): every seed the loop hands a randomness stream stays inside it
SEED_BLOCK = (9000, 10000)
#: DATED 2026-12-15 (G10 prereg N39 B2, section 28, docs PR 92 db0d693d1; reviewers A and B, A's route): the
#: G10 cap4d served-sitting RUN block. G10 run seeds (each a boot seed: learner, factory, home) are claimed
#: inside it by later dated board lines. Accepted only where a caller names it (G10 hands it to `pose_taught`
#: as `allowed_block`); every default stays G3's block, so G3's own callers refuse a G10 seed. The admission
#: seed stays in SEED_BLOCK: make_admission refuses this block by name.
G10_RUN_BLOCK = (880000, 881000)
G10_BOARD_CLAIM = {
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 170,
    "time": "2026-12-15T14:38:27Z",
    "sha256": "3ff8fad7aaf714694b3badb3cb068e296102e47782763bef7661df9a89c2d5d6",
}


#: DATED 2026-12-28 (g9-seed-block-PROPOSAL-1224.md, signed by reviewers A, B, C and D): G9's test seeds,
#: every 64th number. Batch b's positions are drawn from seed + b, so 64 batches reach no other G9 seed.
#: For test brains only: a live brain must be free to pass 64 batches. Accepted only where a caller names it.
G9_BLOCK, G9_SPACING = (672000, 736000), 64
G9_BOARD_CLAIM = {  # the block is reserved; each run claims its own listed seeds in it
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 227,
    "date": "2026-12-24",
    "sha256": "31ecd126ee9f039c11d555783a4240b8454c4411bbc98f9700230c5094036e1e",  # 2026-12-27, 259 lines
}


#: DATED 2026-12-28 (g3-growth-seed-block-PROPOSAL-1228.md): the growth tests' seeds once SEED_BLOCK is used
#: up, by G9's rule: every 64th number, test brains only, accepted only where a caller names it. The board
#: line reserves the block; no seed is claimed in it before reviewers A and B have signed.
GROWTH_BLOCK = (832000, 880000)
GROWTH_BOARD_CLAIM = {  # the block is reserved; each test claims its own listed seeds in it
    "file": "memory/archive/sndl-board-live/SEEDS.md",
    "line": 281,
    "date": "2026-12-28",
    "sha256": "d99b3c9d55786b8702b1635eee6ec2f394e0991f077393fe677256400f193390",
}
SPACED_BLOCKS = {G9_BLOCK: "G9_BLOCK", GROWTH_BLOCK: "GROWTH_BLOCK"}


class SeedBlockSpent(ValueError):
    """A brain on a spaced block asked for a batch past its seed's own 64 numbers. The run is void, not unsolved."""


def seed_block(allowed_block=SEED_BLOCK):
    """The [lo, hi) block a seed guard checks: G3's by default; G10's run block, G9's or the growth
    tests' by name. Anything else is refused (the join contrast's block 772000-772063 closed unspent, 2026-12-23)."""
    if allowed_block not in (SEED_BLOCK, G10_RUN_BLOCK, *SPACED_BLOCKS):
        raise ValueError(f"REFUSED: {allowed_block!r} is not a registered seed block")
    return allowed_block


def check_spacing(seed, allowed_block):
    """Refuse a seed of a spaced block that is off the spacing; the other blocks use each number."""
    if allowed_block in SPACED_BLOCKS and (seed - allowed_block[0]) % G9_SPACING:
        name = SPACED_BLOCKS[allowed_block]
        raise ValueError(f"REFUSED: seed {seed} is not on {name}'s spacing (every {G9_SPACING}th)")


def candidate_stream_key(seed, problem_id, ordinal):
    """One grown candidate's RNG stream, "g9:candidate:<seed>:<problem_id>:<ordinal>" (after G3's
    V7 keying, PR 23 7908a41f). A string key shares no integer with any registered seed, so paired
    base seeds s and s+1 never draw near-copies shifted by one unit, as the old `seed + counter`
    did. `ordinal` counts the problem's OWN candidates (0 = its first; it continues past the
    problem's immortal births), so the key never repeats in one lake (G9 R-KEY-UNIQUE) and never
    depends on what OTHER problems bore there: paired arms on lakes with different prior birth
    counts draw the same candidates. The lake-unique unit id is an identity only, never a seed."""
    return f"g9:candidate:{seed}:{problem_id}:{ordinal}"


#: with MemoryError the closed list of a full machine: a fault of the machine, not of the brain
MACHINE_ERRNO = (errno.ENOSPC, errno.EDQUOT, errno.ENOMEM)

#: G3 memory units (docs/handoff/g3-memory-units-1228/DESIGN-1228.md, signed by A and B 2026-12-28): source name ->
#: (the cell its units name, how the batch is chosen). "static" is today's stateless unit. "shuffled" scores
#: against shuffled labels and "random" reads none; both are reported arms, never a null (its section 5).
#: P3 DISPOSITION (2026-12-28): no live caller; expires 2027-02-28, then deleted unless a counted run keeps them.
MEMORY_SOURCES = {
    f"memory.{cell}{how and '.' + how}.v1": (cell, how)
    for cell, hows in {
        **dict.fromkeys(("alif", "autapse", "dendritic"), ("", "shuffled", "random")),
        **dict.fromkeys(("lif", "autapse.cut", "dendritic.cut", "static"), ("",)),
    }.items()
    for how in hows
}
#: the closed list a memory source is posed on: 16 fillers (the pool alone holds the cue), 64 and 256
MEMORY_GROWTH_PROBLEMS = ("i.S1C0.f16", "i.S1C0.f64", "i.S1C0.f256")
#: amendment (q)'s closed list: the memory problems and the plain ones beside them
FLAT_MEMORY_PROBLEMS = (*MEMORY_GROWTH_PROBLEMS, "ii.xor", "c1d")
MEMORY_TAUGHT = 64  # the source reads the problem's first 64 taught episodes
MEMORY_WORDS = 3  # and tries every set of one to three of their words
#: G3 growth fix (2026-12-23, plan r2 section 10): the pose settings, each off unless named.
#: P3 DISPOSITION (reviewer C, 2026-12-23): `growth_fix`, join_law_ordinal.v3 and `attempt_first` are
#: named in src only by the test instrument `instruments/growth_confirm.py`, no live caller, and
#: `fixed_schedule` (reviewer D, 2026-12-23) only by G9's instruments `g9_arms` and `g9_screen`; expires
#: 2027-03-31, then re-panelled for deletion unless the growth confirmation's verdict keeps them.
GROWTH_FIXES = {
    "source": (
        *("column.v1", "column.random.v1", "column.shuffled.v1"),
        # P3 DISPOSITION: as exam.v2 below
        *("column.v2", "column.shuffled.v2", "column.shuffled.v3"),
        # G9's arms A6 and A2 (instruments/g9_feed_controls.py), MATCHED_SOURCES below
        *("column.random.v2", "unit.random.v1"),
        *MEMORY_SOURCES,
    ),
    "restart": ("start_weights.v1",),
    "check": ("four_refits.v1", "exam.v1", "exam.v2"),
    "fit_epochs": range(1, 401),  # the exams only: the epochs of one attempt, each a new fit
    "quiet": ("quiet.v1",),  # amendment (p) 13: posed_problem.QUIET_RULE, `gs.` problems only
    "floor": ("floor99.v1",),  # amendment (p) 14: the first growth is FLOOR_UNITS, `gs.` only
    # WIRING-NOTE-r2 (A+B 2026-12-27) step 1: training/many_brains.py teaches the trials, `gs.` only
    # P3 DISPOSITION (2026-12-27): no live caller; expires 2027-02-28 unless a counted run uses it
    # v2 = STEP-2-r2 (A+B 2026-12-27): the live attempts too, compared with the engine once a level
    # v3 = STEP-3 (A+B): exams and commits too; ".checked" = the engine repeats everything, as a
    # counted run needs
    "core": ("many_brains.v1", "many_brains.v2", "many_brains.v3", "many_brains.v3.checked"),
}
CORE_V3 = ("many_brains.v3", "many_brains.v3.checked")
CORE_EXAM_TEXTS = 16  # an exam's texts the engine reads again where it does not read them all
FLOOR_UNITS = 99
FLOOR_SOURCES = ("column.v2", "column.shuffled.v2", "column.shuffled.v3")
#: random units matched to the batch "column.v1" would keep: by inputs per unit, or by firing.
#: P3 DISPOSITION (2026-12-28): named in src only by G9's test instrument `g9_feed_controls`, no live
#: caller; expires 2027-03-31, then re-panelled for deletion unless G9's campaign uses A2 or A6.
MATCHED_SOURCES = ("column.random.v2", "unit.random.v1")
#: the final ends of a problem whose first growth was taken out again, (p) 14 point 6
FLOOR_UNDONE = "first growth undone by the brain"
FLOOR_STOPPED = "first growth undone by a stop from outside"
#: exam.v2 (amendment (p) 11): `gs.` problems only; `level_passed` is its rule
#: P3 DISPOSITION (2026-12-26): no live caller; expires with exam.v1, 2027-03-31.
EXAMS = ("exam.v1", "exam.v2")
#: exam.v1 (g3-grow-on-failure-ROW-1223.md r3, A and B): failed attempts recorded just before each batch.
#: P3 DISPOSITION (2026-12-23): `exam.v1`, `fit_epochs` and GF_PROBLEMS have no live caller; expires
#: 2027-03-31, then re-panelled for deletion unless the row's own test keeps them.
#: P3 DISPOSITION (2026-12-24): nor have amendment (p)'s marker, GS_PROBLEMS and their lesson limit; the
#: same date, unless the shared-brain test or G10's exam keeps them.
EXAM_TRIES = 4
#: the pause reason when the bound lessons hold no further attempt (amendment (p) 7, reviewer B)
LESSON_LIMIT = "lesson limit reached"
#: exam.v1's other early end, named for (p) 4: eight trials without four failed exams on record
TRIALS_DISCARDED = "trials discarded, too few failed exams on record"
#: `attempt_first` while problems are held: its trial was discarded, so nothing was taught and nothing may grow
FIRST_DISCARDED = "the first attempt's trial was discarded"
#: ... and so often for a lost held item that the problem gets no further one (reviewers E and B)
FIRST_REFUSED = "the first attempt lost a held item three times"
FIRST_REFUSALS = 3


def level_passed(rights, fifth=False):
    """exam.v2 on the attempts made at one level of units, oldest first (True: every exam text right):
    True passed, False not, None: run another. Four always run; three must be right and the fourth, whose
    reader is kept, one of them. `fifth` (a new problem on a set that exists already, never in growth):
    when only the fourth was wrong, one more attempt decides. Any other attempt after the fourth raises."""
    if len(rights) < EXAM_TRIES:
        return None
    only_fourth = fifth and tuple(rights[:EXAM_TRIES]) == (True, True, True, False)
    if len(rights) > EXAM_TRIES:
        if not only_fourth or len(rights) > EXAM_TRIES + 1:
            raise ValueError(f"EXAM_LEVEL: {len(rights)} attempts at one level: {rights}")
        return rights[-1]
    if only_fourth:
        return None
    return rights[-1] and sum(rights) >= EXAM_TRIES - 1


COLUMN_V2_WORDS = 8  # column.v2 tries 2**words - 1 sets
COLUMN_TAU = 8.0  # the learner's PSP time constant, as `grown_source` hands trace_train


def check_growth_fix(fix, problem):
    """A pose's `growth_fix` block: some of GROWTH_FIXES' keys, each at a value named there."""
    from snn_data_lake.readout.posed_problem import _need

    _need(
        type(fix) is dict
        and fix
        and all(k in GROWTH_FIXES and fix[k] in GROWTH_FIXES[k] for k in fix),
        f"GROWTH_FIX_UNKNOWN: {fix!r} names a setting outside {GROWTH_FIXES}",
    )
    _need(
        ("fit_epochs" in fix) == (fix.get("check") in EXAMS)
        and type(fix.get("fit_epochs", 1)) is int,
        "GROWTH_FIX_EXAM: an exam names its fit_epochs, a whole number, and nothing else does",
    )
    _need(
        fix.get("check") != "exam.v2" or problem.id.startswith(SHARED_PREFIX),
        f"GROWTH_FIX_EXAM_V2: exam.v2 is for {SHARED_PREFIX} problems only",
    )
    _need(
        "quiet" not in fix or fix.get("check") in EXAMS and problem.id.startswith(SHARED_PREFIX),
        f"GROWTH_FIX_QUIET: an early end is for {SHARED_PREFIX} problems under an exam only",
    )
    _need(
        "floor" not in fix
        or (fix.get("check") == "exam.v2" and fix.get("source") in FLOOR_SOURCES),
        "GROWTH_FIX_FLOOR: a first growth of 99 units needs exam.v2 and column.v2 or its twins",
    )
    _need(
        "core" not in fix or fix.get("check") == "exam.v2" and "quiet" not in fix,
        "GROWTH_FIX_CORE: the training core teaches under exam.v2, without an early end",
    )
    _need(
        "check" not in fix or problem.kind == "combo",
        "GROWTH_FIX_CHECK: the refits hold out (R1, R2) cells, and the exam is a validation split "
        "that is never taught; only a combo problem has either",
    )
    _need(
        (fix.get("source") in MEMORY_SOURCES) == (problem.id in MEMORY_GROWTH_PROBLEMS),
        f"GROWTH_FIX_MEMORY: a memory source and only it grows on {MEMORY_GROWTH_PROBLEMS}",
    )


def column_unit(on, ranks, unit_id, sign, n_out):
    """The unit the column source makes for the input lines `on` of one text (its `ranks`): it fires when
    all their words are present. With three or more words in a text of six or more it can also fire
    although one is missing (amendment (p) 12, dated line 2026-12-29)."""
    from snn_data_lake.growth.grown_code import GrownUnit, _psp
    from snn_data_lake.readout.inseparable_problem import N_IN

    window = max(ranks[i] for i in on) + 1
    drive = [_psp(window - ranks[i], COLUMN_TAU) for i in on]
    return GrownUnit(
        unit_id,
        tuple(1.0 if i in on else 0.0 for i in range(N_IN)),
        sum(drive) - min(drive) / 2,
        window,
        sign,
        (0.0,) * n_out,
    )


def column_batch(texts, labels, seed, problem_id, ordinal, count, kind, n_out, first_id=0):
    """G3 growth fix 2: one batch of `count` units that share their word positions. A candidate batch
    draws a random non-empty set of positions; its units are the word combinations met there in the
    taught `texts` (random order, repeated to `count`), each firing when all its words are
    present (`column_unit` names the exception). Of 20 candidates the one whose units'
    firing has the largest summed Eq. 6 contribution
    to the centred taught labels is kept (the first on a tie); "column.random.v1" draws one and reads
    no label; "column.shuffled.v1" scores against the labels shuffled once per seed. "column.v2" and
    "column.shuffled.v2" (amendment (p) 12) draw no positions: their candidates are every non-empty set
    once, small sets first, for at most eight words; "column.shuffled.v3" (amendment (p) 14) is that
    twin with the labels shuffled afresh for every batch. MATCHED_SOURCES run "column.v1"'s search and
    then replace the batch it keeps, reading the labels through one number only: "column.random.v2" (G9
    A6) redraws the set of positions at the kept set's size, so every unit has as many inputs;
    "unit.random.v1" (G9 A2) swaps each unit for one drawn from every word combination that fires on as
    many taught texts, so an equal-pulse feed column drives the pool as strongly. The last unit is
    inhibitory. Returns (units, unit-by-text evaluations), the search's cost as `trace_train`'s."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.interaction_learning import text_features

    ranks = [ip.ranks(t) for t in texts]
    lines = [
        sorted((i for i, v in enumerate(text_features(t, ip.N_IN)) if v), key=r.__getitem__)
        for t, r in zip(texts, ranks, strict=True)
    ]
    m = len(lines[0])
    if any(len(x) != m for x in lines):
        raise ValueError(f"REFUSED: {problem_id}: the column source needs one word count per text")

    def unit(n, positions, k):
        on = [lines[n][j] for j in positions]
        return column_unit(on, ranks[n], first_id + k, 1 if k < count - 1 else -1, n_out)

    def fires(u):
        return sum(latency(u, r, COLUMN_TAU) is not None for r in ranks)

    every = kind in ("column.v2", "column.shuffled.v2", "column.shuffled.v3")
    if (every or kind == "unit.random.v1") and m > COLUMN_V2_WORDS:
        raise ValueError(f"COLUMN_V2_WORDS: {problem_id}: {m} words, at most {COLUMN_V2_WORDS}")
    y = list(labels)
    if kind in ("column.shuffled.v1", "column.shuffled.v2"):
        y = random.Random(f"shuf:{seed}").sample(y, len(y))
    if kind == "column.shuffled.v3":
        y = random.Random(f"shuf:{seed}:{problem_id}:{ordinal}").sample(y, len(y))
    names = sorted(set(y))
    residual = [[float(v == c) - y.count(c) / len(y) for c in names] for v in y]
    scored = {}

    def score(u):
        key = (u.w_in, u.threshold, u.window)
        if key not in scored:
            fired = [float(latency(u, r, COLUMN_TAU) is not None) for r in ranks]
            scored[key] = contribution(fired, residual)
        return scored[key]

    def draw(rng, positions):
        order = rng.sample(range(len(texts)), len(texts))
        met = {}  # one text per word combination, in drawn order
        for n in order:
            met.setdefault(tuple(lines[n][j] for j in positions), n)
        met = list(met.values())
        return [unit(met[k % len(met)], positions, k) for k in range(count)]

    key = candidate_stream_key(seed, problem_id, ordinal)
    rng = random.Random(f"col:{key}")
    best = None
    tries = 1 if kind == "column.random.v1" else 2**m - 1 if every else 20
    sets = (
        [c for k in range(1, m + 1) for c in itertools.combinations(range(m), k)] if every else []
    )
    for n_try in range(tries):
        positions = sets[n_try] if every else sorted(rng.sample(range(m), rng.randint(1, m)))
        batch = draw(rng, positions)
        total = 0.0 if tries == 1 else sum(map(score, batch))
        if best is None or total > best[0]:
            best = (total, batch, len(positions))
    _, batch, size = best
    if kind == "column.random.v2":
        rng = random.Random(f"matched:{key}")
        batch = draw(rng, sorted(rng.sample(range(m), size)))
    if kind == "unit.random.v1":
        rng, same = random.Random(f"matched:{key}"), {}
        for positions in (c for k in range(1, m + 1) for c in itertools.combinations(range(m), k)):
            for n in range(len(texts)):
                u = unit(n, positions, 0)
                same.setdefault(fires(u), {})[u.w_in, u.threshold, u.window] = u
        batch = [
            replace(rng.choice(list(same[fires(u)].values())), unit_id=u.unit_id, sign=u.sign)
            for u in batch
        ]
    return batch, tries * count * len(texts)


def memory_batch(episodes, labels, seed, problem_id, ordinal, count, kind, n_out, first_id=0):
    """G3 memory units: one batch of `count` units of `kind` (MEMORY_SOURCES). The candidates are every set of
    one to MEMORY_WORDS words of the taught `episodes`, each a unit with weight 1 on its words. A candidate's
    score is the Eq. 6 contribution of its spike at the last turn to the centred labels, `column_batch`'s. The
    `count` best are kept, ties in a seeded order; the last one is inhibitory. Returns (units, unit steps)."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import GrownUnit, MemoryCell, latency
    from snn_data_lake.growth.neuron_zoo import MemoryCells
    from snn_data_lake.readout import inseparable_problem as ip

    cell, how = MEMORY_SOURCES[kind]
    words = sorted({w for turns in episodes for text, _ in turns for w in text.split()})
    sets = [c for k in range(1, MEMORY_WORDS + 1) for c in itertools.combinations(words, k)]
    key = candidate_stream_key(seed, problem_id, ordinal)
    random.Random(f"mem:{key}").shuffle(sets)

    def unit(chosen, uid, sign):
        on = [ip._bucket(w) for w in chosen]
        if (
            cell == "static"
        ):  # as they stand in a turn that holds them all, else in one of their own
            turn = (t for turns in episodes for t, _ in turns if set(chosen) <= set(t.split()))
            return column_unit(on, ip.ranks(next(turn, " ".join(chosen))), uid, sign, n_out)
        w_in = tuple(float(i in on) for i in range(ip.N_IN))
        return GrownUnit(uid, w_in, 1.0, 1, sign, (0.0,) * n_out, True, (MemoryCell(cell),), 1, 1)

    evals = 0
    if how != "random":
        candidates = [unit(c, k, 1) for k, c in enumerate(sets)]
        fired = [[] for _ in sets]
        for turns in episodes:
            if cell == "static":
                ranks = ip.ranks(turns[-1][0])
                spikes = {u.unit_id: latency(u, ranks, COLUMN_TAU) is not None for u in candidates}
                evals += len(sets)
            else:
                cells = MemoryCells(candidates)
                for text, role in turns:
                    spikes = cells.step(text, role)
                evals += len(sets) * len(turns)
            for k, row in enumerate(fired):
                row.append(float(spikes[k]))
        y = list(labels)
        if how == "shuffled":
            y = random.Random(f"shuf:{key}").sample(y, len(y))
        names = sorted(set(y))
        residual = [[float(v == c) - y.count(c) / len(y) for c in names] for v in y]
        score = [contribution(row, residual) for row in fired]
        sets = [sets[k] for k in sorted(range(len(sets)), key=lambda k: -score[k])]
    return [
        unit(c, first_id + k, 1 if k < count - 1 else -1) for k, c in enumerate(sets[:count])
    ], evals


def make_admission(
    *, site, centre_um, density_per_mm2, seed, allowed_block=SEED_BLOCK, per_problem_ledger=None
):
    """The admission a GrowthLoop needs: G7's `place_labeled` with the campaign's site, centre and density (no
    defaults here: G4's Part B measures the density), each unit's role read off its Dale sign (E +1, I -1) so a
    role/sign disagreement cannot exist, then G7's gate. Returns admission(units, problem_id, batch_id, *,
    resolve_problem, known_unit) -> (labels, ticket). The labels are created and gated in ONE function, which is
    what G7's creation census requires; the ticket is consumed by `grown_code.admit_rows`. `seed` has no default
    and must lie in G3's block; the per-batch stream is the block-relative sum modulo the block width, so it
    never leaves the block (a default 0 + batch 300 once reached a protected seed). With `per_problem_ledger`
    (G10 N39 B4) the offset is the problem's own batch ordinal on that ledger instead of the ledger-global
    batch id, so one admission seed gives one stream on any two ledgers (N37.2's common random numbers); the
    default keeps the global offset. In a spaced block a number of 64 or more, whichever count it comes
    from, would reach the next seed's positions: `SeedBlockSpent`, before any birth row."""
    if allowed_block == G10_RUN_BLOCK:  # N39 B2 (lens A): run seeds boot; admission seeds never
        raise ValueError("REFUSED: the admission seed stays in SEED_BLOCK, never the G10 run block")
    lo, hi = seed_block(allowed_block)
    if isinstance(seed, bool) or not isinstance(seed, int) or not lo <= seed < hi:
        raise ValueError(f"seed {seed!r} is outside the allowed block {lo}-{hi - 1}")
    check_spacing(seed, allowed_block)

    def offset(problem_id, batch_id):
        if per_problem_ledger is not None:
            batch_id = per_problem_ledger.problem_batches(problem_id)
        if allowed_block in SPACED_BLOCKS and batch_id >= G9_SPACING:
            name = SPACED_BLOCKS[allowed_block]
            raise SeedBlockSpent(f"{name}_BATCH: {batch_id} added to seed {seed} ({problem_id})")
        return batch_id

    def admission(units, problem_id, batch_id, *, resolve_problem, known_unit):
        labels = place_labeled(
            len(units),
            unit_ids=[u.unit_id for u in units],
            region="cortex",  # a LITERAL: the growth-coverage census attributes the call by it; only cortex has a measured Dale sign (O3)
            site=site,
            problem_id=problem_id,
            batch_id=batch_id,
            seed=lo + (seed - lo + offset(problem_id, batch_id)) % (hi - lo),
            roles=["E" if u.sign > 0 else "I" for u in units],
            centre_um=centre_um,
            density_per_mm2=density_per_mm2,
        )
        ticket = require_admissible(labels, resolve_problem=resolve_problem, known_unit=known_unit)
        return labels, ticket

    return admission


def _check_stop_rule(learner, stop_rule):
    """Construction refusals for the band-keyed stop (DESIGN r0 + A+B 19:26Z): the band stop needs a band
    (a stacked learner), an adapter that takes `diagnose(band_margin=)`, and the deposit bound ON on the
    learner's population (`out_band`); the box stop refuses a bound-ON learner (one cap for the check and
    the learning, B). The default "box" on a bound-OFF learner is today's loop."""
    import inspect

    from snn_data_lake.growth.grown_code import label_band

    if stop_rule not in STOP_RULES:
        raise ValueError(f"stop_rule must be one of {STOP_RULES}, got {stop_rule!r}")
    inner = getattr(learner, "learner", None)
    context = getattr(inner, "_g9_context", None)
    out_band = bool(context and context.get("out_band"))
    if stop_rule == "box":
        if out_band:
            raise LedgerError(
                "STOP_RULE_REFUSED: the population's out_band is ON; a bound-ON learner needs "
                'stop_rule="band" (the growth check must use the learning\'s cap)'
            )
        return stop_rule
    diagnose = getattr(learner, "diagnose", None)
    if diagnose is None or "band_margin" not in inspect.signature(diagnose).parameters:
        raise LedgerError(
            "STOP_RULE_REFUSED: the band stop needs an adapter whose diagnose takes band_margin="
        )
    if hasattr(learner, "_engine_binding"):  # A (19:33Z): the bound posed path has no band read yet
        raise LedgerError(
            "STOP_RULE_REFUSED: band read not built on this path (the bound posed path)"
        )
    if inner is None or label_band(inner) is None:
        raise LedgerError("STOP_RULE_REFUSED: band stop needs a band (a stacked learner's w_max)")
    if not out_band:
        raise LedgerError(
            "STOP_RULE_REFUSED: the band stop needs the population's out_band ON (one cap for the "
            "check and the learning)"
        )
    return stop_rule


class GrowthLoop:
    """One posed problem's grow-attempt loop (2.6)."""

    shared = False  # `run` sets it: the ledger carries amendment (p)'s marker

    def __init__(
        self,
        learner,
        problem_id,
        ledger,
        source,
        batch,
        gated=True,
        diagnosis=True,
        epochs=400,
        a_max=A_MAX,
        n_codes=4,
        gate=None,
        solved_sink=None,
        *,
        admission,
        resolve_problem,
        kept=None,
        wiring_record=None,
        after_admit=None,
        after_attempt=None,
        uncounted=False,
        stop_rule="box",
        presize=None,
        attempt_first=False,
        fixed_schedule=False,
        served=False,
    ):
        if Ledger._compose_parts(problem_id) is not None:  # G2 2.19.7 item 2: no G3 attempt
            raise LedgerError(f"COMPOSE_NO_ATTEMPT: no grow-attempt loop runs on {problem_id!r}")
        # The refusal stays an UNBOUND call: a subclass override of require_ready cannot
        # license a loop (tests/test_growth_loop.py pins it). Exactly the base gate: every
        # canonical adapter -- bound or not -- goes through require_ready; since the E2d
        # readiness flip (2026-11-17, landed together with piece 4, per evidence/DESIGN-E2b.md
        # section 7) require_ready raises only when something is actually missing, so a fully bound
        # and validated adapter now passes the loop gate.
        if isinstance(learner, CanonicalGrowthAdapter):
            CanonicalGrowthAdapter.require_ready(learner)
        # Gate 10 refusal, after the readiness gate (A+B 2026-12-06, design gate10-posed-certificate-DESIGN-1206.md section 0 /
        # r1 point 1), FAIL-CLOSED: the canonical adapter's certificate reads the chat learner while the
        # posed path teaches the actor's Part D learner, so no adapter run with diagnosis on is admitted
        # unless it is explicitly marked uncounted (fixture or dev). Never a refusal of flagged runs only.
        if isinstance(learner, CanonicalGrowthAdapter) and diagnosis and uncounted is not True:
            raise LedgerError(
                "GATE10_REFUSED: a canonical-adapter run with diagnosis on certifies the chat learner, "
                "not the taught learner; only a run marked uncounted=True (fixture or dev) may run"
            )
        self.uncounted = uncounted is True
        self.stop_rule = _check_stop_rule(learner, stop_rule)
        self.band_reads = []  # under "band": one record per SEPARABLE pass (DESIGN section 1)
        self.learner, self.problem_id, self.ledger = learner, problem_id, ledger
        if isinstance(batch, bool) or not isinstance(batch, int) or batch <= 0:
            raise ValueError(f"batch must be a positive int, got {batch!r}")
        self.source, self.batch, self.gated, self.diagnosis = (
            source,
            int(batch),
            bool(gated),
            bool(diagnosis),
        )
        self.epochs, self.a_max, self.n_codes = int(epochs), int(a_max), int(n_codes)
        # G3 amendment (m) r2 point 1: the ONE served branch, only with a served (`scorer_v1`) learner,
        # diagnosis OFF (GATE10) and one scorer teach epoch per attempt
        self.served = served is True
        if self.served != (getattr(learner, "served", False) is True):
            raise LedgerError(
                "SERVED: a served loop needs a served learner, and a served learner a served loop"
            )
        if self.served and (self.diagnosis or self.epochs != 1):
            raise LedgerError("SERVED: diagnosis is OFF and one attempt is one served epoch")
        if self.served and presize is not None:  # `run` would take the served branch and drop it
            raise LedgerError("SERVED: a served sitting takes no presize (G9 arm A5)")
        self.gate = gate if gate is not None else GrowthStop()
        self.solved_sink = (
            solved_sink  # called once per OPEN -> SOLVED transition (G6's scheduler gate)
        )
        # the admission (labels + G7's gate, `make_admission`) and the problem resolver are REQUIRED: no grown
        # unit can reach the learner without a ticket (the 2026-10-04 amendment)
        self.admission, self.resolve_problem = admission, resolve_problem
        # grown cascade (2026-12-05): kept() -> the unit ids their sleep review KEPT; a batch with links refuses
        # without it (no row kind records "kept" for a grown unit yet; binding it is owed with PR 31 / T6)
        self.kept = kept
        # the delay rule's value and its tag, both from the ONE wiring record (reviewer D; 1222)
        # P3 DISPOSITION (reviewer D, landing batch 5, 2026-12-22): dormant, no src caller passes
        # `wiring_record` until G3's attachment arms do (specs/022 T112); expires 2027-03-31, then
        # re-panelled for deletion. It keeps growth/wiring_prior reachable without a live use.
        self.um_per_step, self.um_per_step_source = (
            (None, None) if wiring_record is None else wiring_um_per_step(wiring_record)
        )
        # one-grower T6c: the grower's taught guard 2, called right after the learner's admit with
        # (loop, units, the segment before); None on a bare loop (tests only)
        self.after_admit = after_admit
        # the grower's commit, called after every attempt's teaching with (loop, epochs, solved) BEFORE
        # the attempt row is written; False = the trial was discarded. None: no held problem named
        self.after_attempt = after_attempt
        self.before_attempt = None  # set by the grower beside after_attempt: the trial opens here
        self.before_end = None  # set there too: the last full read of old answers (row G11)
        # set by the grower (A+B 2026-12-06 00:39Z): called once a solve is final (after the commit,
        # if any) and BEFORE the attempt row; writes the solve snapshot of the held items
        self.on_solve = None
        # G10's steps (growth/set_steps.py), set by the pose of a problem posed with `pick_sets`: called
        # with this loop before its first batch; True = a step passed, the problem is solved
        self.steps = None
        self.step_report = None  # what the commit body of a step's attempt carries
        # set by the grower on a held pose (A+B 2026-12-06): fields every terminal state row carries
        # (concurrent_discards); None writes none
        self.terminal_report = None
        self.source_dry = False  # the source's report (or True) once it had no batch to give
        self.stop = False  # set by the grower's commit: end this run paused (amendment (i))
        self._ran = False
        # G9 arm A5 (lifting amendment section 6, 2026-12-17): growth OFF at a presized N. The problem's
        # first run admits `presize` units by whole batches with no attempt between them (spend rows
        # tagged presized), then the loop never grows: each budget gets the attempts a growing budget
        # could make (one per whole batch it admits), so A5's teaching cap equals A0's. None: off.
        if presize is not None and (
            isinstance(presize, bool) or not isinstance(presize, int) or presize <= 0
        ):
            raise ValueError(f"presize must be a positive int or None, got {presize!r}")
        if presize is not None and presize % self.batch:
            raise ValueError(f"presize {presize} is not a whole number of batches of {self.batch}")
        if presize is not None and self.diagnosis:  # A0's a_max terminals have no presized twin
            raise ValueError("presize runs with diagnosis off (a counted pose, gate 10)")
        self.presize, self._presizing = presize, False
        # row G9 "The brain attempts with its weights. On failure, G3's loop grows" (reviewer B
        # 2026-12-23): with diagnosis off the loop below grows before its first attempt. True = one
        # attempt before any growth step, once per problem lifetime (A5: after its presize, one more
        # attempt, so the arms' teaching caps stay equal). False: today's order, unchanged.
        if type(attempt_first) is not bool or (attempt_first and self.diagnosis):
            raise ValueError("attempt_first is a bool and runs with diagnosis off")
        self.attempt_first = attempt_first
        # G9 (reviewers A to D 2026-12-23, sign-off text S4): True = every attempt its budgets allow runs. A
        # passed check is written on the attempt's row (`passed`) and ends nothing: the row is not a
        # solve, and the learner is told of none, so its reader goes on as an unsolved one. False: off.
        if type(fixed_schedule) is not bool or (fixed_schedule and (self.diagnosis or self.served)):
            raise ValueError("fixed_schedule is a bool and runs with diagnosis off, never served")
        self.fixed_schedule = fixed_schedule
        # exam.v1: growth only on EXAM_TRIES failed exams recorded just before it (`_grow` checks)
        fix = getattr(learner, "growth_fix", dict)()
        self.exam, self.four = fix.get("check") in EXAMS, fix.get("check") == "exam.v2"
        self.floor = fix.get("floor")
        if self.exam and (self.diagnosis or presize is not None):
            raise ValueError("GROWTH_FIX_EXAM: runs with diagnosis off and without a presize")
        if self.exam and self.fixed_schedule:
            raise ValueError("EXAM_FIXED_SCHEDULE: exam.v1 is posed without fixed_schedule")

    def _may_grow(self, rec):
        self.gate.observe_problem(
            self.problem_id,
            solved=rec.state == "SOLVED",
            spend=rec.spend_since_teach,
            budget=rec.budget,
            batch=self.batch,
        )
        return self.gate.should_grow_problem(self.problem_id)

    def _grow(self):
        """True when one whole batch was admitted; False when the source had none to give (Codex cp5 #4)."""
        filling = self.ledger._filling(self.problem_id)
        if self.exam and not filling and self._failed_exams() < EXAM_TRIES:
            raise LedgerError(
                f"EXAM_NO_FAILURE: problem {self.problem_id!r}: {self._failed_exams()} failed exams on "
                f"record since its last batch; a batch needs {EXAM_TRIES}"
            )
        if self.exam and self._picks() and not self.ledger.ledger(self.problem_id).spend_units:
            self.learner.sets_tried(self.ledger)  # G10: raises unless every offered set has failed
        _check_stop_rule(self.learner, self.stop_rule)  # B (19:33Z): and right before any admission
        if self.ledger.unsettled(self.problem_id):
            raise LedgerError(
                f"problem {self.problem_id!r}: {self.ledger.unsettled(self.problem_id)} unsettled birth row(s), none "
                "charged (a crash between them); growth refuses until the reconciler lands"
            )
        batch_id = self.ledger.next_batch_id()
        out = self.source(self.batch)
        # a searching source returns (units, evaluations) so the matched-search-budget controls are paid in
        # the same currency (2.6; Codex cp5 #7); a plain list evaluated nothing it can report
        # a source that asserts at admission adds a third member, its report for the spend row
        units, evals, report = (*out, {})[:3] if isinstance(out, tuple) else (out, 0, {})
        try:
            if (
                units and len(units) != self.batch
            ):  # the gate cleared THIS size; anything else could cross the budget
                raise LedgerError(
                    f"problem {self.problem_id!r}: the source returned {len(units)} units for a batch of {self.batch}"
                )
            if units:
                # the WHOLE admission is dry-run against the learner's incumbent segment: grown_code's
                # refusals (a reused id, non-finite weights, a bad window, Dale) fire BEFORE any birth row
                segment = tuple(self.learner.segment)
                for u in units:
                    segment = apply_unit_row(segment, {"op": "admit", "unit": u})
                labels, ticket = self.admission(
                    units,
                    self.problem_id,
                    batch_id,
                    resolve_problem=self.resolve_problem,
                    known_unit=self.ledger.known_unit,
                )
                labels = list(labels)
                check_wiring(
                    units,
                    labels,
                    self.ledger.birth_records(),
                    self.kept,
                    self.um_per_step,
                    self.um_per_step_source,
                )
                hook = getattr(self.learner, "birth_extra", None)  # G3 O4: the pose's scope stamp
                stamp = (hook(units) if hook is not None else None) or {}
                extra = {
                    u.unit_id: {
                        **stamp.get(u.unit_id, {}),
                        # a linked unit's row names its um_per_step's source
                        **(
                            {"um_per_step_source": self.um_per_step_source}
                            if u.pre and not u.cell
                            else {}
                        ),
                    }
                    for u in units
                    if (u.pre and not u.cell) or stamp
                }
                self.ledger.record_units(  # write-ahead
                    units, labels, self.problem_id, batch_id, extra=extra or None
                )
        except (LedgerError, ValueError):  # UnitLabelRefused is a ValueError
            self._pay_search(
                evals, report
            )  # a refused batch still paid its search (G7 refutation 1)
            raise
        if not units:
            self._pay_search(evals, report)
            self.source_dry = report or True  # the grower names the disposition "source exhausted"
            return False
        self._mark_run()
        tag = {"presized": True} if self._presizing else {}
        if self.floor and (filling or not self.ledger.ledger(self.problem_id).spend_units):
            tag["floor"] = self.floor
        self.ledger.record_spend(self.problem_id, len(units), evals=evals, **report, **tag)
        before = tuple(self.learner.segment)
        self.learner.admit(
            units, labels, ticket
        )  # a conforming adapter appends through grown_code.admit_rows (none exists in src yet: the learner port waits on R2's P1)
        if self.after_admit is not None:
            self.after_admit(self, units, before)
        # amendment (e), dated line 2026-12-06 (ticket rule D, A+B): inside a posed trial the
        # learner HOLDS the exact ticket until the trial ends (paid by the bracket's admit at commit,
        # or consumed at discard); a held ticket dies with the process at a crash, the spend row
        # stands and the restart's `_finish_trials` retires the units
        holds = getattr(self.learner, "holds_ticket", None)
        if not ticket.consumed and not (
            holds is not None and holds(ticket)
        ):  # detection after the fact: the loop cannot un-admit (2026-10-06 amendment (e))
            raise LedgerError(
                f"problem {self.problem_id!r}: the adapter admitted a batch without consuming its ticket"
            )
        # G7 finding 4: a spent ticket proves the labels were gated, not that the segment grew by THESE units
        old_ids = {u.unit_id for u in before}
        after = tuple(self.learner.segment)
        added = sorted((u for u in after if u.unit_id not in old_ids), key=lambda u: u.unit_id)
        kept = tuple(u for u in after if u.unit_id in old_ids)
        if added != sorted(units, key=lambda u: u.unit_id) or kept != before:
            raise LedgerError(
                f"problem {self.problem_id!r}: the adapter's segment is not the incumbent plus exactly the "
                "admitted units (an extra, substituted or altered unit); the loop cannot un-admit"
            )
        return True

    def _undone(self):
        """Amendment (p) 14 point 6: how the first growth was taken out again, or None."""
        from snn_data_lake.growth.grower import TRIAL_KIND

        if not self.floor:
            return None
        born = [r for r in self.ledger.units() if r["problem_id"] == self.problem_id][:1]
        for r in self.ledger.events() if born else ():
            if r.get("kind") == TRIAL_KIND and born[0]["unit_id"] in r["unit_ids"]:
                stopped = r["reason"].startswith("unfinished trial")
                return FLOOR_STOPPED if stopped else FLOOR_UNDONE
        return None

    def _picks(self):
        """Posed with `pick_sets` (G10 set grant)."""
        return getattr(self.learner, "picks_sets", bool)()

    def _failed_exams(self):
        return self.ledger.failed_exams(self.problem_id)

    def _mark_run(self):
        """The run row is written at a run's FIRST journal write, never at its start: a run that journals
        nothing (a refusal before any write) is no run, so the next one is not a retry (2.6)."""
        if not self._ran:
            self.ledger.record_run(self.problem_id)
            self._ran = True

    def _pay_search(self, evals, report=None):
        if evals:
            self._mark_run()
            self.ledger.record_spend(self.problem_id, 0, evals=evals, **(report or {}))

    def _attempt(self):
        """One attempt; a solve durably saves (P4d) before the optional sink is told."""
        if self.before_attempt is not None:
            self.before_attempt(self)
        epochs = self.epochs
        if self.shared:  # (p) 9: an attempt that a stop cut is finished, never replaced
            epochs = self.learner.epochs_due(self.ledger.ledger(self.problem_id).attempts, epochs)
        solved = bool(self.learner.attempt(epochs))
        if self._picks() and not self.ledger.ledger(self.problem_id).spend_units:
            self.learner.step_zero_real()  # G10: an empty attempt must not open growth
        if self.four:  # exam.v2: a right attempt solves only as its level's fourth
            solved = bool(level_passed([*self.ledger._level_rights(self.problem_id), solved]))
        if self.after_attempt is not None and not self.after_attempt(self, self.epochs, solved):
            return False  # the trial was discarded: no attempt row (its trial row holds the epochs)
        passed = {"passed": solved} if self.fixed_schedule else {}
        return self.book(solved and not self.fixed_schedule, **passed)

    def book(self, solved, **passed):
        """The rows of an attempt that is in the learner, and of its solve."""
        if solved and self.on_solve is not None:
            self.on_solve(self)  # the first thing written at the solve, learning off
        self._mark_run()
        check = getattr(self.learner, "last_check", None)  # growth_fix check: what decided it
        self.ledger.record_attempt(
            self.problem_id,
            solved,
            self.epochs,
            **self._band_row(),
            **passed,
            **({} if check is None else {"check": check}),
        )
        if solved:
            # P4d save-on-solve, durable BEFORE the sink is told (a sleep that runs finds its save
            # row in the lake whatever the optional, default-None scheduler gate does). unit_ids are
            # IDs ONLY -- the IMMORTAL birth rows carry the weights (P4b: no second store); the fold
            # supplies the accounting sleep's prune/save decision reads.
            self._save_on_solve()
            self._tell_solved()
        if solved and self.solved_sink is not None:
            self.solved_sink(self.ledger.ledger(self.problem_id))
        return solved

    def _save_on_solve(self):
        rec = self.ledger.ledger(self.problem_id)
        self.ledger.record_sleep_save(
            {
                "problem_id": self.problem_id,
                "unit_ids": [
                    r["unit_id"] for r in self.ledger.units() if r["problem_id"] == self.problem_id
                ],
                "spend_units": rec.spend_units,
                "attempts": rec.attempts,
            }
        )

    def _tell_solved(self):
        """Readout widening law R1 (2026-12-05): the learner's adapter is told of the solve AFTER the
        ledger's SOLVED row and the save row are durable, so the posed side can pin the line set the
        problem was solved at. An adapter without `on_solved` (the arm path) is told nothing."""
        told = getattr(self.learner, "on_solved", None)
        if told is not None:
            told()

    def run(self):
        from snn_data_lake.growth.batch_reconciler import reconcile_batches

        reconcile_batches(self.ledger, self.problem_id)
        rec = self.ledger.open_problem(self.problem_id, self.n_codes, exam=self.exam)
        if self.served:
            return self._run_served(rec)
        if not rec.open:
            if rec.state == "SOLVED":  # a crash between the ledger's SOLVED row and the posed
                if self.ledger.flat_rule() == FLAT_SHARED_RULE and not any(  # (p) 9
                    r.get("kind") == "sleep_save" and r["problem_id"] == self.problem_id
                    for r in self.ledger.events()
                ):
                    self._save_on_solve()
                self._tell_solved()  # "solved" event: told again here (the event is idempotent)
                if self.exam:  # rule 6: a later wrong answer is recorded, nothing else
                    late = {"kind": "solved_exam", "problem_id": self.problem_id}
                    self.ledger.record_event({**late, **self.learner.exam()})
            return rec
        if self.diagnosis and self.learner.diagnose(**self._diag_kw()) == "DATA":
            self.ledger.set_state(self.problem_id, "CONTRADICTORY", **self._report())
            return self.ledger.ledger(self.problem_id)
        self._ran, self.source_dry, self.stop = False, False, False
        if self.presize is not None and 0 < rec.spend_units < self.presize:
            # reviewer D 2026-12-17: a crash or dry source mid-presize is never read as presized
            raise LedgerError(
                f"G9_A5_PRESIZE_PARTIAL: problem {self.problem_id!r} holds {rec.spend_units} of its "
                f"presize {self.presize} units; the arm's row is void"
            )
        self.shared = self.ledger.flat_rule() == FLAT_SHARED_RULE
        if (
            self.shared
        ):  # amendment (p) 9 replaces the retry rule: a cut run goes on, an end is final
            if self.ledger.run_ended(self.problem_id):
                return rec
        elif (
            rec.runs_this_budget > 0
        ):  # read BEFORE any write of this run: `rec` is the replayed ledger
            # a retry (a run already started under this budget, spent or not): no new teaching, so no fresh
            # budget -- attempts only, growth frozen (2.6 retry rule; Codex cp5 #3)
            if self._attempt():  # a solve on the retry stands (Codex cp5 #2)
                return self.ledger.ledger(self.problem_id)
            return self._paused()
        if self.presize is not None:
            return self._run_presized(rec)
        if self.attempt_first and rec.attempts == 0 and not self.exam:
            _check_stop_rule(self.learner, self.stop_rule)
            if self._first_refused():
                return self._paused(FIRST_REFUSED)
            if self._attempt():
                return self.ledger.ledger(self.problem_id)
            if self.ledger.ledger(self.problem_id).attempts == 0:  # the next run tries again
                return self._paused(FIRST_REFUSED if self._first_refused() else FIRST_DISCARDED)
            if self.stop:
                return self._paused()
        idle = 0
        while True:
            # B (19:33Z): the stop/out_band pairing is re-checked at every pass, not only at
            # construction (a population switched ON before its first admission is refused here)
            _check_stop_rule(self.learner, self.stop_rule)
            undone = self._undone()
            if undone:  # by a stop: the pose has just retired the units
                return self._paused(undone)
            rec = self.ledger.ledger(self.problem_id)
            tries, filling = 0, self.ledger._filling(self.problem_id)
            while self.exam and not filling and self._failed_exams() < EXAM_TRIES:
                if tries == 2 * EXAM_TRIES:  # discarded trials leave no failed exam on record
                    return self._paused(TRIALS_DISCARDED)
                tries += 1
                due = self.epochs
                if self.shared:
                    due = self.learner.epochs_due(self.ledger.ledger(self.problem_id).attempts, due)
                if not self.learner.lessons_left(due):
                    return self._paused(LESSON_LIMIT)
                if self._attempt():
                    return self.ledger.ledger(self.problem_id)
                undone = self._undone()
                if self.stop or undone:
                    return self._paused(undone)
            if self.steps is not None and not self.ledger.ledger(self.problem_id).spend_units:
                if self.steps(self):
                    return self.ledger.ledger(self.problem_id)
            kind = self._diagnose() if (self.gated and self.diagnosis) else "CAPACITY"
            if kind == "DATA":
                self.ledger.set_state(self.problem_id, "CONTRADICTORY", **self._report())
                return self.ledger.ledger(self.problem_id)
            if kind in GROWTH_KINDS or kind == CAPACITY_IN_BAND:
                if not self._may_grow(rec):
                    if not filling:
                        return self._paused()
                    self.ledger.new_teaching(self.problem_id)  # (p) 14 point 4: only here
                    continue
                getattr(self.learner, "between_batches", lambda: None)()
                if not self._grow():
                    return self._paused()
                idle = 0
            else:
                if idle >= self.a_max:
                    terminal = "LEARNING_RULE_DEFICIT" if kind == "SEPARABLE" else "UNRESOLVED"
                    # the adapter's separating witness (weights + verified reads), journaled with the
                    # terminal decision (2.6; Codex cp5 #9); an adapter without evidence() records none
                    evidence = getattr(self.learner, "evidence", lambda: None)()
                    # A+B 2026-12-06: the certificate's reason rides on the terminal row, so an
                    # instrument limit (stack ON: grown branch underived) never reads like a
                    # genuinely unresolved problem; an adapter without one records none
                    reason = getattr(self.learner, "diagnosis_reason", lambda: None)()
                    if self.band_reads and self.band_reads[-1]["band_kind"] == BAND_UNREAD:
                        reason = f"band not read: {self.band_reads[-1]['why']}"
                    self.ledger.set_state(
                        self.problem_id, terminal, evidence, reason=reason, **self._report()
                    )
                    return self.ledger.ledger(self.problem_id)
                idle += 1
            if self.exam:  # the new batch's attempts are the ones above
                if self.stop:  # set while the batch was drawn: the run ends with it
                    return self._paused()
                continue
            if self._attempt():
                return self.ledger.ledger(self.problem_id)
            if self.stop:  # amendment (i): the grower's early stop on refused trials
                return self._paused()

    def _run_presized(self, rec):
        """Arm A5's run: presize on the problem's first spend, then attempts only, never growth."""
        if rec.spend_units == 0:
            self._presizing = True
            try:
                for _ in range(self.presize // self.batch):
                    if not self._grow():
                        return self._paused()  # source_dry names it "source exhausted"
            finally:
                self._presizing = False
        first = self.attempt_first and rec.attempts == 0
        for _ in range(int(rec.budget // self.batch) + first):
            _check_stop_rule(self.learner, self.stop_rule)
            if self._attempt():
                return self.ledger.ledger(self.problem_id)
            if self.stop:
                break
        return self._paused()

    def _run_served(self, rec):
        """G3 (m) r2-r4: a sealed sitting's loop. No trial (no `_held` entry), no growth before one served
        epoch, no retry. A served solve writes an attempt row with `solved` False and `served_solved`
        True, then state SOLVED_SERVED (open stays True): no on_solve, no save row, no solved event, no
        sink. The scorer's spent/done reaching an attempt writes CLOSED_SERVED and no attempt row."""
        pid = self.problem_id
        if self.before_attempt is not None or self.after_attempt is not None:
            raise LedgerError("SERVED: no trial opens on a served sitting ((m) r4 R1')")
        if not rec.open or rec.runs_this_budget > 0:
            raise LedgerError(f"SERVED: {pid!r} was already run on this home ((n) N9: no retry)")
        self._ran, self.source_dry, self.stop = False, False, False
        while True:
            if self.learner.has_served_epoch():  # (m) r4 R3': no draw before one served epoch
                _check_stop_rule(self.learner, self.stop_rule)
                if not self._may_grow(self.ledger.ledger(pid)) or not self._grow():
                    return self._paused()
            try:
                solved = bool(self.learner.attempt(1))
            except SittingClosed:
                self.ledger.set_state(pid, "CLOSED_SERVED")
                return self.ledger.ledger(pid)
            self._mark_run()
            if solved:
                self.ledger.record_attempt(pid, False, 1, served_solved=True, **self._band_row())
                self.ledger.set_state(pid, "SOLVED_SERVED")
                return self.ledger.ledger(pid)
            self.ledger.record_attempt(pid, False, 1, **self._band_row())
            if self.stop:
                return self._paused()

    def _report(self):
        if self.before_end is not None:
            self.before_end()
        report = {} if self.terminal_report is None else dict(self.terminal_report())
        report.update(self._band_row())
        return report

    def _diag_kw(self):
        return {"band_margin": True} if self.stop_rule == "band" else {}

    def _diagnose(self):
        """The pass's kind. Under "box": the adapter's kind, unchanged. Under "band" a box SEPARABLE maps
        by the band read (DESIGN section 1): usable + separable -> SEPARABLE (no growth); usable + not
        separable -> CAPACITY_IN_BAND (grow); absent or not usable -> UNRESOLVED (BAND_UNREAD: no growth
        licensed, fail-closed). Every other kind is unchanged."""
        kind = self.learner.diagnose(**self._diag_kw())
        if self.stop_rule != "band" or kind != "SEPARABLE":
            return kind
        last = getattr(self.learner, "last_diagnosis", None)
        bm = dict(((getattr(last, "log", None) or {}).get("band_margin")) or {})
        if not bm.get("usable"):
            band_kind = BAND_UNREAD
            why = bm.get("why") or bm.get("label") or "no band read on this path"
        else:
            band_kind = SEPARABLE_IN_BAND if bm.get("separable") else CAPACITY_IN_BAND
            why = None
        self.band_reads.append(
            {
                "band_kind": band_kind,
                "margin": bm.get("margin"),
                "normalised": bm.get("normalised"),
                "usable": bool(bm.get("usable")),
                "why": why,
                "over_band_current": bm.get("over_band_current"),
                "label": bm.get("label"),
            }
        )
        return {SEPARABLE_IN_BAND: "SEPARABLE", CAPACITY_IN_BAND: CAPACITY_IN_BAND}.get(
            band_kind, "UNRESOLVED"
        )

    def _band_row(self):
        """Fields every attempt and state row carries under "band" (none under "box": byte identity):
        the rule, the running BAND_UNREAD count (A) and the last band read."""
        if self.stop_rule != "band":
            return {}
        row = {
            "stop_rule": "band",
            "band_unread": sum(r["band_kind"] == BAND_UNREAD for r in self.band_reads),
        }
        if self.band_reads:
            row["band_read"] = dict(self.band_reads[-1])
        return row

    def _first_refused(self):
        """Before any attempt row: were FIRST_REFUSALS first attempts refused for a lost held item?"""
        from snn_data_lake.growth.grower import TRIAL_KIND

        rows = (r for r in self.ledger.events() if r.get("kind") == TRIAL_KIND)
        lost = [r for r in rows if r["problem_id"] == self.problem_id and r["lost"]]
        return len(lost) >= FIRST_REFUSALS

    def _paused(self, reason=None):
        report, rec = self._report(), self.ledger.ledger(self.problem_id)
        if report.get("concurrent_discards") and rec.spend_since_teach + self.batch > rec.budget:
            # A+B 2026-12-06: a concurrent discard spends budget (ticket consumed, spend row
            # stands), so a budget run out with any of them never reads as a plain UNSOLVED
            report["reason"] = BUDGET_UNDER_CONCURRENCY
        if reason is not None:
            report["reason"] = reason
        self.ledger.set_state(self.problem_id, "UNSOLVED", **report)
        return self.ledger.ledger(self.problem_id)


#: The posed path's CLOSED identity allow-list: named registered problems only (never "any Problem", no
#: unregistered problem; generated ids only through GeneratedGrowthAdapter under G3 amendment (l), 2026-12-15). ii.xor and ii.twin are the original two; ii.xor stays listed with its
#: C16 finding (its witness is not expressible as first-crossing units: REFUSED, unread in G3). c1d entered
#: 2026-12-05 (reviewers A+B) on its C16 pass (g3-c16-port-control-1205.md). ACCEPTANCE IS NOT SOLVABILITY:
#: C16 passed with the stack OFF; whether the stacked learner solves c1d on the posed path is unmeasured.
#: red-7 (2026-12-21): "growable" is not a posed need; canonical-adapter-problems-1205.md re-label
CANONICAL_PROBLEMS = ("ii.xor", "ii.twin", "c1d")
#: branch K sec 5: a CAPACITY_IN_CONE read licenses no admission until held silence is checked there
CONE_ADMISSION_WITHHELD = (
    "cone CAPACITY read (CAPACITY_IN_CONE / CAPACITY_IN_BAND / CAPACITY_AT_RESOLUTION); admission "
    "withheld until the held-silence check at admission is built (gate 10 folds, A, blocking)"
)
#: branch K r2 sec 13 (A+B 05:37Z): every cone CAPACITY kind is withheld the same way
_CONE_CAPACITY_KINDS = ("CAPACITY_IN_CONE", "CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION")


def composite_bind_check(ledger, problem_id, factory):
    """Composite budget r1 sec 5.5: a live bind of composite actor `problem_id` on a ledger holding a
    composite row for it must bind exactly that row's parts (in order). No ledger, no row, or no
    `composite` in the factory: untouched. Called by the Brain's live posed door, never on replay."""
    if ledger is None or "composite" not in factory:
        return
    row = ledger.composite(problem_id)
    if row is None:
        return
    bound = [*factory["composite"]["parts"], problem_id]
    if bound != row["members"]:
        raise LedgerError(
            f"COMPOSITE_BUDGET_MISMATCH: {problem_id!r} binds {bound}, its composite row opened "
            f"{row['members']}"
        )


def _cone_kind_to_loop(diagnosis):
    """The bound adapter's map of a branch K kind to the loop's vocabulary."""
    if diagnosis.kind in _CONE_CAPACITY_KINDS:
        # no admission on a cone licence until the held-silence check at admission exists
        # (gate 10 folds, A, BLOCKING; branch K sec 5): read, recorded, growth withheld
        diagnosis.log["why"] = CONE_ADMISSION_WITHHELD
        return "UNRESOLVED"
    return "SEPARABLE" if diagnosis.kind == "SEPARABLE_IN_CONE" else diagnosis.kind


#: the posed side's line-set ops (readout widening law R1). Read from readout/posed_problem.py, where
#: the posed path owner declares them when the ops exist; until then nothing is emitted (the op would
#: be refused by the posed source's validation and close a solve that is otherwise good).
#: The dated P3 row of 2026-12-05 ("awaiting the posed line-set ops") is CLOSED, 2026-12-23 (A+B):
#: posed_problem.py declares LINE_SET_OPS and has `PosedActor.read_held`.
def _line_set_ops():
    from snn_data_lake.readout import posed_problem

    return tuple(getattr(posed_problem, "LINE_SET_OPS", ()))


def emit_solved(owner, problem_id):
    """R1: ONE journaled posed event `{"op": "solved", "problem_id"}` through the owner's common
    writer (append-first, like every op). It carries no line map: the ACTOR stamps its own line map,
    t_post and rank-rule version when it applies the event. Emitted only while the actor's reader
    holds no line map yet (`reader.line_map is None`). Returns whether it was emitted."""
    if "solved" not in _line_set_ops():
        return False
    reader = getattr(owner._g9_actors.get(problem_id), "reader", None)
    if getattr(reader, "line_map", None) is not None:
        return False  # the posed side already holds the pin: a SOLVED problem run again adds no row
    owner._g9_apply_source({"op": "solved", "problem_id": problem_id})
    return True


def held_items(owner, problem, seed, *, pool=None, left_units=(), actors=None):
    """R4's held-item read for one posed problem: one bool per taught episode of the problem's first
    teach epoch, in teach order (answer == the probe's taught label), learning OFF, no event, through
    `PosedActor.read_held` (the actor restores its own state on exit). `pool=None` reads the owner's
    live reservoir (forked by the actor), else that pool copy, so a leave is judged before it is
    applied. Frozen learners are read the same way: any actor in the owner's registry. `left_units`
    (the join wrapper's after-read, PR 31) is passed through to the posed read only when given; the
    posed side refuses it if it names a live line of that reader."""
    kw = {"left_units": tuple(left_units)} if left_units else {}
    # `actors`: a posed trial's registry (the adapter's `held_items_of`); None = the committed one
    registry = owner._g9_actors if actors is None else actors
    actor = registry[problem.id]
    from snn_data_lake.readout.posed_problem import bound_round, pair_reads, stated_answers
    from snn_data_lake.readout.taught_problems import BACK_PROBLEMS

    if problem.id in BACK_PROBLEMS:  # one bool per pair; a pair is read on the live reservoir only
        if pool is not None or left_units:
            raise LedgerError(f"BACK_POOL: {problem.id!r} is read in pairs, on no copy of the pool")
        return tuple(row["right"] for row in pair_reads(actor))
    parts = said = []
    comp = actor.factory.get("composite")
    if comp and "web" in comp:  # its lessons state what its two parts say
        said = iter(stated_answers(actor.factory, seed))
    elif comp:  # a group answers with its parts, which hear the same text
        parts = [registry[p] for p in _held_group_parts(actor)]
    if (epoch := bound_round(actor.factory)) is None:
        (epoch,) = problem.teach_epochs(seed, 1)
    snap = {}
    if getattr(owner, "_practice_rest", None) is None:
        snap["snap"] = actor.snapshot()  # one for every read: each leaves the actor as it found it
    right = []
    for episode in epoch:
        turns = [[turn.text, turn.role, None] for turn in episode]
        own = {}
        if said:
            own["parts"] = next(said)
        elif parts:
            own["parts"] = [part.read_held(turns, pool=pool, **kw) for part in parts]
        answer = actor.read_held(turns, pool=pool, **kw, **snap, **own)
        right.append(answer == actor.newest_label(episode))
        practice_rest(owner)
    return tuple(right)


#: a shared home's ends (`instruments/shared_home.py`), here because the owner's line reads them (`readout/corrections.py`)
#: the training core taught another state than the engine (A+B 2026-12-27): no answer about the brain
CORE_VOID = "void: a fault of the training core"
VOID_LIFTED = "shared_void_lifted"  # the one way back after such an end (`lift_void`)


def _void_rows(ledger):
    """Every void end that stands against this home: none was lifted after it."""
    found = []
    for row in ledger.rows():
        if row.get("kind") == VOID_LIFTED:
            found = []
        elif row.get("reason") == CORE_VOID:
            found.append(row)
    return found


def void_row(ledger):
    """The first of `_void_rows`, else None."""
    return next(iter(_void_rows(ledger)), None)


def lift_void(brain, said):
    """The way back for a brain after one void end, which else ends every later problem too (A+B 2026-12-27).
    `said`: the owner's words that allow it; they stand in the row. Allowed once in a home's life, in a new
    process (the fault closed the old one's learning), and only if the brain, as its journal rebuilt it, still
    has every answer right that it had right when it solved each problem: the taught texts of the first epoch,
    not the exam's, and answers, not weights. A solved problem without such a
    record is refused by name. Problems already ended void stay ended. The home may practise again, but never counts
    for a measured claim (reviewer F, 2026-12-28): what the faulty core taught earlier can answer right from
    another state; the row says so. Caller: the owner's line `lift void: <why>`
    (`readout.corrections`), which the live home never takes; gone or in use by 2027-02-28. Returns the row."""
    from snn_data_lake.readout.taught_problems import growth_problem

    if not isinstance(said, str) or not said.strip():
        raise LedgerError("VOID_WORDS: only the owner's own words lift a void end")
    ledger = brain.grower.ledger
    with brain._r2_lock:
        voids = _void_rows(ledger)
        if not voids:
            raise LedgerError("VOID_NONE: no void end stands against this home")
        if any(r.get("kind") == VOID_LIFTED for r in ledger.events()):
            raise LedgerError("VOID_TWICE: one was lifted here before; this home stays void")
        for name in ("_r2_fault", "_g9_refused", "_g9_unabandoned", "_g9_bracket", "_g9_trial"):
            if getattr(brain, name, None):
                raise LedgerError(f"VOID_NOT_READY: {name} is set; restart the brain first")
        had, checked = brain.grower._solve_snapshots(), {}
        for pid in (p for p in ledger.problem_ids() if ledger.ledger(p).state == "SOLVED"):
            if pid not in had or pid not in brain._g9_actors:
                raise LedgerError(f"VOID_UNCHECKED: nothing to compare {pid!r} with")
            seed = brain._g9_actors[pid].factory["seed"]
            now = held_items(brain, growth_problem(pid), seed)
            if len(now) != len(had[pid]) or any(
                was and not is_ for was, is_ in zip(had[pid], now, strict=True)
            ):
                raise LedgerError(f"VOID_LOST: {pid!r} lost answers it had; this home stays void")
            checked[pid] = sum(map(bool, now))
        row = {
            "kind": VOID_LIFTED,
            "problem_id": voids[0]["problem_id"],
            "voids": [[v["problem_id"], v.get("refusal")] for v in voids],
            "counts_for_a_claim": False,
            "said": said,
            "still_right": checked,
        }
        ledger.record_event(row)
    return row


def practice_rest(owner, long=False):
    """Night practice in pieces (`shared_home.Pieces`) may stop here for a tick. Else nothing.
    `long`: what was just done took seconds, not one lesson's time, so the piece ends here."""
    stop = getattr(owner, "_practice_rest", None)
    if stop is not None:
        stop(long)


def _held_group_parts(actor):
    """The parts of a composite that growth can hold as an earlier problem (alpha route line (b)): a
    pairs.v1 group of problems. Another form gives its parts other texts."""
    from snn_data_lake.readout.posed_problem import _need, is_pairs

    _need(is_pairs(actor.factory), "HELD_COMPOSITE: not a group of problems")
    return actor.factory["composite"]["parts"]


def _pose_batch(ledger, problem_id, named):
    """The lifetime batch a feed law must be drawn at (reviewer D, 2026-12-21): the problem's pose
    rows fix it; rows that disagree are refused by name (no first or last wins); no row leaves the
    binder's `named` batch."""
    from snn_data_lake.growth.grower import POSE_KIND
    from snn_data_lake.readout.posed_problem import _need

    rows = [
        r
        for r in ledger.events()
        if r.get("kind") == POSE_KIND and r.get("problem_id") == problem_id
    ]
    _need(
        all("batch" in r for r in rows),
        f"FEED_LAW_BATCH_ROWS: a pose row of {problem_id} names no batch (reviewer D r3)",
    )
    batches = {r["batch"] for r in rows}
    _need(
        len(batches) <= 1,
        f"FEED_LAW_BATCH_ROWS: {problem_id}'s pose rows disagree on the batch {sorted(batches)}",
    )
    return batches.pop() if batches else named


def _check_o4_scope(owner, problem_id, scope, *, served):
    """G3 O4 bind refusals for a declared TRAIN scope (O4_SCOPE_REFUSED, by name)."""
    from snn_data_lake.readout.posed_problem import _need

    def ids(v):
        return type(v) is list and all(type(x) is str and x for x in v) and v == sorted(set(v))

    _need(not served, "O4_SCOPE_REFUSED: a served adapter declares no scope")
    _need(owner._g9_port_mode, "O4_SCOPE_REFUSED: a scope needs a multi-problem port Brain")
    _need(not owner._g9_on_live_home(), "O4_SCOPE_REFUSED: never on the live home")
    _need(
        type(scope) is dict
        and set(scope) <= {"train", "served"}
        and "train" in scope
        and all(ids(v) for v in scope.values()),
        f"O4_SCOPE_REFUSED: malformed scope {scope!r} (sorted unique str lists 'train', 'served')",
    )
    _need("served" in scope, "O4_SCOPE_REFUSED: the served list is declared (empty if none)")
    _need(
        problem_id in scope["train"], f"O4_SCOPE_REFUSED: the owner {problem_id!r} is not in train"
    )
    solved = [
        p
        for p in (*scope["train"], *scope["served"])
        if p in owner._g9_actors and owner._g9_actors[p].reader.solved is not None
    ]
    _need(not solved, f"O4_SCOPE_REFUSED: declared ids already solved {solved}")


def held_problem(problem, seed, epoch=None):
    """A solved problem as another posed problem holds it: `grower.Held` over the held read (cold,
    learning off) and its distinct taught texts, the silent check on. It needs no posed loop, so a
    fresh process can hold a problem that an earlier one solved. `epoch`: the actor's `first_round`, where
    this process may hold more lessons of the problem than it was taught."""
    from snn_data_lake.growth.grower import Held

    if epoch is None:
        (epoch,) = problem.teach_epochs(seed, 1)
    texts = tuple(dict.fromkeys(turn.text for episode in epoch for turn in episode))
    return Held(lambda state: state.held_items_of(problem, seed), texts, True, (problem.id, seed))


class CanonicalGrowthAdapter:
    """Canonical diagnosis plus explicitly bound, same-writer posed operations.

    G3 2.6 admission and A14 retention are ordinary APIs. Since E2d (2026-11-17)
    the deciding carry is open: all four readiness pieces are built (the grown
    source, the select verdict, the G6 mask/progress carrier in
    instruments/joint_mask_search and the durable final read, D-545), the bound
    loop passes require_ready, and the judging consumer routes its metered final
    reads through the durable retention_final row.
    """

    served = False  # G3 (m): only ServedGrowthAdapter serves
    last_check = None  # growth_fix check: the last attempt's {"validation", "refits"}
    lesson_notes = (
        None  # (p) 9: called once per attempt; what it returns is told every lesson reached
    )

    _MISSING = (
        "grown-reader/admission",
        "retention_select",
        "actual grown-source/admission binding",
        "cold restore/Brain integration",
    )

    @staticmethod
    def _identity_check(problem):
        """Refuses anything but one of the CANONICAL_PROBLEMS objects (the closed identity list; the
        raise line is byte-pinned, tests/test_taught_problems_home.py SITE_ADAPTER); returns the problem
        the adapter keeps."""
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or not any(
            problem is tp.PROBLEMS[pid] for pid in CANONICAL_PROBLEMS
        ):
            raise ValueError("registered ii.xor/ii.twin/c1d problem required")
        return problem

    def __init__(self, learner, problem, *, seed, allowed_block=SEED_BLOCK):
        # Check the namespace BEFORE any Problem access or schedule RNG.
        lo, hi = seed_block(allowed_block)
        if type(seed) is not int or not lo <= seed < hi:
            raise ValueError(
                f"canonical seed must be an exact int in its seed block {lo}-{hi - 1} "
                "(SEED_BLOCK unless a named block is passed)"
            )
        check_spacing(seed, allowed_block)

        from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
        from snn_data_lake.readout import _IXN_INTENTS
        from snn_data_lake.readout import inseparable_problem as ip
        from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
        from snn_data_lake.readout.taught_problems import Reader

        if type(learner) is not SpikingInteractionLearner:
            raise ValueError("canonical learner class required")
        if type(learner.stack) is not PlasticityRuleStack:
            raise ValueError("canonical plasticity stack class required")
        if learner.seed != seed:
            raise ValueError("canonical seed must match learner.seed")
        if learner.n_in != ip.N_IN:
            raise ValueError("canonical input width required")
        if learner.t_post != ip.T_POST:
            raise ValueError("canonical post time required")
        if tuple(learner.responses) != tuple(_IXN_INTENTS):
            raise ValueError("canonical response order required")
        problem = self._identity_check(problem)

        reader = Reader(learner, history=False)
        if self.served:  # G3 (m) r3 R2: no item of the problem; the set is filled from the wire
            self.learner, self.problem, self.seed = learner, problem, seed
            self._reader, self._texts, self._labels, self._episodes = reader, (), (), ()
            self.last_diagnosis = None
            return
        epochs = list(problem.teach_epochs(seed, 1))
        if len(epochs) != 1:
            raise ValueError("one canonical construction epoch required")
        epoch = epochs[0]
        texts = tuple(self._item_text(reader, episode) for episode in epoch)
        labels = tuple(episode[-1].label for episode in epoch)
        if (
            not texts
            or len(texts) != len(labels)
            or not self._whole_set(problem, seed, texts)
            or any(label not in learner.responses for label in labels)
        ):
            raise ValueError("complete canonical construction item set required")
        self.learner, self.problem, self.seed = learner, problem, seed
        self._reader, self._texts, self._labels = reader, texts, labels
        self._episodes = tuple(tuple((t.text, t.role) for t in episode) for episode in epoch)
        self.last_diagnosis = None

    @staticmethod
    def _whole_set(problem, seed, texts):
        """Whether one epoch's `texts` are the problem's taught items, each once."""
        return len(texts) == problem.n_teach_codes(seed) == len(set(texts))

    @staticmethod
    def _item_text(reader, episode):
        """The text that names one taught item."""
        return reader.text(episode)

    @classmethod
    def for_brain(
        cls,
        owner,
        problem,
        *,
        factory,
        teach_schedule,
        projections,
        allowed_block=SEED_BLOCK,
        scope=None,
        feed_law=None,
        lifetime_batch=None,
        growth_fix=None,
        pick_sets=None,
    ):
        """Bind the actual canonical owner, never a lookalike or a second learner. `scope` (G3 O4):
        a TRAIN pose's declared scope on a port Brain (see bind_engine)."""
        adapter = cls(owner.brain._ixn, problem, seed=factory["seed"], allowed_block=allowed_block)
        adapter.bind_engine(
            owner,
            factory,
            teach_schedule,
            projections,
            scope=scope,
            feed_law=feed_law,
            lifetime_batch=lifetime_batch,
            growth_fix=growth_fix,
            pick_sets=pick_sets,
        )
        return adapter

    def bind_engine(
        self,
        owner,
        factory,
        teach_schedule,
        projections,
        *,
        scope=None,
        feed_law=None,
        lifetime_batch=None,
        growth_fix=None,
        pick_sets=None,
    ):
        """Freeze supplied schedules/routing in the existing typed factory carrier.

        No schedule or projection is generated here. Births remain G3/G7 rows
        written before installation, through the existing lake writer.

        `scope` (G3 O4, o4-scoped-train-DESIGN-1215.md r0): {"train": [ids], "served": [ids]}, sorted
        unique str lists, the owner in "train"; frozen into the binding config (the sha covers it).
        Every birth of this pose is then stamped with the owner plus the declared ids still unsolved
        (`birth_extra`). Refused (O4_SCOPE_REFUSED) off a port Brain, on the live home, on a served
        adapter, malformed, without the owner, or naming an id solved at bind. None: unchanged.

        `feed_law` (F5 lift, f5-feed-column-lift-DESIGN-1215.md route c): a non-zero feed table
        carries a join_law_ordinal.v1 block, frozen into the binding config and RECOMPUTED here
        (feed_readout.check_feed_law); no block = every column zero. Non-zero columns are refused on
        the live home (FEED_COLUMN_LIVE, fail-closed) and on a served adapter. The block's batch is
        pinned to the problem's lifetime batch (reviewer D2, 2026-12-21): the ledger's taught_pose
        row when the problem has one, else `lifetime_batch` (pose_taught passes its own); a block
        with neither is refused (FEED_LAW_BATCH).

        `growth_fix` (G3 growth fix, 2026-12-23): `check_growth_fix`'s block, frozen into the binding
        config; refused on the live home and on a served adapter. None: unchanged.

        `pick_sets` (G10 set grant, g10-set-grant-DESIGN-1224.md): `posed_problem.PICK_SETS`, frozen into
        the binding config: this reader may be given one solved problem's units. None: unchanged.
        """
        from snn_data_lake.engine.brain import Brain
        from snn_data_lake.instruments.joint_mask_search import RetentionSets
        from snn_data_lake.readout import taught_problems as tp
        from snn_data_lake.readout.posed_problem import SCORER_V1, _need, posed_source

        _need(
            type(owner) is Brain and owner.brain._ixn is self.learner,
            "actual canonical Brain owner required",
        )
        _need(not hasattr(self, "_engine_binding"), "engine adapter binds once")
        _need(
            factory["problem_id"] == self.problem.id and factory["seed"] == self.seed,
            "factory/problem/seed identity",
        )
        _need(
            factory["population_origin"] == "born",
            "growth adapter requires admitted population origin",
        )
        if self.served:  # G3 (m) r3 R4: the scorer_v1 schedule this adapter was built with
            _need(
                teach_schedule is self._schedule,
                "SERVED: the scorer_v1 schedule the adapter was built with",
            )
            _need(
                self.problem.id not in owner._g9_actors,
                "SERVED: scorer_v1 binds an id never bound on this home",
            )
            _need(  # N39 B3 (design r2 D2'): a fresh served actor joins the population holding nothing
                not owner._g9_port_mode
                or factory["units"] == factory["attachments"] == factory["birth_rows"] == [],
                "SERVED: a served factory on a port Brain holds no units, attachments or birth_rows",
            )
        else:
            _need(
                type(teach_schedule) is tuple
                and teach_schedule
                and all(type(epoch) is tuple and epoch for epoch in teach_schedule),
                "pre-frozen teaching schedule required",
            )
            _need(
                all(
                    type(episode) is tuple and episode and all(type(t) is tp.Turn for t in episode)
                    for epoch in teach_schedule
                    for episode in epoch
                ),
                "registered teaching turns required",
            )
        _need(factory["arm"] != "RSTDP_BRAIN_SHUF", "shuffle schedule remains unbound")
        _need(
            type(projections) is dict
            and all(type(k) is str and k.isascii() and k.isdecimal() for k in projections),
            "explicit future-unit projections required",
        )
        for entry in projections.values():
            _need(
                type(entry) is dict
                and set(entry) == {"feed", "return"}
                and type(entry["feed"]) is list
                and len(entry["feed"]) == 256
                and type(entry["return"]) is list,
                "G9_POOL256_WIDTH: explicit projection column required",
            )
            _need(
                all(
                    type(row) is dict and set(row) == {"source", "sign", "weight", "delay"}
                    for row in entry["return"]
                ),
                "explicit return descriptors required",
            )
        # F5 lift (route c, A+B 2026-12-15; replaces 11.7's test-only clause): non-zero columns
        # are for scratch, instrument and exam-copy homes; the live home is Luan's own yes
        non_zero = any(any(entry["feed"]) for entry in projections.values())
        live = (non_zero or growth_fix is not None) and owner._g9_on_live_home()
        _need(
            not (FEED_COLUMNS_LIVE_REFUSED and non_zero and live),
            "FEED_COLUMN_LIVE: non-zero feed columns are for scratch, instrument and exam-copy "
            "homes only; live is Luan's own yes",
        )
        _need(
            feed_law is None or not self.served,
            "FEED_LAW_MISMATCH: a served adapter binds zero feed columns only",
        )
        if growth_fix is not None:
            check_growth_fix(growth_fix, self.problem)
            _need(not self.served, "GROWTH_FIX_SERVED: a served adapter takes no growth_fix")
            _need(not live, "GROWTH_FIX_LIVE: never on the live home")
        if self.problem.id in MEMORY_GROWTH_PROBLEMS:
            from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3

            _need(
                (growth_fix or {}).get("source") in MEMORY_SOURCES
                and (feed_law or {}).get("name") == JOIN_LAW_ORDINAL_V3,
                "MEMORY_POSE: a memory problem is posed with a memory source and join_law_ordinal.v3",
            )
        _need(
            self.problem.kind != "back" or "teach_key" not in factory,
            "BACK_COLD_TEACH: a cold lesson never hears the answer before it",
        )
        if scope is not None:
            _check_o4_scope(owner, self.problem.id, scope, served=self.served)
        if self.served and owner._g9_port_mode:  # O4 served pin (design r0 item 5)
            for actor in owner._g9_actors.values():
                for uid, s_ in sorted(actor.population.scopes.items()):
                    _need(
                        self.problem.id in s_,
                        f"O4_SERVED_EXCLUDED: unit {uid}'s scope {list(s_)} excludes the served "
                        f"id {self.problem.id!r} (declare served ids before TRAIN births)",
                    )
        if self.served:
            config = {
                "schedule": SCORER_V1,
                "job": teach_schedule.job,
                "projections": copy.deepcopy(projections),
            }
        else:
            config = {
                "schedule": [
                    [[[t.text, t.role, t.label] for t in episode] for episode in epoch]
                    for epoch in teach_schedule
                ],
                "projections": copy.deepcopy(projections),
            }
        if scope is not None:
            config["scope"] = copy.deepcopy(scope)
        if feed_law is not None:
            config["feed_law"] = copy.deepcopy(feed_law)
        if growth_fix is not None:
            config["growth_fix"] = copy.deepcopy(growth_fix)
        if pick_sets is not None:
            config["pick_sets"] = pick_sets
        config_source = json.dumps(config, sort_keys=True, separators=(",", ":"), allow_nan=False)
        bound_factory = copy.deepcopy(factory)
        if "engine_binding" in bound_factory:
            _need(
                bound_factory["engine_binding"] == config,
                "G9_ENGINE_CONFIG_DRIFT: frozen binding differs",
            )
        else:
            bound_factory["engine_binding"] = config
        from snn_data_lake.growth.feed_law import check_feed_law

        ledger = getattr(getattr(owner, "grower", None), "ledger", None)  # None: no unit ledger
        if feed_law is not None and ledger is not None:
            lifetime_batch = _pose_batch(ledger, self.problem.id, lifetime_batch)
        check_feed_law(
            feed_law,
            projections,
            owner.reservoir,
            self.problem.id,
            factory["seed"],
            batch=lifetime_batch,
        )
        # a problem learned again before its solve is posed again with the mark of that on it
        fields = {k: v for k, v in bound_factory.items() if k != "relearned"}
        posed_source({"op": "bind", "problem_id": self.problem.id, "factory": fields})
        with owner._r2_lock:
            _need(owner._r2_fault is None, "common all-learning latch is closed")
            # A14 freezes each OLD task's validation/future order before search.
            retention = (
                {}  # G3 (m) r3 R1: no retention sets on a served sitting (no held guard)
                if self.served
                else {
                    pid: RetentionSets.for_problem(tp.growth_problem(pid), actor.factory["seed"])
                    for pid, actor in owner._g9_actors.items()
                    if pid != self.problem.id
                }
            )
            if self.problem.id in owner._g9_actors:
                _need(
                    owner._g9_actors[self.problem.id].factory == bound_factory,
                    "G9_ENGINE_CONFIG_DRIFT: restored factory differs",
                )
                if pick_sets is not None:  # the door's bind asks this for a first pose
                    owner._g9_set_offer(self.problem.id)
            else:
                owner.bind_part_d_reader(bound_factory)
            self._o4_scope = copy.deepcopy(scope)
            self._engine_binding = {
                "owner": owner,
                "schedule": teach_schedule,
                "config": config_source,
                "sha256": hashlib.sha256(config_source.encode()).hexdigest(),
                "retention": retention,
            }

    def birth_extra(self, units):
        """G3 O4: the birth-row fields this pose stamps on `units` ({unit_id: {"scope": [...]}}): the
        owner plus every declared id not solved NOW (a scope never widens: a later birth after an id
        solves excludes it; earlier rows are never rewritten). A join_law_ordinal.v3 pose also stamps
        the law (the row then says how the unit delivers). None when the pose declares neither."""
        from snn_data_lake.growth.feed_law import JOIN_LAW_ORDINAL_V3

        law = json.loads(self._engine_binding["config"]).get("feed_law") or {}
        stamp = {"feed_law": law["name"]} if law.get("name") == JOIN_LAW_ORDINAL_V3 else {}
        scope = getattr(self, "_o4_scope", None)
        if scope is None:
            return {u.unit_id: dict(stamp) for u in units} if stamp else None
        actors = self._engine_binding["owner"]._g9_actors
        ids = {self.problem.id} | {
            p
            for p in (*scope["train"], *scope["served"])
            if p not in actors or actors[p].reader.solved is None
        }
        return {u.unit_id: {"scope": sorted(ids), **stamp} for u in units}

    def growth_fix(self):
        """The pose's growth_fix block, {} when it named none."""
        if not hasattr(self, "_engine_binding"):
            return {}
        return json.loads(self._engine_binding["config"]).get("growth_fix", {})

    def picks_sets(self):
        """The pose's `pick_sets`, None when it named none (G10 set grant)."""
        if not hasattr(self, "_engine_binding"):
            return None
        return json.loads(self._engine_binding["config"]).get("pick_sets")

    def picks_every_set(self):
        from snn_data_lake.readout.posed_problem import PICK_EVERY_SET

        return self.picks_sets() == PICK_EVERY_SET

    def sets_tried(self, ledger):
        """Refused unless each offered set's step failed on record, by the brain's own sets (G10)."""
        from snn_data_lake.growth.set_steps import check_tried

        sets = self._require_engine()[0]["owner"]._g9_set_offer(self.problem.id)
        check_tried(ledger, self.problem.id, sets, self.picks_every_set())

    def step_zero_real(self):
        """The checks of a set's attempt on one of the four without a set, just made (G10)."""
        from snn_data_lake.growth.set_steps import check_real

        binding, actor = self._require_engine()
        end, fit = self._cursor(binding["schedule"], actor)[0], self.growth_fix()["fit_epochs"]
        check_real(self, [], binding["schedule"][end - fit : end])

    def _require_engine(self):
        if not hasattr(self, "_engine_binding"):
            CanonicalGrowthAdapter.require_ready(self)
        binding = self._engine_binding
        owner = binding["owner"]
        if owner._r2_fault is not None or owner.brain._ixn is not self.learner:
            raise LedgerError("G9 common owner/latch binding is closed")
        if hashlib.sha256(binding["config"].encode()).hexdigest() != binding["sha256"]:
            raise LedgerError("G9_ENGINE_CONFIG_DRIFT: binding source changed")
        actor = self._registry(owner)[self.problem.id]
        if actor.factory.get("engine_binding") != json.loads(binding["config"]):
            raise LedgerError("G9_ENGINE_CONFIG_DRIFT: actual actor binding changed")
        return binding, actor

    # ---- posed trial fork, grower half (posed-trial-fork-DESIGN-1206.md r1; ticket rule D) ----
    #: posed commit order (dated amendment to one-grower-t6-fold-1205.md section 34, 2026-12-06):
    #: the bracket close carries the commit body and goes in FIRST; the grower's row follows
    TRIAL_CLOSE_FIRST = True

    def _registry(self, owner):
        """The actors a read or a write of this adapter goes to: the open trial's registry while
        THIS adapter's trial is open, else the committed one. A trial the door dropped (a raise
        inside a trial op) is never silently replaced by the committed actors."""
        mine = getattr(self, "_trial", None)
        if mine is None:
            return owner._g9_actors
        if owner._g9_trial is not mine:
            raise LedgerError("G9_TRIAL_LOST: this adapter's trial was dropped by the door")
        return mine["actors"]

    def _trial_open_here(self):
        return getattr(self, "_trial", None) is not None

    def trial_probe(self):
        """The door's copy check with nothing kept (refused at the pose, before any row)."""
        binding, _ = self._require_engine()
        binding["owner"]._g9_trial_probe(self.problem.id)

    def trial_open(self, carried=0):
        """Idempotent, as the arm fork: one trial from the first admit or attempt after a commit or
        a discard until the next. `carried`: how many units already spent it takes up again."""
        if self._trial_open_here():
            self._require_engine()  # a dropped trial raises here, never reopens silently
            return
        binding, _ = self._require_engine()
        owner, first = binding["owner"], 1
        if "floor" in self.growth_fix():  # (p) 14 point 5: until the first growth is spent
            spent = owner.grower.ledger.ledger(self.problem.id).spend_units
            first = 1 if spent > carried else FLOOR_UNITS // SHARED_BATCH
        owner._g9_trial_open(self.problem.id, first)
        self._trial = owner._g9_trial

    def between_batches(self):
        """Before a batch is drawn, no row of it written."""
        practice_rest(self._engine_binding["owner"], long=True)

    def trial_take_up(self, batches):
        """Practice in pieces, after a restart: the unfinished trial's batches go into a new trial as
        they were born. `batches`: their birth rows, one list for each, oldest first."""
        from snn_data_lake.gates.unit_label_gate import require_admissible
        from snn_data_lake.growth.grown_cascade import unit_from_birth_row

        self.trial_open(sum(map(len, batches)))
        for rows in batches:
            ticket = require_admissible(
                rows, resolve_problem=lambda p: p == self.problem.id, known_unit=lambda uid: False
            )
            self.admit([unit_from_birth_row(r) for r in rows], rows, ticket)
            practice_rest(self._engine_binding["owner"])

    def trial_fault(self):
        """None, or (side, why) as the door names it. A trial the door already dropped is a
        ("trial", ...) fault: the grower discards it and the problem stays as the door left it."""
        if not self._trial_open_here():
            return None
        owner = self._engine_binding["owner"]
        if owner._g9_trial is not self._trial:
            return ("trial", "the trial was dropped by the door (a raise inside a trial op)")
        return owner._g9_trial_fault()

    def holds_ticket(self, ticket):
        """Ticket rule D (A+B 2026-12-06 05:26Z): True only for THIS exact ticket, held by an admit
        inside THIS adapter's open trial (several tickets in a first growth of amendment (p) 14,
        one for each batch). The loop's amendment (e) check accepts it in place of a
        consumed ticket; it is consumed exactly once when the trial ends (the bracket's admit at
        commit, or `trial_discard`)."""
        held = getattr(self, "_held_ticket", None) or ()
        return any(
            h["ticket"] is ticket
            and self._trial_open_here()
            and h["trial"] is self._trial
            and self._engine_binding["owner"]._g9_trial is self._trial
            for h in held
        )

    def _settle_ticket(self):
        held, self._held_ticket = getattr(self, "_held_ticket", None), None
        for h in held or ():
            if not h["ticket"].consumed:
                h["ticket"].consume(h["rows"])

    def trial_commit(self, commit):
        """The door's bracket (open, tagged re-execution, masked check, close carrying `commit`,
        swap). `commit` is the grower's taught_commit row body. The held ticket is paid by the
        bracket's admit; a commit that leaves it unconsumed raises (the state is in: VOID)."""
        if not self._trial_open_here():
            raise LedgerError("G9_NO_TRIAL: no posed trial of this adapter is open")
        binding, _ = self._require_engine()
        held = getattr(self, "_held_ticket", None) or ()
        try:
            closed = binding["owner"]._g9_trial_commit(
                commit, tickets=tuple(h["ticket"] for h in held)
            )
        except BaseException:
            self._settle_ticket()  # a ticket never outlives its trial in memory (C, D)
            raise
        finally:
            self._trial = None
        self._held_ticket = None
        if not all(h["ticket"].consumed for h in held):
            raise LedgerError("G9_TICKET_HELD: the bracket committed without paying the ticket")
        return closed

    def trial_recheck(self):
        """Before a refusal is written: the engine repeats what the training core taught (WIRING-NOTE-r2)."""
        if self._trial_open_here():
            self._engine_binding["owner"]._g9_trial_recheck()

    def trial_discard(self):
        """The trial registry is dropped (nothing was journaled); a held ticket is consumed with
        the refused rows here, so it can never pay for another batch (ticket rule D)."""
        try:
            if self._trial_open_here():
                owner = self._engine_binding["owner"]
                if owner._g9_trial is self._trial:
                    owner._g9_trial_discard()  # raises when the trial edited a saved state
        finally:
            self._trial = None
            self._settle_ticket()

    def closed_commit(self, commit):
        """R-CLOSE-BODY: True iff a closed bracket of this problem carries exactly `commit`."""
        binding, _ = self._require_engine()
        return binding["owner"]._g9_closed_commit(self.problem.id, commit)

    def closed_commits(self):
        """Every closed bracket's commit body of this problem, in journal order (the grower writes
        a missing commit row from one at the next pose)."""
        binding, _ = self._require_engine()
        owner = binding["owner"]
        with owner._r2_lock:
            return [copy.deepcopy(c) for c in owner._g9_closed_commits.get(self.problem.id, ())]

    def crosses(self, unit, text):
        """THE crossing test of the grower's backstop on the posed path: does `unit` fire on `text`
        under held-read conditions (empty arrivals, the actor learner's tau), by the latency
        function `PosedActor.fires_on_taught` uses. The door's held-silence check is the warm one."""
        from snn_data_lake.growth.grown_code import latencies
        from snn_data_lake.readout import inseparable_problem as ip

        _, actor = self._require_engine()
        (t,) = latencies((unit,), ip.ranks(text), actor.reader.learner.tau, afferents={})
        return t is not None

    def crosses_lessons(self, unit, problem_id):
        """`crosses` for a memory unit, which no single text can judge: does it fire in any turn of any
        lesson the held problem was taught?"""
        actor = self._registry(self._require_engine()[0]["owner"])[problem_id]
        return bool(actor.fires_on_taught([unit]))

    @property
    def held_state(self):
        """What the grower's held reads read: this adapter, whose `held_items_of` goes through the
        open trial's registry when one is open (never `learner`, the chat learner)."""
        self._require_engine()
        return self

    def held_items_of(self, problem, seed):
        """A held problem's items read through this adapter's current registry: the open trial's
        copy when the problem is in the trial's slice (with the multi-problem port, every sharing
        actor), else the committed actor, which a trial can never write."""
        binding, _ = self._require_engine()
        owner = binding["owner"]
        actors = self._registry(owner)
        return held_items(
            owner, problem, seed, actors=actors if problem.id in actors else owner._g9_actors
        )

    def held_items_many(self, held, full):
        """`held_items_of` for `held` [(problem id, seed)] in one limited check, the groups of two answers
        in a second one (2026-12-29). Left out, and then read one by one in full: any other problem made of
        others, and one whose actor's own seed is another. {} where that check is off."""
        binding, _ = self._require_engine()
        owner = binding["owner"]
        if owner._g9_saved is None:
            return {}
        actors = {**owner._g9_actors, **self._registry(owner)}
        same = [p for p, seed in held if actors[p].factory["seed"] == seed]
        plain = [p for p in same if "composite" not in actors[p].factory]
        # a brain of groups alone (web facts) has its full reads too: the empty check counts them
        read = owner._g9_saved_outputs(actors, plain, full=full if plain else bool(full))
        groups = [p for p in same if p not in plain]
        # where the problems were read in full, so are the groups (rule (f))
        every = bool(full and owner._g9_saved.last["full"])
        heard = owner._g9_group_outputs(actors, groups, full=every, own=True)
        return {p: right for p, (_, right) in read.items()} | {
            p: tuple(
                answer == actors[p].newest_label(ep)
                for (answer, _), ep in zip(items, actors[p].first_round(), strict=True)
            )
            for p, items in heard.items()
        }

    def saved_reads(self, committed):
        """The limited check's full reads: after a commit, else before the problem's end is written."""
        owner = self._require_engine()[0]["owner"]
        (owner.saved_reads_committed if committed else owner.saved_reads_settle)()

    def as_held(self):
        """This (solved) problem as another posed problem holds it."""
        return held_problem(self.problem, self.seed)

    def _retention_read(self, pid, episode):
        """Learning OFF on actual old circuits; full caller snapshot is restored by A14.

        This transient read never appends a durable event that could survive the
        snapshot rollback. Labels remain solely in this judging consumer.
        """
        from snn_data_lake.readout.posed_problem import memory_key

        binding, _ = self._require_engine()
        actor = self._registry(binding["owner"])[pid]
        turns = []
        result = []
        for turn in episode:
            turns.append([turn.text, turn.role, None])
            answer = actor._effect(
                {
                    "op": "read",
                    "read_v": 2,
                    "problem_id": pid,
                    "turns": list(turns),
                    "shifted_label": None,
                    "neuron_mask": [True] * len(actor.reader.learner.neurons),
                    "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
                    "return_neutered": False,
                    **memory_key(actor.units, turns),
                },
                event_id=f"g9.retention.off:{actor.reads}",
            )
            if turn.role == "probe":
                last = turn is episode[-1]
                result.append((answer, actor.newest_label(episode) if last else turn.label))
        return tuple(result)

    def read_retention(self, problem_id, *, meter=None):
        """A14 select reads; the metered final read consumes durably, under the R2 lock."""
        binding, _ = self._require_engine()
        if meter is not None:
            from snn_data_lake.instruments.joint_mask_search import Meter, SelectionLeak
            from snn_data_lake.substrate.home import knowledge_path

            if type(meter) is not Meter or not meter.frozen:
                raise SelectionLeak("retention_final read before the winner was frozen")
            # Piece 4 / D-545, dated amendment 2026-11-17 to G3 A2: the one-shot final
            # read consumes ONE durable `retention_final` row {problem_id, winner,
            # consumed} on the one lake (P4b), keyed to THIS old task and the winner the
            # frozen Meter carries (the search's frozen winner, never a mask this adapter
            # mints). WRITE-AHEAD: the row is durably written BEFORE the read, so a crash
            # can spend a judgment unread but never yield two; every later read under the
            # same key -- same adapter, rebind or fresh process -- is refused BY THE
            # RECORD, not by this adapter's memory.
            # E2e review fix 1: the absent-check, the write-ahead append AND the read are
            # ONE critical section under the owner's R2 lock -- the engine's existing
            # lock that already guards g9 lake appends (`_g9_apply_source` folds and
            # appends inside it) -- so two in-process metered reads under one key cannot
            # both pass the absent-check and both consume (the check-then-write raced
            # outside any lock; free-threaded children make it reachable). E2f, both
            # reviewers: the lock is PER OWNER INSTANCE (Brain sets threading.RLock,
            # engine/brain.py), not per process -- it serializes readers bound to THIS
            # owner; the residual is TWO WRITERS OF ONE LAKE: two processes, or two
            # Brains in one process (POLICIES P4: one brain is not a process-wide
            # singleton; evidence/DESIGN-E2b.md 6.9 and GoalStore's single-writer precondition,
            # growth/learning_progress.py).
        with binding["owner"]._r2_lock:
            binding, _ = self._require_engine()
            if meter is not None:
                winner = tuple(meter.winner)
                # G9LIVE (D-558): the OWNER lends a path-free handle (Brain.lend_goal_handle) over
                # its one owner-mode store; the absent-check and the write-ahead go through it,
                # inside this lock. No handle (a hand-forged binding): READ-ONLY and fail-closed
                # through a Ledger on knowledge_path() (refused on a live home, never appends).
                lend = getattr(binding["owner"], "lend_goal_handle", None)
                if lend is None:
                    rows = Ledger(knowledge_path(), BudgetValues(52, None)).events()
                else:
                    handle = lend()
                    rows = handle.events()
                if any(
                    row.get("kind") == "retention_final"
                    and row.get("problem_id") == problem_id
                    and tuple(row.get("winner") or ()) == winner
                    for row in rows
                ):
                    raise LedgerError(
                        "G9_RETENTION_FINAL_CONSUMED: a durable retention_final row "
                        "for this old task and the frozen winner already exists; the "
                        "one-shot final read was consumed"
                    )
                if lend is None:
                    raise LedgerError(
                        "G9_NO_GOAL_HANDLE: the owner lends no goal handle; a "
                        "retention_final row cannot be written"
                    )
                # A RuntimeError("G9_OWNER_STORE_TORN ...") (a foreign writer's in-flight frame)
                # PROPAGATES under its own name, not as a LedgerError. For THIS task the write-ahead
                # was refused: nothing appended, nothing read. It is NOT a promise of a safe retry:
                # JointMaskSearch's judge sets _judged before its old-task loop, so a retry raises
                # SelectionLeak and an earlier task's row is already consumed (the judgment is
                # spent; fail-closed). No retry loop here; the arbitration row is the fix.
                handle.record_event(
                    {
                        "kind": "retention_final",
                        "problem_id": problem_id,
                        "winner": list(winner),
                        "consumed": True,
                    }
                )
            actor = self._registry(binding["owner"])[problem_id]
            sets = binding["retention"][problem_id]
            owner = binding["owner"]

            def closing(fn):
                # An unjournaled read relies on COMPLETE restoration. A snapshot/restore
                # failure leaves the old actor in an unknown state, so it closes the SAME
                # R2 all-learning latch (checkpoints and effects refuse) and propagates.
                def run(*a):
                    try:
                        return fn(*a)
                    except BaseException as exc:
                        owner._r2_close("g9_retention_snapshot_restore", exc)
                        raise

                return run

            args = {
                "snapshot": closing(actor.snapshot),
                "restore": closing(actor.rollback),
                "read_off": lambda episode: self._retention_read(problem_id, episode),
            }
            read = sets.read_select(**args) if meter is None else sets.read_final(meter, **args)
            # Flat (answer, label) pairs: the A14 verdict consumer (retention_feasible below,
            # and the E2c G6 carrier) counts correct old-task reads; the per-episode grouping
            # of RetentionSets._read carries no verdict, and no existing pin nests it.
            return tuple(pair for episode in read for pair in episode)

    def retention_feasible(self, problem_id, *, before, f_bound=0):
        """A14/C11: the old task's select read consumed as one retention_ok verdict."""
        after = sum(answer == label for answer, label in self.read_retention(problem_id))
        return retention_ok(before, after, f_bound)

    def grown_source(self, ledger):
        """A fresh independent draw of trace-trained candidates from the frozen items. Unit ids are
        minted at draw time past every unit ever born in `ledger`'s lake, and each candidate's stream
        is keyed by its ordinal among THIS problem's candidates (G9 R-KEY-UNIQUE): a second source on
        one lake shares no id and no stream with the first; other problems' births move no draw."""
        from snn_data_lake.growth.grown_code import GrownUnit
        from snn_data_lake.readout.interaction_learning import text_features

        learner = self.learner
        items = []
        for text, label in zip(self._texts, self._labels, strict=True):
            ranks = tuple(learner.encode(text_features(text, learner.n_in)))
            drives = [learner._drive(n, list(ranks)) for n in learner.neurons]
            onehot = [1.0 if c == label else 0.0 for c in learner.responses]
            items.append((ranks, onehot, label_probabilities(drives)))
        responses = (0.0,) * len(learner.responses)
        pid = self.problem.id
        counter = ordinal = 0
        column = self.growth_fix().get("source")

        def source(count):
            """One draw; ids continue past the lake's births, stream ordinals past the problem's."""
            nonlocal counter, ordinal
            # ponytail: a batch drawn but refused before its birth rows leaves no row, so a NEW source
            # at the same seed re-mints its ids and redraws its candidates (this source's own counters
            # still advance); a journaled draw counter is the upgrade if a carried lake needs it
            counter = max(counter, ledger.next_unit_id())
            ordinal = max(ordinal, sum(r["problem_id"] == pid for r in ledger.units()))
            if column is not None:  # G3 growth fix 2
                texts, labels, batch = self._texts, self._labels, column_batch
                if column in MEMORY_SOURCES:
                    texts, labels, batch = *self._taught_episodes(), memory_batch
                units, evals = batch(
                    *(texts, labels, self.seed, pid, ordinal, int(count), column),
                    len(responses),
                    first_id=counter,
                )
                counter += len(units)
                ordinal += len(units)
                return units, evals
            units = []
            for i in range(int(count)):
                # a string stream key: no draw can land on a registered integer seed (the old
                # `self.seed + counter` block check is moot; self.seed is checked at __init__)
                key = candidate_stream_key(self.seed, pid, ordinal)
                row = trace_train([0.1] * learner.n_in, 1.0, 12, 8.0, items, 0.05, 20, seed=key)
                # the pre-registered batch shape: exactly one inhibitory unit, the LAST,
                # for EVERY count >= 1 -- a single-unit draw is its own last unit (3.4)
                sign = 1 if i < count - 1 else -1
                units.append(GrownUnit(counter, row, 1.0, 12, sign, responses))
                counter += 1
                ordinal += 1
            return units, len(units) * len(items) * 20  # candidates x items x epochs of search

        return source

    def twin_source(self, ledger, labels, units):
        """G10's shuffled twin (prereg 13a): `grown_source` on the taught texts with `labels` ({text: label},
        the problem's own labels dealt anew) in place of the true ones, and at most `units` births. Past
        them it has no batch to give, which ends the run."""
        if set(labels) != set(self._texts) or sorted(labels.values()) != sorted(self._labels):
            raise ValueError("a twin's labels are the problem's own, dealt anew over its texts")
        self._labels = tuple(labels[text] for text in self._texts)
        draw, pid = self.grown_source(ledger), self.problem.id

        def source(count):
            born = sum(r["problem_id"] == pid for r in ledger.units())
            return draw(count) if born + count <= units else []

        return source

    def diagnose(self, band_margin=False):
        """The certificate on the code the learner READS (dated 2026-12-05, A+B): the taught items, plus
        the grown segment and its return queue taken from the learner's OWN context by the reader's own
        parse -- one queue, never a second copy. With no grown unit in the context it is the frozen code
        alone, and the row says which licence it carries."""
        from snn_data_lake.growth import capacity_certificate
        from snn_data_lake.readout.posed_problem import _chat_context

        if hasattr(self, "_engine_binding"):
            # gate 10 (design r1): a BOUND adapter certifies the code the posed read uses -- the
            # actor's reader learner, every driving unit -- never the chat learner (finding 2026-12-06)
            _, actor = self._require_engine()
            # the read's own neutering (A 02:29Z): the event's value, as `_effect` stored it
            read = actor.posed_keys(self._episodes)
            self.last_diagnosis = capacity_certificate.diagnose_posed(
                actor.reader.learner,
                read["keys"],
                read["turns"],
                self._labels,
                units=tuple(actor.units),
                digests=read["digests"],
                arm=actor.reader.arm,  # branch K r1 (A+B 2026-12-07 05:20Z): the arm's cone
                # POSED-READER RULE row (Q6): the marker selects the label-signed cone
                reader_teach=actor.factory.get("reader_teach"),
                # the bound loop teaches with every neuron free (its teach rows below), so C is exact
                teach_mask=[True] * len(actor.reader.learner.neurons),
            )
            self.last_diagnosis.log["licence"] = POSED_LICENCE
            return _cone_kind_to_loop(self.last_diagnosis)
        units, afferents = (), None
        if self.learner._g9_context is not None:
            context, units, afferents = _chat_context(self.learner)
            if context["problem_id"] != self.problem.id:
                raise LedgerError(
                    f"problem {self.problem.id!r}: the learner's context holds "
                    f"{context['problem_id']!r}'s segment"
                )
        self.last_diagnosis = capacity_certificate.diagnose(
            self.learner,
            self._texts,  # the TAUGHT items (teach epoch 1), never validation items
            self._labels,
            history_texts=None,
            units=tuple(units),
            # the band stop's read (band-keyed-stop DESIGN section 2); the bound posed path above
            # computes none, so a band loop reads BAND_UNREAD there (owed row)
            **({"band_margin": True} if band_margin else {}),
            # no context: the call the frozen-only door made, argument for argument. With one, the
            # reader's span is built on the pre-frozen teach schedule's items (reviewer B)
            **(
                {}
                if afferents is None
                else {"afferents": afferents, "taught": (self._texts, self._labels)}
            ),
        )
        self.last_diagnosis.log["licence"] = GROWN_LICENCE if units else FROZEN_ONLY_LICENCE
        return self.last_diagnosis.kind

    def diagnosis_reason(self):
        """The last diagnosis's own reason (its log's `why`), or None: the terminal row carries it
        (A+B 2026-12-06, same form as ArmLearner.diagnosis_reason)."""
        d = self.last_diagnosis
        return None if d is None else (d.log or {}).get("why")

    def evidence(self):
        import copy

        diagnosis = self.last_diagnosis
        if diagnosis is None:
            raise LedgerError("canonical diagnosis evidence is absent")
        witness = None
        if diagnosis.witness is not None:
            witness = {
                "path": diagnosis.witness.path,
                "lam": [
                    [item, competitor, value.numerator, value.denominator]
                    for (item, competitor), value in sorted(diagnosis.witness.lam.items())
                ],
            }
        separator = None
        if diagnosis.separator is not None:
            separator = {
                "weights": [list(row) for row in diagnosis.separator.weights],
                "reads": list(diagnosis.separator.reads),
            }
        return {
            "kind": diagnosis.kind,
            "k": diagnosis.k,
            "k_history": diagnosis.k_history,
            "log": copy.deepcopy(diagnosis.log),
            "witness": witness,
            "separator": separator,
            "scope": (
                "canonical-frozen-code-only"
                if diagnosis.log.get("licence") != GROWN_LICENCE
                else "canonical-frozen-plus-grown-segment"
            ),
            "licence": diagnosis.log.get("licence", FROZEN_ONLY_LICENCE),
            "missing": list(CanonicalGrowthAdapter.readiness(self)),
        }

    def readiness(self, *, ledger=None, sequence=False):
        """G3 2.6/2.8: first-problem budget is ready; SEQUENCE requires beta.

        E2d (2026-11-17): the four readiness pieces are BUILT (retention_select's
        verdict, the grown-source/admission binding, the G6 carrier, the durable
        final read), so a bound and validated adapter reports NOTHING missing; an
        unbound adapter still names every missing piece, and a positive-spend
        baseline still requires beta even when a caller omits the sequence flag.
        """
        from snn_data_lake.readout import taught_problems as tp

        flat = ledger is not None and ledger.flat_first()  # amendment (n): beta never enters
        needs_beta = not flat and (
            sequence or (ledger is not None and ledger._positive_solve_exists())
        )
        beta = tp.BETA if ledger is None or ledger.values.beta is None else ledger.values.beta
        missing = CanonicalGrowthAdapter._MISSING
        if hasattr(self, "_engine_binding"):
            self._require_engine()
            # The refusal surface stays where it was: a drifted binding or a closed
            # latch is refused inside _require_engine (this call), and every remaining
            # debt (beta below, the record-backed final read at its own site) fires
            # at its own site -- never a false readiness claim.
            missing = ()
        if needs_beta and beta is None:
            missing += ("source-owned BETA baseline",)
        return missing

    def require_ready(self, *, ledger=None, sequence=False):
        """Raise G9_A_UNREADY naming exactly what is missing; pass an adapter missing nothing."""
        missing = CanonicalGrowthAdapter.readiness(self, ledger=ledger, sequence=sequence)
        if not missing:
            return None
        raise LedgerError("G9_A_UNREADY: " + ", ".join(missing))

    @property
    def segment(self):
        _, actor = self._require_engine()
        return tuple(actor.segment_units())  # the actor's own segment (= all, flag off)

    def admit(self, units, labels, ticket):
        """G3/G7: actual ticket and durable births precede actor installation."""
        from snn_data_lake.readout.posed_problem import _need, unit_rows

        binding, actor = self._require_engine()
        owner = binding["owner"]
        with owner._r2_lock:
            binding, actor = self._require_engine()
            config = json.loads(binding["config"])
            if config.get("feed_law") is not None:
                from snn_data_lake.growth.feed_law import check_law_pool

                check_law_pool(config["feed_law"], owner.reservoir)
            new = tuple(sorted(units, key=lambda u: u.unit_id))
            _need(
                new
                and len(new) == len(labels)
                and {r["unit_id"] for r in labels} == {u.unit_id for u in new},
                "exact actual G7 batch identities required",
            )
            complete = tuple((*actor.segment_units(), *new))
            born = owner._g9_birth_records()
            _need(
                all(u.unit_id in born for u in complete),
                "G9_DURABLE_BIRTH_REQUIRED: birth before actor installation",
            )
            births = [born[u.unit_id] for u in complete]
            _need(
                all(r["problem_id"] == self.problem.id for r in births),
                "different posing birth owner",
            )
            feed = copy.deepcopy(actor.segment_feed())
            attachments = copy.deepcopy(actor.factory["attachments"])
            # projections are frozen before any id is minted, so they are keyed by the unit's ORDINAL
            # among this problem's immortal births (0 = its first), not by its lake-unique id
            order = sorted(i for i, r in born.items() if r["problem_id"] == self.problem.id)
            for unit in new:
                entry = config["projections"].get(str(order.index(unit.unit_id)))
                _need(entry is not None, "G9_PROJECTION_REQUIRED: source-owned column absent")
                for row, weight in zip(feed, entry["feed"], strict=True):
                    row.append(weight)
                attachments += [
                    {**row, "target": unit.unit_id, "receipt": binding["sha256"]}
                    for row in entry["return"]
                ]
            if not self._trial_open_here():
                owner._g9_apply_source(
                    {
                        "op": "admit",
                        "problem_id": self.problem.id,
                        "units": unit_rows(complete),
                        "birth_rows": births,
                        "w_feed": feed,
                        "attachments": attachments,
                    },
                    ticket=ticket,
                )
                return
            # ticket rule D (A+B 2026-12-06 05:26Z): one held ticket at a time, keyed to this trial.
            # Amendment (p) 14 point 5: a first growth holds one for each of its batches
            held = getattr(self, "_held_ticket", None) or []
            _need(
                len(held) < self._trial["admissions"],
                "G9_TICKET_HELD: a second admit while this trial holds a ticket",
            )
            owner._g9_trial_apply(
                {
                    "op": "admit",
                    "problem_id": self.problem.id,
                    "units": unit_rows(complete),
                    "birth_rows": births,
                    "w_feed": feed,
                    "attachments": attachments,
                },
                ticket=ticket,
            )
            new_ids = {u.unit_id for u in new}
            rows = [r for r in births if r["unit_id"] in new_ids]
            self._held_ticket = [*held, {"ticket": ticket, "trial": self._trial, "rows": rows}]

    def on_solved(self):
        """R1: the loop's solve, told to the posed side as one journaled event (`emit_solved`)."""
        binding, _ = self._require_engine()
        with binding["owner"]._r2_lock:
            return emit_solved(binding["owner"], self.problem.id)

    def held_read(self):
        """The posed solve snapshot's read (A+B 2026-12-06 02:53Z; `Grower._solve_snapshot`): one
        bool per taught episode of the problem's first teach epoch, learning off, through
        `PosedActor.read_held` (cold: the return context is reset first, as every judged read under
        H). The same read as `held_items` on the live reservoir's fork."""
        return self.held_items()

    def held_digest(self):
        """The bound actor's retention digest (`posed_problem.retention_digest`, SRC DIGEST ROW
        A+B 2026-12-07 07:49Z Q3): held_out.v1 on a port actor, else `PosedActor.held_digest`."""
        from snn_data_lake.readout.posed_problem import retention_digest

        binding, _ = self._require_engine()
        return retention_digest(binding["owner"], self.problem.id)

    def held_items(self, *, pool=None, left_units=()):
        """R4: this problem's held items, read through `pool` (None = the live reservoir)."""
        binding, _ = self._require_engine()
        owner = binding["owner"]
        return held_items(
            owner,
            self.problem,
            self.seed,
            pool=pool,
            left_units=left_units,
            actors=self._registry(owner),
        )

    @staticmethod
    def _cursor(schedule, actor):
        """(whole epochs taught, lessons taught of the next one)."""
        completed, offset = 0, actor.teaches
        while completed < len(schedule) and offset >= len(schedule[completed]):
            offset -= len(schedule[completed])
            completed += 1
        return completed, offset

    def lessons_left(self, epochs):
        """Whether the bound schedule holds one more attempt of `epochs`."""
        binding, actor = self._require_engine()
        return self._cursor(binding["schedule"], actor)[0] + epochs <= len(binding["schedule"])

    def epochs_due(self, attempts, fit):
        """(p) 9: the epochs that finish the next attempt, after `attempts` recorded ones of `fit` epochs
        each. `fit` for an attempt not begun (`attempt` skips the lessons a cut epoch had), 0 when every
        lesson was taught and only the exam and its row are missing."""
        binding, actor = self._require_engine()
        due = (attempts + 1) * fit - self._cursor(binding["schedule"], actor)[0]
        if not 0 <= due <= fit:
            raise LedgerError(f"SHARED_LESSONS: {attempts} attempts on record, {due} epochs due")
        return due

    def _engine_repeats(self, core):
        """Whether the engine does this attempt's lessons and exam again: a level's fourth; under v3
        every later one too, and all of them when checked."""
        before = len(self._engine_binding["owner"].grower.ledger._level_rights(self.problem.id))
        return before == 3 or core in CORE_V3 and (before > 3 or core.endswith(".checked"))

    def attempt(self, epochs, lessons=None):
        """Resume the durable teaching cursor; never redraw an epoch after restart. `lessons`: these epochs
        in the place of the bound schedule's, in a trial (G10's steps)."""
        from snn_data_lake.readout import taught_problems as tp

        binding, actor = self._require_engine()
        with binding["owner"]._r2_lock:
            binding, actor = self._require_engine()
            exam = self.growth_fix().get("check") in EXAMS
            if type(epochs) is not int or epochs < (0 if exam else 1):
                raise LedgerError("attempt needs a positive exact epoch count")
            schedule = binding["schedule"]
            completed, offset = self._cursor(schedule, actor)
            if completed + epochs > len(schedule):
                raise LedgerError("attempt would redraw or exceed its pre-frozen teaching schedule")
            owner, trial = binding["owner"], self._trial_open_here()
            taught = actor.teaches
            note = None if self.lesson_notes is None else self.lesson_notes()
            quiet, heard = "quiet" in self.growth_fix(), None
            due, by = schedule[completed : completed + epochs], self.growth_fix().get("core")
            if lessons is not None:
                if not trial or offset or by is not None or len(lessons) != epochs:
                    raise LedgerError("SET_LESSONS: one whole fit in a trial, taught by the engine")
                self._only_taught(lessons)
                due = lessons
            core = by
            if by is not None:  # WIRING-NOTE-r2: v1 trials only; the row names who taught
                rest = [e for epoch in due for e in epoch][offset:]
                why, repeated = "a live attempt", False
                if trial and rest:
                    v3 = by in CORE_V3
                    why = owner._g9_trial_core(
                        [self._trial_lesson(actor, e) for e in rest],
                        not v3 or self._engine_repeats(by),
                    )
                    repeated = v3 and why is None and "core_commits" not in owner._g9_trial
                elif by != "many_brains.v1" and (
                    offset or epochs != self.growth_fix()["fit_epochs"] or completed % epochs
                ):
                    why = "a cut attempt"
                elif by != "many_brains.v1":
                    why, repeated = owner._g9_live_core(
                        [self._trial_lesson(actor, e) for e in rest], self._engine_repeats(by)
                    )
                if why is None:
                    due, by = (), f"{by}, cpu" + ", repeated by the engine" * repeated
                    if note is not None:
                        note(taught + len(rest))
                else:
                    by = f"engine: {why}"
            back, lessons_right = self.problem.kind == "back", ([], [])
            for epoch in due:
                lessons_right = ([], [])  # "back": this epoch's first texts, its second ones
                if quiet:  # amendment (p) 13
                    _, actor = self._require_engine()
                    before, heard = heard, actor.hearing()
                    if left := actor.rest_due():
                        if before not in (None, heard):  # None: a start at the quiet epoch's end
                            raise LedgerError("QUIET_MOVED: a quiet epoch changed what is heard")
                        rest = {"op": "rest", "problem_id": self.problem.id, "lessons": left}
                        (owner._g9_trial_apply if trial else owner._g9_apply_source)(rest)
                        break
                for episode in epoch[offset:]:
                    if back and taught % 2 == 0 and not trial:
                        # a pair begins with no older answer under way, as it does when it is judged
                        owner._g9_apply_source({"op": "reset", "problem_id": self.problem.id})
                    if trial:  # the trial door: the trial registry only, nothing journaled
                        owner._g9_trial_apply(self._trial_lesson(actor, episode))
                    else:
                        said = owner.learn_part_d_episode(
                            self.problem.id,
                            episode,
                            neuron_mask=[True] * len(actor.reader.learner.neurons),
                            return_mask=actor.open_rows(),
                            return_neutered=False,
                        )
                        if back:
                            lessons_right[taught % 2].append(said == episode[-1].label)
                    taught += 1
                    if note is not None:
                        note(taught)
                offset = 0
            if trial:  # ruling 4D as amended: the lessons edited no solved problem's saved state
                owner._g9_trial_check_states()
            if exam:
                self.last_check = self.exam()
                if by is not None:
                    self.last_check["taught_by"] = by
                if core in ("many_brains.v2", *CORE_V3):
                    _, actor = self._require_engine()
                    self.last_check["clipped"] = actor.reader.learner._g9_reader_clipped
                if quiet:
                    _, actor = self._require_engine()
                    fit = sum(map(len, schedule[: self.growth_fix()["fit_epochs"]]))
                    self.last_check["epochs"] = actor.quiet_epochs(actor.teaches - fit)
                return not self.last_check["wrong"]

            if self.problem.kind == "back":  # judged in pairs: a text alone has no right answer
                if trial:
                    raise LedgerError("BACK_TRIAL: a pair is not read in a trial")
                pairs = held_items(owner, self.problem, self.seed)
                # report only: the last epoch's answers, each given after its own step, as [right, of].
                # A stop inside that epoch leaves the lessons before it out.
                self.last_check = {
                    "pairs": [sum(pairs), len(pairs)],
                    "lessons": [[sum(r), len(r)] for r in lessons_right],
                }
                return all(pairs)

            def read(episode):
                if self.problem.id in MEMORY_GROWTH_PROBLEMS and episode[-1].role != "probe":
                    return None  # its answer would go unread: the probe's read holds every turn
                if trial:
                    return owner._g9_trial_apply(
                        {
                            "op": "read",
                            "read_v": 2,
                            "problem_id": self.problem.id,
                            "turns": [[t.text, t.role, t.label] for t in episode],
                            "shifted_label": None,
                            "neuron_mask": [True] * len(actor.reader.learner.neurons),
                            "return_mask": [True]
                            * (0 if actor.port is None else len(actor.port.rows)),
                            "return_neutered": False,
                        }
                    )
                return owner.read_part_d_episode(
                    self.problem.id,
                    episode,
                    neuron_mask=[True] * len(actor.reader.learner.neurons),
                    return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
                    return_neutered=False,
                )

            reads = tp.read_split(self.problem, self.seed, "validation", read)
            right = tp.solved(self.problem, self.seed, "validation", reads)
            if "check" not in self.growth_fix():
                return right
            refits = self.four_refits(schedule[completed : completed + epochs]) if right else None
            self.last_check = {"validation": right, "refits": refits}
            return right and sum(refits) == len(self._texts)

    def _trial_lesson(self, actor, episode):
        return {
            "op": "teach",
            "problem_id": self.problem.id,
            "turns": [[t.text, t.role, t.label] for t in episode],
            "shifted_label": None,
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": actor.open_rows(),
            "return_neutered": False,
        }

    def exam(self):
        """exam.v1, exam.v2: this reader's answer to every text of the exam, once, learning off, each from a
        reset state. No event, no journal row. Returns the exam's size and each wrong answer as [text,
        answer, label], under exam.v2 with its name."""
        from snn_data_lake.readout import taught_problems as tp

        binding, _ = self._require_engine()
        owner = binding["owner"]
        with owner._r2_lock:
            _, actor = self._require_engine()
            check = self.growth_fix()["check"]
            items, wrong, asked = tp.exam_items(self.problem, self.seed, check), [], []
            said, read = None, {}
            ids = actor.reader.learner._replay_ids
            kept = list(ids)
            if self._trial_open_here():
                # a trial's lessons have no event id yet, and a held read's rollback takes only real
                # ids or None; a read with learning off draws nothing from the ring
                ids[:] = [None if str(e).startswith("trial:") else e for e in ids]
            try:
                if (core := self.growth_fix().get("core")) in CORE_V3:  # the core reads the exam
                    texts = [tp.combo_text(self.problem.family, item) for item in items]
                    if whole := self._engine_repeats(core):
                        again = texts
                    else:  # the last and some more, others after each attempt
                        draw = random.Random(f"{self.seed}:{self.problem.id}:{actor.teaches}")
                        again = (
                            draw.sample(texts[:-1], min(CORE_EXAM_TEXTS, len(texts)) - 1)
                            + texts[-1:]
                        )
                    said, why = binding["owner"]._g9_core_exam(actor, texts, again)
                    by = f"{core}, cpu" + ", repeated by the engine" * whole
                    read = {"read_by": by if why is None else f"engine: {why}"}
                for item in items:
                    text = tp.combo_text(self.problem.family, item)
                    answer = said[text] if said else actor.read_held([[text, "probe", None]])
                    asked.append(text)
                    label = self.problem.label(self.seed, item)
                    if answer != label:
                        wrong.append([text, answer, label])
                    practice_rest(owner)
            finally:
                ids[:] = kept
        rule = {"rule": check} if check == "exam.v2" else {}
        if self.picks_sets():
            rule["texts"] = hashlib.sha256(json.dumps(asked).encode()).hexdigest()
        return {"exam": len(items), "wrong": wrong, **rule, **read}

    def _only_taught(self, epochs, folds=()):
        texts = {t.text for epoch in epochs for episode in epoch for t in episode}.union(*folds)
        if not texts <= set(self._texts):
            raise LedgerError(f"SET_UNTAUGHT_TEXT: {sorted(texts - set(self._texts))[:3]}")

    def _twin(self, given=None):
        """A scratch copy of this actor from its start weights, with the units and pool as they are, and
        with the sets `given` ({problem: unit ids}) on its lists."""
        from snn_data_lake.readout.posed_problem import GrownPopulation, PosedActor, granted_scopes

        binding, actor = self._require_engine()
        owner, population = binding["owner"], None
        if actor.shared:
            population = GrownPopulation.from_state(actor.population.state())
            for ids in (given or {}).values():
                grant = {"problem_id": self.problem.id, "unit_ids": ids}
                population.scopes = granted_scopes(population.scopes, grant)
        return PosedActor(
            copy.deepcopy(actor.factory),
            owner._g9_birth_records(),
            owner._reservoir_of,
            population,
            attach=actor.shared,
        )

    def lines_with(self, given):
        """(the reader lines each taught text drives with the sets `given`, one row a text, its labels)."""
        import numpy as np

        from snn_data_lake.readout.posed_problem import reservoir_fork

        twin, rows = self._twin(given), []
        for text in self._texts:
            pool = reservoir_fork(twin.reader.reservoir_of())
            turn = [(text, "probe", None)]
            rows.append(twin._turn_features(pool, turn, twin.reader.learner.tau, {})[0])
            practice_rest(self._engine_binding["owner"])
        return np.array(rows, float), list(self._labels)

    def four_refits(self, epochs, folds=None, given=None):
        """G3 growth fix 4: for each of `folds` (None: `taught_problems.check_folds`), a scratch copy of this actor
        from its start weights, with the units and pool as they are, is taught `epochs` without the
        fold's texts and read on them. Returns the right answers per fold. No event, no journal row;
        only taught texts are read. `given`: sets this copy hears (G10's ranking)."""
        from snn_data_lake.readout import taught_problems as tp

        if given is not None:
            self._only_taught(epochs, folds)
        right = []
        truth = dict(zip(self._texts, self._labels, strict=True))
        for fold in tp.check_folds(self.problem, self.seed) if folds is None else folds:
            twin = self._twin(given)
            masks = {
                "neuron_mask": [True] * len(twin.reader.learner.neurons),
                "return_mask": twin.open_rows(),
                "return_neutered": False,
            }
            for n, epoch in enumerate(epochs):
                for i, episode in enumerate(epoch):
                    if episode[-1].text in fold:
                        continue
                    value = {
                        "op": "teach",
                        "problem_id": self.problem.id,
                        "turns": [[t.text, t.role, t.label] for t in episode],
                        "shifted_label": None,
                        **masks,
                    }
                    twin.effect(value, event_id=f"{n}-{i}")
                    practice_rest(self._engine_binding["owner"])
            right.append(0)
            for t in sorted(fold):
                right[-1] += twin.read_held([[t, "probe", None]]) == truth[t]
                practice_rest(self._engine_binding["owner"])
        return right


class GeneratedGrowthAdapter(CanonicalGrowthAdapter):
    """G3 amendment (l), 2026-12-15 (A+B): the canonical adapter for an (l)-admitted GENERATED problem. Only the
    identity check differs (`taught_problems.growth_refusal`: an (l) family, served in the committed table,
    scoreable, C16g PASS on this table); every other construction check is inherited unchanged, the complete
    item set and `seed_block` included. ACCEPTANCE IS NOT SOLVABILITY."""

    @staticmethod
    def _identity_check(problem):
        from snn_data_lake.readout import problem_generator_pure as pg
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or problem.kind != "gen":
            raise ValueError("a generated problem required")
        why = tp.growth_refusal(problem.id)
        if why is None and problem.id in tp.PROBLEMS:
            why = "a registered id on a generated object"
        if why is None and not tp.is_growth_problem(problem):
            why = "the object differs from pg.problem(id) (a custom factory)"
        if why is not None:
            raise ValueError(f"(l)-admitted generated problem required: {why}")
        return pg.problem(problem.id)  # fresh: a later change to the caller's object is never read


#: G3 growth confirmation (2026-12-23, reviewers A and B): its problems, a CLOSED list of its own
CONFIRM_PROBLEMS = ("gc.m1", "gc.u", "gc.easy", "gc.m1x6")


class ConfirmGrowthAdapter(CanonicalGrowthAdapter):
    """The canonical adapter for a CONFIRM_PROBLEMS object; only the identity check differs."""

    @staticmethod
    def _identity_check(problem):
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or not any(
            problem is tp.PROBLEMS[pid] for pid in CONFIRM_PROBLEMS
        ):
            raise ValueError(f"growth confirmation problem required: one of {CONFIRM_PROBLEMS}")
        return problem


class ExamGrowthAdapter(CanonicalGrowthAdapter):
    """The canonical adapter for the problems posed under exam.v1, `taught_problems.EXAM_PROBLEMS`, a
    closed list; only the identity check differs."""

    @staticmethod
    def _identity_check(problem):
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or tp.EXAM_PROBLEMS.get(problem.id) is not problem:
            raise ValueError(f"exam.v1 problem required, gf or gs: {problem.id!r}")
        return problem


class MemoryGrowthAdapter(CanonicalGrowthAdapter):
    """The canonical adapter for a MEMORY_GROWTH_PROBLEMS object. An item is named by its whole episode (its
    last turn alone is the same text under both labels), and the source reads episodes already taught."""

    @staticmethod
    def _identity_check(problem):
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or not any(
            problem is tp.resolve(pid) for pid in MEMORY_GROWTH_PROBLEMS
        ):
            raise ValueError(f"memory problem required: one of {MEMORY_GROWTH_PROBLEMS}")
        return problem

    @staticmethod
    def _item_text(reader, episode):
        return " ".join(t.text for t in episode)

    def _taught_episodes(self):
        """The first MEMORY_TAUGHT episodes this problem was taught, as (text, role) turns, and their labels."""
        binding, actor = self._require_engine()
        lessons = [e for epoch in binding["schedule"] for e in epoch]
        taught = lessons[: min(actor.teaches, MEMORY_TAUGHT)]
        if not taught:
            raise LedgerError(f"MEMORY_UNTAUGHT: {self.problem.id!r}: no lesson to read yet")
        return [[(t.text, t.role) for t in e] for e in taught], [e[-1].label for e in taught]


class BackGrowthAdapter(CanonicalGrowthAdapter):
    """The canonical adapter for `taught_problems.BACK_PROBLEMS`, a closed list. Its taught items are lessons,
    not texts: a second text stands under both labels, so the source gets all 16 lessons of an epoch."""

    @staticmethod
    def _identity_check(problem):
        from snn_data_lake.readout import taught_problems as tp

        if type(problem) is not tp.Problem or tp.BACK_PROBLEMS.get(problem.id) is not problem:
            raise ValueError(f"a problem read in pairs is required: {problem.id!r}")
        return problem

    @staticmethod
    def _whole_set(problem, seed, texts):
        pairs = [tuple(e[-1].text for e in problem.pair(i)) for i in problem.items(seed, "teach")]
        return sorted(zip(texts[::2], texts[1::2], strict=True)) == sorted(pairs)


@dataclass(frozen=True)
class ScorerSchedule:
    """G3 (m): a sealed sitting's schedule. `job` is the driver's HMAC job digest (64 hex, self-declared
    by argv; the driver checks it); `n_codes` the served family's item count; `feed` the scorer's pull
    side: `pull()` -> ("teach", turns) | ("read", turns) | ("closed", why), `reply(answer)`."""

    job: str
    n_codes: int
    feed: object


class ServedGrowthAdapter(GeneratedGrowthAdapter):
    """G3 amendment (m) r2-r4 (A and B confirm with changes): the generated adapter on a sealed sitting.
    Its items come ONLY from the wire (the served teach turns of this sitting); one attempt is one served
    teach epoch, every teach episode answered by the posed read BEFORE it is taught, solved iff every
    answer matched its served label (not G2's predicate); no draw before one full served epoch."""

    served = True

    def __init__(self, learner, problem, *, seed, schedule, allowed_block=SEED_BLOCK):
        from snn_data_lake.readout import problem_generator_pure as pg
        from snn_data_lake.readout.posed_problem import SERVED_N_CODES

        if type(schedule) is not ScorerSchedule:
            raise ValueError("SERVED: a ScorerSchedule required")
        if type(schedule.job) is not str or re.fullmatch(r"[0-9a-f]{64}", schedule.job) is None:
            raise ValueError("SERVED: the job digest is 64 lowercase hex")
        if not (
            callable(getattr(schedule.feed, "pull", None))
            and callable(getattr(schedule.feed, "reply", None))
        ):
            raise ValueError("SERVED: the feed pulls and replies")
        super().__init__(learner, problem, seed=seed, allowed_block=allowed_block)
        family = pg.parse(self.problem.id)[0]
        if type(schedule.n_codes) is not int or schedule.n_codes != SERVED_N_CODES.get(family):
            raise ValueError(
                f"SERVED: {family} serves {SERVED_N_CODES.get(family)} items per epoch"
            )
        self._schedule, self._pairs, self._pending, self._closed = schedule, {}, None, None
        # G10 E5.10: the per-read routing records of this sitting, and the served-turn counter
        self._routing, self._served_index = [], 0

    @classmethod
    def for_brain(
        cls,
        owner,
        problem,
        *,
        factory,
        teach_schedule,
        projections,
        allowed_block=SEED_BLOCK,
        scope=None,
        feed_law=None,
        lifetime_batch=None,
    ):
        adapter = cls(
            owner.brain._ixn,
            problem,
            seed=factory["seed"],
            schedule=teach_schedule,
            allowed_block=allowed_block,
        )
        adapter.bind_engine(
            owner,
            factory,
            teach_schedule,
            projections,
            scope=scope,
            feed_law=feed_law,
            lifetime_batch=lifetime_batch,
        )
        return adapter

    def has_served_epoch(self):
        return bool(self._texts)

    def grown_source(self, ledger):
        """r3 R3: each draw is a fresh base draw over the served pairs as they are then. Ids and stream
        ordinals continue from the ledger's births (a batch refused before its birth rows is redrawn,
        as for any new source)."""

        def served_source(count):
            if not self.has_served_epoch():  # r4 R3'
                raise LedgerError("SERVED: no draw before one full served epoch")
            return super(ServedGrowthAdapter, self).grown_source(ledger)(count)

        return served_source

    def diagnose(self, band_margin=False):
        raise LedgerError("SERVED: diagnosis is OFF on a served sitting (GATE10; r4 R2')")

    def _pull(self):
        msg, self._pending = (self._pending, None) if self._pending is not None else (None, None)
        msg = msg if msg is not None else self._schedule.feed.pull()
        if msg[0] == "closed":
            self._closed = msg[1]
        return msg

    def _turn(self, owner, actor, kind, turns, *, teach):
        """Answer one served turn on the posed actor (learning off for the read); a labelled final
        teach turn is then taught. One lock per turn, never held while waiting on the feed."""
        from snn_data_lake.readout import taught_problems as tp

        masks = {
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
            "return_neutered": False,
        }
        index, self._served_index = self._served_index, self._served_index + 1
        if kind == "teach" and turns[-1].label is None:
            return None  # as today's teach callback: only a labelled final turn is taught
        bare = tuple(tp.Turn(t.text, t.role, None) for t in turns)
        record = kind == "read" and self.routing_on
        with owner._r2_lock:
            capture = []
            # G10 E5.10: the scored read hands out its start state (design r1 Q5); `actor` is the
            # registry's actor for this attempt (admissions come between attempts)
            reading = actor
            if record:
                reading._g10_routing_capture = capture
            try:
                answer = owner.read_part_d_episode(self.problem.id, bare, **masks)
            finally:
                if record:
                    del reading._g10_routing_capture
            if record:  # a read that handed out not exactly one start state names nothing (NOT
                # MEASURABLE): a second op-"read" inside the window would leave the record
                # describing the wrong read (lens B fold 1)
                self._routing.append(
                    reading.routing_record(capture[0], index)
                    if len(capture) == 1
                    else {"read": index, "no_capture": True, "captures": len(capture)}
                )
            if kind == "teach" and teach:
                owner.learn_part_d_episode(self.problem.id, tuple(turns), **masks)
        return answer

    #: G10 E5.10: the routing record is written on every served sitting; off only in the
    #: observer-effect red (record on and off must give the same answers)
    routing_on = True

    def routing(self, units_admitted):
        """The receipt's `routing` field (schema g10.routing.v1, design r1 sec 3)."""
        reads = list(self._routing)
        return {
            "schema": "g10.routing.v1",
            "definition": "touch.features.single_silence",
            # sec 3: grown units on the actor at the first scored read (None: no scored read)
            "units_present": reads[0].get("units_present") if reads else None,
            "units_admitted": units_admitted,
            "reads": reads,
            "scope": {
                "problem": self.problem.id,
                "out_of_scope_crossed": sum(r.get("out_of_scope_crossed", 0) for r in reads),
            },
        }

    def attempt(self, epochs):
        """One served teach epoch; ends at the first READ after its teach turns (kept for the next pull)
        or raises SittingClosed at the scorer's spent/done."""
        if type(epochs) is not int or epochs != 1:
            raise LedgerError("SERVED: one attempt is one served epoch")
        binding, actor = self._require_engine()
        owner, feed, taught, right = binding["owner"], self._schedule.feed, [], True
        while True:
            msg = self._pull()
            if msg[0] in ("closed", "spent"):  # spent: B stopped the scorer's teach (not terminal)
                raise SittingClosed(msg[-1])
            kind, turns = msg
            if kind == "read" and taught:
                self._pending = msg
                break
            answer = self._turn(owner, actor, kind, turns, teach=True)
            feed.reply(answer)
            if kind == "teach" and turns[-1].label is not None:
                taught.append(turns)
                right = right and answer == turns[-1].label
        self._fill(taught)
        return right

    def _fill(self, taught):
        pairs = dict(self._pairs)
        for turns in taught:
            text, label = self._reader.text(turns), turns[-1].label
            if label not in self.learner.responses or pairs.setdefault(text, label) != label:
                raise LedgerError(f"SERVED_ITEM: {text!r} served with label {label!r}")
        if not self._texts and (
            len(pairs) != self._schedule.n_codes or len(taught) < self._schedule.n_codes
        ):
            raise LedgerError(
                f"SERVED_ITEM_SET: the first served epoch holds {len(pairs)} distinct texts, "
                f"{self._schedule.n_codes} required"
            )
        self._pairs = pairs
        self._texts, self._labels = tuple(pairs), tuple(pairs.values())

    def drain(self):
        """After the loop returns: answer every read and teach every served teach turn (each already
        charged), with no growth and no judge, until the scorer closes. Returns its reason."""
        if self._closed is not None:
            return self._closed
        binding, actor = self._require_engine()
        owner, feed = binding["owner"], self._schedule.feed
        while True:
            msg = self._pull()
            if msg[0] == "closed":
                return msg[1]
            if msg[0] == "spent":
                continue
            feed.reply(self._turn(owner, actor, msg[0], msg[1], teach=True))


def main():
    """Self-check on a scripted learner in a throwaway lake: the pause (C8), the attempt cap (C18), the ledger
    rebuild and its dropped-row red (C13), and the live-lake refusal (2.12a)."""
    import tempfile

    from snn_data_lake.growth.grown_code import GrownUnit, admit_rows

    class Scripted:
        def __init__(self, kind, solve_after=None):
            self.kind, self.solve_after, self.n, self.segment = kind, solve_after, 0, ()

        def diagnose(self):
            return self.kind

        def admit(self, units, labels, ticket):
            self.n += len(units)
            self.segment = admit_rows(self.segment, units, labels, ticket)

        def attempt(self, epochs):
            return self.solve_after is not None and self.n >= self.solve_after

    ids = iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,), 1.0, 12, -1 if i == n - 1 and n > 1 else 1, (0.0,))
            for i in range(n)
        ]

    values = BudgetValues(first=52, beta=1.5)
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
        seed=9000,
    )  # fixture values

    def Loop(*a, **k):
        return GrowthLoop(*a, admission=admission, resolve_problem=lambda p: True, **k)

    with tempfile.TemporaryDirectory() as d:
        lake = Path(d) / "lake.bin"
        paused = Loop(Scripted("CAPACITY"), "u", Ledger(lake, values), source, 9).run()
        assert paused.state == "UNSOLVED" and paused.open and paused.spend_units == 45, paused
        capped = Loop(Scripted("SEPARABLE"), "s", Ledger(lake, values), source, 9).run()
        assert (
            capped.state == "LEARNING_RULE_DEFICIT"
            and capped.attempts == A_MAX
            and capped.spend_units == 0
        )
        solved = Loop(Scripted("CAPACITY", 18), "x", Ledger(lake, values), source, 9).run()
        assert solved.state == "SOLVED" and Ledger(lake, values).ledger("x") == solved
        ledger = Ledger(lake, values)
        ledger._append_raw(
            {"kind": "problem", "problem_id": "x", "seq": 99, "op": "attempt", "solved": False}
        )
        try:
            Ledger(lake, values).ledger("x")
            raise AssertionError("red: a seq gap must refuse the fold")
        except LedgerError:
            pass
    # a DECOY live home, never the owner's real one (live-lake freeze): the guard reads _default_live_home
    from snn_data_lake.substrate import home

    with tempfile.TemporaryDirectory() as decoy:
        real, home._default_live_home = home._default_live_home, lambda: decoy
        try:
            Ledger(Path(decoy) / "brain_lake.bin", values)
            raise AssertionError("red: the live lake must be refused")
        except LiveHomeRefused:
            pass
        finally:
            home._default_live_home = real
    print(
        "growth_loop: pause at 45/52 (UNSOLVED, OPEN), attempt cap -> LEARNING_RULE_DEFICIT, ledger rebuilt "
        "equal, seq-gap red fires, live lake refused"
    )


if __name__ == "__main__":
    main()
