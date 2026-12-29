"""G1(b) recurrent pool: the selected research-tier reservoir, g1 LSM, as a governed streaming pool.

The frozen text is specs/022-unified-brain-arc/evidence/g1b-pool-selection.md section 2 (commit
23c7e97). This module holds the pool contract of section 2.2 (the shared encoder, the adaptation
window, the four forms, the startup diagnostic), section 2.3's g1 LSM with its source's exact draws,
the manifest and cost of section 2.4, and the machinery of R-b0 (parity with its source), R-b3
(determinism by construction), R-b4's pool-noise red and R-b5 (the forms do what they claim); G1(c)
adds window 0 (g1c-carried-state.md 2.6, 2.10: no adaptation window, Settled from the first
percept) and its check, and 2.7's transported encoder (the grower's weights copied into W_in at
the random draw's mean row norm, and the swap control's fresh draw) with its refusals. Every red
is constructed by `main()`. The reference readout, the harness arms and the campaign are
instruments/memory_diagnostic.py's. Nothing here builds a brain or touches the lake.

G1(c) 2.9 hosts the pool: `KernelLsmPool` runs g1's network (the same draws, realization seed and
index) on reservoir/kernel_tick.py's KernelTick at the lineage's binding frac_bits. G1(c)'s migration
gate chose the hosted form (g1c-carried-state.md 3.3), and 2.9 then deleted the loser, the float64
port (LsmPool's own step, R-b0's parity with spiking_ssm, the port's R-b3 and freeze reds), and the
host switch (HOSTS, `make_pool(host=...)`, the parity fixtures that ran both hosts side by side).
Commit 6dbe61e2 holds them; the campaign ran at 5761f3a7. `make_pool` builds the one pool implementation, and R-b3
(equality across (P, threads); its red a float-accumulation twin fed raw weights of a declared
magnitude spread in an unseeded order, `check_r_b3_hosted_red`), R-b4 and R-b5 run on it.

The selection record (section 3.4, commit 0bd1de7) named g1 the winner, and section 2.9 then deleted
the losing ports g2 (ESN-LSM), g3 (SORN) and g4 (RBN) from this module. Commit f27ae70 holds them,
and the campaign that selected among all four ran at it.

Arithmetic: the external drive is float64 numpy, a sequential sum taken as np.cumsum's last element
(section 2.2); the pool steps in KernelTick's fixed point (integer accumulation, a float32 membrane).
No BLAS product in any per-step or per-percept pool computation.

One module on purpose: section 2.11 lands one governed pool component, and its size is the size of
that contract.
"""

# A port, not a consolidation: reasoning/spiking_ssm.py cannot stream (a scalar drive, a reset per
# sequence, sizes fixed at module scope), so g1 is ported to the pool contract (R-b0 held the float64
# port to its source until G1(c) 2.9 deleted the port; the draws are still the source's). The four research sources (spiking_ssm.py, reservoir_eprop.py, sorn.py and
# random_boolean_network.py) stay untouched in this arc (section 2.9); each one's
# retire/promote/exempt row is its own P2 opening (section 2.13).
# distinct-from: src/snn_data_lake/growth/arealization.py -- a GRN consensus network settled once
#   into developmental region labels; nothing is driven by a percept or carried between percepts
# distinct-from: src/snn_data_lake/faculties/prefrontal_executive.py -- its LIF pool holds a goal with
#   NO external input (section 1.2 names that a different job); no stimulus drive, no forms
# distinct-from: src/snn_data_lake/faculties/recursive_tom.py -- a theory-of-mind reading over recorded
#   rows; no recurrent state at all
# distinct-from: src/snn_data_lake/instruments/report_order_probe.py -- a report-order probe reading over
#   constructed rows; no recurrent state at all
# distinct-from: src/snn_data_lake/reasoning/cellular_neural_network.py -- a 3x3 cellular-network
#   convolution on a grid; no streaming pool, no percept drive
# distinct-from: src/snn_data_lake/reasoning/rsnn_delays_torch.py -- its verify_transfer checks an
#   exported delay-RSNN against its own torch model; R-b0 here held a pool port to its source
# distinct-from: src/snn_data_lake/reasoning/hjepa_arm_torch.py -- an H-JEPA export->core bridge
#   check; no recurrent pool
# distinct-from: src/snn_data_lake/reasoning/jepa_scaffold_torch.py -- a JEPA export->core bridge
#   check; no recurrent pool
# distinct-from: src/snn_data_lake/gates/eprop_transport_gate.py -- AmbiguousDisposition is a
#   gate's refusal type; nothing here steps a network

import copy
import hashlib
import itertools
import json
import math
import operator
import os
import random
import statistics
import time
import weakref
import zlib

import numpy as np

from snn_data_lake.growth.growable import grow_array
from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.kernel_tick import (
    KernelTick,
    Synapses,
    TableWideChange,
    _quantise,
    apply_patch,
    plan_patch,
    share_table,
)

#: gradient_claim_gate declarations (module scope, literal, never imported). The census enumerates
#: `_adapter` on the "adapt" learn verb in its NAME; it updates no weight and computes no gradient.
GRADIENT_CLAIM = {
    "KernelLsmPool._adapter": (
        "NOT_A_RULE",
        "D11 recording-flag relay: turns one tick's fired indices into the pool's boolean spike "
        "mask, sets the pool's current mask _s, and calls the pool-level (pool, activity) "
        "observer. Reads spikes, writes no weight, no trace and no learning state.",
    ),
}

N = 256
N_IN = 64
WINDOW = 256
S_SETTLE = 64
FORMS = ("carried", "reset", "settled", "front_end")
# Section 2.9: the winner alone (section 3.4). g1 keeps section 2.3's index 1, so its realization
# seeds and draw order are the campaign's; g2-g4 (indices 2-4) were deleted with their ports.
CANDIDATES = ("lsm",)
INDEX = {name: i + 1 for i, name in enumerate(CANDIDATES)}
LABEL = {"lsm": "g1"}

# Section 2.3's grid, factor order and levels exactly as written (the last factor varies fastest).
GRIDS = {
    "lsm": (
        ("k", (8, 32)),
        ("w", (0.25, 0.5, 1.0)),
        ("lambda", (0.5, 0.7, 0.9)),
        ("g", (1, 2, 4, 8)),
        ("T_in", (1, 2, 4, 8)),
    ),
}
MANIFEST_SIZE = 32
COST_BOUND_MS = 25.0
DEV_SEED = 100  # section 2.10's development seeds: the mechanism checks' W_in and realizations

LSM_THRESH = 1.0
SOURCE_W = 0.5  # spiking_ssm's recurrent weight bound, which R-b0's g1 fixture draws at

DIAG_SEED = 777
DIAG_FIXTURES = 16
DIAG_BURN = 256
DIAG_MEAN = 64
DIAG_SETTLES = (0, 16, 64)
DIAG_FLAG = 0.05

R_B3_PERCEPTS = 512
R_B3_MULTI = 100
# G1(c) 2.9: the hosted pool's R-b3 settings, (P partitions, threads), and the declared magnitude
# spread of its float-accumulation red: within each unit's incoming set, weights spanning at least
# 2**12 in magnitude (one entry scaled up by it, one down by it)
R_B3_HOSTED = ((1, 1), (8, 1), (8, 4))
R_B3_SPREAD = 2**12
# Section 2.7's R-b3 witness for g1.
R_B3_WITNESS = {
    "lsm": {"k": 32, "w": 1.0, "lambda": 0.9, "g": 8, "T_in": 8},
}
R_B5_PERSISTENCE_WITNESS = {"k": 8, "w": 0.5, "lambda": 0.9, "g": 2, "T_in": 1}
# R-b5 (i)'s skip-a-carrier red: per candidate, a declared configuration and the carrier whose
# skipped reset must leak prefix history through both Reset and Settled's 64 uncounted steps.
R_B5_ERASURE_WITNESS = {
    "lsm": ({"k": 32, "w": 1.0, "lambda": 0.9, "g": 8, "T_in": 8}, "v"),
}
# G1(c) 2.10's window-0 check: more percepts than the default window so percepts 257-end can be
# compared, and the short run each form's boundary and freeze are read after
W0_PERCEPTS = 320
W0_AFTER = 16
# each constructed fault and the one clause it must make fail
W0_FAULTS = {
    "clamp": "i_first_phi",
    "write_after": "ii_boundary",
    "boundary_resets": "iv_carried_identity",
}


# ---- the shared encoder and the seeds ------------------------------------------------------------


def w_in(recording_seed, n=N, n_in=N_IN, k_in=None):
    """W_in (n x n_in; 256 x 64 at birth), entries N(0, 1) / 8 from default_rng(recording_seed * 31 + 7).
    The stream fills rows in order, so a grown pool's encoder is prefix-stable: rows 0..255 of the
    n-row draw are the born draw, bit for bit, and row j is a joined unit's row by the same law.
    PREREG-RIW r1 s2: `k_in` (fixed fan-in) keeps k_in entries per row, the kept columns drawn per
    row in order from SeedSequence([recording_seed, FANIN_TAG]) (also prefix-stable); the rest are 0.
    ponytail: stored dense, O(n x n_in) memory; a sparse (index, weight) store is the upgrade past ~1e5 units."""
    w = np.random.default_rng(recording_seed * 31 + 7).standard_normal((n, n_in)) / 8
    if k_in is None or k_in == n_in:
        return w
    if not 0 < k_in < n_in:
        raise ValueError(f"REFUSED: fan-in {k_in} outside 1..{n_in}")
    pick = np.random.default_rng(np.random.SeedSequence([recording_seed, FANIN_TAG]))
    mask = np.zeros((n, n_in), dtype=bool)
    for row in mask:
        row[pick.choice(n_in, k_in, replace=False)] = True
    return np.where(mask, w, 0.0)


def drive(weights, x):
    """u = W x as a sequential sum over the inputs, left to right from 0.0 (section 2.2)."""
    weights = np.asarray(weights, dtype=np.float64)
    x = np.asarray(x, dtype=np.float64)
    if weights.ndim != 2 or weights.shape[1] != x.shape[0]:
        raise ValueError(f"REFUSED: drive shapes {weights.shape} and {x.shape}")
    terms = np.concatenate([np.zeros((weights.shape[0], 1)), weights * x], axis=1)
    return np.cumsum(terms, axis=1)[:, -1]


def realization_seed(candidate, recording_seed):
    return recording_seed * 31 + 11 + INDEX[candidate]


# ---- the transported encoder and the swap control's fresh draw (G1(c) 2.7) ----------------------

# The fixed middle word of the swap control's SeedSequence([recording_seed, SWAP_TAG]): the ASCII
# bytes of "SWAP". W_in itself is seeded by the integer recording_seed * 31 + 7, and the within-block
# shuffle's own tag is "SHUF" (instruments/carried_state_campaign.SHUFFLE_TAG), so no draw shares one.
SWAP_TAG = 0x53574150
FANIN_TAG = 0x46414E49  # "FANI": w_in's fixed fan-in column stream (PREREG-RIW r1)
NORM_TOL = 1e-12  # a rescaled row's norm equals the random draw's mean row norm within this


# Sites the duplicate-capability hook flagged, read; none computes an encoder's row norms:
# distinct-from: instruments/everyday_battery.py::conjunct_c -- compares a seed's campaign rows with a sequential run's
# distinct-from: engine/brain.py::resume_probe -- returns a probe's rows and summary from child interpreters
# distinct-from: faculties/homeostatic_drives.py::_train_values -- a value rule's exploration run
# distinct-from: gates/safety_envelope.py::_enumerated -- the paths a doc's table rows name
# distinct-from: instruments/attention_schema.py::t078_planted_rows -- n rows of noise features with a planted label
def row_norms(w):
    """Each row's L2 norm: the square root of a sequential sum of squares (section 2.2's rule)."""
    w = np.asarray(w, dtype=np.float64)
    return np.sqrt(np.cumsum(w * w, axis=1)[:, -1])


def mean_row_norm(w):
    norms = row_norms(w)
    return float(np.cumsum(norms)[-1] / norms.shape[0])


def _encoder_shaped(w, what, rows=None, width=N_IN):
    """`w` as float64 if it is an encoder: `rows` x `width` (the pool's own n and input width), or
    any positive row count when `rows` is None (a random draw sets the row count of what is built from it)."""
    w = np.asarray(w, dtype=np.float64)
    if w.ndim != 2 or w.shape[1] != width or w.shape[0] < 1 or rows not in (None, w.shape[0]):
        raise ValueError(
            f"REFUSED: {what} is not an encoder shape ({rows or 'n'} x {width}): {w.shape}"
        )
    return w


def rescale_rows(rows, target):
    """`rows` with every row scaled to L2 norm `target`; a row of zero or non-finite norm cannot be."""
    rows = np.asarray(rows, dtype=np.float64)
    norms = row_norms(rows)
    if not np.all(np.isfinite(norms)) or np.any(norms == 0.0):
        raise ValueError("REFUSED: a row of zero or non-finite norm cannot be rescaled")
    return rows * (target / norms)[:, None]


def transported_encoder(w_random, w_b):
    """G1(c) 2.7's copy form: the random encoder with rows 0..L-1 replaced by the L x 64 block `w_b`
    (cast to float64), each row rescaled to the mean row norm of the random draw; rows L..255 are
    the draw's, bit for bit. Refused: no unit (L == 0, never padded from nothing), a width other
    than 64, L above the draw's row count, a zero or non-finite row. Neither input is written."""
    random = _encoder_shaped(w_random, "the random draw")
    block = np.asarray(w_b, dtype=np.float64)
    if block.ndim != 2:
        raise ValueError(f"REFUSED: the transported block's width is not 64 inputs: {block.shape}")
    units = block.shape[0]
    if units == 0:
        raise ValueError("REFUSED: the transported block holds no unit (L == 0)")
    if block.shape[1] != N_IN:
        raise ValueError(f"REFUSED: the transported block's width {block.shape[1]} is not {N_IN}")
    if units > random.shape[0]:
        raise ValueError(
            f"REFUSED: the transported block holds {units} units, more than the encoder's "
            f"{random.shape[0]}"
        )
    out = random.copy()
    out[:units] = rescale_rows(block, mean_row_norm(random))
    return out


def fresh_encoder(recording_seed, w_random):
    """G1(c) 2.7's swap control: a fresh N(0, 1) / 8 draw from SeedSequence([recording_seed,
    SWAP_TAG]) with EVERY row rescaled to the mean row norm of `w_random` (the copy form's own
    target), so nothing is transported and only the encoder's discontinuity at b remains."""
    random = _encoder_shaped(w_random, "the random draw")
    stream = np.random.default_rng(np.random.SeedSequence([recording_seed, SWAP_TAG]))
    return rescale_rows(stream.standard_normal((random.shape[0], N_IN)) / 8, mean_row_norm(random))


# ---- the encoder swap journal (encoder-swap-joined-rows-DESIGN-DRAFT.md r2) ------------------------

SWAP_ROW, BLOCK_ROW = "reservoir_encoder_swap", "reservoir_encoder_block"
SWAP_KINDS = ("block", "fresh")


def born_units(pool):
    """n0: the pool's born units, recorded at birth (KernelLsmPool.n0), never inferred from signs.
    Joined units append after them, each with its sign; REFUSED if a signed unit sits below n0, or
    if a pool with joined units recorded no n0. A pool that cannot join has n0 = n."""
    n0, signs = getattr(pool, "n0", None), getattr(pool, "signs", None)
    signed = signs is not None and bool(np.any(signs))
    if n0 is None:  # a pool that cannot join (plain LsmPool) is all born; a grown one must say n0
        if signed:
            raise ValueError("REFUSED: this pool recorded no born size (n0) at birth")
        return int(pool.n)
    if signed and np.any(np.asarray(signs)[:n0]):
        raise ValueError(f"REFUSED: a signed (joined) unit sits below the born size n0 {n0}")
    return int(n0)


def committed_sleeps(rows):
    """The sleep ids with a `sleep_mask_commit` row in `rows`. A swap row counts on replay only if
    its sleep committed (the mask's A12 rule): an uncommitted sleep's swap is rolled back."""
    return {str(r.get("sleep_id")) for r in rows if r.get("kind") == "sleep_mask_commit"}


def swapped_encoder(pool, w):
    """The encoder a swap of `w` would install, nothing written: the n0 x 64 born-row block (rows
    n0.. kept from the pool) or a full n x 64 matrix whose joined rows equal the pool's bit for bit.
    REFUSED: another shape, a non-finite entry, or a full matrix that rewrites a joined row."""
    w = np.asarray(w, dtype=np.float64)
    n0 = born_units(pool)
    width = N_IN if pool.w_in is None else pool.w_in.shape[1]  # a widened pool keeps its width
    if n0 < pool.n and w.shape == (n0, width) and pool.w_in is not None:
        w = np.concatenate([w, pool.w_in[n0:]])
    w = _encoder_shaped(w, "the encoder", pool.n, width)
    if not np.all(np.isfinite(w)):
        raise ValueError("REFUSED: the encoder holds a non-finite entry")
    if n0 < pool.n:
        moved = np.flatnonzero(np.any(w[n0:] != pool.w_in[n0:], axis=1))
        if moved.size:
            raise ValueError(f"REFUSED: a swap may not rewrite joined row {n0 + int(moved[0])}")
    return np.array(w, dtype=np.float64)


def block_sha256(block):
    """sha256 of a base block's float64 little-endian C-order bytes (the lake key, not a crc)."""
    return hashlib.sha256(np.ascontiguousarray(block, dtype="<f8").tobytes()).hexdigest()


def encoder_block_row(block):
    """The IMMORTAL lake row that holds an installed base block, keyed by its sha256."""
    block = _encoder_shaped(block, "the base block")
    if not np.all(np.isfinite(block)):
        raise ValueError("REFUSED: the base block holds a non-finite entry")
    return {
        "kind": BLOCK_ROW,
        "sha256": block_sha256(block),
        "rows": int(block.shape[0]),
        "cols": N_IN,
        "values": block.ravel().tolist(),
    }


def block_from_row(row):
    """The block a BLOCK_ROW holds; REFUSED if its bytes do not hash to its key."""
    block = np.asarray(row["values"], dtype=np.float64).reshape(int(row["rows"]), int(row["cols"]))
    if block_sha256(block) != row["sha256"]:
        raise ValueError(f"REFUSED: block {row['sha256'][:12]} does not hash to its key")
    return block


def _swap_base(pool, row, blocks):
    n0 = born_units(pool)
    if row["swap"] == "block":
        if row["block_sha256"] not in blocks:
            raise ValueError(f"REFUSED: block {row['block_sha256'][:12]} is not journaled")
        return _encoder_shaped(blocks[row["block_sha256"]], "the base block", n0)
    return fresh_encoder(row["recording_seed"], pool.w_in[:n0])


def draw_swap(pool, swap, *, block=None, recording_seed=None, sleep_id=None):
    """(the swap row, its base block) for a swap on `pool`, never applied (apply_swap's input; a
    caller journals it first). `swap` "block" installs `block` (n0 x 64) as the born rows; "fresh"
    redraws them by fresh_encoder(recording_seed, born rows), so it needs no stored block."""
    if swap not in SWAP_KINDS:
        raise ValueError(f"REFUSED: a swap is one of {SWAP_KINDS}, got {swap!r}")
    if pool.w_in is None:
        raise ValueError("REFUSED: this pool was built without an encoder")
    if swap == "fresh" and type(recording_seed) is not int:
        raise ValueError("REFUSED: a fresh swap names its int recording seed")
    n0 = born_units(pool)
    sha = None
    if swap == "block":
        block = _encoder_shaped(block, "the base block", n0)
        sha = block_sha256(block)
    row = {
        "kind": SWAP_ROW,
        "swap": swap,
        "block_sha256": sha,
        "recording_seed": recording_seed if swap == "fresh" else None,
        "tag": SWAP_TAG if swap == "fresh" else None,
        "n0": n0,
        "n": int(pool.n),
        "prior_input_crc": _crc_arrays({"w_in": pool.w_in}),
        "sleep_id": sleep_id,
    }
    base = _swap_base(pool, row, {sha: block} if sha else {})
    row["input_crc"] = _crc_arrays({"w_in": swapped_encoder(pool, base)})
    return row, base


def apply_swap(pool, row, blocks, *, dry=False):
    """Apply one swap row (the live swap and a restart's replay are this one path; neither draws a
    block). REFUSED, before any write: a row for another N or n0, a pool whose encoder is not the
    one the row swapped from, an unjournaled block, or a result whose crc is not the journaled one."""
    if row.get("kind") != SWAP_ROW or row.get("swap") not in SWAP_KINDS:
        raise ValueError(f"REFUSED: not a swap row: {row.get('kind')!r}")
    if int(row["n"]) != pool.n or int(row["n0"]) != born_units(pool):
        raise ValueError(f"REFUSED: the swap row is for n {row['n']} / n0 {row['n0']}")
    if pool.w_in is None or _crc_arrays({"w_in": pool.w_in}) != row["prior_input_crc"]:
        raise ValueError("REFUSED: the pool's encoder is not the one this swap replaced")
    new = swapped_encoder(pool, _swap_base(pool, row, blocks))
    if _crc_arrays({"w_in": new}) != row["input_crc"]:
        raise ValueError("REFUSED: the swap makes another encoder than its journaled crc")
    if not dry:
        pool.w_in = new
        restart = getattr(pool, "_restart_root", None)  # v5 sums, on a hosted pool only
        if restart is not None:
            restart()
    return row


# ---- the grids and the manifest (section 2.4) ----------------------------------------------------


def grid(candidate):
    factors = GRIDS[candidate]
    names = [name for name, _ in factors]
    return [dict(zip(names, levels)) for levels in itertools.product(*(v for _, v in factors))]


def canonical(candidate, config):
    """The grid's own entry equal to `config`, else refused."""
    wanted = dict(config)
    for entry in grid(candidate):
        if entry == wanted:
            return entry
    raise ValueError(f"REFUSED: {candidate} configuration outside section 2.3's grid: {config}")


def draw_order(candidate):
    configs = grid(candidate)
    return random.Random(2026 + INDEX[candidate]).sample(configs, len(configs))


def crc_json(value):
    return zlib.crc32(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("ascii"))


def draw_order_crc32():
    return {candidate: crc_json(draw_order(candidate)) for candidate in CANDIDATES}


def screen(candidate, cost_ms, *, size=MANIFEST_SIZE, bound=COST_BOUND_MS):
    """Walk the draw order; a configuration whose cost exceeds `bound` is dropped and disclosed,
    and the first `size` survivors are kept (all of them, flagged short, if fewer survive)."""
    kept, costs, dropped = [], [], []
    for config in draw_order(candidate):
        if len(kept) == size:
            break
        value = float(cost_ms(config))
        if value > bound:
            dropped.append({"config": config, "cost_ms": value})
        else:
            kept.append(config)
            costs.append(value)
    return {
        "candidate": candidate,
        "configs": kept,
        "costs_ms": costs,
        "dropped": dropped,
        "short": len(kept) < size,
    }


def manifest(screens):
    body = {candidate: screens[candidate]["configs"] for candidate in CANDIDATES}
    return {
        "configs": body,
        "crc32": crc_json(body),
        "short": [c for c in CANDIDATES if screens[c]["short"]],
    }


# ---- the candidates' drawings (section 2.3) ------------------------------------------------------


def _lsm_draw(seed, n, k, w):
    """spiking_ssm.build_reservoir's call order at size n: n uniform(-1, 1) input draws consumed
    first, then per unit k pairs (randrange(n), uniform(-w, w)). G11 fast restart (2026-12-21):
    the same values drawn in bulk by `_lsm_draw_words` when this Python's randrange is the
    getrandbits rejection sampler over one 32-bit word; the per-call loop otherwise."""
    n = operator.index(n)
    if (
        1 <= n.bit_length() <= 32
        and type(w) in (int, float)  # a numpy scalar w computes in its own type in the loop
        and random.Random._randbelow is random.Random._randbelow_with_getrandbits
    ):
        drawn = _lsm_draw_words(seed, n, k, w)
        if drawn is not None:
            return drawn
    return _lsm_draw_loop(seed, n, k, w)


def _lsm_draw_loop(seed, n, k, w):
    """_lsm_draw by one random.Random call per value (the reference the bulk draw must equal)."""
    rng = random.Random(seed)
    consumed = [rng.uniform(-1, 1) for _ in range(n)]
    rows = [[(rng.randrange(n), rng.uniform(-w, w)) for _ in range(k)] for _ in range(n)]
    pre = np.array([[j for j, _ in row] for row in rows], dtype=np.int64)
    weights = np.array([[x for _, x in row] for row in rows], dtype=np.float64)
    return consumed, pre, weights


def _lsm_draw_words(seed, n, k, w):
    """_lsm_draw's values from the MT19937 word stream itself, read by numpy (bit-identical to
    random.Random: both share the state; random() is genrand_res53 over two words (a >> 5, b >> 6);
    randrange(n) takes one word >> (32 - n.bit_length()) and draws again while it is >= n;
    uniform(lo, hi) is lo + (hi - lo) * random()). Edge e's accepted word A[j] is followed by its
    two uniform words, so the next edge reads from A[j] + 3: the chain of accepted words is listed
    by pointer doubling over J (j -> first accepted index at or past A[j] + 3), O(m log m) array
    work and no per-value Python call. Words are drawn with room to spare and redrawn larger if
    the chain runs out."""
    rng = random.Random(seed)
    version, state, _gauss = rng.getstate()
    if version != 3 or len(state) != 625:  # not CPython's MT19937 layout: the caller loops
        return None
    bits, m, p0 = n.bit_length(), n * k, 2 * n
    # expected words per edge: 2 + 2^bits / n (rejections at acceptance n / 2^bits), plus slack
    total = p0 + _DRAW_WORDS(m, bits, n)
    while True:
        gen = np.random.MT19937()
        gen.state = {
            "bit_generator": "MT19937",
            "state": {"key": np.array(state[:-1], dtype=np.uint32), "pos": state[-1]},
        }
        words = gen.random_raw(total).astype(np.uint32)
        accepted = np.flatnonzero((words[p0:] >> np.uint32(32 - bits)) < n)
        last = len(accepted)
        jump = np.append(np.searchsorted(accepted, accepted + 3), last)  # last: past the words
        chain, step = np.zeros(1 if last else 0, dtype=np.int64), jump
        while 0 < len(chain) < m:
            chain = np.concatenate([chain, step[chain]])
            step = step[step]
        chain = chain[:m]
        if m == 0 or (
            len(chain) == m and chain[-1] < last and accepted[chain[-1]] + 3 <= total - p0
        ):
            break
        total *= 2
    consumed = -1.0 + 2.0 * _res53(words[0:p0:2], words[1:p0:2])
    at = accepted[chain] + p0
    pre = (words[at] >> np.uint32(32 - bits)).astype(np.int64).reshape(n, k)
    lo, hi = -w, w
    weights = (lo + (hi - lo) * _res53(words[at + 1], words[at + 2])).reshape(n, k)
    return consumed.tolist(), pre, weights.astype(np.float64)


def _DRAW_WORDS(m, bits, n):  # noqa: N802 - a module constant callable (tests shrink it)
    """Words _lsm_draw_words draws for m edges first (it doubles them until the chain fits)."""
    return -(-m * (2 * n + 2**bits) // n) + 8 * math.isqrt(m) + 64


def _res53(first, second):
    """CPython's random() (genrand_res53) over paired 32-bit words, as float64 arrays."""
    a = (first >> np.uint32(5)).astype(np.float64)
    b = (second >> np.uint32(6)).astype(np.float64)
    return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0)


# distinct-from: instruments/everyday_battery.py -- sites read (a NamedTuple, prior_drift_harness's host recorder, episodic_recall's unbind); none limits BLAS threads
# distinct-from: instruments/memory_diagnostic.py -- its L102 reports the loaded pools (threadpool_info), never limits them; pool_selection.py L684 CALLS this limiter
# ---- a fed unit joins the pool as unit N (G3 grow round 2, RULING.md items 1-6, AMENDMENT 1) ------

JOIN_TAG = "g3-join"


#: T117a r3 (docs/handoff/JOIN-CALLER-DESIGN-1205.md, DECIDED): a join row journals the prior source of
#: every entry it re-points and a unit digest; a row without this schema is a v1 row (no leave possible)
JOIN_SCHEMA = "join.v2"
LEAVE_SCHEMA = "leave.v1"


def unit_crc(sign, encoder_row, model=None):
    """crc32 of a joined unit's own fields (its Dale sign, encoder row and, when not LIF, its model
    name), which apply_join's params fingerprint does not cover (PR 34 review point 2). The "model"
    key is reserved for Phase B (PR 33); absent and "lif" are one meaning, so one encoding, and a row
    without it hashes as before."""
    row = None if encoder_row is None else [float(x) for x in encoder_row]
    body = {"sign": int(sign), "encoder_row": row}
    if model not in (None, "lif"):
        body["model"] = str(model)
    return crc_json(body)


#: the slow-unit rule (G5 leak-mix row, 2026-12-21): unit u of a pool keyed by `seed` is slow when
#: splitmix64((seed << 32) | u) >> 11, as a uniform in [0, 1), is below `frac`. Keyed per unit, so
#: a joined unit gets the rule's answer for its own index, no draw order and no stream position;
#: integer-only, so it is the same on every host and numpy version.
SLOW_RULE = "splitmix64-v1"


#: units per pass of slow_unit_mask: the pass peaks near 24 bytes per unit, so it runs in chunks
#: (reviewer C, PR 150 L3)
SLOW_CHUNK = 1 << 22


def slow_unit_mask(seed, n, frac, start=0):
    """The SLOW_RULE mask over units start..n-1 (vectorized in chunks, no per-unit Python loop).
    A unit index keys the low 32 bits, so a pool past 2**32 units is refused (two units would
    share a key)."""
    seed, n, start = int(seed), int(n), int(start)
    if not 0 <= seed < 1 << 32:
        raise ValueError(f"REFUSED: the slow rule keys a seed in [0, 2**32), got {seed}")
    if not 0 <= start <= n <= 1 << 32:
        raise ValueError(f"REFUSED: the slow rule keys units in [0, 2**32), got {start}..{n}")
    out = np.empty(n - start, dtype=bool)
    key = np.uint64(seed) << np.uint64(32)
    for lo in range(start, n, SLOW_CHUNK):
        hi = min(lo + SLOW_CHUNK, n)
        with np.errstate(over="ignore"):
            z = key | np.arange(lo, hi, dtype=np.uint64)
            z = z + np.uint64(0x9E3779B97F4A7C15)
            z = (z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
            z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
            z = z ^ (z >> np.uint64(31))
        out[lo - start : hi - start] = (z >> np.uint64(11)).astype(np.float64) * 2.0**-53 < float(
            frac
        )
    return out


def _slow_spec(slow_units):
    """None, or the checked {"frac", "decay"} of a pool's slow units."""
    if slow_units is None:
        return None
    if set(slow_units) != {"frac", "decay"}:
        raise ValueError('REFUSED: slow_units is {"frac": f, "decay": d}')
    frac, decay = float(slow_units["frac"]), float(slow_units["decay"])
    if not (0.0 < frac < 1.0 and 0.0 < decay <= 1.0):
        raise ValueError("REFUSED: slow_units needs 0 < frac < 1 and decay in (0, 1]")
    return {"frac": frac, "decay": decay}


def join_stream(join_seed, n):
    """The declared join seed stream of the join that makes unit n: random.Random over the string
    "g3-join|<join_seed>|<n>" (a str seed is hashed by sha512, the same on every run and platform),
    so no join shares a stream with _lsm_draw's integer seeds or w_in's numpy stream."""
    return random.Random(f"{JOIN_TAG}|{int(join_seed)}|{int(n)}")


#: table object -> (DELAY, keys, bundle objects, [(header, body crc32, nbytes)]): _edges_crc's
_EDGE_CRC = weakref.WeakKeyDictionary()


def _packed_sort(posts, pres, qs):
    """The (post, pre, q) triples in lexsort order by ONE np.sort of a packed int64: post, pre and
    q - min(q) side by side in bits (each field nonnegative and narrower than its slot, so the
    packed order is the lexicographic order and unpacking returns the very triples). None when the
    fields need more than 63 bits (the caller lexsorts). G11 fast fingerprint 2026-12-21."""
    if not len(qs):
        return None
    q0 = int(qs.min())
    qb = (int(qs.max()) - q0).bit_length()  # Python ints: a range past int64 never wraps
    nb = max(int(posts.max()), int(pres.max())).bit_length()
    if int(posts.min()) < 0 or int(pres.min()) < 0 or 2 * nb + qb > 63:
        return None
    packed = np.sort((posts << (nb + qb)) | (pres << qb) | (qs - q0))
    return (
        packed >> (nb + qb),
        (packed >> qb) & ((1 << nb) - 1),
        (packed & ((1 << qb) - 1)) + q0,
    )


def _mt_stream(rng):
    """A numpy RandomState at `rng`'s exact MT19937 state: its random_sample(m) is the next m
    rng.random() values bit for bit (both take a 53-bit float from two 32-bit words, a >> 5 and
    b >> 6). For a vectorised draw of a stream nothing reads again afterwards (it does not advance
    `rng`). None when the state is not CPython's version-3 MT19937 layout (the caller loops)."""
    version, state, _gauss = rng.getstate()
    if version != 3 or len(state) != 625 or not 0 <= state[-1] <= 624:
        return None
    out = np.random.RandomState()
    out.set_state(("MT19937", np.array(state[:-1], dtype=np.uint32), state[-1], 0, 0.0))
    return out


def _draw_row(rng, n, k, bound, signs):
    """Row N of a join (B1): k pairs (randrange(N+1), uniform(-w, w)) from the join stream, an entry
    whose pre is a signed unit (self included) weighted s_pre * |u| (AMENDMENT 1). The stream's
    first 2k draws; draw_join and the one-pass rebuild (rebuild_joins) both draw it here."""
    pre_row, w_row = [], []
    for _ in range(k):
        p, u = rng.randrange(n + 1), rng.uniform(-bound, bound)
        pre_row.append(p)
        w_row.append(u if signs[p] == 0 else int(signs[p]) * abs(u))
    return pre_row, w_row


def _restored_entries(unit, pre, joined, left):
    """The [row, slot, source] entries a leave of `unit` gives back (plan_leave and rebuild_joins)."""
    restored = []
    for (i, c), target in sorted(joined[unit].items()):
        if int(pre[i, c]) != unit:
            continue  # a later join holds the entry; its own leave restores it
        # past units that left, as far as each took the entry by its own join; a left unit
        # that holds the entry another way (drawn in a later unit's own row) ends the walk
        while target in left and (i, c) in joined[target]:
            target = joined[target][(i, c)]
        restored.append([i, c, int(target)])
    return restored


def _coin_cells(rng, matched, chance):
    """The coin after row N: every sign-matched entry (`matched`, n x k), rows then slots in order,
    moves with probability `chance`, one rng.random() each. draw_join and rebuild_joins. Drawn as
    one array by numpy's MT19937 from the stream's state, bit-identical to the per-cell loop (G11
    fast join); the coin must stay the stream's LAST read: _mt_stream does not advance rng."""
    rows, slots = np.nonzero(matched)
    stream = _mt_stream(rng)
    if stream is None:
        hit = np.array([rng.random() < chance for _ in range(len(rows))], dtype=bool)
    else:
        hit = stream.random_sample(len(rows)) < chance
    return [[int(i), int(c)] for i, c in zip(rows[hit], slots[hit], strict=True)]


def _dale(sign):
    """A joined unit's write-once Dale sign (grown_code.GrownUnit.sign): +1 or -1, nothing else."""
    if isinstance(sign, bool) or sign not in (1, -1):
        raise ValueError(f"REFUSED: a joined unit's Dale sign is +1 or -1, got {sign!r}")
    return int(sign)


def _blas_threads(limit):
    """threadpoolctl's limit on every loaded BLAS: R-b3, the cost and the harness's one-thread pin.
    BLAS only (G1(b) panel, 2026-09-25): an unscoped limit also caps torch's OpenMP runtime, so R-b3's
    torch-at-4 setting silently ran at the BLAS count once torch had loaded OpenMP."""
    from threadpoolctl import threadpool_limits

    return threadpool_limits(limits=limit, user_api="blas")


# ---- the pools (section 2.2's contract, section 2.3's rules) -------------------------------------


def _crc_arrays(named, crc=0):
    for key in sorted(named):
        a = np.ascontiguousarray(named[key])
        crc = zlib.crc32(f"{key}|{a.dtype.str}|{a.shape}".encode("ascii"), crc)
        crc = zlib.crc32(a.tobytes(), crc)
    return crc


def _urandom_below(n):
    return int.from_bytes(os.urandom(8), "little") % n


def _urandom_kick(scale):
    """Unseeded noise of magnitude in [1, 2) x scale and random sign."""
    raw = int.from_bytes(os.urandom(8), "little")
    magnitude = (1.0 + (raw >> 11) / 2.0**53) * scale
    return magnitude if raw & 1 else -magnitude


def _unseeded_permutation(n):
    return np.argsort(np.frombuffer(os.urandom(8 * n), dtype=np.uint64), kind="stable")


#: Incremental compile r1 (docs/handoff/INCREMENTAL-COMPILE-DESIGN-1205.md section 5, C+D settled):
#: per SOURCE chunk of CHUNK_ROWS units, an order-free sum mod 2^256 of one BLAKE2b-256 digest per
#: table entry over (source, target, q, delay), q quantised exactly as the compile does. Additive,
#: so two equal entries add twice and never cancel. Slot and raw weight are left out: the compiled
#: table stores neither. Library only: no record writes these sums.
EDGE_DIGEST_SCHEME = "adhash256-blake2b-edge.v1"


def edge_digest(source, target, q, delay):
    """One entry's digest as an int: BLAKE2b-256 over four little-endian int64 values."""
    raw = np.asarray([source, target, q, delay], dtype="<i8").tobytes()
    return int.from_bytes(hashlib.blake2b(raw, digest_size=32).digest(), "little")


def _add_edges(sums, pre, post, q, delay, sign=1):
    """Add (sign = -1: take out) each entry's edge_digest to its source chunk's sum, mod ROOT_MOD.
    G11 fast restart (2026-12-21): the entries go in slices of _SLICE; each slice's 32-byte records
    are packed by numpy, grouped by chunk and hashed from one buffer, and each chunk's digests summed
    before one modular add (the sum is order-free: the same value as entry by entry). Slices run on
    up to 8 threads when there are two or more (free-threaded 3.15t hashes in parallel); memory is
    O(slice), never a list of every digest."""
    pre, post, q, delay = (np.asarray(x) for x in (pre, post, q, delay))
    m = len(pre)
    if not m:
        return sums
    bounds = [*range(0, m, _SLICE), m]

    def part(lo, hi):
        rec = np.stack([pre[lo:hi], post[lo:hi], q[lo:hi], delay[lo:hi]], axis=1).astype("<i8")
        chunks = rec[:, 0] // CHUNK_ROWS
        order = np.argsort(chunks, kind="stable")
        chunks = chunks[order]
        raw = memoryview(np.ascontiguousarray(rec[order])).cast("B")
        starts = np.flatnonzero(np.r_[True, chunks[1:] != chunks[:-1]])
        ends = np.r_[starts[1:], len(chunks)]
        blake, num, out = hashlib.blake2b, int.from_bytes, {}
        for c, a, b in zip(chunks[starts].tolist(), starts.tolist(), ends.tolist(), strict=True):
            out[c] = sum(
                num(blake(raw[32 * i : 32 * i + 32], digest_size=32).digest(), "little")
                for i in range(a, b)
            )
        return out

    workers = max(1, min(os.cpu_count() or 1, 8, len(bounds) - 1))
    if workers == 1:
        parts = map(part, bounds[:-1], bounds[1:])
    else:
        from concurrent.futures import ThreadPoolExecutor

        with ThreadPoolExecutor(workers) as ex:
            parts = list(ex.map(part, bounds[:-1], bounds[1:]))
    for got in parts:
        for c, total in got.items():
            sums[c] = (sums.get(c, 0) + sign * total) % ROOT_MOD
    return sums


#: entries per _add_edges slice (one packed buffer each; a thread per slice when there are several)
_SLICE = 1 << 20


def edge_sums(edges, frac_bits):
    """{source chunk: sum} computed from edges (pre, post, weight, delay), as the rows give them."""
    pre, post, weight, delay = (np.asarray(x) for x in edges)
    q = _quantise(weight, frac_bits)
    return _add_edges({}, pre.astype(np.int64), post.astype(np.int64), q, delay.astype(np.int64))


def table_edge_sums(syn):
    """{source chunk: sum} read from a compiled table's bundles (sees a stray entry the rows miss).
    Bundles are gathered into batches of about _SLICE entries (order-free sums: the same value as
    bundle by bundle, with memory O(batch))."""
    sums, batch, size = {}, [], 0

    def flush():
        posts = [v[0] for _, v in batch]
        sizes = np.fromiter(map(len, posts), np.int64, len(batch))
        keys = np.array([k for k, _ in batch], dtype=np.int64).reshape(-1, 3)
        _add_edges(
            sums,
            np.repeat(keys[:, 0], sizes),
            np.concatenate(posts).astype(np.int64),
            np.concatenate([v[1] for _, v in batch]).astype(np.int64),
            np.repeat(keys[:, 2], sizes),
        )

    for item in syn.bundles.items():
        batch.append(item)
        size += len(item[1][0])
        if size >= _SLICE:
            flush()
            batch, size = [], 0
    if batch:
        flush()
    return sums


def patch_edge_sums(sums, old_edges, new_edges, frac_bits):
    """The maintained sums after a patch: the touched targets' old entries out, their new ones in,
    O(k) per touched row. Returns a new dict; zero chunks are dropped so equal states compare equal."""
    out = dict(sums)
    for edges, sign in ((old_edges, -1), (new_edges, 1)):
        pre, post, weight, delay = (np.asarray(x) for x in edges)
        _add_edges(
            out,
            pre.astype(np.int64),
            post.astype(np.int64),
            _quantise(weight, frac_bits),
            delay.astype(np.int64),
            sign,
        )
    return {c: v for c, v in out.items() if v}


class _Pool:
    """One streaming pool behind section 2.2's contract.

    `step(u)` is one internal step on a per-unit drive vector and returns that step's activity;
    `percept(x)` is one wake percept: u = W_in x, the pool's own percept count, Carried for the
    first `window` percepts, a boundary fingerprint of every parameter at the last window
    percept, then the form, then T_in counted steps; phi is each unit's mean activity over the
    counted steps. Window 0 (G1(c) 2.6) is no window at all: every percept runs the form's own
    regime from percept 1, and the boundary fingerprint is taken at construction (the subclass
    takes it once its parameters exist).
    """

    name = ""
    CARRIERS = ()

    def __init__(self, config, form, w_in, *, window=WINDOW, s_settle=S_SETTLE):
        if form not in FORMS:
            raise ValueError(f"REFUSED: unknown form {form!r}")
        if int(window) < 0:
            raise ValueError("REFUSED: the window is a non-negative count of percepts")
        if int(s_settle) < 0 or int(config["T_in"]) < 1:
            raise ValueError("REFUSED: T_in must be positive, s_settle non-negative")
        self.config = dict(config)
        self.form = form
        self.w_in = None if w_in is None else np.array(w_in, dtype=np.float64)
        self.t_in = int(config["T_in"])
        self.window = int(window)
        self.s_settle = int(s_settle)
        self.count = 0
        self.boundary = None
        self.lesion_record = None
        self.observer = None

    def carriers(self):
        return {name: getattr(self, name).copy() for name in self.CARRIERS}

    def frozen(self):
        """R-b5 (iii): the parameters equal their boundary fingerprint (Front-end: its lesion's)."""
        if self.boundary is None:
            return None
        expected = self.lesion_record["params"] if self.lesion_record else self.boundary
        return self.params_fingerprint() == expected

    # Sites the duplicate-capability hook flagged, read; none replaces a pool's input matrix:
    # distinct-from: engine/brain.py::_attend_real_stream -- pools an encoder latent into a 4-d sensory channel by salience
    # distinct-from: faculties/locus_coeruleus.py::_population_spikes -- integrates one LIF pool under a constant drive
    # distinct-from: gates/selfcheck_cache.py::closure_key -- a sha256 carry key for a module closure
    # distinct-from: plasticity/eprop_kernel.py::EpropLIFBase -- the recurrent-LIF forward of the two trained perception encoders
    def replace_encoder(self, w):
        """Swap the input matrix W_in for `w` (n x 64 finite, or the n0 x 64 born-row block when
        units have joined). W_in is no part of the pool's state: its count, carriers, parameters
        and fingerprints are as they were, which is why a replay's binding records the swapped
        matrix's own crc. Joined rows are KEPT (a swap rewriting one is refused by name), and a
        brain's own reservoir (`swap_requires_journal`) takes a swap only through
        growth/feed_readout.journal_swap (encoder-swap-joined-rows-DESIGN-DRAFT.md r2)."""
        if getattr(self, "swap_requires_journal", False):
            raise ValueError(
                "REFUSED: this pool is a brain's reservoir; an encoder swap goes through journal_swap"
            )
        self.w_in = swapped_encoder(self, w)
        restart = getattr(self, "_restart_root", None)  # v5 sums, on a hosted pool only
        if restart is not None:
            restart()

    def percept(self, x):
        if self.w_in is None:
            raise ValueError("REFUSED: this pool was built without an encoder")
        return self.percept_drive(self._drive(x))

    # distinct-from: instruments/pool_selection.py::degenerate -- a constancy test on phi rows, no drive
    # distinct-from: growth/grown_feed.py::check_feed -- validates feed synapses, computes no drive
    # distinct-from: instruments/h01_distance_kernel.py::_exp -- an exp of a log width
    # distinct-from: instruments/prior_drift_harness.py::drive_classes -- picks unit subsets, no W x
    # distinct-from: growth/h01_ingest.py::drive_indices -- picks liveness units, no W x
    def _drive(self, x):
        """W_in x. A fixed-fan-in W_in (every row the same count of nonzeros, fewer than its width)
        sums only each row's kept columns, ascending: bit-identical to `drive` (the skipped terms
        are exact zeros) at O(n x k_in). The kept columns are cached per W_in array object."""
        cache = getattr(self, "_kept", None)
        if cache is None or cache[0] is not self.w_in:
            nz = self.w_in != 0.0
            k = int(nz[0].sum()) if nz.shape[0] else 0
            sparse = 0 < k < nz.shape[1] and bool(np.all(nz.sum(axis=1) == k))
            cols = np.nonzero(nz)[1].reshape(nz.shape[0], k) if sparse else None
            self._kept = cache = (self.w_in, cols)
        cols = cache[1]
        if cols is None:
            return drive(self.w_in, x)
        x = np.asarray(x, dtype=np.float64)
        if x.shape != (self.w_in.shape[1],):
            raise ValueError(f"REFUSED: drive shapes {self.w_in.shape} and {x.shape}")
        kept = np.take_along_axis(self.w_in, cols, axis=1) * x[cols]
        return np.cumsum(np.concatenate([np.zeros((cols.shape[0], 1)), kept], axis=1), axis=1)[
            :, -1
        ]

    # distinct-from: faculties/affect_integrator.py -- a jittered LIF unit pool, no external reservoir drive
    # distinct-from: faculties/task_set.py -- advances a working-memory pool with no external input
    # distinct-from: faculties/vital_nuclei.py -- a respiratory drive from CO2, not a reservoir's input
    # distinct-from: growth/neurogenesis_engine.py -- feeds an engine percepts; no pool drive is added
    # distinct-from: instruments/carried_state_driver.py -- runs stages under pool_selection's protocol
    # (all five read 2026-10-07; no caller of percept_drive or percept_fed exists outside this module)
    def percept_fed(self, x, feed):
        """G3 P5 feed port: percept with `feed` (one external drive per pool unit) added to W_in x.

        A zero feed is byte-identical to percept; a wrong-length or non-finite feed is REFUSED.
        """
        feed = np.asarray(feed)
        if (
            feed.dtype.kind not in "fiu"
        ):  # never cast a complex/object feed (1j -> 0, complex NaN hidden)
            raise ValueError(f"REFUSED: the feed must be real numbers, got dtype {feed.dtype}")
        feed = feed.astype(np.float64)
        if feed.shape != (self.n,) or not np.all(np.isfinite(feed)):
            raise ValueError(f"REFUSED: the feed must be {self.n} finite drives, got {feed.shape}")
        if self.w_in is None:
            raise ValueError("REFUSED: this pool was built without an encoder")
        return self.percept_drive(self._drive(x) + feed)

    def percept_drive(self, u):
        u = np.asarray(u, dtype=np.float64)
        self.count += 1
        adapting = self.count <= self.window
        if not adapting and self.form in ("reset", "settled"):
            self.reset_carriers()
            for _ in range(self.s_settle if self.form == "settled" else 0):
                self._tick(u)
        total = np.zeros(self.n)
        for _ in range(self.t_in):
            total = total + self._tick(u)
        if self.count == self.window:
            self._at_boundary()
        return total / self.t_in

    def _tick(self, u):
        # D11: the observer call that stood here is RETIRED (P2 merge); KernelTick.tick reads the one
        # recording flag on KernelState and KernelLsmPool._adapter keeps the (pool, activity) contract.
        return self.step(u)

    def _at_boundary(self):
        self.boundary = self.params_fingerprint()
        if self.form == "front_end":
            before = {key: value.copy() for key, value in self.params().items()}
            self.lesion()
            after = self.params()
            self.lesion_record = {
                "params": self.params_fingerprint(),
                "changed": sorted(k for k in after if not np.array_equal(before[k], after[k])),
            }


class LsmPool(_Pool):
    """g1: spiking_ssm's fixed sparse LIF reservoir, hard reset to 0 at threshold 1."""

    # The network, not an arithmetic: stored lists, leak, gain, the window-0 boundary, the lesion's
    # rule, the parameters and R-b4's kick. Its float64 step (the port) went with the host switch
    # after G1(c)'s migration gate (2.9, 3.3); KernelLsmPool, the one pool implementation, supplies
    # the carriers, reset_carriers and step.
    name = "lsm"

    def __init__(self, pre, w, config, form="carried", w_in=None, **kwargs):
        super().__init__(config, form, w_in, **kwargs)
        self.pre = np.array(pre, dtype=np.int64)
        self.w = np.array(w, dtype=np.float64)
        self.n = self.pre.shape[0]
        self.lam = float(config["lambda"])
        self.g = config["g"]
        self.reset_carriers()
        if self.window == 0:
            # no window: the parameters are final from construction, so the boundary fingerprint
            # (and Front-end's lesion) exist now; percept_drive never reaches count == window
            self._at_boundary()

    def lesion(self):
        self.w = np.zeros_like(self.w)

    def params(self):
        return {"pre": self.pre, "w": self.w}

    def perturb(self):
        unit, noise = _urandom_below(self.n), _urandom_kick(LSM_THRESH)
        v = self.v.copy()
        v[unit] += noise
        self.v = v
        return {"unit": unit, "noise": noise}


# ---- g1 hosted on KernelTick (G1(c) 2.9) ---------------------------------------------------------


def _lineage_host(frac_bits, p_parts):
    """The hosted pool's fixed-point width and partition count: each as given, else the lineage's
    recorded value (the determinism gate's binding frac_bits, the partition baseline's P). A value
    that is not given and not recorded is refused: the host takes a measurement, never a pick."""
    from snn_data_lake.gates.determinism_gate import binding_frac_bits
    from snn_data_lake.reservoir.kernel_tick import PARTITION_BASELINE

    if frac_bits is None:
        frac_bits = binding_frac_bits()
        if frac_bits is None:
            raise ValueError(
                "REFUSED: no binding frac_bits is recorded (tools/determinism_baseline.json)"
            )
    if p_parts is None:
        if not PARTITION_BASELINE.exists():
            raise ValueError(
                "REFUSED: no lineage partition baseline is recorded (tools/kernel_partition_baseline.json)"
            )
        p_parts = json.loads(PARTITION_BASELINE.read_text())["P"]
    if int(frac_bits) < 1 or int(p_parts) < 1:
        raise ValueError("REFUSED: frac_bits and p_parts are positive counts")
    return int(frac_bits), int(p_parts)


#: structure kinds that change the pool but that `KernelLsmPool.replay_structure` does not apply yet:
#: REFUSED by name, never passed over (reviewer C on PR 38). The encoder swap row is designed on
#: PR 14's stack (encoder-swap note r2); remove its name here when its replay is built.
UNBUILT_STRUCTURE_ROWS = ("reservoir_encoder_swap", "reservoir_encoder_swap_commit")
#: The row kinds a v4 record's structure_watermark counts, declared once (reviewers C and D,
#: 2026-12-05 10:32Z): this pool's join, leave and COMMITTED encoder-swap rows (PR 41's commit row;
#: a pending swap row and a block row do not change the pool), in journal order. Replay still
#: refuses the swap kinds by name until their replay is built; a change to this tuple is a new schema.
WATERMARK_ROW_KINDS = ("join", "leave", "reservoir_encoder_swap_commit")

#: Pool structure root v5 (docs/handoff/POOL-FINGERPRINT-V5-DESIGN-1205.md r1, C+D 2026-12-05):
#: per-row BLAKE2b-256 digests summed mod 2^256 per chunk of CHUNK_ROWS rows; the root is the sum of
#: the chunk sums, beside a header digest of the pool-level terms. Library only: no record writes it.
STRUCTURE_ROOT_SCHEME = "adhash256-blake2b-row.v1"
CHUNK_ROWS = 4096
ROOT_MOD = 1 << 256
#: the stored attributes the compile reads that a row digest or the header covers (static red)
ROOT_COVERED = frozenset({"pre", "w", "_self_w", "_spec", "n", "frac_bits", "DELAY", "lam"})
#: read by the compile, covered by neither on purpose: the partition count (the table and every
#: fingerprint are P-independent by construction)
ROOT_EXEMPT = frozenset({"p_parts"})
#: every writer of a covered array (D's static red, tests/test_pool_structure_root.py), with what it
#: does to the maintained sums
ROOT_WRITERS = {
    "reservoir/recurrent_pool.py::__init__": "construction: sums not started",
    "reservoir/recurrent_pool.py::_assign_once": "construction (first build): sums not started",
    "reservoir/recurrent_pool.py::apply_join": "updates the touched rows' digests",
    "reservoir/recurrent_pool.py::apply_leave": "updates the touched rows' digests",
    "reservoir/recurrent_pool.py::replace_encoder": "rewrites every w_in row: restarts the sums",
    "reservoir/recurrent_pool.py::apply_swap": "a journaled swap rewrites w_in rows: restarts the sums",
    "reservoir/recurrent_pool.py::lesion": "zeroes every w: restarts the sums",
    "reservoir/recurrent_pool.py::rebuild_joins": (
        "a restart's one-pass rebuild on a freshly born pool rewrites pre/w/w_in: restarts the sums"
    ),
    "reservoir/recurrent_pool.py::check_window_zero": "a red on its own throwaway pools",
    "growth/feed_readout.py::pool_arm": "throwaway arm copies, never the brain's pool",
    "instruments/g9_wiring_freeze.py::check_planted": (
        "G9 arm A11's planted check on a throwaway home: scales one w_in row and puts it back in a "
        "finally; the sums are not restarted, right only because nothing joins, saves or checks the "
        "root in between"
    ),
}


def _header_value(value):
    """The header's explicit types: dict (str keys), list/tuple, bool, int (numpy integers
    included), float (numpy floats included, written by repr of the Python float), str, None.
    Any other type is a TypeError, never repr'd (C+D: repr is unstable across processes)."""
    if value is None or isinstance(value, (bool, str)):
        return value
    if isinstance(value, (int, np.integer)):
        return int(value)
    if isinstance(value, (float, np.floating)):
        return repr(float(value))
    if isinstance(value, (list, tuple)):
        return [_header_value(v) for v in value]
    if isinstance(value, dict) and all(isinstance(k, str) for k in value):
        return {k: _header_value(v) for k, v in value.items()}
    raise TypeError(f"REFUSED: a structure header term of type {type(value).__name__}")


def canonical_row(fields):
    """The canonical bytes of one row: each (tag, value) as tag length, tag, then a 4-byte length
    and the value (0xFFFFFFFF = absent, so an absent field never hashes like an empty or another
    absent field). Floats as little-endian float64 with negative zero folded to zero; NaN refused;
    integers as little-endian int64; bytes as given."""
    out = bytearray(b"sndl.pool.row.v1")
    for tag, value in fields:
        t = tag.encode("ascii")
        out += len(t).to_bytes(1, "little") + t
        if value is None:
            out += (0xFFFFFFFF).to_bytes(4, "little")
            continue
        if isinstance(value, bytes):
            b = value
        else:
            a = np.asarray(value)
            if a.dtype.kind == "f":
                if np.isnan(a).any():
                    raise ValueError(f"REFUSED: NaN in canonical row field {tag!r}")
                b = (a.astype("<f8") + 0.0).tobytes()  # -0.0 + 0.0 == +0.0
            else:
                b = a.astype("<i8").tobytes()
        out += len(b).to_bytes(4, "little") + b
    return bytes(out)


class KernelLsmPool(LsmPool):
    """g1 hosted on KernelTick: LsmPool's network (the same draws, realization seed and index; never
    a second candidate), its recurrent weights compiled once into fixed-point bundles at the
    lineage's binding frac_bits (post = each unit's own index repeated k times, delay 1) and its
    external drive quantized per step as rint(g * u * 2**frac_bits). One KernelTick.tick is one pool
    step, and the activity is the fired mask as float64, so percept_drive, T_in, S_settle, the four
    forms, the window and its boundary are inherited unchanged. The arithmetic is the host's own:
    integer accumulation, a float32 membrane, the decay applied in float32, threshold 1.0, reset 0,
    no refraction (the weights and the drive round at 2**-frac_bits).

    Carriers: `v` (a float32 view of the state's membranes), `s` (the last tick's fired mask) and
    `acc` (the partitions' integer accumulators summed: the charge in flight, which at delay 1 is
    all of it between ticks). `reset_carriers` builds a fresh KernelState and KernelTick over the
    SAME compiled table. `frac_bits`, `p_parts` and `threads` are constructor options, defaulting to
    the lineage's record; a non-binding frac_bits is for fixtures and the quantization-sensitivity
    reading, and is named by host_policy().

    The class attributes are the host's policy and the two hooks below its quantization and edge
    list. G1(c) 2.9 kept this host and deleted the port and the host switch after the results record
    (3.3): this is the one pool implementation.
    """

    CARRIERS = ("v", "s", "acc")
    THR = LSM_THRESH
    V_RESET = 0.0
    REFRAC_TICKS = 0
    DELAY = 1

    def __init__(
        self,
        pre,
        w,
        config,
        form="carried",
        w_in=None,
        *,
        frac_bits=None,
        p_parts=None,
        threads=1,
        neuron_models=None,
        recording_seed=None,
        slow_units=None,
        **kwargs,
    ):
        from snn_data_lake.growth.neuron_zoo import PURE_LIF

        #: per-unit decay (G5 leak-mix row, 2026-12-21): None = every unit at lambda (the scalar
        #: path, byte-identical); else SLOW_RULE's units at `decay`, keyed by the recording seed
        self._slow = _slow_spec(slow_units)
        if self._slow is not None and recording_seed is None:
            raise ValueError("REFUSED: slow units are keyed by the recording seed; none is given")
        if self._slow is not None and neuron_models is not None:  # reviewers A+B (c)
            raise ValueError(
                "REFUSED: slow units on a neuron_models pool: no per-kind slow rule is defined"
            )

        #: D4 Phase B (A22.3-A22.6): the neuron-model spec, and each unit's write-once model id
        #: (born units by the spec's one assignment function at the first build, joined units from
        #: their join row), held on the pool like the signs because reset and join rebuild the kernel
        self._spec = PURE_LIF if neuron_models is None else neuron_models
        self._model_ids = None
        #: the per-unit self-weight vector beside the k slots (debate item 2): None unless the spec
        #: names autapse; then one delay-1 self-edge per nonzero entry, keyed by the recording seed
        self._self_w = None
        self._recording_seed = recording_seed
        self.frac_bits, self.p_parts = _lineage_host(frac_bits, p_parts)
        self.threads = int(threads)
        self._syn = None  # compiled by the first reset_carriers, from self.pre and self.w
        self._kt = None
        self._s = None
        self._signs = None  # every born unit is unsigned; join() writes each joined unit's sign
        self._observer = None  # the pool-level (pool, activity) callback; see the observer property
        self._joined = {}  # pool index -> {(row, slot): prior source} of each v2 join applied
        self._left = set()  # pool indices of joined units that left (masked; N never shrinks)
        self._left_idx = np.zeros(0, dtype=np.int64)  # the same, sorted, rebuilt at each leave
        self.leave_digest_log = []  # leave rows whose dropped-charge digest differed on replay
        self.compile_log = []  # incremental-compile fallbacks to the full compile (r1 (a))
        self._edge_sums = None  # maintained edge-digest sums (r1 (c)), started by a restart replay
        self._unit_ids = {}  # pool index -> the ledger unit id of a joined unit (in its row digest)
        self._chunk_sums = None  # the maintained v5 chunk sums, started by structure_root()
        super().__init__(pre, w, config, form, w_in, **kwargs)
        if self._spec.scales == "matched":  # A25.4: a fitted constant, fail closed elsewhere
            from snn_data_lake.growth.neuron_zoo import MATCHED_CONFIG, MATCHED_UNITS

            if self.config != MATCHED_CONFIG or self.n != MATCHED_UNITS:
                raise ValueError(
                    "REFUSED: the matched scales have a band check only for "
                    f"{MATCHED_CONFIG} at {MATCHED_UNITS} units (D4 A25.4)"
                )
        self.n0 = self.n  # the born size, recorded once at birth; joins never change it
        self.joins = []  # every applied join row, in order: what a restart replays (P4b)
        self.leaves = []  # every applied leave row, in order (its `n` places it among the joins)

    # -- the host's tables -------------------------------------------------------------------------

    def _edges(self, pre=None, w=None):
        """(pre, post, weight, delay) of the synapse table: row i of the stored lists is unit i's
        incoming entries, so post is i repeated k times; a duplicate (pre, post) pair is kept.
        `pre` and `w` stage lists that are not yet the pool's (a join's, checked before its write)."""
        pre = self.pre if pre is None else pre
        w = self.w if w is None else w
        units, fan_in = pre.shape
        post = np.repeat(np.arange(units, dtype=np.int64), fan_in)
        return pre.ravel(), post, w.ravel(), np.full(units * fan_in, self.DELAY, np.int64)

    def _all_edges(self, pre=None, w=None, self_w=None):
        """Every edge of the table in the full compile's order: the k-table edges, then (D4 Phase B,
        debate item 2) one self-edge per nonzero entry of the self-weight vector per autapse delay."""
        pre, post, weight, delay = self._edges(pre, w)
        self_w = self._self_w if self_w is None else self_w
        if self_w is None:
            return pre, post, weight, delay
        columns = self_w.reshape(len(self_w), -1)  # (n,) -> (n, 1): column j is delays[j]
        for j, d in enumerate(self._spec.autapse_delays):
            own = np.flatnonzero(columns[:, j]).astype(np.int64)
            pre, post = np.concatenate([pre, own]), np.concatenate([post, own])
            weight = np.concatenate([weight, columns[own, j]])
            delay = np.concatenate([delay, np.full(len(own), d, np.int64)])
        return pre, post, weight, delay

    def _compile(self, pre=None, w=None, self_w=None):
        """The table from `_all_edges` (`pre`, `w`, `self_w` stage a join's)."""
        units = self.n if pre is None else len(pre)
        self_w = self._self_w if self_w is None else self_w
        edges = self._all_edges(pre, w, self_w)
        if self_w is None:
            return Synapses(*edges, units, self.p_parts, self.frac_bits)
        # the ring size is the spec's, never the edges' (a delay whose weights all round off keeps it)
        delays = self._spec.autapse_delays
        return Synapses(*edges, units, self.p_parts, self.frac_bits, max_delay=max(delays))

    def _row_edges(self, rows, pre=None, w=None, self_w=None):
        """The table's edges INTO target `rows` (row i of the k-table, then i's self-edges per autapse
        delay), each target in the full compile's order; a row past the arrays has none."""
        pre = self.pre if pre is None else pre
        w = self.w if w is None else w
        self_w = self._self_w if self_w is None else self_w
        out = ([], [], [], [])
        for i in sorted(int(r) for r in rows):
            if i >= len(pre):
                continue
            k = pre.shape[1]
            for part, vals in zip(out, (pre[i], [i] * k, w[i], [self.DELAY] * k), strict=True):
                part.extend(np.asarray(vals).tolist())
            if self_w is not None:
                column = np.atleast_1d(self_w[i])
                for j, d in enumerate(self._spec.autapse_delays):
                    if column[j] != 0:
                        for part, v in zip(out, (i, i, float(column[j]), d), strict=True):
                            part.append(v)
        return (
            np.asarray(out[0], np.int64),
            np.asarray(out[1], np.int64),
            np.asarray(out[2], np.float64),
            np.asarray(out[3], np.int64),
        )

    def _patched(self, syn, touched, pre, w, self_w, drop=()):
        """INCREMENTAL COMPILE r1 (C+D confirmed; library, no live caller yet): patch `syn`, the
        sleep-transaction copy's table, IN PLACE from the touched rows to the table `_compile(pre,
        w, self_w)` would make, and return it. Every changed edge must lie in a touched row (the
        apply path derives them). An in-flight bundle whose content would change is REFUSED, the
        rule the full compile enforces (`_check_in_flight_staged`). A table-wide change (a delay
        above max_delay, another frac_bits) falls back to the full compile, logged in
        `compile_log`. `drop` names a leaving unit, whose own in-flight self bundles the leave drops
        (apply_leave's rule), so they are not checked. Also returns the old and new edges of the
        touched rows (for the sums)."""
        old = self._row_edges(touched)
        new = self._row_edges(touched, pre, w, self_w)
        try:
            plan = plan_patch(syn, touched, old, new, len(pre), self.frac_bits)
        except TableWideChange as exc:
            self.compile_log.append({"fallback": "full compile", "reason": str(exc)})
            return self._compile(pre, w, self_w), old, new
        live = self._kt.syn.bundles
        for key in sorted({key for ring in self._kt._rings for slot in ring for key in slot}):
            if key in plan and key[0] not in drop:
                was, now = live[key], plan[key]
                if now is None or not (
                    np.array_equal(was[0], now[0]) and np.array_equal(was[1], now[1])
                ):
                    raise ValueError(
                        f"REFUSED: in-flight bundle {key} resolves differently when staged"
                    )
        apply_patch(syn, plan, len(pre))
        return syn, old, new

    def _resum(self, old_edges, new_edges):
        """The maintained edge sums after a patched join or leave, when a restart started them."""
        if self._edge_sums is not None:
            self._edge_sums = patch_edge_sums(self._edge_sums, old_edges, new_edges, self.frac_bits)

    def table_check(self, maintained=None):
        """The boot check (r1 (c)/(d)): the edge-digest sums from the rows, from the compiled table,
        and (when given) the maintained ones agree per source chunk. REFUSED by name otherwise.
        Returns the sums."""
        rows = {c: v for c, v in edge_sums(self._all_edges(), self.frac_bits).items() if v}
        table = {c: v for c, v in table_edge_sums(self._syn).items() if v}
        if rows != table:
            bad = sorted(set(rows) ^ set(table) | {c for c in rows if rows[c] != table.get(c)})
            raise ValueError(f"REFUSED: the table disagrees with the rows in source chunks {bad}")
        if maintained is not None and maintained != rows:
            raise ValueError("REFUSED: the maintained edge sums disagree with the rows")
        return rows

    def _assign_once(self):
        """The born units' model ids and self-weights, by the spec's ONE assignment function, at
        the first build only (write-once, like the signs)."""
        if self._model_ids is not None:
            return
        from snn_data_lake.growth.neuron_zoo import assign_models

        if self._spec.rule != "pure" and self.w_in is None:
            raise ValueError("REFUSED: a mixed spec ranks units by their encoder rows; none")
        self._model_ids, self._self_w = assign_models(
            self._spec,
            np.zeros((self.n, 1)) if self.w_in is None else self.w_in,
            self._recording_seed,
        )

    def params(self):
        """LsmPool's parameters, and the self-weight vector when the spec names autapse (it is in
        every params fingerprint, so a restore check covers it; absent, the dict is K's)."""
        params = super().params()
        if self._slow is not None:  # reviewers A+B (2026-12-21): a lost vector fails the check;
            params = dict(params, unit_decay=self.unit_decay)  # an unmasked pool keeps its dict
        if self._self_w is None:
            return params
        # the ring size enters only when the spec names autapse (a pool with none keeps K's dict)
        ring = np.array([max(self._spec.autapse_delays)], dtype=np.int64)
        return dict(params, self_w=self._self_w, max_delay=ring)

    def _at_boundary(self):
        super()._at_boundary()
        if self.lesion_record is not None and self._self_w is not None:
            # the lesion zeroes the k table only: "no recurrence between units; self-edges kept"
            self.lesion_record["self_edges_kept"] = int(np.count_nonzero(self._self_w))

    def _quantize_drive(self, drive_vector):
        """The external drive in the host's fixed point: the same rint convention as the weights."""
        return np.rint(drive_vector * 2**self.frac_bits).astype(np.int64)

    def _start(self):
        # D11 (PREREG A3 B2): the recording flag rides every rebuilt state, like the signs below. A
        # pool-level callback re-binds the adapter; a state-level recorder is carried unchanged (reset,
        # join); a state-level recorder that overwrote the pool's adapter is REFUSED, never dropped.
        kt = getattr(self, "_kt", None)  # absent on a __deepcopy__ dup until this builds it
        old = None if kt is None else kt.state.observer
        if self._observer is not None:
            if old is not None and old != self._adapter:
                raise ValueError("REFUSED: a state-level recorder overwrote the pool observer")
            carry = self._adapter
        else:
            carry = None if old == self._adapter else old
        registry = self._spec.registry(self.lam)
        self._assign_once()
        extra = []
        if len(registry) > 1:
            extra.append(("model", "|u1"))
        for model in registry:
            extra.extend(f for f in model.fields if f not in extra)
        state = KernelState([("pool", self.n)], extra_fields=extra)
        state.arrays["thr"][:] = self.THR
        if self._signs is not None:  # the network's write-once signs, never a carrier a reset wipes
            state.arrays["sign"][:] = self._signs
        if len(registry) > 1:  # the write-once model ids, likewise
            state.arrays["model"][:] = self._model_ids
        state.observer = carry
        self._kt = KernelTick(
            state,
            self._syn,
            decay=self.lam,
            v_reset=self.V_RESET,
            refrac_ticks=self.REFRAC_TICKS,
            threads=self.threads,
            models=registry,
            unit_decay=self.unit_decay,
        )
        self._s = np.zeros(self.n, dtype=bool)

    @property
    def slow_mask(self):
        """The slow units (SLOW_RULE over every unit, joined ones included), or None (read-only)."""
        if self._slow is None:
            return None
        return self._mask(self.n)

    def _mask(self, n):
        """SLOW_RULE's units 0..n-1, cached: the rule is prefix-stable, so a join hashes only its
        own new index (reviewer C, PR 150 L2) and a longer cache is a valid prefix."""
        have = getattr(self, "_mask_cache", None)
        if have is None or len(have) < n:
            start = 0 if have is None else len(have)
            tail = slow_unit_mask(self._recording_seed, n, self._slow["frac"], start=start)
            have = tail if have is None else np.concatenate([have, tail])
            have.flags.writeable = False
            self._mask_cache = have
        return have[:n]

    @property
    def unit_decay(self):
        """Each unit's float32 retention (lambda, or the slow decay on a slow unit), or None: the
        vector the kernel runs, for a caller's slow-count check (the posed path, N5)."""
        if self._slow is None:
            return None
        cached = getattr(self, "_decay_cache", None)  # the kernel is rebuilt per reset: once per n
        if cached is None or len(cached) != self.n:
            cached = self._decay_cache = self._decay_vector(self.n)
        return cached

    def _decay_vector(self, n):
        lam, slow = np.float32(self.lam), np.float32(self._slow["decay"])
        out = np.where(self._mask(n), slow, lam).astype(np.float32)
        out.flags.writeable = False
        return out

    def slow_record(self):
        """The binding entry: rule, fraction, slow value, and the born units' mask crc; None when
        the pool has no slow units (the record keeps its exact bytes)."""
        if self._slow is None:
            return None
        born = self._mask(self.n0)
        return {
            "rule": SLOW_RULE,
            "frac": self._slow["frac"],
            "decay": self._slow["decay"],
            "born_mask_crc": zlib.crc32(np.packbits(born).tobytes()),
        }

    def _live_edges(self, syn=None):
        """The live bundles' (post, pre, q) triples as three int64 arrays sorted by (post, pre, q):
        independent of P and of bundle order, a duplicate edge kept. `syn` stages another table."""
        syn = self._syn if syn is None else syn
        items = list(syn.bundles.items())
        return self._sorted_edges([k for k, _ in items], [v for _, v in items])

    def _edges_crc(self, syn=None, crc=0):
        """_crc_arrays(self._live_edges(syn), crc), the same value, with the edge bodies' crc32s
        kept per table object (G11 fast fingerprint 2026-12-21; lens A's form): each array's
        header is hashed as before and its body folded in by zlib.crc32_combine. The kept crcs
        (_EDGE_CRC, a weak map: a few ints per table, freed with it) are served again only while
        the table's bundles dict holds the very same keys and bundle objects in the same order and
        the pool's DELAY is the same. SOUND WHILE BUNDLE ARRAYS ARE READ-ONLY (incremental compile
        (i)): a write must then rebind a bundle, add or drop a key, and each misses; a rule that
        writes bundle arrays in place must also drop this entry (INCREMENTAL-COMPILE-DESIGN-1205.md,
        dated note 2026-12-21)."""
        syn = self._syn if syn is None else syn
        items = list(syn.bundles.items())  # one snapshot of keys and bundles
        keys, vals = [k for k, _ in items], [v for _, v in items]
        try:
            hit = _EDGE_CRC.get(syn)
        except TypeError:  # a table stand-in with no weak reference (tests): computed each time
            hit = None
        if not (
            hit is not None
            and hit[0] == self.DELAY
            and hit[1] == keys
            and all(map(operator.is_, hit[2], vals))
        ):
            parts = []
            for name, a in sorted(self._sorted_edges(keys, vals).items()):
                a = np.ascontiguousarray(a)
                head = f"{name}|{a.dtype.str}|{a.shape}".encode("ascii")
                parts.append((head, zlib.crc32(memoryview(a).cast("B")), a.nbytes))
            hit = (self.DELAY, keys, vals, parts)
            try:
                _EDGE_CRC[syn] = hit
            except TypeError:
                pass
        for head, body, size in hit[3]:
            crc = zlib.crc32_combine(zlib.crc32(head, crc), body, size)
        return crc

    def _sorted_edges(self, keys, vals):
        """_live_edges' triples, uncached. The lexsort fixes the order, so the bundles are read in
        dict order (no key sort) with C-level maps; equal triples are equal values either way."""
        if not keys:
            empty = np.zeros(0, dtype=np.int64)
            return {"edge_post": empty, "edge_pre": empty, "edge_q": empty}
        post_parts = list(map(operator.itemgetter(0), vals))
        posts = np.concatenate(post_parts)
        qs = np.concatenate(list(map(operator.itemgetter(1), vals)))
        sizes = np.fromiter(map(len, post_parts), np.int64, len(keys))
        pres = np.repeat(np.fromiter(map(operator.itemgetter(0), keys), np.int64, len(keys)), sizes)
        delays = np.fromiter(map(operator.itemgetter(2), keys), np.int64, len(keys))
        if np.all(delays == self.DELAY):  # every delay 1: today's triples, unchanged
            wide = posts.dtype == qs.dtype == np.int64  # the table's own dtype (packing needs 64)
            packed = _packed_sort(posts, pres, qs) if wide else None
            if packed is not None:
                return dict(zip(("edge_post", "edge_pre", "edge_q"), packed, strict=True))
            order = np.lexsort((qs, pres, posts))
            return {"edge_post": posts[order], "edge_pre": pres[order], "edge_q": qs[order]}
        # autapse delays 2-3: the delay is part of each edge (a staged table that moves one differs)
        ds = np.repeat(delays, sizes)
        order = np.lexsort((ds, qs, pres, posts))
        return {
            "edge_post": posts[order],
            "edge_pre": pres[order],
            "edge_q": qs[order],
            "edge_delay": ds[order],
        }

    # -- the carriers ------------------------------------------------------------------------------

    @property
    def v(self):
        return self._kt.state.arrays["v"]

    @v.setter
    def v(self, value):
        self._kt.state.arrays["v"][:] = value

    @property
    def s(self):
        return self._s

    @s.setter
    def s(self, value):
        self._s = np.array(value, dtype=bool)

    @property
    def acc(self):
        return np.sum(np.stack(self._kt._acc), axis=0)

    @acc.setter
    def acc(self, value):
        value = np.asarray(value, dtype=np.int64)
        for part, members in enumerate(self._kt._members):
            self._kt._acc[part][:] = 0
            self._kt._acc[part][members] = value[members]

    # -- the recording flag (D11): one install point per pool --------------------------------------
    # distinct-from: substrate/home.py::set_append_observer -- the process-wide LAKE append observer;
    #   this is a reservoir pool's view of the per-kernel recording flag on KernelState.
    # distinct-from: faculties/task_set.py::step -- ticks a working-memory LIF pool; no recorder.
    # distinct-from: engine/brain.py::_regions_for -- names the regions with live output this tick.
    # distinct-from: instruments/carried_state_campaign.py::_pool_invariance,
    #   instruments/carried_state_controls.py::_pool_control, instruments/carried_state_stages.py::
    #   stage_causality -- pool REPLAY controls over recorded streams; none installs a tick hook.
    #   All five sites read 2026-11-06.

    @property
    def observer(self):
        """The pool-level (pool, activity) callback if set, else a state-level recorder installed on
        the live KernelState, else None (so a carrier guard sees either kind). A pool-level callback
        whose adapter was overwritten at state level is REFUSED, never returned dead (#8831 N1)."""
        kt = getattr(self, "_kt", None)
        if self._observer is not None:
            if kt is not None and kt.state.observer != self._adapter:
                raise ValueError(
                    "REFUSED: a state-level write overwrote this pool's callback adapter"
                )
            return self._observer
        return None if kt is None else kt.state.observer

    @observer.setter
    def observer(self, fn):
        kt = getattr(self, "_kt", None)
        current = None if kt is None else kt.state.observer
        foreign = current is not None and current != self._adapter
        if fn is not None and foreign:
            raise ValueError(
                "REFUSED: one install point per pool: a state-level recorder is present"
            )
        self._observer = fn
        if kt is not None and not foreign:
            kt.state.observer = self._adapter if fn is not None else None

    def _adapter(self, kt, fired):
        """The state-level hook a pool-level callback rides: this tick's mask as the pool's float64
        activity, `s` set first so the callback sees THIS tick's spikes (step re-sets it identically)."""
        s = np.zeros(self.n, dtype=bool)
        s[fired] = True
        self._s = s
        self._observer(self, s.astype(np.float64))

    def reset_carriers(self):
        self._assign_once()  # the self-weights enter the table the first compile builds
        if self._syn is None:
            self._syn = self._compile()
        self._start()

    def _masked(self, u):
        """`u` as float64 with the external drive of every unit that left set to 0 (percept_fed's
        feed included); every step, the twins' too, passes its drive through here."""
        u = np.asarray(u, dtype=np.float64)
        if self._left_idx.size:
            u = u.copy()
            u[self._left_idx] = 0.0
        return u

    def step(self, u):
        u = self._masked(u)
        fired = self._kt.tick(self._quantize_drive(self.g * u))
        s = np.zeros(self.n, dtype=bool)
        s[fired] = True
        self._s = s
        return s.astype(np.float64)

    # -- the front-end lesion, the fingerprints, the policy ----------------------------------------

    def _zero_in_flight(self):
        for part in range(self.p_parts):
            self._kt._acc[part][:] = 0

    def lesion(self):
        """Every recurrent weight zero (the port's rule), the table recompiled, and every in-flight
        accumulator zeroed: charge already delivered into acc was computed from the old weights,
        which the port's zero-weight sum would never add at its next step."""
        super().lesion()
        self._syn = self._compile()
        self._kt.syn = self._syn
        self._zero_in_flight()
        self._restart_root()

    # -- the v5 structure root (library; POOL-FINGERPRINT-V5-DESIGN-1205.md r1) --------------------

    def _row_fields(self, i):
        uid = self._unit_ids.get(i)
        return [
            ("index", np.array([i])),
            ("pre", self.pre[i]),
            ("w", self.w[i]),
            ("self_w", None if self._self_w is None else np.atleast_1d(self._self_w[i])),
            ("w_in", None if self.w_in is None else self.w_in[i]),
            ("sign", np.array([int(self.signs[i])])),
            ("model", None if self._model_ids is None else np.array([int(self._model_ids[i])])),
            ("left", np.array([int(i in self._left)])),
            ("unit_id", None if uid is None else str(uid).encode("utf-8")),
        ]

    def row_digest(self, i):
        """Unit i's row digest, a 256-bit integer."""
        raw = hashlib.blake2b(canonical_row(self._row_fields(int(i))), digest_size=32).digest()
        return int.from_bytes(raw, "little")

    def header_digest(self):
        """The pool-level terms no row carries: scheme, n, k, decay, gain, T_in, window, the fixed
        point, the k-table delay, the autapse delays and the model table. The model table carries
        the models' behaviour fingerprints, so a kernel edit changes the header: disposition as the
        reservoir binding's `models` check (D4 A22): a record bound to another build is refused
        and KEPT, never rewritten."""
        head = {
            "scheme": STRUCTURE_ROOT_SCHEME,
            "n": int(self.n),
            "k": int(self.pre.shape[1]),
            "lambda": float(self.lam),
            "g": float(self.config["g"]),
            "T_in": int(self.config["T_in"]),
            "window": int(self.window),
            "frac_bits": int(self.frac_bits),
            "delay": int(self.DELAY),
            "autapse_delays": list(self._spec.autapse_delays),
            "models": self._spec.record(self.lam),
        }
        blob = json.dumps(_header_value(head), sort_keys=True, separators=(",", ":"))
        return hashlib.blake2b(blob.encode("utf-8"), digest_size=32).hexdigest()

    def _chunk_sum(self, c):
        rows = range(c * CHUNK_ROWS, min(self.n, (c + 1) * CHUNK_ROWS))
        return sum(self.row_digest(i) for i in rows) % ROOT_MOD

    def structure_root(self):
        """{scheme, n, header, root, chunks}: `chunks` the chunk sums as binary (32 bytes each,
        little-endian), `root` their sum mod 2^256 as hex. The first call computes every chunk and
        starts the maintained sums; apply_join / apply_leave then update the touched rows only."""
        if self._chunk_sums is None:
            self._chunk_sums = [self._chunk_sum(c) for c in range(-(-self.n // CHUNK_ROWS))]
        root = sum(self._chunk_sums) % ROOT_MOD
        return {
            "scheme": STRUCTURE_ROOT_SCHEME,
            "n": int(self.n),
            "header": self.header_digest(),
            "root": root.to_bytes(32, "little").hex(),
            "chunks": b"".join(c.to_bytes(32, "little") for c in self._chunk_sums),
        }

    def scrub(self, chunks):
        """Re-digest `chunks` from the arrays and compare with the maintained sums. REFUSED by
        chunk: a mismatch (a row changed outside any apply). The caller raises the fault latch."""
        if self._chunk_sums is None:
            raise ValueError("REFUSED: no maintained structure root to scrub against")
        for c in chunks:
            if self._chunk_sum(c) != self._chunk_sums[c]:
                raise ValueError(f"REFUSED: structure scrub mismatch in chunk {c}")

    def _restart_root(self):
        """A writer that rewrites a whole covered array (an encoder swap, a lesion) restarts the
        maintained sums from the arrays, so the next scrub raises no false fault."""
        if getattr(self, "_chunk_sums", None) is not None:
            self._chunk_sums = None
            self.structure_root()
        if getattr(self, "_edge_sums", None) is not None:  # a lesion recompiles the table
            self._edge_sums = self.table_check()

    def _touched(self, record, touched):
        """The apply path's own touched rows (from the row's plan, not an array diff: so the scrub
        is the only check that OBSERVES the arrays); a journaled `rows_touched` that differs is
        REFUSED.
        Returns the touched rows' digests before the write (when the root is maintained)."""
        if "rows_touched" in record and [int(r) for r in record["rows_touched"]] != touched:
            raise ValueError(
                f"REFUSED: the row's rows_touched {record['rows_touched']} are not the rows the "
                f"apply changes {touched}"
            )
        if self._chunk_sums is None:
            return {}
        return {i: self.row_digest(i) for i in touched if i < self.n}

    def _reroot(self, old, touched):
        if self._chunk_sums is None:
            return
        while len(self._chunk_sums) < -(-self.n // CHUNK_ROWS):
            self._chunk_sums.append(0)
        for i in touched:
            c = i // CHUNK_ROWS
            self._chunk_sums[c] = (
                self._chunk_sums[c] - old.get(i, 0) + self.row_digest(i)
            ) % ROOT_MOD

    def params_fingerprint(self, syn=None, params=None):
        """crc32 of the parameters and the compiled table; `syn` and `params` stage a join's before
        its write (apply_join's dry run, the value a join row journals)."""
        params = self.params() if params is None else params
        return self._edges_crc(syn, _crc_arrays(params))

    def _rows_fingerprint(self, params):
        """params_fingerprint of the table a full compile of `params` makes, read from its rows
        (G11 fast join 2026-12-17): with no self-edges every unit's incoming edges are exactly its
        k row entries at delay DELAY, so the (post, pre, q) triples sorted by post are each row's
        (pre, q) pairs sorted within the row, O(n k log k) with no lexsort over all n k edges. The
        same value as the compiled table's (parity red, tests/test_g11_fast_join.py). The journaled
        value is the rows', so a patch or a stray write that broke the live table is caught by the
        reservoir record's params_crc (read from the table at save, checked at restore), by
        table_check after a restart replay, and by the diagnostic frozen(); no longer at the join
        itself (INCREMENTAL-COMPILE-DESIGN-1205.md, dated note 2026-12-17). None when `params`
        has self-edges or a ring size (delays 2-3: the caller reads the staged table)."""
        if "self_w" in params or "max_delay" in params or self.DELAY != 1:
            return None  # _live_edges adds edge_delay only past delay 1; k-table edges are DELAY
        pre = np.asarray(params["pre"], dtype=np.int64)
        q = _quantise(params["w"], self.frac_bits).reshape(pre.shape)
        order = np.lexsort((q, pre), axis=-1)
        edges = {
            "edge_post": np.repeat(np.arange(len(pre), dtype=np.int64), pre.shape[1]),
            "edge_pre": np.take_along_axis(pre, order, axis=-1).ravel(),
            "edge_q": np.take_along_axis(q, order, axis=-1).ravel(),
        }
        return _crc_arrays(edges, _crc_arrays(params))

    # -- a fed unit joins as unit N (RULING.md items 1-6, AMENDMENT 1) -----------------------------

    @property
    def signs(self):
        """Each unit's write-once Dale sign: 0 for a born (unsigned) unit, s_j for a joined one."""
        return np.zeros(self.n, dtype=np.int8) if self._signs is None else self._signs

    def _join_stream(self, join_seed):
        return join_stream(join_seed, self.n)

    def _matched(self, sign):
        """M: the existing entries whose weight sign is `sign`, over all rows and slots (a zero weight
        never matches), counted from the pool at join time."""
        return int(np.count_nonzero(np.sign(self.w) == sign))

    def _retarget_p(self, matched):
        """The coin (COIN RESCALE amendment, C+D signed 2026-12-11, replacing A4's 2/(N+1)):
        p = N k / ((N + 1) M), so the EXPECTED number of entries re-pointed at unit N is
        N k / (N + 1), the drawing law's, whatever share of the entries matches. It restores the
        expected count, not the per-entry law: only sign-matched entries move, each at p."""
        n, k = self.n, self.pre.shape[1]
        return n * k / ((n + 1) * matched)

    def join(self, sign, join_seed, encoder_row=None):
        """Draw the join that makes unit N = self.n and apply it; returns the applied journal row."""
        return self.apply_join(self.draw_join(sign, join_seed, encoder_row))

    def draw_join(self, sign, join_seed, encoder_row=None, *, coin=True):
        """The join row that makes unit N = self.n, drawn from the declared join stream and never
        applied (apply_join's input; a caller journals it first). Row N first (B1): k pairs
        (randrange(N+1), uniform(-w, w)), an entry whose pre is a signed unit (self included)
        weighted s_pre * |u| (AMENDMENT 1). Then the coin, sign-matched: every existing entry whose weight sign is
        `sign`, rows then slots in order, moves to pre = N with probability _retarget_p(M), keeping
        its weight. A row with no entry of that sign takes no edge from N: counted, never forced.
        No cap: N is any size; the pace is the caller's (GrowthLoop's admission, P4d budget).
        `coin=False` (C+D 2026-12-11, the live caller's rule): the coin is not tossed, so no old
        entry moves and no existing unit's entry points at unit N (it still takes its own k drawn
        inputs, row N); row N is drawn exactly as with the coin (it comes first from the stream)."""
        sign = _dale(sign)
        bound = self.config.get("w")
        if bound is None:
            raise ValueError("REFUSED: a join draws by the pool's weight bound w; none is set")
        n, k = self.n, self.pre.shape[1]
        rng = self._join_stream(join_seed)
        signs = np.append(self.signs, np.int8(sign))
        pre_row, w_row = _draw_row(rng, n, k, float(bound), signs)
        matched = np.sign(self.w) == sign
        m = self._matched(sign)
        chance = self._retarget_p(m) if m else 0.0  # fixture-only: nothing to re-point
        if chance > 1:
            raise ValueError(
                f"REFUSED: the coin would need p = {chance:.3f} > 1 ({m} matched entries at N = {n})"
            )
        retargeted = []
        if coin:  # coin OFF draws nothing more, so it never lists the n x k matched cells
            retargeted = _coin_cells(rng, matched, chance)
        record = {
            "schema": JOIN_SCHEMA,
            "n": n,
            "matched": m,
            "coin_p": float(chance),
            "law_met": m > 0,
            "sign": sign,
            "seed": int(join_seed),
            "retargeted": retargeted,
            "prior": [int(self.pre[i, c]) for i, c in retargeted],
            "pre_row": pre_row,
            "w_row": w_row,
            "encoder_row": None if encoder_row is None else [float(x) for x in encoder_row],
            "rows_without_sign": int(np.count_nonzero(~matched.any(axis=1))),
        }
        if not m:  # C+D 2026-12-11: named, never pooled with law-meeting joins
            record["coin_reason"] = "no_matched_entries"
        record["unit_crc"] = unit_crc(sign, record["encoder_row"], record.get("model"))
        return record

    def apply_join(self, record, *, dry=False):
        """Apply one join row: the live join and a restart's rebuild (P4b) are this one path, and
        neither draws. Unit N takes row N, its sign and its encoder row; each listed (row, slot)
        entry points at N with its weight kept; the carriers, the accumulators and the tick index
        are carried bytewise (unit N starts at rest); the table is recompiled and the boundary
        fingerprint re-anchored (a journaled re-boundary per join). Returns the record with the
        new boundary and `params`, the params fingerprint the join makes, staged before the write.
        REFUSED, before any write: a record for another N, a lesioned pool, a bundle in flight, a
        malformed row, a signed pre whose weight breaks its sign, a retargeted entry whose weight is
        not the unit's sign (C17), an encoder row that is not 64 finite values, or a record whose
        journaled `params` is not the staged one (a rebuild that diverges from the live pool,
        enforcer #7299 MINOR-1). `dry` runs every refusal, writes nothing and returns the staged
        params (a write-ahead journal checks, and records the value, before it writes)."""
        # C+D (PR 157, 2026-12-22): before any write, dry too. The rebuilt kernel would drop the flag
        # and the next flush would save the torn state over the lake's good record
        if self._kt.faulted:
            raise ValueError("REFUSED: a join on a faulted pool (a tick raised part way)")
        n, k = self.n, self.pre.shape[1]
        sign = _dale(record["sign"])
        if int(record["n"]) != n:
            raise ValueError(f"REFUSED: the join row makes unit {record['n']}, this pool's is {n}")
        if self.lesion_record is not None:
            raise ValueError("REFUSED: a lesioned front_end pool takes no join")
        if self._spec.scales == "matched":  # A25.10 (C+D): another size has no band check yet
            raise ValueError(
                "REFUSED: a matched-scales pool takes no join until that size is band-checked"
            )
        if self._self_w is None and any(slot for ring in self._kt._rings for slot in ring):
            raise ValueError("REFUSED: a delay ring holds an in-flight bundle at a join")
        if self._self_w is not None:
            self.in_flight()  # the checked precondition: only delayed self bundles are in flight
        pre_row = np.asarray(record["pre_row"], dtype=np.int64)
        w_row = np.asarray(record["w_row"], dtype=np.float64)
        if pre_row.shape != (k,) or w_row.shape != (k,) or not np.all(np.isfinite(w_row)):
            raise ValueError(f"REFUSED: row N is k = {k} finite entries")
        if np.any(pre_row < 0) or np.any(pre_row > n):
            raise ValueError(f"REFUSED: row N's pre indices lie outside 0..{n}")
        signs = np.append(self.signs, np.int8(sign))
        if np.any((signs[pre_row] != 0) & (np.sign(w_row) * signs[pre_row] < 0)):
            raise ValueError("REFUSED: an entry from a signed unit breaks its Dale sign (C17)")
        cells = np.asarray(record["retargeted"], dtype=np.int64).reshape(-1, 2)
        if np.any(cells < 0) or np.any(cells[:, 0] >= n) or np.any(cells[:, 1] >= k):
            raise ValueError("REFUSED: a retargeted entry lies outside the pool's rows and slots")
        if np.any(np.sign(self.w[cells[:, 0], cells[:, 1]]) != sign):
            raise ValueError("REFUSED: a retargeted entry's weight is not the unit's sign (C17)")
        if "matched" in record and int(record["matched"]) != self._matched(sign):
            raise ValueError(
                f"REFUSED: the join row's matched count {record['matched']} is not this pool's "
                f"{self._matched(sign)}"
            )
        v2 = record.get("schema") == JOIN_SCHEMA
        if v2:
            prior = [int(p) for p in record["prior"]]
            if prior != [int(self.pre[i, c]) for i, c in cells]:
                raise ValueError("REFUSED: the journaled prior sources are not the pool's")
            if int(record["unit_crc"]) != unit_crc(
                sign, record.get("encoder_row"), record.get("model")
            ):
                raise ValueError("REFUSED: the join row's unit digest breaks its sign/encoder row")
        row = record.get("encoder_row")
        if (row is None) != (self.w_in is None):
            raise ValueError("REFUSED: an encoder row joins a pool with an encoder, and only one")
        if row is not None:
            row = np.asarray(row, dtype=np.float64)
            width = self.w_in.shape[1]  # the pool's own input width, checked before any write
            if row.shape != (width,) or not np.all(np.isfinite(row)):
                raise ValueError(f"REFUSED: the encoder row is not {width} finite values")
        from snn_data_lake.growth.neuron_zoo import AUTAPSE, autapse_row

        names = self._spec.names  # A22.5: the unit's model, absent = "lif", one of the spec's
        model = record.get("model", "lif")
        if model not in names:
            raise ValueError(f"REFUSED: model {model!r} is not in this pool's registry {names}")
        base = "lif" if model == AUTAPSE else model
        model_ids = np.append(self._model_ids, np.uint8(self._spec.registry_names.index(base)))
        self_w = None
        if self._self_w is not None:  # the vector grows by unit N's entry; no other entry moves
            delays = self._spec.autapse_delays
            if model == AUTAPSE:
                own = autapse_row(self._recording_seed, n, sign, delays)
            else:
                own = 0.0 if self._self_w.ndim == 1 else [0.0] * len(delays)
            self_w = np.concatenate([self._self_w, np.array([own], dtype=np.float64)])
        touched = sorted({int(i) for i in cells[:, 0]} | {n})
        old_digests = self._touched(record, touched)
        pre = grow_array(self.pre.astype(np.int64), n + 1)
        weights = grow_array(self.w.astype(np.float64), n + 1)
        pre[n], weights[n] = pre_row, w_row
        pre[cells[:, 0], cells[:, 1]] = n
        if (
            self._deferring
        ):  # a batched replay: compile + fingerprint once at its end (_end_deferral)
            if dry:
                raise ValueError("REFUSED: a dry join inside a batched replay")
            self.pre, self.w, self.n, self._signs = pre, weights, n + 1, signs
            self._model_ids = model_ids
            if self_w is not None:
                self._self_w = self_w
            if row is not None:
                self.w_in = grow_array(self.w_in.astype(np.float64), n + 1)
                self.w_in[n] = row
            if v2:
                self._joined[n] = {
                    (int(i), int(c)): p for (i, c), p in zip(cells, prior, strict=True)
                }
            if "unit_id" in record:
                self._unit_ids[n] = record["unit_id"]
            self._reroot(old_digests, touched)
            return dict(record, n=n, sign=sign, boundary=None, params=None, rows_touched=touched)
        # incremental compile r1: patch a copy sharing the live table's read-only arrays
        syn, old_edges, new_edges = self._patched(
            share_table(self._syn), touched, pre, weights, self_w
        )
        staged_params = {"pre": pre, "w": weights}  # LsmPool.params' keys
        if self._slow is not None:  # unit N takes SLOW_RULE's answer for its own index
            staged_params["unit_decay"] = self._decay_vector(n + 1)
        if self_w is not None:
            staged_params["self_w"] = self_w
            staged_params["max_delay"] = np.array([max(self._spec.autapse_delays)], dtype=np.int64)
        staged = self._rows_fingerprint(staged_params)
        if staged is None:  # self-edges: the staged table's own triples
            staged = self.params_fingerprint(syn, staged_params)
        expected = record.get("params")
        if expected is not None and int(expected) != staged:
            raise ValueError("REFUSED: the join makes other params than its journaled fingerprint")
        self._check_in_flight_staged(syn)
        if dry:
            return staged
        old_kt, old_s = self._kt, self._s
        self.pre, self.w, self.n, self._signs = pre, weights, n + 1, signs
        self._model_ids = model_ids
        if self_w is not None:
            self._self_w = self_w
        if row is not None:
            self.w_in = grow_array(self.w_in.astype(np.float64), n + 1)
            self.w_in[n] = row
        self._syn = syn
        self._start()
        for key, old in old_kt.state.arrays.items():
            fresh = self._kt.state.arrays[key]
            fresh[:] = grow_array(old, n + 1, fill=fresh[n])
        for part in range(self.p_parts):
            self._kt._acc[part][:] = grow_array(old_kt._acc[part], n + 1)
            # P5 narrowed: the in-flight self bundles come across (their keys and contents are
            # unchanged under the staged table, checked above; partition = post % P is stable)
            self._kt._rings[part] = [list(slot) for slot in old_kt._rings[part]]
        self._kt.tick_index = old_kt.tick_index
        self._s = grow_array(np.asarray(old_s, dtype=bool), n + 1, fill=False)
        if v2:
            self._joined[n] = {(int(i), int(c)): p for (i, c), p in zip(cells, prior, strict=True)}
        if "unit_id" in record:
            self._unit_ids[n] = record["unit_id"]
        self._reroot(old_digests, touched)
        self._resum(old_edges, new_edges)
        if self.boundary is not None:
            self.boundary = staged  # the new state's params fingerprint (scale note (b))
        applied = dict(
            record, n=n, sign=sign, boundary=self.boundary, params=staged, rows_touched=touched
        )
        # PR 79 (P4b): the full-apply path only (never dry, never inside a batched replay)
        self.joins.append(copy.deepcopy(applied))  # a caller's later edit never rewrites history
        return applied

    def _check_in_flight_staged(self, syn):
        """AUTAPSE-DELAYS P5 narrowed (C+D Decided (c)): every in-flight bundle key must resolve to
        the same (posts, weights) under the staged table `syn` as under the live one, with the same
        ring size, so no surviving unit's charge is re-pointed or lost by a rebuild. REFUSED by
        name otherwise."""
        live = self._kt.syn
        keys = {key for ring in self._kt._rings for slot in ring for key in slot}
        if keys and syn.max_delay != live.max_delay:
            raise ValueError("REFUSED: the staged table's ring size differs with charge in flight")
        for key in sorted(keys):
            new = syn.bundles.get(key)
            old = live.bundles[key]
            if new is None or not (
                np.array_equal(new[0], old[0]) and np.array_equal(new[1], old[1])
            ):
                raise ValueError(
                    f"REFUSED: in-flight bundle {key} resolves differently when staged"
                )

    # -- a joined unit leaves (T117a r3 point 2): a reversible mask, N never shrinks ----------------

    def plan_leave(self, unit):
        """The leave row for joined unit `unit`, never applied: every entry its join re-pointed that
        still points at it goes back to its prior source, following the chain past units that left
        (a later join that took the entry restores it at its own leave). REFUSED: a unit that is not
        a v2-joined unit of this pool, or one that already left."""
        if unit not in self._joined or unit in self._left:
            raise ValueError(f"REFUSED: unit {unit} is not a joined unit that can leave")
        restored = _restored_entries(unit, self.pre, self._joined, self._left)
        plan = {"schema": LEAVE_SCHEMA, "n": self.n, "unit": int(unit), "restored": restored}
        if self._self_w is not None:  # autapse pools only: a pool without keeps PR 31's row shape
            plan.update(self._leave_self_charge(unit))
        return plan

    def _leave_self_charge(self, unit):
        """AUTAPSE-DELAYS Decided (b): what a leave of `unit` drops and zeroes. The unit's own
        in-flight self bundles (they target the unit alone, so no survivor loses charge) as a count
        and a digest over their canonical bytes, and the self-weights it zeroes (from the keyed
        stream at join)."""
        flight = self.in_flight()
        mine = [] if flight is None else [r for r in flight.tolist() if r[1] == unit]
        raw = np.asarray(sorted(mine), dtype="<i8").reshape(-1, 3).tobytes()
        return {
            "dropped": {
                "count": len(mine),
                "digest": hashlib.sha256(raw).hexdigest()[:16],
                "form": "int64 little-endian [offset, pre, delay] rows, sorted",
            },
            "self_w_zeroed": [float(v) for v in np.atleast_1d(self._self_w[unit])],
        }

    def left_unit_ids(self):
        """The ledger unit ids of the joined units that left, sorted. REFUSED by name: a left
        index with no unit id (a leave the ledger cannot name)."""
        missing = sorted(i for i in self._left if i not in self._unit_ids)
        if missing:
            raise ValueError(f"REFUSED: left pool indices {missing} have no unit id")
        return sorted(self._unit_ids[i] for i in self._left)

    def apply_leave(self, record, *, dry=False):
        """Apply one leave row (the live leave and a restart's rebuild): the restored entries take
        their prior sources back (weights kept), the unit's own row and encoder row are zeroed, and
        its membrane, fired bit and in-flight charge go to rest, and `step` masks its external drive,
        so it never fires again. "Reversible" means recoverable from the ledger (the join row keeps
        the unit's row and encoder row); no path reverses a leave yet. The table
        is recompiled and the boundary re-anchored. REFUSED, before any write: a row for another N,
        a bundle in flight, a row that is not the plan this pool's history makes, or journaled
        `params` that are not the staged ones. `dry` returns the staged params fingerprint."""
        # C+D (PR 157, 2026-12-22): before any write, dry too. The faulted pool cannot be
        # saved, so a journaled leave would never be durable
        if self._kt.faulted:
            raise ValueError("REFUSED: a leave on a faulted pool (a tick raised part way)")
        if int(record["n"]) != self.n:
            raise ValueError(
                f"REFUSED: the leave row is for N = {record['n']}, this pool has {self.n}"
            )
        unit = int(record["unit"])
        if self._self_w is None and any(slot for ring in self._kt._rings for slot in ring):
            raise ValueError("REFUSED: a delay ring holds an in-flight bundle at a leave")
        plan = self.plan_leave(unit)  # on an autapse pool, in_flight()'s precondition is checked
        if [list(map(int, cell)) for cell in record["restored"]] != plan["restored"]:
            raise ValueError("REFUSED: the leave row is not the plan the pool's joins make")
        if self._self_w is not None:  # required on an autapse pool (no such row predates it)
            if "self_w_zeroed" not in record:
                raise ValueError("REFUSED: a leave row on an autapse pool without self_w_zeroed")
            if record["self_w_zeroed"] != plan["self_w_zeroed"]:
                raise ValueError("REFUSED: the leave row's zeroed self-weights are not the pool's")
        touched = sorted({int(i) for i, _c, _t in plan["restored"]} | {unit})
        old_digests = self._touched(record, touched)
        pre, weights = self.pre.copy(), self.w.copy()
        for i, c, target in plan["restored"]:
            pre[i, c] = target
        weights[unit] = 0.0
        staged_params = {"pre": pre, "w": weights}
        if self._slow is not None:
            staged_params["unit_decay"] = self.unit_decay
        self_w = None
        if self._self_w is not None:
            self_w = self._self_w.copy()
            self_w[unit] = 0.0
            ring = np.array([max(self._spec.autapse_delays)], dtype=np.int64)
            staged_params.update(self_w=self_w, max_delay=ring)
        if self._deferring:
            if dry:
                raise ValueError("REFUSED: a dry leave inside a batched replay")
            syn = staged = None
            self.pre, self.w = pre, weights
        else:
            syn, old_edges, new_edges = self._patched(
                share_table(self._syn), touched, pre, weights, self_w, drop=(unit,)
            )
            staged = self.params_fingerprint(syn, staged_params)
            expected = record.get("params")
            if expected is not None and int(expected) != staged:
                raise ValueError(
                    "REFUSED: the leave makes other params than its journaled fingerprint"
                )
            if dry:
                return staged
            self.pre, self.w, self._syn = pre, weights, syn
            self._kt.syn = syn
            self._resum(old_edges, new_edges)
        if self_w is not None:
            self._self_w = self_w
            for part_rings in self._kt._rings:  # drop the unit's own in-flight self-charge
                for slot in part_rings:
                    slot[:] = [key for key in slot if key[0] != unit]
            recorded = record.get("dropped")
            if recorded is not None and recorded != plan["dropped"]:
                # a replay from an older record may differ: logged, never refused (Decided (b))
                self.leave_digest_log.append(
                    {"unit": unit, "recorded": recorded, "replayed": plan["dropped"]}
                )
        if self.w_in is not None:
            self.w_in[unit] = 0.0
        if not self._deferring:  # deferred: the pool is at rest and _end_deferral restarts it
            self._kt.state.arrays["v"][unit] = 0.0
            for part in range(self.p_parts):
                self._kt._acc[part][unit] = 0
            self._s[unit] = False
        self._left.add(unit)
        self._left_idx = np.array(sorted(self._left), dtype=np.int64)
        self._reroot(old_digests, touched)
        if self.boundary is not None and not self._deferring:
            self.boundary = staged  # the new state's params fingerprint (scale note (b))
        if not self._deferring:  # R2 flip owed (lens A, 2026-12-21): the record's leave rows,
            # full-apply path only, as `joins`; a caller's later edit never rewrites history
            self.leaves.append(copy.deepcopy(dict(record, params=staged)))
        return dict(plan, boundary=self.boundary, params=staged, rows_touched=touched)

    #: True only inside a batched replay (replay_structure / feed_readout.rebuild_joined_pool):
    #: apply_join and apply_leave run every per-row refusal and edit the arrays, and defer the
    #: compile and the params fingerprint to _end_deferral (scale note r0, C+D 19:22Z)
    _deferring = False

    def _at_rest(self):
        """A batched replay starts only on a pool whose whole continuation state is a fresh start's:
        no bundle in a ring, no fired bit, every accumulator zero and EVERY state array equal to what
        _start makes (the batch ends with _start, while row by row carries each array byte for
        byte; C 19:45Z). Otherwise row by row."""
        kt = self._kt
        if any(slot for ring in kt._rings for slot in ring) or np.any(self._s):
            return False
        if any(np.any(acc) for acc in kt._acc):
            return False
        probe = copy.deepcopy(self)
        probe._start()
        fresh = probe._kt.state.arrays
        return set(fresh) == set(kt.state.arrays) and all(
            np.array_equal(kt.state.arrays[k], fresh[k], equal_nan=True) for k in fresh
        )

    def _begin_deferral(self):
        """Returns the snapshot a refused batch is restored from, or None (row by row). Every
        replay's route is appended to `batch_log`, so a restart that went slow is visible."""
        if self._deferring:
            return None
        if not self._at_rest():
            self._log_route("row by row", "not at rest")
            return None
        snap = copy.deepcopy(self)
        self._deferring = True
        return snap

    def _log_route(self, route, reason=""):
        self.__dict__.setdefault("batch_log", []).append({"route": route, "reason": reason})

    def _fall_back(self, snap, exc):
        """After a refused or mismatched batch: host faults are re-raised, never retried on a second
        whole-pool copy (C+D 19:45Z); anything else restores the start and is logged with its
        reason, for the row-by-row replay that names the row. The swap is in place, so references a
        caller held to the pool's old internal arrays are stale after it (fine at restart). After a
        re-raised host fault the pool is half replayed and uncompiled: unusable, and no caller may
        catch the error and keep using it."""
        self._deferring = False
        if isinstance(exc, (MemoryError, OSError)):
            raise exc
        log = list(self.__dict__.get("batch_log", ()))
        self._restore_from(snap)
        self.batch_log = log
        self._log_route("row by row", f"batch fell back: {type(exc).__name__}: {exc}")

    def _end_deferral(self, expected):
        """Compile and fingerprint once, compare with the last applied row's journaled params.
        The one compile/start path apply_join uses; the tick index is carried."""
        self._deferring = False
        tick = self._kt.tick_index
        self._syn = self._compile()
        self._start()
        self._kt.tick_index = tick
        staged = self.params_fingerprint()
        if expected is not None and int(expected) != staged:
            raise ValueError("REFUSED: the batched replay makes other params than the last row's")
        if self.boundary is not None:
            self.boundary = staged

    def _restore_from(self, snap):
        """In place: references to the old internal arrays are stale afterwards (fine at restart)."""
        self.__dict__.clear()
        self.__dict__.update(snap.__dict__)

    def replay_structure(self, rows, *, pool_tag, until_n=None, until_rows=None, batch=True):
        """A restart's pool half of the join seam (P4b): every journaled "join" and "leave" row of
        `pool_tag` in `rows` (lake order) applied through apply_join / apply_leave, the paths the
        live join and leave apply by. Rows of other kinds and of other pools are passed over. REFUSED
        by name, never skipped: a structure kind not built yet (UNBUILT_STRUCTURE_ROWS), a join or
        leave row with no pool tag, or with no journaled params
        (unverifiable). With `until_n` (a record without a structure watermark, read by its size):
        replay stops once the pool has `until_n` units and the join rows after that point are
        returned unapplied; a leave row of this pool is then REFUSED, because a leave does not
        change N and the record's size cannot say whether it was flushed before or after it (the
        v3 structure_watermark answers that). With `until_rows` (a v4 record's structure_watermark:
        the count of this pool's join and leave rows applied when the record was flushed): the first
        `until_rows` of this pool's join and leave rows are applied and the later ones (leaves
        included) returned unapplied; a watermark past the journal's rows is REFUSED. Without
        either, returns []. Dated 2026-12-05:
        growth/feed_readout.rebuild_joined_pool loops the same rows for the pool and its feed; at
        T117a its pool half is removed in favour of this method."""
        if until_n is not None and until_rows is not None:
            raise ValueError("REFUSED: one of until_n or until_rows, not both")
        rows = list(rows)  # read twice below (an iterator would lose its first structure row)
        structural = ("join", "leave", *UNBUILT_STRUCTURE_ROWS)
        if batch and not any(row.get("kind") in structural for row in rows):
            # G11 fast restart (2026-12-21): nothing to apply, so no whole-pool snapshot and no
            # recompile (batch_log route "none"); the row pass below still refuses a watermark past
            # the rows. Stricter than the batched route here: a table that disagrees with its rows
            # is refused by table_check, never silently recompiled away
            self._log_route("none", "no structure rows")
            batch = False
        snap = self._begin_deferral() if batch else None
        if snap is not None:
            try:
                rest, last = self._replay_rows(rows, pool_tag, until_n, until_rows)
                self._end_deferral(None if last is None else last["params"])
                self._log_route("batched")
            except Exception as exc:
                # a refusal or mismatch: back to the start and row by row, which names the row and
                # leaves the pool exactly as the row-by-row refusal leaves it
                self._fall_back(snap, exc)
            else:
                self._edge_sums = self.table_check()
                return rest
        rest = self._replay_rows(rows, pool_tag, until_n, until_rows)[0]
        # incremental compile r1 (d): the restart proves the table agrees with the rows and starts
        # the maintained edge sums the live joins and leaves then update
        self._edge_sums = self.table_check()
        return rest

    def _replay_rows(self, rows, pool_tag, until_n, until_rows):
        rest, applied, last = [], 0, None
        for row in rows:
            kind = row.get("kind")
            if kind in UNBUILT_STRUCTURE_ROWS:
                raise ValueError(
                    f"REFUSED: a {kind!r} row changes the pool and no replay applies it"
                )
            if kind not in ("join", "leave"):
                continue
            if row.get("pool") is None:
                raise ValueError(
                    f"REFUSED: a {kind!r} row with no pool tag (unit {row.get('unit_id')})"
                )
            if row["pool"] != pool_tag:
                continue
            if until_n is not None and kind == "leave":
                raise ValueError(
                    "REFUSED: a 'leave' row needs the record's structure watermark; the record's "
                    "size cannot place it"
                )
            if (until_n is not None and self.n >= until_n) or (
                until_rows is not None and applied >= until_rows
            ):
                rest.append(row)
                continue
            if row.get("params") is None:
                raise ValueError(f"REFUSED: {kind} row for unit {row.get('unit_id')} has no params")
            (self.apply_join if kind == "join" else self.apply_leave)(row)
            applied, last = applied + 1, row
        if until_rows is not None and applied < until_rows:
            raise ValueError(
                f"REFUSED: the record's structure watermark {until_rows} is past the journal's "
                f"{applied} structure rows for pool {pool_tag!r}"
            )
        return rest, last

    def rebuild_joins(self, rows, leaves=()):
        """A restart's one-pass rebuild from a record's own join rows (G11
        RESTART-CHECKPOINT-ROW-1214 "design (c)", 2026-12-16): on this freshly born pool, every
        row is checked against its own join seed and written straight into arrays of the final
        size, with no join applied one at a time (apply_join copies the n x k arrays and recompiles
        per join: ~7.4 us per unit per join). Per row, in join order, for unit N = n0 + j:
          * row N (`pre_row`, `w_row`) is redrawn from join_stream(seed, N) in O(k) and must equal
            the row's (draw_join's row-N draw, the same helper);
          * `matched` must equal the count of sign-matched weights, kept from the weights in O(k)
            per row (a re-point keeps its weight, so only row N changes the count);
          * a coin-on row (no `repoint` marker) is fully redrawn: the coin walks every sign-matched
            entry at p = N k / ((N + 1) M) from the same stream, O(n k), and `retargeted` must be
            that draw; a coin-off row must list no entry, O(k);
          * `prior` must be the working table's sources of the retargeted entries;
          * `unit_crc` must be the digest of its sign/encoder row, the encoder row N_IN finite
            values (with an encoder), `rows_touched` (when journaled) the rows it changes;
        then one compile, one start and the params checks: the pool's params fingerprint must equal
        the last row's journaled `params`, and the first row's (one extra compile at n0 + 1; lens A
        fold). The rows between keep their journaled `params` (and `boundary`) unchecked: they
        are carried into `self.joins` as the per-row replay would write them when it accepts the
        row (disclosed; the row-by-row route, brain._replay_record_joins(one_pass=False), checks
        every row and is the audit). Values compared exactly, ints typed (lens B fold). Eligible: a freshly born, unlesioned,
        un-matched-scales pool with no autapse self-weights, every row a v2 LIF row (no other
        `model`); `eligible(rows)` says so, and brain._replay_record_joins replays the rest row by
        row. REFUSED by name, before any write: a pool or row that is not eligible, or any check
        above. Returns the applied rows (what `self.joins` now holds).

        `leaves` (2026-12-28): the record's leave rows in order, each placed by its `n` after the join
        that makes that size, checked as apply_leave checks it (the entries given back, and
        `rows_touched` when journaled) and written to the same arrays. The last row's params check is
        then the last structure row's, a leave's when one follows the last join; the leaves before
        it keep their journaled `params` unchecked, as the joins between do."""
        reason = self.rebuild_ineligible(rows)
        if reason:
            raise ValueError(f"REFUSED: one-pass rebuild: {reason}")
        n0, k, J = self.n0, self.pre.shape[1], len(rows)
        n_end, bound = n0 + J, float(self.config["w"])
        pre = grow_array(self.pre.astype(np.int64), n_end)
        w = grow_array(self.w.astype(np.float64), n_end)
        signs = np.zeros(n_end, dtype=np.int8)
        enc = []
        count = {1: int(np.count_nonzero(self.w > 0)), -1: int(np.count_nonzero(self.w < 0))}
        joined, unit_ids, applied = {}, {}, []
        pending, left = list(leaves), set()
        for j, row in enumerate(rows):
            n, last = n0 + j, row
            if row["n"] != n or type(row["n"]) is not int:
                raise ValueError(f"REFUSED: join row {j} makes unit {row['n']}, this pool's is {n}")
            sign = _dale(row["sign"])
            signs[n] = sign
            rng = join_stream(row["seed"], n)
            pre_row, w_row = _draw_row(rng, n, k, bound, signs)
            if pre_row != list(row["pre_row"]) or w_row != list(row["w_row"]):
                raise ValueError(f"REFUSED: join row {j}'s row N is not its seed's draw")
            m = count[sign]
            if row["matched"] != m or type(row["matched"]) is not int:
                raise ValueError(
                    f"REFUSED: join row {j}'s matched count {row['matched']} is not the pool's {m}"
                )
            chance = n * k / ((n + 1) * m) if m else 0.0  # _retarget_p, draw_join's guard
            if chance > 1:
                raise ValueError(f"REFUSED: join row {j}'s coin would need p = {chance:.3f} > 1")
            if row.get("repoint") is None:  # coin on: the whole draw, from the same stream
                cells = _coin_cells(rng, np.sign(w[:n]) == sign, chance)
            else:
                cells = []
            if row["retargeted"] != cells or any(
                type(v) is not int for cell in row["retargeted"] for v in cell
            ):
                raise ValueError(f"REFUSED: join row {j}'s re-pointed entries are not its draw")
            prior = [int(pre[i, c]) for i, c in cells]
            if row["prior"] != prior or any(type(p) is not int for p in row["prior"]):
                raise ValueError(f"REFUSED: join row {j}'s prior sources are not the pool's")
            encoder_row = row["encoder_row"]
            if int(row["unit_crc"]) != unit_crc(sign, encoder_row, row.get("model")):
                raise ValueError(f"REFUSED: join row {j}'s unit digest breaks its sign/encoder row")
            if (encoder_row is None) != (self.w_in is None):
                raise ValueError(
                    "REFUSED: an encoder row joins a pool with an encoder, and only one"
                )
            if encoder_row is not None:
                e = np.asarray(encoder_row, dtype=np.float64)
                if e.shape != (N_IN,) or not np.all(np.isfinite(e)):
                    raise ValueError(f"REFUSED: join row {j}'s encoder row is not {N_IN} values")
                enc.append(e)
            touched = sorted({i for i, _ in cells} | {n})
            if "rows_touched" in row and row["rows_touched"] != touched:
                raise ValueError(
                    f"REFUSED: join row {j}'s rows_touched are not the rows it changes"
                )
            pre[n], w[n] = pre_row, w_row
            for i, c in cells:
                pre[i, c] = n
            count[1] += sum(1 for u in w_row if u > 0)
            count[-1] += sum(1 for u in w_row if u < 0)
            joined[n] = {(i, c): p for (i, c), p in zip(map(tuple, cells), prior, strict=True)}
            if "unit_id" in row:
                unit_ids[n] = row["unit_id"]
            applied.append(dict(row, n=n, sign=sign, rows_touched=touched))
            if j == 0 and J > 1:  # lens A fold: the first row's params too (one compile at n0+1)
                first = {"pre": pre[: n + 1].copy(), "w": w[: n + 1].copy()}
                if self._slow is not None:  # as apply_join stages it (PR 150)
                    first["unit_decay"] = self._decay_vector(n + 1)
                got = self.params_fingerprint(self._compile(first["pre"], first["w"]), first)
                if row["params"] != got or type(row["params"]) is not int:
                    raise ValueError("REFUSED: the first join row makes other params than its own")
            while pending and pending[0].get("n") == n + 1:
                leave = last = pending.pop(0)
                unit = leave["unit"]
                if unit not in joined or unit in left:
                    raise ValueError(f"REFUSED: unit {unit} is not a joined unit that can leave")
                back = _restored_entries(unit, pre, joined, left)
                if leave["restored"] != back:
                    raise ValueError("REFUSED: the leave row is not the plan the pool's joins make")
                touched = sorted({i for i, _c, _t in back} | {unit})
                if "rows_touched" in leave and leave["rows_touched"] != touched:
                    raise ValueError("REFUSED: the leave row's rows_touched are not its rows")
                for i, c, target in back:
                    pre[i, c] = target
                count[1] -= int(np.count_nonzero(w[unit] > 0))
                count[-1] -= int(np.count_nonzero(w[unit] < 0))
                w[unit] = 0.0
                if enc:
                    enc[unit - n0] = np.zeros(N_IN)
                left.add(unit)
        if pending:
            raise ValueError(
                f"REFUSED: a leave row for N = {pending[0].get('n')!r} has no place among its join rows"
            )
        syn = self._compile(pre, w)  # staged: a refusal writes nothing
        params = {"pre": pre, "w": w}
        if self._slow is not None:  # as apply_join stages it (PR 150)
            params["unit_decay"] = self._decay_vector(n_end)
        staged = self.params_fingerprint(syn, params)
        if last["params"] != staged or type(last["params"]) is not int:
            raise ValueError("REFUSED: the rebuilt pool makes other params than the last row's")
        lif = np.uint8(self._spec.registry_names.index("lif"))
        self.pre, self.w, self.n, self._signs = pre, w, n_end, signs
        self._model_ids = np.append(self._model_ids, np.full(J, lif, dtype=np.uint8))
        if self.w_in is not None:
            self.w_in = np.concatenate([self.w_in, np.array(enc).reshape(-1, N_IN)])
        self._joined.update(joined)
        self._unit_ids.update(unit_ids)
        self._left = left
        self._left_idx = np.array(sorted(left), dtype=np.int64)
        self._syn = syn
        self._start()
        self._restart_root()
        if self.boundary is not None:
            self.boundary = staged
        for row in applied:  # the per-row replay writes boundary = its checked params
            row["boundary"] = None if self.boundary is None else row["params"]
        self.joins = copy.deepcopy(applied)
        self.leaves = copy.deepcopy(list(leaves))
        return copy.deepcopy(applied)

    def rebuild_ineligible(self, rows):
        """Why `rebuild_joins` cannot take `rows` on this pool ("" when it can): a pool that is not
        freshly born (grown, ticked, counted or with a leave), lesioned, matched-scales, with autapse
        self-weights or no "lif" in its spec, no weight bound, or a row that is not a v2 LIF row with
        journaled params and the keys the check reads."""
        if self.n != self.n0 or self.joins or self.count or self._kt.tick_index or self._left:
            return "the pool is not freshly born"
        if (
            not self._at_rest()
        ):  # lens B fold: one pass starts the state fresh, row by row carries it
            return "the pool is not at rest"
        if self.lesion_record is not None or self._spec.scales == "matched":
            return "a lesioned or matched-scales pool"
        if self._self_w is not None or "lif" not in self._spec.registry_names:
            return "an autapse pool, or a spec without lif"
        if self.config.get("w") is None or type(rows) is not list or not rows:
            return "no weight bound, or no join rows"
        need = {"n", "sign", "seed", "pre_row", "w_row", "retargeted", "prior", "matched"}
        for j, row in enumerate(rows):
            if not isinstance(row, dict) or not need | {"encoder_row", "unit_crc"} <= set(row):
                return f"join row {j} lacks a drawn key"
            if row.get("schema") != JOIN_SCHEMA or row.get("params") is None:
                return f"join row {j} is not a v2 row with journaled params"
            if row.get("model", "lif") != "lif" or type(row["seed"]) is not int:
                return f"join row {j} is not a LIF row with an int seed"
        return ""

    def fingerprint(self):
        """crc32 of the complete continuation state, independent of P: the percept count and the
        tick index, the carriers (v float32, the last fired mask, the summed accumulators), EVERY
        array of the host's KernelState (v, thr, refrac, last_spike, sign: the refractory counter
        and the adaptive threshold are state the carriers do not name, and a host that differs only
        in them continues differently), the parameters and the live edges. A k-table delay is 1, so
        its bundles drain within their tick; an autapse self bundle of delay 2-3 may be in flight,
        and then (only then) the in-flight triples fold in (AUTAPSE-DELAYS-23 P3, C+D decided)."""
        if self._kt.running:
            raise ValueError("REFUSED: a tick is running at a fingerprint")
        if self._kt.faulted:
            raise ValueError("REFUSED: a tick raised part way; the state is torn")
        crc = zlib.crc32(f"count|{self.count}|tick|{self._kt.tick_index}".encode("ascii"))
        crc = _crc_arrays(self.carriers(), crc)
        crc = _crc_arrays(self._kt.state.arrays, crc)
        crc = self._edges_crc(None, _crc_arrays(self.params(), crc))
        flight = self.in_flight()
        return crc if flight is None else _crc_arrays({"in_flight": flight}, crc)

    def in_flight(self):
        """The bundles in the delay rings as sorted unique (offset, pre, delay) rows, int64, offset =
        ticks until delivery; None when the rings are empty. Independent of P: de-duplicated over
        partitions (which units fired and the table's delays fix the set). CHECKED precondition: every
        in-flight bundle is an autapse self bundle (posts = [pre]) of delay >= 2, so its contents are
        in the live edges; anything else (a delayed non-self edge) is REFUSED."""
        kt = self._kt
        slots = kt.syn.max_delay + 1
        rows = set()
        for ring in kt._rings:
            for index, slot in enumerate(ring):
                for key in slot:
                    posts = kt.syn.bundles[key][0]
                    if key[2] < 2 or len(posts) != 1 or int(posts[0]) != key[0]:
                        raise ValueError(
                            f"REFUSED: in-flight bundle {key} is not a delayed self edge"
                        )
                    rows.add(((index - kt.tick_index) % slots, key[0], key[2]))
        if not rows:
            return None
        return np.array(sorted(rows), dtype=np.int64)

    @classmethod
    def policy_of(cls, frac_bits, p_parts, lam):
        """Kernel host policy dict.

        The host's arithmetic, built in this one place: the fixed-point width,
        the partition count and the decay as float32 sees it, then this class's reset, refraction,
        delay and threshold. host_policy() reads it off an instance and lineage_policy() off the
        lineage's records; neither restates a constant."""
        return {
            "host": "kernel",
            "frac_bits": int(frac_bits),
            "p_parts": int(p_parts),
            "decay_f32": float(np.float32(lam)),
            "v_reset": float(cls.V_RESET),
            "refrac_ticks": int(cls.REFRAC_TICKS),
            "delay": int(cls.DELAY),
            "thr": float(np.float32(cls.THR)),
        }

    @classmethod
    def lineage_policy(cls, config):
        """Lineage-recorded policy of a configuration.

        policy_of at the lineage's recorded frac_bits and partition count (the options a campaign
        replay runs at) and the configuration's leak: what R-b7 holds a hosted binding's whole
        policy equal to. An absent lineage record raises, as building the host does."""
        frac_bits, p_parts = _lineage_host(None, None)
        return cls.policy_of(frac_bits, p_parts, float(config["lambda"]))

    def host_policy(self):
        """Instance policy dict.

        What a replay's binding records of this host: policy_of at its own options and leak. D4
        Phase B (R-b7): a pool on any spec but pure LIF also names it (names, behaviour fingerprints,
        rule, seed), so it never equals the lineage's policy; the pure-LIF default's dict is K's."""
        from snn_data_lake.growth.neuron_zoo import PURE_LIF

        policy = self.policy_of(self.frac_bits, self.p_parts, self.lam)
        if self._spec != PURE_LIF:
            policy["models"] = self._spec.record(self.lam)
        return policy

    def __deepcopy__(self, memo):
        """copy.deepcopy fails on a KernelState and on a KernelTick (each holds the numpy module as an
        attribute: TypeError, cannot pickle 'module' object), so the copy is rebuilt: the table is
        copied (see the dated note: its read-only bundle arrays are shared), a fresh KernelState and KernelTick are built over
        the copy, and the runtime (the state arrays, the tick index, the integer accumulators and the
        ring slots) is carried over by the replay gate's own capture and restore, the one
        serialization of a kernel's runtime. DATED NOTE 2026-12-05 (C+D, incremental compile (i)):
        the table is no longer deep-copied: the copy shares the read-only bundle arrays
        (kernel_tick.share_table), a shallow bundles dict and fresh by_pre lists; every other
        array (pre, w, w_in, self weights, kernel state) is still deep-copied. Transaction copies,
        posed forks (reservoir_fork) and the at-rest probe all take this path."""
        from snn_data_lake.gates.replay_gate import capture, restore

        held = self._kt.state.observer
        if held is not None and held != self._adapter:  # D11 A3 B2: never share or drop a recorder
            raise ValueError(
                "REFUSED: deepcopy of a pool with a state-level recorder; remove it or record each copy"
            )
        dup = self.__class__.__new__(self.__class__)
        memo[id(self)] = dup
        host = ("_kt", "_syn", "_s")
        for key, value in self.__dict__.items():
            if key not in host:
                setattr(dup, key, copy.deepcopy(value, memo))
        dup._syn = share_table(self._syn)  # read-only bundle arrays shared (C+D (i))
        dup._start()
        restore(capture(self._kt, {}), dup._kt)
        dup._s = self._s.copy()
        return dup


# distinct-from: faculties/spiking_curiosity.py -- its _make_pool builds a LIF pool that turns a prediction error into a count for curiosity; no recurrence, no percept stream (site read)
# G1(c) 2.9: the migration gate chose the hosted form (3.3), and its loser (the port) and the host
# switch are deleted; tests/test_recurrent_pool.py counts one reachable pool implementation.
POOLS = {"lsm": KernelLsmPool}


# Sites the duplicate-capability hook flagged, read; neither is a second pool builder:
# distinct-from: faculties/spiking_curiosity.py::_make_pool -- builds a log-spaced-tau LIF pool for a curiosity count; no recurrence, no percept stream
# distinct-from: instruments/memory_diagnostic.py::_PoolArm -- the CALLER of this make_pool (its docstring names it); it builds no pool itself
def make_pool(
    candidate,
    config,
    recording_seed,
    form="carried",
    *,
    window=WINDOW,
    s_settle=S_SETTLE,
    n=N,
    n_in=N_IN,
    k_in=None,
    **host_options,
):
    """A pool from (candidate, config, recording seed): W_in from the recording seed, the random
    structure from realization_seed, drawn in spiking_ssm's exact call order. `canonical` raises for
    any candidate or configuration outside section 2.3's g1 grid. The pool is KernelLsmPool, whose
    options (frac_bits, p_parts, threads) default to the lineage's record. `n` is the born size:
    N = 256 is the size the g1 grid was tuned and measured at, not a cap (joins grow past it).
    `n_in`, `k_in` (PREREG-RIW r1) set the input width and fixed input fan-in; defaults are
    today's pool."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"REFUSED: a pool's born size is a positive int, got {n!r}")
    config = canonical(candidate, config)
    seed = realization_seed(candidate, recording_seed)
    wide = (n_in, k_in) != (N_IN, None)  # the default keeps the parent's call (a test seam)
    encoder = w_in(recording_seed, n, n_in, k_in) if wide else w_in(recording_seed, n)
    kwargs = {"window": window, "s_settle": s_settle}
    _, pre, weights = _lsm_draw(seed, n, config["k"], config["w"])
    if host_options.get("neuron_models") is not None:  # an autapse spec keys its self-weights by it
        host_options.setdefault("recording_seed", recording_seed)
    if host_options.get("slow_units") is not None:  # SLOW_RULE keys its mask by it
        host_options.setdefault("recording_seed", recording_seed)
    return POOLS[candidate](pre, weights, config, form, encoder, **kwargs, **host_options)


# ---- fixture percepts and the startup diagnostic (section 2.2) -----------------------------------


def _percept(r):
    v = r**4
    norm = float(np.sqrt(np.cumsum(v * v)[-1]))
    return np.clip(v * 1.73 / norm, 0.0, 1.0)


def fixture_percepts():
    """The 16 fixtures: successive random(64) draws r of default_rng(777), clip(v 1.73 / |v|, 0, 1)
    with v = r ** 4."""
    rng = np.random.default_rng(DIAG_SEED)
    return [_percept(rng.random(N_IN)) for _ in range(DIAG_FIXTURES)]


def cycled_fixture(count):
    fixtures = fixture_percepts()
    return [fixtures[i % len(fixtures)] for i in range(count)]


def random_percepts(seed, count):
    rng = np.random.default_rng(seed)
    return [_percept(rng.random(N_IN)) for _ in range(count)]


def startup_diagnostic(pool):
    """Each fixture from reset: 320 steps on its drive, r_j = the mean over steps 257-320; the
    transient at S is the max over fixtures of the mean over units of |phi_{j,S} - r_j|, phi_{j,S}
    being steps S+1..S+T_in. Runs on copies with the pool's current parameters."""
    base = copy.deepcopy(pool)
    base.observer = None
    transient = dict.fromkeys(DIAG_SETTLES, 0.0)
    rows = []
    for x in fixture_percepts():
        u = drive(base.w_in, x)
        run = copy.deepcopy(base)
        run.reset_carriers()
        acts = np.stack([run.step(u) for _ in range(DIAG_BURN + DIAG_MEAN)])
        long_run = np.cumsum(acts[DIAG_BURN:], axis=0)[-1] / DIAG_MEAN
        row = {}
        for settle in DIAG_SETTLES:
            phi = np.cumsum(acts[settle : settle + run.t_in], axis=0)[-1] / run.t_in
            row[settle] = float(np.cumsum(np.abs(phi - long_run))[-1] / run.n)
            transient[settle] = max(transient[settle], row[settle])
        rows.append(row)
    return {"transient": transient, "flagged": transient[64] > DIAG_FLAG, "per_fixture": rows}


# ---- the cost scalar (section 2.4) ---------------------------------------------------------------


def cost(candidate, config, recording_seed, percepts, *, reps=3, settled=False):
    """Median over `reps` of the Carried form's per-percept wall time over percepts 257-end, pool
    alone with the projection, at one BLAS thread; initialization and the window timed apart."""
    xs = [np.asarray(x, dtype=np.float64) for x in percepts]
    if len(xs) <= WINDOW:
        raise ValueError("REFUSED: the cost is timed over percepts 257-end; pass more than 256")
    rest = len(xs) - WINDOW
    carried, init, adapt, settle = [], [], [], []
    with _blas_threads(1):
        for _ in range(reps):
            t0 = time.perf_counter()
            pool = make_pool(candidate, config, recording_seed, "carried")
            t1 = time.perf_counter()
            for x in xs[:WINDOW]:
                pool.percept(x)
            t2 = time.perf_counter()
            for x in xs[WINDOW:]:
                pool.percept(x)
            t3 = time.perf_counter()
            init.append(t1 - t0)
            adapt.append(t2 - t1)
            carried.append(1000.0 * (t3 - t2) / rest)
            if settled:
                twin = make_pool(candidate, config, recording_seed, "settled")
                for x in xs[:WINDOW]:
                    twin.percept(x)
                t4 = time.perf_counter()
                for x in xs[WINDOW:]:
                    twin.percept(x)
                settle.append(1000.0 * (time.perf_counter() - t4) / rest)
    result = {
        "cost_ms": statistics.median(carried),
        "carried_ms": carried,
        "init_s": init,
        "window_s": adapt,
    }
    if settled:
        result["settled_ms"] = statistics.median(settle)
        result["settled_reps_ms"] = settle
    return result


# ---- R-b0: the draws against the source (section 2.7) --------------------------------------------


def check_r_b0_lsm(seed=0, red_shift=1):
    """R-b0's structure clause: g1's draw (N 100: the n uniform(-1, 1) input draws consumed first,
    then each unit's k (pre, weight) pairs) equals spiking_ssm.build_reservoir's, and the threshold is
    the source's. Its parity clause (the float64 port's rates and SynOps against run_reservoir, bit for
    bit) went with the port (G1(c) 2.9; commit 6dbe61e2 holds it). Red: the draw at seed + red_shift
    must not match."""
    from snn_data_lake.reasoning import spiking_ssm as src

    w_src, rec = src.build_reservoir(seed)

    def matches(draw_seed):
        consumed, pre, weights = _lsm_draw(draw_seed, src.N, src.FANIN, SOURCE_W)
        return (
            consumed == w_src
            and pre.tolist() == [[j for j, _ in row] for row in rec]
            and weights.tolist() == [[x for _, x in row] for row in rec]
            and LSM_THRESH == src.THRESH
        )

    structure, broke = matches(seed), not matches(seed + red_shift)
    return {
        "verdict": bool(structure and broke),
        "numbers": {"structure": bool(structure), "units": src.N, "fan_in": src.FANIN},
        "red": bool(broke),
    }


def check_r_b0():
    return {"lsm": check_r_b0_lsm()}


# ---- the constructed faults (every red below uses one) -------------------------------------------


def _fault(pool, label, **methods):
    pool.__class__ = type(f"{type(pool).__name__}_{label}", (type(pool),), methods)
    return pool


def _skip_carrier(pool, carrier):
    """R-b5 (i)'s red: a reset that leaves one carrier as it was."""
    base = type(pool)

    def reset_carriers(self):
        kept = getattr(self, carrier).copy()
        base.reset_carriers(self)
        setattr(self, carrier, kept)

    return _fault(pool, f"skip_{carrier}", reset_carriers=reset_carriers)


# R-b5 (iii)'s red on the hosted pool (G1(c) 2.9): the stored `w` is only the source the table was
# compiled from; the charge is delivered from the LIVE bundles, so the red writes q + 1 into one live
# bundle weight right after the boundary and leaves `w` as it was.
# A plain assignment, not an in-place add: the write is the fault's whole body. Sites the hook flagged, read:
# distinct-from: reservoir/kernel_tick.py::compile_bundles -- COMPILES the bundles once; this writes one compiled q after the boundary, only so the freeze red can fail
# distinct-from: engine/live_brain.py::jepa_on -- a predicate on a wired world model (docstring: "after >= 1 live tick"); no write
# distinct-from: gates/selfcheck_cache.py::SelfcheckCache -- consult and record of a cached self-check row after a live PASS
# distinct-from: sensorimotor/afferent_boundary.py::proprioception_deltas -- a per-joint angle difference, theta_after - theta_before
# distinct-from: sleep/experience_replay.py::add -- records one transition into a replay buffer
# distinct-from: substrate/proximity_replay.py::cross_process_durability_check -- reads a lake back from a fresh process
def _write_live_after_boundary(pool):
    base = type(pool)

    def _at_boundary(self):
        base._at_boundary(self)
        # bundle arrays are read-only since 2026-12-05 (C+D, incremental compile (i)): the plant
        # rebinds one bundle to a re-weighted copy, still a live write the stored w never sees
        # (tests only: the rebound array is writable, so a fork taken after the plant shares it)
        key = sorted(self._syn.bundles)[0]
        posts, quantized = self._syn.bundles[key]
        quantized = quantized.copy()
        quantized[0] = quantized[0] + 1
        self._syn.bundles[key] = (posts, quantized)

    return _fault(pool, "write_live_after_boundary", _at_boundary=_at_boundary)


# ---- R-b3: determinism by construction (section 2.7) ---------------------------------------------


def _record(pool, percepts, *, chain=False):
    tally = {"crc": 0, "steps": 0}

    def observe(_, activity):
        tally["crc"] = zlib.crc32(activity.tobytes(), tally["crc"])
        tally["steps"] += 1

    pool.observer = observe
    phi = linked = 0
    for x in percepts:
        phi = zlib.crc32(pool.percept(x).tobytes(), phi)
        # the hosted R-b3 (G1(c) 2.9): the state fingerprint at EVERY percept boundary, chained
        if chain:
            linked = zlib.crc32(pool.fingerprint().to_bytes(4, "little"), linked)
    pool.observer = None
    found = {
        "activity_crc": tally["crc"],
        "steps": tally["steps"],
        "phi_crc": phi,
        "state": pool.fingerprint(),
    }
    return dict(found, state_chain=linked) if chain else found


# R-b3's comparator, which the equality and its red both read: every run the same
def _runs_agree(runs):
    return len({json.dumps(run, sort_keys=True) for run in runs}) == 1


# G1(c) 2.9 re-founded R-b3's red: a permuted-float-sum red cannot fire on integer delivery, and
# lattice weights at 2**-12 add exactly in float32 in any order, so the red is a float-accumulation
# twin of the hosted pool, fed RAW weights with a declared magnitude spread, summed in an order
# nothing seeds.


class _FloatTwin(KernelLsmPool):
    """A hosted pool whose recurrent delivery sums RAW float32 weights, in the order ORDER names:
    "unseeded" draws a fresh os.urandom permutation of each unit's incoming entries every tick,
    "forward" keeps the stored order (the control: deterministic). The network is the hosted pool's
    (same draws, edges and quantized drive); entry 0 of every unit is scaled UP by R_B3_SPREAD and
    entry 1 DOWN by it, the declared spread. `multi` counts unit-steps with three or more spiking
    inputs and `spread` those among them where both scaled entries spike. Reached only by the red."""

    ORDER = "unseeded"

    def __init__(self, pre, w, config, form="carried", w_in=None, **kwargs):
        raw = np.array(w, dtype=np.float64)
        raw[:, 0] = raw[:, 0] * R_B3_SPREAD
        raw[:, 1] = raw[:, 1] / R_B3_SPREAD
        super().__init__(pre, raw, config, form, w_in, **kwargs)
        self.multi = self.spread = 0

    def step(self, u):
        u = self._masked(u)
        spiking = self.s[self.pre]  # the inputs delivered this tick (every delay is 1)
        crowded = np.count_nonzero(spiking, axis=1) >= 3
        self.multi += int(np.count_nonzero(crowded))
        self.spread += int(np.count_nonzero(crowded & spiking[:, 0] & spiking[:, 1]))
        terms = np.where(spiking, self.w.astype(np.float32), np.float32(0.0))
        width = terms.shape[1]
        order = _unseeded_permutation(width) if self.ORDER == "unseeded" else np.arange(width)
        delivered = np.cumsum(terms[:, order], axis=1, dtype=np.float32)[:, -1]
        injected = self._quantize_drive(self.g * u) / float(2**self.frac_bits) + delivered
        v = (self.v * self.lam + injected).astype(np.float32)  # the host's dtype path
        fired = v >= self.THR
        self.v = np.where(fired, np.float32(self.V_RESET), v)
        self._s = fired
        self._kt.tick_index += 1
        # D11: this twin re-implements the tick, so it reads the one recording flag too
        obs = self._kt.state.observer
        if obs is not None:
            obs(self._kt, np.flatnonzero(fired))
        return fired.astype(np.float64)


class _ForwardTwin(_FloatTwin):
    ORDER = "forward"


def _float_twin(candidate, config, recording_seed, form="carried", *, window, order):
    base = make_pool(candidate, config, recording_seed, form, window=window)
    cls = {"unseeded": _FloatTwin, "forward": _ForwardTwin}[order]
    return cls(
        base.pre, base.w, base.config, form, base.w_in, window=window, s_settle=base.s_settle
    )


def _unit_spread(weights):
    """The smallest over units of (largest |weight| / smallest |weight|) in a unit's incoming set."""
    magnitude = np.abs(np.asarray(weights, dtype=np.float64))
    with np.errstate(divide="ignore"):
        return float(np.min(np.max(magnitude, axis=1) / np.min(magnitude, axis=1)))


def check_r_b3(
    candidate,
    config,
    recording_seed=DEV_SEED,
    *,
    percepts=R_B3_PERCEPTS,
    window=WINDOW,
    forms=("carried", "settled"),
):
    """R-b3 on the pool alone, on the 16 fixtures cycled to `percepts`: every step's activity, the phi,
    the final state and the CHAIN of the state at every percept boundary equal across (P, threads) in
    R_B3_HOSTED, per form. The BLAS and torch axes are vacuous here (the pool's step and drive use
    np.cumsum and np.add.at only)."""
    seq = cycled_fixture(percepts)
    runs = {}
    for p_parts, threads in R_B3_HOSTED:
        for form in forms:
            pool = make_pool(
                candidate,
                config,
                recording_seed,
                form,
                window=window,
                p_parts=p_parts,
                threads=threads,
            )
            runs[f"P{p_parts}/T{threads}/{form}"] = _record(pool, seq, chain=True)
    equal = {
        form: _runs_agree(run for key, run in runs.items() if key.endswith("/" + form))
        for form in forms
    }
    return {
        "verdict": bool(all(equal.values())),
        "numbers": {
            "equal": equal,
            "settings": [{"P": p, "threads": t} for p, t in R_B3_HOSTED],
            "blas": "vacuous: no BLAS product in the hosted pool",
            "torch": "vacuous: the hosted pool never loads torch",
            "runs": runs,
        },
    }


def check_r_b3_hosted_red(
    candidate="lsm", recording_seed=DEV_SEED, *, percepts=R_B3_PERCEPTS, window=WINDOW
):
    """The hosted R-b3's red on the declared witness: the float-accumulation twin summed in an
    unseeded order must change the continuation-state CHAIN against the same twin in the stored
    order, through the hosted equality's own comparator (`_runs_agree` over `_record(chain=True)`);
    the stored order twice must agree (the divergence is the order and nothing else). The fixture
    must exercise it: at least R_B3_MULTI unit-steps with three or more simultaneous presynaptic
    spikes in each run, as many among them with both scaled entries spiking, and every unit's
    incoming weights spanning at least R_B3_SPREAD. `determinism_gate.broken_control()` runs beside
    it as a wiring control only: its output is reported, and it decides nothing here."""
    from snn_data_lake.gates.determinism_gate import broken_control

    config = R_B3_WITNESS[candidate]
    seq = cycled_fixture(percepts)
    pools = {
        label: _float_twin(candidate, config, recording_seed, window=window, order=order)
        for label, order in (("forward", "forward"), ("again", "forward"), ("unseeded", "unseeded"))
    }
    runs = {label: _record(pool, seq, chain=True) for label, pool in pools.items()}
    control = _runs_agree([runs["forward"], runs["again"]])
    differs = not _runs_agree([runs["forward"], runs["unseeded"]])
    chain_changed = runs["forward"]["state_chain"] != runs["unseeded"]["state_chain"]
    counts = {
        label: {"multi": pools[label].multi, "spread": pools[label].spread}
        for label in ("forward", "unseeded")
    }
    exercised = all(
        row["multi"] >= R_B3_MULTI and row["spread"] >= R_B3_MULTI for row in counts.values()
    )
    span = _unit_spread(pools["forward"].w)
    float_diverged, int_agreed = broken_control()
    return {
        "verdict": bool(
            differs and chain_changed and control and exercised and span >= R_B3_SPREAD
        ),
        "numbers": {
            "config": config,
            "exercise_count": counts["forward"]["multi"],
            "counts": counts,
            "unit_spread_min": span,
            "control_agrees": bool(control),
            # which observable the unseeded order moved (the activity trains may agree while v's bits do not)
            "changed": {
                key: runs["forward"][key] != runs["unseeded"][key]
                for key in ("activity_crc", "phi_crc", "state", "state_chain")
            },
            "differs": bool(differs),
            "chain_changed": bool(chain_changed),
            "wiring": {"float_diverged": bool(float_diverged), "int_agreed": bool(int_agreed)},
        },
        "red": bool(differs and chain_changed),
    }


# ---- R-b4's pool-noise red (the pool's half; the fresh-process replays are the harness's) --------


# Sites the duplicate-capability hook flagged for a pool-noise red's name, read; none kicks a pool's membrane:
# distinct-from: instruments/pool_selection.py::noise_red_fires -- COMPARES two finished replays' state chains and phi (R-b4's harness half); this builds the pool-only twins and kicks one
# distinct-from: faculties/drive_reduction.py::NeedPool -- a drive's LIF need pool read as a rate; no kick, no equality test
# distinct-from: faculties/global_workspace.py::_fold_parts -- the ordered shared-inhibition sum of a workspace settle; no noise
# distinct-from: faculties/time_cells.py::tick -- advances a seeded-Gaussian ramp as a timing model; the noise here is unseeded and what must FAIL is an equality
# distinct-from: growth/growing_learner.py::_jitter -- seeded jitter on an input vector, clamped to [0, 1]
def pool_noise_red(candidate, config, recording_seed=DEV_SEED, *, window=WINDOW, after=16):
    """`perturb()` before every post-window percept of one of two otherwise identical Carried runs:
    the continuation-state CHAIN (`fingerprint()` at every percept boundary) and the phi sequence
    must both change. Amended 2026-09-25: the final state alone is one sample, and a pool that forgets
    a kick within one percept (g3 under strong drive, campaign 1 on seed 203) can leave it unchanged."""
    seq = cycled_fixture(window + after)
    plain = make_pool(candidate, config, recording_seed, "carried", window=window)
    noisy = make_pool(candidate, config, recording_seed, "carried", window=window)
    phi_plain = phi_noisy = chain_plain = chain_noisy = 0
    for i, x in enumerate(seq):
        if i >= window:
            noisy.perturb()
        phi_plain = zlib.crc32(plain.percept(x).tobytes(), phi_plain)
        phi_noisy = zlib.crc32(noisy.percept(x).tobytes(), phi_noisy)
        chain_plain = zlib.crc32(plain.fingerprint().to_bytes(4, "little"), chain_plain)
        chain_noisy = zlib.crc32(noisy.fingerprint().to_bytes(4, "little"), chain_noisy)
    state = chain_plain != chain_noisy
    phi = phi_plain != phi_noisy
    final = plain.fingerprint() != noisy.fingerprint()
    return {
        "verdict": bool(state and phi),
        "numbers": {"kicks": after, "state": bool(state), "phi": bool(phi), "final": bool(final)},
    }


# ---- R-b5: the forms do what they claim (section 2.7) --------------------------------------------


def _two_prefixes(pool, window, prefix):
    for x in cycled_fixture(window):
        pool.percept(x)
    left, right = copy.deepcopy(pool), copy.deepcopy(pool)
    for a, b in zip(random_percepts(1, prefix), random_percepts(2, prefix), strict=True):
        left.percept(a)
        right.percept(b)
    diverged = left.fingerprint() != right.fingerprint()  # else erasure would pass vacuously
    probe = fixture_percepts()[0]
    return left, right, left.percept(probe), right.percept(probe), diverged


def check_r_b5_erasure(
    candidate,
    config,
    form,
    recording_seed=DEV_SEED,
    *,
    window=WINDOW,
    prefix=8,
    skip=None,
):
    """(i) After the window, two different random prefixes, then the same Reset or Settled percept:
    identical phi and continuation state. `skip` builds the red: a reset that misses one carrier."""
    if form not in ("reset", "settled"):
        raise ValueError(f"REFUSED: erasure is a property of reset and settled, not {form}")
    pool = make_pool(candidate, config, recording_seed, form, window=window)
    if skip is not None:
        pool = _skip_carrier(pool, skip)
    left, right, phi_left, phi_right, diverged = _two_prefixes(pool, window, prefix)
    same_phi = bool(np.array_equal(phi_left, phi_right))
    same_state = left.fingerprint() == right.fingerprint()
    return {
        "verdict": bool(same_phi and same_state),
        "numbers": {
            "form": form,
            "skip": skip,
            "prefixes_diverged": bool(diverged),
            "same_phi": same_phi,
            "same_state": same_state,
        },
    }


# Sites the duplicate-capability hook flagged for an erasure red's name, read; none skips a pool's carrier:
# distinct-from: faculties/agency_monitor.py::t079_reds -- six reds of a world-model instrument gathered into one self-check line
# distinct-from: faculties/metacognitive_monitor.py::t077_reds -- six reds of a metacognition instrument as one self-check line
# distinct-from: faculties/recursive_tom.py::_t082_s2 -- a per-seed theory-of-mind control check, an exact count
# distinct-from: faculties/spiking_storage_prototype.py::check_reds -- runs a storage prototype's RED_CONFIGS against its criteria
# distinct-from: gates/amdahl_gate.py::self_check_reds -- the Amdahl gate's three pre-registered timing controls
def check_r_b5_erasure_red(candidate, form, recording_seed=DEV_SEED, *, window=WINDOW):
    """The declared witness with its declared carrier skipped must FAIL erasure; every other
    carrier's skip is reported beside it."""
    config, carrier = R_B5_ERASURE_WITNESS[candidate]
    found = {
        name: check_r_b5_erasure(candidate, config, form, recording_seed, window=window, skip=name)
        for name in POOLS[candidate].CARRIERS
    }
    skips = {name: not run["verdict"] for name, run in found.items()}
    numbers = {"config": config, "carrier": carrier, "fired": skips}
    # G1(c) 2.9: HOW each skipped carrier leaked -- through phi, the continuation state, or neither
    # (the hosted `s` is a recorded mask the delay rings never read, so it can only reach the state)
    numbers["by"] = {
        name: (
            "+".join(
                label
                for label, same in (
                    ("phi", run["numbers"]["same_phi"]),
                    ("state", run["numbers"]["same_state"]),
                )
                if not same
            )
            or "none"
        )
        for name, run in found.items()
    }
    return {"verdict": bool(skips[carrier]), "numbers": numbers}


def check_r_b5_persistence(
    candidate="lsm",
    config=None,
    recording_seed=DEV_SEED,
    *,
    window=WINDOW,
    prefix=8,
    carried_form="carried",
):
    """(ii) Carried after two different prefixes must end in different continuation states.
    `carried_form="reset"` builds the red: a "carried" form that resets every percept."""
    config = R_B5_PERSISTENCE_WITNESS if config is None else config
    pool = make_pool(candidate, config, recording_seed, carried_form, window=window)
    left, right, _, _, _ = _two_prefixes(pool, window, prefix)
    differs = left.fingerprint() != right.fingerprint()
    return {
        "verdict": bool(differs),
        "numbers": {"config": config, "form": carried_form, "persists": bool(differs)},
    }


def check_r_b5_freeze(
    candidate, config, recording_seed=DEV_SEED, *, window=WINDOW, after=16, write=None
):
    """(iii) All four forms reach the same boundary fingerprint and every parameter still equals
    it at the end (Front-end: its recorded lesion). `write` names the form whose pool has one weight
    written after its boundary fingerprint: the red."""
    boundary, frozen, lesions = {}, {}, {}
    for form in FORMS:
        pool = make_pool(candidate, config, recording_seed, form, window=window)
        if form == write:
            # the hosted form's freeze is re-based on its LIVE bundles: the red writes one of them
            pool = _write_live_after_boundary(pool)
        for x in cycled_fixture(window + after):
            pool.percept(x)
        boundary[form], frozen[form] = pool.boundary, bool(pool.frozen())
        lesions[form] = pool.lesion_record and pool.lesion_record["changed"]
    agree = len(set(boundary.values())) == 1
    return {
        "verdict": bool(agree and all(frozen.values())),
        "numbers": {
            "boundary_agree": agree,
            "frozen": frozen,
            "front_end_changed": lesions["front_end"],
        },
    }


# Sites read; none checks a pool's parameters against a boundary fingerprint:
# distinct-from: faculties/recursive_tom.py -- _t082_s2 checks one seed of a theory-of-mind control
# distinct-from: instruments/deep_stdp.py -- _mechanics_check asserts an STDP library's mechanics
# distinct-from: plasticity/inhibitory_stdp.py -- istdp_synapse_rule authors a synapse rule
# distinct-from: gates/amdahl_gate.py -- within_noise_of_zero is a sham timing criterion
# and the five the erasure red's marker above names, read for this name too, none a freeze red:
# distinct-from: faculties/agency_monitor.py::t079_reds -- six reds of a world-model instrument gathered into one self-check line
# distinct-from: faculties/metacognitive_monitor.py::t077_reds -- six reds of a metacognition instrument as one self-check line
# distinct-from: faculties/spiking_storage_prototype.py::check_reds -- runs a storage prototype's RED_CONFIGS against its criteria
# distinct-from: gates/amdahl_gate.py::self_check_reds -- the Amdahl gate's three pre-registered timing controls
def check_r_b5_freeze_red(candidate, config, recording_seed=DEV_SEED, *, window=WINDOW, after=16):
    """(iii)'s red on g1, which learns nothing (the pre-registered red, SORN's plasticity left on,
    went with g3): the Carried form's pool has one weight written after its boundary fingerprint.
    Its freeze must fail on that form alone while the unfaulted twin holds on all four."""
    twin = check_r_b5_freeze(candidate, config, recording_seed, window=window, after=after)
    red = check_r_b5_freeze(
        candidate, config, recording_seed, window=window, after=after, write="carried"
    )
    fired = sorted(form for form, ok in red["numbers"]["frozen"].items() if not ok)
    return {
        "verdict": bool(
            twin["verdict"]
            and not red["verdict"]
            and fired == ["carried"]
            and red["numbers"]["boundary_agree"]
        ),
        "numbers": {
            "config": config,
            "twin_frozen": twin["numbers"]["frozen"],
            "faulted_frozen": red["numbers"]["frozen"],
            "fired": fired,
            "boundary_agree": red["numbers"]["boundary_agree"],
        },
    }


# ---- window 0: Settled from the first percept (G1(c) 2.6, 2.10) ---------------------------------


def _settled_first_phi(config, recording_seed, x):
    """Reset, s_settle uncounted steps, then t_in counted steps summed left to right and divided
    by t_in, written from step() and reset_carriers() alone (never percept_drive or the window)."""
    stepper = make_pool("lsm", config, recording_seed, "carried")
    u = drive(stepper.w_in, x)
    stepper.reset_carriers()
    for _ in range(stepper.s_settle):
        stepper.step(u)
    total = np.zeros(stepper.n)
    for _ in range(stepper.t_in):
        total = total + stepper.step(u)
    return total / stepper.t_in


def _boundary_resets(pool):
    """(iv)'s red: the window boundary also resets the carriers of a Carried pool."""
    base = type(pool)

    def _at_boundary(self):
        base._at_boundary(self)
        self.reset_carriers()

    return _fault(pool, "boundary_resets", _at_boundary=_at_boundary)


# distinct-from: instruments/pool_selection.py::mechanism_checks -- G1(b)'s campaign step CALLS this module's R-b0..R-b5 checks at the default window; this is G1(c)'s own window-0 check, which that step does not run
def check_window_zero(
    config=R_B5_PERSISTENCE_WITNESS, recording_seed=DEV_SEED, *, percepts=W0_PERCEPTS, fault=None
):
    """G1(c) 2.10's window-0 check: four clauses on one realization and one percept sequence.
    (i) Settled@0's first phi equals an independent derivation (reset, S_SETTLE uncounted steps,
    T_in counted steps, their mean) bit for bit. (ii) Every form's boundary fingerprint exists at
    count 0, the four agree, Front-end's lesion is recorded, and frozen() holds after a short run.
    (iii) Settled@0's phi equals Settled@256's on percepts 257-end and differs on at least one of
    percepts 1-256. (iv) Carried@0 and Carried@256 give identical phi sequences, state chains and
    final fingerprints. `fault` builds a red and must fail exactly its own clause (W0_FAULTS):
    "clamp" silently raises window 0 to 1 after construction, "write_after" writes one weight
    after the construction-time boundary, "boundary_resets" gives Carried a boundary that resets
    its carriers."""
    if fault is not None and fault not in W0_FAULTS:
        raise ValueError(f"REFUSED: unknown window-0 fault {fault!r}")
    if percepts <= WINDOW:
        raise ValueError(
            "REFUSED: window 0 meets window 256 on percepts 257-end; pass more than 256"
        )
    sequence = random_percepts(recording_seed, percepts)

    def build(form, window):
        return make_pool("lsm", config, recording_seed, form, window=window)

    settled = build("settled", 0)
    if fault == "clamp":
        settled.window = max(1, settled.window)
    phi_zero = [settled.percept(x) for x in sequence]
    first = _settled_first_phi(config, recording_seed, sequence[0])
    first_equal = bool(np.array_equal(phi_zero[0], first))

    settled_default = build("settled", WINDOW)
    phi_default = [settled_default.percept(x) for x in sequence]
    after_equal = all(
        np.array_equal(a, b) for a, b in zip(phi_zero[WINDOW:], phi_default[WINDOW:], strict=True)
    )
    inside_differ = sum(
        not np.array_equal(a, b)
        for a, b in zip(phi_zero[:WINDOW], phi_default[:WINDOW], strict=True)
    )

    boundary, exists, frozen, lesions = {}, {}, {}, {}
    for form in FORMS:
        pool = build(form, 0)
        exists[form] = pool.count == 0 and pool.boundary is not None
        boundary[form] = pool.boundary
        if fault == "write_after" and form == "carried":
            w = pool.w.copy()
            w[0, 0] = np.nextafter(w[0, 0], np.inf)
            pool.w = w
        for x in sequence[:W0_AFTER]:
            pool.percept(x)
        frozen[form] = bool(pool.frozen())
        lesions[form] = pool.lesion_record and pool.lesion_record["changed"]
    agree = len(set(boundary.values())) == 1

    carried = {}
    for window in (0, WINDOW):
        pool = build("carried", window)
        if fault == "boundary_resets":
            pool = _boundary_resets(pool)
        rows, crc = [], 0
        for x in sequence:
            rows.append(pool.percept(x))
            crc = zlib.crc32(pool.fingerprint().to_bytes(4, "little"), crc)
        carried[window] = (rows, crc, pool.fingerprint())
    zero, default = carried[0], carried[WINDOW]
    phi_identical = all(np.array_equal(a, b) for a, b in zip(zero[0], default[0], strict=True))

    clauses = {
        "i_first_phi": first_equal,
        "ii_boundary": bool(
            all(exists.values())
            and agree
            and all(frozen.values())
            and lesions["front_end"] == ["w"]
        ),
        "iii_settled_invariance": bool(after_equal and inside_differ >= 1),
        "iv_carried_identity": bool(
            phi_identical and zero[1] == default[1] and zero[2] == default[2]
        ),
    }
    return {
        "verdict": all(clauses.values()),
        "numbers": {
            "config": config,
            "percepts": percepts,
            "fault": fault,
            "clauses": clauses,
            "first_phi_crc": zlib.crc32(phi_zero[0].tobytes()),
            "after_boundary_equal": bool(after_equal),
            "inside_window_differing": int(inside_differ),
            "boundary_at_count_0": exists,
            "boundary_agree": agree,
            "frozen": frozen,
            "front_end_changed": lesions["front_end"],
            "carried_phi_identical": bool(phi_identical),
            "carried_chain": [zero[1], default[1]],
            "carried_final": [zero[2], default[2]],
        },
    }


# Sites read; none runs constructed window-0 faults against check_window_zero's clauses:
# distinct-from: instruments/attention_schema.py::main -- its own self-check, six reds of the attention-schema scorer
# distinct-from: instruments/paired_contrast.py::main -- its own self-check of the paired t statistic and its exact FPR
# distinct-from: instruments/pool_selection.py::step_mechanism -- G1(b)'s campaign step that runs the default-window pool checks in a child process
# distinct-from: readout/interaction_learning.py::g0_campaign -- a seed/arm campaign driver that writes a label and routing verdict
# distinct-from: reasoning/jepa_scaffold_torch.py::verify_transfer -- an export-to-core bridge check on a torch model
def check_window_zero_faults(
    config=R_B5_PERSISTENCE_WITNESS, recording_seed=DEV_SEED, *, percepts=W0_PERCEPTS, twin=None
):
    """The window-0 faults of W0_FAULTS: each must fail its own clause of check_window_zero and no
    other, while the unfaulted twin (`twin`, a result already in hand) holds all four."""
    twin = check_window_zero(config, recording_seed, percepts=percepts) if twin is None else twin
    failed = {}
    for fault in W0_FAULTS:
        broken = check_window_zero(config, recording_seed, percepts=percepts, fault=fault)
        failed[fault] = sorted(key for key, ok in broken["numbers"]["clauses"].items() if not ok)
    expected = {fault: [clause] for fault, clause in W0_FAULTS.items()}
    return {
        "verdict": bool(twin["verdict"] and failed == expected),
        "numbers": {"twin": twin["numbers"]["clauses"], "failed": failed},
    }


# ---- the transported encoder (G1(c) 2.7, 2.10 "Transport") ---------------------------------------


def _norm_matched(rows, target):
    return bool(np.max(np.abs(row_norms(rows) - target)) < NORM_TOL)


def _is_refused(build):
    try:
        build()
    except ValueError as error:
        return str(error).startswith("REFUSED")
    return False


# Sites the duplicate-capability hook flagged, read; none holds a copied weight block to a norm contract:
# distinct-from: gates/conclusion_protocol.py::mechanism_findings -- reads what a served page renders for a charged row
# distinct-from: gates/safety_envelope.py::_enumerated -- the paths a doc's table rows name
# distinct-from: gates/selfcheck_cache.py::_global_files -- the file rows of the global envelope
# distinct-from: growth/basic_components.py -- the (encoder, neuron, connection, rule) composition contract
# distinct-from: growth/function_preserving_growth.py::_eligibility_seed -- unit-normalizes the mean input into one NEW unit's in-weights
def check_transported_encoder(recording_seed=DEV_SEED, units=3):
    """G1(c) 2.10's encoder clause. The copy's rows 0..L-1 sit at the random draw's mean row norm
    within NORM_TOL and rows L..255 are the draw's, bit for bit; the swap draw's 256 rows all sit at
    that norm. Each refusal fires (L == 0, width 63, L 257, a zero-norm row), and a copy that skips
    the rescale fails the norm match (the red of the match itself)."""
    w_random = w_in(recording_seed)
    target = mean_row_norm(w_random)
    block = np.random.default_rng(recording_seed + 1).standard_normal((units, N_IN))
    block = block.astype(np.float32)
    copied = transported_encoder(w_random, block)
    swapped = fresh_encoder(recording_seed, w_random)
    copy_error = float(np.max(np.abs(row_norms(copied[:units]) - target)))
    swap_error = float(np.max(np.abs(row_norms(swapped) - target)))
    kept = bool(np.array_equal(copied[units:], w_random[units:]))
    unscaled = w_random.copy()
    unscaled[:units] = block
    red = {
        "L == 0": _is_refused(lambda: transported_encoder(w_random, np.zeros((0, N_IN)))),
        "width 63": _is_refused(lambda: transported_encoder(w_random, np.ones((units, N_IN - 1)))),
        "L 257": _is_refused(lambda: transported_encoder(w_random, np.ones((N + 1, N_IN)))),
        "zero-norm row": _is_refused(
            lambda: transported_encoder(w_random, np.zeros((units, N_IN)))
        ),
        "an unscaled copy": not _norm_matched(unscaled[:units], target),
    }
    return {
        "verdict": bool(
            _norm_matched(copied[:units], target)
            and _norm_matched(swapped, target)
            and kept
            and all(red.values())
        ),
        "numbers": {
            "units": units,
            "mean_row_norm": target,
            "norm_error": max(copy_error, swap_error),
            "rows_kept": kept,
        },
        "red": red,
    }


# ---- the hand fixture (the golden check's, G1(c) 2.11) -------------------------------------------

# G1(c) 2.9's parity fixtures stepped the port and the host side by side (the migration gate's part
# (i)); they went with the port. The hand fixture stays: carried_state_report's golden check runs it
# through the hosted pool's four forms (`_hosted`, `_percepted`).

HAND_PRE = [[1, 2], [0, 0], [1, 0]]  # the hand fixture of tests/test_recurrent_pool.py (N 3, k 2)
HAND_W = [[0.5, 0.25], [1.0, -0.5], [0.5, 0.5]]
HAND_CFG = {"lambda": 0.5, "g": 2, "T_in": 2}
HAND_U = ([0.25, 0.5, 0.375], [0.0, 0.25, 0.0], [0.0, 0.3125, 0.0])


def _hosted(host_cls, bits, pre, w, config, form="carried", **kwargs):
    return host_cls(pre, w, config, form, frac_bits=bits, p_parts=1, **kwargs)


def _row(pool, activity):
    return (
        activity.tobytes(),
        np.asarray(pool.v, dtype=np.float64).tobytes(),
        np.asarray(pool.s, dtype=bool).tobytes(),
    )


def _percepted(pool, drives):
    return [(*_row(pool, pool.percept_drive(u)), pool.count) for u in drives]


# ---- manifest ------------------------------------------------------------------------------------


def declare_ports(manifest):
    """FCC E5 registrant: the pool's transport sink (encoder_in + edge), activity source, feed sink."""
    from snn_data_lake.engine.wiring_manifest import Port

    # Owner drawing connection 3 (transport): the brain's carried encoder block lands here.
    # arbitrate: replace_encoder swaps W_in wholesale (above) -- two encoders cannot sum; a
    # second carrier must win, not add. Shape from THIS module's pinned birth constants.
    manifest.declare_port(
        "recurrent_pool",
        Port(
            name="encoder_in",
            region="cortex",
            shape=(N, N_IN),
            dtype="f4",
            unit="weight",
            encoding="VEC_DENSE",
            kind="IN",
            declaring_module="recurrent_pool",
            join_policy="arbitrate",
        ),
    )
    manifest.declare_edge("brain", "carried_encoder_out", "recurrent_pool", "encoder_in")
    # Owner drawing connection 4 (reservoir): the pool's mean per-unit activity
    # (percept_drive's `total / t_in`; percept/percept_fed are its two front doors) is the
    # readout's feature vector. The CONSUMER (interaction_learning.declare_ports) declares
    # that edge -- this half is only the typed source.
    manifest.declare_port(
        "recurrent_pool",
        Port(
            name="activity_out",
            region="cortex",
            shape=(N,),
            dtype="f4",
            unit="activity",
            encoding="VEC_DENSE",
            kind="OUT",
            declaring_module="recurrent_pool",
            delivery_policy="all-or-none",
        ),
    )
    # Owner drawing connection 2 (feed), phase 3: the grown units' drive lands here. percept_fed
    # ADDS the feed to the encoder drive (`W_in @ x`), so join_policy="sum" is the LITERAL
    # mechanism, not a choice. The source (grown_feed.feed_drive_out) rides in grown_feed's
    # REGISTRANTS row; this consumer declares its subscription and THE edge (the registrant
    # convention). grown_feed's label comes from the annex (brain_atlas.GROWN_NEURON_ANNEX,
    # owner D-543), so region_check resolves both endpoints without either inventing anatomy.
    manifest.declare_port(
        "recurrent_pool",
        Port(
            name="feed_in",
            region="cortex",
            shape=(N,),
            dtype="f4",
            unit="drive",
            encoding="VEC_DENSE",
            kind="IN",
            declaring_module="recurrent_pool",
            join_policy="sum",
        ),
    )
    manifest.declare_edge("grown_feed", "feed_drive_out", "recurrent_pool", "feed_in")


# ---- the self-check ------------------------------------------------------------------------------


def main():
    t0 = time.perf_counter()
    crcs = draw_order_crc32()
    assert crcs == draw_order_crc32(), "the draw order is not deterministic"
    assert [len(grid(c)) for c in CANDIDATES] == [288]
    print("draw-order crc32: " + ", ".join(f"{c}={crcs[c]}" for c in CANDIDATES))
    for name, result in check_r_b0().items():
        assert result["verdict"] and result["red"], (name, result["numbers"])
        print(
            f"R-b0 {LABEL[name]} {name}: the draws equal the source's and the shifted draw's red OK"
        )
    small = {"percepts": 64, "window": 32}
    # the one pool implementation, each check beside its constructed red
    for candidate in CANDIDATES:
        config, _ = R_B5_ERASURE_WITNESS[candidate]
        equal = check_r_b3(candidate, R_B3_WITNESS[candidate], **small)
        assert equal["verdict"], (candidate, equal["numbers"]["equal"])
        red = check_r_b3_hosted_red(candidate, **small)
        assert red["verdict"], (candidate, red["numbers"])
        wired = red["numbers"]["wiring"]
        assert wired["float_diverged"] and wired["int_agreed"], wired
        # R-b4's kicks are unseeded: on the erasure witness (saturated drive) 6 of 150 hosted trials
        # left phi unmoved at 16 kicks, so this red runs on the persistence witness (0 of 150)
        noise = pool_noise_red(candidate, R_B5_PERSISTENCE_WITNESS, window=32)
        assert noise["verdict"], (candidate, noise["numbers"])
        by = {}
        for form in ("reset", "settled"):
            assert check_r_b5_erasure(candidate, config, form, window=32)["verdict"]
            erasure = check_r_b5_erasure_red(candidate, form, window=32)
            assert erasure["verdict"], (candidate, form, erasure["numbers"])
            by[form] = erasure["numbers"]["by"]
        assert check_r_b5_freeze(candidate, config, window=32, after=4)["verdict"]
        freeze = check_r_b5_freeze_red(candidate, config, window=32, after=4)
        assert freeze["verdict"], (candidate, freeze["numbers"])
        print(
            f"R-b3 {LABEL[candidate]}: equal across (P, threads) {list(R_B3_HOSTED)} on the "
            f"witness, BLAS and torch axes vacuous; float-accumulation red fired "
            f"({red['numbers']['exercise_count']} unit-steps with 3+ spikes, "
            f"{red['numbers']['counts']['forward']['spread']} with both scaled entries, per-unit "
            f"spread min {red['numbers']['unit_spread_min']:.0f} >= {R_B3_SPREAD}); broken_control "
            f"(float diverged {wired['float_diverged']}, int agreed {wired['int_agreed']}); R-b4 "
            f"pool-noise red fired; R-b5 erasure skip-a-carrier fired by {by['settled']}; freeze "
            f"red on the live bundles fired on {freeze['numbers']['fired']}"
        )
    assert check_r_b5_persistence(window=32)["verdict"]
    assert not check_r_b5_persistence(window=32, carried_form="reset")["verdict"]
    print("R-b5 persistence and its reset-every-percept red OK")
    zero = check_window_zero()
    assert zero["verdict"], zero["numbers"]
    faults = check_window_zero_faults(twin=zero)
    assert faults["verdict"], faults["numbers"]
    print(
        "window 0: Settled@0's first phi, boundary at count 0, Settled@0 = Settled@256 after 256, "
        "Carried@0 = Carried@256; faults fired on "
        + ", ".join(f"{fault}->{clause}" for fault, clause in W0_FAULTS.items())
    )
    encoder = check_transported_encoder()
    assert encoder["verdict"], encoder
    print(
        "G1(c) transport: copied rows and the swap draw at the random draw's mean row norm "
        f"(error {encoder['numbers']['norm_error']:.1e}); refusals fired on "
        + ", ".join(encoder["red"])
    )
    diagnostic = startup_diagnostic(make_pool("lsm", R_B5_PERSISTENCE_WITNESS, DEV_SEED))
    print(
        "startup diagnostic g1 witness: transients "
        + ", ".join(f"S{s}={v:.4f}" for s, v in diagnostic["transient"].items())
    )
    print(
        f"self-check OK: R-b0's draws, R-b3, R-b4 pool noise, R-b5 and their reds on the one pool implementation "
        f"({time.perf_counter() - t0:.1f} s)"
    )


if __name__ == "__main__":
    main()
