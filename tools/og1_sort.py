"""og1_sort -- the ONE sorter script of OG1 Stage 0b (A8, `specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`).

It runs ONLY in the sort venv named by `OG1_SORT_VENV` (CPython 3.12; A8 D2), as a subprocess of
`organoid_ingest`'s sorted path. Nothing under `src/` and no test imports it: the 3.14t side HASHES it
(A8 D3, gate (f)). So the heavy imports (spikeinterface, kilosort, torch, h5py) live inside functions,
and the module itself imports only the stdlib and numpy.

Subcommands (A8 section 4 and 5):

    self-check                  CPU only, no GPU, no data: every pinned definition and gate, with its red,
                                then the c0/control dry runs on tiny synthetic GT
    sort <raw.nwb> <out>        COMPUTE half of one file: c0 + map + gpu gates -> G3 -> Kilosort4
                                -> motion -> metrics -> hand-off
    c0 <out>                    C0 synthetic calibration (A8 section 5; implemented by og1-0b-ctl)
    control <out>               the sorter control and its reds (A8 section 5; implemented by og1-0b-ctl)

Exit codes: 0 done; EXIT_REFUSED (3) refused: a gate (`c0`, `map`, `gpu`, `g3`) said no, and `sort` has written a
`sort.json` whose `status` is `refused:<gate>` (reason also on stderr). Any other code is a crash, which
A8 section 11 treats as INSTRUMENT REFUSAL. A refused hand-off carries NaN for the numeric per-file values
it never computed and `g3: null` when G3 never ran, so a reader checks `status` BEFORE any finiteness check.
`c0` and `control` also exit EXIT_REFUSED, with the gate on stderr: `gpu` (no CUDA device), `c0` (no C0,
a C0 under another pin_c0, or C0's own CONTROL FAIL) or `control` (CONTROL FAIL); a CONTROL FAIL is
written into `tools/og1_sort_control.json` before the exit.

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


# ---------------------------------------------------------- A8 section 5: C0 and the sorter control


#: The tracked control artifact (A8 section 5 "Where it runs"); its schema is `control_artifact`'s.
CONTROL_JSON = HERE.with_name("og1_sort_control.json")
CONTROL_SCHEMA = "og1_sort_control/1"

#: A8 section 5's fixed design and bars. The script's bytes enter both pins, so every value here is
#: pinned with it. Doses are planted peak |displacement| from the start position (the quantity
#: `motion_peak_um` measures), as a rigid zigzag along y with a 200 s period.
CTL = {
    "seed": PARAMS["seed"],
    "duration_s": 600.0,
    "rates_hz": [10000.0, 20000.0],
    "noise_uv": 2.2,
    "noise_mults": [1, 2],
    "snr_range": [3.0, 20.0],
    "g1": {"rows": 32, "cols": 32, "pitch_um": 17.5, "n_units": 100},
    "g2": {"n_channels": 1020, "min_um": 35.0, "pitch_um": 17.5, "units_per_1020": 300},
    "close_pairs": 20,
    "pair_um": [17.5, 35.0],
    "anchor_min_xy_um": 40.0,
    "anchor_tries": 20000,
    "pair_rate_ratio": 2.0,
    "burst_gain": [20.0, 50.0],
    "burst_s": [0.1, 0.5],
    "burst_every_s": [2.0, 20.0],
    "background_hz": [0.05, 5.0],
    "refractory_ms": ISI_THRESHOLD_S * 1000.0,
    "z_um": [5.0, 40.0],
    "template_ms": [1.5, 3.0],
    "drift_doses_um": [0.0, 2.5, 5.0, 10.0, 20.0],
    "drift_extra_um": 40.0,
    "drift_tol_um": 2.5,
    "drift_step_um": 2.5,
    "drift_period_s": 200.0,
    "vram_headroom_mib": 1024.0,
    "snr_floor": 5.0,
    "well_detected": 0.8,
    "bar1": {"1": 0.8, "2": 0.7},
    "bar2_accuracy": 0.85,
    "bar2_precision": 0.9,
    "bar3_bad_frac": 0.1,
    "bar3b_max": 5,
    "bar4_gap": 0.1,
    "bar5_x_spacing": 1.0,
    "r1_shift_ms": 1.0,
    "r2_min": 6,
    "r3_threshold": 5.0,
    "r5_x_bar": 3.0,
    "presence_trigger": 0.1,
    "quality": {"isi": 0.01, "fr_hz": 0.05, "snr": 5.0, "amp_cutoff": 0.1, "presence": 0.8},
    "job_kwargs": {
        "n_jobs": 8,
        "pool_engine": "thread",
        "chunk_duration": "1s",
        "progress_bar": False,
    },
}
BARS = ("1", "2", "3", "4", "5")


def _probe(positions_um):
    from probeinterface import Probe

    probe = Probe(ndim=2, si_units="um")
    probe.set_contacts(
        positions=np.asarray(positions_um, dtype=float),
        shapes="square",
        shape_params={"width": 8.0},
    )
    probe.set_device_channel_indices(np.arange(len(positions_um)))
    return probe


def probe_g1(rows=None, cols=None, pitch_um=None):
    """G1 dense: a rows x cols grid at pitch_um (A8 section 5: 32 x 32 at 17.5 um)."""
    g = CTL["g1"]
    yy, xx = np.mgrid[0 : rows or g["rows"], 0 : cols or g["cols"]]
    return _probe(np.c_[xx.ravel(), yy.ravel()] * (pitch_um or g["pitch_um"]))


def probe_g2(seed, n_channels=None):
    """G2 sparse: n_channels electrodes of the 17.5 um MaxWell grid, pairwise >= 35 um apart, seeded.

    Random sequential adsorption over a square window of grid points; the window grows by 4 points a
    side until the adsorption reaches n_channels, so the layout is as packed as the 35 um rule allows."""
    g = CTL["g2"]
    n_channels = n_channels or g["n_channels"]
    reach = int(np.ceil(g["min_um"] / g["pitch_um"]))
    side = int(np.ceil(np.sqrt(n_channels))) * 2
    while True:
        rng = np.random.default_rng(seed)
        taken = np.zeros((side, side), dtype=bool)
        chosen = []
        for flat in rng.permutation(side * side):
            r, c = divmod(int(flat), side)
            r0, c0 = max(r - reach, 0), max(c - reach, 0)
            near = np.argwhere(taken[r0 : r + reach + 1, c0 : c + reach + 1]) + (r0, c0)
            if len(near) and np.hypot(*(near - (r, c)).T).min() * g["pitch_um"] < g["min_um"]:
                continue
            taken[r, c] = True
            chosen.append((c, r))
            if len(chosen) == n_channels:
                return _probe(np.asarray(chosen, dtype=float) * g["pitch_um"])
        side += 4


def nearest_spacing_um(probe):
    """Median nearest-electrode distance of a map (bar 5's unit)."""
    from scipy.spatial import cKDTree

    pos = np.asarray(probe.contact_positions, dtype=float)
    d, _ = cKDTree(pos).query(pos, k=2)
    return float(np.median(d[:, 1]))


def gt_unit_count(n_channels):
    """GT units on G2/G3: max(100, round(300 x n_channels / 1,020))."""
    g = CTL["g2"]
    return max(100, round(g["units_per_1020"] * n_channels / g["n_channels"]))


def geometry(name):
    """(probe, GT unit count) of a control geometry: G1 gets A8's fixed 100 units, G2 the formula."""
    if name == "G1":
        return probe_g1(), CTL["g1"]["n_units"]
    probe = probe_g2(CTL["seed"])
    return probe, gt_unit_count(probe.get_contact_count())


def burst_windows(duration_s, rng):
    """The shared network-burst envelope: rows (start_s, stop_s, gain), one burst every 2-20 s, each
    100-500 ms long with one gain of 20-50x for every unit."""
    out, t = [], rng.uniform(*CTL["burst_every_s"])
    while t < duration_s:
        stop = min(t + rng.uniform(*CTL["burst_s"]), duration_s)
        out.append((t, stop, rng.uniform(*CTL["burst_gain"])))
        t += rng.uniform(*CTL["burst_every_s"])
    return np.asarray(out, dtype=float).reshape(-1, 3)


def bursting_train(rate_hz, windows, duration_s, rate, rng):
    """Spike samples of one unit: Poisson at rate_hz, x gain inside each shared window, then a 1.5 ms
    refractory period enforced greedily (a spike closer than 1.5 ms to the last kept one is dropped)."""
    segments, prev = [], 0.0
    for a, b, g in windows:
        segments += [(prev, a, 1.0), (a, b, g)]
        prev = b
    segments.append((prev, duration_s, 1.0))
    times = np.sort(
        np.concatenate(
            [rng.uniform(a, b, rng.poisson(rate_hz * g * (b - a))) for a, b, g in segments]
        )
    )
    keep, last, refractory = [], -np.inf, CTL["refractory_ms"] / 1000.0
    for t in times:
        if t - last >= refractory:
            keep.append(t)
            last = t
    return np.unique(np.floor(np.asarray(keep) * rate).astype(np.int64))


def unit_locations_gt(probe, n_units, n_pairs, rng):
    """True unit (x, y, z) in um and the planted close pairs.

    Anchors: random sequential adsorption inside the map's xy box, pairwise >= 40 um apart in xy (the
    LATERAL distance, so no two anchors stack at different depths); z uniform in 5-40 um. Partner i sits
    17.5-35 um (one to two G1 pitches) from anchor i in xy, at its depth, inside the map. A design the
    map cannot hold raises instead of planting unplanned near-coincident units."""
    pos = np.asarray(probe.contact_positions, dtype=float)
    lo, hi = pos.min(axis=0), pos.max(axis=0)
    anchors = []
    for _ in range(CTL["anchor_tries"]):
        if len(anchors) == n_units - n_pairs:
            break
        xy = rng.uniform(lo, hi)
        if (
            not anchors
            or np.hypot(*(np.asarray(anchors)[:, :2] - xy).T).min() >= CTL["anchor_min_xy_um"]
        ):
            anchors.append([xy[0], xy[1], rng.uniform(*CTL["z_um"])])
    if len(anchors) < n_units - n_pairs:
        raise ValueError(f"map holds only {len(anchors)} of {n_units - n_pairs} anchors at 40 um")
    anchors = np.asarray(anchors)
    partners = []
    for i in range(n_pairs):
        while True:
            r, a = rng.uniform(*CTL["pair_um"]), rng.uniform(0.0, 2 * np.pi)
            xy = anchors[i, :2] + r * np.array([np.cos(a), np.sin(a)])
            if np.all(xy >= lo) and np.all(xy <= hi):
                partners.append([xy[0], xy[1], anchors[i, 2]])
                break
    pairs = [(i, n_units - n_pairs + i) for i in range(n_pairs)]
    return np.vstack([anchors, np.asarray(partners).reshape(-1, 3)]), pairs


def make_arm(probe, rate, noise_mult, dose_um, seed, n_units, duration_s=None, n_pairs=None):
    """One synthetic ground-truth arm (A8 section 5 "Ground truth"), lazy (generated on the fly).

    One seed fixes the units, trains, SNR targets and templates, so the arms of a dose series or a noise
    pair differ only in the drift or the noise. Template amplitude is linear in `alpha`, so alpha is
    set from a unit-alpha pass to put each unit's peak at its SNR target x 2.2 uV."""
    from spikeinterface.core.generate import _ensure_unit_params, generate_templates
    from spikeinterface.generation import generate_displacement_vector, generate_drifting_recording

    duration_s = duration_s or CTL["duration_s"]
    n_pairs = CTL["close_pairs"] if n_pairs is None else n_pairs
    rng = np.random.default_rng(seed)
    locations, pairs = unit_locations_gt(probe, n_units, n_pairs, rng)
    rates = np.exp(rng.uniform(*np.log(CTL["background_hz"]), n_units))
    for a, b in pairs:
        rates[b] = np.clip(
            rates[a] * CTL["pair_rate_ratio"] ** rng.uniform(-1, 1), *CTL["background_hz"]
        )
    windows = burst_windows(duration_s, rng)
    sorting = _sorting(
        {u: bursting_train(rates[u], windows, duration_s, rate, rng) for u in range(n_units)}, rate
    )
    snr_target = rng.uniform(*CTL["snr_range"], n_units)

    ms_before, ms_after = CTL["template_ms"]
    unit_params = _ensure_unit_params({}, n_units, seed)
    unit_params["alpha"] = np.ones(n_units)
    pos = np.asarray(probe.contact_positions, dtype=float)
    unit_alpha = generate_templates(
        pos, locations, rate, ms_before, ms_after, seed=seed, unit_params=unit_params
    )
    # At 10 kHz a sub-0.1 ms depolarization is 0 samples: SI's exp_growth then divides by zero on an
    # empty slice (a RuntimeWarning, nothing written). The templates must still be finite.
    if not np.isfinite(unit_alpha).all():
        raise ValueError("non-finite GT template")
    unit_params["alpha"] = snr_target * CTL["noise_uv"] / np.abs(unit_alpha).max(axis=(1, 2))

    displacement = generate_displacement_vector(
        duration_s,
        locations[:, :2],
        drift_start_um=[0.0, dose_um],
        drift_stop_um=[0.0, -dose_um],
        drift_step_um=CTL["drift_step_um"],
        motion_list=[
            dict(
                drift_mode="zigzag",
                non_rigid_gradient=None,
                t_start_drift=0.0,
                period_s=CTL["drift_period_s"],
            )
        ],
        seed=seed,
    )
    static, drifting, sorting = generate_drifting_recording(
        duration=duration_s,
        sampling_frequency=rate,
        probe=probe,
        unit_locations=locations,
        displacement_data=displacement,
        sorting=sorting,
        generate_noise_kwargs=dict(noise_levels=CTL["noise_uv"] * noise_mult, spatial_decay=None),
        generate_templates_kwargs=dict(
            ms_before=ms_before, ms_after=ms_after, mode="ellipsoid", unit_params=unit_params
        ),
        seed=seed,
    )
    return {
        "recording": drifting if dose_um > 0 else static,
        "gt": sorting,
        "locations": locations,
        "pairs": pairs,
        "windows": np.floor(windows[:, :2] * rate).astype(np.int64),
        "spacing_um": nearest_spacing_um(probe),
        "rate": float(rate),
        "noise_mult": noise_mult,
        "dose_um": float(dose_um),
    }


def _sorting(trains, rate):
    from spikeinterface.core import NumpySorting

    return NumpySorting.from_unit_dict([trains], sampling_frequency=rate)


def sorting_from_units(units, rate):
    """A NumpySorting rebuilt from a hand-off `units` dict (ids and ascending trains)."""
    return _sorting(
        dict(zip((int(u) for u in units["unit_id"]), units["spike_samples"], strict=True)), rate
    )


def quality_ok(units, drop_presence=False):
    """Unit ids passing gate (i): ISI fraction <= 0.01, FR >= 0.05 Hz, SNR >= 5, amplitude cutoff < 0.1,
    presence ratio > 0.8 (unless C0's trigger dropped it). A non-finite metric fails that unit only."""
    q = CTL["quality"]
    ok = set()
    for i, uid in enumerate(units["unit_id"]):
        tests = [
            units["isi_violation_fraction"][i] <= q["isi"],
            units["firing_rate_hz"][i] >= q["fr_hz"],
            units["snr"][i] >= q["snr"],
            units["amplitude_cutoff"][i] < q["amp_cutoff"],
            drop_presence or units["presence_ratio"][i] > q["presence"],
        ]
        if all(bool(t) for t in tests):
            ok.add(int(uid))
    return ok


def _inside(train, windows):
    inside = np.zeros(len(train), dtype=bool)
    for a, b in windows:
        inside |= (train >= a) & (train < b)
    return inside


def score(arm, gt_units, tested, tested_locs, quality, include_3b=True):
    """Bars 1-5 (and 3b) of A8 section 5 for one tested sorting against the arm's GT.

    gt_units: the GT sorting's unit table (its `snr` is compute_snrs at the arm's noise); tested_locs:
    {tested id: (x, y)}; quality: the tested ids passing gate (i). Accuracy and precision of an unmatched
    GT unit count 0. Bar 4 is pooled over the SNR >= 5 GT units (recall on their spikes inside burst
    windows against recall on all their spikes). Bar 5 is the median xy distance from each matched
    SNR >= 5 GT unit's true location to its tested unit's location."""
    from spikeinterface.comparison import compare_sorter_to_ground_truth

    cmp = compare_sorter_to_ground_truth(arm["gt"], tested, exhaustive_gt=True, compute_labels=True)
    snr = dict(zip((int(u) for u in gt_units["unit_id"]), gt_units["snr"], strict=True))
    gt_ids = [u for u in arm["gt"].unit_ids if snr[int(u)] >= CTL["snr_floor"]]
    perf = cmp.get_performance(method="by_unit")
    acc = np.array([float(np.nan_to_num(perf.at[u, "accuracy"])) for u in gt_ids])
    prec = np.array([float(np.nan_to_num(perf.at[u, "precision"])) for u in gt_ids])
    bad = {int(u) for u in cmp.get_false_positive_units()} | {
        int(u) for u in cmp.get_redundant_units()
    }
    q = [int(u) for u in tested.unit_ids if int(u) in quality]

    tp_in = n_in = tp_all = n_all = 0
    errs = []
    for u in gt_ids:
        tp = np.asarray(cmp.get_labels1(u)[0]) == "TP"
        inside = _inside(arm["gt"].get_unit_spike_train(u), arm["windows"])
        tp_in, n_in = tp_in + int(tp[inside].sum()), n_in + int(inside.sum())
        tp_all, n_all = tp_all + int(tp.sum()), n_all + tp.size
        m = cmp.hungarian_match_12[u]
        if m != -1 and int(m) in tested_locs:
            d = np.asarray(tested_locs[int(m)][:2]) - arm["locations"][int(u)][:2]
            errs.append(float(np.hypot(*d)))

    nan = math.nan
    metrics = {
        "n_gt": len(arm["gt"].unit_ids),
        "n_gt_snr5": len(gt_ids),
        "well_detected_frac": float(np.mean(acc >= CTL["well_detected"])) if gt_ids else nan,
        "median_accuracy": float(np.median(acc)) if gt_ids else nan,
        "median_precision": float(np.median(prec)) if gt_ids else nan,
        "n_tested": len(tested.unit_ids),
        "n_quality": len(q),
        "bad_frac_quality": len(bad & set(q)) / len(q) if q else nan,
        "overmerged": len(cmp.get_overmerged_units()),
        "recall_whole": tp_all / n_all if n_all else nan,
        "recall_burst": tp_in / n_in if n_in else nan,
        "median_loc_err_um": float(np.median(errs)) if errs else nan,
        "spacing_um": arm["spacing_um"],
    }
    bars = {
        "1": metrics["well_detected_frac"] >= CTL["bar1"][str(arm["noise_mult"])],
        "2": metrics["median_accuracy"] >= CTL["bar2_accuracy"]
        and metrics["median_precision"] >= CTL["bar2_precision"],
        "3": bool(q) and metrics["bad_frac_quality"] <= CTL["bar3_bad_frac"],
        "4": metrics["recall_whole"] - metrics["recall_burst"] <= CTL["bar4_gap"],
        "5": metrics["median_loc_err_um"] <= CTL["bar5_x_spacing"] * metrics["spacing_um"],
    }
    if include_3b:
        bars["3b"] = metrics["overmerged"] <= CTL["bar3b_max"]
    return {"metrics": metrics, "bars": {k: bool(v) for k, v in bars.items()}}


def score_units(arm, gt_units, units, drop_presence, include_3b=True):
    """`score` of a unit table as the tested sorter: its trains, its pinned locations, its gate (i)."""
    tested = sorting_from_units(units, arm["rate"])
    return score(
        arm, gt_units, tested, locs_of(units), quality_ok(units, drop_presence), include_3b
    )


def passes(scored, names=BARS):
    """True iff every named bar of a `score` result passed."""
    return all(scored["bars"][k] for k in names)


def locs_of(units):
    """{unit id: (x_um, y_um)} of a unit table."""
    return {
        int(u): (x, y)
        for u, x, y in zip(units["unit_id"], units["x_um"], units["y_um"], strict=True)
    }


# ------------------------------------------------------------------------------------------- the reds
# Each red takes the perfect sorter (the GT itself) and plants ONE defect, so a red's FAIL is caused by
# its defect alone (the anti-vacuity row shows the undamaged GT passes the same bars).


def red_shift(arm):
    """R1: every spike +1.0 ms."""
    shift = int(round(CTL["r1_shift_ms"] / 1000.0 * arm["rate"]))
    gt = arm["gt"]
    return _sorting({int(u): gt.get_unit_spike_train(u) + shift for u in gt.unit_ids}, arm["rate"])


def red_merge_pairs(arm):
    """R2: each planted rate-matched close pair merged into one unit."""
    gt = arm["gt"]
    trains = {int(u): gt.get_unit_spike_train(u) for u in gt.unit_ids}
    for a, b in arm["pairs"]:
        trains[a] = np.unique(np.r_[trains[a], trains.pop(b)])
    return _sorting(trains, arm["rate"])


def red_per_channel(arm, recording):
    """R3: one unit per channel, its spikes the channel's own threshold crossings (by_channel peaks at
    5 MAD on the preprocessed recording)."""
    from spikeinterface.sortingcomponents.peak_detection import detect_peaks

    peaks = detect_peaks(
        recording, method="by_channel", method_kwargs=dict(detect_threshold=CTL["r3_threshold"])
    )
    channels = np.unique(peaks["channel_index"])
    trains = {
        int(c): np.unique(peaks["sample_index"][peaks["channel_index"] == c]) for c in channels
    }
    return _sorting(trains, arm["rate"])


def red_shuffle_positions(locs, seed):
    """R5: tested unit positions permuted among the units."""
    ids = list(locs)
    perm = np.random.default_rng(seed).permutation(len(ids))
    return {u: locs[ids[p]] for u, p in zip(ids, perm, strict=True)}


def red_delete_bursts(arm):
    """R6: every GT spike inside a burst window deleted."""
    gt, trains = arm["gt"], {}
    for u in gt.unit_ids:
        st = gt.get_unit_spike_train(u)
        trains[int(u)] = st[~_inside(st, arm["windows"])]
    return _sorting(trains, arm["rate"])


def margin_rows(arm, gt_table, drop_presence):
    """R2 (must fail 3b with >= 6 overmerged) and R5 (must fail bar 5 by >= 3x): the rows C0 reads as
    its margins and the control reads as reds. No sorter, no peak detection."""
    gt_locs, gt_q = locs_of(gt_table), quality_ok(gt_table, drop_presence)
    gt_sorting = sorting_from_units(gt_table, arm["rate"])
    s2 = score(arm, gt_table, red_merge_pairs(arm), gt_locs, gt_q)
    s5 = score(arm, gt_table, gt_sorting, red_shuffle_positions(gt_locs, CTL["seed"]), gt_q)
    ratio = s5["metrics"]["median_loc_err_um"] / (
        CTL["bar5_x_spacing"] * s5["metrics"]["spacing_um"]
    )
    return [
        {
            "red": "R2",
            "bars": ["3b"],
            "failed": not s2["bars"]["3b"],
            "margin_ok": bool(s2["metrics"]["overmerged"] >= CTL["r2_min"]),
            **s2,
        },
        {
            "red": "R5",
            "bars": ["5"],
            "failed": not s5["bars"]["5"],
            "ratio": ratio,
            "margin_ok": bool(ratio >= CTL["r5_x_bar"]),
            **s5,
        },
    ]


def red_rows(arm, gt_table, recording, drop_presence, params):
    """R1, R2, R3, R5 and R6 on one arm; each row records whether its named bar(s) FAILED (R3 must fail
    bars 1 AND 3) and, for R2/R5, whether the margin held."""
    gt_locs, gt_q = locs_of(gt_table), quality_ok(gt_table, drop_presence)
    s1 = score(arm, gt_table, red_shift(arm), gt_locs, gt_q)
    with _tmpdir() as t:
        r3 = unit_table_ctl(
            red_per_channel(arm, recording), recording, pathlib.Path(t), arm, params
        )
    s3 = score_units(arm, gt_table, r3, drop_presence)
    s6 = score(arm, gt_table, red_delete_bursts(arm), gt_locs, gt_q)
    return [
        {"red": "R1", "bars": ["1"], "failed": not s1["bars"]["1"], **s1},
        *margin_rows(arm, gt_table, drop_presence),
        {"red": "R3", "bars": ["1", "3"], "failed": not (s3["bars"]["1"] or s3["bars"]["3"]), **s3},
        {"red": "R6", "bars": ["4"], "failed": not s6["bars"]["4"], **s6},
    ]


def drift_bound(series):
    """bound = the largest planted dose d such that EVERY dose <= d passes bars 1-5 (A8 section 5).
    `series` maps dose_um -> bool. A failing dose 0 gives bound 0 (so bound - 2.5 <= 0: CONTROL FAIL)."""
    bound = 0.0
    for dose in sorted(series):
        if not series[dose]:
            break
        bound = dose
    return bound


def batch_choice(trials, card_total_mib):
    """The largest of {4, 2, 1} s whose peak VRAM <= card total - 1 GB; None if none fits. A trial whose
    VRAM poller failed has only a lower bound on its peak, so it never clears."""
    room = card_total_mib - CTL["vram_headroom_mib"]
    fits = [
        t["seconds"]
        for t in trials
        if t["peak_vram_mib"] is not None
        and not t.get("vram_poll_error")
        and t["peak_vram_mib"] <= room
    ]
    return max(fits) if fits else None


def presence_trigger(gt_tables):
    """Per static 1x arm, the fraction of SNR >= 5 GT units failing presence ratio > 0.8; the threshold is
    dropped iff the largest fraction exceeds 10% (the only threshold C0 may drop). An arm with no SNR >= 5
    unit has no fraction (NaN) and is left out of the largest."""
    fracs = {}
    for name, units in gt_tables.items():
        snr = np.asarray(units["snr"], dtype=float)
        pr = np.asarray(units["presence_ratio"], dtype=float)
        sel = snr >= CTL["snr_floor"]
        fracs[name] = (
            float(np.mean(~(pr[sel] > CTL["quality"]["presence"]))) if sel.any() else math.nan
        )
    finite = [v for v in fracs.values() if not math.isnan(v)]
    worst = max(finite) if finite else math.nan
    return {"fail_frac": fracs, "worst": worst, "dropped": bool(worst > CTL["presence_trigger"])}


def is_oom(error):
    """True iff a sorter failure is CUDA out-of-memory (run_sorter wraps it in SpikeSortingError)."""
    text = str(error)
    return "OutOfMemoryError" in text or "out of memory" in text.lower()


# ------------------------------------------------- the heavy halves: sort an arm, cache it under <out>


def _tmpdir():
    import tempfile

    return tempfile.TemporaryDirectory(prefix="og1ctl_")


def _arm_name(geometry_name, rate, noise_mult, dose_um):
    return f"{geometry_name}-{int(rate // 1000)}k-{noise_mult}x-d{dose_um:g}"


def _card_total_mib():
    """The card's total memory in MiB; refuses `gpu` with no CUDA device (C0 and the control measure the
    GPU sorter, so a CPU run is a refusal, never a crash)."""
    import torch

    if not cuda_ready():
        raise Refused("gpu", "no CUDA device: C0 and the control measure the GPU sorter")
    return torch.cuda.mem_get_info()[1] / 2**20


def _drop_scratch(*paths, strict=True):
    """Delete scratch folders once nothing references them: a SpikeInterface binary recording keeps its
    file open until the object dies, and Windows will not delete an open file. `strict` makes a leftover
    an error instead of a silent disk leak (25-50 GB per saved arm)."""
    import gc
    import shutil

    gc.collect()
    for p in paths:
        if pathlib.Path(p).exists():
            shutil.rmtree(p, ignore_errors=not strict)


def unit_table_ctl(sorting, recording, folder, arm, params):
    """The sort pipeline's own `unit_table` (pinned analyzer, metrics and locations) on an arm."""
    return unit_table(
        sorting, recording, folder, params, int(recording.get_num_samples()), arm["rate"]
    )


def _pin_key(pin):
    """The pin an arm cache is keyed on: pin_final where the run has one (control, G3), else pin_c0 (C0)."""
    return pin.get("pin_final") or pin["pin_c0"]


def _per_file(arm, pin, vram=None):
    return {
        "status": "sorted",
        "rate_hz": arm["rate"],
        "n_samples": int(arm["recording"].get_num_samples()),
        "motion_peak_um": math.nan,
        "g3": None,
        "pin_final": _pin_key(pin),
        "peak_vram_mib": vram.peak if vram else math.nan,
        "vram_baseline_mib": vram.baseline if vram else math.nan,
        "vram_poll_error": vram.poll_error if vram else None,
    }


def _cached(folder, pin):
    try:
        units, per_file = read_handoff(folder)
    except FileNotFoundError:
        return None
    return (units, per_file) if per_file["pin_final"] == _pin_key(pin) else None


def _measure_halves(arm, folder, pin, batch_seconds, recording, sort, motion):
    params = pin["params"]
    pre = preprocess(recording, params)
    got = {
        "gt": None,
        "sorted": None,
        "motion": None,
        "peak_vram_mib": math.nan,
        "vram_poll_error": None,
    }
    hit = _cached(folder / "gt", pin)
    if hit is None:
        units = unit_table_ctl(arm["gt"], pre, folder / "gt_analyzer", arm, params)
        write_handoff(folder / "gt", units, _per_file(arm, pin))
        hit = read_handoff(folder / "gt")
    got["gt"] = hit[0]

    if motion:
        mfile = folder / "motion.json"
        try:
            got["motion"] = json.loads(mfile.read_text(encoding="utf-8"))
        except FileNotFoundError:
            got["motion"] = {}
        if got["motion"].get("pin_final") != _pin_key(pin):
            got["motion"] = {
                d: motion_peak_um(
                    pre,
                    folder / "motion",
                    dict(params, motion=dict(params["motion"], directions=[d])),
                )
                for d in ("x", "y")
            }
            got["motion"]["pin_final"] = _pin_key(pin)
            mfile.write_text(json.dumps(got["motion"]), encoding="utf-8")

    if sort:
        hit = _cached(folder / "sorted", pin)
        if hit is None:
            with VramMeter() as vram:
                sorting = run_kilosort4(recording, folder / "ks4", params, batch_seconds)
            units = unit_table_ctl(sorting, pre, folder / "analyzer", arm, params)
            write_handoff(folder / "sorted", units, _per_file(arm, pin, vram))
            hit = read_handoff(folder / "sorted")
        got["sorted"] = hit[0]
        got["peak_vram_mib"], got["vram_poll_error"] = (
            hit[1]["peak_vram_mib"],
            hit[1]["vram_poll_error"],
        )
    return got


def measure_arm(arm, folder, pin, batch_seconds, sort=True, motion=False):
    """Run the pinned pipeline on one arm and cache it: `<folder>/gt` (the GT's unit table) and, with
    `sort`, `<folder>/sorted` (Kilosort4 at batch_seconds, then the same table). `motion` adds the
    pinned estimator's peak in x and in y separately. A cached half under the same pin is reused.

    A sort first saves the arm as a binary recording under `<folder>/rec` (`run_kilosort4`'s save-first
    rule; about 25-50 GB at 1,024 channels) and every half reads that copy. Peak VRAM is `VramMeter`'s
    over the Kilosort4 call, the meter `sort` records, with its `poll_error`. All scratch is deleted once the halves' references
    are gone; after a failure the deletion is best effort (the caller retries it once the exception is
    released, see `run_c0`).
    The cache is keyed on `pin_final`, or on `pin_c0` for C0's runs (which have no sidecar yet).
    Returns {"gt": units, "sorted": units | None, "motion": {"x", "y"} | None, "peak_vram_mib",
    "vram_poll_error"}."""
    folder = pathlib.Path(folder)
    recording = arm["recording"]
    if sort and _cached(folder / "sorted", pin) is None:
        recording = recording.save(folder=folder / "rec", format="binary", overwrite=True)
    scratch = [folder / n for n in ("rec", "ks4", "analyzer", "gt_analyzer", "motion")]
    try:
        got = _measure_halves(arm, folder, pin, batch_seconds, recording, sort, motion)
    except BaseException:
        del recording
        _drop_scratch(*scratch, strict=False)
        raise
    del recording
    _drop_scratch(*scratch)
    return got


def tdc2_table(arm, folder, params):
    """Tridesclous2 (disclosure only) on a saved copy of the arm, filtered at the pinned band (its own
    150-6000 Hz default is above Nyquist at 10 kHz) with the pinned seed and one job (its cluster-split
    process pool broke under Windows spawn in the dry run) and no preprocessing cache (its cached copy
    stayed open after the sort, so Windows could not delete it); returns its unit table."""
    import spikeinterface.sorters as ss

    lo, hi = params["bandpass_hz"]
    rec = arm["recording"].save(folder=folder / "rec", format="binary", overwrite=True)
    sorting = ss.run_sorter(
        "tridesclous2",
        rec,
        folder=folder / "tdc2",
        remove_existing_folder=True,
        verbose=False,
        freq_min=lo,
        freq_max=hi,
        seed=params["seed"],
        job_kwargs={"n_jobs": 1, "progress_bar": False},
        cache_preprocessing_mode="no-cache",
    )
    return unit_table_ctl(sorting, preprocess(rec, params), folder / "analyzer", arm, params)


def _arm_row(name, arm, vram, scored, binding=BARS, poll_error=None):
    return {
        "arm": name,
        "rate_hz": arm["rate"],
        "noise_mult": arm["noise_mult"],
        "dose_um": arm["dose_um"],
        "peak_vram_mib": vram,
        "vram_poll_error": poll_error,
        "binding": list(binding),
        **scored,
    }


# ------------------------------------------------------------------------- the tracked artifact


def _read_control(path):
    try:
        return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}


def control_artifact(c0=None, control=None, path=CONTROL_JSON):
    """Merge a `c0` and/or `control` section into the tracked artifact and return the whole document.

    Schema `og1_sort_control/1` (JSON, NaN written as NaN). Top level, read by the main-venv VERIFY:
      schema; pass (c0.pass AND control.pass; false while either is absent); pin_c0 (C0's) and pin_final
      (the control's; gate (f) compares both); drift_bound_um and accept_max_um (= bound - 2.5, gate (j));
      presence_ratio_dropped (C0's trigger, gate (i)); peak_vram_mib (max over every sort, VramMeter's
      device-wide peak) and vram_poll_error (the first non-null one: that peak is a lower bound); ctl (CTL).
    c0: pass, reasons, pin_c0, pin_components (pin_c0's script/lock/params sha), card_total_mib,
      batch_trials[{seconds, peak_vram_mib, vram_poll_error, error}], batch_seconds, presence{fail_frac,
      worst, dropped}, series[{geometry, rate_hz, doses[arm row + motion{x, y}, recovered, pass_1_5],
      bound_um}], drift_bound_um, accept_max_um, estimator_ok, margins[R2/R5 rows per static arm],
      margins_ok.
    control: pass, reasons, pin_final, arms[arm row], reds[{red, arm, bars, failed, margin_ok?, ratio?,
      metrics, bars}], j_red[{arm, dose_um, motion_peak_um, accept_max_um, refused}],
      anti_vacuity[arm row], tdc2[arm row, or its header with `error` (last lines) when TDC2 crashed],
      g3_smoke{control_g3's dict}.
    An arm row is {arm, rate_hz, noise_mult, dose_um, peak_vram_mib, vram_poll_error, binding[bar names],
      metrics{...}, bars{"1".."5", "3b"?}}.
    """
    doc = _read_control(path)
    doc["schema"] = CONTROL_SCHEMA
    doc["ctl"] = CTL
    if c0 is not None:
        doc["c0"] = c0
    if control is not None:
        doc["control"] = control
    c0, control = doc.get("c0", {}), doc.get("control", {})
    doc["pass"] = bool(c0.get("pass") and control.get("pass"))
    doc["pin_c0"], doc["pin_final"] = c0.get("pin_c0"), control.get("pin_final")
    doc["drift_bound_um"] = c0.get("drift_bound_um")
    doc["accept_max_um"] = c0.get("accept_max_um")
    doc["presence_ratio_dropped"] = c0.get("presence", {}).get("dropped")
    vrams = [r["peak_vram_mib"] for sec in (c0, control) for r in _rows(sec)]
    vrams = [v for v in vrams if v is not None and not math.isnan(v)]
    doc["peak_vram_mib"] = max(vrams) if vrams else math.nan
    errors = [r.get("vram_poll_error") for sec in (c0, control) for r in _rows(sec)]
    doc["vram_poll_error"] = next((e for e in errors if e), None)
    pathlib.Path(path).write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")
    return doc


def _rows(section):
    """Every row of a section that carries a sort's peak VRAM."""
    rows = section.get("arms", []) + section.get("tdc2", []) + section.get("batch_trials", [])
    return rows + [r for s in section.get("series", []) for r in s["doses"]]


def c0_for(pin, path=CONTROL_JSON):
    """The artifact's C0 section, refused (`c0`) unless it ran under this pin's pin_c0 and, where the pin
    carries the sidecar (control, G3), unless the sidecar holds exactly the values C0 measured."""
    c0 = _read_control(path).get("c0")
    if not c0:
        raise Refused("c0", "no C0 section in the control artifact")
    if c0.get("pin_c0") != pin["pin_c0"]:
        raise Refused(
            "c0", "the control artifact's C0 ran under another pin_c0 (script, lock or params)"
        )
    for key in C0_KEYS:
        if "c0" in pin and pin["c0"][key] != c0.get(key):
            raise Refused(
                "c0", f"the sidecar's {key} {pin['c0'][key]} is not C0's value {c0.get(key)}"
            )
    return c0


# ------------------------------------------------------------------------------- the plug-in points


def control_g3(recording, probe, pin, path=CONTROL_JSON):
    """G3: the per-file sorter control on THIS file's own electrode map (A8 section 5, bar 6).

    recording: the file's SpikeInterface recording (read only for its map, rate and channel count;
               the control itself is synthetic: GT units `max(100, round(300 x n_channels / 1020))`,
               organoid-shaped bursting trains, 1x noise, no drift, 600 s).
    probe:     (n_channels, 2) float array of electrode positions in um: `recording.get_channel_locations()`,
               which SpikeInterface 0.105.3 builds from the electrodes table's `rel_x`/`rel_y` ONLY
               (`extractors/nwbextractors.py:885-891`); `sort` refuses `refused:map` without them.
    pin:       {"params": PARAMS, "c0": the sidecar's values, "pin_c0": str, "pin_final": str}.
    A G3 arm sorts with `run_kilosort4` and the pinned PARAMS, never its own KS4 call, so G3 controls the
    instrument `sort` runs.
    Returns a JSON-safe dict with at least `{"pass": bool, "bars": {...}, "reason": str}`; bars 1-5 are
    evaluated (3b excluded). `sort` writes it into sort.json as `g3` and refuses the file when
    `pass` is false (gate (h) re-checks it on the main-venv side). `sort` has already run `require_c0`;
    G3 still refuses `c0` when the artifact's C0 does not match this pin (its presence trigger decides
    gate (i) here). The saved arm and Kilosort4's scratch (about 25-50 GB at 1,020 channels) go to the
    tempfile directory: point TMP at the scratch disk. G3 reports no VRAM of its own: `sort`'s VramMeter
    spans it.
    """
    drop = c0_for(pin, path)["presence"]["dropped"]
    rate = float(recording.get_sampling_frequency())
    probe = _probe(np.asarray(probe, dtype=float))
    n_ch = probe.get_contact_count()
    arm = make_arm(probe, rate, 1, 0.0, CTL["seed"], gt_unit_count(n_ch))
    with _tmpdir() as t:
        m = measure_arm(arm, t, pin, pin["c0"]["batch_seconds"])
    s = score_units(arm, m["gt"], m["sorted"], drop, include_3b=False)
    failed = [k for k in BARS if not s["bars"][k]]
    return {
        "pass": not failed,
        "bars": s["bars"],
        "metrics": s["metrics"],
        "n_channels": n_ch,
        "n_gt_units": arm["gt"].get_num_units(),
        "reason": f"G3 bars failed: {failed}" if failed else "",
    }


def run_c0(out, pin, path=CONTROL_JSON):
    """C0 synthetic calibration (A8 section 5): batch_size rule, drift dose series and its bound, the
    estimator-recovery check, the rate-matched 17.5-35 um close pairs, the margins (R2 >= 6, R5 >= 3x)
    and the presence-ratio trigger. Caches every arm under `<out>/arms/<name>` (a re-run resumes),
    merges its section into the artifact at `path` and returns it as a JSON-safe dict with at least
    `{"pass": bool, "batch_seconds": float | None, "drift_bound_um": float | None,
    "vram_poll_error": str | None}`; a CONTROL FAIL raises Refused after the artifact is written. It
    measures values but chooses none: the rules are A8's. It records `pin["pin_c0"]` (the `c0` pin dict
    has no sidecar: the sidecar is what C0 produces) and measures the instrument `sort` runs:
    `run_kilosort4(recording, folder, PARAMS, <candidate batch_seconds>)` per batch arm, `preprocess` +
    `motion_peak_um` for drift, `unit_table` for the metrics, `VramMeter` (with its `poll_error`) for
    peak VRAM.

    Order: (1) batch trials on G1, 20 kHz, 1x, dose 0 (the heaviest arm), 4 -> 2 -> 1 s, stopping at the
    first that fits (an OOM is recorded and its scratch deleted; any other sorter failure is an
    instrument error and propagates); (2) the presence trigger from the GT tables of the four static 1x
    arms (G1/G2 x 10/20 kHz); (3) per such series the doses 0..20 um (+40 only if all pass), each sorted,
    scored on bars 1-5 and read by the estimator in x and y; bound = the min over the four series; (4) the
    R2 and R5 margins on the static arms."""
    import spikeinterface as si

    card = _card_total_mib()
    si.set_global_job_kwargs(**CTL["job_kwargs"])
    out = pathlib.Path(out)
    params = pin["params"]
    tol = CTL["drift_tol_um"]
    c0 = {
        "pin_c0": pin["pin_c0"],
        "pin_components": pin_components(params),
        "card_total_mib": card,
        "batch_trials": [],
        "batch_seconds": None,
        "drift_bound_um": None,
        "accept_max_um": None,
    }
    first = _arm_name("G1", 20000.0, 1, 0.0)
    probe, n_units = geometry("G1")
    heavy = make_arm(probe, 20000.0, 1, 0.0, CTL["seed"], n_units)
    batch = None
    for s in params["batch_seconds_choices"]:
        trial = out / "arms" / f"{first}-b{s:g}"
        try:
            m = measure_arm(heavy, trial, pin, s)
            c0["batch_trials"].append(
                {
                    "seconds": s,
                    "peak_vram_mib": m["peak_vram_mib"],
                    "vram_poll_error": m["vram_poll_error"],
                    "error": "",
                }
            )
        except RuntimeError as e:
            if not is_oom(e):
                raise
            line = next((ln for ln in str(e).splitlines() if is_oom(ln)), "")
            c0["batch_trials"].append(
                {
                    "seconds": s,
                    "peak_vram_mib": None,
                    "vram_poll_error": None,
                    "error": line.strip()[:300],
                }
            )
        _drop_scratch(*(trial / n for n in ("rec", "ks4", "analyzer", "gt_analyzer", "motion")))
        batch = batch_choice(c0["batch_trials"], card)
        if batch is not None:
            break
    c0["batch_seconds"] = batch
    if batch is None:
        choices = params["batch_seconds_choices"]
        return _finish_c0(
            c0, [f"no batch_size of {choices} s fits card - {CTL['vram_headroom_mib']:g} MiB"], path
        )

    def arm_dir(name):
        return out / "arms" / (f"{first}-b{batch:g}" if name == first else name)

    statics = {}
    for geom in ("G1", "G2"):
        probe, n_units = geometry(geom)
        for rate in CTL["rates_hz"]:
            name = _arm_name(geom, rate, 1, 0.0)
            arm = make_arm(probe, rate, 1, 0.0, CTL["seed"], n_units)
            gt = measure_arm(arm, arm_dir(name), pin, batch, sort=False)["gt"]
            statics[name] = {
                "geometry": geom,
                "probe": probe,
                "n_units": n_units,
                "rate": rate,
                "arm": arm,
                "gt": gt,
            }
    c0["presence"] = presence_trigger({k: v["gt"] for k, v in statics.items()})
    drop = c0["presence"]["dropped"]

    def run_dose(st, dose):
        name = _arm_name(st["geometry"], st["rate"], 1, dose)
        arm = make_arm(st["probe"], st["rate"], 1, dose, CTL["seed"], st["n_units"])
        m = measure_arm(arm, arm_dir(name), pin, batch, motion=True)
        s = score_units(arm, m["gt"], m["sorted"], drop)
        recovered = abs(m["motion"]["y"] - dose) <= tol and m["motion"]["x"] <= tol
        row = _arm_row(name, arm, m["peak_vram_mib"], s, poll_error=m["vram_poll_error"])
        return {**row, "motion": m["motion"], "recovered": recovered, "pass_1_5": passes(s)}

    series = []
    for st in statics.values():
        rows = [run_dose(st, dose) for dose in CTL["drift_doses_um"]]
        if all(r["pass_1_5"] for r in rows):
            rows.append(run_dose(st, CTL["drift_extra_um"]))
        bound = drift_bound({r["dose_um"]: r["pass_1_5"] for r in rows})
        series.append(
            {"geometry": st["geometry"], "rate_hz": st["rate"], "doses": rows, "bound_um": bound}
        )
    bound = min(s["bound_um"] for s in series)
    recovered = all(r["recovered"] for s in series for r in s["doses"])
    c0.update(
        series=series, drift_bound_um=bound, accept_max_um=bound - tol, estimator_ok=recovered
    )
    reasons = []
    if bound - tol <= 0:
        reasons.append(f"bound - {tol:g} = {bound - tol:g} <= 0")
    if not recovered:
        reasons.append(f"the estimator missed a planted dose by more than {tol:g} um")

    c0["margins"] = [
        {"arm": name, **r}
        for name, st in statics.items()
        for r in margin_rows(st["arm"], st["gt"], drop)
    ]
    c0["margins_ok"] = all(r["margin_ok"] for r in c0["margins"])
    if not c0["margins_ok"]:
        reasons.append(
            f"an R2 (>= {CTL['r2_min']} overmerged) or R5 (>= {CTL['r5_x_bar']:g}x) margin missed"
        )
    return _finish_c0(c0, reasons, path)


def _finish_c0(c0, reasons, path):
    errors = [r.get("vram_poll_error") for r in _rows(c0)]
    c0["vram_poll_error"] = next((e for e in errors if e), None)
    c0["reasons"] = reasons
    c0["pass"] = not reasons
    control_artifact(c0=c0, path=path)
    if reasons:
        raise Refused("c0", f"CONTROL FAIL: {reasons}")
    return {"status": "PASS", **c0}


def run_control(out, pin, path=CONTROL_JSON):
    """The sorter control (A8 section 5): G1/G2 (and G3 through `control_g3`), bars 1-6 with
    `exhaustive_gt=True`, reds R1-R6 plus (j)'s 2x-bound red, anti-vacuity, and the Tridesclous2
    cross-check. Merges its section into the artifact at `path` (per-arm metrics, every red's outcome,
    `pin_final`, peak VRAM and its `vram_poll_error`) and returns it, with at least
    `{"pass": bool, "pin_final": str}`; a CONTROL FAIL raises Refused after the artifact is written.
    Arms sort through `run_kilosort4` at the sidecar's batch_seconds and measure through `unit_table`
    and `motion_peak_um`, with peak VRAM from `VramMeter`.

    It refuses `c0` through `require_c0(pin["c0"])` first, as `sort` does, then `gpu` with no CUDA
    device, then `c0` unless the artifact holds a passing C0 under this pin's pin_c0 whose values are
    the sidecar's (`c0_for`). Arms: G1/G2 x
    10/20 kHz x 1x/2x noise, static; 3b binds on G1 only (G2's is reported). Anti-vacuity runs on every
    arm, the reds on every 1x arm; Tridesclous2 on the 10 kHz 1x arms (disclosure only, never a bar);
    (j)'s red plants 2 x bound on G1 at both rates. G3 runs once on G2's map as a code-path smoke: the
    real G3 is per file, in `sort`."""
    import spikeinterface as si
    from spikeinterface.core import NumpyRecording

    require_c0(pin["c0"])
    _card_total_mib()
    si.set_global_job_kwargs(**CTL["job_kwargs"])
    params = pin["params"]
    c0 = c0_for(pin, path)
    if not c0.get("pass"):
        raise Refused("c0", "the control artifact's C0 did not pass")
    out = pathlib.Path(out)
    drop = c0["presence"]["dropped"]
    batch = pin["c0"]["batch_seconds"]
    arms, reds, avs, tdc2, j_red, reasons = [], [], [], [], [], []
    for geom in ("G1", "G2"):
        probe, n_units = geometry(geom)
        binding = BARS + (("3b",) if geom == "G1" else ())
        for rate in CTL["rates_hz"]:
            for mult in CTL["noise_mults"]:
                name = _arm_name(geom, rate, mult, 0.0)
                arm = make_arm(probe, rate, mult, 0.0, CTL["seed"], n_units)
                m = measure_arm(arm, out / "arms" / name, pin, batch)
                vram, poll = m["peak_vram_mib"], m["vram_poll_error"]
                sorted_scores = score_units(arm, m["gt"], m["sorted"], drop)
                arms.append(_arm_row(name, arm, vram, sorted_scores, binding, poll))
                avs.append(
                    _arm_row(
                        name, arm, vram, score_units(arm, m["gt"], m["gt"], drop), binding, poll
                    )
                )
                if mult != 1:
                    continue
                pre = preprocess(arm["recording"], params)
                reds += [{"arm": name, **r} for r in red_rows(arm, m["gt"], pre, drop, params)]
                if rate == CTL["rates_hz"][0]:
                    scratch = out / "arms" / name / "tdc2_scratch"
                    try:  # disclosure only (A8 section 4): its failure is recorded, never a verdict
                        row = score_units(arm, m["gt"], tdc2_table(arm, scratch, params), drop)
                    except RuntimeError as e:
                        row = {"error": [ln for ln in str(e).splitlines() if ln.strip()][-3:]}
                    _drop_scratch(scratch)
                    tdc2.append(_arm_row(name, arm, math.nan, row, binding))

    bound = c0["drift_bound_um"]
    probe, n_units = geometry("G1")
    for rate in CTL["rates_hz"]:
        name = _arm_name("G1", rate, 1, 2 * bound)
        arm = make_arm(probe, rate, 1, 2 * bound, CTL["seed"], n_units)
        peak = measure_arm(arm, out / "arms" / name, pin, batch, sort=False, motion=True)["motion"]
        mp = float(
            np.max([peak["x"], peak["y"]])
        )  # NaN-propagating, as motion_peak_um and gate (j)
        j_red.append(
            {
                "arm": name,
                "dose_um": 2 * bound,
                "motion_peak_um": mp,
                "accept_max_um": c0["accept_max_um"],
                "refused": not mp <= c0["accept_max_um"],
            }
        )

    for r in arms:
        missed = [k for k in r["binding"] if not r["bars"][k]]
        if missed:
            reasons.append(f"{r['arm']} missed bars {missed}")
    for r in avs:
        if not passes(r, r["binding"]):
            reasons.append(f"anti-vacuity {r['arm']} did not pass")
    for r in reds:
        if not r["failed"] or not r.get("margin_ok", True):
            reasons.append(
                f"red {r['red']} on {r['arm']} did not fail its bar(s) {r['bars']} with margin"
            )
    for r in j_red:
        if not r["refused"]:
            reasons.append(f"(j) red {r['arm']} was accepted")

    g2, _ = geometry("G2")
    stub = NumpyRecording([np.zeros((10, g2.get_contact_count()), np.float32)], CTL["rates_hz"][0])
    control = {
        "pin_final": pin["pin_final"],
        "arms": arms,
        "reds": reds,
        "j_red": j_red,
        "anti_vacuity": avs,
        "tdc2": tdc2,
        "g3_smoke": control_g3(stub, g2.contact_positions, pin, path),
        "reasons": reasons,
        "pass": not reasons,
    }
    doc = control_artifact(control=control, path=path)
    if reasons:
        raise Refused("control", f"CONTROL FAIL: {reasons}")
    return {"status": "PASS", **control, "peak_vram_mib": doc["peak_vram_mib"]}


def control_dry_run():
    """The c0/control code paths on TINY CPU ground truth (A8 section 5): no GPU, no Kilosort.

    A 6 x 6 map with six units (two planted pairs, 120 s at 10 kHz) runs the measure_arm cache, the bars,
    every red row and anti-vacuity as the control builds them; a 24 x 24 map (50 units) at 5 and 10 um
    runs the pinned estimator against the recovery rule; the refusal gates run against scratch files. Then `run_c0` and `run_control` run END TO END on the tiny map with the GPU halves
    stubbed (Kilosort4 returns the GT itself and OOMs at 4 s, the VRAM meter reads a constant, the
    estimator reads 0) and the real Tridesclous2, and their artifact sections are checked."""
    import contextlib

    import spikeinterface as si

    si.set_global_job_kwargs(**CTL["job_kwargs"])

    def raises(exc, fn, *args, **kwargs):
        try:
            fn(*args, **kwargs)
        except exc as e:
            return e
        raise AssertionError(f"{getattr(fn, '__name__', fn)} did not raise {exc.__name__}")

    tiny = probe_g1(6, 6, 17.5)
    assert math.isclose(nearest_spacing_um(tiny), 17.5)
    g2 = probe_g2(7, n_channels=40)
    pos = np.asarray(g2.contact_positions)
    d = np.hypot(*(pos[:, None, :] - pos[None, :, :]).transpose(2, 0, 1))
    assert len(pos) == 40 and d[np.triu_indices(40, 1)].min() >= 35.0 - 1e-9
    assert gt_unit_count(1020) == 300 and gt_unit_count(100) == 100 and gt_unit_count(2000) == 588
    g1, g1_units = geometry("G1")
    assert g1.get_contact_count() == 1024 and g1_units == 100
    locs, pairs = unit_locations_gt(
        g1, g1_units, CTL["close_pairs"], np.random.default_rng(CTL["seed"])
    )
    a = locs[: g1_units - len(pairs), :2]
    da = np.hypot(*(a[:, None, :] - a[None, :, :]).transpose(2, 0, 1))
    assert len(locs) == 100 and da[np.triu_indices(len(a), 1)].min() >= CTL["anchor_min_xy_um"]
    raises(ValueError, unit_locations_gt, tiny, 40, 0, np.random.default_rng(0))

    rng = np.random.default_rng(3)
    w = burst_windows(600.0, rng)
    gaps = np.diff(w[:, 0])
    assert len(w) > 20 and gaps.min() >= 2.0 and gaps.max() <= 20.0
    assert ((w[:, 1] - w[:, 0]) <= 0.5 + 1e-9).all() and ((w[:, 2] >= 20) & (w[:, 2] <= 50)).all()
    st = bursting_train(2.0, w, 600.0, 10_000.0, rng)
    assert (np.diff(st) >= 15).all(), "refractory violated"
    burst_rate = _inside(st, np.floor(w[:, :2] * 10_000.0)).sum() / (w[:, 1] - w[:, 0]).sum()
    assert burst_rate > 10 * 2.0, "bursts not 20-50x"

    assert drift_bound({0.0: True, 2.5: True, 5.0: False, 10.0: True}) == 2.5
    assert drift_bound({0.0: False, 2.5: True}) == 0.0
    assert (
        drift_bound({0.0: True, 2.5: True, 5.0: True, 10.0: True, 20.0: True, 40.0: True}) == 40.0
    )
    trials = [{"seconds": 4.0, "peak_vram_mib": 11500.0}, {"seconds": 2.0, "peak_vram_mib": 9000.0}]
    assert batch_choice(trials, 12227.0) == 2.0
    assert batch_choice([{"seconds": 4.0, "peak_vram_mib": None}], 12227.0) is None
    oom = RuntimeError(
        "Spike sorting error trace:\ntorch.OutOfMemoryError: CUDA out of memory.\nSpike sorting failed."
    )
    assert is_oom(oom) and not is_oom(
        RuntimeError("Spike sorting error trace:\nValueError: bad nblocks")
    )
    nan_arm = {"snr": [1.0], "presence_ratio": [0.0]}
    high = {"snr": [6.0, 6.0], "presence_ratio": [1.0, 0.5]}
    for order in ({"a": nan_arm, "b": high}, {"b": high, "a": nan_arm}):
        assert presence_trigger(order)["worst"] == 0.5 and presence_trigger(order)["dropped"], order
    table = {
        "unit_id": [1, 2],
        "isi_violation_fraction": [0.0, math.nan],
        "firing_rate_hz": [1.0, 1.0],
        "snr": [9.0, 9.0],
        "amplitude_cutoff": [0.0, 0.0],
        "presence_ratio": [1.0, 1.0],
    }
    assert quality_ok(table) == {1}, "a NaN metric must fail that unit only"
    assert raises(Refused, _card_total_mib).gate == "gpu"  # self-check runs with CUDA hidden

    pin = {"params": PARAMS, "pin_c0": "dry"}  # C0's pin dict: no sidecar
    sidecar = {"batch_seconds": 2.0, "drift_bound_um": 5.0}
    approved = {"params": PARAMS, "pin_c0": "dry", "c0": sidecar, "pin_final": "dry-final"}
    arm = make_arm(tiny, 10_000.0, 1, 0.0, 11, 6, duration_s=120.0, n_pairs=2)
    for a_, b_ in arm["pairs"]:
        assert 17.5 <= np.hypot(*(arm["locations"][a_, :2] - arm["locations"][b_, :2])) <= 35.0
    with _tmpdir() as t:
        t = pathlib.Path(t)
        gt_table = measure_arm(arm, t, pin, None, sort=False)["gt"]
        stamp = (t / "gt" / "sort.npz").stat().st_mtime_ns
        assert (
            measure_arm(arm, t, pin, None, sort=False)["gt"]["unit_id"].tolist()
            == gt_table["unit_id"].tolist()
        )
        assert (t / "gt" / "sort.npz").stat().st_mtime_ns == stamp, (
            "a same-pin re-run did not reuse the cache"
        )
        measure_arm(arm, t, dict(pin, pin_c0="other"), None, sort=False)
        assert (t / "gt" / "sort.npz").stat().st_mtime_ns != stamp, (
            "a pin change reused a stale cache"
        )
        assert not (t / "gt_analyzer").exists(), "scratch left behind"

    av = score_units(arm, gt_table, gt_table, drop_presence=False)
    assert set(av["bars"]) == set(BARS) | {"3b"} and av["metrics"]["overmerged"] == 0
    gt_table["snr"] = [max(v, CTL["snr_floor"]) for v in gt_table["snr"]]  # score every tiny unit
    true_locs = {int(u): arm["locations"][int(u)][:2] for u in gt_table["unit_id"]}
    gt_q = quality_ok(gt_table, drop_presence=True) or {int(u) for u in gt_table["unit_id"]}
    perfect = score(arm, gt_table, sorting_from_units(gt_table, arm["rate"]), true_locs, gt_q)
    assert passes(perfect, BARS + ("3b",)), perfect
    assert perfect["metrics"]["median_accuracy"] == 1.0 and perfect["metrics"]["overmerged"] == 0
    pre = preprocess(arm["recording"], PARAMS)
    rows = {r["red"]: r for r in red_rows(arm, gt_table, pre, True, PARAMS)}
    assert list(rows) == ["R1", "R2", "R5", "R3", "R6"]
    assert rows["R1"]["failed"] and rows["R1"]["metrics"]["well_detected_frac"] == 0.0
    assert rows["R2"]["metrics"]["overmerged"] == 2 and not rows["R2"]["margin_ok"]  # 2 pairs < 6
    assert rows["R6"]["failed"] and rows["R6"]["metrics"]["recall_burst"] == 0.0
    assert rows["R3"]["failed"] == (not (rows["R3"]["bars"]["1"] or rows["R3"]["bars"]["3"]))
    assert rows["R5"]["failed"] == (not rows["R5"]["bars"]["5"])
    assert rows["R5"]["margin_ok"] == (rows["R5"]["ratio"] >= CTL["r5_x_bar"])

    drifted = make_arm(tiny, 10_000.0, 1, 5.0, 11, 6, duration_s=120.0, n_pairs=2)
    assert np.array_equal(drifted["gt"].to_spike_vector(), arm["gt"].to_spike_vector())
    mid = probe_g1(24, 24, 17.5)
    for dose in (5.0, 10.0):
        moved = make_arm(mid, 10_000.0, 1, dose, 11, 50, duration_s=240.0, n_pairs=0)
        with _tmpdir() as t:
            got = measure_arm(moved, t, pin, None, sort=False, motion=True)["motion"]
            stamp = (pathlib.Path(t) / "motion.json").stat().st_mtime_ns
            assert measure_arm(moved, t, pin, None, sort=False, motion=True)["motion"] == got
            assert (pathlib.Path(t) / "motion.json").stat().st_mtime_ns == stamp, (
                "motion cache not reused"
            )
        tol = CTL["drift_tol_um"]
        assert abs(got["y"] - dose) <= tol and got["x"] <= tol, (dose, got)

    @contextlib.contextmanager
    def seam():
        """The GPU halves stubbed and the design shrunk to the tiny map, for the end-to-end runs."""
        last = {}
        real_make_arm = make_arm

        def tiny_arm(
            probe, rate, noise_mult, dose_um, seed, n_units, duration_s=None, n_pairs=None
        ):
            got = real_make_arm(
                probe, rate, noise_mult, dose_um, seed, n_units, duration_s, n_pairs
            )
            last["gt"] = got["gt"]
            return got

        def ks4(recording, folder, params, batch_seconds):
            if batch_seconds == 4.0:
                raise RuntimeError(
                    str(oom)
                )  # fresh, as KS4 raises: a reused one keeps its traceback
            return last["gt"]

        fakes = {
            "CTL": dict(
                CTL,
                rates_hz=[10000.0],
                duration_s=120.0,
                drift_doses_um=[0.0, 5.0],
                drift_extra_um=10.0,
                close_pairs=2,
            ),
            "geometry": lambda name: (probe_g1(6, 6, 17.5), 6),
            "gt_unit_count": lambda n_channels: 6,
            "make_arm": tiny_arm,
            "run_kilosort4": ks4,
            "motion_peak_um": lambda recording, folder, params: 0.0,
            "_card_total_mib": lambda: 12227.0,
            "_device_used_mib": lambda: 500.0,
        }
        real = {k: globals()[k] for k in fakes}
        globals().update(fakes)
        try:
            yield
        finally:
            globals().update(real)

    with _tmpdir() as t, seam():
        t = pathlib.Path(t)
        path = t / "c.json"
        unset = dict(approved, c0={"batch_seconds": None, "drift_bound_um": None})
        assert raises(Refused, run_control, t, unset, path).gate == "c0", "a null sidecar ran"
        passing = {"pin_c0": "dry", "pass": True, **sidecar}
        for setup, why in (
            (None, "no C0"),
            (dict(passing, pin_c0="x"), "another pin_c0"),
            (dict(passing, **{"pass": False}), "a failed C0"),
            (dict(passing, batch_seconds=4.0), "a sidecar other than C0's values"),
        ):
            if setup is not None:
                path.write_text(json.dumps({"c0": setup}), encoding="utf-8")
            assert raises(Refused, run_control, t, approved, path).gate == "c0", why
        path.unlink()

        e = raises(Refused, run_c0, t / "c0", pin, path)  # the tiny GT misses bars, so CONTROL FAIL
        c0 = json.loads(path.read_text(encoding="utf-8"))["c0"]
        assert (
            e.gate == "c0"
            and c0["reasons"]
            and c0["pin_c0"] == "dry"
            and c0["vram_poll_error"] is None
        )
        assert [x["seconds"] for x in c0["batch_trials"]] == [4.0, 2.0] and c0[
            "batch_seconds"
        ] == 2.0
        assert (
            "out of memory" in c0["batch_trials"][0]["error"]
            and c0["batch_trials"][1]["peak_vram_mib"] == 500.0
        )
        assert (
            len(c0["series"]) == 2
            and len(c0["margins"]) == 4
            and "estimator" in " ".join(c0["reasons"])
        )
        assert not any(p.name in ("rec", "ks4", "analyzer", "gt_analyzer") for p in t.rglob("*")), (
            "scratch leak"
        )

        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["c0"].update({"pass": True, "drift_bound_um": 5.0, "accept_max_um": 2.5})
        path.write_text(json.dumps(doc), encoding="utf-8")
        try:
            run_control(t / "control", approved, path)
        except Refused as e:
            assert e.gate == "control", e
        doc = json.loads(path.read_text(encoding="utf-8"))
        ctl = doc["control"]
        assert len(ctl["arms"]) == 4 and len(ctl["anti_vacuity"]) == 4 and len(ctl["tdc2"]) == 2
        assert all("bars" in r for r in ctl["tdc2"]), [r.get("error") for r in ctl["tdc2"]]
        assert [r["red"] for r in ctl["reds"]] == ["R1", "R2", "R5", "R3", "R6"] * 2 and len(
            ctl["j_red"]
        ) == 1
        assert ctl["j_red"][0]["refused"] is False and "pass" in ctl["g3_smoke"]
        assert all(
            r["failed"] == (not (r["bars"]["1"] or r["bars"]["3"]))
            for r in ctl["reds"]
            if r["red"] == "R3"
        )
        assert (
            (doc["pin_c0"], doc["pin_final"]) == ("dry", "dry-final")
            and doc["peak_vram_mib"] == 500.0
            and doc["pass"] is ctl["pass"]
        )
        assert not any(
            p.name in ("rec", "ks4", "analyzer", "tdc2_scratch") for p in t.rglob("*")
        ), "scratch leak"

    with _tmpdir() as t:
        path = pathlib.Path(t) / "c.json"
        trial = {"seconds": 2.0, "peak_vram_mib": 5.0}
        series = [{"doses": [{"peak_vram_mib": 9.0}]}]
        c0 = {
            "pass": True,
            "pin_c0": "c",
            "batch_trials": [trial],
            "series": series,
            "drift_bound_um": 10.0,
        }
        control_artifact(c0=c0, path=path)
        mid_doc = json.loads(path.read_text(encoding="utf-8"))
        assert (
            mid_doc["pass"] is False
            and (mid_doc["pin_c0"], mid_doc["pin_final"]) == ("c", None)
            and mid_doc["peak_vram_mib"] == 9.0
        )
        ctl = {
            "pass": True,
            "pin_final": "p",
            "arms": [{"peak_vram_mib": 7.0, "vram_poll_error": "RuntimeError: planted"}],
            "tdc2": [{"peak_vram_mib": math.nan}],
        }
        doc = control_artifact(control=ctl, path=path)
        back = json.loads(path.read_text(encoding="utf-8"))
    assert (
        back["schema"] == CONTROL_SCHEMA
        and (back["pin_c0"], back["pin_final"]) == ("c", "p")
        and back["vram_poll_error"] == "RuntimeError: planted"
        and back["peak_vram_mib"] == 9.0
    )
    assert (
        back["pass"] is True and back["drift_bound_um"] == 10.0 and "presence_ratio_dropped" in back
    )
    assert json.dumps(doc, sort_keys=True) == json.dumps(back, sort_keys=True)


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
    """CPU only, no GPU, no data. Each block constructs its red. The blocks import neither
    SpikeInterface nor torch, except the c0/control CPU dry runs at the end (`control_dry_run`)."""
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
    control_dry_run()


# ----------------------------------------------------------------------------------------------- main


def build_parser():
    p = argparse.ArgumentParser(prog="og1_sort", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser(
        "self-check",
        help="CPU only: every pinned definition and gate, with its red; the c0/control dry runs",
    )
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
