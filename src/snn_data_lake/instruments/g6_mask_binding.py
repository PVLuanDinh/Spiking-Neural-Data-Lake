r"""G6 / T114 part (b), the deciding-integration binding: real mask domains over a born population's
units and its feed, readout and return synapses; reversible application; a measured executed-work
meter; the `joint_mask_search` contract bound to G2's splits and solved predicate; A14 retention sets
frozen before search; a durable once-only final judgment; and `campaign_b`, which fires the constructed
reds before it reads any seed.

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md, section 2.4, 2.16's
A3/A4/A13/A14, and the DATED PRE-DATA AMENDMENT 2026-10-15's A4 (b) build list:
  "both solved-problem and all-eligible real mask domains, anatomical/safety exclusions, no-prune,
   incumbent/greedy/random/SA, equal B including infeasible/calibration/refit costs, A3 ordered
   dispositions. Bind actual unit/feed/readout/return membership, reversible application and measured
   costs; freeze A14 sets before search, restore full state per read and durably consume final
   judgments once. C7-C10/C22/C26 must fire. Preserve C1-d's four disjoint splits and the positive
   known-minimal-mask fixture. Resolve A13's even median."
The arms, `decide_b`, `Meter`, `RetentionSets` and `mask_digest` stay in `joint_mask_search` (P2: this
module calls them, it reimplements none). A13's even median is resolved there (arithmetic median).

THE POPULATION is the carrier `readout.posed_problem.PosedActor` takes (its `factory`): `units` (G3 unit
rows), `w_feed` (pool x unit, columns in unit_id order: G3's declared feed array), `out_eligible` (unit x
label: the readout synapses), `attachments` (GrownReturnPort's return synapses), plus the same-lake
IMMORTAL birth rows (`Ledger.birth_records()`). Mask ELEMENTS, in one deterministic order:
  ("unit", uid)                     the born unit (its frozen-code input w_in rides with it)
  ("feed", uid, pool_i)             each NONZERO w_feed[pool_i][col(uid)]
  ("readout", uid, label_k)         each out_eligible[col(uid)][label_k] that is True
  ("return", uid, source)           each return attachment onto uid
A synapse is active iff its bit AND its unit's bit are on. C = active units + active synapses (2.4).

DOMAINS. solved-problem: the birth rows with origin "born" AND that problem_id (via G7's `labels_by`);
every such row must pass G7's `check_admission` (an inadmissible region is REFUSED, never masked). Units
of other problems and constructed units are not in the domain and are never masked. eligible-brain:
born units of EVERY problem plus one adapter per legacy population; `eligible_domain` REFUSES while any
`eligible_circuit_census` REQUIRED_UNMAPPED population has no adapter (A2 / A6: those reversible
mappings are owed; no adapter is invented here). `brainstem/` and scaffolds are never in any domain.

READS. A `reader` object supplies the learner side: `refit(factory, teach_epochs) -> factory` (teach
only; one refit is part of ONE evaluation, A13), `route(factory, turns) -> answer` (learning OFF, B12),
`snapshot(population)` / `restore(population, state)` (complete reader state; a stateless reader returns None). The binding
never mutates the caller's factory: every mask is applied to a deep copy (`apply_mask`), and the
complete-state digest of the population is checked unchanged after the search (reversibility).

THE SEAM TO (d). Each arm's frozen winner becomes a `sleep_mask_prepared` row (`prepared_row`, through
`sleep_mask_apply.prepare`; effective synapse bits, so the row alone fixes the masked network) BEFORE it
is judged, and the durable judgment rows carry that row's (sleep_id, tick, mask_digest): the identity A5
says (d) saves. `save_winner` refuses a row (b) never judged, then runs A12's `apply_transaction` with
`MaskedNetwork` (this module's `apply_mask` behind the active-network interface) as the network; C18's
seven boundaries restore to the registered pre/post-mask reference through `restore_mask`.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g6_mask_binding   (self-check)

Builds no Brain. The self-check and tests use a planted population on C1-d's real splits; the deciding
read on G3's populations waits on T103 (2.10) and is not run here.
"""

import contextlib
import copy
import uuid

from snn_data_lake.instruments import joint_mask_search as jms
from snn_data_lake.instruments import sleep_mask_apply as sma
from snn_data_lake.instruments.sleep_plasticity_ab import canonical_digest
from snn_data_lake.readout import taught_problems as tp

# distinct-from: readout/posed_problem.py::resource_receipt -- it COUNTS an actor's actual populations for
#   G9's size report; this enumerates them as MASK ELEMENTS and applies a mask. distinct-from:
#   instruments/sleep_mask_apply.py -- the A12 prepared/commit ROWS of an applied mask; this chooses and
#   scores masks before any row is written. distinct-from: growth/grown_feed.py::check_feed -- the feed's
#   sign/finite restore check; reused here, not copied. Sites read 2026-12-05.

GRADIENT_CLAIM = {
    "PlantedReader.refit": (
        "NOT_A_RULE",
        "the planted fixture reader's refit hook: it counts the call and returns the population "
        "unchanged (the planted readout is already fit). No weight moves; a real reader's refit is "
        "the learner's own teach-only rule, declared at its own site",
    ),
}

KINDS = ("unit", "feed", "readout", "return")
FINAL_KIND = "g6_final_judgment"  # the durable once-only consumption row (A4 (b))
RESOLVE_KIND = "g6_saved_resolve"  # (d)'s once-only read of `future_d` (A5)
RESOLVE_ARMS = ("fresh", "twin")  # a new process on the saved network; the process that saved it
PROCESS_ID = (
    uuid.uuid4().hex
)  # one per import: tells (d)'s two arms' processes apart (a fork keeps it)
FUTURE_D_SPENT = frozenset(range(9900, 9908))  # A5's dated line, 2026-12-23


class MaskRefused(ValueError):
    """A population or domain the binding refuses (inadmissible label, missing legacy adapter, drift)."""


def _need(ok, reason):
    if not ok:
        raise MaskRefused(reason)


def state_digest(factory):
    """sha256 of the canonical JSON of the complete population carrier: the reversibility check. The
    repo's ONE canonical digest (R3's, which sleep_mask_apply's commit row also uses), never a copy."""
    return canonical_digest(factory)


# ================================================================================================
# domains
# ================================================================================================
def _columns(factory):
    ids = [r["unit_id"] for r in factory["units"]]
    _need(
        ids == sorted(set(ids)),
        "unit rows must be distinct and in unit_id order (G3's column order)",
    )
    return {uid: j for j, uid in enumerate(ids)}


def _elements_for(factory, unit_ids):
    col = _columns(factory)
    feed = factory["w_feed"]
    _need(
        all(len(row) == len(col) for row in feed),
        "w_feed must be pool x unit (one column per unit)",
    )
    out = []
    for uid in sorted(unit_ids):
        j = col[uid]
        out.append(("unit", uid))
        out += [("feed", uid, i) for i, row in enumerate(feed) if row[j] != 0.0]
        out += [("readout", uid, k) for k, b in enumerate(factory["out_eligible"][j]) if b]
        out += [
            ("return", uid, a["source"])
            for a in sorted(factory["attachments"], key=lambda a: a["source"])
            if a["target"] == uid
        ]
    return tuple(out)


def solved_domain(factory, birth_rows, problem_id, *, resolve_problem=None):
    """2.4 (i): the solved problem's born units and their feed, readout and return synapses. `birth_rows`
    is the same-lake journal ({unit_id: birth row}, `Ledger.birth_records()`)."""
    from snn_data_lake.gates.unit_label_gate import check_admission
    from snn_data_lake.growth.placement import labels_by

    resolve_problem = resolve_problem or (lambda p: p in tp.PROBLEMS)
    present = set(_columns(factory))
    rows = [birth_rows[u] for u in sorted(present) if u in birth_rows]
    born = set(labels_by(rows, "origin").get("born", ()))
    mine = born & set(labels_by(rows, "problem_id").get(problem_id, ()))
    _need(mine, f"no born unit of problem {problem_id!r} in the population")
    for uid in sorted(mine):
        v = check_admission(birth_rows[uid], resolve_problem=resolve_problem)
        _need(v.admitted, f"unit {uid}: {v.field}: {v.reason} (refused, never masked)")
    return _elements_for(factory, mine)


def eligible_domain(factory, birth_rows, legacy_adapters, *, resolve_problem=None, left_out=()):
    """2.4 (ii) / A3 all-eligible scope: born units of every problem, plus each legacy population through
    its adapter. REFUSED while any REQUIRED_UNMAPPED census population lacks an adapter (A6: owed).
    `left_out` names census paths a dated amendment keeps out of the domain (the staged "eligible and
    judged" arm, G6-AMENDMENTS-1205 B2): they need no adapter here and are never masked."""
    from snn_data_lake.instruments.eligible_circuit_census import RECORDS
    from snn_data_lake.instruments.g6_legacy_adapters import ALIASES

    required = sorted(r.owner_path for r in RECORDS if r.disposition == "REQUIRED_UNMAPPED")
    born_carrier = "Brain._g9_actors"  # the born population this module binds itself
    missing = [
        p
        for p in required
        if p != born_carrier
        and p not in legacy_adapters
        and ALIASES.get(p) not in legacy_adapters
        and p not in left_out
        and ALIASES.get(p) not in left_out
    ]
    _need(not missing, f"eligible-brain arm refused: no reversible adapter for {missing}")
    pids = sorted(
        {birth_rows[u]["problem_id"] for u in _columns(factory) if u in birth_rows}, key=str
    )
    elements = []
    for pid in pids:
        elements += solved_domain(factory, birth_rows, pid, resolve_problem=resolve_problem)
    for path in sorted(legacy_adapters):
        elements += [("legacy", path, e) for e in legacy_adapters[path].elements()]
    return tuple(elements)


# ================================================================================================
# reversible application and the cost
# ================================================================================================
def _active(domain, mask):
    _need(len(mask) == len(domain), f"mask has {len(mask)} bits, domain {len(domain)} elements")
    on = {e for e, b in zip(domain, mask) if b}
    units_on = {e[1] for e in on if e[0] == "unit"}
    return on, units_on


def _readers(factory):
    """{source unit id: ids of the ACTIVE units whose links read it} from the saved rows' "pre" field.
    Links are same-segment (reviewer D, 2026-12-05), so every reader of a unit is in its own factory."""
    out = {}
    for row in factory["units"]:
        if row.get("active", True):
            for lk in row.get("pre", ()):
                out.setdefault(lk["source"], set()).add(row["unit_id"])
    return out


def subtree(factory, unit_id):
    """The unit and all of its active descendants (readers, their readers, and so on)."""
    readers, seen, todo = _readers(factory), {unit_id}, [unit_id]
    while todo:
        for r in readers.get(todo.pop(), ()):
            if r not in seen:
                seen.add(r)
                todo.append(r)
    return seen


def check_closed(factory, domain, mask):
    """The closed-mask rule (reviewers C+D, 2026-12-05, GROWN-CASCADE-DESIGN-1205 section 7): a unit may be
    silenced only together with all of its active descendants, each of them in the domain and off. Refused
    by name otherwise (a subtree result never licenses silencing the root alone). Returns {root: subtree
    size} for every off domain unit, the size its result is attributed to and reported with."""
    _, units_on = _active(domain, mask)
    in_domain = {e[1] for e in domain if e[0] == "unit"}
    sizes = {}
    for uid in sorted(in_domain - units_on):
        tree = subtree(factory, uid)
        open_ = sorted(tree - (in_domain - units_on))
        _need(
            not open_,
            f"closed-mask rule: unit {uid} is off but its active descendants {open_} are not",
        )
        sizes[uid] = len(tree)
    return sizes


def apply_mask(factory, domain, mask):
    """The masked population as a NEW carrier; `factory` is never mutated (reversible by construction).
    An off unit is silenced (`active` False) and all its synapses read inactive; an off feed synapse is
    zeroed; an off readout is made ineligible and its output weight zeroed; an off return attachment is
    zeroed (GrownReturnPort requires every target attached, so it is kept at weight 0.0). Only a CLOSED
    mask is applied (`check_closed`): the copy is built in one step, so no state has a root off and a
    reader on."""
    check_closed(factory, domain, mask)
    on, units_on = _active(domain, mask)
    out = copy.deepcopy(factory)
    col = _columns(out)
    in_domain = {e[1] for e in domain if e[0] == "unit"}
    off_returns = []
    for row in out["units"]:
        uid = row["unit_id"]
        if uid in in_domain and uid not in units_on:
            row["active"] = False
    for e in domain:
        kind, uid = e[0], e[1]
        if kind in ("unit", "legacy"):
            continue
        live = e in on and uid in units_on
        if live:
            continue
        j = col[uid]
        if kind == "feed":
            out["w_feed"][e[2]][j] = 0.0
        elif kind == "readout":
            out["out_eligible"][j][e[2]] = False
            unit = out["units"][j]
            unit["out"][e[2]] = 0.0
        elif kind == "return":
            for a in out["attachments"]:
                if a["target"] == uid and a["source"] == e[2]:
                    a["weight"] = 0.0
            off_returns.append([uid, e[2]])
    # an off return is NAMED, not only zeroed: a refit must not relearn it (a kept one may sit at 0.0)
    out["masked_returns"] = sorted(off_returns)
    return out


def _legacy_off(domain, mask):
    """{owner_path: set of off unit keys} over the domain's legacy elements."""
    off = {}
    for e, b in zip(domain, mask):
        if e[0] == "legacy":
            off.setdefault(e[1], set())
            if not b:
                off[e[1]].add(e[2])
    return off


def cost(domain, mask, adapters=None):
    """C = active units + active synapses (2.4); a synapse of an off unit is inactive. Legacy units are
    costed by their adapter (exact: units + nonzero coupled weights with every coupled index active)."""
    on, units_on = _active(domain, mask)
    n = 0
    for e in on:
        if e[0] == "unit":
            n += 1
        elif e[0] != "legacy" and e[1] in units_on:
            n += 1
    off = _legacy_off(domain, mask)
    _need(not off or adapters is not None, "legacy elements need their adapters to be costed")
    for path, keys in off.items():
        n += adapters[path].cost(keys)
    return n


# ================================================================================================
# the measured executed-work meter (A11's discipline applied to (b)'s per-tick compute)
# ================================================================================================
class WorkCounter:
    """Counts executed kernel evaluations at the component's own forward step: every call of
    `grown_code._psp` (the PSP kernel `_drive`, `latency` and `segment_psp` evaluate) while installed.
    A zeroed synapse that is still iterated costs nothing here only if the forward step skips it.
    `GrownReturnPort.prune_pending`'s `_psp` calls (PR 89, lens D ticket 2026-12-15: which carried
    arrivals can still be felt) are counted APART, in `bookkeeping_ops`: executed per event, but not
    a forward step, and a mask does not remove them (a masked return row stays attached at 0.0). Which
    count a verdict judges is a dated pre-data amendment OWED to the reviewers (G6-BATTERY-OWED.md);
    both are reported, neither is dropped."""

    def __init__(self):
        self.ops = 0
        self.bookkeeping_ops = 0

    @contextlib.contextmanager
    def installed(self):
        from snn_data_lake.growth import grown_code

        original = grown_code._psp
        port = grown_code.GrownReturnPort
        prune = port.prune_pending
        pruning = [0]  # depth, so a nested prune cannot end the bookkeeping count early

        def counted(dt, tau):
            if pruning[0]:
                self.bookkeeping_ops += 1
            else:
                self.ops += 1
            return original(dt, tau)

        def uncounted_prune(actor_port, tau):
            pruning[0] += 1
            try:
                return prune(actor_port, tau)
            finally:
                pruning[0] -= 1

        grown_code._psp = counted
        port.prune_pending = uncounted_prune
        try:
            yield self
        finally:
            grown_code._psp = original
            port.prune_pending = prune


# ================================================================================================
# the contract binding
# ================================================================================================
class BoundMaskProblem:
    """`joint_mask_search`'s contract (n, cost, evaluate, judge, work_per_tick) over a REAL domain.

    evaluate(mask): apply to a copy, ONE refit on `teach`, then the solved predicate on `validation` and
      `retention_select` (A14) -- feasible iff both hold; score = correct validation probes.
    judge(mask): `future` solved (A4: C1-d's counted red) and `retention_final`, read ONCE, only after
      the arm's Meter froze its winner; each set from a snapshot restored immediately before it (A14).
    work_per_tick(mask): executed kernel ops of one validation read of the masked network / presentations.
    Reads of judging sets before freeze are counted and refused (C26)."""

    def __init__(
        self,
        factory,
        domain,
        problem,
        seed,
        reader,
        retention,
        *,
        retention_route,
        adapters=None,
        watch=None,
    ):
        _need(
            problem.kind != "combo" or problem.id in ("c1d", "ac1d"),
            "combo problems are C1-d / A_c1d only",
        )
        self.factory, self.domain = factory, tuple(domain)
        self.n = len(self.domain)
        self.problem, self.seed, self.reader = problem, seed, reader
        self.retention, self.retention_route = retention, retention_route
        self.adapters = adapters or {}
        _need(
            set(_legacy_off(self.domain, jms._full(self.n))) <= set(self.adapters),
            "every legacy population in the domain needs its adapter",
        )
        self._digest = state_digest(factory)
        self._legacy_digest = {p: a.digest() for p, a in self.adapters.items()}
        # populations LEFT OUT of the domain (never masked): their state must not move under any mask
        self.watch = watch or {}
        self._watch_digest = {p: a.digest() for p, a in self.watch.items()}
        self.excluded = {}  # what is outside the domain, by name: reported with every result
        self._teach = list(problem.teach_epochs(seed, 1))
        self.reads = {"validation": 0, "future": 0, "retention_select": 0, "retention_final": 0}
        self.meter = None  # the arm's Meter, bound by `run_bound_instance` before judge
        self._finals = {}
        self.evaluations = 0
        # legacy paths dropped in a work read (saving not metered, A11)
        self.unmetered_legacy = set()
        # {mask: prune_pending _psp calls per tick}, reported beside work_per_tick (WorkCounter)
        self.bookkeeping_per_tick = {}

    def _plan(self):
        """Amendment K's closure plan, computed ONCE per search (reviewer B, 2026-12-17): children by
        element and the pinned set = domain units whose active descendants leave the domain (a unit with an
        active reader outside it, and its active ancestors in it, which could otherwise never be closed).
        A later call whose reader structure differs refuses rather than re-pinning silently."""
        readers = {k: sorted(v) for k, v in sorted(_readers(self.factory).items())}
        plan = getattr(self, "_k_plan", None)
        if plan is not None:
            _need(
                plan["readers"] == readers, "amendment K: the reader set changed during the search"
            )
            return plan
        at = {e[1]: i for i, e in enumerate(self.domain) if e[0] == "unit"}
        units = sorted(u for u, i in at.items() if subtree(self.factory, u) - set(at))
        self._k_plan = {
            "readers": readers,
            "children": {i: {at[r] for r in readers.get(u, ()) if r in at} for u, i in at.items()},
            "pinned_units": units,
            "pinned": tuple(sorted(at[u] for u in units)),
            "pinned_digest": canonical_digest(units),
        }
        return self._k_plan

    @property
    def pinned(self):
        return self._plan()["pinned"]

    def close(self, mask):
        """Amendment K's projection (`joint_mask_search.closure`) over this domain's unit elements: an off
        unit's active readers go off; the pinned set (`_plan`) stays on."""
        plan = self._plan()
        return jms.closure(mask, plan["children"], plan["pinned"])

    def check_reversible(self):
        _need(state_digest(self.factory) == self._digest, "the search mutated the population")
        now = {p: a.digest() for p, a in self.adapters.items()}
        _need(now == self._legacy_digest, "the search mutated a legacy population")

    def _check_watch(self):
        now = {p: a.digest() for p, a in self.watch.items()}
        moved = sorted(p for p in now if now[p] != self._watch_digest[p])
        _need(not moved, f"a left-out population changed during a masked read: {moved}")

    def cost(self, mask):
        return cost(self.domain, mask, self.adapters)

    def _legacy(self, mask):
        """Every legacy population masked for the duration of one read (learning OFF; restored after)."""
        from snn_data_lake.instruments.g6_legacy_adapters import overlays

        return overlays(self.adapters, _legacy_off(self.domain, mask))

    def _read(self, fac, split):
        def route(turns):
            return self.reader.route(fac, turns)

        snap = self.reader.snapshot(fac)
        self.reader.restore(fac, snap)
        try:
            return tp.read_split(self.problem, self.seed, split, route)
        finally:
            self.reader.restore(fac, snap)

    def _retention(self, fac, final):
        kw = {
            "snapshot": lambda: self.reader.snapshot(fac),
            "restore": lambda state: self.reader.restore(fac, state),
            "read_off": lambda item: self.retention_route(self.reader, fac, item),
        }
        if final:
            self.reads["retention_final"] += 1
            # one frozen final set per ARM: each arm's winner is judged once (A14), never twice
            sets = self._finals.setdefault(id(self.meter), copy.copy(self.retention))
            return sets.read_final(self.meter, **kw)
        self.reads["retention_select"] += 1
        return self.retention.read_select(**kw)

    def evaluate(self, mask):
        self.evaluations += 1
        with self._legacy(mask):
            fac = self.reader.refit(apply_mask(self.factory, self.domain, mask), self._teach)
            reads = self._read(fac, "validation")
            self.reads["validation"] += 1
            ok = tp.solved(self.problem, self.seed, "validation", reads)
            kept = all(self._retention(fac, final=False))
        self._check_watch()
        return ok and kept, float(sum(a == lab for a, lab in reads))

    def judge(self, mask):
        if self.meter is None or not self.meter.frozen:
            self.reads["future"] += 1  # counted, then refused (C26)
            raise jms.SelectionLeak("future read before the winner was frozen")
        with self._legacy(mask):
            fac = self.reader.refit(apply_mask(self.factory, self.domain, mask), self._teach)
            self.reads["future"] += 1
            future_ok = tp.solved(self.problem, self.seed, "future", self._read(fac, "future"))
            kept = all(self._retention(fac, final=True))
        self._check_watch()
        return future_ok, kept

    def work_per_tick(self, mask):
        # Disclosed (lens B 2026-12-16): `_drive` evaluates `_psp` for return arrivals at weight 0.0
        # (grown_code._drive's afferent term), so a masked return synapse whose target stays active is
        # still charged: real executed work, but a return-synapse mask can show no work saving.
        # A11: only the born units' kernel (`_psp`) is metered. A dropped legacy unit's saving is NOT
        # counted (no proxy): its executed-work meter is owed, and the drop is disclosed here instead.
        self.unmetered_legacy.update(
            p for p, keys in _legacy_off(self.domain, mask).items() if keys
        )
        with self._legacy(mask):
            fac = self.reader.refit(apply_mask(self.factory, self.domain, mask), self._teach)
            counter = WorkCounter()
            with counter.installed():
                self._read(fac, "validation")
        n = float(self.problem.presentations(self.seed, "validation"))
        # reported beside the forward-step count, never folded into it (WorkCounter)
        self.bookkeeping_per_tick[tuple(mask)] = counter.bookkeeping_ops / n
        return counter.ops / n


# ================================================================================================
# durable once-only final judgment (A4 (b): "durably consume final judgments once")
# ================================================================================================
class FinalJudgmentLog:
    """Write-ahead consumption on the ONE ledger lake: an `open` row is appended BEFORE the untouched sets
    are read and a `result` row after; any earlier row for (seed, arm) refuses a second read, across
    processes and restarts (a crash between the two rows leaves the read consumed, never re-readable)."""

    def __init__(self, ledger):
        self.ledger = ledger

    def consumed(self, seed, arm):
        return [
            r
            for r in self.ledger.events()
            if r.get("kind") == FINAL_KIND and r.get("seed") == seed and r.get("arm") == arm
        ]

    def consume(self, seed, arm, prepared, mask, judge):
        """`prepared` is the arm winner's `sleep_mask_prepared` row (`prepared_row`): the judgment is
        recorded under its (sleep_id, tick, mask_digest), the identity (d) saves (A5)."""
        if self.consumed(seed, arm):
            raise jms.SelectionLeak(f"final judgment for seed {seed} arm {arm} already consumed")
        base = {
            "kind": FINAL_KIND,
            "seed": seed,
            "arm": arm,
            "sleep_id": prepared["sleep_id"],
            "tick": prepared["tick"],
            "mask_digest": prepared["mask_digest"],
        }
        self.ledger.record_event({**base, "stage": "open"})
        future_ok, retention_ok = judge(mask)
        self.ledger.record_event(
            {
                **base,
                "stage": "result",
                "future_ok": bool(future_ok),
                "retention_ok": bool(retention_ok),
            }
        )
        return future_ok, retention_ok


class _DurableProblem:
    """Routes `judge` through the durable log; everything else is the bound problem's."""

    def __init__(self, bound, log, seed, arm, prepared):
        self._b, self._log, self._seed, self._arm = bound, log, seed, arm
        self._prepared = prepared
        self.n = bound.n

    def cost(self, mask):
        return self._b.cost(mask)

    def evaluate(self, mask):
        return self._b.evaluate(mask)

    def work_per_tick(self, mask):
        return self._b.work_per_tick(mask)

    def judge(self, mask):
        return self._log.consume(self._seed, self._arm, self._prepared, mask, self._b.judge)


#: reviewer B (2026-12-17): above this pinned share of the domain's units the search is close to trivial
PINNED_NEAR_TRIVIAL = 0.5


def pinned_record(bound):
    """Amendment K's per-instance pinned record: units, digest, count beside the domain's unit count, and
    `near_trivial` when more than PINNED_NEAR_TRIVIAL of the units are pinned (then the record reads the
    search as close to trivial, not as a full search)."""
    plan = bound._plan()
    n_units = sum(1 for e in bound.domain if e[0] == "unit")
    share = len(plan["pinned_units"]) / n_units if n_units else 0.0
    return {
        "units": plan["pinned_units"],
        "digest": plan["pinned_digest"],
        "count": len(plan["pinned_units"]),
        "domain_units": n_units,
        "share": share,
        "near_trivial": share > PINNED_NEAR_TRIVIAL,
    }


def run_bound_instance(bound, seed, log, *, tick=0):
    """`joint_mask_search.run_instance`'s protocol on a bound problem, with every arm's Meter bound before
    its judgment and every judgment consumed durably once under its winner's prepared row (sleep_id
    `g6b:<seed>:<arm>` at `tick`). Returns run_instance's dict plus '_prepared' {arm: row} (what (d)
    saves), '_pre_freeze_reads' and the reversibility check."""
    import random

    n = bound.n
    g = jms.Meter(bound)
    gm = jms.arm_greedy(g, n)
    B = g.spent
    q = sum(gm) / float(n) if n else 0.0
    masks = {"greedy": (gm, g)}
    inc = jms.Meter(bound)
    masks["incumbent"] = (jms.arm_incumbent(inc, n), inc)
    refused = ("random", "SA") if B < 4 else ()
    if not refused:
        rm = jms.Meter(bound, budget=B)
        masks["random"] = (jms.arm_random(rm, n, q, random.Random(f"g6.random:{seed}")), rm)
        sm = jms.Meter(bound, budget=B)
        masks["SA"] = (jms.arm_sa(sm, n, random.Random(f"g6.sa:{seed}")), sm)
    masks["no_prune"] = (jms._full(n), jms.Meter(bound, budget=0))
    pre_freeze = {k: bound.reads[k] for k in ("future", "retention_final")}
    out, prepared = {}, {}
    for arm, (mask, meter) in masks.items():
        meter.freeze(mask)
        bound.meter = meter
        prepared[arm] = prepared_row(bound.domain, mask, f"g6b:{seed}:{arm}", tick)
        durable = jms.Meter(_DurableProblem(bound, log, seed, arm, prepared[arm]))
        durable.freeze(mask)
        fut, ret = durable.judge(mask)
        work = bound.work_per_tick(mask)
        bookkeeping = getattr(bound, "bookkeeping_per_tick", {}).get(tuple(mask))
        _need(  # amendment J: a G6 binding always measures it; a missing value is a dead meter
            bookkeeping is not None or not isinstance(bound, BoundMaskProblem),
            f"{arm}: the work meter recorded no bookkeeping for its mask (amendment J)",
        )
        out[arm] = jms.ArmResult(
            arm,
            mask,
            bound.cost(mask),
            meter.spent,
            fut,
            ret,
            work,
            bookkeeping,
            meter.projection_report(),
        )
    bound.check_reversible()
    out["_B"], out["_refused"], out["_pre_freeze_reads"] = B, refused, pre_freeze
    out["_prepared"] = prepared
    if isinstance(bound, BoundMaskProblem):  # amendment K: the pinned set is recorded with the run
        out["_pinned"] = pinned_record(bound)
    return out


# ================================================================================================
# the seam to (d)'s save step (sleep_mask_apply, A12): a winner mask as a prepared row, and the masked
# population as the active network `apply_transaction` applies it to
# ================================================================================================
def _ref(e):
    """One domain synapse as A12's (kind, pre, post): feed pool->unit, readout unit->label, return
    source->unit. Unit ids are spelled as `prepare` spells them (str)."""
    kind, uid = e[0], str(e[1])
    if kind == "feed":
        return ("feed", f"pool{e[2]}", uid)
    if kind == "readout":
        return ("readout", uid, f"label{e[2]}")
    if kind == "return":
        return ("return", str(e[2]), uid)
    raise MaskRefused(
        f"{kind} elements have no A12 synapse spelling yet (legacy adapters are owed)"
    )


def _effective(domain, mask):
    on, units_on = _active(domain, mask)
    return {e: (e in on and e[1] in units_on) for e in domain}


def prepared_row(domain, mask, sleep_id, tick):
    """The `sleep_mask_prepared` row for `mask` (A12 step 1, through `sleep_mask_apply.prepare`): kept and
    pruned domain units, and every domain synapse with its EFFECTIVE bit (a synapse of a pruned unit is
    0), so the row alone determines the masked network."""
    eff = _effective(domain, mask)
    units = [e for e in domain if e[0] == "unit"]
    return sma.prepare(
        sleep_id,
        tick,
        kept=[e[1] for e in units if eff[e]],
        pruned=[e[1] for e in units if not eff[e]],
        synapses=[(*_ref(e), int(eff[e])) for e in domain if e[0] != "unit"],
    )


def mask_from_prepared(domain, row):
    """The inverse of `prepared_row`, refused unless the row names exactly this domain (a row from another
    population cannot be applied to this one)."""
    kept = {str(u) for u in row["kept"]}
    pruned = {str(u) for u in row["pruned"]}
    bits = {(str(k), str(pre), str(post)): int(b) for k, pre, post, b in row["synapses"]}
    units = {str(e[1]) for e in domain if e[0] == "unit"}
    refs = {_ref(e) for e in domain if e[0] != "unit"}
    _need(kept | pruned == units and not kept & pruned, "prepared row names other units")
    _need(set(bits) == refs, "prepared row names other synapses")
    return tuple(int(str(e[1]) in kept) if e[0] == "unit" else bits[_ref(e)] for e in domain)


def verdict_rows(prepared):
    """A12 step 2: one `sleep_verdict` per domain unit, each carrying the prepared row's mask_digest."""
    return [
        {
            "kind": "sleep_verdict",
            "sleep_id": prepared["sleep_id"],
            "mask_digest": prepared["mask_digest"],
            "unit_id": u,
            "verdict": side,
        }
        for side in ("kept", "pruned")
        for u in prepared[side]
    ]


class MaskedNetwork:
    """The born population as `sleep_mask_apply.apply_transaction`'s active network: `apply_mask(row)`
    applies a prepared row to the population it was built from (via `apply_mask`, the search's own
    application), `state()` is C18's complete state (membership, synapse bits, carrier digest) in the
    shape `restore_mask` reads, `checkpoint()` the learner checkpoint step 4 stores."""

    def __init__(self, factory, domain):
        self.base, self.domain = copy.deepcopy(factory), tuple(domain)
        self.factory = copy.deepcopy(factory)
        self.mask = jms._full(len(self.domain))
        self.applied = sma.SENTINEL

    def apply_mask(self, prepared):
        self.mask = mask_from_prepared(self.domain, prepared)
        self.factory = apply_mask(self.base, self.domain, self.mask)
        self.applied = prepared["mask_digest"]

    def state(self):
        eff = _effective(self.domain, self.mask)
        return {
            "members": sorted(str(e[1]) for e in self.domain if e[0] == "unit" and eff[e]),
            "synapses": sorted([*_ref(e), int(eff[e])] for e in self.domain if e[0] != "unit"),
            "carrier_digest": state_digest(self.factory),
        }

    def checkpoint(self, learner_checkpoint=None):
        """`restore_mask`'s checkpoint. `learner_checkpoint` is the brain's saved r2.v1 learner file
        (interaction_learner.json): its cursor is read from there (`r2_cursor`), so the lake order
        `restore_mask` enforces is R2's own. None (no learner file: a fixture) gives cursor None, valid
        only beside no R2 event."""
        return {
            "applied_mask_digest": self.applied,
            "cursor": None if learner_checkpoint is None else r2_cursor(learner_checkpoint),
            "state": copy.deepcopy(self.state()),
        }


def r2_cursor(learner_checkpoint):
    """The R2 cursor the brain ALREADY saves: `Brain._r2_sleep_learning` sets `ixn._cursor` at every
    event and the r2.v1 checkpoint's tree carries it. This reads it out for `restore_mask` (the cursor
    producer `sleep_mask_apply` lists as owed): no new field, no change to the saved file. Returns
    (session, seq) or None (no event seen yet); any other shape is refused by name."""
    _need(
        type(learner_checkpoint) is dict
        and learner_checkpoint.get("schema") == "r2.v1"
        and type(learner_checkpoint.get("tree")) is dict
        and type(learner_checkpoint["tree"].get("attrs")) is dict
        and "_cursor" in learner_checkpoint["tree"]["attrs"],
        "not an r2.v1 learner checkpoint carrying _cursor",
    )
    saved = learner_checkpoint["tree"]["attrs"]["_cursor"]
    if saved is None:
        return None
    items = saved.get("items") if type(saved) is dict and saved.get("__kind__") == "tuple" else None
    _need(
        type(items) is list and len(items) == 2 and all(type(v) is int for v in items),
        f"r2.v1 _cursor is not a (session, seq) pair of ints: {saved!r}",
    )
    return tuple(items)


def r2_events(learner_checkpoint):
    """`restore_mask`'s `events` from the brain's own home lake, read by the boot's verifying reader
    (`learner_events.scan_learner_events`, strict, with a receipt) at the saved file's cursor, and bound
    to it as `hydrate` binds them: the saved `prefix_digest` must equal the receipt's digest of the
    eligible prefix the cursor covers (EMPTY with no cursor). Refused by name otherwise. Returns the
    eligible events as a list (oldest first). O1's events half (lens A 2026-12-16)."""
    import json

    from snn_data_lake.substrate.learner_events import (
        EMPTY_PREFIX_DIGEST,
        KIND_SPECS,
        scan_learner_events,
    )

    cursor = r2_cursor(learner_checkpoint)
    events, _, _, receipt = scan_learner_events(
        tuple(KIND_SPECS), strict=True, return_receipt=True, cursor=cursor
    )
    proof = json.loads(receipt)
    _need(proof.get("complete"), "R2 lake prefix is incomplete or holds a refused critical event")
    at_cursor = EMPTY_PREFIX_DIGEST if cursor is None else proof.get("cursor_prefix_digest")
    _need(at_cursor is not None, "R2 checkpoint cursor is not in the eligible prefix")
    _need(
        learner_checkpoint.get("prefix_digest") == at_cursor,
        "R2 checkpoint canonical prefix digest mismatch: the saved file does not cover this lake",
    )
    return list(events)


def ring_census(history, ring, tasks=None):
    """What replay can still rehearse (G6-REPLAY-RING-BOUND-ROW-1221.md, step 1; reads only). `history` is
    every wake interaction as (input key, label), oldest first; `ring` the keys the learner's replay ring
    holds; `tasks` {name: input keys}, each label its own task when None. Per task: its inputs, how many the
    ring still carries, its ring entries, and `last_age`, the interactions made since its last one (0 = the
    newest; None = never taught). `covered` is True when any ring entry carries the task."""
    if tasks is None:
        tasks = {}
        for key, label in history:
            tasks.setdefault(label, set()).add(key)
    last = {key: i for i, (key, _) in enumerate(history)}
    held = set(ring)
    out = {}
    for name, keys in tasks.items():
        seen = [last[k] for k in keys if k in last]
        out[name] = {
            "inputs": len(keys),
            "inputs_in_ring": len(held & set(keys)),
            "ring_entries": sum(k in keys for k in ring),
            "last_age": len(history) - 1 - max(seen) if seen else None,
            "covered": bool(held & set(keys)),
        }
    return out


def home_ring_census(learner_checkpoint, tasks=None):
    """`ring_census` of the current home, which must be a scratch home or a copy (refused on the live one).
    The history is the teach and turn events `r2_events` verifies; the ring is their last `_REPLAY_CAP`,
    which is what a boot rebuilds. ASSUMED until tested (reviewer F, 2026-12-28): a boot orders events with
    one time stamp as the brain did."""
    from snn_data_lake.readout.interaction_learning import _REPLAY_CAP, _utterance_key
    from snn_data_lake.substrate import home

    home.require_isolated_home()
    history = [
        (_utterance_key(e["source"]), e["target"])
        for e in r2_events(learner_checkpoint)
        if e["kind"] in ("teach", "turn")
    ]
    return ring_census(history, [key for key, _ in history[-_REPLAY_CAP:]], tasks)


#: the learner's own teaching (`train`) and a posed problem's `teach` split; exam splits never replay
LAKE_REPLAY_SPLITS = ("train", "teach")


def _latest_answers(events, cursor):
    """{input key: its latest answer's event} over the replayable teach and turn events up to `cursor`, in
    lake order (Luan's ruling 2026-12-21: latest answer only). A taught answer outranks the brain's own
    turn, as the learner's authority map does. Also the number of replayable events left out."""
    from snn_data_lake.readout.interaction_learning import event_order

    end = None if cursor is None else event_order(cursor)
    latest, seen = {}, 0
    for e in events:
        if e["kind"] not in ("teach", "turn") or e["split"] not in LAKE_REPLAY_SPLITS:
            continue
        if end is None or event_order(e["event_id"]) > end:
            continue
        seen += 1
        old = latest.get(e["source"])
        if old is None or e["kind"] == "teach" or old["kind"] == "turn":
            latest[e["source"]] = e
    return latest, seen - len(latest)


def lake_night(events, rng_seed, *, size=None, cursor=None):
    """One night's replay set drawn from the lake, not from the last `_REPLAY_CAP` interactions
    (G6-REPLAY-RING-BOUND-ROW-1221.md step 2, (c) with (b)'s rule; exploratory, wired to no brain).
    `events` are `r2_events`' rows, oldest first. Tasks (labels) take turns in a shuffled order, each giving
    one of its inputs not drawn yet, so a task's share depends on neither its age nor its size. A pure
    function of the seed and the lake up to `cursor` (None = the newest event). The plan names its event
    ids, so a redo reads the same episodes whatever was taught since."""
    import random

    from snn_data_lake.readout.interaction_learning import _REPLAY_CAP

    size = _REPLAY_CAP if size is None else size
    if cursor is None and events:
        cursor = events[-1]["event_id"]
    latest, superseded = _latest_answers(events, cursor)
    tasks = {}
    for e in latest.values():
        tasks.setdefault(e["target"], []).append(e["event_id"])
    rng = random.Random(f"g6.lake_night:{rng_seed}")
    order = sorted(tasks)
    rng.shuffle(order)
    for name in order:
        rng.shuffle(tasks[name])
    ids = []
    while order and len(ids) < size:
        for name in order[: size - len(ids)]:
            ids.append(tasks[name].pop())
        order = [name for name in order if tasks[name]]
    return {
        "schema": "g6.lake_night.v1",
        "seed": rng_seed,
        "cursor": cursor,
        "ids": ids,
        "inputs": len(latest),
        "superseded": superseded,
    }


def lake_bout(learner, events, plan, stages):
    """The staged runner over `plan`'s episodes: they stand in for the learner's ring during the bout, and
    the wake ring is put back after. In-memory learners only: a persistent one admits its bouts through
    `_r2_run_bout`, whose payload carries no ids yet. Refused before anything moves: an id that is not a
    latest answer at the plan's cursor."""
    from snn_data_lake.engine.staged_sleep_bout import learner_bout
    from snn_data_lake.readout.interaction_learning import text_features

    _need(learner.event_sink is None, "lake_bout is refused on a persistent learner")
    latest, _ = _latest_answers(events, plan["cursor"])
    by_id = {e["event_id"]: e for e in latest.values()}
    strays = [i for i in plan["ids"] if i not in by_id]
    _need(not strays, f"the plan draws {strays[:3]}, not a latest answer at its cursor")
    rows = [by_id[i] for i in plan["ids"]]
    ring = learner._replay
    learner._replay = [
        (text_features(e["source"], learner.n_in), e["target"], e["source"]) for e in rows
    ]
    try:
        return learner_bout(learner, stages, plan["seed"])
    finally:
        learner._replay = ring


def save_winner(ledger, factory, domain, prepared, *, store, crash_at=None):
    """(d)'s save of (b)'s frozen winner: exactly the prepared row (b) judged under, its verdicts, the
    apply and the commit, through `apply_transaction` (A12, C18 boundaries via `crash_at`). Refuses a row
    the judgment log never recorded, so (d) can only save a winner (b) froze and judged (A5)."""
    judged = [
        r
        for r in ledger.events()
        if r.get("kind") == FINAL_KIND
        and r.get("stage") == "result"
        and r.get("mask_digest") == prepared["mask_digest"]
    ]
    _need(
        judged,
        f"mask {prepared['mask_digest']} was never judged by (b); (d) saves only (b)'s winner",
    )
    _need(_passed(judged), f"mask {prepared['mask_digest']} failed its judgment by (b)")
    # a saved mask is a closed set, checked before the transaction opens (no row is written for an open
    # one); `MaskedNetwork.apply_mask` applies it as one carrier swap, so leaf-first holds by construction
    check_closed(factory, domain, mask_from_prepared(domain, prepared))
    net = MaskedNetwork(factory, domain)
    commit = sma.apply_transaction(
        ledger, net, prepared, verdict_rows(prepared), store=store, crash_at=crash_at
    )
    return commit, net


def _passed(judged):
    return any(r["future_ok"] and r["retention_ok"] for r in judged)


def _rows_of(ledger, kind, seed, prepared):
    return [
        r
        for r in ledger.events()
        if r.get("kind") == kind
        and r.get("seed") == seed
        and all(r.get(k) == prepared[k] for k in ("sleep_id", "tick", "mask_digest"))
    ]


def resolve_saved(ledger, net, prepared, reader, problem, seed, *, arm="fresh"):
    """(d)'s re-solve (2.6 red, A5): does the network SAVED under `prepared` still solve its problem on
    `future_d`, the set nothing has read, with no regrowth and no new teaching? `net` is the restored
    `MaskedNetwork`; `reader` routes on its population, learning OFF. Refused before the set is opened: a
    spent seed; a mask (b) did not judge on this seed; no commit row; a network that is not the committed
    one (its complete state against the commit's `state_digest`, so a save that lost a carrier refuses); an
    arm already read. The `open` row lands BEFORE the read, so a crash leaves the read used. `twin` is the
    control: the process that saved the network reads the same set. Returns the result row. The planted
    population only, today: the posed actors' own save path is P4 wiring, not built."""
    _need(arm in RESOLVE_ARMS, f"unknown arm {arm!r}")
    _need(seed not in FUTURE_D_SPENT, f"future_d on seed {seed} is spent (A5, 2026-12-23)")
    judged = [r for r in _rows_of(ledger, FINAL_KIND, seed, prepared) if r["stage"] == "result"]
    _need(judged, f"mask {prepared['mask_digest']} was never judged by (b) on seed {seed}")
    _need(_passed(judged), f"mask {prepared['mask_digest']} failed its judgment by (b)")
    commits = [
        r
        for r in ledger.events()
        if r.get("kind") == "sleep_mask_commit"
        and (r["sleep_id"], r["mask_digest"]) == (prepared["sleep_id"], prepared["mask_digest"])
    ]
    _need(commits, f"mask {prepared['mask_digest']} has no commit row: it was never saved")
    saved = sma.state_digest(net.state())
    _need(
        net.applied == prepared["mask_digest"] and saved == commits[-1]["state_digest"],
        "the restored network is not the committed one",
    )
    if any(r["arm"] == arm for r in _rows_of(ledger, RESOLVE_KIND, seed, prepared)):
        raise jms.SelectionLeak(f"future_d for seed {seed} arm {arm} already read")
    base = {
        "kind": RESOLVE_KIND,
        "seed": seed,
        "arm": arm,
        "problem_id": problem.id,
        "process_id": PROCESS_ID,
        **{k: prepared[k] for k in ("sleep_id", "tick", "mask_digest")},
    }
    ledger.record_event({**base, "stage": "open"})
    fac, reads = net.factory, []
    before = reader.snapshot(fac)
    try:
        for episode in problem.construction_episodes(seed, "future_d", purpose="g6d_resolve"):
            seen = []
            for turn in episode:
                seen.append(tp.Turn(turn.text, turn.role, None))  # the reader never sees a label
                answer = reader.route(fac, tuple(seen))
                if turn.role == "probe":
                    reads.append((answer, turn.label))
    finally:
        reader.restore(fac, before)
    _need(sma.state_digest(net.state()) == saved, "the read changed the saved network")
    row = {
        **base,
        "stage": "result",
        "solved": tp.solved(problem, seed, "future_d", reads),
        "answers": [a for a, _ in reads],
    }
    ledger.record_event(row)
    return row


def decide_d(ledger, seed, prepared):
    """(d) on one seed, from the lake: PASS only if the fresh process solved it AND gave the twin's own
    answers; a missing arm (a crash, or never run), two arms from one process, or two problems is REFUSED,
    never a pass."""
    got = {
        r["arm"]: r
        for r in _rows_of(ledger, RESOLVE_KIND, seed, prepared)
        if r["stage"] == "result"
    }
    missing = [a for a in RESOLVE_ARMS if a not in got]
    if missing:
        return "REFUSED", f"no result for {missing}"
    if got["fresh"]["process_id"] == got["twin"]["process_id"]:
        return "REFUSED", "both arms ran in one process"
    if got["fresh"]["problem_id"] != got["twin"]["problem_id"]:
        return "REFUSED", "the arms read different problems"
    if got["fresh"]["answers"] != got["twin"]["answers"]:
        return "FAIL", "the fresh process answers differently from the process that saved it"
    if not got["fresh"]["solved"]:
        return "FAIL", "the saved network does not solve its problem on future_d"
    return "PASS", ""


# ================================================================================================
# campaign_b: constructed reds first, then the seeds, then decide_b
# ================================================================================================
def controls_b():
    """C7-C10, C22 and C26 on their constructed inputs (A3 step 1). -> {check: fired}."""
    fx = jms.CoverFixture(k=8, dup=4)
    q_min = (fx.k + 1) / float(fx.n)
    fired = {}
    runs = [jms.run_instance(fx, jms.RED_SEEDS[0] + s, budget=200, q=q_min) for s in range(8)]
    fired["C8"] = (
        all(r["SA"].cost == fx.minimum() for r in runs)
        and jms._sup("C8", [r["random"].cost - r["SA"].cost for r in runs]).met
    )
    bad = jms.run_instance(fx, jms.RED_SEEDS[0], feasibility=False)
    fired["C7"] = not all(
        r.future_ok for a, r in bad.items() if not a.startswith("_") and a != "no_prune"
    )
    fired["C9"] = fx.evaluate(tuple([1] * (fx.n - 1) + [0]))[0] is False
    full = jms._full(fx.n)
    zero = jms.ArmResult("x", full, fx.cost(full), 5, work_per_tick=fx.work_per_tick(full))
    fired["C10"] = jms.net_savings(zero, zero, horizon=100, eval_cost=1.0, restart_cost=0.0) < 0
    try:
        jms.Meter(fx).judge(full)
        fired["C26"] = False
    except jms.SelectionLeak:
        fired["C26"] = True
    d = jms._decide
    cs = jms.constructed_seeds
    fired["C22"] = (
        d(cs({("SA", "cost"): jms._smaller, ("SA", "future_ok"): False})).outcome != "SA"
        and d(cs({("SA", "cost"): jms._smaller, ("SA", "net"): -3.0})).outcome != "SA"
        and d(cs({("random", "cost"): jms._smaller})).outcome == "RANDOM-WIN"
        and d(cs({(a, "future_ok"): False for a in jms.COMPETITORS})).outcome == "UNBUILT"
    )
    return fired


def campaign_b(make_bound, seeds, log, *, horizon, eval_cost, restart_cost, controls=controls_b):
    """(b)'s deciding read on S = 8 seeds: the constructed reds fire FIRST (a failed control halts, A5);
    each seed's problem is built by `make_bound(seed)` (A14 sets frozen inside, before any search), run
    through `run_bound_instance` and folded by `seed_row`; then A3's `decide_b`. H, eval and restart costs
    are the measured session inputs (2.4), required by name."""
    fired = controls()
    if not all(fired.values()):
        return jms.Disposition("REFUSED", f"constructed reds did not fire: {fired}"), []
    rows, runs = [], []
    for seed in seeds:
        res = run_bound_instance(make_bound(seed), seed, log)
        if any(res["_pre_freeze_reads"].values()):
            return jms.Disposition(
                "REFUSED", f"C26: a judging set was read before freeze ({seed})"
            ), runs
        runs.append(res)
        rows.append(
            jms.seed_row(res, horizon=horizon, eval_cost=eval_cost, restart_cost=restart_cost)
        )
    return jms.decide_b(rows, instrument_gates_fired=True), runs


# ================================================================================================
# the planted population on C1-d's real splits (the positive known-minimal-mask fixture)
# ================================================================================================
LABELS = ("GREET", "GOAL")  # delayed_cue.LABELS; C1-d's label is XOR of the two cue bits


def planted_population(seed, *, dup=2, feeds=3, ledger=None):
    """A born population for C1-d on `seed`'s real partition. Units, in unit_id order:
      core   (p, q) detectors, `dup` copies each: fire on every item with that cue pair (generalize);
      memo   one per VALIDATION item: fires only on that exact item (passes validation, not future);
      bridge one unit that also answers the old task (removing it breaks retention: C9 on real data);
      other  one unit of ANOTHER problem (outside the solved-problem domain, never masked).
    Each unit has `feeds` nonzero feed synapses (any one active feed lets it fire), readouts to both
    labels (only its own label's weight nonzero) and one return attachment (weight 0: prunable).
    Returns (factory, birth_rows, spec). Known minimum of the solved domain: 4 core + bridge units, each
    with one feed and its one useful readout: 5 x 3 = 15 (`spec["minimum"]`)."""
    from snn_data_lake.instruments import delayed_cue as dc

    parts, _ = dc.combo_partition("c1d", seed)
    val_items = dc.combo_items(parts["validation"])
    specs = []
    for p in range(2):
        for q in range(2):
            for _ in range(dup):
                specs.append(("core", (p, q), "c1d"))
    for item in val_items:
        specs.append(("memo", tuple(item), "c1d"))
    specs.append(("bridge", None, "c1d"))
    specs.append(("other", None, "ii.xor"))
    units, labels, attachments = [], [], []
    w_feed = [[0.0] * len(specs) for _ in range(feeds + 1)]
    out_eligible = []
    for uid, (role, key, pid) in enumerate(specs):
        if role == "core":
            lab = dc.combo_label("c1d", (key[0], key[1], 0, 0))
        elif role == "memo":
            lab = dc.combo_label("c1d", key)
        else:
            lab = LABELS[0]
        out = [1.0 if label == lab else 0.0 for label in LABELS]
        units.append(
            {
                "unit_id": uid,
                "w_in": [0.0] * 52,
                "threshold": 1.0,
                "window": 4,
                "sign": 1,
                "out": out,
                "active": True,
            }
        )
        for i in range(feeds):
            w_feed[i][uid] = 0.5
        out_eligible.append([True, True])
        attachments.append(
            {
                "source": LABELS[0],
                "target": uid,
                "sign": 1,
                "weight": 0.0,
                "delay": 1,
                "receipt": "0" * 64,
            }
        )
        labels.append((pid, uid))
    factory = {
        "units": units,
        "w_feed": w_feed,
        "out_eligible": out_eligible,
        "attachments": attachments,
    }
    birth_rows = _birth_rows(units, labels, ledger)
    spec = {
        "roles": [s[0] for s in specs],
        "keys": [s[1] for s in specs],
        "problems": [s[2] for s in specs],
        "minimum": 5 * 3,
    }
    return factory, birth_rows, spec


_SITE = {"site": (0.5 / 14, 1.5 / 4), "centre_um": (0.0, 0.0), "density_per_mm2": 2.7e4}


def _birth_rows(units, labels, ledger):
    """Real G7 labels through G3's admission; the IMMORTAL journal rows when a ledger is given."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import make_admission

    adm = make_admission(**_SITE, seed=9000)
    rows = {}
    for batch, pid in enumerate(sorted({p for p, _ in labels})):
        ids = [uid for p, uid in labels if p == pid]
        gu = [
            GrownUnit(
                u["unit_id"],
                tuple(u["w_in"]),
                u["threshold"],
                u["window"],
                u["sign"],
                tuple(u["out"]),
            )
            for u in units
            if u["unit_id"] in ids
        ]
        labs, _ = adm(
            gu, pid, batch, resolve_problem=lambda p: p in tp.PROBLEMS, known_unit=lambda u: False
        )
        if ledger is not None:
            ledger.record_units(gu, labs, pid, batch)
        else:
            for lab in labs:
                rows[lab["unit_id"]] = {
                    **lab,
                    "position": list(lab["position"]),
                    "problem_id": pid,
                    "origin": "born",
                }
    return ledger.birth_records() if ledger is not None else rows


class PlantedReader:
    """The planted population's reader: a unit FIRES on a probe iff it is active, has an active feed
    synapse (each feed evaluated through `grown_code._psp`, so the WorkCounter sees real kernel calls,
    and an inactive feed is skipped) and its role matches the item; the answer is the label with the
    largest positive summed readout weight, else None. Stateless: snapshot is None. `refit` charges
    nothing extra (the readout is already fit) and returns the factory unchanged."""

    def __init__(self, spec):
        from snn_data_lake.instruments import delayed_cue as dc

        self.spec, self.dc = spec, dc
        self._items = {dc.combo_text("c1d", it): tuple(it) for it in dc.combo_items(dc.COMBOS)}
        self.refits = 0

    def snapshot(self, factory):
        return None

    def restore(self, factory, state):
        return None

    def refit(self, factory, teach_epochs):
        self.refits += 1
        return factory

    def _fires(self, factory, j, role_ok):
        from snn_data_lake.growth import grown_code

        if not factory["units"][j]["active"] or not role_ok:
            return False
        for row in factory["w_feed"]:
            if row[j] != 0.0 and row[j] * grown_code._psp(1.0, 1.0) > 0.0:
                return True
        return False

    def _vote(self, factory, matches):
        votes = [0.0] * len(LABELS)
        for j, ok in enumerate(matches):
            if self._fires(factory, j, ok):
                for k in range(len(LABELS)):
                    if factory["out_eligible"][j][k]:
                        votes[k] += factory["units"][j]["out"][k]
        best = max(range(len(LABELS)), key=lambda k: votes[k])
        return LABELS[best] if votes[best] > 0 else None

    def route(self, factory, turns):
        item = self._items[turns[-1].text]
        matches = []
        for role, key in zip(self.spec["roles"], self.spec["keys"]):
            matches.append((role == "core" and key == item[:2]) or (role == "memo" and key == item))
        return self._vote(factory, matches)

    def route_old(self, factory, item):
        """The old task: every old item is answered by the bridge unit alone (its label LABELS[0])."""
        matches = [role == "bridge" for role in self.spec["roles"]]
        return self._vote(factory, matches) == LABELS[0]


OLD_ITEMS = tuple(
    f"old-{i}" for i in range(8)
)  # the legacy task's frozen held-out order (A14 parity)


def planted_bound(seed, *, ledger=None, dup=2, feeds=3):
    """One planted instance on C1-d's real splits; A14's sets are frozen here, BEFORE any search."""
    factory, birth_rows, spec = planted_population(seed, dup=dup, feeds=feeds, ledger=ledger)
    domain = solved_domain(factory, birth_rows, "c1d")
    reader = PlantedReader(spec)
    retention = jms.RetentionSets.for_legacy(OLD_ITEMS)
    bound = BoundMaskProblem(
        factory,
        domain,
        tp.PROBLEMS["c1d"],
        seed,
        reader,
        retention,
        retention_route=lambda r, fac, item: r.route_old(fac, item),
    )
    return bound, spec


def main():
    import tempfile
    from pathlib import Path

    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    seed = 12101
    bound, spec = planted_bound(seed)
    n_units = sum(1 for e in bound.domain if e[0] == "unit")
    assert n_units == len(spec["roles"]) - 1, "the other problem's unit is outside the domain"
    full = jms._full(bound.n)
    assert bound.evaluate(full)[0], "the full population solves C1-d validation and keeps retention"
    bridge = next(
        i for i, e in enumerate(bound.domain) if e == ("unit", spec["roles"].index("bridge"))
    )
    assert not bound.evaluate(tuple(0 if i == bridge else 1 for i in range(bound.n)))[0], (
        "C9 on real splits"
    )
    with tempfile.TemporaryDirectory() as d:
        log = FinalJudgmentLog(Ledger(Path(d) / "brain_lake.bin", BudgetValues(first=52, beta=1.5)))
        res = run_bound_instance(bound, seed, log)
        try:
            log.consume(seed, "SA", res["_prepared"]["SA"], res["SA"].mask, bound.judge)
            raise AssertionError("a second final judgment must be refused")
        except jms.SelectionLeak:
            pass
        # (d)'s seam: the judged SA winner saved through A12's transaction and restored
        row = res["_prepared"]["SA"]
        store = {"checkpoint": MaskedNetwork(bound.factory, bound.domain).checkpoint()}
        _, net = save_winner(log.ledger, bound.factory, bound.domain, row, store=store)
        restored, write = sma.restore_mask(log.ledger.events(), store)
        assert restored["state"] == net.state() and not write, (
            "committed winner restores as applied"
        )
        assert sma.mask_committed(log.ledger.events(), row["sleep_id"], row["mask_digest"])
    assert res["SA"].evaluations == res["random"].evaluations == res["_B"]
    assert res["SA"].future_ok and res["SA"].retention_ok
    assert res["greedy"].cost <= res["no_prune"].cost
    # the one-pass ceiling (jointly necessary duplicates all dropped at once) shows on the planted
    # redundancy: the incumbent's winner is infeasible and its untouched judgment reds
    assert not res["incumbent"].future_ok
    assert spec["minimum"] <= res["SA"].cost < res["no_prune"].cost
    assert res["no_prune"].work_per_tick > res["SA"].work_per_tick
    assert not any(res["_pre_freeze_reads"].values())
    fired = controls_b()
    assert all(fired.values()), fired
    print(
        f"g6_mask_binding self-check OK: C1-d seed {seed} domain {bound.n} elements ({n_units} units); "
        f"B={res['_B']}; C no_prune {res['no_prune'].cost} incumbent {res['incumbent'].cost} greedy "
        f"{res['greedy'].cost} random {res['random'].cost} SA {res['SA'].cost} (planted minimum "
        f"{spec['minimum']}); work/tick no_prune {res['no_prune'].work_per_tick:.2f} greedy "
        f"{res['greedy'].work_per_tick:.2f} SA {res['SA'].work_per_tick:.2f}; C9 bridge red; durable judgment refused twice; SA winner saved + restored via A12; controls {sorted(fired)}"
    )


if __name__ == "__main__":
    main()
