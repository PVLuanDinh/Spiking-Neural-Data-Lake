"""D14: the brain-owned reservoir (D14 PREREG C1-C2, A1.1-A1.5, A2.2-A2.3, A8.3).

ALL of D14's logic lives in this one module; engine/brain.py holds call sites only. The pool is the
existing constructor, no new pool class: `make_pool("lsm", R_B3_WITNESS["lsm"], recording_seed,
"carried", window=0)`. Its parameters are final at construction (window 0, A1.1), so a restart
rebuilds the pool cold from the seed; only P's width d and crc are recorded in the lake (A2.2).

P (A1.2) maps a percept of width d onto the pool's 64 inputs: drawn ONCE at the first percept's
width from `SeedSequence(entropy=recording_seed, spawn_key=(0xD14,))` (A2.3: not an integer offset,
which would collide with the realization stream), non-negative with rows summing to 1, so a percept
in [0,1]^d maps into [0,1]^64 and the clip only guards (its count is surfaced). A later width change
REFUSES and is counted; P is never redrawn.

The brain calls `pool.percept(project(x))` itself, from `_wake_tick`, so the one `percept` call site
the reach probe counts (REACH-PROBE-PLAN section 3) is the brain's own.
"""

from __future__ import annotations

import json
import zlib

import numpy as np

from snn_data_lake.reservoir.recurrent_pool import N_IN, R_B3_WITNESS, N, drive, make_pool

SEED_BASE = (
    1_000_003  # A1.5: above every seed the tree uses (the disjointness test enumerates them)
)
SEED_MAX = 999_999  # Brain._seed is refused outside [0, SEED_MAX]
P_SPAWN_KEY = 0xD14
FORMAT_VERSION = 1
POOL_COLS = N  # the pool's width (256): the grower's features gain this many columns
GROWTH_TAG = (
    "d14_pool_cols"  # an OPTIONAL array a growth blob carries once its W has the pool columns
)
_PERCEPT_ENCODER = "arm.percept gained width="  # the `encoder` slot of a lake `percept` event
# widenings that could not be applied to a growth blob (counted, surfaced on state(); a blob that
# fails here reaches the engine unwidened and is refused there as before)
_COUNTERS = {"growth_widen_failures": 0}
STATE_NAME = "reservoir_projection.json"  # A2.2: ONE named sub-record under the existing _T_STATE
MAX_D = 65_536  # a record claiming a wider percept is refused, not allocated (64 x d float64)
_RECORD_KEYS = frozenset({"d", "crc32", "recording_seed", "format_version"})


def recording_seed(brain_seed: int) -> int:
    """`1_000_003 + Brain._seed`; a seed outside [0, 999_999] is REFUSED (A1.5)."""
    if isinstance(brain_seed, bool) or not isinstance(brain_seed, (int, np.integer)):
        raise ValueError(f"REFUSED: the brain seed must be an int, got {brain_seed!r}")
    if not 0 <= int(brain_seed) <= SEED_MAX:
        raise ValueError(f"REFUSED: the brain seed {brain_seed} is outside [0, {SEED_MAX}]")
    return SEED_BASE + int(brain_seed)


# distinct-from: instruments/carried_state_controls.py, instruments/carried_state_stages.py -- the
#   matched text is their self_check docstrings ("no live seed"); they test nothing about a range.
# distinct-from: instruments/g5_part_d_cells.py, instruments/pool_selection.py -- those BUILD pool
#   walks and recordings for a seed; this only tests a seed against the brain's own range (A1.5).
def in_recording_range(seed) -> bool:
    """A seed inside the brain's recording-seed range [SEED_BASE, SEED_BASE + SEED_MAX]. A posed
    reader constructed on such a seed is REFUSED (A1.5: the two ranges must stay disjoint)."""
    return (
        isinstance(seed, (int, np.integer))
        and not isinstance(seed, bool)
        and SEED_BASE <= int(seed) <= SEED_BASE + SEED_MAX
    )


def _crc(proj) -> int:
    """crc32 of P's bytes, pinned little-endian float64 in BOTH the writer and the reader."""
    return zlib.crc32(np.ascontiguousarray(proj, dtype="<f8").tobytes())


def draw_projection(seed: int, d: int) -> np.ndarray:
    """P (64 x d): non-negative, rows summing to 1, from the SeedSequence stream of A2.3."""
    if d < 1:
        raise ValueError(f"REFUSED: a percept needs width >= 1, got {d}")
    rng = np.random.default_rng(np.random.SeedSequence(entropy=seed, spawn_key=(P_SPAWN_KEY,)))
    raw = rng.random((N_IN, d)) + 1e-9  # strictly positive rows: the sum below never divides by 0
    return raw / raw.sum(axis=1, keepdims=True)


# distinct-from: growth/h01_ingest.py::_verified_source -- refuses its OWN pinned data file when
#   absent or its hash differs (a different file, a different job); this one refuses a Brain whose
#   two committed lineage baselines are missing. The other matches (amdahl_gate, sleep_pruner_census,
#   quality_diversity, eligible_circuit_census) each refuse their own inputs; none shares this job.
def _require_lineage_baselines() -> None:
    """Refuse a missing baseline file, naming its path and the command that writes it (D-489)."""
    from snn_data_lake.gates.determinism_gate import BASELINE
    from snn_data_lake.reservoir.kernel_tick import PARTITION_BASELINE

    needs = (
        (BASELINE, "python -m snn_data_lake.gates.determinism_gate --measure"),
        (PARTITION_BASELINE, "python -m snn_data_lake.reservoir.kernel_tick --derive-p"),
    )
    missing = [f"{path} (produce it with `{how}`)" for path, how in needs if not path.exists()]
    if missing:
        raise ValueError(
            "REFUSED: a Brain builds its reservoir pool at construction and needs the committed "
            "lineage baselines; missing: " + "; ".join(missing)
        )


class BrainReservoir:
    """The brain's one pool and its projection. `refusals` counts feeds the pool refused, `clips`
    the entries the [0,1] guard had to clip (expected 0, A1.2)."""

    def __init__(self, brain_seed: int):
        self.recording_seed = recording_seed(brain_seed)
        _require_lineage_baselines()
        self.pool = make_pool("lsm", R_B3_WITNESS["lsm"], self.recording_seed, "carried", window=0)
        self.d: int | None = None
        self.proj: np.ndarray | None = None
        self.refusals = 0  # feeds refused for a REASON (a width change, a non-finite percept)
        self.faults = 0  # feeds the pool or kernel raised on: counted APART from a refusal
        self.flush_failures = 0  # record writes the lake refused or that raised (never silent)
        self.zero_tails = 0  # feeds the grower got with phi absent (the zero tail: "pool absent")
        self.clips = 0
        self.blocked = False  # a refused lake record is never overwritten by this brain's flush
        self._flushed: dict | None = None  # the record the lake last took from (or gave) this brain
        self.restore_note = "not restored"
        self._crc: int | None = None  # P is fixed once drawn: its crc is computed once

    def project(self, x) -> np.ndarray:
        """The percept mapped onto the pool's 64 inputs; P is drawn at the first width, never again."""
        x = np.asarray(x, dtype=np.float64)
        if x.ndim != 1 or not np.all(np.isfinite(x)):
            raise ValueError("REFUSED: the percept must be a finite 1-D vector")
        if self.proj is None:
            self.d, self.proj = int(x.shape[0]), draw_projection(self.recording_seed, x.shape[0])
            self._crc = _crc(self.proj)
        elif x.shape[0] != self.d:
            raise ValueError(f"REFUSED: percept width {x.shape[0]} != the recorded width {self.d}")
        u = drive(self.proj, x)
        out = np.clip(u, 0.0, 1.0)
        self.clips += int(np.count_nonzero(out != u))
        return out

    def features(self, percept, phi):
        """The module-level `features`, counting a feed whose phi is absent (the zero tail)."""
        self.zero_tails += phi is None
        return features(percept, phi)

    def pad_events(self, events):
        """`pad_percept_events` with the recorded width; with a REFUSED record the projection is
        not ours to interpret, so the events pass untouched (the engine counts them)."""
        return list(events) if self.blocked else pad_percept_events(events, self.d)

    def refuse(self) -> None:
        self.refusals += 1

    def fault(self) -> None:
        self.faults += 1

    def record(self) -> dict:
        """What the lake keeps (A2.2): d, the crc32 of P's bytes, the recording seed, a version. P
        itself is re-derived from the seed and d; the crc proves the re-derivation is the same."""
        if self.proj is None:
            return {}
        return {
            "d": self.d,
            "crc32": self._crc,
            "recording_seed": self.recording_seed,
            "format_version": FORMAT_VERSION,
        }

    def restore(self) -> str:
        """Read the lake record (A2.2) and adopt it: P is re-derived from the recording seed and the
        recorded d, and its crc must equal the record's. A record that is malformed, bound to another
        seed or version, or whose crc differs is REFUSED (never adopted, never overwritten: the
        flush is blocked) and the note says why. An absent record is a fresh brain: P is drawn at
        the first percept's width. Never raises."""
        try:
            from snn_data_lake.substrate.home import load_named_state

            blob = load_named_state(STATE_NAME)  # raw bytes: a present blob is never read as absent
            if blob is None:
                self.restore_note = "absent: P is drawn at the first percept's width"
                return self.restore_note
            try:
                rec = json.loads(blob.decode("ascii"))
            except Exception:  # non-JSON or non-ascii bytes: refused and kept, never overwritten
                self._refuse("not a JSON record")
                return self.restore_note
            if not self._valid(rec):  # includes JSON null, a string, a wrong shape, d out of range
                self._refuse("malformed record")
            elif rec["format_version"] != FORMAT_VERSION or (
                rec["recording_seed"] != self.recording_seed
            ):
                self._refuse("record bound to another seed or format version")
            else:
                proj = draw_projection(self.recording_seed, rec["d"])
                if _crc(proj) != rec["crc32"]:
                    self._refuse("crc of the re-derived P differs from the record")
                else:
                    self.d, self.proj = rec["d"], proj
                    self._crc = rec["crc32"]
                    self._flushed = self.record()
                    self.restore_note = f"restored: d={self.d}"
        except Exception as exc:  # a lake read that raises is a refusal, never a dead brain
            self._refuse(f"restore raised: {type(exc).__name__}")
        return self.restore_note

    @staticmethod
    def _valid(rec) -> bool:
        return (
            isinstance(rec, dict)
            and set(rec) == _RECORD_KEYS
            and all(isinstance(rec[k], int) and not isinstance(rec[k], bool) for k in _RECORD_KEYS)
            and 1 <= rec["d"] <= MAX_D
        )

    def _refuse(self, why: str) -> None:
        self.blocked = True
        self.restore_note = f"refused: {why}"

    def flush(self, persist: bool) -> bool:
        """False from save is a flush only when the lake read-back equals this record;
        otherwise it is a counted failure that is retried."""
        if not persist or self.blocked or self.proj is None:
            return False
        record = self.record()
        if record == self._flushed:
            return False  # unchanged: nothing is written
        try:
            from snn_data_lake.substrate.home import load_named_state, save_state

            written = bool(save_state(STATE_NAME, record))
        except Exception:
            self.flush_failures += 1
            return False
        if written:
            self._flushed = record
            return True
        try:
            blob = load_named_state(STATE_NAME)
            if blob is not None and json.loads(blob.decode("ascii")) == record:
                self._flushed = record
                return False
        except Exception:
            pass
        self.flush_failures += 1
        return False

    def state(self) -> dict:
        """Surfaced on the brain's state(): the width, the counted refusals and clips, the restore."""
        return {
            "d": self.d,
            "refusals": self.refusals,
            "faults": self.faults,
            "flush_failures": self.flush_failures,
            "zero_tails": self.zero_tails,
            "clips": self.clips,
            "growth_widen_failures": _COUNTERS["growth_widen_failures"],
            "restore": self.restore_note,
            "blocked": self.blocked,
        }


def features(percept, phi) -> list[float]:
    """The grower's feature vector (A1.3): the percept (width d) followed by phi (the pool's
    256-wide mean activity). `phi is None` (the pool refused or faulted this tick, already counted)
    gives the zero tail that means "pool absent": the grower is never starved by the pool."""
    tail = np.zeros(POOL_COLS) if phi is None else np.asarray(phi, dtype=np.float64)
    if tail.shape != (POOL_COLS,):
        raise ValueError(f"REFUSED: phi must be {POOL_COLS} wide, got {tail.shape}")
    return [float(v) for v in np.asarray(percept, dtype=np.float64)] + [float(v) for v in tail]


def tag_growth_blob(blob, d=None):
    """Mark a growth blob (`np.savez` bytes) as carrying the pool columns, but only when its W is
    d + 256 wide (`d` known): a model whose width is not the feature width is never mislabelled, it
    stays untagged and is counted. The engine ignores an array it does not name, so an older build
    still PARSES the blob; it cannot USE a model that is 256 columns wider than its feed."""
    return _rewrite_growth_blob(blob, widen=False, d=d)


def _recorded_d() -> int | None:
    """The width d of the lake's projection record, or None when it is absent or unusable."""
    try:
        from snn_data_lake.substrate.home import load_named_state

        blob = load_named_state(STATE_NAME)
        rec = None if blob is None else json.loads(blob.decode("ascii"))
        return int(rec["d"]) if BrainReservoir._valid(rec) else None
    except Exception:
        return None


def widen_growth_blob(blob):
    """THE ONE HYDRATION RULE for a grown model (A2.1 (ii)): a blob without the tag is a pre-D14
    model of width d; its W (L, d) is widened IN MEMORY by 256 ZERO COLUMNS to (L, d + 256), b and
    beta unchanged, so its predictions on zero-padded old inputs are unchanged. A tagged blob is
    returned as is, and so is an UNTAGGED blob whose W is not d wide when the lake records d: a
    base build that round-tripped a widened model re-saves it untagged, and it must not widen twice.
    The lake blob is never rewritten here (the grower's next flush writes its own)."""
    return _rewrite_growth_blob(blob, widen=True)


def _rewrite_growth_blob(blob, *, widen, d=None):
    if not blob:
        return blob
    import io

    try:
        with np.load(io.BytesIO(blob), allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        if GROWTH_TAG in arrays:
            return blob
        weights = arrays["W"]
        if weights.ndim != 2 or int(arrays["d_in"]) != weights.shape[1]:
            _COUNTERS["growth_widen_failures"] += 1
            return blob  # malformed: the engine refuses it exactly as before
        if not widen and d is not None and weights.shape[1] != d + POOL_COLS:
            _COUNTERS["growth_widen_failures"] += 1
            return blob  # not feature-wide: never tagged, so a later restore still widens it
        if widen:
            recorded = _recorded_d()
            if recorded is not None and weights.shape[1] != recorded:
                _COUNTERS["growth_widen_failures"] += 1
                return blob  # another width than the recorded d: never widened again, counted
            pad = np.zeros((weights.shape[0], POOL_COLS), dtype=weights.dtype)
            arrays["W"] = np.concatenate([weights, pad], axis=1)
            arrays["d_in"] = np.array(int(arrays["d_in"]) + POOL_COLS)
        arrays[GROWTH_TAG] = np.array(POOL_COLS)
        out = io.BytesIO()
        np.savez(out, **arrays)
        return out.getvalue()
    except Exception:  # not a blob this rule can read: counted, handed back for the engine
        _COUNTERS["growth_widen_failures"] += 1
        return blob


def pad_percept_events(events, d):
    """THE ONE HYDRATION RULE for transitions (A1.3), in memory only (the lake is never rewritten): a
    pre-D14 `percept` event of width d is padded with 256 zeros (its `x`, and the width its
    `encoder` slot declares), the tail meaning "pool absent when this was recorded". Events a
    D14 brain wrote already declare their true width (d + 256, registered in learner_events) and
    pass untouched, as does every other width (the engine counts them). With the recorded
    projection width `d`, only events of width d are padded; with no record, only events whose
    widened width is a registered percept encoder are padded."""
    from snn_data_lake.growth.neurogenesis_engine import (
        _PERCEPT_WIDTH,
        pack_percept,
        unpack_percept,
    )
    from snn_data_lake.substrate.learner_events import KIND_SPECS

    out = []
    for event in events:
        if event.get("kind") != "percept":
            out.append(event)
            continue
        x = unpack_percept(event.get("x", ""))
        match = _PERCEPT_WIDTH.fullmatch(str(event.get("encoder", "")))
        if x is None or match is None or int(match.group(1)) != len(x):
            out.append(event)
            continue
        if d is not None and len(x) != d:  # a D14-written event, or a stranger: untouched
            out.append(event)
            continue
        if (
            d is None
            and f"{_PERCEPT_ENCODER}{len(x) + POOL_COLS}" not in KIND_SPECS["percept"]["encoders"]
        ):
            out.append(event)
            continue
        out.append(
            dict(
                event,
                x=pack_percept(x + [0.0] * POOL_COLS),
                encoder=f"{_PERCEPT_ENCODER}{len(x) + POOL_COLS}",
            )
        )
    return out


def _self_check() -> int:
    """Brain-free reds: the seed range, P's law, the refusals, and the pool's construction."""
    assert recording_seed(0) == SEED_BASE and recording_seed(SEED_MAX) == SEED_BASE + SEED_MAX
    for bad in (-1, SEED_MAX + 1, 1.5, True):
        try:
            recording_seed(bad)
        except ValueError:
            continue
        print(f"brain_reservoir self-check FAILED: seed {bad!r} was not refused")
        return 1
    p = draw_projection(SEED_BASE, 5)
    if p.shape != (N_IN, 5) or not np.allclose(p.sum(axis=1), 1.0) or (p < 0).any():
        print("brain_reservoir self-check FAILED: P is not non-negative with rows summing to 1")
        return 1
    res = BrainReservoir(0)
    u = res.project(np.linspace(0.0, 1.0, 7))
    if u.shape != (N_IN,) or res.clips != 0 or res.pool.n != 256:
        print("brain_reservoir self-check FAILED: the projection or the pool has the wrong shape")
        return 1
    try:
        res.project(np.zeros(8))
    except ValueError:
        print("brain_reservoir self-check OK")
        return 0
    print("brain_reservoir self-check FAILED: a width change was not refused")
    return 1


if __name__ == "__main__":
    raise SystemExit(_self_check())
