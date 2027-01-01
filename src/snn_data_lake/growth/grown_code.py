"""specs/022 T111 (G3) P1: the encoding contract's GROWN SEGMENT.

Pre-registration: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.3. The taught learner's frozen code
(`text_features(text, 52)` -> `rank_code`, 52 integer spike ranks) is byte-identical forever; widening it would
re-bucket every word (2.9 C1's red). Grown units add a SEPARATE segment instead: each grown unit j integrates the
frozen code's PSPs over integer steps of its own window and fires at its first-spike latency t_j (no spike = no
contribution); each label neuron reads it as PSP(t_post_g - t_j). The 52 ranks are never re-ranked with it.

Contract, all pure functions over immutable units (no RNG, no state carried between stimuli):
- `latency(unit, ranks, tau)` -- a capacity unit's latency is a function of (the frozen code, its parameters);
- `column_latencies(units, ranks, tau, gamma)` -- COL's causal E/I coupling (G7's amendment (h)); gamma = 0 is BATCH9;
- `segment_psp(units, ranks, tau, t_post_g)` -- the segment in unit_id order, never insertion order;
- `grown_version(units)` -- crc32 over every unit's parameters in unit_id order, active flag included, so it
  changes on every admission, silencing or output-weight change;
- `apply_unit_row(units, row)` -- moves the segment one journal step (admit / out / silence) and REFUSES a
  reused unit_id or a stored output synapse that violates the unit's Dale sign (2.9 C17's restore half);
- `admit_rows(segment, units, label_rows, ticket)` -- THE single append: a ticketed, label-matched batch only;
- `clip_to_sign(w, sign)` -- the deposit half of C17: E outputs >= 0, I outputs <= 0 (D9).

The port that feeds this segment into `SpikingInteractionLearner` lands after R2's P1 (OWNERS.md landing order);
this module is the segment it will call.

distinct-from: growth/srm_neuron.py and growth/lif_neuron.py -- those are STATEFUL step neurons (membrane carried
  across steps, reset/refractory kernels, their own eps kernel); a grown capacity unit here is the STATELESS
  first-crossing of the learner's own PSP kernel over one frozen rank code, so its latency is a pure function the
  redo and the certificate's lift can recompute exactly. Disclosed for the panel as a P2 question: if the column
  arc (P4) needs LIF dynamics, the unit kind adopts lif_neuron there rather than growing a third neuron here.
distinct-from: faculties/astrocyte_modulation.py, gates/perf_baseline.py, growth/placement.py,
  instruments/prior_drift_harness.py, sensorimotor/rank_order_coding.py -- read 2026-10-04 (the duplicate guard's
  hits): a glial gain relay, a bytes-per-unit measurement, GRN placement, a planted wiring control and a Van Rossum
  matcher; none computes a grown unit's latency segment.
"""

import contextlib
import copy
import functools
import hashlib
import json
import math
import struct
import zlib
from dataclasses import dataclass, replace

from snn_data_lake.plasticity.r_stdp import (
    accumulate_anticausal,
    accumulate_causal,
    decay_eligibility,
    reward_deltas,
)

GRADIENT_CLAIM = {
    "GrownReturnPort.apply": (
        "LOCAL",
        "Calls the existing canonical R-STDP operations over local pre/post eligibility and one scalar reward; no error or forward weight is transported.",
    ),
}


@dataclass(frozen=True)
class MemoryCell:
    """What a memory unit (G3, 2026-12-28) holds in `GrownUnit.pre` in place of links: it hears its own past
    beside its words. Every one-turn reading of a unit already stops at a non-empty `pre`."""

    cell: str
    source = None  # no other unit


@dataclass(frozen=True)
class GrownUnit:
    unit_id: int  # minted at admission, never reused
    w_in: tuple  # one input weight per frozen-code synapse; frozen after admission
    threshold: float
    window: int  # integer steps the unit integrates over; no crossing inside it = no spike
    sign: int  # Dale sign from the unit's label (+1 E, -1 I); write-once per unit_id
    out: tuple  # one output synapse per label neuron (the only weights that learn after admission)
    active: bool = True
    pre: tuple = ()  # grown_cascade.Link tuple, fixed at admission, never rewritten (option A, 2026-12-05)
    depth: int = 0  # stored at admission: 0 without links, else 1 + the deepest source's depth
    chain: int = (
        0  # stored at admission: 0 without links, else the earliest step its deepest chain can act
    )

    @property
    def cell(self):
        """The neuron_zoo.MEMORY_KINDS name of a memory unit; "" for every other unit."""
        return self.pre[0].cell if self.pre and type(self.pre[0]) is MemoryCell else ""

    def silenced(self):
        return replace(self, active=False)


def _psp(dt, tau):
    return math.exp(-dt / tau) if dt > 0 else 0.0


def once_for(memo, key, make):
    """`make()`, computed once for each `key` and kept in the list `memo` for the last two keys (a brain and
    its staged copy). A key holds the objects themselves, compared by identity (numbers by value), so it is
    for objects that are replaced when they change, as a population's tuple of frozen units is. A scope
    or a feed value edited in place is not seen: put in a new object (reviewer A, for G10's set grant)."""
    for known, answer in list(memo):
        if all(
            a is b or type(a) in (int, float) and a == b for a, b in zip(known, key, strict=True)
        ):
            return answer
    answer = make()
    memo[:] = [*memo[-1:], (key, answer)]
    return answer


_QUIET = []  # `kept_latencies`: {ranks: the answer with no arrival}, of the last two unit tuples
_CHECKED = []  # `validate_population`: {unit id: unit}, of the last two checked populations
_QUIET_ENTRIES = 4_000_000  # texts times units kept for one unit tuple (8 bytes each)
#: row G11: `_latencies` works out only the units whose words are present (`_word_index`). No answer changes.
#: Off; `shared_home.teach(words=True)` sets it (P3: off by default; owner = thread "Make saved-answer checks
#: affordable at scale"; expires 2027-02-28, by then on for practice or gone)
WORD_INDEX = False
_INDEX = []  # `_word_index` of the last two unit tuples
_SLACK = 1e-9  # relative, far above rounding: a drive this close under a threshold may reach it


def _drive(unit, ranks, tau, t, *, afferents=None):
    """The unit's PSP-weighted drive from the frozen code at step t (one expression for latency and the column)."""
    base = sum(w * _psp(t - r, tau) for w, r in zip(unit.w_in, ranks) if w != 0.0)
    if afferents is None:
        return base
    return base + sum(w * _psp(t - arrival, tau) for arrival, w in afferents.get(unit.unit_id, ()))


def latency(unit, ranks, tau, *, afferents=None, _cascade=False):
    """The unit's first-spike step: the first t in 1..window where the PSP-weighted frozen input reaches threshold.
    A linked unit (non-empty `pre`) is REFUSED, whatever `afferents` holds, unless the cascade evaluator itself is
    the caller (`_cascade`, set only by grown_cascade._node_latency; reviewers C + D, 2026-12-05). `_cascade` is a
    MARKER, not a guard: any caller could pass it, so no caller but the cascade may."""
    if unit.pre and not _cascade:
        raise ValueError(
            f"unit {unit.unit_id}: a unit with links is evaluated by grown_cascade, not alone"
        )
    for t in range(1, unit.window + 1):
        if _drive(unit, ranks, tau, t, afferents=afferents) >= unit.threshold:
            return t
    return None


def column_latencies(units, ranks, tau, gamma, *, afferents=None):
    """COL's wiring (G7's dated amendment (h)): one batch of k E units (sign +1) and exactly one I unit (sign -1),
    evaluated causally step by step, every unit spiking at most once, EARLIER steps' spikes only. An E unit's
    drive is its frozen-code drive minus gamma*theta_e*psp(t - t_I) once the I unit has spiked (I->E); the I
    unit's gains gamma*theta_I*psp(t - t_e) per spiked E unit (E->I). gamma is ONE fixed constant (never learned);
    gamma = 0 is BATCH9 and reproduces `latency` byte-identically. A silenced unit never spikes. All units share
    one window. Returns {unit_id: latency or None} in unit_id order."""
    units = sorted(
        units, key=lambda u: u.unit_id
    )  # unit_id order, never the caller's (bytes, not just ==)
    if any(u.pre for u in units):
        raise ValueError("a column with links is one node of grown_cascade.cascade_latencies")
    inhibitory = [u for u in units if u.sign < 0]
    if len(inhibitory) != 1:
        raise ValueError(f"a column has exactly one inhibitory unit, got {len(inhibitory)}")
    if len({u.window for u in units}) != 1:
        raise ValueError("a column shares one window")
    inh, spiked = inhibitory[0], {}
    for t in range(1, inh.window + 1):
        new = {}
        for u in units:
            if u.unit_id in spiked or not u.active:
                continue
            v = _drive(u, ranks, tau, t, afferents=afferents)
            if u is inh:
                v += (
                    gamma
                    * u.threshold
                    * sum(_psp(t - te, tau) for e, te in spiked.items() if e != u.unit_id)
                )
            elif inh.unit_id in spiked:
                v -= gamma * u.threshold * _psp(t - spiked[inh.unit_id], tau)
            if v >= u.threshold:
                new[u.unit_id] = t
        spiked.update(
            new
        )  # spikes of step t act from step t + 1 (psp(0) = 0): the evaluation is causal
    return {u.unit_id: spiked.get(u.unit_id) for u in units}


def segment_psp(units, ranks, tau, t_post_g, *, afferents=None):
    """Each unit's PSP onto the label neurons, in unit_id order; silenced or non-spiking units give 0.0."""
    if any(u.pre for u in units):
        from snn_data_lake.growth.grown_cascade import cascade_latencies

        times = cascade_latencies(units, ranks, tau, afferents=afferents)
        return [
            _psp(t_post_g - times[k], tau) if times[k] is not None else 0.0 for k in sorted(times)
        ]
    out = []
    for u in sorted(units, key=lambda u: u.unit_id):
        t = latency(u, ranks, tau, afferents=afferents) if u.active else None
        out.append(_psp(t_post_g - t, tau) if t is not None else 0.0)
    return out


def latencies(units, ranks, tau, *, afferents=None):
    """Each unit's latency (None = no spike), in unit_id order: the grown part of the certificate's lift."""
    if any(u.pre for u in units):
        from snn_data_lake.growth.grown_cascade import cascade_latencies

        times = cascade_latencies(units, ranks, tau, afferents=afferents)
        return [times[k] for k in sorted(times)]
    return [
        latency(u, ranks, tau, afferents=afferents) if u.active else None
        for u in sorted(units, key=lambda u: u.unit_id)
    ]


def kept_latencies(units, ranks, tau, *, afferents=None):
    """`latencies`, for the reads and lessons: they time every unit in the brain, heard or not. With no
    arrival on its way the answer is a function of (units, ranks, tau) alone, so it is computed once per
    text for a tuple of units."""
    if type(units) is not tuple or any((afferents or {}).values()):
        return _latencies(units, ranks, tau, afferents)
    quiet, text = once_for(_QUIET, (units, tau), dict), tuple(ranks)
    if text not in quiet:
        if (len(quiet) + 1) * len(units) > _QUIET_ENTRIES:
            quiet.clear()
        quiet[text] = tuple(_latencies(units, ranks, tau, afferents))
    return list(quiet[text])


def _latencies(units, ranks, tau, afferents):
    """`latencies`, bit for bit, on one table of the code's PSPs per step: the same terms in the same order."""
    if any(u.pre for u in units):
        from snn_data_lake.growth.grown_cascade import cascade_latencies

        times = cascade_latencies(units, ranks, tau, afferents=afferents)
        return [times[k] for k in sorted(times)]
    steps = range(1, max((u.window for u in units), default=0) + 1)
    psps = [[_psp(t - r, tau) for r in ranks] for t in steps]

    def first(u):
        code = [(k, w) for k, (w, _) in enumerate(zip(u.w_in, ranks)) if w != 0.0]
        arrivals = () if afferents is None else afferents.get(u.unit_id, ())
        for t, psp in zip(steps[: u.window], psps):
            v = sum(w * psp[k] for k, w in code)
            if arrivals:
                v += sum(w * _psp(t - arrival, tau) for arrival, w in arrivals)
            if v >= u.threshold:
                return t
        return None

    if WORD_INDEX and type(units) is tuple:
        order, *index = once_for(_INDEX, (units, tau), lambda: _word_index(units, tau))
        times = [None] * len(order)
        for n in _within_reach(*index, ranks, len(steps), afferents):
            times[n] = first(order[n]) if order[n].active else None
        return times
    return [first(u) if u.active else None for u in sorted(units, key=lambda u: u.unit_id)]


@contextlib.contextmanager
def every_unit():
    """Inside, every unit is worked out, and nothing that was kept before is taken."""
    global WORD_INDEX
    was, kept, WORD_INDEX = WORD_INDEX, list(_QUIET), False
    _QUIET.clear()
    try:
        yield
    finally:
        WORD_INDEX, _QUIET[:] = was, kept


@functools.lru_cache(maxsize=65536)
def _lines_needed(w_in, threshold, tau):
    """(needs, keys) of a unit without links, for texts whose ranks are whole numbers, no two the same: it never
    reaches its threshold while any line of `needs` is silent, nor while all of `keys` are. None: nothing
    can be said. At one step the arrivals of such a text have different ages of 1 or more, so the most that some lines
    can drive is the largest weight at age 1, the next at age 2 and so on; a weight below 0 only takes away."""
    bar = threshold - _SLACK * (abs(threshold) + sum(map(abs, w_in)))
    if not (math.isfinite(bar) and bar > 0 and tau > 0):
        return None
    heard = {k: w for k, w in enumerate(w_in) if w > 0}

    def silent(without):
        left = sorted((w for k, w in heard.items() if k not in without), reverse=True)
        return sum(w * _psp(age, tau) for age, w in enumerate(left, 1)) < bar

    needs, keys = frozenset(k for k in heard if silent({k})), []
    for k in sorted(heard, key=lambda k: (-heard[k], k)):
        if silent(keys):
            break
        keys.append(k)
    return needs, tuple(keys)


def _word_index(units, tau):
    """The active units by the input lines they can't do without: (all units in unit_id order, {unit id: place},
    the places always looked at, {line: [(place, every line it needs)]}). A unit stands under one line it needs,
    the one with the fewest units so far, or else under all its `keys`."""
    order = sorted(units, key=lambda u: u.unit_id)
    place, always, by_line = {u.unit_id: n for n, u in enumerate(order)}, [], {}
    for n, u in enumerate(order):
        found = _lines_needed(u.w_in, u.threshold, tau) if u.active else ((), ())
        if found is None:
            always.append(n)
            continue
        needs, keys = found
        if needs:
            keys = (min(needs, key=lambda k: (len(by_line.get(k, ())), k)),)
        for k in keys:
            by_line.setdefault(k, []).append((n, needs))
    return order, place, always, by_line


def _within_reach(place, always, by_line, ranks, steps, afferents):
    """The places of the units that may fire on `ranks` within `steps`: every other active one can't. One with
    an arrival on its way is always looked at."""
    if any(type(r) is not int for r in ranks) or len(set(ranks)) != len(ranks):
        return range(len(place))
    sounding = {k for k, r in enumerate(ranks) if r < steps}
    near = {n for k in sounding for n, needs in by_line.get(k, ()) if sounding.issuperset(needs)}
    near.update(always)
    near.update(place[uid] for uid, arrive in (afferents or {}).items() if arrive and uid in place)
    return near


def grown_version(units):
    """crc32 over every unit's parameters in unit_id order (little-endian doubles, the active flag included)."""
    crc = 0
    for u in sorted(units, key=lambda u: u.unit_id):
        blob = struct.pack("<qdqb?", u.unit_id, u.threshold, u.window, u.sign, u.active)
        blob += struct.pack(f"<{len(u.w_in)}d", *u.w_in) + struct.pack(f"<{len(u.out)}d", *u.out)
        if u.pre:  # packed only when non-empty: every unlinked segment's crc is unchanged
            blob += struct.pack("<qq", u.depth, u.chain)
            blob += u.cell.encode("ascii")  # empty for a linked unit
            for lk in () if u.cell else u.pre:
                blob += struct.pack(
                    "<qbqdd", lk.source, lk.sign, lk.delay, lk.weight, lk.distance_um
                )
                blob += struct.pack("<d", lk.um_per_step)
        crc = zlib.crc32(blob, crc)
    return crc


def _require_sign(uid, sign):
    if sign not in (1, -1) or isinstance(sign, bool):
        raise ValueError(f"unit {uid}: Dale sign must be exactly +1 or -1, got {sign!r}")


def _require_finite(uid, what, values):
    bad = [i for i, x in enumerate(values) if not math.isfinite(x)]
    if bad:
        raise ValueError(f"unit {uid}: {what} synapse {bad[0]} is not finite ({values[bad[0]]!r})")


def clip_to_sign(w, sign, uid=None, *, band=None, prior=None):
    """Dale's sign at a deposit: an E unit's output synapses stay >= 0, an I unit's <= 0. A sign other
    than exactly +-1 or a non-finite synapse is REFUSED, never clipped (cp1 #17: NaN passes both
    comparisons and would survive a clip).

    `band` (grown output band, DESIGN grown-output-band-DESIGN-1206.md 2.1; None = today's rule byte
    for byte): the RATCHET clip. Each synapse's magnitude is capped at max(band, |prior|), `prior`
    being its value before the deposit: inside the band it stays inside, above it it never grows."""
    _require_sign(uid, sign)
    _require_finite(uid, "output", w)
    out = [max(x, 0.0) if sign > 0 else min(x, 0.0) for x in w]
    if band is None:
        return out
    _require_finite(uid, "prior output", prior)
    caps = [max(float(band), abs(p)) for p in prior]
    return [math.copysign(min(abs(x), c), x) if x else x for x, c in zip(out, caps, strict=True)]


def label_band(learner):
    """The label-weight band in force on `learner` (grown output band DESIGN 2.2): its stack
    consolidation's w_max, or None (no stack, or a stack with no consolidation: NO BAND). The one place
    the deposit side and band_margin read the band; capacity_certificate.stack_basis's log["w_max"]
    is pinned equal by a red."""
    cons = getattr(getattr(learner, "stack", None), "_cons", None)
    return None if cons is None else float(cons._w_max)


def _check_unit(u, out):
    """Admission and restore: sign exactly +-1, every input and output synapse and the threshold finite,
    every output synapse on the unit's Dale side; each refusal names the unit and the synapse."""
    _require_sign(u.unit_id, u.sign)
    if isinstance(u.window, bool) or not isinstance(u.window, int) or u.window < 1:
        raise ValueError(f"unit {u.unit_id}: window must be a positive int, got {u.window!r}")
    _require_finite(u.unit_id, "input", u.w_in)
    _require_finite(u.unit_id, "threshold", (u.threshold,))
    _require_finite(u.unit_id, "output", out)
    bad = [i for i, x in enumerate(out) if (u.sign > 0 and x < 0) or (u.sign < 0 and x > 0)]
    if bad:
        raise ValueError(f"unit {u.unit_id}: output synapse(s) {bad} violate Dale sign {u.sign:+d}")


def apply_unit_row(units, row):
    """One journal step on an immutable segment; returns the new tuple sorted by unit_id."""
    by_id = {u.unit_id: u for u in units}
    op = row["op"]
    if op == "admit":
        u = row["unit"]
        if u.unit_id in by_id:
            raise ValueError(f"unit {u.unit_id}: unit_id already admitted (ids are never reused)")
        _check_unit(u, u.out)
        if u.pre or u.depth or u.chain:
            from snn_data_lake.growth.grown_cascade import check_links

            check_links(u, by_id)
        by_id[u.unit_id] = u
    elif op == "out":
        u = by_id[row["unit_id"]]
        out = tuple(float(x) for x in row["out"])
        _check_unit(u, out)
        by_id[u.unit_id] = replace(u, out=out)
    elif op == "silence":
        from snn_data_lake.growth.grown_cascade import check_silence

        check_silence(
            units, row["unit_id"]
        )  # ABSOLUTE: an active reader refuses it (2026-12-05 condition 7)
        by_id[row["unit_id"]] = by_id[row["unit_id"]].silenced()
    else:
        raise ValueError(f"unknown unit-row op {op!r}")
    return tuple(by_id[k] for k in sorted(by_id))


def turns_digest(turns):
    """sha256 over an episode's turns, text and role in order: what a memory unit's state is a function of."""
    source = json.dumps([[t[0], t[1]] for t in turns], separators=(",", ":"))
    return hashlib.sha256(source.encode()).hexdigest()


def reconstruct_state(units, turns, digest):
    """The state of every memory unit at the end of an episode, from its journaled row alone: the row's turns
    and its `memory` digest. Refused as stale_state when the turns are not the ones that were stepped, also
    where the state itself would come out the same (g3-growth-loop.md, amendments 2026-10-06 and 2026-12-28)."""
    from snn_data_lake.growth.neuron_zoo import MemoryCells

    if turns_digest(turns) != digest:
        raise ValueError("stale_state: the turns are not the ones the memory units stepped")
    cells = MemoryCells(units)
    for text, role, *_ in turns:
        cells.step(text, role)
    return cells.state()


def admit_rows(segment, units, label_rows, ticket):
    """THE single append point of the grown segment (2026-10-04 amendment): returns the segment with `units`
    admitted, and REFUSES unless `ticket` (G7's AdmissionTicket from `require_admissible`) covers exactly these
    label rows, unchanged, and has not been spent. Each unit's Dale sign must be its label's sign. The new
    segment is built whole first and the ticket is consumed last, so any refusal appends nothing and spends
    nothing; the label gate precedes every append by construction."""
    label_rows = list(label_rows)
    sign_of = {r["unit_id"]: r["sign"] for r in label_rows}
    if sorted(sign_of) != sorted(u.unit_id for u in units):
        raise ValueError("the units and their label rows name different unit ids")
    for u in units:
        if u.sign != sign_of[u.unit_id]:
            raise ValueError(
                f"unit {u.unit_id}: Dale sign {u.sign:+d} differs from its label's {sign_of[u.unit_id]:+d}"
            )
    for u in units:
        segment = apply_unit_row(segment, {"op": "admit", "unit": u})
    ticket.consume(label_rows)
    return segment


def _return_need(value, reason):
    if not value:
        raise ValueError("G9 return refused: " + reason)


#: the return carrier's keys in the pre-split order (step 2a keeps the saved tree byte-identical)
PORT_LEARNED_KEYS = ("factory", "rows", "weights")
PORT_EPISODE_KEYS = (
    "eligibility",
    "pre",
    "post",
    "pending",
    "clock",
    "last_event_id",
    "reset_count",
)
PORT_STATE_KEYS = PORT_LEARNED_KEYS + PORT_EPISODE_KEYS


class SparseRows:
    """A per-row episode vector that stores only rows with activity (port step 2d-i, A+B 21:56Z):
    a dict keyed by row index; a missing row reads as `default` (0.0 for eligibility, None for spike
    times). A value equal to the default is not stored (a negative zero IS stored, so the dense form
    is byte-identical). Length is the row count; iteration is the dense form in row order. Memory
    is bounded by the rows that received activity this episode, not by the population; cleared at
    reset."""

    __slots__ = ("n", "default", "items")

    def __init__(self, n, default, items=None):
        self.n, self.default, self.items = n, default, {} if items is None else items

    @classmethod
    def from_dense(cls, values, default):
        out = cls(len(values), default)
        for k, v in enumerate(values):
            out[k] = v
        return out

    def _resting(self, v):
        if self.default is None:
            return v is None
        return type(v) is float and v == 0.0 and math.copysign(1.0, v) > 0

    def __len__(self):
        return self.n

    def __getitem__(self, k):
        if not 0 <= k < self.n:
            raise IndexError(k)
        return self.items.get(k, self.default)

    def __setitem__(self, k, v):
        if not 0 <= k < self.n:
            raise IndexError(k)
        if self._resting(v):
            self.items.pop(k, None)
        else:
            self.items[k] = v

    def __iter__(self):
        return (self.items.get(k, self.default) for k in range(self.n))

    def dense(self):
        return list(self)

    def clear(self):
        self.items.clear()

    def __eq__(self, other):
        return list(self) == list(other)

    __hash__ = None


class ReturnLearned:
    """The LEARNED half of a return port (multi-problem port step 2a): factory (provenance and
    wiring record), rows and weights. It persists with the population; episode views share it."""

    def __init__(self, factory, rows, weights):
        self.factory, self.rows, self.weights = factory, rows, weights


class GrownReturnPort:
    """Plastic afferents on ACTUAL born targets; the frozen input/out tables remain distinct."""

    def __init__(self, units, birth_rows, source_ids, source_signs, attachments, rule, wiring=None):
        """`wiring` (multi-problem port design r2 item 2, PR 30 b86631ef): None = today's rule (any
        attached source to any target). Else a pure function `(source_id, unit) -> bool`, consulted
        ONCE per attachment here, when the return row is created, never at a read. Its identity
        (module:qualname) and the rows it refused are recorded in `factory`, so a restore with a
        different predicate is refused (`load_state_dict` compares factories). Only a plain
        module-level function is accepted, so the name identifies it; a changed body needs a new
        name. The None path adds
        no key: its state is byte-identical to the port before the hook."""
        units = tuple(sorted(units, key=lambda u: u.unit_id))
        ids = tuple(u.unit_id for u in units)
        _return_need(units and len(ids) == len(set(ids)), "actual unique targets required")
        _return_need(
            type(source_ids) is tuple
            and source_ids
            and all(type(x) is str and x for x in source_ids)
            and len(source_ids) == len(set(source_ids)),
            "ordered real source IDs",
        )
        _return_need(
            type(source_signs) is dict
            and set(source_signs) == set(source_ids)
            and all(type(x) is int and x in (-1, 1) for x in source_signs.values()),
            "explicit source Dale signs required",
        )
        _return_need(
            type(rule) is dict
            and set(rule) == {"lr", "a_plus", "a_minus", "tau_plus", "tau_minus", "tau_e"}
            and all(type(v) is float and math.isfinite(v) and v > 0 for v in rule.values()),
            "complete existing R-STDP parameters",
        )
        _return_need(
            type(birth_rows) is dict and set(birth_rows) == set(ids),
            "one actual immutable birth row per target",
        )
        for u in units:
            _check_unit(u, u.out)
            row = birth_rows[u.unit_id]
            _return_need(
                type(u.active) is bool
                and row["origin"] in {"born", "constructed"}
                and row["unit_id"] == u.unit_id
                and row["sign"] == u.sign
                and tuple(row["w_in"]) == u.w_in
                and row["threshold"] == u.threshold
                and row["window"] == u.window,
                "target/birth identity or frozen input changed",
            )
        _return_need(
            type(attachments) in (list, tuple) and attachments,
            "no default or zero-dimensional return projection",
        )
        rows, seen = [], set()
        for row in attachments:
            _return_need(
                type(row) is dict
                and set(row) == {"source", "target", "sign", "weight", "delay", "receipt"},
                "typed attachment fields required",
            )
            key = (row["source"], row["target"])
            _return_need(
                key not in seen
                and row["source"] in source_ids
                and type(row["target"]) is int
                and row["target"] in ids,
                "duplicate/unknown attachment endpoint",
            )
            _return_need(
                type(row["sign"]) is int
                and row["sign"] == source_signs[row["source"]]
                and type(row["weight"]) is float
                and math.isfinite(row["weight"])
                and row["weight"] * row["sign"] >= 0,
                "nonfinite or wrong-source-sign attachment",
            )
            _return_need(
                type(row["delay"]) is int
                and row["delay"] >= 0
                and type(row["receipt"]) is str
                and len(row["receipt"]) == 64
                and all(c in "0123456789abcdef" for c in row["receipt"]),
                "actual delay/attachment-source receipt required",
            )
            rows.append(dict(row))
            seen.add(key)
        refused = []
        if wiring is not None:
            import sys
            import types

            # a recorded name must identify the predicate (A, 2026-12-05): only a plain module-level
            # function with no bound parameters (no lambda, partial, closure, nested or default)
            mod = sys.modules.get(getattr(wiring, "__module__", None))
            _return_need(
                type(wiring) is types.FunctionType
                and wiring.__qualname__ == wiring.__name__ != "<lambda>"
                and wiring.__closure__ is None
                and wiring.__defaults__ is None
                and wiring.__kwdefaults__ is None
                and getattr(mod, wiring.__name__, None) is wiring,
                "wiring must be a plain module-level function with no bound parameters",
            )
            by_id = {u.unit_id: u for u in units}
            kept = []
            for row in rows:
                (kept if wiring(row["source"], by_id[row["target"]]) is True else refused).append(
                    row
                )
            _return_need(kept, "wiring refused every return row: no return projection")
            rows = kept
        _return_need(set(r["target"] for r in rows) == set(ids), "every target must be attached")
        factory = {
            "sources": list(source_ids),
            "signs": dict(source_signs),
            "targets": list(ids),
            "birth_rows": [[uid, copy.deepcopy(birth_rows[uid])] for uid in ids],
            "attachments": copy.deepcopy(rows),
            "rule": dict(rule),
        }
        if wiring is not None:
            factory["wiring"] = f"{wiring.__module__}:{wiring.__qualname__}"
            factory["wiring_refused"] = [[r["source"], r["target"]] for r in refused]
        self._learned = ReturnLearned(factory, rows, [r["weight"] for r in rows])
        self._episode_init()

    # port build step 2a (A+B 2026-12-05 21:22Z): the LEARNED half lives in `_learned` (persists
    # with the population); this object is the actor's EPISODE view and holds no learned value.
    factory = property(lambda self: self._learned.factory)
    rows = property(lambda self: self._learned.rows)
    weights = property(lambda self: self._learned.weights)

    def _episode_init(self):
        n = len(self._learned.rows)
        self.eligibility = SparseRows(n, 0.0)
        self.pre = SparseRows(n, None)
        self.post = SparseRows(n, None)
        self.pending = []
        self.clock = 0.0
        self.last_event_id = None
        self.reset_count = 0

    def validate_population(self, units):
        """{unit id: unit}, once every unit is checked against its birth row. Both are fixed at birth: one
        tuple of units is checked once against one factory (its two lists only grow or are replaced)."""
        if type(units) is not tuple:
            return self._validate_population(units)
        targets, births = self.factory["targets"], self.factory["birth_rows"]
        key = (units, targets, len(targets), births, len(births))
        return dict(once_for(_CHECKED, key, lambda: self._validate_population(units)))

    def _validate_population(self, units):
        by_id = {u.unit_id: u for u in units}
        _return_need(
            set(by_id) == set(self.factory["targets"]),
            "target membership changed without journaled port rebind",
        )
        births = dict(self.factory["birth_rows"])
        for uid, u in by_id.items():
            _check_unit(u, u.out)
            born = births[uid]
            _return_need(
                tuple(born["w_in"]) == u.w_in
                and born["sign"] == u.sign
                and born["threshold"] == u.threshold
                and born["window"] == u.window,
                "frozen target semantics changed",
            )
        return by_id

    def _delivered_rows(self, delivered):
        """G10 alpha route (DESIGN g10-composition-alpha-route-DESIGN-1206.md r1 section 1): each
        delivered (source, offset) names a source this port knows and a positive int offset RELATIVE
        to the event start. Returns [(row index, offset)] for every row of a delivered source."""
        _return_need(
            type(delivered) in (list, tuple)
            and all(
                type(d) in (list, tuple)
                and len(d) == 2
                and d[0] in self.factory["sources"]
                and type(d[1]) is int
                and d[1] >= 1
                for d in delivered
            )
            and len({d[0] for d in delivered}) == len(delivered),
            "delivered packets: known distinct sources at positive int relative offsets",
        )
        offset = {d[0]: d[1] for d in delivered}
        return [(k, offset[r["source"]]) for k, r in enumerate(self.rows) if r["source"] in offset]

    def context(self, units, start, *, neutered=False, delivered=()):
        """Relative arrivals feed the SAME grown-code PSP/latency functions. `delivered` (alpha
        route): buffered packets of this event, added at their relative offset exactly (never as
        start + offset, which rounds at large clocks), whatever `neutered` says about the queue."""
        by_id = self.validate_population(units)
        _return_need(
            type(start) is float and math.isfinite(start) and start >= self.clock,
            "actual monotone attempt clock required",
        )
        result = {uid: [] for uid in sorted(by_id)}
        if not neutered:
            for row_index, arrival in self.pending:
                row = self.rows[row_index]
                if by_id[row["target"]].active:
                    result[row["target"]].append((arrival - start, self.weights[row_index]))
        for row_index, offset in self._delivered_rows(delivered):
            row = self.rows[row_index]
            if by_id[row["target"]].active:
                result[row["target"]].append((float(offset), self.weights[row_index]))
        return result

    def apply(
        self,
        *,
        event_id,
        units,
        packet,
        target_latencies,
        start,
        end,
        reward,
        learn,
        eligible,
        neutered=False,
        delivered=(),
        per_event=False,
        unit_credit=None,
    ):
        """Called ONLY by the actual owner after one common R2 row admission.

        `per_event` (eligibility row r1, A+B 2026-12-06 21:42Z): True when the owning actor's bind
        factory carries `"trace": "per_event"`; False = the pre-marker rule, byte-equal.
        `unit_credit` (alpha row (b) r1, A+B 2026-12-06 22:15Z; None = the read-RPE rule on every row):
        {"rows": keyed row indices, "units": {unit_id: (should, peak, t_peak, theta)}, "m": margin,
        "band": w_max or None}. On those rows the third factor is the TARGET UNIT's own error, never
        `reward`: depress (-1) when it fired (peak > theta - m) and should not, on this event's causal
        eligibility (or, with no crossing, the pre trace at t_peak); potentiate (+1) when it should
        fire and peak < theta + m, on the pre trace at t_peak = start + the earliest peak-drive step;
        no change when correct. A row with no pre in this event has e = 0. Requires `per_event`.

        packet comes from the real readout's selected neuron post_spike. Target
        post times come from its real context-aware GrownUnit first crossings.
        No expected-answer label is accepted by this input.
        """
        by_id = self.validate_population(units)
        _return_need(
            type(event_id) is str and event_id and event_id != self.last_event_id,
            "missing/duplicate admitted event",
        )
        _return_need(
            type(start) is float
            and type(end) is float
            and math.isfinite(start)
            and math.isfinite(end)
            and self.clock <= start < end,
            "actual bounded interval",
        )
        _return_need(
            type(learn) is bool
            and type(neutered) is bool
            and type(reward) is float
            and math.isfinite(reward),
            "typed local third factor",
        )
        _return_need(
            type(eligible) is tuple
            and len(eligible) == len(self.rows)
            and all(type(x) is bool for x in eligible),
            "full G6 projection mask, including every plastic afferent",
        )
        _return_need(
            type(target_latencies) is dict and set(target_latencies) == set(by_id),
            "complete actual target latency reading",
        )
        for uid, t in target_latencies.items():
            _return_need(
                t is None or type(t) is int and 1 <= t <= by_id[uid].window,
                "invalid target first crossing",
            )
        _return_need(
            type(packet) is tuple
            and len(packet) == 2
            and packet[0] in self.factory["sources"]
            and type(packet[1]) is float
            and math.isfinite(packet[1])
            and start <= packet[1] < end,
            "actual selected readout post spike required",
        )
        local = copy.deepcopy(
            (
                self.weights,
                self.eligibility,
                self.pre,
                self.post,
                self.pending,
                self.clock,
                self.last_event_id,
            )
        )
        try:
            rule = self.factory["rule"]
            if per_event:
                # eligibility row r1 (A+B 2026-12-06 21:42Z): one trace per event, no decay; tau_e is
                # UNUSED here. A pairing forms only from times inside this event (Q1).
                self.eligibility.clear()
            else:
                decay_eligibility(self.eligibility, start - self.clock, rule["tau_e"])
            for k, offset in self._delivered_rows(delivered):  # alpha route: pre before this
                self.pre[k] = start + offset  # event's post, so a later crossing pairs causally
            source, spike = packet
            for k, row in enumerate(self.rows):
                t = target_latencies[row["target"]]
                if t is not None and by_id[row["target"]].active:
                    self.post[k] = start + t
                    if (
                        self.pre[k] is not None
                        and learn
                        and eligible[k]
                        and (not per_event or self.pre[k] >= start)
                    ):
                        accumulate_causal(
                            self.eligibility,
                            ((k, self.post[k] - self.pre[k]),),
                            rule["a_plus"],
                            rule["tau_plus"],
                        )
                if source == row["source"] and not neutered:
                    arrival = spike + row["delay"]
                    self.pending.append((k, arrival))
                    self.pre[k] = arrival
                    if (
                        self.post[k] is not None
                        and learn
                        and eligible[k]
                        and (not per_event or self.post[k] >= start)
                    ):
                        accumulate_anticausal(
                            self.eligibility,
                            ((k, self.post[k] - arrival),),
                            rule["a_minus"],
                            rule["tau_minus"],
                        )
            if learn and not neutered:
                credited = frozenset() if unit_credit is None else frozenset(unit_credit["rows"])
                _return_need(not credited or per_event, "unit credit needs the per-event trace")
                deltas = reward_deltas(self.eligibility, reward, rule["lr"])
                for k, row in enumerate(self.rows):
                    if eligible[k] and by_id[row["target"]].active:
                        if k in credited:
                            self.weights[k] = self._credited(
                                k, row, unit_credit, start, target_latencies, rule
                            )
                            continue
                        self.weights[k] = clip_to_sign(
                            [self.weights[k] + deltas[k]], row["sign"], row["target"]
                        )[0]
            if per_event:  # consumed once by this event's teach; nothing survives the event
                self.eligibility.clear()
            self.clock, self.last_event_id = end, event_id
            self._validate_state()
        except BaseException:
            # the learned weights are restored IN PLACE on the learned half (step 2a: `weights` is
            # a read-only view of it, shared with the population)
            weights, *episode = local
            self._learned.weights[:] = weights
            (
                self.eligibility,
                self.pre,
                self.post,
                self.pending,
                self.clock,
                self.last_event_id,
            ) = episode
            raise

    def _credited(self, k, row, credit, start, target_latencies, rule):
        """Alpha row (b): row k's new weight under its target unit's own error (see `apply`)."""
        should, peak, t_peak, theta = credit["units"][row["target"]]
        if should is None:  # unit-to-answer path r1: no role (B1, tie rule) -> no credit
            return self.weights[k]
        m, pre = credit["m"], self.pre[k]
        t_ref = start + t_peak
        if pre is None or pre < start or t_ref <= pre:
            e_ref = 0.0  # no arrival in this event before the reference step: nothing pairs
        else:
            e_ref = rule["a_plus"] * math.exp(-(t_ref - pre) / rule["tau_plus"])
        if should and peak < theta + m:
            err, e = 1.0, e_ref
        elif not should and peak > theta - m:
            err = -1.0
            e = self.eligibility[k] if target_latencies[row["target"]] is not None else e_ref
        else:
            return self.weights[k]
        prior = self.weights[k]
        band = credit["band"]
        return clip_to_sign(
            [prior + rule["lr"] * err * e],
            row["sign"],
            row["target"],
            band=band,
            prior=None if band is None else [prior],
        )[0]

    def _validate_state(self):
        n = len(self.rows)
        _return_need(
            type(self.weights) is list
            and len(self.weights) == n
            and all(
                type(v) is SparseRows and len(v) == n
                for v in (self.eligibility, self.pre, self.post)
            ),
            "return state shape changed",
        )
        _return_need(
            all(
                type(v) is float and math.isfinite(v)
                for v in [*self.weights, *self.eligibility.items.values()]
            ),
            "nonfinite return state",
        )
        _return_need(
            all(
                type(t) is float and math.isfinite(t)
                for t in [*self.pre.items.values(), *self.post.items.values()]
            ),
            "invalid spike history",
        )
        _return_need(
            all(w * r["sign"] >= 0 for w, r in zip(self.weights, self.rows, strict=True)),
            "restored attachment sign mismatch",
        )
        _return_need(
            type(self.pending) is list
            and all(
                type(p) is tuple
                and len(p) == 2
                and type(p[0]) is int
                and 0 <= p[0] < n
                and type(p[1]) is float
                and math.isfinite(p[1])
                for p in self.pending
            ),
            "invalid full pending return queue",
        )
        _return_need(
            type(self.clock) is float
            and math.isfinite(self.clock)
            and self.clock >= 0
            and type(self.reset_count) is int
            and self.reset_count >= 0,
            "invalid clock/reset count",
        )
        _return_need(
            self.last_event_id is None or type(self.last_event_id) is str and self.last_event_id,
            "invalid return event identity",
        )

    def _flat(self):
        """The one-object form of the carrier (learned + episode, in the pre-split key order), so
        the saved tree is byte-identical to the port before step 2a."""
        flat = object.__new__(type(self))
        flat.__dict__.update(
            {
                k: v.dense() if type(v) is SparseRows else copy.deepcopy(v)
                for k, v in ((k, getattr(self, k)) for k in PORT_STATE_KEYS)
            }
        )
        return flat

    def state_dict(self):
        from snn_data_lake.readout.interaction_learning import _encode_state

        self._validate_state()
        return {"schema": "g9.return.v1", "tree": _encode_state(self._flat())}

    def load_state_dict(self, carrier):
        from snn_data_lake.readout.interaction_learning import _merge_state

        _return_need(
            type(carrier) is dict
            and set(carrier) == {"schema", "tree"}
            and carrier["schema"] == "g9.return.v1",
            "return carrier schema",
        )
        flat = self._flat()
        _merge_state(flat, carrier["tree"])
        saved = flat.__dict__
        _return_need(
            saved["factory"] == self.factory and saved["rows"] == self.rows,
            "carrier factory/source/target/attachment provenance changed",
        )
        staged = copy.deepcopy(self)
        staged._learned.weights[:] = saved["weights"]
        _return_need(
            all(type(saved[k]) is list for k in ("eligibility", "pre", "post")),
            "return state shape changed",
        )
        for k in PORT_EPISODE_KEYS:
            v = saved[k]
            if k in ("eligibility", "pre", "post"):
                v = SparseRows.from_dense(v, 0.0 if k == "eligibility" else None)
            setattr(staged, k, v)
        staged._validate_state()
        self._learned.weights[:] = staged._learned.weights
        for k in PORT_EPISODE_KEYS:
            setattr(self, k, getattr(staged, k))

    def _episode_flat(self):
        flat = object.__new__(type(self))
        flat.__dict__.update(
            {
                k: v.dense() if type(v) is SparseRows else copy.deepcopy(v)
                for k, v in ((k, getattr(self, k)) for k in PORT_EPISODE_KEYS)
            }
        )
        return flat

    def episode_state(self):
        """The EPISODE half alone (port step 2d-i P1: an actor carrier on a shared population; the
        learned half rides once, in the population carrier). Dense on save, over every row."""
        from snn_data_lake.readout.interaction_learning import _encode_state

        self._validate_state()
        return {"schema": "g9.return.episode.v1", "tree": _encode_state(self._episode_flat())}

    def load_episode_state(self, carrier):
        """Restore the episode half only; the learned half is never written. Refuses a carrier
        whose entries name a row this population lacks (or omit one it holds)."""
        from snn_data_lake.readout.interaction_learning import _merge_state

        _return_need(
            type(carrier) is dict
            and set(carrier) == {"schema", "tree"}
            and carrier["schema"] == "g9.return.episode.v1",
            "return episode carrier schema",
        )
        flat = self._episode_flat()
        _merge_state(flat, carrier["tree"])
        saved = flat.__dict__
        n = len(self.rows)
        _return_need(
            all(
                type(saved[k]) is list and len(saved[k]) == n
                for k in ("eligibility", "pre", "post")
            ),
            "episode carrier names a row the population lacks",
        )  # a pending entry naming an absent row is refused by _validate_state below
        staged = object.__new__(type(self))
        staged._learned = self._learned
        for k in PORT_EPISODE_KEYS:
            v = saved[k]
            if k in ("eligibility", "pre", "post"):
                v = SparseRows.from_dense(v, 0.0 if k == "eligibility" else None)
            setattr(staged, k, v)
        staged._validate_state()
        for k in PORT_EPISODE_KEYS:
            setattr(self, k, getattr(staged, k))

    def view(self):
        """A second EPISODE view on the same learned half, with fresh episode state."""
        other = object.__new__(type(self))
        other._learned = self._learned
        other._episode_init()
        return other

    def view_on(self, learned):
        """An episode view of this port's kind on another learned half (port step 2d-i: the
        population's), with fresh episode state sized to that half's rows."""
        other = object.__new__(type(self))
        other._learned = learned
        other._episode_init()
        return other

    @classmethod
    def episode_view(cls, learned):
        """An episode view of this kind on a learned half, for an actor that holds no units of its
        own (G10 N39 B3 r3 (a): the unit-less join reads the population through the one port kind)."""
        other = object.__new__(cls)
        other._learned = learned
        other._episode_init()
        return other

    def eligible_circuits(self):
        """Explicit G6-facing source-owned identities, not a whole-Brain census."""
        return tuple(
            {
                "circuit": "g9.return",
                "source": r["source"],
                "target": r["target"],
                "index": k,
                "plastic": True,
            }
            for k, r in enumerate(self.rows)
        )

    def prune_pending(self, tau):
        """Drop the carried arrivals no later read can feel (lens D ticket 2026-12-15: `pending` grew
        one entry per row per event on a long-lived actor). Every reader of `context` starts at or
        after `clock` and evaluates steps t >= 1 through `_psp`, which only falls with dt, so an
        arrival `a` with exp(-(clock + 1 - a) / tau) == 0.0 adds exactly zero to every later drive:
        dropping it leaves every latency and drive byte-equal. Arrivals after `clock` are kept.
        `tau` is the reading learner's PSP constant (PosedActor passes its reader's; the chat learner
        that reads the published context must share it, checked at publish)."""
        _return_need(type(tau) is float and math.isfinite(tau) and tau > 0, "positive finite tau")
        self.pending[:] = [
            (k, a)
            for k, a in self.pending
            if a > self.clock or _psp(1.0 - (a - self.clock), tau) != 0.0  # the read's own form
        ]

    def reset_context(self):
        """Journaled explicit context reset; learned weights remain, counted honestly."""
        for v in (self.eligibility, self.pre, self.post):
            v.clear()
        self.pending.clear()
        self.reset_count += 1


# ---- manifest ------------------------------------------------------------------------------------


def declare_ports(manifest):
    """FCC E5 registrant (phase 3): the return source -- the grown units' drives back to the brain."""
    from snn_data_lake.engine.wiring_manifest import Port
    from snn_data_lake.readout import _IXN_INTENTS

    # Owner drawing connection 6 (return): GrownReturnPort -- plastic afferents on ACTUAL born
    # targets -- read back as one drive per chat intent: the (9,) dense surface the CONSUMER
    # reads (posed_problem's chat_grown_drives); the per-unit afferent payload is EVENT-grade
    # detail the dense shape does not carry (DESIGN-E5.md 3.6's disclosure). The consumer
    # (interaction_learning.declare_ports) declares the sink and THE edge. Shape DERIVED from the
    # intents table, never retyped. Region "cortex" is this module's GROWN_NEURON_ANNEX label
    # (brain_atlas, owner D-543): the grown units' cortical placement is what the label records.
    manifest.declare_port(
        "grown_code",
        Port(
            name="return_out",
            region="cortex",
            shape=(len(_IXN_INTENTS),),
            dtype="f4",
            unit="drive",
            encoding="VEC_DENSE",
            kind="OUT",
            declaring_module="grown_code",
            delivery_policy="all-or-none",
        ),
    )


def main():
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, text_features

    texts = [
        "cat dog sun sky",
        "cat dog sky sun",
        "dog cat sun sky",
        "dog cat sky sun",
        "hello there",
        "sky",
    ]

    def ranks(n_in, t):
        return tuple(
            SpikingInteractionLearner(["A"], n_in=n_in, seed=9900).encode(text_features(t, n_in))
        )

    assert [ranks(52, t) for t in texts] == [ranks(52, t) for t in texts]
    changed = sum(ranks(52, t) != ranks(62, t)[:52] for t in texts)
    assert changed == len(texts), f"red: widening 52 -> 62 must change every probe code ({changed})"
    u = GrownUnit(1, tuple([2.0] + [0.0] * 51), 1.0, 12, -1, (-0.2,))
    try:
        apply_unit_row((u,), {"op": "out", "unit_id": 1, "out": (0.3,)})
        raise AssertionError("red: a sign-violating restore must be refused")
    except ValueError:
        pass
    assert grown_version((u,)) != grown_version((u.silenced(),))
    print(
        f"grown_code: C1 red {changed}/{len(texts)} codes change on widening; C17 restore red fires"
    )


if __name__ == "__main__":
    main()
