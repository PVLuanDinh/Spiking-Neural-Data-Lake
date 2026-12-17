"""KernelState -- substrate state as struct-of-arrays, outside Python objects (specs/022 T013,
FR-035): contiguous within-faculty indices, 128-byte-aligned field blocks, lake-backed.

WHY SoA, stated against the incumbents it will supersede: today every per-unit quantity on a
hot path lives as a Python attribute on a model object (`growth/lif_neuron.py`,
`growth/alif_neuron.py`, `growth/adex_neuron.py`, `growth/izhikevich_neuron.py`,
`growth/resonate_and_fire.py`) or inside `growth/neuron_zoo.py`'s heterogeneous population --
per-object storage that costs an attribute lookup per unit per tick and can never page, vectorize
or land on a GPU as a block. The scale ceiling is ARCHITECTURAL (~40k units, measured); a
lake-resident brain needs state that is bytes first.

P2 DISPOSITION, DECLARED AT INTRODUCTION (executed at the kernel cutover, bound by S0 exit):
this class becomes the ONE owner of per-unit hot-path STATE. The neuron-model modules above
SURVIVE as equation owners -- their dynamics functions run over SoA slices -- and their
per-instance attribute state (v/w/u/thr and friends) RETIRES at the T014+ cutover, faculty by
faculty, each with its own parity A/B. Nothing is retired in THIS commit: the kernel is not yet
the live path, and deleting a mechanism before its successor carries traffic is how capability
vanishes (P2's port-first guard).

THE S0 FIELD SET IS THE EQUATION OWNERS', NOT INVENTED HERE (P1): v (membrane), thr (adaptive
threshold), refrac (refractory ticks), last_spike (tick index), sign (Dale, immutable at birth --
`growth/placement.py` owns the assignment rule) -- exactly what the LIF/ALIF pair needs, cited as
the S0 incumbents. A richer model (AdEx's w, Izhikevich's u) adds its field WHEN it adopts the
kernel, and every layout change is a NEW named frame with its own migration disposition (§3.5;
the `.v1` in the frame name is that mechanism).

LAYOUT CONTRACTS, each asserted in main():
  * 128-byte alignment: every field block starts on a 128-byte boundary (one activation hop =
    one aligned block read -- the paging contract from data-model.md).
  * Contiguity within faculty: a faculty's units are one [start, stop) slice per field; slicing
    a faculty is an O(1) view, never a gather.
  * Persistence is THE named-state route (REUSE, P4b): one `_T_STATE` frame named
    `kernel_state.v1` via home.save_named_state -- latest-wins per name, pruned by the lake's
    own consolidation, cold start when the name is absent. crc32-for-pinned-values stays the
    project convention (`substrate/home.py` owns it); this module pins nothing itself.

distinct-from: growth/neuron_zoo.py -- a POPULATION of Python model objects behind one
  interface; this is the byte layout that will hold such populations' state. distinct-from:
  growth/neurogenesis_engine.py -- grows/retains the NGSNN readout substrate (torch tensors,
  its own _T_GROWTH_DELTA chain); different substrate, different persistence class.
  distinct-from: growth/growable.py -- growth bookkeeping, not state layout. All sites read.
"""

from __future__ import annotations

import io
import json
import sys

_ALIGN = 128
_FRAME = "kernel_state.v1"  # the _T_STATE name; a layout change ships kernel_state.v2 + its
# own migration disposition (§3.5) -- the version lives in the NAME so latest-wins per name
# can never silently mix layouts.
#: D4 Phase B (A22.7, field-list keyed): a state that holds EXTRA fields (the per-unit `model` id and
#: a non-LIF model's own state, e.g. ALIF `a`) saves under this name with its field list in the blob.
#: A state with no extra fields keeps `kernel_state.v1` and its exact bytes; a v1 blob restores as
#: a state with no extra fields (= all LIF). Adding a model never changes the pure-LIF frame.
_FRAME_EXTRA = "kernel_state.v2"

#: (field, dtype-string) -- the S0 equation owners' state set (LIF/ALIF; see module docstring).
FIELDS = (
    ("v", "<f4"),
    ("thr", "<f4"),
    ("refrac", "<i4"),
    ("last_spike", "<i8"),
    ("sign", "|i1"),
)


def _aligned_zeros(n, dtype):
    """A zeroed 1-D array of `n` items whose data pointer is 128-byte aligned. numpy's own
    allocator gives 16/64 depending on build; over-allocate and slice to the boundary (the
    base buffer rides along as the view's .base, so the alignment survives GC)."""
    import numpy as np

    itemsize = np.dtype(dtype).itemsize
    raw = np.zeros(n * itemsize + _ALIGN, dtype=np.uint8)
    off = (-raw.ctypes.data) % _ALIGN
    return raw[off : off + n * itemsize].view(dtype)


class KernelState:
    """SoA state for `n_units` units across contiguously-indexed faculties."""

    def __init__(self, faculties, extra_fields=()):
        """faculties: ordered [(name, n_units)]. Index space is their concatenation, so every
        faculty is one contiguous [start, stop) slice -- the layout IS the registry.
        extra_fields: [(field, dtype)] allocated beside the S0 set, only when a non-LIF model is
        present (D4 Phase B, lazy fields); none of them may shadow an S0 field."""
        import numpy as np

        if not faculties:
            raise ValueError("a kernel with zero faculties holds nothing to lay out")
        self.ranges: dict[str, tuple[int, int]] = {}
        at = 0
        for name, n in faculties:
            name, n = str(name), int(n)
            if n <= 0:
                raise ValueError(f"faculty {name!r} declares {n} units; layout refuses <= 0")
            if name in self.ranges:
                raise ValueError(f"faculty {name!r} declared twice; one slice per faculty")
            self.ranges[name] = (at, at + n)
            at += n
        self.n_units = at
        self.extra_fields = tuple((str(f), str(dt)) for f, dt in extra_fields)
        names = [f for f, _dt in FIELDS] + [f for f, _dt in self.extra_fields]
        if len(set(names)) != len(names):
            raise ValueError(f"extra fields {self.extra_fields} repeat or shadow a field")
        self.arrays = {f: _aligned_zeros(at, dt) for f, dt in FIELDS + self.extra_fields}
        assert all(a.ctypes.data % _ALIGN == 0 for a in self.arrays.values())
        self._np = np
        #: THE ONE RECORDING FLAG (D11, BrainCog set_requires_fp): None = recording OFF;
        #: a callable obs(kt, fired) is called by KernelTick.tick once per tick. Not a FIELD and
        #: never persisted: to_blob ignores it and from_blob returns it OFF.
        self.observer = None

    def slice(self, faculty, field):
        """The faculty's contiguous view of one field -- O(1), never a copy."""
        lo, hi = self.ranges[faculty]
        return self.arrays[field][lo:hi]

    # ---- persistence: ONE _T_STATE frame, the sanctioned named-state route (P4b) ----
    def to_blob(self):
        import numpy as np

        buf = io.BytesIO()
        extra = {}
        if self.extra_fields:
            extra = {"fields": np.array(json.dumps([list(f) for f in self.extra_fields]))}
        np.savez(
            buf,
            layout=np.array(_FRAME_EXTRA if self.extra_fields else _FRAME),
            faculties=np.array(json.dumps([[k, *v] for k, v in self.ranges.items()])),
            **extra,
            **self.arrays,
        )
        return buf.getvalue()

    def save(self, path=None):
        from snn_data_lake.substrate.home import save_named_state

        return save_named_state(_FRAME, self.to_blob(), path)

    @classmethod
    def from_blob(cls, blob):
        """Rebuild from a frame, or None on ANY refusal -- wrong layout name, missing field,
        range/size disagreement. Refuses whole rather than half-restores (the same rule every
        lake parser here follows): a kernel with a stranger's `v` beside its own `thr` would
        integrate a substrate nobody ever held."""
        import numpy as np

        try:
            with np.load(io.BytesIO(blob), allow_pickle=False) as z:
                layout = str(z["layout"])
                if layout == _FRAME:
                    extra = ()
                elif layout == _FRAME_EXTRA:
                    extra = tuple(tuple(f) for f in json.loads(str(z["fields"])))
                    if not extra:
                        return None
                else:
                    return None
                ranges = json.loads(str(z["faculties"]))
                arrays = {f: z[f].copy() for f, _dt in FIELDS + extra}
            state = cls([(name, hi - lo) for name, lo, hi in ranges], extra_fields=extra)
        except Exception:
            return None
        if any(state.ranges[name] != (lo, hi) for name, lo, hi in ranges):
            return None
        for f, dt in FIELDS + state.extra_fields:
            if arrays[f].shape != (state.n_units,) or arrays[f].dtype != np.dtype(dt):
                return None
            state.arrays[f][:] = arrays[f]
        return state

    @classmethod
    def load(cls, path=None):
        from snn_data_lake.substrate.home import load_named_state

        blob = load_named_state(_FRAME, path)
        return cls.from_blob(blob) if blob else None


class TraceRefused(ValueError):
    """A record TickTrace.compare cannot compare: empty, partial, or not 0..n-1 in order."""


# distinct-from: reservoir/recurrent_pool.py::_record -- crc-chains a pool's activity for R-b3 and
#   returns a dict; this keeps every tick's fired bytes for a parity compare that can REFUSE.
class TickTrace:
    """The recorder consumers install on the flag: `state.observer = TickTrace()`.

    Each call appends (ordinal, fired.tobytes()), the ordinal being THIS trace's own call count
    from 0 -- never kt.tick_index, which restarts on every rebuilt KernelTick (a pool's reset
    form rebuilds one per percept). A dropped or doubled tick therefore shows as a wrong row count,
    and `compare` refuses it. `from_rows` is the ONE way to build a trace from rows (a reference that
    is not a KernelTick); consumers never hand-roll a stand-in."""

    def __init__(self):
        self._rows = []

    def __call__(self, kt, fired):
        self._rows.append((len(self._rows), fired.tobytes()))

    @property
    def rows(self):
        return tuple(self._rows)

    @classmethod
    def from_rows(cls, rows):
        trace = cls()
        for row in rows:
            if not (
                isinstance(row, tuple)
                and len(row) == 2
                and type(row[0]) is int
                and type(row[1]) is bytes
            ):
                raise TypeError(f"a trace row is (int ordinal, bytes), got {row!r}")
            trace._rows.append(row)
        return trace

    @staticmethod
    def compare(a, b, *, expect_ticks):
        """None when both records hold exactly `expect_ticks` byte-equal rows numbered 0..n-1.
        REFUSES (TraceRefused) before comparing a byte when either record is empty (was the flag
        ON?), partial, or not numbered 0..n-1 in order; a byte difference is a parity FAILURE
        (AssertionError naming the first differing ordinal), never a refusal."""
        if not (isinstance(a, TickTrace) and isinstance(b, TickTrace)):
            raise TypeError("compare takes TickTrace records (build a reference with from_rows)")
        ra, rb = a.rows, b.rows
        if not ra or not rb:
            raise TraceRefused("REFUSED: empty record: was the flag ON?")
        if len(ra) != expect_ticks or len(rb) != expect_ticks:
            raise TraceRefused(
                f"REFUSED: partial record ({len(ra)} / {len(rb)} rows, expected {expect_ticks})"
            )
        for rows in (ra, rb):
            if [i for i, _ in rows] != list(range(len(rows))):
                raise TraceRefused("REFUSED: rows are not contiguous ordinals 0..n-1")
        for (i, x), (_, y) in zip(ra, rb, strict=True):
            if x != y:
                raise AssertionError(f"parity failure at ordinal {i}")


def main() -> int:
    import os
    import tempfile

    import numpy as np

    prior = os.environ.get("NORD_HOME")
    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="kernel_state_")
    try:
        ks = KernelState([("cortex", 5), ("amygdala", 3), ("thalamus", 2)])
        # alignment: every field block on a 128-byte boundary
        misaligned = [f for f, a in ks.arrays.items() if a.ctypes.data % _ALIGN]
        if misaligned:
            print(f"kernel_state self-check FAILED: misaligned blocks {misaligned}")
            return 1
        # contiguity: slices are O(1) VIEWS over adjacent ranges covering the whole space
        if ks.ranges != {"cortex": (0, 5), "amygdala": (5, 8), "thalamus": (8, 10)}:
            print(f"kernel_state self-check FAILED: ranges not contiguous ({ks.ranges})")
            return 1
        if ks.slice("amygdala", "v").base is not ks.arrays["v"].base:
            print("kernel_state self-check FAILED: a faculty slice copied instead of viewing")
            return 1
        # round-trip through a REAL scratch lake, with a mutation control in the same run
        ks.slice("cortex", "v")[:] = np.arange(5, dtype=np.float32)
        ks.slice("amygdala", "sign")[:] = -1
        ks.arrays["last_spike"][:] = 42
        assert ks.save()
        back = KernelState.load()
        if back is None or any(
            not np.array_equal(back.arrays[f], ks.arrays[f]) for f, _dt in FIELDS
        ):
            print("kernel_state self-check FAILED: lake round-trip diverged")
            return 1
        # refusal reds: wrong layout name; truncated frame. The first draft mutated the blob
        # with bytes.replace on the UTF-8 layout string -- which occurs NOWHERE in the frame
        # (npy stores str arrays as UCS-4), so the control never mutated and the unchanged
        # blob "restored". Caught by this very check on its first run; the foreign frame is
        # now CONSTRUCTED, and its difference from the real one is asserted, not assumed.
        blob = ks.to_blob()
        if KernelState.from_blob(blob[: len(blob) // 2]) is not None:
            print("kernel_state self-check FAILED: a truncated frame restored")
            return 1
        fbuf = io.BytesIO()
        np.savez(
            fbuf,
            layout=np.array("kernel_state.v9"),
            faculties=np.array(json.dumps([[k, *v] for k, v in ks.ranges.items()])),
            **ks.arrays,
        )
        wrong = fbuf.getvalue()
        if wrong == blob:
            print("kernel_state self-check FAILED: the foreign-frame control did not differ")
            return 1
        if KernelState.from_blob(wrong) is not None:
            print("kernel_state self-check FAILED: a foreign layout name restored")
            return 1
        print(
            f"kernel_state self-check OK: {len(FIELDS)} fields x {ks.n_units} units, every "
            f"block {_ALIGN}-byte aligned; faculty slices are contiguous views; _T_STATE "
            f"'{_FRAME}' round-trip byte-equal through a scratch lake; truncated and "
            "foreign-layout frames both REFUSED whole"
        )
        return 0
    finally:
        if prior is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prior


if __name__ == "__main__":
    sys.exit(main())
