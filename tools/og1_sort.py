"""og1_sort -- the ONE sorter script of OG1 Stage 0b (A8, `specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`).

It runs ONLY in the sort venv named by `OG1_SORT_VENV` (CPython 3.12; A8 D2), as a subprocess of
`organoid_ingest`'s sorted path. Nothing under `src/` and no test imports it: the 3.14t side HASHES it
(A8 D3, gate (f)). So the heavy imports (spikeinterface, kilosort, torch, h5py) live inside functions,
and the module itself imports only the stdlib and numpy.

Subcommands (A8 section 4 and 5):

    self-check                  CPU only, no GPU, no data: every pinned definition and gate, with its red
    sort <raw.nwb> <out>        COMPUTE half of one file: pin + map gates -> G3 -> Kilosort4 -> motion
                                -> metrics -> hand-off
    c0 <out>                    C0 synthetic calibration (A8 section 5; implemented by og1-0b-ctl)
    control <out>               the sorter control and its reds (A8 section 5; implemented by og1-0b-ctl)

Exit codes: 0 done; EXIT_REFUSED (3) refused: a gate or a pin said no, and `sort` has written a
`sort.json` whose `status` is `refused:<gate>` (reason also on stderr). Any other code is a crash, which
A8 section 11 treats as INSTRUMENT REFUSAL. A refused hand-off carries NaN for the numeric per-file values
it never computed and `g3: null` when G3 never ran, so a reader checks `status` BEFORE any finiteness check.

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

#: ISI threshold of the pinned `isi_violation_fraction` (JHU's criterion, NOT SpikeInterface's ratio).
ISI_THRESHOLD_S = 0.0015

#: The pinned parameters. Every key enters `pin_hash()`, so changing ANY of them is a pin change (A8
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
    # A8 section 5: the largest of {4, 2, 1} s whose peak VRAM fits (card - 1 GB). C0 MEASURES it; None
    # until the C0 addendum is approved, and `sort` refuses while it is None.
    "batch_seconds": None,
    "batch_seconds_choices": [4.0, 2.0, 1.0],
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
#: Per-file fields of `sort.json`. `peak_vram_mib` and `vram_baseline_mib`: see `VramMeter`.
FILE_FIELDS = (
    "status",
    "rate_hz",
    "n_samples",
    "motion_peak_um",
    "g3",
    "pin_hash",
    "peak_vram_mib",
    "vram_baseline_mib",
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
    """Canonical JSON text: sorted keys, no NaN, compact separators."""
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _lf_bytes(path):
    return pathlib.Path(path).read_bytes().replace(b"\r\n", b"\n")


# distinct-from: instruments/carried_state_report.py::digest_of -- same canonical-JSON idea, but this
# tool runs in the 3.12 sort venv and must not import src/ (A8 D3), so it cannot reuse it.
def pin_components(params=None, script=HERE, lock=LOCK):
    """The three sha256 hex digests the pin is made of: this script's bytes, the lock's bytes, and the
    canonical JSON of the params. Gate (f) compares each one separately.

    The file bytes are hashed with CRLF normalised to LF (integrator ruling, board #4789): git's autocrlf
    rewrites both files on a Windows checkout, and the pin must not depend on which checkout ran it.
    """
    return {
        "script_sha256": hashlib.sha256(_lf_bytes(script)).hexdigest(),
        "lock_sha256": hashlib.sha256(_lf_bytes(lock)).hexdigest(),
        "params_sha256": hashlib.sha256(
            canonical_json(PARAMS if params is None else params).encode("ascii")
        ).hexdigest(),
    }


def pin_hash(params=None, script=HERE, lock=LOCK):
    """sha256 over the script, the lock and the canonical-JSON params: sha256 of the three component
    digests (script, lock, params), each followed by a newline."""
    c = pin_components(params, script, lock)
    text = "".join(c[k] + "\n" for k in ("script_sha256", "lock_sha256", "params_sha256"))
    return hashlib.sha256(text.encode("ascii")).hexdigest()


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
    `units`, the json copy of the per-unit floats. The npz is loaded with allow_pickle=False."""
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


# ------------------------------------------------------------------- plug-in points for og1-0b-ctl


def control_g3(recording, probe, pin):
    """G3: the per-file sorter control on THIS file's own electrode map (A8 section 5, bar 6).

    recording: the file's SpikeInterface recording (read only for its map, rate and channel count;
               the control itself is synthetic: GT units `max(100, round(300 x n_channels / 1020))`,
               organoid-shaped bursting trains, 1x noise, no drift, 600 s).
    probe:     (n_channels, 2) float array of electrode positions in um: `recording.get_channel_locations()`,
               which SpikeInterface 0.105.3 builds from the electrodes table's `rel_x`/`rel_y` ONLY
               (`extractors/nwbextractors.py:885-891`); `sort` refuses `refused:map` without them.
    pin:       {"params": PARAMS, "pin_hash": str}.
    A G3 arm sorts with `run_kilosort4` and the pinned PARAMS, never its own KS4 call, so G3 controls the
    instrument `sort` runs (see `run_kilosort4` for the save-first rule; G3 saves into a `tempfile` dir of
    its own, since `sort` passes it no folder).
    Returns a JSON-safe dict with at least `{"pass": bool, "bars": {...}, "reason": str}`; bars 1-5 are
    evaluated (3b excluded). `sort` writes it into sort.json as `g3` and refuses the file when
    `pass` is false (gate (h) re-checks it on the main-venv side).
    """
    raise NotImplementedError("control_g3 is og1-0b-ctl's (A8 section 5)")


def run_c0(out, pin):
    """C0 synthetic calibration (A8 section 5): batch_size rule, drift dose series and its bound, the
    estimator-recovery check, the rate-matched 17.5-35 um close pairs, the margins (R2 >= 6, R5 >= 3x)
    and the presence-ratio trigger. Writes its measurements under `out` and returns them as a JSON-safe
    dict with at least `{"pass": bool, "batch_seconds": float | None, "drift_bound_um": float | None}`.
    It measures values but chooses none: the rules are A8's.

    It must measure the instrument `sort` runs: drift through `preprocess` + `motion_peak_um` (the
    estimator gate (j) compares against), sorting through `run_kilosort4` with
    `dict(PARAMS, batch_seconds=<candidate>)` per batch arm (the shipped PARAMS refuse until C0 is
    approved; save-first rule in `run_kilosort4`), and peak VRAM for the batch_size rule through
    `VramMeter`, the meter `sort` records."""
    raise NotImplementedError("run_c0 is og1-0b-ctl's (A8 section 5)")


def run_control(out, pin):
    """The sorter control (A8 section 5): G1/G2 (and G3 through `control_g3`), bars 1-6 with
    `exhaustive_gt=True`, reds R1-R6 plus (j)'s 2x-bound red, anti-vacuity, and the Tridesclous2
    cross-check. Returns the JSON-safe dict written to `tools/og1_sort_control.json` (per-arm metrics,
    every red's outcome, the pin hash and peak VRAM), with at least `{"pass": bool, "pin_hash": str}`.
    Arms sort through `run_kilosort4` and measure through `unit_table` and `motion_peak_um`, with peak VRAM
    from `VramMeter` (save-first rule in `run_kilosort4`)."""
    raise NotImplementedError("run_control is og1-0b-ctl's (A8 section 5)")


# ----------------------------------------------------------------------------------------------- sort


def batch_samples(params, rate):
    """KS4 `batch_size` in samples from the pinned seconds; refuses until C0 has pinned it."""
    if params["batch_seconds"] is None:
        raise Refused("pin", "batch_seconds is not pinned yet (set by the approved C0 addendum)")
    return int(round(params["batch_seconds"] * rate))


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


def run_kilosort4(recording, folder, params):
    """Kilosort4 through `run_sorter` with the pinned params; returns the sorting.

    `recording` must be serializable: `run_sorter` refuses an in-memory one (measured, board #4799), so a
    synthetic recording is `.save(format="binary")`d into a folder first. A file-backed NWB needs nothing."""
    import spikeinterface.sorters as ss

    ks = dict(
        params["kilosort4"], batch_size=batch_samples(params, recording.get_sampling_frequency())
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


def pre_gates(recording, params):
    """The refusals that need no GPU, before any CUDA call: the pinned batch size, then the map."""
    batch_samples(params, recording.get_sampling_frequency())
    return channel_map(recording)


def refuse(out, per_file, refusal):
    """Write the refused hand-off (no units, `status: refused:<gate>`) and re-raise the refusal."""
    per_file["status"] = f"refused:{refusal.gate}"
    write_handoff(out, empty_units(), per_file)
    raise refusal


def _device_used_mib():
    """The device's used memory in MiB. `mem_get_info` initialises CUDA (and this process's context) first."""
    import torch

    free, total = torch.cuda.mem_get_info()
    return (total - free) / 2**20


class VramMeter:
    """Device-wide VRAM in MiB over a `with` block: `baseline` is the device's used memory at entry, right
    after CUDA init (other processes and this one's context included); `peak` is the largest used memory
    polled every `interval_s` during the block and once at exit.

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
            self.peak = max(self.peak, self._read())

    def __enter__(self):
        import threading

        self.baseline = self.peak = self._read()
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


def sort_file(raw, out, pin):
    """A8 section 4 COMPUTE for one raw NWB file; writes the hand-off into `out`.

    Any earlier hand-off in `out` is removed first, so a crash never leaves a stale verdict behind. The
    GPU-free refusals (pin, map) run before any CUDA call. A refusal writes `status: refused:<gate>` with
    the per-file values known so far (see the module docstring) and no units, then raises Refused.
    """
    params = pin["params"]
    out = pathlib.Path(out)
    for name in ("sort.json", "sort.npz"):
        (out / name).unlink(missing_ok=True)
    recording = read_nwb(raw)
    rate = float(recording.get_sampling_frequency())
    per_file = {
        "status": "sorted",
        "rate_hz": rate,
        "n_samples": int(recording.get_num_samples()),
        "motion_peak_um": math.nan,
        "g3": None,
        "pin_hash": pin["pin_hash"],
        "peak_vram_mib": math.nan,
        "vram_baseline_mib": math.nan,
    }
    try:
        locs = pre_gates(recording, params)
    except Refused as e:
        refuse(out, per_file, e)
    with VramMeter() as vram:
        per_file["g3"] = control_g3(recording, locs, pin)
        if per_file["g3"]["pass"]:
            sorting = run_kilosort4(recording, out / "ks4", params)
            pre = preprocess(recording, params)
            per_file["motion_peak_um"] = motion_peak_um(pre, out / "motion", params)
            units = unit_table(sorting, pre, out / "analyzer", params, per_file["n_samples"], rate)
    per_file["vram_baseline_mib"], per_file["peak_vram_mib"] = vram.baseline, vram.peak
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

    h = pin_hash()
    assert h == pin_hash() and len(h) == 64
    changed = json.loads(json.dumps(PARAMS))
    changed["kilosort4"]["nblocks"] = 1
    assert pin_hash(changed) != h, "a params change did not move the pin"
    with tempfile.TemporaryDirectory() as t:
        alt = pathlib.Path(t) / "lock"
        alt.write_bytes(LOCK.read_bytes() + b"\n")
        assert pin_hash(lock=alt) != h, "a lock change did not move the pin"
        crlf = pathlib.Path(t) / "og1_sort.py"
        crlf.write_bytes(_lf_bytes(HERE).replace(b"\n", b"\r\n"))
        assert pin_hash(script=crlf) == h, "a CRLF checkout moved the pin"
        crlf_lock = pathlib.Path(t) / "lock_crlf"
        crlf_lock.write_bytes(_lf_bytes(LOCK).replace(b"\n", b"\r\n"))
        assert pin_hash(lock=crlf_lock) == h, "a CRLF lock moved the pin"
        edited = pathlib.Path(t) / "edited.py"
        edited.write_bytes(_lf_bytes(HERE) + b"#")
        assert pin_hash(script=edited) != h, "a script edit did not move the pin"
        c, ce = pin_components(), pin_components(script=edited)
        assert c["script_sha256"] != ce["script_sha256"]
        assert (c["lock_sha256"], c["params_sha256"]) == (ce["lock_sha256"], ce["params_sha256"])
    reordered = {k: PARAMS[k] for k in reversed(PARAMS)}
    reordered["kilosort4"] = {k: PARAMS["kilosort4"][k] for k in reversed(PARAMS["kilosort4"])}
    assert pin_hash(reordered) == h, "key order moved the pin"
    raises(ValueError, pin_hash, dict(PARAMS, batch_seconds=math.nan))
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
        "pin_hash": h,
        "peak_vram_mib": 812.5,
        "vram_baseline_mib": 1525.0,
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

    pinned = dict(PARAMS, batch_seconds=2.0)
    assert pre_gates(Stub(), pinned).tolist() == [[0.0, 0.0], [17.5, 0.0]]
    assert raises(Refused, pre_gates, Stub(), PARAMS).gate == "pin"
    assert raises(Refused, pre_gates, Stub(probe=False), pinned).gate == "map"
    assert raises(Refused, pre_gates, Stub(z=True), pinned).gate == "map"
    assert batch_samples(pinned, rate) == 20_000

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

    with planted("sort_file", raising(Refused("pin", "planted"))):
        assert main(["sort", "a.nwb", "o"]) == EXIT_REFUSED
    with planted("sort_file", raising(RuntimeError("planted crash"))):
        raises(RuntimeError, main, ["sort", "a.nwb", "o"])

    pin = {"params": pinned, "pin_hash": h}
    with tempfile.TemporaryDirectory() as t:
        out = pathlib.Path(t)
        (out / "sort.json").write_text("stale")
        (out / "sort.npz").write_bytes(b"stale")
        with planted("read_nwb", raising(RuntimeError("unreadable"))):
            raises(RuntimeError, sort_file, "a.nwb", out, pin)
        assert not (out / "sort.json").exists() and not (out / "sort.npz").exists(), (
            "stale hand-off"
        )
        for stub, params, gate in ((Stub(), PARAMS, "pin"), (Stub(z=True), pinned, "map")):
            with planted("read_nwb", lambda raw, stub=stub: stub):
                e = raises(Refused, sort_file, "a.nwb", out, dict(pin, params=params))
            got, got_file = read_handoff(out)
            assert e.gate == gate and got_file["status"] == f"refused:{gate}", got_file["status"]
            assert got_file["g3"] is None and got["unit_id"].size == 0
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
        print(f"og1_sort self-check: green; pin_hash {pin_hash()}")
        return 0
    pin = {"params": PARAMS, "pin_hash": pin_hash()}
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
                "pin_hash": pin["pin_hash"],
                "status": result.get("status", result.get("pass")),
            },
            default=str,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
