"""og1_sort -- the ONE sorter script of OG1 Stage 0b (A8, `specs/022-unified-brain-arc/evidence/og1-organoid-stream.md`).

It runs ONLY in the sort venv named by `OG1_SORT_VENV` (CPython 3.12; A8 D2), as a subprocess of
`organoid_ingest`'s sorted path. Nothing under `src/` and no test imports it: the 3.14t side HASHES it
(A8 D3, gate (f)). So the heavy imports (spikeinterface, kilosort, torch, h5py) live inside functions,
and the module itself imports only the stdlib and numpy.

Subcommands (A8 section 4 and 5):

    self-check                  CPU only, no GPU, no data: parsing, pin hash, ISI/FR, hand-off round-trip
    sort <raw.nwb> <out>        COMPUTE half of one file: G3 -> Kilosort4 -> motion -> metrics -> hand-off
    c0 <out>                    C0 synthetic calibration (A8 section 5; implemented by og1-0b-ctl)
    control <out>               the sorter control and its reds (A8 section 5; implemented by og1-0b-ctl)

Exit codes: 0 done, 3 refused (a gate or a pin said no; the reason is in sort.json and on stderr).

instrument_guard (A8 D3): no module-scope seeding (GT seeds live inside functions), no relative
`sys.path`, no module-scope `chdir`; CUDA and environment settings happen inside `main()`. The file must
`ast.parse` under 3.14t.
"""

import argparse
import hashlib
import json
import math
import pathlib
import sys

import numpy as np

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
    "analyzer": {"sparse": True, "max_spikes_per_unit": 500, "seed": 20261023},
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
#: Per-file fields of `sort.json`.
FILE_FIELDS = (
    "status",
    "rate_hz",
    "n_samples",
    "motion_peak_um",
    "g3",
    "pin_hash",
    "peak_vram_mib",
)


class Refused(Exception):
    """A gate or a pin refused the file: exit 3, never a crash."""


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


# distinct-from: instruments/carried_state_report.py::digest_of -- same canonical-JSON idea, but this
# tool runs in the 3.12 sort venv and must not import src/ (A8 D3), so it cannot reuse it.
def pin_components(params=None, script=HERE, lock=LOCK):
    """The three sha256 hex digests the pin is made of: this script's bytes, the lock's bytes, and the
    canonical JSON of the params. Gate (f) compares each one separately."""
    return {
        "script_sha256": hashlib.sha256(pathlib.Path(script).read_bytes()).hexdigest(),
        "lock_sha256": hashlib.sha256(pathlib.Path(lock).read_bytes()).hexdigest(),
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
        **{name: [float(v) for v in arrays[name]] for name in UNIT_FLOATS},
    }
    (out / "sort.json").write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")


def read_handoff(out):
    """(units, per_file) as `write_handoff` took them; the npz is loaded with allow_pickle=False."""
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
    probe:     (n_channels, 2) float array of electrode positions in um, from the NWB electrodes table.
    pin:       {"params": PARAMS, "pin_hash": str}.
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
    It measures values but chooses none: the rules are A8's."""
    raise NotImplementedError("run_c0 is og1-0b-ctl's (A8 section 5)")


def run_control(out, pin):
    """The sorter control (A8 section 5): G1/G2 (and G3 through `control_g3`), bars 1-6 with
    `exhaustive_gt=True`, reds R1-R6 plus (j)'s 2x-bound red, anti-vacuity, and the Tridesclous2
    cross-check. Returns the JSON-safe dict written to `tools/og1_sort_control.json` (per-arm metrics,
    every red's outcome, the pin hash and peak VRAM), with at least `{"pass": bool, "pin_hash": str}`."""
    raise NotImplementedError("run_control is og1-0b-ctl's (A8 section 5)")


# ----------------------------------------------------------------------------------------------- sort


def batch_samples(params, rate):
    """KS4 `batch_size` in samples from the pinned seconds; refuses until C0 has pinned it."""
    if params["batch_seconds"] is None:
        raise Refused("batch_seconds is not pinned yet (set by the approved C0 addendum)")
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
    """Kilosort4 through `run_sorter` with the pinned params; returns the sorting."""
    import spikeinterface.sorters as ss

    ks = dict(params["kilosort4"])
    ks["batch_size"] = batch_samples(params, recording.get_sampling_frequency())
    return ss.run_sorter(
        params["sorter"],
        recording,
        folder=str(folder),
        remove_existing_folder=True,
        verbose=False,
        **ks,
    )


def motion_peak_um(recording, folder, params):
    """Peak |displacement| in um over `estimate_motion` run in x and in y (A8 (j))."""
    import spikeinterface.preprocessing as spre

    peak = 0.0
    for d in params["motion"]["directions"]:
        motion = spre.compute_motion(
            recording,
            preset=params["motion"]["preset"],
            folder=str(pathlib.Path(folder) / d),
            overwrite=True,
            estimate_motion_kwargs={"direction": d},
        )
        for disp in motion.displacement:
            peak = max(peak, float(np.max(np.abs(disp))))
    return peak


def unit_table(sorting, recording, folder, params, n_samples, rate):
    """Per-unit hand-off columns: ascending trains, pinned ISI/FR, SI metrics and locations."""
    import spikeinterface as si

    a = params["analyzer"]
    analyzer = si.create_sorting_analyzer(
        sorting,
        recording,
        format="binary_folder",
        folder=str(folder),
        sparse=a["sparse"],
        overwrite=True,
    )
    analyzer.compute("random_spikes", max_spikes_per_unit=a["max_spikes_per_unit"], seed=a["seed"])
    analyzer.compute(["waveforms", "templates", "noise_levels", "spike_amplitudes"])
    analyzer.compute("unit_locations", method=params["unit_locations"]["method"])
    analyzer.compute("quality_metrics", metric_names=list(params["quality_metrics"]))
    qm = analyzer.get_extension("quality_metrics").get_data()
    loc = analyzer.get_extension("unit_locations").get_data()
    units = {"unit_id": [], "spike_samples": [], **{k: [] for k in UNIT_FLOATS}}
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
        for k in ("snr", "amplitude_cutoff", "presence_ratio"):
            units[k].append(float(qm.loc[uid, k]))
    return units


def sort_file(raw, out, params=None):
    """A8 section 4 COMPUTE for one raw NWB file; writes the hand-off into `out`.

    G3 runs first, on this file's map; a G3 failure writes `status: refused:g3` with the G3 metrics and
    no units, then raises Refused. Peak VRAM is torch's peak reserved memory over the whole call.
    """
    import torch

    params = PARAMS if params is None else params
    pin = {"params": params, "pin_hash": pin_hash(params)}
    out = pathlib.Path(out)
    recording = read_nwb(raw)
    rate = float(recording.get_sampling_frequency())
    n_samples = int(recording.get_num_samples())
    batch_samples(params, rate)
    per_file = {
        "status": "sorted",
        "rate_hz": rate,
        "n_samples": n_samples,
        "motion_peak_um": math.nan,
        "g3": None,
        "pin_hash": pin["pin_hash"],
        "peak_vram_mib": math.nan,
    }
    empty = {"unit_id": [], "spike_samples": [], **{k: [] for k in UNIT_FLOATS}}
    torch.cuda.reset_peak_memory_stats()
    g3 = control_g3(recording, np.asarray(recording.get_channel_locations(), dtype=float), pin)
    per_file["g3"] = g3
    if not g3["pass"]:
        per_file["status"] = "refused:g3"
        per_file["peak_vram_mib"] = torch.cuda.max_memory_reserved() / 2**20
        write_handoff(out, empty, per_file)
        raise Refused(f"G3 failed: {g3.get('reason', '')}")
    sorting = run_kilosort4(recording, out / "ks4", params)
    pre = preprocess(recording, params)
    per_file["motion_peak_um"] = motion_peak_um(pre, out / "motion", params)
    units = unit_table(sorting, pre, out / "analyzer", params, n_samples, rate)
    per_file["peak_vram_mib"] = torch.cuda.max_memory_reserved() / 2**20
    write_handoff(out, units, per_file)
    return per_file


# ----------------------------------------------------------------------------------------- self-check


def self_check():
    """CPU only, no GPU, no data. Each block constructs its red; returns the number of checks run."""
    import contextlib
    import io
    import tempfile

    n = 0
    p = build_parser()
    for argv, cmd in (
        (["self-check"], "self-check"),
        (["sort", "a.nwb", "o"], "sort"),
        (["c0", "o"], "c0"),
        (["control", "o"], "control"),
    ):
        assert p.parse_args(argv).cmd == cmd, argv
        n += 1
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            p.parse_args(["sort", "a.nwb"])
    except SystemExit:
        n += 1
    else:
        raise AssertionError("sort without <out> was accepted")

    h = pin_hash()
    assert h == pin_hash() and len(h) == 64
    changed = json.loads(json.dumps(PARAMS))
    changed["kilosort4"]["nblocks"] = 1
    assert pin_hash(changed) != h, "a params change did not move the pin"
    with tempfile.TemporaryDirectory() as t:
        alt = pathlib.Path(t) / "lock"
        alt.write_bytes(LOCK.read_bytes() + b"\n")
        assert pin_hash(lock=alt) != h, "a lock change did not move the pin"
    n += 3

    rate = 10_000.0  # threshold round(15.0) = 15 samples
    assert math.isnan(isi_violation_fraction([], rate))
    assert math.isnan(isi_violation_fraction([7], rate))
    assert isi_violation_fraction([0, 14], rate) == 1.0
    assert isi_violation_fraction([0, 15], rate) == 0.0
    assert isi_violation_fraction([0, 3, 100, 110, 1000], rate) == 0.5
    assert isi_violation_fraction(np.array([0, 15], np.int64), 20_000.0) == 1.0  # 30-sample bar
    try:
        isi_violation_fraction([10, 5, 40], rate)
    except ValueError:
        pass
    else:
        raise AssertionError("an unsorted train was accepted")
    assert firing_rate_hz(0, 6_000_000, rate) == 0.0
    assert firing_rate_hz(1, 6_000_000, rate) == 1 / 600.0
    assert firing_rate_hz(3, 5, 7.0) == 3 / (5 / 7.0)
    n += 10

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
    }
    with tempfile.TemporaryDirectory() as t:
        write_handoff(t, units, per_file)
        got, got_file = read_handoff(t)
    assert got["unit_id"].tolist() == units["unit_id"]
    assert len(got["spike_samples"]) == 3
    for a, b in zip(got["spike_samples"], units["spike_samples"], strict=True):
        assert a.dtype == np.int64 and np.array_equal(a, b)
    for name in UNIT_FLOATS:
        want = np.asarray(units[name], dtype=np.float64)
        assert np.array_equal(got[name], want, equal_nan=True), name
        assert np.array_equal(np.asarray(got_file["units"][name]), want, equal_nan=True), name
    assert {k: got_file[k] for k in FILE_FIELDS} == per_file
    moved = [t.copy() for t in units["spike_samples"]]
    moved[0][1] += 1
    assert not np.array_equal(np.concatenate(moved), np.concatenate(got["spike_samples"]))
    with tempfile.TemporaryDirectory() as t:
        write_handoff(t, {k: [] for k in ("unit_id", "spike_samples", *UNIT_FLOATS)}, per_file)
        got, _ = read_handoff(t)
        assert got["unit_id"].size == 0 and got["spike_samples"] == []
    try:
        bad = dict(units, snr=[1.0])
        with tempfile.TemporaryDirectory() as t:
            write_handoff(t, bad, per_file)
    except ValueError:
        pass
    else:
        raise AssertionError("a short per-unit column was accepted")
    n += 5

    try:
        batch_samples(dict(PARAMS, batch_seconds=None), rate)
    except Refused:
        pass
    else:
        raise AssertionError("sort ran with no pinned batch_seconds")
    assert batch_samples(dict(PARAMS, batch_seconds=2.0), rate) == 20_000
    n += 2
    return n


# ----------------------------------------------------------------------------------------------- main


def build_parser():
    p = argparse.ArgumentParser(prog="og1_sort", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("self-check", help="CPU only: parsing, pin hash, ISI/FR, hand-off round-trip")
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
        print(f"og1_sort self-check: {self_check()} checks green; pin_hash {pin_hash()}")
        return 0
    pin = {"params": PARAMS, "pin_hash": pin_hash()}
    try:
        if args.cmd == "sort":
            result = sort_file(args.raw, args.out)
        elif args.cmd == "c0":
            result = run_c0(args.out, pin)
        else:
            result = run_control(args.out, pin)
    except Refused as e:
        print(f"og1_sort {args.cmd}: REFUSED: {e}", file=sys.stderr)
        return 3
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
