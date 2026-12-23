"""KernelTick -- the two-phase deterministic tick over KernelState (specs/022 T014, FR-005):
propagate -> deliver -> rotate, fixed partition count P per lineage, integer synaptic
accumulation, bundles keyed (pre, partition, delay), per-partition delay rings.

THE DETERMINISM SHAPE (research.md D6, NEST virtual-process form). Every unit belongs to
exactly one of P partitions (unit_index % P -- static, documented, and grown units join
EXISTING partitions by the same rule). Each partition OWNS its units' delivery: a spike is
routed to the TARGET partition's delay ring between phases, and only the owner drains its own
ring into its own accumulators -- single-writer per accumulator, so threads never contend, and
the accumulator is INTEGER (fixed-point weights at `frac_bits`), so the sum is order-invariant
outright. The membrane update is elementwise float32 (no cross-unit reduction), deterministic
at any thread count by construction. Byte-identical trains across T in {1..16} at fixed P is
T015's gate (`gates/determinism_gate.py`); this module carries the mechanism.

P-VS-GROWTH RULE (SYNTHESIS L1, verbatim intent): P is FIXED for the life of a lineage.
Grown units are assigned to existing partitions by the same index rule; the resulting
imbalance is MEASURED (`partition_imbalance()`, provenance-tagged) and rises honestly rather
than being rebalanced silently -- renegotiating P is a NEW lineage with a recorded baseline
break. P itself is DERIVED at landing from a measured saturation sweep on the pinned host
(`--derive-p`, recorded to tools/kernel_partition_baseline.json), never picked (P1).

THE COCKPIT ROW IS DEFERRED TO CUTOVER, on purpose: the cockpit renders the LIVE brain's
snapshot through provenance-tagged accessors, and this kernel is not on the live tick yet --
rendering a bench number beside live rows is exactly the dashboard lie PROVENANCE exists to
prevent (the dead-E-STOP incident's sibling). The metric + its provenance string ship HERE;
the row lands when the kernel joins the live snapshot.

EQUATION OWNERSHIP (the T013 P2 disposition, honored): the leaky integrate-and-fire step
below is the VECTORIZED form of `growth/lif_neuron.py`'s per-instance equation -- that module
remains the cited equation owner and its scalar form retires at cutover with a parity A/B.
No constant is picked here: decay, thresholds (state.thr), reset and frac_bits are the
caller's, and frac_bits' binding value is T015's measurement (D6: fractional bits MEASURED
vs FP64).
D4 PHASE A (2026-11-06, lanes/tickets/D4-DYNAMICS/PREREG.md sha e28354d7bfcb): that step now lives
in the LIF neuron-model plug-in `LIF` below (`_lif_integrate`/`_lif_fire`/`_lif_reset`, HEAD's
arithmetic op for op, byte-identical on the recorded fixtures), and `_propagate` calls it. "One LIF
mechanism in the KERNEL" is the whole claim (A1.B4): it is NOT the scalar `LIFNeuron.step`, which
clamps v and integrates nothing while refractory and leaks toward v_rest, where this kernel keeps
integrating during refraction (only firing is gated); they agree only at refrac_ticks 0, v_rest 0
(PREREG 1.6, the T013 cutover debt, disclosed, not closed). Two LIF copies are KEPT ON PURPOSE and
must never be routed through the plug-in: `reservoir/recurrent_pool.py::_FloatTwin.step` (the
float-accumulation broken twin, which exists to diverge) and
`gates/determinism_gate.py::_run_fp64_reference` (the independent FP64 oracle); either one through
the plug-in would make the control the method under test (P8).
P3 DATED EXEMPTION (A1.B1, A2.N-1): the plug-in function is CALLED on every reservoir tick; the
`models=` GENERALITY has no second consumer yet. Disposition `wire`; reason "plug-in contract
awaiting D4 Phase B (non-LIF ports + pilot on the posed path)"; since = the int3 sha this lands on
(recorded by the landing commit); expiry = the closing record of the next pushed arc after the one
this lands in. At expiry, unless Phase B's credit-branch landing commit has merged, this is REVERTED
(the LIF step inlined back into `_propagate`, R1 proving the revert byte-identical). Review-enforced:
`dormancy_gate.EXEMPT` keys whole modules and this module is reachable.

THE RESIDENCY HOOK IS DELETED (2026-09-09, T068 LOSS). This tick had one residency branch --
`KernelTick(..., resident=<bool mask>)` gated FIRING and routed a non-resident target's charge into
`pending[p]` -- for the activation-driven paging layer of specs/022 T066. That layer was measured
(evidence/s5-paging-null.md 3.4) at a 35.2x median tick cost against a 3.0x bound fixed before the
run and DELETED on its null; the mask branch went with it, because with the pager gone `resident`
could only ever be `None`. The measurement that made this deletion non-optional rather than tidy-up:
with page-ins and evictions ablated to zero, the mask branch's OWN tick was still 2.5-3.4x the
incumbent's -- it consumed the entire cost budget before a single page-in. A successor paging row
does NOT inherit this branch; it inherits that decomposition. What remains below is the incumbent
path, byte for byte, which is what `resident=None` always ran. `compile_bundles` is untouched and
remains ONE compiler, used by `Synapses.__init__`.
"""

# distinct-from: reservoir/cortical_microcircuit.py -- a fixed 8-population Potjans-Diesmann
#   circuit with its own internal stepping; this is the general SoA substrate tick.
# distinct-from: engine/signal_ring.py -- transport of lake-bound RECORDS between faculties;
#   the delay rings here carry spike BUNDLES inside one kernel.
# distinct-from: growth/neuron_zoo.py -- per-object model population (see T013 disposition);
#   D4 Phase A's plug-in record here is the kernel's SoA step, not a zoo adapter (the zoo's
#   retirement into the SoA registry is D4 Phase B, not landed).
# distinct-from: plasticity/r_stdp.py -- its _FanOut/Calibration machinery parallelizes its
#   OWN plasticity math with a measured serial/parallel crossover; a learning-rule execution
#   detail, never a substrate tick or delivery transport.
# distinct-from: faculties/access_consciousness.py -- workspace BROADCAST delivery (_head_only is
#   that contract's red); content routing between faculties, not spikes between units.
# distinct-from: substrate/lake_migrate.py, growth/neurogenesis_engine.py,
#   faculties/counterfactual_sim.py -- matched on shared vocabulary (dispositions, crc identity);
#   none steps a substrate. All sites read.

from __future__ import annotations

import functools
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PARTITION_BASELINE = REPO / "tools" / "kernel_partition_baseline.json"

#: the cockpit provenance string for the imbalance metric (rendered at cutover, not before)
IMBALANCE_PROVENANCE = (
    "kernel_tick.partition_imbalance: max/mean unit count over the lineage's fixed P "
    "(unit_index % P; grown units join existing partitions -- imbalance rises honestly, "
    "never silently rebalanced)"
)


# distinct-from: faculties/percept_surprise.py::declare_ports, faculties/raphe_serotonin.py::
#   declare_ports -- manifest REGISTRANTS: they declare typed faculty ports on the wiring manifest
#   and compile nothing; no weight, no delay, no ring key.
# distinct-from: growth/basic_components.py::Connections.update -- an in-place bounded weight
#   CHANGE (add dw, mask, clip) on a dense matrix; this quantizes a static edge list ONCE into
#   routing bundles and never moves a weight.
# distinct-from: infra/brain_bundle.py::BrainBundle.predict -- "bundle" there is a named
#   collection of trained brains being routed to; here a bundle is (pre, partition, delay) ->
#   posts/qweights inside one kernel.
# distinct-from: growth/ng_snn.py::decide -- the ONE argmax decision rule over an NG-SNN rate
#   matrix; a readout, not a delivery table. All five sites read 2026-09-08.
def _checked_edges(pre, post, weight, delay, n_units, max_delay):
    """THE ONE COMPILER's refusals (P2), shared by `compile_bundles` and `patch_bundles`: parallel
    arrays, endpoints in [0, n_units), delay >= 1 and <= max_delay (None derives it from the edges).
    Returns the int64/float64 arrays and the ring size."""
    import numpy as np

    pre = np.asarray(pre, dtype=np.int64)
    post = np.asarray(post, dtype=np.int64)
    weight = np.asarray(weight, dtype=np.float64)
    delay = np.asarray(delay, dtype=np.int64)
    if not (len(pre) == len(post) == len(weight) == len(delay)):
        raise ValueError("pre/post/weight/delay must be parallel arrays")
    if len(pre) and (
        pre.min() < 0 or pre.max() >= n_units or post.min() < 0 or post.max() >= n_units
    ):
        raise ValueError("synapse endpoint out of range")
    if len(delay) and delay.min() < 1:
        raise ValueError(
            "delays are in ticks and start at 1 (a 0-delay edge would deliver inside "
            "its own propagate phase)"
        )
    md = int(max_delay if max_delay is not None else (delay.max() if len(delay) else 1))
    if len(delay) and delay.max() > md:
        raise ValueError("a delay exceeds max_delay")
    return pre, post, weight, delay, md


def _quantise(weight, frac_bits):
    """THE ONE quantisation (P2): q = rint(w * 2^frac_bits) as int64, for the compile, the patch and
    the edge digests alike."""
    import numpy as np

    return np.rint(np.asarray(weight, dtype=np.float64) * (1 << int(frac_bits))).astype(np.int64)


def _frozen(posts, q):
    """A bundle's (posts, q), set read-only (C+D, 2026-12-05): a transaction copy and a posed fork
    share the bundle arrays, so an in-place write must raise instead of reaching the live table. A
    reservoir learning rule that writes weights would need real copy-on-write; this flag makes that
    announce itself."""
    posts.flags.writeable = False
    q.flags.writeable = False
    return posts, q


def share_table(syn):
    """A copy of `syn` that SHARES the read-only bundle arrays: a shallow dict of bundles and fresh
    `by_pre` lists, so a patch or a recompile of the copy replaces tuples and never reaches the
    original (C+D (i): only the bundle arrays are shared)."""
    import copy

    dup = copy.copy(syn)
    dup.bundles = dict(syn.bundles)
    dup.by_pre = {p: list(entries) for p, entries in syn.by_pre.items()}
    return dup


def compile_bundles(pre, post, weight, delay, n_units, p_parts, frac_bits, max_delay=None):
    """THE ONE BUNDLE COMPILER (specs/022 T066, P2). Factored out of `Synapses.__init__` so the
    constructor and the pager's per-block page-in share one compiler rather than two that drift:
    a block compiled on page-in must produce bundles byte-identical to the ones the whole-table
    constructor would have produced, or a paged run could not be byte-identical to a resident
    twin. Returns `(bundles, by_pre)`; the caller owns where they land.

    Every refusal lives here, so it binds the per-block compile too: parallel arrays, an endpoint
    outside [0, n_units), a delay below 1 (it would deliver inside its own propagate phase), and a
    delay above `max_delay` (which would collide in a ring slot before its drain). `max_delay=None`
    derives it from the edges, which is the constructor's default; the pager passes the table's
    own value so a block with short delays cannot silently shrink the rings.
    """
    import numpy as np

    pre, post, weight, delay, _md = _checked_edges(pre, post, weight, delay, n_units, max_delay)
    q = _quantise(weight, frac_bits)
    part = post % int(p_parts)
    #: (pre, partition, delay) -> (post_idx array, qweight array)
    bundles: dict[tuple[int, int, int], tuple] = {}
    order = np.lexsort((post, delay, part, pre))
    keys = np.stack([pre[order], part[order], delay[order]], axis=1)
    if len(order):
        edges = np.nonzero(np.any(np.diff(keys, axis=0) != 0, axis=1))[0] + 1
        starts = [0] + edges.tolist() + [len(order)]
        for a, b in zip(starts[:-1], starts[1:]):
            k = (int(keys[a, 0]), int(keys[a, 1]), int(keys[a, 2]))
            sel = order[a:b]
            bundles[k] = _frozen(post[sel].copy(), q[sel].copy())
    #: pre -> [(partition, delay, key)] for O(out-bundles) routing on a spike
    by_pre: dict[int, list[tuple[int, int, tuple]]] = {}
    for k in bundles:
        by_pre.setdefault(k[0], []).append((k[1], k[2], k))
    return bundles, by_pre


class TableWideChange(ValueError):
    """A patch would change a table-wide value (a delay above the table's max_delay, which needs new
    ring sizes, or another frac_bits): the caller falls back to a full `compile_bundles`, logged."""


def plan_patch(syn, touched, old_edges, new_edges, n_units, frac_bits):
    """INCREMENTAL COMPILE (docs/handoff/INCREMENTAL-COMPILE-DESIGN-1205.md r1, C+D confirmed): the
    bundles a change to the incoming edges of the `touched` targets makes, without writing. Every
    changed edge must have its post in `touched`; `old_edges` are ALL the table's edges into those
    targets and `new_edges` all of the staged ones, each (pre, post, weight, delay), in the order the
    full compile lists them (so equal posts keep that order). Returns {key: (posts, q) or None}
    for every key whose content changes (None = the bundle empties). Refusals: the full compile's
    (`_checked_edges`) on the new edges at the table's own ring size, and TableWideChange for a delay
    above it or another frac_bits. O(changed bundles x their length), independent of N."""
    import numpy as np

    if int(frac_bits) != syn.frac_bits:
        raise TableWideChange("REFUSED: a patch cannot change frac_bits (full compile)")
    pre, post, weight, delay = (np.asarray(x) for x in new_edges)
    if len(delay) and int(np.max(delay)) > syn.max_delay:
        raise TableWideChange("REFUSED: a delay above the table's max_delay (full compile)")
    pre, post, weight, delay, _md = _checked_edges(pre, post, weight, delay, n_units, syn.max_delay)
    targets = np.asarray(sorted(int(t) for t in touched), dtype=np.int64)
    if len(post) and not np.all(np.isin(post, targets)):
        raise ValueError("REFUSED: a staged edge's post is not a touched target")
    q = _quantise(weight, frac_bits)
    part = post % syn.p_parts
    new_keys = list(zip(pre.tolist(), part.tolist(), delay.tolist()))
    o_pre, o_post, _ow, o_delay = (np.asarray(x, dtype=np.int64) for x in old_edges)
    keys = set(new_keys) | set(
        zip(o_pre.tolist(), (o_post % syn.p_parts).tolist(), o_delay.tolist(), strict=True)
    )
    by_key = {}  # the staged edges grouped by key once (D: no rescan per key)
    for j, key in enumerate(new_keys):
        by_key.setdefault(key, []).append(j)
    plan, removed = {}, 0
    for key in sorted(keys):
        posts, qs = syn.bundles.get(key, (np.empty(0, np.int64), np.empty(0, np.int64)))
        keep = ~np.isin(posts, targets)
        removed += int(np.count_nonzero(~keep))
        sel = np.asarray(by_key.get(key, ()), dtype=np.int64)
        merged_posts = np.concatenate([posts[keep], post[sel]])
        merged_q = np.concatenate([qs[keep], q[sel]])
        order = np.argsort(merged_posts, kind="stable")
        merged_posts = merged_posts[order].astype(np.int64)
        merged_q = merged_q[order].astype(np.int64)
        value = _frozen(merged_posts, merged_q) if len(merged_posts) else None
        old = syn.bundles.get(key)
        same = (old is None and value is None) or (
            old is not None
            and value is not None
            and np.array_equal(old[0], value[0])
            and np.array_equal(old[1], value[1])
        )
        if not same:
            plan[key] = value
    if removed != len(o_pre):  # C: the caller passed every old edge into the touched targets
        raise ValueError(
            f"REFUSED: the old edges passed ({len(o_pre)}) are not the table's entries into the "
            f"touched targets ({removed})"
        )
    return plan


def apply_patch(syn, plan, n_units):
    """Write a `plan_patch` plan into `syn` IN PLACE (the caller passes the sleep-transaction copy's
    table, never the live one) and set its unit count. `by_pre` keeps (partition, delay) order, as
    the full compile leaves it. Returns the undo map {key: old value or None}."""
    undo = {}
    for key, value in plan.items():
        undo[key] = syn.bundles.get(key)
        if value is None:
            syn.bundles.pop(key, None)
        else:
            syn.bundles[key] = value
    for p in sorted({key[0] for key in plan}):
        entries = {e[2] for e in syn.by_pre.get(p, ())}
        entries |= {k for k, v in plan.items() if k[0] == p and v is not None}
        entries -= {k for k, v in plan.items() if k[0] == p and v is None}
        if entries:
            syn.by_pre[p] = [(k[1], k[2], k) for k in sorted(entries)]
        else:
            syn.by_pre.pop(p, None)
    syn.n_units = int(n_units)
    return undo


class Synapses:
    """Static synapse table compiled into delivery bundles keyed (pre, target partition, delay).

    A bundle is the unit of routing: when `pre` fires, one (partition, delay) bundle reference
    lands in the target partition's ring -- delivery then walks the bundle's posts/weights with
    integer adds. Weights are quantized ONCE at `frac_bits` (fixed-point int64), so every later
    accumulation is exact integer arithmetic. The compile itself is `compile_bundles` above --
    ONE compiler, this constructor and the pager's page-in being its two callers."""

    def __init__(self, pre, post, weight, delay, n_units, p_parts, frac_bits, max_delay=None):
        import numpy as np

        d = np.asarray(delay, dtype=np.int64)
        self.n_units, self.p_parts, self.frac_bits = int(n_units), int(p_parts), int(frac_bits)
        self.max_delay = int(max_delay if max_delay is not None else (d.max() if len(d) else 1))
        self.bundles, self.by_pre = compile_bundles(
            pre, post, weight, delay, self.n_units, self.p_parts, self.frac_bits, self.max_delay
        )

    @classmethod
    def empty(cls, n_units, p_parts, frac_bits, max_delay):
        """The empty (0-edge) table. DATED NOTE 2026-09-09 (specs/022 T068): this line used to
        read "the empty table a pager fills block by block (specs/022 T066)"; the paging layer was
        DELETED ON ITS NULL, so there is no pager and no block-by-block fill. What survives is the
        constructor a later INCREMENTAL COMPILE would start from. It has ZERO call sites in the
        tree today -- measured, not assumed, by git grep for the token `.empty(` over the tracked
        *.py set, where every remaining hit is a numpy or torch `.empty`; tests/test_kernel_tick.py
        builds `Synapses(...)` directly (its `_build` helper, and the refusal cases) and never
        reaches this classmethod. `max_delay` is REQUIRED here and has no default: the rings are
        sized from it at KernelTick construction, before a single edge exists, so deriving it from
        the (absent) edges would size the rings to one slot and refuse every later block whose
        delays are longer."""
        return cls([], [], [], [], n_units, p_parts, frac_bits, max_delay)


@dataclass(frozen=True)
class NeuronModel:
    """A neuron-model plug-in (D4 PREREG 1.2): a frozen module-level record, no per-unit state.

    `integrate(arrays, idx, cur, decay, params)` writes `v[idx]` (and the model's own fields);
    `fire(arrays, idx, params)` returns the crossing mask over idx (refraction is NOT its job);
    `reset(arrays, fired, v_reset, params)` writes `v[fired]` (and its own fields). Everything else
    -- draining the accumulator, `cur = inj / scale`, the refractory gate, `refrac`/`last_spike`
    writes -- stays at the `_propagate` call site. Elementwise only: no reduction across units, no
    RNG, no clock, no Python per-unit loop."""

    name: str
    fields: tuple
    params: tuple
    integrate: object
    fire: object
    reset: object
    #: D4 Phase B (A2.N-4's rule, extended): an ADAPTING model raises its own threshold after the probe's
    #: all-fire tick 0, so at gain 1 its later probe ticks are BLIND. It declares the probe-current gain
    #: that keeps >= 2 units firing on every probe tick. 1.0 (LIF) leaves the probe, and so every
    #: Phase A fingerprint, unchanged; any other value enters the crc.
    probe_gain: float = 1.0
    #: the same rule for the probe's START state, as (field, gain) pairs: each named field starts at
    #: PROBE_V * gain instead of rest (`v` included; unnamed, `v` starts at PROBE_V * PROBE_THR). A model
    #: whose threshold reads a field the drive reaches through `v` one tick later (resonate), or whose
    #: `v` is recomputed from its own traces each tick (srm), fires < 2 units on tick 0 at any current
    #: gain otherwise. () leaves the probe unchanged; anything else enters the crc.
    probe_start: tuple = ()


def _lif_integrate(arrays, idx, cur, decay, params):
    import numpy as np

    v = arrays["v"]
    v[idx] = (v[idx] * decay + cur).astype(np.float32)


def _lif_fire(arrays, idx, params):
    return arrays["v"][idx] >= arrays["thr"][idx]


def _lif_reset(arrays, fired, v_reset, params):
    arrays["v"][fired] = v_reset


#: THE LIF plug-in: HEAD's `_propagate` arithmetic op for op and dtype for dtype (PREREG 1.2)
LIF = NeuronModel("lif", (), (), _lif_integrate, _lif_fire, _lif_reset)

#: the behaviour probe (PREREG A1.B5, constants WIDENED by A8.1). Tick 0 fires all 8 units (a reset
#: wrong only above 5 fired is visible), unit 0 lands on v == thr exactly in float32 (0.5*0.5+0.75
#: == 1.0: fire `>` for `>=` is visible), and v_reset is nonzero (-0.3: a reset that writes a
#: literal 0.0 is visible). A probe tick with < 2 fired units is a BLIND probe and raises.
#: Limit (A8.4): a finite probe catches plug-ins that differ ON THE PROBE; one that branches on state
#: outside it (unit count, value range, tick index) still passes -- the R1/F2/F3 byte compares on real
#: trains are the second line.
PROBE_V = (0.5, 2.0, 1.5, 3.0, 2.0, 4.0, 2.5, 6.0)
PROBE_CUR = (0.75, 0.6, 0.9, 1.2, 0.3, 2.0, 0.5, 1.5)
PROBE_THR, PROBE_DECAY, PROBE_V_RESET, PROBE_TICKS = 1.0, 0.5, -0.3, 3


@functools.cache
def behaviour_fingerprint(model):
    """crc32 of (name, params, probe output): after each of PROBE_TICKS ticks of an 8-unit
    KernelState, the bytes of `v`, of every model field and of the fired mask (A1.B5). Cached on the
    frozen record (a pool rebuilds its KernelTick per percept in reset form)."""
    import zlib

    import numpy as np

    from snn_data_lake.reservoir.kernel_state import KernelState

    st = KernelState(
        [("probe", len(PROBE_V))], extra_fields=model.fields
    )  # Phase B: own fields at rest
    a = st.arrays
    a["thr"][:] = PROBE_THR
    a["v"][:] = np.asarray(PROBE_V, dtype=np.float64) * PROBE_THR
    for field, gain in model.probe_start:
        a[field][:] = np.asarray(PROBE_V, dtype=np.float64) * float(gain)
    idx = np.arange(len(PROBE_V), dtype=np.int64)
    cur = np.asarray(PROBE_CUR, dtype=np.float64) * float(model.probe_gain)
    head = [model.name, [list(p) for p in model.params]]
    if model.probe_gain != 1.0:
        head.append(["probe_gain", float(model.probe_gain)])
    if model.probe_start:
        head.append(["probe_start", [[f, float(g)] for f, g in model.probe_start]])
    crc = zlib.crc32(json.dumps(head).encode())
    for t in range(PROBE_TICKS):
        model.integrate(a, idx, cur, PROBE_DECAY, model.params)
        can = np.asarray(model.fire(a, idx, model.params), dtype=bool)
        fired = idx[can]
        if len(fired) < 2:
            raise ValueError(
                f"BLIND probe: {len(fired)} unit(s) fired on probe tick {t} (need >= 2)"
            )
        model.reset(a, fired, PROBE_V_RESET, model.params)
        crc = zlib.crc32(a["v"].tobytes(), crc)
        for field, _dt in model.fields:
            crc = zlib.crc32(a[field].tobytes(), crc)
        crc = zlib.crc32(can.tobytes(), crc)
    return crc


def lif_fingerprint():
    """The canonical LIF fingerprint: what a snapshot WITHOUT `model_fp` means (A2.N-5)."""
    return behaviour_fingerprint(LIF)


def _registry(models, state):
    """D4 Phase B (s1.3, A22): the kernel's model registry, a tuple of distinct-named plug-ins.

    None = (LIF,). A one-model registry runs every unit on that model and needs no `model` field
    (the Phase A shape, a same-name forger included: the fingerprint, not this check, tells it from
    LIF). A registry of two or more needs the state's per-unit `model` field (u1, index into the
    tuple). Every model's own fields must be in the state, and every id in `model` registered."""
    if models is None:
        models = (LIF,)
    if not isinstance(models, tuple) or not models:
        raise ValueError(f"models is a non-empty tuple of NeuronModel plug-ins, got {models!r}")
    if not all(isinstance(m, NeuronModel) for m in models):
        raise ValueError(f"every registry entry is a NeuronModel, got {models!r}")
    if len({m.name for m in models}) != len(models):
        raise ValueError(f"model names repeat in {[m.name for m in models]}")
    for m in models:
        missing = [f for f, _dt in m.fields if f not in state.arrays]
        if missing:
            raise ValueError(f"model {m.name!r} needs state fields {missing} the state lacks")
    if len(models) > 1:
        if "model" not in state.arrays:
            raise ValueError(
                "a registry of several models needs the state's per-unit `model` field"
            )
        if len(state.arrays["model"]) and int(state.arrays["model"].max()) >= len(models):
            raise ValueError("a unit's model id is not in the registry")
    return models


class KernelTick:
    """propagate -> deliver -> rotate over a KernelState. Single mechanism, any thread count."""

    #: the models whose integrate reads `decay` (v * decay + cur); a per-unit decay is refused on any
    #: other model, where it would be silently ignored
    DECAY_MODELS = ("lif", "alif")

    def __init__(
        self,
        state,
        synapses,
        decay,
        v_reset,
        refrac_ticks,
        threads=1,
        models=None,
        unit_decay=None,
    ):
        import numpy as np

        self._models = _registry(models, state)
        if not (0.0 < float(decay) <= 1.0):
            raise ValueError("decay is the caller's per-tick membrane retention in (0, 1]")
        #: per-unit decay (G5 leak-mix row, 2026-12-21; default None = the scalar path, unchanged):
        #: one float32 retention per unit, passed to each (partition, model) group as its slice.
        #: With a vector, the scalar `decay` is not read again: a later write to `self.decay`
        #: changes nothing (without one, `decay` is read live at every tick, as before)
        self.unit_decay = None
        if unit_decay is not None:
            unit_decay = np.array(unit_decay, dtype=np.float32)
            if unit_decay.shape != (state.n_units,):
                raise ValueError(f"REFUSED: unit_decay is one value per unit ({state.n_units})")
            if not np.all((unit_decay > 0.0) & (unit_decay <= 1.0)):
                raise ValueError("REFUSED: every unit_decay entry is a retention in (0, 1]")
            unit_decay.flags.writeable = False
            self.unit_decay = unit_decay
        self.state, self.syn = state, synapses
        self.decay, self.v_reset = float(decay), float(v_reset)
        self.refrac_ticks = int(refrac_ticks)
        self.threads = int(threads)
        self.p_parts = synapses.p_parts
        self.tick_index = 0
        n = state.n_units
        if n != synapses.n_units:
            raise ValueError("state and synapse table disagree on unit count")
        idx = np.arange(n, dtype=np.int64)
        #: static partition membership (the lineage's layout; grown units join by the same rule)
        self._members = [idx[idx % self.p_parts == p] for p in range(self.p_parts)]
        #: D4 Phase B (s1.3): partition p's members grouped by model, one dispatch per group per
        #: tick, never per unit. With one model the single group IS `_members[p]` (the same array).
        if len(self._models) == 1:
            self._groups = [[(self._models[0], m)] for m in self._members]
        else:
            kind = state.arrays["model"]
            self._groups = [
                [
                    (mdl, m[kind[m] == k])
                    for k, mdl in enumerate(self._models)
                    if (kind[m] == k).any()
                ]
                for m in self._members
            ]
        #: (unit_decay only) each group's float32 slice, cut once here; flag-off reads `self.decay`
        #: at every tick, as before (a caller may set it after construction)
        self._decays = None
        if self.unit_decay is not None:
            self._decays = [[self.unit_decay[m] for _, m in groups] for groups in self._groups]
            # reviewer A (2026-12-21): a unit whose model ignores decay may not be marked (its
            # entry must be the scalar), else the mark would be silently dropped
            scalar = np.float32(self.decay)
            marked = sorted(
                {
                    model.name
                    for groups, decays in zip(self._groups, self._decays, strict=True)
                    for (model, _), d in zip(groups, decays, strict=True)
                    if model.name not in self.DECAY_MODELS and np.any(d != scalar)
                }
            )
            if marked:
                raise ValueError(
                    f"REFUSED: unit_decay marks units whose model ignores decay: {marked}"
                )
        #: per-partition delay rings: ring[p][slot] = list of bundle keys due that slot
        self._rings = [[[] for _ in range(synapses.max_delay + 1)] for _ in range(self.p_parts)]
        #: per-partition INTEGER accumulators over the full index space (owner-written only)
        self._acc = [np.zeros(n, dtype=np.int64) for _ in range(self.p_parts)]
        self._np = np

    # distinct-from: gates/replay_gate.py -- restore is the CONSUMER that compares this value.
    # distinct-from: readout/posed_problem.py -- state_dict is a learner codec.
    # distinct-from: gates/gradient_claim_gate.py -- tree_digest digests declarations.
    # distinct-from: instruments/rpe_charge.py -- a campaign record.
    # distinct-from: growth/basic_components.py -- a per-object step/reset Protocol, no fingerprint.
    #   None probes a plug-in's dynamics. All sites read.
    @property
    def model_fp(self):
        """The behaviour fingerprint of the registry this kernel runs (A1.B5 / A2.N-5): the plug-in's
        own for a one-model registry (so a LIF kernel's equals lif_fingerprint()), else crc32 of the
        ordered list of every model's fingerprint (D4 Phase B)."""
        if len(self._models) == 1:
            return behaviour_fingerprint(self._models[0])
        import zlib

        fps = [behaviour_fingerprint(m) for m in self._models]
        return zlib.crc32(json.dumps(["registry", fps]).encode("ascii"))

    # ---- the three phases ------------------------------------------------------------------
    def _propagate(self, p, ext_q):
        """Integrate partition p's units (elementwise, deterministic at any T); return fired.

        THE RESIDENCY MASK IS GONE (2026-09-09, T068 LOSS -- see the module header). What stands
        here is the incumbent arithmetic the `resident is None` path always ran: every member's
        membrane decays by one shared elementwise op, external drive lands in the membrane, and a
        member fires when it crosses threshold outside refraction. The LIF step is not duplicated
        into branches -- this module's header names it as the vectorized form it owns, and a second
        copy inside a residency branch was the drift P2 refuses. The determinism and replay gates
        re-run this path.

        D4 PHASE A (PREREG A1.S): the membrane update, the crossing predicate and the reset are the
        plug-in's (each group's model of `self._groups[p]`, the LIF record by default); the accumulator drain, `cur`, the
        refractory gate and the refrac/last_spike writes stay HERE, common to every model."""
        np = self._np
        scale = float(1 << self.syn.frac_bits)
        arrays = self.state.arrays
        refrac = arrays["refrac"]
        last = arrays["last_spike"]
        out = []
        for g, (model, m) in enumerate(self._groups[p]):  # D4 Phase B: one per (partition, model)
            decay = self.decay if self._decays is None else self._decays[p][g]
            inj = self._acc[p][m]
            if ext_q is not None:
                inj = inj + ext_q[m]
            cur = inj / scale  # float64, exactly HEAD's subexpression (D6 changes this one line)
            model.integrate(arrays, m, cur, decay, model.params)
            self._acc[p][m] = 0
            gated = refrac[m] > 0
            refrac[m] = np.maximum(refrac[m] - 1, 0)
            can_fire = model.fire(arrays, m, model.params) & ~gated
            fired = m[can_fire]
            model.reset(arrays, fired, self.v_reset, model.params)
            refrac[fired] = self.refrac_ticks
            last[fired] = self.tick_index
            out.append(fired)
        if len(out) == 1:
            return out[0]
        return np.concatenate(out) if out else np.zeros(0, dtype=np.int64)
        return fired

    def _route(self, fired_sorted):
        """Between phases, single-threaded and in sorted order: each spike drops its bundle
        keys into the TARGET partitions' rings at (now + delay). Order here cannot affect the
        result -- delivery sums are integer -- but a deterministic route order keeps the ring
        contents themselves byte-comparable for the replay gate (T017)."""
        slots = self.syn.max_delay + 1
        for u in fired_sorted.tolist():
            for part, delay, key in self.syn.by_pre.get(u, ()):
                self._rings[part][(self.tick_index + delay) % slots].append(key)

    # distinct-from: faculties/time_cells.py -- first_passage_sd is a Wiener first-passage
    #   variance statistic. distinct-from: reasoning/rsnn_delays_torch.py -- verify_transfer
    #   bridges a torch export into the zero-dep core. distinct-from:
    #   reasoning/train_of_thought.py -- summon() ignites a workspace slot. distinct-from:
    #   infra/cockpit.py -- Acts queues arm HTTP commands for the tick-owning thread.
    #   distinct-from: engine/brain.py -- _route_percept_to_action is W5 top-down drive.
    #   Vocabulary overlap only; none drains a delay-ring slot. All sites read.
    def _deliver_and_rotate(self, p):
        """Partition p drains ITS OWN slot for the NEXT tick into ITS OWN integer accumulator
        (the single-writer contract), then clears the slot (the rotate). Draining (t+1) rather
        than (t) is what makes a delay of d ticks land at EXACTLY t+d: the accumulator this
        fills is integrated by the next tick's propagate. The first draft drained (t) and every
        delivery arrived one tick late -- caught by the self-check's delay-arrival arm on its
        first run. Ring safety at slots = max_delay+1: an event that could collide in a slot
        before its drain would need delay > max_delay, which Synapses refuses.

        THE RESIDENCY SPLIT IS DELETED (2026-09-09, T068 LOSS -- see the module header). Every
        bundle's posts go into the partition's own accumulator, which is what the unpaged path
        always did; there is no second destination for a delivery any more."""
        np = self._np
        slot = self._rings[p][(self.tick_index + 1) % (self.syn.max_delay + 1)]
        acc = self._acc[p]
        if len(slot) == 1:
            posts, q = self.syn.bundles[slot[0]]
        elif slot:
            # one scatter-add for the whole slot, not one per bundle: the sums are int64, so
            # they are exact and independent of the order the bundles are applied in
            bundles = [self.syn.bundles[key] for key in slot]
            posts = np.concatenate([b[0] for b in bundles])
            q = np.concatenate([b[1] for b in bundles])
        else:
            return
        np.add.at(acc, posts, q)
        slot.clear()

    def tick(self, ext_q=None):
        """One two-phase tick. `ext_q` is optional external drive, already fixed-point int64
        over the full index space (the caller quantizes with its own frac_bits -- P1).
        Returns the fired unit indices, sorted ascending (the canonical train byte-form is
        `fired.tobytes()`)."""
        self.running = True  # read by a host's fingerprint (AUTAPSE-DELAYS-23: "a tick is running")
        try:
            fired = self._tick_phases(ext_q)
        except BaseException:
            self.faulted = True  # latched: a tick that raised part way leaves torn state behind
            raise
        finally:
            self.running = False
        obs = self.state.observer  # D11: the ONE recording flag, read once per tick
        if obs is not None:
            obs(self, fired)
        return fired

    #: True only inside tick()'s three phases (never while the observer runs)
    running = False
    #: latched True once a tick raised inside its phases; never cleared (a rebuilt kernel starts clean)
    faulted = False

    def _tick_phases(self, ext_q):
        np = self._np
        parts = range(self.p_parts)
        if self.threads > 1:
            from concurrent.futures import ThreadPoolExecutor

            with ThreadPoolExecutor(max_workers=self.threads) as ex:
                fired = np.concatenate(list(ex.map(lambda p: self._propagate(p, ext_q), parts)))
        else:
            fired = np.concatenate([self._propagate(p, ext_q) for p in parts])
        fired.sort()
        self._route(fired)
        if self.threads > 1:
            from concurrent.futures import ThreadPoolExecutor

            with ThreadPoolExecutor(max_workers=self.threads) as ex:
                list(ex.map(self._deliver_and_rotate, parts))
        else:
            for p in parts:
                self._deliver_and_rotate(p)
        self.tick_index += 1
        return fired

    def partition_imbalance(self):
        """max/mean unit count across partitions (1.0 = perfectly balanced). The number the
        cockpit renders at cutover under IMBALANCE_PROVENANCE."""
        counts = [len(m) for m in self._members]
        mean = sum(counts) / len(counts)
        return (max(counts) / mean) if mean else float("inf")


# ---- the P derivation (run at landing on the pinned host; recorded, never picked) -----------
def _bench_kernel(n_units, fan_out, p_parts, threads, n_ticks, seed=7):
    """ticks/s for one (P, threads) cell on a disclosed synthetic network: `n_units` LIF units,
    `fan_out` random out-edges each, delays uniform in 1..8, drive strong enough that a real
    fraction fires per tick (activity, not silence, is what delivery costs)."""
    import numpy as np

    from snn_data_lake.gates.determinism_gate import binding_frac_bits
    from snn_data_lake.reservoir.kernel_state import KernelState

    nprng = np.random.default_rng(seed)
    pre = nprng.integers(0, n_units, size=n_units * fan_out)
    post = nprng.integers(0, n_units, size=n_units * fan_out)
    weight = nprng.normal(0.05, 0.02, size=n_units * fan_out)
    delay = nprng.integers(1, 9, size=n_units * fan_out)
    frac_bits = binding_frac_bits(default=16)  # T015's MEASURED value once recorded (12)
    state = KernelState([("bench", n_units)])
    state.arrays["thr"][:] = 1.0
    syn = Synapses(pre, post, weight, delay, n_units, p_parts, frac_bits)
    kt = KernelTick(state, syn, decay=0.9, v_reset=0.0, refrac_ticks=2, threads=threads)
    ext = np.zeros(n_units, dtype=np.int64)
    drive_ix = nprng.integers(0, n_units, size=max(1, n_units // 10))
    ext[drive_ix] = int(1.2 * (1 << frac_bits))
    t0 = time.perf_counter()
    for _k in range(n_ticks):
        kt.tick(ext)
    return n_ticks / (time.perf_counter() - t0)


def derive_p(n_units=4096, fan_out=40, n_ticks=30):
    """Sweep P and pick the SMALLEST P within 5% of peak throughput across the swept thread
    counts -- the knee, preferring fewer partitions because imbalance under growth scales with
    P. The rule is written here so the derivation is repeatable; the VALUE is recorded to
    tools/kernel_partition_baseline.json with the whole sweep beside it."""
    sweep = {}
    for p_parts in (1, 2, 4, 8, 16, 32):
        for threads in (1, 4, 8):
            key = f"P{p_parts}/T{threads}"
            sweep[key] = round(_bench_kernel(n_units, fan_out, p_parts, threads, n_ticks), 2)
    peak = max(sweep.values())
    eligible = sorted(int(k.split("/")[0][1:]) for k, v in sweep.items() if v >= 0.95 * peak)
    return eligible[0], sweep, peak


def main(argv=None) -> int:
    import os

    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--derive-p"]:
        p_parts, sweep, peak = derive_p()
        record = {
            "rule": (
                "smallest P within 5% of peak ticks/s (knee; fewer partitions -> less "
                "growth imbalance)"
            ),
            "bench": (
                "4096 LIF units x 40 random out-edges, delays 1..8, ~10% driven, "
                "30 ticks/cell, seed 7"
            ),
            "host": os.environ.get("COMPUTERNAME", "?"),
            "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "sweep_ticks_per_s": sweep,
            "peak_ticks_per_s": peak,
            "P": p_parts,
        }
        PARTITION_BASELINE.write_text(json.dumps(record, indent=2) + "\n")
        print(json.dumps(record, indent=2))
        return 0

    # Bare invocation (run_selfchecks): mechanism checks on a tiny constructed net -- delay
    # arrival, thread-count train equality, imbalance metric, refusals.
    import numpy as np

    from snn_data_lake.reservoir.kernel_state import KernelState

    def build(threads):
        state = KernelState([("a", 6), ("b", 6)])
        state.arrays["thr"][:] = 1.0
        syn = Synapses(
            pre=[0, 0, 1, 5],
            post=[3, 7, 8, 2],
            weight=[2.0, 2.0, 2.0, 2.0],
            delay=[1, 3, 2, 1],
            n_units=12,
            p_parts=4,
            frac_bits=16,
        )
        return state, KernelTick(
            state, syn, decay=0.5, v_reset=0.0, refrac_ticks=1, threads=threads
        )

    _state, kt = build(1)
    ext = np.zeros(12, dtype=np.int64)
    ext[[0, 1, 5]] = 2 << 16  # drive three pres over threshold on tick 0
    trains = [kt.tick(ext)]
    for _ in range(4):
        trains.append(kt.tick())
    if trains[0].tolist() != [0, 1, 5]:
        print(f"kernel_tick self-check FAILED: driven units did not fire ({trains[0]})")
        return 1
    # delay arrival: 0->3 d=1 and 5->2 d=1 land tick 1; 1->8 d=2 lands tick 2; 0->7 d=3 tick 3
    got = [t.tolist() for t in trains[1:4]]
    if got != [[2, 3], [8], [7]]:
        print(f"kernel_tick self-check FAILED: delay rings misdelivered ({got})")
        return 1
    _state4, kt4 = build(4)
    trains4 = [kt4.tick(ext)] + [kt4.tick() for _ in range(4)]
    if any(a.tobytes() != b.tobytes() for a, b in zip(trains, trains4)):
        print("kernel_tick self-check FAILED: T=1 and T=4 trains diverged at fixed P")
        return 1
    if abs(kt.partition_imbalance() - 1.0) > 1e-9:
        print(
            "kernel_tick self-check FAILED: 12 units over P=4 must balance "
            f"({kt.partition_imbalance()})"
        )
        return 1
    try:
        Synapses([0], [1], [1.0], [0], 2, 1, 16)
        print("kernel_tick self-check FAILED: a 0-tick delay was accepted")
        return 1
    except ValueError:
        pass
    baseline = (
        "recorded"
        if PARTITION_BASELINE.exists()
        else "NOT RECORDED (run --derive-p on the pinned host)"
    )
    print(
        "kernel_tick self-check OK: propagate/deliver/rotate delivered every delay on its "
        "tick; T=1 == T=4 trains byte-equal at fixed P; imbalance metric exact; 0-delay "
        f"refused; partition baseline {baseline}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
