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

import zlib

import numpy as np

from snn_data_lake.reservoir.recurrent_pool import N_IN, R_B3_WITNESS, drive, make_pool

SEED_BASE = (
    1_000_003  # A1.5: above every seed the tree uses (the disjointness test enumerates them)
)
SEED_MAX = 999_999  # Brain._seed is refused outside [0, SEED_MAX]
P_SPAWN_KEY = 0xD14
FORMAT_VERSION = 1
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


def draw_projection(seed: int, d: int) -> np.ndarray:
    """P (64 x d): non-negative, rows summing to 1, from the SeedSequence stream of A2.3."""
    if d < 1:
        raise ValueError(f"REFUSED: a percept needs width >= 1, got {d}")
    rng = np.random.default_rng(np.random.SeedSequence(entropy=seed, spawn_key=(P_SPAWN_KEY,)))
    raw = rng.random((N_IN, d)) + 1e-9  # strictly positive rows: the sum below never divides by 0
    return raw / raw.sum(axis=1, keepdims=True)


class BrainReservoir:
    """The brain's one pool and its projection. `refusals` counts feeds the pool refused, `clips`
    the entries the [0,1] guard had to clip (expected 0, A1.2)."""

    def __init__(self, brain_seed: int):
        self.recording_seed = recording_seed(brain_seed)
        self.pool = make_pool("lsm", R_B3_WITNESS["lsm"], self.recording_seed, "carried", window=0)
        self.d: int | None = None
        self.proj: np.ndarray | None = None
        self.refusals = 0  # feeds refused for a REASON (a width change, a non-finite percept)
        self.faults = 0  # feeds the pool or kernel raised on: counted APART from a refusal
        self.clips = 0
        self.blocked = False  # a refused lake record is never overwritten by this brain's flush
        self.restore_note = "not restored"

    def project(self, x) -> np.ndarray:
        """The percept mapped onto the pool's 64 inputs; P is drawn at the first width, never again."""
        x = np.asarray(x, dtype=np.float64)
        if x.ndim != 1 or not np.all(np.isfinite(x)):
            raise ValueError("REFUSED: the percept must be a finite 1-D vector")
        if self.proj is None:
            self.d, self.proj = int(x.shape[0]), draw_projection(self.recording_seed, x.shape[0])
        elif x.shape[0] != self.d:
            raise ValueError(f"REFUSED: percept width {x.shape[0]} != the recorded width {self.d}")
        u = drive(self.proj, x)
        out = np.clip(u, 0.0, 1.0)
        self.clips += int(np.count_nonzero(out != u))
        return out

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
            "crc32": zlib.crc32(np.ascontiguousarray(self.proj, dtype=np.float64).tobytes()),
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
            from snn_data_lake.substrate.home import load_state

            rec = load_state(STATE_NAME, default=None)
            if rec is None:
                self.restore_note = "absent: P is drawn at the first percept's width"
            elif not self._valid(rec):
                self._refuse("malformed record")
            elif rec["format_version"] != FORMAT_VERSION or (
                rec["recording_seed"] != self.recording_seed
            ):
                self._refuse("record bound to another seed or format version")
            else:
                proj = draw_projection(self.recording_seed, rec["d"])
                if zlib.crc32(np.ascontiguousarray(proj).tobytes()) != rec["crc32"]:
                    self._refuse("crc of the re-derived P differs from the record")
                else:
                    self.d, self.proj = rec["d"], proj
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
        """Write the record (unchanged state writes nothing); True if the lake took a new one.
        Nothing is written for a brain that is not persisted, has no P yet, or refused the record."""
        if not persist or self.blocked or self.proj is None:
            return False
        try:
            from snn_data_lake.substrate.home import save_state

            return bool(save_state(STATE_NAME, self.record()))
        except Exception:
            return False

    def state(self) -> dict:
        """Surfaced on the brain's state(): the width, the counted refusals and clips, the restore."""
        return {
            "d": self.d,
            "refusals": self.refusals,
            "faults": self.faults,
            "clips": self.clips,
            "restore": self.restore_note,
            "blocked": self.blocked,
        }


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
