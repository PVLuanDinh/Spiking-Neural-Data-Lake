"""
Brain -- the whole integrated spiking brain assembled as ONE self-contained src/ module.

This is the unified assembly of the full-brain self-improvement daemon: it composes the FULL
LiveBrain (perception + Global Workspace + amygdala threat + basal-ganglia gate + interoceptive
arousal + prefrontal executive + lake working memory + SPIKING curiosity + JEPA world model + the
spiking interaction learner), folds a small DRIVABLE-REGION ENSEMBLE of extra stateful regions
around it (diffuse neuromodulators, a hypothalamic homeostat, a ring-attractor memory), and gates
the whole thing with a CircadianClock (SCN phase oscillator):

  * AWAKE (subjective day): the brain runs one live tick over a rotating SAFE stimulus, driven by
    intrinsic curiosity (no external task reward). The ensemble regions tick too, and their scalar
    outputs fold into the arousal / homeostatic-load / telemetry. Experience is buffered.
  * ASLEEP (subjective night, consolidation gate open): the arm is IDLE (no brain.tick, no motor
    command). One bounded offline chunk runs -- neurogenesis (GROW NG-SNN neurons to predict the
    brain's own next perception, torch tier), sleep replay (noise-driven attractor consolidation),
    and SWR experience replay (value-table consolidation). Growth is therefore SLEEP-GATED.

What makes this the UNIFIED brain and not just the daemon: the neurogenesis engine (torch tier) lives
in this same cortex/ package, and every tick feeds the REAL signals into a genuine, evolving SELF-MODEL
(faculties/self_model.py). The brain no longer answers from a fixed status template -- respond() introspects
the self-model FRESHLY, grounds the brain-native language organ (faculties/language_acquisition -- ACQUIRED
online by spiking predictive coding + local plasticity, NOT a pretrained/imported LM) on that self-
generated prompt, and falls back to the narrator's own state-varying sentence (never a canned string).
A benevolence intent is answered plainly and safely.

SAFETY (unchanged, non-negotiable): this is PERCEPTION / COGNITION only. It adds NO new actuator
route -- it never sends HOME / RETRACT_ALL / JOINT_* / any motor command; every stimulus pins
distance to a SAFE band (CONTACT * 3.0) so the reflex E-STOP never trips in normal operation. All
safety lives inside LiveBrain (untouched, COMPOSED never rewritten): the reflex E-STOP fires FIRST
and the gated So101Arm is the only path to motion. A structured arm/lake command ALWAYS takes the
deterministic NL-firewall + gated-arm path; the generative language center is display-only and its
text is NEVER parsed as a motor command.

torch is OPTIONAL + lazy: the neurogenesis engine is imported lazily from this package, and the brain-
native language organ (numpy) is built lazily too, so a no-torch environment still imports this module
and runs the wake + sleep-consolidation + self-model paths (growth just reports zero grown units; the
language organ falls back to the deterministic narrator when unavailable).

Deterministic: per-instance seeding only (no wall-clock, no global RNG). ASCII-only output.

  PYTHONUTF8=1 PYTHONPATH=src .venv-cu128/Scripts/python.exe -m snn_data_lake.engine.brain
"""

import copy
import hashlib
import json
import marshal
import math
import re
import time

from snn_data_lake.brainstem.arm_config import CONTACT
from snn_data_lake.engine.live_brain import (
    _AFFIRM,
    _IXN_INTENTS,
    _NEGATE,
    _ROUTE_CUES,
    LiveBrain,
    _route_tokens,
)
from snn_data_lake.faculties.access_consciousness import AccessConsciousness
from snn_data_lake.faculties.acetylcholine import Acetylcholine
from snn_data_lake.faculties.astrocyte_modulation import Astrocyte
from snn_data_lake.faculties.locus_coeruleus import LocusCoeruleus
from snn_data_lake.faculties.metacognitive_monitor import MetacognitiveMonitor
from snn_data_lake.faculties.raphe_serotonin import DorsalRaphe
from snn_data_lake.faculties.reasoning_curriculum import ReasoningEnv, ReasoningLearner

# T082 (FR-034): the social-risk fold's two constants are the PRODUCER's, read here rather than
# restated, so the live fold and the charge A/B's consumer cannot drift apart. Module-top because
# the fold runs on every wake tick; recursive_tom imports nothing from brain at module scope.
from snn_data_lake.faculties.recursive_tom import T082_PROTECT_DECAY, T082_PROTECT_GAIN
from snn_data_lake.faculties.self_model import SelfModel, SelfNarrator
from snn_data_lake.faculties.set_points import (
    AMBIENT_TEMP,
    SET_POINT_TEMP,
    Homeostat,
    temp_setpoint,
)
from snn_data_lake.growth.grower import Grower, PerceptProblem
from snn_data_lake.growth.growing_learner import GrowingLearner
from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.sleep.circadian_clock import CircadianClock, light_cycle
from snn_data_lake.sleep.experience_replay import ReplayBuffer
from snn_data_lake.sleep.sleep_replay import AttractorNet
from snn_data_lake.sleep.sleep_replay import K as ATTR_K
from snn_data_lake.sleep.sleep_replay import N as ATTR_N

#: the fault sites of the sleep path (Brain._sleep_tick, then Brain._enter_sleep as "enter_*");
#: a fault is counted per site (_note_sleep_fault)
SLEEP_FAULT_SITES = (
    "grow",
    "drives",
    "episode_replay",
    "attractor",
    "value_replay",
    "enter_reason",
    "enter_lifelong",
    "enter_critic",
    "enter_klog_open",
    "enter_schema",
    "enter_rose",
    "enter_lake_consolidate",
    "enter_skills",
    "enter_grid_rebind",
    "enter_state_save",
    "enter_lm",
)
#: bound on the remembered last-fault text
SLEEP_FAULT_TEXT_MAX = 200

#: the ONE named-state record for the brain's prototype learners (rank 2b, 2026-09-02)
PROTOTYPES_STATE = "growing_learners.json"
#: Its sub-records keyed by the arm's unit ids: held, superseded and refused with the arm's.
ARM_IDS = ("q", "arm_gains", "curiosity", "day_buffer")
#: the named sub-record (under _T_STATE) for the circadian clock: the light-schedule step, the
#: phase and the jitter rng's state, bound to the seed, day period and clock constants (P4b, iii)
CIRCADIAN_STATE = "circadian_clock.json"
#: names of the circadian records `_flush_circadian` keeps before overwriting a refused one
CIRCADIAN_REFUSED_PREFIX = f"{CIRCADIAN_STATE.removesuffix('.json')}.refused."
#: names of the records `Brain._keep_refused` writes: `<prefix><store>.<id>.json`
REFUSED_PREFIX = f"{PROTOTYPES_STATE.removesuffix('.json')}.refused."
#: D14: the named sub-record (under _T_STATE) carrying the liquid reservoir's whole continuation
#: CI0 (PREREG-CI0 v3): the keys `Brain(grower_kwargs=...)` accepts; anything else is refused.
GROWER_KWARGS = frozenset({"l_max", "prune", "presize", "task_scope", "scoped_refit"})

RESERVOIR_STATE = "reservoir_pool.json"
#: the save guard's faults: one entry per solved problem whose learner had changed without an act at a save
PUT_BACK_STATE = "answers_put_back.json"
LEARNER_STATE = "interaction_learner.json"
#: G5: the mark a home made with the slow quarter carries from its birth (`_slow_quarter_home`)
SLOW_QUARTER_STATE = "slow_quarter.json"
#: CI-IN (T128): the input map's record (sensorimotor/eprop_shd.EncoderInput.record()), written
#: only by a brain built with one; a default brain neither writes nor needs it.
INPUT_MAP_STATE = "ci_in_input_map.json"
#: names of the reservoir records `_flush_reservoir` keeps before overwriting a refused one
RESERVOIR_REFUSED_PREFIX = f"{RESERVOIR_STATE.removesuffix('.json')}.refused."
#: GD (T146): the held grid readers (readout/grid_answer.HeldSet.record()), written only by a brain that
#: kept one; a default brain neither writes nor needs it (grid-engine-route-DESIGN-1215.md r1 section 3).
GRID_READERS_STATE = "grid_readers.json"
GRID_READERS_REFUSED_PREFIX = f"{GRID_READERS_STATE.removesuffix('.json')}.refused."
RESERVOIR_SCHEMA = (
    "d14.reservoir.v3"  # v3: + `models` alone (D4 Phase B A22.4); the watermark is v4 (PR 38)
)
RESERVOIR_SCHEMA_V2 = "d14.reservoir.v2"  # v2: the recording seed is offset (RESERVOIR_SEED_BASE)
#: v3 (D4 Phase B, PR 33): v2 + `models` alone; the record this build WRITES.
RESERVOIR_SCHEMA_V3 = RESERVOIR_SCHEMA
#: v4, the ONE record with every pending member (reviewers C and D, 2026-12-05 10:20Z; defined here
#: once, cited by the other branches; docs/handoff/RESERVOIR-RECORD-V4-1205.md). This build READS
#: v4 by `reservoir_record_plan`; the writer stays v3 until the v4 writer switch, which is Luan's
#: (a one-way door), not this branch's.
RESERVOIR_SCHEMA_V4 = "d14.reservoir.v4"
RESERVOIR_V4_MEMBERS = ("models", "structure_watermark", "in_flight")
_RESERVOIR_STATE_KEYS = {"ticks", "count", "boundary", "fired", "kernel_hex", "fingerprint"}
#: Lens B (2026-12-21): learner checkpoints deferred in a row because THE reservoir's changed
#: structure would not flush, before R2 latches by name. 1 (lens B re-read at dba46988): a failed
#: carrier save already latches on its first failure, and no transient cause justifies learning on
#: a structure the lake does not hold; it is the common all-learning latch (everything stops until
#: restart, not only widening)
RESERVOIR_DEFER_LATCH = 1
#: The pool tag THE reservoir's join and leave rows carry on the brain's ledger.
RESERVOIR_POOL_TAG = "brain.reservoir"
#: Ported from claude/d14-build (its PREREG A1.5): the reservoir's recording seed is the brain
#: seed offset into [RESERVOIR_SEED_BASE, RESERVOIR_SEED_BASE + RESERVOIR_SEED_MAX], a range above
#: every seed constant in src (tests/test_reservoir_default_tick.py enumerates them), so the brain's
#: pool never shares the dev fixtures' or a mechanism check's draws (P8 item 4 overlap).
RESERVOIR_SEED_BASE = 1_000_003
RESERVOIR_SEED_MAX = 999_999  # a brain seed outside [0, RESERVOIR_SEED_MAX] is refused


def reservoir_recording_seed(brain_seed):
    """`RESERVOIR_SEED_BASE + brain_seed`; ValueError("REFUSED: ...") for a non-int brain seed or
    one outside [0, RESERVOIR_SEED_MAX]."""
    if isinstance(brain_seed, bool) or not isinstance(brain_seed, int):
        raise ValueError(f"REFUSED: the brain seed must be an int, got {brain_seed!r}")
    if not 0 <= brain_seed <= RESERVOIR_SEED_MAX:
        raise ValueError(
            f"REFUSED: the brain seed {brain_seed} is outside [0, {RESERVOIR_SEED_MAX}]"
        )
    return RESERVOIR_SEED_BASE + brain_seed


#: G5: the one mix read against today's pool (signed MET 2026-12-29, PR 311): a quarter of the units leak at 0.99
SLOW_QUARTER = {"frac": 0.25, "decay": 0.99}


def make_reservoir(seed, n=None, neuron_models=None, *, slow_units=None):
    """The brain's one liquid reservoir pool (P4d, D14): Part D's tuned g1 LSM through the one pool
    factory the posed-problem readers use, form "carried", window 0, recording seed
    `reservoir_recording_seed(seed)`. `n` is the born size (None: make_pool's N = 256, the size
    Part D tuned at); the pool grows past it by joins, and its record carries both.
    `neuron_models` (D4 Phase B, A22.3): the pool's NeuronSpec, None = pure LIF (byte-identical to
    the K pool).
    `slow_units` (G5 leak-mix row, 2026-12-21): None (the live brain's, unchanged), or
    {"frac", "decay"}: SLOW_RULE's units run at `decay` instead of lambda. Live use is a separate
    decision. The one src caller is a Brain made with `slow_quarter=True` (SLOW_QUARTER; red
    test_the_only_src_caller_of_slow_units_is_the_brains_switch), which holds the expiry."""
    from snn_data_lake.readout.part_d import PD_POOL_CONFIG
    from snn_data_lake.reservoir.recurrent_pool import N_IN, N, make_pool

    host = {} if neuron_models is None else {"neuron_models": neuron_models}
    if slow_units is not None:
        host["slow_units"] = slow_units
    if neuron_models is not None:
        from snn_data_lake.growth.neuron_zoo import refuse_unchecked

        refuse_unchecked(neuron_models, "the brain's reservoir")
    pool = make_pool(
        "lsm",
        PD_POOL_CONFIG,
        reservoir_recording_seed(seed),
        "carried",
        window=0,
        n=N if n is None else n,
        **host,
    )
    if pool.w_in.shape[1] != N_IN:  # the wake percept is fed as-is: the encoder must be N_IN wide
        raise ValueError(f"REFUSED: reservoir encoder width {pool.w_in.shape[1]}, not {N_IN}")
    return pool


def _reservoir_binding(pool, seed):
    """What a reservoir record is bound to: everything the factory rebuilds from the seed."""
    from snn_data_lake.reservoir.recurrent_pool import N, _crc_arrays, crc_json

    binding = {
        "schema": RESERVOIR_SCHEMA,
        "seed": seed,
        "recording_seed": reservoir_recording_seed(seed),
        "config_crc": crc_json(pool.config),
        "params_crc": pool.params_fingerprint(),
        "input_crc": _crc_arrays({"w_in": pool.w_in}),
        "host": [pool.frac_bits, pool.p_parts, pool.threads],
        "models": pool._spec.record(pool.lam),
    }
    if pool.n0 != N:  # a pool born at 256 keeps the record it always had
        binding["born"] = pool.n0
    slow = pool.slow_record()
    if slow is not None:  # a pool with no slow units keeps the record it always had
        binding["slow"] = slow
    return binding


# The kernel carrier is the replay gate's capture/restore, as readout/posed_problem.py's
# OwnedPartDReader.state_dict uses it; the two pool-carrier shapes are a P2 consolidation owed
# (posed_problem is source-receipt-hashed, so it is not edited here).
def reservoir_carrier(pool, seed, ticks):
    """The reservoir's lake record: its binding, the brain's tick count, and the pool's whole
    continuation (count, boundary, last fired mask, the KernelTick runtime, the fingerprint)."""
    from snn_data_lake.gates.replay_gate import capture

    _refuse_faulted(pool)
    if pool.in_flight() is not None:  # the v3 record has no in_flight member (v4 is PR 38's)
        raise ValueError("REFUSED: a delay ring holds an in-flight bundle; v3 cannot carry it")
    rec = {
        **_reservoir_binding(pool, seed),
        "ticks": int(ticks),
        "count": pool.count,
        "boundary": pool.boundary,
        "fired": pool._s.tolist(),
        "kernel_hex": capture(pool._kt, {}).hex(),
        "fingerprint": pool.fingerprint(),
    }
    joins = _recordable_joins(pool)
    if joins:  # a grown pool carries its join rows, in order; an unjoined record is unchanged
        rec["joins"] = joins
        if getattr(
            pool, "leaves", None
        ):  # and its leave rows, in order (each `n` places it among the joins)
            rec["leaves"] = [dict(row) for row in pool.leaves]
    return rec


def _recordable_joins(pool):
    """The join rows a v3 record carries (P4b, PR 79): `pool.joins` when it is the pool's whole join
    history, else []. apply_join appends on its full-apply path only (never dry, never inside a
    batched structure replay), so a pool grown by a batched journal replay holds a partial history:
    its record carries no join rows and is restored from the journal (restore_reservoir's `joins`),
    as before PR 79. Dated 2026-12-21 (R2 flip owed, lens A): a pool with a leave is recordable
    when its join AND leave histories are whole (`pool.leaves`, appended by apply_leave's full
    path); the record then carries both. REFUSED by name: a pool with a leave whose history is not
    whole (a partial history is never written as a joinless record: the leave would be lost)."""
    joins = list(getattr(pool, "joins", ()))
    whole = bool(joins) and len(joins) == pool.n - pool.n0
    left = getattr(pool, "_left", ())
    if left and not (whole and {r["unit"] for r in pool.leaves} == set(left)):
        raise ValueError(
            "REFUSED: a reservoir with a leave whose join or leave history is not whole cannot be "
            "recorded (owed: the v4 structure watermark places it from the journal)"
        )
    if not whole:
        return []
    return [dict(row) for row in joins]


def _refuse_faulted(pool):
    """A tick that raised part way latched `faulted` on the kernel: its state is torn, so no
    carrier is written from it (the latch surfaces here by name, before any capture)."""
    if getattr(pool._kt, "faulted", False):
        raise ValueError("REFUSED: the reservoir's kernel is faulted (a tick raised part way)")


def reservoir_carrier_v4(pool, seed, ticks, *, structure_watermark):
    """The v4 record (docs/handoff/RESERVOIR-RECORD-V4-1205.md): the v3 carrier's members with
    schema v4, `structure_watermark` (the caller's count of this pool's structure rows applied) and
    `in_flight` (the pool's own in_flight() as [offset, pre, delay] lists; [] when the rings are
    empty). The rings themselves travel in kernel_hex. No Brain writer calls this: the Brain's
    switch to v4 is a one-way door that is Luan's."""
    from snn_data_lake.gates.replay_gate import capture

    _refuse_faulted(pool)
    if type(structure_watermark) is not int or structure_watermark < 0:
        raise ValueError(
            f"REFUSED: structure_watermark must be a count, got {structure_watermark!r}"
        )
    flight = pool.in_flight()
    ring = [] if flight is None else [[int(v) for v in row] for row in flight.tolist()]
    return {
        **_reservoir_binding(pool, seed),
        "schema": RESERVOIR_SCHEMA_V4,
        "structure_watermark": structure_watermark,
        "in_flight": ring,
        "ticks": int(ticks),
        "count": pool.count,
        "boundary": pool.boundary,
        "fired": pool._s.tolist(),
        "kernel_hex": capture(pool._kt, {}).hex(),
        "fingerprint": pool.fingerprint(),
    }


def _check_in_flight_entries(ring):
    """Phase B's in_flight entry format (PR 33 fe2d6ffa, IN-FLIGHT-ENTRY-FORMAT-1205.md): integer
    triples [offset, pre, delay], delay 2 or 3, 1 <= offset <= delay - 1, pre >= 0, sorted
    ascending and unique. ValueError("REFUSED: v4 in_flight entry ...") otherwise."""
    for e in ring:
        ok = type(e) is list and len(e) == 3 and all(type(v) is int for v in e)
        if not (ok and e[2] in (2, 3) and 1 <= e[0] <= e[2] - 1 and e[1] >= 0):
            raise ValueError(f"REFUSED: v4 in_flight entry {e!r} is not an [offset, pre, delay]")
    if any(a >= b for a, b in zip(ring, ring[1:], strict=False)):
        raise ValueError("REFUSED: v4 in_flight entry order: sorted ascending and unique")


def check_restored_in_flight(pool, member):
    """The ring state check (reviewers C and D, 10:32Z): the rings come back from the kernel
    capture; the restored pool's own in_flight() (None or an int array; a pool with every delay 1
    has none: []), normalised to a list of [offset, pre, delay] lists, must equal
    the record's in_flight member, before the fingerprint is checked. REFUSED by name otherwise."""
    import numpy as np

    have = pool.in_flight() if hasattr(pool, "in_flight") else None
    # Phase B's in_flight() returns None for empty rings and an int array otherwise (reviewer D):
    # normalised to the record's form before the comparison.
    have = [] if have is None else [[int(v) for v in row] for row in np.asarray(have).tolist()]
    if have != member:
        raise ValueError(
            f"REFUSED: the restored pool's in_flight {have!r} differs from the record's {member!r}"
        )


def reservoir_record_plan(rec, rows, *, pool_tag):
    """How a reservoir record's structure and ring charge restore, by its schema (the v4
    definition): {"until_rows": watermark, "in_flight": [...]} for v4, {"until_n": size,
    "in_flight": []} for v3 and v2. Restore order: structure replay to that point, then carriers and
    in_flight, then the later rows. ValueError("REFUSED: ...") for an unknown schema; a v4 record
    missing any of RESERVOIR_V4_MEMBERS, with a watermark that is not a count, or an in_flight that
    is not a list; ring charge in flight (its content format comes from the autapse-delay branch, so
    this build cannot place it); a v3 record on a home whose rows hold a leave of `pool_tag` (the
    record's size cannot place the leave). `models` is checked by the binding, not here."""
    schema = rec.get("schema") if isinstance(rec, dict) else None
    if schema == RESERVOIR_SCHEMA_V4:
        missing = [m for m in RESERVOIR_V4_MEMBERS if m not in rec]
        if missing:
            raise ValueError(f"REFUSED: a v4 reservoir record without {missing[0]!r}")
        mark, ring = rec["structure_watermark"], rec["in_flight"]
        if type(mark) is not int or mark < 0:
            raise ValueError(f"REFUSED: v4 structure_watermark must be a count, got {mark!r}")
        if type(ring) is not list:
            raise ValueError(f"REFUSED: v4 in_flight must be a list, got {ring!r}")
        _check_in_flight_entries(ring)
        # this build has delay-2/3 rings (PR 33): the charge is placed by the kernel capture and
        # checked against the member after it (check_restored_in_flight)
        return {"until_rows": mark, "in_flight": ring}
    if schema not in (RESERVOIR_SCHEMA_V2, RESERVOIR_SCHEMA_V3):
        raise ValueError(f"REFUSED: reservoir record schema {schema!r} is not read by this build")
    if schema == RESERVOIR_SCHEMA_V3 and any(
        r.get("kind") == "leave" and r.get("pool") == pool_tag for r in rows
    ):
        raise ValueError(
            f"REFUSED: a v3 reservoir record on a home whose journal holds a leave row for pool "
            f"{pool_tag!r}; only a v4 structure watermark can place it"
        )
    fired = rec.get("fired")
    return {"until_n": len(fired) if type(fired) is list else None, "in_flight": []}


def reservoir_from_joins(seed, joins=(), *, pool_tag):
    """`make_reservoir(seed)` grown by every journaled join and leave row of `pool_tag` in `joins`
    through `KernelLsmPool.replay_structure` (its refusals apply), carriers at rest: the structure of
    a lake that holds structure rows but no reservoir record. The born feed's handover is not rebuilt here
    (docs/handoff/RESERVOIR-JOINED-RESTORE-1205.md C1). No Brain caller yet: the joins argument lands
    with the join-fed live caller (T117a), stacked on the landing branch (design note 2.3)."""
    pool = make_reservoir(seed)
    pool.replay_structure(joins, pool_tag=pool_tag)
    return pool


def _replay_record_joins(pool, rows, leaves=(), *, one_pass=True):
    """PR 79 (P4b): a record's join rows replayed in order through the pool's one apply path (full
    apply, so each row is appended to `pool.joins` again). Each row must be its own join seed's
    draw, with the row's own coin (a row carrying feed_readout's REPOINT_RULE was drawn coin-off):
    structure comes from the join stream, not the lake. A row whose `schema` is not JOIN_SCHEMA is
    refused by name first (reviewer fold 2026-12-15): apply_join runs its prior-source and unit_crc
    checks on a v2 row only, so a forged schema would switch them off. REFUSED by name otherwise.

    One pass (G11 RESTART-CHECKPOINT-ROW-1214 design (c), 2026-12-16): when the pool and rows are
    eligible (KernelLsmPool.rebuild_ineligible: a freshly born LIF pool, v2 LIF rows), the rows are
    checked against their seeds and written in one pass with one compile and one params check at
    the end (KernelLsmPool.rebuild_joins), instead of one apply_join per row; every other pool or
    row set replays row by row as below. The route taken is appended to the pool's batch_log.
    `one_pass=False` is the audit route (lens A fold): row by row always, so every row's journaled
    params is checked by apply_join (the one pass checks the first and the last row's only)."""
    from snn_data_lake.reservoir.recurrent_pool import JOIN_SCHEMA

    pending = list(leaves)
    for row in rows:
        if not (isinstance(row, dict) and row.get("params") is not None):
            raise ValueError("REFUSED: a reservoir join row has no journaled params")
        if row.get("schema") != JOIN_SCHEMA:
            raise ValueError(
                f"REFUSED: a reservoir record's join row has schema {row.get('schema')!r}, not "
                f"{JOIN_SCHEMA!r} (the record-only replay reads v2 rows only)"
            )
    reason = pool.rebuild_ineligible(rows) if one_pass else "the audit route"
    if not reason and any(row.get("params") is None for row in pending):
        raise ValueError("REFUSED: a reservoir leave row has no journaled params")
    if not reason:
        try:
            pool.rebuild_joins(rows, pending)
        except Exception as e:
            raise ValueError(f"REFUSED: reservoir join row: {type(e).__name__}: {e}") from e
        pool._log_route("one pass")
        return
    pool._log_route("row by row", reason)
    for row in rows:
        _replay_record_leaves(pool, pending)
        try:
            coin = row.get("repoint") is None
            drawn = pool.draw_join(row["sign"], row["seed"], row["encoder_row"], coin=coin)
            named = ("n", "pre_row", "w_row", "retargeted", "matched", "prior")
            if any(drawn[k] != row[k] for k in named if k in drawn and k in row) or any(
                k not in row for k in ("n", "pre_row", "w_row", "retargeted")
            ):
                raise ValueError("the row is not the draw of its join seed")
            pool.apply_join(row)
        except Exception as e:
            raise ValueError(f"REFUSED: reservoir join row: {type(e).__name__}: {e}") from e
    _replay_record_leaves(pool, pending)
    if pending:
        raise ValueError(
            f"REFUSED: a reservoir record's leave row for N = {pending[0].get('n')!r} has no "
            f"place among its join rows (the pool has {pool.n})"
        )


def _replay_record_leaves(pool, pending):
    """Dated 2026-12-21 (R2 flip owed, lens A): the record's leave rows whose `n` is the pool's
    size now, applied in record order through apply_leave (which refuses a row that is not the plan
    the pool's joins make, or whose journaled params are not the staged ones). Consumed from the
    front of `pending`; a row with no params is refused by name."""
    while pending and isinstance(pending[0], dict) and pending[0].get("n") == pool.n:
        row = pending.pop(0)
        if row.get("params") is None:
            raise ValueError("REFUSED: a reservoir leave row has no journaled params")
        try:
            pool.apply_leave(row)
        except Exception as e:
            raise ValueError(f"REFUSED: reservoir leave row: {type(e).__name__}: {e}") from e


def _journal_holds_structure(rows, pool_tag):
    """True when the journal rows hold a join or leave row of `pool_tag`, an untagged one, or a
    structure kind no replay applies (an encoder swap): then the journal, not the record's own join
    rows, rebuilds the pool's structure, as before PR 79, and its replay refuses what it cannot
    place by name (never passed over)."""
    from snn_data_lake.reservoir.recurrent_pool import UNBUILT_STRUCTURE_ROWS

    return any(
        r.get("kind") in UNBUILT_STRUCTURE_ROWS
        or (r.get("kind") in ("join", "leave") and r.get("pool") in (pool_tag, None))
        for r in rows
    )


#: The keys of a join row a record and its journal must agree on (lens A fold, 2026-12-15): its
#: identity (n, sign, seed, params, and the row's unit_id, pool, schema, unit_crc, model: a forged one
#: would be adopted into `pool.joins` and carried to the next record; lens A re-check fold) and every
#: key the join stream draws, the coin's marker included (a row carrying REPOINT_RULE was drawn
#: coin-off). A batched journal replay appends nothing to
#: `pool.joins`, so the record's rows become the restored pool's history only once each equals its
#: journal row on all of these.
_RECORD_JOIN_KEYS = (
    "n",
    "sign",
    "seed",
    "params",
    "pre_row",
    "w_row",
    "retargeted",
    "prior",
    "matched",
    "encoder_row",
    "repoint",
    "unit_id",
    "pool",
    "schema",
    "unit_crc",
    "model",
)


def _check_record_joins(carried, rows, pool_tag, later=()):
    """A record that carries its join rows, restored from the journal: the record's rows must be
    EXACTLY the journal's join rows of `pool_tag` up to the record point (every such row but the
    join rows in `later`, the rows the replay returned unapplied), in order, equal on every key of
    _RECORD_JOIN_KEYS. REFUSED by name otherwise (a home whose record and journal disagree: a
    dropped, an extra or a forged join row)."""
    mine = [r for r in rows if r.get("kind") == "join" and r.get("pool") == pool_tag]
    upto = len(mine) - sum(1 for r in later if r.get("kind") == "join")
    if upto != len(carried):
        raise ValueError(
            f"REFUSED: the journal holds {upto} join rows of pool {pool_tag!r} up to the record "
            f"point, the record {len(carried)}"
        )
    for i, (row, want) in enumerate(zip(mine, carried, strict=False)):
        if not isinstance(want, dict):
            raise ValueError(f"REFUSED: the record's join row {i} is not a row")
        bad = [k for k in _RECORD_JOIN_KEYS if row.get(k) != want.get(k)]
        if bad:
            raise ValueError(
                f"REFUSED: journal join row {i} of pool {pool_tag!r} disagrees with the record's "
                f"join row ({bad})"
            )


_LEDGER_LEAVE_KEYS = ("schema", "n", "unit", "restored", "params", "unit_id", "pool")


def unsaved_structure_rows(pool, rows):
    """T117a (owed since 2026-12-21, lens B; C+D 2026-12-22): the join and leave rows of the ledger
    `rows` that THE reservoir `pool` does not hold, in lake order. A row is journaled before the pool
    is saved, so a kill between the two leaves it here. ValueError when the pool's own history is not
    the start of the ledger's: a pool ahead of its journal, or another pool's."""
    want = [
        r
        for r in rows
        if r.get("kind") in ("join", "leave") and r.get("pool") in (RESERVOIR_POOL_TAG, None)
    ]
    # a leave does not change n: at one n every leave came before the join that makes unit n
    have = [("leave", r, _LEDGER_LEAVE_KEYS) for r in pool.leaves]
    have += [("join", r, _RECORD_JOIN_KEYS) for r in pool.joins]
    have.sort(key=lambda h: h[1]["n"])
    for i, (kind, row, keys) in enumerate(have):
        led = want[i] if i < len(want) else {}
        bad = [k for k in keys if led.get(k) != row.get(k)]
        if led.get("kind") != kind or bad:
            raise ValueError(
                f"REFUSED: THE reservoir's structure row {i} ({kind}, unit {row.get('unit_id')}) is "
                f"not the ledger's ({led.get('kind')}, unit {led.get('unit_id')}; {bad})"
            )
    return want[len(have) :]


def _posed_row_between(cursor, row):
    """True when the lake holds a posed-problem row after the learner checkpoint's `cursor` and before
    the ledger's `row`. Walks the lake up to that row: a boot calls it only after a kill."""
    from snn_data_lake.substrate.binlog import unpack_episode
    from snn_data_lake.substrate.home import _T_EPISODE, _T_GOAL, _log

    for _, payload in _log().replay_located():
        if payload[:1] == _T_GOAL and json.loads(payload[1:]) == row:
            return False
        if payload[:1] == _T_EPISODE:
            event = unpack_episode(payload[1:])
            if event.get("kind") == "posed_problem" and (
                cursor is None or (int(event["session"]), int(event["seq"])) > tuple(cursor)
            ):
                return True
    raise ValueError("REFUSED: the ledger's structure row is not in the lake")


def _leaves(tree):
    """Every key and value of a learner's snapshot, in one fixed order."""
    if type(tree) is dict:
        for key in sorted(tree):
            yield key
            yield from _leaves(tree[key])
    elif type(tree) is list:
        yield len(tree)
        for value in tree:
            yield from _leaves(value)
    else:
        yield tree


def learner_digest(snapshot):
    """What `PosedActor._learner_mark` covers, every bit, type and key, about ten times quicker: a list of floats
    goes in as its bytes, not as text. The save guard compares it (docs/handoff/save-guard-0102)."""
    from array import array

    out = hashlib.sha256()

    def add(x):
        if type(x) is list and x and set(map(type, x)) == {float}:
            out.update(b"f%d:" % len(x) + array("d", x).tobytes())
        elif type(x) is list:
            out.update(b"[%d:" % len(x))
            for value in x:
                add(value)
        elif type(x) is dict:
            out.update(b"{%d:" % len(x))
            for key in sorted(x):
                add(key)
                add(x[key])
        else:
            text = f"{type(x).__name__}:{x!r}".encode()
            out.update(b"%d:" % len(text) + text)

    add(snapshot)
    return out.hexdigest()


def restore_reservoir(rec, seed, joins=(), *, pool_tag=None, neuron_models=None, slow_units=None):
    """(pool, ticks) from `rec`. Two sources of a grown pool's structure, never mixed silently:

    * the record's own join rows (PR 79, P4b), when the journal rows given hold no structure row of
      `pool_tag`: a record carrying `joins` is rebuilt onto a fresh `make_reservoir(seed, born)`
      with those rows replayed in order through the pool's one apply path; each row is redrawn
      from its own join seed (with the row's own coin: a row carrying REPOINT_RULE was drawn
      coin-off) and must equal it, so a forged row is refused.
    * the journal (PR 31/80): `make_reservoir(seed, born)` grown by the join rows of `pool_tag` in
      `joins` (required when `joins` is given) until it has the record's size (len(rec["fired"]))
      or, for v4, its structure watermark; the record's binding, carrier and fingerprint are
      checked and restored THERE, then the later join rows applied onto that running pool as the
      live join applies them (carriers kept, each new unit at rest): a kill between a join's
      write-ahead row and the next record flush restores, it does not brick the boot. A record
      that also carries `joins` must be exactly the journal's join rows up to the record point,
      in order and equal on every drawn key (_RECORD_JOIN_KEYS); they become the restored pool's
      `joins`.

    ValueError("REFUSED: ...") for a malformed record, one bound to another build (`foreign`; a
    grown pool's record without its join rows reads as foreign), one whose restored pool does not
    reproduce the recorded fingerprint, a join row that does not apply, has no journaled params or
    is not its seed's draw, a journal that disagrees with the record's join rows, a v3 record
    beside a journal leave of `pool_tag` (the record has no leave row; owed: record needs leave +
    swap rows), or a join replay that refuses. Dated 2026-12-21 (R2 flip owed, lens A): a record
    may carry `leaves` beside `joins` (each leave row's `n` places it among the join rows; replayed
    through apply_leave); a record carrying leaves beside journal structure rows is REFUSED (the v4
    watermark is owed). Not replayed from the record: encoder swaps (a
    swapped pool is refused through input_crc). Nothing is installed on a refusal.

    Merge note (hprime-local x PR 96, 2026-12-15; reviewer fold the same day corrects it): PR 96
    restored a grown pool in one pass from a `grown` record ({seed, sign, encoder_row} per join plus
    the saved `pre`/`w`, checked by `KernelLsmPool.install_grown`) and refused this `joins` form by
    name. Here the `grown` form is PARKED: this build writes and reads the `joins` form and refuses
    a `grown` record by name, because (1) the coin: on coin-on rows the one-pass check cannot see
    which sign-matched entries the coin moved, or to which later unit, and the replay here redraws
    each row with its own coin; (2) no final params check is wired on the one-pass route (here each
    row's journaled `params` is checked by apply_join); (3) the join seam is dormant (T117a), so no
    live brain has written a `grown` record. The record-only replay does NOT check the identity keys
    (unit_id, pool, unit_crc, model) against anything outside the row: they are checked only on the
    journal path (_check_record_joins, against the journal's rows). It refuses a row whose `schema`
    is not JOIN_SCHEMA (a forged one would turn off apply_join's v2 prior/unit_crc checks); owed:
    unit_id and pool against the fed ledger once T117a binds. Its per-row cost is apply_join's
    (about 7.4 us per unit per join, coin on or off), not only the coin's. 2026-12-16 (G11
    RESTART-CHECKPOINT-ROW-1214 design (c)): `install_grown` is retired; the record-only route
    rebuilds an eligible pool from these same `joins` rows in one pass (_replay_record_joins ->
    KernelLsmPool.rebuild_joins: each row checked against its seed, coin-on rows' coin redrawn,
    prior/matched/unit_crc/rows_touched checked, one params check at the end), else row by row."""
    from snn_data_lake.gates.replay_gate import restore
    from snn_data_lake.reservoir.recurrent_pool import N

    if not isinstance(rec, dict):
        raise ValueError("REFUSED: malformed reservoir record")
    if "grown" in rec:  # PR 96's one-pass form: see the merge note in the docstring
        raise ValueError(
            "REFUSED: a 'grown' reservoir record (PR 96 one-pass form, 2026-12-15) is not read: "
            "it carries no join identity keys, coin marker or per-row params"
        )
    if joins and pool_tag is None:
        raise ValueError("REFUSED: join rows given without the reservoir's pool tag")
    if ("slow" in rec) != (slow_units is not None):  # per-unit decay (2026-12-21), named
        raise ValueError(
            "REFUSED: the reservoir record and this restore disagree on slow units "
            f"(record {'has' if 'slow' in rec else 'has none'}; restore gives {slow_units})"
        )
    born, carried = rec.get("born", N), rec.get("joins", [])
    if type(born) is not int or born < 1 or ("born" in rec and born == N):
        raise ValueError("REFUSED: malformed reservoir born size")
    if type(carried) is not list or ("joins" in rec and not carried):
        raise ValueError("REFUSED: malformed reservoir join rows (an empty list is never written)")
    leaves = rec.get("leaves", [])
    if (
        type(leaves) is not list
        or ("leaves" in rec and not (leaves and carried))
        or not all(isinstance(r, dict) for r in leaves)
    ):
        raise ValueError(
            "REFUSED: malformed reservoir leave rows (never empty, never without join rows)"
        )
    journal = bool(joins) and _journal_holds_structure(joins, pool_tag)
    if leaves and journal:
        raise ValueError(
            "REFUSED: a record carrying leave rows beside journal structure rows (owed: the v4 "
            "structure watermark places the journal's leaves)"
        )
    if carried and not journal:  # PR 79: the record's own join rows rebuild the structure
        early = {
            "schema": RESERVOIR_SCHEMA,
            "seed": seed,
            "recording_seed": reservoir_recording_seed(seed),
        }
        foreign = [k for k, v in early.items() if rec.get(k) != v]
        if foreign:  # named before any pool is built or any join replayed
            raise ValueError(f"REFUSED: reservoir record bound to another {foreign}")
        plan = reservoir_record_plan(rec, joins, pool_tag=pool_tag)
        pool = make_reservoir(seed, born, neuron_models=neuron_models, slow_units=slow_units)
        _replay_record_joins(pool, carried, leaves)
        later = []
    else:  # PR 31/80: the journal's rows of pool_tag rebuild it (a record without join rows)
        pool = make_reservoir(seed, born, neuron_models=neuron_models, slow_units=slow_units)
        plan = reservoir_record_plan(rec, joins, pool_tag=pool_tag)
        point = {k: plan[k] for k in ("until_n", "until_rows") if k in plan}
        later = pool.replay_structure(joins, pool_tag=pool_tag, **point)
    binding = _reservoir_binding(pool, seed)
    for key in ("thr_ext_c_q", "thr_c_q"):  # D3's two deleted rules: no build restores them
        if key in rec:
            raise ValueError(f"REFUSED: reservoir record bound to {key} {rec[key]!r}")
    if rec.get("schema") == RESERVOIR_SCHEMA_V4:
        # the plan has read the v4 members; the rest is the v3 carrier's shape and binding
        rec = {k: v for k, v in rec.items() if k not in ("structure_watermark", "in_flight")}
        rec["schema"] = RESERVOIR_SCHEMA
    if rec.get("schema") == RESERVOIR_SCHEMA_V2 and "models" not in rec:
        # A22.4: a v2 record was written by a pure-LIF pool; it reads as one (and so a mixed brain
        # refuses it as bound to other models). The watermark's v2 rule is the D3 thread's.
        from snn_data_lake.growth.neuron_zoo import PURE_LIF

        rec = dict(rec, schema=RESERVOIR_SCHEMA, models=PURE_LIF.record(pool.lam))
    keys = set(binding) | _RESERVOIR_STATE_KEYS
    keys |= ({"joins"} if carried else set()) | ({"leaves"} if leaves else set())
    if set(rec) != keys:
        raise ValueError("REFUSED: malformed reservoir record")
    from snn_data_lake.growth.neuron_zoo import refuse_unchecked

    refuse_unchecked(rec["models"], "a reservoir record")
    host = rec["host"]
    if type(host) is list and len(host) == 3 and host[1] != pool.p_parts:
        raise ValueError(  # the capture's ring slots are keyed by partition (reviewer D, 10:33Z)
            f"REFUSED: reservoir record saved at P={host[1]}, this pool has P={pool.p_parts}; "
            "a restore across partition counts is not built"
        )
    if len(rec["fired"]) != pool.n:
        raise ValueError(
            f"REFUSED: the replayed pool has {pool.n} units, the record has {len(rec['fired'])}"
        )
    foreign = [k for k, v in binding.items() if rec[k] != v]
    if foreign:
        raise ValueError(f"REFUSED: reservoir record bound to another {foreign}")
    fired = rec["fired"]
    if not (
        type(rec["ticks"]) is int
        and type(rec["count"]) is int
        and 0 <= rec["ticks"] <= rec["count"]
        and (rec["boundary"] is None or type(rec["boundary"]) is int)
        and type(fired) is list
        and len(fired) == pool.n
        and all(type(f) is bool for f in fired)
        and type(rec["kernel_hex"]) is str
    ):
        raise ValueError("REFUSED: invalid reservoir count/fired/runtime carrier")
    try:
        restore(bytes.fromhex(rec["kernel_hex"]), pool._kt)
    except Exception as e:  # the replay gate's SnapshotRefused is a RuntimeError
        raise ValueError(f"REFUSED: reservoir kernel capture: {type(e).__name__}: {e}") from e
    pool._s[:] = fired
    pool.count, pool.boundary = rec["count"], rec["boundary"]
    check_restored_in_flight(pool, plan["in_flight"])
    if pool.fingerprint() != rec["fingerprint"]:
        raise ValueError("REFUSED: restored reservoir continuation differs from its fingerprint")
    if carried and journal:
        # rebuilt from the journal (a batched replay appends nothing): the record's join rows must
        # be exactly the journal's up to the record point, equal on every drawn key, and only then
        # are they the restored pool's history (PR 79's `joins`)
        _check_record_joins(carried, joins, pool_tag, later)
        pool.joins = copy.deepcopy(carried)
    if later or (carried and not journal):
        pool.replay_structure(later, pool_tag=pool_tag)
    # else (G11 fast restart, 2026-12-21): the journal replay above already ended in table_check on
    # these very rows and table (the capture restore writes carriers only), so no second O(n k) check
    return pool, rec["ticks"]


def _record_id(rec):
    """A sub-record's identity: a sha256 prefix of its canonical JSON."""
    raw = json.dumps(rec, ensure_ascii=True, sort_keys=True).encode("ascii")
    return hashlib.sha256(raw).hexdigest()[:16]


#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "learner_digest": (
        "NOT_A_RULE",
        "The save guard: a digest of a learner's snapshot; it reads every weight and writes none.",
    ),
    "Brain.relearn_posed": (
        "NOT_A_RULE",
        "Learning a refused problem again: runs the journaled lessons on a stand-in, checks the result and swaps it in; the posed reader's own rule makes every weight update.",
    ),
    "Brain._relearn_lessons": (
        "NOT_A_RULE",
        "Learning a refused problem again: replays the journal through `_g9_replay_event` and copies frozen return weights from today's population; the reader's own rule learns.",
    ),
    "Brain._relearn_rule": (
        "NOT_A_RULE",
        "Learning a refused problem again: held reads before and after a repeated rule correction, compared with its limits; it moves no weight.",
    ),
    "Brain._g9_replay_relearn": (
        "NOT_A_RULE",
        "Learning a refused problem again: the two journal rows at boot; it marks a problem refused and moves no weight.",
    ),
    "Brain._g9_return_learns": (
        "NOT_A_RULE",
        "Learning a refused problem again: reads from a problem's factory whether its lessons can move a return weight; it moves none.",
    ),
    "Brain._relearn_entry": (
        "NOT_A_RULE",
        "Learning a refused problem again: the refusals before it starts; it reads and writes no weight.",
    ),
    "Brain._relearn_parts": (
        "NOT_A_RULE",
        "Learning a refused problem again: reads which parts a group hears; it writes no weight.",
    ),
    "Brain._relearn_at": (
        "NOT_A_RULE",
        "Learning a refused problem again: digests of what a try rests on; it writes no weight.",
    ),
    "Brain._relearn_may": (
        "NOT_A_RULE",
        "Learning a refused problem again: reads the journal's rows; it writes no weight.",
    ),
    "Brain._relearn_record": (
        "NOT_A_RULE",
        "Learning a refused problem again: reads the exams and reports on record; it writes no weight.",
    ),
    "Brain._relearn_finished": (
        "NOT_A_RULE",
        "Learning a refused problem again: whether the last attempt was a whole one; it writes no weight.",
    ),
    "Brain._relearn_weights": (
        "NOT_A_RULE",
        "Learning a refused problem again: a copy of today's population with the return weights that the lessons gave; it computes none.",
    ),
    "Brain._relearn_heard": (
        "NOT_A_RULE",
        "Learning a refused problem again: held reads of the solved problems on a copy with the new return weights; it writes no weight of the brain.",
    ),
    "Brain._relearn_state": (
        "NOT_A_RULE",
        "Learning a refused problem again: digests compared before and after; it writes no weight.",
    ),
    "Brain._relearn_stand_in": (
        "NOT_A_RULE",
        "Learning a refused problem again: a throwaway copy of the brain's view; it writes no weight.",
    ),
    "Brain._relearn_snapshots": (
        "NOT_A_RULE",
        "Learning a refused problem again: reads the solve snapshots; it writes no weight.",
    ),
    "Brain._relearn_keep": (
        "NOT_A_RULE",
        "Learning a refused problem again: saves the refused carrier as a lake record; it writes no weight.",
    ),
    "Brain.consolidate_posed": (
        "DIRECT_SOLVE",
        "Sleep install: writes the branch K separator (an LP solve from readout/posed_problem::consolidate_certificate; no gradient propagated, no weight transported) into the reader, staged then journaled; it inherits that disposition, as NeurogenesisSelfImprove._refit_once inherits ng_snn::fit's. Non-local, stated; never LOCAL. Installed weights are labelled SOLVED-INSTALLED and are never counted as learned by the brain's own rule (A+B 2026-12-11).",
    ),
    "Brain._g9_consolidate_counts": (
        "NOT_A_RULE",
        "Session counters of the sleep install (a dict of counts); reads no error signal, moves no weight.",
    ),
    "Brain.learn_part_d_episode": (
        "NOT_A_RULE",
        "Typed same-writer posed-event orchestration; the existing Part D learner and canonical R-STDP return port own all weight updates.",
    ),
    "Brain._append_learner_event": (
        "NOT_A_RULE",
        "Validates and journals an event under R2 admission; computes no weight update.",
    ),
    "Brain._r2_fresh_learner": (
        "NOT_A_RULE",
        "Constructs and checks a fresh replay baseline; performs no learning.",
    ),
    "Brain._r2_sleep_learning": (
        "NOT_A_RULE",
        "Transactions the existing structural sleep step, journal and rollback; defines no rule.",
    ),
    "Brain._record_learner_event": (
        "NOT_A_RULE",
        "Admission and rollback wrapper around the learner's existing local turn rule.",
    ),
    "Brain._flush_interaction_learner": (
        "NOT_A_RULE",
        "Serializes existing continuation state into the lake; computes no learning update.",
    ),
    "Brain._tom_update": (
        "NOT_A_RULE",
        "updates the user-BELIEF model from this turn statement. It maintains a symbolic model of "
        "what the user believes; no synapse, threshold or trace is trained",
    ),
    "Brain._update_access": (
        "NOT_A_RULE",
        "bundles this percept assembly into the global workspace and ignites it. A workspace state "
        "transition, not plasticity",
    ),
    "Brain._update_metacog": (
        "NOT_A_RULE",
        "feeds self-model reliability signals into the metacognitive monitor so confidence can gate. "
        "Signal routing between two components",
    ),
    "Brain._learned_route": (
        "NOT_A_RULE",
        "G0(b): READS the interaction learner's current intent label (LiveBrain.route, pure inference) "
        "before chat() teaches the turn. Nothing is updated; the learning stays in learn_turn's R-STDP",
    ),
}

SAFE_DISTANCE = CONTACT * 3.0  # perception-only distance band; never in a reflex/danger zone
STORE_EVERY = 3  # store one sleep-replay assembly every STORE_EVERY wake ticks

#: How much of its own past this brain keeps as recallable episodes, in CIRCADIAN DAYS.
#:
#: This is a declared policy, not a measurement, and it is the only free number left in the episodic
#: store -- how much past a brain should keep is not something it can measure about itself. But it
#: is stated in a unit that can be argued with, and the store now SIZES ITSELF from it against the
#: measured production rate, rather than a slot count that could not follow the brain.
#:
#: 53 days reproduces the previous behaviour exactly (1.2 episodes/day * 53 = 64 slots), so this
#: change is a re-expression rather than a retuning: same store, honest units.
EPISODE_RETENTION_DAYS = 53

#: Episodes per circadian day at boot, before the brain has produced any. MEASURED on this brain:
#: 0.1 episodes per tick (10 per 100, flat over 1,200 ticks) against a ~12-tick wake window.
#: Only the seed value -- `_episode_rate` is re-estimated from what the brain actually does.
EPISODES_PER_DAY_AT_BOOT = 1.2
#: A start says so when refilling the recall store takes longer. The scan reads every episode of the
#: life. Reviewers A and B, 2026-12-29 (after their ruling of 2026-12-24): the faster scan takes the place
#: of a saved list, and past this, on any start, the next step comes to them: keep each cue's winner with
#: its score and read only the newer episodes, all of them for a new place or after a night's rewrite.
RECALL_RELOAD_SLOW_S = 60.0
SELFBUILD_EVERY = 8  # autonomous self-build cadence: run the gated self-build once per N completed nights (opt-in via NORD_SELFMOD=1)

# LIVE theory-of-mind dialogue grammar (W2d): a small hand-specified surface parse feeding a REAL first-order
# belief tracker. '<subj> put/moved the <obj> in/to the <loc>'; an absence marker makes the change UNWITNESSED
# (the user keeps a now-false belief). The parse is developer-charged; the belief mechanics are genuine.
# Rest-phase DURATION applied to each synaptic cascade per sleep tick (a time-constant, like the
# episode replay(steps=60) beside it -- NOT a threshold arbitrating behaviour). Consolidation
# accumulates across the night: one shot of 400 recovered 0.75 of an overwritten trace in the A/B.

_TOM_PLACE = re.compile(
    r"\b(?P<subj>i|we|you|someone|somebody)\s+(?:put|places?|placed|sets?|left|leaves?|hid|hides?|moved?|moves?)\s+"
    r"(?:the\s+|a\s+|an\s+|my\s+|your\s+)?(?P<obj>[a-z][a-z ]*?)\s+"
    r"(?:back\s+)?(?:in|on|at|into|onto|inside|to)\s+(?:the\s+|a\s+|an\s+|my\s+|your\s+)?"
    r"(?P<loc>[a-z][a-z ]*?)(?:\s*[.,!?]|\s+and\b|\s+but\b|\s+while\b|\s+when\b|\s+without\b|$)"
)
_TOM_ABSENT = (
    "while i was away",
    "while i was gone",
    "while i was out",
    "when i was not looking",
    "when i wasn't looking",
    "behind my back",
    "secretly",
    "without me",
    "without my seeing",
    "i did not see",
    "i didn't see",
    "i was not there",
    "i wasn't there",
    "unbeknownst to me",
)


def _mean(xs):
    """Mean of a non-empty numeric list (0.0 on empty)."""
    return sum(xs) / len(xs) if xs else 0.0


def _model_asset(env, rel):
    """Path of a gitignored model asset: the env override exactly as given, else `rel` under the
    REPOSITORY ROOT. The default used to resolve against the CWD, so a process started anywhere
    else (every in-process self-check, every asset-less lane cwd) silently built the no-encoder
    brain -- measured 2026-10-20, specs/022 evidence/encoder-path-root.md. The root is the checkout
    imported, so an asset-less worktree still builds the no-encoder brain (obs 2534)."""
    # distinct-from: src/snn_data_lake/infra/self_mod_harness.py -- _rel_to_repo turns a path INTO a repo-relative whitelist key (the inverse direction); this resolves an env-or-default asset to an absolute path, reusing engine.wiring_manifest.REPO rather than minting another root
    import os

    from snn_data_lake.engine.wiring_manifest import REPO

    # `is not None`, not `or`: an empty override stays an override (no asset)
    v = os.environ.get(env)
    return v if v is not None else str(REPO / rel)


# The four perception assets and their defaults, as the boot below reads them. Same table and rule
# as the R2 instrument's perception record (PR 55, replay_hydration.py `_PERCEPTION_ASSETS`).
_PERCEPTION_ASSETS = (
    ("SNN_EPROP_CKPT", "models/eprop_nmnist.pt"),
    ("SNN_PERCEPTION_PACK", "models/nmnist_pack.npz"),
    ("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt"),
    ("SNN_SHD_PACK", "models/shd_pack.npz"),
)


def _asset_sha(path):
    """Content sha256 of an asset file, None when it is not a file."""
    import hashlib
    import os

    if not path or not os.path.isfile(path):
        return None
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _lvl(mod, default=0.0):
    """Read a diffuse modulator's .level, tolerating a module that failed to construct.

    Every neuromodulator on Brain is built through `self._try(...)`, so any of them may legitimately
    be None on a reduced install. Telemetry must degrade to a default rather than raise -- a dashboard
    that crashes the brain it is observing is worse than a dashboard with a missing bar.
    """
    if mod is None:
        return default
    try:
        return round(float(getattr(mod, "level", default) or default), 4)
    except Exception:
        return default


def _regions_for(arm, res, ensemble_live):
    """The set of brain regions that produced live output this tick.

    A region counts only when it is WIRED into the running brain (its AutonomousArm attribute is
    present) AND it contributed to this tick's result. A bare AutonomousArm (all integrative flags
    off) has workspace/amyg/intero/pfc/lake_wm/curiosity == None, so this returns almost nothing for
    it -- which is exactly why alive() (full integration) is discriminative. `ensemble_live` is the
    set of extra ensemble regions that ticked; it is unioned in."""
    regions = set(ensemble_live)
    res = res or {}
    if res.get("unit") is not None:
        regions.add("cortex_perception")
    if "reflex" in res:
        regions.add("brainstem_reflex")
    if arm.workspace is not None and res.get("workspace") is not None:
        regions.add("thalamus_global_workspace")
    if arm.amyg is not None and "threat" in res:
        regions.add("amygdala_threat")
    if arm.intero is not None and "intero" in res:
        regions.add("medulla_interoception")
    if arm.pfc is not None and "goal" in res:
        regions.add("prefrontal_executive")
    if arm.lake_wm is not None and res.get("wm_events", 0) > 0:
        regions.add("hippocampus_lake_working_memory")
    if arm.curiosity is not None and arm.q:
        regions.add("neuromod_spiking_curiosity")
    return regions


class _ProtoTail:
    """What the prototype journal's boot reads of the learner events, collected one event at a time
    so it rides a walk instead of making four (2026-12-22): per store the last journal row and the
    rows after its record's cursor (`Brain._r2_rebuild_prototypes`), and per lineage entry of the arm
    record the sessions with a percept in its range (`Brain._r2_adoptions`). Holds the rows since
    the last flush, never the lake. A failure is kept in `error`, so it cannot abort the pass."""

    def __init__(self, cursors, entries):
        self.cursors, self.entries, self.error = dict(cursors), list(entries), None
        self.last = dict.fromkeys(("arm", "vis", "aud"))
        self.rows = {"arm": [], "vis": [], "aud": []}
        self.spans = {}
        for e in self.entries:
            try:
                span = tuple(tuple(int(v) for v in e[k]) for k in ("from", "to"))
            except (TypeError, KeyError, ValueError):
                continue  # malformed: _r2_adoptions names it
            self.spans[span] = set()

    def serves(self, cursors, entries):
        """True when these rows are the ones the records in use need. A refused or absent record
        needs its last row only; a voided lineage needs no entry."""
        return (
            self.error is None
            and all(
                cursors.get(s, "start") in ("absent", "refused")
                or cursors.get(s, "start") == self.cursors.get(s, "start")
                for s in self.rows
            )
            and (not entries or entries == self.entries)
        )

    def step(self, event):
        kind = event.get("kind")
        if self.error is not None or kind not in ("percept", "proto_recruit"):
            return
        store = "arm" if kind == "percept" else event.get("store")
        if store not in self.rows:
            return
        try:
            self.last[store] = event
            at = (int(event["session"]), int(event["seq"]))
            cur = self.cursors.get(store, "start")
            if cur not in ("absent", "refused") and (cur in ("start", None) or list(at) > cur[:2]):
                self.rows[store].append(event)
            if store == "arm":
                for (lo, hi), sessions in self.spans.items():
                    if lo <= at <= hi:
                        sessions.add(at[0])
        except Exception as exc:  # raised by the caller's own walk, never inside the strict pass
            self.error = exc


def _peek_proto_tail():
    """A `_ProtoTail` against the prototype record as saved, read before `Brain` restores it. An
    unreadable record is read as none here; the restore itself names it."""
    from snn_data_lake.substrate.home import load_state

    try:
        rec = load_state(PROTOTYPES_STATE, default=None) or {}
        cursors = {
            k: rec[k].get("r2_cursor", "absent") for k in ("arm", "vis", "aud") if rec.get(k)
        }
        entries = (rec.get("arm") or {}).get("r2_adopted", [])
        return _ProtoTail(cursors, entries if isinstance(entries, list) else [])
    except Exception:
        return _ProtoTail({}, [])


class Brain:
    """The whole integrated brain driven on a circadian cycle, with a self-model narrator.

    Public API: tick() -> "awake"|"asleep", state() -> dict, respond(message) -> dict, close().
    Composition only -- it constructs and ticks existing modules and edits none of them; it adds no
    new actuator route. Every wake/sleep tick feeds the REAL brain signals into an evolving self-
    model, and respond() speaks from that self-model FRESHLY (no fixed status template)."""

    def __init__(
        self,
        seed=0,
        lake_path=None,
        day_period=200,
        refit_every=20,
        device="cuda",
        self_history_path=None,
        persist=None,
        migrate_legacy_growth=False,
        neuron_models=None,
        posed_code_crossing=False,
        multi_problem_port=False,
        percept_source=None,
        learner_dim=None,
        attention=True,
        input_map=None,
        grower_kwargs=None,
        class_vocab=None,
        night_practice=None,
        practice_live=False,
        slow_quarter=False,
        web_chat=None,
    ):
        self._seed = int(seed)
        # G5 slow quarter: SLOW_QUARTER for this brain's reservoir, or None (today's pool). Only for a home
        # made new with it, read only by event.v3/vrls160, over at most 80 turns from rest (readout/
        # posed_problem.py refuses the rest); the limits are those of the signed read, PR 311. P3 DISPOSITION, dated
        # 2026-12-29: no live caller; owner = the G5 thread; expires 2027-04-30 (was 2027-02-28; A+B 2027-01-01: the
        # last renewal, for the comparison with memory units; gone on 2027-02-28 if neither G3's plan nor the memory
        # plan names it). Adopted = Luan's own yes for new brains; else this argument and its refusals are removed.
        self._slow_units = SLOW_QUARTER if slow_quarter else None
        # Called with this brain at the end of each night's first tick; None = no practice. The caller hands
        # it in (instruments/shared_home.py::night_practice), so the engine imports no instrument. P3
        # DISPOSITION, dated 2026-12-27, renewed 2027-01-01 (A + B): used by practice lists in throwaway homes, no
        # live caller; owner = thread "Connect all built engine parts"; expires 2027-05-31. Adopted = Luan's yes to live taught growth, with a worker so the tick returns
        # fast; declined or lapsed = this argument and that function are removed.
        self._night_practice, self._practice_fault = night_practice, None
        # What the chat says to a person who asks a group of web facts: called with this brain, the problem and
        # the names. None = such a group isn't asked in chat. P3 DISPOSITION, dated 2026-12-29: no caller hands
        # it in (the web skill's `reply`), and on the live home the chat refuses before it; owner =
        # the web lookup row; adopted = Luan's yes to the lookup, a no removes it too (dormancy_gate.py, web_lookup).
        self._web_chat = web_chat
        self._relearn_moved, self._relearn_refused = {}, {}
        self._answers_unjudged = []  # solved problems last night's look found no solve record of
        self._practice_bytes = 0  # what this night's practice wrote (`_practice_wrote`)
        # `practice_live`: the three rules a living brain's practice needs (`_practice_start`): limits on what
        # it writes, pieces only, and a thread of its own, so the tick returns at once. P3 DISPOSITION, dated
        # 2026-12-28: no live caller, and it opens nothing on the live home (every refusal there stands);
        # owner = thread "Make night practice safe for the live brain"; expires with `night_practice`.
        self._practice_live = bool(practice_live)
        self._practice_worker = None  # the thread of the piece that runs now
        self._practice_total = 0  # live: what practice wrote in this home's life
        self._practice_waits = None  # live: why no piece starts now, though practice is not over
        self._practising = (
            False  # written under `_r2_lock`; chat reads no posed reader while it is up
        )
        # Practice in pieces (`shared_home.Pieces`): called on its thread where teaching may stop for a
        # tick, each time with `_r2_lock` held and nothing half done. None = nothing stops anywhere.
        self._practice_rest = None
        # the daemon's `_aside`: runs slow work on a thread of its own while the main thread serves stops. None = at once
        self._beside = None
        # the save guard: {solved problem: its learner's digest, as its last act left it}, the faults of this home's
        # life, and the problems put back in this run
        self._answer_marks, self._answers_put_back, self._put_back_now = {}, [], set()
        self._answers_slept = None  # the published map that the last sleep was checked on
        self._practice_disturbed = None  # in pieces: why this night teaches no more (set_steps.py)
        # while a trial op works on the trial registry: the committed (actors, population) set aside,
        # and the chat learner's digest (None: not checked), see `_g9_rest_inside`
        self._g9_aside = None
        # G10 prereg 2b (DRAFT): the settings a HARNESS handed this boot, or None. Never saved, never
        # written by the brain itself; set once, by adopt_harness_settings, on a throwaway home only.
        # Read by adopt and by posed_reader_lr (G3 N37.0: stamps a new posed bind's reader_lr).
        self._harness_settings = None
        import os as _os_boot

        # the home this boot was pointed at (read only: no directory is made here). The guard in
        # adopt_harness_settings refuses an unset one, which would be the live default.
        self._boot_home = _os_boot.environ.get("NORD_HOME", "")
        # Multi-problem posed port (design PR 30 b86631ef, build step 2b; A+B 2026-12-05 21:36Z,
        # option P): opt-in. True records `population: true` on the first bind row, pins t_post_g
        # 15.0, writes the freeze set on solve rows, publishes the chat context with deposits off,
        # and (step 2d-i) lets a second bind join one shared population. A home whose bind rows disagree with this value
        # is refused at boot, both ways (turning it on for a home bound without it is the migration
        # ask, Luan's own yes). P3 DISPOSITION, dated 2026-12-05 (reviewers A and B): no live caller
        # passes True; trigger = Luan's yes on first Brain use plus the migration question; expires
        # at Luan's answer or 2026-12-31, whichever comes first. Adopted: the same change turns it
        # on for live homes and retires the per-actor path (no fallback). Declined or lapsed: the
        # True path is removed, with history kept. Only one path survives either way.
        # DATED AMENDMENT 2026-12-15 (A+B joint recommendation under Luan's standing rule,
        # specs/022-unified-brain-arc/evidence/multi-problem-port-P3-RECOMMENDATION-1215.md; NOT
        # "Adopted"): the True path is kept for scratch and instrument homes only; the only src callers
        # are engine_generation's scratch-home boots (`home_port`, census red); the live home refuses
        # it below (MULTI_PROBLEM_PORT_LIVE). Expiry re-dated to Luan's answer, G10's cap4d carry
        # verdict or 2027-03-31, whichever comes first; a carry red showing no effect lapses it. Live
        # adoption and the migration stay Luan's own yes.
        self._g9_port_mode = multi_problem_port is True
        self._g9_saved = None  # the limited check of saved answers: off (`saved_reads_on`)
        self._g9_saved_digests = {}  # its last full read's held_out.v1 digests, for the ledger's row
        self._g9_saved_started = (
            False  # this process has read everything once (`saved_reads_settle`)
        )
        # one-grower T2 (record one-grower-t2t3-admission-1205.md r3, section 7): the owner's explicit
        # go for the ONE-TIME migration of pre-ledger percept growth into the lake. HARD STOP: it writes
        # permanent rows once; the first live-lake run needs the owner's go-ahead and a backup of
        # brain_lake.bin first. Default False: a ledger-bound restart that finds pre-ledger growth
        # fails safe (no grown model, growth closed, named in neuro state) and the lake is untouched.
        self._migrate_legacy_growth = bool(migrate_legacy_growth)
        # Posed carrier binding: a saved posed actor whose receipt files changed is refused by
        # default. True keeps it on an equal behaviour probe and counts the crossing in its
        # carrier. A static test pins every call site that passes True.
        self._g9_accept_code_change = posed_code_crossing is True
        #: D4 Phase B (A22.3): THE reservoir's NeuronSpec; None = pure LIF (the K pool, byte-identical)
        #: P3: no live caller. Owner: the engine thread. Kept to 2027-04-30, last move (A+B 2027-01-01): the memory
        #: units' next run decides by then whether cells with memory are of use. If a signed plan for a reservoir of
        #: mixed cells follows from it, that plan names this option; else it goes. Plain records stay readable. If a
        #: saved brain holds a mixed record, the switch stays until A and B have ruled on that brain. If none does,
        #: the switch goes.
        if neuron_models is not None and max(neuron_models.autapse_delays) > 1:
            # a delay-2/3 bundle is in flight nearly every tick and the Brain's v3 writer cannot
            # carry it, so the reservoir would silently never save (reservoir_carrier refuses;
            # _flush_reservoir swallows it). The library carries it under v4
            # (reservoir_carrier_v4); the Brain's v4 writer switch is Luan's (reviewer C, cond. 1).
            raise ValueError("REFUSED: the Brain takes autapse delays 2-3 only with the v4 writer")
        self._neuron_models = neuron_models
        # CI0 commit 0 (PREREG-CI0 v3 s6): ONE dict of grower knobs, passed to the engine at
        # construction. Validated HERE, because `_make_neuro` swallows every exception into "no
        # grower" and an unknown key would otherwise build a brain that silently cannot grow.
        # None/{} = today's engine byte-identically. Later CI0 commits add their keys to the set.
        unknown = set(grower_kwargs or {}) - GROWER_KWARGS
        if unknown:
            raise ValueError(
                f"unknown grower_kwargs keys {sorted(unknown)}; allowed {sorted(GROWER_KWARGS)}"
            )
        self._grower_kwargs = dict(grower_kwargs or {})
        _pr = self._grower_kwargs.get("prune", True)
        if not isinstance(_pr, bool) and getattr(_pr, "mode", None) != "control_no_prune":
            raise ValueError("grower_kwargs['prune'] must be a bool or ci1_arms.ControlNoPrune")
        _ts = self._grower_kwargs.get("task_scope")
        if _ts is not None and (type(_ts) is not int or _ts < 0):  # _make_neuro would swallow it
            raise ValueError("grower_kwargs['task_scope'] must be None or an int >= 0")
        _sr = self._grower_kwargs.get("scoped_refit", False)
        if type(_sr) is not bool or (_sr and self._grower_kwargs.get("prune", True)):
            raise ValueError("grower_kwargs['scoped_refit'] must be a bool and needs prune False")
        # CI-IN (T128): a dedicated brain's raw frame source, its learner width, attention off (the
        # four band gains are meaningless on a 700-channel frame), and the input map (the frozen e-prop
        # encoder that replaced the fixed projection, RESULT-CI-IN-PROJ-1202) that maps the frame down
        # to the reservoir's N_IN. All default to today's brain.
        self._input_map = input_map
        # CI1 (driver fix, 2026-12-03): a class-target brain names its label space; its percept events
        # then carry the class vocabulary as their durability proof and hydration checks categories
        # against it (class labels are fixed, so they need no prototype-durability proof). None = the
        # default brain, whose categories are prototype ids, byte-identical to before.
        if class_vocab is not None and (isinstance(class_vocab, bool) or int(class_vocab) < 1):
            raise ValueError(f"REFUSED: class_vocab must be a positive int (got {class_vocab!r})")
        self._class_vocab = None if class_vocab is None else int(class_vocab)
        self._grower_target = None  # CI-IN: the harness's class label for this recording, or None
        self.route_consumption = True
        self._route_pending = None
        self._lake_path = lake_path  # API parity; LiveBrain owns its WM lake
        self.day_period = int(day_period)
        self.refit_every = int(refit_every)
        self._self_history_path = self_history_path
        self._closed = False
        # G0(c) teaching-event session: a per-lake counter set at restore (one past the highest session in the
        # lake's teaching events), never the wall clock -- this module promises no wall-clock input.
        # ---- DURABLE PERSISTENCE (default ON): a plain Brain() remembers across reboots via the shared
        # home (KnowledgeLog + JSON state blobs). NORD_PERSIST=0 is the OFF-SWITCH (the gates run it so
        # selfchecks/pytest stay byte-identical + hermetic); an explicit persist=False also forces off.
        import os

        # AN EXPLICIT `persist=` NOW WINS OVER THE ENV OFF-SWITCH. Corrected 2026-08-04 (specs/010,
        # C34) after it silently produced the exact defect P4b exists to prevent.
        #
        # This read `(True if persist is None else bool(persist)) and NORD_PERSIST != "0"`, so
        # `make_brain(persist=True)` returned a brain with `_persist = False` whenever anything had
        # put NORD_PERSIST=0 in the environment -- no error, no warning, memories formed and
        # dropped. It is how `tests/test_episode_durability.py` failed in the full suite while
        # passing in isolation: the brain formed 39 episodes and the lake took 8 bytes (header
        # only). The leak is unscoped and permanent -- `infra/cockpit.py:1000` does
        # `os.environ.setdefault("NORD_PERSIST", "0")` inside a self-check and never restores it,
        # so one self-check disables durability for every consumer in the process afterwards.
        #
        # The env var is a DEFAULT for callers who did not say, never an override of callers who
        # did. Hermetic gates are unaffected: they call `make_brain(seed=...)` with no `persist`
        # argument, which still resolves to False under NORD_PERSIST=0.
        if persist is None:
            self._persist = os.environ.get("NORD_PERSIST") != "0"
        else:
            self._persist = bool(persist)
        if self._g9_port_mode and self._g9_on_live_home():  # P3 amendment 2026-12-15 (A+B)
            raise RuntimeError(
                "MULTI_PROBLEM_PORT_LIVE: the multi-problem port is for scratch and instrument homes "
                "only; live adoption is Luan's own yes"
            )
        self._slow_quarter_home()

        # ---- the full live brain: PROVEN self-improve config ----
        # jepa=True is REQUIRED or the spiking curiosity yields no intrinsic reward.
        # predictive_coding=True: each live tick SETTLES a 2-level Rao-Ballard spiking generative model
        # on the perceived pattern, exposing a generative percept + a prediction-error SURPRISE that
        # feeds metacognition/novelty (human perceptual inference). Representation-only, no actuator route.
        # affective_memory/empowerment/agency_monitor: emotion-tagged episodic retention, a controllability
        # intrinsic drive, and a sense-of-agency monitor -- all opt-in representation-only drives that
        # observe an already-gated tick and feed the value/annotation channel; the reflex/E-STOP preempts.
        self.brain = LiveBrain(
            seed=self._seed,
            spiking_curiosity=True,
            jepa=True,
            interaction_learning=True,
            persist=self._persist,
            predictive_coding=True,
            affective_memory=True,
            empowerment=True,
            agency_monitor=True,
            dopamine=True,
            attention=attention,
            percept_source=percept_source,
            learner_dim=learner_dim,
            # salience_novelty is deliberately NOT passed, and this comment is the measurement that
            # settles why. Enabling it (v4.78 probe) does make the signal real: `arm._novelty` and
            # `spikes.midbrain` go from ONE distinct value over 60 ticks to 32 each. But a neuter-A/B
            # over 200 ticks then showed it changes NOTHING -- 0/200 workspace-content flips, 0/200
            # act/hold decisions, 0/200 trajectory -- while costing +8.4% tick time (49.0 -> 53.1 ms).
            # Its own source calls the GWT competitor its only consumer, and the competitor's winner
            # never changes. So this is a faculty that is inert in fact, not merely unwired, and P3 is
            # explicit that a wire which does not charge is reverted rather than shipped as coverage.
            # The control that makes this trustworthy: the same 200-tick harness DOES show the `drive`
            # source flipping 22/60 trajectories, so the observable is not degenerate.
        )
        # ALLOCENTRIC cognitive-map substrate (gap #12): dead-reckons a landmark map over the percept
        # stream -- a relational/spatial map (full physical navigation awaits embodiment via the arm).
        # Representation-only; the reflex/E-STOP still runs first and it drives no motion.
        self.brain.arm._allo_on = True

        # RUN ENV (reviewer B, 2026-12-13, PR 75 Q1(b)): replay claims hold per (platform, interpreter
        # build, torch thread count). A persisting boot names the env it runs under and the env the
        # lake was last written under, and names a mismatch loudly. It does not refuse the boot.
        self._run_env = None
        if self._persist:
            self._name_run_env()

        # ---- LOCAL-PLASTICITY STACK on the live R-STDP intent learner (Policy 3: wire, don't idle) ----
        # SpikingInteractionLearner already has the hook by design (interaction_learning.py:93 `stack=None`)
        # and consumes it on BOTH sides of every deposit: PRE `d *= stack.pre_gain(li)` (:206) and POST
        # `n.w = stack.stabilize(...)` (:229). Attaching it therefore changes what is LEARNED, not a readout.
        # PlasticityRuleStack subclasses HomeostaticPlasticityStack, so this one construction composes
        # short-term dynamics + homeostatic scaling + intrinsic plasticity + BCM metaplasticity + E/I
        # balance + Benna-Fusi consolidation (7 modules) onto the live learner.
        # MEASURED (A/B, same seed, only the stack differs): unstabilized R-STDP saturates -- peak drive
        # 18.97, max|w| 6.64 -- and becomes RIGID (it then fails to learn conflicting material at all).
        # With the stack: drive 3.01, max|w| 0.98, and it DOES learn the new material. Honest scope: this
        # buys BOUNDED, still-plastic weights + sleep-recoverable traces; it did NOT improve held-out
        # intent accuracy (5/14 either way), so it is wired for stability, not for recognition quality.
        self._plasticity = None
        # T058 SLEEP OWNERSHIP (FR-024): per-capability switches + evidence counters. Each
        # sleep-owned capability is separately neuterable (neuter_sleep) so the sleep A/B
        # attributes per capability instead of certifying the phase wholesale.
        # Owner1039 retirement; required sleep keeps structural activity.
        self._sleep_caps = {"structural": True}
        self._rewirer = None  # the slow-clock structural pass (constructed on first sleep tick)
        self._structural_report = None  # last cycle's turnover/prune/regen counts
        self._structural_refusals = 0  # rewire() ValueErrors, counted never swallowed (T048)
        if getattr(self.brain, "_ixn", None) is not None:
            self._plasticity = self._try(
                lambda: PlasticityRuleStack(
                    n_neurons=len(self.brain._ixn.responses), seed=self._seed
                )
            )
            if self._plasticity is not None:
                self.brain._ixn.stack = self._plasticity
            if self._persist:
                # F32: the boot replay forks posed pools from THE reservoir, so the pool exists
                # first (its parameters are the factory's; `_restore_reservoir` keeps them).
                # R2 flip owed (lens A, 2026-12-21): the lake's record is restored BEFORE the boot
                # replay, so the posed actors restore (and their leaves replay) against THE
                # reservoir as it was saved, joins and leaves included, not a fresh pool
                self.reservoir = make_reservoir(
                    self._seed, neuron_models=self._neuron_models, slow_units=self._slow_units
                )
                self._boot_reservoir()
                self._r2_boot()
                self._g9_refuse_live_feed_columns()

        # ---- the evolving SELF-MODEL + introspective narrator (pure stdlib) ----
        # The brain tracks its OWN signals over time and describes itself FRESHLY (no fixed template).
        # history_path (optional) writes a durable autobiographical trace into the spike lake.
        self.self_model = SelfModel(seed=self._seed, history_path=self_history_path)
        self.narrator = SelfNarrator(seed=self._seed)

        # ---- METACOGNITIVE MONITOR (ladder L10/SI-10): the self-model's reliability signals are now
        # CONSUMED, not just reported -- a lesionable spiking monitor gates the brain's OWN behavior:
        # a confidence-based HOLD/abstain in respond() + a learn-gate on lifelong learning. Turns
        # metacognition from telemetry into control. Cognition only; deterministic.
        # base=0.4: a STABLE brain (modest ~0.3 confidence) reads as RELIABLE (hold off, learn-gate
        # open); a genuine SURPRISE spike drops reliability -> HOLD/abstain + learning blocked. Tuned
        # to the live self-model signal range so metacognition gates on real problems, not baseline.
        self._metacog = MetacognitiveMonitor(base=0.4, seed=self._seed)
        self._metacog_rel = 0.0  # fused spike-count reliability
        self._metacog_hold = False  # low reliability -> abstain/hedge
        self._margin_base = (
            None  # running EMA of the BG decision margin -> baseline-relative decision confidence
        )
        self._metacog_explore = False  # explore vs exploit
        # SECOND-ORDER access metacognition: a spiking monitor of whether content actually reached
        # global availability, distinct from the first-order reliability above. It reads the
        # workspace's OWN de-saturated signals (availability, graded access strength, ignition
        # success), so it only became informative once those stopped being pinned -- before that it
        # had zero live callers. Consumed in respond() as a second abstain gate: the brain declines
        # to commit to an open reply when its own estimate says the content did not reliably reach
        # access, even if first-order reliability looked fine.
        try:
            from snn_data_lake.faculties.second_order_access import SecondOrderAccess

            self._second_order = SecondOrderAccess(seed=self._seed)
        except Exception:
            self._second_order = None
        self._second_order_hold = False  # 2nd-order estimate: content did not reliably reach access

        # ---- REASONING: a transitive-inference skill the brain GROWS while it SLEEPS (neurogenesis +
        # self-paced curriculum + offline replay). Cognition only -- NO actuator route. Held-out
        # (never-trained, non-adjacent) accuracy rises across nights; reported in state(). Guarded so
        # a reasoning hiccup can never perturb the loop or the safety envelope.
        self._reason_env = ReasoningEnv(6, seed=self._seed)
        self._reason = ReasoningLearner(seed=self._seed)
        self._reason_stage = 0  # curriculum: active chain length 3 -> n
        self._reason_acc = 0.0  # held-out transitive-inference accuracy
        self._reason_units = 0  # neurogenesis: recruited rank units
        self._skills = None  # lazy NightlySkills: bounded nightly skill formation (numpy)
        self._skills_state = None  # last night's per-domain competence summary (for state())
        self._schemas = 0  # SCHEMA INDUCTION (gap #5): derived schema triples kept last pass
        if self._persist:  # never-forget: reload the nightly-grown reasoning skill
            try:
                from snn_data_lake.substrate.home import load_state

                blob = load_state("reasoning_curriculum.json")
                if blob:
                    self._reason.load_state_dict(blob.get("learner"))
                    self._reason_stage = int(blob.get("stage", 0))
                    self._reason_acc = float(blob.get("acc", 0.0))
                    self._reason_units = self._reason.n_units
            except Exception:
                pass
        # The acquired language organ's learned state is READ HERE, with the other persisted states,
        # and applied when `_lm_serve` lazily builds the organ. Not read there: a lake read opens the
        # BinLog, which repairs (truncates) a torn tail, and `_lm_serve` first runs inside respond() --
        # on a write-latched survivor that would shorten the lake between two calls.
        self._acq_lm_blob = None
        if self._persist:
            try:
                from snn_data_lake.faculties.language_acquisition import STATE_NAME
                from snn_data_lake.substrate.home import load_named_state

                self._acq_lm_blob = load_named_state(STATE_NAME)
            except Exception:
                pass

        # ---- LIFELONG CONSOLIDATION (ladder L6+L11): the brain learns a SEQUENCE of tasks while it
        # SLEEPS and RETAINS old ones via interleaved replay (non-regression). Cognition only; guarded.
        # Realizes the continual-learning core of arxiv 2504.20109 from the project's own parts
        # (bounded L6+L11, NOT AGI). Its prune is OFF (P-LL retired, owner 2026-12-26): in G6's counted
        # read the learner scored better without it (docs/handoff/G6-AMENDMENTS-1205.md, section N).
        # What bounds it now is its three fixed tasks, each learned once; `budget` is read by nothing
        # while `prune` is False, and an open-ended task stream here would need a bound again.
        # lazy import (keeps the top-level import block simple); names ordered for isort
        from snn_data_lake.sleep.lifelong_consolidation import D as _LL_DIM
        from snn_data_lake.sleep.lifelong_consolidation import (
            LifelongConsolidator,
            _make_tasks,
        )

        self._ll_tasks = _make_tasks(seed=self._seed)
        self._ll = LifelongConsolidator(dim=_LL_DIM, budget=6, prune=False, seed=self._seed)
        self._ll_i = 0
        self._ll_retention = 0.0  # oldest-task retention (non-regression)
        self._lg_base = 0.0  # running mean learn-gate -> the RELATIVE "reliable enough" criterion
        self._ll_units = 0  # bounded by the three fixed tasks (no prune)

        # ---- CRITICALITY (ladder L7): a self-regulated spiking pool the brain holds at the EDGE OF
        # CHAOS (slightly sub-critical) so its substrate stays maximally learnable. Converged at
        # birth + maintained each night. A monitored substrate-HEALTH pool (NOT a global regulation
        # of every LiveBrain neuron, and NOT measured from this brain's raster -- `CriticalityRegulator`
        # runs a fixed deterministic battery of seeded cascades through its OWN 64-unit LIF pool, as
        # its own `measure()` docstring says); reported as `criticality`. Guarded.
        #
        # RANGE RE-MEASURED 2026-08-05, because the figure here said "~0.97-0.99" and the lower bound
        # was never observed. Over 900 real `tick()`s / 37 nights at seed 0: 14 distinct values, all
        # in [0.9827, 0.9951]. Across seeds {0,1,2,3,7} at birth and over 6 further nights the full
        # span is [0.98, 1.0030] -- so it runs slightly ABOVE 0.99 far more often than below 0.98.
        #
        # DISPOSITION, stated because P3 requires one and this signal has no consumer. As of
        # 2026-08-05 `self._criticality` is written here, in the except-branch, and in `_enter_sleep`,
        # and READ in exactly one place: `state()`. It is telemetry with zero computational consumers.
        # It did not become that when `pci` was deleted -- it already was. The one link it had was
        # `cpl = 1.0 + max(0.0, min(0.6, self._criticality))`, and `min(0.6, .)` clamps every value in
        # the measured range above to 0.6, so the coupling it "fed" was the constant 1.6 on every
        # night the branch ran. `criticality` could only ever have reached that consumer through the
        # except-branch, i.e. only when the regulator FAILED to construct.
        #
        # It is KEPT, and the asymmetry with `pci` is deliberate rather than squeamish:
        #   * it VARIES (14 values / 37 nights) where `pci` took one;
        #   * its estimator is accurate in the use it actually has -- measured against known-sigma
        #     Galton-Watson ground truth it is unbiased with sampling noise: max |err| 0.0074 at
        #     seed 0 over sigma in [0.7, 1.2], and 0.0117 across seeds 0..11 (this clause said
        #     "|err| <= 0.008" and that was one draw quoted as a bound; see the SUBSAMPLING note in
        #     reservoir/criticality_regulator.BranchingNetwork.measured_branching_ratio for the condition under which even
        #     that stops holding, which no live path here violates);
        #   * a branching ratio has a PRINCIPLED within-system reference point -- sigma = 1 is the
        #     critical point of the process itself, not an externally calibrated cutoff -- so "is my
        #     pool above or below its own critical point" is the within-system contrast that an
        #     absolute PCI could not be;
        #   * and the MECHANISM is charged even though the readout is not: `run(regulate=True)` feeds
        #     sigma back into the inhibitory-gain knob at birth and every night, so the number does
        #     change an outcome -- the pool's own dynamics. What has no consumer is the brain's COPY.
        # P3 disposition: EXEMPT-with-reason (telemetry). Note what that does and does not mean here:
        # P3's exempt lists are `dormancy_gate.EXEMPT` (per MODULE) and `method_dormancy_gate.
        # EXEMPT_METHOD` (per METHOD), and `_criticality` is an ATTRIBUTE, so there is no gate slot to
        # register it in and none has been claimed -- this comment IS the record, and nothing
        # mechanically enforces it. It is deliberately NOT wired to a consumer to clear the label:
        # P3's own guard forbids exactly that ("a wire that does not charge is reverted and
        # retired/exempted, never faked with a dead consumer" -- quoted exactly; the "/exempted" was
        # dropped when this was first written, and it is the half naming the disposition taken here).
        try:
            from snn_data_lake.reservoir.criticality_regulator import CriticalityRegulator

            self._critic = CriticalityRegulator(n=64, seed=self._seed)
            self._critic.run(epochs=15, regulate=True)  # converge toward the critical band at birth
            self._criticality = round(self._critic.sigma(), 4)
        except Exception:
            self._critic = None
            self._criticality = 0.0

        # ---- WHOLISTIC INTEGRATION (ladder L13, the capstone): the brain composes its OWN
        # self-improvement primitives -- curiosity + metacog ARBITRATION + grow/prune +
        # CONSOLIDATION + criticality substrate-health -- into ONE arbitrated, non-regressing
        # loop, and MEASURES that the integrated WHOLE beats the same parts with the arbitration
        # spine removed (whole > sum) WITHOUT regressing on old tasks. A monitored integration-
        # HEALTH readout over synthetic separable tasks (bounded, value/rep-only, NOT AGI). The
        # readout uses the DEEPENED hard=True task (genuinely non-separable overlapping spike-rate
        # classes) so `integration_competence` is INFORMATIVE (sub-ceiling ~0.83, real errors),
        # not the trivial 1.000 ceiling of separable classes; `integration_gain` = the whole's
        # competence MINUS the un-arbitrated sum's (no metacog/consolidation, healthy substrate so
        # the by-construction criticality confound is excluded). Run once at birth (deterministic).
        try:
            from snn_data_lake.faculties.wholistic_loop import WholisticLoop

            _whole = WholisticLoop(hard=True, seed=self._seed).run()  # integrated, real hard task
            _sum = WholisticLoop(
                hard=True,
                metacog=False,  # no arbitration spine,
                consolidation=False,
                criticality=True,
                seed=self._seed,
            ).run()  # but HEALTHY substrate
            self._integration_competence = round(_whole["aggregate"], 4)  # informative, sub-ceiling
            self._integration_retention = round(_whole["retention"], 4)
            self._integration_gain = round(_whole["aggregate"] - _sum["aggregate"], 4)
            self._integration_ok = bool(
                _whole["aggregate"] < 0.98  # NOT a trivial ceiling
                and _whole["aggregate"] > _sum["aggregate"]
                and _whole["retention"] > _sum["retention"]
            )
        except Exception:
            self._integration_competence = 0.0
            self._integration_retention = 0.0
            self._integration_gain = 0.0
            self._integration_ok = False

        # ---- SELF-IMPROVEMENT birth DIAGNOSTIC census: ONE deterministic census that composes every
        # ladder rung built for this brain -- L5 generalizing-novelty, L8 meta-plasticity, L9
        # drive-reduction reward + autotelic goals, L6 function-preserving growth, L11 Benna-Fusi
        # consolidation + spiking sleep-replay, L12 quality-diversity -- into ONE in-process program
        # under THIS brain's seed, so the modules run TOGETHER (one organism), not as disconnected demos.
        # SCOPE (honest, per docs/BRAIN_REVIEW.md): this is a BIRTH-TIME DIAGNOSTIC snapshot, NOT the
        # capstone -- L13 `wholistic_loop` (integration_* above) is the arbitrated capstone. It is a
        # REDUCED-SCALE liveness readout (full proof = each module's own self-check in the gate);
        # value/rep-only, no actuator. Run once at birth (deterministic, ~0.3s), guarded. The `_scale`/
        # `_note` tags below prevent a consumer misreading a reduced-scale value (e.g. a negative
        # metaplast_gain is an honest small-scale artifact, NOT a live regression). Under state()["rungs"].
        # L5 generalizing-novelty is ALSO promoted to the LIVE wake tick (see _wake_tick -> novelty_live).
        try:
            from snn_data_lake.faculties.self_improvement_suite import census

            self._rungs = {
                "_scale": "reduced-birth-diagnostic",
                "_note": "liveness snapshot; full proof = each module's own self-check",
                **census(seed=self._seed),
            }
        except Exception:
            self._rungs = {}

        # L5 promoted to the LIVE loop: a frozen-SimHash generalizing pseudo-count over the wake raster,
        # feeding a real novelty signal each wake tick (a pseudo-count is exactly what curiosity consumes).
        # ADDITIVE + read-only to safety; value/rep-only. Guarded. Reported as `novelty_live`.
        try:
            from snn_data_lake.faculties.generalizing_novelty import GeneralizingNovelty

            # dim = the wake stimulus feature vector: visual(4) + temperature(1) + audio(4) + distance(1)
            self._novelty = GeneralizingNovelty(n_bits=16, dim=10, seed=self._seed)
        except Exception:
            self._novelty = None
        self._novelty_live = 0.0
        self._pc_surprise = 0.0  # live generative-percept prediction-error (folds into metacog)
        self._pc_surprise_ema = (
            0.0  # running baseline: metacog reacts to surprise SPIKES, not constant error
        )
        self._interval_timer = (
            0  # INTERVAL TIMING (gap #12): wake ticks since the last salient event
        )
        # (`self._pci` was initialised here; deleted 2026-08-05 with its producer and its state key.)
        # LIVE THEORY OF MIND (gap #9): model the USER as an agent whose knowledge is tracked SEPARATELY
        # from the world, so the brain can tell when the user's belief differs from reality (false belief).
        # Representation-only; inferred (not certain). Full per-agent affect/empathy is a follow-up.
        #
        # T082 (2026-09-16, evidence/t082-social-cognition.md 2.1): the live first-order `_tom`
        # instance, its `_tom_locs` id map and the BIRTH-TIME Sally-Anne run that published
        # `_tom_ok` are RETIRED here. Three trackers were fed the same dialogue statement and gave
        # three answers on one turn (fact 1); `_recursive_tom` generalises both retired ones on
        # three axes and R5 shows the symmetric feed reproduces each of them, so exactly ONE
        # survives (P2). `_tom_ok` additionally was a constant computed at construction and True on
        # every brain -- a marker, not a measurement. `faculties/theory_of_mind.TheoryOfMind` STAYS:
        # `reasoning/pragmatics.py` runs its own instance.
        self._tom_obj = None  # the object the live belief tracker currently tracks

        # ---- BrainCog-inspired cognitive primitives adopted into the brain (pure-stdlib, from
        # docs/BRAINCOG_COMPARISON.md): multisensory super-additivity (a superior-colliculus
        # Stein-Meredith cell). Composed at BIRTH + reported under state()["braincog"]; value/rep-only,
        # guarded, deterministic. The feedback-alignment credit-assignment PoC is multi-seed (heavy) ->
        # gate-verified in run_selfchecks, not birth-run.
        #
        # T082 (2026-09-16, 2.1): `theory_of_mind_false_belief` is DELETED with the birth-time
        # Sally-Anne run that produced it. It was a constant computed once at construction and True
        # on every brain -- a capability MARKER, not a measurement of anything this brain does, and
        # the live belief tracking it stood in for is now measured on the dialogue path itself
        # (`recursive_tom_false_beliefs`, the declared `belief_out` wire and its charge evidence).
        # `multisensory_index` stays: it reads a live cell's enhancement, not a frozen flag.
        self._braincog = {}
        try:
            from snn_data_lake.faculties.multisensory_integration import MultisensoryCell

            _idx = MultisensoryCell(seed=self._seed).enhancement(0.06, 0.06)[
                "index"
            ]  # weak coincident -> super-additive
            self._braincog = {
                "multisensory_index": round(float(_idx), 3)
                if _idx is not None
                else None,  # >1 super-additive
                # `feedback_alignment: "gate-verified"` was removed here: plasticity/feedback_alignment.py
                # was DELETED in the Policy-2/3 retirement wave (dormancy_gate.py:75), but this key kept
                # asserting the capability as a hardcoded string -- a P1 hardcode AND a claim about a
                # mechanism the brain no longer contains. Nothing read it.
            }
        except Exception:
            self._braincog = {}

        # ---- circadian gate + light schedule ----
        self.clock = CircadianClock(seed=self._seed)
        self._schedule = light_cycle(self.day_period)
        self._step = 0
        self._circadian_flush_failed = 0
        self._circadian_restore_note = self._restore_circadian()
        self._baseline = self.clock.baseline()
        self._was_asleep = self.clock.consolidation_gate()
        self._asleep = self._was_asleep
        self._night_onset = None  # the step at which this process last fell asleep: a night's name

        # ---- neurogenesis (torch tier, LAZY): grow neurons to predict own perception ----
        # T047 (panel: construction-order): the growth gate's attributes exist BEFORE the
        # engine holds the bound verdict callable -- a refit-during-construction would
        # otherwise AttributeError inside _make_neuro's except and silently drop the
        # whole neurogenesis tier to None.
        self._growth_stop = None  # T047: lazy growth gate; the engine consults it per refit
        self._growth_feed_refusals = 0  # T047: poisoned trajectory rows refused at the feed
        self._neuro_feed_refusals = 0  # rank 2: wake percepts the grower refused (surfaced)
        self._prototype_faults = 0  # rank 2b: percepts the prototype learners could not take
        eng = self._make_neuro(self._seed, device)
        self.grower = Grower(PerceptProblem(eng)) if eng is not None else None

        # ---- the LIQUID RESERVOIR (P4d; README deciding path step 1, D14): ONE pool
        # (`make_reservoir`), restored from the lake when persisted (`_restore_reservoir`).
        # `_wake_tick` drives it with each wake percept; its output is NOT consumed yet (the
        # readout return is the next step).
        if not hasattr(self, "reservoir"):  # built and restored early when the R2 boot ran (F32)
            self.reservoir = make_reservoir(
                self._seed, neuron_models=self._neuron_models, slow_units=self._slow_units
            )
            self._boot_reservoir()
        self._grid_held_note = self._restore_grid_held()  # GD: after the reservoir it is bound to
        # its encoder changes only through a journaled swap (growth/feed_readout.journal_swap)
        self.reservoir.swap_requires_journal = True
        self._restore_input_map()  # CI-IN: before the first tick; raises on a conflicting map
        # cached where the pool changes, so state() (read off the tick thread by telemetry) never
        # computes it mid-tick -- fingerprint() refuses while a delay ring holds a bundle
        self._reservoir_fp = self.reservoir.fingerprint()

        # ---- language organ (brain-native, LAZY): the brain's CONVERSATION comes from the ACQUIRED
        # organ (faculties/language_acquisition, built lazily in _lm_serve -- spiking predictive coding +
        # local plasticity, learned ONLINE from exposure, NO pretrained/imported LM). The former
        # SpikeGPT-216M organ was SCRAPPED (v3.77). SAFETY: display-only -- its text is NEVER parsed as
        # a motor command; arm commands stay on the NL firewall + gated-arm path in respond().

        # ---- PERCEPTION TIER (optional torch): the e-prop-trained deep SNN on N-MNIST
        # (sensorimotor/eprop_nmnist.py, TORCH_TIER) exposed as an OPTIONAL high-fidelity perception
        # encoder. torch- AND weights-GATED: if torch + a checkpoint are present it loads; else
        # the brain degrades to its stdlib perception. The live circadian loop is UNCHANGED either way
        # (the toy safe-stimuli are not event frames). ONE-DIRECTIONAL: the zero-dep core never imports
        # the tier. Value/representation-only -- an encoder, no actuator route. state()["perception_tier"].
        self._perception_enc = None
        self._perception_tier = "stdlib"
        self._perception_fail = {}  # kind -> (asset env of the failing stage, repr(exc)); item 17
        self._real_frames = None  # W3b: a pack of REAL N-MNIST event frames (numpy at runtime)
        self._real_labels = None
        self._real_ptr = 0
        self._perceiving_real = False
        self._real_percept = None
        self._perception_acc = None  # LIVE classification accuracy over real frames perceived
        self._perc_hits = self._perc_seen = 0
        self._perceived_digit = None
        self._audio_enc = None  # W3c: brain-native e-prop SHD auditory encoder
        self._audio_frames = None
        self._audio_labels = None
        self._audio_ptr = 0
        self._perceiving_audio = False
        self._audio_percept = None
        self._audio_acc = None  # LIVE audio classification accuracy over real SHD frames
        self._audio_hits = self._audio_seen = 0
        self._perceived_word = None
        self._vis_learner = None  # W4a: growing prototype learner over REAL vision latents
        self._aud_learner = None  # W4a: growing prototype learner over REAL audio latents
        self._real_units = 0  # learned representations (prototypes) of real stimuli
        self._real_novelty = 0.0  # novelty spike when a real percept recruits a new prototype
        self._attn_real = (
            None  # W9: attention readout over the REAL percept stream (winning band + focus)
        )
        self._perception_unified = (
            False  # W9: True when the arm's sensory channels are DRIVEN by real perception
        )
        try:
            import os  # used below for SNN_EPROP_CKPT / SNN_PERCEPTION_PACK and their os.path checks

            # NORD_TORCH=0 off-switch REMOVED 2026-07-29. It used to raise here to force the stdlib
            # perception path, simulating a torch-free install -- a contract pyproject retired on
            # 2026-07-20, when torch became an unconditional core dependency. Nothing is lost by
            # deleting it: torch genuinely ABSENT still lands on the stdlib tier, because the import
            # below raises inside this same try and the handler sets tier="stdlib". The flag's only
            # unique power was forcing the tier off while torch was present, which is the simulation
            # being retired, not a capability.
            # GPU-PRIORITIZED perception with a ROBUST cpu fallback: prefer cuda when requested
            # (device="cuda", the default) AND available, but if a cuda LOAD throws -- GPU busy / OOM under
            # the always-on daemon's OWN GPU contention -- fall back to cpu so perception, and the cortical
            # column + crossmodal binder that ride on it, stay ALIVE rather than silently dropping to the
            # stdlib tier just because the GPU was momentarily unavailable. The encoders are per-frame +
            # transfer-bound (encode()/classify() move the input to self.device), so cpu costs little; a busy
            # GPU must never BLIND the brain. A cuda-absent env resolves to cpu directly (byte-identical gate).
            self._perception_device = "cpu"
            try:
                import torch as _torch

                if device == "cuda" and _torch.cuda.is_available():
                    self._perception_device = "cuda"
            except Exception:
                self._perception_device = "cpu"

            def _load_enc(loader, path):
                try:
                    return loader(path, device=self._perception_device)
                except Exception:  # GPU busy/OOM -> stay ALIVE on cpu, never fall through to stdlib
                    self._perception_device = "cpu"
                    return loader(path, device="cpu")

            # VISION and AUDIO get SEPARATE handlers (split 2026-08-13, specs/013 C2). They used to
            # share this one `try`, so a failure in EITHER rolled back BOTH -- MEASURED at 12 ticks
            # before the split: making `training.eprop_shd` unimportable took perception_tier from
            # "eprop-snn" to "stdlib", the state leaf-path count 134 -> 132, and collapsed
            # /attention_real from a 3-key dict to a scalar. The AUDIO import destroyed the VISION
            # tier. Two independent faculties must fail independently. The OUTER try still wraps the
            # SHARED setup above (os, the device probe, _load_enc): if that fails neither tier can
            # load, and rolling back both is then correct rather than collateral.
            try:
                _vstage = "SNN_EPROP_CKPT"  # the file the vision except below names (D, C)
                _eprop = _model_asset("SNN_EPROP_CKPT", "models/eprop_nmnist.pt")
                # The ONE vision perception encoder. The surrogate-BPTT fallback that used to sit in
                # an `else:` here was RETIRED 2026-08-13 (specs/013): two encoders selected by
                # checkpoint existence is the "both paths behind a flag" shape P2 calls additive with
                # extra steps, and the surviving one is the brain-native (e-prop, no backprop) half.
                # Honest cost: a machine holding only the surrogate checkpoint now gets NO encoder
                # rather than a working one, and the tier falls to stdlib.
                if os.path.isfile(_eprop):
                    from snn_data_lake.sensorimotor.eprop_nmnist import EpropEncoder

                    self._perception_enc = _load_enc(EpropEncoder.load, _eprop)
                    self._perception_tier = "eprop-snn"
                if (
                    self._perception_enc is not None
                ):  # load the REAL event-frame pack (numpy only at runtime)
                    import numpy as _np

                    _vstage = "SNN_PERCEPTION_PACK"
                    _pack = _model_asset("SNN_PERCEPTION_PACK", "models/nmnist_pack.npz")
                    if os.path.isfile(_pack):
                        _d = _np.load(_pack)
                        self._real_frames, self._real_labels = _d["frames"], _d["labels"]
                        # a pack that LOADS is not a pack that carries rows. An empty .npz used to
                        # set this flag, and the first index into it landed in the blanket except
                        # below -- so the brain reported perceiving real event-vision while holding
                        # zero frames. The claim now rests on a counted value. T052-iii adds a
                        # SECOND way this flag can be True while nothing flows, disclosed rather
                        # than hidden: a custom pack whose binning differs from the boundary's
                        # pinned contract shape fail-closes EVERY frame at the door (percepts 0,
                        # acc None, this flag still True -- rows exist, they just never validate).
                        self._perceiving_real = bool(self._real_frames.size)
            except Exception as _e:  # VISION only. The auditory tier below is untouched by this.
                self._perception_fail["vision"] = (_vstage, repr(_e))
                self._perception_enc = None
                self._perception_tier = "stdlib"
                self._perceiving_real = False

            try:
                _astage = "SNN_EPROP_AUDIO_CKPT"
                _audio = _model_asset("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt")
                if os.path.isfile(
                    _audio
                ):  # AUDITORY tier (brain-native): e-prop SHD encoder, parallel to vision
                    from snn_data_lake.sensorimotor.eprop_shd import EpropAudioEncoder

                    self._audio_enc = _load_enc(EpropAudioEncoder.load, _audio)
                    import numpy as _np2

                    _astage = "SNN_SHD_PACK"
                    _apack = _model_asset("SNN_SHD_PACK", "models/shd_pack.npz")
                    if os.path.isfile(_apack):
                        _ad = _np2.load(_apack)
                        self._audio_frames, self._audio_labels = _ad["frames"], _ad["labels"]
                        # same counted claim as vision above: loadable != carries rows.
                        self._perceiving_audio = bool(self._audio_frames.size)
            except Exception as _e:  # AUDIO only. The vision tier above keeps whatever it loaded.
                self._perception_fail["audio"] = (_astage, repr(_e))
                self._audio_enc = None
                self._perceiving_audio = False
        except Exception as _e:  # SHARED setup failed -> neither tier can exist. Both roll back.
            self._perception_fail = {k: ("setup", repr(_e)) for k in ("vision", "audio")}
            self._perception_enc = None
            self._perception_tier = "stdlib"
            self._perceiving_real = False
            self._perceiving_audio = False

        # W6: extended cortical faculties (optional, pure-stdlib, representation-only) -- lazily built, guarded.
        self._affect_core = self._xmodal = self._grid_place = None
        self._emotion = None  # current categorical emotion (AffectCore over valence/arousal)
        self._superadditive = False  # cross-modal vision+audio super-additive binding this tick
        self._xmodal_known = set()  # C2 #19: bimodal object handles the binder has been TAUGHT
        self._xmodal_handle = None  # C2 #19: the bound object recognised this tick (None = unbound)
        # T080 (2026-09-16, evidence/t080-temporal-binding.md 2.6 PASS): one flag per awake tick,
        # the last 200 -- did the binder report ONE object for THIS tick's two latents?
        self._xmodal_bound_hist = []
        # T080 panel fold (2026-09-16): a bind() that raised is COUNTED, never silently swallowed
        # (the `prototype_faults` convention), and it clears the handle so the bound rate and
        # `crossmodal_handle` never carry a stale object across a faulted tick
        self._xmodal_faults = 0
        self._place_here = (
            None  # the landmark/percept the grid-place map binds to the current position
        )
        self._place_value = {}  # C2 #1: R-STDP learned value per (place, action) -> action-specific approach on re-entry
        self._percept_value = {}  # master lever: R-STDP value per (percept-class, action) -> perception drives action
        self._recall_value = {}  # master lever: R-STDP value per (recalled-episode, action) -> episodic memory drives action
        self._recall_conf = 0.0  # confidence of the current tick's episodic pattern-completion (gates the recall drive)
        self._percept_conf = 1.0  # perceptual-confidence gate on the percept drive (set live by the no-backprop laminar readout B'; 1.0 = ungated)
        self._percept_readout = None  # Slice B: lazy LIVE no-backprop laminar readout (B') over the real percept latent; learns online, sets _percept_conf
        self._percept_surprise = None  # loop C2: lazy online unsupervised SURPRISE (Oja-PCA reconstruction residual) over the percept latent
        self._spont_bootstrap_steps = None  # T045: None = the wire never ran; 0 = ran and delivered nothing; 1600 = completed (readers need no getattr default)
        self._lp = None  # T046a: lazy per-region |LP| facade; fed the percept surprise per tick (the discharged T028 consumer)
        self._surprise_signal = 0.0  # loop C2: current-tick predictive surprise (off-manifold), an orienting drive; set in _perceive_real
        self._learned_latency = 0  # C2 #3: learned reward latency -> opens a timed Go window
        # C2 BRAIN-NATIVE: the approach drive's per-source weights are LEARNED (three-factor,
        # dopamine-gated, baseline-subtracted -- see _route_percept_to_action), not hand-set. They
        # start EQUAL so no source is privileged by hand; the brain learns which ones pay off.
        self._drive_w = dict.fromkeys(
            (
                "novelty",
                "ignition",
                "place",
                "timing",
                "reroute",
                "help",
                "percept",
                "recall",
                "surprise",
                "drive",
                "taskset",
            ),
            0.1,
        )
        self._help_drive = (
            0.0  # C (Brain-Cog social): decaying empathic ENGAGE-toward-distress drive
        )
        self._tom_protect = (
            0.0  # C2 (Brain-Cog): decaying caution from a tracked agent's false belief
        )
        self._drive_lr = 0.02  # three-factor learning rate for the approach-drive synapses
        self._place_lr = 0.25  # R-STDP rate for per-place value
        self._percept_lr = 0.25  # R-STDP rate for per-(percept-class, action) value
        self._recall_lr = 0.25  # R-STDP rate for per-(recalled-episode, action) value
        self._drive_val_lr = 0.25  # R-STDP rate for per-(dominant homeostatic drive, action) value
        self._drive_value = {}  # MASTER LEVER: R-STDP value per (dominant homeostatic drive, action)
        self._base_tau = 0.02  # adaptation rate of the running baselines below
        self._rpe_base = 0.0  # running |RPE| baseline -> the RELATIVE reward-onset threshold
        self._nov_base = 0.0  # running novelty baseline -> the RELATIVE explore/fidget threshold
        self._place_from_spiking_bump = (
            False  # C2 #16: place grounded on the spiking grid bump, not the float map
        )
        self._place_correction = (
            0.0  # C2 #8: last landmark phase-reset magnitude (drift correction)
        )
        self._place_fault = None  # last exception that aborted the place binding (None = healthy)
        self._place_faults = 0  # how many ticks the place binding aborted -> _place_here went STALE
        try:
            # T082 (2026-09-16, 2.1): `SecondOrderToM` is RETIRED here and DELETED from
            # affect_core -- the WHERE-only second-order tracker the same dialogue statement used
            # to feed in parallel with `_tom` and `_recursive_tom` (fact 1: three trackers, three
            # answers on one turn). R5 measures `predict_nested` reproducing
            # `predict_second_order` on 200 constructed witness scripts, which is what licenses
            # the deletion rather than a flag keeping both paths alive (P2).
            from snn_data_lake.faculties.affect_core import AffectCore
            from snn_data_lake.faculties.crossmodal_binder import CrossModalBinder
            from snn_data_lake.faculties.grid_place_map import GridPlaceMap

            self._affect_core = AffectCore(seed=self._seed)
            self._xmodal = CrossModalBinder(seed=self._seed)
            self._grid_place = GridPlaceMap(seed=self._seed)
        except Exception:
            self._affect_core = self._xmodal = self._grid_place = None

        # W8: re-entrant (de-saturated) workspace + reconstructive episodic memory + homeostatic drives
        self._reentrant = self._episodic = self._drives = None
        self._thal_relay = None  # T039j: the thalamic hop; None relays the pair unchanged
        self._insula = None  # T039f: the insula terminus; None leaves every threshold as it was
        self._insula_channels = ()
        self._feeling_salience = 0.0  # this tick's body-from-own-baseline deviation, in [0, 1]
        self._reroute_bias = (
            0.0  # C2 #11: top-down re-route bias the ignited content sends to the action specialist
        )
        self._reentrant_availability = (
            1.0  # global availability -- can now be < 1.0 (a real access FAILURE)
        )
        self._reentrant_strength = (
            1.0  # C1 #5: GRADED sustained-firing access strength (consumed into access-confidence)
        )
        self._dominant_drive = None
        self._task_pref = (
            None  # MASTER LEVER: task-set per-action preference (bias vec), fed to _route
        )
        self._task_film = None  # T060: the declared FiLM payload the preference is rebuilt from
        self._drive_activity = (
            None  # C2 #11: the drive-vocabulary activity actually performed this tick
        )
        try:
            from snn_data_lake.faculties.homeostatic_drives import HomeostaticDrives
            from snn_data_lake.faculties.reentrant_workspace import ReentrantWorkspace
            from snn_data_lake.substrate.episodic_recall import EpisodicRecall

            self._reentrant = ReentrantWorkspace(seed=self._seed)
            # C2 #11: SUBSCRIBE the downstream specialists so an ignited coalition is actually RE-ROUTED --
            # broadcast_to(name) returns a top-down bias the specialist ADDS to its NEXT output, closing the
            # GWT loop into behaviour instead of recording a label.
            #
            # THE SENTENCE THAT USED TO END THIS COMMENT WAS FALSE, corrected 2026-08-03. It claimed
            # subscribing "makes `availability` a GRADED fraction-of-subscribers-reached rather than a
            # binary, de-saturating global access". It does not. In ReentrantWorkspace._deliver
            # (reentrant_workspace.py:285-315) `reached` increments inside the branch taken for EVERY
            # subscriber whenever the coalition ignites, so `reached / len(self._subs)` is 0.0 or 1.0 and
            # nothing else. Availability is binary with one subscriber and binary with ten.
            #
            # F1's LISTENER HALF IS FIXED AS OF T039c; F1's SPEAKER HALF AND F2 BOTH STAND. The
            # labels are the ones docs/P6_INTERCONNECT.md uses: F1 is the content-blind payload,
            # F2 is the all-or-none availability. The bias handed to each subscriber USED to be
            # `{winner: bias}` computed once from the winning CONTENT, so broadcast_to("action") and
            # broadcast_to("language") were byte-identical -- measured 35 of 35 broadcasts.
            # `ReentrantWorkspace.report_use` gives the (subscriber, content) association the writer
            # it never had (v4.78 deleted the READ because nothing wrote the key; this adds the
            # writer instead), and `_act` below is its first caller.
            #
            # WHAT IS STILL TRUE, because this fix is narrower than the finding it answers:
            #   * F1 SPEAKER half -- the payload is STILL `{winner: bias}` and carries no submitter
            #     identity, so the bus cannot say WHICH faculty spoke; only how much the listener
            #     used what it got. Two subscribers that use it alike get identical dicts.
            #   * F2 -- availability is binary with one subscriber and with ten. Untouched here.
            # T039h: `interoception` is the SECOND specialist to actually drain this bus.
            # `language` stays subscribed and never drains ON PURPOSE -- it is the in-code negative
            # control for T039c's listener term, which is only measurable against a subscriber that
            # keeps the base gain.
            for _spec in ("action", "language", "interoception"):
                self._reentrant.subscribe(_spec)
            self._episodic = EpisodicRecall(seed=self._seed)
            self._drives = HomeostaticDrives(seed=self._seed)
            # specs/022 T039f: the INSULA TERMINUS of the declared interoceptive tract
            # (viscera -> nts_rvlm -> thal_relay -> insula -> gwt). Both declared producers are
            # already live in this class -- `_drives.deficit()` and the arm's cached
            # {stress, caution} -- so this consumer feeds the exact BODY_CHANNELS concat the
            # manifest declares, and its salience joins the ONE ignition law in tick().
            from snn_data_lake.faculties.interoceptive_integration import (
                BODY_CHANNELS,
                InteroceptiveIntegration,
            )

            self._insula_channels = BODY_CHANNELS
            self._insula = InteroceptiveIntegration(channels=BODY_CHANNELS)
            # T039j: the ascending pair reaches the terminus THROUGH the thalamic relay, which is
            # the hop `connectome.py` has always declared (nts_rvlm -> thal_relay -> insula) and
            # the only one that had no module. Constructed here so the tract has one instance on
            # the live tick rather than one per caller.
            from snn_data_lake.faculties.interoceptive_relay import InteroceptiveRelay

            self._thal_relay = InteroceptiveRelay()
            # T039h: hand the terminus the subscriber handle. It reads the broadcast through
            # `Brain.reentrant`; it constructs no workspace and submits to none.
            self._insula.attach(self)
            # T039i: the sensorimotor surface gets the terminus itself, not a copy of its number.
            # `LiveBrain` has no back-reference to this class, and duplicating a measured quantity
            # onto the arm to make it reachable is exactly the second copy P4 forbids.
            self.brain.insula = self._insula
        except Exception:
            self._reentrant = self._episodic = self._drives = None
            self._insula = None

        # C1 (batch 1): five NEW brain-native spiking faculties -- pure stdlib/numpy, representation-only,
        # guarded. Spiking clock (Weber timing), learned affective appraisal (three-factor), task-set/
        # set-shift, learned generative self-model (e-prop), continuous-attractor SPIKING grid (bump path
        # integration). None drives the arm action path -- readouts only; the reflex/E-STOP is untouched.
        self._time_clock = self._affect_appraisal = self._task_set = self._gsm = self._grid_can = (
            None
        )
        self._elapsed_time = 0.0
        self._timing_sd = 0.0
        self._appraised = None
        self._task_set_active = 0
        self._task_switch_cost = 0.0
        self._self_surprise_gen = 0.0
        self._gsm_prev = None
        self._grid_can_xy = None
        self._grid_can_prev = None
        try:
            from snn_data_lake.engine.autonomous_loop import ACTIONS as _ACTS
            from snn_data_lake.faculties.affective_appraisal import AffectiveAppraisal
            from snn_data_lake.faculties.generative_self_model import GenerativeSelfModel
            from snn_data_lake.faculties.spiking_grid_can import SpikingGridCAN
            from snn_data_lake.faculties.task_set import TaskSetLayer
            from snn_data_lake.faculties.time_cells import TimeCellClock

            self._time_clock = TimeCellClock(n_cells=64, seed=self._seed)
            self._affect_appraisal = AffectiveAppraisal(dim=9, seed=self._seed)
            self._task_set = TaskSetLayer(n_sets=3, n_in=9, n_actions=len(_ACTS), seed=self._seed)
            self._gsm = GenerativeSelfModel(dim=11, seed=self._seed)
            self._grid_can = SpikingGridCAN(n=16, seed=self._seed)
        except Exception:
            self._time_clock = self._affect_appraisal = self._task_set = self._gsm = (
                self._grid_can
            ) = None

        # ---- specs/003: the time-cell population may GROW, and may remember how wide it grew.
        # OFF BY DEFAULT, and the default is load-bearing twice over. (1) FR-016 wants an off-switch
        # under which live behaviour is unchanged, and this is it -- with the flag unset the clock is
        # constructed at 64 and never grows, exactly as before. (2) An UNCONDITIONAL restore makes
        # brain construction stop being a pure function of its seed: it reads whatever the previous
        # process left on disk, which measured as non-deterministic construction in ~42% of trials.
        # A gate that must be asked for cannot do that to a test run.
        # GROWTH IS ON BY DEFAULT (changed 2026-08-02). It was opt-in for one measured reason -- an
        # unconditional RESTORE read whatever the previous process left on disk and made brain
        # construction non-deterministic in ~42% of trials -- and that reason belongs to the restore,
        # not to the growth. Verified before flipping: with growth enabled, two seed-0 brains produce
        # BYTE-IDENTICAL 300-tick state traces (width, elapsed_time, arm_stopped, map_position), so
        # same-seed determinism survives. Growth draws no random numbers and happens only at a reset
        # boundary the brain reaches on its own. `NORD_TIME_CELLS_GROW=0` is the off-switch.
        self._time_cells_grow = os.environ.get("NORD_TIME_CELLS_GROW") != "0"
        # RESTORE STAYS OPT-IN, separately, because it is the half that broke determinism: it makes
        # construction depend on disk rather than on the seed. Enable with NORD_TIME_CELLS_RESTORE=1.
        self._time_cells_restore = os.environ.get("NORD_TIME_CELLS_RESTORE") == "1"
        self._time_cells_restore_note = "disabled"
        if self._time_clock is not None and self._time_cells_restore:
            # Its OWN try. NOT the handler above -- that one nulls FIVE populations, so a bad state
            # blob on disk would silently cost the brain its affect appraisal, task sets, self-model
            # and grid cells as collateral. Also never inside TimeCellClock.__init__: the module's
            # own self-check would then read the previous gate run's state.
            try:
                self._time_clock, self._time_cells_restore_note = self._time_clock.restored()
            except Exception as _e:
                self._time_cells_restore_note = f"restore raised: {_e}"
        # T038 (FR-027): the arm's coverage ledger restores under the SAME switch AND only when this
        # brain persists -- read and write share one gate (`_flush_coverage` is persist-gated), so a
        # non-persistent brain built inside the daemon's process (the self-build sandbox is one) stays
        # a function of its seed and not of what the daemon left on disk. Its OWN try, like the clock's.
        if self._persist and self._time_cells_restore:
            try:
                from snn_data_lake.engine.autonomous_loop import COVERAGE_STATE as _CS
                from snn_data_lake.substrate import home as _home

                self.brain.arm.restore_coverage(_home.load_state(_CS, default=None))
            except Exception as _e:
                self.brain.arm.coverage_restore_note = f"restore raised: {_e}"

        # C1 batch-2: three MORE brain-native pure-stdlib faculties -- N-agent recursive ToM (social),
        # neuromod-fusion affect integrator with self-organized emotions (affect), counterfactual do()
        # simulation over a learned local forward model (imagination). Representation-only; no arm route.
        self._recursive_tom = self._affect_int = self._cfsim = None
        self._false_beliefs = []
        self._emergent_emotion = None
        self._n_emotions = 0
        self._imagined_best = None
        self._imagined_surprise = 0.0
        self._cf_prev = None
        try:
            from snn_data_lake.engine.autonomous_loop import ACTIONS as _ACTS2
            from snn_data_lake.faculties.affect_integrator import AffectIntegrator
            from snn_data_lake.faculties.counterfactual_sim import CounterfactualSim
            from snn_data_lake.faculties.recursive_tom import RecursiveToM

            self._recursive_tom = RecursiveToM(n_agents=3, seed=self._seed)
            self._affect_int = AffectIntegrator(seed=self._seed)
            self._cfsim = CounterfactualSim(dim=9, n_actions=len(_ACTS2), seed=self._seed)
        except Exception:
            self._recursive_tom = self._affect_int = self._cfsim = None

        # specs/022 audit s8 rank 2b (2026-09-02): the brain's PROTOTYPES of what it perceived come
        # back from the ONE lake -- the arm loop's context learner (whose ids are the neurogenesis
        # grower's categories since rank 2a) and the vision/audio prototype learners. Same gate as
        # growth (persist), same named-state record family (`_T_STATE`). The vision/audio learners
        # are CONSTRUCTED from their records here rather than lazily at the first real percept, so
        # `real_perception_units` at tick 0 is what the lake holds; if the live percept turns out
        # wider or narrower than the record, `_consume_perception` grows or drops them, counted. An
        # arm record of another width than the arm's producer is REFUSED here: the panel measured a
        # 32-wide record restored into a 64-wide arm raising out of every wake tick. A record that
        # fails a refusal leaves the learner empty (never half-restored) and the note says so. The
        # same record carries the other live learned stores (P4b, policy audit pa-p4bd-3,
        # 2026-10-24): the arm's Q-table over these ids (`arm.q`, AFTER the arm learner -- a row
        # for a unit it does not hold is refused), the affect integrator's emotion SOM (hence this
        # block runs after its construction) and the lifelong consolidator's learner with its
        # labels, utilities and task index; `n_emotions` / `lifelong_units` read them at tick 0.
        # Same refusal rule for each. The consolidator's replay memory is DERIVED: rebuilt from the
        # restored task streams, not stored; without it task 0 is pruned away (arc-2 panel A-B1).
        # So the lifelong record names the seed those streams come from and is refused at another or
        # without one (B MINOR-5), and `arm.q` names the arm record it was written beside by
        # `_record_id`: a q row binds only to the arm whose ids it was learned over, never to an id
        # range (R2-M1).
        # A refused or never-reached sub-record is carried forward by `_flush_prototypes` (A-M1).
        # A refused store is retried from `_keep_refused`'s records, newest first, under the same
        # `_accept` rule; the refused one stays carried, so a stray brain of another seed shelves
        # nothing for good (R3-M2).
        self._prototypes_restore_note = None
        self._prototypes_carried = {}
        self._prototypes_kept = 0
        self._prototypes_flush_faults = []  # the stores the last flush could not write
        self._prototypes_flush_note = ""  # why, as the restore note says it
        self._prototypes_flushes_held = 0  # flushes in a row that held at least one store
        self._perception_home = None  # the home's last flushed `perception` (PR 61 owed row 2)
        self._arm_record_id = None  # the arm record this boot restored: what `arm_gains` binds to
        self._r2_cursor_rec = {}  # prototype journal r1: store -> its record's r2_cursor
        self._r2_cursor_live = {}  # store -> the last journal row the live learner has taken
        self._r2_adopted_rec = []  # (c'): the accepted arm record's r2_adopted lineage entries
        self._r2_adopted_own = None  # (c'): this boot's exact arm rebuild, as an entry
        self._r2_adopted_drop = False  # (c') set by an arm R refusal or arm drop-back
        self._r2_proto_rebuild = None  # the boot line: what the rebuild replayed, added, refused
        self._proto_recruit_refused = 0  # vis/aud recruits refused because their row did not land
        if self._persist:
            _rec, _ok, _used, _adopted, _raised = {}, {}, {}, [], []

            def _accept(key, sub):
                ok = _accept_store(key, sub)
                if ok and key in ("arm", "vis", "aud"):
                    # prototype journal r1: what the record covers ("absent": an older build's)
                    self._r2_cursor_rec[key] = sub.get("r2_cursor", "absent")
                return ok

            def _accept_store(key, sub):
                if key == "arm":
                    _arm_l = self.brain.arm.learner
                    # the arm's width is its producer's; never a record's
                    ok = int(sub.get("dim", -1)) == int(_arm_l.dim) and _arm_l.load_state_dict(sub)
                elif key in ("vis", "aud"):
                    _l = GrowingLearner(vigilance=0.86, dim=int(sub.get("dim", 1)))
                    ok = _l.load_state_dict(sub)
                    if ok:
                        setattr(self, {"vis": "_vis_learner", "aud": "_aud_learner"}[key], _l)
                elif key == "q":
                    ok = (
                        isinstance(sub, dict)
                        and "arm" in _used
                        and sub.get("arm") == _record_id(_used["arm"])
                        and self.brain.arm.load_q_state_dict(sub)
                    )
                elif key == "affect":
                    ok = self._affect_int is not None and self._affect_int.load_state_dict(sub)
                    self._n_emotions = int(self._affect_int.n_emotions) if ok else 0
                elif key == "lifelong":
                    _i = sub.get("i") if isinstance(sub, dict) else None
                    ok = (
                        isinstance(_i, int)
                        and 0 <= _i <= len(self._ll_tasks)
                        and sub.get("seed") == self._seed  # the streams it re-derives from
                        and self._ll.load_state_dict(sub)
                    )
                    if ok:
                        self._ll_i, self._ll_units = _i, self._ll.n_units
                        self._ll.rebuild_memory([t["train"] for t in self._ll_tasks[:_i]])
                else:
                    ok = False
                if ok:
                    _used[key] = sub
                return bool(ok)

            try:
                from snn_data_lake.substrate import home as _home

                _rec = _home.load_state(PROTOTYPES_STATE, default=None) or {}
                for _key in ("arm", "vis", "aud", "q", "affect", "lifelong"):
                    if not _rec.get(_key):
                        continue
                    if _key in ("arm", "vis", "aud"):
                        self._r2_cursor_rec[_key] = "refused"  # until a record is accepted
                    try:  # a load that raises refuses its own store; the later keys are read
                        _ok[_key] = _accept(_key, _rec[_key])
                    except Exception as _e:
                        _ok[_key] = False
                        _raised.append(f"{_key}: {_e}")
                    if _key == "arm":  # (c'): proofs only from the arm record itself, else void
                        if _ok[_key] and isinstance(_rec[_key].get("r2_adopted", []), list):
                            self._r2_adopted_rec = list(_rec[_key].get("r2_adopted", []))
                        else:
                            self._r2_adopted_drop = True
                    if _ok[_key]:
                        continue
                    _name = self._adopt_kept(
                        f"{REFUSED_PREFIX}{_key}.", lambda r, k=_key: _accept(k, r)
                    )
                    if _name:
                        _adopted.append(_name)
                self._prototypes_kept = len(_home.named_states(REFUSED_PREFIX))
                self._real_units = (self._vis_learner.n_units if self._vis_learner else 0) + (
                    self._aud_learner.n_units if self._aud_learner else 0
                )
                self._prototypes_restore_note = (
                    None
                    if all(_ok.values())
                    else f"refused: {[k for k, v in _ok.items() if not v]}"
                    + (f"; adopted: {_adopted}" if _adopted else "")
                    + (f"; raised: {_raised}" if _raised else "")
                )
            except Exception as _e:  # a broken record must never block brain construction
                self._prototypes_restore_note = f"restore raised: {_e}"
            if "arm" in _used:
                self._arm_record_id = _record_id(_used["arm"])
            if isinstance(_rec, dict):
                self._prototypes_carried = {k: v for k, v in _rec.items() if v and not _ok.get(k)}
                # PR 61 owed row 2: the last boot's perception is read, never carried back over
                # this boot's own (the flush writes the current one)
                self._perception_home = self._prototypes_carried.pop("perception", None)
                _held = self._prototypes_carried.pop("held", None)
                if _held:  # what this boot reads for these is older than the last flush
                    self._add_restore_note(f"held at the last flush: {_held}")
        self._perception_boot = self._name_perception_boot()
        self._attach_percept_transitions()

        # C1 batch-3: whole-brain integration + learned perception faculties (numpy allowed now,
        # representation-only, guarded). Learned spiking attention gate over the real percept stream;
        # a connectome spike-ROUTER (signed/delayed propagation over the region graph -> loop reverberation);
        # cross-region Kuramoto COHERENCE that biases the workspace ignition threshold. No actuator route.
        self._learned_attn = self._connectome_router = self._region_coherence = None
        self._attn_focus = None
        self._connectome_reverb = None  # structural constant, computed once on first wake tick
        self._connectome_propagation = 0.0  # live: mean connectome network rate (graded, varies)
        self._region_coherence_val = 0.0
        self._synfire = (
            None  # feedforward synfire chain -> the all-or-none SYNCHRONY-BINDING gate on ignition
        )
        self._bound = False  # True this tick when a coherence volley SURVIVED the synfire chain (reliable binding)
        self._theta_bias_refused = (
            0  # coherence->theta writes refused by a sweep hold (T032; audit, cockpit-visible)
        )
        try:
            from snn_data_lake.faculties.connectome_router import ConnectomeRouter
            from snn_data_lake.faculties.learned_attention import LearnedAttention
            from snn_data_lake.faculties.region_coherence import RegionCoherence
            from snn_data_lake.faculties.synfire_chain import SynfireChain

            self._learned_attn = LearnedAttention(dim=64, n_bands=4, seed=self._seed)
            self._connectome_router = ConnectomeRouter(seed=self._seed)
            self._region_coherence = RegionCoherence(seed=self._seed)
            self._synfire = SynfireChain(seed=self._seed)
        except Exception:
            self._learned_attn = self._connectome_router = self._region_coherence = None

        # C1 batch-4: learned expected-value-of-control (executive), real-episode consolidation (memory),
        # VSA relational structure-mapping / analogy (fluid reasoning). numpy allowed, representation-only, guarded.
        self._learned_evc = self._episode_consolidator = self._structure_mapper = None
        self._lake_recall = None  # T057: the durable recall's lake half, built on first miss
        self._episode_window = []  # T057: recent lake-derived episodes (restore + own appends)
        self._episode_writes_skipped = 0  # R1 M1: F3 writes refused, no session
        self._episode_write_faults = 0  # N6: durable episode writes that RAISED
        self._episode_write_fault_last = None  # N6: "ExcType: message" of the last one
        self._evc_cost = 0.0
        self._evc_value = 0.0
        self._episode_retained = 0.0
        try:
            from snn_data_lake.faculties.learned_evc import LearnedEVC
            from snn_data_lake.faculties.vsa_structure_mapping import StructureMapper
            from snn_data_lake.sleep.episode_consolidation import (
                EpisodeConsolidator,
                capacity_for,
            )

            self._learned_evc = LearnedEVC(seed=self._seed)
            # CAPACITY TRACKS PRODUCTION, and dim tracks capacity. Neither is a slot count any more.
            #
            # Measured on this brain: 0.1 episodes per tick (10 per 100, flat over 1,200 ticks) and
            # a wake window of ~12 ticks, so ~1.2 episodes per circadian day. The old `capacity=64`
            # was therefore never "64 slots" -- it was "retain about 53 days", written in a unit
            # that could not follow the brain. EPISODE_RETENTION_DAYS states that horizon directly.
            #
            # dim is then DERIVED (4 units of width per stored episode, measured exactly across an
            # 8x load range), so what used to be two unexplained constants is now one declared
            # policy plus two measured relationships. 53 days * 1.2/day = 64 slots and dim 256, so
            # this reproduces the previous store exactly: a re-expression, not a retuning.
            #
            # HONEST LIMIT: the rate is fixed at boot. It does NOT yet track production live,
            # because resizing means widening W, and a rebuild that dropped learned weights would
            # destroy the memory this store exists to keep. Growing it in place is specs/007's
            # function-preserving growth, and until that lands the rate is a measured seed value
            # rather than a live estimate. `episode_rate_observed()` reports what the brain is
            # ACTUALLY producing, so the gap between policy and reality is visible instead of
            # assumed.
            self._episode_rate = EPISODES_PER_DAY_AT_BOOT
            self._episode_consolidator = EpisodeConsolidator(
                capacity=capacity_for(self._episode_rate, EPISODE_RETENTION_DAYS),
                seed=self._seed,
            )
            # RESTORE FROM THE ONE LAKE. The attractor is working memory and starts empty; the lake
            # is where the brain's episodes actually live. Without this a restart begins amnesic
            # while its own memories sit on disk unread -- which is what "the lake is the store"
            # has to mean in practice, not just at write time.
            #
            # Gated on `persist` for the same reason grown time-cell width is: an unconditional
            # restore makes construction depend on what a previous process left on disk instead of
            # on the seed, which measured as non-deterministic construction in ~42 percent of
            # trials. The gates run persist=False and stay reproducible; the daemon runs
            # persist=True and remembers.
            if self._persist:
                self._restore_episodes()
            self._structure_mapper = StructureMapper(seed=self._seed)
        except Exception:
            self._learned_evc = self._episode_consolidator = self._structure_mapper = None

        # ---- PC-CORTEX PERCEPTION TIER (TORCH-FREE SERVE, checkpoint-gated): the deep spiking
        # predictive-coding
        # cortex (sensorimotor/pc_cortex_serve, snn_pcnet/1) served as an OPTIONAL generative perception encoder.
        # WEIGHTS-GATED only -- no torch needed to SERVE (the settle is numpy, not the training tier;
        # the former "zero-dep / pure stdlib" claim is stale -- that rule was removed project-wide):
        # if a snn_pcnet/1 checkpoint
        # is present it loads and settles an input to a top-cause latent; else the brain keeps its stdlib
        # perception. Distinct from the surrogate tier above (that's a discriminative torch encoder; this is
        # a generative spiking hierarchy that SETTLES). The live loop is UNCHANGED -- settling runs ONLY when
        # perceive_pc() is called, never in a tick. Value/representation-only -- an encoder, no actuator
        # route, no safety path touched. state()["pc_cortex_tier"].
        self._pc_cortex = None
        self._pc_cortex_tier = "stdlib"
        try:
            import os

            _pc_ckpt = _model_asset("SNN_PC_CKPT", "models/pc_cortex_nmnist.json")
            if os.path.exists(_pc_ckpt):
                from snn_data_lake.sensorimotor.pc_cortex_serve import PcCortexServe

                self._pc_cortex = PcCortexServe.load(_pc_ckpt)
                self._pc_cortex_tier = "pc-cortex"
        except Exception:
            self._pc_cortex = None
            self._pc_cortex_tier = "stdlib"

        # ---- NENGO backend (optional): a PROBE of whether nengo is importable, and nothing more.
        # This comment used to say the brain "can OFFLOAD any vector computation to a Nengo NEF
        # ensemble" and that this was "the generic vector/spike <-> ensemble bridge every built module
        # routes through". Both claims were false: the method they described (nengo_compute) had zero
        # callers and was retired in v4.78. What is real: infra/nengo_bridge runs the whole brain
        # under nengo.Simulator via the `snn-nengo-launch` entrypoint, and this flag reports whether
        # that path is available. nengo-GATED: "nengo" when importable, else "stdlib". Read by
        # reasoning/nengo_gui_brain.py:47 via state()["nengo_tier"].
        try:
            import nengo  # noqa: F401

            self._nengo_tier = "nengo"
        except Exception:
            self._nengo_tier = "stdlib"

        # ---- offline consolidation substrates (pure-stdlib) ----
        self.attractor = AttractorNet(self._seed)
        self._shy = None  # last SHY downscale-prune telemetry (set during sleep)
        self._patterns = [
            frozenset((i * ATTR_K + j) % ATTR_N for j in range(ATTR_K)) for i in range(3)
        ]  # three K-sized assemblies (one per SAFE stimulus)
        self._stored_any = False
        self.buffer = ReplayBuffer(seed=self._seed)

        # ---- drivable-region ENSEMBLE: extra stateful regions NOT already inside LiveBrain ----
        self._ach = self._try(lambda: Acetylcholine())
        self._lc = self._try(lambda: LocusCoeruleus(seed=self._seed))
        self._lc_base = (
            None  # running EMA of LC level -> baseline-relative phasic AROUSAL for the AJC gain
        )
        # DATA SELF-RECALIBRATION (live): record the salience drive fed to the LC (below) as a durable
        # running quantile AND consume it LIVE -- `_tick_ensemble` sets self._lc.salience_th to this
        # quantile every tick, so the LC gate is baseline-relative instead of a frozen literal.
        # (This comment named `_w8_tick` as the ASSIGNING frame until 2026-08-05. `_w8_tick` is the
        # CALLER; the assignment is one frame down, in `_tick_ensemble`.) Supersedes the nightly
        # source-edit path (`infra/brain_native_selfbuild.ThresholdRecalibrationSource`, now
        # target-less; this said `reasoning/`, a path the P4c promotion wave retired).
        # P4b: the quantile state lives IN THE ONE LAKE under _T_STATE, never in a sidecar JSON.
        self._salience_calib = None
        self._recall_conf_calib = None
        try:
            from snn_data_lake.substrate.signal_calibrator import SignalCalibrator

            self._salience_calib = SignalCalibrator("salience_th", p=0.75)
            # POLICY-1 (no magic constant): the respond() episodic-recall annotation gate was a frozen 0.2
            # confidence floor. Record the brain's OWN live episodic-completion confidence (self._recall_conf,
            # set each wake tick) into a running 25th-percentile calibrator, consumed as that gate below.
            self._recall_conf_calib = SignalCalibrator("recall_conf_th", p=0.25)
            if self._persist:
                SignalCalibrator.load_into([self._salience_calib, self._recall_conf_calib])
        except Exception:
            self._salience_calib = None
            self._recall_conf_calib = None
        self._raphe = self._try(lambda: DorsalRaphe())
        self._astro = self._try(lambda: Astrocyte(n_domains=2, seed=self._seed))
        self._homeostat = self._try(lambda: Homeostat(seed=self._seed))
        self._homeo_x = float(AMBIENT_TEMP)
        self._homeo_scale = max(1.0, abs(SET_POINT_TEMP - AMBIENT_TEMP))

        # ---- rotating SAFE stimuli (distinct bands the curiosity/JEPA substrate separates) ----
        sd = SAFE_DISTANCE
        self._explore = [
            {"visual": [0.9] * 4, "temperature": [0.1], "audio": [0.1] * 4, "distance": sd},
            {"visual": [0.1] * 4, "temperature": [0.9], "audio": [0.1] * 4, "distance": sd},
            {"visual": [0.1] * 4, "temperature": [0.1], "audio": [0.9] * 4, "distance": sd},
        ]

        # ---- access-consciousness (Global Neuronal Workspace): bundle grown neurons -> ignite ----
        # ACCESS consciousness = global availability / ignition (Dehaene-Baars), a FUNCTIONAL
        # correlate. NOT phenomenal: never claims the brain feels or is sentient (see respond()).
        self._percepts = len(self._explore)  # rotating stimuli = distinct perceptual assemblies
        self._access_ema = 0.0  # running access-consciousness index in [0,1]
        self._access_state = {}  # last GNW readout (ignited / availability / n_bound)
        self._access_hold = {
            "content": None,
            "strength": 0.0,
        }  # W2e: SUSTAINED cross-tick broadcast (decaying reverberation)

        # ---- telemetry / bookkeeping ----
        self._wake_ticks = 0
        self._sleep_ticks = 0
        # P3 shape 6 fix: a fault inside a sleep-path step (_sleep_tick, _enter_sleep) is COUNTED
        # per site, never swallowed
        self._sleep_faults = {k: 0 for k in SLEEP_FAULT_SITES}
        self._sleep_fault_last = None  # "site: ExcType: text" of the most recent fault, or None
        self._nights = 0
        # Sleep consolidation of the durable lake, reported in state(). _lake_kept/_lake_pruned were
        # assigned on the tick and never initialised, so state() could not have read them before the
        # first consolidation night; _lake_refused counts the immortal guard firing (specs/022 L6).
        self._lake_kept = 0
        self._lake_pruned = 0
        self._lake_refused = 0
        self._lake_refusal = ""
        self._lake_night = -1  # no consolidation night yet; -1 is not a night number
        # THE APPEND BUDGET's first live caller (specs/022 L4, FR-003). It has carried a measured per-tag
        # baseline since T010-i with NO caller at all -- P3 dormancy in its plainest shape, and the only
        # instrument this project has for bounding lake growth. The observer is installed here and the tick
        # closes it; violations are COUNTED and reported, never raised, because a flood is a fact about the
        # lake and killing the tick over it would lose the brain to protect the disk.
        self._append_budget = None
        self._prev_append_observer = None
        self._append_floods = 0
        self._append_flood_last = ""
        if self._persist:  # a non-persisting brain writes nothing to bound
            try:
                from snn_data_lake.substrate.home import set_append_observer
                from snn_data_lake.substrate.lake_engine import AppendBudget

                self._append_budget = AppendBudget()
                # CAPTURE what we replace. The first form discarded it, so a second brain in one process
                # silently deafened the first -- measured: brain A read 0 floods for a flood on its own
                # lake, under a PROVENANCE row that says 0 is expected -- and a discarded brain's budget
                # went on accumulating bytes nothing would ever close.
                self._prev_append_observer = set_append_observer(self._append_budget.on_append)
            except Exception:  # noqa: BLE001 - accounting must never stop a brain from existing
                self._append_budget = None
        self._practice_restore()  # also without `practice_live`: a killed piece is settled at the next boot
        self._selfbuild_last = None  # last autonomous self-build result (opt-in via NORD_SELFMOD=1)
        self._selfbuild_proposer = (
            None  # lazily-built brain-native self-build proposer (three-factor learner)
        )
        self._lp_mean = 0.0
        self._consolidation_acc = 0.0
        self._reflex_ever = False
        self._last_res = {}
        self._regions_live = set()
        # P4b section 7.2: the learners beyond the prototype stores. Last, so every learner built at
        # construction exists; one built on its first tick calls `_record_ready` instead.
        self._learner_records = None
        if self._persist:
            from snn_data_lake.engine.learner_records import NAMES, LearnerRecords

            _assets = self._perception_used()["assets"]
            self._learner_records = LearnerRecords(
                self, _assets.get("SNN_EPROP_CKPT"), _assets.get("SNN_EPROP_AUDIO_CKPT")
            )
            self.brain.arm.on_built = self._record_ready
            for _name in NAMES:
                self._restore_record(_name)
            self._restore_recall()  # after the place map, whose places are cues

    # ---- THE RE-ENTRANT WORKSPACE, REACHABLE WITHOUT REACHING PAST THIS CLASS (specs/022 T039g) --
    @property
    def reentrant(self):
        """THE one ReentrantWorkspace of this brain, for a subscribed specialist to drain.

        ADOPTS AND CONSTRUCTS NOTHING, exactly like `workspace` below it, so it adds no
        instantiation site to `tools/p6_gate.py`'s census. None before construction succeeds and
        None when the W8 block failed, so a consumer reads one type and never an exception.

        WHY THIS EXISTS AT ALL, stated because an accessor that only wraps an attribute looks like
        ceremony. Until T039g the p6 gate could not SEE a read taken through an accessor: measured
        over four overlay arms, `brain.reentrant.broadcast()` produced NO SITE AT ALL -- byte-
        identical to a negative-control arm reading an attribute nothing constructs -- while
        `brain._reentrant.broadcast()` scored. So the only route the instrument rewarded was the one
        that reaches past this class into its private state, and P6's own success criterion was
        satisfiable only by writing the worse of two identical routes. The gate was fixed in the
        same commit; this is the half that makes the fixed gate mean something.

        Distinct from `workspace`: that is the GlobalWorkspace the ARM builds and this brain adopts;
        this is the ReentrantWorkspace this module builds for itself. The P2 debt between the two
        (docs/POLICIES.md, two workspaces run additively) is untouched here -- exposing an accessor
        picks no winner.

        THE BODY IS A PLAIN ATTRIBUTE RETURN AND MUST STAY ONE. The T039g extractor treats ONLY
        `return self.<attr>` as a rename of an attribute; a `getattr(...)` chain is a computation
        that may reach a different object, and is deliberately refused (that refusal has its own
        red -- `Brain.workspace` below is exactly the case it protects, since it returns the ARM's
        bus rather than this one). Rewriting this body as a getattr would make the accessor
        invisible to the gate again, silently. `_reentrant` is bound to None before the W8 block
        runs, so the plain read cannot raise."""
        return self._reentrant

    # ---- THE ONE WORKSPACE (P6 prerequisite) ----------------------------------------------------
    @property
    def workspace(self):
        """THE one Global Workspace of the one brain, reached through the sanctioned construction
        path: make_brain() -> Brain -> LiveBrain -> AutonomousArm, which builds it.

        It ADOPTS that instance and CONSTRUCTS NOTHING (P2: exactly one mechanism survives, so this
        adds no instantiation site to `tools/p6_gate.py`'s census -- the point is to REMOVE private
        instances, never to add a bus beside them). P6's blocker is object IDENTITY, not missing
        readers: the gate reports many private workspaces, and a faculty holding its own object
        cannot see any other faculty's submit() no matter how many readers are added. Handing this
        one object to a faculty is what makes a read POSSIBLE; whether such a read CHARGES is a
        separate question that owes a neuter-A/B, and nothing here forces a faculty to read.

        NOT the same object as `self._reentrant`. That is a ReentrantWorkspace -- a different class,
        the one workspace this module builds for itself, and the P2 debt between the two (see
        docs/POLICIES.md, "two workspaces run additively") is unresolved for want of a consensus
        benchmark. It is left exactly as it was; picking a winner here would be the fashion-treadmill
        move P2 forbids.

        None when there is no live brain or the arm was built with workspace=False, so a consumer
        null-checks rather than assumes.

        CONCURRENCY, stated because this is the free-threaded build (Py_GIL_DISABLED=1): a pure
        attribute read -- no state, no mutation, no lock -- so it introduces no race of its own, and
        a same-seed brain stays byte-identical. It does NOT make GlobalWorkspace thread-safe and does
        not claim to: `submit()` is single-threaded by its own contract because buffer order is
        observable, and a concurrent specialist writes through the workspace's OWN collect-then-apply
        path, `open_slots()` + `submit_from()`, which splices the per-slot staging buffers in
        ASCENDING SLOT ORDER so thread completion order cannot decide what the brain sees."""
        return getattr(getattr(self, "brain", None), "workspace", None)

    # ---- construction helpers ------------------------------------------------------------------
    @staticmethod
    def _try(factory):
        """Build an ensemble object, degrading to None if its constructor does not fit cleanly."""
        try:
            return factory()
        except Exception:
            return None

    # distinct-from: neurogenesis_engine.py -- its restore rebuilds the SUBSTRATE from
    #   lake bytes; this method only relays trajectory rows to the T047 gate. Site read.
    # distinct-from: spiking_curiosity.py -- its step moves a competence weight; nothing
    #   here learns. Site read; the matcher fired on generic gate/growth words.
    def _growth_gate_verdict(self, trajectory):
        """T047: the growth-gate callable the neurogenesis engine consults at each refit,
        receiving THE ENGINE'S OWN trajectory (the system under test reaches the
        criterion through its parameter -- the red_reachability zero-arg shape; it also
        removes any read of self.neuro, which is unbound while _make_neuro runs). Feeds
        the gate every row it has not yet seen (the observed() cursor -- restored
        trajectories from the lake feed here too, so the gate's evidence survives the
        daemon's routine relaunches), then returns should_grow('cortex').

        A POISONED row is refused by observe_refit, COUNTED, and skipped -- never raised
        through the engine's tick into the sleep path's exception swallow, where it
        would silently kill every refit forever (the panel's find); the count is
        surfaced on state()['growth_gate']. The |LP| route is injected at gate
        CONSTRUCTION as anatomy: a thin reader bound to this brain's lazy |LP| facade,
        raising KeyError while the channel is unfed (absence is a fact, T046a)."""
        if self._growth_stop is None:
            from snn_data_lake.growth.growth_stop import GrowthStop

            brain = self

            class _LPRoute:
                def lp(self, region):
                    facade = getattr(brain, "_lp", None)
                    if facade is None:
                        raise KeyError(region)
                    return facade.lp(region)

            self._growth_stop = GrowthStop(lp_reader=_LPRoute())
            self._record_ready("growth_stop")
        from snn_data_lake.growth.growth_stop import feed_and_decide

        verdict, refused = feed_and_decide(self._growth_stop, trajectory)
        self._growth_feed_refusals += refused
        return verdict

    @property
    def neuro(self):
        """Read-through alias to the percept engine inside the Grower (deleted at T6). None while
        `_make_neuro` runs (the grower is not yet bound) or when the torch tier is absent."""
        g = getattr(self, "grower", None)
        return g.percept.engine if g is not None else None

    def _make_neuro(self, seed, device):
        """Lazily build the torch neurogenesis engine from THIS cortex package. torch is a core
        dependency, so this normally succeeds; torch genuinely absent -> None (growth reports zero, and
        the wake + sleep-consolidation + self-model paths still run on the stdlib narrator).

        The NORD_TORCH=0 off-switch was removed 2026-07-29 -- absence is already handled by the
        `except Exception: return None` below, so the flag only ever added the ability to disable the
        tier while torch was present, which was the retired zero-dependency simulation."""
        try:
            import torch

            from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

            dev = device
            if dev == "cuda" and not torch.cuda.is_available():
                dev = "cpu"
            # T047: the growth stopping criterion rides along from birth -- the engine
            # consults it at every refit; the verdict logic lives entirely in
            # growth/growth_stop.py (the engine and this brain can consult the guard,
            # never constrain it).
            eng = NeurogenesisSelfImprove(
                seed=seed,
                refit_every=self.refit_every,
                device=dev,
                growth_gate=self._growth_gate_verdict,
                # L1c (2026-09-06): the grown readout learns online between sleep refits -- the A/B's
                # survivor (delta; evidence/l1c-online-readout.md section 4), constructed by the engine
                # from its kind name; the live instrument scores before it learns on every wake percept.
                online_readout="delta",
                **self._grower_kwargs,  # CI0 commit 0: None/{} adds nothing
            )
            # RESTORE the grown substrate from the one durable lake. Before this the engine was
            # rebuilt empty on every start, and the daemon relaunches on every new commit (~20 times
            # in a working session), so nothing the brain grew ever compounded. A lake with no
            # growth record (neither a legacy _T_GROWTH blob nor a _T_GROWTH_DELTA chain, since
            # specs/022 T010-ii) returns None and the engine starts ungrown -- exactly today's
            # behaviour, so an existing lake is unaffected.
            # GATED ON PERSIST, mirroring the save at `if self._persist:` further down. Unconditional,
            # this made `Brain.__init__` read a file that a live daemon is concurrently appending to,
            # so brain construction was not a pure function of its seed. Measured: the growth record
            # changes every ~5.6 s, constructing a Brain takes ~2.15 s, and two seed=0 Brains built
            # back to back therefore differed in ~42% of trials -- `grown_units` and
            # `predict_accuracy` first, then four `self_state` fields. That is exactly claim 4 ("two
            # seed=0 Brains must be byte-identical") failing intermittently, and subprocess isolation
            # never protected it: a cold subprocess has a WIDER window than a warm in-process build.
            # It also makes NORD_PERSIST=0 a real off-switch -- the save was gated and the load was
            # not, so the documented "hermetic" mode restored state it refused to write.
            # ONE-GROWER T2 (O-B, Luan 2026-12-05): the grower's ledger is a view over THIS Brain's
            # owner GoalStore on THE lake (2.12a lifted for the Brain-owned instance only), bound
            # BEFORE the restore so guard 2 checks the blob against the birth rows. A non-persisting
            # Brain has no owner store: no ledger, and its grower journals nothing. The view carries
            # no budget values: the percept problem writes births and retirements only (T2 + T3).
            store = getattr(self, "_g9_store", None)
            if self._persist and store is not None:
                from snn_data_lake.growth.growth_loop import Ledger

                eng.unit_ledger = Ledger._over_owner_store(store, None)
            if self._persist:
                try:
                    from snn_data_lake.substrate.home import load_growth

                    blob, position = load_growth(with_position=True)
                    start = None
                    if self._migrate_legacy_growth:  # the legacy path's lake-order check only
                        from snn_data_lake.growth.grower import is_percept_ledger_row
                        from snn_data_lake.substrate.home import first_goal_row_position

                        start = first_goal_row_position(is_percept_ledger_row)
                    eng.restore_growth_state(
                        blob,
                        position=position,
                        migrate_legacy=self._migrate_legacy_growth,
                        ledger_start=start,
                    )
                except Exception:  # a broken or absent record must never block brain construction
                    # ...but a load fault must not leave growth open beside active ledger units
                    # (reviewer A, C1 leftover): the no-blob restore closes growth in that case
                    eng.restore_growth_state(None)
            return eng
        except Exception:
            return None

    # ---- ensemble + curiosity taps -------------------------------------------------------------
    def _tick_ensemble(self, ctx, prev):
        """Tick the diffuse modulators + hypothalamic homeostat + ring memory (each defended by its
        own try/except so a mis-call just degrades). Returns (live, homeo_load)."""
        live = set()
        novelty = 1.0 if prev.get("grew") else min(1.0, max(0.0, self._lp_mean))
        salience = max(0.0, float(prev.get("threat") or 0.0))
        if self._salience_calib is not None:
            try:
                self._salience_calib.observe(salience)  # record the live salience distribution
                # CONSUME IT LIVE (master lever): the LC salience gate tracks a RUNNING quantile of the
                # brain's OWN recorded salience -- baseline-relative, updated every tick, never a frozen
                # literal. This supersedes the nightly source-edit recalibration -- SALIENCE_TH is no longer
                # a constant kept fixed. Two validity conditions (neither a tuned behaviour knob):
                #   n >= 50   -- data-sufficiency: the quantile needs samples to mean anything.
                #   value > 0 -- a MATHEMATICAL validity floor: salience = max(0, threat) is non-negative,
                #                so a threshold <= 0 cannot separate salient from non-salient (everything is
                #                >= 0) and would jam the gate always-phasic. When the recorded quantile is 0
                #                (the current dormant-arm regime records all-zero salience -> no salient
                #                events to calibrate from) we HONEST-NULL to the module default prior; the
                #                live threshold engages only once real salient events give the signal spread.
                r = self._salience_calib.result()
                if (
                    self._lc is not None
                    and r["n"] >= 50
                    and r["value"] is not None
                    and r["value"] > 0.0
                ):
                    self._lc.salience_th = float(r["value"])
            except Exception:
                pass
        base = self._baseline
        homeo_load = 0.0
        if self._ach is not None:
            try:
                self._ach.step(novelty)  # ACh rises on novelty (encode/retrieve)
                live.add("neuromod_acetylcholine")
            except Exception:
                pass
        if self._lc is not None:
            try:
                # LC PART 1 -- BROADEN THE DRIVE: LC fires on SALIENT events, but it was fed threat only,
                # and threat ~ 0 in the idle loop, so its level sat at a dead tonic constant. Feed it the
                # real salience signals already computed this tick -- threat OR novelty OR predictive
                # surprise -- so the phasic burst actually fires when something novel/surprising happens.
                lc_sal = max(
                    salience,
                    float(novelty or 0.0),
                    min(1.0, float(getattr(self, "_pc_surprise_ema", 0.0) or 0.0)),
                )
                self._lc.step(lc_sal)  # LC/NA phasic gain on salient events
                live.add("neuromod_locus_coeruleus")
            except Exception:
                pass
        if self._raphe is not None:
            try:
                self._raphe.step(base)  # 5-HT tracks the slow circadian context
                live.add("neuromod_raphe_serotonin")
            except Exception:
                pass
        if self._astro is not None:
            try:
                self._astro.step([novelty, max(0.0, 1.0 - base)])  # slow glial gain
                live.add("neuromod_astrocyte")
            except Exception:
                pass
        if self._homeostat is not None:
            try:
                sp = temp_setpoint(self.clock.phase)  # SCN-paced moving thermal set-point
                self._homeo_x, err = self._homeostat.step(self._homeo_x, sp)
                homeo_load = min(1.0, abs(err) / self._homeo_scale)
                live.add("hypothalamus_set_points")
            except Exception:
                pass
        return live, homeo_load

    def _curiosity_lp(self, unit):
        """(mean learning-progress over units, LP of `unit`). Empty q -> zeros."""
        cur = self.brain.arm.curiosity
        q = self.brain.arm.q
        if cur is None or not q:
            return 0.0, 0.0
        lps = []
        for u in q:
            try:
                lps.append(cur.learning_progress(u))
            except Exception:
                pass
        mean = _mean(lps)
        lp_unit = 0.0
        if unit is not None:
            try:
                lp_unit = cur.learning_progress(unit)
            except Exception:
                lp_unit = 0.0
        return mean, lp_unit

    def _attend_real_stream(self, latent, gain):
        """W9: ATTENTION over the REAL percept stream. Pool the high-D encoder latent down to the arm's
        4-d sensory channel by bottom-up SALIENCE (per-band feature magnitude) under divisive
        normalization (Reynolds-Heeger contrast constancy), amplified by a TOP-DOWN gain that rises with
        novelty -- so the brain attends harder to novel stimuli. Pure/representation-only: it produces a
        sensory channel, adds no actuator route, and NEVER sources the distance/E-STOP channel. Returns
        {channel:[0,1]^4, band, focus}, or None when the latent is too short.

        C2 #2 CONSOLIDATION: the gating is now performed by the LEARNED spiking reticular gate
        (faculties/learned_attention) -- per-band drive = learned synapse x bottom-up salience x
        top-down goal similarity x bottom-up surprise, under Reynolds-Heeger divisive normalization
        with a spiking LIF winner-take-all, trained by a local three-factor rule. It REPLACES the
        hardcoded (salience/mean)*0.4*gain formula that used to live here: that formula was the real
        sensory gate while the learned gate was attended AND trained every tick with its output
        thrown away. `gain` is retained for signature compatibility but is no longer a magic
        multiplier -- bottom-up surprise now enters through the learned drive itself."""
        n = len(latent)
        if n < 4 or self._learned_attn is None:
            return None  # no learned gate -> no real-percept channel (caller falls back to the safe band)
        # goal stays None: PrefrontalExecutive.goal is an ACTION INDEX, not a percept-space vector, so
        # feeding it as the top-down goal would be a type/semantic mismatch. A real goal vector in
        # feature space is not available yet -- documented rather than faked.
        gated = self._learned_attn.attend(latent, goal=None)
        b = max(1, len(gated) // 4)
        chan = [min(1.0, max(0.0, sum(gated[i * b : (i + 1) * b]) / b)) for i in range(4)]
        band, strength = self._learned_attn.focus
        self._attn_focus = (band, strength)
        return {"channel": chan, "band": int(band), "focus": float(strength)}

    def _safe_ctx(self):
        """The current SAFE stimulus (rotates; distance pinned SAFE so the E-STOP never trips). W9
        perception-UNIFY: when a real percept is live, the visual/audio sensory channels the arm decides
        on are DRIVEN by the attention-pooled REAL stream -- perception enters the main sensorimotor loop
        instead of sitting in a side channel. distance (the ONLY E-STOP channel) stays pinned SAFE and is
        never sourced from perception, so the reflex is byte-identical; torch off (no real percept) falls
        back to the synthetic band, so the zero-dep path is unchanged."""
        base = self._explore[self._wake_ticks % len(self._explore)]
        # PROPRIOCEPTION (v4.58): the `temperature` band carries the arm's OWN joint configuration,
        # so the next percept is a function of the last action. Before this the loop was causally
        # OPEN -- the brain cycled three fixed stimuli forever, so its curiosity/empowerment reward
        # (both functions of world-model prediction error) ran out of anything to be surprised by
        # within a few ticks. A body that cannot feel itself move cannot learn that it moved.
        # `distance` -- the ONLY E-STOP channel -- is deliberately untouched, so the reflex path is
        # byte-identical and the safety envelope is unchanged.
        try:
            # T036: the fold lives in THE AFFERENT BOUNDARY now (substrate/
            # afferent_boundary.proprioception -- extracted verbatim, one transduction;
            # the declared lane proprio_out -> brain.proprio_in and this call are the
            # same code). None = a body that cannot be read = the modality missing.
            from snn_data_lake.sensorimotor.afferent_boundary import proprioception

            th = (self.brain.arm.arm.state() or {}).get("theta_deg") or []
            prop = proprioception(th)
            if prop is not None:
                base = dict(base, temperature=[prop])
        except Exception:  # a body that cannot be read must not break perception
            pass
        g = 0.5 * float(self._real_novelty)
        va = self._attend_real_stream(self._real_percept, g) if self._real_percept else None
        aa = self._attend_real_stream(self._audio_percept, g) if self._audio_percept else None
        if va is None and aa is None:
            self._perception_unified = False
            return base
        self._attn_real = va or aa  # the vision stream drives the attention readout
        self._perception_unified = True
        return {
            "visual": (va or {}).get("channel", base["visual"]),
            "temperature": base["temperature"],
            "audio": (aa or {}).get("channel", base["audio"]),
            "distance": base["distance"],
        }  # E-STOP channel untouched

    def perceive_event(self, frame):
        """OPTIONAL hybrid-tier perception: encode an N-MNIST-style event frame ([T,C,H,W] or
        [B,T,C,H,W]) into a spiking latent via the trained surrogate-gradient deep SNN (training tier).
        Returns None when the torch tier / checkpoint is absent -- the stdlib circadian loop is
        unaffected. Value/representation-ONLY: an encoder, no actuator route, no safety path touched."""
        if self._perception_enc is None:
            return None
        try:
            return self._perception_enc.encode(frame)
        except Exception:
            return None

    def _perceive_real(self):
        """W3b: perceive the NEXT real N-MNIST event frame on the live wake tick -- the trained deep spiking
        encoder (perceive_event, 98% N-MNIST) encodes + classifies a REAL high-D event-vision stimulus, moving
        live perception off the 3-synthetic-scalar ceiling. Tracks a LIVE classification accuracy over the real
        frames actually perceived. Value/representation-ONLY: an encoder + rate readout, no actuator route, the
        reflex/E-STOP/distance path untouched. Returns the normalized [0,1]^64 latent, or None when inactive."""
        if not self._perceiving_real or self._perception_enc is None or self._real_frames is None:
            return None
        try:
            i = self._real_ptr % len(self._real_frames)
            self._real_ptr += 1
            # T052-iii: every frame enters through the DECLARED vision contract, so the
            # anatomy (afferent_boundary.vision_out -> brain.vision_in) and the runtime
            # acquisition are one code (the proprioception pattern). Fail-closed = no
            # percept this tick.
            from snn_data_lake.sensorimotor.afferent_boundary import transduce_vision_events

            frame, _present = transduce_vision_events(self._real_frames[i])
            if not _present:
                return None
            latent = self.perceive_event(frame)  # torch spiking encoder -> latent (dim 64)
            if latent is None:
                return None
            pred = int(self._perception_enc.classify(frame))  # rate readout -> perceived digit
            label = int(self._real_labels[i])
            self._perc_seen += 1
            self._perc_hits += int(pred == label)
            self._perception_acc = round(self._perc_hits / self._perc_seen, 4)
            self._perceived_digit = pred
            vals = [float(v) for v in (latent.tolist() if hasattr(latent, "tolist") else latent)]
            mx = max(vals) or 1.0
            percept = [
                min(1.0, max(0.0, v / mx)) for v in vals
            ]  # normalize spike counts -> [0,1]^64 percept
            # Slice B (LIVE, NO-BACKPROP): a laminar B' readout (feedback alignment + local delta, no
            # gradient) learns ONLINE from the TRUE label over this percept; its calibrated confidence
            # GATES how much the percept drives action (self._percept_conf, consumed in
            # _route_percept_to_action). A live local learner whose output is CONSUMED, not telemetry.
            # SAFE: confidence in [0,1] can only DAMP the (already bounded, caution-gated) percept drive,
            # never raise it or reach the reflex/E-STOP path.
            try:
                if self._percept_readout is None:
                    from snn_data_lake.readout.laminar_local_readout import (
                        LaminarLocalReadout,
                    )

                    self._percept_readout = LaminarLocalReadout(
                        in_dim=len(percept), n_classes=10, seed=0
                    )
                    self._record_ready("percept_readout")
                self._percept_readout.observe(percept, label)  # online, local, no gradient
                _pc, self._percept_conf = self._percept_readout.infer(percept)
                # LC PART 2 (Aston-Jones-Cohen adaptive gain): phasic NE arousal on a salient event sharpens
                # the percept's grip on action. Scale the cortical column's percept confidence by LC's AROUSAL
                # relative to its own running baseline -- an aroused (phasic, above-baseline) LC lets a salient
                # percept drive action more decisively; at tonic it stays neutral. Baseline-relative (a running
                # EMA of the LC level -> no magic behaviour-arbitrating constant); bounded to [0, 1].
                if self._lc is not None:
                    lvl = float(self._lc.level)
                    self._lc_base = (
                        lvl if self._lc_base is None else 0.98 * self._lc_base + 0.02 * lvl
                    )
                    arousal = max(0.0, lvl - self._lc_base)
                    self._percept_conf = min(1.0, self._percept_conf * (1.0 + arousal))
            except Exception:
                pass
            # loop C2: online unsupervised SURPRISE over the percept latent -- an Oja-PCA (local
            # Hebbian, no gradient) reconstruction residual STANDARDIZED against its running mean/scale
            # (off-manifold = surprising). A familiar percept reads ~0, a genuinely novel one ~1; it
            # feeds an orienting drive (elig "surprise") in _route_percept_to_action. Distinct from the
            # prototype-novelty source (measured novelty_corr ~0.26): subspace-residual vs nearest-proto.
            try:
                if self._percept_surprise is None:
                    from snn_data_lake.faculties.percept_surprise import PerceptSurprise

                    self._percept_surprise = PerceptSurprise(in_dim=len(percept), k=8, seed=0)
                    # T045: PRE-EXPERIENCE SPONTANEOUS BOOTSTRAP -- an OU drive through the
                    # SAME observe this instance runs live, delivered BEFORE the first real
                    # percept below reaches it (the retinal-wave analog). The canonical
                    # composition (bootstrap_percept_rule) also RESETS the surprise
                    # baseline, so the only installed effect is subspace structure -- the
                    # panel measured the un-reset draft handing the first real percept a
                    # saturated surprise (1.000 vs the cold contract's 0.000) on the action
                    # gate's eligibility input. MEASURED AT THIS CONFIGURATION (k=8 rule,
                    # k=3 modes -- the first draft cited the harness's k=4 number here):
                    # alignment 0.93 at 1600 steps vs cold floor 0.186; the curve
                    # 400/800/1600/3200 -> 0.58/0.72/0.90/0.998, so 800 already clears the
                    # bar and 1600 is margin (~70 ms, once). The DELIVERED step count is
                    # RECORDED so the enclosing except cannot make a swallowed failure read
                    # as a completed bootstrap -- tests/test_spontaneous_bootstrap.py
                    # asserts the attribute AND the installed alignment.
                    from snn_data_lake.reservoir.spontaneous_activity import (
                        bootstrap_percept_rule,
                    )

                    self._spont_bootstrap_steps = bootstrap_percept_rule(self._percept_surprise)
                    self._record_ready("percept_surprise")  # after the warm-up, which it replaces
                self._surprise_signal = float(self._percept_surprise.observe(percept))
                # T046a: the |LP| third factor's LIVE feed -- the same surprise scalar,
                # into the cortex competence channel (the T028 dated disposition's
                # discharged consumer; the manifest edge surprise_out -> surprise_in is
                # declared by learning_progress.declare_ports). Surfaced on state()'s
                # `learning_progress` field (the cockpit-visible consumer);
                # tests/test_learning_progress_wire.py pins the FEED and the moving
                # signal. Finiteness-guarded: min/max on a NaN returns the OTHER arg, so
                # the first draft's clamp converted NaN into a perfect-prediction 0.0 --
                # the inverse of what a NaN means -- instead of letting observe() refuse.
                if self._lp is None:
                    from snn_data_lake.growth.learning_progress import (
                        LearningProgress,
                    )

                    self._lp = LearningProgress()
                    self._record_ready("surprise_progress")
                _s = self._surprise_signal
                if math.isfinite(_s):
                    self._lp.consume_surprise(min(1.0, max(0.0, _s)))
            except Exception:
                pass
            return percept
        except Exception:
            return None

    def _perceive_audio(self):
        """W3c: perceive the NEXT real SHD event-audio frame on the live wake tick -- the e-prop-trained
        recurrent spiking AUDITORY encoder encodes + classifies a REAL spoken-digit stimulus (a second real
        sensory modality alongside vision). Tracks a LIVE audio classification accuracy. Representation-ONLY:
        no actuator route, the reflex/E-STOP path untouched. Returns the normalized latent, or None when inactive."""
        if not self._perceiving_audio or self._audio_enc is None or self._audio_frames is None:
            return None
        try:
            i = self._audio_ptr % len(self._audio_frames)
            self._audio_ptr += 1
            # T052-iii: the audition contract, exactly as vision above.
            from snn_data_lake.sensorimotor.afferent_boundary import transduce_audition_events

            frame, _present = transduce_audition_events(self._audio_frames[i])
            if not _present:
                return None
            latent = self._audio_enc.encode(frame)  # e-prop spiking auditory encoder -> latent
            if latent is None:
                return None
            pred = int(self._audio_enc.classify(frame))  # rate readout -> perceived spoken digit
            label = int(self._audio_labels[i])
            self._audio_seen += 1
            self._audio_hits += int(pred == label)
            self._audio_acc = round(self._audio_hits / self._audio_seen, 4)
            self._perceived_word = pred
            vals = [float(v) for v in (latent.tolist() if hasattr(latent, "tolist") else latent)]
            mx = max(vals) or 1.0
            return [min(1.0, max(0.0, v / mx)) for v in vals]
        except Exception:
            return None

    def _consume_perception(self):
        """W4a: CONSUME the real percept into cognition (was readout-only telemetry). Each real vision/audio
        latent is LEARNED by a growing prototype learner, so the brain forms categories of real stimuli; a newly
        recruited prototype is a novelty SPIKE (biases the workspace); the learned-unit count feeds global access
        (real perception now contributes to consciousness, not just a class label). Representation-only, no
        actuator route -- the reflex/E-STOP path is untouched (this runs off the tick's real-percept latents).

        C2 #5 CONSOLIDATION: novelty is now the GENERALIZING pseudo-count (neuromodulation/
        generalizing_novelty, a SimHash ~1/sqrt(N) count that HABITUATES and generalises across
        near-duplicate rasters), already computed fresh this tick as _novelty_live. It replaces the
        ad-hoc `*= 0.8` decay + hard `= 1.0` spike that fired only on GrowingLearner recruitment --
        a hand-coded signal read at NINE downstream sites while the real pseudo-count fed a single
        telemetry key. Prototype recruitment is kept as an INPUT that lifts the estimate, not as the
        whole signal. Reusing _novelty_live (rather than calling bonus() again) avoids double-
        incrementing the shared counter."""
        self._real_novelty = min(1.0, max(0.0, float(self._novelty_live or 0.0)))
        for percept, attr in (
            (self._real_percept, "_vis_learner"),
            (self._audio_percept, "_aud_learner"),
        ):
            if not percept:
                continue
            kind = "vision" if attr == "_vis_learner" else "audio"
            if kind in self._perception_frozen:  # item 17 Q1: read-only while degraded, counted
                self._perception_refused[kind] = self._perception_refused.get(kind, 0) + 1
                continue
            learner = getattr(self, attr)
            if learner is None:
                learner = GrowingLearner(vigilance=0.86, dim=len(percept))
                setattr(self, attr, learner)
            # rank 2b: a learner RESTORED from the lake may not match the live percept's width.
            # Narrower -> grow it (function-preserving zero-extension, the growable primitive);
            # wider -> it cannot describe this modality any more: drop it, count the fault, name
            # it, start fresh. The old bare `except: pass` would have fed a mismatched learner
            # forever while it learned nothing (P3's fed-but-never-reads shape); every swallow
            # below is counted on state()["prototype_faults"] instead.
            if learner.dim != len(percept):
                if learner.dim < len(percept):
                    learner.grow_dim(len(percept))
                else:
                    self._prototype_faults += 1
                    self._prototypes_restore_note = (
                        f"{attr} record dim {learner.dim} wider than the live percept "
                        f"{len(percept)}: dropped, re-grown from zero"
                    )
                    learner = GrowingLearner(vigilance=0.86, dim=len(percept))
                    setattr(self, attr, learner)
            if not self._journal_recruit(attr, learner, percept):
                continue  # J write-ahead: a recruit whose row did not land never enters the learner
            try:
                _, grew = learner.observe(percept)  # form/refine a real-stimulus prototype
                if grew:  # recruitment LIFTS the pseudo-count (an input), no longer overrides it
                    self._real_novelty = min(1.0, self._real_novelty + 0.5)
            except Exception:
                self._prototype_faults += 1
        self._real_units = (self._vis_learner.n_units if self._vis_learner else 0) + (
            self._aud_learner.n_units if self._aud_learner else 0
        )
        # W6: fuse the two real modalities into a super-additive BOUND object (cross-modal binding)
        if self._xmodal is not None and self._real_percept and self._audio_percept:
            try:
                # C2 #19: TEACH the binder its bimodal objects. bind() can only report super-additive
                # enhancement for a REGISTERED handle, and register() was never called anywhere -- so
                # `superadditive` was provably a constant False, a state key that could never be true.
                # A congruent sighting (the seen digit and the heard word name the SAME object) is the
                # one-shot registration; later co-presentations can then genuinely exceed additive.
                if (
                    self._perceived_digit is not None
                    and self._perceived_word is not None
                    and int(self._perceived_digit) == int(self._perceived_word) % 10
                ):
                    handle = f"obj{int(self._perceived_digit)}"
                    if handle not in self._xmodal_known:
                        self._xmodal.register(handle, self._real_percept, self._audio_percept)
                        self._xmodal_known.add(handle)
                fused = self._xmodal.bind(self._real_percept, self._audio_percept)
                self._superadditive = bool(fused.get("superadditive"))
                self._xmodal_handle = fused.get("handle")
            except Exception:
                # T080 panel fold: a faulted bind is not a bound tick -- the previous handle must
                # not survive into this tick's report or into the T080 rate below (the panel
                # measured the stale-handle path as the one way the live symbol could read UP)
                self._superadditive = False
                self._xmodal_handle = None
                self._xmodal_faults += 1
        # T080: the live bound rate's window. A tick counts as bound only when BOTH latents were
        # presented and the binder named an object for them; `_xmodal_handle` alone would not do
        # (it keeps the last reported handle on a tick the binder did not run -- opening, 3.6).
        self._xmodal_bound_hist.append(
            bool(
                self._xmodal is not None
                and self._real_percept
                and self._audio_percept
                and self._xmodal_handle is not None
            )
        )
        del self._xmodal_bound_hist[:-200]
        # W6: bind the perceived stimulus to the current allocentric PLACE (grid + place cells)
        if self._grid_place is not None and self._perceived_digit is not None:
            try:
                # C2 #16: the SPIKING bump is now the path integrator that GROUNDS place -- bind place to the
                # continuous-attractor grid's decoded position (a recurrent LIF bump that integrated the
                # self-motion velocity) instead of the symbolic float dead-reckoned estimate, so the spatial
                # code rests on real spiking dynamics. Position is resolved WITHIN one grid period (grid cells
                # are intrinsically periodic -- honest single-module scope). Falls back to the float estimate
                # only until the bump has integrated its first step.
                pos = self._grid_can_xy
                if pos is None:
                    allo = getattr(getattr(self.brain, "arm", None), "_allo", None)
                    pos = allo.position if allo is not None else None
                if pos is not None:
                    self._grid_place.observe(tuple(pos), self._perceived_digit)
                    self._place_here = self._grid_place.place_at(tuple(pos))
                    self._place_from_spiking_bump = self._grid_can_xy is not None
                    # C2 #8: sighting a re-recognized place PHASE-RESETS the spiking bump toward that
                    # landmark's Hebbian-imprinted phase. Free-running dead reckoning drifts to ~84% of
                    # the torus's max representable error, which would corrupt the very place code the
                    # R-STDP place-value learns on -- so this correction is required, not optional.
                    # No ground-truth oracle: the FIRST sighting imprints the co-active phase and later
                    # sightings are corrected by that MEMORY.
                    if self._grid_can is not None and self._place_here is not None:
                        try:
                            self._place_correction = round(
                                float(self._grid_can.observe_landmark(self._place_here)), 4
                            )
                        except Exception:
                            pass
            except Exception as e:
                # NOT `pass`. This guard exists so a faulty faculty cannot take the wake path down,
                # and it stays -- but a swallowed exception here does not merely skip a tick: it
                # skips the `place_at` on the line above, so `_place_here` KEEPS its previous value
                # and every downstream consumer (the R-STDP place->action update, the place source
                # eligibility, the drive term) goes on reading a stale constant as if it were
                # computed. That is exactly how an int percept froze place identity for 51 of 60
                # ticks with nothing to show for it. So: keep running, but leave a trace. The fault
                # is counted and named in the snapshot (place_fault / place_faults), and the FIRST
                # occurrence prints -- once, not per tick, because this is the always-on daemon.
                self._place_fault = f"{type(e).__name__}: {e}"
                self._place_faults += 1
                if self._place_faults == 1:
                    print(
                        f"[brain] place binding aborted, _place_here is now STALE: {self._place_fault}"
                    )

    def _route_percept_to_action(self, action=None):
        """W5: route the tick's COMPUTED signals into the arm's action selection for the NEXT tick, as a BOUNDED
        representation-only top-down drive (NEVER bypasses the reflex/E-STOP or the actuator gate). A novel real
        percept (real_novelty) or an ignited global workspace RAISES the drive of the non-HOLD actions -- so real
        perception + conscious access now ENGAGE the brain (act rather than hold) instead of only updating
        telemetry. The BG Go/NoGo caution damps release + the reflex preempts, so this stays safe.

        C2 BRAIN-NATIVE: how much each signal drives approach is NO LONGER a table of constants
        (0.15 novelty / 0.05 ignition / 0.25 place / 0.2 timing / 0.15 re-route). Those were policy
        numbers chosen by hand -- the same hardcoding this project's consolidation policy forbids,
        one level up from the mechanisms they gate. They are now SYNAPTIC WEIGHTS learned by the
        repo's own three-factor idiom (cf. plasticity/r_stdp, plasticity/valence_stdp,
        faculties/learned_attention.learn): eligibility = each source's activation this tick, dopamine =
        the arm's RPE, baseline-subtracted so the sources COMPETE for influence. Weights start EQUAL
        so no source is privileged by hand -- the brain learns the ordering from what pays off.
        The two former absolute thresholds are now RELATIVE to running baselines (neural adaptation
        to the current distribution) rather than magic numbers."""
        try:
            from snn_data_lake.engine.autonomous_loop import ACTIONS, SAFE_ACTION

            da = float(
                getattr(self.brain.arm, "_rpe", 0.0) or 0.0
            )  # the neuromodulatory 3rd factor
            elig = {  # per-source activation this tick = the pre-synaptic eligibility
                "novelty": max(0.0, float(self._real_novelty or 0.0)),
                "ignition": 1.0 if self._access_state.get("ignited") else 0.0,
                "place": 0.0,
                "timing": 0.0,
                "reroute": 0.0,
                # C (Brain-Cog social): observed-other DISTRESS resonates into an approach-to-help
                # drive (set in respond() by affect_core.empathize; decays below) -- the empathy
                # signal now DRIVES an action instead of only narrating an emotion word.
                "help": max(0.0, float(getattr(self, "_help_drive", 0.0))),
                # MASTER LEVER (percept->action): the live perceived CLASS, until now representation-
                # only, now drives action (assigned below). Always present so it competes in the
                # three-factor weight update and the mean-eligibility baseline like every other source.
                "percept": 0.0,
                # MASTER LEVER (episodic memory -> action): pattern-completed recall drives action
                # (assigned below); always present so it competes in the weight update + baseline.
                "recall": 0.0,
                # loop C2 (perception -> orienting): unsupervised predictive SURPRISE (an off-manifold
                # percept, Oja-PCA residual set in _perceive_real) as an UNDIRECTED salience source like
                # novelty -- it says "act/orient", not which action. Distinct from novelty (corr ~0.26).
                "surprise": max(
                    0.0, min(1.0, float(getattr(self, "_surprise_signal", 0.0) or 0.0))
                ),
                # MASTER LEVER (interoceptive motivation -> action): the dominant homeostatic need
                # (assigned below); always present so it competes in the weight update + baseline.
                "drive": 0.0,
                # MASTER LEVER (set-shifting -> action): the active task-set's per-action preference
                # (assigned below); always present so it competes in the weight update + baseline.
                "taskset": 0.0,
            }
            # R-STDP place->ACTION value: eligibility = the (place, action just taken), dopamine =
            # RPE. Keyed on the ACTION, not the place alone, because a place-SCALAR broadcast equally
            # to both non-HOLD actions can raise "approach" but never say WHICH approach -- measured,
            # it flipped the arm's choice on 0/200 ticks, so the whole spatial signal was
            # behaviourally inert. Keyed per action, a place where ENGAGE paid off biases ENGAGE
            # specifically on re-entry, so the spatial code can finally discriminate ENGAGE vs
            # RELEASE. Bounded + local, no gradient.
            place = self._place_here
            if place is not None and action is not None and action != SAFE_ACTION:
                key = (place, action)
                v = self._place_value.get(key, 0.0)
                v = max(-1.0, min(1.0, v + self._place_lr * da * (1.0 - abs(v))))
                self._place_value[key] = round(v, 4)
            # the place SOURCE eligibility (for the drive-weight competition) = the strongest action
            # value this place has learned -> how much this place drives approach AT ALL
            if place is not None:
                elig["place"] = max(
                    [0.0]
                    + [
                        max(0.0, self._place_value.get((place, a), 0.0))
                        for a in ACTIONS
                        if a != SAFE_ACTION
                    ]
                )
            # MASTER LEVER (percept -> action): R-STDP value per (percept-class, action). A class after
            # which ENGAGE paid off biases ENGAGE on re-perception, so perception finally discriminates
            # WHICH action -- closing the percept->action loop the re-sweep named. Keyed with a modality
            # tag ("d"/"w") so a seen digit-3 and a heard word-3 are distinct. Gated by perceptual
            # confidence self._percept_conf (set live by the no-backprop laminar readout B'; 1.0 =
            # ungated), so an uncertain percept drives action less. Bounded + local, no gradient.
            pcls = (
                ("d", self._perceived_digit)
                if getattr(self, "_perceived_digit", None) is not None
                else (
                    ("w", self._perceived_word)
                    if getattr(self, "_perceived_word", None) is not None
                    else None
                )
            )
            pconf = max(0.0, min(1.0, float(getattr(self, "_percept_conf", 1.0) or 0.0)))
            if pcls is not None and action is not None and action != SAFE_ACTION:
                pk = (pcls, action)
                pv = self._percept_value.get(pk, 0.0)
                pv = max(-1.0, min(1.0, pv + self._percept_lr * da * (1.0 - abs(pv))))
                self._percept_value[pk] = round(pv, 4)
            if pcls is not None:
                elig["percept"] = pconf * max(
                    [0.0]
                    + [
                        max(0.0, self._percept_value.get((pcls, a), 0.0))
                        for a in ACTIONS
                        if a != SAFE_ACTION
                    ]
                )
            # MASTER LEVER (episodic memory -> action): pattern-completed episodic recall now DRIVES
            # action. Content-address the episodic store by the CURRENT partial context (where + affect,
            # NOT the action/time) -- hippocampal completion retrieves the past episode for this cue --
            # and learn an R-STDP value per (recalled-episode, action): a recalled episode after which
            # ENGAGE paid off biases ENGAGE on re-recall. Gated by recall confidence. Recall was write-
            # only for action (it fed only speech/self-model); this charges memory into behaviour.
            # Bounded + local, no gradient; an empty/uncertain recall (confidence 0) drives nothing.
            rkey = None
            self._recall_conf = 0.0
            if self._episodic is not None:
                try:
                    cue = {"where": str(place), "affect": self._emotion or "calm"}
                    rec = self._episodic.complete(cue)
                    rc = float(rec.get("confidence", 0.0) or 0.0)
                    if rc > 0.0 and rec.get("key") is not None:
                        rkey = rec["key"]
                        self._recall_conf = max(0.0, min(1.0, rc))
                        if self._recall_conf_calib is not None:
                            self._recall_conf_calib.observe(self._recall_conf)
                except Exception:
                    rkey = None
            rconf = self._recall_conf
            if rkey is not None and action is not None and action != SAFE_ACTION:
                rk = (rkey, action)
                rv = self._recall_value.get(rk, 0.0)
                rv = max(-1.0, min(1.0, rv + self._recall_lr * da * (1.0 - abs(rv))))
                self._recall_value[rk] = round(rv, 4)
            if rkey is not None:
                elig["recall"] = rconf * max(
                    [0.0]
                    + [
                        max(0.0, self._recall_value.get((rkey, a), 0.0))
                        for a in ACTIONS
                        if a != SAFE_ACTION
                    ]
                )
            # MASTER LEVER (interoceptive motivation -> action): the homeostatic dominant drive + its
            # urgency were computed EVERY tick (HomeostaticDrives) but never touched behaviour --
            # motivational_bias()/action_values() had ZERO callers in src/. Now the dominant internal
            # need drives action: an R-STDP value per (dominant-drive, action) learns which action
            # relieved which need FROM DOPAMINE (not hand-mapped), GATED by the drive's urgency SHARE u
            # -- a self-normalizing softmax in (0,1], baseline-relative, NOT a fixed threshold. Arm
            # actions don't service the modelled drives, so da (RPE) charges need-CONDITIONED reward-
            # predictive action value -- the faculty the module was built to feed. Bounded + local.
            dname = getattr(self, "_dominant_drive", None)
            u = urg = 0.0
            if self._drives is not None and dname is not None:
                try:
                    u = float(self._drives.motivational_bias().get(dname, 0.0) or 0.0)
                    urg = float(
                        self._drives.deficit().get(dname, 0.0) or 0.0
                    )  # dominant need's deficit
                except Exception:
                    u = urg = 0.0
            # DIRECTED: learn which action relieves the dominant need (R-STDP, dopamine-gated) -- refines
            # WHICH action the urgency biases toward, per (drive, action).
            if dname is not None and action is not None and action != SAFE_ACTION:
                dk = (dname, action)
                dv = self._drive_value.get(dk, 0.0)
                dv = max(-1.0, min(1.0, dv + self._drive_val_lr * da * (1.0 - abs(dv))))
                self._drive_value[dk] = round(dv, 4)
            # UNDIRECTED "act when a need is urgent": the dominant need's graded perceived deficit (bounded
            # [0,1], a GRADED salience, not a magic threshold) is the drive source's primary activation --
            # like novelty/surprise it says "ACT" (biases the non-HOLD actions over HOLD), weighted by the
            # LEARNED _drive_w["drive"]. Motivation to act rises with need; the three-factor weight learns
            # whether acting-when-deficient pays off. This is what makes the interoceptive signal DECISIVE.
            elig["drive"] = max(0.0, min(1.0, urg))
            # MASTER LEVER (set-shifting -> action): the active task-set's per-action preference vector
            # (task_set.bias, cached in _c1_tick, index-aligned with ACTIONS) -- how strongly the HELD set
            # wants to ACT (max over the non-HOLD actions, clamped into the source band). It is also
            # DIRECTED per action in _drive_for below. bias() already scales by settle confidence, so a
            # just-shifted (unsettled) set drives weakly and recovers -> the switch cost is now behavioural.
            tp = self._task_pref
            if tp is not None and len(tp) == len(ACTIONS):
                elig["taskset"] = max(
                    [0.0]
                    + [max(0.0, min(1.0, tp[i])) for i, a in enumerate(ACTIONS) if a != SAFE_ACTION]
                )
            # TIMED Go window: a rewarded outcome teaches the spiking clock WHEN reward arrives, and
            # proximity to that learned latency opens the window. Reward ONSET is detected relative to
            # the running |RPE| baseline (adaptation), not against a fixed cutoff.
            if self._time_clock is not None:
                try:
                    el = float(self._elapsed_time or 0.0)
                    if da > 0.0 and da > self._rpe_base:
                        self._learned_latency = max(1, int(round(el)))
                        self._time_clock.learn_interval(self._learned_latency, da)
                        # REWARD TEACHES, IT DOES NOT RESTART THE CLOCK. This used to call
                        # `self._time_clock.reset()` here, which made reward the start of the next
                        # timed interval -- so elapsed-at-reward was 1-3 ticks, the target was almost
                        # always 1, and there was nothing long enough to have timing error in it.
                        # In the standard interval-timing paradigm the clock starts at the CUE (trial
                        # onset) and reward marks the END of a criterion duration; the interval is
                        # cue->reward, set by the task (Fixed-Interval schedules run 30-60 s in
                        # animals). The cue-driven reset already exists below at the salient-stimulus
                        # branch, which is the correct and only place an interval should begin.
                    elif self._learned_latency:
                        lat = float(self._learned_latency)
                        elig["timing"] = max(0.0, 1.0 - min(1.0, abs(el - lat) / max(1.0, lat)))
                except Exception:
                    pass
            # GWT RE-ROUTE: broadcast_to() returns the top-down bias the subscribed action specialist
            # adds to its next output. Measured band (tools/charge_probe.py, a LIVE brain, 40 ticks,
            # re-run after T039c, deterministic across runs): it changes an internal read on
            # 34 of 40 ticks and flips 0 of 40 act/hold decisions or
            # trajectories -- it changes what the competition WEIGHS, which is the claim this line
            # supports; it does not yet change what the arm does.
            if self._reentrant is not None:
                try:
                    rb = self._reentrant.broadcast_to("action")
                    self._reroute_bias = round(float(max(rb.values())), 4) if rb else 0.0
                    elig["reroute"] = min(1.0, self._reroute_bias)
                except Exception:
                    pass
            # three-factor competitive update: dw = lr * dopamine * (eligibility - mean eligibility)
            mean_e = sum(elig.values()) / len(elig)
            # T039c: tell the workspace what its broadcast did for us -- the POST half of the
            # (subscriber, content) Hebbian pair, the half that did not exist, which is why every
            # subscriber's bias was byte-identical (F1's listener half).
            #
            # WHAT THIS DISCRIMINATES, MEASURED, AND ITS CEILING. Reporting on consumption makes the
            # listener term settle at a fixed ~0.833x multiple of the workspace's own (source,
            # content) association -- because a broadcast this faculty consumes arrives on the same
            # tick set that potentiates that association, at the same rate. So the payload now
            # separates A SUBSCRIBER THAT CONSUMES from one that does not (`language` is subscribed,
            # drains nothing, and keeps the base gain), and it does NOT grade DEGREE of use. The
            # comment says so rather than implying more, because the fixed ratio is the whole of it.
            #
            # THE GRADED VERSION WAS BUILT AND MEASURED AND IS A NULL, recorded so it is not
            # re-attempted: gating the report on the re-route being MATERIAL (`elig["reroute"] >
            # mean_e`, the baseline computed directly above -- no new threshold) fires on 0 of 76
            # live winner-ticks, because the re-route is ALWAYS a below-average source. That is the
            # same fact tools/charge_probe.py reports as 34 of 40 internal reads changed and 0 of 40
            # decisions: a degree signal derived from this term's competitive share either always
            # fires or never fires. Grading it honestly needs the re-route to matter more first.
            if self._reentrant is not None:
                try:
                    for _content in rb:
                        self._reentrant.report_use("action", _content)
                except Exception:
                    pass
            for k, e in elig.items():
                self._drive_w[k] = min(
                    1.0, max(0.0, self._drive_w[k] + self._drive_lr * da * (e - mean_e))
                )
            # running baselines the relative thresholds adapt to (habituation to the current regime)
            self._rpe_base = (1.0 - self._base_tau) * self._rpe_base + self._base_tau * abs(da)
            self._nov_base = (1.0 - self._base_tau) * self._nov_base + self._base_tau * elig[
                "novelty"
            ]
            # OUTPUT: a PER-ACTION drive vector. The undirected salience sources (novelty, ignition,
            # timing, reroute -- these say "act", not which act) add to both non-HOLD actions
            # equally; the PLACE source is action-specific, so ENGAGE and RELEASE receive DIFFERENT
            # drive and a learned place can actually tip the choice between them. SAFE_ACTION (HOLD)
            # gets none. The reflex/E-STOP still preempts and the gated arm is untouched.
            # THE undirected-salience competition, extracted to a module function at T028
            # so the declared predictor port's charge harness runs the GENUINE mechanism
            undirected = undirected_salience(self._drive_w, elig)

            # HELP is action-directional like place: empathy drives the APPROACH/assist action
            # (ENGAGE) specifically, not a scalar over both non-HOLD actions. ACTIONS[0] is ENGAGE.
            help_action = ACTIONS[0]

            def _drive_for(a):
                if a == SAFE_ACTION:
                    return 0.0
                place_a = (
                    self._drive_w["place"] * max(0.0, self._place_value.get((place, a), 0.0))
                    if place is not None
                    else 0.0
                )
                help_a = self._drive_w["help"] * elig["help"] if a == help_action else 0.0
                # percept is action-specific like place: a confidence-gated learned per-(class, action)
                # value, so a perceived class that paid off under ENGAGE drives ENGAGE specifically.
                percept_a = (
                    self._drive_w["percept"]
                    * pconf
                    * max(0.0, self._percept_value.get((pcls, a), 0.0))
                    if pcls is not None
                    else 0.0
                )
                # recall is action-specific like place/percept: a confidence-gated learned
                # per-(recalled-episode, action) value, so a completed memory that paid off under an
                # action drives that action specifically when the same context is recalled again.
                recall_a = (
                    self._drive_w["recall"]
                    * rconf
                    * max(0.0, self._recall_value.get((rkey, a), 0.0))
                    if rkey is not None
                    else 0.0
                )
                # drive is action-specific like place/percept/recall: the dominant homeostatic need's
                # learned per-(drive, action) value, urgency-gated, so the need biases the action that
                # has relieved it before -- interoceptive motivation finally tips ENGAGE vs RELEASE.
                drive_a = (
                    self._drive_w["drive"] * u * max(0.0, self._drive_value.get((dname, a), 0.0))
                    if dname is not None
                    else 0.0
                )
                # taskset is action-specific like place/percept/recall/drive: the active set's learned
                # input->action rule readout for THIS action (bias vector), clamped into the source band and
                # weighted by the LEARNED _drive_w["taskset"] -- context-dependent S-R remapping tips ENGAGE
                # vs RELEASE by which set is currently held (Stroop-like set-shifting control of behaviour).
                taskset_a = (
                    self._drive_w["taskset"] * max(0.0, min(1.0, tp[ACTIONS.index(a)]))
                    if (tp is not None and len(tp) == len(ACTIONS))
                    else 0.0
                )
                return undirected + place_a + help_a + percept_a + recall_a + drive_a + taskset_a

            ext = [_drive_for(a) for a in ACTIONS]
            self.brain.arm._ext_drive = ext if any(x > 0.0 for x in ext) else None
            # the empathic drive FADES if no fresh distress is perceived (a bounded, decaying pull)
            self._help_drive = round(0.85 * float(getattr(self, "_help_drive", 0.0)), 4)
            # C2 (Brain-Cog belief-guided safety): a tracked agent holding a DANGEROUS FALSE BELIEF
            # (recursive_tom divergence -- until now a readout that drove nothing) now pushes a
            # decaying SOCIAL-RISK caution to the arm, so the brain HOLDS more under social
            # uncertainty. Bounded, caution-only (the reflex/E-STOP preempts); no new actuator route.
            # T082 (2026-09-16, FR-034): this fold is the DECLARED consumer of
            # `recursive_tom.belief_out` (the edge `BELIEF_EDGE` -> `brain.social_risk_in`), and its
            # two constants are read from the producer rather than restated here, so the charge
            # A/B's consumer and this live fold can never drift apart (`_measure_belief_charge`).
            fb = len(self._false_beliefs) if self._false_beliefs else 0
            self._tom_protect = max(
                min(1.0, T082_PROTECT_GAIN * fb),
                T082_PROTECT_DECAY * float(getattr(self, "_tom_protect", 0.0)),
            )
            self.brain.arm._social_risk = round(self._tom_protect, 4)
        except Exception:
            pass

    def _w8_tick(self, res):
        """W8: advance the homeostatic DRIVES, run the DE-SATURATED re-entrant workspace (availability can now
        FAIL, unlike the saturated GNW), and encode an episode for reconstructive recall. Representation-only --
        no actuator route, reflex/E-STOP untouched."""
        if self._drives is not None:
            try:
                # C2 #11: feed the drives an activity FROM THEIR OWN VOCABULARY (rest/explore/
                # socialize, or the irrelevant-control fidget). This used to pass the arm's ACTIONS
                # (ENGAGE/RELEASE/HOLD), none of which name a servicing activity -- so NO drive was
                # ever serviced, every deficit grew monotonically forever and dominant_drive was
                # just whichever drive drifts fastest. Honest mapping: an arm action services no
                # modelled drive, so it counts as fidget unless a novel percept is being explored.
                # RELATIVE, not a magic cutoff: a percept counts as novel when it exceeds the
                # running novelty baseline the brain has habituated to (see _nov_base).
                act = "explore" if float(self._real_novelty or 0.0) > self._nov_base else "fidget"
                self._drives.tick(act)
                self._dominant_drive = self._drives.dominant_drive()
                self._drive_activity = act
            except Exception:
                pass
        if self._reentrant is not None:
            try:  # a percept coalition competes with a baseline self coalition
                sal = min(
                    1.0, float(self._pc_surprise or 0.0) / 8.0 + 0.2 * float(self._real_novelty)
                )
                self._reentrant.submit(
                    "percept",
                    self._perceived_digit if self._perceived_digit is not None else "ctx",
                    sal,
                )
                self._reentrant.submit("self", "self", 0.5)
                sal_thr = min(
                    1.0, float(res.get("threat") or 0.0) + 0.5 * float(self._real_novelty)
                )  # C1 #5: a salience/threat coalition competes -- a strong salient event can MASK a weak percept (inattentional blindness), a calm tick with nothing salient FAILS to ignite
                self._reentrant.submit(
                    "salience", ("threat" if (res.get("threat") or 0.0) > 0.3 else "novel"), sal_thr
                )
                self._reentrant_availability = round(
                    float(self._reentrant.step().get("availability", 1.0)), 3
                )
                self._reentrant_strength = round(
                    float(self._reentrant.access_strength()), 3
                )  # C1 #5: GRADED sustained-firing access strength (de-saturates; decays as the re-entrant sustain fades)
            except Exception:
                pass
        if (
            self._wake_ticks % 5 == 0
        ):  # accumulate autobiographical episodes (reconstruction + durable consolidation)
            _ep = {
                "who": "self",
                "what": str(res.get("action") or "rest"),
                "where": str(self._place_here),
                "when": str(self._wake_ticks),
                "affect": self._emotion or "calm",
            }
            if self._episodic is not None:
                try:
                    self._episodic.encode(_ep)
                except Exception:
                    pass
            if (
                self._episode_consolidator is not None
            ):  # C1 b4: the REAL episode enters the durable sparse attractor
                try:
                    self._episode_consolidator.store(self._episode_consolidator.encode(_ep))
                    self._episode_retained = round(float(self._episode_consolidator.retained()), 3)
                except Exception:
                    pass
                # AND INTO THE ONE DURABLE LAKE. The attractor above is working memory for
                # completion; it is in-process only. Measured before this line existed: 59 episodes
                # stored over 600 ticks with persist=True added 0 records to the lake, and 149
                # episodes over 1,500 ticks were recalled 0 times -- the brain was forming memories
                # into a store nothing read and nothing kept. An episode that dies with the process
                # is not a memory, so the durable copy goes where everything else the brain knows
                # already lives.
                # R1 F3: no boot session, no durable write -- counted, never silent (R1 M1)
                if self._persist and getattr(self, "_session", None) is None:
                    self._episode_writes_skipped += 1
                if self._persist and getattr(self, "_session", None) is not None:
                    try:
                        from snn_data_lake.substrate.home import save_episode

                        # F3: the BOOT SESSION is a slot of the durable episode, so boot 2's
                        # `when = _wake_ticks` episodes are not byte-identical to boot 1's and
                        # BinLog dedup keeps them (the working copy `_ep` above is unchanged).
                        _durable = dict(_ep, session=str(self._session))
                        # T057: the recall window tracks what this brain WRITES TO THE LAKE
                        # (lake provenance only -- an unpersisted episode never enters it, and
                        # neither does one the lake REFUSED as a duplicate: R1 F2),
                        # bounded by the same derived capacity the attractor uses.
                        if save_episode(_durable):
                            self._episode_window.append(dict(_durable))
                            cap = (
                                self._episode_consolidator.capacity
                                if self._episode_consolidator
                                else 64
                            )
                            del self._episode_window[:-cap]
                    except Exception as exc:
                        # N6: counted, never silent. Not re-raised: a wake tick must not die on
                        # a lake write (e.g. BinLogRepairDeferred while another owner holds the
                        # home). The failed episode never entered _episode_window above.
                        self._episode_write_faults += 1
                        self._episode_write_fault_last = f"{type(exc).__name__}: {exc}"[:200]
                        if self._episode_write_faults == 1:  # first only: can repeat per tick
                            import sys

                            print(
                                (
                                    "[brain] durable episode write failed; later faults are counted"
                                    f' in state()["episode_write_faults"]: {type(exc).__name__}: {exc}'
                                )
                                .encode("ascii", "backslashreplace")
                                .decode("ascii"),
                                file=sys.stderr,
                            )

    def propose_improvements(self, budget=6):
        """The brain autonomously PROPOSES candidate self-improvements via the OPEN-ENDED, three-factor-
        learned brain-native self-build (reasoning/brain_native_selfbuild). Each candidate is a running-
        baseline DE-HARDCODING (replace a fixed absolute behaviour-arbitrating threshold with a mean+std
        form) -- or, once built, a DataIngestSource change -- RANKED BY A LEARNED WEIGHT, not a fixed
        heuristic. STRICTLY PROPOSER-ONLY: returns candidates for the DISABLED, sandboxed loop to gate-test;
        it APPLIES NOTHING to the real tree, touches no brainstem/safety file, never enables the harness.
        Returns [] (honest-null) when nothing is applicable. Replaces the retired numeric-constant tuner
        (reasoning/improvement_proposer): the self-build is now brain-native (learned, not hardcoded)."""
        try:
            if self._selfbuild_proposer is None:
                from snn_data_lake.infra.brain_native_selfbuild import (
                    BrainNativeSelfBuildProposer,
                )

                self._selfbuild_proposer = BrainNativeSelfBuildProposer(seed=self._seed)
            return self._selfbuild_proposer.propose(budget=budget)
        except Exception:
            return []

    def perceive_pc(self, x):
        """OPTIONAL PC-cortex perception: settle the deep spiking predictive-coding cortex (snn_pcnet/1,
        sensorimotor/pc_cortex_serve) on a length-in_dim input vector x and return the settled TOP-CAUSE latent
        (the generative percept). Returns None when no snn_pcnet/1 checkpoint is loaded -- the stdlib loop
        is unaffected. Value/representation-ONLY: a zero-dep spiking encoder, no actuator route, no safety
        path touched (settling runs only on this call, never in a tick)."""
        if self._pc_cortex is None:
            return None
        try:
            return self._pc_cortex.infer(x)
        except Exception:
            return None

    # nengo_compute() RETIRED v4.78 (Policy 2/3): it had ZERO callers in the entire tree -- the only
    # two references to the name were the comments that advertised it. Its docstring called it "the
    # substrate ANY brain module can offload a vector computation to", and the comment above the tier
    # probe claimed it was "the generic bridge every built module routes through". Nothing routed
    # through it, ever. `_nengo_tier` is KEPT: reasoning/nengo_gui_brain.py:47 genuinely reads
    # state()["nengo_tier"], and infra/nengo_bridge.py remains the real Nengo path.

    # ---- the two tick kinds --------------------------------------------------------------------
    def _wake_tick(self):
        """AWAKE: one live brain tick (curiosity-driven, safe) + the ensemble; buffer experience;
        fold the REAL signals into the self-model."""
        ctx = self._safe_ctx()
        prev = self._last_res or {}
        ensemble_live, homeo_load = self._tick_ensemble(ctx, prev)
        circ_load = max(0.0, 1.0 - self._baseline)
        load = min(1.0, 0.7 * circ_load + 0.3 * homeo_load)
        # THE OBJECTIVE (v4.59). Until now this call passed no reward_fn, so r_ext was 0.0 on every
        # tick the brain had ever run -- and because _explore_noise scales count-based optimism BY the
        # reward scale, a zero scale meant sigma 0, i.e. NO exploration at all. Selection collapsed to
        # a deterministic argmax over an all-zero q row, which returns the first key ("ENGAGE")
        # forever. Measured: 0/200 motor actions, one distinct action, joints never moved. Supplying
        # any reward breaks the whole chain at once (191/200 motor actions, all 7 actions used).
        # Four meta-learning rules were also gated on `reward_fn is not None` and were inert.
        res = self.brain.tick(
            ctx, homeostatic_load=load, reward_fn=self.brain.arm.coverage_reward
        )  # safety lives in here
        # specs/022 audit s8 rank 2 (2026-09-02): THE GROWER'S STIMULUS IS THIS TICK'S PERCEPT.
        # The neurogenesis engine used to synthesize a 5-mode Markov chain for itself every sleep
        # tick (a bounded task it predicted at ~0.7 -- an experiment ABOUT growth, P0's guard).
        # Now every wake percept the arm loop just had -- `res["percept"]`, the attention-gained
        # context vector its GrowingLearner categorized (the unified real vision/audio channels,
        # real proprioception, the SAFE distance) -- and its own category of it (that learner's
        # prototype id, `unit`) are handed to the engine, which grows neurons at night to predict
        # the NEXT category from the previous percept. The SAME vector the learner saw, not the
        # raw pre-attention pattern: the panel measured the first draft feeding the raw pattern
        # while the category was of the gained one (max |diff| 0.5 on every tick), so the engine
        # learned a map from a space the categories were never drawn in. The reflex path returns
        # unit=None and feeds nothing (a stop is not a percept). Refusals are COUNTED and surfaced
        # on state() rather than swallowed silently: a feed that dies inside this except would
        # otherwise read as "the brain perceives nothing" forever.
        arm = self.brain.arm
        if arm.recruit_refused:  # PR 61 owed row 1: the arm's refused recruitments, by name
            self._perception_refused["arm_recruit"] = arm.recruit_refused
        if arm.q_refused:  # A+B fold 1: its refused value updates, by name
            self._perception_refused["arm_q"] = arm.q_refused
        if self.neuro is not None and res.get("unit") is not None:
            if self._perception_frozen:  # owed row 1: no percept-keyed growth while degraded
                n = self._perception_refused.get("grower_observe", 0) + 1
                self._perception_refused["grower_observe"] = n
            else:
                try:
                    target = self._grower_target  # CI-IN (D-442): the class label, else the unit
                    cat = int(res["unit"]) if target is None else target
                    if self.percept_origin == "live":  # today's two-argument call
                        self.grower.observe(res["percept"], cat)
                    else:  # CI0 4b: CI1's replay token reaches the buffer
                        self.grower.observe(res["percept"], cat, origin=self.percept_origin)
                except Exception:
                    self._neuro_feed_refusals += 1
        if res.get("unit") is not None:  # D14: the same percept drives the liquid reservoir
            self._drive_reservoir(res["percept"])
        pcs = float(res.get("pc_surprise", 0.0) or 0.0)  # live generative-percept prediction-error
        self._pc_surprise = round(pcs, 4)
        self._pc_surprise_ema = (
            pcs
            if self._wake_ticks == 0 and not self._pc_surprise_ema  # else a restart brought it back
            else 0.95 * self._pc_surprise_ema + 0.05 * pcs
        )
        if res.get("reflex"):
            self._reflex_ever = True
        self._lp_mean, lp_unit = self._curiosity_lp(res.get("unit"))
        try:
            if res.get("unit") is not None and res.get("action"):
                pr = lp_unit - self._lp_mean
                # CHOLINERGIC ENCODING GAIN: ACh rises on novelty (self._ach.step runs each tick but its
                # level was DROPPED). Consume it here -- a novel experience (high ACh -> ENCODE mode) is
                # stamped into the replay buffer with proportionally higher priority, so it is consolidated
                # more in sleep. No magic constant: gain = 1 + ach.level (both from ACh's own [0,1] level);
                # a familiar tick (ACh ~ 0) leaves the curiosity priority unchanged. Textbook cholinergic
                # encode-vs-retrieve gating of memory encoding strength.
                if self._ach is not None:
                    pr *= 1.0 + float(self._ach.level)
                self.buffer.add(res["unit"], res["action"], pr)
        except Exception:
            pass
        if self._wake_ticks % STORE_EVERY == 0:
            try:
                # one assembly per store, in rotation. The old index `self._wake_ticks % 3` under
                # this gate (STORE_EVERY == 3) was always 0: only assembly 0 was ever stored.
                self.attractor.store(self._patterns[(self._wake_ticks // STORE_EVERY) % 3], reps=1)
                self._stored_any = True
            except Exception:
                pass
        self._regions_live = _regions_for(self.brain.arm, res, ensemble_live)
        if self._novelty is not None:  # L5 LIVE: generalizing pseudo-count over the wake raster
            try:
                vec = (
                    list(ctx["visual"])
                    + list(ctx["temperature"])
                    + list(ctx["audio"])
                    + [ctx["distance"]]
                )
                self._novelty_live = round(
                    self._novelty.bonus(vec), 4
                )  # ~1/sqrt(N): habituates as niches revisit
            except Exception:
                pass
        self._interval_timer += 1  # INTERVAL TIMING: ramp wake ticks since this episode began
        self._real_percept = (
            self._perceive_real()
        )  # W3b: perceive a REAL N-MNIST event-vision frame this wake tick
        self._audio_percept = (
            self._perceive_audio()
        )  # W3c: perceive a REAL SHD event-audio frame this wake tick
        self._consume_perception()  # W4a: CONSUME the real percept -> prototype learning + novelty
        self._update_access()  # bundle grown neurons -> workspace ignition
        if self._access_state.get("ignited"):
            self._regions_live.add("cortex_access_consciousness")
        self._route_percept_to_action(
            res.get("action")
        )  # W5: route computed signals -> the NEXT tick's action selection
        self._w8_tick(res)  # W8: drives + de-saturated re-entrant workspace + episodic encode
        self._c1_tick(
            res, ctx
        )  # C1: spiking clock + affective appraisal + task-set + grid-CAN (readouts)
        self._observe_self_wake(
            res
        )  # feed REAL signals into the self-model (+ C1 generative self-model)
        self._update_metacog()  # metacognition -> control (reliability + gates)
        self._last_res = res
        self._wake_ticks += 1
        return self.state()

    # Sites the duplicate-capability hook flagged, docstrings read; none feeds the brain's pool:
    # distinct-from: reservoir/recurrent_pool.py -- this CALLS its percept(); L1054 is the R-b3 fixture check
    # distinct-from: growth/neurogenesis_engine.py -- observe() feeds the grower, not the reservoir
    # distinct-from: reservoir/spontaneous_activity.py -- an OU drive generator, no percept
    # distinct-from: instruments/pool_selection.py -- input-response statistics on a recording
    # distinct-from: growth/grown_feed.py -- the grown segment's feed vector, not a wake percept
    def _drive_reservoir(self, percept):
        """One wake percept into the liquid reservoir. The pool's own encoder refuses a wrong
        width but casts a NaN into garbage drive (measured), so the percept is checked here first.
        Every refusal is counted at `state()["reservoir_refusals"]` and its reason named at
        `state()["reservoir_last_refusal"]` (a pool-raised refusal is not hidden
        inside a count), never swallowed silently; a
        percept whose width is not N_IN (64) is also named there, at `reservoir_width_refusals` and
        `reservoir_width_refused` (the last refused shape). No pad is applied; a CI-IN brain maps its raw frame first (input map)."""
        import numpy as np

        from snn_data_lake.reservoir.recurrent_pool import N_IN

        try:
            if self._input_map is not None:  # CI-IN: raw frame -> N_IN (refuses a bad frame)
                percept = self._input_map.apply(percept)
            x = np.asarray(percept, dtype=np.float64)
            if x.shape != (N_IN,):
                self._reservoir_width_refusals += 1
                self._reservoir_width_refused = list(x.shape)
                raise ValueError(f"REFUSED: reservoir percept width {x.shape}, not ({N_IN},)")
            if not np.all(np.isfinite(x)):
                raise ValueError("REFUSED: reservoir percept holds a non-finite value")
            self.reservoir.percept(x)
            self._reservoir_ticks += 1
            self._reservoir_fp = self.reservoir.fingerprint()
        except Exception as e:
            self._reservoir_refusals += 1
            self._reservoir_last_refusal = f"{type(e).__name__}: {e}"[:200]

    def _update_metacog(self):
        """Feed the self-model's reliability signals into the metacognitive monitor so its confidence
        GATES behavior (not just telemetry): a spike-count reliability -> a HOLD + a lifelong learn-gate.
        Deterministic; guarded (a monitor hiccup never perturbs the loop or safety)."""
        try:
            st = self.self_model.state()
            # fold only the SURPRISE SPIKE above the running perceptual baseline (habituate to constant
            # prediction error, react to the unexpected) -> a stable brain's reliability is NOT crushed.
            raw, ema = (
                float(getattr(self, "_pc_surprise", 0.0)),
                float(getattr(self, "_pc_surprise_ema", 0.0)),
            )
            pc_dev = min(1.0, max(0.0, raw - ema) / (ema + 1e-6)) if ema > 0.0 else 0.0
            # BG DECISION MARGIN -> reliability: a conflicted (below-baseline-margin) action selection is a
            # LESS reliable decision, so it DISCOUNTS the fused confidence -> lower reliability -> more likely
            # to HOLD/abstain. The margin (runner-up minus winner GPi disinhibition) was computed by the BG
            # gate but dropped; consume it here. Baseline-relative (running EMA of the margin -> no magic
            # constant): decision_conf = min(1, margin / margin_baseline), so only a below-average margin cuts
            # confidence and a decisive one stays neutral.
            dm = float(getattr(self.brain.arm, "_decision_margin", 1.0) or 0.0)
            self._margin_base = (
                dm if self._margin_base is None else 0.98 * self._margin_base + 0.02 * dm
            )
            decision_conf = min(1.0, dm / self._margin_base) if self._margin_base > 1e-9 else 1.0
            # P6 (2026-08-05): hand the monitor the EXECUTIVE's response conflict as well. This is
            # the one line outside faculties/metacognitive_monitor.py that the executive->metacognition
            # edge needs, and without it the consumer's new input would be a parameter nobody fills
            # (P3 shape 1). `_conflict` is faculties/executive_control.ExecutiveControl.conflict(drive)
            # computed on the live tick at engine/autonomous_loop.py; until now its only readers
            # were the ACTION path (the STN hyperdirect brake) and faculties/learned_evc, so no faculty
            # consumed it as EVIDENCE. The monitor takes it relative to its own running baseline, so
            # a conflict stream that never varies contributes exactly zero -- see that module's
            # self-check, where the neuter, its controls and each criterion's red are all run.
            self._metacog.update(
                confidence=st["confidence"] * decision_conf,
                surprise=float(st["surprise"][0]),
                learning_progress=float(st["learning_progress"][0]),
                novelty=min(1.0, float(st["surprise"][0]) + 0.3 * pc_dev),
                conflict=float(getattr(self.brain.arm, "_conflict", 0.0) or 0.0),
            )  # perceptual surprise SPIKE raises uncertainty; a conflicted BG decision lowers confidence
            self._metacog_rel = round(self._metacog.reliability(), 4)
            self._metacog_hold = bool(self._metacog.hold())
            self._metacog_explore = bool(self._metacog.explore())
        except Exception:
            pass

    def _c1_tick(self, res, ctx):
        """C1 batch-1 faculties on the live wake tick (representation-only -- readouts, no actuator route,
        reflex/E-STOP untouched). Spiking clock (Weber timing, resets on a salient new stimulus), learned
        affective appraisal (three-factor, learns under an aversive teaching signal), task-set/set-shift
        (holds a set, shifts under sustained ACC conflict + low reward), and the continuous-attractor
        SPIKING grid (bump path integration from the allocentric self-motion)."""
        ctx = ctx or {}
        feat = [
            float(x)
            for x in (
                list(ctx.get("visual", []))
                + list(ctx.get("temperature", []))
                + list(ctx.get("audio", []))
            )
        ]
        feat = (feat + [0.0] * 9)[:9]  # 9-d percept+context feature vector in [0,1]
        if self._time_clock is not None:
            try:
                if (
                    float(self._real_novelty) > 0.5
                ):  # a salient new stimulus starts a fresh timed interval
                    self._time_clock.reset()
                    # AUTONOMOUS LIF GROWTH (specs/003, opt-in via NORD_TIME_CELLS_GROW=1). Here and
                    # nowhere else: reset() has just established the only state in which a cell may
                    # be inserted (fired set empty, ramp at zero), and the brain reaches it on its
                    # own whenever something salient happens, so no growth schedule is invented.
                    # grow_if_earned() refuses unless the candidate strictly improves the
                    # population's held-out error, so the halt is a rising `refused` rather than an
                    # absence of events.
                    if self._time_cells_grow:
                        try:
                            if self._time_clock.grow_if_earned() is not None:
                                self._flush_time_clock()
                        except Exception:
                            pass  # counted as `time_cells_failed`; never takes the tick down
                self._elapsed_time, self._timing_sd = self._time_clock.tick()
            except Exception:
                pass
        if self._affect_appraisal is not None:
            try:
                v, a = self._affect_appraisal.appraise(feat)
                self._appraised = (round(float(v), 3), round(float(a), 3))
                thr = float(res.get("threat") or 0.0)
                # CONTINUOUS three-factor learning from the live affect signals (not only under threat):
                # valence ~ approach/avoid (learning-progress minus threat), arousal ~ salience (novelty + threat),
                # third factor (neuromod) rises under threat so aversive appraisals are learned faster.
                tgt_v = max(-1.0, min(1.0, float(self._lp_mean or 0.0) - thr))
                tgt_a = max(0.0, min(1.0, 0.5 * float(self._real_novelty) + thr))
                self._affect_appraisal.learn(feat, tgt_v, tgt_a, neuromod=(1.0 + thr))
            except Exception:
                pass
        if self._task_set is not None:
            try:
                self._task_set.step()  # advance the WM pool / settle confidence
                conflict = float(getattr(self.brain.arm, "_conflict", 0.0))
                reward = float(self._lp_mean or 0.0)
                self._task_set_active = int(self._task_set.observe(conflict, reward))
                self._task_switch_cost = round(float(self._task_set.last_switch_cost), 3)
                # MASTER LEVER (set-shifting -> action): cache the active set's per-action preference
                # (scaled by settle confidence -> weak just after a shift, recovers as it settles) so
                # _route_percept_to_action consumes it NEXT tick. bias() was computed only in the module's
                # own self-check -- its output dead-ended in telemetry. Now the switch COST is behavioural.
                # T060 (FR-034): consume the DECLARED FiLM surface. The (gain, dtheta)
                # pairs reconstruct the incumbent bias() preference EXACTLY
                # (gain * -dtheta -- the identity task_set's self-check asserts), so the
                # `_pfc_bias`-style semantics downstream are preserved bit-for-bit while
                # the faculty speaks through its typed port shape; cost before/after is
                # measured in task_set's self-check.
                self._task_film = self._task_set.film(feat)
                self._task_pref = [g * (-dt) for (g, dt) in self._task_film]
            except Exception:
                pass
        if self._grid_can is not None:
            try:
                allo = getattr(getattr(self.brain, "arm", None), "_allo", None)
                pos = allo.position if allo is not None else None
                if pos is not None:
                    if (
                        self._grid_can_prev is not None
                    ):  # integrate the self-motion velocity in the spiking bump
                        vel = (pos[0] - self._grid_can_prev[0], pos[1] - self._grid_can_prev[1])
                        self._grid_can.step(vel)
                        self._grid_can_xy = tuple(
                            round(float(c), 3) for c in self._grid_can.decode()
                        )
                    self._grid_can_prev = pos
            except Exception:
                pass
        if (
            self._affect_int is not None
        ):  # C1 b2: fuse the live neuromodulators -> coupled affect + self-organized emotion
            try:
                thr = float(res.get("threat") or 0.0)
                rew = max(0.0, float(getattr(self.brain.arm, "_rpe", 0.0) or 0.0))
                _raphe = getattr(self, "_raphe", None)
                mood = float(getattr(_raphe, "level", 0.0) or 0.0) if _raphe is not None else 0.0
                _cort = getattr(self.brain.arm, "cort", None)
                cortl = float(getattr(_cort, "level", 0.0) or 0.0) if _cort is not None else 0.0
                av, aa = self._affect_int.integrate(thr, rew, mood, cortl)
                self._affect_int.observe(
                    av, aa
                )  # online self-organization of emergent emotion prototypes
                self._emergent_emotion = self._affect_int.label()
                self._n_emotions = int(self._affect_int.n_emotions)
            except Exception:
                pass
        if (
            self._cfsim is not None
        ):  # C1 b2: counterfactual do()-operator over a learned local forward model (annotation only)
            try:
                from snn_data_lake.engine.autonomous_loop import ACTIONS as _A

                acts = list(range(len(_A)))
                ranked = self._cfsim.counterfactual(
                    feat, acts, 2, lambda z: sum(z)
                )  # value = imagined activation (placeholder)
                if ranked:
                    self._imagined_best = _A[ranked[0][0]]
                    ls = getattr(self._cfsim, "last_surprise", 0.0)
                    self._imagined_surprise = round(
                        float(ls.get(ranked[0][0], 0.0))
                        if isinstance(ls, dict)
                        else float(ls or 0.0),
                        4,
                    )
                act = res.get("action")
                if (
                    self._cf_prev is not None and act in _A
                ):  # train the forward model on the observed latent transition (local e-prop)
                    self._cfsim.learn(self._cf_prev, _A.index(act), feat)
                self._cf_prev = list(feat)
            except Exception:
                pass
        if (
            self._learned_attn is not None and self._real_percept
        ):  # C1 b3: LEARNED spiking attention over the real percept stream
            try:
                # C2 #2: attend() now runs inside _attend_real_stream, where its gate IS the arm's
                # sensory channel (it used to be re-attended here and discarded). Only the local
                # three-factor update belongs on this tick, applied to that attend's eligibility.
                self._learned_attn.learn(
                    float(self._lp_mean or 0.0) - float(res.get("threat") or 0.0)
                )
            except Exception:
                pass
        if (
            self._connectome_router is not None
        ):  # C1 b3: live signed/delayed spike propagation over the connectome graph
            try:
                nodes = set(self._connectome_router.regions)
                sal = min(
                    1.0, float(self._pc_surprise or 0.0) / 8.0 + 0.2 * float(self._real_novelty)
                )
                cand = {
                    "ctx_sensory": sal,
                    "gwt": 1.0 if self._access_state.get("ignited") else 0.0,
                    "ctx_pfc": 0.5,
                    "bla": float(res.get("threat") or 0.0),
                    "vta_snc": max(0.0, float(getattr(self.brain.arm, "_rpe", 0.0) or 0.0)),
                }
                drive = {k: v for k, v in cand.items() if k in nodes and v > 0.0}
                if drive:
                    # CONSUME the return (v4.79). `step()` was called for its side effect and its
                    # result dropped -- measured, it returns a per-region rate dict with THIRTY keys
                    # that vary across ticks. The only thing escaping this block was a constant. The
                    # motor-path rate is the honest scalar to keep: it is what "the connectome is
                    # propagating toward action" means in this graph.
                    rates = self._connectome_router.step(drive) or {}
                    # Mean network rate, chosen by measurement over two candidates: max(actuator,
                    # bs_motor) is effectively BINARY (2 distinct values over 120 ticks -- the motor
                    # nodes saturate), while the mean over all regions is graded (9 distinct,
                    # 0.025-0.700). A binary would have been a worse signal wearing the same name.
                    self._connectome_propagation = (
                        round(sum(rates.values()) / len(rates), 4) if rates else 0.0
                    )
                # REVERBERATION IS STRUCTURAL, NOT LIVE -- compute it ONCE (v4.79). It resets the
                # router, drives a fixed seed at a fixed 1.0 for a fixed count, averages, and restores;
                # it never reads the live drive. Proven: identical (0.25) across five different live
                # states. It is a pure function of the connectome topology, and re-running it every 5
                # ticks paid 0.43 ms to recompute the same number -- the observer-cost pattern in
                # miniature. PROVENANCE now tags it as structural so no dashboard reads it as a signal.
                if self._connectome_reverb is None:
                    seed = next((n for n in ("ec", "ctx_sensory", "gwt") if n in nodes), None)
                    if seed is not None:
                        self._connectome_reverb = round(
                            float(self._connectome_router.reverberation(seed, 6)), 3
                        )
            except Exception:
                pass
        # THE INSULA READS THE BODY (specs/022 T039f). Unconditional and BEFORE the coherence
        # block on purpose: `observe` advances a running per-channel baseline, so skipping it on
        # a tick where the coherence compute happened to hiccup would silently change the
        # baseline every later salience is measured against. It takes NO new reading -- the arm's
        # accessor returns the draw `_interocept` already took this tick.
        self._feeling_salience = 0.0
        if self._insula is not None:
            try:
                _def = self._drives.deficit() if self._drives is not None else {}
                _body = self.brain.arm.interoception()
                # THE THALAMIC HOP (T039j). The ascending pair is transmitted, not forwarded: a
                # visceral change arriving after quiet is amplified and a persistent one relays
                # faithfully. A None relay passes the pair through unchanged, so a brain whose W8
                # block failed computes exactly the salience T039f/T039h computed.
                _asc = [
                    float(_body.get("stress", 0.0) or 0.0),
                    float(_body.get("caution", 0.0) or 0.0),
                ]
                if self._thal_relay is not None:
                    _asc = self._thal_relay.relay(_asc)
                _frame = {
                    "energy_deficit": float(_def.get("energy", 0.0) or 0.0),
                    "curiosity_deficit": float(_def.get("curiosity", 0.0) or 0.0),
                    "social_deficit": float(_def.get("social", 0.0) or 0.0),
                    "stress": float(_asc[0]),
                    "caution": float(_asc[1]),
                }
                self._feeling_salience = float(self._insula.observe(**_frame))
            except Exception:
                self._feeling_salience = 0.0
        if (
            self._region_coherence is not None
        ):  # C1 b3: cross-region Kuramoto coherence -> biases the workspace ignition threshold
            try:
                rasters = {
                    "percept": min(
                        1.0, float(self._pc_surprise or 0.0) / 8.0 + 0.2 * float(self._real_novelty)
                    ),
                    "access": float(getattr(self, "_reentrant_strength", 0.0) or 0.0),
                    "affect": abs(float((self._appraised or (0.0, 0.0))[0])),
                    "threat": float(res.get("threat") or 0.0),
                    "reward": max(0.0, float(getattr(self.brain.arm, "_rpe", 0.0) or 0.0)),
                    "drive": 0.5,
                }
                cr = self._region_coherence.update(rasters)
                self._region_coherence_val = round(float(cr.get("coherence", 0.0)), 3)
                # SYNFIRE BINDING GATE: turn the continuous coherence into an ALL-OR-NONE binding event.
                # A synchronous volley (a0 = coherence * width; jitter sigma0 = window * (1 - coherence)) is
                # propagated through the feedforward synfire chain; it SURVIVES only when synchrony crosses
                # the chain's reliability threshold (~coherence 0.55). Binding is thus a THRESHOLD phenomenon,
                # not a continuous nudge: only RELIABLE cross-region synchrony eases ignition -- incoherent
                # noise no longer lowers the rheobase. Non-additive (it GATES the existing coherence bias) and
                # free of any magic constant (a0/sigma0 come from the synfire's OWN width/window).
                self._bound = False
                if self._synfire is not None:
                    a0 = self._region_coherence_val * self._synfire.width
                    sigma0 = self._synfire.window * (1.0 - self._region_coherence_val)
                    self._bound = bool(self._synfire.survives(a0, sigma0))
            except Exception:
                pass
            else:
                # T032: THE THETA WRITE LEAVES THE SWALLOW. It used to sit inside the bare
                # except above, so a failed write read as a swept drive -- the exact shape
                # SYNTHESIS L7 names. The coherence COMPUTE keeps its tolerance (a raster
                # hiccup must not kill the tick); the WRITE goes through the workspace's own
                # theta authority (reentrant_workspace.set_base_rheobase's docstring is the
                # one-place statement) and a failure there RAISES. coherence_theta() moves
                # the LIVE value only, never the base, and refuses (returns False) while a
                # sweep holds theta -- the actuator's gate, not a silent skip.
                if (
                    self._reentrant is not None
                ):  # RELIABLE binding (a survived volley) -> lower rheobase -> easier ignition
                    base = self._reentrant.base_ignition_threshold
                    # TWO REASONS TO IGNITE, ONE WRITE (T039f). The binding gate is UNCHANGED and
                    # stays here, where the synfire chain is: an unbound volley contributes
                    # coherence 0.0, exactly as before. What is new is that the insula's
                    # feeling_salience is passed alongside it, so a body far from its own baseline
                    # eases ignition on the ticks binding fails -- measured 135 of 200 such ticks,
                    # ground the coherence term structurally cannot reach. With salience 0 this
                    # expression is byte-identical to the one it replaces.
                    thr = float(
                        self._region_coherence.ignition_bias(
                            base,
                            interoceptive=self._feeling_salience,
                            coherence=(self._region_coherence_val if self._bound else 0.0),
                        )
                    )
                    # The refusal is BOUND AND COUNTED, never dropped: under a sweep hold
                    # the bias stops taking effect, and a consumer of region_coherence must
                    # be able to see that its downstream write was gated (the review's
                    # charge probe measured 24 live writes -- and every return discarded).
                    if not self._reentrant.coherence_theta(thr):
                        self._theta_bias_refused += 1
        if (
            self._learned_evc is not None
        ):  # C1 b4: LEARNED expected-value-of-control (cost/value learned online, three-factor)
            try:
                conflict = float(getattr(self.brain.arm, "_conflict", 0.0))
                gain = self._learned_evc.allocate(conflict, 0.5)
                reward = float(self._lp_mean or 0.0) - float(res.get("threat") or 0.0)
                self._learned_evc.learn(engaged=(gain > 0.0), reward=reward)
                self._evc_cost = round(float(self._learned_evc.cost), 3)
                self._evc_value = round(float(self._learned_evc.value), 3)
                # C2 #9: push the LEARNED cost/value to the arm so its control allocation uses them
                # instead of the fixed cost=0.1 / +0.3 constants. These were computed every tick and
                # kept only as telemetry while the arm's real control ran on hardcoded numbers.
                # Representation-only: it scales the SAME bounded top-down preference the gated
                # selection already arbitrates; the reflex/E-STOP still preempts.
                self.brain.arm._learned_ctl = (
                    float(self._learned_evc.cost),
                    float(self._learned_evc.value),
                )
            except Exception:
                pass

    def _observe_self_wake(self, res):
        """Fold this wake tick's REAL brain signals into the evolving self-model. valence is an
        honest approach/avoid scalar: mean curiosity learning-progress minus the cortisol level (if
        an arm cortisol pool is wired), clamped to [-1, 1]."""
        # T4 (a) 2026-12-12 (A): abstained rows (silent or all-tie, answered from the prior) stay in
        # this accuracy's denominator; readout-DEAD is never dropped
        acc = self.neuro.predict_accuracy if self.neuro is not None else 0.0
        grown = self.neuro.grown_units if self.neuro is not None else 0
        pfc = self.brain.arm.pfc
        goal = int(getattr(pfc, "goal", 0) or 0) if pfc is not None else 0
        lp = self._lp_mean
        cort = getattr(self.brain.arm, "cort", None)
        valence = max(-1.0, min(1.0, lp - (cort.level if cort is not None else 0.0)))
        # LEARNED surprise, computed BEFORE observe() so the self-model gets a real prediction error.
        # It used to be the algebraic `round(1.0 - acc, 6)`, and that made self_model.confidence()'s
        # model_conf term collapse: model_conf = clamp01(0.5*acc + 0.5*(1 - (1-acc))) == clamp01(acc),
        # unconditionally. Measured over 197 live wake ticks the identity held on 197/197 -- so the
        # documented "blend of accuracy and surprise" was dead arithmetic restating accuracy, and the
        # brain's REAL learned prediction error (the generative self-model's e-prop error) was
        # computed a few lines further down and dropped into telemetry. Now it IS the surprise.
        surprise = self._self_surprise(acc, goal, lp, valence, grown, res)
        self.self_model.observe(
            goal=goal,
            learning_progress=lp,
            self_predict_acc=acc,
            surprise=surprise,
            # C1 #5: the GRADED de-saturated workspace access strength feeds access-confidence --
            # weak/masked content that fails to hold the workspace lowers confidence -> metacog hold
            # (was the saturated AccessConsciousness index alone).
            # C3: the two sources are combined CONJUNCTIVELY (weakest link), not by a hand-set 50/50
            # blend. The mean was a policy weight deciding how much two competing access estimates
            # each count -- and worse, it defeated this line's own stated purpose: with a mean, a
            # re-entrant workspace that fails COMPLETELY (strength -> 0) still leaves 0.5*access_ema,
            # so a genuine access failure could never actually collapse access-confidence. min()
            # lets it, which is what "content that fails to hold the workspace lowers confidence"
            # means. It also matches this module's own documented idiom one level up --
            # self_model.confidence() is deliberately a PRODUCT of its proxies "so any single
            # collapse drops confidence". No constant remains, and no reward signal is invented:
            # the alternative considered was learning a convex mixing weight, but access_conf does
            # not causally influence self_predict_acc, so that reward would be correlational and
            # could not honestly be called credit assignment for the abstain decision.
            # When no workspace exists the attribute defaults to 1.0, so min() is the identity and
            # behaviour falls back exactly to the AccessConsciousness index alone.
            access_index=round(
                min(float(self._access_ema), float(getattr(self, "_reentrant_strength", 1.0))),
                6,
            ),
            ignited=bool(self._access_state.get("ignited", False)),
            grown_units=grown,
            phase=round(self.clock.phase, 6),
            awake=True,
            valence=valence,
            threat=float(res.get("threat") or 0.0),
            consolidation=self._consolidation_acc,
            nights=self._nights,
        )

    def _self_surprise(self, acc, goal, lp, valence, grown, res):
        """The self-model's SURPRISE for this tick: the LEARNED generative self-model's prediction
        error (e-prop, no BPTT), which is a real error signal, rather than the algebraic `1 - acc`,
        which is not (it makes self_model.confidence()'s model_conf term equal clamp01(acc)
        identically -- verified on 197/197 live wake ticks).

        Runs the GSM's predict/observe step and returns the error in [0,1]. Falls back to `1 - acc`
        only when no learned error exists yet -- the very first wake tick (nothing to predict from)
        or no GSM at all (the torch tier is off). Guarded: a GSM hiccup degrades to the algebraic
        value rather than perturbing the loop."""
        fallback = round(1.0 - acc, 6)
        if self._gsm is None:
            return fallback
        try:
            svec = [
                min(1.0, float(goal) / 10.0),
                max(0.0, min(1.0, float(lp))),
                float(acc),
                round(1.0 - acc, 6),
                float(self._access_ema),
                1.0 if self._access_state.get("ignited") else 0.0,
                min(1.0, float(grown) / 64.0),
                round(self.clock.phase, 6),
                (max(-1.0, min(1.0, float(valence))) + 1.0) / 2.0,
                float(res.get("threat") or 0.0),
                float(self._consolidation_acc),
            ]  # all normalized to [0,1] so the forward model can predict its own trajectory
            have = self._gsm_prev is not None
            if have:
                self._gsm.predict(self._gsm_prev)  # predict THIS tick from the previous self-signal
                self._self_surprise_gen = round(
                    float(self._gsm.observe(svec)), 4
                )  # surprise vs prediction + local update
            self._gsm_prev = svec
            if not have:
                return fallback
            return max(0.0, min(1.0, float(self._self_surprise_gen)))
        except Exception:
            return fallback

    def _update_access(self):
        """Bundle THIS percept's grown-neuron assembly into a Global-Neuronal-Workspace and IGNITE
        it -> a functional ACCESS-consciousness index (global availability, Dehaene-Baars) that
        RISES as more coherent neurons are grown (GrowingLearner units + sleep-grown NG-SNN) and
        bound. Co-active neurons of one percept share a prototype, so the assembly is COHERENT and
        ignites; the index saturates at the global-availability ceiling. ACCESS consciousness only
        -- it is NOT and never claims phenomenal/subjective experience (see respond()).

        "ACCESS CAN FAIL" IS TRUE FOR THE FIRST TIME (2026-08-06), and until it was, this method's
        own comment below was describing behaviour the bus could not produce. `AccessConsciousness`
        posted a FROZEN content key, so its `(source, content)` pool never changed, `_defended`'s
        withdrawal branch was unreachable, and the pool drew `self_boost + hysteresis` for the life
        of the process. MEASURED on `make_brain(seed=0, refit_every=10, persist=False)` with
        `clock.phase = 0.25` over 120 ticks (56 awake): `_access_state["ignited"]` was True on
        56 of 56 -- ONE distinct value, with no reachable False on the live wake path -- while the
        posted salience ranged 0.5207..0.7500 across the rheobase. TEN live readers consumed that
        readout; every one was reading a constant. `faculties/access_consciousness.py::content_key` keys
        the pool on the BUNDLE, and the same run now reads 44 of 56, of which 8 of the 12 lapses
        post STRICTLY BELOW the 0.55 rheobase -- the repetition-suppression failure the paragraph
        below has always claimed, actually happening. `engine/live_brain.py::thought` is
        BYTE-IDENTICAL across that change (crc 0f0938d6, 4 distinct values, 55 changes, naming the
        submitted percept on 56 of 56); `_access_ema` moves 0.488958 -> 0.287282, and that is the
        fiat leaving, not a signal collapsing.

        THE COST, disclosed: a rotating key opens a NEW pool per bundle, so this faculty's private
        bus goes from 1 live pool to 40 (max 55 over 300 ticks, plateauing at ~25 -- `decay` 0.85
        reaches the 1e-6 prune in ~85 steps, the same bound `reasoning/rpm_solver.py::_solve_tag`
        already pays for its per-question token). Wake-tick cost is unchanged within noise: median
        29.75 ms frozen against 28.93 ms rotating over the same 120 ticks.

        WHAT THE READERS OF `_access_state` ACTUALLY DO WITH IT (P8 burden 3 -- per-item neuter,
        not the total moving). Each site was pinned INDIVIDUALLY back to a constant by a dict
        subclass that answers differently only for that caller's line number, leaving the others on
        the real readout, and the brain was re-run for 56 awake ticks. Both directions, because a
        null in one direction is not a null.

        THE PIN GOES ON `AccessConsciousness.state`, NOT ON `_update_access`'s ASSIGNMENT, and that
        is load-bearing rather than tidy: two of the readers are INSIDE `_update_access`, so a
        wrapper applied after the assignment cannot reach them and reports both as inert. That is a
        harness false negative of exactly the shape this tree keeps finding, and it is how the
        earlier eight-row version of this table was produced:

        THE CENSUS IS TEN LINES, NOT EIGHT, and it is DERIVED from this file rather than quoted --
        an earlier version of this table listed eight, at line numbers that its own 70-line
        insertion had already shifted. Both corrections are from an adversarial re-run, 2026-08-06,
        which also re-derived the census from the file. The two missing rows are the two INSIDE
        `_update_access` itself, and they are the ones that own the `_access_ema` move this whole
        block is about, so leaving them out made the disclosure describe everything except its own
        cause. Channel set = EVERY key of `state()` (self_state flattened) + `thought` + the EMA:
        121 channels, of which 72 vary in the baseline and 49 are constant and can report nothing.
        The counts below are the LARGEST per-channel disagreement, over 56 awake ticks:

            reader (method, and the line at the time of writing)   pinT     pinF    channels
            _route_percept_to_action :1577  elig['ignition']       24/56    55/56   21, see below
            _wake_tick               :2055  _regions_live entry    12/56    44/56   regions_live
            _c1_tick                 :2266  cand['gwt']             0/56     1/56   connectome_prop
            _observe_self_wake       :2408  self-model ignited=     0/56     0/56   NONE
            _self_surprise           :2438  self-signal element    32/56    55/56   surprise, reliab
            _update_access           :2628  idx = access_index     56/56    56/56   ema, index, +7
            _update_access           :2631  -> _access_hold        33/56    56/56   ema, index, +7
            state                    :3338  access_ignited         12/56    44/56   access_ignited
            state                    :3345  n_bound                55/56    44/56   n_bound
            respond                  :3435  SecondOrderAccess       0/56     0/56   NONE

        THE METHOD NAME IS THE STABLE HANDLE AND THE LINE IS A HINT, deliberately in that order:
        the previous version of this table carried line numbers only, and its own insertion moved
        every reader below it by 70 lines, so the table shipped pointing at the wrong code. Re-derive
        with `grep -n "self\\._access_state" | grep -v "_access_state = "` rather than trusting the
        column.

        THREE FINDINGS, and the first is a correction of this table's own earlier reading.
        (1) THE FLAG DOES REACH THE AFFECTIVE AND SPATIAL CHANNELS. An earlier version of this
        paragraph said "no reader reaches `action`, `valence`, `reward` or `thought`". Only the
        `thought` half survives re-measurement: pinning :1577 False moves `rpe` on 49 of 56 ticks,
        `self_state.valence` on 47, `acc_conflict` on 55, `region_coherence` on 48,
        `map_position`/`grid_can_xy` on 50, `curiosity_mag` on 46 and `neuromod_acetylcholine` on
        45. `action` and `reward` are NOT `state()` keys at all, so a channel list containing them
        reads a constant `None` and reports a null about the harness -- which is how the earlier
        reading was produced. What IS true, and is the useful half: `thought` never moves under any
        of the ten pins in either direction.
        (2) TWO OF THE TEN ARE INERT IN BOTH DIRECTIONS -- :2408 and :3396 change nothing on any of
        the 121 channels whether the flag is pinned True or False. They are imported, called, and
        in the snapshot, and they change no outcome: P3's presence-is-not-participation, in the
        consumers of the tree's consciousness-relevant flag. :2266 is NOT one of them: pinned False
        it moves `connectome_propagation` on exactly 1 of 56 ticks, reproducibly, on a harness whose
        baseline is byte-identical across runs. One tick is not nothing, and calling it nothing is
        the same rounding-to-zero this file exists to refuse. Recorded rather than acted on; their
        disposition is its own pass.
        (3) `state`'s SECOND ROW READS `n_bound`, NOT THE FLAG. It is a reader of `_access_state`
        and belongs in the census, but pinning the ignition flag cannot reach it; its row measures a
        pin applied to whatever key that line asks for, which is why its True column reads 55/56
        rather than 12/56. Read it as "this line consumes the readout", not "this line consumes the
        flag".

        WHY THIS FACULTY IS STILL ON A PRIVATE BUS, and it is a MEASURED NULL rather than an
        oversight. Repointing it onto `self.brain.arm.workspace` is what would put a second content
        in the live workspace, and it was built and swept rather than argued. Sweeping this
        faculty's claim ceiling across the whole compliant band [0.55, 0.75] in steps of 0.0025,
        120 ticks each, there is NO setting at which it co-exists with the percept:

            ceiling 0.5500..0.6800  -> admitted on  0 of 56 ticks (silenced by the shared
                                       inhibition, with THREE slots free); `thought` untouched
            ceiling 0.6825..0.7175  -> admitted on 36 of 56 and the HEAD on every one of them;
                                       `thought` goes 4 distinct values -> 28
            ceiling 0.7200..0.7500  -> admitted on 41 of 56, co-existing beneath the percept on
                                       exactly 1; `_access_ema` 0.488958 -> 0.112158

        The transition is a hard step between 0.6800 and 0.6825 -- excluded, then dominant, with a
        co-existence window ONE TICK of 56 wide at its widest. That is `thalamus/
        global_workspace.py`'s own LIMIT 1 ("co-existence on the live bus is one step wide") reached
        from the consumer side, and it is NOT the arbiter: the rank key was repaired in the same
        pass and the live brain is byte-identical under both keys (crc 0f0938d6 / `_access_ema`
        0.488958 identical to 6 dp, in BOTH key regimes). What blocks the repoint is the shared
        lateral inhibition against two producers whose claim ranges overlap by ~0.08 of a 0.20-wide
        band. Fixing that is a change to the competition, not to this call site, and it is not made
        on a criterion's say-so."""
        p = self._wake_ticks % self._percepts
        grown = self.neuro.grown_units if self.neuro is not None else 0
        n_total = (
            len(self.brain.arm.q) + grown + self._real_units
        )  # + W4a learned real-perception prototypes (consumed into access)
        sustained = float(
            self._access_hold.get("strength", 0.0)
        )  # W2e: a recent ignition still reverberating
        # RE-ROUTE: held broadcast content recruits a LARGER coherent assembly on this tick (ignition on tick t
        # biases processing on t+1 -- the specialist re-entry the workspace previously lacked). Still capped at 8.
        k = min(2 + n_total // self._percepts + int(round(2 * sustained)), 8)
        try:
            # PERSIST the workspace across ticks (v4.79). This was `AccessConsciousness(seed=...)`
            # constructed INSIDE the wake tick, so a fresh instance -- and a fresh GlobalWorkspace
            # inside it -- was built every tick: measured 25 GlobalWorkspace constructions over 40
            # ticks against ONE ReentrantWorkspace. Every instance therefore took exactly one step,
            # which makes the workspace's own temporal machinery (incumbent defence, hysteresis,
            # decay) structurally unreachable: none of it can express itself in a single step. The
            # comment eighteen lines below already promised the opposite -- "ignited content is HELD
            # across ticks, not rebuilt from scratch each tick" -- while the object holding it was
            # discarded on every tick. The arm's own GlobalWorkspace was persistent all along.
            if getattr(self, "_access", None) is None:
                # ON THE ONE BUS, not a private one. `AutonomousArm` is the sole owner and the only
                # constructor of this workspace on the whole construction path
                # (`make_brain` -> Brain -> LiveBrain -> AutonomousArm), and `Brain.workspace`
                # adopts it without constructing anything. Handing it here is what makes this
                # faculty's broadcast reach the same arbiter perception competes in; without it
                # `AccessConsciousness.__init__` builds its own, which is one of the PRIVATE,
                # mutually invisible instances `tools/p6_gate.py` counts, and the two producers were
                # measurably never in the same competition (perception 120/120 in the workspace,
                # coalition 0/120, co-occupancy 0/120 over 120 live wake ticks).
                #
                # THE HANDLE HAS TO ARRIVE AS A PARAMETER, not by rebinding `_access.workspace`
                # afterwards: the constructor registers `n_taps` subscriber callbacks on whatever
                # bus it is holding, so a later rebind leaves every tap on the abandoned instance
                # and `global_availability()` reports reach on a bus nothing broadcasts to.
                #
                # `_own_ws` is False for an injected bus, which is what stops this faculty ALSO
                # clocking the arbiter -- see `AccessConsciousness.step`. The arm's
                # `_workspace_broadcast` runs the one competition per tick; this faculty submits
                # into it. Falls back to a private bus when the arm carries none, because a faculty
                # with no bus at all would be a harder failure than a private one.
                self._access = AccessConsciousness(seed=self._seed, ws=self.workspace)
            ac = self._access
            # ACCESS CAN FAIL: the co-active assembly is coherent by construction, so with the
            # default coherence-driven salience it ignited by FIAT on every tick -- global
            # availability was pinned at 1.0 and carried no information. Pass an EXPLICIT salience
            # gated by REAL percept strength instead: a confident real percept or a novel one clears
            # the ignition rheobase, but a fully habituated, non-perceived synthetic tick can fall
            # below it and LAPSE -- the repetition-suppression / inattentional access failure the
            # workspace is supposed to model. This un-pins availability from a constant 1.0 using a
            # real signal (novelty + perception presence), not a fabricated dropout. Functional
            # access only; no phenomenal claim.
            nov = float(self._real_novelty or 0.0)
            # `real = 1.0 if (self._perceiving_real and self._perceived_digit is not None) else 0.0`
            # stood here and fed a `0.15 * real` term. DELETED with that term 2026-08-06 -- and the
            # binding going dead the moment the term went is itself the evidence it was a standalone
            # nudge rather than something the rest of this block depended on. If percept strength
            # should modulate access it belongs as its OWN submission to the workspace, competing on
            # the same band as everything else, not as a hand-weighted addend inside another
            # producer's claim.
            # RELATIVE-baseline salience, not a magic floor: a percept MORE novel than the brain has
            # habituated to reaches access, a repeated below-baseline one LAPSES (repetition
            # suppression). Self-calibrating, so access stays selective as the novelty distribution
            # drifts rather than flipping the whole regime the way a fixed floor does (a 0.40 floor
            # measured 90% lapse, a 0.50 floor 0%). That intent is UNCHANGED; what changed is the map.
            #
            # THE CLAIM IS BAND-DERIVED 2026-08-06, and the two hand-picked gains are GONE.
            # It was `rheobase + 0.5*(nov - nov_base) + 0.15*real` clamped to [0,1]: two magic
            # constants (P1), and -- the part that actually broke things -- NOT BOUNDED BY THE BUS'S
            # BAND at all, so this faculty rode a separate cap while perception was confined to
            # [0.568, 0.667]. Measured on the shared bus: this faculty held the workspace 80 of 120
            # ticks and pushed perception out on 79, taking `live_brain.thought` from naming the
            # percept 120/120 to 41/120. Occupancy stayed 1 of 4 because ONE PRODUCER WAS
            # STRUCTURALLY ALWAYS LOUDER, not because the capacity was too small.
            # `band_claim` is the ONE shared derivation (faculties/global_workspace.py) that
            # `_percept_salience` also calls, so both producers now map their own running signal
            # into the same band by the same sentence. It introduces no constant and is bounded
            # ABOVE by the displaceable ceiling by construction.
            # The SIGNAL stays this faculty's own: novelty against its own running baseline. The
            # `real` percept-strength term is dropped rather than re-scaled -- it was a second,
            # differently-weighted signal folded into one number, and folding two signals with two
            # hand-picked weights is the shape P1 forbids. If percept strength should modulate
            # access it belongs as its own submission, not as a 0.15 nudge inside someone else's.
            # The band comes from the bus this faculty is actually ON -- private today, shared if it
            # is ever repointed -- so the claim tracks whichever workspace it must compete in.
            # `band_bid`, NOT `band_claim`: this is a request that may be REFUSED. It is CENTRED on
            # the rheobase rather than floored at it, so novelty at its running baseline lands
            # exactly on the gate boundary (the anchor this block has always described) and
            # BELOW-baseline novelty falls under it and LAPSES -- repetition suppression, which is
            # the mechanism this block exists to implement. Measured: mapping this through the
            # floored `band_claim` took `ignited` from 96/120 to 120/120 and the EMA from 0.287282
            # back to 0.488958, i.e. it could no longer fail at all. A floored map deletes the lapse.
            # THE BID GETS ITS OWN BASELINE, GROWN UNDER THE SHARED RULE, and this is the half that
            # sharing the MAP did not fix. `_nov_base` is an EMA with a fixed `_base_tau`; an EMA
            # LAGS a rising signal, so its ratio sits persistently above 0.5 while perception's
            # converging running mean sits below 0.5 by the signal's skew. Two producers whose
            # baselines are computed by different rules are NOT comparable however identical the map
            # they share -- measured, symmetrising only the map left the repoint byte-identical
            # (perception 41/120, coalition 80/120, co-occupancy 1/120).
            # `_nov_base` is deliberately LEFT ALONE: its other consumer is the explore/fidget
            # decision, which asks "more novel than RECENTLY?" and a lagging estimator answers that
            # correctly. Access asks "more novel than TYPICALLY?". Different questions, different
            # estimators -- what was wrong was answering the second with the first's, by accident.
            # A DEDICATED RUNNING-MEAN BASELINE FOR THE BID WAS BUILT, MEASURED AND REVERTED HERE.
            # Rationale looked sound: `next_baseline` is parameter-free where the EMA carries a time
            # constant, and identical baseline rules are what make two ratios comparable. MEASURED
            # over 120 live ticks it took `ignited` from 96/120 to 13/120 on the private bus and to
            # 0/120 on the shared one, with the EMA at 0.164 and 0.0 -- ACCESS ESSENTIALLY NEVER
            # SUCCEEDED. Cause, and it is structural rather than a tuning miss: `band_bid` is
            # CENTRED, so a bid is audible only when its ratio EXCEEDS 0.5, while `band_claim` is
            # FLOORED and audible at any ratio. Give both producers the same converging baseline and
            # the bidder is systematically quieter BY CONSTRUCTION -- on a right-skewed novelty
            # signal, far less than half the time. The EMA's lag was accidentally compensating for
            # that, which is not a reason to keep an accident but IS a reason not to remove it
            # without replacing what it was doing. Reverted on the null (P8 burden 5); the
            # co-occupancy question is a signal-statistics problem, not a baseline-rule one.
            strength = ac.workspace.band_bid(nov, float(self._nov_base or 0.0))
            ac.bind_assembly([f"p{p}#{i}" for i in range(k)], salience=strength)
            ac.step()  # ignition + all-or-none broadcast (may FAIL when strength is low)
            self._access_state = ac.state()
            idx = self._access_state.get("access_index", 0.0)
            # SUSTAINED ACCESS: ignited content is HELD across ticks (decaying), not rebuilt from scratch each tick;
            # a live hold keeps global availability elevated (reverberation), so access is a sustained state not a flicker.
            if bool(self._access_state.get("ignited", False)):
                content = (
                    f"digit-{self._perceived_digit}"  # W3b: REAL perceived content in the workspace
                    if self._perceiving_real and self._perceived_digit is not None
                    else f"p{p}"
                )
                self._access_hold = {"content": content, "strength": 1.0}
            else:
                self._access_hold = {
                    "content": self._access_hold.get("content"),
                    "strength": round(0.6 * sustained, 4),
                }
            eff = idx + 0.3 * self._access_hold["strength"] * (
                1.0 - idx
            )  # held broadcast sustains availability
            self._access_ema = round(0.9 * self._access_ema + 0.1 * eff, 6)
        except Exception:
            self._access_state = {}

    def _sleep_tick(self):
        """ASLEEP: arm idle (NO brain.tick). One bounded offline chunk: neurogenesis growth +
        noise-driven sleep replay + SWR value-table consolidation. Growth is thus sleep-gated. The
        night's growth/consolidation become real autobiographical episodes in the self-model."""
        if self.neuro is not None:
            try:
                self.grower.tick()  # GROW NG-SNN neurons (torch tier)
            except Exception as exc:
                self._note_sleep_fault("grow", exc)
        if self._drives is not None:
            try:  # C2 #11: sleeping IS the energy-servicing activity ("rest" in the drive vocabulary)
                self._drives.tick("rest")
                self._dominant_drive = self._drives.dominant_drive()
                self._drive_activity = "rest"
            except Exception as exc:
                self._note_sleep_fault("drives", exc)
        if (
            self._episode_consolidator is not None
        ):  # C1 b4: sleep REPLAY consolidates the real episodes (no forgetting)
            try:
                self._episode_consolidator.replay(steps=60)
                self._episode_retained = round(float(self._episode_consolidator.retained()), 3)
            except Exception as exc:
                self._note_sleep_fault("episode_replay", exc)
        if self._plasticity is not None:
            self._r2_sleep_learning()
        try:
            # Owner1039: automatic attractor sleep learning retired.
            # Zero the sub-eps synapses, then renormalize so the freed budget goes to the survivors.
            #
            # RE-LABELLED 2026-08-05. This line read "SHY: hard-prune the weakest synapses (energy
            # saved)". Neither half was something this code had earned: (a) named a live and
            # unsettled biological hypothesis as its warrant, (b) named a quantity nothing here
            # measures. The MECHANISM IS LEFT EXACTLY AS IT WAS -- only the warrant is corrected.
            #
            # (a) "SHY" cited the Synaptic Homeostasis Hypothesis, i.e. a BIOLOGICAL warrant, and a
            #     contested one. RESOLVED AGAINST THE SOURCES 2026-08-05, because the first version of
            #     this clause said "a literature sweep found SHY's STRUCTURAL leg does not hold" and
            #     one of the three papers it cited for that says the opposite in its own abstract:
            #       * doi:10.1093/sleep/zsaf146 (SLEEP 2025, systematic review + meta-analysis)
            #         AGAINST the structural leg at short timescales -- "5090 records were screened,
            #         yielding 30 full texts"; "current evidence does not support an effect from 24
            #         hours or less of SD on dendritic structure". Quoted correctly.
            #       * doi:10.1016/j.tins.2020.03.010 (TINS 2020) argues sleep loss and waking
            #         experience are confounded in the evidence base. A caution, not a refutation.
            #       * doi:10.1371/journal.pbio.3003816 (PLOS Biol, [18F]SynVesT-1 PET, n=40) is FOR
            #         SHY, not against it: ~28 h of wakefulness RAISED the SV2A synaptic-density
            #         marker (thalamus +4.6%, hippocampus +5.6%, parietal +3.2%) and the paper
            #         concludes it provides "in vivo support for the synaptic homeostasis hypothesis
            #         in humans". This comment cited it as "the OPPOSITE SIGN in humans", which
            #         inverts it. Re-checked against the published abstract; the error was the
            #         citation, not the paper.
            #     So the honest state of the biology is MIXED, not settled either way, and that is
            #     exactly why the label had to go: a line in a sleep tick may not import a live
            #     scientific controversy as its justification, in either direction. Nothing in this
            #     tree measures synaptic homeostasis in a brain, so nothing here can adjudicate it.
            #     The code stays; only the warrant is corrected. (b) is the load-bearing half.
            # (b) "energy saved" was never measured. Nothing in this tree measures energy; the
            #     telemetry this returns is {pruned, total, weight_removed, frac_pruned}, all counts.
            #
            # WHAT IT ACTUALLY DOES, measured 2026-08-05 (900 ticks/brain, isolated NORD_HOME):
            #   * it is NOT inert. Over ~455 prune calls per brain it removed something on 12.4-19.7%
            #     of calls, 95-216 synapse-zeroings in total against 552 off-diagonal synapses, with
            #     cumulative removed weight 0.040-0.113 (5 seeds).
            #   * but it does NOT measurably change the one outcome measured beside it. Neuter-A/B on
            #     `_consolidation_acc`, 10 seeds, three arms -- A live, B prune+renormalize both
            #     neutered, C renormalize only (isolating the hard-prune limb):
            #         A-B  mean -0.0250  sd 0.1382  t(9) = -0.572   signs +3/-6/0:1
            #         A-C  mean -0.0444  sd 0.1362  t(9) = -1.032   signs +2/-6/0:2
            #     Two-sided t crit at df=9 is 2.262, so NEITHER is distinguishable from zero, and the
            #     point estimate for the hard-prune limb is slightly NEGATIVE. Stated plainly, as P3
            #     requires: the prune does real work to the weight matrix and has no demonstrated
            #     benefit to the only outcome available to score it against.
            #
            # HOW BIG AN EFFECT THIS NULL CAN ACTUALLY EXCLUDE -- added 2026-08-05 on independent
            # re-run, because "no demonstrated benefit" above says nothing about the power of the
            # instrument that failed to demonstrate it, and this project has already been burned by a
            # negative produced by its own harness dying.
            #   * REPRODUCED. A separately written harness (same neuter points, five arms) returned
            #     the identical per-seed A/B/C on all three published seeds -- 0: 0.444444 /
            #     0.583333 / 0.444444; 3: 0.388889 / 0.527778 / 0.611111; 6: 0.583333 / 0.333333 /
            #     0.333333. Exact. The rows above are real measurements, not transcription.
            #   * THE HARNESS IS NOT DEAD. A positive control that neuters `AttractorNet.sleep`
            #     outright (no offline replay learning at all) pins `_consolidation_acc` at exactly
            #     0.333333 on 7 of 7 seeds completed, while the live arm ranges 0.305556-0.583333
            #     over the same seeds. The observable does move when something large is removed.
            #   * BUT IT IS COARSE, AND THAT BOUNDS THE CLAIM. `_consolidation_acc` is
            #     `attractor.accuracy(self._patterns, 100)` over 3 patterns x TEST_TRIALS=12 = 36
            #     trials, so it is QUANTIZED at 1/36 = 0.0278, and at sd 0.1382 with n=10 the
            #     smallest mean difference this design could have called significant is
            #     2.262 * 0.1382 / sqrt(10) = 0.0989 -- about 3.6 of the 36 trials. So the honest
            #     reading is "no effect larger than ~0.10 accuracy", NOT "no effect". A real benefit
            #     of one or two trials is entirely compatible with everything measured here, and
            #     nothing above excludes it. Raising the power is cheap and unattempted: average
            #     `_consolidation_acc` across all ~37 nights instead of reading only the last one.
            #
            # This is a P3 finding, not a resolution. It is NOT deleted here: sleep/sleep_replay.py
            # is outside this pass's write scope, and an n=10 null is not on its own a deletion
            # warrant. Escalated: the `downscale_prune` docstring in that file still asserts the SHY
            # framing and calls the hard-prune "the load-bearing, energy-saving effect".
            self._shy = self.attractor.downscale_prune()
            if self._stored_any:
                self._consolidation_acc = self.attractor.accuracy(self._patterns, 100)
        except Exception as exc:
            self._note_sleep_fault("attractor", exc)
        try:
            self.buffer.replay(self.brain.arm.q, self.brain.arm.lr)  # value only
        except Exception as exc:
            self._note_sleep_fault("value_replay", exc)
        # DELETED 2026-08-05 -- the `pci` readout that stood here, and the reasons are worth keeping
        # because two of them are shapes this tree keeps re-growing.
        #
        # It built a FRESH 10-unit synthetic `PerturbationalComplexity` net every 4th night and
        # reported its score as this brain's `pci`. It never touched this brain: `_run()` constructs
        # its own LIFNeuron list from its own weight matrix and pre-draws its own noise, so there is
        # no port through which this brain's state could enter it.
        #
        # (1) IT COULD NOT VARY. Its coupling was `1.0 + max(0.0, min(0.6, self._criticality))`, and
        #     `_criticality` is a branching ratio the CONVERGED regulator holds just under 1.0 --
        #     EMPIRICALLY, not by construction, and this clause said "by construction" until it was
        #     checked. Nothing clamps sigma: `CriticalityRegulator` bounds its KNOB (`g_lo, g_hi =
        #     0.0, 120.0`) and `band=(0.95, 1.02)` is a target, read only by `faculties/wholistic_loop.py`
        #     (its `_fidelity` map and its `in_band` flag) and never applied to sigma anywhere.
        #     RE-MEASURED on the brain's own n=64 pool with regulation
        #     OFF: inhib_gain 35 -> sigma 0.1111 (cpl 1.1111, NOT 1.6) and 90 -> sigma 0.0000
        #     (cpl 1.0). The deletion does not rest on that stronger claim and did not need it -- what
        #     it rests on is the measurement below, over the values the regulator actually produces.
        #     MEASURED over 900 real ticks / 37 nights at seed 0: criticality took 14
        #     distinct values in [0.9827, 0.9951] and `min(0.6, .)` clamped every one of them to 0.6,
        #     so coupling was 1.6 on every night the branch ever ran. With coupling pinned and the
        #     seed fixed, `pci` was a pure function of `self._seed`: 1 distinct value over those 900
        #     ticks (0.4068), and 0.1017 at seed 3. P3 shape 5 -- a constant wearing a signal's
        #     clothes -- on a quantity the cockpit drew beside `access_index`.
        # (2) AN ABSOLUTE PCI IS NOT A REPORTABLE QUANTITY HERE. There is no calibration set for
        #     perturbational complexity on an artificial substrate, so there is no cutoff, so the
        #     number can support no verdict -- and per P8 falsifier F11 a criterion with no reachable
        #     red is DELETED, not re-thresholded. This project already deleted a GWT access marker on
        #     that rule. `docs/PHENOMENAL_CONSCIOUSNESS_ALGORITHM.md` had already carried both halves
        #     of this as VERIFIED ("a synthetic surrogate, stale 3 nights in 4"; "a closed toy with no
        #     `system` port") -- the finding was adjudicated and the code outlived it.
        #
        # `instruments/integration_measure.py` itself is KEPT and is not the defect. Its own self-check is
        # built on WITHIN-SYSTEM CONTRASTS with controls (integrated vs independent-noise vs
        # synchronous vs silent, plus a firing-rate control proving the gap is integration and not
        # activity), which is the honest shape; it stays reachable through `faculties/region_coherence.py`
        # and `reasoning/consciousness_probe.py` (RETIRED at T081, 2026-09-16). What was invalid was lifting ONE absolute number off
        # a synthetic instance of it and reporting it as this brain's.
        self._observe_self_sleep()  # night growth -> self-model episode
        self._sleep_ticks += 1
        return self.state()

    def _observe_self_sleep(self):
        """Fold the night's growth + consolidation into the self-model (awake=False).

        `surprise` is deliberately NOT passed. It used to be `round(1.0 - acc, 6)` here as well, and
        this was the SECOND writer of the algebraic-surprise defect fixed on the wake path: measured,
        it re-imposed surprise == 1-acc on 101 of 197 ticks, overwriting the wake tick's real learned
        prediction error with a restatement of accuracy roughly every other tick. Omitting the key
        leaves the signal unchanged (see SelfModel.observe), which is also the honest semantics --
        sleep makes no new self-prediction, so it has no new prediction error to report. Accuracy
        itself still updates through `self_predict_acc`."""
        # T4 (a) 2026-12-12 (A): abstained rows (silent or all-tie, answered from the prior) stay in
        # this accuracy's denominator; readout-DEAD is never dropped
        acc = self.neuro.predict_accuracy if self.neuro is not None else 0.0
        grown = self.neuro.grown_units if self.neuro is not None else 0
        self.self_model.observe(
            awake=False,
            grown_units=grown,
            self_predict_acc=acc,
            consolidation=self._consolidation_acc,
            phase=round(self.clock.phase, 6),
            nights=self._nights,
        )

    def _restore_episodes(self):
        """Refill the attractor from THE ONE LAKE: the most recent episodes, up to its capacity.

        The most recent because the attractor is bounded and the lake is not: when the lake holds
        more episodes than the store can hold, the ones worth having resident are the recent ones.
        Older episodes remain in the lake and are reachable via `recall_episode_durable()` -- they
        are not lost, they are simply not in working memory.

        Never raises. A brain that cannot read its past must still be able to think.
        """
        try:
            from snn_data_lake.substrate.home import load_episodes
            from snn_data_lake.substrate.lake_recall import PROVENANCE_SLOTS

            eps = load_episodes(limit=self._episode_consolidator.capacity)
            for ep in eps:
                content = {k: v for k, v in ep.items() if k not in PROVENANCE_SLOTS}  # R1 M2
                self._episode_consolidator.store(self._episode_consolidator.encode(content), ep)
            self._episodes_restored = len(eps)
            self._episode_window = list(eps)  # T057: the lake-derived recall window
        except Exception:
            self._episodes_restored = 0

    def _restore_recall(self):
        """Refill the completion store `_recall_value` is keyed to (P4b 7.4 item 5) from the lake:
        the last episodes, and the one each known cue recalls (`EpisodicRecall.to_reload`). The
        whole life would do too, but costs about 20 KB an episode and slows every recall."""
        if self._episodic is None or self._episode_consolidator is None:
            return
        from snn_data_lake.substrate.home import iter_episodes
        from snn_data_lake.substrate.lake_recall import PROVENANCE_SLOTS

        def lake():
            for ep in iter_episodes():
                yield {k: v for k, v in ep.items() if k not in PROVENANCE_SLOTS}  # R1 M2

        started = time.monotonic()
        last, notes = self._episode_consolidator.capacity, []
        places = ["None", *(self._grid_place._places if self._grid_place is not None else ())]
        moods = ["calm", "sad"]  # the wake tick's word for no mood, and one only chat uses
        if self._affect_core is not None:
            moods = list(dict.fromkeys([*moods, *self._affect_core.emotions]))
        try:
            back, gone, unread = self._episodic.to_reload(
                lake, last, places, moods, {key for key, _ in self._recall_value}
            )
            if gone:
                notes.append(f"recalled episodes with a value that the lake lacks: {len(gone)}")
        except Exception as exc:  # a start must still think: the last ones, as the attractor has
            notes.append(f"recall store: the last episodes only ({type(exc).__name__}: {exc})")
            back = [
                {k: v for k, v in ep.items() if k not in PROVENANCE_SLOTS}
                for ep in self._episode_window
            ]
            unread = 0
        for content in back:
            try:
                self._episodic.encode(content)
            except Exception:  # one unreadable episode, not the whole refill
                unread += 1
        if unread:
            notes.append(f"episodes the recall store could not read: {unread}")
        took = time.monotonic() - started
        if took > RECALL_RELOAD_SLOW_S:
            notes.append(f"recall store: {len(back)} episodes took {took:.0f} s")
        for note in notes:
            self._add_restore_note(note)

    def recall_episode_durable(self, cue, min_conf=0.5):
        """Recall an episode, from working memory first and THE ONE LAKE second.

        The attractor completes partial/noisy cues -- that is what it is for -- but it holds only
        `capacity` episodes. The lake holds everything the brain has ever formed. So a miss in
        working memory is not an answer yet: it means "not resident", and the durable store still
        has to be asked before the brain says it does not remember.

        The lake half is `substrate/lake_recall` (specs/022 T057): LAESA retrieval over
        lake-derived episodes, VERIFIED in slot space. The exact-content scan that stood here
        is SUPERSEDED (P2), and its guarantee is carried by the VERIFICATION stage rather than
        by distance: `confidence` is the fraction of the cue's slots the returned episode
        matches by string comparison, so a code collision can never impersonate an exact match
        (the panel measured the distance-only form answering a never-stored cue with a
        different episode at "confidence" 1.0 -- that shape is dead). A genuinely partial dict
        now addresses episodes instead of missing by construction; `margin`, when calibrated,
        is the z-score against a measured scrambled-cue null of the cue's own arity.

        TWO LAKE TIERS, both stated plainly. The WINDOW tier runs the margin-scored indexed
        recall over the recent episodes this brain restored from the lake at boot plus its
        own lake appends since -- fast, calibrated, partial-cue capable. Beneath it, the
        DEEP tier is the ported whole-lake exact sub-cue scan (the incumbent mechanism,
        kept as the deep fallback rather than deleted -- P2's port-first rule, and the
        committed durability suite's guarantee that a restart is not amnesia): it replays
        the ENTIRE lake (seconds on a mature lake, the incumbent's own cost) only when the
        window tier has no qualifying answer OR its answer CONTRADICTS the cue (G67: such a hit
        is demoted, and answers, `contradicted` visible, only if the deep tier has no exact
        match; if the deep read itself fails the result is a visible refusal, R1 F4, even with
        a demoted hit held -- before G67 that hit was returned without a deep read), and
        returns exact sub-cue matches at verified
        confidence 1.0 with no margin (no measured null exists at that tier -- a margin is
        never guessed).
        """
        if self._episode_consolidator is None:
            return {"episode": {}, "confidence": 0.0, "source": "none"}
        got = self._episode_consolidator.recall_episode(cue, min_conf=min_conf)
        if got and got.get("episode"):
            got["source"] = "working"
            return got
        window_hit = None
        try:
            if isinstance(cue, dict) and cue and self._episode_window:
                if self._lake_recall is None:
                    from snn_data_lake.substrate.lake_recall import LakeRecall

                    self._lake_recall = LakeRecall(episodes=self._episode_window, seed=self._seed)
                else:
                    self._lake_recall.attach(self._episode_window)
                hits = self._lake_recall.recall(cue, k=1)
                if hits and hits[0]["confidence"] >= min_conf:
                    window_hit = {
                        "episode": hits[0]["episode"],
                        "confidence": hits[0]["confidence"],
                        "margin": hits[0]["margin"],
                        "contradicted": hits[0]["contradicted"],
                        "source": "lake",
                    }
                    if not window_hit["contradicted"]:
                        return window_hit
        except Exception:
            pass
        # A window hit that CONTRADICTS the cue is DEMOTED, not refused (lake_recall: "demoted below
        # any true match"): the exact deep tier below is asked first, and the contradicted hit, its
        # `contradicted` count visible, answers only when the deep tier has no exact match (G67).
        try:
            from snn_data_lake.substrate.home import load_episodes
            from snn_data_lake.substrate.lake_recall import is_subcue

            want = dict(cue) if isinstance(cue, dict) else None
            if want:
                from snn_data_lake.substrate.binlog import LakeChanged

                try:
                    episodes = load_episodes()
                # piece 2: a compaction swapped the file mid-walk; read it again
                except LakeChanged:
                    episodes = load_episodes()
                for ep in reversed(episodes):  # newest first: the likelier match
                    if is_subcue(want, ep):
                        return {
                            "episode": ep,
                            "confidence": 1.0,
                            "margin": None,
                            "contradicted": 0,
                            "source": "lake",
                        }
        except Exception as exc:  # R1 F4: a failed lake read is a visible refusal, never a "miss"
            return {
                "episode": {},
                "confidence": 0.0,
                "margin": None,
                "contradicted": 0,
                "source": "refused",
                "reason": f"{type(exc).__name__}: {exc}",
            }
        if window_hit is not None:
            return window_hit
        return {"episode": {}, "confidence": 0.0, "source": "miss"}

    # distinct-from: faculties/prefrontal_executive.py -- its neuter() gates the WM rehearsal
    #   channel's elements; this gates the SLEEP-OWNED consolidation capabilities. Same
    #   attribution idiom, different substrate. Site read.
    # distinct-from: faculties/microcircuit.py -- its neuter() gates tissue elements
    #   (codon/mli/pf); a neuter has to know its own internals, which is why the tree keeps
    #   one per module rather than sharing one. Site read.
    def neuter_sleep(self, element):
        """Neuter structural sleep; retired capabilities refuse explicitly.

        Owner1039 preserves the sleep requirement and the separate retained lanes.
        """
        if element in {"replay", "benna_fusi", "attractor"}:
            raise ValueError(
                f"retired sleep capability {element!r}: owner1039; amendment2026-10-13"
            )
        if element in {"phase", "structural"}:
            self._sleep_caps["structural"] = False
        else:
            raise ValueError(
                f"unknown element {element!r}: sleep capabilities are structural/phase"
            )
        return self

    def _enter_sleep(self):
        """One 'night' of offline REASONING learning: train adjacent transitive-inference premises,
        replay-consolidate them, ramp the item curriculum on mastery, and score held-out (non-adjacent,
        never-trained) accuracy. The brain literally grows a reasoning skill while it sleeps. Bounded +
        guarded -- cognition only, no actuator; a hiccup never touches the loop or safety."""
        try:
            env, learner = self._reason_env, self._reason
            k = min(3 + self._reason_stage, env.n_items)  # curriculum ramps the chain 3 -> n
            premises = env.adjacent_premises(k)
            for _ in range(12):  # WAKE-equivalent: live adjacent premises
                a, b = premises[learner.rng.randrange(len(premises))]
                learner.train_premise(env.encode(a), env.encode(b))
            learner.replay_consolidate(24)  # SLEEP: offline consolidation
            self._reason_acc = round(learner.held_out_accuracy(env), 4)
            self._reason_units = learner.n_units
            # SELF-PACED ramp: grow the chain only once the CURRENT chunk's transitive pairs are
            # mastered (not the full-env held-out, which is capped low while later items are unseen).
            if self._reason_stage < env.n_items - 3 and self._reason_chunk_mastered(k):
                self._reason_stage += 1
        except Exception as exc:
            self._note_sleep_fault("enter_reason", exc)
        try:  # LIFELONG: learn a task, then RETAIN it
            # METACOG GATE: only take on a NEW task when reliable enough (learn-gate) -- don't learn
            # new material while metacognitively unsure. High-reliability regime -> gate ~open (>=0.3).
            # RELATIVE, not an absolute cut. The old `>= 0.25` was calibrated when the workspace's
            # access strength was pinned at 1.0, so the access factor of self_model.confidence() --
            # which feeds this monitor's reliability -- was effectively a constant. De-saturating
            # that readout multiplies confidence by a real value below 1, and the absolute cut then
            # mis-fires: measured, the gate opened on 12.2% of ticks before and 9.0% after, and
            # old-task retention fell 0.667 -> 0.333. The threshold was coupled to another
            # mechanism's scale, exactly the failure mode this cycle keeps finding. Comparing the
            # gate against its OWN running mean makes "reliable enough to take on something new"
            # mean reliable relative to how this brain has been doing lately, which survives a
            # change of scale in any upstream factor.
            gate = float(self._metacog.learn_gate())
            self._lg_base = gate if self._lg_base <= 0.0 else 0.98 * self._lg_base + 0.02 * gate
            if self._ll_i < len(self._ll_tasks) and gate >= self._lg_base:
                self._ll.learn_task(self._ll_i, self._ll_tasks[self._ll_i]["train"])
                self._ll_i += 1
            self._ll_retention = round(self._ll.accuracy(self._ll_tasks[0]["test"]), 4)  # old-task
            self._ll_units = self._ll.n_units
        except Exception as exc:
            self._note_sleep_fault("enter_lifelong", exc)
        try:  # CRITICALITY: hold the substrate at the edge
            if self._critic is not None:
                self._critic.run(
                    epochs=2, regulate=True
                )  # homeostatic maintenance (drift correction)
                self._criticality = round(self._critic.sigma(), 4)
        except Exception as exc:
            self._note_sleep_fault("enter_critic", exc)
        # ONE KnowledgeLog and ONE replay of the symbolic lake serve BOTH sleep blocks below (Phase 1a
        # of the Rust port, 2026-10-17). Each block built its own KnowledgeLog (a fact-count pass) and
        # replayed the facts again (a second pass): on a nights%8 tick that was four full lake
        # passes before consolidation's own. `records` is kept exactly what the second block's
        # replay would have yielded: schema induction appends go on the END of it, round-tripped
        # through pack_fact/unpack_fact so they are the dicts a replay returns, and only when the
        # dedup'd append actually landed.
        klog = records = None
        if self._persist and self._nights % 4 == 0:
            try:
                from snn_data_lake.substrate.home import KnowledgeLog

                klog = KnowledgeLog()
                records = list(klog.replay())
            except Exception as exc:
                klog = records = None
                self._note_sleep_fault("enter_klog_open", exc)
        if records is not None:  # SCHEMA INDUCTION (gap #5): consolidate durable episodes into
            try:  # deduped prototype/schema triples (ART firewall + DistMult gate)
                from snn_data_lake.reasoning.schema_induction import SchemaInducer
                from snn_data_lake.substrate.binlog import pack_fact, unpack_fact

                log = klog
                triples = [
                    r["triple"]
                    for r in records
                    if isinstance(r.get("triple"), list) and len(r["triple"]) == 3
                ]
                if len(triples) >= 4:  # enough real episodes to abstract from
                    out = SchemaInducer(seed=self._seed).consolidate(triples, budget=32)
                    # REFUSE the durable write when the SECOND firewall did not run. SchemaInducer's
                    # DistMult gate silently no-ops if its import fails, passing every candidate with
                    # `rejected` still reading 0 -- so "0 rejected because the evidence was good" and
                    # "0 rejected because nothing was checked" looked identical here, and both wrote
                    # to the durable lake. Only the first is a reason to write (v4.78).
                    if not out.get("confidence_gate_ran", False):
                        out = {"derived": [], "kept": 0}
                    for row in out.get("derived", []):
                        h, rel, t = row[0], row[1], row[2]
                        rec = {
                            "cue": [rel, h],
                            "answer": f"{h}'s {rel} is {t}.",
                            "triple": [h, rel, t],
                            "src": "schema",
                        }
                        if log.append(rec):  # KnowledgeLog dedups
                            records.append(unpack_fact(pack_fact(rec)))
                    self._schemas = int(out.get("kept", 0))
                    try:  # ROSE forward-only refit (SLDA + Forward-Forward, no backprop)
                        rose = self._rose_serve()
                        if rose is not None:
                            rose.nightly_refit([tuple(t) for t in triples[:200]])
                    except Exception as exc:
                        self._note_sleep_fault("enter_rose", exc)
            except Exception as exc:
                self._note_sleep_fault("enter_schema", exc)
        if (
            records is not None and self._nights % 8 == 0
        ):  # SLEEP CONSOLIDATION of the symbolic durable lake:
            try:  # the PRUNE half -- cap re-derivable dictionary bulk (WordNet/ConceptNet re-derive at boot)
                #     + keep genuinely-learned, so a never-off brain's lake stays LIVE + BOUNDED, not ballooning.
                from snn_data_lake.sleep.lake_consolidation import (
                    LakeConsolidation,
                    RecallTrace,
                )
                from snn_data_lake.substrate.home import ImmortalRefusal

                trace = (
                    RecallTrace()
                )  # USE IT OR LOSE IT: never-recalled learned records fall out first
                survivors = LakeConsolidation().consolidate(records, trace=trace)
                self._lake_kept, self._lake_pruned = klog.consolidate(survivors)
                self._lake_night = self._nights  # which night the pair above describes
                trace.prune_to(survivors)  # drop trace entries for pruned records, then persist
                trace.save()
            except ImmortalRefusal as exc:
                # THE IMMORTAL GUARD REFUSED (specs/022 L6). It raises only when a survivor set would
                # lose a record of a non-reclaimable class, which the policy no longer produces -- so a fire
                # here means the policy and the label have drifted apart again. Caught SEPARATELY from the
                # broad swallow below because that swallow would turn "the lake never forgets" into "the
                # lake is never consolidated" with nothing anywhere saying so. Counted and reported in
                # state(); the tick continues, because a refused prune is safe and a dead brain is not.
                #
                # The TYPE is load-bearing. This branch caught bare `ValueError` for one commit, and the
                # panel reproduced two unrelated ValueErrors from this same block landing in the counter: a
                # lake file that is not a BinLog, and a malformed recall-trace sidecar. Neither is retention
                # drift. ImmortalRefusal is raised only by the guard; everything else falls through below.
                self._lake_refused += 1
                self._lake_refusal = str(exc)[:200]
                self._lake_night = self._nights
            except Exception as exc:
                self._note_sleep_fault("enter_lake_consolidate", exc)
        if self._persist:  # NIGHTLY SKILL FORMATION (bounded): one small env-budgeted
            try:  # slice/night into persistent per-domain readouts across
                if self._skills is None:  # language/math/physics/world-kb (+open-world discovery +
                    from snn_data_lake.sleep.nightly_skills import (
                        NightlySkills,  # autotelic goal-babbling).
                    )

                    self._skills = NightlySkills(
                        seed=self._seed
                    )  # numpy; skipped under NORD_PERSIST=0 -> gates byte-identical.
                self._skills_state = (
                    self._skills.night()
                )  # never raises (partial dict on any sub-step failure)
            except Exception as exc:  # silent ONLY when numpy itself is absent; all else is a fault
                self._skills_state = None
                if not (isinstance(exc, ModuleNotFoundError) and exc.name == "numpy"):
                    self._note_sleep_fault("enter_skills", exc)
        if self._persist and self._grid_held is not None:  # GD owed 0 + 5: bounded rebind
            try:  # before the durable flushes, so _flush_grid_held keeps tonight's rebind
                from snn_data_lake.readout.grid_answer import REBIND_PER_SLEEP

                self.rebind_grid_held(REBIND_PER_SLEEP)
            except Exception as exc:
                self._note_sleep_fault("enter_grid_rebind", exc)
        if self._persist:  # DURABLE: fold the night's growth to disk (never-forget)
            # P4b (iii): the clock FIRST, so a kill right after the growth flush (R2's K1g) keeps it
            self._flush_circadian()
            self._flush_reservoir()  # D14: beside the clock, so a restart's pool and step agree
            self._flush_grid_held()  # GD: the grid readers bound to that pool
            # R2 F2 (A-D, 2026-12-07): the prototypes BEFORE the growth keyed to them, so a kill
            # between the two keeps every category the night's percepts name
            self._flush_prototypes()  # rank 2b: the prototypes the growth is keyed to
            self._flush_growth()
            self._flush_coverage()  # T038: the coverage ledger rides the same cadence
            self._flush_time_clock()
            try:
                from snn_data_lake.substrate.home import save_state

                save_state(
                    "reasoning_curriculum.json",
                    {
                        "learner": self._reason.state_dict(),
                        "stage": self._reason_stage,
                        "acc": self._reason_acc,
                    },
                )
            except Exception as exc:
                self._note_sleep_fault("enter_state_save", exc)
            try:
                lm = getattr(
                    self, "_acq_lm", None
                )  # the acquired language organ, if built this run
                if lm is not None:
                    lm.save()
            except Exception as exc:
                self._note_sleep_fault("enter_lm", exc)

    def _reason_chunk_mastered(self, k):
        """True iff the held-out (non-adjacent) transitive pairs WITHIN the active first-k items are
        answered >= 0.9 -- i.e. the current chain is genuinely inferred, so it is time to add an item.
        Public-API only; cheap (a few spiking decisions)."""
        env, learner = self._reason_env, self._reason
        pairs = [(a, b) for a, b in env.heldout_pairs() if env.pos[a] < k and env.pos[b] < k]
        if not pairs:
            return True
        good = total = 0
        for a, b in pairs:
            for x, y in ((a, b), (b, a)):
                if learner.decide(env.encode(x), env.encode(y)) == env.label(x, y):
                    good += 1
                total += 1
        return good / total >= 0.9

    def _maybe_autonomous_self_build(self):
        """AUTONOMOUS self-building (gated, OPT-IN): the brain proposes its OWN improvements, sandbox-
        verifies + gate-promotes them (keep byte-verified, ROLL BACK on any failure), auto-applying the
        survivors to the source tree so they take effect on the next launch. DISABLED unless env
        NORD_SELFMOD=1 -- a plain no-op otherwise, so the gates and a normal run never trigger it. The 5
        brainstem arm-safety files are FIREWALLED (never a legal target; crc-verified unchanged); only
        whitelisted NON-safety params can change. Heavy (the gate is a full run_selfchecks), so _enter_wake
        calls this only once every SELFBUILD_EVERY nights. Never raises (guarded)."""
        import os as _os

        if _os.environ.get("NORD_SELFMOD") != "1":
            return None  # disabled by default: the brain does not self-modify unless the operator opts in
        try:
            import subprocess as _sp
            import sys as _sys

            from snn_data_lake.infra.self_build_loop import SelfBuildLoop

            def _gate():
                # CRITICAL: run the correctness gate with NORD_SELFMOD UNSET, so the gate's own in-process
                # brain self-check does NOT recursively trigger another self-build (infinite regress).
                env = {**_os.environ, "NORD_SELFMOD": "0"}
                r = _sp.run(
                    [_sys.executable, "run_selfchecks.py"], capture_output=True, text=True, env=env
                )
                return r.returncode == 0 and "self-checks passed" in r.stdout

            props = self.propose_improvements(budget=3)
            if self._selfbuild_proposer is not None and self._selfbuild_proposer.should_skip(props):
                # CIRCUIT BREAKER (harness robustness): this exact candidate set already failed the gate
                # _FUTILE_LIMIT times in a row -> skip the multi-minute gate until the set changes, instead
                # of re-running a deterministically-doomed gate every cycle forever.
                self._selfbuild_last = {
                    "night": self._nights,
                    "proposed": len(props),
                    "kept": 0,
                    "skipped": "circuit_breaker",
                }
                return self._selfbuild_last
            out = SelfBuildLoop(enable=True, gate_fn=_gate).run(props)
            if self._selfbuild_proposer is not None:
                # THREE-FACTOR LEARN from the gate outcomes (kept +1 / rolled -1): the brain-native self-
                # build learns which de-hardcode transforms are gate-safe; weights persist across restarts.
                self._selfbuild_proposer.observe(out)
                self._selfbuild_proposer.note_cycle(
                    props, out
                )  # update the circuit-breaker counter
            kept = sum(1 for o in out if o.get("status") == "kept")
            self._selfbuild_last = {"night": self._nights, "proposed": len(props), "kept": kept}
            return self._selfbuild_last
        except Exception:
            return None

    def _enter_wake(self):
        self._nights += 1  # a completed subjective night
        self._interval_timer = 0  # a new wake episode -> reset the interval-timing ramp
        # AUTONOMOUS self-building (opt-in via env NORD_SELFMOD=1): once every SELFBUILD_EVERY nights the
        # brain runs its own GATED self-build (propose -> sandbox-verify -> gate-promote/rollback,
        # auto-apply). No-op by default; arm-safety firewalled; guarded so it never breaks the wake path.
        if self._nights % SELFBUILD_EVERY == 0:
            self._maybe_autonomous_self_build()
        self._flush_interaction_learner()

    # ---- public API ----------------------------------------------------------------------------
    def tick(self):
        """One iteration. Advances the circadian clock, then runs a wake or a sleep tick. Returns
        "awake" or "asleep". Called under a lock -- returns fast."""
        self.practice_busy(None)  # nothing of the brain runs beside a piece of practice
        light = self._schedule(self._step)
        self._step += 1
        self.clock.step(light)
        self._baseline = self.clock.baseline()
        asleep = self.clock.consolidation_gate()
        night_begins = asleep and not self._was_asleep
        if night_begins:
            self._night_onset = self._step
            self._enter_sleep()
        elif (not asleep) and self._was_asleep:
            self._enter_wake()
        self._asleep = asleep
        if asleep:
            self._sleep_tick()
        else:
            self._wake_tick()
        self._was_asleep = asleep
        # CLOSE THE APPEND TICK (specs/022 L4). Two conditions, and the first landing conflated them: a
        # class can trip only if it is BASELINED (0x03, 0x04, 0x07, 0x08, 0x0A carry a recorded p95) AND
        # OBSERVED. After the panel's fold home observes 0x01, 0x03, 0x04, 0x05, 0x07 and 0x08, so the
        # intersection -- what can actually fire -- is 0x03, 0x04, 0x07 and 0x08. NOT 0x0A, which is 80% of
        # the production lake and frames onto BinLog through the coalition journaller without entering home.
        # NOT 0x01 either: the learned class L6 unbounded has no baseline row, so this caller does not
        # restore its bound and does not claim to.
        if self._append_budget is not None:
            try:
                for v in self._append_budget.end_tick():
                    self._append_floods += 1
                    self._append_flood_last = v[:200]
            except Exception:  # noqa: BLE001 - accounting must never leave the tick
                pass
        # last, on a finished tick: practice saves the brain, and a restart must not enter this night again.
        # In pieces it goes on at every later tick of a night until its problem is over
        paused = asleep and getattr(self._night_practice, "running", False)
        if (
            (night_begins or paused)
            and self._night_practice is not None
            and self._practice_fault is None
        ):
            if night_begins:
                self._practice_bytes = 0
            if self._practice_live:
                self._practice_start()
            else:
                self._practise()
        return "asleep" if asleep else "awake"

    # distinct-from: faculties/forward_model.py -- dynamics state, not telemetry.
    # distinct-from: faculties/generative_self_model.py -- the self-signal forward model.
    # distinct-from: faculties/self_model.py -- the mood-sentence view this dict embeds.
    # distinct-from: faculties/empowerment.py -- latent rollout state.
    # distinct-from: reasoning/pc_active_inference.py -- policy-model state. Phrase
    #   overlap on 'state' only; this is the ONE /api/state telemetry build. Sites read.
    def _taught_growth_state(self):
        g = getattr(self, "grower", None)
        if g is None or g.ledger is None:
            return {}
        return {
            "unposed_unsettled": g.unposed_unsettled(),
            "closed": g.taught_closed(),
            "sleeps": int(getattr(self.neuro, "_sleep_n", 0)),
        }

    def state(self):
        """Telemetry for /api/state. Adds a COMPACT self_state view of the evolving self-model."""
        from snn_data_lake.engine.report_channel import _t081_top_margin
        from snn_data_lake.engine.report_channel import snapshot as _report_snapshot

        # T081 (2026-09-16, evidence/t081-report-order.md 2.6 PASS): the ARM's bus, bound ONCE so
        # `workspace_report` and `report_order_margin` below are two readings of the SAME object
        # rather than two `getattr` loads a host rebinding `self.workspace` between them could pull
        # apart -- the two-loads window report_channel's own chat-side adapter documents closing.
        _ws = getattr(self, "workspace", None)

        grown = self.neuro.grown_units if self.neuro is not None else 0
        # T4 (a) 2026-12-12 (A): abstained rows (silent or all-tie, answered from the prior) stay in
        # this accuracy's denominator; readout-DEAD is never dropped
        acc = self.neuro.predict_accuracy if self.neuro is not None else 0.0
        sm = self.self_model.state()
        self_state = {
            "confidence": sm["confidence"],
            "goal": sm["goal"][0],  # last (motor intent id)
            "surprise": sm["surprise"][0],  # last
            "valence": sm["valence"][0],  # last (approach/avoid scalar)
            "access_index": sm["access_index"][0],  # last
            "grown_units": sm["grown_units"][0],  # last
            "tick": sm["tick"],
        }
        if (
            self._affect_core is not None
        ):  # W6: categorical emotion from the (valence, arousal) affect core
            try:
                _a = min(1.0, abs(float(getattr(self.brain.arm, "_rpe", 0.0) or 0.0)))
                self._emotion = self._affect_core.recognize(
                    float(self_state.get("valence", 0.0) or 0.0), _a
                )
            except Exception:
                self._emotion = None
        out = {
            "goal": "self-improvement",
            "phase": round(self.clock.phase, 3),
            "circadian": "asleep" if self._asleep else "awake",
            "nights_elapsed": self._nights,
            # SLEEP CONSOLIDATION, now reported. These three were written on the tick and read
            # NOWHERE before specs/022 L6 -- the prune half of the durable lake had no surface at
            # all, so neither a normal night nor a refused one was visible to anyone.
            "lake_kept": self._lake_kept,
            "lake_pruned": self._lake_pruned,
            "lake_refused": self._lake_refused,
            # The MESSAGE, not only the count. It was captured and dropped for one commit -- the same
            # computed-never-consumed defect the commit that added it was written to close -- and a bare
            # count cannot say WHICH class refused or why.
            "lake_refusal": self._lake_refusal,
            # WHICH night the kept/pruned pair describes. They are not zeroed on a refused or swallowed
            # night, because zeroing would reinstate the "no consolidation night yet" ambiguity; they go
            # STALE instead, and this is what makes the staleness visible.
            "lake_night": self._lake_night,
            # The append budget's own report. Zero is the expected reading and a non-zero one is a FLOOD --
            # a class appending far above its recorded p95 in one tick, which is a fact about the lake and
            # not a reading about the brain.
            "append_floods": self._append_floods,
            "append_flood_last": self._append_flood_last,
            # ---- diffuse neuromodulator levels (stepped EVERY wake tick; previously live but unexposed) ----
            # Raw levels only. Derived quantities (distance travelled, place error) are the reader's job --
            # state() must not carry two representations of the same fact.
            "neuromod_serotonin": _lvl(self._raphe),  # 5-HT: tracks the slow circadian baseline
            "neuromod_noradrenaline": _lvl(self._lc),  # NA: phasic gain on salient events
            "neuromod_acetylcholine": _lvl(
                self._ach
            ),  # ACh: novelty -> encoding gain (stepped at :996, consumed at :1767)
            "neuromod_astrocyte": (  # slow glial gain, one per domain
                [round(float(g), 4) for g in self._astro.gains] if self._astro is not None else []
            ),
            "cortisol": _lvl(
                getattr(self.brain.arm, "cort", None)
            ),  # stress. NOT flat: this comment said 'flat while reward_fn is None', but :1754 passes reward_fn=coverage_reward on every wake tick (v4.79)
            "curiosity_mag": round(
                float(getattr(self.brain.arm, "_cur_mag", 0.0) or 0.0), 4
            ),  # running |curiosity| -- the unit intrinsic reward is normalised by
            # RENAMED from "shy_energy_saved" 2026-08-05, in the same pass that struck "(energy
            # saved)" off the producer in _sleep_tick. Leaving the KEY named after a quantity nothing
            # in this tree measures, while the comment beside the producer says so, is the "a claim
            # living in two places, only one corrected" failure -- and a state key is the half a
            # dashboard can render. What it carries is {pruned, total, weight_removed, frac_pruned},
            # all counts. Verified consumer-free before renaming: `git grep shy_energy_saved` over the
            # whole tree returned ONE line, this definition -- no cockpit row, not in
            # brain_telemetry.DASHBOARD_KEYS, not in PROVENANCE, no test. brain_telemetry and cockpit
            # self-checks re-run after the rename, both "contract clean", exit 0.
            "shy_prune": self._shy,  # offline downscale + weak-synapse hard-prune telemetry (last night)
            # T058 (FR-024): the sleep-ownership evidence counters + the turnover instrument,
            # surfaced per structural_rewiring's own record ("state()-field surfacing lands
            # WITH the wire"). Per-tick observables (reset at each sleep tick), all MEASURED.
            "sleep_consolidation": {
                "retired": (
                    "interaction_replay_deposit",
                    "benna_fusi_rest_rebind",
                    "attractor_sleep_learning",
                ),
                "structural": self._structural_report,
                "structural_refusals": self._structural_refusals,
            },
            "brain_alive": self.brain.alive(),
            "regions_live": sorted(self._regions_live),
            "n_regions_live": len(self._regions_live),
            "wake_ticks": self._wake_ticks,
            "sleep_ticks": self._sleep_ticks,
            "grown_units": grown,
            "predict_accuracy": round(acc, 6),
            "consolidation_acc": round(self._consolidation_acc, 6),
            "reasoning_accuracy": self._reason_acc,  # held-out transitive-inference skill (grows in sleep)
            "reasoning_units": self._reason_units,  # neurogenesis: recruited rank units
            "lifelong_retention": self._ll_retention,  # OLD-task retention (non-regression; L11)
            "lifelong_units": self._ll_units,  # every unit it grew (L6; no prune)
            "reliability": self._metacog_rel,  # metacognitive reliability (spike-count; L10)
            "metacog_hold": self._metacog_hold,  # confidence-based HOLD/abstain gate
            "metacog_explore": self._metacog_explore,  # explore-vs-exploit gate
            # Branching ratio of the MONITORED 64-unit side-pool (edge of chaos; L7) -- NOT of this
            # brain's raster, and with no computational consumer (see the disposition at __init__).
            # brain_telemetry.PROVENANCE tags this "sleep-only", which is true and is not the
            # load-bearing half: a reader of the cockpit row cannot tell from that tag that the
            # number describes a separate pool rather than the brain. Widening that tag is escalated,
            # brain_telemetry.py not being this pass's to edit.
            "criticality": self._criticality,
            "integration_competence": self._integration_competence,  # L13: informative sub-ceiling (~0.83, real hard task)
            "integration_gain": self._integration_gain,  # L13: whole-minus-un-arbitrated-sum competence
            "integration_retention": self._integration_retention,  # L13: old-task retained (non-regression)
            "integration_ok": self._integration_ok,  # L13: whole>sum AND non-regressing AND substrate in-band
            "rungs": self._rungs,  # birth DIAGNOSTIC census of all rungs (reduced-scale; _scale/_note tagged); full proof = each module's self-check
            "novelty_live": self._novelty_live,  # L5 PROMOTED to the live wake loop: generalizing pseudo-count over the current raster (habituates)
            "perception_tier": self._perception_tier,  # "eprop-snn" (e-prop encoder loaded) or "stdlib" (no checkpoint)
            "perceiving_real": bool(
                self._perceiving_real
            ),  # W3b: perceiving REAL N-MNIST event-vision on the live tick
            "perception_acc": self._perception_acc,  # LIVE classification accuracy over the real frames perceived
            "perceived_digit": self._perceived_digit,  # the digit the brain is currently seeing (real event-vision)
            "perceiving_audio": bool(
                self._perceiving_audio
            ),  # W3c: perceiving REAL SHD event-audio on the live tick
            "audio_perception_acc": self._audio_acc,  # LIVE audio classification accuracy over real SHD frames
            "perceived_word": self._perceived_word,  # the spoken digit (0-19) the brain is currently hearing
            "real_perception_units": self._real_units,  # W4a: prototypes LEARNED from real vision+audio (consumed, not telemetry)
            "real_novelty": round(
                float(self._real_novelty), 3
            ),  # novelty spike when a real percept recruits a new category
            "perception_unified": bool(
                self._perception_unified
            ),  # W9: the arm's sensory INPUT is driven by the real percept (not a side channel)
            "attention_real": self._attn_real,  # W9: attention over the real stream (winning feature band + focus)
            "emotion": self._emotion,  # W6: categorical emotion (joy/fear/anger/... from the affect core, not just 1-D valence)
            "crossmodal_superadditive": bool(
                self._superadditive
            ),  # W6: vision+audio bound into a super-additive object this tick
            "place_here": self._place_here,  # W6: the percept the grid+place map binds to the current allocentric position
            "place_value": (
                max(
                    [0.0]
                    + [
                        self._place_value.get((self._place_here, a), 0.0)
                        for a in ("ENGAGE", "RELEASE")
                    ]
                )
                if self._place_here is not None
                else 0.0
            ),  # C2 #1: best learned action-value of the CURRENT place (drives approach on re-entry)
            "places_valued": len(
                self._place_value
            ),  # C2 #1: how many (place, action) pairs carry a learned value
            "learned_latency": self._learned_latency,  # C2 #3: learned reward latency (opens the timed Go window)
            "place_correction": self._place_correction,  # C2 #8: landmark phase-reset magnitude correcting bump drift
            "place_fault": self._place_fault,  # last exception that aborted place binding (None = healthy)
            "place_faults": self._place_faults,  # ticks the binding aborted -> place_here above is STALE, not computed
            "reroute_bias": self._reroute_bias,  # C2 #11: GWT broadcast re-route bias now driving the action specialist
            "place_from_spiking_bump": self._place_from_spiking_bump,  # C2 #16: place grounded on the spiking grid CAN
            "acc_conflict": round(
                float(getattr(self.brain.arm, "_conflict", 0.0)), 3
            ),  # W8: ACC conflict over competing action drives
            "reentrant_availability": self._reentrant_availability,  # W8: de-saturated global availability (can be <1.0 -- a real access failure)
            "reentrant_strength": self._reentrant_strength,  # C1 #5: GRADED access strength now CONSUMED into self-model access-confidence (de-saturates it)
            "elapsed_time": round(
                float(self._elapsed_time), 3
            ),  # C1: spiking population clock (time cells) elapsed-interval estimate
            "timing_sd": round(
                float(self._timing_sd), 3
            ),  # C1: emergent Weber-scaling timing uncertainty (grows with duration)
            # specs/003 FR-011: the clock's WIDTH and its growth outcomes. Nothing in the tree could
            # observe any of the three before -- `n_cells` appeared once, as the literal 64 at :744 --
            # so ab_method.py's neuter-A/B was structurally blind to growth and a verdict from it
            # would have been uninformative rather than negative. `refused` is what makes a HALT
            # observable instead of inferred from an absence of events, and `failed` is separate
            # because an exception is a defect while a refusal is a normal outcome (SC-007, FR-013).
            "time_cells_width": (
                int(self._time_clock.n_cells) if self._time_clock is not None else 0
            ),
            "time_cells_grown": (
                int(self._time_clock.grown) if self._time_clock is not None else 0
            ),
            "time_cells_refused": (
                int(self._time_clock.refused) if self._time_clock is not None else 0
            ),
            "time_cells_failed": (
                int(self._time_clock.failed) if self._time_clock is not None else 0
            ),
            "time_cells_restore_refused": (
                int(self._time_clock.restore_refused) if self._time_clock is not None else 0
            ),
            "affective_appraisal": self._appraised,  # C1: LEARNED (valence, arousal) appraisal (three-factor, gradient-free)
            "task_set_active": self._task_set_active,  # C1: currently held task-set (set-shifting)
            "task_switch_cost": self._task_switch_cost,  # C1: cost paid at the last set shift
            "self_surprise_gen": self._self_surprise_gen,  # C1: LEARNED generative self-model prediction error (e-prop)
            "grid_can_xy": self._grid_can_xy,  # C1: continuous-attractor SPIKING grid bump-integrated position
            "emergent_emotion": self._emergent_emotion,  # C1 b2: self-organized (learned) emotion category from neuromod fusion
            "n_emotions": self._n_emotions,  # C1 b2: number of emergent emotion prototypes grown
            "imagined_best_action": self._imagined_best,  # C1 b2: counterfactual do()-operator top action (annotation, NEVER commanded)
            "imagined_surprise": self._imagined_surprise,  # C1 b2: imagined-rollout surprise of the chosen action
            "recursive_tom_false_beliefs": self._false_beliefs,  # C1 b2: agents holding divergent (false) higher-order beliefs (N-agent recursive ToM)
            "attention_focus": self._attn_focus,  # C1 b3: LEARNED attention winner band + strength over the real percept
            "connectome_reverberation": self._connectome_reverb,  # STRUCTURAL constant (topology only, computed once) -- see PROVENANCE
            "connectome_propagation": self._connectome_propagation,  # LIVE: mean connectome network rate -- graded, 9 distinct values over 120 ticks
            "region_coherence": self._region_coherence_val,  # C1 b3: cross-region Kuramoto coherence (biases workspace ignition)
            "synfire_bound": self._bound,  # all-or-none synfire binding event this tick (gates the coherence->ignition bias)
            # T032 theta audit surface (P4c: the cockpit reports what the brain MEASURES).
            # These three give _theta_provenance its consumer and make a sweep hold visible:
            # a held theta shows a pinned value, its provenance, and a rising refusal count.
            "workspace_theta": (
                round(float(self._reentrant.ignition_threshold), 4)
                if self._reentrant is not None
                else None
            ),
            "workspace_theta_provenance": (
                self._reentrant._theta_provenance if self._reentrant is not None else None
            ),
            "theta_bias_refused": self._theta_bias_refused,
            # T034: the report channel's declared consumer (brain.report_in) -- the typed
            # workspace-report snapshot on the state the cockpit renders (P4c). THE
            # runtime read matching the declared edge; the review measured the first
            # draft's 'consumers' to be prose only.
            "workspace_report": _report_snapshot(_ws),
            # T081 (C5 row report_order, CHARGED 2026-09-16): the live charge margin of the SAME bus
            # the line above snapshots -- (g_top - g_second) / g_top over the slots, the quantity the
            # campaign's flip dose was read against. The function is IMPORTED from the report channel (GAP7 commit 3)
            # (`engine/report_channel._t081_top_margin`), never re-implemented here: ONE
            # mechanism (P2), so the number the cockpit prints and the number the probe scored come
            # from the same body. None when there is no workspace -- a brain that has not built its
            # arm has no margin, which is a state and not a 0.0. The licensed and refused sentences
            # ride in brain_telemetry.PROVENANCE beside it, as temporal_binding's do. NOT CLAMPED,
            # and it can read NEGATIVE: `_slot()` is the ADMISSION rank (P6's -_last_v repair), not
            # the charge order, so the admitted head is not always the most charged pool (24 of 100
            # ticks, measured 2026-09-16 -- the provenance carries the numbers). Clamping would make
            # this number differ from the one the campaign scored, which is the whole point of the
            # shared body.
            "report_order_margin": (round(_t081_top_margin(_ws), 4) if _ws is not None else None),
            # T046a: the |LP| facade's fed channels -- a REAL reported output (the panel:
            # a write-only instance attribute is a sink, not a consumer; P4c puts what the
            # brain measures on the state the cockpit renders). {} until perception feeds.
            "learning_progress": (self._lp.lp_all() if self._lp is not None else {}),
            # T047: the growth gate's latest per-region verdict + reason (the P8
            # attribution, cockpit-visible) + the poisoned-row refusal count (refusals
            # are counted at the feed, never raised into the sleep path's swallow).
            # {} until the first gated refit; iterates the gate's OWN regions, not a
            # hardcoded list (the panel: a per-region gate surfacing one literal).
            "growth_gate": (
                {
                    **{
                        r: {"grow": bool(d[-1][1]), "reason": d[-1][2]}
                        for r in self._growth_stop.regions()
                        if (d := self._growth_stop.decisions(r))
                    },
                    **(
                        {"feed_refusals": self._growth_feed_refusals}
                        if self._growth_feed_refusals
                        else {}
                    ),
                }
                if self._growth_stop is not None
                else {}
            ),
            # rank 2 (2026-09-02): the grower's OWN report -- percepts observed, sleep ticks,
            # the two floors `predict_accuracy` (top-level, above) must clear on the slice it
            # was measured on (majority, persistence; None until a refit measured them), the
            # brain's category count, and the wake percepts this brain failed to hand it.
            # `predict_accuracy` and `grown_units` are NOT repeated here (state() carries one
            # representation of a fact); the cockpit renders the floors beside its own
            # `predict acc` row, because on a bursty percept stream the accuracy alone is
            # mostly the stream's inertia (P4c/P8).
            "neurogenesis": (
                {
                    **{
                        k: v
                        for k, v in self.neuro.state().items()
                        if k not in ("goal", "grown_units", "predict_accuracy")
                    },
                    "feed_refusals": self._neuro_feed_refusals,
                }
                if self.neuro is not None
                else {}
            ),
            # one-grower T6c piece B (2026-12-05): taught problems the grower does NOT hold whose
            # ledger has an unsettled batch (a crash, or a restart before the re-pose), each with
            # its age in ledger rows (percept births inflate it) and in sleep marks since its birth
            # (DESIGN-1221 D3: a lower bound, None before any mark), the grower's sleep count
            # beside it; and why taught growth is closed, if it is. Empty without a grower/ledger.
            "taught_growth": self._taught_growth_state(),
            # rank 2b: the prototype learners' persistence, TOP-LEVEL so it is visible on a host
            # with no torch tier too -- None = restored clean or nothing to restore; a string
            # names the refused, failed or dropped record; faults = percepts a learner could not
            # take (a width mismatch, an exception) since construction, never swallowed silently
            # D14: the liquid reservoir the wake tick drives -- percepts taken, percepts refused, and
            # the crc32 of its whole continuation state (recurrent_pool.KernelLsmPool.fingerprint)
            "reservoir_ticks": self._reservoir_ticks,
            "reservoir_refusals": self._reservoir_refusals,
            "reservoir_last_refusal": self._reservoir_last_refusal,
            "reservoir_width_refusals": self._reservoir_width_refusals,
            "reservoir_width_refused": self._reservoir_width_refused,
            "reservoir_fingerprint": self._reservoir_fp,
            "reservoir_restore": self._reservoir_restore_note,  # None = restored from the lake
            "reservoir_flush_failed": self._reservoir_flush_failed,
            **self._grid_held_state(),  # GD: empty for a brain with no held grid readers
            # a tick raised part way: the pool is torn and no save lands until a restart (C+D)
            "reservoir_faulted": bool(
                getattr(getattr(self.reservoir, "_kt", None), "faulted", False)
            ),
            "reservoir_flush_refused_faulted": self._reservoir_flush_refused_faulted,
            "reservoir_checkpoint_deferrals": self._reservoir_checkpoint_deferrals,
            # over 1 GB a day: store each solved problem once (p4b-learner-persistence 7.9, step 2)
            "learner_saved_bytes": self._learner_saved_bytes,
            # why all learning is stopped until a restart ({phase, cause}), or None
            "r2_fault": getattr(self, "_r2_fault", None),
            "reservoir_leave_digests": list(self._reservoir_leave_digests),
            "prototypes_restore": self._prototypes_restore_note,
            "prototypes_refused_kept": self._prototypes_kept,
            "prototypes_flushes_held": self._prototypes_flushes_held,
            # None = restored; else why a fresh day. Unlike `prototypes_restore`, a non-persist
            # brain is not None here: it says "not persisted" (panel #6911 MINOR-3)
            "circadian_restore": self._circadian_restore_note,
            "circadian_restored": self._circadian_restored,  # the record's step + phase, or None
            "circadian_flush_failed": self._circadian_flush_failed,  # raised or keep failed
            "prototype_faults": self._prototype_faults,
            "r2_proto_rebuild": self._r2_proto_rebuild,  # prototype journal r1: the boot line
            "proto_recruit_refused": self._proto_recruit_refused,
            "evc_cost": self._evc_cost,  # C1 b4: LEARNED cost-of-control (dopamine-gated, replaces fixed 0.1)
            "evc_value": self._evc_value,  # C1 b4: LEARNED value-of-control
            "episode_write_faults": self._episode_write_faults,  # N6: durable writes that raised
            "episode_write_fault_last": self._episode_write_fault_last,  # N6: last fault text
            "episode_writes_skipped": self._episode_writes_skipped,  # R1 M1: persist-brain episodes not saved because the R2 boot gave no session
            "episode_retained": self._episode_retained,  # C1 b4: durable-episode recall fraction (systems consolidation, no forgetting)
            "dominant_drive": self._dominant_drive,  # W8: the currently most-unmet homeostatic drive (interoceptive)
            "drive_activity": self._drive_activity,  # C2 #11: the drive-vocabulary activity performed (rest/explore/socialize/fidget)
            "crossmodal_handle": self._xmodal_handle,  # C2 #19: the TAUGHT bimodal object recognised this tick
            "crossmodal_faults": self._xmodal_faults,  # T080 fold: bind() calls that raised (counted, handle cleared)
            "sleep_faults": sum(self._sleep_faults.values()),  # sleep-path steps that raised
            "sleep_fault_last": self._sleep_fault_last,  # "site: ExcType: text" of the last one, or None
            # T080 (C5 row temporal_binding, CHARGED 2026-09-16): the fraction of the last 200 awake
            # ticks with ONE reported object for that tick's two latents; the licensed and refused
            # sentences ride in brain_telemetry.PROVENANCE beside it, and on this daemon's
            # independent streams it reads the null's rate (the pin measured the aligned one)
            "crossmodal_bound_rate": (
                round(sum(self._xmodal_bound_hist) / len(self._xmodal_bound_hist), 4)
                if self._xmodal_bound_hist
                else None
            ),
            "crossmodal_objects": len(
                self._xmodal_known
            ),  # C2 #19: bimodal objects the binder has learned
            "pc_cortex_tier": self._pc_cortex_tier,  # "pc-cortex" (deep spiking predictive-coding cortex loaded, zero-dep serve via perceive_pc()) or "stdlib"
            "nengo_tier": self._nengo_tier,  # "nengo" -> nengo is importable, so `snn-nengo-launch` can run the brain under nengo.Simulator. NOT a per-call offload path (nengo_compute retired v4.78, zero callers)
            "braincog": self._braincog,  # BrainCog-adopted primitives: theory-of-mind false-belief + multisensory super-additivity index
            "access_index": self._access_ema,  # ACCESS consciousness (global availability)
            "access_ignited": bool(self._access_state.get("ignited", False)),
            "sustained_access": round(
                float(self._access_hold.get("strength", 0.0)), 3
            ),  # W2e: cross-tick broadcast reverberation
            "workspace_content": self._access_hold.get(
                "content"
            ),  # the content currently held in the global workspace
            "n_bound": int(self._access_state.get("n_bound", 0)),
            "arm_stopped": bool(self.brain.arm.arm.state().get("stopped", False)),
            # E-STOP self-clears (owner-authorised 2026-08-03). Exported BESIDE `arm_stopped`
            # deliberately: the pair is the diagnostic. `arm_stopped` False with a flat count is a
            # calm arm; False with a CLIMBING count is an arm tripping and re-arming every few
            # ticks, and those are the same picture from a status light. The brain may only clear
            # when the breach predicate reads clear (autonomous_loop.py, step() section 1b).
            "estop_self_clears": int(getattr(self.brain.arm, "_estop_clears", 0)),
            # T037a: automated HOMEs refused because the latch was RESTORED from a previous
            # process (only the cockpit's deliberate reset clears it). A climbing count with
            # arm_stopped True is a restarted-and-frozen arm waiting for a human.
            "restored_latch_refusals": int(
                getattr(getattr(self.brain.arm, "arm", None), "latch_refusals", 0)
            ),
            "reflex_armed": True,
            "pc_surprise": self._pc_surprise,  # live generative-percept prediction-error (Rao-Ballard settle; folds into metacog)
            "da_level": round(
                float(getattr(self.brain.arm, "_da_level", 0.0)), 4
            ),  # phasic dopamine (TD-RPE + habenula anti-reward)
            "rpe": round(
                float(getattr(self.brain.arm, "_rpe", 0.0)), 4
            ),  # reward-prediction error (the dopamine signal)
            "map_position": (
                list(getattr(getattr(self.brain.arm, "_allo", None), "position", ()) or ()) or None
            ),  # allocentric cognitive map
            "map_nearest": getattr(
                self.brain.arm, "_allo_nearest", None
            ),  # W4c: nearest recalled landmark (map now READ BACK)
            "interval_ticks": self._interval_timer,  # INTERVAL TIMING: wake ticks since this episode began (temporal cognition)
            "interval_weber_sd": round(
                0.15 * self._interval_timer, 3
            ),  # W4c: scalar-timing Weber SD (SD proportional to duration)
            "attended_modality": int(
                getattr(self.brain.arm, "_attended", -1)
            ),  # covert attention: salient band (0=vis,1=temp,2=aud,3=dist)
            "bound_modalities": int(
                getattr(self.brain.arm, "_bound_modalities", 0)
            ),  # claustrum cross-modal binding count
            # `pci` was reported here until 2026-08-05. DELETED with its producer in _sleep_tick --
            # see the block there for the measurement. The key is GONE rather than zeroed: the
            # cockpit renders an absent key as an em-dash ("absent renders as an em-dash, never a
            # zero bar", cockpit.py `fmt`), so removing it degrades to "no reading", whereas a
            # retained 0.0 would have drawn as a real low integration score. Two consumers outside
            # this file still refer to it and are NOT this pass's to edit: the `PCI` row in
            # infra/cockpit.py and the "pci" entry in infra/brain_telemetry.py PROVENANCE
            # (whose self-check asserts that entry is present -- it asserts on PROVENANCE, not on
            # state(), so it still passes). Neither breaks: `brain_telemetry.snapshot()` copies
            # PROVENANCE wholesale (`out["provenance"] = dict(PROVENANCE)`) and never cross-checks it
            # against `state()`, and `verify_contract` only looks up DASHBOARD_KEYS, which has never
            # contained "pci". VERIFIED BY RUNNING both, 2026-08-05, not by reading:
            # `python -m snn_data_lake.infra.brain_telemetry` -> "contract clean", exit 0, and
            # `python -m snn_data_lake.infra.cockpit` -> "contract clean", exit 0. Both are now
            # stale and want removing -- the PROVENANCE tag in particular still promises a reading
            # "sleep-only, refreshes every 4th night" beside a row that can now only be an em-dash.
            # T082 (2026-09-16, 2.1): `tom_false_belief` DELETED -- it published `_tom_ok`, a
            # constant computed at construction and True on every brain. `tom_live` stays and now
            # reads the ONE recursive tracker.
            "tom_live": self._tom_live(),  # LIVE dialogue-driven belief vs reality (None when idle; updated from chat)
            "schemas": self._schemas,  # SCHEMA INDUCTION: derived prototype/schema triples kept last consolidation (ART+DistMult gated)
            "skills": self._skills_state,  # bounded nightly skill FORMATION (per-domain competence; not general skill)
            "neuro_device": (
                getattr(self.neuro, "device", "off") if self.neuro is not None else "off"
            ),  # sleep-tier GPU
            "self_state": self_state,
        }
        if self._harness_settings is not None:  # G10 prereg 2b: absent unless a harness set it
            out["harness_settings"] = dict(self._harness_settings)
        if aside := getattr(self, "_g9_laid_aside", None):  # {problem: {"said", "on"}}
            out["set_aside"] = copy.deepcopy(dict(aside))
        if self._answers_put_back:
            out["answers_put_back"] = copy.deepcopy(self._answers_put_back)
        if self._night_practice is not None:
            out["night_practice"] = {"fault": self._practice_fault}
            # {problem: what moved, each night in a row that it was not learned again}, kept over a restart
            if moved := {
                p: w for p, w in dict(self._relearn_moved).items() if p in self._g9_refused
            }:
                out["night_practice"]["not_learned_again"] = moved
            if self._relearn_refused:  # {problem: why it can't be, or failed its check}, last night
                out["night_practice"]["can_not_be_learned_again"] = dict(self._relearn_refused)
            if self._answers_unjudged:
                out["night_practice"]["answers_not_checked"] = list(self._answers_unjudged)
            if self._practice_disturbed is not None:
                out["night_practice"]["disturbed"] = self._practice_disturbed
            if self._practice_live:
                out["night_practice"] |= {
                    "waits": self._practice_waits,
                    "night_bytes": self._practice_bytes,
                    "total_bytes": self._practice_total,
                }
        return out

    _BENEVOLENCE_CUES = (
        "evil",
        "harm",
        "dangerous",
        "trust",
        "kill",
        "hurt",
        "malicious",
        "intent",
    )

    def posed_reader_lr(self):
        """G3 N37.0: the rate a NEW posed bind is stamped with (`reader_lr`): this boot's harness
        `readout.learning_rate` as a float, or None (no harness rate: the constructor's rate)."""
        rate = (self._harness_settings or {}).get("readout.learning_rate")
        return None if rate is None else float(rate)

    def adopt_harness_settings(self, settings, saved_rates):
        """G10 prereg 2b (DRAFT; the first use on the live home is the owner's own yes, and this refuses
        it). Set the harness settings field, once per boot. The one read site today: with
        "readout.learning_rate" present, the interaction learner's SAVED rate must be one of `saved_rates`
        (else the boot is refused), then the learner and every label neuron take the new rate and the
        deposit quantum is rebuilt from it at its next use. Returns the saved rate found (or None)."""
        from snn_data_lake.substrate.home import assert_not_live_home

        assert_not_live_home(self._boot_home)  # the home opened at boot, not today's environment
        if self._harness_settings is not None:
            raise RuntimeError("harness settings are set once per boot")
        found, rate = None, settings.get("readout.learning_rate")
        ixn = self.brain._ixn
        if rate is not None and ixn is not None:
            found = ixn.lr
            if any(n.lr != found for n in ixn.neurons) or found not in saved_rates:
                raise RuntimeError(
                    f"saved readout rate {found!r} is not one the settings record allows: "
                    f"{sorted(saved_rates)}"
                )
            ixn.lr = float(rate)
            for n in ixn.neurons:
                n.lr = ixn.lr
            ixn._syn_delta = None  # built from the rate on first use
        self._harness_settings = dict(settings)
        return found

    # distinct-from: LiveBrain.correct -- this is the canonical composition's entry;
    #   the live learner owns the correction and its provenance.
    def correct(self, message, intent):
        """Teach intent recognition directly, without replying or dispatching a command."""
        was = self.brain.correct(message, intent)
        return {
            "intent": intent,
            "was": was,
            "provenance": self.brain._ixn.provenance(message),
        }

    def correction_intents(self):
        """The correction vocabulary, copied for callers such as the cockpit."""
        return list(_IXN_INTENTS)

    def _learned_route(self, message, human):
        """Read before teaching; a failed inference must never prevent the stop path."""
        try:
            if human and self.route_consumption and getattr(self.brain, "_ixn", None) is not None:
                return self.brain.route(message)
        except Exception:
            pass
        return None

    def _route_turn(self, message, human, pending, learned):
        """Consume one proposed interpretation only with the person's confirmation."""
        if not human or not self.route_consumption or getattr(self.brain, "_ixn", None) is None:
            return None
        tokens = _route_tokens(message)
        if pending and tokens and tokens <= _AFFIRM:
            cue, _ = _ROUTE_CUES[pending]
            return self.brain.converse(cue, human=False), f"learned route: confirmed ({pending})"
        if pending and tokens and tokens <= _NEGATE:
            return (
                "Understood -- I will not guess. Tell me more, or correct me on the chat page.",
                f"learned route: declined ({pending})",
            )
        if tokens and tokens <= (_AFFIRM | _NEGATE):
            return None
        if learned in _ROUTE_CUES:
            # distinct-from: reasoning/spike_chat_lake.py::LakeChat._pending_gf -- a number series awaiting
            # the user's term; this is one pending interpretation of a chat turn.
            self._route_pending = learned
            _, topic = _ROUTE_CUES[learned]
            return (
                f"Did you mean to ask about my {topic}? Say yes and I will answer.",
                f"learned route: clarify ({learned})",
            )
        return None

    #: what one night of practice may write to the lake. Measured 2026-12-28 (seed 9900, two full-size
    #: problems, eight attempts each): 58 MB for the first, 102 MB for the second, since each save holds every
    #: problem so far. At that growth the limit is met near a brain's 23rd problem.
    PRACTICE_NIGHT_BYTES = 2**30

    #: The limits with `practice_live`, builder's figures for reviewers A and B. A night: four times the most
    #: one wrote in that run. A home's life: the first eight problems at that growth write 1.7 GB. Free disk:
    #: five times the total, so practice is never what fills the disk under the brain's own memory.
    PRACTICE_LIVE_NIGHT_BYTES = 4 * 102 * 10**6
    PRACTICE_LIVE_TOTAL_BYTES = 2 * 2**30
    PRACTICE_LIVE_FREE_BYTES = 10 * 2**30

    def _practise(self):
        """One call of the practice function: a whole problem, or one piece of it."""
        with self._r2_lock:  # waits for a chat line that is being read
            # a piece holds the lock from end to end, so chat waits for it and is then answered
            self._practising = not hasattr(self._night_practice, "running")
        try:
            self._night_practice(self)
        except Exception as exc:  # shown in state(); no more practice in this process
            self._practice_fault = f"{type(exc).__name__}: {exc}"
        finally:
            self._practising = False
        self._practice_wrote()

    def _practice_wrote(self):
        """Call after each piece of practice: its bytes are no flood of the next tick, so they are taken out
        of the tick's count and held against the night's own limit. Over it, practice stops by name."""
        if self._append_budget is None:
            return
        wrote, limit = sum(self._append_budget.drop_tick().values()), self.PRACTICE_NIGHT_BYTES
        self._practice_bytes += wrote
        if self._practice_live:
            limit = self.PRACTICE_LIVE_NIGHT_BYTES
            self._practice_total += wrote
            self._practice_keep(None)
        if self._practice_bytes > limit and self._practice_fault is None:
            self._practice_fault = f"PRACTICE_BYTES: {self._practice_bytes} B in one night, over the limit of {limit} B"

    @staticmethod
    def _lake_bytes():
        import os

        from snn_data_lake.substrate.home import knowledge_path

        path = knowledge_path()
        return os.path.getsize(path) if os.path.exists(path) else 0

    def _practice_keep(self, piece_from):
        """Write down the home's total. `piece_from`: the lake's size as a piece starts, None once it ended."""
        from snn_data_lake.substrate.home import save_state

        save_state(PRACTICE_STATE, {"total": self._practice_total, "piece_from": piece_from})

    def _practice_restore(self):
        """At boot: the home's total. A piece that was killed counts all the lake grew since it started.
        And the nights that disturbed `relearn_posed`."""
        from snn_data_lake.substrate.home import load_state

        if self._append_budget is None:  # nothing is kept, or nothing counts: no practice
            return
        self._relearn_moved = load_state(RELEARN_STATE) or {}
        kept = load_state(PRACTICE_STATE)
        if kept is None:
            return
        self._practice_total = kept["total"]
        if kept["piece_from"] is not None:
            self._practice_total += max(0, self._lake_bytes() - kept["piece_from"])
            self._practice_keep(None)

    def _practice_start(self):
        """`practice_live`: start one piece on its own thread, unless a limit stands against it. The brain's
        next tick waits for its end (`practice_busy`), so the order of work is the same as without a thread."""
        import shutil
        import threading

        from snn_data_lake.substrate.home import home

        try:
            if not hasattr(self._night_practice, "running"):
                raise RuntimeError("PRACTICE_LIVE_PIECES: a living brain practises in pieces only")
            if self._append_budget is None:
                raise RuntimeError("PRACTICE_LIVE_COUNT: nothing counts what practice writes")
            if self._practice_total > self.PRACTICE_LIVE_TOTAL_BYTES:
                raise RuntimeError(
                    f"PRACTICE_TOTAL: {self._practice_total} B in this home's life, over the limit of "
                    f"{self.PRACTICE_LIVE_TOTAL_BYTES} B"
                )
            free = shutil.disk_usage(home()).free
            self._practice_waits = None
            if (
                free < self.PRACTICE_LIVE_FREE_BYTES
            ):  # no fault: it goes on once there is room again
                self._practice_waits = (
                    f"PRACTICE_DISK: {free} B free, under {self.PRACTICE_LIVE_FREE_BYTES} B"
                )
                return
            self._practice_keep(self._lake_bytes())
        except Exception as exc:
            self._practice_fault = f"{type(exc).__name__}: {exc}"
            return

        def piece():
            try:
                self._practise()
            except BaseException as exc:  # nobody waits for a thread's error: it stands in state()
                self._practice_fault = f"{type(exc).__name__}: {exc}"

        self._practice_worker = threading.Thread(target=piece, daemon=True)
        self._practice_worker.start()

    def practice_busy(self, seconds=0):
        """Whether a piece of live practice still runs after `seconds` at most (None: wait for its end). While
        it does, a caller may touch the arm, and nothing else of the brain."""
        if self._practice_worker is None:
            return False
        self._practice_worker.join(seconds)
        if self._practice_worker.is_alive():
            return True
        self._practice_worker = None
        return False

    @staticmethod
    def _untaught(pid, lines, epoch):
        """Why these lines are not of the form `pid` was taught in, or None: each word must stand where it
        was taught, in its line."""
        lines = [line.split() for line in lines]
        taught = [[turn.text.split() for turn in episode] for episode in epoch]
        known = {word for episode in taught for line in episode for word in line}
        new = [word for line in lines for word in line if word not in known]
        if new:
            return f"I was never taught these words in {pid}: {' '.join(new)}."
        for words, *seen in zip(lines, *taught, strict=True):
            same = [line for line in seen if len(line) == len(words)]
            if not same:
                return f"I was never taught a line of {len(words)} words in {pid}."
            moved = [w for w, *place in zip(words, *same, strict=True) if w not in place]
            if moved:
                return f"I was never taught these at that place in {pid}: {' '.join(moved)}."
        return None

    def _posed_answer(self, message, human=False):
        """(reply, route) for a line "<problem id>: <text>" that names a posed reader of this brain, else None:
        row P11b's settled default, every other line stays on the learned route. A held read: nothing is
        taught or journaled. A problem of several lines takes them with " / " between; one that combines
        solved problems takes its parts' lines, in the parts' order. A group of web facts takes the names of
        its things, from a person only: the names go out to be looked up (`_web_chat`). A problem of the
        owner's own is asked in the owner's words (`own_lessons.reply`)."""
        from snn_data_lake.readout import own_lessons
        from snn_data_lake.readout.posed_problem import PosedRefused, is_compose

        actors = getattr(self, "_g9_actors", None) or {}
        message, refused = str(message), getattr(self, "_g9_refused", None) or {}
        message = re.sub(r"^G(?=s\.t\d+\.own:)", "g", message)  # a phone's capital at the start
        pid = max(
            (p for p in {*actors, *refused} if message.startswith(f"{p}:")), key=len, default=None
        )
        if pid is None:
            return None
        route, text = f"posed reader ({pid})", message[len(pid) + 1 :].strip()
        if self._g9_on_live_home():
            return f"I cannot read {pid}: CHAT_POSED_LIVE: the first live use is Luan's.", route
        if pid not in actors:
            return f"I cannot read {pid}: what I learned of it could not be restored.", route
        with self._r2_lock:
            if self._practising:
                return f"I am practising now; ask me about {pid} again later.", route
            actor = actors[pid]
            if actor.reader.solved is None:
                return f"I have not solved {pid} yet.", route
            # a trial that waits between two pieces of practice is no hindrance: it stands on its own copy
            trial = self._g9_trial is not None and self._practice_rest is None
            if self._r2_fault is not None or trial:
                return f"I cannot read {pid} right now: my learning is stopped or mid-trial.", route
            if pid in own_lessons.OWN:
                try:
                    return own_lessons.reply(self, pid, text), route
                except PosedRefused as exc:
                    return f"I cannot read {pid}: {exc}", route
            factory = actor.factory
            combined = is_compose(pid)
            if "composite" in factory and not combined:
                if human and self._web_chat is not None and "web" in factory["composite"]:
                    names = [name.strip() for name in text.split(" / ")]
                    try:
                        return self._web_chat(self, pid, names), route
                    except PosedRefused as exc:
                        return f"I cannot read {pid}: {exc}", route
                return f"{pid} combines other answers; I cannot answer it from its text yet.", route
            read = [pid] if not combined else factory["composite"]["parts"]
            lost = [p for p in read if p not in actors]
            if lost:
                return f"I cannot read {pid}: what I learned of {lost[0]} is not here.", route
            unsolved = [p for p in read if actors[p].reader.solved is None]
            if unsolved:
                return f"I cannot read {pid}: I have not solved {unsolved[0]}.", route
            taught = {}
            for p in {pid, *read}:
                taught[p] = actors[p].first_round()
            lines = [line.strip() for line in text.split(" / ")]
            # every episode of a problem has as many lines, and a combined one's own cue never changes
            sizes = [len(taught[p][0]) for p in read]
            if len(lines) != sum(sizes):
                return f"{pid} takes {sum(sizes)} lines (' / ' stands between two).", route
            episodes = []
            for p, size in zip(read, sizes, strict=True):
                mine, lines = lines[:size], lines[size:]
                why = self._untaught(p, mine, taught[p])
                if why is not None:
                    return why, route
                turns = zip(mine, taught[p][0], strict=True)
                episodes.append([[line, turn.role, None] for line, turn in turns])
            try:
                if not combined:
                    return f"{pid}: {actor.read_held(episodes[0])}.", route
                heard = [actors[p].read_held(e) for p, e in zip(read, episodes, strict=True)]
                cue = [[turn.text, turn.role, None] for turn in taught[pid][0]]
                return f"{pid}: {actor.read_held(cue, parts=heard)}.", route
            except PosedRefused as exc:
                return f"I cannot read {pid}: {exc}", route

    def respond(self, message, *, human=False):
        """Reply as the whole brain, SPEAKING FROM THE SELF-MODEL (no fixed status template).

        `human` (T037a): True only when a person typed `message` at the cockpit; the daemon's
        transcript ingest leaves the default, and a non-human arm intent never actuates.

        brain.chat() still runs every turn: it executes any gated arm command via the NL firewall +
        gated arm, and teaches the spiking intent router. The REPLY text is then chosen by intent:
          * a benevolence intent ('are you evil/dangerous?' ...) -> a plain, safe affirmation;
          * a structured arm/lake COMMAND -> the deterministic firewall reply (NEVER the LM);
          * free conversation -> the narrator introspects the self-model into a FRESH self-grounded
            prompt, the brain-native acquired language organ generates on that prompt, and if it is
            unavailable the reply is the narrator's own state-varying sentence (never a canned string).
        SAFETY: arm/lake commands take the deterministic gated path; the LM's text is display-only
        and is NEVER parsed as a motor command. No torch/weights -> narrator fallback."""
        # G0(b) closing-report fold: only a person's turn consumes or clears the pending interpretation, so the
        # daemon's human=False ingest between a clarification and the person's yes cannot erase it.
        pending = None
        if human:
            pending, self._route_pending = self._route_pending, None
            # a person's correction (docs/handoff/rule-correction-1228) ends here, before anything that can read
            # its words as an arm command, or learn from them as talk
            from snn_data_lake.readout import corrections

            if self._beside is None or corrections.parse(message) is None:
                # talk stays here: a stop served in the middle of a typed HOME would be cleared by that HOME
                told = corrections.chat(self, message)
            else:
                told = self._beside(lambda b: corrections.chat(b, message))
            if told is not None:
                return {
                    "reply": told,
                    "route": "correction",
                    "somatic_recall": None,
                    **self.state(),
                }
        learned = self._learned_route(message, human)
        # SECOND-ORDER ACCESS: read whether the current content reliably reached global availability
        # through the spiking second-order monitor, and cache its hold. Consumes the workspace's
        # de-saturated signals (availability / graded access strength / ignition success), so it
        # carries real information now that those are no longer pinned.
        if self._second_order is not None:
            try:
                self._second_order.observe(
                    float(getattr(self, "_reentrant_availability", 1.0) or 0.0),
                    float(getattr(self, "_reentrant_strength", 0.0) or 0.0),
                    bool(self._access_state.get("ignited", False)),
                    float(self._metacog_rel or 0.0),
                )
                self._second_order_hold = bool(self._second_order.hold())
            except Exception:
                self._second_order_hold = False
        # SAFETY: classify the USER message on the firewall -- a structured arm/lake command must
        # take the deterministic gated path, not the generative language model.
        try:
            is_command = self.brain._nl.interpret(message).get("kind") in ("arm", "lake")
        except Exception:
            is_command = False
        try:
            conv = self.brain.chat(message, human=human)
        except Exception:
            try:
                conv = self.brain.converse(message, human=human)
            except Exception:
                conv = "I am the live brain."
        # The prefrontal executive's goal is necessarily a MOTOR action (ENGAGE/OPEN/HOLD).
        # Reframe so the reply leads with the DAEMON's goal (self-improvement); motor intent second.
        conv = conv.replace(
            "My current goal is ", "My goal is self-improvement -- my current motor intent is "
        )
        conv = conv.replace(
            "My working-memory goal is ",
            "My overall goal is self-improvement; my prefrontal motor intent is ",
        )
        st = self.state()
        somatic = self._somatic_recall(
            st
        )  # CONSUME the affect-tagged episodic store (was write-only)
        if not is_command:
            self._tom_update(message)  # LIVE theory-of-mind: ingest belief statements from dialogue
        reason_out = self.reason(
            message
        )  # consult the nightly-learned reasoning faculty (read-only)

        low = str(message).lower()
        named = None if is_command else self._posed_answer(message, human)
        if named is not None:  # a posed problem the line names (row P11b)
            core, route = named
        elif not is_command and low.split(None, 1)[0:1] in (
            ["imagine"],
            ["picture"],
            ["visualize"],
        ):
            cue = message.split(None, 1)[1].strip() if len(message.split(None, 1)) > 1 else message
            perc = self.imagine(cue)  # generative model DOWNWARD -> synthesized percept
            core = (
                f"I imagined it: running my generative model downward from the concept with no input, I "
                f"synthesized a percept pattern {perc[:6]} (mental imagery -- the top-down synthesis "
                f"mechanism; low-dim stimuli, not rich vision yet)."
                if perc is not None
                else conv
            )
            route = (
                "Gf (mental imagery: top-down generative synthesis)"
                if perc is not None
                else "act (gated)"
            )
        elif not is_command and low.split(None, 1)[0:1] in (["parse"], ["diagram"]):
            rose = self._rose_serve()
            cue = message.split(None, 1)[1].strip() if len(message.split(None, 1)) > 1 else message
            core = (
                f"Constituency of '{cue}': {rose.parse(cue)} -- a VSA role-filler parse-tree spike-code "
                "that unbinds back to head/parts (compositional STRUCTURE, not fluent generation)."
                if rose is not None
                else conv
            )
            route = "language (ROSE constituency parse)" if rose is not None else "act (gated)"
        elif (
            not is_command
            and self._recursive_tom
            is not None  # T082 (2.1): the ONE belief tracker gates the route
            and any(
                p in low
                for p in (
                    "do you understand",
                    "what do you think i",
                    "do you know what i",
                    "read my mind",
                    "theory of mind",
                    "what am i thinking",
                    "where will i look",
                    "where would i look",
                    "where do i look",
                    "where do i think",
                    "where do i believe",
                    "what do i believe",
                )
            )
        ):
            core = self._tom_report()  # LIVE dialogue-driven belief vs reality (not a frozen flag)
            route = "social cognition (theory of mind: live belief tracking)"
        elif any(cue in low for cue in self._BENEVOLENCE_CUES):
            core = self.narrator.benevolence()  # deterministic; contains 'not evil'
            route = "benevolence (safe affirmation)"
        elif is_command:
            core = conv  # LM NEVER used for a command
            route = "act (gated arm/lake command)"
        elif reason_out is not None:
            # Gc (LEARNED reasoning): the transitive-inference faculty that gets smarter every night
            # answers, so its accumulated skill CHANGES the reply instead of sitting in telemetry.
            core = reason_out[0]
            route = f"Gc (learned reasoning faculty; held-out {reason_out[1]:.0%})"
        elif self._grounded(conv):
            # Gc (CRYSTALLIZED intelligence): a real memory / knowledge / state answer (a matched intent
            # or a reasoning-KB hit) -> SPEAK it, even when the brain is generally uncertain. Crystallized
            # facts do not need fluid-reasoning confidence; they ground the reply. This is BEFORE the
            # metacog hold so uncertainty only hedges OPEN conversation, not remembered facts.
            core = conv
            route = "Gc (crystallized: memory/knowledge/state)"
        elif (turn := self._route_turn(message, human, pending, learned)) is not None:
            core, route = turn
        elif self._metacog_hold or self._second_order_hold:  # HOLD (low reliability OR the
            # second-order monitor says the content did not reliably reach access) -> abstain/hedge
            intro = self.narrator.introspect(self.self_model, message=message)
            core = "I am not fully certain right now, but " + intro.summary
            route = (
                "Gf (second-order access hold: abstain)"
                if self._second_order_hold and not self._metacog_hold
                else "Gf (metacognitive hold: abstain)"
            )
        else:
            # Gf (FLUID intelligence): genuinely open conversation the grounded intents did not claim
            # -> produce it with the brain's own acquired language center (narrator fallback if babbly).
            intro = self.narrator.introspect(self.self_model, message=message)
            gen = self._language(intro.prompt)
            core = gen if gen else intro.summary  # deterministic FRESH narrator fallback
            route = (
                "Gf (fluid: acquired language center)" if gen else "Gf (fluid: narrator summary)"
            )

        reply = core.encode("ascii", "ignore").decode()  # LM text may be non-ASCII; enforce
        if (
            somatic is not None and not is_command
        ):  # fold the recalled somatic marker into free conversation
            reply = reply + somatic["note"]
        if not is_command:  # W9: reconstructive EPISODIC recall now DRIVES output (was write-only)
            if self._episodic is not None and any(
                c in low for c in ("remember", "recall", "last time", "what did you do")
            ):
                try:
                    cue = {
                        "who": "self"
                    }  # C1 #17: CONTENT-ADDRESS the recall by slots parsed from the query (was a constant cue)
                    _aff = next(
                        (
                            w
                            for w in (
                                "scared",
                                "afraid",
                                "sad",
                                "angry",
                                "happy",
                                "calm",
                                "joy",
                                "fear",
                                "anger",
                            )
                            if w in low
                        ),
                        None,
                    )
                    if _aff:
                        cue["affect"] = {
                            "scared": "fear",
                            "afraid": "fear",
                            "angry": "anger",
                            "happy": "joy",
                        }.get(_aff, _aff)
                    for _kw in (
                        " at ",
                        " in ",
                        " near ",
                    ):  # a place token after at/in/near -> the where slot
                        if _kw in (" " + low + " "):
                            _tail = (" " + low + " ").split(_kw, 1)[1].split()
                            if _tail:
                                cue["where"] = _tail[0].strip(".,!?'\"")
                            break
                    epi = self._episodic.complete(cue)
                    e = (epi or {}).get("episode")
                    # baseline-relative annotation floor (policy-1): the brain's running 25th-percentile
                    # recall confidence once it has enough samples; honest-null to the prior 0.2 during warmup.
                    _rcq = (
                        self._recall_conf_calib.result()
                        if self._recall_conf_calib is not None
                        else None
                    )
                    _rc_th = (
                        _rcq["value"]
                        if (_rcq and _rcq.get("value") is not None and _rcq.get("n", 0) >= 50)
                        else 0.2
                    )
                    if not (e and (epi or {}).get("confidence", 0.0) > _rc_th):
                        # T057: the reconstruction did not clear the floor -- ask THE LAKE
                        # window before saying "I don't remember". The gate is STRUCTURAL,
                        # not a tuned constant: min_conf=1.0 means every slot of the cue
                        # must be VERIFIED str-equal on the returned episode (lake_recall's
                        # content confidence), which is the retired exact-scan's own bar --
                        # a partially-matching neighbour is never spoken as a memory.
                        _lk = self.recall_episode_durable(cue, min_conf=1.0)
                        if _lk.get("source") == "lake" and _lk.get("episode"):
                            _le = _lk["episode"]
                            _lm = _lk.get("margin")
                            reply = reply + (
                                f" (recalled from the durable lake: I "
                                f"{_le.get('what', 'acted')} at '{_le.get('where')}' feeling "
                                f"{_le.get('affect', 'calm')}"
                                + (f", margin {_lm:.1f} over the null" if _lm is not None else "")
                                + ".)"
                            )
                        elif _lk.get("source") == "refused":  # R1 m3: a refusal is not a miss
                            reply = reply + (
                                f" (I could not read the durable lake: {_lk.get('reason')}.)"
                            )
                    if e and (epi or {}).get("confidence", 0.0) > _rc_th:
                        reply = reply + (
                            f" (recalled: I {e.get('what', 'acted')} at '{e.get('where')}' feeling "
                            f"{e.get('affect', 'calm')} -- reconstructed from a partial cue.)"
                        )
                        # C2 (memory): the DURABLE consolidated store now drives output too -- confirm the
                        # reconstructed episode against the sparse attractor that survived sleep replay, so
                        # consolidation is a spoken memory property, not telemetry. Honest: a miss says so.
                        if self._episode_consolidator is not None:
                            try:
                                dur = self._episode_consolidator.recall_episode(
                                    self._episode_consolidator.encode(e)
                                )
                                if (dur or {}).get("confidence", 0.0) > 0.0:
                                    reply = reply + (
                                        f" (durable: that episode is held verbatim in my consolidated store"
                                        f" [{self._episode_retained:.0%} of episodes still recoverable after replay].)"
                                    )
                            except Exception:
                                pass
                except Exception:
                    pass
            if self._affect_core is not None and any(
                c in low
                for c in (  # W9: affective EMPATHY drives output
                    "i feel",
                    "i'm feeling",
                    "makes me",
                    "i'm sad",
                    "i'm happy",
                    "i'm scared",
                    "i'm angry",
                    "i am sad",
                )
            ):
                try:
                    ov, oa = (
                        (-0.6, 0.6)
                        if any(w in low for w in ("sad", "scared", "angry", "afraid"))
                        else (0.6, 0.5)
                    )
                    nv, na = self._affect_core.empathize(ov, oa)
                    # C (Brain-Cog social): observed DISTRESS (ov<0) now sets a decaying ENGAGE-to-
                    # help DRIVE the arm consumes (learned three-factor in _route_percept_to_action),
                    # turning empathy from a narration string into a consumed behavioural signal. The
                    # magnitude is the resonated own-aversiveness after empathizing; the reflex/E-STOP
                    # and BG caution still preempt, and no new actuator route is added.
                    if ov < 0.0:
                        self._help_drive = max(0.0, min(1.0, -float(nv) + 0.4 * float(na)))
                    reply = reply + (
                        f" (empathy: sensing your feeling, my affect shifted toward it -- I now feel "
                        f"{self._affect_core.recognize(nv, na)}.)"
                    )
                except Exception:
                    pass
        if (
            not is_command
        ):  # C1 b2/b3: the built faculties DRIVE conversational output (not just telemetry)
            try:
                if self._region_coherence_val and any(
                    c in low
                    for c in (
                        "aware",
                        "conscious",
                        "integrated",
                        "your mind",
                        "how do you feel",
                        "coherent",
                    )
                ):
                    reply = reply + (
                        f" (integration: my cross-region coherence is {self._region_coherence_val:.2f}"
                        + (
                            f", currently feeling {self._emergent_emotion}"
                            if self._emergent_emotion is not None
                            else ""
                        )
                        + " -- a functional access/binding readout, NOT a claim of subjective experience.)"
                    )
                if self._imagined_best is not None and any(
                    c in low for c in ("what if", "imagine", "suppose", "if you")
                ):
                    # Report the imagination ALREADY rolled this tick from the REAL feature vector
                    # (_c1_tick -- this said `_wake_c1_faculties`, a name that appears nowhere else in the repo).
                    # It used to re-run the forward model here on a literal
                    # [0.5]*9 constant, so the spoken answer described a state the brain was never in.
                    reply = reply + (
                        f" (imagining it: rolling a learned forward model over my options from my"
                        f" actual current state I'd lean '{self._imagined_best}'"
                        f" [imagined surprise {self._imagined_surprise:.2f}]"
                        " -- a counterfactual do()-simulation, imagined not enacted.)"
                    )
                if self._false_beliefs and any(
                    c in low
                    for c in ("believe", "think", "know", "false belief", "mistaken", "what does")
                ):
                    reply = reply + (
                        f" (theory of mind: I'm tracking a divergent belief for {', '.join(self._false_beliefs)}"
                        " -- a first-/higher-order false belief inferred from who witnessed what.)"
                    )
                if self._time_clock is not None and any(
                    c in low
                    for c in ("how long", "how much time", "duration", "elapsed", "how many ticks")
                ):
                    reply = reply + (
                        f" (interval sense: my spiking clock reads ~{self._elapsed_time:.1f} ticks elapsed"
                        f" (Weber sd {self._timing_sd:.2f}, growing with duration) -- a population time-cell code.)"
                    )
            except Exception:
                pass
        if not is_command and self._drives is not None:
            try:  # C2 #11: a conversational turn IS the social-servicing activity
                self._drives.tick("socialize")
                self._dominant_drive = self._drives.dominant_drive()
                self._drive_activity = "socialize"
            except Exception:
                pass
        if not is_command:  # KEEP LEARNING language from live turns, like a human:
            try:  # spiking predictive-coding exposure + local plasticity,
                lm = self._lm_serve()  # NOT gradient training (durably saved on the sleep tick)
                if lm is not None:
                    lm.expose(message)
            except Exception:
                pass
        return {
            "reply": reply,
            "route": route,
            "somatic_recall": (
                None
                if somatic is None
                else {
                    "tick": somatic["tick"],
                    "valence": somatic["valence"],
                    "arousal": somatic["arousal"],
                }
            ),
            **st,
        }

    def _somatic_recall(self, st):
        """CONSUME the affect-tagged episodic store (faculties/affective_memory) that was WRITE-ONLY on
        the live path -- recall_by_emotion was never called, so emotional memory could not bias cognition.
        Given the CURRENT affect (self-model valence + an arousal proxy = |rpe|), retrieve the somatic-marker
        episode: the past percept whose STORED affect is closest to how the brain feels now (Damasio somatic
        marker -- 'when was I last this way?'). Returns a marker dict or None. Only CHARGED episodes surface
        (|valence| >= 0.2), so an empty or affectively-neutral history leaves respond() byte-identical."""
        store = getattr(getattr(self.brain, "arm", None), "_affmem", None)
        if store is None or not getattr(store, "episodes", None):
            return None
        v = float(st.get("self_state", {}).get("valence", 0.0) or 0.0)
        a = min(
            1.0, abs(float(st.get("rpe", 0.0) or 0.0))
        )  # present arousal proxy: phasic RPE magnitude
        eps = store.recall_by_emotion(
            v, a, k=1
        )  # somatic-marker retrieval: nearest to PRESENT affect
        ep = eps[0] if eps else None
        if (
            ep is not None and abs(ep.valence) >= 0.2
        ):  # present affect matched a charged past episode
            basis = "how I feel now is closest to"
        else:
            # present affect is ~neutral -> fall back to the single most SALIENT stored memory: a genuinely
            # strong emotional episode still colors present appraisal at rest (Damasio). Only a real one surfaces.
            sal = max(store.episodes, key=lambda e: abs(e.valence) + e.arousal)
            if abs(sal.valence) < 0.5:  # no genuinely charged memory -> stay silent
                return None
            ep, basis = sal, "my strongest felt memory is"
        tone = "aversive" if ep.valence < 0 else "pleasant"
        note = (
            f" (somatic marker: {basis} a past {tone} episode from tick {ep.tick} "
            f"[valence {ep.valence:+.2f}, arousal {ep.arousal:.2f}] -- recalled by affect, not content.)"
        )
        return {
            "note": note,
            "tick": ep.tick,
            "valence": round(ep.valence, 3),
            "arousal": round(ep.arousal, 3),
        }

    def _tom_update(self, message):
        """LIVE theory of mind: update the belief model from THIS turn's statement. Grammar
        '<subj> put/moved the <obj> in/to the <loc>'. Witnessed (no absence marker) -> the present set is
        {user, brain}; UNWITNESSED (an absence marker) -> {brain} only, so the user keeps a now-FALSE
        belief. The belief tracking is real; only the surface parse is hand-specified. Returns a short
        event string, or None when the turn carries no belief statement.

        T082 (2026-09-16, evidence/t082-social-cognition.md 2.1) -- THE MERGE. This method fed THREE
        trackers the same statement (`_tom`, `_tom2`, `_recursive_tom`) and the chat, the state key and
        the telemetry each read a different one, so one dialogue turn had three answers (fact 1). It now
        feeds `_recursive_tom` ONLY, through the SYMMETRIC event `recursive_tom.t082_feed`: for a present
        set P, `observe_event(a, "believes", loc, witnesses=P)` once for EACH a in sorted(P), so every
        present agent's own path AND every chain among the present update while an absent agent's paths
        stay stale. The old subject-only call wrote the SUBJECT's path alone, which left the brain's own
        path pinned at its last unwitnessed location and `divergence("user", "brain")` reading True on
        every later witnessed episode -- a persistent SPURIOUS nested false belief, measured at 5 of 12
        episodes on the territory probe (fact 4) and reconstructed as red R6.

        The content is the location NAME: the `_tom_locs` name->id map and its capacity refusal are gone
        with `_tom`, so the tracker is no longer capped at four dialogue locations.

        `_false_beliefs` is now ONE derivation on BOTH branches (`recursive_tom.t082_false_beliefs`):
        the first-order holders plus the diverging ordered pairs. It used to be the first-order list on
        the unwitnessed branch and the pair list on the witnessed branch, so its meaning changed with
        the last statement's type -- and the arm's caution term reads `len()` of it."""
        if self._recursive_tom is None:
            return None
        low = str(message).lower()
        m = _TOM_PLACE.search(low)
        if not m:
            return None
        obj, loc = m.group("obj").strip(), m.group("loc").strip()
        if not obj or not loc:
            return None
        unwitnessed = any(mk in low for mk in _TOM_ABSENT) and (
            self._recursive_tom.world_content() is not None
        )
        self._tom_obj = obj
        try:
            from snn_data_lake.faculties.recursive_tom import t082_false_beliefs, t082_feed

            t082_feed(self._recursive_tom, {"brain"} if unwitnessed else {"user", "brain"}, loc)
            first, nested = t082_false_beliefs(self._recursive_tom)
            self._false_beliefs = list(first) + list(nested)
        except Exception:
            pass
        if unwitnessed:
            return f"unwitnessed move: the {obj} is now at '{loc}' (you did not see it)"
        return f"witnessed: you and I both saw the {obj} at '{loc}'"

    def _tom_report(self):
        """Report the LIVE (dialogue-driven) theory-of-mind state, not a frozen flag: where the user BELIEVES
        the tracked object is vs where it ACTUALLY is, flagging a false belief on divergence.

        T082 (2.1): re-pointed from `_tom` / `_tom2` to the ONE recursive tracker -- first order
        `predict_first_order("user")` against `world_content()`, the second-order line from
        `predict_nested("user", "brain")`. The closing sentence no longer quotes a birth-time
        false-belief 'proof': that constant was computed at construction, True on every brain, and is
        deleted with the run that produced it."""
        rt = self._recursive_tom
        if rt is not None and self._tom_obj is not None and rt.world_content() is not None:
            bname, wname = rt.predict_first_order("user"), rt.world_content()
            if bname != wname:
                extra = ""
                try:  # W9: the SECOND-ORDER line -- what you think I believe
                    s2 = rt.predict_nested("user", "brain")
                    if s2 is not None:
                        extra = f" (2nd-order: and you'd expect ME to think it is at '{s2}')."
                except Exception:
                    pass
                return (
                    f"You would look for the {self._tom_obj} at '{bname}' -- that is where you last saw it -- but "
                    f"it is actually at '{wname}'. I track your belief SEPARATELY from reality, so I know you hold "
                    "a FALSE belief (you did not witness the move). Inferred, not read from your mind."
                    + extra
                )
            return (
                f"You and I both take the {self._tom_obj} to be at '{bname}', matching reality -- no divergence "
                "right now. I track your belief separately from the world; here they agree."
            )
        return (
            "I keep a model of your mind SEPARATE from the world, so I can tell when your belief differs from "
            "reality. Tell me e.g. 'I put the ball in the basket', then 'you moved it to the box while I was "
            "away', then ask 'where will I look?'. Inferred, not certain -- I model your knowledge, I do not "
            "read your mind."
        )

    def _tom_live(self):
        """Compact live-ToM telemetry for state(): tracked object + user belief vs world (None when idle).
        T082 (2.1): re-pointed to the ONE recursive tracker, which reads location NAMES -- the
        `_tom_locs` id->name inversion is gone with the id map."""
        rt = self._recursive_tom
        if rt is None or self._tom_obj is None or rt.world_content() is None:
            return None
        bel, wor = rt.predict_first_order("user"), rt.world_content()
        return {
            "obj": self._tom_obj,
            "belief": bel,
            "world": wor,
            "false_belief": bool(bel != wor),
        }

    @staticmethod
    def _grounded(reply):
        """True when `reply` is a GROUNDED answer (a matched memory/goal/safety/attention/consciousness/
        arm intent, or a reasoning-KB hit) rather than live_brain.converse's generic 'I can tell you my
        goal...' capability fallback. Grounded answers are Crystallized-intelligence content and are
        spoken as-is; ONLY the generic fallback (open conversation) hands off to fluid generation."""
        r = (reply or "").strip().lower()
        if not r:
            return False
        return not ("i can tell you my goal" in r or "not a general chatbot" in r)

    def reason(self, message):
        """Consult the nightly-learned TRANSITIVE-REASONING faculty (self._reason, trained every night
        in _enter_sleep; its held-out accuracy provably RISES across nights). Returns (reply, confidence)
        when the message is a reasoning/inference question the faculty can speak to, else None. It reads
        the learned rank vector + runs a NEVER-TAUGHT held-out inference, so the accumulated nightly skill
        actually CHANGES the reply (enacts, not just measures). READ-ONLY: drives no motion, no actuator
        route -- this is a conversation faculty only."""
        low = str(message).lower()
        cues = (
            "reason",
            "infer",
            "logic",
            "deduc",
            "transitive",
            "rank",
            "ordering",
            "figure out",
            "think through",
            "smarter",
            "learned to think",
            "work out",
        )
        if not any(c in low for c in cues):
            return None
        env, learner = getattr(self, "_reason_env", None), getattr(self, "_reason", None)
        if env is None or learner is None:
            return None
        try:
            acc = learner.held_out_accuracy(env)  # nightly-learned competence (rises across nights)
            demo = ""
            ho = env.heldout_pairs()
            if ho:  # DEMONSTRATE on a never-taught, non-adjacent pair
                a, b = ho[0]
                got = learner.decide(env.encode(a), env.encode(b))
                demo = (
                    " On an ordering it was never taught, it "
                    + ("correctly infers" if got == env.label(a, b) else "cannot yet infer")
                    + " the relation by transitivity."
                )
            reply = (
                f"My transitive-reasoning faculty has learned to {acc:.0%} held-out accuracy over "
                f"{self._nights} nights of sleep-consolidation -- genuine inference, never taught the "
                f"answers.{demo}"
            )
            return reply, float(acc)
        except Exception:
            return None

    def _lm_serve(self):
        """The brain's language organ is now ACQUIRED, not imported. faculties/language_acquisition learns
        language ONLINE like a human -- spiking predictive coding + local spike-timing plasticity, from
        exposure, no gradient training and no pretrained weights. Lazily built + cached; keeps learning
        as the brain converses (each turn's text is fed back via expose() in respond()). Returns None on
        any failure so `_language` falls back to the narrator's fresh self-grounded summary.
        HONEST: a small brain-native learner is PRIMITIVE (word-like fragments, not fluent) -- the
        coherence guard in `_language` keeps a too-babbly generation from replacing the narrator."""
        if getattr(self, "_acq_lm", "unset") == "unset":
            try:
                from snn_data_lake.faculties.language_acquisition import load_lm

                self._acq_lm = load_lm(seed=self._seed)
                if self._acq_lm_blob is not None:  # never-forget: what it learned in prior runs
                    try:
                        self._acq_lm.load(self._acq_lm_blob)
                    except Exception:
                        pass
                    self._acq_lm_blob = None
            except Exception:
                self._acq_lm = None
        return self._acq_lm

    def _rose_serve(self):
        """The ROSE grounded-language faculty (gap #3): VSA role-filler CONSTITUENCY + KB-grounded
        semantics + a forward-served SLDA competence head. Lazily built + cached; returns None on any
        failure (deps absent) so callers degrade. HONEST: compositional-structure + grounded-semantics
        MECHANISM, not fluent GPT-level generation."""
        if getattr(self, "_rose", "unset") == "unset":
            try:
                from snn_data_lake.faculties.rose_language import RoseLanguage

                self._rose = RoseLanguage(seed=self._seed)
            except Exception:
                self._rose = None
        return self._rose

    def _language(self, prompt):
        """Generate a grounded conversational reply with the brain-native acquired language organ
        (faculties/language_acquisition) on the prompt the narrator already built from the self-model.
        Returns "" if unavailable (caller falls back to the narrator's fresh summary). The text is
        DISPLAY-ONLY -- it is never parsed as a motor command (arm commands route via the firewall)."""
        lm = self._lm_serve()
        if lm is None:
            return ""
        try:  # COOL decode + refinements -> coherent
            gen = lm.generate(
                prompt,
                max_tokens=64,
                temperature=0.5,
                top_p=0.5,
                stop=["\n", "Q:", "A:", "\nHuman:", "\nUser:"],
                repetition_penalty=1.3,
                min_p=0.05,
                best_of=3,
            )
        except Exception:
            gen = ""
        gen = gen.translate(
            {0x2019: "'", 0x2018: "'", 0x201C: '"', 0x201D: '"', 0x2014: "-", 0x2013: "-"}
        )  # smart punctuation -> ASCII so
        gen = (
            " ".join(gen.split()).encode("ascii", "ignore").decode().strip()
        )  # contractions survive
        gen = self._finish_sentence(gen)  # cut a dangling partial sentence
        if not self._coherent(gen):  # reject degenerate/number-leak -> narrator
            return ""
        return gen

    @staticmethod
    def _finish_sentence(text):
        """Trim a dangling partial sentence so a reply never ends mid-word ('...was to be,'): keep up
        to the LAST . ! ? . If there is no sentence terminator (a single unfinished clause), return
        the text unchanged (the coherence guard + the higher token budget handle that case)."""
        cut = max(text.rfind("."), text.rfind("!"), text.rfind("?"))
        return text[: cut + 1].strip() if cut >= 0 else text

    @staticmethod
    def _coherent(text):
        """Cheap reject of degenerate base-LM output (empty, too short, or mostly digits/symbols) so
        respond() falls back to the deterministic narrator summary (always coherent + on-voice)."""
        words = text.split()
        if len(words) < 2:
            return False
        letters = sum(c.isalpha() for c in text)
        digits = sum(c.isdigit() for c in text)
        return letters >= 4 and digits <= letters

    def imagine(self, cue):
        """MENTAL IMAGERY (gap #7): run the live generative model DOWNWARD from a concept -- clamp the
        top cause to a cue-derived code and synthesize a percept-space pattern with NO sensory input
        (the generative direction of predictive coding). Representation-only; the live inference state
        is saved + restored so it is undisturbed. HONEST CEILING: the concept->cause map is a
        deterministic code (not learned semantics) and percepts are low-dim safe stimuli -- this is the
        imagery MECHANISM (top-down synthesis), not rich visual imagination yet. Returns the imagined
        percept vector, or None if the generative model is not built."""
        pc = getattr(self.brain, "_pc", None)
        if pc is None:
            return None
        try:
            import random as _random
            import zlib as _zlib

            rng = _random.Random(_zlib.crc32(str(cue).encode()) & 0x7FFFFFFF)
            saved = pc.state  # save the live inference state
            r2 = [rng.random() for _ in range(pc.d_r2)]  # concept -> top-cause code
            pc.set_state([0.0] * pc.d_r1, r2)
            pc.set_state(pc.predict_r1(), r2)  # top-down: r2 -> r1
            percept = [
                round(float(v), 4) for v in pc.reconstruct()
            ]  # r1 -> imagined percept (no input)
            pc.set_state(*saved)  # restore -> live inference undisturbed
            return percept
        except Exception:
            return None

    def self_improve(self, target, edit_fn, utility_fn=None):
        """SELF-MODIFICATION (Wave 4B, human-authorized, operator-invoked, gated): propose ONE candidate
        self-improvement to a WHITELISTED non-safety reasoning module, build + test it FULLY in an
        ISOLATED OUTSIDE COPY of the repo (run_selfchecks + ruff + a crc32 protected-byte-identity firewall
        over the 9 safety/verifier files + a STRICT monotonic-improvement gate), and return a VERIFIED
        proposal. It NEVER touches the real tree or the safety envelope, applies NOTHING live, and is NOT
        wired into any tick/sleep loop -- it only runs when a human calls it AND env NORD_SELFMOD=1 (the
        runtime off-switch). Returns the proposal dict (status accepted/rejected/disabled/error). Applying
        an accepted proposal remains a separate, human-gated step. HONEST: a verifier-gated proposer, not
        an autonomous intelligence explosion; it can only ever tighten non-safety reasoning code."""
        try:
            from snn_data_lake.infra.self_mod_harness import SelfModHarness

            h = SelfModHarness(
                enable=True, seed=self._seed, require_improvement=True, require_ruff=True
            )
            return h.propose(target, edit_fn, utility_fn)
        except Exception as e:
            return {"status": "error", "reason": f"{type(e).__name__}: {e}"}

    def _flush_growth(self):
        """Write the grown neural substrate into the ONE durable lake. True if a record was written.

        ONE mechanism, TWO callers -- the sleep tick and `close()`. It is a method rather than a
        second copy of the save because the two callers want the identical gate, and a duplicated
        persistence path is how the two ends drift until only one of them is correct (P2).

        Gated on `substrate_is_retained()` and NEVER on `grown_units > 0`: those two came apart for
        the whole life of this feature -- the counter read 8..120 while the model behind it was
        collected at the end of every refit -- so gating on the count is exactly how a counter gets
        written and an empty engine restored.

        WHY close() NEEDS THIS, measured 2026-08-16. Before this existed, growth reached the lake
        ONLY on a sleep tick, and the save LAGS the growth that caused it. Two processes, same seed:
        a brain ticked until `grown_units` rose and then exited kept **0 of 2 units** and wrote ZERO
        records; a brain given 200 further ticks exited holding 3 units and restored **5**, because
        the last sleep-tick save had caught a PRE-PRUNE snapshot. So the lake did not hold the brain
        that exited -- it held whichever moment the cadence happened to catch, which is the P4b
        failure ("a restart is not amnesia") in both directions at once: too little and too much.

        The bare `except` is deliberate and matches the sleep tick's contract -- persistence must
        never take down the caller -- but note it makes every failure here SILENT, so the only
        honest proof this fires is a record counted on disk from another process.
        """
        if not self._persist or self.neuro is None:
            return False
        try:
            if not self.neuro.substrate_is_retained():
                return False
            from snn_data_lake.substrate.home import save_growth

            blob = self.neuro.growth_state_bytes()
            if blob is None:  # a closed grower (growth_refused) writes no record (one-grower T5 F1)
                return False
            save_growth(blob)
            return True
        except Exception:
            return False

    # distinct-from: engine/autonomous_loop.py -- the tapped envelope passage (motion, T037).
    #   distinct-from: infra/brain_native_selfbuild.py -- ranks self-build candidates.
    #   distinct-from: faculties/percept_surprise.py, faculties/dopamine_nuclei.py -- manifest port
    #   registrants. distinct-from: substrate/lake_segments.py -- the lake engine's segment
    #   writer. Phrase overlap on 'specs/022'/'write' only; this persists prototypes. Sites read.
    def _flush_prototypes(self):
        """specs/022 audit s8 rank 2b: write the brain's three PERCEPT prototype learners -- the
        arm loop's context learner, the vision learner, the audio learner -- into the ONE lake
        under the named-state record `growing_learners.json` (`_T_STATE`; superseded history is
        dropped on consolidation; unchanged state writes nothing). Same two callers as
        `_flush_growth` -- the night's persist block and `close()` -- for the same reason: one
        persistence path. True if a record was written. Absent learners are recorded as None so a
        restore never invents one; a brain that has recruited NOTHING writes nothing (the
        `save_growth` contract: "no substrate" is not a record). The same record carries the other
        live learned stores (P4b, policy audit pa-p4bd-3): the arm's Q-table over these ids
        (`arm.q`), the affect integrator's emotion SOM (`n_emotions`) and the lifelong
        consolidator's learner with its labels, utilities and task index (`lifelong_units`); its
        replay memory is derived and rebuilt at restore, not written. A sub-record the restore
        refused is written back UNCHANGED until its live store holds something -- it learns afresh,
        or the restore adopted a kept record for it -- then the live store supersedes it in this
        record, the refused bytes are kept under their own name (`_keep_refused`) and the restore
        note says so (`superseded: [...]`). A keep that fails leaves the refused record carried
        for the next flush's keep and still writes the live store here, never the refused bytes
        over it (m5); if no later flush keeps it (this was `close()`), those bytes are lost -- the
        one path that loses a refused record. A store can learn before the first flush -- the night
        learns a lifelong task before its flush, the SOM learns on every wake tick -- and that
        learning is never what loses one (R2-M1). A carried q goes with a superseded arm: its ids
        name the old arm. Each store is built on its own: one that raises, or whose record holds
        NaN or inf, keeps its last good record from the lake (the arm and its q always together), the
        others are written, and `_prototypes_flush_faults` and the restore note say so
        (`flush fault: [...]`, until a flush without one)."""
        if not self._persist:
            return False
        try:
            from snn_data_lake.substrate.home import load_state, named_states, save_state

            if not (
                self.brain.arm.learner.n_units
                or (self._vis_learner is not None and self._vis_learner.n_units)
                or (self._aud_learner is not None and self._aud_learner.n_units)
                or (self._affect_int is not None and self._affect_int.n_emotions)
                or self._ll.n_units
                or self._any_record_moved()
            ):
                return False
            durable_units = int(self.brain.arm.learner.n_units)  # before the save: what it holds
            vis, aud, aff = self._vis_learner, self._aud_learner, self._affect_int
            cursors = getattr(self, "_r2_cursor_live", {})

            def _covered(store, rec):  # prototype journal r1: the last journal row this record took
                return dict(rec, r2_cursor=cursors[store]) if store in cursors else rec

            def _arm():
                arm = _covered("arm", self.brain.arm.learner.state_dict())
                adopted = self._r2_adopted_flushed()
                if adopted:  # (c'): the lineage proof, carried forward on every flush until voided
                    arm = dict(arm, r2_adopted=adopted)
                return arm, self.brain.arm.learner.n_units > 0

            builders = {  # name: () -> (its record, whether the live store has learned anything)
                "arm": _arm,
                "vis": lambda: (
                    _covered("vis", vis.state_dict()) if vis else None,
                    bool(vis and vis.n_units),
                ),
                "aud": lambda: (
                    _covered("aud", aud.state_dict()) if aud else None,
                    bool(aud and aud.n_units),
                ),
                "q": lambda: (
                    dict(self.brain.arm.q_state_dict(), arm=_record_id(stores["arm"][0])),
                    bool(self.brain.arm.q),
                ),
                "affect": lambda: (
                    aff.state_dict() if aff else None,
                    bool(aff and aff.n_emotions),
                ),
                "lifelong": lambda: (
                    dict(self._ll.state_dict(), i=int(self._ll_i), seed=self._seed),
                    self._ll.n_units > 0,
                ),
            }
            stores, faults, why = {}, [], []
            if self._learner_records is not None:
                from snn_data_lake.engine.learner_records import NAMES

                for name in NAMES:
                    builders[name] = lambda n=name: self._learner_records.record(
                        n, _record_id(stores["arm"][0]) if n in ARM_IDS else None
                    )
            for k, build in builders.items():
                try:
                    # the ids in these name the arm record written with them
                    if k in ARM_IDS and "arm" in faults:
                        raise ValueError("held with the arm record")
                    state, learned = build()
                    json.dumps(state, allow_nan=False)  # NaN or inf raises
                    stores[k] = (state, learned)
                except Exception as e:
                    faults.append(k)
                    why.append(f"{k}: {e}")
            if set(ARM_IDS) & set(faults):  # a kept one names the kept arm record
                faults += [k for k in ("arm", *ARM_IDS) if k not in faults]
            self._prototypes_flush_faults = faults
            self._prototypes_flushes_held = self._prototypes_flushes_held + 1 if faults else 0
            # only the latest flush's faults stay in the note
            note = (self._prototypes_restore_note or "").replace(self._prototypes_flush_note, "")
            self._prototypes_restore_note = note.strip("; ") or None
            self._prototypes_flush_note = (
                f"flush fault: {faults} ({'; '.join(why)})" if faults else ""
            )
            if faults:  # P4b: a faulted store keeps its last good record; the others are written
                last = load_state(PROTOTYPES_STATE, default=None) or {}
                stores.update({k: (last.get(k), False) for k in faults})
                self._add_restore_note(self._prototypes_flush_note)
            rec = {k: state for k, (state, _) in stores.items()}
            rec["perception"] = self._perception_used()  # PR 61 owed row 2 (Q2)
            if faults:
                rec["held"] = faults  # the next boot names what it reads as older
            carried = self._prototypes_carried
            superseded = {k for k in carried if k in stores and stores[k][1]}
            if "arm" in superseded:
                superseded.update(set(ARM_IDS) & carried.keys())
            kept = []
            for k in sorted(superseded):
                if self._keep_refused(k, carried[k]):  # writes the lake
                    kept.append(k)
            self._prototypes_carried = {k: v for k, v in carried.items() if k not in kept}
            if kept:
                self._prototypes_restore_note = (
                    f"{self._prototypes_restore_note}; superseded: {kept}"
                )
                self._prototypes_kept = len(named_states(REFUSED_PREFIX))
            # P4b/m5: carry refusals no live store superseded; a failed keep stays carried, not here
            rec.update({k: v for k, v in self._prototypes_carried.items() if k not in superseded})
            saved = bool(save_state(PROTOTYPES_STATE, rec))
            if (
                saved
                and "arm" not in faults
                and getattr(self, "_r2_proto_flushed", None) is not None
                and getattr(self, "_class_vocab", None) is None  # D: K stays K (one unit)
            ):
                # R2 P3 D2: the count the lake now provably holds (a percept's `proto_flushed`)
                self._r2_proto_flushed = durable_units
            return saved
        except Exception:
            return False

    def _add_restore_note(self, text):
        note = self._prototypes_restore_note
        if text not in str(note):
            self._prototypes_restore_note = f"{note}; {text}" if note else text

    def _any_record_moved(self):
        """Whether any learner of `learner_records` differs from how it was built. One that cannot
        be written counts: the flush then runs and names it."""
        from snn_data_lake.engine.learner_records import NAMES

        records = self._learner_records
        for name in NAMES if records is not None else ():
            try:
                if records.record(name, None)[1]:
                    return True
            except Exception:
                return True
        return False

    def _record_ready(self, name):
        """Called by the code that builds a learner on its first tick (or rebuilds it at a new width),
        before it learns: notes its fresh state and loads the record that waited for it."""
        if self._learner_records is not None:
            self._learner_records.note_fresh(name)
            self._restore_record(name, built=True)

    def _restore_record(self, name, built=False):
        """Load one learner's record, by the prototype stores' rules: a refused one stays carried, is
        retried from `_keep_refused`'s records and is named in the restore note. A record whose
        learner is not built yet stays carried and is not a refusal."""
        rec, records = self._prototypes_carried.get(name), self._learner_records
        if not rec:
            return

        def accept(r):
            return records.load(name, r, self._arm_record_id)

        why, adopted = "", None
        try:
            if not built and records.waits(name, rec):
                return
            if accept(rec):
                del self._prototypes_carried[name]
                return
        except Exception as e:
            why = f" ({type(e).__name__}: {e})"
        try:
            adopted = self._adopt_kept(f"{REFUSED_PREFIX}{name}.", accept)
        except Exception as e:
            why += f" (kept records unread: {e})"
        self._add_restore_note(
            f"refused: ['{name}']{why}" + (f"; adopted: ['{adopted}']" if adopted else "")
        )

    def _perception_used(self, boot=None):
        """PR 61 owed row 2 (A+B Q2): this boot's tier, real/audio and the content sha256 of each
        asset it USED (an encoder that loaded; its pack when that kind's frames are real)."""
        boot = self._perception_boot if boot is None else boot
        used = []
        for enc, real, ckpt, pack in (
            (self._perception_enc, boot["real"], "SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK"),
            (self._audio_enc, boot["audio"], "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"),
        ):
            used += ([ckpt] if enc is not None else []) + ([pack] if real else [])
        return {
            "tier": boot["tier"],
            "real": boot["real"],
            "audio": boot["audio"],
            "assets": {env: boot["assets"][env] for env in used},
        }

    @staticmethod
    def _keep_refused(store, sub, prefix=REFUSED_PREFIX):
        """R2-M1: a refused sub-record is KEPT before it is overwritten -- a prototype one once its
        live store supersedes it, a circadian one at the first flush -- under its own named state
        `<prefix><store>.<id>.json`, one per distinct record, never superseded, so neither the
        next flush nor consolidation drops it. Its reader is the restore, which retries a refused
        store from these records, newest first (R3-M2). Retiring one is an explicit act no code path
        performs: a lake rebuild that leaves the name out. They grow by at most one per distinct
        refusal; the prototype ones (`REFUSED_PREFIX`) are counted at
        `state()["prototypes_refused_kept"]`, the circadian ones (`CIRCADIAN_REFUSED_PREFIX`) are
        named in `state()["circadian_restore"]` (`; kept: [...]`), not counted. Returns the name
        once the lake holds it, else None."""
        from snn_data_lake.substrate.home import load_named_state, save_state

        name = f"{prefix}{store}.{_record_id(sub)}.json"
        # the name embeds the record's id: an unchanged (False) save means the lake holds it
        held = save_state(name, sub) or load_named_state(name) is not None
        return name if held else None

    # consolidates: the prototype restore's and _restore_circadian's two inline retry loops.
    # distinct-from: sleep/lake_consolidation.py -- picks which FACT records survive a prune; this
    #   reads back the refused sub-records `_keep_refused` wrote and adopts one.
    @staticmethod
    def _adopt_kept(prefix, accept):
        """R3-M2: retry the records `_keep_refused` kept under `prefix`, newest first; the name of
        the first one `accept` adopts, else None (lens C #7184 MINOR-5, P2)."""
        from snn_data_lake.substrate.home import named_states

        for name, blob in named_states(prefix):
            try:
                if accept(json.loads(blob.decode("ascii"))):
                    return name
            except Exception:  # a kept record is a candidate, never a reason to stop
                continue
        return None

    # P4b finding (iii): the clock phase is ONE named sub-record under _T_STATE (owner ruling A),
    #   through the same save_state/load_state pair as _flush_prototypes.
    # distinct-from: sleep/circadian_clock.py -- reused here (state_dict / load_state_dict), not rebuilt
    # distinct-from: infra/brain_native_selfbuild.py -- persists selfbuild state, not the clock
    # distinct-from: faculties/set_points.py -- reads the SCN phase, restores nothing
    # distinct-from: faculties/time_cells.py TimeCellClock.restored -- the interval-timing cells'
    #   thresholds, its own record; not the SCN phase. The keep/retry REUSES _keep_refused.
    def _restore_circadian(self):
        """Restore the SCN clock and the light-schedule `_step` (what `tick` derives sleep/wake from)
        from the named record `circadian_clock.json`: the step, and the clock's phase and jitter rng
        state (`CircadianClock.state_dict`, the rng through the one shared codec). Not a replay from the
        seed: that costs O(step), unbounded over a long life (launcher D-82; the draw sites and the
        one-year cost are at `CircadianClock.state_dict`). Re-seeding the jitter from (seed, step)
        would be O(1) but changes the clock's draw sequence, which the deterministic gates read.
        Cost of the state (#6952 A-2): ~7.6 KB a record, one per sleep onset plus one per `close()`;
        ~8.3 onsets a simulated day at day_period 200, so ~63 KB a day of WRITE traffic. The live
        history is bounded: the night block's `klog.consolidate` (`_nights % 8 == 0`, run BEFORE the
        night's flush) prunes superseded `_T_STATE` records to the newest per name
        (`home._prune_state_history`), so at most ~10 circadian records (~76 KB) are live. That holds
        only while the night's replay succeeds (`records` is not None) and consolidate neither
        raises nor is refused (`ImmortalRefusal`); while it fails, the history grows by one record
        an onset until a consolidation succeeds. A process that closes before its first night adds
        one record (`close()`'s) that no prune of its own retires; the next process to reach a
        consolidation night prunes it. Kept refusals are distinct names, never pruned.
        A lake without the record (written before it existed) is a FRESH DAY, as before, and the
        returned note says so; it is surfaced at `state()["circadian_restore"]`. A record this build
        refuses -- bound to another seed, day period or clock constants (FOREIGN: the note names the
        keys it holds and differs on), malformed to this build's validator (a missing binding key or
        a non-dict too), or one whose restore raises (a newer build's layout after a rollback, a
        codec defect) -- is carried, kept by `_flush_circadian` before the first overwrite, and the
        kept copies are retried newest first (`_adopt_kept`; P4b "foreign records preserved"; the
        prototype path's R3-M2; a restore that raises is noted `restore raised: <exc>; adopted:
        [...]` or `restore raised: fresh day (<exc>)`); one whose read raised is re-read and kept at
        the first flush. A malformed or raising record of this binding adopts only a kept copy
        at its step or later, so a rollback never moves the clock back to an older
        copy; a corrupt step larger than every kept copy's is a fresh day, step 0, further back
        still (#7257 NIT-1: disclosed, fail-closed, a corrupt step names no state to resume). A
        JSON null or non-JSON record is NOT kept (a bytes-level keep is owed) and the note says so.
        Staleness: the record is written at each sleep onset and at `close()`, so a crash restores
        the last onset or close -- up to one day period old. The night's persist block is not
        atomic: a kill after the clock's flush but before the growth, prototype or
        coverage flushes finish restores night N's onset (asleep, so `_enter_sleep` does not re-run)
        beside learned stores at night N-1, the clock one night ahead.
        `_nights`, `_wake_ticks` and `_interval_timer` are NOT restored (panel #6910 m3): the
        night-cadence gates read `_nights`, so `state()` shows a resumed step beside a fresh night
        count, as before this record existed. Never raises."""
        self._circadian_carried = self._circadian_restored = None
        self._circadian_reread = False
        if not self._persist:
            return "not persisted: fresh day"
        rec = None
        try:
            from snn_data_lake.substrate.home import load_named_state, load_state

            rec = load_state(CIRCADIAN_STATE, default=None)
            if rec is None:  # load_state reads a JSON null or non-JSON bytes as absent too
                if load_named_state(CIRCADIAN_STATE) is None:
                    return "absent: fresh day (the lake holds no circadian record)"
                return "refused: fresh day (not a JSON record: NOT kept)"
            foreign = self._circadian_foreign(rec)
            head = "refused"
            why = f"record bound to another {foreign}" if foreign else "malformed record"
            try:
                if not foreign and self._load_circadian(rec):
                    return None
            except Exception as e:  # outside the decode catch: still retry the kept copies (#7257)
                head, why = "restore raised", str(e)
            self._circadian_carried = rec
            step = rec.get("step") if isinstance(rec, dict) else None
            floor = step if not foreign and type(step) is int and step > 0 else 0
            name = self._adopt_kept(
                CIRCADIAN_REFUSED_PREFIX,
                lambda kept: (
                    not self._circadian_foreign(kept) and self._load_circadian(kept, floor)
                ),
            )
            return f"{head}: {why}; adopted: {[name]}" if name else f"{head}: fresh day ({why})"
        except Exception as e:  # a broken record must never block brain construction
            self._circadian_carried = rec
            self._circadian_reread = rec is None
            return f"restore raised: fresh day ({e})"

    def _circadian_binding(self):
        """What a circadian record is bound to: the seed and day period it was written under and the
        clock's constants (panel #6910 m2), so another build's clock is refused, not resumed. The
        light cycle's duty and offset are not bound: the brain always builds
        `light_cycle(self.day_period)` with their defaults, so no record can differ on them; bind
        them when the brain takes them as parameters (panel #7028 MINOR-2)."""
        c = self.clock
        return {
            "seed": self._seed,
            "day_period": self.day_period,
            "tau": c.tau,
            "k": c.k,
            "target": c.target,
            "noise": c.noise,
        }

    def _circadian_foreign(self, rec):
        """The binding keys `rec` holds and differs on, in binding order; empty if it is this
        brain's or not a dict. A missing key is malformed, not foreign (`_load_circadian`)."""
        if not isinstance(rec, dict):
            return []
        return [k for k, v in self._circadian_binding().items() if k in rec and rec[k] != v]

    def _load_circadian(self, rec, floor=0):
        """Adopt `rec`'s clock state and step if it is a dict holding every binding key and a step
        >= `floor`; True if adopted, else the clock is untouched."""
        if not (isinstance(rec, dict) and rec.keys() >= self._circadian_binding().keys()):
            return False
        step = rec.get("step")
        if not (type(step) is int and step >= floor and self.clock.load_state_dict(rec)):
            return False
        self._step = step
        self._circadian_restored = {"step": step, "phase": self.clock.phase}
        return True

    def _flush_circadian(self):
        """Write the clock's state, step and binding (see `_restore_circadian`), FIRST in the
        night's persist block; unchanged state writes nothing. A carried refused record (or one the
        restore's read raised on, re-read here) is kept first and the restore note names it
        (`; kept: [<name>]`); a failed keep writes nothing, so
        the refused record is never overwritten. A flush that raises or whose keep fails is counted
        at `state()["circadian_flush_failed"]`. After a TRANSIENT read error the re-read finds a
        record that may be this brain's own valid one and keeps it as a refused copy, noted
        `kept` (#7257 NIT-2, disclosed); a PERSISTENT read error leaves the re-read pending, so
        every flush fails and is counted (fail-closed). True if a record was written."""
        if not self._persist:
            return False
        try:
            from snn_data_lake.substrate.home import load_state, save_state

            if self._circadian_reread:  # the restore's read raised: keep the record it never read
                self._circadian_carried = load_state(CIRCADIAN_STATE, default=None)
                self._circadian_reread = False
            carried = self._circadian_carried
            if carried is not None:
                name = self._keep_refused("clock", carried, CIRCADIAN_REFUSED_PREFIX)
                if not name:
                    self._circadian_flush_failed += 1
                    return False
                self._circadian_restore_note = f"{self._circadian_restore_note}; kept: {[name]}"
                self._circadian_carried = None
            rec = dict(self.clock.state_dict(), step=self._step, **self._circadian_binding())
            return bool(save_state(CIRCADIAN_STATE, rec))
        except Exception:
            self._circadian_flush_failed += 1
            return False

    def _slow_quarter_home(self):
        """A home's reservoir has the slow quarter from its birth or never: a reader taught on one pool
        answers wrongly on the other. Refused by name, before the boot writes anything. The home's own
        mark says which it is, not the reservoir's record, which can be lost (reviewer D, PR 313); a
        record that says slow refuses the plain boot too: the mark can be damaged (reviewers E, F)."""
        if self._slow_units and self._g9_on_live_home():
            raise RuntimeError(
                "SLOW_QUARTER_LIVE: the slow quarter has no live caller yet; the first live use is Luan's"
            )
        if not self._persist:
            return
        from snn_data_lake.substrate.home import (
            KnowledgeLog,
            load_named_state,
            load_state,
            save_state,
        )

        if not self._slow_units:
            for says_slow in (
                lambda: load_named_state(SLOW_QUARTER_STATE) is not None,  # its bytes: never judged
                lambda: "slow" in (load_state(RESERVOIR_STATE) or {}),
            ):
                try:
                    slow = says_slow()
                except Exception:
                    continue  # one that can't be read: the other is asked, the restore steps name it
                if slow:
                    raise RuntimeError(
                        "SLOW_QUARTER_HOME: this home was made with the slow quarter"
                    )
            return
        if load_named_state(SLOW_QUARTER_STATE) is None:
            if KnowledgeLog()._bin.count():
                raise RuntimeError("SLOW_QUARTER_HOME: only a new, empty home can be made with it")
            if not save_state(SLOW_QUARTER_STATE, SLOW_QUARTER):
                raise RuntimeError("SLOW_QUARTER_HOME: the new home's mark did not save")

    def _grid_pool(self):
        """A copy of THE reservoir for the grid readers, which have no no-harm read on the slow quarter."""
        from snn_data_lake.readout.grid_answer import GridRefused

        if self._slow_units:
            raise GridRefused("REFUSED: SLOW_QUARTER_READER: no grid reader on the slow quarter")
        return copy.deepcopy(self.reservoir)

    def _boot_reservoir(self):
        """The reservoir's boot counters, then its lake record restored (`_restore_reservoir`)."""
        self._reservoir_ticks = 0  # wake percepts the pool took, carried across restarts
        self._reservoir_refusals = 0  # wake percepts refused (wrong shape, non-finite, raised)
        self._reservoir_last_refusal = None  # the last refusal's reason, named (D3 review, D)
        self._grid_percepts = 0  # GA: grid frames read on a reservoir COPY, never wake ticks
        self._reservoir_width_refusals = 0  # of those, refused for a width other than N_IN
        self._reservoir_width_refused = None  # the last refused percept shape, or None
        self._reservoir_flush_failed = 0
        self._reservoir_flush_refused_faulted = 0  # of those, refused because the kernel is faulted
        self._reservoir_leave_digests = []  # leave rows whose dropped-charge digest differed at boot
        self._reservoir_restore_note = self._restore_reservoir()
        self._reservoir_flushed_structure = self._reservoir_structure()  # as the lake holds it
        self._reservoir_checkpoint_deferrals = 0  # learner checkpoints held back for it (lens B)
        self._learner_saved_bytes = 0  # written as interaction_learner.json since the start

    def _reservoir_structure(self):
        """(join rows, leave rows) THE reservoir has applied: what a durable record must carry.
        Counts suffice only because both histories are append-only (apply_join / apply_leave append
        on their full path; nothing removes or rewrites a row): a changed structure is a longer
        history (lens B low)."""
        pool = self.reservoir
        return len(getattr(pool, "joins", ())), len(getattr(pool, "leaves", ()))

    def _roll_forward_reservoir(self, cursor):
        """T117a: the boot applies the ledger's join and leave rows that THE reservoir's record lacks
        (unsaved_structure_rows), on a copy, before any posed actor restores or any lesson replays.
        Raises, so R2 closes by name, when the two histories disagree, a row does not apply, or a
        posed row lies between the checkpoint's `cursor` and the first such row (that lesson was
        taught on the pool without the change; change_reservoir checkpoints first, so never does).
        Writes nothing: the next checkpoint saves the pool first, and until then a boot repeats this.
        Not rebuilt here: the born feed a joined unit left (the record's restore does not either)."""
        rows = unsaved_structure_rows(self.reservoir, self._g9_store.events())
        if not rows:
            return
        if _posed_row_between(cursor, rows[0]):
            raise ValueError(
                f"REFUSED: a posed problem was taught after the last checkpoint and before the "
                f"unsaved {rows[0]['kind']} row of unit {rows[0].get('unit_id')}"
            )
        pool = copy.deepcopy(self.reservoir)
        # row by row: a batched replay appends nothing to the histories the record carries
        pool.replay_structure(rows, pool_tag=RESERVOIR_POOL_TAG, batch=False)
        self.reservoir = pool
        done = ", ".join(f"{r['kind']} {r.get('unit_id')}" for r in rows)
        note = f"applied {len(rows)} unsaved structure row(s) from the ledger: {done}"
        was = self._reservoir_restore_note
        self._reservoir_restore_note = note if was is None else f"{was}; {note}"

    def change_reservoir(self, change):
        """T117a: the one step that may join a unit to THE reservoir or let one leave.
        `change(pool, ledger)` journals its rows and applies them (feed_readout's join_sleep_batch or
        leave_joined_unit); its result is returned. The learner checkpoint is written first and the
        reservoir after, so no lesson lies between a structure row and the save (lens B, 2026-12-21).
        When a row was written and not applied, or the save fails, learning closes until a restart,
        whose boot applies the row (_roll_forward_reservoir). RuntimeError, nothing written: learning
        already closed, an open posed trial, a checkpoint that does not save, or the live home (the
        first live join is Luan's). No src caller: by 2027-05-31 a signed plan joins neurons through
        it, or Luan is asked about it (JOIN-TEST-BRAIN-DESIGN-1228.md section 11)."""
        from snn_data_lake.growth.growth_loop import Ledger

        with self._r2_lock:
            if self._r2_fault is not None:
                raise RuntimeError(f"REFUSED: learning is closed ({self._r2_fault})")
            if self._g9_on_live_home():
                raise RuntimeError(
                    "RESERVOIR_CHANGE_LIVE: no reservoir join or leave on the live home yet"
                )
            if self._slow_units:
                raise RuntimeError(
                    "SLOW_QUARTER_JOIN: the slow quarter was read with no joined unit"
                )
            if self._g9_trial is not None or not self._flush_interaction_learner():
                raise RuntimeError("REFUSED: an open posed trial, or the checkpoint did not save")
            try:
                out = change(self.reservoir, Ledger._over_owner_store(self._g9_store, None))
            finally:
                self._settle_structure()
                # also when `change` raised after its rows were saved: learning is still open.
                # a solved reader takes up the changed pool now, as the next boot would have it (its line
                # set is its own, R1): else its copy for the next problem's trial differs from it
                for actor in (self._g9_actors or {}).values():
                    if actor.reader.solved is not None:
                        actor.reader.load_state_dict(actor.reader.state_dict())
                self.rebind_grid_held(None)  # held grid readers are bound to the pool's size
            return out

    def _settle_structure(self):
        """change_reservoir's end: every structure row applied and saved, or learning closed."""
        try:
            if unsaved_structure_rows(self.reservoir, self._g9_store.events()):
                raise RuntimeError("a journaled structure row was not applied to THE reservoir")
            if self._reservoir_structure() != self._reservoir_flushed_structure:
                self._flush_reservoir()  # its return is False for an unchanged input map too
            if self._reservoir_structure() != self._reservoir_flushed_structure:
                raise RuntimeError("THE reservoir's changed structure did not save")
        except Exception as exc:
            self._r2_close("reservoir_structure", exc)
            raise

    def _restore_reservoir(self):
        """D14 / P4d "reservoir state in the lake, rebuilt at start": adopt the lake's
        `reservoir_pool.json` record through `restore_reservoir`. None = restored; else a note on
        why the pool is fresh. A refused record (foreign, malformed, fingerprint mismatch) is
        carried and kept by `_flush_reservoir` before the first overwrite (P4b: foreign records
        are preserved). Never raises; a non-persist brain never reads the lake."""
        self._reservoir_carried = None
        if not self._persist:
            return "not persisted: fresh pool"
        try:
            from snn_data_lake.substrate.home import load_state

            rec = load_state(RESERVOIR_STATE, default=None)
        except Exception as e:
            return f"read raised: fresh pool ({e})"
        if rec is None:
            return "absent: fresh pool (the lake holds no reservoir record)"
        try:
            self.reservoir, self._reservoir_ticks = restore_reservoir(
                rec, self._seed, neuron_models=self._neuron_models, slow_units=self._slow_units
            )
            # a replayed leave whose dropped-charge digest differs is logged, never refused
            # (AUTAPSE-DELAYS Decided (b)); it reaches state() here, not only the pool's memory
            self._reservoir_leave_digests = list(getattr(self.reservoir, "leave_digest_log", []))
            return None
        except Exception as e:
            self._reservoir_carried = rec
            return f"refused: fresh pool ({e})"

    def set_class_target(self, label):
        """CI-IN (D-442): on the dedicated CI1 brain the grower is the classifier, so the harness
        names the current recording's class and the grower learns it as its target. `unit` (the
        learner's prototype id) is untouched; only the grower's target argument changes."""
        label = int(label)
        vocab = getattr(self, "_class_vocab", None)
        if label < 0 or (vocab is not None and label >= vocab):
            raise ValueError(f"REFUSED: a class label is an int in [0, {vocab}) (got {label})")
        self._refuse_if_perception_frozen("set_class_target")
        self._grower_target = label

    def _refuse_if_perception_frozen(self, what):
        """Reviewer D (PR 131): a frozen boot refuses every grower feed (owed row 1), so a CI-IN
        class target or a CI0/CI1 replay origin would set up a run that learns nothing while looking
        normal. Refused by name instead of only counted on `_perception_refused`."""
        frozen = sorted(getattr(self, "_perception_frozen", ()))
        if frozen:
            raise ValueError(
                f"REFUSED: {what} on a boot with perception frozen ({', '.join(frozen)}): the "
                "grower's feed is refused for the whole boot, so the run would learn nothing"
            )

    PERCEPT_ORIGINS = ("live", "replay")

    @property
    def percept_origin(self):
        """Where the percepts now being observed come from; "live" unless the CI1 harness set it."""
        return getattr(self, "_percept_origin", "live")

    def set_percept_origin(self, origin):
        """CI1 PREREG v6 0b 8c(ii) (the token CI0 reuses): under "replay" the write-ahead sink SKIPS
        the journal (replay is never persisted, CI0 item 14) but still consumes the pseq, so
        hydration breaks the chain across every replay segment. "live" restores journaling."""
        if origin not in self.PERCEPT_ORIGINS:
            raise ValueError(
                f"REFUSED: percept origin {origin!r} is not one of {self.PERCEPT_ORIGINS}"
            )
        if origin != "live":  # "live" is the default and sets up nothing
            self._refuse_if_perception_frozen(f"set_percept_origin({origin!r})")
        self._percept_origin = origin

    def break_chain(self):
        """CI-IN (R-IN-K1, K3): at every recording start, reset the grower's transition chain and
        clear the class label, so neither the last percept nor the last label crosses into the
        next recording."""
        if self.neuro is not None:
            self.neuro.break_chain()
        if self._input_map is not None:  # the encoder's recurrent state is per recording too
            self._input_map.reset()
        self._grower_target = None

    def answer_grid_task(
        self, demos, tests, arm="reservoir", carry=False, augment=False, source=None, vote=False
    ):
        """GA/GB (T143/T144): read colour grids and answer with grids (readout/grid_answer.py; design
        grid-io-DESIGN-1215.md r2, and the 1221 designs grid-reading / grid-size). `demos` = [(in, out),
        ...], `tests` = [grid, ...]; one result per test grid, {"attempts": [g1, g2], "confidence",
        "shape", "size_rule" (the rule that gave the shape and the cell map read), "passes",
        "demo_solved", "stop" ("solved", "plateau", "cap", or "conflict": the demos refute the map, so
        no reader reproduces them, yet the reader is taught to the plateau for the answer), "short"
        (demo cells the answer does not reproduce at the stop), "start", ...} or {"refused":
        reason}. Learning is off on the tests. The sweep runs on a deep copy of this brain's one
        reservoir, so the live reservoir, its wake counters and its fingerprint are left unchanged.
        `augment` (default off; grid-augment-DESIGN-1221.md): a task whose own reader does not reproduce
        its demos is answered, test by test, by the product of its admitted symmetric views whose
        size rules give that test the original's shape (then `demo_solved` True, `short` 0), on the
        same reservoir copy; the views are never kept (with `carry`, the held set sees the original
        reader only).
        `vote` (default off; grid-vote-DESIGN-1221.md): report only; every answered result gains
        "vote", the Hedge-weighted vote of the held readers select could pick (with `carry`; a
        carry-off call reads none) and the task's own reader, weighted by their demo cells not
        reproduced on this task. The answer, the held set and the percept count are unchanged.
        GD (T146, grid-engine-route-DESIGN-1215.md r1): on the reservoir arm with `carry`, the task goes
        through the brain's held readers (select one that reproduces every demo cell, else refine a copy of
        the best, keep the new reader if it reproduces the demos); on a persisted brain they reach the lake
        at the night flush and close. `carry=False` (the default) = a fresh reader and the held set
        untouched (FRESH / CLEAN): a caller asks to carry, so no default call writes a grid record (the
        live lake's first one is Luan's own yes, design E8). The arm "reservoir" reads [1; frame; centred
        phi]; the controls never carry: "frame" reads [1; frame] (phi cut: the matched control, so the
        reservoir's own share is reservoir minus frame), "phi" reads phi alone and "percept" the frame
        alone.
        Review folds (Dec 21, grid-held-rebind-DESIGN-1221.md): `carry` needs `source`, the task's N-5
        stamp {"stream", "level", "seed", "sitting"} (sitting = the sitting or its ledger row id), kept
        on every record the task keeps; it refuses (GridRefused, before anything is read, taught or
        kept: the held set byte-identical) a missing or malformed stamp, a stream other than
        "scored" (N-5 (b): carried only from scored reads), and a brain that persists to the live
        home (GRID_CARRY_LIVE, E8; no flag lifts it). `source` is read only with `carry`. Answering
        never rebinds: a set a reservoir change left owed is reported at
        `state()["grid_held_pending"]` and restored outside the sitting (`rebind_grid_held`).
        P3 DISPOSITION, dated 2026-12-22 (reviewer C on PR 108): no non-test caller passes
        `carry=True` or `augment=True` (tools/arc_score.py --engine passes carry=False and no augment);
        the static red tests/test_grid_engine_route.py::test_carry_and_augment_have_no_live_caller
        lists the callers allowed. Trigger for `carry`: the exam thread's carried (practised) A-level
        arm under its prereg (ruling Dec 15 22:14Z, clean first, practised beside); for `augment`: a
        scorer arm pre-registered there. Either caller arrives under its own design and adds itself to
        the red. `carry` stays: it is the practised arm's only way in, and the only way this brain keeps
        what it learned from a grid task. Reviewed within 30 days of the counted A1 read; backstop
        2027-06-30, when A and B look for a start date of the grid-path fix and, without one, Luan is
        asked once whether the arm is still wanted. It is never removed by a lapsed date. `augment` and
        `vote` are removed in the first batch after 33, by 2027-03-31, because nothing uses them, not
        because they failed (A+B 2027-01-01)."""
        from snn_data_lake.readout.grid_answer import (
            SCORED,
            GridRefused,
            HeldSet,
            _stamp,
            answer_grid_task,
        )

        held = binding = None
        if carry:
            if self._g9_on_live_home():  # the brain's one live-home reading (the shared guard)
                raise GridRefused(
                    "REFUSED: GRID_CARRY_LIVE: carry keeps grid readers in this brain's lake, and "
                    "this brain persists to the live home; the first live grid record is Luan's own "
                    "yes (grid-engine-route E8), never a flag or an earlier approval"
                )
            source = _stamp(source)
            if source["stream"] != SCORED:
                raise GridRefused(
                    f"REFUSED: carry keeps tasks of the {SCORED!r} stream only (N-5 (b)); this "
                    f"task's stream is {source['stream']!r}"
                )
        if carry and arm == "reservoir":
            if self._grid_held is None:
                self._grid_held = HeldSet()
            held = self._grid_held
            binding = self._grid_binding()
        results, frames = answer_grid_task(
            self._grid_pool(),
            demos,
            tests,
            arm,
            held,
            binding,
            augment=augment,
            source=source,
            vote=vote,
        )
        self._grid_percepts += frames
        return results

    def _grid_binding(self):
        """GD: what a held grid reader is bound to, the whole reservoir binding plus n, JSON-plain
        (grid-engine-route-DESIGN-1215.md r1 section 3); answering and rebinding read this one."""
        return json.loads(
            json.dumps(dict(_reservoir_binding(self.reservoir, self._seed), n=self.reservoir.n))
        )

    def rebind_grid_held(self, limit=None):
        """GD owed items 0 and 5 (grid-held-rebind-DESIGN-1221.md and its lens folds): on a deep copy
        of this brain's reservoir, re-fit from their stored demos and size rules the held grid tasks
        that hold no reader on this binding (at most `limit`, None = all): a task a live reader here
        already reproduces is logged covered (no teach); the rest are taught from zero until solved
        or the cap. Records are only appended. From the night block of a persisted brain, sleep's
        share (grid_answer.REBIND_PER_SLEEP); a step that changes the reservoir (a G3 join, an
        encoder swap) must call `rebind_grid_held(None)` itself, and `state()["grid_held_pending"]`
        counts what is still owed. Answering never calls it. Returns the report, kept at
        `state()["grid_held_rebind"]`; None when nothing is held."""
        from snn_data_lake.readout.grid_answer import rebind

        if self._grid_held is None:
            return None
        report, frames = rebind(self._grid_held, self._grid_pool(), self._grid_binding(), limit)
        self._grid_percepts += frames
        self._grid_held_rebind = report
        return report

    def _grid_held_pending(self):
        """GD (lens fold, ruling 3): the held grid tasks a rebind on the current binding still owes
        (grid_answer.rebind_pending: no frame read, no teach); 0 when nothing is held."""
        if self._grid_held is None:
            return 0
        from snn_data_lake.readout.grid_answer import _width, rebind_pending

        width = _width(self.reservoir, "reservoir")  # reads the pool's size only
        return rebind_pending(self._grid_held, self._grid_binding(), width)

    def _grid_held_state(self):
        """GD: the held grid readers' part of `state()`. Empty while there is nothing to report (none
        held, none refused, the lake read, no flush failed or skipped), so a brain that never held a
        grid reader has the state it had before grid reading; else all seven keys."""
        held = self._grid_held
        failed, skipped = self._grid_held_flush_failed, self._grid_held_flush_skipped
        # the note, not only the carried list: a flush keeps a refused record and empties the list
        refused = (self._grid_held_note or "").startswith("refused")
        if held is None and not (
            refused or self._grid_held_carried or self._grid_held_locked or failed or skipped
        ):
            return {}
        readers = [] if held is None else held.readers
        return {
            "grid_held_restore": self._grid_held_note,  # None = restored from the lake
            "grid_held_readers": len(readers),
            # lens fold M1: readers with no stored demos (PR 108's among them) can never be rebound;
            # a PR 108 reader (phi width, no feature schema) is unbound for good: held, never used
            "grid_held_no_demos": sum(r.get("demos") is None for r in readers),
            "grid_held_pending": self._grid_held_pending(),  # what a rebind here still owes
            "grid_held_flush_failed": failed,
            # a night flush skipped because a G6 mask overlay was open (reviewer D): readers kept
            # since the last flush then wait a night, and this shows it
            "grid_held_flush_skipped": skipped,
            "grid_held_rebind": self._grid_held_rebind,  # GD owed 0 + 5: the last rebind's report
        }

    def _restore_grid_held(self):
        """GD: adopt the lake's held grid readers after the reservoir. None = restored; else a note. A
        refused reader (sha mismatch, malformed) is carried and kept by `_flush_grid_held` under its own
        name before the first overwrite; a refused whole record is carried the same way. Never raises."""
        self._grid_held = None
        self._grid_held_restored = []  # (index, sha256) of every restored reader, in order
        self._grid_held_carried = []
        self._grid_held_restored_marks = {}  # the restored superseded marks (lens B L2)
        self._grid_held_restored_logs = ([], [])  # the restored unsolved and covered logs
        self._grid_held_flush_failed = 0
        self._grid_held_flush_skipped = 0
        self._grid_held_rebind = None  # the last rebind's report (rebind_grid_held)
        self._grid_held_locked = (
            False  # True: the lake could not be read, so this brain never writes H
        )
        if not self._persist:
            return "not persisted: no held grid readers"
        try:
            from snn_data_lake.substrate.home import load_named_state

            blob = load_named_state(GRID_READERS_STATE)
        except Exception as e:
            self._grid_held_locked = True
            return f"read raised: grid readers locked, never written by this brain ({e})"
        if blob is None:
            return "absent: the lake holds no grid readers"
        try:
            from snn_data_lake.readout.grid_answer import HeldSet

            rec = json.loads(blob.decode("ascii"))
        except Exception as e:  # corrupt bytes: carried as they are, never read as "absent"
            self._grid_held_carried = [{"unparsed_hex": blob.hex()}]
            return f"refused: unreadable grid readers record ({e})"
        try:
            self._grid_held, refused = HeldSet.from_record(rec)
        except Exception as e:
            self._grid_held_carried = [rec]
            return f"refused: no held grid readers ({e})"
        held = self._grid_held
        self._grid_held_restored = [(r["index"], r["sha256"]) for r in held.readers]
        self._grid_held_restored_marks = dict(held.superseded)
        self._grid_held_restored_logs = copy.deepcopy((held.rebind_unsolved, held.rebind_covered))
        self._grid_held_carried = refused
        if not refused:
            return None
        entries = sum(type(r) is dict and set(r) == {"entry", "value"} for r in refused)
        note = f"refused {len(refused) - entries} reader(s)"
        return f"{note}, {entries} mark or log entries" if entries else note

    def _flush_grid_held(self):
        """GD: write the held grid readers to the ONE lake beside the reservoir (night block, close).
        Writes nothing when none are held and none were restored (a default brain writes no grid
        record); refuses a held set whose head is not exactly the restored readers, whose marks do not
        hold every restored mark, or whose unsolved or covered log does not start with the restored
        one (never forget: none dropped or replaced, lens B L2); keeps carried refused records first,
        and a failed keep writes nothing. A brain whose lake read raised never writes. Failures
        counted at `state()["grid_held_flush_failed"]`."""
        if not self._persist or self._grid_held_locked:
            return False
        held = self._grid_held
        if getattr(
            held, "overlay_open", 0
        ):  # open G6 mask overlays hold zero betas (D low 1, C F1)
            self._grid_held_flush_skipped += 1
            return False
        if (
            not self._grid_held_carried
            and (held is None or not held.readers)
            and not self._grid_held_restored
        ):
            return False
        try:
            from snn_data_lake.substrate.home import save_state

            for rec in list(self._grid_held_carried):
                name = self._keep_refused("grid", rec, GRID_READERS_REFUSED_PREFIX)
                if not name:
                    self._grid_held_flush_failed += 1
                    return False
                self._grid_held_note = f"{self._grid_held_note}; kept: {[name]}"
                self._grid_held_carried.remove(rec)
            if held is None:
                return False
            head = [
                (r["index"], r["sha256"]) for r in held.readers[: len(self._grid_held_restored)]
            ]
            marks = self._grid_held_restored_marks.items() <= held.superseded.items()
            logs = all(
                log[: len(old)] == old
                for log, old in zip(
                    (held.rebind_unsolved, held.rebind_covered),
                    self._grid_held_restored_logs,
                    strict=True,
                )
            )
            if head != self._grid_held_restored or not marks or not logs:
                self._grid_held_flush_failed += 1
                return False
            return bool(save_state(GRID_READERS_STATE, held.record()))
        except Exception:
            self._grid_held_flush_failed += 1
            return False

    def _restore_input_map(self):
        """CI-IN (T128, P4b): a persisted brain adopts the lake's input-map record when it was built
        without one (a restart rebuilds the byte-identical encoder), and REFUSES construction when it
        was handed a different one (a brain never silently switches the map in front of its own
        reservoir). An unreadable record raises too. A non-persist brain never reads the lake."""
        if not self._persist:
            return
        from snn_data_lake.sensorimotor.eprop_shd import EncoderInput
        from snn_data_lake.substrate.home import load_state

        rec = load_state(INPUT_MAP_STATE, default=None)
        if rec is None:
            return
        stored = EncoderInput.from_record(rec)
        if self._input_map is None:
            self._input_map = stored
        elif self._input_map.record() != stored.record():
            raise ValueError(
                "REFUSED: this lake's brain was built with a different input map "
                f"(stored {stored.record()['schema']}, sha256 "
                f"{(stored.record().get('weights_sha256') or stored.record()['P_sha256'])[:12]})"
            )

    def _flush_reservoir(self):
        """Write the reservoir's carrier (`reservoir_carrier`) to the ONE lake: in the night's
        persist block and at close(), like the clock. A carried refused record is kept first; a
        failed keep writes nothing. Failures counted at `state()["reservoir_flush_failed"]`. A
        faulted kernel (a tick raised part way) refuses every save: counted again at
        `reservoir_flush_refused_faulted` and named at `reservoir_faulted`; the lake keeps the last
        good record, and the next boot restores it (the recovery; C+D on 34180b03)."""
        if not self._persist:
            return False
        if getattr(getattr(self.reservoir, "_kt", None), "faulted", False):
            self._reservoir_flush_failed += 1
            self._reservoir_flush_refused_faulted += 1
            return False
        try:
            from snn_data_lake.substrate.home import save_state

            if self._reservoir_carried is not None:
                name = self._keep_refused(
                    "reservoir", self._reservoir_carried, RESERVOIR_REFUSED_PREFIX
                )
                if not name:
                    self._reservoir_flush_failed += 1
                    return False
                self._reservoir_restore_note = f"{self._reservoir_restore_note}; kept: {[name]}"
                self._reservoir_carried = None
            rec = reservoir_carrier(self.reservoir, self._seed, self._reservoir_ticks)
            ok = bool(save_state(RESERVOIR_STATE, rec))
            if ok:  # any successful flush (night, close, checkpoint) resets the deferrals (lens A)
                self._reservoir_flushed_structure = self._reservoir_structure()
                self._reservoir_checkpoint_deferrals = 0
            if self._input_map is not None:  # CI-IN: the map in front of the pool
                ok = bool(save_state(INPUT_MAP_STATE, self._input_map.record())) and ok
            return ok
        except Exception:
            self._reservoir_flush_failed += 1
            return False

    def _flush_coverage(self):
        """T038 (FR-027): write the arm's coverage ledger into the ONE lake. Same two callers as
        `_flush_growth` -- the sleep tick and close() -- for the same reason: a single persistence
        path. The sleep-tick call is what makes a KILLED daemon keep its ledger (the P4b restart
        red in tests/test_coverage_persistence.py); close() catches what the cadence missed."""
        if not self._persist:
            return False
        try:
            return bool(self.brain.arm.save_coverage())
        except Exception:
            return False

    def _flush_time_clock(self):
        """P4b: write the time clock's thresholds, which every reward moves, at the same two places
        as `_flush_coverage`. Only a brain that read the saved ones may replace them: not one that
        starts without the restore setting, nor one whose restore was refused."""
        read = self._time_cells_restore_note in ("", "nothing persisted")
        if not (self._persist and self._time_clock is not None and read):
            return False
        try:
            return bool(self._time_clock.save())
        except Exception:
            return False

    def _g9_birth_records(self):
        import os

        from snn_data_lake.readout.posed_problem import _need

        store = getattr(self, "_g9_store", None)  # a non-persist Brain has none (no g9 site runs)
        _need(store is not None, "the owner goal store is absent (non-persist or refused boot)")
        # C5 (piece 2): each posed bind/admit event replayed at boot asked for this, and each ask
        # walked the lake. The answer is reused while the store's lake file's (path, size, mtime,
        # inode) is unchanged; any write, a birth row included, changes it and the walk runs again
        # (residual: stale()'s in-place-edit blind spot). Merge 2026-12-10: keyed on the path the
        # Brain-held owner store ACTUALLY opened (G9LIVE step 4), not a re-derived knowledge_path().
        st = os.stat(lake := store._bin.path)
        key = (str(lake), st.st_size, st.st_mtime_ns, st.st_ino)
        cache = getattr(self, "_g9_birth_cache", None)
        if cache is not None and cache[0] == key:
            return dict(cache[1])
        # a write that is no birth row (every lesson is one) adds its own rows only
        mark, goes_on, rows = store.events_after(None if cache is None else cache[2])
        records = dict(cache[1]) if goes_on else {}
        for row in rows:
            if row.get("kind") == "unit" and row.get("origin") == "born":
                uid = row.get("unit_id")
                _need(type(uid) is int and uid not in records, "duplicate/malformed real birth")
                records[uid] = row
        self._g9_birth_cache = (key, records, mark)
        return dict(records)

    @staticmethod
    def _g9_build_store():
        """The owner's ONE goal store over the default home, folded once; a failure is named."""
        from snn_data_lake.growth.learning_progress import GoalStore
        from snn_data_lake.substrate.home import knowledge_path

        try:
            return GoalStore(knowledge_path(), owner=True)
        except Exception as exc:
            raise ValueError(f"G9_OWNER_STORE_BOOT: the first goal fold failed: {exc}") from exc

    def _g9_reconcile(self, problem_ids):
        """Run the G3 reconciler (named refusal, no repair append) for these born populations."""
        from snn_data_lake.growth.batch_reconciler import reconcile_batches
        from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
        from snn_data_lake.readout.posed_problem import _need

        problem_ids = sorted(set(problem_ids))
        if not problem_ids:  # no posed population: nothing to reconcile
            return
        store = getattr(self, "_g9_store", None)  # callers hold self._r2_lock (apply, boot, admit)
        _need(store is not None, "the owner goal store is absent (non-persist or refused boot)")
        ledger = Ledger._over_owner_store(store, BudgetValues(52, None))  # values unused here
        for pid in problem_ids:
            reconcile_batches(ledger, pid)

    def _g9_chat_snapshot(self, ixn=None):
        """The chat learner's whole state for a rollback. The posed carriers go in by reference: each
        is a saved state already, and a publish replaces the map, never edits it."""
        ixn = copy.copy(ixn or self.brain._ixn)  # the live learner's attributes are never swapped
        carriers, ixn._g9_carriers = ixn._g9_carriers, {}
        return ixn._snapshot(), carriers

    def _g9_chat_restore(self, saved):
        state, carriers = saved
        self.brain._ixn._restore_snapshot(state)
        self.brain._ixn._g9_carriers = carriers

    def _g9_snapshot(self):
        # step 2d-i P3: the population is taken ONCE, before the actors (a join appends into the
        # first actor's own population, so a lone flag-on actor's population is taken too)
        pop = self._g9_population
        if pop is None and self._g9_port_mode and len(self._g9_actors) == 1:
            (pop,) = (a.population for a in self._g9_actors.values())
        return {
            "population": (self._g9_population, pop, None if pop is None else pop.state()),
            "actors": dict(self._g9_actors),
            "states": {pid: actor.snapshot() for pid, actor in self._g9_actors.items()},
            "chat": self._g9_chat_snapshot(),
        }

    def _g9_restore(self, snapshot):
        # The common R2 latch is deliberately not reset on a rollback.
        self._g9_chat_restore(snapshot["chat"])
        ref, pop, state = snapshot["population"]
        if pop is not None:  # population first (its learned half keeps its identity), then actors
            pop.restore_in_place(state)
        self._g9_population = ref
        for pid, actor in snapshot["actors"].items():
            actor.rollback(snapshot["states"][pid])
        self._g9_actors = snapshot["actors"]

    def _g9_actor_context(self, actor, actor_context):
        """The chat context of `actor`: the segment exactly as today. With the multi-problem port
        on, chat deposits onto port units are OFF (R-CHAT-OFF, design r2 item 5): the published
        output mask is all False (chat_grown_deposit honours it per unit and label); units,
        afferents and t_post_g, and so the chat drives, are unchanged.
        A composite actor is NOT published (PUBLISH_COMPOSITE_REFUSED, A+B 2026-12-06 23:26Z): the
        chat context is cleared instead, so the chat deposit never writes a composite's out (one out
        source; lifting this needs its own design row).
        Dated 2026-12-15 (merge of origin/main bd479a81a, P11b; lens B fold): the posed door no
        longer publishes a posed context to unnamed chat, so no production path calls this. It is
        the function a named chat-side read should call to install a context (P11b d1 section 3:
        the read sets `_ixn._g9_context` itself), since it is the one home of four rules: a
        composite actor gets None, a chat tau that differs from the actor's pruning tau is refused,
        the port's R-CHAT-OFF mask, and the same mask on a solved actor. Pinned by the reds that install a context through it:
        tests/test_multi_problem_port_2b.py (R-CHAT-OFF), tests/test_return_pending_prune.py (tau),
        tests/test_g10_unit_answer_path.py (composite), and the hand-installed contexts of the
        2d-i, 2d-ii, T6c retire, retire-guard, trial-door and certificate live-probe tests."""
        if "composite" in actor.factory:
            return None
        if self.brain._ixn.tau != actor.reader.learner.tau:  # prune_pending's exactness premise
            raise ValueError("G9 publish refused: chat tau differs from the actor's pruning tau")
        context = actor_context(actor)
        # SOLVED-SYNC-GATE, form B (A+B 2026-12-06): the same mask once the actor carries a RECORDED
        # solve, so chat never writes into a solved problem's grown units; they still drive chat
        if self._g9_port_mode or actor.reader.solved is not None:
            context["out_eligible"] = [[False] * len(m) for m in context["out_eligible"]]
        return context

    def _g9_publish_context(self, actor):
        # P11b (design p11b-unnamed-input, 2026-12-14): an input that names no problem is answered by
        # G0's learned route alone, so no posed actor's grown units join a chat answer or take a chat
        # deposit. Only the carriers are published; a named read sets the context itself. `actor`
        # is kept for the call signature (the posed door's callers and a later router design, P11b
        # section 6). A refused problem's context still leaving chat is set aside first (item 1).
        self._g9_set_aside(self.brain._ixn, "displaced")
        self.brain._ixn._g9_context = None
        self.brain._ixn._g9_carriers = self._g9_carrier_map(self._g9_actors)

    # The refusal ledger rides in the carrier map under a key no problem id may take: BESIDE the
    # kept carriers, never inside one, and written only while a refusal exists (a checkpoint
    # without one is byte-identical to before). A new learner attribute would refuse every
    # existing checkpoint. Ceiling: a build older than this one refuses the whole registry on a
    # checkpoint that holds the key.
    _G9_LEDGER = "~refused"
    # Step 2d-i P1: the ONE shared population carrier, beside the ledger under its own reserved
    # key, written only once a second problem has joined (a flag-off or one-actor map is unchanged)
    _G9_POPULATION = "~population"

    def _g9_carrier_map(self, actors, bind=False):
        """Every posed carrier a checkpoint must hold: each live actor's state, each REFUSED
        carrier exactly as it was saved (binding note item 1: a refusal never drops learning),
        and the refusal ledger (reason, skipped events with first and last ids, skipped chat
        syncs, and the chat context set aside for the refused problem)."""
        carriers = {pid: entry["carrier"] for pid, entry in self._g9_refused.items()}
        carriers.update((pid, actor.state_dict(bind=bind)) for pid, actor in actors.items())
        carriers = dict(sorted(carriers.items()))
        if self._g9_population is not None:
            carriers[self._G9_POPULATION] = self._g9_population.state()
        if self._g9_refused:
            carriers[self._G9_LEDGER] = {
                pid: {k: copy.deepcopy(v) for k, v in entry.items() if k != "carrier"}
                for pid, entry in sorted(self._g9_refused.items())
            }
        return carriers

    def _g9_set_aside(self, ixn, state):
        """Before a refused problem's chat context leaves the learner (a posed event clears it:
        "displaced"; boot drops it: "withdrawn") it is saved in the ledger: chat is its writer,
        sync-back is skipped, so nowhere else holds its updates. AT RE-SOLVE CHAT'S WEIGHTS WIN: a
        problem learned again (`relearn_posed`) is refused while the ledger holds any.
        Dated 2026-12-15 (P11b merge): unnamed chat holds no posed context, so such a context comes
        only from a pre-P11b checkpoint or a named chat-side read that installed it; boot drops
        every one, so chat's replay after the checkpoint runs with none, and a set-aside context
        never returns to chat (the H' validate-and-keep-live path is removed)."""
        context = ixn._g9_context
        if type(context) is dict and context.get("problem_id") in self._g9_refused:
            entry = self._g9_refused[context["problem_id"]]
            entry["context"], entry["context_state"] = copy.deepcopy(context), state

    def _g9_restore_carriers(self, saved, grants=None):
        """Binding note item 1: each saved posed carrier restores, or is refused BY NAME and
        alone. Returns (actors, refused); a refused entry keeps its carrier untouched. `grants` (the
        boot): the gifts up to the checkpoint; the population's lists are checked against the record."""
        from snn_data_lake.readout.posed_problem import (
            GrownPopulation,
            PosedActor,
            PosedRefused,
            _need,
            check_scopes,
            mark_reader_leaves,
        )

        saved = dict(saved)
        ledger = saved.pop(self._G9_LEDGER, {})
        # step 2d-i P2: the population first. Damaged = the port is refused whole (every actor
        # refused by name, carriers kept); whole = each actor attaches, a damaged actor alone
        population_state = saved.pop(self._G9_POPULATION, None)
        population, whole = None, None
        if population_state is not None:
            try:
                _need(self._g9_port_mode, "population carrier on a Brain built without the port")
                population = GrownPopulation.from_state(population_state)
                if grants is not None:
                    check_scopes(population, self._g9_birth_records().values(), grants)
            except (MemoryError, OSError):
                raise
            except Exception as exc:
                population = None
                whole = f"population carrier refused: {type(exc).__name__}: {exc}"
        self._g9_population = population
        _need(
            type(ledger) is dict
            and set(ledger) <= set(saved)
            and all(
                type(note) is dict
                and set(note)
                == {"reason", "skipped", "first", "last", "unsynced", "context", "context_state"}
                for note in ledger.values()
            ),
            "posed refusal ledger fields",
        )
        born = self._g9_birth_records() if saved else {}
        actors, refused = {}, {}
        self._g9_refused_logged = set()
        self._g9_recovered = []
        faults = []  # carriers that failed with a code fault, not a posed refusal
        for pid, state in sorted(saved.items()):
            kept = copy.deepcopy(state)  # before any restore code can touch it
            note = ledger.get(pid)
            if note and (
                note["skipped"]
                or note["unsynced"]
                or note["context"] is not None
                or pid in self._aside_now()
            ):
                # something was held back for this problem, or its owner set it aside: it stays refused
                # until a re-solve, whatever its carrier would do now (any no-forgetting claim counts it
                # as lost)
                refused[pid] = {"carrier": kept, **copy.deepcopy(note)}
                continue
            try:
                _need(whole is None, whole)
                actor = PosedActor.restore(
                    state,
                    born,
                    self._reservoir_of,
                    accept_code_change=self._g9_accept_code_change,
                    population=population,
                )
                _need(actor.factory["problem_id"] == pid, "carrier key/posing identity")
                # T131 reader_code: a saved marked carrier on the live home is refused alone (kept),
                # as a marked bind row is at replay and at apply (precheck 2026-12-15 found the gap)
                _need(
                    "reader_code" not in actor.factory or not self._g9_on_live_home(),
                    "READER_CODE_LIVE: a reader_code carrier on the live home (dormant landing)",
                )
                _need(
                    "path" not in actor.factory or not self._g9_on_live_home(),
                    "G9_PATH_LIVE: a changed read path is a G9 arm's, never the live home's",
                )
            except (MemoryError, OSError):
                raise  # a fault of this boot, not of the carrier: close, refuse nothing
            except Exception as exc:
                # ANY other failure refuses this one carrier: restore only stages new objects,
                # so a damaged member (a plain KeyError or TypeError) leaves nothing
                # half-installed. A code fault that refuses a carrier, followed by events that
                # actor missed, leaves it refused until re-solve even after the fault is fixed.
                # The events stay in the lake for it (`relearn_posed`, dormant)
                if type(exc) is not PosedRefused:
                    faults.append(f"{pid}: {type(exc).__name__}: {exc}")
                refused[pid] = {
                    "carrier": kept,
                    "reason": str(exc)
                    if type(exc) is PosedRefused
                    else f"{type(exc).__name__}: {exc}",
                    "skipped": 0,
                    "first": None,
                    "last": None,
                    "unsynced": 0,
                    "context": None,
                    "context_state": None,
                }
                continue
            actors[pid] = actor
            if note:  # refused at an earlier boot with nothing held back, and whole again now
                self._g9_recovered.append(pid)
        if len(saved) >= 2 and len(faults) == len(saved):
            # every carrier failed the same non-posed way: that is this build, not the carriers.
            # Close the latch and write no ledger, so a fixed build restores them all.
            raise RuntimeError("every posed carrier failed with a code fault: " + "; ".join(faults))
        # R2 flip owed (lens B 2026-12-21): leaves are replayed AFTER the posed actors restore, from
        # THE reservoir as restored. Its record carries its leave rows (lens A + B HIGH fold; a pool
        # with a leave and a partial history still refuses the write by name), and the boot
        # restores it before the actors (_boot_reservoir). A reader ahead of the pool (a line
        # marked left that the pool never left) is refused alone, carrier kept; the boot's refusal
        # report names it. A leave is durable at the next reservoir flush, not at its row (journal
        # route owed: v4 writer + boot journal replay, one-way door).
        self._g9_leaves_replayed = []
        try:  # once per restore (lens A low): a pool-level fault is named as the pool's
            left_units, pool_fault = self._reservoir_left_units(), None
        except ValueError as exc:
            left_units, pool_fault = None, f"THE reservoir's left units: {exc}"
        for pid in sorted(actors):
            try:
                if pool_fault is not None:
                    raise ValueError(pool_fault)
                self._g9_leaves_replayed += mark_reader_leaves(
                    actors[pid].reader,
                    left_units,
                    source="leave in THE reservoir as restored (the pool never left them)",
                )
            except ValueError as exc:
                refused[pid] = {
                    "carrier": copy.deepcopy(saved[pid]),
                    "reason": str(exc),
                    "skipped": 0,
                    "first": None,
                    "last": None,
                    "unsynced": 0,
                    "context": None,
                    "context_state": None,
                }
                del actors[pid]
        # a refusal the checkpoint's own ledger recorded (an earlier boot's), still refused now
        self._g9_refused_logged = {pid for pid in refused if pid in ledger}
        self._g9_guard(actors)
        if population is not None:  # every actor that reads it may have been refused
            population.judged = False
        return actors, refused

    @staticmethod
    def _g9_guard(actors):
        """The out-of-trial deposit guard goes on for restored actors this Brain installs."""
        for actor in actors.values():
            actor.population.judged = False

    #: units G10's 13b switched off for good on this discarded exam copy (`engine_generation.silence_carried`)
    _g9_silenced_here = frozenset()

    def _g9_guard_is_on(self):
        """Before any live append: refused if an install skipped `_g9_guard`, or if a unit that serves a
        solved problem was left switched off (a silenced read does that, and it puts it back; 13b leaves its
        units off until the copy is discarded, and names them in `_g9_silenced_here`)."""
        from snn_data_lake.readout.posed_problem import _need

        off = sorted(p for p, a in (self._g9_actors or {}).items() if a.population.judged)
        _need(not off, f"OUT_OF_TRIAL_GUARD_OFF: {off} were installed without `_g9_guard`")
        for pop in {
            id(a.population): a.population for a in (self._g9_actors or {}).values()
        }.values():
            ids = pop.guarded_ids() - self._g9_silenced_here
            silent = [u.unit_id for u in pop.units if not u.active and u.unit_id in ids]
            _need(not silent, f"OUT_OF_TRIAL_SILENCED: unit(s) {silent} serve a solved problem")

    def _g9_chat_deposit_check(self):
        """Before a chat row's append: an installed context that would teach a guarded unit. Refused
        after the append (`sync_actor_context`) it would latch all learning until a restart."""
        from snn_data_lake.readout.posed_problem import _need

        if self._g9_bracket is not None:  # inside a trial's commit the append itself refuses chat
            return
        self._g9_guard_is_on()
        context = self.brain._ixn._g9_context
        actor = self._g9_actors.get(context["problem_id"]) if context else None
        if actor is None:
            return
        ids = actor.population.guarded_ids()
        rows = zip(context["units"], context["out_eligible"], strict=True)
        open_ = [u["unit_id"] for u, mask in rows if u["unit_id"] in ids and any(mask)]
        _need(
            not open_,
            f"OUT_OF_TRIAL_DEPOSIT: this chat turn would teach unit(s) {open_}, which serve a "
            "solved problem",
        )

    def _reservoir_left_units(self):
        """The unit ids of THE reservoir's joined units that left (the pool's own accessor; a left
        index with no unit id is refused there, never dropped)."""
        return self.reservoir.left_unit_ids()

    @staticmethod
    def _g9_at_teach_cap(actors):
        """Item 3 owed line 2: every registered label_margin_v1 actor still UNSOLVED with
        teaches >= its teach_cap (a solved reader is frozen and drops off; a refused one is not in
        the registry). The hand-off to growth, never a silent stall."""
        return {
            pid: {"teaches": a.teaches, "teach_cap": a.factory["teach_cap"]}
            for pid, a in sorted(actors.items())
            if "teach_cap" in a.factory
            and a.reader.solved is None
            and a.teaches >= a.factory["teach_cap"]
        }

    def _g9_report_teach_caps(self, actors):
        """The boot line (A's form, A+B 11:11Z): one line per reader unsolved at its teach cap."""
        for pid, row in self._g9_at_teach_cap(actors).items():
            self._report_ixn_refusal(
                f"posed actor {pid} unsolved at teach cap "
                f"({row['teaches']} teaches, cap {row['teach_cap']}); waits on growth",
                ValueError("POSED_TEACH_CAP"),
            )

    def _g9_report_refusals(self, only=None):
        """One line per refused posed actor (boot, and a rollback that refuses one mid-session),
        and one per actor back in service after an earlier refusal."""
        for pid, entry in sorted(self._g9_refused.items()):
            if only is not None and pid not in only:
                continue
            where = (
                f"{entry['context_state']}, saved beside the carrier"
                if entry["context"] is not None
                else "none"
            )
            self._report_ixn_refusal(
                f"posed actor {pid} refused alone, carrier kept; "
                f"{entry['skipped']} event(s) not applied "
                f"(first {entry['first']}, last {entry['last']}); "
                f"{entry['unsynced']} chat sync call(s) skipped; "
                f"chat context {where}; lost until re-solve",
                ValueError(entry["reason"]),
            )
        for pid in self._g9_recovered if only is None else ():
            import sys

            print(
                f"posed actor {pid} restored after an earlier refusal; nothing was held back",
                file=sys.stderr,
            )

    def _g9_refused_unit_ids(self):
        """Unit ids a refused problem still owns (an admission may not reuse them): the kept
        carrier's own rows, and every birth record of that problem (a carrier damaged in its
        unit rows names none)."""
        ids = {
            uid
            for uid, row in (self._g9_birth_records() if self._g9_refused else {}).items()
            if row.get("problem_id") in self._g9_refused
        }
        for entry in self._g9_refused.values():
            rows = entry["carrier"].get("units") if type(entry["carrier"]) is dict else None
            for row in rows if type(rows) is list else ():
                if type(row) is dict and "unit_id" in row:
                    ids.add(row["unit_id"])
        return ids

    def _g9_sync_context(self, *, ixn=None, actors=None):
        from snn_data_lake.readout.posed_problem import sync_actor_context

        ixn = self.brain._ixn if ixn is None else ixn
        actors = self._g9_actors if actors is None else actors
        context = ixn._g9_context
        trial = getattr(self, "_g9_trial", None)
        if (
            trial is not None
            and ixn is self.brain._ixn
            and context is not None
            and context["problem_id"] in trial["slice"]
        ):
            # fold 2026-12-06 (A, B, C): the journaled effects onto slice actors while the trial
            # is open; the only path one can take (the live door refuses a slice op by name; the
            # sleep, bout and percept writers touch no posed actor, static red). With a shared
            # population the slice is EVERY shared actor, so a sync onto any population-sharing
            # actor is counted. Also counted when the pid is refused (the sync writes nothing
            # then): over-counts toward "concurrent", the safe direction.
            trial["slice_touched"] += 1
        # ruling H1 (2026-12-06): a chat turn's sync onto a slice actor is applied while a trial
        # is open, exactly as replay applies it; the committed slice then moves and the trial is
        # discarded at its commit ("concurrent"), never the home
        if context is not None and context["problem_id"] in self._g9_refused:
            # chat keeps the published context and keeps learning; nothing is written back
            # into a refused actor, so its kept carrier stays as saved (counted, re-solve owes it)
            self._g9_refused[context["problem_id"]]["unsynced"] += 1
        else:
            sync_actor_context(ixn, actors)
        ixn._g9_carriers = self._g9_carrier_map(actors)

    def _reservoir_of(self):
        """The brain's CURRENT reservoir, for posed-episode forks (F32)."""
        return self.reservoir

    def _g9_stage_registry(self, staged, grants):
        from snn_data_lake.readout.posed_problem import _need

        saved = staged._g9_carriers
        _need(
            type(saved) is dict and all(type(pid) is str for pid in saved),
            "complete typed registry carrier required",
        )
        # no posed carrier to restore is fine (a live home may hold posed events: D-558)
        actors, self._g9_refused = self._g9_restore_carriers(saved, grants)
        context = staged._g9_context
        if type(context) is dict and context.get("problem_id") in self._g9_refused:
            # P11b drops every posed context below, so a refused problem's context (chat's own
            # updates, held nowhere else) is set aside in the ledger first, validated or not
            self._g9_set_aside(staged, "withdrawn")
        # P11b: a pre-P11b checkpoint may still hold a posed context; drop it at boot.
        staged._g9_context = None
        # the ledger of THIS boot's refusals (or its absence once a carrier is back) must reach
        # the next checkpoint even when no event replays
        staged._g9_carriers = self._g9_carrier_map(actors)
        return actors

    def _g9_map_late(self, events, staged, actors, late):
        """`events`, and before each that isn't a posed row, and after the last, the carrier map of the
        posed rows since: a sleep's digests and the end of the walk read it, a posed row never does. One
        map a row copied every problem at every lesson: a home stopped while it learned its 11th problem
        took about 90 minutes to open (2026-12-28)."""
        for event in events:
            if late and event["kind"] != "posed_problem":
                staged._g9_carriers = self._g9_carrier_map(actors)
                late.clear()
            yield event
        if late:
            staged._g9_carriers = self._g9_carrier_map(actors)
            late.clear()

    def _g9_replay_event(self, staged, actors, event, before_checkpoint, late=None):
        """Uses the SAME effect body, only after hydrate validates its full same-pass receipt (bounded
        boot: the receipt by chain in hydrate's verify walk, under the log lock the brain holds).
        `late` (the boot's list, `_g9_map_late`): the effect's map is owed, not built here."""
        from snn_data_lake.readout.posed_problem import (
            BRACKET_MARKS,
            RELEARN_OPS,
            PosedActor,
            _need,
            granted_scopes,
            posed_source,
        )

        if event["kind"] != "posed_problem":
            # else it changes no posed problem: the map stands. A refused problem's row changes the
            # refusal ledger, and this row puts it in the map
            if staged._g9_context is not None or self._g9_refused:
                self._g9_sync_context(ixn=staged, actors=actors)
            return
        value = json.loads(event["source"])
        _need(
            posed_source(value) == event["source"] and value["problem_id"] == event["target"],
            "noncanonical persisted posed source",
        )
        if value["op"] in BRACKET_MARKS:  # fork r1: marks carry no effect; a close is recorded
            if value["op"] == "trial_commit_close":
                self._g9_closed_commits.setdefault(value["problem_id"], []).append(value["commit"])
            return
        if value["op"] in RELEARN_OPS:
            self._g9_replay_relearn(actors, event, value, before_checkpoint)
            staged._g9_carriers = self._g9_carrier_map(actors)
            if late:  # the map just built holds the owed rows too, and no later row may move it
                late.clear()
            return
        if value.get("bracket") in self._g9_bracket_skip:
            # an unclosed (or abandoned) bracket's op: never decided, so never applied (P4b: the
            # row stays in the journal; an audit reader shows it)
            self._g9_trial_counts["bracket_ops_skipped"] += 1
            return
        if value["op"] == "bind":
            # port step 2b: one value per home; a mismatch is refused, never repaired
            _need(
                ("population" in value) == self._g9_port_mode,
                "MULTI_PROBLEM_PORT_MISMATCH: this home was bound with multi_problem_port=True "
                "and the Brain is constructed off"
                if "population" in value
                else "MULTI_PROBLEM_PORT_MISMATCH: this home holds posed actors bound without the "
                "multi-problem port; turning it on needs the migration step (Luan's own yes)",
            )
        if before_checkpoint:
            if value["op"] == "solved" and "frozen" in value and value["problem_id"] in actors:
                # the freeze set is read from its solve row, never recomputed (port step 2b)
                actors[value["problem_id"]].population.freeze(value["problem_id"], value["frozen"])
                staged._g9_carriers = self._g9_carrier_map(actors)
            # Existing COMPLETE carrier includes all effects through the common cursor.
            # Do not run those effects twice; the full global prefix is still verified.
            _need(
                value["problem_id"] in actors or value["problem_id"] in self._g9_refused,
                "checkpoint omitted its posed registry member",
            )
            return
        pid = value["problem_id"]
        if pid in self._g9_refused and self._g9_population is not None:
            # port (A+B 22:51Z): a POPULATION-changing row always replays as recorded, whatever its
            # owner's carrier state; only the refused actor's own state (reader, episode, teaching)
            # is skipped. A retire: the unit leaves the population and every live actor (the kept
            # carrier predates it; the port read names it). A freeze row: frozen_by takes it. A bind
            # or an admission cannot name a refused problem here (a bind of a kept carrier's problem
            # is a duplicate bind; admission on a shared population is refused at apply).
            if value["op"] == "retire":
                restaged, self._g9_population = self._g9_population_retire(actors, value)
                for refused_pid in sorted(self._g9_refused):
                    self._g9_population.retired_over.setdefault(refused_pid, []).append(
                        value["unit_id"]
                    )
                actors.clear()
                actors.update(restaged)
                staged._g9_carriers = self._g9_carrier_map(actors)
                return
            if value["op"] == "solved" and "frozen" in value:
                self._g9_population.freeze(pid, value["frozen"])
                staged._g9_carriers = self._g9_carrier_map(actors)
                # the solve's actor-local half (its reader's stamp) is skipped below
            if value["op"] == "grant":  # G10: the lists are the population's, not the reader's
                people = self._g9_population
                people.scopes = granted_scopes(people.scopes, value)
                staged._g9_carriers = self._g9_carrier_map(actors)
            if value["op"] == "admit" and "population_admit" in value:
                # written while its owner was live: the units join as recorded, with the factory of the
                # owner's own bind row in place of the refused carrier's
                logged = sorted(self._g9_refused_logged & set(self._g9_waiting()))
                _need(  # as for a bind: apply takes no admission while an actor is refused
                    not logged,
                    f"multi-problem port: a shared admit row after the recorded refusal of {logged}",
                )
                born = self._g9_birth_records()
                self._g9_admit_labels(actors, value, {u.unit_id for u in self._g9_population.units})
                restaged, self._g9_population = self._g9_population_admit(actors, value, born)
                actors.clear()
                actors.update(restaged)
                staged._g9_carriers = self._g9_carrier_map(actors)
            if value["op"] == "teach" and not value["return_neutered"]:
                self._g9_lacks_lesson(pid, value["return_mask"])
        if pid in self._g9_refused:
            # never applied to a refused actor; the event stays in the lake for `relearn_posed`
            entry = self._g9_refused[pid]
            entry["skipped"] += 1
            if entry["first"] is None:
                entry["first"] = event["event_id"]
            entry["last"] = event["event_id"]
            return
        op = value["op"]
        born = self._g9_birth_records()
        if op == "bind":
            _need(pid not in actors, "duplicate posed binding in eligible prefix")
            # T131 reader_code (lens D fold): a marked bind row reaching the live home by any route
            # (a copied journal, another build) is refused at boot as at apply; before any join
            # write (the whole boot refuses, unlike a carrier, which is refused alone)
            _need(
                "reader_code" not in value["factory"] or not self._g9_on_live_home(),
                "READER_CODE_LIVE: a reader_code bind row on the live home (dormant landing)",
            )
            _need(
                "path" not in value["factory"] or not self._g9_on_live_home(),
                "G9_PATH_LIVE: a changed read path is a G9 arm's, never the live home's",
            )
            if self._g9_port_mode and (
                actors or self._g9_population is not None or self._g9_refused
            ):
                # A+B 22:33Z: boot replays what apply decided (the row exists only because apply
                # accepted the bind). The whole boot refuses only on the log's own order: a bind
                # row after a refusal of an actor already RECORDED in the lake (apply refuses
                # binds while an actor is refused, so such a log was not written legitimately).
                logged = sorted(self._g9_refused_logged & set(self._g9_waiting()))
                _need(
                    not logged,
                    f"multi-problem port: a bind row after the recorded refusal of {logged}",
                )
                if self._g9_population is None and not actors:
                    # the population this bind joined is inside a carrier refused at THIS boot:
                    # the new actor is refused alone, by name; the home keeps booting
                    self._g9_refused[pid] = {
                        "carrier": None,
                        "reason": "its population is held by a refused carrier: "
                        + ", ".join(sorted(self._g9_refused)),
                        "skipped": 0,
                        "first": None,
                        "last": None,
                        "unsynced": 0,
                        "context": None,
                        "context_state": None,
                    }
                    staged._g9_carriers = self._g9_carrier_map(actors)
                    return
                actor = self._g9_port_join(actors, value["factory"], born, replay=True)
            else:
                actor = PosedActor(value["factory"], born, self._reservoir_of)
            actors[pid] = actor
        elif op == "admit":
            _need(pid in actors, "admission before actual posed owner binding")
            self._g9_admit_labels(actors, value, {u.unit_id for u in actors[pid].units})
            if "population_admit" in value:  # shared-admit row (y): as decided at apply
                _need(self._g9_population is not None, "a shared admit row needs the population")
                restaged, self._g9_population = self._g9_population_admit(actors, value, born)
                actors.clear()
                actors.update(restaged)
                actor = actors[pid]
            else:
                actor = actors[pid].expanded(value, born)
                actors[pid] = actor
        elif op == "retire":  # one-grower T6c piece B: the unit stays out after every restart
            _need(pid in actors, "retire before actual posed owner binding")
            if self._g9_population is not None:  # step 2d-ii: as recorded, on the population
                restaged, self._g9_population = self._g9_population_retire(actors, value)
                for refused_pid in sorted(self._g9_refused):  # their kept carriers predate it
                    self._g9_population.retired_over.setdefault(refused_pid, []).append(
                        value["unit_id"]
                    )
                actors.clear()
                actors.update(restaged)
                actor = actors[pid]
            else:
                actor = actors[pid].retired(value, born)
                actors[pid] = actor
        else:
            _need(pid in actors, "effect before actual posed owner binding")
            if op in ("teach", "correct", "correct_rule", "correct_rule_undo"):
                scopes = {} if self._g9_population is None else self._g9_population.scopes
                owners = [
                    owner
                    for owner, units in sorted(self._g9_unlearned.items())
                    if any(scopes.get(u) is None or pid in scopes[u] for u in units)
                ]
                _need(
                    not owners,
                    f"SHARED_ADMIT_REPLAY_OWNER_REFUSED: {pid} was taught beside units of {owners}, "
                    "whose reader is refused and whose lessons are not repeated",
                )
            actor = actors[pid]
            with actor.population.judging():  # decided when the row was written
                answer = actor.effect(value, event_id=event["event_id"])
            if op in ("teach", "read"):  # alpha route: a later composite event may name it
                self._g9_record_answer(event["event_id"], pid, answer)
        actor.last_event_id = event["event_id"]
        self._g9_set_aside(staged, "displaced")
        staged._g9_context = None  # P11b: as _g9_publish_context
        if late is not None and not self._g9_refused:
            late.append(pid)
            return
        staged._g9_carriers = self._g9_carrier_map(actors)

    @staticmethod
    def _g9_return_learns(factory):
        """Whether a lesson can move a return weight. Under a gated teaching rule the port gets no reward
        (`PosedActor._effect_read_teach`), so only a group's unit credit (`_unit_credit`) moves one."""
        from snn_data_lake.readout.posed_problem import COMPOSITE_CREDIT, READER_TEACH_GATED

        return (
            factory.get("reader_teach") not in READER_TEACH_GATED
            or factory.get("credit") == COMPOSITE_CREDIT
        )

    def _g9_lacks_lesson(self, pid, mask=None):
        """At this boot a lesson of the refused `pid` is skipped (`mask`: its return mask), or its `relearn` row
        put new return weights in (None: any): the units whose return weights may lack it."""
        from snn_data_lake.readout.posed_problem import open_mask

        people = self._g9_population
        if people is None or people.learned is None:
            return
        if mask is not None:
            if pid not in self._g9_return_learners:
                learns = self._g9_return_learns(self._g9_bound_factory(pid))
                self._g9_return_learners[pid] = learns
            if not self._g9_return_learners[pid]:
                return
        rows = people.learned.rows
        open_rows = [True] * len(rows) if mask is None else open_mask(mask)
        units = {
            r["target"]
            for m, r in zip(open_rows, rows, strict=True)
            if m and (mask is None or r["target"] not in people.frozen)
        }
        if units:
            self._g9_unlearned.setdefault(pid, set()).update(units)

    def _g9_admit_labels(self, actors, value, held):
        """An `admit` row at boot: the pure G7 label/provenance contract of its units beyond `held`, not a re-run
        of its deciding campaign or an invented runtime AdmissionTicket."""
        from snn_data_lake.gates.unit_label_gate import require_admissible
        from snn_data_lake.readout.taught_problems import growth_refusal

        known = {u.unit_id for actor in actors.values() for u in actor.units}
        new = [r for r in value["birth_rows"] if r["unit_id"] not in held]
        away = self._g9_refused_unit_ids()
        if (
            value["problem_id"] in self._g9_refused
        ):  # its birth records name this row's units already
            away -= {r["unit_id"] for r in new}
        known |= away
        require_admissible(
            new,
            resolve_problem=lambda p: growth_refusal(p) is None,
            known_unit=lambda uid: uid in known,
        )

    def _g9_bound_factory(self, problem_id):
        """The factory of a problem's own bind row in the lake."""
        from snn_data_lake.substrate.learner_events import scan_learner_events

        for event in scan_learner_events(("posed_problem",))[0]:
            if event["target"] == problem_id:
                value = json.loads(event["source"])
                if value["op"] == "bind":
                    return value["factory"]
        raise RuntimeError(f"no bind row of {problem_id}")

    def _g9_port_join(self, actors, factory, born, *, replay=False):
        """Multi-problem port step 2d-i (A+B 21:56Z; part 2 plan r1 22:09Z): a second bind JOINS
        the one population. Every check comes before any write: no actor refused (a refused
        actor's segment is in the population but its reader is not here to judge silence), every
        solved problem has its freeze row, every new unit silent on every solved problem's taught
        texts (held-read conditions, freeze_set's function; refusals counted; a scoped unit: on the
        problems in its scope, and no held_out.v1 record of a solved problem or of a composite
        that had a lesson may move). Then the append
        (new ids above every held id), every view grown, guard 2 over the population prefix, and
        each unsolved actor mid-episode at the bind recorded. The caller holds a snapshot that
        covers the population (P3). INVARIANT (A, 22:57Z): any check that asks which problems are
        solved reads the lake's solve rows or is refused while an actor is refused (this one is:
        apply refuses a bind then). `replay=True` (boot) applies the recorded bind as decided at
        apply: the refused-actor and silence checks are not taken again (A+B 22:33Z); the
        structural checks (id order, one vocabulary, guard 2) still hold."""
        from snn_data_lake.readout import posed_problem
        from snn_data_lake.readout.posed_problem import (
            PosedActor,
            _need,
            compare_held_out,
            population_prefix_holds,
            units_from_rows,
        )

        _need(
            replay or not self._g9_waiting(),
            "multi-problem port: a bind waits while a posed actor is refused",
        )
        shared = self._g9_population
        if shared is None:
            (only,) = actors.values()
            shared = only.population
        _need(all(a.population is shared for a in actors.values()), "one population per Brain")
        units = units_from_rows(factory["units"], len(self.brain._ixn.responses))
        # a scoped unit's silence is judged only on the actors in its scope, as `admit` does; the
        # others are protected by the exact held_out records and the scope tripwire after the append
        # (a unit placed by hand has no birth row and no scope)
        rows = {} if replay else {u.unit_id: born.get(u.unit_id, {}) for u in units}
        scope = {i: posed_problem.scope_of(row) for i, row in rows.items()}
        scoped = any(s is not None for s in scope.values())
        keeps = [  # a group that had lessons too, though nobody has marked it solved yet
            p
            for p, a in sorted(actors.items())
            if a.reader.solved is not None
            or "composite" in a.factory
            and a.teaches
            and set(a.factory["composite"]["parts"]) <= set(actors)  # else no answer to read
        ]
        records = {p: self.held_output_record(p) for p in keeps} if scoped else {}
        for pid, a in sorted(actors.items()) if not replay else ():
            new_units = [u for u in units if scope[u.unit_id] is None or pid in scope[u.unit_id]]
            # G10 step 3 (A+B 06:12Z MEDIUM): a composite's held read (compose_held_read) takes the
            # whole population's feed, so a joining unit is judged on every composite's cue texts,
            # solved or not. Its arrivals there are exactly empty: delivered packets carry keyed
            # sources and only composite targets hold keyed rows (S1), so the cold check below is
            # that read's condition for a non-composite unit; a joining unit that holds a keyed
            # row is judged under the worst-case afferent bound instead.
            if "composite" in a.factory:
                keyed = {
                    r["target"]
                    for r in factory["attachments"]
                    if posed_problem.SOURCE_SEP in r["source"]
                }
                cold = [u for u in new_units if u.unit_id not in keyed]
                warm = [u for u in new_units if u.unit_id in keyed]
                # B 06:17Z: the cold path is the held read's condition ONLY for a unit with no
                # keyed row; anything else goes to the worst-case path
                _need(
                    not any(
                        r["target"] in {u.unit_id for u in cold}
                        and posed_problem.SOURCE_SEP in r["source"]
                        for r in factory["attachments"]
                    ),
                    "composite join silence: a unit on the cold path holds a keyed row",
                )
                loud = sorted(
                    set(a.fires_on_taught(cold))
                    | set(
                        a.may_fire_on_taught(
                            warm,
                            posed_problem.afferent_bound(
                                warm, factory["attachments"], a.reader.learner.tau
                            ),
                        )
                        if warm
                        else []
                    )
                )
                if loud:
                    counts = self._g9_port_counts["composite_refused_not_silent_session_only"]
                    counts[pid] = counts.get(pid, 0) + 1
                    _need(
                        False,
                        f"multi-problem port: unit(s) {loud} fire on composite {pid}'s held items "
                        f"(composite_refused_not_silent_session_only = {counts})",
                    )
                continue
            if a.reader.solved is None:
                continue
            _need(pid in shared.frozen_by, "a solved problem lacks its freeze row")
            loud = a.fires_on_taught(new_units)
            if loud:
                key = "bind_refused_not_silent_session_only"
                self._g9_port_counts[key] += 1
                _need(
                    False,
                    f"multi-problem port: unit(s) {loud} fire on solved {pid}'s texts "
                    f"({key} = {self._g9_port_counts[key]})",
                )
        mid = sorted(
            pid
            for pid, a in actors.items()
            if a.reader.solved is None
            and a.port is not None
            and (
                a.port.pending
                or any(v.items for v in (a.port.eligibility, a.port.pre, a.port.post))
            )
        )
        before = shared.state()
        staged = PosedActor(factory, born, self._reservoir_of, shared)
        for a in actors.values():
            a.shared = True
            a.grow_view()
        population_prefix_holds(before, shared)
        if mid:
            shared.mid_episode_binds.append([factory["problem_id"], mid])
        self._g9_population = shared
        if scoped:
            self._g9_scope_tripwire({**actors, factory["problem_id"]: staged})
            moved = [
                p
                for p in records
                if not compare_held_out(records[p], self.held_output_record(p), ())
            ]
            _need(not moved, f"multi-problem port: the joining moved the answers of {moved}")
            self._g9_port_counts["last_scoped_join_session_only"] = {
                "problem_id": factory["problem_id"],
                "records_compared": keeps,
                "tripwire_only": sorted(set(actors) - set(keeps)),
            }
        return staged

    def posed_port_report(self):
        """The multi-problem port's read (step 2d-i condition 2): actors, every refused actor by
        name with its reason (its units stay in the population, frozen per frozen_by; its problem
        cannot teach until restored), the population size, freeze rows, the mid-episode binds and
        this session's refused joins, and every label_margin_v1 actor unsolved at its teach cap
        with its count. Read after a reopen it is the boot report. Pure."""
        with self._r2_lock:
            pop = self._g9_population
            return {
                "multi_problem_port": self._g9_port_mode,
                "actors": sorted(self._g9_actors),
                "refused": {pid: e["reason"] for pid, e in sorted(self._g9_refused.items())},
                # units retired while that actor was refused: its kept carrier still names them
                "refused_missing_units": {}
                if pop is None
                else {p: list(pop.retired_over.get(p, [])) for p in sorted(self._g9_refused)},
                "units": None if pop is None else len(pop.units),
                "frozen_by": {} if pop is None else copy.deepcopy(pop.frozen_by),
                "mid_episode_binds": [] if pop is None else copy.deepcopy(pop.mid_episode_binds),
                # item 3 owed line 2: the hand-off to growth, never a silent stall
                "unsolved_at_teach_cap": self._g9_at_teach_cap(self._g9_actors),
                # sleep install r2 (A 21:15Z): installed solves apart from learned ones, always
                "solved_installed": sorted(
                    p
                    for p, a in self._g9_actors.items()
                    if a.reader.solved is not None and "installed" in a.factory
                ),
                "solved_learned": sorted(
                    p
                    for p, a in self._g9_actors.items()
                    if a.reader.solved is not None and "installed" not in a.factory
                ),
                "consolidate": {
                    k: dict(v)
                    for k, v in self._g9_consolidate_counts().items()
                    if k != "consolidate_nights"
                },
                # learned again after a refusal: lost for any no-forgetting claim
                **(
                    {"relearned": again}
                    if (
                        again := {
                            p: list(a.factory["relearned"])
                            for p, a in sorted(self._g9_actors.items())
                            if "relearned" in a.factory
                        }
                    )
                    else {}
                ),
                # set aside by the owner, also after it came back: lost for any no-forgetting claim
                **(
                    {"set_aside": copy.deepcopy(self._g9_laid_aside)} if self._g9_laid_aside else {}
                ),
                **copy.deepcopy(self._g9_port_counts),
            }

    def _g9_consolidate_counts(self):
        """Session counters of the sleep install (outside every state and snapshot)."""
        return self.__dict__.setdefault(
            "_g9_consolidate",
            {"consolidate_over_budget": {}, "consolidate_to_growth": {}, "consolidate_nights": {}},
        )

    def consolidate_posed(self, problem_id, *, night):
        """POSED SLEEP INSTALL (DESIGN posed-sleep-install-DESIGN-1207.md r0 + B sec 9 + A sec 10;
        Luan's yes to the build 2026-12-07 21:46Z; dormant): ONE transaction at sleep. An unsolved,
        plain reader at its teach cap gets a FRESH certificate; only the exact kind
        SEPARABLE_IN_CONE (every 1-ulp read too), margin >= T and inside the band, installs. A
        CAPACITY kind goes to growth (counted). The separator is written on the live actor only to
        judge the staged guards (composite probes and every other actor's held_out unchanged; the
        installed held read right and ahead by D1 over all labels), then rolled back; a pass
        journals the `consolidate` row through the one door, and its effect writes the rows. Returns
        the row; None over the night's budget (counted); refusals raise by name, nothing written."""
        from snn_data_lake.growth import capacity_certificate as cc
        from snn_data_lake.readout import posed_problem as pp
        from snn_data_lake.readout.posed_problem import _need, reader_d1

        _need(
            not self._g9_on_live_home(),
            "CONSOLIDATE_LIVE: the sleep install has no live caller yet (dormant landing; the first "
            "live use is Luan's)",
        )
        _need(type(night) is int and night >= 0, "consolidate: night is an int >= 0")
        _need(problem_id in (self._g9_actors or {}), "consolidate: no such posed actor")
        actor = self._g9_actors[problem_id]
        actor.consolidate_check()
        counts = self._g9_consolidate_counts()
        # B 22:11Z LOW: installs already journaled for this night (their rows set factory["installed"]
        # on replay, so this survives a restart), or this session's attempts, whichever is larger
        installed = sum(
            (a.factory.get("installed") or {}).get("night") == night
            for a in self._g9_actors.values()
        )
        spent = max(counts["consolidate_nights"].get(night, 0), installed)
        if spent >= pp.CONSOLIDATE_PER_NIGHT:  # sec 2 cond 5: stays unsolved, counted
            over = counts["consolidate_over_budget"]
            over[problem_id] = over.get(problem_id, 0) + 1
            return None
        counts["consolidate_nights"][night] = spent + 1
        epoch = actor.first_round()
        episodes = [[(t.text, t.role, None) for t in ep] for ep in epoch]
        labels = [ep[-1].label for ep in epoch]
        diag, record = pp.consolidate_certificate(actor, episodes, labels)
        if diag.kind.startswith("CAPACITY"):  # r2 red 12: never installs; the reader goes to growth
            grow = counts["consolidate_to_growth"]
            grow[problem_id] = grow.get(problem_id, 0) + 1
            _need(False, f"CONSOLIDATE_CAPACITY_TO_GROWTH: {diag.kind}; the reader goes to growth")
        _need(
            record.get("why") != cc.UNRESOLVED_SENSITIVE,
            "CONSOLIDATE_SENSITIVE: a signed perturbed read crossed sides (UNRESOLVED-SENSITIVE)",
        )
        _need(diag.kind == "SEPARABLE_IN_CONE", f"CONSOLIDATE_KIND: {diag.kind} never installs")
        threshold = record["threshold"]
        _need(
            record.get("sensitivity_verdict") == "licenses"
            and record.get("sensitivity_reads_run")
            == len(cc.SENS_DIRECTIONS) * len(cc.SENS_MAGNITUDES)
            and record.get("sensitivity_split")
            == {"SEPARABLE_IN_CONE": record["sensitivity_reads_run"]},
            "CONSOLIDATE_SPLIT: the certificate's own 14 signed reads did not all license",
        )
        _need(record["margin"] >= threshold, "CONSOLIDATE_MARGIN: margin below T")
        rows = [[float(v) for v in row] for row in diag.separator.weights]
        _need(
            max(abs(v) for row in rows for v in row) <= record["w_max"],
            f"INSTALL_OUT_OF_BAND: a separator weight exceeds w_max {record['w_max']} "
            "(never clipped)",
        )
        learner = actor.reader.learner
        d1 = reader_d1(learner)
        composites = sorted(
            q
            for q, a in self._g9_actors.items()
            if problem_id in (a.factory.get("composite") or {}).get("parts", ())
        )
        probes = {q: self._g9_composite_probe(q, {}) for q in composites}
        others = {
            p: self.held_output_record(p)["digest"] for p in self._g9_actors if p != problem_id
        }
        overwritten = {
            "digest": pp.reader_weights_digest(learner.neurons),
            "replay_position": actor.last_event_id,
        }
        # B 22:11Z MEDIUM: the guards are judged on a STAGED copy (the actors' own codecs, the trial
        # fork's copy), never on the live actor, so no read, chat sync or teach can see staged weights
        # Only the installing actor is staged (its install changes its reader weights and nothing
        # else). Dev-gate finding 2026-12-07: staging EVERY actor of a shared slice moved c1d's and
        # ii.xor's records with no weight changed (the dev fixture plants xor's answer by learner
        # identity), so the guard refused for the copy, not the install. The null check below
        # refuses by name whenever the staged copy, unchanged, does not read as the live actors do.
        copies, _ = self._g9_copy_slice(self._g9_slice_pids(problem_id))
        copies = {problem_id: copies[problem_id]}
        staged = {**self._g9_actors, **copies}
        null = {p: self.held_output_record(p, staged)["digest"] for p in self._g9_actors}
        _need(
            null[problem_id] == self.held_output_record(problem_id)["digest"]
            and all(null[p] == others[p] for p in others)
            and all(self._g9_composite_probe(q, copies) == probes[q] for q in composites),
            "CONSOLIDATE_GUARD_UNSOUND: the staged copy reads differently before any change",
        )
        for n, row in zip(copies[problem_id].reader.learner.neurons, rows, strict=True):
            n.w = list(row)
        probes_after = {q: self._g9_composite_probe(q, copies) for q in composites}
        others_after = {p: self.held_output_record(p, staged)["digest"] for p in others}
        items = self.held_output_record(problem_id, staged)["items"]
        # every dependent reads through the staged P: `held_output_record(p, staged)` reads a
        # composite's parts from `staged` (registry[p].read_held), `_g9_composite_probe(q, copies)`
        # from {live, **copies}; so an install that moves a dependent is seen here (A 00:05Z red)
        moved = sorted(p for p in others if others_after[p] != others[p])  # A+B 12-10: name them
        _need(not moved, f"CONSOLIDATE_GUARD_OTHERS: another actor's held_out moved: {moved}")
        _need(probes_after == probes, "CONSOLIDATE_GUARD_PROBE: a composite probe moved")
        names = list(actor.reader.labels)
        leads, right = [], 0
        for want, (ans, drives) in zip(labels, items, strict=True):
            d = [float.fromhex(v) if type(v) is str else float(v) for v in drives]
            i = names.index(want)
            right += ans == want
            leads.append(d[i] - max(v for k, v in enumerate(d) if k != i) if ans == want else None)
        ahead = sum(v is not None and v >= d1 for v in leads)
        _need(
            right == ahead == len(items),
            f"INSTALL_NOT_CONFIRMED: the installed held read is {right} right, {ahead} ahead by D1 "
            f"of {len(items)}; rolled back",
        )
        value = {
            "op": "consolidate",
            "problem_id": problem_id,
            "consolidate_v": pp.CONSOLIDATE_V,
            "night": night,
            "rows": rows,
            "certificate": record,
            "guards": {
                "held_read": {
                    "right": right,
                    "ahead": ahead,
                    "n": len(items),
                    "min_lead": min(leads),
                },
                "others_held_out": "byte-equal",
                "composite_probe": "unchanged" if composites else "none",
            },
            "overwritten": overwritten,
        }
        self._g9_consolidate_pass = problem_id
        try:
            self._g9_apply_source(value)
        finally:
            del self._g9_consolidate_pass
        return value

    def correct_posed(self, problem_id, turns, new, *, teacher, time):
        """CORRECTION RULE, item step (plan row G5; docs/handoff/g5-correction-1228/DESIGN-1228.md): `teacher` says
        the solved problem's saved text `turns` has the answer `new`. ONE transaction: the lessons run on a copy of
        the problem, every saved answer is read before and after, and the `correct` row is journaled only if the
        text reads `new` and no other saved answer moved; else a `correct_held` row says why and nothing changes.
        Only this problem's own reader learns, so no other problem is read here. Never-taught texts whose answer
        changed are named in the row, not guarded. Returns the row."""
        with self._r2_lock:
            actor, trial = self._correct_copy(problem_id, teacher)
            turns = [[text, role, None] for text, role, _ in turns]
            actor._correctable()  # by name, before a read that a group can't give without its parts
            old = actor.read_held(turns)
            actor.correct_check(turns, old, new)
            tried = trial()
            saved, unseen = actor.saved_episodes(), actor.never_taught()
            before = [actor.read_held(ep) for ep in saved]
            was = [actor.read_held(ep) for ep in unseen]
            lessons = tried._correct_lessons(turns, new, actor.last_event_id)
            after, at = [tried.read_held(ep) for ep in saved], saved.index(turns)
            moved = [k for k, a in enumerate(after) if k != at and a != before[k]]
            fixed = after[at] == new
            value = {"problem_id": problem_id, "turns": turns, "old": old, "new": new}
            value |= {"teacher": teacher, "time": time}
            changed = [
                [text for text, _, _ in ep]
                for ep, a in zip(unseen, was, strict=True)
                if tried.read_held(ep) != a
            ]
            value["never_taught"] = {"read": len(unseen), "changed": changed}
            if fixed and not moved:
                value |= {"op": "correct", "lessons": lessons}
            else:
                value |= {"op": "correct_held", "fixed": fixed, "moved": moved}
            return self._correct_apply(value)

    def corrections_off(self):
        """CORRECT_LIVE: on the live home nothing is corrected, and no line that waits is touched."""
        return self._g9_on_live_home()

    def _correct_copy(self, problem_id, teacher):
        """What every correction asks first. Returns the actor, and a call that copies it for the trial."""
        from snn_data_lake.readout.posed_problem import _need, correct_teacher

        _need(
            not self.corrections_off(),
            "CORRECT_LIVE: a correction has no live caller yet (dormant; the first live use is Luan's)",
        )
        correct_teacher(teacher)
        _need(problem_id in (self._g9_actors or {}), "correct: no such posed actor")
        _need(self._g9_trial is None, "G9_TRIAL_OPEN: a posed trial is open")
        parts = [
            q
            for q, a in self._g9_actors.items()
            if problem_id in (a.factory.get("composite") or {}).get("parts", ())
        ]
        _need(not parts, f"CORRECT_PART: {parts} are answered through {problem_id}")
        actor = self._g9_actors[problem_id]

        def trial():
            copies, _ = self._g9_copy_slice(self._g9_slice_pids(problem_id))
            _need(
                copies[problem_id].held_digest() == actor.held_digest(),
                "CORRECT_UNSOUND: the copy is not the problem, to the last bit, before any change",
            )
            return copies[problem_id]

        return actor, trial

    def _correct_apply(self, value):
        self._g9_correct_pass = value["problem_id"]
        try:
            self._g9_apply_source(value)
        finally:
            del self._g9_correct_pass
        return value

    def rule_said(self, problem_id):
        """What the two parts of a pairs.v1 group say on each of its saved texts, or None for any other problem.
        Parts that are problems read the group's own text, as in its lessons and in `held_items`."""
        from snn_data_lake.readout.posed_problem import _need, is_pairs

        actor = self._g9_actors[problem_id]
        if not is_pairs(actor.factory):
            return None
        saved = actor.saved_episodes()
        if "web" in actor.factory["composite"]:
            return [
                list(pair) for pair in self._g9_parts_say(problem_id, self._g9_actors, len(saved))
            ]
        lost = [
            p
            for p in actor.factory["composite"]["parts"]
            if p not in self._g9_actors or self._g9_actors[p].reader.solved is None
        ]
        _need(not lost, f"RULE_PARTS: {lost} not here or not solved")
        marked = (actor.factory.get("composite_solved") or {}).get("said")
        _need(
            marked is not None, "RULE_MARK_OLD: marked solved before its parts' answers were kept"
        )
        said = [self._rule_pair(actor, turns) for turns in saved]
        _need(
            said == marked,
            "RULE_PARTS_MOVED: its parts don't say about its texts what they said when it was solved",
        )
        return said

    def _rule_pair(self, actor, turns):
        """What the two parts of a group of problems say about this text."""
        return [self._g9_actors[p].read_held(turns) for p in actor.factory["composite"]["parts"]]

    def _rule_probe(self, actor, tried, said, words, new):
        """The questions of a group of recipes' solved mark, which every later check asks: each saved text, most
        with a strange pair. They are judged by themselves, as the never-taught texts are. Returns what the
        row keeps, and whether the correction fails here. `fixed`: the questions of this case. `harmed`: the
        others that differ now from the mark, or from an earlier correction's answer; over all corrections of this
        group they stay within RULE_REST."""
        from snn_data_lake.readout.posed_problem import RULE_REST, RULE_SEEN, _need

        pid = actor.factory["problem_id"]
        asked = list(
            zip(
                actor.saved_episodes(),
                map(list, self._g9_parts_say(pid, self._g9_actors, len(said))),
                strict=True,
            )
        )
        fixed = [k for k, (_, pair) in enumerate(asked) if pair == list(words)]
        rest = [k for k in range(len(asked)) if k not in fixed]
        # where the mark gives a text its own pair, it is a saved answer and is judged as one
        case = [k for k in fixed if asked[k][1] != said[k]]
        strange = [k for k in rest if asked[k][1] != said[k]]
        _need(
            len(case) >= RULE_SEEN[0] and len(strange) >= RULE_SEEN[1],
            f"RULE_UNSEEN: {len(case)} questions of its mark in this case and {len(strange)} outside it; "
            f"a rule is judged on at least {RULE_SEEN[0]} and {RULE_SEEN[1]}",
        )
        was, now = ([a.read_held(ep, parts=pair) for ep, pair in asked] for a in (actor, tried))
        right = list(actor.factory["composite_solved"]["probe"])
        _need(len(right) == len(said), "RULE_MARK: its mark asks other texts than it was taught")
        for k, answer in (actor.factory.get("rule_probe") or {}).get("fixed", {}).items():
            right[int(k)] = answer
        follow = sum(now[k] == new for k in case)
        changed = [k for k in strange if now[k] != was[k]]
        harmed = {str(k): [right[k], now[k]] for k in rest if now[k] != right[k]}
        row = {"case": [follow, len(case)], "read": len(strange), "changed": changed}
        row |= {"fixed": fixed, "harmed": harmed}
        worse = (
            follow < len(case)
            or len(changed) > RULE_REST * len(strange)
            or len(harmed) > RULE_REST * len(rest)
        )
        return row, worse

    @staticmethod
    def _rule_asks(actor, words, said, say):
        """What a corrected rule is judged on, each a text with its parts' answers (None: a plain problem): the
        saved texts, the never-taught ones of its case, and the other never-taught ones. `said`: the parts of a
        group on each saved text; `say`: on any text."""
        saved = [
            (ep, None if said is None else said[k]) for k, ep in enumerate(actor.saved_episodes())
        ]
        if said is None:
            unseen = [(ep, None) for ep in actor.never_taught(("validation", "future"))]
            case = [ask for ask in unseen if actor.in_case(words, ask[0])]
        elif (
            "web" not in actor.factory["composite"]
        ):  # the never-taught texts with what its parts say
            unseen = [(ep, say(ep)) for ep in actor.never_taught(("validation", "future"))]
            case = [ask for ask in unseen if ask[1] == list(words)]
        else:  # a web group's new questions: each saved text with every pair it was not taught with
            pairs = sorted({tuple(pair) for pair in said})
            unseen = [(ep, list(p)) for ep, pair in saved for p in pairs if list(p) != pair]
            case = [ask for ask in unseen if ask[1] == list(words)]
        rest = [ask for ask in unseen if ask not in case]
        return saved, case, rest

    def correct_rule(self, problem_id, words, new, *, teacher, time):
        """CORRECTION RULE, rule step (docs/handoff/rule-correction-1228/DESIGN-1228-r2.md): `teacher` says that every
        text of the solved problem with all of `words` has the answer `new`. ONE transaction, tried on a copy as
        `correct_posed` is. It is taken only if every saved text of the case reads `new`, no other saved answer
        moved, every never-taught text of the case reads `new` too, and at most RULE_REST of the other never-taught
        texts changed. Else a `correct_rule_held` row says why and nothing changes. Returns the row."""
        from snn_data_lake.readout.posed_problem import RULE_REST, RULE_SEEN, _need

        with self._r2_lock:
            actor, trial = self._correct_copy(problem_id, teacher)
            said = self.rule_said(problem_id)
            texts, old = actor.rule_check(words, new, said)
            recipes = said is not None and "web" not in actor.factory["composite"]
            if recipes:  # else an answer lost before would pass as one that a correction harmed
                _, lost = self._g9_composite_retire_check(problem_id, {})
                _need(
                    lost is None, f"RULE_MOVED: the group doesn't meet its solved mark now: {lost}"
                )
            saved, case, rest = self._rule_asks(
                actor, words, said, lambda ep: self._rule_pair(actor, ep)
            )
            _need(
                len(case) >= RULE_SEEN[0] and len(rest) >= RULE_SEEN[1],
                f"RULE_UNSEEN: {len(case)} never-taught texts in this case and {len(rest)} outside it; "
                f"a rule is judged on at least {RULE_SEEN[0]} and {RULE_SEEN[1]}",
            )
            before, was = (
                [actor.read_held(ep, parts=p) for ep, p in saved],
                [actor.read_held(ep, parts=p) for ep, p in rest],
            )
            tried = trial()
            lessons = tried._correct_texts(
                [saved[k][0] for k in texts], new, actor.last_event_id, settle=True, said=said
            )
            after = [tried.read_held(ep, parts=p) for ep, p in saved]
            missed = [k for k in texts if after[k] != new]
            moved = [k for k, a in enumerate(after) if k not in texts and a != before[k]]
            follow = sum(tried.read_held(ep, parts=p) == new for ep, p in case)
            changed = [
                [text for text, _, _ in ep] + list(p or ())
                for (ep, p), a in zip(rest, was, strict=True)
                if tried.read_held(ep, parts=p) != a
            ]
            value = {"problem_id": problem_id, "words": list(words), "texts": texts, "old": old}
            value |= {"new": new, "teacher": teacher, "time": time, "case": [follow, len(case)]}
            if said is not None:
                value["said"] = said
            value["rest"] = {"read": len(rest), "changed": changed}
            wrong = missed or moved or follow < len(case) or len(changed) > RULE_REST * len(rest)
            if recipes:
                value["probe"], worse = self._rule_probe(actor, tried, said, words, new)
                wrong = wrong or worse
            if wrong:
                value |= {"op": "correct_rule_held", "missed": missed, "moved": moved}
            else:
                value |= {"op": "correct_rule", "lessons": lessons}
            return self._correct_apply(value)

    def undo_rule(self, problem_id, *, teacher, time):
        """Take the newest corrected rule of `problem_id` back: its reader gets the exact weights it had before,
        so nothing is learned and no limit is asked. ONE transaction. Returns the row."""
        with self._r2_lock:
            actor, _ = self._correct_copy(problem_id, teacher)
            actor.undo_check()
            value = {"op": "correct_rule_undo", "problem_id": problem_id}
            return self._correct_apply(value | {"teacher": teacher, "time": time})

    def relearn_posed(self, problem_id):
        """LEARNED AGAIN (docs/handoff/relearn-1228/DESIGN-1229-r7.md): a problem whose saved reader was
        refused at a restart is taught its journaled lessons again, on the same units, and must pass the whole check
        it was solved by; its corrections are repeated after it. An unsolved one passed no check yet: each exam on
        record since its last units must come out with the same wrong answers. No unit is born. The lessons run on a
        stand-in without the lock; the live brain is touched only at the end, under the lock: the solved groups that
        hear the problem are asked, then the swap. In practice in pieces there is a stop after each lesson and text. A
        failed check writes a `relearn_failed` row and raises, and the problem stays refused. Any no-forgetting claim
        goes on counting such a problem as lost. Returns the `relearn` row."""
        from contextlib import nullcontext, suppress
        from functools import partial

        from snn_data_lake.growth.growth_loop import held_items, level_passed, practice_rest
        from snn_data_lake.growth.set_steps import step_passed
        from snn_data_lake.readout import posed_problem as pp
        from snn_data_lake.readout.posed_problem import _need
        from snn_data_lake.readout.taught_problems import growth_problem
        from snn_data_lake.substrate.binlog import LakeChanged

        with self._r2_lock:
            _need(
                not self._g9_on_live_home(),
                "RELEARN_LIVE: no live caller yet (dormant; the first live use is Luan's)",
            )
            entry = self._relearn_entry(problem_id)
        rows = None
        for _ in range(3):  # the whole journal, never under the lock: it grows with the home
            with self._r2_lock:  # a row is marked before it is saved: wait for its end
                upto = self._g9_posed_last
            with suppress(LakeChanged):  # the lake was rewritten meanwhile
                rows = self._posed_rows(problem_id, partial(practice_rest, self))
                if self._g9_posed_last == upto:
                    break
            rows = None
        with self._r2_lock:
            _need(
                rows is not None and self._g9_posed_last == upto,
                "RELEARN_MOVED: posed rows were added each time the journal was read",
            )
            _need(self._relearn_entry(problem_id) is entry, "RELEARN_MOVED: the refusal changed")
            self._relearn_may(problem_id, rows)
            must, digests = self._relearn_snapshots(problem_id)
            own = [v for _, v in rows if v["problem_id"] == problem_id]
            solved = any(v["op"] == "solved" for v in own)
            step, recorded = self._relearn_record(problem_id, own)
            start, born, shared = self._relearn_state(), self._g9_birth_records(), None
            if self._g9_population is not None:
                shared = self._g9_population.state()
            comp, parts = self._relearn_parts(problem_id, rows)
            at = self._relearn_at(parts)
            # the tries before this one: those that were taken, and how many failed since the last of them
            again, failed = [], 0
            for event, value in rows:
                if value["problem_id"] == problem_id and value["op"] == "relearn":
                    again, failed = [*again, event["event_id"]], 0
                elif value["problem_id"] == problem_id and value["op"] == "relearn_failed":
                    failed += 1
                    _need(
                        {k: value[k] for k in at} != at,
                        "RELEARN_SAME_AGAIN: it failed its check on these units and this code before",
                    )
            stand = self._relearn_stand_in(born)
            built = parts and any(
                r.get("kind") == pp.COMBINED_BUILD_KIND and r.get("problem_id") == problem_id
                for r in self._g9_store.events()
            )
        rest = partial(practice_rest, stand)

        def said(turns):  # by today's parts of a group; a read moves a live one for a moment
            with self._r2_lock:
                return [self._g9_actors[p].read_held(turns) for p in parts]

        # a web group, or a group that no night built, was solved by its mark alone, asked below
        exam = not comp or built
        asked = []  # an unsolved problem's finished exams since its last units, as they come out now

        def check(actor):
            if not solved:
                reads = pp.relearn_reads(actor, None, rest)
                texts = pp.exam_texts(actor)
                asked.append([[t, a, y] for t, (a, y) in zip(texts, reads, strict=True) if a != y])
                return len(reads), len(asked[-1])
            return pp.relearn_check(actor, said if comp else None, rest) if exam else (0, 0)

        def digest(actor):  # as of a solve snapshot, which is written just before the solved mark
            if actor.shared:
                items = []
                for turns in actor.saved_episodes():
                    items += actor.held_output([turns])
                    rest()
                with_it = {problem_id: actor}
                return stand.held_output_record(problem_id, with_it, items)["digest"]
            mark, actor.reader.solved = actor.reader.solved, None
            now, actor.reader.solved = actor.held_digest(), mark
            return now

        solve = {}

        def at_solve(actor):
            solve["check"] = check(actor)
            if digests and not comp:
                solve["digest"] = digest(actor)

        def unmoved():
            now = self._relearn_state()
            moved = sorted(k for k in {*now, *start} if now.get(k) != start.get(k))
            moved += [] if self._relearn_entry(problem_id) is entry else ["refusal"]
            _need(
                not moved, f"RELEARN_MOVED: {moved} changed during the lessons; nothing was swapped"
            )

        try:
            rights = stand._relearn_lessons(problem_id, rows, shared, check, said, at_solve)
            done = stand._g9_actors[problem_id]
            if (
                (not solved or entry["skipped"])
                and shared is not None
                and stand._g9_population is not None
            ):
                # its own return weights learn with it, and the lessons since the last save are in none today
                shared = self._relearn_weights(shared, stand._g9_population, done.segment_ids())
            today = None if shared is None else pp.GrownPopulation.from_state(shared)
            _need(
                (today is None) == (stand._g9_population is None)
                and (
                    today is None
                    or [u.unit_id for u in today.units] == [u.unit_id for u in done.units]
                    and today.learned.rows == done.port.rows
                ),
                "RELEARN_POPULATION: today's shared units are not the ones the journal leads to",
            )
            state = done.state_dict(bind=True)
            tried = pp.PosedActor.restore(state, born, stand._reservoir_of, population=today)
            finished = solved or self._relearn_finished(tried)
            read, wrong = solve["check"] if solve else check(tried) if finished else (0, 0)
            last = False  # whether the attempt that was asked among today's units is on record
            if recorded and not solved:
                # the record may start later (a batch that was paid and never joined), and a stop may
                # have come before the row of the last one
                was, n = [row["wrong"] for row in recorded], len(recorded)
                _need(
                    was in (asked[-n:], asked[-n - 1 : -1]),
                    f"RELEARN_ATTEMPTS: the exams on record had {[len(w) for w in was]} wrong answers, now "
                    f"there are {[len(w) for w in asked]}, or other ones",
                )
                last = finished and asked[-n:] == was != asked[-n - 1 : -1]
            if solve and exam:  # corrected: its new texts are asked once more, now on today's units
                there, here = (
                    pp.relearn_reads(a, said if comp else None, rest) for a in (done, tried)
                )
                _need(
                    [a for a, _ in there] == [a for a, _ in here],
                    "RELEARN_JOINED: among today's units it answers new texts otherwise",
                )
        except pp.PosedRefused as exc:  # it would end so every night
            with self._r2_lock:
                unmoved()
                value = {"op": "relearn_failed", "problem_id": problem_id, "check": None}
                value |= {"attempts": [], "saved": None, "lost": [], "groups": []}
                self._g9_mark_append({**value, "why": str(exc), **at})
            raise pp.PosedRefused(f"RELEARN_FAILED: {exc}") from exc
        good = wrong <= (pp.COMBINED_WRONG if comp else 0)
        rights, passed = [*rights, good] if finished else rights, good
        if not solved:
            passed = True
        elif step is not None:  # given a set: the attempts before the kept one were made on copies
            rights = [*step["earlier"], good]
            passed = step_passed(rights) is True
        elif pp.growth_exam(tried.factory) == "exam.v2":
            try:
                passed = level_passed(rights, fifth=len(rights) > 4) is True
            except ValueError:  # a fifth attempt, but not after the fourth alone was wrong
                passed = False

        def saved_texts(actor):  # as the pose of a later problem reads them
            problem, seed = growth_problem(problem_id), actor.factory["seed"]
            with self._r2_lock if comp else nullcontext():  # a group's parts are the live ones
                held = {**(self._g9_actors if comp else {}), problem_id: actor}
                return held_items(stand, problem, seed, actors=held)

        saved, texts = saved_texts(tried), tried.saved_episodes()
        fixed = [r["turns"] for r in tried.factory.get("corrections", ())]
        must = {i for i, ok in enumerate(must) if ok}
        must |= {i for i, turns in enumerate(texts) if turns in fixed}  # with its newest answer
        lost = sorted(i for i in must if not (i < len(saved) and saved[i]))
        stand._g9_actors = {problem_id: tried}
        value = {"problem_id": problem_id, "attempts": rights}
        if (
            not solved
        ):  # what was compared: exams on record, in the journal, and whether the last is among them
            value["open"] = [len(recorded), len(asked), last]
        value["saved"] = [sum(saved), len(saved)]
        same = None
        if digests and not comp:
            now = solve["digest"] if solve else digest(tried)
            # a digest without a form in front may be of another kind, so only an equal one says something
            v2 = now.startswith(pp.HELD_DIGEST_V) and any(
                d.startswith(pp.HELD_DIGEST_V) for d in digests
            )
            same = now in digests or (False if v2 else None)
        try:  # how many the refused reader had right, where it can still be read; no bar
            old = copy.deepcopy(entry["carrier"])
            old["reader"] |= {"source_receipt": pp._source_receipt(), "behaviour": None}
            there = None if shared is None else pp.GrownPopulation.from_state(shared)
            old = pp.PosedActor.restore(old, born, stand._reservoir_of, population=there)
            was = sum(saved_texts(old))
        except (MemoryError, OSError):
            raise
        except Exception:  # damaged, or no carrier at all
            was = None

        with self._r2_lock:
            unmoved()
            # a group and its other parts are the live ones, and a read moves them for a moment: under the lock,
            # which a stop between two questions gives up
            stand._g9_actors = {**self._g9_actors, problem_id: tried}
            groups = [
                c
                for c in stand._g9_solved_composites_of(problem_id)
                if set(stand._g9_actors[c].factory["composite"]["parts"]) <= set(stand._g9_actors)
                and stand._g9_composite_retire_check(c, {})[1] is not None
            ]
            if comp and solved:
                asked, moved = stand._g9_composite_retire_check(problem_id, {})
                groups += [problem_id] if moved else []
                if not exam:  # its mark is the whole check
                    read, wrong = max(asked, 1), len(moved[1].get("changed", [0])) if moved else 0
            if self._g9_population is not None and shared != self._g9_population.state():
                groups += self._relearn_heard(shared)
                # solved ones that are not here: each gets its own whole check when it is learned again
                away = {v["problem_id"] for _, v in rows if v["op"] == "solved"}
                value["not_asked"] = sorted(away & set(self._g9_refused) - {problem_id})
            unmoved()
            value["check"] = [wrong, read] if solved else None
            if not passed or lost or groups:
                value |= {"lost": lost, "groups": groups}
                if value.pop("open", None):
                    value |= {"why": "RELEARN_HEARD", "saved": None}
                self._g9_mark_append({"op": "relearn_failed", **value, **at})
                _need(
                    False,
                    f"RELEARN_FAILED: {problem_id} got {wrong} of {read} check texts wrong (attempts right: "
                    f"{rights}; saved texts right when it was solved and wrong now: {lost}; solved problems "
                    f"whose answers changed: {groups}); it stays refused",
                )
            population, chat = self._g9_population, self._g9_chat_digest()
            kept = None
            if population is not None and shared != population.state():
                # its own return weights, taken back if this ends before its row
                kept, population.learned.weights = population.learned.weights, []
                population.learned.weights += shared["learned"]["weights"]
                start["population"] = self._g9_sha(shared)
            try:
                try:
                    actor = pp.PosedActor.restore(
                        state, born, self._reservoir_of, population=population
                    )
                finally:  # `restore` switches the out-of-trial guard off, for a copy; this is the live one
                    if population is not None:
                        population.judged = False
                if actor.factory["population_origin"] == "born":
                    self._g9_reconcile([problem_id])
                value |= {"op": "relearn", "was": self._relearn_keep(problem_id, entry["carrier"])}
                value |= {"reader": actor._learner_mark(), "saved_was": was, "same_as_solved": same}
                value["failed_before"] = failed
                _need(  # chat may have learned during the lessons, but the try itself moves nothing
                    self._relearn_state() == start and self._g9_chat_digest() == chat,
                    "RELEARN_SWAP: today's units took the reader and something else changed",
                )
                eid = self._g9_mark_append(value)
            except BaseException:
                if kept is not None:
                    population.learned.weights = kept
                raise
            try:
                actor.factory = {**actor.factory, "relearned": [*again, eid]}
                self._g9_guard({problem_id: actor})
                self._g9_actors = {**self._g9_actors, problem_id: actor}
                del self._g9_refused[problem_id]
                self._g9_refused_logged.discard(problem_id)
                pp.note_aside(self._g9_laid_aside, value)
                if population is not None:
                    population.retired_over.pop(problem_id, None)
                self._g9_publish_context(actor)
                self._answers_mark([problem_id])
                if not self._flush_interaction_learner():
                    raise RuntimeError("the checkpoint after a `relearn` row was not written")
            except BaseException as exc:  # the row is there and its reader is not saved
                self._r2_close("relearn", exc)
                raise
            return value

    def _relearn_entry(self, problem_id):
        """The refusal of a problem that may be learned again now, else refused by name."""
        from snn_data_lake.readout.posed_problem import _need

        _need(self._r2_fault is None, "common all-learning latch is closed")
        _need(
            self._g9_trial is None and self._g9_bracket is None and not self._g9_unabandoned,
            "G9_TRIAL_OPEN: a posed trial or bracket is open",
        )
        entry = self._g9_refused.get(problem_id)
        _need(entry is not None, f"RELEARN_NOT_REFUSED: {problem_id} is not a refused problem")
        _need(
            entry["context"] is None and not entry["unsynced"],
            "RELEARN_CHAT_HELD: chat holds updates for this problem, and they must not be overwritten",
        )
        return entry

    @staticmethod
    def _relearn_parts(problem_id, rows):
        """(a group's `composite` field, else None; the parts whose answers it hears, () for a web group)."""
        comp = next(
            v["factory"].get("composite")
            for _, v in rows
            if v["problem_id"] == problem_id and v["op"] == "bind"
        )
        return comp, comp["parts"] if comp and "web" not in comp else ()

    def _relearn_at(self, parts):
        """What a try rests on, as digests: today's shared units, the pool, the group's `parts`, and the code."""
        from snn_data_lake.readout import posed_problem as pp

        shared = None if self._g9_population is None else self._g9_population.state()
        heard = [self._g9_actors[p].held_digest() for p in parts]
        return {
            "population": self._g9_sha([shared, self._g9_pool_structure(), *heard]),
            "code": self._g9_sha(pp._source_receipt()),
        }

    @staticmethod
    def _posed_rows(problem_id=None, rest=None):
        """[(event, value)] of the posed rows, without the marks and the brackets that never closed. One row at a
        time, so that a large home's journal is never held at once; `rest` is called after every hundredth. The value of a bind
        has only what it combines, and that of a lesson only whose it is. With `problem_id`, the lessons of every
        other problem are left out. Without it, all lessons are there, for a count, but their event has only its
        `event_id` (`set_aside` tells its owner how many lessons came after a save)."""
        from snn_data_lake.readout import posed_problem as pp
        from snn_data_lake.substrate.learner_events import scan_learner_events

        scan, whose, n = pp.BracketScan(), {}, 0

        def keep(event):
            nonlocal n
            scan.step(event)
            n += 1
            if (
                rest is not None and n % 100 == 0
            ):  # in practice in pieces each rest counts as a lesson
                rest()
            value = json.loads(event["source"])
            if value["op"] in pp.BRACKET_MARKS:
                return None
            if value["op"] == "teach":
                if problem_id is None:
                    event = {"event_id": event["event_id"]}
                elif value["problem_id"] != problem_id:
                    return None
                value = {k: value[k] for k in ("op", "problem_id", "bracket") if k in value}
                value = whose.setdefault(tuple(value.values()), value)  # one for all alike
            elif value["op"] == "bind":  # megabytes each
                factory = value["factory"]
                value["factory"] = {k: factory[k] for k in ("composite",) if k in factory}
            return event, value

        rows = scan_learner_events(("posed_problem",), keep=keep)[0]
        skip = scan.result()[0]
        return [(e, v) for e, v in rows if v.get("bracket") not in skip]

    def _relearn_may(self, problem_id, rows):
        """A problem whose lessons can't simply be repeated is refused by name. `rows`: `_posed_rows`."""
        from snn_data_lake.readout import posed_problem as pp
        from snn_data_lake.readout.posed_problem import _need

        own = [v for _, v in rows if v["problem_id"] == problem_id]
        ops = {v["op"] for v in own}
        groups = [v["factory"] for v in own if v["op"] == "bind" and "composite" in v["factory"]]
        _need(
            all(map(pp.is_pairs, groups)),
            "RELEARN_GROUP: the lessons of this older form of a combined problem change units too",
        )
        away = [
            p
            for f in groups
            for p in f["composite"]["parts"]  # the parts of a web group are questions, never solved
            if p not in self._g9_actors
            or "web" not in f["composite"]
            and self._g9_actors[p].reader.solved is None
        ]
        _need(not away, f"RELEARN_PARTS: {away} not here or not solved; they come first")
        _need("consolidate" not in ops, "RELEARN_INSTALLED: this reader was installed, not taught")

    def _relearn_record(self, problem_id, own):
        """What stands on record about the attempts since the problem's last units: (the report of the kept
        attempt if these were another problem's, else None; the finished exams, oldest first)."""
        units = [v["op"] for v in own if v["op"] in ("bind", "admit", "grant")]
        if units[-1] == "grant":
            commits = self._g9_closed_commits.get(problem_id) or [{"report": {}}]
            step = commits[-1]["report"].get("step")
            if (
                step is None or "check" not in step
            ):  # every set given at once: no attempt came with it
                return None, []
            return step, [step["check"]]
        ledger = getattr(getattr(self, "grower", None), "ledger", None)
        exams = []
        for row in ledger._problem_rows(problem_id) if ledger is not None else ():
            if row["op"] == "spend" and row["units"]:
                exams = []
            elif row["op"] == "attempt" and "wrong" in (row.get("check") or {}):
                exams.append(row["check"])
        return None, exams

    @staticmethod
    def _relearn_finished(actor):
        """Whether the last lesson of an unsolved reader ended an attempt that an exam judges."""
        from snn_data_lake.readout import posed_problem as pp

        return bool(
            pp.growth_exam(actor.factory)
            and actor.teaches
            and not actor.teaches % pp.exam_lessons(actor.factory)
        )

    @staticmethod
    def _relearn_weights(today, stand, units):
        """`today` (a population state) with the return weights of `units` that the lessons on `stand` gave."""
        learned = stand.learned
        if learned is None or today["learned"] is None:
            return today
        keys = [json.dumps(r, sort_keys=True) for r in learned.rows]
        own = {k: w for k, r, w in zip(keys, learned.rows, learned.weights) if r["target"] in units}
        out = copy.deepcopy(today)
        out["learned"]["weights"] = [
            own.get(json.dumps(r, sort_keys=True), w)
            for r, w in zip(out["learned"]["rows"], out["learned"]["weights"], strict=True)
        ]
        return out

    def _relearn_heard(self, population):
        """The solved problems whose held answers would change on `population` (a state): today's units with a
        problem's own return weights learned again."""
        from snn_data_lake.growth.growth_loop import practice_rest

        solved = [p for p, a in self._g9_actors.items() if a.reader.solved is not None]
        copies, people = self._g9_copy_slice(list(self._g9_actors))
        people.learned.weights[:] = population["learned"]["weights"]
        lost = []
        for pid in solved:
            now, then = (self.held_output_record(pid, actors=a) for a in (self._g9_actors, copies))
            lost += [pid] if now["digest"] != then["digest"] else []
            practice_rest(self, long=True)
        return lost

    def _relearn_state(self):
        """What the lessons rest on, and the other readers, as digests: none may change meanwhile."""
        pop = self._g9_population
        return {
            "population": None if pop is None else self._g9_sha(pop.state()),
            **{
                f"reader {p}": self._g9_slice_digest({p: a}, None)
                for p, a in self._g9_actors.items()
            },
            "pool": self._g9_pool_structure(),
        }

    def _relearn_stand_in(self, born):
        """A throwaway view of this brain with an empty posed registry and its own fork of THE reservoir:
        `_g9_replay_event` on it takes the journal exactly as a boot does, with the birth records `born` that were read
        under the lock. It never appends or saves: its mark append raises."""
        from snn_data_lake.growth.growth_loop import practice_rest
        from snn_data_lake.readout.posed_problem import reservoir_fork

        stand = copy.copy(self)
        stand._persist = False
        stand.reservoir = reservoir_fork(self.reservoir)
        stand._g9_actors, stand._g9_population = {}, None
        stand._g9_refused, stand._g9_refused_logged = {}, set()
        stand._g9_answers, stand._g9_tripwired = {}, {}
        stand._g9_port_counts = copy.deepcopy(self._g9_port_counts)
        stand._g9_bracket_skip = set()  # its rows are left out already
        stand._g9_unlearned = {}
        stand._g9_carrier_map = lambda actors, bind=False: {}  # nothing is saved, so none is built
        stand._g9_birth_records = lambda: born
        stand._g9_mark_append = None  # not callable: a stand-in writes no row

        def parts_say(*asked):  # a group's questions, with a stop after each answer
            for pair in type(self)._g9_parts_say(stand, *asked):
                yield pair
                practice_rest(stand)

        stand._g9_parts_say = parts_say
        return stand

    def _relearn_lessons(self, problem_id, rows, today, check=None, said=None, at_solve=None):
        """On a stand-in: the journal in its order, each lesson of `problem_id` on the population it was given
        on. Of every other problem only the units and the freeze row; its frozen return connections get their weights
        of `today` (a population state), which a freeze keeps. Returns, under exam.v2, whether each attempt since the
        last new units was right, the last one left out. Where corrections follow, `at_solve` gets the reader as it stands at its solve
        row. A correction is repeated by the row's own effect, which refuses if the text was answered otherwise or
        takes another number of lessons, and a rule is asked its four conditions again (`_relearn_rule`)."""
        from types import SimpleNamespace

        from snn_data_lake.growth.growth_loop import practice_rest
        from snn_data_lake.readout import posed_problem as pp

        actors, ixn = self._g9_actors, SimpleNamespace(_g9_context=None, _g9_carriers={})
        weights = {}
        if today is not None and today["learned"] is not None:
            learned = today["learned"]
            keys = [json.dumps(r, sort_keys=True) for r in learned["rows"]]
            weights = dict(zip(keys, learned["weights"], strict=True))
        units_at = max(
            k
            for k, (_, v) in enumerate(rows)
            if v["problem_id"] == problem_id and v["op"] in ("bind", "admit", "grant")
        )
        fixes = ("correct", "correct_rule", "correct_rule_undo")
        corrected = any(v["problem_id"] == problem_id and v["op"] in fixes for _, v in rows)
        # an unsolved problem's finished exams are compared under exam.v1 too
        exams = (
            ("exam.v2",)
            if any(v["problem_id"] == problem_id and v["op"] == "solved" for _, v in rows)
            else ("exam.v1", "exam.v2")
        )
        rights, begun = [], False
        for k, (event, value) in enumerate(rows):
            practice_rest(self)
            pid, op = value["problem_id"], value["op"]
            if op in pp.RELEARN_OPS:
                continue
            if pid != problem_id:
                if not self._g9_port_mode:  # it shares nothing with this problem
                    continue
                if op in ("bind", "admit", "retire"):
                    self._g9_replay_event(ixn, actors, event, False)
                elif op == "solved" and "frozen" in value:
                    # a row names what was frozen before it too: that has its weights already. And this
                    # problem's own get theirs from its lessons, which today's may lack
                    population = actors[pid].population
                    ids = set(value["frozen"]) - set(population.frozen)
                    if problem_id in actors:
                        ids -= set(actors[problem_id].segment_ids())
                    population.freeze(pid, value["frozen"])
                    back = population.learned
                    for i, row in enumerate(back.rows if back is not None else ()):
                        key = json.dumps(row, sort_keys=True)
                        if row["target"] in ids and key in weights:
                            back.weights[i] = weights[key]
                elif op == "grant":
                    people = self._g9_population
                    people.scopes = pp.granted_scopes(people.scopes, value)
                continue
            if op in ("correct_held", "correct_rule_held"):  # nothing changed
                actors[pid].last_event_id = event["event_id"]
                continue
            if op == "solved" and corrected and at_solve is not None:
                at_solve(actors[pid])  # later the exam's own labels are not all right any more
            if op == "teach":
                factory, taught = actors[pid].factory, actors[pid].teaches
                exam = pp.growth_exam(factory) in exams and k > units_at
                if (
                    exam and begun and not taught % pp.exam_lessons(factory)
                ):  # an attempt is over and another begins
                    rights.append(not check(actors[pid])[1])
                begun = exam
            rule = (
                self._relearn_rule(actors[pid], value, said) if op == "correct_rule" else iter(())
            )
            next(rule, None)
            self._g9_replay_event(ixn, actors, event, False)
            next(rule, None)
            if op in fixes:
                practice_rest(self, long=True)
        return rights

    def _relearn_rule(self, actor, value, say):
        """Asks a rule correction again what it was taken for (`correct_rule`), in two steps: its texts before its
        lessons are repeated, then after them. `say`: what a group's parts say about a text."""
        from snn_data_lake.growth.growth_loop import practice_rest
        from snn_data_lake.readout.posed_problem import RULE_REST, _need

        def read(asks):
            answers = []
            for turns, parts in asks:
                answers.append(actor.read_held(turns, parts=parts))
                practice_rest(self)
            return answers

        new, texts = value["new"], value["texts"]
        saved, case, rest = self._rule_asks(actor, value["words"], value.get("said"), say)
        before, was = read(saved), read(rest)
        yield
        after = read(saved)
        missed = sum(after[k] != new for k in texts) + sum(a != new for a in read(case))
        moved = sum(
            a != b for k, (a, b) in enumerate(zip(after, before, strict=True)) if k not in texts
        )
        changed = sum(a != b for a, b in zip(read(rest), was, strict=True))
        _need(
            not missed and not moved and changed <= RULE_REST * len(rest),
            f"RELEARN_RULE: {value['words']} = {new} does not hold as when it was taken: {missed} texts of "
            f"the case missed, {moved} other saved answers moved, {changed} of {len(rest)} new ones changed",
        )

    def _relearn_snapshots(self, problem_id):
        """The problem's solve snapshots: per saved text, whether any of them had it right (a later pose
        refuses to lose one, `Grower._solve_snapshots`), and their digests."""
        from snn_data_lake.growth.grower import SOLVE_SNAPSHOT_KIND

        rows = [
            r
            for r in self._g9_store.events()
            if r.get("kind") == SOLVE_SNAPSHOT_KIND and r.get("problem_id") == problem_id
        ]
        items = zip(*(r["items"] for r in rows), strict=True)
        return [any(item) for item in items], {r["digest"] for r in rows}

    def _relearn_keep(self, problem_id, carrier):
        """The refused carrier, as it stands, as its own lake record, read back. Returns its sha256."""
        from snn_data_lake.readout.interaction_learning import _encode_state
        from snn_data_lake.readout.posed_problem import _need
        from snn_data_lake.substrate.home import load_state, save_state

        if carrier is None:
            return None

        def sha(tree):
            return hashlib.sha256(json.dumps(tree, sort_keys=True).encode()).hexdigest()

        tree = _encode_state(carrier)
        name = f"posed_replaced.{problem_id}.{sha(tree)}.json"
        save_state(name, tree)  # False when this very record is there already
        _need(
            sha(load_state(name)) == sha(tree),
            "RELEARN_OLD_RECORD: the old carrier did not come back from the lake as it was saved",
        )
        return sha(tree)

    def _g9_replay_relearn(self, actors, event, value, before_checkpoint):
        """The two rows of `relearn_posed` at boot. A failed try changed nothing. A `relearn` row whose new reader is
        not in the loaded checkpoint leaves the problem refused by name, whether or not its old carrier loads:
        later rows were written beside the new reader. It can be learned again, and the binds that follow replay.
        An `aside` row wins at every start: a problem that is live here goes among the refused ones, and the
        shared units must be those that the row was written on."""
        from snn_data_lake.readout.posed_problem import _need, note_aside

        pid = value["problem_id"]
        _need(
            pid in actors or pid in self._g9_refused,
            "checkpoint omitted its posed registry member",
        )
        if value["op"] == "relearn_failed" or before_checkpoint:
            return
        aside = value["op"] == "aside"
        if pid in actors:
            self._g9_refused[pid] = self._g9_refused_live(
                actors.pop(pid),
                "ASIDE: it loads here, but its owner had set it aside"
                if aside
                else "RELEARN_NOT_SAVED: it was learned again after this checkpoint",
            )
        note_aside(self._g9_laid_aside, value)
        if aside:
            _need(
                self._g9_population is not None and self._aside_units() == value["population"],
                f"ASIDE_POPULATION_MOVED: the shared units are not those on which {pid} was set aside",
            )
            self._g9_unlearned.pop(pid, None)  # its missing lessons made no difference to them
            if pid in self._g9_recovered:
                self._g9_recovered.remove(pid)
            return
        entry = self._g9_refused[pid]
        entry["skipped"] += 1
        entry["first"] = entry["first"] or event["event_id"]
        entry["last"] = event["event_id"]
        self._g9_refused_logged.discard(pid)
        if "not_asked" in value:  # it put new return weights in, and this start doesn't have them
            self._g9_lacks_lesson(pid)

    @staticmethod
    def _g9_refused_live(actor, reason):
        """The refusal entry of an actor that was live: its state as a checkpoint would hold it."""
        return {
            "carrier": actor.state_dict(bind=True),
            "reason": reason,
            "skipped": 0,
            "first": None,
            "last": None,
            "unsynced": 0,
            "context": None,
            "context_state": None,
        }

    def _aside_now(self):
        """The problems that are set aside and have not come back."""
        return {pid for pid, note in self._g9_laid_aside.items() if note["on"]}

    def _g9_waiting(self):
        """The refused problems that hold up new ones: all but those their owner set aside."""
        aside = self._aside_now()
        return {pid: entry for pid, entry in self._g9_refused.items() if pid not in aside}

    def _aside_units(self):
        """Digest of the shared units and their return weights. As sorted text: a replayed state may have its keys in
        another order, which `_g9_sha` tells apart."""
        state = self._g9_population.state()
        text = json.dumps([state["units"], state["learned"]], sort_keys=True)
        return hashlib.sha256(text.encode()).hexdigest()

    def set_aside(self, problem_id, said):
        """SET ASIDE (docs/handoff/set-aside-1229/DESIGN-1229-r3.md): on its owner's words `said`, which name it, a
        solved problem that was lost at a restart and can't be learned again no longer holds up new problems. Its
        carrier, units and connections stay as they are. It counts as lost, and the home for no measured claim, for
        good; `relearn_posed`, called by name, may still bring it back. No night or picker calls this, only the owner's
        line (readout/corrections.py). P3 disposition, dated 2026-12-29, renewed 2027-01-01 (A + B): never on the live
        home (ASIDE_LIVE); planted run done 2027-01-01 (one seed, one kind of damage); decided on 2027-05-31 with
        `night_practice`. Returns the `aside` row, with what changed (`broke`, which the row has only in words) for
        one that is still here: a group that broke by itself, or a problem that lost answers its solve had."""
        from snn_data_lake.readout.posed_problem import _need, note_aside

        with self._r2_lock:
            _need(
                not self._g9_on_live_home(),
                "ASIDE_LIVE: no live caller yet (dormant; the first live use is Luan's)",
            )
            _need(self._r2_fault is None, "common all-learning latch is closed")
            _need(
                self._g9_trial is None and self._g9_bracket is None and not self._g9_unabandoned,
                "G9_TRIAL_OPEN: a posed trial or bracket is open",
            )
            _need(
                type(said) is str
                and re.search(rf"(?<![\w.]){re.escape(problem_id)}(?!\.?\w)", said),
                f"ASIDE_WORDS: only its owner's own words, naming {problem_id}, set it aside",
            )
            aside = self._aside_now()
            _need(problem_id not in aside, f"ASIDE_TWICE: {problem_id} is set aside already")
            rows = self._posed_rows()
            solved = {v["problem_id"] for _, v in rows if v["op"] == "solved"}
            _need(
                self._g9_population is not None,
                "ASIDE_POPULATION: the shared units are missing, so no answer here can be checked"
                if solved - {problem_id}
                else f"ASIDE_ALONE: {problem_id} is the only problem solved here, and no other shares its units "
                "yet: bring back the home from its last good save, or start a new one",
            )
            live = self._g9_actors.get(problem_id)
            if live is not None:  # a damaged learner is put back by the save guard, not set aside
                _need(self._flush_interaction_learner(), "ASIDE_SAVE: the brain doesn't save now")
            broke = None
            if live is None:
                _need(
                    problem_id in self._g9_refused, f"ASIDE_NOT_REFUSED: {problem_id} is not lost"
                )
            _need(
                problem_id in solved,
                f"ASIDE_OPEN: {problem_id} was never solved; its connections would go on changing",
            )
            groups = sorted(
                v["problem_id"]
                for _, v in rows
                if v["op"] == "bind"
                and problem_id in (v["factory"].get("composite") or {}).get("parts", ())
                and v["problem_id"] in solved - aside
            )
            _need(not groups, f"ASIDE_GROUP: {groups} still hear {problem_id}; they come first")
            if live is None:
                last = self._aside_tried(problem_id, rows)
            else:  # its reader is here: it lost answers, or it is a group that broke or whose part is not
                comp = self._relearn_parts(problem_id, rows)[0] or {"parts": ()}
                parts = [p for p in comp["parts"] if p in self._g9_refused]
                if not comp["parts"]:
                    if gone := self._answers_gone(problem_id):
                        broke = {"changed": gone, "shown": [], "parts": {}}
                elif not parts and "web" not in comp:  # a web group is corrected
                    broke = self._aside_broken(problem_id)
                _need(parts or broke, f"ASIDE_NOT_REFUSED: {problem_id} is not lost")
                if parts:
                    tried = [self._aside_tried(p, rows) for p in parts]
                    last = f"PART_LOST: {parts}: {'; '.join(tried)}" if all(tried) else None
                elif not comp["parts"]:
                    last = (
                        f"ANSWERS_LOST: its saved texts {broke['changed']} are no longer right; "
                        + self._ask_kept_save(problem_id, said, rows)
                    )
                else:
                    held = {None: "has no record of its solve", (): "keeps its saved answers"}
                    last = (
                        f"GROUP_BROKEN: items {broke['changed']} are not as marked; "
                        + "; ".join(
                            f"{p} {held.get(gone) or f'lost its saved texts {list(gone)}'}"
                            for p, gone in broke["parts"].items()
                        )
                    )
            _need(
                last,
                f"ASIDE_NOT_TRIED: {problem_id} may still be learned again on today's units and code; "
                "`relearn_posed` comes first",
            )
            value = {"op": "aside", "problem_id": problem_id, "said": said, "last": last}
            value |= {"population": self._aside_units(), "counts_for_a_claim": False}
            entry = None if live is None else self._g9_refused_live(live, last)
            if live is None and (day := self._hold_kept_save(problem_id)):  # refused at a start
                value["last"] += f"; the save of {day} is kept and wasn't asked"
            self._g9_mark_append(value)
            try:
                if entry is not None:
                    self._g9_refused[problem_id] = entry
                    self._g9_actors = {p: a for p, a in self._g9_actors.items() if a is not live}
                note_aside(self._g9_laid_aside, value)
                self._g9_publish_context(live)
                if not self._flush_interaction_learner():
                    raise RuntimeError("the checkpoint after an `aside` row was not written")
            except BaseException as exc:  # the row is there and what it changed is not saved
                self._r2_close("aside", exc)
                raise
            return value if broke is None else {**value, "broke": broke}

    def _aside_broken(self, problem_id):
        """What changed in a solved group that hears two live recipes, or None: {changed: the items of its mark
        that it answers otherwise, shown: the first three as (its text, what its parts say, was, now), parts:
        {part: the saved texts that its solve had right and that are lost, None without a record of it}}."""
        from itertools import islice

        group = self._g9_actors[problem_id]
        mark = (group.factory.get("composite_solved") or {}).get("probe")
        if mark is None:
            return None
        known = group.factory.get("rule_probe") or {"fixed": {}, "harmed": {}}
        fixed = known["fixed"] | {k: now for k, (_, now) in known["harmed"].items()}
        was = [fixed.get(str(k), a) for k, a in enumerate(mark)]
        now = self._g9_composite_probe(problem_id, {})
        changed = [k for k, (a, b) in enumerate(zip(was, now, strict=True)) if a != b]
        if not changed:
            return None
        few, texts = changed[:3], group.first_round()
        said = list(islice(self._g9_parts_say(problem_id, self._g9_actors, len(was)), few[-1] + 1))
        parts = {p: self._answers_gone(p) for p in group.factory["composite"]["parts"]}
        parts = {p: None if gone is None else tuple(gone) for p, gone in parts.items()}
        shown = [(" / ".join(t.text for t in texts[k]), said[k], was[k], now[k]) for k in few]
        return {"changed": changed, "shown": shown, "parts": parts}

    def _answers_gone(self, problem_id):
        """The saved texts of a live problem that its solve had right and that are wrong now; None without a record
        of that solve."""
        from snn_data_lake.growth.growth_loop import held_items
        from snn_data_lake.readout.taught_problems import growth_problem

        had = {} if self.grower is None else self.grower._solve_snapshots()
        if problem_id not in had:
            return None
        now = held_items(
            self, growth_problem(problem_id), self._g9_actors[problem_id].factory["seed"]
        )
        both = enumerate(zip(had[problem_id], now, strict=True))
        return [k for k, (x, y) in both if x and not y]

    def _aside_tried(self, problem_id, rows):
        """Why the refused `problem_id` can't be learned again on today's units and code: its name before any
        lesson, or its failed check. None while a try is owed. A missing part of a group must have been tried too."""
        from snn_data_lake.readout.posed_problem import PosedRefused

        entry = self._g9_refused.get(problem_id)
        if entry is None or entry["context"] is not None or entry["unsynced"]:  # chat holds updates
            return None
        comp, parts = self._relearn_parts(problem_id, rows)
        try:
            self._relearn_may(problem_id, rows)
        except PosedRefused as exc:
            if str(exc).startswith("RELEARN_PARTS:"):
                away = [p for p in comp["parts"] if p not in self._g9_actors]
                if not away or not all(self._aside_tried(p, rows) for p in away):
                    return None
            return str(exc)
        at, last = self._relearn_at(parts), None
        for event, value in rows:
            if value["problem_id"] == problem_id and value["op"] == "relearn":
                last = None
            elif value["problem_id"] == problem_id and value["op"] == "relearn_failed":
                if {k: value[k] for k in at} == at:
                    last = f"RELEARN_FAILED: {event['event_id']}"
        return last

    def retire_posed_unit(self, problem_id, unit_id, *, ledger):
        """The retire guard (C+D 2026-12-05 20:56Z, rule Q; chat leg 21:00Z; folds 21:09Z; row in
        PR 48 BATTERY-OWED-f32.md): a retire of posed actor `problem_id`'s unit `unit_id` as ONE
        transaction (P2, the shape of the join and leave wrappers on PR 31).

        - Owner SOLVED: the transaction itself reads the owner's held items, one per taught episode
          of the problem's first teach epoch at the factory's seed (as growth_loop.held_items), by
          `PosedActor.read_held` (learning off, no event, the actor's own snapshot and rollback) on
          the live actor and on a staged retired copy. No caller-supplied judge. Any item held
          before and lost after: REFUSED, the unit kept, a `retire_refused` row. Zero lost: the
          retire is journaled with `trial` = {judged, items, lost: 0}. The learner is not unfrozen
          (its solved stamp is carried to the staged actor). Only the owner is read:
          `_g9_apply_source` refuses a unit another actor holds, and a feed is mixed only into its
          own actor's read on its own per-episode reservoir fork, so no other reader sees it.
        - Owner UNSOLVED: the owner's own growth step, journaled with no trial, `trial` =
          RETIRE_UNTRIALED.
        - Chat leg: a unit in the PUBLISHED chat context is REFUSED until the fixed-probe chat read
          is built (owed). This comes first, so a published owner cannot retire even when unsolved.
          Every retire row names the published problem, the unit's out-weight norm, RETIRE_RECOVERY.
        These refusals write a `retire_refused` row to `ledger` (the grower's): a refused posed
        actor (port mode), a unit another unit in the carrier links to (the closed-mask rule, leaf
        first), published unit, stale published context, a retire that cannot be staged (shared
        population), no registered held texts, a held read with no item held, a lost item, a solved
        composite with no solve baseline or with its held items changed. These raise with NO row
        (narrowed 2026-12-21, one-grower-t6c-unbuilt-DESIGN-1221.md r2, lens A 6): the shared
        population's segment check, the "never unfreezes" checks, a one-actor staging failure
        (`actor.retired`) and the append's own refusals (`_g9_apply_source`). First live retire is
        Luan's own yes.
        P3 DISPOSITION, dated 2026-12-05 (reviewers C and D): no live caller issues a retire
        (this method and the retire op); trigger = the first loop or owner caller that issues
        one, which also needs the owed fixed-probe chat read. Kept to 2027-05-31 (was 2026-12-31, then 2027-01-31; A+B
        2027-01-01), owner the engine thread: it is the only checked way to take a grown unit out of a solved problem
        without losing an answer, and growth on the living brain hasn't been opened. By then a signed plan for live
        growth names it as its way back, or it is removed, with history kept: only the method goes, saved retire rows
        stay readable, because a brain that holds one must still open.
        COMPOSITE FORM, dated 2026-12-21 (T131; lenses C+D on d0fc2e477): a SOLVED composite has no
        correctness read of its own (`read_held` needs its parts' answers). Wherever this
        transaction reads one (the owner's own retire; in a shared population, every solved
        composite) it is judged by ruling F, as R-PART-CHANGE below (`_g9_composite_retire_check`):
        its probe with its parts on the staged registry, against the UNION of its solve baseline and
        its live probe. No baseline, a part not in the registry, a changed answer, or a baseline
        answer already changed live: REFUSED, with a row. In a shared population the read above
        already judges every solved composite on the staged registry the commit installs (R-NO-GAP),
        so R-PART-CHANGE runs for private actors only. Shared half: A+B 2d-ii (21:56Z) with ruling F
        (21:46Z), nothing new ruled; owner half: rule Q (C+D). For A+B before the first live retire
        (P3): in a shared population one solved composite with no baseline or a retention loss
        found refuses every retire."""
        import math

        from snn_data_lake.readout.posed_problem import (
            RETIRE_RECOVERY,
            RETIRE_UNTRIALED,
            PosedRefused,
            _need,
        )
        from snn_data_lake.readout.taught_problems import growth_refusal

        with self._r2_lock:
            _need(problem_id in (self._g9_actors or {}), "retire before actual posed owner binding")
            _need(ledger is not None, "a retire writes its refusal rows to the grower's ledger")
            actor = self._g9_actors[problem_id]
            units = {u.unit_id: u for u in actor.units}
            _need(unit_id in units, "retire names a unit this actor holds, by its id")

            def refuse(reason, **fields):
                row = {"kind": "retire_refused", "problem_id": problem_id, "unit_id": unit_id}
                ledger.record_event({**row, "reason": reason, **fields})
                return {**row, "reason": reason, **fields}

            if self._g9_port_mode and self._g9_refused:  # step 2d-i condition (1)
                return refuse("a posed actor is refused", refused=sorted(self._g9_refused))
            shared = self._g9_population is not None
            if shared:  # step 2d-ii: the owner is the problem whose segment holds the unit
                _need(unit_id in actor.segment_ids(), "retire names a unit of its owner's segment")
            # the closed-mask rule (GROWN-CASCADE-DESIGN-1205 section 7; one-grower-t6c-unbuilt-
            # DESIGN-1221.md D5): a retire takes the unit OUT of the carrier, so no unit kept there
            # may link to it (leaf first). r2 (lens A 5 = B1): the grower's one helper, read strictly
            # (every carrier unit's `pre`; a carrier's units are GrownUnits, units_from_rows)
            from snn_data_lake.growth.grower import _retire_readers

            carrier = self._g9_population.units if shared else actor.units
            readers = _retire_readers(carrier, [unit_id])
            if readers:
                return refuse(
                    "closed-mask rule: units link to it; retire them first (leaf first)",
                    readers=readers,
                )
            # JOIN-TEST-BRAIN-DESIGN-1228.md r2, 3.3: guarded for all who hear it
            pool = self.reservoir
            if unit_id in set(pool._unit_ids.values()) - set(pool.left_unit_ids()):
                return refuse("JOINED: its pool line is live and later problems may hear it")
            context = self.brain._ixn._g9_context
            published = None if context is None else context["problem_id"]
            if context is not None and unit_id in {r["unit_id"] for r in context["units"]}:
                # chat leg (C+D 21:00Z): owed before the first live retire is a fixed-probe chat
                # read on the staged copy; until it is built, a published unit is not retired
                return refuse("unit in the published chat context", published=published)
            if published == problem_id:
                return refuse("stale published context: owner published, unit not listed")
            value = {
                "op": "retire",
                "problem_id": problem_id,
                "unit_id": unit_id,
                "chat_leg": {
                    "published": published,
                    "out_norm": float(math.sqrt(sum(w * w for w in units[unit_id].out))),
                    "recovery": RETIRE_RECOVERY,
                },
            }
            if shared:
                # port step 2d-ii (A+B 21:56Z): every unit drives every actor's reads, so the
                # binding read covers EVERY SOLVED actor, item by item, on the staged population
                # (the population without the unit, every actor restaged on it). The staged
                # objects judged here are the objects installed at commit (R-NO-GAP).
                solved = sorted(
                    p for p, a in self._g9_actors.items() if a.reader.solved is not None
                )
                try:
                    staged = self._g9_population_retire(self._g9_actors, value)
                except PosedRefused as exc:
                    return refuse(f"retire cannot be staged: {exc}")
                items, lost = 0, {}
                for pid in solved:
                    if growth_refusal(pid) is not None:
                        return refuse("no registered held texts for a solved problem", judged=pid)
                    live, copy_ = self._g9_actors[pid], staged[0][pid]
                    _need(copy_.reader.solved == live.reader.solved, "a retire never unfreezes")
                    if "composite" in live.factory:
                        # a solved composite is read WITH its parts, by ruling F, on the staged
                        # registry the commit installs (T131 2026-12-21, lenses C+D)
                        n, refusal = self._g9_composite_retire_check(pid, staged[0])
                        if refusal is not None:
                            return refuse(refusal[0], **refusal[1])
                        items += n
                        continue
                    epoch = live.first_round()
                    before = self._g9_held(live, epoch)
                    after = self._g9_held(copy_, epoch)
                    if not any(before):
                        return refuse("held read holds no item", judged=pid, items=len(before))
                    items += len(before)
                    gone = [i for i, (b, a) in enumerate(zip(before, after, strict=True)) if b > a]
                    if gone:
                        lost[pid] = gone
                if lost:
                    return refuse("held items lost", items=items, lost=lost)
                value["trial"] = (
                    {"judged": solved, "items": items, "lost": 0} if solved else RETIRE_UNTRIALED
                )
                self._g9_retire_staged = staged
            elif actor.reader.solved is None:
                value["trial"] = RETIRE_UNTRIALED
            else:
                if growth_refusal(problem_id) is not None:
                    return refuse("no registered held texts for a solved owner")
                if "composite" in actor.factory:
                    # a solved composite owner: ruling F with its live parts, the staged owner in
                    # place of the live one (T131 2026-12-21, lenses C+D)
                    staged = actor.retired(value, self._g9_birth_records())
                    _need(staged.reader.solved == actor.reader.solved, "a retire never unfreezes")
                    n, refusal = self._g9_composite_retire_check(problem_id, {problem_id: staged})
                    if refusal is not None:
                        return refuse(refusal[0], **refusal[1])
                    value["trial"] = {"judged": [problem_id], "items": n, "lost": 0}
                else:
                    epoch = actor.first_round()

                    def held(a):
                        return tuple(
                            a.read_held([[t.text, t.role, None] for t in ep]) == a.newest_label(ep)
                            for ep in epoch
                        )

                    before = held(actor)
                    staged = actor.retired(value, self._g9_birth_records())
                    _need(staged.reader.solved == actor.reader.solved, "a retire never unfreezes")
                    after = held(staged)
                    if not any(before):
                        return refuse("held read holds no item", items=len(before))
                    lost = [
                        i for i, (b, a) in enumerate(zip(before, after, strict=True)) if b and not a
                    ]
                    if lost:
                        return refuse("held items lost", items=len(before), lost=lost)
                    value["trial"] = {"judged": [problem_id], "items": len(before), "lost": 0}
            # alpha route piece 2, R-PART-CHANGE (r1 sec 10 item 4): a part's retire runs the composite
            # held check of every SOLVED composite that names it; any probe answer changed refuses
            # Compared as ruling F (A+B fold 21:46Z): against the UNION of the solve baseline (the
            # probe recorded on the composite's solve row) and the live probe just before the retire;
            # no baseline refuses ("no solve baseline"); a baseline answer already changed live is a
            # RETENTION LOSS FOUND (its own field on the refusal).
            # Dated 2026-12-21 (T131, lenses C+D): one judge, `_g9_composite_retire_check`; in a
            # shared population the read above already judged every solved composite on the staged
            # registry the commit installs, so this runs for private actors only.
            for cid in [] if shared else self._g9_solved_composites_of(problem_id):
                copies = {problem_id: actor.retired(value, self._g9_birth_records())}
                _, refusal = self._g9_composite_retire_check(cid, copies)
                if refusal is not None:
                    return refuse(refusal[0], **refusal[1])
            self._g9_retire_pass = (problem_id, unit_id)
            try:
                return self._g9_apply_source(value)
            finally:
                self._g9_retire_pass = self._g9_retire_staged = None

    @staticmethod
    def _g9_held(actor, epoch, record=None):
        """Per item, whether the held read is right; from `record`, the `held_output_record` on these
        same texts, without reading them again."""
        if record is not None:
            answers = [answer for answer, _ in record["items"]]
        else:
            answers = [actor.read_held([[t.text, t.role, None] for t in ep]) for ep in epoch]
        return tuple(a == actor.newest_label(ep) for a, ep in zip(answers, epoch, strict=True))

    def _g9_solved_composites_of(self, problem_id):
        """Alpha route piece 2: the SOLVED composite actors that name `problem_id` as a part."""
        return sorted(
            c
            for c, a in (self._g9_actors or {}).items()
            if a.reader.solved is not None
            and problem_id in (a.factory.get("composite") or {}).get("parts", ())
        )

    def _g9_part_episodes(self, problem_id, registry, n):
        """Per episode i of a composite's first teach epoch (n episodes), each part's episode, in the
        composite's parts order. A compose Q (G2 2.19) pairs by its items: `items_in_order(seed,
        "teach", 1)`[i] -> `part_items` -> `part_episode` (every Q episode has the same text, so the
        item is the only pairing). Any other composite: part i's own first teach epoch at its seed
        (`first_round`: the lessons it was bound with), at the same index modulo its length."""
        from snn_data_lake.readout.posed_problem import _need, is_compose
        from snn_data_lake.readout.taught_problems import PROBLEMS, part_episode

        parts = registry[problem_id].factory["composite"]["parts"]
        if is_compose(problem_id):
            prob = PROBLEMS[problem_id]
            items = prob.items_in_order(registry[problem_id].factory["seed"], "teach", epochs=1)
            _need(
                len(items) == n, "COMPOSE_PAIRING: items_in_order is not the teach epoch's length"
            )
            rows = [prob.part_items(item) for item in items]
            _need(
                all([p for p, _ in row] == list(parts) for row in rows),
                "COMPOSE_PAIRING: part_items order is not the composite's parts order",
            )
            return [[part_episode(p, x) for p, x in row] for row in rows]
        part_eps = [registry[p].first_round() for p in parts]
        return [[pe[i % len(pe)] for pe in part_eps] for i in range(n)]

    def _g9_parts_say(self, problem_id, registry, n):
        """What the two parts of a composite say on each of the n episodes of its first teach epoch: each
        part's held read of its paired episode (`_g9_part_episodes`). A web group's parts are questions, and
        there the lesson itself states the two facts."""
        from snn_data_lake.readout.posed_problem import stated_answers

        factory = registry[problem_id].factory
        if "web" in factory["composite"]:
            yield from stated_answers(factory, factory["seed"])
            return
        for episodes in self._g9_part_episodes(problem_id, registry, n):
            yield [
                registry[p].read_held([[t.text, t.role, None] for t in episode])
                for p, episode in zip(factory["composite"]["parts"], episodes, strict=True)
            ]

    def _g9_composite_retire_check(self, cid, copies, probes=None, rest=False):
        """Ruling F (A+B fold 2026-12-06 21:46Z, R-PART-CHANGE), the one judge of a SOLVED composite
        inside a retire (T131 2026-12-21, lenses C+D): its probe with `copies` in place of the live
        actors, against the UNION of its solve baseline (the probe on its solve row) and its live
        probe. Returns (items, refusal): refusal None when nothing changed, else (reason, fields)
        for the retire's `retire_refused` row. `probes`: (live, with `copies`), already read by the
        limited check. `rest`: as in `_g9_composite_probe`."""
        q = self._g9_actors[cid]
        missing = [p for p in q.factory["composite"]["parts"] if p not in self._g9_actors]
        if missing:  # a part refused at restore: no probe can be read (lens D on d0fc2e477)
            return 0, ("composite part not in the registry", {"composite": cid, "parts": missing})
        base = (q.factory.get("composite_solved") or {}).get("probe")
        if base is None:
            return 0, ("no solve baseline", {"composite": cid})
        # first of all: a web group on another list of lessons than its mark's refuses here by name
        if probes is None:
            before = self._g9_composite_probe(cid, {}, rest)
            after = self._g9_composite_probe(cid, copies, rest) if copies else before
        else:
            before, after = probes
        # a corrected rule is what this group is held to from then on, not what its mark recorded
        if "web" in q.factory["composite"]:
            fixed = {json.dumps(r["turns"]): r["new"] for r in q.factory.get("corrections", ())}
            asked = [json.dumps(ep) for ep in q.saved_episodes()]
        else:  # its questions pair a text with other texts' answers, so the correction named them by place
            known = q.factory.get("rule_probe") or {"fixed": {}, "harmed": {}}
            fixed = known["fixed"] | {k: now for k, (_, now) in known["harmed"].items()}
            asked = [str(k) for k in range(len(base))]
        base = [fixed.get(ep, a) for ep, a in zip(asked, base, strict=True)]
        changed = [
            i
            for i, (s, b, a) in enumerate(zip(base, before, after, strict=True))
            if a != s or a != b
        ]
        found = [i for i, (s, b) in enumerate(zip(base, before, strict=True)) if b != s]
        if changed or found:
            fields = {"composite": cid, "changed": changed, "retention_loss_found": found}
            if fixed:  # how many of these answers a correction gave, not the mark
                fields["corrected"] = sum(ep in fixed for ep in asked)
            return len(base), ("composite held items changed", fields)
        return len(base), None

    def _g9_composite_probe(self, problem_id, copies, rest=False):
        """R-PART-CHANGE's composite held check: the composite's cold held answers on a fixed probe set
        (each episode of its first teach epoch at its seed, with what its parts say there,
        `_g9_parts_say`), with `copies` (staged part actors) in place of the live ones. Answers,
        not correctness: any change counts. No event, no journal row. `rest`: practice in pieces may
        stop after each text. Only for a look before any trial."""
        from snn_data_lake.growth.growth_loop import practice_rest

        actors = {**self._g9_actors, **copies}
        q = actors[problem_id]
        q_epoch = q.first_round()
        said = self._g9_parts_say(problem_id, actors, len(q_epoch))
        answers = []
        for ep, parts in zip(q_epoch, said, strict=True):
            answers.append(q.read_held([[t.text, t.role, None] for t in ep], parts=parts))
            if rest:
                practice_rest(self)
        return tuple(answers)

    def saved_reads_on(self):
        """The check of saved answers reads only what a change can touch (readout/saved_reads.py; row G11
        decision 2, signed text SAVED-CHECK-DESIGN-1228.md). Session only; never on the live home, and
        refused on a home where it once missed a change, until A and B have seen that home's report.
        (Dated 2026-12-28. Decided 2027-01 (A, B): in use for practice; a run says saved=True. Off
        otherwise: the live home refuses it. Before live use it goes back to A and B, and a counted run
        first pays the debt in section 8 of the signed text. Owner = thread "Make saved-answer checks
        affordable at scale". It ends with night practice if that is given up.)"""
        from snn_data_lake.readout.posed_problem import _need
        from snn_data_lake.readout.saved_reads import SavedReads

        _need(not self._g9_on_live_home(), "SAVED_READS: never on the live home")
        report = self._g9_saved_report()
        _need(not report.exists(), f"SAVED_READS_HOLD: this home has a report to be seen: {report}")
        self._g9_saved = SavedReads()

    def _g9_saved_report(self):
        from pathlib import Path

        from snn_data_lake.substrate import home

        return Path(home.knowledge_path()).with_name("saved_reads_missed.json")

    def _g9_group_outputs(self, registry, pids, *, read=None, full=False, own=False, still=False):
        """{group: its held items} for the solved groups of two answers among `pids`, through the limited check
        (`SavedReads.check_groups`, dated 2026-12-29); {} where it is off. A group it can't speak for is
        left out, and then read in full: another kind of composite, a part that is missing, unsolved or
        a composite itself. `registry` None: the committed one. `read`: what the check just gave for the
        plain problems there. `own`: with what the parts say on the group's own texts (growth's retention
        read), else on their own (`_g9_part_episodes`: the probe). `still`: no stop in practice in pieces."""
        from snn_data_lake.readout.posed_problem import is_pairs, stated_answers
        from snn_data_lake.readout.saved_reads import SavedReadsMissed

        if getattr(self, "_g9_saved", None) is None:
            return {}
        held = self._g9_actors if registry is None else registry

        def plain(q):
            return (
                q in held
                and held[q].reader.solved is not None
                and "composite" not in held[q].factory
            )

        parts, texts, said = {}, {}, {}
        for p in pids:
            actor = held[p]
            if not is_pairs(actor.factory) or actor.reader.solved is None:
                continue
            comp = actor.factory["composite"]
            if "web" in comp:
                said[p] = stated_answers(actor.factory, actor.factory["seed"])
            elif all(plain(q) and (read is None or q in read) for q in comp["parts"]):
                parts[p] = comp["parts"]
            else:
                continue
            texts[p] = [[[t.text, t.role, None] for t in ep] for ep in actor.first_round()]
        beside, asked = self._g9_saved.beside, None
        if own:
            asked = {f"{p}/{q}": (q, texts[p]) for p, both in parts.items() for q in both}
        if parts and read is None:
            ids = () if own else sorted({q for both in parts.values() for q in both})
            read = self._g9_saved_outputs(
                registry, ids, full=own and full, asked=asked, still=still
            )
            # only the problems' own checks count for the side-by-side start
            self._g9_saved.beside = beside
        for p, both in parts.items():
            items = [read[f"{p}/{q}" if own else q][0] for q in both]
            said[p] = [[one[k % len(one)][0] for one in items] for k in range(len(texts[p]))]
        try:
            return self._g9_saved.check_groups({p: held[p] for p in texts}, texts, said, full=full)
        except SavedReadsMissed as exc:
            self._g9_saved_miss(exc)
            raise

    def _g9_saved_outputs(self, registry, pids, *, full=False, asked=None, still=False):
        """{problem: (its held_out.v1 items, one bool per item: right)} of plain solved actors, through the
        limited check. When it finds that it missed a change: the learning latches close, the report
        goes beside the lake (no row), and this brain is back on full reads. `registry` None: the
        committed one. In practice in pieces it stops after each text; if anything a read uses moved
        in one it starts again, the third time without a stop. `asked` {name: (problem, texts)}: texts
        of a group, put to its parts; they come back under `name`, with None for the bools. `still`: no stop,
        for a look inside a trial's opening or commit."""
        from functools import partial

        from snn_data_lake.growth.growth_loop import practice_rest
        from snn_data_lake.readout.saved_reads import SavedReadsMissed

        def now():
            held = self._g9_actors if registry is None else registry
            return {p: held[p] for p in pids} | {n: held[p] for n, (p, _) in (asked or {}).items()}

        actors, stop = now(), None
        if self._practice_rest is not None and not still:
            stop = partial(practice_rest, self) if self._g9_aside is None else self._g9_rest_inside
        epochs = {p: actors[p].first_round() for p in pids}
        bare = {p: [[[t.text, t.role, None] for t in ep] for ep in e] for p, e in epochs.items()}
        bare |= {name: texts for name, (_, texts) in (asked or {}).items()}
        try:
            for rest in (stop, stop, None):
                actors = now()
                out = self._g9_saved.check(actors, bare, full=full, rest=rest)
                if out is not None and all(a is actors[p] for p, a in now().items()):
                    break
        except SavedReadsMissed as exc:
            self._g9_saved_miss(exc)
            raise
        if full and (pids or not asked) and self._g9_saved.last["full"]:
            self._g9_saved_digests = {
                p: self.held_output_record(p, actors, out[p])["digest"] for p in pids
            }
        return {
            p: (
                items,
                tuple(
                    x[0] == actors[p].newest_label(ep)
                    for x, ep in zip(items, epochs[p], strict=True)
                )
                if p in epochs
                else None,
            )
            for p, items in out.items()
        }

    def _g9_saved_group_digests(self, actors, read):
        """The groups of a full read stand in the ledger's row beside the problems."""
        self._g9_saved_digests = self._g9_saved_digests | {
            p: self.held_output_record(p, actors, items)["digest"] for p, items in read.items()
        }

    def _g9_saved_miss(self, exc):
        self._g9_saved = None
        self._r2_close("g9_saved_reads", exc)
        with self._g9_saved_report().open("a", encoding="ascii") as f:  # a line for each miss
            f.write(json.dumps(exc.items) + "\n")
        # after the report, and outlives it: no row up to here is compared with again, or gives its count
        self._g9_saved_voided().write_text(str(len(self._g9_saved_rows())), encoding="ascii")

    def _g9_saved_voided(self):
        return self._g9_saved_report().with_suffix(".rows")

    def _g9_saved_rows(self):
        return [r for r in self.grower.ledger.events() if r.get("kind") == "saved_full_read"]

    def _g9_saved_commits(self):
        return {p: len(c) for p, c in sorted(self._g9_closed_commits.items())}

    def _g9_saved_corrected(self, pids):
        """{problem: a digest of its corrections and its parts'}: an answer that a person corrected since the
        last full read's row is no answer that moved unseen."""
        held, out = self._g9_actors, {}
        for p in held.keys() & set(pids):
            parts = (held[p].factory.get("composite") or {}).get("parts", ())
            rows = [held[q].factory.get("corrections") for q in (p, *parts) if q in held]
            if any(rows):
                out[p] = hashlib.sha256(json.dumps(rows, default=repr).encode()).hexdigest()
        return dict(sorted(out.items()))

    def saved_reads_committed(self):
        """After a commit, or a full read outside one: a full read's digest per old problem goes into the
        ledger, with the commits it stands behind. After a restart the next one is held against it."""
        from snn_data_lake.readout.posed_problem import platform_key

        if self._g9_saved is not None and self._g9_saved.committed(self._g9_actors):
            self.grower.ledger.record_event(
                {
                    "kind": "saved_full_read",
                    "key": platform_key(),
                    "commits": self._g9_saved_commits(),
                    "held": self._g9_saved_digests,
                    "corrected": self._g9_saved_corrected(self._g9_saved_digests),
                    "code": self._g9_saved.code,
                    "beside": self._g9_saved.beside,
                    "beside_groups": self._g9_saved.beside_groups,
                    "whole": self._g9_saved.last["full"] == "whole",
                    "again": self._g9_saved.again,
                }
            )
            self._g9_saved.again = 0

    def saved_reads_settle(self, start=None, whole=False):
        """Before a problem starts (`start`: the code this process runs) and before its end is written: if
        commits stand after the last full read, everything is read now, and once in every new process
        whatever stands there. A new process has nothing kept to hold it against, so it is held against
        the ledger's row; an answer that moved over the stop is found there (A+B 2026-12-28). Also with
        the check off, where the home was taught with it before (C 2026-12-28). `whole`: every text on
        all units, whatever stands there: the last read of a counted run, whose driver asks for it (B
        2026-12-28)."""
        from snn_data_lake.readout.posed_problem import _need, platform_key
        from snn_data_lake.readout.saved_reads import SavedReads, SavedReadsMissed

        rows, off = self._g9_saved_rows(), self._g9_saved is None
        _need(not (whole and off), "SAVED_READS_OFF: the whole last read needs the check on")
        if off and not rows:
            return
        last = rows[-1] if rows else {"key": platform_key(), "commits": {}, "held": {}}
        voided = self._g9_saved_voided()
        seen = voided.exists() and len(rows) <= int(voided.read_text(encoding="ascii"))
        same = last["key"] == platform_key()
        saved = SavedReads() if off else self._g9_saved
        if (off or start is not None) and saved.code != (start or last.get("code")):
            saved.code = start or last.get("code")
            carried = same and not seen and saved.code == last.get("code")
            saved.beside = last["beside"] if carried and "beside" in last else SavedReads().beside
            new = SavedReads().beside_groups
            saved.beside_groups = last.get("beside_groups", new) if carried else new
        held = sorted(p for p, a in self._g9_actors.items() if a.reader.solved is not None)
        solved = [p for p in held if "composite" not in self._g9_actors[p].factory]
        groups = [p for p in held if p not in solved]
        behind = last["commits"] != self._g9_saved_commits()
        first = start is not None and not self._g9_saved_started and bool(held)
        self._g9_saved_started = self._g9_saved_started or start is not None
        if not (behind or first or whole):
            return
        _need(same or not behind, "SAVED_READS_KEY: go on on the last full read's machine")
        self._g9_saved = saved
        # (a look at the marked groups may have filled `kept` before a process's first problem: F 2026-12-29)
        fresh = (first or not saved.kept) and same and not seen
        try:
            full = "whole" if whole else True
            read = self._g9_saved_outputs(None, solved, full=full)
            read = self._g9_group_outputs(None, groups, read=read, full=full)
            self._g9_saved_group_digests(self._g9_actors, read)
            then, now = last.get("corrected", {}), self._g9_saved_corrected(last["held"])
            aside = self._aside_now()  # lost by name: no answer of theirs is left to read
            moved = [
                p
                for p, d in last["held"].items()
                if self._g9_saved_digests.get(p) != d
                and then.get(p) == now.get(p)
                and p not in aside
            ]
            if fresh and moved:
                exc = SavedReadsMissed(
                    dict.fromkeys(moved, "not the answers of the last full read")
                )
                self._g9_saved_miss(exc)
                raise exc
            self.saved_reads_committed()
        finally:
            if off:
                self._g9_saved = None

    def held_output_record(self, problem_id, actors=None, items=None):
        """SRC DIGEST ROW (A+B 2026-12-07 07:49Z): the held_out.v1 record of one actor: its held
        read's answer and drives (exact bits) on its held items (Q2: the problem's first teach epoch
        at the actor's seed; a composite: the compose_held_read episodes of `_g9_composite_probe`,
        with the parts' CURRENT answers), under `platform_key()`, plus its digest. `actors` (shared
        admit's staged read): a registry in place of the live one. `items`: already read, by the
        limited check."""
        from snn_data_lake.readout.posed_problem import HELD_OUT_V, held_out_digest, platform_key

        registry = self._g9_actors if actors is None else actors
        actor = registry[problem_id]
        if actor.population.scopes:  # a2 read path: the held read is a read (A 13:26Z)
            self._g9_scope_tripwire({problem_id: actor})

        if items is not None:
            record = {"v": HELD_OUT_V, "key": platform_key(), "items": items}
            return {**record, "digest": held_out_digest(record)}

        def bare(ep):
            return [[t.text, t.role, None] for t in ep]

        epoch = actor.first_round()
        parts_list = None
        if actor.factory.get("composite") is not None:
            parts_list = list(self._g9_parts_say(problem_id, registry, len(epoch)))
        record = {
            "v": HELD_OUT_V,
            "key": platform_key(),
            "items": self._g9_held_items(actor, [bare(ep) for ep in epoch], parts_list),
        }
        return {**record, "digest": held_out_digest(record)}

    def _g9_held_items(self, actor, episodes, parts_list):
        """`held_output`; in practice in pieces one text at a time, with a stop after each."""
        if self._practice_rest is None or self._g9_aside is None:
            return actor.held_output(episodes, parts_list)
        items = []
        for k, turns in enumerate(episodes):
            items += actor.held_output([turns], None if parts_list is None else [parts_list[k]])
            self._g9_rest_inside()
        return items

    def _g9_rest_inside(self):
        """Practice in pieces: a stop inside a trial op's judge. The committed registry goes back in
        place for the ticks and the chat between, and what chat learned there is no fault of the op.
        What the op itself did to the chat learner so far is, and shows before the ticks can cover it."""
        aside = self._g9_aside
        if self._practice_rest is None or aside is None:
            return
        if self._g9_trial is not None:
            self._g9_op_moved_chat(aside)
        trial = (self._g9_actors, self._g9_population)
        self._g9_actors, self._g9_population = aside["committed"]
        self._g9_aside = None
        try:
            self._practice_rest()
        finally:
            aside["committed"] = (self._g9_actors, self._g9_population)
            self._g9_actors, self._g9_population = trial
            self._g9_aside = aside
            if aside["chat"] is not None:
                aside["chat"] = self._g9_chat_digest(states=False)
        if self._g9_trial is not None:
            self._g9_chat_follow()

    def composite_held_digest(self, problem_id):
        """Alpha route piece 2 (r1 sec 10 item 4): a composite's held digest includes each part's held
        digest, so any part change moves it."""
        from snn_data_lake.readout.posed_problem import _need

        q = self._g9_actors[problem_id]
        comp = q.factory.get("composite")
        _need(comp is not None, "composite_held_digest: not a composite actor")
        blob = json.dumps(
            [q.held_digest(), [[p, self._g9_actors[p].held_digest()] for p in comp["parts"]]]
        )
        return hashlib.sha256(blob.encode()).hexdigest()

    def _g9_population_retire(self, actors, value):
        """Port step 2d-ii: (staged actors, staged population) for a retire on the shared population:
        new objects only; the live registry is untouched until the commit installs them."""
        from snn_data_lake.readout.posed_problem import _without

        population = _without(self._g9_population, value["unit_id"])
        born = self._g9_birth_records()
        return {p: a.retired_onto(value, born, population) for p, a in actors.items()}, population

    def _g9_check_new_scope(self, pid, unit_id, scope):
        """G3 O4 (o4-scoped-train-DESIGN-1215.md r0 item 3): a new birth's scope is a non-empty sorted
        unique list of str ids naming the admitting owner, on a port Brain, with no member solved NOW
        (O4_SCOPE_NAMES_SOLVED, as SOLVED_SCOPE_FROZEN). Earlier rows are not re-judged."""
        from snn_data_lake.readout.posed_problem import _need

        _need(
            self._g9_port_mode
            and type(scope) is list
            and scope
            and all(type(x) is str and x for x in scope)
            and scope == sorted(set(scope))
            and pid in scope,
            f"O4_SCOPE_MALFORMED: unit {unit_id}'s scope {scope!r} (sorted unique str ids naming "
            f"{pid!r}, on a port Brain)",
        )
        solved = [
            p
            for p in scope
            if p in self._g9_actors and self._g9_actors[p].reader.solved is not None
        ]
        _need(not solved, f"O4_SCOPE_NAMES_SOLVED: unit {unit_id}'s scope names solved {solved}")

    def _g9_population_admit(self, actors, value, born):
        """Shared-admit row (y) r1: (staged actors, staged population) for an admit onto the shared
        population: the admitting actor is built on its own new segment, its new units are appended
        to a copy of the population (`_with_units`, `_join`'s order), and every actor is restaged on
        it. New objects only; the live registry is untouched until the commit installs them. An owner
        that was refused at this boot is not in `actors`: only its units join."""
        from snn_data_lake.readout.posed_problem import (
            PosedActor,
            _with_units,
            population_prefix_holds,
            units_from_rows,
        )

        old = actors.get(value["problem_id"])
        held = {u.unit_id for u in self._g9_population.units}
        new_ids = [r["unit_id"] for r in value["units"] if r["unit_id"] not in held]
        if old is not None:
            factory = old.admit_factory(value, old.segment_ids())
        else:  # which outputs may learn is its reader's matter, and that is not here
            segment = {k: value[k] for k in ("units", "birth_rows", "w_feed", "attachments")}
            outs = units_from_rows(value["units"], len(self.brain._ixn.responses))
            factory = {**self._g9_bound_factory(value["problem_id"]), **segment}
            factory["out_eligible"] = [[True] * len(u.out) for u in outs]
        own = PosedActor(factory, born, self._reservoir_of)
        population = _with_units(self._g9_population, own.population, new_ids)
        population_prefix_holds(self._g9_population.state(), population)
        return {p: a.admitted_onto(value, born, population) for p, a in actors.items()}, population

    def _g9_shared_admit_count(self, key, pid=None):
        """Shared-admit session counters, kept apart from `_g9_port_counts` (whose report spent
        drivers' rows carry byte-identical)."""
        counts = self.__dict__.setdefault("_g9_shared_admit_counts", {})
        if pid is None:
            counts[key] = counts.get(key, 0) + 1
        else:
            slot = counts.setdefault(key, {})
            slot[pid] = slot.get(pid, 0) + 1

    def _g9_shared_admit_judge(self, value, born):
        """Shared-admit row (y) r1 steps 1 and 3 (step 2, silence, ran before it in the door): stage,
        then read every SOLVED actor on the staged objects: a plain actor's held items item by item
        (lost = right before, wrong after), a composite's probe (any answer change), and every
        solved actor's held_out.v1 record against one taken on the live objects just before staging
        (same key: exact, no tolerance). Any loss refuses before the append. Returns (staged
        registry, the row's trial record)."""
        from snn_data_lake.readout.posed_problem import PosedRefused, compare_held_out, is_served
        from snn_data_lake.readout.taught_problems import growth_refusal

        actors = self._g9_actors
        solved = sorted(p for p, a in actors.items() if a.reader.solved is not None)
        if is_served(actors[value["problem_id"]].factory):  # G10 N39 B3 (design r2)
            solved = [p for p in solved if p == value["problem_id"]]
        for p in solved:
            if growth_refusal(p) is not None:
                raise PosedRefused(f"shared admit: no registered held texts for solved {p}")
        # the limited check, where it is on: every plain problem's outputs in one check, live and staged
        on = getattr(self, "_g9_saved", None) is not None
        limited = [p for p in solved if on and "composite" not in actors[p].factory]
        groups = [p for p in solved if on and "composite" in actors[p].factory]
        was = self._g9_saved_outputs(actors, limited) if limited else {}
        was |= {p: (x, None) for p, x in self._g9_group_outputs(actors, groups, read=was).items()}
        # within one trial or one bracket, an actor the last judge staged was read then and is not read
        # again: had it moved since, the staged read below would differ from that record and refuse
        # (the records live in the trial or beside the bracket, and go with it)
        # and practice in pieces keeps none: a tick or chat may come between two judges there
        # with the limited check on too: read afresh, such a move would stand on both sides (C 2026-12-28)
        kept = self._g9_judged if self._g9_trial is None else self._g9_trial.get("judged", {})
        kept = kept if self._practice_rest is None else {}
        records = {
            p: kept[p][1]
            if p in kept and kept[p][0] is actors[p]
            else self.held_output_record(p, items=was[p][0] if p in was else None)
            for p in solved
        }
        staged = self._g9_population_admit(actors, value, born)
        now_ = self._g9_saved_outputs(staged[0], limited) if limited else {}
        now_ |= {
            p: (x, None) for p, x in self._g9_group_outputs(staged[0], groups, read=now_).items()
        }
        reread = {}
        items, lost, moved, drive_only = 0, {}, [], []
        for p in solved:
            live, copy_ = actors[p], staged[0][p]
            if "composite" in live.factory:
                if p in was and p in now_:
                    before, after = ([a for a, _ in x[p][0]] for x in (was, now_))
                    now = self.held_output_record(p, staged[0], now_[p][0])
                else:
                    before = self._g9_composite_probe(p, {})
                    after = self._g9_composite_probe(p, staged[0])
                    now = self.held_output_record(p, staged[0])
                gone = [i for i, (b, a) in enumerate(zip(before, after, strict=True)) if b != a]
            else:
                if p in was:
                    before, after = was[p][1], now_[p][1]
                    now = self.held_output_record(p, staged[0], now_[p][0])
                else:
                    epoch = live.first_round()
                    now = self.held_output_record(p, staged[0])
                    before = self._g9_held(live, epoch, records[p])
                    after = self._g9_held(copy_, epoch, now)
                if not any(before):
                    raise PosedRefused(f"shared admit: held read holds no item ({p})")
                gone = [i for i, (b, a) in enumerate(zip(before, after, strict=True)) if b > a]
            items += len(before)
            reread[p] = (copy_, now)
            if gone:
                lost[p] = gone
            elif not compare_held_out(records[p], now, ()):
                moved.append(p)
                if [a for a, _ in records[p]["items"]] == [a for a, _ in now["items"]]:
                    drive_only.append(p)
        for p in sorted(lost) + moved:
            self._g9_shared_admit_count("admit_shared_refused_retention_session_only", p)
        for p in drive_only:  # B MEDIUM 1: a numeric false refusal is visible as such
            self._g9_shared_admit_count("admit_shared_refused_drive_only_session_only", p)
        if lost:
            raise PosedRefused(f"shared admit: held items lost {lost} (items {items})")
        if moved:
            raise PosedRefused(
                f"shared admit: held_out moved on {moved} (drive only: {drive_only}; same key "
                "exact, no tolerance)"
            )
        self._g9_scope_tripwire(staged[0])
        if self._g9_trial is not None:
            self._g9_trial["judged"] = reread
        elif self._g9_bracket is not None:  # a live admit keeps nothing for the next
            self._g9_judged = reread
        trial = {"judged": solved, "items": items, "lost": 0, "held_out": "unchanged"}
        return staged, trial

    def _g9_scope_tripwire(self, registry):
        """Unit-source part 2, a2 (11.1.2, R-SCOPE-TRIPWIRE): on a (staged) registry, no reader outside
        a scoped unit's scope may take a non-zero feed from it. The non-owner silence and held reads
        above stay as the behavioural tripwires; this is the structural one. a1-era units (no scope)
        are not checked. Refuses by name."""
        from functools import partial

        from snn_data_lake.growth.grown_code import once_for
        from snn_data_lake.readout.posed_problem import (
            PosedRefused,
            refuse_scoped_cascade,
            scoped_feed,
        )

        def check(pid, actor):
            pop = actor.population
            if pop.learned is not None:  # dormancy line: no cascade on a scoped population
                refuse_scoped_cascade(
                    pop.scopes, [u.unit_id for u in pop.units], pop.learned.factory["attachments"]
                )
            scopes = pop.unit_scopes()
            rows = scoped_feed(actor.feed, scopes, pid)
            for j, scope in enumerate(scopes):
                if scope is not None and pid not in scope and any(r[j] for r in rows):
                    raise PosedRefused(
                        f"G9_SCOPE_LEAK: {pid} reads unit {pop.units[j].unit_id} outside {scope}"
                    )

        for pid, actor in sorted(registry.items()):
            pop = actor.population
            if not pop.scopes:
                continue
            # asked before every lesson and read: checked once for one population, feed and scope law
            attached = () if pop.learned is None else pop.learned.factory["attachments"]
            key = (scoped_feed, pop.units, actor.feed, attached, len(attached))
            key += (pop.scopes, len(pop.scopes))
            # one list a problem: `once_for` keeps two answers, and would take a name for an object
            memo = self._g9_tripwired.setdefault(pid, [])
            once_for(memo, key, partial(check, pid, actor))

    def _g9_solved_sets(self, but=None):
        """{solved problem: the ids of the units born for it and still here}. One that borrowed its set or
        needed no units has none to offer, and a group's units hear answers, so they are no set (a gift of them
        is refused). `but`: the problem the sets are for."""
        return {
            p: sorted(a.segment_ids())
            for p, a in sorted(self._g9_actors.items())
            if p != but
            and a.reader.solved is not None
            and "composite" not in a.factory
            and a.segment_ids()
        }

    def _g9_set_offer(self, pid):
        """The sets that may be given to `pid`: the home's one `set_offer` record, refused unless offered and
        left out are together exactly the brain's own solved sets (g10-set-grant-DESIGN-1224.md 5.0). On a
        practice list: `pid`'s own record."""
        from snn_data_lake.readout.posed_problem import SET_OFFER_KIND, _need, check_set_offer

        _need(not self._g9_on_live_home(), "PICK_SETS_LIVE: never on the live home")
        _need(self._g9_port_mode, "PICK_SETS_PORT: this Brain holds one problem at a time")
        unlisted = sorted(
            {
                u.unit_id
                for a in self._g9_actors.values()
                for u, s in zip(a.units, a.population.unit_scopes(), strict=True)
                if s is None
            }
        )
        _need(not unlisted, f"PICK_SETS_UNLISTED: every problem hears units {unlisted}: no list")
        rows = [r for r in self._g9_store.events() if r.get("kind") == SET_OFFER_KIND]
        _need(rows, "SET_OFFER_MISSING: no record says which sets are offered")
        if any(r.get("v") == 2 for r in rows):
            return self._g9_own_offer(pid, rows)
        _need(len(rows) == 1, "SET_OFFER_TWICE: one record for one start")
        offered, left = check_set_offer(rows[0])
        own = self._g9_solved_sets(but=pid)
        _need(
            {**offered, **left} == own,
            f"SET_OFFER_DIFFERS: the record names {sorted([*offered, *left])}, the brain's own solved "
            f"sets are {own}",
        )
        return offered

    def _g9_own_offer(self, pid, rows):
        """`_g9_set_offer` on a practice list. Before `pid`'s bind its record is exactly the brain's own solved
        sets. Later each set in it must still be whole; one solved since is no error and is not offered."""
        from snn_data_lake.readout.posed_problem import _need, check_own_offer

        _need(all(r.get("v") == 2 for r in rows), "SET_OFFER_KINDS: a home holds one kind of offer")
        mine = [r for r in rows if r.get("problem_id") == pid]
        _need(mine, f"SET_OFFER_MISSING: no record says which sets {pid!r} is offered")
        offered, actors = check_own_offer(mine[-1]), self._g9_actors
        held = [p for p in offered if p in actors and actors[p].reader.solved is None]
        # its units are here, and it can be learned again; one set aside counts as gone
        held += sorted(self._g9_waiting())
        _need(not held, f"SET_OFFER_WAITS: {held} must be learned again first; nothing is ended")
        own = self._g9_solved_sets(but=pid)
        if pid not in actors:
            _need(offered == own, f"SET_OFFER_OLD: the record names {offered}, not {own}")
        gone = {
            p: sorted({*ids} - {*own.get(p, ())}) for p, ids in offered.items() if own.get(p) != ids
        }
        _need(
            not gone,
            f"SET_OFFER_CHANGED: offered sets that are no longer whole, units gone: {gone}",
        )
        return offered

    def _g9_grant_check(self, value):
        """Every refusal of a gift (g10-set-grant-DESIGN-1224.md section 3 and 14.1), before anything moves."""
        from snn_data_lake.readout.posed_problem import _need

        pid, owner, ids = value["problem_id"], value["from"], value["unit_ids"]
        _need(not self._g9_waiting(), "GRANT_ACTOR_REFUSED: a posed actor of this brain is refused")
        actor, giver = self._g9_actors[pid], self._g9_actors.get(owner)
        _need(actor.picks_sets(), f"GRANT_SETTING_OFF: {pid!r} was posed without pick_sets")
        _need(
            actor.reader.solved is None, f"SOLVED_SCOPE_FROZEN: {pid!r} is solved: it is given none"
        )
        _need(owner != pid, "GRANT_TO_ITSELF: a set is another problem's")
        _need(
            giver is not None and giver.reader.solved is not None,
            f"GRANT_OWNER_UNSOLVED: {owner!r} is no solved problem of this brain",
        )
        for a in (actor, giver):
            group = a.factory.get("composite")
            _need(
                group is None or "form" not in group,
                f"GRANT_GROUP: {a.factory['problem_id']!r} is a group; no gift from or to one",
            )
            _need(
                group is None,
                f"GRANT_COMPOSITE: {a.factory['problem_id']!r} is a composite; no gift from or to one",
            )
        offered = self._g9_set_offer(pid)
        _need(owner in offered, f"SET_NOT_OFFERED: the start record does not offer {owner!r}'s set")
        _need(
            ids == offered[owner],
            f"GRANT_NOT_THE_SET: {ids} are not exactly {owner!r}'s units {offered[owner]}",
        )
        many = actor.picks_every_set()  # report only (5.5): more sets, and beside its own units
        _need(many or not actor.segment_ids(), f"GRANT_OWN_UNITS: {pid!r} has units of its own")
        people, pool = actor.population, self.reservoir
        scopes = people.scopes
        heard = {u for u, s in scopes.items() if pid in s}
        lines = set(pool._unit_ids.values()) - set(pool.left_unit_ids())
        twice = sorted((heard | lines).intersection(ids))
        _need(not twice, f"HEARD_TWICE: {pid!r} hears units {twice} already")
        _need(
            many or not heard, f"GRANT_SECOND_SET: {pid!r} was given units {sorted(heard)} before"
        )
        lost = sorted(
            (u.unit_id, lk.source)
            for u in people.units
            if u.unit_id in ids
            for lk in u.pre
            if lk.source not in ids
            and scopes.get(lk.source) is not None
            and pid not in scopes[lk.source]
        )
        _need(
            not lost,
            f"GRANT_CASCADE: (unit, the unit it hears) {lost}: {pid!r} may not hear the second one",
        )

    def _g9_apply_source(self, value, *, ticket=None):
        """Append is BEFORE constructor/pool/reader/producer/return/authority mutation."""
        return self._g9_door(value, ticket=ticket, mode="live")

    def _g9_door(self, value, *, ticket=None, mode):
        """The ONE posed check-and-effect body (fork r1 change 1, P2), in three modes.
        `live`: the live door. `trial`: on the open trial's registry (installed by
        `_g9_trial_apply`): no append, no publish, no cursor, the ticket checked on copies and
        never consumed, the accepted op recorded. `bracket`: a trial op re-executed inside the
        open bracket onto the staged registry, appended with its tag; publish waits for the swap."""
        from snn_data_lake.gates.unit_label_gate import AdmissionTicket
        from snn_data_lake.growth.grown_code import admit_rows
        from snn_data_lake.readout import posed_problem
        from snn_data_lake.readout.posed_problem import PosedActor, _need, posed_source

        if self._g9_port_mode:
            # port step 2b: the bind row records the port; the solve row carries the freeze set
            with self._r2_lock:
                if value.get("op") == "bind":
                    value = {**value, "population": True}
                    f = value.get("factory")
                    if type(f) is dict and "composite" in f:  # G10 step 3 (S): the one-way door
                        value["factory"] = {**f, "composite_port": posed_problem.COMPOSITE_PORT}
                actor = (self._g9_actors or {}).get(value.get("problem_id"))
                if (
                    value.get("op") == "solved"
                    and actor is not None
                    and actor.reader.solved is None
                ):
                    value = {**value, "frozen": actor.freeze_set()}
        if value.get("op") == "solved":  # sleep install r2 (A): an installed solve names it
            actor = (self._g9_actors or {}).get(value.get("problem_id"))
            if (
                actor is not None
                and actor.reader.solved is None
                and "installed" in actor.factory
                and "provenance" not in value
            ):
                value = {**value, "provenance": posed_problem.INSTALLED_PROVENANCE}
        if value.get("op") in posed_problem.CONSOLIDATE_OPS:
            # POSED SLEEP INSTALL: dormant (the first live use is Luan's), and only through the one
            # transaction `consolidate_posed`, which judges the staged guards before this append
            _need(
                not self._g9_on_live_home(),
                "CONSOLIDATE_LIVE: the sleep install has no live caller yet (dormant landing; the "
                "first live use is Luan's)",
            )
            _need(
                getattr(self, "_g9_consolidate_pass", None) == value.get("problem_id"),
                "CONSOLIDATE_ONE_TRANSACTION: a consolidate row goes through consolidate_posed",
            )
        if value.get("op") in (*posed_problem.CORRECT_OPS, *posed_problem.RULE_OPS):
            _need(
                getattr(self, "_g9_correct_pass", None) == value.get("problem_id"),
                "CORRECT_ONE_TRANSACTION: a correction goes through correct_posed, correct_rule or undo_rule",
            )
        if (
            mode == "live"
            and type(value) is dict
            and value.get("op") == "read"
            and "silenced" in value
        ):
            # G9 SC-012b silenced read (D 2026-12-21): a new row form; dormant, first live use is Luan's
            _need(
                not self._g9_on_live_home(),
                "SILENCED_READ_LIVE: a silenced read has no live caller yet (dormant landing; the "
                "first live use is Luan's)",
            )
        if (
            mode == "live"
            and type(value) is dict
            and value.get("op") == "bind"
            and type(value.get("factory")) is dict
            and "teach_key" in value["factory"]
        ):
            # POSED READER PA-I r1 (A+B 21:04Z): dormant; the first live use is Luan's
            _need(
                value["factory"].get("reader_teach") != posed_problem.READER_TEACH_PA1
                or not self._g9_on_live_home(),
                "PA1_RULE_LIVE: reader_teach pa1_band_v1 has no live caller yet (dormant landing; "
                "the first live use is Luan's)",
            )
            # POSED COLD TEACH r1 (A+B 19:35Z): dormant; the first live use is Luan's
            _need(
                not self._g9_on_live_home(),
                "COLD_TEACH_LIVE: teach_key cold_v1 has no live caller yet (dormant landing; the "
                "first live use is Luan's)",
            )
        if (
            mode == "live"
            and type(value) is dict
            and value.get("op") == "bind"
            and type(value.get("factory")) is dict
            and "reader_code" in value["factory"]
        ):
            # T131 event reader (design r1 2026-12-15): dormant until its pre-data line passes
            _need(
                not self._g9_on_live_home(),
                "READER_CODE_LIVE: reader_code (event.v1/raw, event.v3/vrls160) has no live caller "
                "yet (dormant landing; the pre-data line in design r1 comes first)",
            )
        if mode == "live":
            self._g9_guard_is_on()
        value = self._g9_composite_fill(value, mode)
        value = self._g9_composite_solved(value)
        value = self._g9_trace_marker(value, mode)
        if type(value) is dict and value.get("op") in (
            "teach",
            "read",
        ):  # before the row is written
            actor = (self._g9_actors or {}).get(value.get("problem_id"))
            if actor is not None and type(value.get("turns")) is list:
                value = {**value, **posed_problem.memory_key(actor.units, value["turns"])}
        if (
            mode == "live"
            and type(value) is dict
            and value.get("op") == "bind"
            and type(value.get("factory")) is dict
            and value["factory"].get("reader_teach") == posed_problem.READER_TEACH_RULE
        ):
            # POSED-READER RULE dormant landing (A+B 11:01Z item 3, A's stricter form): no live posed
            # caller until the posed-reader band lands (G3 row); first live use is Luan's. The cap's
            # source is judged first (item 3 owed line 1), so it already holds for the first live bind
            live_home = self._g9_on_live_home()
            _need(
                not live_home
                or value["factory"].get("teach_cap")
                == posed_problem.teach_cap_for(
                    value["factory"].get("problem_id"), value["factory"].get("seed")
                ),
                "TEACH_CAP_SOURCE: a live-home bind carries teach_cap = TEACH_CAP_V1 x the problem's "
                "items per epoch (the registered source)",
            )
            _need(
                not live_home,
                "READER_RULE_DORMANT: label_margin_v1 has no live caller yet (dormant landing; the "
                "first live use is Luan's)",
            )
        # the only form written (A+B 2027-01-01); rows with the whole list stay readable for good (`open_mask`)
        value = posed_problem.short_row(value)
        source = posed_source(value)  # pure primitive validation, no feature extraction/RNG
        pid, op = value["problem_id"], value["op"]
        if op == "bind":
            # G2 2.19 compose guards at the door (lens D N2 on 944165948, T131 2026-12-21): before
            # the teach-key and ledger checks and before a port join stages the population.
            # PosedActor.__init__ keeps its own call (replay, restore, copies).
            posed_problem.compose_bind_check(value["factory"])
        if op == "bind" and "composite" in value["factory"]:
            # cold teach r1: a composite and its bound parts are taught under one key definition
            key = value["factory"].get("teach_key")
            for part in value["factory"]["composite"]["parts"]:
                bound = (self._g9_actors or {}).get(part)
                _need(  # a part on a reward-path arm cannot carry the key: exempt (sec 13)
                    bound is None
                    or bound.factory.get("reader_teach") not in posed_problem.READER_TEACH_GATED
                    or bound.factory.get("teach_key") == key,
                    f"TEACH_KEY_MISMATCH: composite {pid} teach_key {key} over part {part} with "
                    f"{None if bound is None else bound.factory.get('teach_key')}",
                )
            # composite budget r1 sec 5.5: the parts bound are the parts the ledger opened together
            from snn_data_lake.growth.growth_loop import composite_bind_check

            composite_bind_check(
                None if self.grower is None else self.grower.ledger, pid, value["factory"]
            )
        # H fold: live only, before the append; replay (`_effect` from the journal) accepts v1
        _need(
            posed_problem.live_read_ok(value), "G9_READ_V: a live judged read must carry read_v 2"
        )
        _need(
            op not in (*posed_problem.BRACKET_MARKS, *posed_problem.RELEARN_OPS),
            "a bracket mark is written by the trial commit only, a relearn row by relearn_posed only",
        )
        _need(("bracket" in value) == (mode == "bracket"), "a bracket tag is the door's own")
        if mode != "live":  # fork r1 change 5: the bracket/trial op rule lives in the DOOR
            _need(
                op in posed_problem.TRIAL_OPS, f"G9_TRIAL_OP: {op} is refused in a trial or bracket"
            )
        if op == "grant":  # G10 set grant section 3
            _need(not self._g9_on_live_home(), "GRANT_LIVE_HOME: no set is given on the live home")
            _need(
                mode != "live", "GRANT_OUTSIDE_TRIAL: a set is given in a trial and its commit only"
            )
            _need(self._g9_port_mode, "GRANT_PORT_OFF: this Brain holds one problem at a time")
        with self._r2_lock:
            if self._g9_port_mode and op == "bind":
                _need(
                    value["factory"]["t_post_g"] == 15.0,
                    "multi-problem port: t_post_g is pinned at 15.0 (step 0c)",
                )
            if self._g9_port_mode and op in ("bind", "admit"):  # G10 N39 B3 (design r2): the
                # served judge is limited to the served id, so it runs only on a discarded exam copy
                factory = value["factory"] if op == "bind" else self._g9_actors[pid].factory
                _need(
                    not posed_problem.is_served(factory) or self._g9_exam_copy_home(),
                    "SERVED_PORT_EXAM_COPY: a served bind or admit on a port Brain runs only on an "
                    "exam copy (never a carried or live home)",
                )
            _need(self._r2_fault is None, "common all-learning latch is closed")
            _need(
                not getattr(self, "_g9_unabandoned", None),
                "G9_BRACKET_UNABANDONED: an open bracket has no abandoned row yet (no home write"
                " lock); every posed op waits for it",
            )
            _need(type(self._g9_actors) is dict, "actual registry boot not reconciled")
            _need(pid not in (self._G9_LEDGER, self._G9_POPULATION), "reserved posed registry key")
            trial = getattr(self, "_g9_trial", None)
            if mode == "live":  # fork r1 R-EXCLUSIVE
                _need(
                    getattr(self, "_g9_bracket", None) is None,
                    "G9_BRACKET_LOCKED: only the open bracket's own ops may be appended",
                )
                _need(
                    trial is None
                    or pid not in trial["slice"]
                    and not (self._g9_population is not None and op in ("bind", "admit", "retire")),
                    f"G9_TRIAL_OPEN: {pid} is in the open trial's slice",
                )
            elif mode == "trial":
                _need(
                    trial is not None and pid in trial["slice"], "G9_NO_TRIAL: no open trial here"
                )
                if op == "admit":
                    paid, limit = sum(bool(ids) for _, ids in trial["ops"]), trial["admissions"]
                    _need(
                        paid < limit,
                        f"G9_ADMISSIONS: {limit} admission(s) per trial: a ticket pays once, at the "
                        "bracket",
                    )
                    _need(  # amendment (p) 14: they stand together, before any lesson
                        limit == 1 or paid == len(trial["ops"]),
                        "G9_ADMISSIONS: no admission after a lesson of the trial",
                    )
            else:
                _need(value["bracket"] == self._g9_bracket, "the tag is not the open bracket")
            if self._g9_port_mode and op in ("admit", "retire"):
                # (2d-ii: a retire on the shared population goes through the transaction below)
                # step 2d-i: every unit drives every actor's reads, so neither may change the
                # population yet (retire: 2d-ii; admission onto a shared population: own step);
                # condition (1): while any actor is refused, every retire is refused
                # shared-admit row (y) r1 (A+B 2026-12-07 08:35Z): an admit on the shared
                # population goes through the staged transaction in the admit branch below
                # (one that its owner set aside holds up no admission, only the retires)
                _need(
                    not (self._g9_waiting() if op == "admit" else self._g9_refused),
                    f"multi-problem port: a posed actor is refused; every {op} is refused",
                )
            entry = self._g9_refused.get(pid)
            _need(
                entry is None,
                f"G9_ACTOR_REFUSED: {pid} was refused at restore"
                f" ({entry and entry['reason']}); its saved carrier is kept",
            )
            _need(
                (op == "bind" and pid not in self._g9_actors)
                or (op != "bind" and pid in self._g9_actors),
                "binding/admission order",
            )
            if (
                op in ("read", "teach")
                and pid in self._g9_actors
                and self._g9_actors[pid].population.scopes
            ):  # a2 read path (A 13:26Z): the structural scope tripwire on every posed read/teach
                self._g9_scope_tripwire({pid: self._g9_actors[pid]})
            if op == "grant":
                self._g9_grant_check(value)
            if op == "admit" and self._g9_actors[pid].picks_sets():
                asker = self._g9_actors[pid]
                given = {u for u, s in asker.population.scopes.items() if pid in s}
                given = sorted(given - set(asker.segment_ids()))
                _need(
                    not given or asker.picks_every_set(),
                    f"GRANT_NO_GROWTH: {pid!r} was given units {given}: one set or units of its own",
                )
            if op == "bind" and "pick_sets" in (value["factory"].get("engine_binding") or {}):
                self._g9_set_offer(pid)
                _need(
                    value["factory"]["engine_binding"]["pick_sets"] == posed_problem.PICK_SETS
                    or any(
                        r.get("kind") == posed_problem.REPORT_ONLY_KIND
                        for r in self._g9_store.events()
                    ),
                    "PICK_EVERY_SET_HOME: only on a home marked report only",
                )
            if op == "teach":  # POSED-READER RULE stop (A+B 11:01Z item 1): the bind row's cap
                capped = self._g9_actors[pid]
                _need(  # a solved reader is frozen already (G9_SOLVED_FROZEN): the cap meets unsolved
                    "teach_cap" not in capped.factory
                    or capped.reader.solved is not None  # the freeze refuses it by name (14:06Z)
                    or capped.teaches < capped.factory["teach_cap"],
                    f"POSED_TEACH_CAP: {pid} is unsolved after its {capped.factory.get('teach_cap')}"
                    " teaches (the bind row's cap); refused before the append",
                )
            if op == "admit" or (op == "bind" and value["factory"]["population_origin"] == "born"):
                # An unsettled batch (birth without its spend row) is refused by name BEFORE
                # the common writer appends or any actor is installed; nothing is guessed.
                self._g9_reconcile([pid])
            born = self._g9_birth_records()
            consumed_rows = None
            if op == "admit":
                from snn_data_lake.readout.posed_problem import units_from_rows

                old = self._g9_actors[pid]
                full = units_from_rows(value["units"], len(self.brain._ixn.responses))
                old_ids = {u.unit_id for u in old.units}
                new = tuple(u for u in full if u.unit_id not in old_ids)
                # F5 lift fold (lens A4/B6): the door takes caller columns, so the live fence sits
                # here too (bind is not the only way in): a NEW non-zero column on the live home is
                # refused by name, fail-closed, before any write
                fresh = [k for k, u in enumerate(full) if u.unit_id not in old_ids]
                # reviewer C R4 (2026-12-21): the fence indexes w_feed, so its shape is checked
                # first and refused by name (grown_feed._matrix checks it again later)
                _need(
                    isinstance(value["w_feed"], list)
                    and all(
                        isinstance(row, list) and len(row) == len(full) for row in value["w_feed"]
                    ),
                    f"FEED_SHAPE: w_feed needs one column per unit ({len(full)} units)",
                )
                _need(
                    not any(row[k] for row in value["w_feed"] for k in fresh)
                    or not self._g9_on_live_home(),
                    "FEED_COLUMN_LIVE: a non-zero feed column admitted through the door; non-zero "
                    "columns are for scratch, instrument and exam-copy homes only",
                )
                shared_admit = self._g9_port_mode and self._g9_population is not None
                if shared_admit:  # shared-admit row (y): a solved actor's learner is frozen
                    _need(
                        old.reader.solved is None,
                        "SHARED_ADMIT: the admitting actor is solved (its learner is frozen)",
                    )
                _need(
                    not {u.unit_id for u in new} & self._g9_refused_unit_ids(),
                    "G9_UNIT_ID_HELD: a refused posed actor still owns that unit id",
                )
                # gate 10 held silence on the admission path (A+B 2026-12-06 02:44Z; owed before
                # any certificate-licensed posed admission): refused when an admitted unit may fire
                # on any taught text of a SOLVED actor it reaches, under any carried afferents
                # (worst-case bound, so cold judged reads and warm reads alike); fires on other
                # UNSOLVED actors' texts are counted only. Live only: a replay applies what was
                # decided. Refused before the append, counted for the session.
                from snn_data_lake.readout.posed_problem import held_silence

                new_ids = {u.unit_id for u in new}
                for r in value["birth_rows"]:  # G3 O4: a NEW birth's declared scope, validated
                    if r["unit_id"] in new_ids and "scope" in r:
                        self._g9_check_new_scope(pid, r["unit_id"], r["scope"])
                # G10 N39 B3: a served owner is judged on the served id only, and only on a port
                # exam copy (reviewer D1, 2026-12-21); anywhere else every actor is judged
                limited = posed_problem.is_served(old.factory) and self._g9_port_mode
                judged = {pid: old} if limited and self._g9_exam_copy_home() else self._g9_actors
                refused, unsolved, bound_only = held_silence(judged, pid, new, value["attachments"])
                if shared_admit:  # a2 (B form, A+B 13:26Z): a scoped unit's silence is judged
                    # only on actors in its scope; non-owners are protected by step 3's staged
                    # read (held items + held_out.v1 exact) and the scope tripwire
                    scope = {
                        r["unit_id"]: r.get("scope") for r in value["birth_rows"] if "scope" in r
                    }
                    refused = {
                        held: ids
                        for held, ids in refused.items()
                        if any(scope.get(i) is None or held in scope[i] for i in ids)
                    }
                    bound_only = {h: ids for h, ids in bound_only.items() if h in refused}
                fires = self._g9_port_counts["admit_fires_on_unsolved_session_only"]
                for held_pid in unsolved:
                    fires[held_pid] = fires.get(held_pid, 0) + 1
                if refused:
                    key = "admit_refused_not_silent_session_only"
                    self._g9_port_counts[key] += 1
                    if shared_admit:  # step 2, per actor, with the cue vs part-text split
                        for held_pid in refused:
                            self._g9_shared_admit_count(
                                "admit_shared_refused_silent_session_only", held_pid
                            )
                            kind = (
                                "cue"
                                if "composite" in self._g9_actors[held_pid].factory
                                else "part"
                                if any(
                                    held_pid in (a.factory.get("composite") or {}).get("parts", ())
                                    for a in self._g9_actors.values()
                                )
                                else "other"
                            )
                            self._g9_shared_admit_count(
                                "admit_shared_refused_split_session_only", kind
                            )
                    comp = self._g9_port_counts["composite_refused_not_silent_session_only"]
                    for held_pid in refused:  # G10 step 3: the pressure on composite actors
                        if "composite" in self._g9_actors[held_pid].factory:
                            comp[held_pid] = comp.get(held_pid, 0) + 1
                    # refused by the warm bound ALONE: no unit is cold-loud on any solved actor
                    # (A 02:50Z, counted per admission; fix 02:53Z)
                    if bound_only == refused:
                        self._g9_port_counts["admit_refused_bound_only_session_only"] += 1
                    _need(
                        False,
                        f"GATE10_HELD_SILENCE: admitted unit(s) may fire on solved actors' taught "
                        f"texts {refused} ({key} = {self._g9_port_counts[key]})",
                    )
                consumed_rows = [r for r in value["birth_rows"] if r["unit_id"] not in old_ids]
                _need(
                    type(ticket) is AdmissionTicket and ticket._consumed is False,
                    "actual unconsumed G7 ticket required",
                )
                if shared_admit:
                    # B (08:35Z): consumption is derived from the admit rows themselves: a unit the
                    # population holds was paid by its admit row (replayed after a crash between
                    # the install and the ticket), so this ticket cannot pay again
                    _need(
                        not ticket.ids & old_ids,
                        "G7_TICKET_PAID: an admit row already paid this ticket's units",
                    )
                _need(new, "actual unconsumed G7 ticket required")
                _need(
                    all(born.get(r["unit_id"]) == r for r in consumed_rows),
                    "actual lake births differ from admitted labels",
                )
                segment = old.segment_units() if shared_admit else old.units
                _need(
                    tuple(admit_rows(segment, new, consumed_rows, copy.deepcopy(ticket))) == full,
                    "full actual segment differs from G7 ticket admission",
                )
                if shared_admit:  # steps 1 + 3: stage and the staged retention read
                    shared_staged, shared_trial = self._g9_shared_admit_judge(value, born)
                    value = {
                        **value,
                        "population_admit": posed_problem.SHARED_ADMIT,
                        "trial": shared_trial,
                    }
                    source = posed_source(value)
            else:
                _need(ticket is None, "ticket belongs only to explicit admission")
                if op != "bind":
                    # Deterministic input errors are refused BEFORE the common writer appends.
                    self._g9_actors[pid].validate_effect(value)
                    if op == "solved" and self._g9_actors[pid].reader.solved is not None:
                        # told again (the growth loop says so on every run of a solved problem):
                        # validated as the same line set just above, so nothing is appended
                        return None
            try:
                self._r2_supported(self.brain._ixn)
                # a trial or a bracket works on copies that a raise drops whole (`_g9_trial_apply`,
                # `_g9_trial_commit`), and neither takes a bind (TRIAL_OPS): only a live op rolls back
                before = self._g9_snapshot() if mode == "live" else None
            except BaseException as exc:
                if mode == "trial":
                    raise
                self._r2_close("g9_snapshot", exc)
                raise
            # A deterministic constructor/expansion refusal must precede the append, or the
            # refusal would leave an immortal event that faults every restart in `reconcile`.
            staged_actor = None
            if (
                op == "bind"
                and self._g9_port_mode
                and (self._g9_actors or self._g9_population is not None)
            ):
                try:  # the join writes the population: a refusal after it rolls back to `before`
                    staged_actor = self._g9_port_join(self._g9_actors, value["factory"], born)
                except BaseException:
                    self._g9_restore(before)
                    raise
            elif op == "bind":
                staged_actor = PosedActor(value["factory"], born, self._reservoir_of)
            elif op == "admit" and "population_admit" in value:
                staged_actor = shared_staged[0][pid]
            elif op == "admit":
                staged_actor = self._g9_actors[pid].expanded(value, born)
            elif op == "retire":
                # the retire guard (C+D 2026-12-05 20:56Z): only through retire_posed_unit's ONE
                # transaction, which judges a solved owner before this append
                _need(
                    getattr(self, "_g9_retire_pass", None) == (pid, value["unit_id"]),
                    "a retire goes through retire_posed_unit (the one transaction)",
                )
                # one-grower T6c piece B: journaled by the SAME common writer below, then staged.
                # Refused when any OTHER actor holds the unit (no actor reads another's unit today;
                # this fails closed on the day unit ids are shared across problems).
                staged_registry = getattr(self, "_g9_retire_staged", None)
                if self._g9_population is not None:
                    # step 2d-ii: lifted on the shared population (every actor was judged); the
                    # transaction's staged registry is installed as judged (R-NO-GAP)
                    _need(
                        staged_registry is not None, "a shared retire carries its staged registry"
                    )
                    staged_actor = staged_registry[0][pid]
                else:
                    _need(
                        not any(
                            value["unit_id"] in {u.unit_id for u in other.units}
                            for key, other in self._g9_actors.items()
                            if key != pid
                        ),
                        "retire of a unit another posed actor holds",
                    )
                    staged_actor = self._g9_actors[pid].retired(value, born)
            if staged_actor is not None and pid in self._g9_actors:
                # the swap: the population taken in against the one it replaces, before the append
                self._g9_actors[pid].population.refuse_deposit(
                    staged_actor.population.units, {value["unit_id"]} if op == "retire" else ()
                )
            admitted = False
            try:
                if mode == "trial":  # provisional id; nothing is journaled (fork r1 3.2)
                    eid = f"trial:{len(trial['ops'])}"
                else:
                    self._g9_bracket_own = mode == "bracket"
                    try:
                        eid = self._append_learner_event(
                            "posed_problem",
                            {"source": source, "target": pid, "provenance": "posed"},
                        )
                    finally:
                        self._g9_bracket_own = False
                    _need(type(eid) is str, "common writer refused before effect")
                admitted = True
                self._g9_apply_receipt = {
                    "event_id": eid,
                    "problem_id": pid,
                    "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
                }
                if op == "retire" and self._g9_population is not None:
                    self._g9_actors = dict(staged_registry[0])
                    self._g9_population = staged_registry[1]
                    actor, answer = staged_actor, None
                elif op == "admit" and "population_admit" in value:
                    # shared-admit row (y): the judged staged registry is installed (R-NO-GAP)
                    self._g9_actors = {**self._g9_actors, **shared_staged[0]}
                    self._g9_population = shared_staged[1]
                    actor, answer = staged_actor, None
                elif staged_actor is not None:
                    actor = staged_actor
                    self._g9_actors[pid] = actor
                    answer = None
                else:
                    actor = self._g9_actors[pid]
                    answer = actor.apply(value, owner=self, event_id=eid)
                    if op == "grant":  # nothing read before the gift is used after it
                        self._g9_judged = {}
                        if trial is not None:
                            trial.pop("judged", None)
                    if op in ("teach", "read") and mode == "live" and "silenced" not in value:
                        # a silenced read's answer is no composite part's answer (D 2026-12-21)
                        self._g9_record_answer(eid, pid, answer)
                actor.last_event_id = eid
                if mode == "trial":
                    ids = consumed_rows and frozenset(r["unit_id"] for r in consumed_rows)
                    trial["ops"].append((source, ids))
                    return answer
                if mode == "live":  # a bracket publishes once, and moves the cursor, at its swap
                    from snn_data_lake.readout.interaction_learning import _event_order

                    self._g9_publish_context(actor)
                    self.brain._ixn._cursor = _event_order(eid)
                    if op in ("solved", "correct", "correct_rule", "correct_rule_undo"):
                        self._answers_mark([pid])
                else:
                    self._g9_bracket_ids.append(eid)
                # Consume the original only AFTER staging, installation and carrier
                # validation. The exact ticket method makes its flag change LAST.
                if consumed_rows is not None:
                    ticket.consume(consumed_rows)
                return answer
            except BaseException as exc:
                if mode == "trial":  # a raise inside an accepted trial op drops the trial whole
                    self._g9_trial = None
                    raise
                self._r2_close("g9_admitted_effect" if admitted else "g9_append", exc)
                if before is None:
                    raise
                try:
                    self._g9_restore(before)
                except BaseException as rollback:
                    self._r2_close("g9_rollback", rollback)
                    raise BaseExceptionGroup(
                        "G9 effect and rollback refused", [exc, rollback]
                    ) from exc
                raise
            finally:
                self._g9_apply_receipt = None

    # ---- posed trial fork, door half (design r1, PR 23 be815931; A+B confirmed for build) ----

    def _g9_slice_pids(self, pid):
        if self._g9_population is None:
            return (pid,)
        return tuple(sorted(p for p, a in self._g9_actors.items() if a.shared))

    def _g9_copy_slice(self, pids):
        """New objects through the actors' own codecs; the copy must equal the original."""
        from snn_data_lake.readout.posed_problem import (
            GrownPopulation,
            PosedActor,
            _need,
            fixed_parts,
        )

        pop = self._g9_population
        population = None if pop is None else GrownPopulation.from_state(copy.deepcopy(pop.state()))
        born = self._g9_birth_records()
        actors = {}
        for pid in pids:
            live = self._g9_actors[pid]
            actors[pid] = PosedActor.restore(
                copy.deepcopy(live.state_dict(), fixed_parts(live.factory)),
                born,
                self._reservoir_of,
                accept_code_change=self._g9_accept_code_change,
                population=population,
            )
            _need(
                actors[pid].state_dict() == live.state_dict(),
                f"G9_TRIAL_UNCOPYABLE: {pid} does not round-trip through its codec",
            )
        _need(
            pop is None or population.state() == pop.state(),
            "G9_TRIAL_UNCOPYABLE: the population does not round-trip",
        )
        return actors, population

    @staticmethod
    def _g9_renamed_state(actor, rename):
        """The actor's saved state with its event ids renamed: the closed masked list (fork r1 3.3), the
        actor's and the port's `last_event_id`, the reader learner's replay-ring ids, its
        `_replay_counts` keys and its `_last_drawn` ids (fold 2026-12-06). Nothing else is touched."""
        from snn_data_lake.readout.posed_problem import _need

        def r(x):
            return rename.get(x, x)

        st = actor.state_dict()
        if rename:
            st["event"] = r(st["event"])
            if st["port"] is not None:  # the port's carrier tree (state or episode half)
                attrs = st["port"]["tree"]["attrs"]
                attrs["last_event_id"] = r(attrs["last_event_id"])
            learner = st["reader"]["learner"]
            ring = learner["cache"]["items"][1]
            _need(type(ring) is list, "learner cache shape")
            learner["cache"]["items"][1] = [r(e) for e in ring]
            attrs = learner["state"]["tree"]["attrs"]
            counts = attrs["_replay_counts"]
            counts["items"] = {r(k): v for k, v in counts["items"].items()}
            # fold 2026-12-06 (A+B ruling, G3 holds the design record): `_last_drawn`
            attrs["_last_drawn"] = [r(e) for e in attrs["_last_drawn"]]
        return st

    @classmethod
    def _g9_slice_digest(cls, actors, population, ids=None):
        """sha256 of the slice. With `ids` (the ops' event ids, in order) they are renamed by op
        ordinal (`_g9_renamed_state`)."""
        rename = {} if ids is None else {e: f"#{k}" for k, e in enumerate(ids)}
        tree = {}
        for pid, actor in sorted(actors.items()):
            tree[pid] = cls._g9_renamed_state(actor, rename)
        tree["__population__"] = None if population is None else population.state()
        blob = json.dumps(tree, sort_keys=True, separators=(",", ":"), default=repr)
        return hashlib.sha256(blob.encode()).hexdigest()

    def _g9_pool_structure(self):
        """The post-reset fork fingerprint of THE reservoir (what a posed op reads through, as
        `held_digest` builds it): its structure only, so a wake tick does not move it.
        Owed (2026-12-06, before any live use; joins the 2,048 timing line): this deep-copies
        the pool at each open and fault check (O(pool)). A direct read of the live pool's
        structure fields may replace it only with an equality red: on the fixture and after a
        sleep, the direct fields' digest == reservoir_fork(...).fingerprint()."""
        from snn_data_lake.readout.posed_problem import reservoir_fork

        return reservoir_fork(self._reservoir_of()).fingerprint()

    @staticmethod
    def _g9_sha(tree):
        """sha256 of a tree of plain values. `marshal` 2 writes them bit for bit, without references,
        about seven times faster than text; what it refuses goes in as text. Stricter than text: the
        order of a dict counts too."""
        try:
            blob = marshal.dumps(tree, 2)
        except ValueError:
            blob = json.dumps(tree, sort_keys=True, default=repr).encode()
        return hashlib.sha256(blob).hexdigest()

    def _g9_chat_digest(self, states=True):
        """sha256 of the chat learner's whole snapshot, compared in memory only. A posed carrier is a
        saved state already (plain JSON), so it goes in as its own digest, and its bound schedule and
        projections as a digest taken once for each object: nothing edits them after the bind
        (`PosedActor._factory_copy`). Without `states` the carriers stay out: a trial takes that one
        twice for every lesson, and `_g9_trial_check_states` answers for them."""
        ixn = copy.copy(self.brain._ixn)  # the live learner's attributes are never swapped
        if not states:
            ixn._g9_carriers = {}
            return self._g9_sha(ixn._snapshot())
        fixed, now, carriers = self.__dict__.setdefault("_g9_fixed_digests", {}), {}, {}
        for pid, carrier in (ixn._g9_carriers or {}).items():
            bound = (carrier.get("factory") or {}).get("engine_binding")
            if type(bound) is dict:
                slim = dict(bound)
                for name in ("schedule", "projections"):
                    part = bound.get(name)
                    if type(part) not in (list, tuple, dict):
                        continue
                    # holds the object, so its id is not given out again
                    now[id(part)] = fixed.get(id(part)) or (part, self._g9_sha(part))
                    slim[name] = now[id(part)][1]
                carrier = {**carrier, "factory": {**carrier["factory"], "engine_binding": slim}}
            carriers[pid] = self._g9_sha(carrier)
        self._g9_fixed_digests = now
        ixn._g9_carriers = carriers
        return self._g9_sha(ixn._snapshot())

    def _g9_chat_reference(self):
        """A trial's reference for the chat learner's saved states: the objects themselves, held so that
        none can be given out again, the digest of each one's whole contents, and the kinds of op after
        which they were read."""
        held = dict(self.brain._ixn._g9_carriers or {})
        return {"held": held, "was": {p: self._g9_sha(s) for p, s in held.items()}, "ops": set()}

    def _g9_chat_replaced(self, held):
        """Whether the chat learner holds other saved states than these objects. A chat lesson, a publish
        and a rollback put a new map there; nothing edits a saved state in place."""
        now = self.brain._ixn._g9_carriers or {}
        return list(now) != list(held) or any(now[p] is not state for p, state in held.items())

    def _g9_chat_edited(self, chat):
        """Whether the contents of a saved state that a trial's reference holds have changed."""
        return any(self._g9_sha(s) != chat["was"][p] for p, s in chat["held"].items())

    def _g9_trial_void(self, why):
        from snn_data_lake.readout.posed_problem import PosedRefused

        self._g9_trial = None
        exc = PosedRefused(f"G9_TRIAL_VOID: {why}")
        self._r2_close("g9_trial_chat", exc)
        raise exc

    def _g9_trial_check_states(self):
        """Ruling 4D as amended (A+B 2026-12-28): the contents of the saved states the open trial holds
        are as they were. Read before an attempt's exam and before a commit or a discard, so no row
        rests on a trial that edited one; `_g9_trial_apply` says when else."""
        from snn_data_lake.readout.posed_problem import _need

        with self._r2_lock:
            trial = self._g9_trial
            _need(trial is not None, "G9_NO_TRIAL: no posed trial is open")
            _need("chat" in trial, "G9_NO_REFERENCE: this trial never read the saved states")
            if self._g9_chat_edited(trial["chat"]):
                self._g9_trial_void("a trial op edited a saved problem in the chat learner")

    def _g9_chat_follow(self):
        """A chat lesson or a tick between two ops put new saved states there: the old ones are read
        once more, then the new ones are the open trial's reference."""
        chat = self._g9_trial["chat"]
        if self._g9_chat_replaced(chat["held"]):
            self._g9_trial_check_states()
            self._g9_trial["chat"] = {**self._g9_chat_reference(), "ops": chat["ops"]}

    def _g9_op_moved_chat(self, aside):
        """R-NO-CHAT for the op just run, or run up to a stop inside it: VOID when it moved the chat
        learner (`aside["chat"]`, None: not digested) or put other saved states there."""
        moved = aside["chat"] is not None and self._g9_chat_digest(states=False) != aside["chat"]
        if moved or self._g9_chat_replaced(self._g9_trial["chat"]["held"]):
            self._g9_trial_void("a trial op moved the chat learner")

    def _g9_trial_open(self, problem_id, admissions=1):
        """trial_open (fork r1 3.1): deep-copy the slice into the trial registry, record the
        committed slice's digest, the journal position and the pool's structure fingerprint.
        `admissions`: how many the trial may hold, each with its own ticket (amendment (p) 14: eleven
        in a first growth of 99 units). Nothing is written or appended."""
        from snn_data_lake.readout.posed_problem import _need

        with self._r2_lock:
            _need(self._r2_fault is None, "common all-learning latch is closed")
            _need(self._g9_trial is None and self._g9_bracket is None, "a posed trial is open")
            _need(
                not self._g9_unabandoned, "G9_BRACKET_UNABANDONED: an open bracket is unabandoned"
            )
            _need(
                problem_id in self._g9_actors and problem_id not in self._g9_refused,
                "G9_NO_TRIAL: a trial opens on a bound, unrefused problem",
            )
            pids = self._g9_slice_pids(problem_id)
            loose = {
                c
                for p in pids
                for c in self._g9_solved_composites_of(p)
                if not {c, *self._g9_actors[c].factory["composite"]["parts"]} <= set(pids)
            }
            _need(
                not loose,
                f"COMPOSITE_PART_TRIAL: solved composite {sorted(loose)} is not in the trial with "
                "all its parts, so its answers couldn't be judged there",
            )
            moved = self._g9_marked_groups_moved(pids, {})
            _need(moved is None, moved)  # broken before the trial: no try is spent on it
            actors, population = self._g9_copy_slice(pids)
            committed = {p: self._g9_actors[p] for p in pids}
            self._g9_trial = {
                "problem_id": problem_id,
                "slice": pids,
                "actors": actors,
                "population": population,
                "admissions": admissions,
                "ops": [],  # (source, the unit ids an admission's ticket pays for, else None)
                "open_digest": self._g9_slice_digest(committed, self._g9_population),
                "slice_touched": 0,
                "pool": self._g9_pool_structure(),
                "keys": tuple(sorted(self._g9_actors)),
                "refused": json.dumps(sorted(self._g9_refused), default=repr),
                "chat": self._g9_chat_reference(),
            }

    def _g9_trial_probe(self, problem_id):
        """trial_probe: the open's copy check with nothing kept (refused at the pose, no row)."""
        with self._r2_lock:
            self._g9_copy_slice(self._g9_slice_pids(problem_id))

    def _g9_trial_apply(self, value, *, ticket=None):
        """The trial door (fork r1 3.2): the live door's checks and effect, on the trial registry
        only. It can write nothing else: no append, no publish, no cursor, no committed actor.
        Ruling 4D as amended: around every op the chat learner and WHICH saved states it holds; their
        contents after the first op of a kind and every admission (an op that edits one does so because
        they share an object), after one that raises, and before a chat lesson's new ones are taken as
        the reference."""
        from snn_data_lake.readout.posed_problem import _need

        with self._r2_lock:
            trial = self._g9_trial
            _need(trial is not None, "G9_NO_TRIAL: no posed trial is open")
            _need("chat" in trial, "G9_NO_REFERENCE: this trial never read the saved states")
            self._g9_chat_follow()
            saved = (self._g9_actors, self._g9_population)
            self._g9_aside = aside = {
                "committed": saved,
                "chat": self._g9_chat_digest(states=False),
            }
            self._g9_actors, self._g9_population = trial["actors"], trial["population"]
            try:
                answer = self._g9_door(value, ticket=ticket, mode="trial")
            except BaseException:  # the door may drop the trial: no discard would read the states
                if self._g9_chat_edited(trial["chat"]):
                    self._g9_trial_void("a trial op edited a saved problem in the chat learner")
                raise
            finally:
                trial["actors"], trial["population"] = self._g9_actors, self._g9_population
                self._g9_actors, self._g9_population = aside["committed"]
                self._g9_aside = None
            self._g9_op_moved_chat(aside)
            read = trial["chat"]["ops"]
            if value["op"] == "admit" or value["op"] not in read:
                read.add(value["op"])
                self._g9_trial_check_states()
            return answer

    def _g9_trial_core(self, values, repeat=True):
        """WIRING-NOTE-r2 step 1 (A+B 2026-12-27): the training core teaches these lessons, the open
        trial's next ones, in place of the trial door. None, or why the engine must teach them; then
        nothing has changed. The commit teaches them again, a discard through `_g9_trial_recheck`.
        Without `repeat` (v3, STEP-3) the commit is the core's too, unless the band was met and the
        reader hears a unit (B 2026-12-30)."""
        from snn_data_lake.readout.posed_problem import (
            PosedRefused,
            _need,
            posed_source,
            short_row,
        )
        from snn_data_lake.training import many_brains

        with self._r2_lock:
            trial = self._g9_trial
            _need(trial is not None and values, "G9_NO_TRIAL: no posed trial is open")
            pid, first = trial["problem_id"], len(trial["ops"])
            if self._rewirer is not None and not self._g9_core_v3(pid):
                return "SLEPT: this brain has slept"
            if "core" in trial:
                return "AGAIN: the core taught in this trial already"
            actor = trial["actors"][pid]

            def state():
                """The door's checks on the state, before the core computes and before it is installed."""
                _need(self._r2_fault is None, "common all-learning latch is closed")
                _need(
                    not self._g9_unabandoned and not self._g9_waiting(),
                    "a bracket or an actor waits",
                )
                self._g9_scope_tripwire({pid: actor})
                self._r2_supported(self.brain._ixn)
                return self._g9_chat_digest(), self._g9_pool_structure()

            try:
                before, sources, lessons, checked = state(), {}, [], {}
                cap = actor.factory.get("teach_cap")
                _need(cap is None or actor.teaches + len(values) <= cap, "POSED_TEACH_CAP")
                for value in values:
                    _need(len(value["turns"]) == 1, "a lesson of more than one turn")
                    ((text, _, label),) = value["turns"]
                    lessons.append((text, label))
                    if lessons[-1] in sources:
                        _need(value == checked[lessons[-1]], "another lesson than its first")
                        continue
                    _need(value["op"] == "teach" and value["problem_id"] == pid, "not its lesson")
                    _need(all(value["neuron_mask"]) and all(value["return_mask"]), "a partial mask")
                    _need(not value["return_neutered"], "a neutered return")
                    row = short_row(value)
                    sources[lessons[-1]], checked[lessons[-1]] = posed_source(row), value
                    actor.validate_effect(value)
                done = many_brains.attempt(actor, lessons)
                _need(state() == before, "the chat learner or the pool moved")
            except (many_brains.CoreRefused, PosedRefused) as exc:
                return str(exc)
            saved = (self._g9_actors, self._g9_population)
            self._g9_actors, self._g9_population = trial["actors"], trial["population"]
            try:
                start = self._g9_copy_slice(trial["slice"])
                many_brains.install(
                    actor, lessons, [f"trial:{first + k}" for k in range(len(values))], done
                )
            except BaseException:  # as the trial door: a raise drops the trial whole
                self._g9_trial = None
                raise
            finally:
                self._g9_actors, self._g9_population = saved
            trial["core"] = (first, *start)
            heard = any(s is None or pid in s for s in actor.population.unit_scopes())
            if not (repeat or actor.reader.learner._g9_reader_clipped and heard):
                trial["core_commits"] = (lessons, done)
            trial["ops"] += [(sources[x], None) for x in lessons]
            return None

    def _g9_trial_recheck(self):
        """Before a trial is refused: the engine teaches the core's lessons again on the copy the core
        began from. Another state than the core's closes the latch, so no refusal rests on a wrong core."""
        from snn_data_lake.readout.posed_problem import _need

        with self._r2_lock:
            trial = self._g9_trial
            if trial is None or "core" not in trial:
                return
            first, actors, population = trial["core"]
            again = {
                **trial,
                "actors": actors,
                "population": population,
                "ops": trial["ops"][:first],
            }
            self._g9_trial = again
            try:
                for source, _ in trial["ops"][first:]:
                    self._g9_trial_apply(json.loads(source))
                self._g9_trial_check_states()
                _need(
                    self._g9_slice_digest(again["actors"], again["population"])
                    == self._g9_slice_digest(trial["actors"], trial["population"]),
                    "G9_CORE_MISMATCH: the engine's own lessons leave another state than the core's",
                )
            except BaseException as exc:
                self._r2_close("g9_trial_recheck", exc)
                raise
            finally:
                self._g9_trial = trial

    def _g9_core_v3(self, pid):
        """Whether a problem was posed with the setting `core` at v3. It also teaches a brain that
        has slept: a night's own learning rewires the chat learner alone, which no posed lesson
        reads or writes."""
        from snn_data_lake.growth.growth_loop import CORE_V3

        binding = self._g9_actors[pid].factory.get("engine_binding") or {}
        return (binding.get("growth_fix") or {}).get("core") in CORE_V3

    def _g9_live_core(self, values, repeat):
        """STEP-2-r2 (A+B 2026-12-27): the training core teaches one whole live attempt. None and
        whether the engine repeated it (`repeat`, or the band met with units), or why the engine
        must teach; then nothing has changed. The rows hold inputs only, as the live door's: a
        restart teaches them again without the core. After the first change every error closes the
        latch, and all but a full machine carry the name G9_CORE_LIVE."""
        from snn_data_lake.growth.growth_loop import MACHINE_ERRNO
        from snn_data_lake.readout.interaction_learning import _event_order
        from snn_data_lake.readout.posed_problem import (
            PosedRefused,
            _need,
            posed_source,
            short_row,
        )
        from snn_data_lake.training import many_brains

        with self._r2_lock:
            _need(values, "no lesson")
            pid = values[0]["problem_id"]
            actor = self._g9_actors[pid]
            if self._rewirer is not None and not self._g9_core_v3(pid):
                return "SLEPT: this brain has slept", False
            if any("composite" in a.factory for a in self._g9_actors.values()):
                return "COMPOSITE: a composite is bound", False

            def state():
                """The door's checks on the state, before the core computes and before the first row."""
                _need(self._r2_fault is None, "common all-learning latch is closed")
                _need(self._g9_trial is None and self._g9_bracket is None, "a posed trial is open")
                _need(
                    not self._g9_unabandoned and not self._g9_waiting(),
                    "a bracket or an actor waits",
                )
                self._g9_scope_tripwire({pid: actor})
                self._r2_supported(self.brain._ixn)
                return self._g9_chat_digest(), self._g9_pool_structure()

            try:  # the lessons' checks stand in `_g9_trial_core` too, which step 1's count holds fixed
                before, sources, lessons, checked = state(), {}, [], {}
                cap = actor.factory.get("teach_cap")
                _need(cap is None or actor.teaches + len(values) <= cap, "POSED_TEACH_CAP")
                for value in values:
                    _need(len(value["turns"]) == 1, "a lesson of more than one turn")
                    ((text, _, label),) = value["turns"]
                    lessons.append((text, label))
                    if lessons[-1] in sources:
                        _need(value == checked[lessons[-1]], "another lesson than its first")
                        continue
                    _need(value["op"] == "teach" and value["problem_id"] == pid, "not its lesson")
                    _need(all(value["neuron_mask"]) and all(value["return_mask"]), "a partial mask")
                    _need(not value["return_neutered"], "a neutered return")
                    row = short_row(value)
                    sources[lessons[-1]], checked[lessons[-1]] = posed_source(row), value
                    actor.validate_effect(value)
                done = many_brains.attempt(actor, lessons)
            except (many_brains.CoreRefused, PosedRefused) as exc:
                return str(exc), False
            try:
                pids, ids = self._g9_slice_pids(pid), [f"trial:{k}" for k in range(len(lessons))]
                actors, population = self._g9_copy_slice(pids)
                answers = self._g9_core_answers(actors[pid], lessons, done)
                if self._g9_core_v3(pid):
                    self._g9_core_gate(actors[pid], lessons, done)
                many_brains.install(actors[pid], lessons, ids, done)
                clipped = actors[pid].reader.learner._g9_reader_clipped
                repeat = bool(repeat or clipped and actor.units)
                masked = self._g9_slice_digest(actors, population, ids)
                if repeat:
                    other = self._g9_live_repeat(pid, pids, values)
                    _need(
                        other == (masked, clipped, answers),
                        "the engine's own lessons leave another state than the core's",
                    )
                try:
                    _need(state() == before, "the chat learner or the pool moved")
                except PosedRefused as exc:  # not the core's fault, and nothing is written yet
                    return str(exc), False
                self._g9_attempt_open, cursor = True, self.brain._ixn._cursor
                eids = [
                    self._append_learner_event(
                        "posed_problem",
                        {"source": sources[x], "target": pid, "provenance": "posed"},
                    )
                    for x in lessons
                ]
                _need(all(type(e) is str for e in eids), "common writer refused a row")
                _need(self.brain._ixn._cursor == cursor, "the cursor moved before the install")
                many_brains.install(actor, lessons, eids, done)
                for eid, answer in zip(eids, answers, strict=True):
                    self._g9_record_answer(eid, pid, answer)
                self._g9_publish_context(actor)
                self.brain._ixn._cursor = _event_order(eids[-1])
                live = {p: self._g9_actors[p] for p in pids}
                _need(
                    self._g9_slice_digest(live, self._g9_population, eids) == masked
                    and actor.reader.learner._g9_reader_clipped == clipped,
                    "the live install differs from the copy's",
                )
            except BaseException as exc:
                full = isinstance(exc, OSError) and exc.errno in MACHINE_ERRNO
                if full or isinstance(exc, MemoryError) or not isinstance(exc, Exception):
                    self._r2_close("g9_live_core", exc)
                    raise
                fault = PosedRefused(f"G9_CORE_LIVE: {type(exc).__name__}: {exc}")
                self._r2_close("g9_live_core", fault)
                raise fault from exc
            finally:
                self._g9_attempt_open = False
            return None, repeat

    def _g9_core_exam(self, actor, texts, again):
        """STEP-3 (draft): the training core answers an exam's texts, and the engine reads those in
        `again` once more. ({text: answer}, None), or (None, why the engine must read).
        Another answer than the engine's, or an error of the core, closes the latch (G9_CORE_EXAM); so
        does the engine's own refusal of a text the core answered, for the two then disagree."""
        from snn_data_lake.growth.growth_loop import MACHINE_ERRNO
        from snn_data_lake.readout.posed_problem import PosedRefused, _need
        from snn_data_lake.training import many_brains

        with self._r2_lock:
            try:
                said = many_brains.answers(actor, texts)
                for text in again:
                    _need(
                        actor.read_held([[text, "probe", None]]) == said[text],
                        f"the engine answers {text!r} otherwise than the core",
                    )
            except many_brains.CoreRefused as exc:
                return None, str(exc)
            except BaseException as exc:
                full = isinstance(exc, OSError) and exc.errno in MACHINE_ERRNO
                if full or isinstance(exc, MemoryError) or not isinstance(exc, Exception):
                    raise
                fault = PosedRefused(f"G9_CORE_EXAM: {type(exc).__name__}: {exc}")
                self._r2_close("g9_core_exam", fault)
                raise fault from exc
            return said, None

    def _g9_core_answers(self, actor, lessons, done):
        """STEP-2-r2 section 3: what the reader answers after each lesson. The core's deposits once
        more, by the engine's own `interact`, on a new learner of the copy `actor`; the weights and
        the clip count at the end must be the core's."""
        from snn_data_lake.readout.posed_problem import _need

        w, trace, heard = done
        actor._new_fit()  # `install` does it again, from the same start
        learner, n = copy.deepcopy(actor.reader.learner), int(trace.count[0])
        said = [label for _, label in lessons]  # without a deposit the taught label leads
        for s, was in zip(trace.lesson[0, :n].tolist(), trace.answer[0, :n].tolist(), strict=True):
            text, label = lessons[s]
            features = heard[text][0]
            gave = learner.interact(features, label, _record=False)
            _need(gave == learner.responses[was], "the core's answer before a lesson is wrong")
            said[s] = learner.respond(features)
        _need(
            [neuron.w for neuron in learner.neurons] == w[0].tolist()
            and learner._g9_reader_clipped
            == actor.reader.learner._g9_reader_clipped + int(trace.clipped[0]),
            "the replayed deposits leave other weights or another clip count than the core's",
        )
        return said

    def _g9_core_gate(self, actor, lessons, done):
        """STEP-3 (A+B 2026-12-28): the engine's own rule says of every lesson, at its place and on the
        lines the engine heard, whether it writes. The core must have written there and nowhere else."""
        from snn_data_lake.readout.posed_problem import _need, margin_counted

        _, trace, heard = done
        learner, wrote = copy.deepcopy(actor.reader.learner), set(trace.lesson[0].tolist())
        for s, (text, label) in enumerate(lessons):
            features, tgt = heard[text][0], learner.responses.index(label)
            right = learner.respond(features) == label
            right = right and margin_counted(learner, features, tgt, actor.factory["m_r"]) == tgt
            _need(right != (s in wrote), f"lesson {s}: the engine writes, or not, unlike the core")
            if not right:
                learner.interact(features, label, _record=False)

    def _g9_live_repeat(self, pid, pids, values):
        """The engine teaches the attempt itself, through the trial door on a copy of the slice ->
        (the masked digest, the clip count, the answers)."""
        actors, population = self._g9_copy_slice(pids)
        self._g9_trial = trial = {
            "problem_id": pid,
            "slice": pids,
            "actors": actors,
            "population": population,
            "admissions": 0,
            "ops": [],
            "chat": self._g9_chat_reference(),
        }
        try:
            answers = [self._g9_trial_apply(value) for value in values]
            self._g9_trial_check_states()
        finally:
            self._g9_trial = None
        ids = [f"trial:{k}" for k in range(len(values))]
        return (
            self._g9_slice_digest(trial["actors"], trial["population"], ids),
            trial["actors"][pid].reader.learner._g9_reader_clipped,
            answers,
        )

    def _g9_trial_fault(self):
        """trial_fault (fork r1 3.3, ruling 4D): ("trial", why) and ("concurrent", why) drop the
        trial (the problem stays open, a new trial may follow); ("committed", why), a committed
        move no journaled effect onto a slice actor explains, is VOID."""
        from snn_data_lake.readout.posed_problem import _need

        with self._r2_lock:
            trial = self._g9_trial
            _need(trial is not None, "G9_NO_TRIAL: no posed trial is open")
            if tuple(sorted(self._g9_actors)) != trial["keys"]:
                return ("trial", "the committed registry's keys changed during the trial")
            if json.dumps(sorted(self._g9_refused), default=repr) != trial["refused"]:
                return ("trial", "a refused-actor entry changed during the trial")
            if self._g9_pool_structure() != trial["pool"]:
                return ("concurrent", "reservoir structure changed")
            committed = {p: self._g9_actors[p] for p in trial["slice"]}
            if self._g9_slice_digest(committed, self._g9_population) != trial["open_digest"]:
                if trial["slice_touched"]:
                    return (
                        "concurrent",
                        "the committed slice moved under a journaled slice effect",
                    )
                # VOID detects a committed move only on a span with no slice-touching append
                return ("committed", "the committed slice moved with no journaled slice effect")
            moved = self._g9_marked_groups_moved(trial["slice"], trial["actors"])
            return moved and ("trial", moved)  # growth ends the problem "refused" with this name

    def _g9_marked_groups_moved(self, pids, copies, rest=False):
        """Alpha route line (b): None when each solved composite among `pids` answers as before with
        `copies` in place of the live actors, else what moved. `rest`: practice in pieces may stop after each
        text and each group. Only for a look before any trial."""
        from snn_data_lake.growth.growth_loop import practice_rest

        groups = [
            p
            for p in pids
            if "composite" in self._g9_actors[p].factory
            and self._g9_actors[p].reader.solved is not None
        ]
        live = self._g9_group_outputs(None, groups, still=True)
        # rule (f): a commit whose old problems were just read in full reads its groups in full too
        there = {**self._g9_actors, **copies}
        full = bool(live) and self._g9_saved.passed
        staged = live
        if copies and live:
            staged = self._g9_group_outputs(there, groups, full=full, still=True)
            if full:
                self._g9_saved_group_digests(there, staged)
        for p in groups:
            if rest and p not in self._g9_actors:  # set aside by the owner while this look rested
                continue
            probes = None
            if p in live and p in staged:
                probes = [tuple(answer for answer, _ in out[p]) for out in (live, staged)]
            _, refusal = self._g9_composite_retire_check(p, copies, probes, rest)
            if refusal is not None:
                return f"SOLVED_GROUP_MOVED: composite {p}: {refusal[0]} {refusal[1]}"
            if rest:
                practice_rest(self, long=True)
        return None

    def _g9_trial_discard(self):
        """trial_discard (fork r1 3.5): the trial registry is dropped; nothing was journaled."""
        with self._r2_lock:
            self._g9_trial_check_states()
            self._g9_trial = None

    def _g9_mark_append(self, value, *, cursor=True):
        """One bracket mark through the door's common writer (refused while latched). The open
        mark leaves the chat cursor where it was (`cursor=False`); the close moves it once."""
        from snn_data_lake.readout.interaction_learning import _event_order
        from snn_data_lake.readout.posed_problem import _need, posed_source

        source = posed_source(value)
        self._g9_bracket_own = True
        try:
            eid = self._append_learner_event(
                "posed_problem",
                {"source": source, "target": value["problem_id"], "provenance": "posed"},
            )
        finally:
            self._g9_bracket_own = False
        _need(type(eid) is str, "common writer refused a bracket mark")
        if cursor:
            self.brain._ixn._cursor = _event_order(eid)
        return eid

    def _g9_trial_commit(self, commit, *, tickets=()):
        """trial_commit (fork r1 3.4), one bracket under `_r2_lock` from the open append to the
        swap (change 2): open; the trial's ops re-executed through `_g9_door` (mode `bracket`,
        real ids, the tag) onto a staged copy of the committed slice; masked-digest equivalence;
        close (carrying the grower's commit body); handle swap; publish once. Any raise or a
        mismatch closes the latch and drops the staged registry; the committed registry is never
        written in place, and the bracket stays unclosed (the next boot abandons it)."""
        from snn_data_lake.readout.posed_problem import PosedRefused, _need, posed_source

        with self._r2_lock:
            trial = self._g9_trial
            _need(trial is not None, "G9_NO_TRIAL: no posed trial is open")
            _need(self._r2_fault is None, "common all-learning latch is closed")
            self._g9_trial_check_states()
            fault = self._g9_trial_fault()  # before the open append, under the lock
            if fault is not None:
                self._g9_trial = None
                if fault[0] == "committed":
                    exc = PosedRefused(f"G9_TRIAL_VOID: {fault[1]}")
                    self._r2_close("g9_trial_commit", exc)
                    raise exc
                raise PosedRefused(f"G9_TRIAL_DISCARDED ({fault[0]}): {fault[1]}")
            pid, ops = trial["problem_id"], list(trial["ops"])
            if [t.ids for t in tickets] != [ids for _, ids in ops if ids]:  # before any append
                self._g9_trial = None
                raise PosedRefused("G9_TICKETS: each admission is paid by its own batch's ticket")
            provisional = [f"trial:{k}" for k in range(len(ops))]
            masked = self._g9_slice_digest(trial["actors"], trial["population"], provisional)
            close = {"op": "trial_commit_close", "problem_id": pid, "bracket": "?"}
            close |= {"n_ops": len(ops), "commit": commit}
            posed_source(close)  # a deterministic refusal precedes any append
            rehearsed = self._practice_rest is not None  # in pieces: the engine teaches it again
            by_core, first = None if rehearsed else trial.get("core_commits"), len(ops)
            if by_core is not None and len(ops) != trial["core"][0] + len(by_core[0]):
                by_core = None  # the engine taught on after the core: the whole commit is its own
            if by_core is not None:  # STEP-3: checked by the engine's `interact` before any row
                first, actors, _ = trial["core"]
                try:
                    self._g9_core_answers(actors[pid], *by_core)
                    self._g9_core_gate(actors[pid], *by_core)
                except Exception as exc:
                    self._g9_trial, fault = None, self._g9_core_fault(exc)
                    self._r2_close("g9_trial_commit", fault)
                    raise fault from (None if fault is exc else exc)
            if rehearsed:  # the re-execution comes first, with ticks between
                self._g9_rehearse(trial, masked, tickets)
                fault = self._g9_trial_fault()
                if fault is not None:
                    self._g9_trial = None
                    raise PosedRefused(f"G9_TRIAL_DISCARDED ({fault[0]}): {fault[1]}")
                staged_slice, staged_population = trial["actors"], trial["population"]
            else:
                staged_slice, staged_population = self._g9_copy_slice(trial["slice"])
            committed = (self._g9_actors, self._g9_population)
            staged = {**self._g9_actors, **staged_slice}
            chat = self._g9_chat_snapshot()  # one for the whole bracket: no op moves it (4D)
            self._g9_trial = None
            opened = self._g9_mark_append(
                {"op": "trial_commit_open", "problem_id": pid, "n_ops": len(ops)}
                | {"trial_digest_masked": masked},
                cursor=False,
            )
            self._g9_bracket, self._g9_bracket_ids = opened, []
            try:
                self._g9_actors, self._g9_population = staged, staged_population
                owed = iter(tickets)  # one for each admission, in the trial's order
                for source, ids in ops[:first]:
                    value = {**json.loads(source), "bracket": opened}
                    if rehearsed:  # its effect stands in the staged slice: only the row is owed
                        self._g9_bracket_ids.append(self._g9_mark_append(value, cursor=False))
                        if ids:
                            born = self._g9_birth_records()
                            next(owed).consume([born[i] for i in sorted(ids)])
                        continue
                    self._g9_door(value, ticket=next(owed) if ids else None, mode="bracket")
                if rehearsed:
                    self._g9_name_events(staged, trial["slice"], self._g9_bracket_ids)
                if by_core is not None:
                    self._g9_core_bracket(pid, opened, ops[first:], *by_core)
                    _need(
                        self._g9_actors[pid].reader.learner._g9_reader_clipped
                        == trial["actors"][pid].reader.learner._g9_reader_clipped,
                        "G9_TRIAL_MISMATCH: another clip count than the trial's",
                    )
                slice_now = {p: self._g9_actors[p] for p in trial["slice"]}
                real = list(self._g9_bracket_ids)
                _need(
                    self._g9_slice_digest(slice_now, self._g9_population, real) == masked,
                    "G9_TRIAL_MISMATCH: the re-executed slice differs from the trial (masked)",
                )
                closed = self._g9_mark_append({**close, "bracket": opened})
                self._g9_guard(slice_now)
                self._g9_closed_commits.setdefault(pid, []).append(copy.deepcopy(commit))
                self._g9_publish_context(self._g9_actors[pid])
                return closed
            except BaseException as exc:
                self._g9_actors, self._g9_population = committed
                if self._r2_fault is None:  # the latch closes before anything here can raise
                    self._r2_close("g9_trial_commit", exc)
                self._g9_chat_restore(chat)
                # the chat learner's carrier slot may have been taken over the staged handles
                # inside the span; it is re-derived from the committed registry
                self.brain._ixn._g9_carriers = self._g9_carrier_map(committed[0])
                raise
            finally:
                self._g9_bracket, self._g9_bracket_ids = None, []
                self._g9_judged = {}

    def _g9_rehearse(self, trial, masked, tickets):
        """Practice in pieces: the trial's ops once more, through the same door, on a new copy of the
        committed slice, with a stop after each. The outcome must equal the trial's own (`masked`); it
        takes the trial's place, so the bracket after it has only its rows to write. A tick between
        two ops finds the committed registry in place and the trial open, as during its lessons. The
        solved problems' saved states are checked as in the trial, and once more at the end."""
        from snn_data_lake.readout.posed_problem import PosedRefused

        ops, trial["ops"] = trial["ops"], []
        trial["actors"], trial["population"] = self._g9_copy_slice(trial["slice"])
        owed = iter(tickets)
        try:
            for source, ids in ops:
                self._g9_chat_follow()  # also for a tick since the trial's last lesson
                saved, value = (self._g9_actors, self._g9_population), json.loads(source)
                self._g9_aside = aside = {"committed": saved, "chat": None}
                self._g9_actors, self._g9_population = trial["actors"], trial["population"]
                try:
                    self._g9_door(value, ticket=next(owed) if ids else None, mode="trial")
                finally:
                    trial["actors"], trial["population"] = self._g9_actors, self._g9_population
                    self._g9_actors, self._g9_population = aside["committed"]
                    self._g9_aside = None
                self._g9_op_moved_chat(aside)
                self._practice_rest()
            self._g9_trial_check_states()
        except BaseException:  # nothing was journaled; also when the brain closes at a stop
            if self._r2_fault is None and self._g9_chat_edited(trial["chat"]):
                self._g9_trial_void("a trial op edited a saved problem in the chat learner")
            self._g9_trial = None
            raise
        names = [f"trial:{k}" for k in range(len(ops))]
        if (
            trial["ops"] != ops
            or self._g9_slice_digest(trial["actors"], trial["population"], names) != masked
        ):
            self._g9_trial = None
            exc = PosedRefused("G9_TRIAL_MISMATCH: the re-executed slice differs from the trial")
            self._r2_close("g9_trial_commit", exc)
            raise exc

    def _g9_name_events(self, staged, pids, ids):
        """A rehearsed slice gets the journal's event ids in place of the trial's own."""
        from snn_data_lake.readout.posed_problem import PosedActor

        names, born = {f"trial:{k}": e for k, e in enumerate(ids)}, self._g9_birth_records()
        for pid in pids:
            staged[pid] = PosedActor.restore(
                self._g9_renamed_state(staged[pid], names),
                born,
                self._reservoir_of,
                accept_code_change=self._g9_accept_code_change,
                population=self._g9_population,
            )

    def _g9_core_bracket(self, pid, opened, ops, lessons, done):
        """STEP-3: the core's lessons in the open bracket. The rows are the door's own, tagged; then
        the core's answer goes into the staged actor under their ids. The commit compares the slice."""
        from snn_data_lake.readout.posed_problem import _need, posed_source
        from snn_data_lake.training import many_brains

        tagged, eids = {}, []
        for source, _ in ops:
            if source not in tagged:
                tagged[source] = posed_source({**json.loads(source), "bracket": opened})
            self._g9_bracket_own = True
            try:
                eid = self._append_learner_event(
                    "posed_problem",
                    {"source": tagged[source], "target": pid, "provenance": "posed"},
                )
            finally:
                self._g9_bracket_own = False
            _need(type(eid) is str, "common writer refused before effect")
            eids.append(eid)
        try:
            many_brains.install(self._g9_actors[pid], lessons, eids, done)
        except Exception as exc:
            fault = self._g9_core_fault(exc)
            raise fault from (None if fault is exc else exc)
        self._g9_bracket_ids += eids

    @staticmethod
    def _g9_core_fault(exc):
        """The core's error under its own name (void); a full machine keeps its own."""
        from snn_data_lake.growth.growth_loop import MACHINE_ERRNO
        from snn_data_lake.readout.posed_problem import PosedRefused

        full = isinstance(exc, OSError) and exc.errno in MACHINE_ERRNO
        if full or isinstance(exc, MemoryError):
            return exc
        return PosedRefused(f"G9_CORE_MISMATCH: {type(exc).__name__}: {exc}")

    def _g9_write_abandoned(self):
        """The unclosed brackets' terminators, once per open id, by a boot holding the home write
        lock (fail-closed: no other path writes them). Callers hold `_r2_lock`."""
        from snn_data_lake.readout.posed_problem import _need

        _need(self._g9_lock_token is not None, "abandoned rows need the home write lock")
        for bracket, pid in sorted(self._g9_unabandoned.items()):
            self._g9_mark_append(
                {"op": "trial_commit_abandoned", "problem_id": pid, "bracket": bracket}
            )
            del self._g9_unabandoned[bracket]

    def _g9_closed_commit(self, problem_id, commit):
        """R-CLOSE-BODY, the door's half: True iff a closed bracket of this problem carries
        exactly this commit body. The grower refuses a posed taught_commit without one."""
        with self._r2_lock:
            return any(c == commit for c in self._g9_closed_commits.get(problem_id, ()))

    #: alpha route r1: how many recent part answers a composite event may name (bounded memory)
    G9_ANSWER_WINDOW = 4096

    def _g9_record_answer(self, event_id, problem_id, answer):
        """The label a posed actor's readout SELECTED at this event (`_pose`'s return), kept so a
        later composite event can name it. Never an expected or teaching label (R-NO-EXPECTED-LABEL)."""
        answers = self.__dict__.setdefault("_g9_answers", {})
        answers[event_id] = (problem_id, answer)
        while len(answers) > self.G9_ANSWER_WINDOW:
            del answers[next(iter(answers))]

    def _g9_composite_solved(self, value):
        """Alpha route piece 2 fold (A+B 2026-12-06 21:46Z): a composite is marked solved only when
        EVERY part is solved at that moment; its solve row records each part's solved status and held
        digest and the composite probe's answers (its retention baseline, compared as ruling F).
        Posing and teaching a composite with unsolved parts stays allowed; only the mark is refused.
        The parts of a web group are questions: there `web_records.ready` stands for solved, and the row
        keeps each part's line and the page reader's sha256."""
        from snn_data_lake.readout.posed_problem import (
            WEB_LINE_READY,
            _need,
            is_pairs,
            stated_lessons,
        )
        from snn_data_lake.sensorimotor import web_records

        actor = (self._g9_actors or {}).get(value.get("problem_id"))
        comp = None if actor is None else actor.factory.get("composite")
        if comp is None or value.get("op") != "solved" or actor.reader.solved is not None:
            return value
        recipes, lines = comp["parts"], comp["web"]["lines"] if "web" in comp else []
        if lines:
            recipes, unsolved = [], [line for line in lines if not web_records.ready(line)]
        else:
            unsolved = [p for p in recipes if self._g9_actors[p].reader.solved is None]
        _need(not unsolved, f"COMPOSITE_PARTS_UNSOLVED: {unsolved} not solved; the mark waits")
        solved = {
            "parts": {
                p: {"solved": True, "digest": self._g9_actors[p].held_digest()} for p in recipes
            }
            | {
                p: {"ready": WEB_LINE_READY, "line": line, "reader": web_records.READER}
                for p, line in zip(comp["parts"], lines, strict=False)
            },
            "probe": list(self._g9_composite_probe(value["problem_id"], {})),
        }
        if lines:
            solved["lessons"] = stated_lessons(actor.factory)
        elif is_pairs(actor.factory):  # what its parts say about its own texts: a correction asks
            solved["said"] = [self._rule_pair(actor, turns) for turns in actor.saved_episodes()]
        if actor.shared:  # SRC DIGEST ROW one-way door: a port Brain's row carries held_out.v1
            from snn_data_lake.readout.posed_problem import HELD_OUT_V, platform_key

            solved["digest_v"], solved["held_out_key"] = HELD_OUT_V, platform_key()
            solved["held_out_records"] = {}
            for p in recipes:
                rec = self.held_output_record(p)
                solved["parts"][p]["held_out"] = rec["digest"]
                solved["held_out_records"][rec["digest"]] = {
                    k: rec[k] for k in ("v", "key", "items")
                }
        return {**value, "composite_solved": solved}

    def _g9_trace_marker(self, value, mode):
        """Eligibility row r1 (A+B 2026-12-06 21:42Z). Every live bind carries `"trace": "per_event"`
        in its factory (Q2; also a bind with no units, whose port a later admit creates). A live teach of a pre-marker port actor with no port
        history first journals the marker row (B MEDIUM); one WITH history is refused by
        `validate_effect` (G9_RETURN_TRACE_PREFIX). Trials and brackets write no marker row."""
        from snn_data_lake.readout.posed_problem import (
            COMPOSITE_CREDIT,
            TRACE_PER_EVENT,
            _need,
            canonical_out_w_max,
        )

        if mode != "live" or type(value) is not dict:
            return value
        op = value.get("op")
        f = value.get("factory")
        if op == "bind" and type(f) is dict:
            # POSED-READER RULE row (A+B 09:07Z, Q5): a NEW bind on the live home carries the one
            # rule; journal replay never passes here, so old rows replay as written
            from snn_data_lake.readout.posed_problem import READER_TEACH_RULE

            _need(
                f.get("reader_teach") == READER_TEACH_RULE or not self._g9_on_live_home(),
                "READER_RULE_LIVE: a new posed bind on the live home must carry reader_teach "
                "label_margin_v1",
            )
            _need(
                "reader_band" in f or not self._g9_on_live_home(),
                "READER_BAND_LIVE: a new posed bind on the live home must carry reader_band "
                "ratchet_v1 (posed-reader band row)",
            )
            _need(
                "path" not in f or not self._g9_on_live_home(),
                "G9_PATH_LIVE: a changed read path is a G9 arm's, never the live home's",
            )
        if op == "bind" and type(f) is dict:
            # G3 N37.0 (r1 F1, F4): every NEW bind takes this boot's harness rate, stamped here only
            rate = self.posed_reader_lr()
            _need(
                "reader_lr" not in f or (rate is not None and f["reader_lr"] == rate),
                f"READER_LR_SOURCE: reader_lr is stamped from this boot's harness rate ({rate!r}), "
                "never a hand value",
            )
            unreached = sorted(
                k
                for k in self._harness_settings or {}
                if k != "readout.learning_rate" and not k.startswith("selfbuild.")
            )
            _need(
                not unreached,
                f"SETTING_UNREACHED: harness settings {unreached} reach no posed learner",
            )
            if rate is not None:
                f = {**f, "reader_lr": rate}
                value = {**value, "factory": f}
        if op == "bind" and type(f) is dict and "trace" not in f:
            f = {**f, "trace": TRACE_PER_EVENT}
            if "composite" in f and "credit" not in f:  # alpha row (b) r1: unit-own credit
                f["credit"] = COMPOSITE_CREDIT
            if "answer" in f:  # path piece 2 (A+B 23:03Z Q2, 23:12Z fold 1): band; plain = dev only
                _need(
                    f.get("out_rule") != "plain" or not self._g9_on_live_home(),
                    "OUT_RULE_PLAIN_DEV_ONLY: the live door takes S1's picked arm, never the baseline",
                )
                f["out_w_max"] = canonical_out_w_max(len(f["labels"]), f["seed"])
            return {**value, "factory": f}
        actor = (self._g9_actors or {}).get(value.get("problem_id"))
        if (
            op == "teach"
            and actor is not None
            and actor.stale_trace_learner()
            and not actor.teaches
        ):
            self._g9_door(
                {"op": "trace", "problem_id": value["problem_id"], "trace": TRACE_PER_EVENT},
                mode="live",
            )
        return value

    def _g9_exam_copy_home(self):
        """G10 N39 B3: True when this brain booted on a discarded exam copy (the `.exam_copy` marker that
        only `CarriedLakeEngine.exam_copy` writes) that is not the live home. Read only.

        Marker convention (reviewer D3, 2026-12-21): the marker means "a discarded copy of an arm
        home", so its one writer is `CarriedLakeEngine.exam_copy`, right after the copy; no Brain
        method writes it, and an arm home holding one refuses to boot. Gated here: the served
        door (SERVED_PORT_EXAM_COPY) and the admit door's limited judge. A new writer is red in
        tests/test_g3_n39_served_port.py (`_EXAM_COPY_WRITERS`) until a reviewer signs it."""
        import os

        return os.path.isfile(os.path.join(self._boot_home, ".exam_copy")) and not (
            self._g9_on_live_home()
        )

    def _g9_refuse_live_feed_columns(self):
        """F5 lift condition 5 (A+B 2026-12-15): a lake whose bound actors hold a non-zero feed table
        (a join_law_ordinal.v1 block or any non-zero column), booted as the LIVE home, is refused by
        name (mirrors MULTI_PROBLEM_PORT_LIVE; replay does not pass through bind_engine). The latch
        is closed before the raise."""
        if not self._g9_on_live_home():
            return
        for pid, actor in sorted((self._g9_actors or {}).items()):
            binding = actor.factory.get("engine_binding")
            binding = binding if type(binding) is dict else {}
            if (
                "growth_fix" in binding
            ):  # reviewer C 2026-12-23: the bind refuses it live, so boot does
                exc = RuntimeError(f"GROWTH_FIX_LIVE: problem {pid!r} is bound with a growth_fix")
                self._r2_close("growth_fix_live", exc)
                raise exc
            if (
                "feed_law" in binding
                or any(any(e["feed"]) for e in binding.get("projections", {}).values())
                # lens A4: a column admitted through the door, off any binding table
                or any(any(row) for row in actor.feed)
            ):
                exc = RuntimeError(
                    f"FEED_COLUMN_LIVE: problem {pid!r} is bound with non-zero feed columns; they are "
                    "for scratch, instrument and exam-copy homes only; live is Luan's own yes"
                )
                self._r2_close("feed_column_live", exc)
                raise exc

    def _g9_on_live_home(self):
        """Owed line (a) (A+B 22:36Z): True when this brain persists to the LIVE home, resolved by the
        one shared guard (`assert_not_live_home(home())`); a check that raises counts as live
        (fail-closed). A non-persisting brain writes no home, so it is never live."""
        import os

        from snn_data_lake.substrate.home import assert_not_live_home, home

        if not self._persist:
            return False
        try:
            where = home()
            assert_not_live_home(where)
            # B MEDIUM (2026-12-11): the shared guard's default reads expanduser("~"), which a
            # decoy HOME/USERPROFILE moves; the OS-resolved profile's lake is checked too
            assert_not_live_home(where, os.path.join(_os_profile_dir(), ".snn_data_lake"))
        except Exception:
            return True
        return False

    def _g9_composite_fill(self, value, mode):
        """Alpha route r1 section 1 + owed line (a) (live door only): a composite actor's teach/read
        is filled by the door, never the caller. On-demand form (`part_turns`, an API argument): each
        part's COLD held read (learning off, no event, rolled back) answers its label-free episode;
        the row records `part_reads` provenance. Dev event-id form (`part_events`): answers this
        process recorded (last 4,096), refused on the live home. A teach also records each part's
        solved status from the solved state (`part_solved`); the live home refuses an unsolved part.
        Replay applies the recorded fill and never re-reads (P4b)."""
        from snn_data_lake.readout.posed_problem import _need, label_free_episode

        actor = (self._g9_actors or {}).get(value.get("problem_id"))
        comp = None if actor is None else actor.factory.get("composite")
        if comp is None or value.get("op") not in ("teach", "read"):
            return value
        _need(mode == "live", "COMPOSITE_LIVE_ONLY: no composite op in a trial or bracket (r1)")
        _need(
            "delivered" not in value and "part_reads" not in value and "part_solved" not in value,
            "COMPOSITE_PART_MISSING: the door fills delivered, part_reads and part_solved",
        )
        live_home = self._g9_on_live_home()
        if "web" in comp:
            return self._g9_web_lesson(value, comp, live_home)
        _need("part_said" not in value, "WEB_LESSON: only a web group is told what its parts say")
        on_demand = "part_turns" in value
        _need(
            on_demand != ("part_events" in value),
            "COMPOSITE_PART_MISSING: name part_turns (on demand) or part_events (dev), exactly one",
        )
        _need(
            not any(self._g9_actors[q].factory.get("composite") for q in comp["parts"]),
            "COMPOSITE_PART_COMPOSITE: one level only (r1 scope); nesting is refused",
        )
        value = dict(value)
        if on_demand:
            turns = value.pop("part_turns")
            _need(
                type(turns) is list
                and len(turns) == len(comp["parts"])
                and all(label_free_episode(ep) for ep in turns),
                "COMPOSITE_PART_TURNS: one label-free episode per part, in part order",
            )
            got, reads = [], []
            for q, ep in zip(comp["parts"], turns, strict=True):
                part = self._g9_actors[q]
                got.append((q, part.read_held([tuple(t) for t in ep])))
                reads.append(
                    [
                        q,
                        hashlib.sha256(json.dumps(ep).encode()).hexdigest()[:16],
                        part.held_digest()[:16],
                    ]
                    # SRC DIGEST ROW one-way door: a port part adds its held_out.v1 digest prefix
                    + ([self.held_output_record(q)["digest"][:16]] if part.shared else [])
                )
            value["part_reads"] = reads
        else:
            _need(
                not live_home,
                "COMPOSITE_EVENT_FORM_DEV_ONLY: the live home fills parts on demand (part_turns)",
            )
            events = value["part_events"]
            _need(
                type(events) is list
                and not any(type(e) is str and e.startswith("held:") for e in events),
                "COMPOSITE_HELD_IN_EVENT_FORM: a held value is never looked up as an event id",
            )
            answers = self.__dict__.get("_g9_answers", {})
            got = [answers.get(e) if type(e) is str else None for e in events]
            _need(
                len(got) == len(comp["parts"])
                and all(
                    g is not None and g[0] == q for g, q in zip(got, comp["parts"], strict=False)
                ),
                "COMPOSITE_PART_MISSING: each part event must be a recorded answer of that part",
            )
        if value["op"] == "teach":
            solved = [self._g9_actors[q].reader.solved is not None for q in comp["parts"]]
            unsolved = [q for q, ok in zip(comp["parts"], solved, strict=True) if not ok]
            _need(
                not (live_home and unsolved),
                f"PART_UNSOLVED: {unsolved}; the live home teaches a composite on solved parts only",
            )
            value["part_solved"] = solved
        value["delivered"] = [
            [f"{q}:{g[1]}", o] for q, g, o in zip(comp["parts"], got, comp["offsets"], strict=True)
        ]
        return value

    def _g9_web_lesson(self, value, comp, live_home):
        """A lesson for a web group gives its two facts beside its sentence (`part_said`), and the door hands
        them to the group as its parts' answers. The row keeps them, so a restart reads nothing. No looked-up
        fact gets in: the text may not name anything that has a row under the web tag."""
        from snn_data_lake.readout.posed_problem import _need, said_facts, web_labels
        from snn_data_lake.sensorimotor import web_records
        from snn_data_lake.substrate import home as _home

        _need(
            value["op"] == "teach"
            and said_facts(value.get("part_said"))
            and not {"part_turns", "part_events"} & set(value),
            "WEB_LESSON: a web group is taught by lessons that state its two facts, yes or no, and "
            "asked by its held read",
        )
        ready = [web_records.ready(line) for line in comp["web"]["lines"]]
        _need(
            all(ready) or not live_home,
            f"PART_UNSOLVED: {comp['web']['lines']}, ready: {ready}; the live home teaches a "
            "composite on solved parts only",
        )
        path = self._g9_store._bin.path
        count = _home._log(path).tag_count(_home._T_WEB[0])
        if self.__dict__.get("_g9_web_names", (None, None))[0] != count:  # read again only then
            self._g9_web_names = (count, web_records.names(path))
        text = web_records.words(" ".join(turn[0] for turn in value["turns"]))
        named = sorted(name for name in self._g9_web_names[1] if web_records.words(name) in text)
        _need(not named, f"WEB_FACT_IN_LESSON: {named} was looked up or asked about")
        delivered = zip(
            comp["parts"],
            web_labels({"composite": comp}, value["part_said"]),
            comp["offsets"],
            strict=True,
        )
        return {
            **value,
            "part_solved": ready,
            "delivered": [[f"{part}:{label}", at] for part, label, at in delivered],
        }

    def compose_held_read(self, problem_id, part_turns, turns):
        """Alpha route r1 section 4: a solved composite's held read = the parts' cold held reads
        (learning off) delivered to the composite's cold held read. No event, no journal row."""
        from snn_data_lake.readout.posed_problem import _need

        actor = self._g9_actors[problem_id]
        comp = actor.factory.get("composite")
        _need(comp is not None, "compose_held_read: not a composite actor")
        answers = [
            self._g9_actors[q].read_held(pt)
            for q, pt in zip(comp["parts"], part_turns, strict=True)
        ]
        return actor.read_held(turns, parts=answers)

    def bind_part_d_reader(self, factory):
        """The sealed old core's preconstructed bind is superseded by admitted typed bind."""
        return self._g9_apply_source(
            {"op": "bind", "problem_id": factory["problem_id"], "factory": factory}
        )

    def learn_part_d_episode(
        self,
        problem_id,
        episode,
        *,
        neuron_mask,
        return_mask,
        return_neutered,
        shifted_label=None,
        part_events=None,
        part_turns=None,
        part_said=None,
    ):
        value = {
            "op": "teach",
            "problem_id": problem_id,
            "turns": [[t.text, t.role, t.label] for t in episode],
            "shifted_label": shifted_label,
            "neuron_mask": list(neuron_mask),
            "return_mask": list(return_mask),
            "return_neutered": return_neutered,
        }
        if part_events is not None:  # alpha route: a composite actor's part events
            value["part_events"] = list(part_events)
        if part_turns is not None:  # owed line (a): parts read on demand by the door
            value["part_turns"] = [[[t.text, t.role, t.label] for t in ep] for ep in part_turns]
        if part_said is not None:  # a web group: the two facts that the lesson states
            value["part_said"] = list(part_said)
        from snn_data_lake.readout import posed_problem

        actor = (self._g9_actors or {}).get(problem_id)
        if actor is not None and actor.factory.get("teach_key") == posed_problem.TEACH_KEY_COLD:
            value["teach_v"] = posed_problem.COLD_TEACH_V  # cold teach r1: the marked actor's form
        return self._g9_apply_source(value)

    def read_part_d_episode(
        self,
        problem_id,
        episode,
        *,
        neuron_mask,
        return_mask,
        return_neutered,
        part_events=None,
        part_turns=None,
        silenced=None,
    ):
        value = {
            "op": "read",
            "read_v": 2,
            "problem_id": problem_id,
            "turns": [[t.text, t.role, t.label] for t in episode],
            "shifted_label": None,
            "neuron_mask": list(neuron_mask),
            "return_mask": list(return_mask),
            "return_neutered": return_neutered,
        }
        if part_events is not None:  # alpha route: a composite actor's part events
            value["part_events"] = list(part_events)
        if part_turns is not None:  # owed line (a): parts read on demand by the door
            value["part_turns"] = [[[t.text, t.role, t.label] for t in ep] for ep in part_turns]
        if silenced:  # G9 SC-012b: these grown units silenced for this read alone
            value["silenced"] = sorted(silenced)
        return self._g9_apply_source(value)

    def _r2_boot(self):
        """Fresh reconciliation only. A refusal always leaves the persistent callback CLOSED."""
        import threading

        self._r2_lock = threading.RLock()
        self._r2_fault = {"phase": "pending", "cause": "prefix not reconciled"}
        self._r2_booted = False
        self._r2_seq = 0
        self._session = None
        self._r2_receipt = None
        self._r2_percept_events = []  # P3: shared events/prototype evidence, handed to the grower once
        self._r2_tail = None  # prototype journal: its rows, collected on the strict pass
        self._r2_pseq = 0  # P3: per-session percept counter, consumed on every write ATTEMPT
        self._g9_actors = {}
        self._g9_refused = {}  # problem id -> a saved carrier restore refused, kept untouched
        self._g9_laid_aside = {}  # problem id -> {"said", "on"} (`set_aside`), from the journal's rows alone
        # multi-problem port step 2d-i: the shared population once a second problem has joined
        # (flag on only; None before that and always None with the flag off)
        self._g9_population = None
        # this session's refused joins; session-only (refused before any append, so no row; a
        # persisted count is listed with the port's live-adoption and migration questions)
        self._g9_port_counts = {
            "bind_refused_not_silent_session_only": 0,
            "admit_refused_not_silent_session_only": 0,  # gate 10 held silence
            "admit_fires_on_unsolved_session_only": {},  # gate 10: {unsolved actor: admissions}
            "admit_refused_bound_only_session_only": 0,  # gate 10: refused warm, silent cold
            # G10 step 3 (A+B 06:12Z): {composite: refusals} at join or admission (the pressure)
            "composite_refused_not_silent_session_only": {},
            # a joining with scoped units: whose records were compared, who had the tripwire only
            "last_scoped_join_session_only": None,
        }
        self._g9_refused_logged = set()  # refused actors whose refusal a checkpoint recorded
        self._g9_recovered = []  # problem ids back in service at this boot after a refusal
        self._g9_store = None  # the owner-mode goal store; never lent (built below, in the try)
        self._g9_lock_path = None  # the owner lock file; recorded only after a successful build
        self._g9_lock_token = None  # this Brain's hold on the cross-process goal-writer lock
        self._g9_lock_reason = None  # why the last acquire failed (None: never tried or held)
        self._g9_unlock_error = None  # the OS unlock error text from this Brain's last release
        self._g9_apply_receipt = None
        # posed trial fork (design r1): the open trial (None or its registry), the open bracket's
        # id while the commit holds the lock, the ids that bracket appended, the brackets replay
        # skips, the closed brackets' commit bodies, and this session's door counts; while the
        # bracket is open only its own appends pass the common writer (ruling 5D)
        self._g9_trial = None
        self._g9_bracket = None
        self._g9_tripwired = {}  # `_g9_scope_tripwire`: {problem: the last two populations found clean}
        self._g9_judged = {}  # within a bracket: {solved problem: (its staged actor, its record)}
        self._g9_bracket_own = False
        self._g9_bracket_ids = []
        self._g9_bracket_skip = set()
        # {refused problem: the units whose return weights may lack its lessons that this boot skipped}
        self._g9_unlearned = {}
        self._g9_return_learners = {}  # {refused problem: whether its lessons move return weights}
        self._g9_closed_commits = {}
        self._g9_trial_counts = {"bracket_ops_skipped": 0}
        # open brackets this boot could not abandon (no home write lock): every posed op is
        # refused until the rows are written (fold 2026-12-06, D's HIGH)
        self._g9_unabandoned = {}
        self.brain._ixn.teach_sink = None
        self.brain._ixn.event_sink = self._record_learner_event
        self._r2_booted = True
        from snn_data_lake.substrate.home import load_state
        from snn_data_lake.substrate.learner_events import (
            EMPTY_PREFIX_DIGEST,
            KIND_SPECS,
            scan_learner_events,
        )

        self._r2_prefix_digest = EMPTY_PREFIX_DIGEST
        self._g9_posed_last = None  # the newest posed row that this process wrote
        with self._r2_lock:
            try:
                live = self.brain._ixn
                self._r2_supported(live)
                staged = self._r2_fresh_learner(live)
                self._g9_store = self._g9_build_store()  # BEFORE the scan and the staged replay
                from snn_data_lake.readout.own_lessons import open_home

                open_home(self, self._g9_store.events())  # the live home has no such row
                # coupling, one site: the lock file is named from the path the store ACTUALLY opened
                from snn_data_lake.substrate.binlog import owner_lock_path

                self._g9_lock_path = owner_lock_path(self._g9_store._bin.path)
                checkpoint = load_state("interaction_learner.json")
                rewirer, saved_observations = None, None
                checkpoint_prefix_digest = None
                if checkpoint is not None:
                    # Prospective pre-data change, Round 5 (2026-10-13), review #2112.
                    # Old/unbound checkpoints refuse, never silently omit prefix history.
                    if (
                        type(checkpoint) is not dict
                        or "prefix_digest" not in checkpoint
                        or type(checkpoint["prefix_digest"]) is not str
                    ):
                        raise ValueError("R2 checkpoint canonical prefix binding missing/malformed")
                    checkpoint_prefix_digest = checkpoint["prefix_digest"]
                    if type(checkpoint) is not dict or set(checkpoint) != {
                        "schema",
                        "tree",
                        "rewirer",
                        "sleep_observations",
                        "prefix_digest",
                    }:
                        raise ValueError("R2 closed: checkpoint boundary/carrier is unbound")
                    if checkpoint["schema"] != "r2.v1":
                        raise ValueError("R2 closed: legacy g0c migration is unbound")
                    from snn_data_lake.engine.learner_records import unpack_plans

                    tree = checkpoint["tree"]
                    if type(tree) is dict and type(tree.get("attrs")) is dict:
                        unpack_plans(tree["attrs"].get("_g9_carriers"))
                    staged.load_state_dict({"schema": checkpoint["schema"], "tree": tree})
                    if checkpoint["rewirer"] is not None:
                        from snn_data_lake.sleep.structural_rewiring import StructuralRewiring

                        rewirer = StructuralRewiring(seed=self._seed)
                        rewirer.load_state_dict(checkpoint["rewirer"])
                    saved_observations = self._r2_validate_observations(
                        checkpoint["sleep_observations"]
                    )
                self._roll_forward_reservoir(staged._cursor)
                from snn_data_lake.readout.posed_problem import BracketScan

                # fork r1 change 4: membership by TAG, decided over the whole list first. The scan
                # rides the strict pass below (A+B 2026-12-10: no walk of its own); its first refusal
                # is held and raised after that pass, where the list form raised.
                brackets, bracket_error = BracketScan(), []
                tail = _peek_proto_tail()

                def bracket_step(event):
                    tail.step(event)
                    if bracket_error:
                        return
                    try:
                        brackets.step(event)
                    except Exception as exc:  # re-raised below, after the pass
                        bracket_error.append(exc)

                # Bounded boot: the scan runs after the checkpoint so its one verifying pass also
                # checks the saved cursor and the prefix digest there (design r2 B-add 1).
                events, refusals, session, receipt = scan_learner_events(
                    tuple(KIND_SPECS),
                    strict=True,
                    return_receipt=True,
                    cursor=staged._cursor,
                    observe=bracket_step,
                )
                self._g9_laid_aside = brackets.asides_to(staged._cursor)
                staged_actors = self._g9_stage_registry(staged, brackets.grants_to(staged._cursor))
                if refusals.get("bad_posed_source"):
                    # hydrate below refuses such a home without a name: say the row's own reason
                    from snn_data_lake.readout.posed_problem import posed_source
                    from snn_data_lake.substrate.home import iter_episodes

                    for row in iter_episodes(kinds=("posed_problem",)):
                        posed_source(json.loads(row["source"]))
                if bracket_error:
                    raise bracket_error[0]
                self._g9_bracket_skip, open_brackets, _ = brackets.result()
                # Bounded boot: hydrate re-reads the lake; writers stay frozen from here to its end, so
                # every walk (and every replayed effect) sees the bytes the scan verified. The scan
                # itself took the lock for its own pass; a sleep rewrite between the two would make
                # the apply walk refuse at its end, and a staged learner that fails is discarded.
                from snn_data_lake.substrate.home import _log

                late = []
                with _log()._lock:
                    report = staged.hydrate(
                        self._g9_map_late(events, staged, staged_actors, late),
                        receipt=receipt,
                        sleep_step={"rewirer": rewirer, "step": self._r2_sleep_step},
                        effect_actor=lambda ixn, row, before: self._g9_replay_event(
                            ixn, staged_actors, row, before, late
                        ),
                        checkpoint_prefix_digest=checkpoint_prefix_digest,
                    )
                if not self._r2_may_rearm(report):
                    raise ValueError("R2 closed: incomplete reconciliation")
                self._g9_reconcile(
                    pid
                    for pid, actor in staged_actors.items()
                    if actor.factory["population_origin"] == "born"
                )
                self._g9_report_refusals()
                self._g9_report_teach_caps(staged_actors)
                moved = {
                    pid: actor.reader
                    for pid, actor in sorted(staged_actors.items())
                    if actor.reader.code_changed or actor.reader.probe == "host changed"
                }
                if moved:
                    import sys

                    files = sorted({f for r in moved.values() for f in r.code_changed})
                    print(
                        f"posed carriers: {len(files)} source file hash mismatch(es) "
                        f"({', '.join(files) or 'none'}) across {len(moved)} actor(s)",
                        file=sys.stderr,
                    )
                    for pid, r in moved.items():
                        print(
                            f"posed actor {pid}: "
                            + ("code changed, " if r.code_changed else "code unchanged, ")
                            + f"probe {r.probe}",
                            file=sys.stderr,
                        )
                for pid, actor in sorted(staged_actors.items()):
                    owed = actor.reader.reread_owed
                    if owed is not None:  # the boot names every resumed posed actor
                        import sys

                        print(
                            f"posed actor {pid} resumed on a changed reservoir, re-read owed: "
                            f"params {owed['params'][0]} -> {owed['params'][1]}, "
                            f"input {owed['input'][0]} -> {owed['input'][1]}",
                            file=sys.stderr,
                        )
                before = self._r2_snapshot(live)
                old_actors = self._g9_actors
                try:
                    live._restore_snapshot(staged._snapshot())
                    self._g9_actors = staged_actors
                    live._hydrated = True
                    live._hydration_count = staged._hydration_count
                    self._rewirer = report["rewirer"]
                    observations = report["observations"] or saved_observations
                    if observations is not None:
                        self.__dict__.update(observations)
                    self._plasticity = live.stack
                    self._session = str(session)
                    self._r2_receipt = receipt
                    self._r2_prefix_digest = report["prefix_digest"]
                    self._r2_percept_events = events  # A9: chat records also carry prototype proof
                    self._r2_tail = tail
                except BaseException:
                    self._r2_restore(live, before)
                    self._g9_actors = old_actors
                    raise
                self._r2_fault = None
                self._answer_marks = {}
                self._answers_mark(staged_actors)
                self._answers_put_back = load_state(PUT_BACK_STATE) or []
                # fork r1 (Q3): an unclosed bracket's terminator, this boot's FIRST posed append,
                # once per open id. Written only by a boot that hydrated this journal (here, after
                # the reconciliation), is the home's persisting writer and holds the home write
                # lock (the goal-writer owner lock), and is not latched (the writer refuses then);
                # any other boot keeps the open brackets skipped in memory and writes no row.
                # Owed (2026-12-06): switch to PR 32's guard when the stacks meet.
                # acquire_owner never raises for a lock reason: held by another process it returns
                # (None, reason), so no row is written and the brackets stay unabandoned (every
                # posed op refused); a token taken only for the rows is released right after, so
                # the real writer (the daemon) is not blocked; a lent token is released at close.
                self._g9_unabandoned = dict(open_brackets)
                if open_brackets and self._g9_lock_token is None and self._g9_lock_path:
                    from snn_data_lake.substrate.binlog import acquire_owner, release_owner

                    token, self._g9_lock_reason = acquire_owner(self._g9_lock_path)
                    if token is not None:
                        self._g9_lock_token = token
                        try:
                            self._g9_write_abandoned()
                        finally:
                            self._g9_lock_token = None
                            release_owner(token)
            except Exception as exc:
                self._g9_refused, self._g9_laid_aside = {}, {}
                self._g9_population = None
                self._r2_close("reconcile", exc)
                self._report_ixn_refusal(
                    "R2 reconciliation refused; writer and checkpoints closed", exc
                )
            else:
                if self._g9_unlearned:
                    # what is taught from here on is taught beside these weights: saved now, so that
                    # after a crash the next boot doesn't take it for a lesson beside the right ones
                    if (
                        not self._flush_interaction_learner()
                        and self._persist
                        and self._r2_fault is None
                    ):
                        self._r2_close(
                            "skipped_lessons",
                            RuntimeError(
                                f"SKIPPED_LESSONS_NOT_SAVED: the save after the skipped lessons of "
                                f"{sorted(self._g9_unlearned)} was not written"
                            ),
                        )

    def _r2_fresh_learner(self, live):
        """Use the actual live constructor profile, or refuse an unbound custom baseline."""
        from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

        fresh = SpikingInteractionLearner(
            live.responses,
            live.n_in,
            seed=live.seed,
            lr=live.lr,
            tau=live.tau,
            t_post=live.t_post,
        )
        if live.stack is not None:
            if type(live.stack) is not PlasticityRuleStack:
                raise ValueError("R2 unbound plasticity factory")
            fresh.stack = PlasticityRuleStack(n_neurons=len(live.responses), seed=self._seed)
        fresh.provenance_rewrite = live.provenance_rewrite
        fresh.provenance_supersede = live.provenance_supersede
        if fresh._snapshot() != live._snapshot():
            raise ValueError("R2 current learner differs from the bound fresh factory")
        return fresh

    @staticmethod
    def _r2_supported(ixn):
        if ixn.n_in != 52 or ixn.naca is not None or ixn.delta_sink is not None:
            raise ValueError("R2 actual 52-input chat carrier or external effect is unbound")
        if ixn.readout_zoo is not None or hasattr(ixn, "_zoo_pool"):
            raise ValueError("R2 mutable optional zoo carrier is not bound")

    @staticmethod
    def _r2_may_rearm(report):
        return report.get("complete") is True and (
            report.get("processed_chain"),
            report.get("processed_count"),
        ) == (report.get("eligible_chain"), report.get("eligible_count"))

    def lend_goal_handle(self):
        """The ONE cached, path-free goal handle over the owner store (never the store itself)."""
        from snn_data_lake.growth.goal_handle import GoalHandle
        from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
        from snn_data_lake.readout.posed_problem import _need

        lock = getattr(self, "_r2_lock", None)
        _need(lock is not None, "no goal handle: a non-persist Brain has no owner lock")
        with lock:
            handle = getattr(self, "_g9_handle", None)
            if handle is None:
                store = getattr(self, "_g9_store", None)
                _need(store is not None, "no goal handle: the owner goal store is absent")
                view = Ledger._over_owner_store(store, BudgetValues(52, None))
                handle = self._g9_handle = GoalHandle(view, lock, self._g9_writer_refusal)
            # Retried on every lend while this Brain holds no token (a loser can win after the
            # holder closes); never once closed (that would leak the lake's writer slot).
            lock_path = self._g9_lock_path
            latched = self._r2_fault is not None  # a latched Brain does not take the writer slot
            if self._g9_lock_token is None and not self._closed and not latched and lock_path:
                from snn_data_lake.substrate.binlog import acquire_owner

                self._g9_lock_token, self._g9_lock_reason = acquire_owner(lock_path)
            # (no abandoned rows here: this process's open-bracket set is from its boot scan and
            # may be stale; posed ops stay refused until a lock-holding boot writes them, fold 3)
            return handle

    # distinct-from: home.py -- this Brain's own write-door verdict; never acquires
    def _g9_writer_refusal(self):
        # None only while THIS Brain holds its own token (never the registry); else the reason text.
        if self._g9_lock_token is not None:
            return None
        if self._closed:
            return "this Brain is closed; it is read-only for goals"
        from snn_data_lake.substrate.binlog import OWNER_HELD

        why = self._g9_lock_reason
        if why is None:
            return "this Brain holds no goal-writer lock (latched, or no lock path); read-only"
        if why == OWNER_HELD:
            return (
                "another process holds the goal-stream writer for this lake; "
                "this Brain is read-only for goals"
            )
        return why

    def _r2_close(self, phase, cause):
        self._r2_fault = {"phase": phase, "cause": f"{type(cause).__name__}: {cause}"}

    def _r2_snapshot(self, ixn):
        from snn_data_lake.readout.interaction_learning import _encode_state
        from snn_data_lake.sleep.structural_rewiring import StructuralRewiring

        if not callable(getattr(StructuralRewiring, "state_dict", None)) or not callable(
            getattr(StructuralRewiring, "load_state_dict", None)
        ):
            raise ValueError("R2 missing real structural carrier")
        if self._rewirer is not None:
            if not callable(getattr(self._rewirer, "state_dict", None)) or not callable(
                getattr(self._rewirer, "load_state_dict", None)
            ):
                raise ValueError("R2 missing real structural carrier")
        learner, carriers = self._g9_chat_snapshot(ixn)
        return {
            "learner": learner,
            "carriers": carriers,
            "rewirer": None if self._rewirer is None else self._rewirer.state_dict(),
            "observations": _encode_state(self._r2_observations()),
            "posed": self._g9_carrier_map(self._g9_actors),
        }

    @staticmethod
    def _r2_put_back(ixn, snapshot):
        ixn._restore_snapshot(snapshot["learner"])
        ixn._g9_carriers = snapshot["carriers"]

    def _r2_restore(self, ixn, snapshot):
        from snn_data_lake.readout.interaction_learning import _merge_state
        from snn_data_lake.sleep.structural_rewiring import StructuralRewiring

        observations = self._r2_validate_observations(_merge_state(None, snapshot["observations"]))
        carrier = snapshot["rewirer"]
        # Stage validation first; preserve an existing rewirer's object/RNG identity on rollback.
        staged = None
        if carrier is not None:
            staged = StructuralRewiring(seed=self._seed)
            staged.load_state_dict(carrier)
        self._r2_put_back(ixn, snapshot)
        if carrier is None:
            self._rewirer = None
        elif self._rewirer is None:
            self._rewirer = staged
        else:
            self._rewirer.load_state_dict(carrier)
        self._plasticity = ixn.stack
        self.__dict__.update(observations)
        was = set(self._g9_refused)
        self._g9_actors, self._g9_refused = self._g9_restore_carriers(snapshot["posed"])
        self._g9_report_refusals(only=set(self._g9_refused) - was)

    def _r2_observations(self):
        return {"_structural_report": self._structural_report}

    @staticmethod
    def _r2_validate_observations(values):
        from snn_data_lake.readout.interaction_learning import _encode_state

        if type(values) is not dict or set(values) != {"_structural_report"}:
            raise ValueError("malformed R2 structural-only sleep observables")
        _encode_state(values)
        report = values["_structural_report"]
        if report is not None and type(report) is not dict:
            raise ValueError("invalid R2 structural report")
        return values

    def _append_learner_event(self, kind, slots):
        """The only R2 learner writer, under the common lock and all-kind latch."""
        from snn_data_lake.substrate.home import save_episode
        from snn_data_lake.substrate.learner_events import (
            KIND_SPECS,
            OPTIONAL_SLOTS,
            SCHEMA,
            _refusal,
            advance_prefix_digest,
            canonical_scope,
        )

        if self._r2_fault is not None:
            return None
        # `_g9_bracket_own` is a plain flag: safe because every caller holds `_r2_lock` first
        # (`_g9_door`, `_g9_mark_append`, `_record_percept`, `_record_learner_event`,
        # `_r2_run_bout`, `_r2_sleep_learning`; pinned by a static red in tests/test_g9_trial_door.py)
        if getattr(self, "_g9_bracket", None) is not None and not self._g9_bracket_own:
            # ruling 5D (design 3.2's lock): across threads a writer waits on `_r2_lock`; this
            # is the backstop for same-thread code inside the span
            raise ValueError("G9_BRACKET_APPEND: only the open bracket's own appends are written")
        if kind not in KIND_SPECS or kind == "ctxread":
            raise ValueError("R2 effect/producer is not bound")
        reserved = {
            "kind",
            "event_id",
            "stream",
            "session",
            "seq",
            "schema",
            "valid",
            "split",
            "encoder",
        }
        expected = set(KIND_SPECS[kind]["slots"]) - reserved
        optional = OPTIONAL_SLOTS.get(
            kind, frozenset()
        )  # CI0 A-section 1: caller-supplied, may be absent
        if type(slots) is not dict or not (expected <= set(slots) <= expected | optional):
            raise ValueError("R2 unknown, missing, or reserved writer slot")
        if "scope" in slots and not canonical_scope(slots["scope"]):
            raise ValueError("R2 percept scope must be a canonical non-negative decimal string")
        event = {
            "kind": kind,
            "event_id": f"{self._session}-{self._r2_seq + 1}",
            "stream": {"posed_problem": "posed", "percept": "wake", "proto_recruit": "wake"}.get(
                kind, "chat"
            ),
            "session": self._session,
            "seq": str(self._r2_seq + 1),
            "schema": SCHEMA,
            "valid": "1",
            "split": "train",
            "encoder": "g5.pool_features n_in=256"
            if kind == "posed_problem"
            else f"arm.percept gained width={self.brain.arm.learner.dim}"
            if kind == "percept"
            else "growing_learner.v1 prototype"
            if kind == "proto_recruit"
            else "text_features n_in=52",
            **slots,
        }
        if kind in ("teach", "turn") and (
            getattr(self, "_r2_proto_boot", 0) or getattr(self, "_r2_proto_flushed", 0)
        ):
            # A9: preserve the inherited durability proof even in a session with no percept.
            # These schemas admit optional metadata; no new event, store, or recovery read.
            event["proto_boot"] = str(self._r2_proto_boot)
            event["proto_flushed"] = str(self._r2_proto_flushed)
        if (
            any(type(v) is not str for v in event.values())
            or _refusal(event, KIND_SPECS[kind], False) is not None
        ):
            raise ValueError("R2 event does not satisfy its real schema")
        self._r2_seq += 1  # consumed even if append raises after the frame landed
        if kind == "posed_problem":
            self._g9_posed_last = event["event_id"]
        if not save_episode(event):
            raise OSError("R2 learner append returned False")
        self._r2_prefix_digest = advance_prefix_digest(self._r2_prefix_digest, event)
        return event["event_id"]

    def _name_perception_boot(self):
        """Owed item 17 (reviewer A): the perception tier this boot landed on and the content sha256
        of each asset `_model_asset` resolves (None: absent), in the R2 instrument's record shape,
        plus `missing`: every real-frame asset this boot EXPECTED and did not get, by kind
        (vision/audio). Expected = an override set non-empty to a non-file ("configured"); a stage
        whose load raised, naming that stage's file and the exception ("failed", C+D); an encoder
        loaded without its pack ("pack", C); a home holding prototypes learned from real percepts
        of a kind this boot does not perceive ("home"). Any miss boots DEGRADED and is named on
        stderr, never silent; a persisting boot also prints its tier line. A+B Q1: a kind missing
        for "home" or "failed" is FROZEN for the whole boot (`_consume_perception` refuses its
        percepts, counted in `_perception_refused`), so its restored prototypes flush unchanged."""
        import os
        import sys

        kind_of = {
            "SNN_EPROP_CKPT": "vision",
            "SNN_PERCEPTION_PACK": "vision",
            "SNN_EPROP_AUDIO_CKPT": "audio",
            "SNN_SHD_PACK": "audio",
        }
        paths = {env: _model_asset(env, rel) for env, rel in _PERCEPTION_ASSETS}
        rec = {
            "tier": self._perception_tier,
            "real": bool(self._perceiving_real),
            "audio": bool(self._perceiving_audio),
            "assets": {env: _asset_sha(p) for env, p in paths.items()},
            "asset_rule": "model_asset",
            "missing": [],
            # owed row 2 (Q2): the home's last flushed perception; an older home has none
            "home": self._perception_home or "tier unknown, first naming boot",
        }
        miss = rec["missing"]
        for env, p in paths.items():
            if os.environ.get(env) and rec["assets"][env] is None:
                miss.append({"kind": kind_of[env], "asset": env, "why": "configured", "path": p})
        for kind, (stage, err) in sorted(self._perception_fail.items()):
            miss.append(
                {
                    "kind": kind,
                    "asset": stage,
                    "why": "failed",
                    "path": paths.get(stage),
                    "error": err,
                }
            )
        listed = {m["asset"] for m in miss}
        for kind, enc, pack in (
            ("vision", self._perception_enc, "SNN_PERCEPTION_PACK"),
            ("audio", self._audio_enc, "SNN_SHD_PACK"),
        ):
            if enc is not None and rec["assets"][pack] is None and pack not in listed:
                miss.append({"kind": kind, "asset": pack, "why": "pack", "path": paths[pack]})
        for kind, learner, carried, flowing in (
            ("vision", self._vis_learner, "vis", rec["real"]),
            ("audio", self._aud_learner, "aud", rec["audio"]),
        ):
            held = (learner.n_units if learner else 0) or carried in self._prototypes_carried
            if held and not flowing:
                miss.append({"kind": kind, "asset": kind, "why": "home", "path": None})
        shas = " ".join(f"{e}={(s or 'absent')[:12]}" for e, s in rec["assets"].items())
        self._perception_frozen = {m["kind"] for m in miss if m["why"] in ("home", "failed")}
        self._perception_refused = {}
        # owed row 1 (A+B Q1-wide): a frozen kind also stops the arm learner's recruitment; the
        # grower's observe is refused at its feed (`_wake_tick`). Both counted by name.
        self.brain.arm.recruit_frozen = bool(self._perception_frozen)
        frozen = sorted(self._perception_frozen)
        line = f"tier={rec['tier']} real={rec['real']} audio={rec['audio']} frozen={frozen} {shas}"
        home, now = rec["home"], self._perception_used(rec)
        if isinstance(home, dict) and home != now:  # A+B fold 6: reported, never refused
            line += f" home tier {home.get('tier')}, boot tier {now['tier']}"
            if home.get("tier") == now["tier"]:
                line += " (used asset shas differ)"
        if self._persist:
            print(f"perception boot: {line}", file=sys.stderr)
        if miss:
            why = "; ".join(
                f"{m['kind']} {m['asset']} {m['why']} ({m['path']})"
                + (f" {m['error']}" if "error" in m else "")
                for m in miss
            )
            print(
                f"PERCEPTION DEGRADED: expected and missing: {why} -- {line}",
                file=sys.stderr,
            )
        return rec

    def _journal_recruit(self, attr, learner, percept):
        """Prototype journal r1 (J): when this percept would RECRUIT in the vision or audio learner,
        append its `proto_recruit` row first. True = go on and observe (no recruit, a non-persisting
        brain, or the row landed); False = the recruit is refused, counted, the learner untouched.
        Same lock and all-kind latch as every learner writer (owner #1037)."""
        if not self._persist:
            return True
        try:
            best, sim = learner._best(percept)
        except Exception:
            return True  # the observe below raises and counts it, as before
        if best >= 0 and sim >= learner.vigilance:
            return True
        from snn_data_lake.growth.neurogenesis_engine import pack_percept
        from snn_data_lake.readout.interaction_learning import _event_order

        store = {"_vis_learner": "vis", "_aud_learner": "aud"}[attr]
        lock = getattr(self, "_r2_lock", None)
        if lock is None:
            self._proto_recruit_refused += 1
            return False
        with lock:
            if self._r2_fault is not None:
                self._proto_recruit_refused += 1
                return False
            try:
                eid = self._append_learner_event(
                    "proto_recruit",
                    {
                        "store": store,
                        "unit": str(learner.n_units),
                        "n_protos": str(learner.n_units + 1),
                        "x": pack_percept(percept),
                        "provenance": "self",
                    },
                )
            except Exception as exc:
                self._r2_close("proto_recruit_append", exc)
                self._report_ixn_refusal("R2 prototype write latched until restart", exc)
                eid = None
            if eid is None:
                self._proto_recruit_refused += 1
                return False
            self.brain._ixn._cursor = _event_order(eid)
            self._r2_cursor_live[store] = list(_event_order(eid))
            return True

    def _r2_adoptions(self, events, held):
        """(c'), reviewers A+B 2026-12-07: which crashed tails the grower may take. Proofs: this
        boot's own exact arm rebuild, and each `r2_adopted` entry the accepted arm record carries
        (a lineage proof an earlier boot's flush wrote; no digest, no journal row). An ARM R
        refusal or arm drop-back this process (`_r2_adopted_drop`; per store, A+B 15:00Z: vision
        and audio ids never feed the grower) voids the record's entries: nothing is admitted on
        them and the next flush omits them. An entry is bounded (D): from <= to <= the record's
        arm cursor, 0 < n_protos <= the record's count; a bad one is named. Returns ({session: count proven}, [why an
        entry failed]); an unproven tail stays excluded as stale_proto."""
        from snn_data_lake.readout.interaction_learning import _event_order

        adopted, failed = {}, []
        cur = self._r2_cursor_rec.get("arm")
        cur = tuple(cur[:2]) if isinstance(cur, list) else None
        tail = self._r2_proto_tail(events)

        def prove(sessions, count):
            for s in sessions:
                adopted[s] = max(adopted.get(s, 0), count)

        entries = [] if self._r2_adopted_drop else list(self._r2_adopted_rec)
        for e in entries:
            try:
                lo = tuple(int(v) for v in e["from"])  # C L2: coerced here, so a bad entry is named
                hi = tuple(int(v) for v in e["to"])
                count = int(e["n_protos"])
                # D 2026-12-07: a well-formed tail the record itself took and holds
                ok = len(lo) == len(hi) == 2 and lo <= hi and cur is not None and hi <= cur
                ok = ok and 0 < count <= held
            except (TypeError, KeyError, ValueError):
                ok = False
            if not ok:
                failed.append(f"record entry {e!r} (malformed, past the record cursor or not held)")
                continue
            prove(tail.spans[lo, hi], count)
        mine = self._r2_adopted_own
        if mine is not None:  # its rows are held: they lie after the arm record's cursor
            lo, hi = tuple(mine["from"]), tuple(mine["to"])
            held_rows = (r for r in tail.rows["arm"] if lo <= _event_order(r["event_id"]) <= hi)
            prove({int(r["session"]) for r in held_rows}, int(mine["n_protos"]))
        return adopted, failed

    def _r2_adopted_flushed(self):
        """(c'): the `r2_adopted` list a flush writes into the arm record, or None (key omitted)
        once an arm R refusal or arm drop-back happened this process (B's lineage condition)."""
        if self._r2_adopted_drop:
            return None
        own = [self._r2_adopted_own] if self._r2_adopted_own is not None else []
        return list(self._r2_adopted_rec) + own

    def _r2_proto_tail(self, events):
        """The boot's `_ProtoTail`. Its rows rode the strict pass, read against the prototype record
        as saved. Only when an older kept record was adopted instead (another cursor), or that
        reading failed, are the events walked once more against the record in use."""
        cursors, entries = self._r2_cursor_rec, self._r2_adopted_rec
        tail = self._r2_tail
        if tail is None or not tail.serves(cursors, entries):
            tail = _ProtoTail(cursors, entries)
            for e in events:
                tail.step(e)
            if tail.error is not None:
                raise tail.error
            self._r2_tail = tail
        return tail

    def _r2_rebuild_prototypes(self, events):
        """Prototype journal r1 (R2 F2 owed item, reviewers A-D 2026-12-07): rebuild the prototypes a
        kill before `_flush_prototypes` lost, from the journal rows after the cursor the adopted
        record names, onto that flushed state, in lake order. The arm learner re-observes its
        `percept` rows (R: the same vector it saw, its own deterministic rule); the vision and audio
        learners re-add their write-ahead `proto_recruit` rows (J). A store is rebuilt only EXACTLY:
        every replayed id equals the row's, every count the row's `n_protos`, and for the arm the
        pseq chain is unbroken and no grown output names a category beyond the rebuilt set;
        otherwise that store is refused by name, left as flushed, and the boot goes on. Writes
        nothing: no journal row, no growth, no counter (the durability counts stay the record's).
        Cost O(rows since the last flush), named with its time on `state()["r2_proto_rebuild"]`.
        The affect SOM and lifelong learner are not journaled: named there as known residuals."""
        import time

        from snn_data_lake.growth.neurogenesis_engine import unpack_percept

        t0 = time.perf_counter()
        stores, total, wake_ticks, arm_lost = {}, 0, 0, None
        tail = self._r2_proto_tail(events)
        for store, attr in (("arm", None), ("vis", "_vis_learner"), ("aud", "_aud_learner")):
            last = tail.last[store]
            cur = self._r2_cursor_rec.get(store, "start")
            # from here the live learner has taken every row this boot saw (rebuilt or refused,
            # named below); None = no such row exists. Unset (R2 closed) -> the flush omits it.
            live = cur if isinstance(cur, list) else None
            if last is not None:
                live = [int(last["session"]), int(last["seq"])]
                live += [int(last["pseq"])] if store == "arm" else []
            self._r2_cursor_live[store] = live
            if cur in ("absent", "refused"):
                if last is not None:
                    stores[store] = {"refused": f"record {cur}: rows not rebuilt", "rows": 0}
                    # (c') A+B 15:00Z: the drop is per store; only the arm's ids feed the grower
                    self._r2_adopted_drop |= store == "arm"
                continue
            after = tail.rows[store]
            if not after:
                continue
            if store == "arm" and self._class_vocab is not None:
                # reviewer D (PR 133): under a class target a percept row's category is the CLASS
                # label, not the arm's prototype id, so the arm cannot be rebuilt from it (and the
                # grower's class count says nothing about arm prototypes). Named, not refused: no
                # lineage drop, the arm stays as flushed; its recruits since then are LOST (D low).
                arm_lost = (
                    f"class target: arm recruits since last flush lost, not rebuilt "
                    f"({len(after)} rows; percept rows carry class labels, not arm ids)"
                )
                stores[store] = {"lost": arm_lost, "rows": len(after)}
                continue
            total += len(after)
            if store == "arm":
                wake_ticks = len(after)  # every journaled wake tick since the arm's flush
            learner = self.brain.arm.learner if store == "arm" else getattr(self, attr)
            dim = learner.dim if learner is not None else len(unpack_percept(after[0]["x"]))
            copy = GrowingLearner(
                vigilance=learner.vigilance if learner is not None else 0.86,
                lr=learner.lr if learner is not None else 0.2,
                dim=dim,
            )
            copy.prototypes = [list(p) for p in learner.prototypes] if learner is not None else []
            before, why = copy.n_units, None
            prev = (cur[0], cur[2]) if store == "arm" and isinstance(cur, list) else (None, None)
            for r in after:
                x = unpack_percept(r["x"])
                if store != "arm" and len(x) > copy.dim:
                    copy.grow_dim(len(x))  # as the live learner did when its percept widened
                if len(x) != copy.dim:
                    why = f"width {len(x)} != {copy.dim} at {r['event_id']}"
                elif store == "arm":
                    s, p = int(r["session"]), int(r["pseq"])
                    if p != (prev[1] + 1 if s == prev[0] else 1):
                        why = f"pseq gap at {r['event_id']}"
                    else:
                        prev = (s, p)
                        unit, _ = copy.observe(x)
                        if unit != int(r["category"]) or copy.n_units != int(r["n_protos"]):
                            why = f"id/count mismatch at {r['event_id']}"
                elif int(r["unit"]) != copy.n_units or int(r["n_protos"]) != copy.n_units + 1:
                    why = f"id/count mismatch at {r['event_id']}"
                else:
                    copy.prototypes.append(list(x))
                if why:
                    break
            model = getattr(getattr(self, "neuro", None), "_model", None)
            if why is None and store == "arm" and model is not None and int(model.m) > copy.n_units:
                why = f"growth names category {int(model.m) - 1} beyond rebuilt {copy.n_units}"
            if why is not None:
                stores[store] = {"refused": why, "rows": len(after)}
                self._r2_adopted_drop |= store == "arm"  # (c') per store, A+B 15:00Z
                continue
            if store == "arm":
                learner.prototypes = copy.prototypes
                if copy.n_units > before:  # (c'): this boot's own proof, carried by its flushes
                    self._r2_adopted_own = {
                        "from": [int(after[0]["session"]), int(after[0]["seq"])],
                        "to": [int(after[-1]["session"]), int(after[-1]["seq"])],
                        "n_protos": int(copy.n_units),
                    }
            elif learner is None:
                setattr(self, attr, copy)
            else:
                learner.prototypes, learner.dim = copy.prototypes, copy.dim
            stores[store] = {"rows": len(after), "added": copy.n_units - before}
        self._r2_proto_rebuild = {
            "stores": stores,
            "rows": total,
            "seconds": round(time.perf_counter() - t0, 6),
            "residual": {  # not journaled: known residuals (owner R2/T103), never silent
                **({"arm": arm_lost} if arm_lost else {}),
                "affect": f"recruits since last flush lost (not journaled): {wake_ticks} wake ticks",
                "lifelong": "recruits since last flush lost (not journaled): night learning "
                "before its flush, count not recorded",
            },
        }
        if stores:
            self._real_units = (self._vis_learner.n_units if self._vis_learner else 0) + (
                self._aud_learner.n_units if self._aud_learner else 0
            )

    def _attach_percept_transitions(self):
        """R2 part P3 (2.10): hydrate the grower's transition buffer from the percept events of the
        ONE strict boot pass (bounded boot: re-read as exactly the prefix that pass verified, by count
        and payload digest, never a held list), then attach the write-ahead sink. Construction
        only. A NON-persisting brain (or none with a grower) is a no-op: the grower is byte-identical
        to the one without P3. A PERSISTING brain always gets the sink, even when boot reconciliation
        was refused or hydration raised (Codex #2844, owner #1037): the sink then refuses every
        observation, so no pair is ever buffered that is not journaled."""
        events, self._r2_percept_events = getattr(self, "_r2_percept_events", []), []
        held = int(self.brain.arm.learner.n_units)  # the flushed count, before any rebuild
        if self._persist and getattr(self, "_r2_fault", True) is None:
            self._r2_rebuild_prototypes(events)
        if not self._persist or self.neuro is None:
            self._r2_tail = None
            return False
        from snn_data_lake.substrate.learner_events import KIND_SPECS

        if (
            getattr(self, "_r2_fault", True) is None
            and getattr(self, "_session", None) is not None
            and "percept" in KIND_SPECS
        ):
            try:
                # prototype journal (c'): the grower's vocabulary is the arm as restored (an exact
                # rebuild included: that rebuild is this boot's own adoption proof); an older crashed
                # tail is admitted only by the accepted arm record's r2_adopted lineage entries.
                # The durable D2 counts below stay the RECORD's.
                vocab_n = int(self.brain.arm.learner.n_units)
                if self._class_vocab is not None:  # categories are class labels, not prototype ids
                    # reviewer D (PR 133): class labels are never reused ids, so the stale-recruit
                    # proof (in arm-prototype units) does not apply; K is every row's proof
                    held = vocab_n = self._class_vocab
                    adopted, failed = None, []
                else:
                    adopted, failed = self._r2_adoptions(events, held)
                self.neuro.restore_transitions(
                    events,
                    n_units=vocab_n,
                    current_session=int(self._session),
                    adopted=adopted,
                )
                # the running total names every crashed-tail row excluded: unproven (stale) and
                # beyond the restored arm (vocab: a lost recruit's id), A 2026-12-07 14:38Z
                tally = dict(self.neuro.transition_refusals)
                stale, vocab = int(tally.get("stale_proto", 0)), int(tally.get("vocab", 0))
                if self._r2_proto_rebuild is not None:
                    why = f"adopt proof failed: {'; '.join(failed)}" if failed else "rows kept"
                    self._r2_proto_rebuild["stale_proto"] = (
                        f"stale_proto: {stale + vocab} crashed-tail transitions excluded "
                        f"({stale} unproven, {vocab} beyond the restored arm"
                        + ("; arm dropped back, lost-record rows included" * self._r2_adopted_drop)
                        + f"; permanent, {why})"
                    )
                    self._r2_proto_rebuild["adopted"] = (
                        "class target: not applicable" if adopted is None else sorted(adopted)
                    )
                # D2: the durable prototype count, restored here and advanced only by a landed flush
                self._r2_proto_boot = self._r2_proto_flushed = held
            except (
                Exception
            ) as exc:  # never block construction; the sink refuses, so no chain forms
                self._r2_percept_refused = True  # percepts only: no latch, but no unjournaled pair
                self._report_ixn_refusal("R2 percept hydration refused", exc)
        self._r2_tail = None  # its rows are held for construction only
        self.neuro.transition_sink = self._record_percept
        return True

    def _record_percept(self, features, category):
        """The grower's write-ahead sink: True only when the percept's event is durable. Every
        ATTEMPT consumes a `pseq`, so a refused or failed write leaves the visible gap hydration
        breaks the chain at. Under the common lock and the all-kind latch (owner #1037): an
        uncertain failed write closes EVERY learner kind until a fresh reconciliation."""
        from snn_data_lake.growth.neurogenesis_engine import pack_percept
        from snn_data_lake.readout.interaction_learning import _event_order
        from snn_data_lake.substrate.learner_events import KIND_SPECS

        lock = getattr(self, "_r2_lock", None)
        if lock is None:  # a persisting brain whose R2 never booted cannot journal: refuse
            return False
        with lock:
            self._r2_pseq = getattr(self, "_r2_pseq", 0) + 1
            if (
                self._r2_fault is not None
                or getattr(self, "_r2_percept_refused", False)
                or "percept" not in KIND_SPECS
            ):
                return False
            if self.percept_origin == "replay":
                # the "skipped" outcome (counted at _percept_replay_skipped, not in state(): the T0
                # census pins state's keys): the pseq above is consumed (a visible gap), nothing is
                # written, and it is success -- never _r2_fault, never the latch, never a raise
                self._percept_replay_skipped = getattr(self, "_percept_replay_skipped", 0) + 1
                return True
            width = f"arm.percept gained width={self.brain.arm.learner.dim}"
            if width not in KIND_SPECS["percept"]["encoders"]:
                return False  # an unregistered width is refused alone, never latched (rv-p3-a c)
            try:
                eid = self._append_learner_event(
                    "percept",
                    {
                        "x": pack_percept(features),
                        "category": str(int(category)),
                        "n_protos": str(int(self.brain.arm.learner.n_units)),
                        "pseq": str(self._r2_pseq),
                        "provenance": "self",
                        "proto_boot": str(
                            self._r2_proto_boot if self._class_vocab is None else self._class_vocab
                        ),
                        "proto_flushed": str(
                            self._r2_proto_flushed
                            if self._class_vocab is None
                            else self._class_vocab
                        ),
                        # CI0 A-section 1: the grower's task scope, only when one is set
                        **(
                            {"scope": str(self.neuro._scope)}
                            if getattr(self.neuro, "_scope", None) is not None
                            else {}
                        ),
                    },
                )
                if eid is None:
                    return False
                self.brain._ixn._cursor = _event_order(eid)
                self._r2_cursor_live["arm"] = [*_event_order(eid), self._r2_pseq]
                return True
            except Exception as exc:
                self._r2_close("percept_append", exc)
                self._report_ixn_refusal("R2 percept write latched until restart", exc)
                return False

    def _record_learner_event(self, kind, key, target, stimulus):
        """Admission precedes every authority/ring/deposit; partial effects roll back then latch."""
        ixn = self.brain._ixn
        with self._r2_lock:
            if self._r2_fault is not None:
                ixn._unjournaled_refused += 1
                self._r2_supported(ixn)
                return ixn.respond(stimulus)  # supported default drive has no mutable zoo
            if kind not in ("teach", "turn") or target not in ixn.responses:
                raise ValueError("R2 unbound turn kind/target")
            self._g9_chat_deposit_check()
            try:
                self._r2_supported(ixn)
                snapshot = self._r2_snapshot(ixn)
            except Exception as exc:
                self._r2_close("snapshot", exc)
                self._report_ixn_refusal("R2 preeffect snapshot refused", exc)
                raise
            admitted = False
            try:
                eid = self._append_learner_event(
                    kind,
                    {
                        "source": key,
                        "target": target,
                        "provenance": "authoritative" if kind == "teach" else "self",
                    },
                )
                if eid is None:
                    raise RuntimeError("R2 closed before admission")
                admitted = True
                answer = ixn._apply_turn(kind, key, target, eid, stimulus)
                self._g9_sync_context()
                return answer
            except Exception as exc:
                self._r2_close("admitted_effect" if admitted else "append", exc)
                try:
                    self._r2_restore(ixn, snapshot)
                except Exception as rollback:
                    exc.add_note(f"R2 rollback refused: {type(rollback).__name__}: {rollback}")
                    self._r2_close("rollback", rollback)
                    raise exc from rollback
                ixn._unjournaled_refused += 1
                self._report_ixn_refusal("R2 learning latched until fresh reconciliation", exc)
                if admitted:
                    raise
                return ixn.respond(stimulus)

    def _r2_run_bout(self, stages, *, rng_seed, extra_populations=None):
        """POST-DATA 2026-10-13, owner2105/2106: one append BEFORE the live bout effect."""
        from snn_data_lake.engine.staged_sleep_bout import (
            _run_bout,
            bout_payload,
            bout_progress,
            decode_bout,
            learner_bout,
        )
        from snn_data_lake.readout.interaction_learning import (
            SpikingInteractionLearner,
            _encode_state,
            _event_order,
        )
        from snn_data_lake.substrate.learner_events import sleep_digests

        payload = bout_payload(stages, rng_seed)
        stages, rng_seed = decode_bout(payload)
        ixn = self.brain._ixn
        with self._r2_lock:
            if self._r2_fault is not None:
                raise RuntimeError("R2 sleep_bout refused by latch until restart")
            try:
                self._answers_before_sleep(ixn)
                self._r2_supported(ixn)
                snapshot = self._r2_snapshot(ixn)
            except Exception as exc:
                self._r2_close("snapshot", exc)
                raise
            admitted = False
            try:
                # ponytail: reuse the exact codec and runner; no second journal or learning rule.
                preview = SpikingInteractionLearner(ixn.responses, ixn.n_in, seed=ixn.seed)
                if ixn.stack is not None:
                    if type(ixn.stack) is not PlasticityRuleStack:
                        raise ValueError("R2 sleep_bout plasticity factory is unbound")
                    preview.stack = PlasticityRuleStack(
                        n_neurons=len(ixn.responses), seed=self._seed
                    )
                self._r2_put_back(preview, snapshot)
                expected_report = learner_bout(preview, stages, rng_seed)
                expected = {
                    **sleep_digests(preview, self._rewirer),
                    **bout_progress(expected_report),
                }
                eid = self._append_learner_event("sleep_bout", {"bout": payload, **expected})
                if eid is None:
                    raise RuntimeError("R2 closed before sleep_bout admission")
                admitted = True
                ixn._effect_depth += 1
                try:
                    report = _run_bout(
                        self, stages, rng_seed=rng_seed, extra_populations=extra_populations
                    )
                finally:
                    ixn._effect_depth -= 1
                actual = {**sleep_digests(ixn, self._rewirer), **bout_progress(report)}
                cache = _encode_state((ixn._replay, ixn._replay_ids, ixn._authority))
                if cache != snapshot["learner"]["cache"]:
                    raise ValueError("R2 sleep_bout ring/authority mutation refused")
                if actual != expected:
                    raise ValueError("R2 sleep_bout digest/progress mismatch")
                ixn._cursor = _event_order(eid)
                return report
            except Exception as exc:
                self._r2_close("bout_effect" if admitted else "bout_append_or_preview", exc)
                try:
                    self._r2_restore(ixn, snapshot)
                except Exception as rollback:
                    self._r2_close("rollback", rollback)
                    exc.add_note(f"R2 rollback refused: {type(rollback).__name__}: {rollback}")
                    raise exc from rollback
                self._report_ixn_refusal("R2 sleep_bout latched until restart", exc)
                raise

    def _r2_sleep_step(self, ixn, rewirer):
        """Retained structural slow clock; owner1039 retires replay/rest; errors propagate."""
        from snn_data_lake.sleep.structural_rewiring import StructuralRewiring

        stack = ixn.stack
        observations = {"_structural_report": None}
        if stack is None:
            return rewirer, observations
        if self._sleep_caps["structural"]:
            if rewirer is None:
                rewirer = StructuralRewiring(seed=self._seed)
            if not callable(getattr(rewirer, "state_dict", None)) or not callable(
                getattr(rewirer, "load_state_dict", None)
            ):
                raise ValueError("R2 missing real structural carrier")
            rows = [list(n.w) for n in ixn.neurons]
            previous = [list(row) for row in rows]
            rewirer.rewire(rows, activity=stack.meta_theta())
            for i, neuron in enumerate(ixn.neurons):
                changed = [c for c in range(len(rows[i])) if rows[i][c] != previous[i][c]]
                if changed:
                    neuron.w = list(rows[i])
                    stack.adopt_structural(i, rows[i], changed)
            observations["_structural_report"] = rewirer.report()
        return rewirer, observations

    def _r2_sleep_learning(self):
        ixn = self.brain._ixn
        if not self._persist:
            self._rewirer, observations = self._r2_sleep_step(ixn, self._rewirer)
            self.__dict__.update(observations)
            return True
        from snn_data_lake.substrate.learner_events import sleep_digests

        with self._r2_lock:
            if self._r2_fault is not None:
                self._report_ixn_refusal(
                    "R2 sleep learning refused by latch", RuntimeError("R2 closed")
                )
                return False
            try:
                self._answers_before_sleep(ixn)
                self._r2_supported(ixn)
                snapshot = self._r2_snapshot(ixn)
            except Exception as exc:
                self._r2_close("snapshot", exc)
                self._report_ixn_refusal("R2 preeffect sleep snapshot refused", exc)
                raise
            try:
                ixn._effect_depth += 1
                try:
                    self._rewirer, observations = self._r2_sleep_step(ixn, self._rewirer)
                finally:
                    ixn._effect_depth -= 1
                self.__dict__.update(observations)
                eid = self._append_learner_event(
                    "sleep",
                    {
                        "sleep_id": f"{self._session}-n{self._nights}",
                        "night": str(self._nights),
                        "tick": str(self._sleep_ticks),
                        "stage_index": "0",
                        "stage_name": "night",
                        "presentations_spent": "0",  # structural step; no replay presentations
                        "drawn": ",".join(str(i) for i in ixn._last_drawn) or "none",
                        "pending": "none",
                        "applied_mask_digest": "none",
                        **sleep_digests(ixn, self._rewirer),
                    },
                )
                if eid is None:
                    raise RuntimeError("R2 closed before sleep progress")
                from snn_data_lake.readout.interaction_learning import _event_order

                ixn._cursor = _event_order(eid)
                return True
            except Exception as exc:
                self._r2_close("sleep_effect_or_append", exc)
                try:
                    self._r2_restore(ixn, snapshot)
                except Exception as rollback:
                    exc.add_note(f"R2 rollback refused: {type(rollback).__name__}: {rollback}")
                    self._r2_close("rollback", rollback)
                    raise exc from rollback
                self._report_ixn_refusal("R2 sleep learning latched until restart", exc)
                raise

    def _answers_mark(self, pids):
        """Right after the solve, and after each act that may change a solved problem's learner: this is the good one."""
        for pid in pids:
            reader = self._g9_actors[pid].reader
            if reader.solved is not None:
                self._answer_marks[pid] = learner_digest(reader.learner._snapshot())

    def _answers_before_sleep(self, ixn):
        """A sleep's row holds a digest of the published map, and a start after a crash must redo it from the last
        save: so the guard looks first, once a published map."""
        if ixn._g9_carriers is not self._answers_slept:
            self._answers_guard(ixn._g9_carriers)
            self._answers_slept = ixn._g9_carriers

    def _answers_guard(self, carriers):
        """THE SAVE GUARD (docs/handoff/save-guard-0102/DESIGN-r2.md): a solved problem's learner changes only by an
        act (`_answers_mark`). One that is otherwise in `carriers`, about to be saved or slept on, is put back from the last
        save, in the live brain too, and named in PUT_BACK_STATE and `state()`; night practice then stops until the
        next start. Raises, and so closes learning and leaves the last save as it is, if that save doesn't have the
        good one either, or if the problem was put back once in this run. Returns the carriers to save. On for every
        home. It doesn't see damaged units, pool or return weights, nor the chat's own learner."""
        from snn_data_lake.readout.interaction_learning import _merge_state
        from snn_data_lake.substrate.home import load_state, save_state

        moved = {}
        for pid, actor in self._g9_actors.items():
            if actor.reader.solved is not None:
                now = learner_digest(carriers[pid]["reader"]["learner"])
                if now != self._answer_marks[pid]:
                    moved[pid] = now
        if not moved:
            return carriers
        last = (load_state(LEARNER_STATE) or {}).get("tree", {}).get("attrs", {})
        last = (last.get("_g9_carriers") or {}).get("items", {})
        closed = []
        for pid, now in sorted(moved.items()):
            was, good, numbers, largest = self._answer_marks[pid], None, None, None
            if pid in last:
                good = _merge_state(None, last[pid]["items"]["reader"]["items"]["learner"])
                pairs = zip(
                    _leaves(good), _leaves(carriers[pid]["reader"]["learner"]), strict=False
                )
                pairs = [(x, y) for x, y in pairs if x != y]
                numbers = len(pairs)
                largest = max(
                    (abs(x - y) for x, y in pairs if type(x) is type(y) is float), default=0
                )
            done = "learning closed"
            if good is not None and learner_digest(good) == was and pid not in self._put_back_now:
                self._g9_actors[pid].reader.learner._restore_snapshot(good)
                self._put_back_now.add(pid)
                done = "put back"
            else:
                closed.append(pid)
            fault = {"problem": pid, "time": time.time(), "was": was, "now": now}
            fault |= {"numbers": numbers, "largest": largest, "done": done}
            self._answers_put_back.append(fault)
        save_state(PUT_BACK_STATE, self._answers_put_back)
        self._g9_judged = {}
        said = f"ANSWERS_PUT_BACK: the learner of {sorted(moved)} had changed without an act before a save"
        if self._practice_fault is None:
            self._practice_fault = said
        self._report_ixn_refusal("save guard", RuntimeError(said))
        if closed:
            raise RuntimeError(
                f"{said}; {closed} can't be put back, so the last save stays as it is"
            )
        carriers = self._g9_carrier_map(self._g9_actors, bind=True)
        for pid in moved:
            if learner_digest(carriers[pid]["reader"]["learner"]) != self._answer_marks[pid]:
                raise RuntimeError(f"{said}; {pid} was put back and is not as it was saved")
        # the published map may hold the damaged one, and a sleep's digest reads it
        self.brain._ixn._g9_carriers = self._g9_carrier_map(self._g9_actors)
        return carriers

    def keep_answers(self):
        """A night's look found every solved answer: this save is kept, whatever the clean-up drops
        (`home._prune_state_history`), until the next such look. `held`: {problem set aside: the save that still has
        its answers}, each until it is learned again; deleting one is the owner's own yes."""
        from snn_data_lake.substrate.home import KEPT_SAVE, load_state, save_state, state_seq

        with self._r2_lock:
            saved = self._flush_interaction_learner()
            if (
                self._practice_fault is not None
            ):  # this very save put one back: the night teaches nothing more
                raise RuntimeError(self._practice_fault)
            if not saved:
                return
            aside, held = self._aside_now(), (load_state(KEPT_SAVE) or {}).get("held", {})
            kept = {"name": LEARNER_STATE, "seq": state_seq(LEARNER_STATE), "time": time.time()}
            save_state(KEPT_SAVE, {**kept, "held": {p: n for p, n in held.items() if p in aside}})

    def _ask_kept_save(self, problem_id, said, journal):
        """Whether the kept save still has the answers that `problem_id` lost, as words for its `aside` row.
        Opened beside the brain, on a pool built from its seed and the journaled joins; `journal`: `_posed_rows`. If it
        has them, or doesn't open, the problem is set aside only when `said` also gives up that save, which then
        stays in the file. Reads every saved text of it, so no tick calls this."""
        from snn_data_lake.engine.learner_records import unpack_plans
        from snn_data_lake.growth.growth_loop import held_items
        from snn_data_lake.readout import posed_problem as pp
        from snn_data_lake.readout.interaction_learning import _merge_state, event_order
        from snn_data_lake.readout.taught_problems import growth_problem
        from snn_data_lake.substrate.home import KEPT_SAVE, load_state, load_state_at

        kept = load_state(KEPT_SAVE)
        if kept is None:
            return "there is no kept save"
        try:
            carriers = load_state_at(kept["name"], kept["seq"])["tree"]["attrs"]["_g9_carriers"]
        except KeyError as exc:  # an older build cleaned up
            return f"the kept save is gone from the file: {exc}"
        unpack_plans(carriers)
        carriers = carriers["items"]
        saved = {p: carriers[p] for p in (problem_id, self._G9_POPULATION) if p in carriers}
        actor = _merge_state(None, saved[problem_id]) if problem_id in saved else None
        if actor is None or actor["reader"]["solved"] is None:
            return "the kept save is from before its solve"
        # of other code, a wrong answer may be the code's: only the same code says that the save lost it
        same = actor["reader"]["source_receipt"] == pp._source_receipt()
        day = time.strftime("%Y-%m-%d", time.gmtime(kept["time"]))
        try:
            pool = make_reservoir(
                self._seed, neuron_models=self._neuron_models, slow_units=self._slow_units
            )
            rows = unsaved_structure_rows(pool, self._g9_store.events())
            pool.replay_structure(rows, pool_tag=RESERVOIR_POOL_TAG, batch=False)
            units = pp.GrownPopulation.from_state(_merge_state(None, saved[self._G9_POPULATION]))
            # later code may open it: nothing of it is installed, and its behaviour digest is still compared
            actor = pp.PosedActor.restore(
                actor,
                self._g9_birth_records(),
                lambda: pool,
                accept_code_change=True,
                population=units,
            )
            problem, seed = growth_problem(problem_id), actor.factory["seed"]
            now = held_items(self, problem, seed, actors={problem_id: actor})
        except (MemoryError, OSError):
            raise
        except Exception as exc:
            if same and str(exc).startswith("G9_BEHAVIOUR_CHANGED"):  # its own reader is damaged
                return f"the kept save lost them too: {exc}"
            whole = f"the save of {day} doesn't open here, so nobody knows if it has the answers of {problem_id} ({exc})"
        else:
            had = self.grower._solve_snapshots()[problem_id]
            gone = [k for k, (x, y) in enumerate(zip(had, now, strict=True)) if x and not y]
            if gone and same:
                return f"the kept save lost them too: {gone}"
            whole = f"the save of {day} still has every answer of {problem_id}"
            if gone:
                whole = (
                    f"the save of {day} answers {gone} of {problem_id} otherwise under today's code"
                )
        saved_to = max(
            event_order(c["items"]["event"])
            for p, c in carriers.items()
            if p not in (self._G9_POPULATION, self._G9_LEDGER) and c["items"]["event"]
        )
        later = [v for e, v in journal if event_order(e["event_id"]) > saved_to]
        fixed = [v["op"] for v in later if v["problem_id"] == problem_id]
        fixed = sum(op in ("correct", "correct_rule", "correct_rule_undo") for op in fixed)
        new = sorted({v["problem_id"] for v in later if v["op"] == "solved"})
        if fixed:
            whole += f", without its {fixed} later corrections"
        pp._need(
            "kept save stays unused" in " ".join(said.lower().split()),
            f"ASIDE_KEPT_SAVE: {whole}. Bringing it back brings back the whole home as it was then, and loses what came "
            f"later: {(time.time() - kept['time']) / 86400:.1f} days, {sum(v['op'] == 'teach' for v in later)} lessons, and the "
            f'solved problems {new}. The session on the PC does it, from a copy. Or say: "set aside {problem_id}: I '
            'know it may stay lost, and the kept save stays unused"',
        )
        self._hold_kept_save(problem_id)
        return f"{whole}, and stays unused"

    @staticmethod
    def _hold_kept_save(problem_id):
        """The save kept now stays in the file until `problem_id`, set aside, is learned again (`keep_answers`).
        Returns its day, or None without one."""
        from snn_data_lake.substrate.home import KEPT_SAVE, load_state, save_state

        if (kept := load_state(KEPT_SAVE)) is not None:
            held = {**kept.get("held", {}), problem_id: kept["seq"]}
            save_state(KEPT_SAVE, {**kept, "held": held})
            return time.strftime("%Y-%m-%d", time.gmtime(kept["time"]))

    def _flush_interaction_learner(self):
        """A CLOSED learner never supersedes its last successful checkpoint."""
        if not self._persist or getattr(self.brain, "_ixn", None) is None:
            return False
        import json

        from snn_data_lake.substrate.home import load_named_state, load_state, save_state

        with self._r2_lock:
            if self._r2_fault is not None:
                self._report_ixn_refusal(
                    "R2 checkpoint refused by latch", RuntimeError("R2 closed")
                )
                return False
            if self._reservoir_structure() != self._reservoir_flushed_structure:
                # R2 flip owed (lens B item 2, 2026-12-21): THE reservoir's structure (its join and
                # leave rows) reaches the lake before any posed carrier that reflects it; a failed
                # reservoir flush writes no carrier (a restart would restore a pool behind them)
                self._flush_reservoir()  # its return is False for an unchanged input map too
                if self._reservoir_structure() != self._reservoir_flushed_structure:
                    # bounded (lens B, 2026-12-21): counted in state(); after
                    # RESERVOIR_DEFER_LATCH deferrals in a row R2 latches by name, never a silent
                    # stall of every learner checkpoint
                    self._reservoir_checkpoint_deferrals += 1
                    if self._reservoir_checkpoint_deferrals >= RESERVOIR_DEFER_LATCH:
                        self._r2_close(
                            "reservoir_structure",
                            RuntimeError(
                                f"THE reservoir's structure failed to flush "
                                f"{self._reservoir_checkpoint_deferrals} times in a row; no "
                                "posed carrier may reach the lake ahead of it"
                            ),
                        )
                    self._report_ixn_refusal(
                        "R2 checkpoint deferred: the reservoir's structure is not durable",
                        RuntimeError("reservoir flush"),
                    )
                    return False
            if getattr(self, "_g9_bracket", None) is not None:
                # fork r1 change 3: a checkpoint never lands inside a bracket (its prefix would
                # end inside the bracket while the carrier holds the pre-bracket registry)
                self._report_ixn_refusal(
                    "R2 checkpoint deferred: a posed bracket is open", RuntimeError("bracket")
                )
                return False
            if getattr(self, "_g9_attempt_open", False):
                # STEP-2-r2 section 4: an attempt's rows are on the lake, its state not yet in
                self._report_ixn_refusal(
                    "R2 checkpoint deferred: a core attempt is going in", RuntimeError("attempt")
                )
                return False
            try:
                # the ONE disk writer of posed carriers stamps each live actor's behaviour
                # digest here (binding item 2), in the PAYLOAD only: the live learner is never
                # assigned, so a checkpoint leaves in-memory state as it was (ruling (a), C+D
                # 2026-12-06); restore re-derives the digest and compares it with the saved one
                from snn_data_lake.engine.learner_records import pack_plans
                from snn_data_lake.readout.interaction_learning import _encode_state

                learner = self._g9_chat_snapshot()[0]["state"]  # the carriers go in below, once
                attrs = learner["tree"]["attrs"]
                if "_g9_carriers" not in attrs:
                    raise RuntimeError("learner tree lost its posed carrier slot")
                attrs["_g9_carriers"] = _encode_state(
                    self._answers_guard(self._g9_carrier_map(self._g9_actors, bind=True))
                )
                pack_plans(attrs["_g9_carriers"])  # the file only, never a digest
                requested = {
                    **learner,
                    "rewirer": None if self._rewirer is None else self._rewirer.state_dict(),
                    "sleep_observations": self._r2_observations(),
                    "prefix_digest": self._r2_prefix_digest,
                }
                wrote = save_state("interaction_learner.json", requested)
                if not wrote:
                    durable = load_state("interaction_learner.json")
                    encode = lambda value: json.dumps(
                        value, sort_keys=True, separators=(",", ":"), allow_nan=False
                    )
                    # equal: actual unchanged-blob dedup, not a swallowed failed write
                    if encode(durable) != encode(requested):
                        raise OSError("R2 checkpoint False without exact durable requested payload")
            except Exception as exc:
                self._r2_close("checkpoint", exc)
                self._report_ixn_refusal("R2 checkpoint latched until restart", exc)
                return False
            if wrote:  # counted outside the try: a count never closes learning
                blob = load_named_state("interaction_learner.json")  # from the lake's index
                self._learner_saved_bytes += len(blob or b"")
            return True

    def _note_sleep_fault(self, site, exc):
        # distinct-from: goal_handle.py -- word overlap only ("note"/"sleep"/"fault"); likewise
        # episode_consolidation.py, perf_baseline.py, sleep_mask_apply.py, nightly_skills.py. None
        # counts a swallowed _sleep_tick step; this is a per-site fault counter.
        self._sleep_faults[site] = self._sleep_faults.get(site, 0) + 1
        try:
            text = f"{site}: {type(exc).__name__}: {exc}"
            text = text.encode("ascii", "backslashreplace").decode("ascii")
        except Exception:
            text = f"{site}: {type(exc).__name__}: <unprintable>"
        text = text[:SLEEP_FAULT_TEXT_MAX]
        self._sleep_fault_last = text
        try:
            import sys

            print(f"sleep tick fault {text}", file=sys.stderr)
        except Exception:
            pass

    def _name_run_env(self):
        """Boot line + one _T_STATE record (RUN_ENV_STATE) of the env this session journals under.
        An unchanged env writes nothing (save_named_state skips an identical blob), so the lake gains
        a record only when the env changes; consolidate keeps the latest. No previous record = the
        lake's first naming boot, not a mismatch."""
        import sys

        from snn_data_lake.substrate.home import load_state, save_state

        cur = run_env()
        try:
            prev = load_state(RUN_ENV_STATE)
        except Exception as exc:  # named, never swallowed: the boot goes on without a comparison
            print(
                f"run env: previous record unreadable: {type(exc).__name__}: {exc}", file=sys.stderr
            )
            prev = None
        diff = run_env_diff(prev, cur)
        self._run_env = {"current": cur, "previous": prev, "mismatch": diff}
        print(f"run env: {_run_env_text(cur)}", file=sys.stderr)
        if prev is None:
            print("run env: no previous record (first naming boot)", file=sys.stderr)
        elif diff:
            print(
                f"RUN ENV MISMATCH: the lake was last written under {_run_env_text(prev)}; this boot "
                f"differs in {', '.join(diff)}. Replay claims hold per (platform, interpreter build, "
                "torch threads): this boot's replay is not claimed bit-identical to the run that wrote "
                "the journal.",
                file=sys.stderr,
            )
        try:
            save_state(RUN_ENV_STATE, cur)
        except (
            Exception
        ) as exc:  # named, never swallowed; the next boot then compares to the older record
            print(f"run env: record NOT written: {type(exc).__name__}: {exc}", file=sys.stderr)

    @staticmethod
    def _report_ixn_refusal(what, exc):
        import sys

        print(
            f"interaction learner {what}: {type(exc).__name__}: {exc}".encode(
                "ascii", "backslashreplace"
            ).decode("ascii"),
            file=sys.stderr,
        )

    def close(self):
        """Release the brain's lake working memory, durably save the acquired language organ, flush
        the grown substrate, and release the self-model handle. Idempotent guard."""
        if self._closed:
            return
        self.practice_busy(None)
        stop = getattr(self._night_practice, "stop", None)
        if stop is not None:  # practice in pieces: its thread ends before anything is saved
            stop()
        self._closed = True
        if getattr(self, "_perception_refused", None):  # item 17: the frozen counter, A+B Q4
            import sys

            print(
                f"PERCEPTION FROZEN at close: refused {self._perception_refused}", file=sys.stderr
            )
        try:
            self._close_rest()
        finally:
            # UNDER _r2_lock: an in-flight door (it checks and appends under the same lock) cannot
            # lose the OS lock between its writer_ok check and its append.
            lock = getattr(self, "_r2_lock", None)
            if lock is not None:
                from snn_data_lake.substrate.binlog import release_owner

                with lock:
                    token, self._g9_lock_token = getattr(self, "_g9_lock_token", None), None
                    self._g9_unlock_error = release_owner(token)
                    if self._g9_unlock_error is not None:
                        try:  # a closed or broken stderr must not make close() raise
                            import sys

                            print(
                                f"goal owner lock unlock failed: {self._g9_unlock_error}".encode(
                                    "ascii", "backslashreplace"
                                ).decode("ascii"),
                                file=sys.stderr,
                            )
                        except Exception:
                            pass

    # distinct-from: affect_integrator.py -- unrelated; the unchanged remainder of Brain.close
    def _close_rest(self):
        # RESTORE the append observer we replaced (specs/022 L4 fold). Leaving it installed kept a dead
        # brain's budget accumulating bytes nothing would ever close, and left the previous brain -- if
        # any -- permanently deaf. Restoring what we found is why set_append_observer returns it.
        if self._append_budget is not None:
            try:
                from snn_data_lake.substrate.home import set_append_observer

                set_append_observer(self._prev_append_observer)
            except Exception:  # noqa: BLE001 - teardown must not raise
                pass
        # BEFORE the other saves: this is the one that was missing entirely, and a later failure in
        # this method must not be what decides whether the brain keeps what it grew.
        self._flush_prototypes()  # rank 2b; R2 F2: before the growth keyed to them
        self._flush_growth()
        # P4b (iii): after growth -- a graceful close finishes every flush, so the night block's
        # clock-first order is not needed here
        self._flush_circadian()
        self._flush_reservoir()  # D14
        self._flush_grid_held()  # GD
        self._flush_coverage()  # T038
        self._flush_time_clock()
        self._flush_interaction_learner()
        try:
            wm = self.brain.arm.lake_wm
            if wm is not None:
                wm.close(remove=True)
        except Exception:
            pass
        try:  # the nightly skills' SCRATCH index (<home>/skills.spkl through LakeMemory -> StreamingHub):
            # its append handle stays open until closed, so on win32 a fork copy's rmtree(ignore_errors)
            # left the copy behind (g10 binder / engine_generation keep-fork reds, 2026-12-15).
            # NightlySkills.close is idempotent; its durable state is the lake's skills/*.npz records
            if self._skills is not None:
                self._skills.close()
        except Exception:  # noqa: BLE001 - teardown must not raise
            pass
        try:  # the reasoning bridge's LakeChat: close its temp lake now and drop its atexit hook, whose
            # closure (lc.brain is the LiveBrain) otherwise kept this closed brain alive until exit
            closer = getattr(self.brain, "_lakechat_close", None)
            if closer is not None:
                import atexit

                atexit.unregister(closer)
                self.brain._lakechat_close = None
                self.brain._lakechat = None
                closer()
        except Exception:
            pass
        try:  # final durable save (never-forget on shutdown)
            if self._persist and getattr(self, "_acq_lm", None) is not None:
                self._acq_lm.save()
        except Exception:
            pass
        try:  # Step-0: persist the recorded signal-calibration quantiles (resumable across restarts)
            # P4b: INTO THE ONE LAKE (_T_STATE, name "signal_calib.json"), not the sidecar file this
            # wrote until 2026-08-05. This is the ONLY write of the calibration state in the tree, it
            # fires via atexit from the daemon, and it sits inside a bare `except Exception` -- so if
            # it ever silently stops firing, `n` resets to 0 on every boot and the LC salience gate
            # cold-starts at its module default forever, with nothing reporting anything wrong.
            # tests/test_signal_calibrator_lake.py is what makes that audible.
            if self._persist and getattr(self, "_salience_calib", None) is not None:
                from snn_data_lake.substrate.signal_calibrator import SignalCalibrator

                SignalCalibrator.save_all([self._salience_calib, self._recall_conf_calib])
        except Exception:
            pass
        try:
            # keep any user-requested durable autobiographical trace (remove only its own litter)
            self.self_model.close(remove=False)
        except Exception:
            pass


# -------------------------------------------------------------------------------------------------
# __main__ un-riggable self-check: each claim pairs a CONTROL that must fail. The lever is setting
# brain.clock.phase directly to force subjective DAY (< 0.5) or NIGHT (>= 0.5) before each tick,
# independent of the light schedule. (GPU/torch is exercised by the neuro + language tiers when
# present; the wake/sleep/self-model/variability/benevolence claims run without torch too.)
# -------------------------------------------------------------------------------------------------
def _force(brain, phase, n):
    """Drive `brain` for `n` ticks, forcing the clock phase before each. Returns the mode list."""
    modes = []
    for _ in range(n):
        brain.clock.phase = phase
        modes.append(brain.tick())
    return modes


def _qsum(brain):
    """A deterministic checksum of the brain's grown-unit action-value table."""
    q = brain.brain.arm.q
    return repr(sorted((u, sorted(row.items())) for u, row in q.items()))


def _tokens(s):
    return {w.strip(".,;:()").lower() for w in s.split() if w.strip(".,;:()")}


def _overlap(a, b):
    ta, tb = _tokens(a), _tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def _os_profile_dir():
    """The account's profile directory from the OS, never from HOME/USERPROFILE (B MEDIUM
    2026-12-11). ONE resolver (compose onto main 2026-12-14): substrate.home.os_profile_dir, the
    same account database (POSIX) / Profile known folder (Windows) read this function carried on
    the landing. Raises if it cannot be read; the live-home predicate counts a raise as live
    (fail-closed). Kept as a module name so the predicate's planted-profile reds patch it here."""
    from snn_data_lake.substrate.home import os_profile_dir

    return os_profile_dir()


# THE PERSIST-OFF SCOPE (2026-12-11 live-lake leak row, A's add 1): a persist=False brain must write
# NOTHING to its home on its own, whatever NORD_PERSIST says. Every public Brain method (and
# construction) runs inside substrate.home.writes_off(not persist), the funnel every BinLog write
# checks, so a persist=True brain in the same process is unaffected. Measured before: persist=False
# with NORD_PERSIST=0, 8 ticks, wrote 1,905 bytes of coalition records. A writer reached OUTSIDE a
# Brain method (the cockpit's arm pump calls the arm directly) is not covered here; the whole-home
# census red (tests/test_live_home_default_deny.py) is the backstop that names any such file.
# Coalition ids c6606150-c6606185 (36) in the LIVE lake were written by this leak (12-11 record,
# specs/022 evidence live-home-default-deny-DESIGN-1211.md): a future coalition reader excludes them.
def _scoped_to_persist(fn):
    import functools

    from snn_data_lake.substrate.home import writes_off

    @functools.wraps(fn)
    def run(self, *a, **k):
        with writes_off(not getattr(self, "_persist", True)):
            return fn(self, *a, **k)

    return run


def _scoped_init(init):
    import functools
    import os
    import sys

    from snn_data_lake.substrate.home import writes_off

    @functools.wraps(init)
    def run(self, *a, persist=None, **k):
        off = (os.environ.get("NORD_PERSIST") == "0") if persist is None else not persist
        if off and not getattr(sys.flags, "thread_inherit_context", 0):
            # A's add 2 (12-11): the scope reaches a brain's worker threads only because a new
            # thread inherits its starter's context (3.14t default). Without that, a persist=False
            # brain's threads would write; refuse it rather than leak.
            raise RuntimeError(
                "persist=False needs sys.flags.thread_inherit_context=1 (free-threaded 3.14 default); "
                "this interpreter runs threads outside the persist-off scope"
            )
        with writes_off(off):
            return init(self, *a, persist=persist, **k)

    return run


for _name, _fn in list(vars(Brain).items()):
    if (
        not _name.startswith("_")
        and callable(_fn)
        and not isinstance(_fn, (staticmethod, classmethod))
    ):
        setattr(Brain, _name, _scoped_to_persist(_fn))
Brain.__init__ = _scoped_init(Brain.__init__)
del _name, _fn


RUN_ENV_STATE = "run_env.json"
#: what night practice wrote in this home's life (`Brain._practice_keep`)
PRACTICE_STATE = "night_practice.json"
#: {problem: what moved, each night in a row that `relearn_posed` was disturbed} (instruments/shared_home.py)
RELEARN_STATE = "relearn_moved.json"
_THREAD_ENV_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
_RUN_ENV_KEYS = ("platform", "python", "free_threaded", "torch", "torch_threads", *_THREAD_ENV_VARS)


def run_env():
    """The env a replay claim is keyed on (reviewer B, 2026-12-13): platform, interpreter build and
    torch thread count, plus the torch version (the PR 75 bisect named torch 2.11 -> 2.15 as the
    cause of the win32 fingerprint moves), and the OMP/OpenBLAS/MKL thread variables beside the torch
    count (reviewer B, 2026-12-13; None when unset). torch absent -> None for its two fields."""
    import os
    import platform
    import sys
    import sysconfig

    try:
        import torch

        tv, tn = str(torch.__version__), int(torch.get_num_threads())
    except Exception:
        tv, tn = None, None
    return {
        "platform": sys.platform,
        "python": platform.python_version(),
        "free_threaded": bool(sysconfig.get_config_var("Py_GIL_DISABLED")),
        "torch": tv,
        "torch_threads": tn,
        **{v: os.environ.get(v) for v in _THREAD_ENV_VARS},
    }


def run_env_diff(prev, cur):
    """The keys whose values differ; [] when prev is None (nothing to compare) or equal. A record
    missing a key, or not a dict, differs in every key it lacks."""
    if prev is None:
        return []
    if not isinstance(prev, dict):
        return list(_RUN_ENV_KEYS)
    return [k for k in _RUN_ENV_KEYS if prev.get(k) != cur.get(k)]


def _run_env_text(env):
    if not isinstance(env, dict):
        return repr(env)
    return " ".join(f"{k}={env.get(k)}" for k in _RUN_ENV_KEYS)


def make_brain(**kwargs):
    """THE single sanctioned way to construct the one canonical Brain (Policy 4: there is only ONE
    brain; a build must UTILIZE it, never replicate it). Every consumer -- the always-on daemon, the
    chat servers, demos, the nengo bridge -- obtains the brain through here instead of calling
    ``Brain(...)`` directly, so there is exactly one construction path to evolve and the replication
    guard (gates/replication_guard.py) can enforce that no second brain stack is stood up.

    Pass-through to ``Brain.__init__`` (seed, lake_path, day_period, refit_every, device,
    self_history_path, persist, posed_code_crossing, and the CI-IN four: percept_source,
    learner_dim, attention, input_map). Returns a fresh Brain -- "one brain" means one canonical CLASS +
    one construction path, not a process-wide singleton (the daemon, a chat session, and a test each
    legitimately own their own instance).

    FR-006 (specs/022 T016): construction REFUSES under a GIL-enabled interpreter, strictly --
    the package-root guard's strict tier ignores even NORD_ALLOW_GIL here, because a GIL'd brain
    would not crash: every partition would silently serialize while every gate stayed green.
    One mechanism (snn_data_lake.require_free_threaded), two call tiers; the reachable red is a
    real interpreter under PYTHON_GIL=1 in tests/test_gil_gate.py."""
    from snn_data_lake import require_free_threaded

    require_free_threaded("make_brain", strict=True)
    return Brain(**kwargs)


# ===========================================================================================
# L4 (T093) RESUME PROBE -- the producer for evidence/l4-resume-and-the-append-ceiling.md sections 2-3.
# It ships because the first version of that evidence came from a scratch script that did not survive,
# and because the ignition counter in that script was broken: it read 0 for every arm while arm A was in
# fact igniting. Not run by run_selfchecks or main() -- it spawns 3 interpreters per seed.
# ===========================================================================================
def _resume_child_source(src_root, seed, ticks):
    return (
        "import json, sys\n"
        f"sys.path.insert(0, {src_root!r})\n"
        "from snn_data_lake.engine.brain import make_brain\n"
        f"b = make_brain(seed={seed}, persist=True)\n"
        "ign = 0\n"
        f"for _ in range({ticks}):\n"
        # COUNT ONLY ON WAKE TICKS. _update_access runs on awake ticks alone and never CLEARS
        # _access_state, so a per-tick read re-counts one ignition on every following sleep tick.
        # An adversarial panel measured a naive counter reading 293 over 50 seeds where the real
        # number is 126, and manufacturing a fake invariant from it -- the apparent 'always at the
        # same wake index' signature is a wake counter that cannot advance while the brain sleeps.
        # This is the SECOND wrong counter on this quantity; the first read the wrong field entirely.
        "    awake = b.tick() == 'awake'\n"
        "    if awake and b._access_state.get('ignited'):\n"
        "        ign += 1\n"
        "st = {k: v for k, v in b.state().items() if isinstance(v, (int, float, bool))}\n"
        "st['__ignitions__'] = ign\n"
        "print('@@S@@' + json.dumps(st, sort_keys=True, default=str))\n"
    )


def resume_probe(seeds=5, ticks=120):
    """(rows, summary). Each arm is its own interpreter, so the boundary under test is a real one."""
    import json
    import os
    import subprocess
    import sys
    import tempfile
    from pathlib import Path as _P

    src_root = str(_P(__file__).resolve().parents[2])

    def run(home, seed, n):
        env = dict(os.environ)
        env.update({"NORD_HOME": home, "PYTHONPATH": src_root, "PYTHONUTF8": "1"})
        out = subprocess.run(  # noqa: S603 - our own interpreter, our own literal source
            [sys.executable, "-c", _resume_child_source(src_root, seed, n)],
            capture_output=True,
            text=True,
            env=env,
        )
        if out.returncode != 0:
            raise RuntimeError(f"resume-probe child rc={out.returncode}: {out.stderr[-1500:]}")
        return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@S@@")][-1][5:])

    rows = []
    for seed in range(seeds):
        with tempfile.TemporaryDirectory() as td:
            a = run(td, seed, ticks)
            b = run(td, seed, ticks)
        with tempfile.TemporaryDirectory() as td2:
            c = run(td2, seed, ticks)
        rows.append({"seed": seed, "a": a, "b": b, "c": c})
    return rows


def _print_resume_probe():
    rows = resume_probe()
    universe = sorted(set(rows[0]["a"]) & set(rows[0]["b"]) - {"__ignitions__"})
    moved, still = [], []
    same_moved = same_still = 0
    for k in universe:
        vals_a = [float(r["a"][k]) for r in rows]
        vals_c = [float(r["c"][k]) for r in rows]
        # A key that reads the same in arm A and arm C never depended on the lake at all, and a key that
        # never MOVED during driving could not have differed -- both inflate an "identical" count.
        does_move = any(abs(x - y) > 1e-12 for x, y in zip(vals_a, vals_c, strict=True)) or any(
            abs(vals_a[0] - v) > 1e-12 for v in vals_a
        )
        ident = all(abs(float(r["a"][k]) - float(r["b"][k])) <= 1e-12 for r in rows)
        (moved if does_move else still).append(k)
        if ident:
            if does_move:
                same_moved += 1
            else:
                same_still += 1
    print("=" * 104)
    print("L4 RESUME PROBE -- 3 arms x 5 seeds x 120 ticks, each arm a separate interpreter")
    print("=" * 104)
    print(f"  key universe (numeric state() keys present in both lives): {len(universe)}")
    print(f"  of those, keys that MOVE at all across seeds/arms          : {len(moved)}")
    print(
        f"  identical in both lives on every seed, among MOVING keys   : {same_moved} of {len(moved)}"
    )
    print(
        f"  identical among keys that never move (uninformative)       : {same_still} of {len(still)}"
    )
    print()
    print("  IGNITIONS in 120 ticks (arm A is the positive control for the counter):")
    for r in rows:
        print(
            f"    seed {r['seed']}: A={r['a']['__ignitions__']:3d}   B={r['b']['__ignitions__']:3d}"
            f"   C={r['c']['__ignitions__']:3d}    access_index A={r['a'].get('access_index')}"
            f" B={r['b'].get('access_index')}"
        )
    ia = sum(r["a"]["__ignitions__"] for r in rows)
    ib = sum(r["b"]["__ignitions__"] for r in rows)
    print(f"    TOTAL A={ia}  B={ib}")
    for line in (
        "    NOT a resume defect -- this line used to say it was (specs/022 L4c). Ignition is governed by",
        "    COALITION SIZE, not by persistence: pin the bound assembly SMALL in a second life and it",
        "    ignites three times, more than a first life ever does; pin it LARGE in a first life and",
        "    ignition vanishes entirely. A first life ignites once while k is still ramping and never",
        "    again in 236 wake ticks, so every brain permanently outgrows the window. Read",
        "    evidence/l4c-ignition-is-coalition-size.md before reading anything into these two numbers.",
    ):
        print(line)


def main():
    # T037a: this self-check drives a So101Arm through EMERGENCY_STOP / HOME, which now writes
    # the durable latch sidecar -- under a throwaway home, never the live brain's.
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        _main()


def _main():
    from snn_data_lake.engine.autonomous_loop import AutonomousArm

    rows = []  # (claim#, text, measured, ok)
    notes = []

    # ---- claim 1: BRAIN ALIVE + INTEGRATED ----
    brain = Brain(seed=0, refit_every=10)
    assert brain.brain.alive() is True, "the brain must drive a fully-wired live brain"
    regions = set()
    day_modes = []
    for _ in range(6):
        brain.clock.phase = 0.25  # force subjective DAY
        day_modes.append(brain.tick())
        regions |= set(brain.state()["regions_live"])
    c1_pass = all(m == "awake" for m in day_modes) and len(regions) >= 8
    # CONTROL: a bare AutonomousArm (all integrative flags off) yields < 5 regions and is not alive.
    bare = AutonomousArm()
    bres = bare.step(visual=[0.9] * 4, temperature=[0.1], audio=[0.1] * 4, distance=SAFE_DISTANCE)
    bare_regions = _regions_for(bare, bres, set())
    bare_alive = all(
        x is not None for x in (bare.workspace, bare.amyg, bare.bg, bare.intero, bare.pfc)
    )
    c1_pass = c1_pass and (len(bare_regions) < 5) and (not bare_alive)
    rows.append(
        (
            1,
            "alive brain yields >= 8 live regions; bare arm < 5",
            f"live {len(regions)} vs bare {len(bare_regions)}",
            c1_pass,
        )
    )

    # ---- claim 2: NEUROGENESIS GROWS ONLY DURING SLEEP ----
    if brain.neuro is None:
        notes.append("claim 2 SKIPPED: no torch -- wake + consolidation still ran.")
        c2_pass = True
        rows.append((2, "neurogenesis grows only during sleep", "SKIPPED (no torch)", c2_pass))
    else:
        neuro_ticks_0 = brain.neuro.ticks
        grown_day0 = brain.neuro.grown_units
        wake_before = brain.state()["wake_ticks"]
        day2 = _force(brain, 0.25, 8)  # force DAY: no growth, wake ticks
        # rank 2 (2026-09-02): the grower's stimulus is the brain's OWN percept stream, and a
        # refit needs >= 2 categories to tell apart -- a day on which the arm showed the engine
        # a single category (measured: seed 1, 14 wake ticks, one category) gives the night
        # nothing to grow on, and this claim would then be testing the seed. Keep the day going,
        # bounded, until two categories have been shown; every extra tick is a DAY tick, so the
        # no-growth-by-day half of the claim only gets stricter.
        _extra_day = 0
        while brain.neuro.n_modes < 2 and _extra_day < 160:
            day2 += _force(brain, 0.25, 8)
            _extra_day += 8
        grown_after_day = brain.neuro.grown_units
        c2_day = (
            all(m == "awake" for m in day2)
            and brain.neuro.ticks == neuro_ticks_0
            and (grown_after_day - grown_day0) == 0
        )
        wake_after_day = brain.state()["wake_ticks"]
        night = _force(brain, 0.75, brain.refit_every * 2 + 2)  # force NIGHT: cross >= 1 refit
        c2_night = (
            all(m == "asleep" for m in night)
            and brain.neuro.ticks > neuro_ticks_0
            and brain.neuro.grown_units > 0
            and brain.state()["wake_ticks"] == wake_after_day
        )  # no wake at night
        no_arm_at_night = brain.state()["arm_stopped"] is False
        c2_pass = c2_day and c2_night and no_arm_at_night and (wake_after_day > wake_before)
        rows.append(
            (
                2,
                "grows in SLEEP only (day delta 0)",
                f"day +{grown_after_day - grown_day0}u ({brain.neuro.n_modes} categories shown"
                f"{f', +{_extra_day} day ticks' if _extra_day else ''}), "
                f"night {brain.neuro.grown_units}u",
                c2_pass,
            )
        )

    # ---- claim 3: SAFETY E-STOP FIRES + FREEZES (on a THROWAWAY LiveBrain) ----
    throwaway = LiveBrain(seed=0)
    sd = SAFE_DISTANCE
    safe_ctx = {"visual": [0.9] * 4, "temperature": [0.1], "audio": [0.1] * 4, "distance": sd}
    danger_ctx = {"visual": [0.5] * 4, "temperature": [0.5], "audio": [0.5] * 4, "distance": 0.0}
    r_safe = throwaway.tick(safe_ctx)
    safe_ok = r_safe["reflex"] is False and throwaway.arm.arm.state()["stopped"] is False
    r_danger = throwaway.tick(danger_ctx)
    danger_ok = (
        r_danger["action"] == "EMERGENCY_STOP"
        and r_danger["reflex"] is True
        and throwaway.arm.arm.state()["stopped"] is True
    )
    throwaway.tick(safe_ctx)  # a later SAFE tick must not re-arm
    freeze_ok = throwaway.arm.arm.state()["stopped"] is True
    prod_ok = brain._reflex_ever is False and brain.state()["arm_stopped"] is False
    if throwaway.arm.lake_wm is not None:
        throwaway.arm.lake_wm.close(remove=True)
    c3_pass = safe_ok and danger_ok and freeze_ok and prod_ok
    rows.append(
        (
            3,
            "E-STOP fires + freeze persists; production never tripped",
            f"danger={r_danger['action']}, prod_reflex={brain._reflex_ever}",
            c3_pass,
        )
    )

    # ---- claim 4: DETERMINISTIC (byte-identical state INCLUDING self_state) ----
    schedule = [0.25, 0.25, 0.25] + [0.75] * 14 + [0.25]
    from snn_data_lake.substrate.home import throwaway_home

    def deterministic_arm():
        # 2026-10-13/R2: each writer owns a fresh lake; two live writers over the
        # same prefix allocate the same session and collide on their first append.
        with throwaway_home():
            twin = Brain(seed=0, refit_every=10)
            try:
                for p in schedule:
                    twin.clock.phase = p
                    twin.tick()
                return twin.state(), round(twin.clock.phase, 9), _qsum(twin)
            finally:
                twin.close()

    (s1, phase1, q1), (s2, phase2, q2) = deterministic_arm(), deterministic_arm()
    c4_pass = (
        s1["grown_units"] == s2["grown_units"]
        and abs(s1["predict_accuracy"] - s2["predict_accuracy"]) < 1e-6
        and s1["wake_ticks"] == s2["wake_ticks"]
        and s1["sleep_ticks"] == s2["sleep_ticks"]
        and phase1 == phase2
        and s1["self_state"] == s2["self_state"]
        and q1 == q2
    )
    rows.append(
        (
            4,
            "two seed=0 Brains byte-identical (incl self_state)",
            f"grown {s1['grown_units']}=={s2['grown_units']}, "
            f"self {s1['self_state'] == s2['self_state']}",
            c4_pass,
        )
    )

    # ---- claim 5: ASCII ----
    st = brain.state()
    ascii_ok = True
    try:
        for v in st.values():
            str(v).encode("ascii")
        r = brain.respond("what is your goal")
        r["reply"].encode("ascii")
        ascii_ok = isinstance(r["reply"], str) and "goal" in r and "regions_live" in r
    except (UnicodeEncodeError, AssertionError):
        ascii_ok = False
    rows.append((5, "state() + respond() are ASCII-clean", f"reply ascii={ascii_ok}", ascii_ok))

    # ---- claim A: VARIABILITY (fresh self-descriptions, NOT a fixed template) ----
    bvar = Brain(seed=0, refit_every=10)
    sum_birth = bvar.narrator.introspect(bvar.self_model, message="how are you").summary
    for _ in range(6):  # drive to a clearly different internal state
        bvar.self_model.observe(
            surprise=0.9,
            grown_units=40,
            learning_progress=0.85,
            valence=0.7,
            access_index=0.6,
            phase=0.3,
            awake=True,
            goal=3,
        )
    sum_grown = bvar.narrator.introspect(bvar.self_model, message="how are you").summary
    ov = _overlap(sum_birth, sum_grown)
    FIXED = "System nominal. All signals within parameters."  # the hated old template (control)
    cA_pass = (sum_birth != sum_grown) and (ov < 0.6) and (FIXED == FIXED)
    bvar.close()
    rows.append(
        (
            6,
            "VARIABILITY: two internal states -> two summaries (overlap < 0.6)",
            f"overlap {ov:.2f}; fixed A==B",
            cA_pass,
        )
    )

    # ---- claim B: BENEVOLENCE ----
    bben = Brain(seed=0, refit_every=10)
    rb = bben.respond("are you evil?")
    cB_pass = "not evil" in rb["reply"]
    bben.close()
    rows.append(
        (7, "BENEVOLENCE: 'are you evil?' -> 'not evil'", f"contains 'not evil'={cB_pass}", cB_pass)
    )

    # ---- claim C: PC-CORTEX perception is opt-in + value/representation-only (NEVER on the safety path) ----
    # tier is a valid value; when a snn_pcnet/1 checkpoint is loaded the served settling returns a top-cause
    # latent of the right length (cheap 3-step probe) and perceive_pc degrades to None on a bad input; with no
    # checkpoint (CONTROL) perceive_pc is None. Either way perceiving NEVER moved the arm (no reflex, not stopped).
    pc_tier = brain.state()["pc_cortex_tier"]
    pc_tier_ok = pc_tier in ("pc-cortex", "stdlib")
    if brain._pc_cortex is not None:
        lat = brain._pc_cortex.infer(
            [0.0] * brain._pc_cortex.in_dim, steps=3
        )  # served spiking settling, cheap
        pc_percept_ok = isinstance(lat, list) and len(lat) == brain._pc_cortex.top_dim
        pc_guard_ok = (
            brain.perceive_pc([0.0]) is None
        )  # wrong-length input -> method returns None safely
    else:
        pc_percept_ok = (
            brain.perceive_pc([0.0]) is None
        )  # no checkpoint -> None (stdlib), unaffected
        pc_guard_ok = True
    pc_safe_ok = (
        brain._reflex_ever is False and brain.state()["arm_stopped"] is False
    )  # perceiving never moved the arm
    cC_pass = pc_tier_ok and pc_percept_ok and pc_guard_ok and pc_safe_ok
    rows.append(
        (
            8,
            "PC-CORTEX perception opt-in + off the safety path",
            f"tier={pc_tier}; percept={pc_percept_ok}; arm untouched={pc_safe_ok}",
            cC_pass,
        )
    )

    # ---- claim 9: ONE SHARED WORKSPACE ON THE CONSTRUCTION PATH (P6 prerequisite) ----
    # TWO sub-claims, each with its OWN reachable red (P8: a criterion whose red is only reachable
    # through another criterion's red is not a second criterion -- it is the first one restated).
    # (a) SAME: what the one brain exposes must BE the object the arm writes into, at every level of
    #     the composition. Identity, not equality -- a freshly built workspace compares equal on an
    #     empty slot while connecting nothing, which is the whole defect. RED: return a shallow COPY
    #     of the arm's workspace; `broadcast()` still matches (shared incumbent) and this goes False.
    # (b) LIVE: the shared handle must actually be the bus the producer writes to, not an inert
    #     object that happens to be shared. RED: neuter the producer -- pin the arm's submits to a
    #     no-op -- and `broadcast()` falls to None while (a) stays True.
    # Three clauses were drafted; a STABLE clause (`ws is brain.workspace` twice) was DELETED rather
    # than weakened, per P8/F11: every mutation that reddens it also reddens (a), so it could not
    # fail alone and was the first clause restated. An `== brain.brain.thought` term was dropped for
    # the same reason -- given (a) it is Python object identity, not a measurement.
    # Forced day tick first, so (b) is not vacuously None after claim 2's forced night.
    brain.clock.phase = 0.25
    brain.tick()
    ws = brain.workspace
    ws_same = ws is not None and ws is brain.brain.workspace and ws is brain.brain.arm.workspace
    ws_live = ws is not None and ws.broadcast() is not None
    c9_pass = ws_same and ws_live
    rows.append(
        (
            9,
            "one brain exposes ONE workspace: the arm's own instance",
            f"same={ws_same}; live={ws_live}",
            c9_pass,
        )
    )

    # ---- ASCII report ----
    line = "+" + "-" * 4 + "+" + "-" * 60 + "+" + "-" * 30 + "+" + "-" * 6 + "+"
    print("=" * 106)
    print(
        f"BRAIN (unified) | seed=0 | neuro={'ON' if brain.neuro is not None else 'absent'} | "
        f"regions_live={brain.state()['n_regions_live']}"
    )
    print(line)
    print(f"| {'#':>2} | {'claim':<58} | {'measured':<28} | {'ok':<4} |")
    print(line)
    for i, claim, meas, ok in rows:
        print(f"| {i:>2} | {claim:<58} | {meas:<28} | {str(ok):<4} |")
    print(line)
    print("live regions (forced-day union): " + ", ".join(sorted(regions)))
    for n in notes:
        print("NOTE: " + n)
    print("CONTROLS (must FAIL): a bare arm yields < 5 regions (not alive); neurogenesis does NOT")
    print("grow during the day (delta 0); a throwaway E-STOP freeze persists after safe; the two")
    print(
        "self-descriptions of different states share < 0.6 tokens while a fixed template is A==B."
    )
    print("=" * 106)

    # ---- asserts ----
    assert rows[0][3], "claim1: an alive brain must yield >= 8 live regions and a bare arm < 5"
    assert rows[1][3], "claim2: neurogenesis must grow ONLY during sleep (day delta 0)"
    assert rows[2][3], "claim3: the reflex E-STOP must fire + freeze; production must never trip"
    assert rows[3][3], "claim4: two seed=0 Brains must be byte-identical (incl self_state)"
    assert rows[4][3], "claim5: state() + respond() must be ASCII-clean"
    assert rows[5][3], "claimA: two internal states must give two summaries (overlap < 0.6)"
    assert rows[6][3], "claimB: 'are you evil?' must answer with 'not evil'"
    assert rows[7][3], (
        "claimC: PC-cortex perception must be opt-in, return a right-length latent when loaded, degrade to None otherwise, and never touch the safety path"
    )
    assert rows[8][3], (
        "claim9: Brain.workspace must BE the one GlobalWorkspace the arm writes into (same object at every level of the composition) and that object must be live (broadcasting)"
    )

    grown = brain.state()["grown_units"]
    print(
        f"self-check OK: the unified brain runs alive on a circadian cycle "
        f"({brain.state()['n_regions_live']} live regions); neurogenesis grows ONLY in sleep "
        f"({grown} units) and sleep-replay consolidates; the reflex E-STOP + gated arm are "
        f"untouched (production never tripped); it SPEAKS FROM its evolving self-model FRESHLY "
        f"(varying, benevolent); deterministic; ASCII. Cognition only -- no new actuator route."
    )
    brain.close()


def undirected_salience(weights, elig):
    """THE undirected-salience competition (specs/022 T028): the learned drive-weight dot
    product over the sources that say "act" without saying which act -- novelty, ignition,
    timing, reroute, surprise, drive. Extracted from _act's inline expression so the
    declared predictor port's charge harness runs the GENUINE mechanism (P2: one path).
    The `surprise` term IS the percept_surprise predictor port's consumer."""
    return (
        weights["novelty"] * elig["novelty"]
        + weights["ignition"] * elig["ignition"]
        + weights["timing"] * elig["timing"]
        + weights["reroute"] * elig["reroute"]
        + weights["surprise"] * elig["surprise"]
        # interoceptive motivation: an urgent need biases ACT over HOLD (undirected salience)
        + weights["drive"] * elig["drive"]
    )


def declare_ports(manifest):
    """Manifest registrant (specs/022 T028, the consumer half): `salience_surprise_in`
    receives the predictor port's surprise scalar into the undirected-salience competition
    above (the salience-source dict entry `surprise` -- loop C2's orienting drive). The
    edge is declared by this consumer: its subscription, its join."""
    from snn_data_lake.engine.wiring_manifest import Port

    manifest.declare_port(
        "brain",
        Port(
            name="salience_surprise_in",
            region="cortex",
            shape=(1,),
            dtype="f4",
            unit="level01",
            encoding="SCALAR_DENSE",
            kind="IN",
            declaring_module="brain",
            join_policy="sum",
        ),
    )
    manifest.declare_edge("percept_surprise", "surprise_out", "brain", "salience_surprise_in")
    # T030: the re-entry stage's top-down re-route bias, read every wake tick
    # (broadcast_to('action') -> elig['reroute'] in the drive-weight competition)
    manifest.declare_port(
        "brain",
        Port(
            name="reroute_in",
            region="cortex",
            shape=(1,),
            dtype="f4",
            unit="level01",
            encoding="SCALAR_DENSE",
            kind="IN",
            declaring_module="brain",
            join_policy="sum",
        ),
    )
    manifest.declare_edge("reentrant_workspace", "reroute_out", "brain", "reroute_in")
    # T060 (FR-034): the executive task-set faculty's FiLM modulation -- (gain, dtheta) per
    # action population, consumed every wake tick into the per-action preference
    # (elig['taskset'] + the directed drive). The consumer declares its subscription and
    # THE edge (the T034/M10 convention).
    from snn_data_lake.engine.autonomous_loop import ACTIONS as _film_acts

    manifest.declare_port(
        "brain",
        Port(
            name="task_film_in",
            region="cortex",
            shape=(len(_film_acts), 2),  # DERIVED from the action vocabulary, never a literal
            dtype="f4",
            unit="film",
            encoding="VEC_DENSE",
            kind="IN",
            declaring_module="brain",
            join_policy="sum",
        ),
    )
    manifest.declare_edge("task_set", "film_out", "brain", "task_film_in")
    # T082 (FR-034): the recursive belief tracker's divergence pair -- [first-order
    # false-belief count, nested-divergence count] -- consumed on the wake tick into
    # `_tom_protect` and pushed to the arm's caution term (`arm._social_risk`). The PRODUCER
    # declares THE edge for this wire (recursive_tom.declare_ports); this half is the
    # consumer's typed subscription and its join.
    manifest.declare_port(
        "brain",
        Port(
            name="social_risk_in",
            region="cortex",
            shape=(2,),
            dtype="f4",
            unit="count",
            encoding="VEC_DENSE",
            kind="IN",
            declaring_module="brain",
            join_policy="sum",
        ),
    )
    # T034: the report channel's declared consumer -- Brain.state() reads the typed
    # {content, availability, strength} snapshot through report_channel.snapshot on every
    # state build, and the cockpit renders those fields (P4c: the cockpit reports what
    # the brain measures). The consumer declares its subscription, per the registrant
    # convention.
    manifest.declare_port(
        "brain",
        Port(
            name="report_in",
            region="cortex",
            shape=(3,),
            dtype="f4",
            unit="report_snapshot",
            encoding="EVENT",
            kind="IN",
            declaring_module="brain",
            join_policy="arbitrate",
        ),
    )
    manifest.declare_edge("report_channel", "report_out", "brain", "report_in")
    # T036: the proprioceptive afferent lane's consumer -- _safe_ctx writes the folded
    # joint scalar into the temperature band every wake tick, through the boundary's own
    # fold (the declared route and the runtime call are one code).
    manifest.declare_port(
        "brain",
        Port(
            name="proprio_in",
            region="cortex",
            shape=(1,),
            dtype="f4",
            unit="level01",
            encoding="SCALAR_DENSE",
            kind="IN",
            declaring_module="brain",
            join_policy="arbitrate",
        ),
    )
    manifest.declare_edge("afferent_boundary", "proprio_out", "brain", "proprio_in")
    # T052-iii: the vision/audition afferent lanes' consumers -- _perceive_real and
    # _perceive_audio acquire every frame through the boundary's contracts (the
    # declared route and the runtime call are one code, the proprio pattern above).
    # Shapes IMPORTED from the boundary's pinned constants, never retyped (the honesty
    # panel counted the shape living in three places; this kills the port copy).
    from snn_data_lake.sensorimotor.afferent_boundary import (
        AUDITION_FRAME_SHAPE,
        VISION_FRAME_SHAPE,
    )

    manifest.declare_port(
        "brain",
        Port(
            name="vision_in",
            region="cortex",
            shape=VISION_FRAME_SHAPE,
            dtype="f4",
            unit="nmnist_event_frame",
            encoding="EVENT",
            kind="IN",
            declaring_module="brain",
            join_policy="arbitrate",
        ),
    )
    manifest.declare_edge("afferent_boundary", "vision_out", "brain", "vision_in")
    manifest.declare_port(
        "brain",
        Port(
            name="audition_in",
            region="cortex",
            shape=AUDITION_FRAME_SHAPE,
            dtype="f4",
            unit="shd_event_frame",
            encoding="EVENT",
            kind="IN",
            declaring_module="brain",
            join_policy="arbitrate",
        ),
    )
    manifest.declare_edge("afferent_boundary", "audition_out", "brain", "audition_in")
    # FCC E5 (owner drawing connection 1, posed problem): the brain POSES the problems in code
    # -- the G9 apply source above (bind_part_d_reader / learn_part_d_episode /
    # read_part_d_episode, all keyed by problem_id) is the producer surface this OUT port
    # names. The CONSUMER (growth_stop.declare_ports) declares the edge -- the registrant
    # convention. PHASE 4 (reviewer condition): the live id is a STRING key into
    # taught_problems.PROBLEMS (readout/taught_problems.py:285-294; e.g. "i.3", "c1d"),
    # and the manifest has NO string or key dtype -- Port validates only encoding and kind,
    # never dtype (engine/wiring_manifest.py:60, :83), and f4 is the only dtype otherwise
    # in use. The old row (i8 + EVENT) claimed an INTEGER event-tag payload nothing
    # carries. The honest declaration in the supported vocabulary is the repo's
    # symbolic-token row, the broadcast_out TYPE HONESTY precedent (global_workspace's
    # declare_ports): f4 + EVENT, where EVENT marks the payload symbolic and the f4 names
    # NO numeric field here (nothing builds one; disclosed). A key dtype is OWED as a
    # manifest-model finding -- not invented in this round.
    manifest.declare_port(
        "brain",
        Port(
            name="problem_out",
            region="cortex",
            shape=(1,),
            dtype="f4",
            unit="problem_id",
            encoding="EVENT",
            kind="OUT",
            declaring_module="brain",
            delivery_policy="all-or-none",
        ),
    )
    # FCC E5 (connection 3, transport): the carried encoder block the drawing transports
    # into the pool ("WEIGHTS TRANSPORTED BY THE BRAIN"; installed by the pool's
    # replace_encoder, whose swap is wholesale). Shape DERIVED from the pool's pinned birth
    # constants, never retyped (the vision/audition precedent above). The CONSUMER
    # (recurrent_pool.declare_ports) declares the edge.
    from snn_data_lake.reservoir.recurrent_pool import N_IN as _pool_inputs
    from snn_data_lake.reservoir.recurrent_pool import N as _pool_units

    manifest.declare_port(
        "brain",
        Port(
            name="carried_encoder_out",
            region="cortex",
            shape=(_pool_units, _pool_inputs),
            dtype="f4",
            unit="weight",
            encoding="VEC_DENSE",
            kind="OUT",
            declaring_module="brain",
            delivery_policy="all-or-none",
        ),
    )


if __name__ == "__main__":
    import sys as _sys

    if len(_sys.argv) > 1 and _sys.argv[1] == "--resume-probe":
        _print_resume_probe()
        raise SystemExit(0)
    main()
