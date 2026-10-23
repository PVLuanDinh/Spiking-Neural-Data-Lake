"""og1_sort -- the ONE sorter script of OG1 Stage 0b (A8, `specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`).

It runs ONLY in the sort venv named by `OG1_SORT_VENV` (CPython 3.12; A8 D2), as a subprocess of
`organoid_ingest`'s sorted path. Nothing under `src/` and no test imports it: the 3.14t side HASHES it
(A8 D3, gate (f)). So the heavy imports (spikeinterface, kilosort, torch, h5py) live inside functions,
and the module itself imports only the stdlib and numpy.

Subcommands (A8 section 4 and 5):

    self-check                  CPU only, no GPU, no data: every pinned definition and gate, with its red
    sort <raw.nwb> <out>        COMPUTE half of one file: c0 + map + gpu gates -> G3 -> Kilosort4
                                -> motion -> metrics -> hand-off
    c0 <out>                    C0 synthetic calibration (A8 section 5; implemented by og1-0b-ctl)
    control <out>               the sorter control and its reds (A8 section 5; implemented by og1-0b-ctl)

Exit codes: 0 done; EXIT_REFUSED (3) refused: a gate (`c0`, `map`, `gpu`, `g3`) said no, and `sort` has written a
`sort.json` whose `status` is `refused:<gate>` (reason also on stderr). Any other code is a crash, which
A8 section 11 treats as INSTRUMENT REFUSAL. A refused hand-off carries NaN for the numeric per-file values
it never computed and `g3: null` when G3 never ran, so a reader checks `status` BEFORE any finiteness check.

The pin is two hashes (integrator ruling, board #4848). `pin_c0` covers this script, the lock and PARAMS;
`pin_final` adds `tools/og1_sort_c0.json`, the tracked sidecar holding the values C0 sets (`C0_KEYS`, all
null until the integrator's addendum commit writes them after panel and owner approval). C0 records
`pin_c0`; the control, the bridge and `sort` record `pin_final`. So writing the approved values moves only
`pin_final`, and any script or lock byte change still moves both and re-runs C0. `pin_c0` never reads the
sidecar, so C0 runs whatever state it is in. A sidecar FILE that is malformed (wrong keys, NaN, inf) is a
crash; a well-formed one with a value A8 cannot produce (null, int, bool, off its list) is `refused:c0`.

instrument_guard (A8 D3): no module-scope seeding (seeds are pinned in PARAMS and passed inside
functions), no relative `sys.path`, no module-scope `chdir`; CUDA is touched only inside functions.
The file must `ast.parse` under 3.14t.
"""

import argparse
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

EXIT_REFUSED = 3
HERE = pathlib.Path(__file__).resolve()
LOCK = HERE.with_name("og1_sort.lock")
C0_FILE = HERE.with_name("og1_sort_c0.json")
#: The values C0 measures and the addendum pins: never PARAMS keys, so writing them leaves `pin_c0` alone.
C0_KEYS = ("batch_seconds", "drift_bound_um")

#: ISI threshold of the pinned `isi_violation_fraction` (JHU's criterion, NOT SpikeInterface's ratio).
ISI_THRESHOLD_S = 0.0015

#: The pinned parameters. Every key enters both pins, so changing ANY of them is a pin change (A8
#: section 3: C0, the control and the bridge re-run, then the whole processed prefix).
PARAMS = {
    "sorter": "kilosort4",
    # The KS4 parameters passed to `run_sorter`. Drift correction is OFF: `nblocks=0` is KS4 4.1.7's own
    # switch (kilosort/datashift.py:194 logs "nblocks = 0, skipping drift correction") and
    # `do_correction=False` is the SpikeInterface 0.105.3 wrapper's, which itself sets ops["nblocks"] = 0
    # (sorters/external/kilosort4.py:380). Both are set, so neither layer can turn it back on.
    "kilosort4": {"nblocks": 0, "do_correction": False, "skip_kilosort_preprocessing": False},
    # Every random draw SpikeInterface makes AFTER the sorter (noise levels for motion and SNR, sparsity's
    # main channel, random spikes) takes this seed. Kilosort4's own GPU determinism is not claimed.
    "seed": 20261023,
    # A8 section 5: C0 picks the largest of these whose peak VRAM fits (card - 1 GB); the pick lives in
    # the C0 sidecar, never here.
    "batch_seconds_choices": [4.0, 2.0, 1.0],
    # A8 section 5: the bound is the largest dose of {0, 2.5, 5, 10, 20} (40 only if all up to 20 pass) such
    # that every dose up to it passes, and bound - 2.5 <= 0 is CONTROL FAIL, so these are the only values an
    # approved addendum can write.
    "drift_bound_choices_um": [5.0, 10.0, 20.0, 40.0],
    # Preprocessing for the motion estimate and the analyzer (KS4 filters on its own). 4 kHz keeps the
    # band under Nyquist at 10 kHz, so one value serves both rates.
    "bandpass_hz": [300.0, 4000.0],
    "common_reference": {"reference": "global", "operator": "median"},
    "motion": {"preset": "dredge_fast", "directions": ["x", "y"]},
    "unit_locations": {"method": "monopolar_triangulation"},
    "analyzer": {"sparse": True, "max_spikes_per_unit": 500},
    "quality_metrics": ["snr", "amplitude_cutoff", "presence_ratio"],
}

#: Per-unit arrays of the hand-off (A8 section 4). `spike_samples` is ragged, so the npz stores it
#: concatenated with `spike_counts` as the split.
UNIT_FLOATS = (
    "x_um",
    "y_um",
    "isi_violation_fraction",
    "firing_rate_hz",
    "snr",
    "amplitude_cutoff",
    "presence_ratio",
)
#: Per-file fields of `sort.json`. `peak_vram_mib`, `vram_baseline_mib` and `vram_poll_error`: see
#: `VramMeter`.
FILE_FIELDS = (
    "status",
    "rate_hz",
    "n_samples",
    "motion_peak_um",
    "g3",
    "pin_final",
    "peak_vram_mib",
    "vram_baseline_mib",
    "vram_poll_error",
)


def empty_units():
    return {k: [] for k in ("unit_id", "spike_samples", *UNIT_FLOATS)}


class Refused(Exception):
    """A gate or a pin refused the file: EXIT_REFUSED, never a crash. `gate` names it in `status`."""

    def __init__(self, gate, reason):
        super().__init__(f"{gate}: {reason}")
        self.gate = gate


# ---------------------------------------------------------------------------------- pinned definitions


def isi_violation_fraction(spike_samples, rate):
    """count(diff(spike_samples) < round(0.0015 * rate)) / (n_spikes - 1); NaN when n_spikes < 2.

    `spike_samples` must be sorted ascending: an unsorted train raises ValueError rather than return a
    number computed on negative ISIs (A8 section 4; (c) refuses such a unit on the main-venv side).
    """
    s = np.asarray(spike_samples, dtype=np.int64)
    if s.size < 2:
        return math.nan
    d = np.diff(s)
    if (d < 0).any():
        raise ValueError("spike_samples not sorted ascending")
    return int((d < round(ISI_THRESHOLD_S * rate)).sum()) / (s.size - 1)


def firing_rate_hz(n_spikes, n_samples, rate):
    """n_spikes / (n_samples / rate), in exactly that expression order (VERIFY recomputes it bit-equal)."""
    return n_spikes / (n_samples / rate)


def canonical_json(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _lf_bytes(path):
    return pathlib.Path(path).read_bytes().replace(b"\r\n", b"\n")


def load_c0(path=C0_FILE):
    """The C0 sidecar's values. A malformed sidecar (keys other than exactly `C0_KEYS`) raises ValueError:
    it is written by the integrator's addendum commit only, so a wrong shape is a crash, never a verdict."""
    return _c0_shape(json.loads(pathlib.Path(path).read_text(encoding="utf-8")), path)


def _c0_shape(values, origin):
    if not isinstance(values, dict) or set(values) != set(C0_KEYS):
        raise ValueError(f"{origin}: keys must be exactly {C0_KEYS}")
    return values


def require_c0(c0):
    """Refuses `c0` until the addendum has set every value, and refuses a value A8's rule cannot produce."""
    missing = [k for k in C0_KEYS if c0[k] is None]
    if missing:
        raise Refused(
            "c0", f"{missing} not set yet (the approved C0 addendum writes tools/og1_sort_c0.json)"
        )
    for key, choices in (
        ("batch_seconds", PARAMS["batch_seconds_choices"]),
        ("drift_bound_um", PARAMS["drift_bound_choices_um"]),
    ):
        # `type is float`: a JSON true (== 1.0) or an int must not pass, and one spelling keeps pin_final stable
        if type(c0[key]) is not float or c0[key] not in choices:
            raise Refused("c0", f"{key} {c0[key]!r} is not one of A8's {choices} (as a float)")


# distinct-from: instruments/carried_state_report.py::digest_of -- same canonical-JSON idea, but this
# tool runs in the 3.12 sort venv and must not import src/ (A8 D3), so it cannot reuse it.
def pin_components(params=None, script=HERE, lock=LOCK, c0=None):
    """The sha256 hex digests the pins are made of: this script's bytes, the lock's bytes, the canonical
    JSON of PARAMS, and (only when `c0`, the sidecar's loaded values, is given) the canonical JSON of the
    C0 values. Gate (f) compares each.

    The file bytes are hashed with CRLF normalised to LF (integrator ruling, board #4789): git's autocrlf
    rewrites both files on a Windows checkout, and the pin must not depend on which checkout ran it. The
    sidecar is hashed as canonical JSON, so its formatting does not move `pin_final`.
    """
    components = {
        "script_sha256": hashlib.sha256(_lf_bytes(script)).hexdigest(),
        "lock_sha256": hashlib.sha256(_lf_bytes(lock)).hexdigest(),
        "params_sha256": hashlib.sha256(
            canonical_json(PARAMS if params is None else params).encode("ascii")
        ).hexdigest(),
    }
    if c0 is not None:
        components["c0_sha256"] = hashlib.sha256(canonical_json(c0).encode("ascii")).hexdigest()
    return components


PIN_C0_KEYS = ("script_sha256", "lock_sha256", "params_sha256")
PIN_FINAL_KEYS = (*PIN_C0_KEYS, "c0_sha256")


def _digest(components, keys):
    return hashlib.sha256("".join(components[k] + "\n" for k in keys).encode("ascii")).hexdigest()


def pin_c0(params=None, script=HERE, lock=LOCK):
    """sha256 of the script, lock and params digests (in that order), each followed by a newline. C0
    records it; it never reads the sidecar."""
    return _digest(pin_components(params, script, lock), PIN_C0_KEYS)


def pin_final(params=None, script=HERE, lock=LOCK, c0=None):
    """`pin_c0`'s three digests plus the sidecar's, same format. `c0` is the sidecar's loaded values
    (`load_c0()` when None); `main` passes the values it runs on, so one read is both used and hashed. The
    control, the bridge and `sort` record it."""
    return _digest(
        pin_components(params, script, lock, load_c0() if c0 is None else c0), PIN_FINAL_KEYS
    )


# ------------------------------------------------------------------------------------------- hand-off


def write_handoff(out, units, per_file):
    """Write `sort.npz` + `sort.json` into `out` (A8 section 4).

    `units`: `unit_id` (int64), `spike_samples` (list of int64 arrays, each ascending) and every name in
    UNIT_FLOATS (float64, one per unit). `per_file`: every name in FILE_FIELDS.
    The npz holds the arrays; the json holds the per-file fields and the per-unit floats again, written
    through Python `json` repr so they round-trip exactly (NaN is written as `NaN`).
    """
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    trains = [np.asarray(t, dtype=np.int64) for t in units["spike_samples"]]
    arrays = {
        "unit_id": np.asarray(units["unit_id"], dtype=np.int64),
        "spike_samples": np.concatenate(trains) if trains else np.zeros(0, np.int64),
        "spike_counts": np.asarray([t.size for t in trains], dtype=np.int64),
    }
    for name in UNIT_FLOATS:
        arrays[name] = np.asarray(units[name], dtype=np.float64)
    n = arrays["unit_id"].size
    bad = [k for k, v in arrays.items() if k != "spike_samples" and v.shape != (n,)]
    if bad:
        raise ValueError(f"per-unit arrays not of length {n}: {bad}")
    np.savez(out / "sort.npz", **arrays)
    doc = {k: per_file[k] for k in FILE_FIELDS}
    doc["units"] = {
        "unit_id": arrays["unit_id"].tolist(),
        **{name: arrays[name].tolist() for name in UNIT_FLOATS},
    }
    (out / "sort.json").write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")


def read_handoff(out):
    """(units, per_file): units as `write_handoff` took them (arrays), per_file with its FILE_FIELDS plus
    `units`, the json copy of the per-unit floats."""
    out = pathlib.Path(out)
    with np.load(out / "sort.npz", allow_pickle=False) as z:
        arrays = {k: z[k] for k in z.files}
    counts = arrays.pop("spike_counts")
    flat = arrays.pop("spike_samples")
    units = {
        "spike_samples": np.split(flat, np.cumsum(counts)[:-1]) if counts.size else [],
        **arrays,
    }
    doc = json.loads((out / "sort.json").read_text(encoding="utf-8"))
    per_file = {k: doc[k] for k in FILE_FIELDS}
    per_file["units"] = doc["units"]
    return units, per_file


# ------------------------------------------------------------------- plug-in points (A8 section 5)


def control_g3(recording, probe, pin):
    """G3: the per-file sorter control on THIS file's own electrode map (A8 section 5, bar 6).

    recording: the file's SpikeInterface recording (read only for its map, rate and channel count;
               the control itself is synthetic: GT units `max(100, round(300 x n_channels / 1020))`,
               organoid-shaped bursting trains, 1x noise, no drift, 600 s).
    probe:     (n_channels, 2) float array of electrode positions in um: `recording.get_channel_locations()`,
               which SpikeInterface 0.105.3 builds from the electrodes table's `rel_x`/`rel_y` ONLY
               (`extractors/nwbextractors.py:885-891`); `sort` refuses `refused:map` without them.
    pin:       {"params": PARAMS, "c0": the sidecar's values, "pin_c0": str, "pin_final": str}.
    A G3 arm sorts with `run_kilosort4` and the pinned PARAMS, never its own KS4 call, so G3 controls the
    instrument `sort` runs (see `run_kilosort4` for the save-first rule; G3 saves into a `tempfile` dir of
    its own, since `sort` passes it no folder).
    Returns a JSON-safe dict with at least `{"pass": bool, "bars": {...}, "reason": str}`; bars 1-5 are
    evaluated (3b excluded). `sort` writes it into sort.json as `g3` and refuses the file when
    `pass` is false (gate (h) re-checks it on the main-venv side). `sort` has already run `require_c0`.
    """
    raise NotImplementedError("control_g3 is og1-0b-ctl's (A8 section 5)")


def run_c0(out, pin):
    """C0 synthetic calibration (A8 section 5): batch_size rule, drift dose series and its bound, the
    estimator-recovery check, the rate-matched 17.5-35 um close pairs, the margins (R2 >= 6, R5 >= 3x)
    and the presence-ratio trigger. Writes its measurements under `out` and returns them as a JSON-safe
    dict with at least `{"pass": bool, "batch_seconds": float | None, "drift_bound_um": float | None,
    "vram_poll_error": str | None}`. It measures values but chooses none: the rules are A8's.

    It records `pin["pin_c0"]`; for `c0` the `pin` dict carries only `params` and `pin_c0`, because the
    sidecar is what C0 produces. It must measure the instrument `sort` runs: drift through `preprocess` +
    `motion_peak_um` (the estimator gate (j) compares against), sorting through
    `run_kilosort4(recording, folder, PARAMS, <candidate batch_seconds>)` per batch arm (save-first rule in
    `run_kilosort4`), and peak VRAM for the batch_size rule through `VramMeter`, the meter `sort` records,
    with its `poll_error`: a non-null one makes that peak a lower bound, so it cannot clear a batch."""
    raise NotImplementedError("run_c0 is og1-0b-ctl's (A8 section 5)")


def run_control(out, pin):
    """The sorter control (A8 section 5): G1/G2 (and G3 through `control_g3`), bars 1-6 with
    `exhaustive_gt=True`, reds R1-R6 plus (j)'s 2x-bound red, anti-vacuity, and the Tridesclous2
    cross-check. Returns the JSON-safe dict written to `tools/og1_sort_control.json` (per-arm metrics,
    every red's outcome, `pin_final`, peak VRAM and its `vram_poll_error`), with at least
    `{"pass": bool, "pin_final": str}`.
    It refuses through `require_c0(pin["c0"])` first, as `sort` does. Arms sort through `run_kilosort4`
    with `pin["c0"]["batch_seconds"]` and measure through `unit_table` and `motion_peak_um`, with peak VRAM
    from `VramMeter` (save-first rule in `run_kilosort4`)."""
    raise NotImplementedError("run_control is og1-0b-ctl's (A8 section 5)")


# ----------------------------------------------------------------------------------------------- sort


def batch_samples(batch_seconds, rate):
    """KS4 `batch_size` in samples."""
    return int(round(batch_seconds * rate))


def read_nwb(raw):
    """The file's single ElectricalSeries as a SpikeInterface recording (hdf5plugin registers filters)."""
    import hdf5plugin  # noqa: F401
    import spikeinterface.extractors as se

    return se.read_nwb_recording(str(raw))


def preprocess(recording, params):
    """Bandpass + common reference: the recording the motion estimate and the analyzer see."""
    import spikeinterface.preprocessing as spre

    lo, hi = params["bandpass_hz"]
    rec = spre.bandpass_filter(recording, freq_min=lo, freq_max=hi)
    return spre.common_reference(rec, **params["common_reference"])


def run_kilosort4(recording, folder, params, batch_seconds):
    """Kilosort4 through `run_sorter` with the pinned params; returns the sorting.

    `recording` must be serializable: `run_sorter` refuses an in-memory one (measured, board #4799), so a
    synthetic recording is `.save(format="binary")`d into a folder first. A file-backed NWB needs nothing."""
    import spikeinterface.sorters as ss

    ks = dict(
        params["kilosort4"],
        batch_size=batch_samples(batch_seconds, recording.get_sampling_frequency()),
    )
    return ss.run_sorter(
        params["sorter"],
        recording,
        folder=str(folder),
        remove_existing_folder=True,
        verbose=False,
        **ks,
    )


def motion_peak_um(recording, folder, params):
    """Peak |displacement| in um over SpikeInterface's motion estimate in x and in y (A8 (j)).

    `compute_motion` (preset pinned; it runs peak detection, localisation and `estimate_motion`) once per
    direction. A NaN anywhere makes the peak NaN: a non-finite per-file value is never masked into a pass.
    `compute_motion` takes no seed for its noise estimate, so the pinned seed goes in through
    SpikeInterface's own per-recording cache: `get_noise_levels` stores `noise_level_mad_raw`, and
    `compute_motion` reads that property back (`preprocessing/motion.py:361`, `core/recording_tools.py:546`).
    """
    import spikeinterface as si
    import spikeinterface.preprocessing as spre

    si.get_noise_levels(
        recording, return_in_uV=False, random_slices_kwargs={"seed": params["seed"]}
    )
    peaks = []
    for d in params["motion"]["directions"]:
        motion = spre.compute_motion(
            recording,
            preset=params["motion"]["preset"],
            folder=str(pathlib.Path(folder) / d),
            overwrite=True,
            estimate_motion_kwargs={"direction": d},
        )
        peaks += [np.max(np.abs(disp)) for disp in motion.displacement]
    return float(np.max(peaks))


def unit_table(sorting, recording, folder, params, n_samples, rate):
    """Per-unit hand-off columns: ascending trains, pinned ISI/FR, SI metrics and locations."""
    import spikeinterface as si

    a, seed = params["analyzer"], params["seed"]
    analyzer = si.create_sorting_analyzer(
        sorting,
        recording,
        format="binary_folder",
        folder=str(folder),
        sparse=a["sparse"],
        overwrite=True,
        seed=seed,
    )
    analyzer.compute("random_spikes", max_spikes_per_unit=a["max_spikes_per_unit"], seed=seed)
    analyzer.compute("noise_levels", random_slices_kwargs={"seed": seed})
    # amplitude_scalings: amplitude_cutoff's non-deprecated input (SI 0.105.3 warns that its
    # spike_amplitudes fallback goes in 0.106.0).
    analyzer.compute(["waveforms", "templates", "spike_amplitudes", "amplitude_scalings"])
    analyzer.compute("unit_locations", method=params["unit_locations"]["method"])
    # A copy: SpikeInterface removes metrics with missing inputs from the list it is given, in place.
    analyzer.compute("quality_metrics", metric_names=list(params["quality_metrics"]))
    qm = analyzer.get_extension("quality_metrics").get_data()
    loc = analyzer.get_extension("unit_locations").get_data()
    units = empty_units()
    for i, uid in enumerate(sorting.unit_ids):
        train = np.sort(
            np.asarray(sorting.get_unit_spike_train(uid), dtype=np.int64), kind="stable"
        )
        units["unit_id"].append(int(uid))
        units["spike_samples"].append(train)
        units["x_um"].append(float(loc[i, 0]))
        units["y_um"].append(float(loc[i, 1]))
        units["isi_violation_fraction"].append(isi_violation_fraction(train, rate))
        units["firing_rate_hz"].append(firing_rate_hz(train.size, n_samples, rate))
        for k in params["quality_metrics"]:
            units[k].append(float(qm.loc[uid, k]))
    return units


def channel_map(recording):
    """(n_channels, 2) electrode positions in um, from the electrodes table's `rel_x`/`rel_y` (the only
    columns SpikeInterface 0.105.3 builds a probe from). Refuses `map` with no probe, or with `rel_z`:
    SpikeInterface would silently drop z, and A8 maps are 2-D."""
    if not recording.has_probe():
        raise Refused("map", "no rel_x/rel_y electrode positions in the electrodes table")
    if recording.has_3d_probe():
        raise Refused("map", "rel_z present: a 3-D electrode map")
    return np.asarray(recording.get_channel_locations(), dtype=float)


def cuda_ready():
    """`is_available` asks the driver for a device count; it opens no context."""
    import torch

    return torch.cuda.is_available()


def refuse(out, per_file, refusal):
    per_file["status"] = f"refused:{refusal.gate}"
    write_handoff(out, empty_units(), per_file)
    raise refusal


def _device_used_mib():
    """`mem_get_info` initialises CUDA first, so the reading includes this process's context."""
    import torch

    free, total = torch.cuda.mem_get_info()
    return (total - free) / 2**20


class VramMeter:
    """Device-wide VRAM in MiB over a `with` block: `baseline` is the device's used memory at entry, right
    after CUDA init (other processes and this one's context included); `peak` is the largest used memory
    polled every `interval_s` during the block and once at a clean exit. `poll_error` is None, or the
    error that stopped the poller: then `peak` is a lower bound.

    Polled device-wide (`torch.cuda.mem_get_info`), never torch's peak counters: Kilosort 4.1.7 calls
    `torch.cuda.reset_peak_memory_stats()` after each stage (`kilosort/utils.py:266`), and those counters
    also miss the CUDA context and non-torch allocations. The venv has no NVML.
    ponytail: a spike shorter than `interval_s` between two polls is missed; a callback hook on the
    allocator is the upgrade if C0's batch rule ever sits within one poll's growth of the limit.
    `used` replaces the device reading (self-check only).
    """

    def __init__(self, interval_s=0.1, used=None):
        self.interval_s, self._read = interval_s, used or _device_used_mib

    def _poll(self):
        while not self._stop.wait(self.interval_s):
            try:
                self.peak = max(self.peak, self._read())
            except Exception as e:  # recorded, never raised from a daemon thread
                self.poll_error = f"{type(e).__name__}: {e}"
                return

    def __enter__(self):
        import threading

        self.baseline = self.peak = self._read()
        self.poll_error = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._poll, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        self._stop.set()
        self._thread.join()
        if exc_type is None:  # after a sticky CUDA error this read would replace the real crash
            self.peak = max(self.peak, self._read())
        return False


def clear_handoff(out):
    """Remove an earlier hand-off from `out`, so a crash never leaves a stale verdict behind."""
    for name in ("sort.json", "sort.npz"):
        (pathlib.Path(out) / name).unlink(missing_ok=True)


def sort_file(raw, out, pin):
    """A8 section 4 COMPUTE for one raw NWB file; writes the hand-off into `out`.

    The earlier hand-off is cleared first. `c0` refuses before the raw file is opened (A8 section 5: no raw
    byte before the C0 addendum), `map` before any CUDA call, then `gpu` when torch sees no device (a
    clean refusal, not a crash). A refusal writes `status: refused:<gate>` with the per-file values known so
    far (see the module docstring) and no units, then raises Refused.
    """
    params = pin["params"]
    out = pathlib.Path(out)
    clear_handoff(out)
    per_file = {
        "status": "sorted",
        "rate_hz": math.nan,
        "n_samples": math.nan,
        "motion_peak_um": math.nan,
        "g3": None,
        "pin_final": pin["pin_final"],
        "peak_vram_mib": math.nan,
        "vram_baseline_mib": math.nan,
        "vram_poll_error": None,
    }
    try:
        require_c0(pin["c0"])
        recording = read_nwb(raw)
        rate = per_file["rate_hz"] = float(recording.get_sampling_frequency())
        per_file["n_samples"] = int(recording.get_num_samples())
        locs = channel_map(recording)
        if not cuda_ready():
            raise Refused("gpu", "torch sees no CUDA device")
    except Refused as e:
        refuse(out, per_file, e)
    with VramMeter() as vram:
        per_file["g3"] = control_g3(recording, locs, pin)
        if per_file["g3"]["pass"]:
            sorting = run_kilosort4(recording, out / "ks4", params, pin["c0"]["batch_seconds"])
            pre = preprocess(recording, params)
            per_file["motion_peak_um"] = motion_peak_um(pre, out / "motion", params)
            units = unit_table(sorting, pre, out / "analyzer", params, per_file["n_samples"], rate)
    per_file["vram_baseline_mib"], per_file["peak_vram_mib"] = vram.baseline, vram.peak
    per_file["vram_poll_error"] = vram.poll_error
    if not per_file["g3"]["pass"]:
        refuse(out, per_file, Refused("g3", per_file["g3"].get("reason", "")))
    write_handoff(out, units, per_file)
    return per_file


# ----------------------------------------------------------------------------------------- self-check


def self_check():
    """CPU only, no GPU, no data. Each block constructs its red. The blocks below import neither
    SpikeInterface nor torch; og1-0b-ctl's CPU dry runs (brief, og1-0b-ctl item 3) may."""
    import contextlib
    import io
    import tempfile
    import time

    if not __debug__:
        raise SystemExit(
            "og1_sort self-check needs asserts: do not run it under -O / PYTHONOPTIMIZE"
        )

    def raises(exc, fn, *args):
        try:
            fn(*args)
        except exc as e:
            return e
        raise AssertionError(f"{getattr(fn, '__name__', fn)}{args} did not raise {exc.__name__}")

    raises(AssertionError, raises, ValueError, lambda: None)

    def same(a, b):
        return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)  # NaN-equal

    @contextlib.contextmanager
    def planted(name, fake):
        real = globals()[name]
        globals()[name] = fake
        try:
            with contextlib.redirect_stderr(io.StringIO()):
                yield
        finally:
            globals()[name] = real

    def raising(exc):
        def fake(*args):
            raise exc

        return fake

    p = build_parser()
    for argv, cmd in (
        (["self-check"], "self-check"),
        (["sort", "a.nwb", "o"], "sort"),
        (["c0", "o"], "c0"),
        (["control", "o"], "control"),
    ):
        assert p.parse_args(argv).cmd == cmd, argv
    with contextlib.redirect_stderr(io.StringIO()):
        raises(SystemExit, p.parse_args, ["sort", "a.nwb"])

    # Every pin red is built from explicit sidecar values, never the live file: the addendum will write one
    # of A8's values, and a self-check that then went red would force a script edit, so a C0 re-run.
    c0_set = {"batch_seconds": 2.0, "drift_bound_um": 10.0}
    null_c0 = dict.fromkeys(C0_KEYS)
    h0, hf = pin_c0(), pin_final(c0=null_c0)
    hf_set = pin_final(c0=c0_set)
    assert len(h0) == len(hf) == 64 and len({h0, hf, hf_set}) == 3
    assert (h0, hf) == (pin_c0(), pin_final(c0=dict(null_c0))), "a pin is not stable"
    changed = json.loads(json.dumps(PARAMS))
    changed["kilosort4"]["nblocks"] = 1
    assert pin_c0(changed) != h0 and pin_final(changed, c0=null_c0) != hf, (
        "a PARAMS edit did not move both pins"
    )
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t)
        alt = t / "lock"
        alt.write_bytes(LOCK.read_bytes() + b"\n")
        assert pin_c0(lock=alt) != h0 and pin_final(lock=alt, c0=null_c0) != hf, (
            "a lock edit did not move both"
        )
        crlf = t / "og1_sort.py"
        crlf.write_bytes(_lf_bytes(HERE).replace(b"\n", b"\r\n"))
        assert (pin_c0(script=crlf), pin_final(script=crlf, c0=null_c0)) == (h0, hf), (
            "CRLF moved a pin"
        )
        crlf_lock = t / "lock_crlf"
        crlf_lock.write_bytes(_lf_bytes(LOCK).replace(b"\n", b"\r\n"))
        assert (pin_c0(lock=crlf_lock), pin_final(lock=crlf_lock, c0=null_c0)) == (h0, hf), (
            "CRLF lock moved a pin"
        )
        edited = t / "edited.py"
        edited.write_bytes(_lf_bytes(HERE) + b"#")
        assert pin_c0(script=edited) != h0 and pin_final(script=edited, c0=null_c0) != hf, (
            "a script edit did not move both"
        )
        c, ce = pin_components(c0=null_c0), pin_components(script=edited, c0=null_c0)
        assert c["script_sha256"] != ce["script_sha256"]
        rest = [k for k in PIN_FINAL_KEYS if k != "script_sha256"]
        assert [c[k] for k in rest] == [ce[k] for k in rest]
        c3 = ("script_sha256", "lock_sha256", "params_sha256")
        assert h0 == hashlib.sha256("".join(c[k] + "\n" for k in c3).encode("ascii")).hexdigest()
        set_file = t / "c0.json"
        set_file.write_text(json.dumps(c0_set))
        assert pin_final(c0=load_c0(set_file)) == hf_set, "the file and its values hash differently"
        reformatted = t / "c0_fmt.json"
        reformatted.write_text(json.dumps(dict(reversed(c0_set.items())), indent=4))
        assert pin_final(c0=load_c0(reformatted)) == hf_set, "sidecar formatting moved pin_final"
        with planted("load_c0", lambda path=None: c0_set):
            assert pin_c0() == h0 and pin_final() == hf_set, "a sidecar edit moved pin_c0"
        with planted("load_c0", raising(ValueError("unreadable sidecar"))):
            assert pin_c0() == h0, "pin_c0 read the sidecar"
        with planted("C0_FILE", t / "missing.json"):
            assert pin_c0() == h0, "pin_c0 read the sidecar file"
        for bad in ({"batch_seconds": None}, {**null_c0, "extra": 1}, [None, None]):
            (t / "bad.json").write_text(json.dumps(bad))
            raises(ValueError, load_c0, t / "bad.json")
        (t / "nan.json").write_text('{"batch_seconds": NaN, "drift_bound_um": 10.0}')
        raises(ValueError, pin_final, None, HERE, LOCK, load_c0(t / "nan.json"))
    reordered = {k: PARAMS[k] for k in reversed(PARAMS)}
    reordered["kilosort4"] = {k: PARAMS["kilosort4"][k] for k in reversed(PARAMS["kilosort4"])}
    assert pin_c0(reordered) == h0, "key order moved the pin"
    raises(ValueError, pin_c0, dict(PARAMS, seed=math.nan))
    assert not set(C0_KEYS) & set(PARAMS), (
        "a C0-set key is in PARAMS, so writing it would move pin_c0"
    )
    require_c0(c0_set)
    for bad in (
        dict.fromkeys(C0_KEYS),
        dict(c0_set, drift_bound_um=None),
        dict(c0_set, batch_seconds=3.0),
        dict(c0_set, batch_seconds=2),
        dict(c0_set, batch_seconds=True),
        dict(c0_set, drift_bound_um=2.5),
        dict(c0_set, drift_bound_um=0.0),
        dict(c0_set, drift_bound_um="10"),
        dict(c0_set, drift_bound_um=math.inf),
        dict(c0_set, drift_bound_um=math.nan),
    ):
        assert raises(Refused, require_c0, bad).gate == "c0", bad
    assert set(PARAMS["quality_metrics"]) <= set(UNIT_FLOATS), "a pinned metric has no column"

    rate = 10_000.0  # threshold round(15.0) = 15 samples
    assert math.isnan(isi_violation_fraction([], rate))
    assert math.isnan(isi_violation_fraction([7], rate))
    assert isi_violation_fraction([0, 14], rate) == 1.0
    assert isi_violation_fraction([0, 15], rate) == 0.0
    assert isi_violation_fraction([0, 3, 100, 110, 1000], rate) == 0.5
    assert isi_violation_fraction(np.array([0, 15], np.int64), 20_000.0) == 1.0  # 30-sample bar
    assert isi_violation_fraction([0, 0, 40], rate) == 0.5  # a same-sample duplicate is a violation
    raises(ValueError, isi_violation_fraction, [10, 5, 40], rate)
    assert firing_rate_hz(0, 6_000_000, rate) == 0.0
    assert firing_rate_hz(1, 6_000_000, rate) == 1 / 600.0
    assert firing_rate_hz(3, 5, 7.0) == 3 / (5 / 7.0)

    units = {
        "unit_id": [3, 8, 11],
        "spike_samples": [
            np.array([1, 20, 300], np.int64),
            np.array([5], np.int64),
            np.zeros(0, np.int64),
        ],
        "x_um": [0.1, 17.5, 1e-17],
        "y_um": [2.0 / 3.0, 35.0, 1234.5678901234567],
        "isi_violation_fraction": [0.0, math.nan, math.nan],
        "firing_rate_hz": [
            firing_rate_hz(3, 6_000_001, rate),
            firing_rate_hz(1, 6_000_001, rate),
            0.0,
        ],
        "snr": [5.1, 3.0, math.nan],
        "amplitude_cutoff": [0.01, 0.2, math.nan],
        "presence_ratio": [1.0, 0.1, 0.0],
    }
    per_file = {
        "status": "sorted",
        "rate_hz": rate,
        "n_samples": 6_000_001,
        "motion_peak_um": 1.25,
        "g3": {"pass": True, "bars": {}, "reason": ""},
        "pin_final": hf,
        "peak_vram_mib": 812.5,
        "vram_baseline_mib": 1525.0,
        "vram_poll_error": None,
    }
    with tempfile.TemporaryDirectory() as t:
        write_handoff(t, units, per_file)
        got, got_file = read_handoff(t)
        with np.load(pathlib.Path(t) / "sort.npz", allow_pickle=False) as z:
            tampered = {k: z[k] for k in z.files}
        tampered["spike_counts"] = tampered["spike_counts"] + np.array([-1, 1, 0])
        np.savez(pathlib.Path(t) / "sort.npz", **tampered)
        bent, _ = read_handoff(t)
        assert not np.array_equal(bent["spike_samples"][0], units["spike_samples"][0])
    assert got["unit_id"].tolist() == units["unit_id"]
    assert len(got["spike_samples"]) == 3
    for a, b in zip(got["spike_samples"], units["spike_samples"], strict=True):
        assert a.dtype == np.int64 and np.array_equal(a, b)
    for name in UNIT_FLOATS:
        want = np.asarray(units[name], dtype=np.float64)
        assert np.array_equal(got[name], want, equal_nan=True), name
        assert np.array_equal(np.asarray(got_file["units"][name]), want, equal_nan=True), name
    assert same({k: got_file[k] for k in FILE_FIELDS}, per_file)
    with tempfile.TemporaryDirectory() as t:
        write_handoff(t, empty_units(), per_file)
        got, _ = read_handoff(t)
        assert got["unit_id"].size == 0 and got["spike_samples"] == []
    for bad in (dict(units, snr=[1.0]), dict(units, spike_samples=units["spike_samples"][:2])):
        with tempfile.TemporaryDirectory() as t:
            raises(ValueError, write_handoff, t, bad, per_file)

    refused = dict(
        per_file, motion_peak_um=math.nan, g3={"pass": False, "bars": {}, "reason": "b1"}
    )
    with tempfile.TemporaryDirectory() as t:
        assert raises(Refused, refuse, t, refused, Refused("g3", "b1")).gate == "g3"
        got, got_file = read_handoff(t)
    assert got_file["status"] == "refused:g3" and got["unit_id"].size == 0
    assert same({k: got_file[k] for k in FILE_FIELDS}, refused), (
        "refused per-file did not round-trip"
    )

    class Stub:
        def __init__(self, probe=True, z=False):
            self.probe, self.z = probe, z

        def has_probe(self):
            return self.probe

        def has_3d_probe(self):
            return self.z

        def get_channel_locations(self):
            return [[0, 0], [17.5, 0]]

        def get_sampling_frequency(self):
            return rate

        def get_num_samples(self):
            return 600_000

    assert channel_map(Stub()).tolist() == [[0.0, 0.0], [17.5, 0.0]]
    assert raises(Refused, channel_map, Stub(probe=False)).gate == "map"
    assert raises(Refused, channel_map, Stub(z=True)).gate == "map"
    assert batch_samples(2.0, rate) == 20_000

    readings = iter([100.0, 900.0, 4000.0, 250.0, 300.0])
    with VramMeter(interval_s=0.001, used=lambda: next(readings, 300.0)) as vram:
        deadline = time.monotonic() + 5.0
        while vram.peak < 4000.0 and time.monotonic() < deadline:
            time.sleep(0.001)
    assert vram.baseline == 100.0 and vram.peak == 4000.0, (vram.baseline, vram.peak)
    readings = iter([100.0, 700.0])
    with VramMeter(interval_s=3600.0, used=lambda: next(readings)) as vram:
        pass
    assert (vram.baseline, vram.peak) == (100.0, 700.0), "the exit read was skipped"
    assert vram.poll_error is None
    calls = iter([100.0, RuntimeError("driver gone")])

    def flaky():
        value = next(calls, 150.0)
        if isinstance(value, Exception):
            raise value
        return value

    with VramMeter(interval_s=0.001, used=flaky) as vram:
        deadline = time.monotonic() + 5.0
        while vram.poll_error is None and time.monotonic() < deadline:
            time.sleep(0.001)
    assert vram.poll_error == "RuntimeError: driver gone", vram.poll_error

    with (
        planted("sort_file", raising(Refused("c0", "planted"))),
        planted("clear_handoff", lambda out: None),
    ):
        assert main(["sort", "a.nwb", "o"]) == EXIT_REFUSED
    with (
        planted("sort_file", raising(RuntimeError("planted crash"))),
        planted("clear_handoff", lambda out: None),
    ):
        raises(RuntimeError, main, ["sort", "a.nwb", "o"])

    seen, reads = {}, []

    def capture(name):
        def fake(*args):
            seen[name] = args[-1]
            return {"status": "planted"}

        return fake

    def counted(path=None):
        reads.append(path)
        return c0_set

    with (
        planted("load_c0", counted),
        planted("sort_file", capture("sort")),
        planted("run_control", capture("control")),
        planted("clear_handoff", lambda out: None),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        assert main(["sort", "a.nwb", "o"]) == 0 and main(["control", "o"]) == 0
    assert len(reads) == 2, f"{len(reads)} sidecar reads for two runs"
    for name in ("sort", "control"):
        got_pin = seen[name]
        assert set(got_pin) == {"params", "c0", "pin_c0", "pin_final"}, (name, set(got_pin))
        assert got_pin["c0"] is c0_set and got_pin["pin_c0"] == h0, name
        assert got_pin["pin_final"] == hf_set, (
            f"{name}: pin_final is not over the values it runs on"
        )
    with (
        planted("load_c0", raising(AssertionError("c0 read the sidecar"))),
        planted("run_c0", capture("c0")),
        contextlib.redirect_stdout(io.StringIO()),
    ):
        assert main(["c0", "o"]) == 0
    assert set(seen["c0"]) == {"params", "pin_c0"} and seen["c0"]["pin_c0"] == h0, set(seen["c0"])
    with tempfile.TemporaryDirectory() as t:
        (pathlib.Path(t) / "sort.json").write_text("stale")
        with planted("load_c0", raising(ValueError("malformed sidecar"))):
            raises(ValueError, main, ["sort", "a.nwb", t])
        assert not (pathlib.Path(t) / "sort.json").exists(), "a bad sidecar left a stale hand-off"

    pin = {"params": PARAMS, "c0": c0_set, "pin_c0": h0, "pin_final": hf}
    with tempfile.TemporaryDirectory() as t:
        out = pathlib.Path(t)
        (out / "sort.json").write_text("stale")
        (out / "sort.npz").write_bytes(b"stale")
        with planted("read_nwb", raising(RuntimeError("unreadable"))):
            raises(RuntimeError, sort_file, "a.nwb", out, pin)
        assert not (out / "sort.json").exists() and not (out / "sort.npz").exists(), (
            "stale hand-off"
        )
        reached = AssertionError("reached CUDA or G3")
        for opener, c0, gate in (
            (raising(AssertionError("opened the raw file")), null_c0, "c0"),
            (lambda raw: Stub(z=True), c0_set, "map"),
            (lambda raw: Stub(), c0_set, "gpu"),
        ):
            with (
                planted("read_nwb", opener),
                planted("cuda_ready", lambda: False),
                planted("VramMeter", raising(reached)),
                planted("control_g3", raising(reached)),
            ):
                e = raises(Refused, sort_file, "a.nwb", out, dict(pin, c0=c0))
            got, got_file = read_handoff(out)
            assert e.gate == gate and got_file["status"] == f"refused:{gate}", got_file["status"]
            assert math.isnan(got_file["rate_hz"]) == (gate == "c0"), got_file["rate_hz"]
            assert got_file["g3"] is None and got["unit_id"].size == 0
            assert got_file["pin_final"] == hf and got_file["vram_poll_error"] is None
            assert all(math.isnan(got_file[k]) for k in ("peak_vram_mib", "vram_baseline_mib"))


# ----------------------------------------------------------------------------------------------- main


def build_parser():
    p = argparse.ArgumentParser(prog="og1_sort", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("self-check", help="CPU only: every pinned definition and gate, with its red")
    s = sub.add_parser("sort", help="sort one raw NWB file into <out>/sort.npz + sort.json")
    s.add_argument("raw", type=pathlib.Path)
    s.add_argument("out", type=pathlib.Path)
    for name in ("c0", "control"):
        c = sub.add_parser(name, help=f"A8 section 5 {name} (og1-0b-ctl)")
        c.add_argument("out", type=pathlib.Path)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "self-check":
        self_check()
        print(f"og1_sort self-check: green; pin_c0 {pin_c0()}; pin_final {pin_final()}")
        return 0
    if args.cmd == "sort":
        clear_handoff(args.out)
    pin = {"params": PARAMS, "pin_c0": pin_c0()}
    if args.cmd != "c0":
        pin["c0"] = load_c0()
        pin["pin_final"] = pin_final(c0=pin["c0"])
    try:
        if args.cmd == "sort":
            result = sort_file(args.raw, args.out, pin)
        elif args.cmd == "c0":
            result = run_c0(args.out, pin)
        else:
            result = run_control(args.out, pin)
    except Refused as e:
        print(f"og1_sort {args.cmd}: REFUSED: {e}", file=sys.stderr)
        return EXIT_REFUSED
    print(
        json.dumps(
            {
                "cmd": args.cmd,
                "pin_c0": pin["pin_c0"],
                "pin_final": pin.get("pin_final"),
                "status": result.get("status", result.get("pass")),
            },
            default=str,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
