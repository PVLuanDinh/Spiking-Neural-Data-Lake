"""organoid_ingest -- OG1 Stage 0: public organoid spike-sorted NWB files -> one npz per recording.

Frozen pre-registration: specs/022-unified-brain-arc/evidence/og1-organoid-stream.md section 2.
Data: DANDI 001603 version 0.260923.0623 (CC-BY-4.0), subjects HO1-HO8, the spike-sorted file of every
session (never `_ecephys`). The pin `tools/og1_dandi_pin.json` lists every file with its size and
`dandi:sha2-256`. This module reads a pinned file through four refusal gates and writes the artifact
the census reads. It never touches a Brain or the lake (P4b): "the lake is what the brain LEARNED;
this is what an electrode saw".

OFFLINE DOWNLOAD (this module does NO networking). One `curl -L --fail -o <data>/nwb/<name>
https://api.dandiarchive.org/api/assets/<asset_id>/download/` per pin entry, where <name> is the pin
path with "/" replaced by "__" (`sub-HO1__sub-HO1_ses-20250924T002125.nwb`); `pin_assets()` lists the
asset ids. About 0.64 GB for the 24 files.

GATES. Each is a refusal (`IngestRefused`, reused from `growth/h01_ingest`: it already carries
`.readings`, so a refusal arrives with the evidence of every gate) and a refusal yields no artifact.
  (a) LICENSE   the pin's DANDI license passes `ingest_guard.license_ok` (deny-by-default).
  (b) BYTES     streamed sha256 and size equal the pin, BEFORE h5py opens the file.
  (c) INDEX     `spike_times_index` non-decreasing, last entry == len(spike_times), >= 1 unit; every
                spike time finite and >= 0 (Amendment A4.8); the units table carries one finite
                `x_pos` and `y_pos` per unit (a file without them is refused).
  (d) TIME UNITS  of the TIME_READINGS (seconds, ms, samples at 20 or 10 kHz) the declared-seconds reading puts the
                last spike closest to the recording span the file records, and no spike lies at or
                past that span (Amendment A4.8).
  (e') REPRODUCE THE DEPOSITORS' BINNING (Amendment A1.1 replaced the frozen (e): the papers publish no
                per-recording unit count). The 1 ms raster `t_spk_mat` is rebuilt from the units table,
                row = floor((t - starting_time) x rate - 0.5) (Amendment A2.1: the depositors' MATLAB 1-based
                round; A1.1's plain floor was the instrument's defect), columns in units-table order, and
                must equal the stored one cell for cell. Extremum rule: plain floor, round-half-even,
                floor(x + 0.5) and a one-column unit-order shift must each agree strictly less. A mismatch is refused with its fraction and cells; nothing
                is tuned.
DUPLICATES (A1.2). Within a subject, files whose decoded `spike_times` and `spike_times_index` are exactly
equal are duplicates; the lexicographically first session id is kept. `session_manifest` writes
`og1_sessions.json` (npz, subject, session, split, source_sha256, units, duration_s, duplicate_of,
dup_timestamps, out_of_order); the last two count, per file, the within-unit equal-timestamp pairs and
the within-unit decreasing steps (disclosed, never a refusal).

THE RECORDED SPAN. These files carry no `obs_intervals` and no devices. What they record is a binned
raster, `processing/curated_binning/t_spk_mat` (time_bins x units, `starting_time.rate` = 1000 Hz);
gate (d)'s duration is `(time_bins + 0.5) / rate` (Amendment A5.1): the upper edge of the raster under
the A2.1 row rule, row = floor(t x rate - 0.5), so a spike is out of span iff its row is >= time_bins. It is
the depositors' own span, stored beside the spikes.

ARTIFACT (interface contract of the OG1 brief): `og1_<subject>_<session-id>.npz`, `np.savez`, loadable
with `allow_pickle=False`: spike_times f8 (seconds, all units in NWB order), spike_times_index i8 (NWB
cumulative END index), x_pos / y_pos f8 (one per unit, NWB order; Amendment A4.8), duration_s f8 0-d,
subject / session / source_sha256 0-d unicode.

STAGE 0b, THE SORTED KIND (Amendment A8 of the same evidence file). The pin `tools/og1_dandi_pin_0b.json`
holds 120 `role: retest` files of DANDI 001872 and the 2 `role: bridge` raw files of 001603 (HO1, HO4). A
raw file goes through (b)=(g) bytes, (a) licence, (l) endpoint and format, then the sorter subprocess
(`$OG1_SORT_VENV` python `tools/og1_sort.py sort`, hashed and never imported: A8 D3), then VERIFY: (h)
control, (c) index, (d) span at 10/20 kHz, (i) unit quality with the exact ISI/FR recompute, (j) drift,
(k) positions, and (e'') round-trip. (f) tool pin and (n) overlap run once per campaign, and (m) keeps the
completed runs an exact prefix of A8 section 3's order. The re-test writes `og1b_*` to `data/organoid_0b/`,
which is SEALED: `load_0b` refuses until og1-organoid-stream.md holds the NULL-RECORD A8 section 8 names,
and no other src/tools/tests file may name the directory or prefix (the static seal check). The bridge
writes `og1bb_*` to `data/organoid_bridge/` (DEV, `load_bridge`).

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.organoid_ingest            # self-check
  ... organoid_ingest --convert <data dir>   # gates + npz for the 24 pinned files (data dir/nwb -> data
                                           # dir) + og1_sessions.json (duplicate grouping)
  ... organoid_ingest --sorted retest|bridge <data dir>   # Stage 0b ordered driver (data dir/nwb -> data/...)
"""

from __future__ import annotations

import ast
import functools
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

from snn_data_lake.growth.h01_ingest import IngestRefused
from snn_data_lake.sensorimotor.ingest_guard import license_ok

REPO = Path(__file__).resolve().parents[3]
PIN_PATH = REPO / "tools" / "og1_dandi_pin.json"

#: CC-BY-4.0 attribution for the deposited data and the three papers its description names.
ATTRIBUTION = (
    "DANDI 001603 v0.260923.0623, van der Molen et al., CC-BY-4.0; recordings of Sharf et al. 2022 "
    "Nat Commun doi:10.1038/s41467-022-32115-4 (HO1-HO4), Alam El Din et al. 2025 Commun Biol "
    "doi:10.1038/s42003-025-08632-5 (HO5-HO8); analysis paper van der Molen et al. 2025 Nat "
    "Neurosci doi:10.1038/s41593-025-02111-0."
)

#: The readings of a spike-time unit gate (d) tells apart: multiplier to seconds. 10 kHz is A8 section 4's
#: addition for the sorted kind (its raw files sample at 10 or 20 kHz).
TIME_READINGS = {
    "seconds": 1.0,
    "milliseconds": 1e-3,
    "samples_20khz": 1.0 / 20000.0,
    "samples_10khz": 1.0 / 10000.0,
}

_CHUNK = 1 << 20
_SPAN_ROOT = "processing"


def _open_h5(path):
    """The one place h5py opens a file (a test patches it to prove gate (b) runs first)."""
    import h5py

    return h5py.File(str(path), "r")


# =============================================================================================
# The pin
# =============================================================================================
def load_pin(path=None):
    return json.loads(Path(path or PIN_PATH).read_text(encoding="utf-8"))


def pin_assets(pin=None):
    return list((pin or load_pin())["assets"])


def check_pin_against_freeze(pin, freeze):
    """The tracked pin must equal the freeze-time census on every path and sha256 (and on size, to
    the census's 0.1 MB precision: it stored sizes only as rounded MB). A difference is a STOP and
    never an edit to make them agree. `freeze` is the census list ({path, MB, sha})."""
    fz = {f["path"]: f for f in freeze}
    got = {a["path"]: a for a in pin["assets"]}
    diffs = []
    for p in sorted(set(fz) | set(got)):
        if p not in fz or p not in got:
            diffs.append(f"{p}: in {'pin' if p in got else 'freeze'} only")
            continue
        if fz[p]["sha"] != got[p]["sha256"]:
            diffs.append(f"{p}: sha256 {got[p]['sha256'][:12]} != freeze {fz[p]['sha'][:12]}")
        if abs(got[p]["size"] / 1e6 - fz[p]["MB"]) > 0.051:
            diffs.append(f"{p}: size {got[p]['size']} B vs freeze {fz[p]['MB']} MB")
    if diffs:
        raise IngestRefused(f"pin != freeze census on {len(diffs)} item(s): {diffs[:3]}")
    return len(got)


def session_id(path):
    """`sub-HO2/sub-HO2_ses-20250916T190927_obj-1s1jcwl.nwb` -> `20250916T190927_obj-1s1jcwl`."""
    m = re.search(r"_ses-(.+?)\.nwb$", str(path))
    if not m:
        raise IngestRefused(f"cannot read a session id from {path!r}")
    return m.group(1)


def local_name(entry):
    return entry["path"].replace("/", "__")


def artifact_name(entry):
    return f"og1_{entry['subject']}_{session_id(entry['path'])}.npz"


# =============================================================================================
# Gates
# =============================================================================================
def license_id(pin):
    """DANDI's SPDX string (`spdx:CC-BY-4.0`) -> the allowlist's form (`cc-by-4.0`); '' if absent."""
    raw = pin.get("license") or ""
    return str(raw).split(":")[-1].strip().lower()


def gate_license(pin):
    """(a) The pin's license passes the tree's deny-by-default allowlist."""
    lid = license_id(pin)
    if not license_ok(lid):
        raise IngestRefused(
            f"(a) license {pin.get('license')!r} refused by ingest_guard.license_ok"
        )
    return lid


def stream_sha256(path):
    h = hashlib.sha256()
    n = 0
    with open(path, "rb") as fh:
        while True:
            b = fh.read(_CHUNK)
            if not b:
                break
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def gate_bytes(path, entry):
    """(b) Streamed sha256 and size equal the pin. Runs BEFORE h5py opens the file."""
    sha, n = stream_sha256(path)
    if n != entry["size"] or sha != entry["sha256"]:
        raise IngestRefused(
            f"(b) {Path(path).name}: {n} B sha256 {sha[:16]} != pinned {entry['size']} B "
            f"{entry['sha256'][:16]}"
        )
    return sha


def read_units(h5):
    """The NWB units table's two datasets, as float64 / int64 (the file may store the index as
    uint16, which silently wraps past 65535 spikes -- gate (c) turns a wrap into a refusal)."""
    import numpy as np

    if (
        "units" not in h5
        or "spike_times" not in h5["units"]
        or "spike_times_index" not in h5["units"]
    ):
        raise IngestRefused("(c) no units/spike_times + units/spike_times_index in the file")
    return (
        np.asarray(h5["units/spike_times"][()], dtype=np.float64),
        np.asarray(h5["units/spike_times_index"][()], dtype=np.int64),
    )


def read_positions(h5, n_units):
    """(c) The units table's `x_pos` / `y_pos` as float64, one finite value per unit in table order.
    A file whose units table lacks either column is refused (Amendment A4.8)."""
    import numpy as np

    out = []
    for key in ("x_pos", "y_pos"):
        if "units" not in h5 or key not in h5["units"]:
            raise IngestRefused(f"(c) the units table has no {key}: the census needs positions")
        v = np.asarray(h5["units"][key][()], dtype=np.float64)
        if v.shape != (n_units,):
            raise IngestRefused(f"(c) {key} has shape {v.shape}, expected ({n_units},)")
        if not bool(np.all(np.isfinite(v))):
            raise IngestRefused(f"(c) {key} holds a non-finite value")
        out.append(v)
    return out[0], out[1]


def order_counts(spike_times, index):
    """`(dup_timestamps, out_of_order)`: within-unit consecutive equal steps and decreasing steps. The
    step across a unit boundary is not a within-unit step."""
    import numpy as np

    if len(spike_times) < 2:
        return 0, 0
    d = np.diff(spike_times)
    keep = np.ones(len(d), dtype=bool)
    edges = np.asarray(index[:-1], dtype=np.int64)
    keep[edges[(edges > 0) & (edges < len(spike_times))] - 1] = False
    return int(np.count_nonzero((d == 0) & keep)), int(np.count_nonzero((d < 0) & keep))


def gate_index(spike_times, index):
    """(c) At least one unit; index non-decreasing; last entry == len(spike_times); every spike time
    finite and >= 0."""
    import numpy as np

    n = len(index)
    if n < 1:
        raise IngestRefused("(c) zero units (the silently-empty trap)")
    if n > 1 and bool(np.any(np.diff(index) < 0)):
        raise IngestRefused("(c) spike_times_index decreases")
    if int(index[0]) < 0:
        raise IngestRefused("(c) spike_times_index starts negative")
    if int(index[-1]) != len(spike_times):
        raise IngestRefused(
            f"(c) last index {int(index[-1])} != len(spike_times) {len(spike_times)} "
            "(truncated or wrapped index)"
        )
    if not bool(np.all(np.isfinite(spike_times))):
        raise IngestRefused("(c) a spike time is not finite")
    if len(spike_times) and float(spike_times.min()) < 0.0:
        raise IngestRefused(f"(c) a spike time is negative ({float(spike_times.min()):.6g} s)")
    return n


def recorded_span(h5):
    """`(duration_s, where)` from the file's own time series: (bins + 0.5) / rate of the first
    `processing/*/*` series that has a `data` and a `starting_time.rate`. Refuses when none."""
    root = h5.get(_SPAN_ROOT)
    if root is not None:
        for mod in root:
            for name in root[mod]:
                grp = root[mod][name]
                if "data" in grp and "starting_time" in grp:
                    rate = grp["starting_time"].attrs.get("rate")
                    if rate:
                        n = int(grp["data"].shape[0])
                        t0 = float(grp["starting_time"][()])
                        return (
                            (n + 0.5) / float(rate),
                            f"{_SPAN_ROOT}/{mod}/{name}",
                            t0,
                            float(rate),
                        )
    raise IngestRefused("(d) the file records no recording span to compare against")


def gate_time_units(spike_times, duration_s):
    """(d) Of every `TIME_READINGS` reading, the declared seconds reading puts the last
    spike STRICTLY closest to the recorded span, and no spike lies at or past the span. Returns every
    reading's distance."""
    if len(spike_times) == 0:
        raise IngestRefused("(d) no spikes: nothing to compare to the recorded span")
    last = float(spike_times.max())
    dist = {k: abs(last * m - duration_s) for k, m in TIME_READINGS.items()}
    best = min(dist, key=dist.get)
    if best != "seconds" or sum(v == dist["seconds"] for v in dist.values()) > 1:
        raise IngestRefused(
            f"(d) last spike {last:.6g} fits {best!r}, not seconds, against span {duration_s:.6g} s "
            f"(distances {dist})"
        )
    if last >= duration_s:
        raise IngestRefused(
            f"(d) last spike {last:.6g} s is at or past the recorded span {duration_s:.6g} s"
        )
    return {"last_spike": last, "distance_s": dist}


#: The row a spike lands in, from x = (t - starting_time) x rate. "declared" is Amendment A2.1: the
#: depositors' MATLAB `raster(round(t x rate), u) = 1` with 1-based rows, i.e. floor(x - 0.5); the
#: other three are the alternatives the extremum rule must find strictly worse.
ROW_RULES = ("declared", "floor", "round", "floor_plus_half")


def _rows(x, mode):
    import numpy as np

    if mode not in ROW_RULES:
        raise ValueError(f"unknown row rule {mode!r}")
    return {
        "declared": lambda: np.floor(x - 0.5),
        "floor": lambda: np.floor(x),
        "round": lambda: np.rint(x),
        "floor_plus_half": lambda: np.floor(x + 0.5),
    }[mode]()


def rebuild_raster(spikes, index, n_bins, rate, t0=0.0, mode="declared"):
    """The depositors' binary raster rebuilt from the units table: bool (n_bins, n_units), cell 1 iff
    the unit has >= 1 spike in the row. `mode` picks the row rule from `ROW_RULES`; the declared one is
    floor((t - t0) x rate - 0.5). Spikes whose row falls outside [0, n_bins) (a row below 0 is a spike
    before 0.5 ms) are not drawn, as the stored raster does not draw them."""
    import numpy as np

    n_units = len(index)
    unit = np.repeat(np.arange(n_units), np.diff(np.concatenate([[0], index])))
    x = (spikes - t0) * rate
    b = _rows(x, mode).astype(np.int64)
    keep = (b >= 0) & (b < n_bins)
    out = np.zeros((n_bins, n_units), dtype=bool)
    out[b[keep], unit[keep]] = True
    return out


def gate_reproduce(spikes, index, stored, t0, rate, max_cells=10):
    """(e') The stored raster equals the declared rebuild EXACTLY, and plain floor, round-half-even,
    floor(x + 0.5) and a one-column unit-order shift (either way) each agree strictly less. Returns
    every agreement; refuses otherwise."""
    import numpy as np

    n_bins, n_cols = stored.shape
    if n_cols != len(index):
        raise IngestRefused(
            f"(e') raster has {n_cols} columns but the units table has {len(index)}"
        )
    stored = stored != 0
    declared = rebuild_raster(spikes, index, n_bins, rate, t0, "declared")

    def frac(a):
        return 1.0 - float(np.count_nonzero(a != stored)) / stored.size

    bad = np.argwhere(declared != stored)
    agree = {
        "declared": frac(declared),
        "floor": frac(rebuild_raster(spikes, index, n_bins, rate, t0, "floor")),
        "round": frac(rebuild_raster(spikes, index, n_bins, rate, t0, "round")),
        "floor_plus_half": frac(rebuild_raster(spikes, index, n_bins, rate, t0, "floor_plus_half")),
        "shift_plus1": frac(np.roll(declared, 1, axis=1)),
        "shift_minus1": frac(np.roll(declared, -1, axis=1)),
    }
    readings = {
        "agreement": agree,
        "mismatch_cells": int(len(bad)),
        "mismatch_fraction": 1.0 - agree["declared"],
    }
    if len(bad):
        raise IngestRefused(
            f"(e') rebuilt raster != stored in {len(bad)} of {stored.size} cells "
            f"(fraction {readings['mismatch_fraction']:.3g}); first (bin, col): "
            f"{[tuple(int(v) for v in c) for c in bad[:max_cells]]}",
            readings,
        )
    rivals = ("floor", "round", "floor_plus_half", "shift_plus1", "shift_minus1")
    worse = [k for k in rivals if not agree[k] < agree["declared"]]
    if worse:
        raise IngestRefused(
            f"(e') the convention is not decided by the data: {worse} agree as well as the declared rule ({agree})",
            readings,
        )
    return readings


def device_strings(h5):
    """Every device-like string the file carries (`general/devices`, `general/extracellular_ephys`).
    The freeze records the HO5-HO8 device as 'MaxTwo, secondhand'; a mismatch is disclosed here,
    never a refusal."""
    out = []
    gen = h5.get("general")
    if gen is not None:
        for k in ("devices", "extracellular_ephys"):
            if k in gen:
                out += [f"{k}/{n}" for n in gen[k]]
    return out


# =============================================================================================
# Ingest one file / all files
# =============================================================================================
def ingest_file(path, entry, pin, out_dir=None):
    """Gates (a)-(d) on one pinned file, then (and only then) the npz. Returns the readings dict.
    A refusal raises `IngestRefused` carrying the readings gathered so far; nothing is written."""
    import numpy as np

    readings = {"file": entry["path"], "subject": entry["subject"]}
    try:
        readings["a_license"] = gate_license(pin)
        readings["source_sha256"] = gate_bytes(path, entry)
        h5 = _open_h5(path)
        try:
            spikes, index = read_units(h5)
            readings["n_units"] = gate_index(spikes, index)
            x_pos, y_pos = read_positions(h5, readings["n_units"])
            dur, where, t0, rate = recorded_span(h5)
            if t0 != 0.0:
                # gate (d) compares absolute spike times with the span, (e') rebuilds rows from t - t0: the
                # two agree only at t0 = 0, which every pinned file has (og1-int #4829, review F5)
                raise IngestRefused(
                    f"(d) the span starts at {t0} s, not 0: (d) and (e') would disagree"
                )
            readings.update(duration_s=dur, span_from=where, span_start_s=t0, span_rate_hz=rate)
            readings["d_time_units"] = gate_time_units(spikes, dur)
            readings["e_reproduce"] = gate_reproduce(
                spikes, index, np.asarray(h5[where + "/data"][()]), t0, rate
            )
            readings["devices"] = device_strings(h5) or "none recorded in the file"
            readings["institution"] = _text(h5, "general/institution")
        finally:
            h5.close()
    except IngestRefused as e:
        raise IngestRefused(str(e), readings) from None
    out = Path(out_dir or ".") / artifact_name(entry)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        out,
        spike_times=spikes,
        spike_times_index=index,
        x_pos=x_pos,
        y_pos=y_pos,
        duration_s=np.float64(readings["duration_s"]),
        subject=np.array(entry["subject"]),
        session=np.array(session_id(entry["path"])),
        source_sha256=np.array(readings["source_sha256"]),
    )
    readings["artifact"] = out.name
    return readings


def _text(h5, key):
    try:
        v = h5[key][()]
        return v.decode("utf-8") if isinstance(v, bytes) else str(v)
    except KeyError:
        return None


def convert_all(data_dir, pin=None, only=None):
    """Run the gates on every pinned file under `<data_dir>/nwb`, write the npz beside it. A refused
    file is recorded with its reason and no artifact; the run continues so every file is reported."""
    pin = pin or load_pin()
    data_dir = Path(data_dir)
    rows = []
    for entry in pin["assets"]:
        if only and entry["subject"] not in only:
            continue
        try:
            rows.append(
                {
                    "outcome": "ok",
                    **ingest_file(data_dir / "nwb" / local_name(entry), entry, pin, data_dir),
                }
            )
        except IngestRefused as e:
            rows.append({"outcome": "REFUSED", "reason": str(e), **e.readings})
    return rows


def session_manifest(out_dir, rows, pin=None):
    """A1.2: `og1_sessions.json` beside the npz. Per subject, sessions sorted by id; a file whose
    decoded arrays equal a kept file's is a duplicate of it (`duplicate_of` = that kept session id).
    Counts that agree with different arrays stay DISTINCT. Only files that converted are listed."""
    import numpy as np

    pin = pin or load_pin()
    split = {a["subject"]: a["split"] for a in pin["assets"]}
    out_dir = Path(out_dir)
    ok = sorted(
        (r for r in rows if r["outcome"] == "ok"), key=lambda r: (r["subject"], r["artifact"])
    )
    kept = {}
    manifest = []
    for r in ok:
        with np.load(out_dir / r["artifact"], allow_pickle=False) as z:
            st, ix = z["spike_times"], z["spike_times_index"]
            session = str(z["session"])
        dups, ooo = order_counts(st, ix)
        dup = None
        for k_session, k_st, k_ix in kept.setdefault(r["subject"], []):
            if np.array_equal(st, k_st) and np.array_equal(ix, k_ix):
                dup = k_session
                break
        if dup is None:
            kept[r["subject"]].append((session, st, ix))
        manifest.append(
            {
                "npz": r["artifact"],
                "subject": r["subject"],
                "session": session,
                "split": split[r["subject"]],
                "source_sha256": r["source_sha256"],
                "units": r["n_units"],
                "duration_s": r["duration_s"],
                "duplicate_of": dup,
                "dup_timestamps": dups,
                "out_of_order": ooo,
            }
        )
    (out_dir / "og1_sessions.json").write_text(
        json.dumps(manifest, indent=1) + "\n", encoding="utf-8"
    )
    return manifest


# =============================================================================================
# Stage 0b: the sorted kind (Amendment A8 -- DANDI 001872 re-test + the 001603 HO1/HO4 bridge)
# =============================================================================================
#: Where the sorted kind writes. The re-test pair is SEALED (A8 section 8; the static seal check is A8
#: section 7's `seal` gate): the static seal check refuses
#: its two strings in any other src/, tools/, tests/ or run_selfchecks.py file, so tests and callers use
#: these constants, never the literals. The bridge pair is DEV and unsealed.
OG1B_DIR = "data/organoid_0b/"
OG1B_PREFIX = "og1b_"
BRIDGE_DIR = "data/organoid_bridge/"
BRIDGE_PREFIX = "og1bb_"
_SEAL_NEEDLES = (OG1B_DIR.removeprefix("data/").encode(), OG1B_PREFIX.encode())

PIN_0B_PATH = REPO / "tools" / "og1_dandi_pin_0b.json"
SORT_SCRIPT = REPO / "tools" / "og1_sort.py"
SORT_LOCK = REPO / "tools" / "og1_sort.lock"
CONTROL_PATH = REPO / "tools" / "og1_sort_control.json"
EVIDENCE = "specs/022-unified-brain-arc/evidence/og1-organoid-stream.md"
#: The text whose first commit is A8's landing commit; re-derived each read, so a rebase cannot strand it.
A8_HEADING = "## Amendment A8,"
NULL_METHOD_RE = r"og1_succession_w[0-9]+ms"

#: A8 section 3's content-blind order.
ORDER_SEED = 20261023
ORDER_AGES = ("P52D", "P57D", "P71D", "P75D")
ELIGIBLE_PREFIX = "sub-sample-well"
#: A8 section 2.3: null ticks per grid W (ms), from the Stage 0 manifest's HO5-HO8 durations.
NULL_TICKS = {5: 479_987, 10: 239_993, 20: 119_995, 50: 47_997}
PASS_X, STOP_X = 10, 11
SORTED_RATES_HZ = (10000.0, 20000.0)
#: 10 consecutive G3 refusals halt the campaign as CONTROL FAIL (G3) (A8 section 11).
G3_RUN_LIMIT = 10

#: (l) The HDF5 filters the sort venv decodes losslessly: HDF5's built-in deflate / shuffle / fletcher32
#: and the hdf5plugin lossless codecs. Chosen, not derived; a lossy filter (scaleoffset, zfp, sz) or an
#: unknown id is refused before the sorter ever runs.
SUPPORTED_FILTERS = {
    1: "deflate",
    2: "shuffle",
    3: "fletcher32",
    32001: "blosc",
    32004: "lz4",
    32008: "bitshuffle",
    32015: "zstd",
    32026: "blosc2",
}

#: The hand-off (A8 section 4), as `tools/og1_sort.py::write_handoff` writes it. Mirrored, never imported
#: (A8 D3); the self-check compares both tuples with the tool's own, read by `ast`, whenever the tool exists.
UNIT_FLOATS = (
    "x_um",
    "y_um",
    "isi_violation_fraction",
    "firing_rate_hz",
    "snr",
    "amplitude_cutoff",
    "presence_ratio",
)
#: The tool's exit code for a refusal that wrote sort.json (`og1_sort.EXIT_REFUSED`).
EXIT_REFUSED = 3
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
#: The C0 sidecar beside the tool (`og1_sort.C0_KEYS`, ruling #4848): the values C0 sets, null until the
#: approved C0 addendum writes them; `pin_final` covers them, `pin_c0` does not.
C0_KEYS = ("batch_seconds", "drift_bound_um")
_PER_FILE_FINITE = ("rate_hz", "n_samples", "motion_peak_um", "peak_vram_mib")

#: (i) per-unit quality (A8 section 7). Each passes on a finite value only; a NaN fails that unit alone.
ISI_MAX, FR_MIN_HZ, SNR_MIN, AMP_CUTOFF_MAX, PRESENCE_MIN = 0.01, 0.05, 5.0, 0.1, 0.8
DRIFT_MARGIN_UM = 2.5

#: The sort venv's installed distributions, `pip freeze --all` without pip (the venv has none).
_FREEZE_CODE = (
    "import importlib.metadata as m\n"
    "print('\\n'.join(f\"{d.metadata['Name']}=={d.version}\" for d in m.distributions()))"
)


class InstrumentRefusal(IngestRefused):
    """HALT with no verdict: OOM, pin drift, a tool crash, a non-finite per-file value, a transfer fault
    (A8 section 11). The file is not consumed from the prefix; a fix that changes any pin re-runs it all."""


def load_pin_0b(path=None):
    return json.loads(Path(path or PIN_0B_PATH).read_text(encoding="utf-8"))


def session_stamp(path):
    """`..._ses-20260622T185903_ecephys.nwb` -> `20260622T185903`, the stamp alone (gate (n) compares it)."""
    m = re.search(r"_ses-([0-9]{8}T[0-9]{6})", str(path))
    if not m:
        raise IngestRefused(f"cannot read a session stamp from {path!r}")
    return m.group(1)


def sorted_artifact_name(entry, prefix):
    return f"{prefix}{entry['subject']}_{session_stamp(entry['path'])}.npz"


def bins(duration_s, w_ms):
    """A8 section 2.2: the one bin count (the partial last bin dropped)."""
    return round(duration_s * 1_000_000) // (w_ms * 1000)


def retest_order(pin):
    """A8 section 3's order over the 96 eligible `role: retest` assets, content-blind. One subject is one
    well (`sample-well014`), so the well key is the subject; it sorts as the well number does."""
    by_well = {}
    for a in pin["assets"]:
        if a["role"] != "retest" or not a["path"].startswith(ELIGIBLE_PREFIX):
            continue
        if a["age"] in by_well.setdefault(a["subject"], {}):
            raise IngestRefused(f"(m) {a['subject']} carries age {a['age']} twice")
        by_well[a["subject"]][a["age"]] = a
    rng = random.Random(ORDER_SEED)
    wells = sorted(by_well)
    rng.shuffle(wells)
    ages = list(ORDER_AGES)
    rng.shuffle(ages)
    return [by_well[w][ages[(i + r) % 4]] for r in range(4) for i, w in enumerate(wells)]


def gate_overlap(pin, stage0_pin):
    """(n) retest: no sha, session stamp or subject shared with the Stage 0 assets. bridge: its subject equals
    its paired Stage 0 DEV sorted asset's subject. Runs on the pins, before any download."""
    s0 = stage0_pin["assets"]
    shas = {a["sha256"] for a in s0}
    stamps = {session_stamp(a["path"]) for a in s0}
    subjects = {a["subject"] for a in s0}
    by_id = {a["asset_id"]: a for a in s0}
    n = {"retest": 0, "bridge": 0}
    for e in pin["assets"]:
        if e["role"] == "retest":
            shared = {
                "sha": e["sha256"] in shas,
                "session": session_stamp(e["path"]) in stamps,
                "subject": e["subject"] in subjects,
            }
            if any(shared.values()):
                hit = [k for k, v in shared.items() if v]
                raise IngestRefused(f"(n) {e['path']} shares {hit} with the Stage 0 assets")
        elif e["role"] == "bridge":
            paired = by_id.get(e.get("paired_sorted_asset_id"))
            if paired is None or paired["subject"] != e["subject"]:
                raise IngestRefused(
                    f"(n) bridge {e['path']}: subject {e['subject']!r} != its paired Stage 0 asset's "
                    f"{paired['subject'] if paired else None!r}"
                )
        else:
            raise IngestRefused(f"(n) {e['path']}: unknown role {e.get('role')!r}")
        n[e["role"]] += 1
    return n


# --------------------------------------------------------------------------- (f) the tool pin
# distinct-from: instruments/carried_state_report.py::digest_of -- default separators (", ", ": "), so its bytes
# differ from the tool's compact canonical JSON; reusing it would hash a different text than pin_hash() does.
# distinct-from: instruments/joint_mask_search.py::mask_digest -- same compact form, but it digests one fixed dict
def canonical_json(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":"))


def _sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def tool_literal(name, script=SORT_SCRIPT):
    """The tool's module-level literal `name`, read by `ast` from its bytes: the tool is hashed and parsed,
    never imported (A8 D3)."""
    try:
        tree = ast.parse(Path(script).read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Assign) and [getattr(t, "id", None) for t in node.targets] == [
                name
            ]:
                return ast.literal_eval(node.value)
    except (OSError, SyntaxError, ValueError, TypeError, RecursionError, MemoryError) as e:
        raise InstrumentRefusal(f"(f) cannot read {name} from {Path(script).name}: {e}") from None
    raise InstrumentRefusal(f"(f) {Path(script).name} has no module-level {name} literal")


def load_c0(script=SORT_SCRIPT):
    """The C0 sidecar `og1_sort_c0.json` beside `script`: exactly `C0_KEYS`, values possibly null."""
    path = Path(script).with_name("og1_sort_c0.json")
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise InstrumentRefusal(f"(f) the C0 sidecar is unreadable: {e}") from None
    if not isinstance(values, dict) or set(values) != set(C0_KEYS):
        raise InstrumentRefusal(f"(f) the C0 sidecar's keys must be exactly {C0_KEYS}")
    return values


def tool_pin(script=SORT_SCRIPT, lock=SORT_LOCK):
    """The two pins `og1_sort.pin_c0()` / `pin_final()` compute (ruling #4848): pin_c0 = sha256 over the
    script, lock and canonical-JSON PARAMS digests, each followed by a newline; pin_final = the same over
    those three plus the canonical-JSON C0 sidecar's digest. Script and lock bytes are hashed with CRLF
    read as LF (ruling #4789 (2)), so a checkout's line endings never move a pin."""
    c0 = load_c0(script)
    try:
        c = {
            "script_sha256": _sha256_bytes(Path(script).read_bytes().replace(b"\r\n", b"\n")),
            "lock_sha256": _sha256_bytes(Path(lock).read_bytes().replace(b"\r\n", b"\n")),
            "params_sha256": _sha256_bytes(
                canonical_json(tool_literal("PARAMS", script)).encode("ascii")
            ),
            "c0_sha256": _sha256_bytes(canonical_json(c0).encode("ascii")),
        }
    except OSError as e:
        raise InstrumentRefusal(f"(f) {e}") from None

    def digest(keys):
        return _sha256_bytes("".join(c[k] + "\n" for k in keys).encode("ascii"))

    three = ("script_sha256", "lock_sha256", "params_sha256")
    return {**c, "c0": c0, "pin_c0": digest(three), "pin_final": digest((*three, "c0_sha256"))}


def _pep503(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def name_versions(text):
    """`name==version` lines (a lock's or a freeze's) -> the normalised set; hash and comment lines skipped."""
    out = set()
    for line in text.splitlines():
        m = re.match(r"([A-Za-z0-9][A-Za-z0-9._-]*)==(\S+)", line)
        if m:
            out.add(f"{_pep503(m.group(1))}=={m.group(2)}")
    return out


def sort_python(venv=None):
    venv = venv or os.environ.get("OG1_SORT_VENV")
    if not venv:
        raise InstrumentRefusal("OG1_SORT_VENV is not set: the sort venv cannot be found")
    return Path(venv) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _run(argv, timeout=None):
    """A subprocess decoded leniently as UTF-8 (replacement): a mangled line can only fail (f), never pass
    it, and a stderr tail is diagnostic only."""
    return subprocess.run(
        argv, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout
    )


def sort_venv_freeze(venv=None):
    """The sort venv's distributions as `name==version` text."""
    try:
        run = _run([str(sort_python(venv)), "-I", "-c", _FREEZE_CODE], timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        raise InstrumentRefusal(f"(f) the sort venv's freeze did not run: {e}") from None
    if run.returncode:
        raise InstrumentRefusal(
            f"(f) the sort venv's freeze exited {run.returncode}: {run.stderr[-500:]}"
        )
    return run.stdout


def gate_tool_pin(control, freeze_text, script=SORT_SCRIPT, lock=SORT_LOCK):
    """(f) The script sha, lock sha, normalised freeze == lock, params sha, and the control artifact's
    pin_c0 (its C0's) and pin_final (its control's) all agree; the C0 sidecar is set, and its drift bound
    is the one the control measured. Any disagreement is pin drift: an INSTRUMENT REFUSAL."""
    pin = tool_pin(script, lock)
    if any(pin["c0"][k] is None for k in C0_KEYS):
        raise InstrumentRefusal(
            "(f) the C0 sidecar is not set: the approved C0 addendum has not landed"
        )
    locked = name_versions(Path(lock).read_text(encoding="utf-8"))
    frozen = name_versions(freeze_text)
    if not locked or frozen != locked:
        raise InstrumentRefusal(
            f"(f) freeze != lock: only installed {sorted(frozen - locked)[:5]}, "
            f"only locked {sorted(locked - frozen)[:5]}"
        )
    for key in ("pin_c0", "pin_final"):
        if control.get(key) != pin[key]:
            raise InstrumentRefusal(
                f"(f) control artifact {key} {str(control.get(key))[:12]} != tool {key} {pin[key][:12]}"
            )
    if control.get("drift_bound_um") != pin["c0"]["drift_bound_um"]:
        raise InstrumentRefusal("(f) the sidecar's drift bound is not the control artifact's")
    return {**pin, "packages": len(locked)}


def mirror_problems(script=SORT_SCRIPT):
    """Where this module's mirrored hand-off names differ from the tool's own (empty when they agree)."""
    return [
        f"{name}: tool {theirs!r} != mirror {ours!r}"
        for name, ours in (
            ("UNIT_FLOATS", UNIT_FLOATS),
            ("FILE_FIELDS", FILE_FIELDS),
            ("EXIT_REFUSED", EXIT_REFUSED),
            ("C0_KEYS", C0_KEYS),
        )
        if (theirs := tool_literal(name, script)) != ours
    ]


def load_control(path=CONTROL_PATH):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise InstrumentRefusal(f"(h) control artifact unreadable: {e}") from None


# ------------------------------------------------------------------ (l) endpoint and format
def filter_ids(dataset):
    plist = dataset.id.get_create_plist()
    return [int(plist.get_filter(i)[0]) for i in range(plist.get_nfilters())]


def gate_filters(ids):
    bad = [i for i in ids if i not in SUPPORTED_FILTERS]
    if bad:
        raise IngestRefused(f"(l) unsupported HDF5 filter id(s) {bad}: refused before the sorter")
    return [SUPPORTED_FILTERS[i] for i in ids]


def _ntype(obj):
    v = obj.attrs.get("neurodata_type")
    return v.decode("utf-8") if isinstance(v, bytes) else v


def gate_endpoint(h5):
    """(l) No stimulation (no stimulus series, no epochs); exactly ONE ElectricalSeries, with a rate; its
    filters supported. Reads rate, n_samples and the routed map (attributes + electrodes table only: the
    voltage data is never read here)."""
    import numpy as np

    for key in ("stimulus/presentation", "stimulus/templates"):
        if key in h5 and len(h5[key]):
            raise IngestRefused(
                f"(l) the file carries stimulus series under {key}: not spontaneous"
            )
    if "intervals/epochs" in h5:
        raise IngestRefused("(l) the file carries epochs: not a spontaneous recording")
    found = []
    h5.visititems(
        lambda name, obj: found.append(name) if _ntype(obj) == "ElectricalSeries" else None
    )
    if len(found) != 1:
        raise IngestRefused(f"(l) {len(found)} ElectricalSeries, need exactly one: {found[:4]}")
    es = h5[found[0]]
    rate = es["starting_time"].attrs.get("rate") if "starting_time" in es else None
    if "data" not in es or not rate:
        raise IngestRefused(f"(l) {found[0]} has no data with a starting_time rate")
    if float(es["starting_time"][()]) != 0.0:
        raise IngestRefused(
            "(d) the series starts after 0 s: its sample indices are not the span's"
        )
    data = es["data"]
    filters = gate_filters(filter_ids(data))
    table = h5.get("general/extracellular_ephys/electrodes")
    if table is None or "electrodes" not in es:
        raise IngestRefused("(l) no electrodes table / region: no map to route")
    # the tool's map is SpikeInterface's get_channel_locations(): rel_x/rel_y only, and a rel_z makes it 3-D
    # (og1_sort.py refuses both as refused:map), so (l) refuses them first and no GPU time is spent
    cols = ("rel_x", "rel_y")
    if not all(c in table for c in cols) or "rel_z" in table:
        raise IngestRefused(
            "(l) the electrodes table needs rel_x/rel_y and no rel_z (the tool's 2-D map)"
        )
    rows = np.asarray(es["electrodes"][()], dtype=np.int64)
    n_rows = min(len(table[c]) for c in cols)
    if data.ndim != 2 or rows.ndim != 1 or (rows.size and (rows.min() < 0 or rows.max() >= n_rows)):
        raise IngestRefused(
            f"(l) data of shape {data.shape} or an electrodes region outside the {n_rows}-row table"
        )
    xy = np.stack([np.asarray(table[c][()], dtype=np.float64)[rows] for c in cols], axis=1)
    if xy.shape[0] != data.shape[1] or not bool(np.all(np.isfinite(xy))):
        raise IngestRefused(
            f"(l) map has {xy.shape[0]} rows for {data.shape[1]} channels, or a non-finite one"
        )
    return {
        "series": found[0],
        "rate_hz": float(rate),
        "n_samples": int(data.shape[0]),
        "n_channels": int(data.shape[1]),
        "filters": filters,
        "map_columns": list(cols),
        "map": xy,
        "subject_id": _text(h5, "general/subject/subject_id"),
    }


# ------------------------------------------------------------------- the sorter and its hand-off
def sort_subprocess(raw, out, venv=None, script=SORT_SCRIPT):
    """COMPUTE: `$OG1_SORT_VENV python <script> sort <raw> <out>` -> (returncode, stderr tail); `script` is
    the file gate (f) pinned. No timeout: one sort runs for hours (A8 section 9's 48-97 h over about 44
    files), and a hang is the operator's to see through the renewed 8 h board claims, never a guessed
    deadline that halts a valid sort."""
    try:
        run = _run([str(sort_python(venv)), str(script), "sort", str(raw), str(out)])
    except (OSError, subprocess.SubprocessError) as e:
        raise InstrumentRefusal(f"the sorter did not start: {e}") from None
    return run.returncode, run.stderr[-2000:]


def _flatten(trains):
    """Per-unit trains -> (flat int64 samples, int64 counts): the one on-disk layout of a sorted file."""
    import numpy as np

    trains = [np.asarray(t, dtype=np.int64) for t in trains]
    flat = np.concatenate(trains) if trains else np.zeros(0, np.int64)
    return flat, np.asarray([t.size for t in trains], dtype=np.int64)


def _unflatten(flat, counts):
    import numpy as np

    return np.split(flat, np.cumsum(counts)[:-1]) if counts.size else []


# distinct-from: tools/og1_sort.py::read_handoff -- the tool's own reader, which the 3.14t side may not import
# (A8 D3); this one is VERIFY's independent half and also checks the counts against the flat array.
def read_handoff(out):
    """(units, per_file) of a `sort.npz` + `sort.json`; `units['spike_samples']` is the per-unit list. An
    unreadable or ill-typed hand-off is the tool's fault (INSTRUMENT REFUSAL); a mis-split one is (c)."""
    import zipfile

    import numpy as np

    out = Path(out)
    try:
        with np.load(out / "sort.npz", allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        doc = json.loads((out / "sort.json").read_text(encoding="utf-8"))
        per_file = {k: doc[k] for k in FILE_FIELDS}
        recorded = doc["units"]
        counts, flat = arrays.pop("spike_counts"), arrays.pop("spike_samples")
        per_unit = [arrays["unit_id"], *(arrays[k] for k in UNIT_FLOATS)]
        typed = [np.issubdtype(arrays["unit_id"].dtype, np.integer)]
        typed += [np.issubdtype(arrays[k].dtype, np.floating) for k in UNIT_FLOATS]
    except (OSError, ValueError, KeyError, TypeError, EOFError, zipfile.BadZipFile) as e:
        raise InstrumentRefusal(f"hand-off unreadable: {e!r}") from None
    if not isinstance(recorded, dict) or not all(typed):
        raise InstrumentRefusal(
            "hand-off ill-typed: units must be an object, unit_id integer, the unit floats float"
        )
    if counts.ndim != 1 or any(a.shape != counts.shape for a in per_unit):
        raise InstrumentRefusal(
            f"hand-off ill-shaped: per-unit arrays are not all ({counts.size},)"
        )
    if not (np.issubdtype(counts.dtype, np.integer) and np.issubdtype(flat.dtype, np.integer)):
        raise IngestRefused(
            f"(c) spike samples / counts are {flat.dtype} / {counts.dtype}, not integers"
        )
    if counts.size and (int(counts.min()) < 0 or int(counts.sum()) != flat.size):
        raise IngestRefused(
            f"(c) spike_counts sum {int(counts.sum())} != {flat.size} spike samples"
        )
    arrays["spike_samples"] = _unflatten(flat, counts)
    per_file["units"] = recorded
    return arrays, per_file


def isi_violation_fraction(spike_samples, rate):
    """A8 section 4, VERIFY's own recompute: count(diff < round(0.0015 x rate)) / (n - 1); NaN when n < 2."""
    import numpy as np

    if spike_samples.size < 2:
        return math.nan
    return int(np.count_nonzero(np.diff(spike_samples) < round(0.0015 * rate))) / (
        spike_samples.size - 1
    )


def firing_rate_hz(n_spikes, n_samples, rate):
    """A8 section 4: n_spikes / (n_samples / rate), in exactly that order."""
    return n_spikes / (n_samples / rate)


# ------------------------------------------------------------------- VERIFY and gates (c)-(k)
def gate_control(control):
    """(h), the artifact half: the control passes and its drift bound leaves (j) room. Returns the bound."""
    if control.get("pass") is not True:
        raise IngestRefused("(h) the control artifact does not pass: CONTROL FAIL")
    bound = control.get("drift_bound_um")
    if (
        not isinstance(bound, (int, float))
        or not math.isfinite(bound)
        or bound - DRIFT_MARGIN_UM <= 0
    ):
        raise IngestRefused(f"(h) drift bound {bound!r} - {DRIFT_MARGIN_UM} <= 0: CONTROL FAIL")
    return float(bound)


def gate_g3(g3):
    """(h), the file half: this file's G3 control passed on its own map."""
    if not (isinstance(g3, dict) and g3.get("pass") is True):
        raise IngestRefused(f"(h) G3 failed on this file's map: {g3!r}"[:300])
    return g3


def gate_sorted_index(trains):
    """(c) At least one unit; every train integer-typed, non-negative and sorted ascending."""
    import numpy as np

    if not len(trains):
        raise IngestRefused("(c) zero units (the silently-empty trap)")
    for u, t in enumerate(trains):
        if not np.issubdtype(t.dtype, np.integer):
            raise IngestRefused(f"(c) unit {u}: spike samples are {t.dtype}, not integers")
        if t.size and int(t.min()) < 0:
            raise IngestRefused(f"(c) unit {u}: a negative sample index")
        if bool(np.any(np.diff(t) < 0)):
            raise IngestRefused(f"(c) unit {u}: spike samples not sorted ascending")
    return len(trains)


def gate_sorted_span(trains, n_samples, rate):
    """(d) The rate is 10 or 20 kHz; every spike in [0, n_samples); seconds then pass `gate_time_units`."""
    import numpy as np

    if rate not in SORTED_RATES_HZ:
        raise IngestRefused(f"(d) rate {rate} Hz is not one of {SORTED_RATES_HZ}")
    flat = np.concatenate(trains)
    if flat.size and int(flat.max()) >= n_samples:
        raise IngestRefused(
            f"(d) spike sample {int(flat.max())} is at or past n_samples {n_samples}"
        )
    return gate_time_units(flat / rate, n_samples / rate)


def gate_quality(units, per_file, n_samples, rate, control):
    """(i) VERIFY: the tool's ISI and FR equal the exact recompute (NaN == NaN), and every recorded float
    equals its sort.json repr; a disagreement refuses the file. Then the per-unit bars; a non-finite metric
    fails that unit only. At least one unit kept. Returns (keep mask, drop counts)."""
    import numpy as np

    trains = units["spike_samples"]
    isi = np.array([isi_violation_fraction(t, rate) for t in trains], dtype=np.float64)
    fr = np.array([firing_rate_hz(t.size, n_samples, rate) for t in trains], dtype=np.float64)
    for name, mine in (("isi_violation_fraction", isi), ("firing_rate_hz", fr)):
        if not np.array_equal(mine, units[name], equal_nan=True):
            raise IngestRefused(f"(i) the tool's {name} != the exact recompute")
    recorded = per_file["units"]
    for name in UNIT_FLOATS:
        if not np.array_equal(
            np.asarray(recorded.get(name, []), dtype=np.float64), units[name], equal_nan=True
        ):
            raise IngestRefused(f"(i) sort.json {name} != sort.npz {name}")
    with np.errstate(invalid="ignore"):
        bars = {
            "isi": isi <= ISI_MAX,
            "fr": fr >= FR_MIN_HZ,
            "snr": units["snr"] >= SNR_MIN,
            "amplitude_cutoff": units["amplitude_cutoff"] < AMP_CUTOFF_MAX,
        }
        if not control.get("presence_ratio_dropped"):
            bars["presence_ratio"] = units["presence_ratio"] > PRESENCE_MIN
    keep = np.logical_and.reduce(list(bars.values()))
    drops = {k: int(np.count_nonzero(~v)) for k, v in bars.items()}
    drops["units_dropped"] = int(np.count_nonzero(~keep))
    if not keep.any():
        raise IngestRefused(f"(i) no unit kept ({drops})")
    return keep, drops


def gate_drift(motion_peak_um, bound_um):
    """(j) The recorded motion peak is at or below bound - 2.5 um."""
    if motion_peak_um > bound_um - DRIFT_MARGIN_UM:
        raise IngestRefused(
            f"(j) motion peak {motion_peak_um:.4g} um > bound {bound_um:.4g} - {DRIFT_MARGIN_UM} um"
        )
    return motion_peak_um


def gate_positions(x, y, routed):
    """(k) Every kept unit's (x, y) is finite and inside (or on) the convex hull of the routed map."""
    import numpy as np
    from scipy.spatial import Delaunay, QhullError

    pts = np.stack([x, y], axis=1)
    if not bool(np.all(np.isfinite(pts))):
        raise IngestRefused("(k) a kept unit has a non-finite position")
    try:
        outside = Delaunay(routed).find_simplex(pts) < 0
    except (QhullError, ValueError) as e:
        raise IngestRefused(f"(k) the routed map has no 2-D hull: {e}") from None
    if bool(outside.any()):
        raise IngestRefused(f"(k) {int(outside.sum())} kept unit(s) outside the routed hull")
    return int(len(pts))


def gate_roundtrip(artifact, trains):
    """(e'') The written npz rebuilds the tool's kept spike trains exactly."""
    import zipfile

    import numpy as np

    try:
        with np.load(artifact, allow_pickle=False) as z:
            flat, counts = z["spike_samples"], z["spike_counts"]
    except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile) as e:
        raise IngestRefused(f"(e'') {Path(artifact).name} does not read back: {e!r}") from None
    got = _unflatten(flat, counts)
    if (
        len(got) != len(trains)
        or flat.dtype != np.int64
        or not all(np.array_equal(a, b) for a, b in zip(got, trains))
    ):
        raise IngestRefused(
            f"(e'') {Path(artifact).name} does not rebuild the tool's spikes exactly"
        )
    return int(flat.size)


def verify_handoff(units, per_file, lmap, control, pin_hash):
    """The finite per-file values and the sort.json pin, (h), then (c) and (d), then VERIFY (i, j, k) with the
    exact recompute: the recompute is defined on a well-formed sorted train only (A8 section 4), so (c) and
    (d) run before it. Returns (keep mask, readings)."""
    for k in _PER_FILE_FINITE:
        v = per_file.get(k)
        if not isinstance(v, (int, float)) or not math.isfinite(v):
            raise InstrumentRefusal(f"non-finite per-file value {k}={v!r}")
    if per_file["pin_final"] != pin_hash:
        raise InstrumentRefusal(
            f"(f) sort.json pin_final {str(per_file['pin_final'])[:12]} != tool pin"
        )
    rate, n = float(per_file["rate_hz"]), int(per_file["n_samples"])
    if (rate, n) != (lmap["rate_hz"], lmap["n_samples"]):
        raise IngestRefused(
            f"(d) tool read ({rate}, {n}) != the file's ({lmap['rate_hz']}, {lmap['n_samples']})"
        )
    bound = gate_control(control)
    readings = {"h_control": {"drift_bound_um": bound, "g3": gate_g3(per_file["g3"])}}
    readings["c_units"] = gate_sorted_index(units["spike_samples"])
    readings["d_span"] = gate_sorted_span(units["spike_samples"], n, rate)
    keep, readings["i_drops"] = gate_quality(units, per_file, n, rate, control)
    readings["j_motion_peak_um"] = gate_drift(per_file["motion_peak_um"], bound)
    readings["k_units"] = gate_positions(units["x_um"][keep], units["y_um"][keep], lmap["map"])
    return keep, readings


def write_sorted(out, entry, units, keep, per_file, source_sha256):
    """The sorted artifact at `out`: the KEPT units only. Returns their trains."""
    import numpy as np

    kept = [t for t, k in zip(units["spike_samples"], keep) if k]
    flat, counts = _flatten(kept)
    out.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        out,
        spike_samples=flat,
        spike_counts=counts,
        unit_id=np.asarray(units["unit_id"], dtype=np.int64)[keep],
        **{name: np.asarray(units[name], dtype=np.float64)[keep] for name in UNIT_FLOATS},
        rate_hz=np.float64(per_file["rate_hz"]),
        n_samples=np.int64(per_file["n_samples"]),
        duration_s=np.float64(per_file["n_samples"] / per_file["rate_hz"]),
        subject=np.array(entry["subject"]),
        session=np.array(session_stamp(entry["path"])),
        age=np.array(entry["age"]),
        role=np.array(entry["role"]),
        source_sha256=np.array(source_sha256),
        pin_final=np.array(per_file["pin_final"]),
    )
    return kept


def ingest_sorted(raw, entry, pin, control, pin_hash, out_dir, scratch, sorter=sort_subprocess):
    """One file of the sorted path, in A8 section 4's order: (b)=(g), (a), (l), the sorter, then
    `verify_handoff`, the writer and (e''). A refusal raises with the readings so far and leaves no
    artifact; the tool's scratch is deleted. A byte mismatch is a transfer fault (an INSTRUMENT REFUSAL:
    re-download, nothing consumed), never a verdict on the recording."""
    prefix = OG1B_PREFIX if entry["role"] == "retest" else BRIDGE_PREFIX
    art = Path(out_dir) / sorted_artifact_name(entry, prefix)
    readings = {"file": entry["path"], "subject": entry["subject"], "role": entry["role"]}
    tool_out = Path(scratch) / art.stem
    try:
        try:
            readings["source_sha256"] = gate_bytes(raw, entry)
        except IngestRefused as e:
            raise InstrumentRefusal(f"{e}: a partial or corrupt download, fetch it again") from None
        readings["a_license"] = gate_license(pin["sources"][entry["dandiset"]])
        h5 = _open_h5(raw)
        try:
            lmap = gate_endpoint(h5)
        finally:
            h5.close()
        readings["l_endpoint"] = {k: v for k, v in lmap.items() if k != "map"}
        if entry["role"] == "bridge" and lmap["subject_id"] != entry["subject"]:
            raise IngestRefused(
                f"BRIDGE FAIL (pairing): the file's subject_id {lmap['subject_id']!r} != pinned "
                f"{entry['subject']!r}"
            )
        code, err = sorter(raw, tool_out)
        if code not in (0, EXIT_REFUSED):
            raise InstrumentRefusal(f"the sorter crashed (exit {code}): {err[-300:]}")
        units, per_file = read_handoff(tool_out)
        if per_file["status"] == "refused:g3" and code == EXIT_REFUSED:
            if per_file["pin_final"] != pin_hash:
                raise InstrumentRefusal(
                    f"(f) refused:g3 under pin_final {str(per_file['pin_final'])[:12]}"
                )
            gate_g3(per_file.get("g3"))
        if code != 0 or per_file["status"] != "sorted":
            raise InstrumentRefusal(
                f"the tool said {per_file['status']!r} (exit {code}): {err[-200:]}"
            )
        keep, v = verify_handoff(units, per_file, lmap, control, pin_hash)
        readings.update(
            v,
            peak_vram_mib=per_file["peak_vram_mib"],
            vram_poll_error=per_file["vram_poll_error"],
        )
        kept = write_sorted(art, entry, units, keep, per_file, readings["source_sha256"])
        try:
            readings["e2_roundtrip"] = gate_roundtrip(art, kept)
        except IngestRefused:
            art.unlink()
            raise
    except IngestRefused as e:
        raise type(e)(str(e), readings) from None
    finally:
        shutil.rmtree(tool_out, ignore_errors=True)
    readings.update(
        artifact=art.name,
        units=int(keep.sum()),
        duration_s=per_file["n_samples"] / per_file["rate_hz"],
        pin_hash=pin_hash,
    )
    return readings


# ------------------------------------------------------------------- (m) the ordered driver
def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return []


def gate_selection(log, order_paths, pin_hash):
    """(m) The completed runs under this pin are exactly a prefix of A8 section 3's order, no file twice.
    A run with no verdict (an INSTRUMENT REFUSAL) is logged but never consumes the prefix."""
    done = [
        r["path"]
        for r in log
        if r["pin_hash"] == pin_hash and r["outcome"] in ("accepted", "refused")
    ]
    if len(set(done)) != len(done):
        raise IngestRefused("(m) two completed runs of one file under one pin")
    if done != list(order_paths[: len(done)]):
        raise IngestRefused("(m) the completed runs are not the section 3 order prefix")
    return len(done)


def g3_run(log, pin_hash):
    """The trailing run of consecutive G3 refusals under this pin."""
    n = 0
    for r in reversed(
        [r for r in log if r["pin_hash"] == pin_hash and r["outcome"] != "instrument"]
    ):
        if r["outcome"] != "refused" or not r["reason"].startswith("(h) G3"):
            break
        n += 1
    return n


def ticks(rows):
    """Per grid W: the sum of `bins()` over every accepted file (the RETEST-RECORD's `ticks`)."""
    return {w: sum(bins(r["duration_s"], w) for r in rows) for w in NULL_TICKS}


def _manifest_row(r):
    keys = (
        "artifact",
        "file",
        "subject",
        "role",
        "source_sha256",
        "pin_hash",
        "units",
        "duration_s",
        "i_drops",
        "j_motion_peak_um",
    )
    return {k: r[k] for k in keys} | {
        "rate_hz": r["l_endpoint"]["rate_hz"],
        "n_samples": r["l_endpoint"]["n_samples"],
    }


def run_sorted(
    role,
    data_dir,
    out_dir=None,
    *,
    pin=None,
    stage0=None,
    control=None,
    freeze=None,
    sorter=None,
    scratch=None,
    script=SORT_SCRIPT,
    lock=SORT_LOCK,
    limit=None,
):
    """The ordered driver. (f) and the control once, (n) on the pins, then file by file: retest in the
    section 3 order until the 11x stop target (or the order ends, or `limit` files), bridge both entries.
    Every run is logged to `<prefix>runs.json`; `<prefix>sessions.json` holds the accepted files of THIS pin
    only (a pin change re-runs the whole prefix, so an older pin's rows are dropped, never counted). A
    missing raw file stops the run and names the asset to download (this module does no networking); an
    INSTRUMENT REFUSAL -- or any other exception, a crash or an interrupt included -- is logged with no
    verdict and HALTs, so the file is never consumed. The default sorter runs the `script` (f) pinned."""
    pin = pin or load_pin_0b()
    sorter = sorter or functools.partial(sort_subprocess, script=script)
    control = load_control() if control is None else control
    prefix, default_dir = (
        (OG1B_PREFIX, OG1B_DIR) if role == "retest" else (BRIDGE_PREFIX, BRIDGE_DIR)
    )
    out_dir = Path(out_dir or REPO / default_dir)
    scratch = Path(scratch or out_dir / "scratch")
    data_dir = Path(data_dir)
    f_pin = gate_tool_pin(control, sort_venv_freeze() if freeze is None else freeze, script, lock)
    gate_control(control)
    n_pin = gate_overlap(pin, stage0 or load_pin())
    ph = f_pin["pin_final"]
    order = (
        retest_order(pin)
        if role == "retest"
        else [a for a in pin["assets"] if a["role"] == "bridge"]
    )
    log_path, man_path = out_dir / f"{prefix}runs.json", out_dir / f"{prefix}sessions.json"
    log = _read_json(log_path)
    accepted = {r["path"] for r in log if r["pin_hash"] == ph and r["outcome"] == "accepted"}
    # a row the log never accepted (a halt between the two writes) is dropped, so it is never counted
    manifest = [
        r for r in _read_json(man_path) if r.get("pin_hash") == ph and r.get("file") in accepted
    ]
    summary = {"role": role, "f_pin": f_pin, "n_overlap": n_pin, "status": "running"}
    ran = 0
    while True:
        done = gate_selection(log, [e["path"] for e in order], ph)
        t = ticks(manifest)
        if role == "retest" and all(t[w] >= STOP_X * NULL_TICKS[w] for w in NULL_TICKS):
            summary["status"] = "stop target reached"
            break
        if g3_run(log, ph) >= G3_RUN_LIMIT:
            summary["status"] = "CONTROL FAIL (G3)"
            break
        if done == len(order) or (limit is not None and ran >= limit):
            summary["status"] = "order exhausted" if done == len(order) else "limit"
            break
        entry = order[done]
        raw = data_dir / "nwb" / local_name(entry)
        if not raw.exists():
            summary.update(status="download", next_asset=entry["asset_id"], next_path=entry["path"])
            break
        row = {"path": entry["path"], "pin_hash": ph, "outcome": "instrument", "reason": ""}
        try:
            manifest.append(
                _manifest_row(ingest_sorted(raw, entry, pin, control, ph, out_dir, scratch, sorter))
            )
            row["outcome"] = "accepted"
        except InstrumentRefusal as e:
            row["reason"] = str(e)
            raise
        except IngestRefused as e:
            row.update(outcome="refused", reason=str(e))
        except BaseException as e:
            row["reason"] = f"{type(e).__name__}: {e}"
            raise
        finally:
            _write_json(man_path, manifest)
            log.append(row)
            _write_json(log_path, log)
        ran += 1
    t = ticks(manifest)
    summary.update(
        accepted=len(manifest),
        refused=sum(r["outcome"] == "refused" for r in log if r["pin_hash"] == ph),
        ticks=t,
        pass_10x={w: t[w] >= PASS_X * NULL_TICKS[w] for w in NULL_TICKS},
    )
    return summary


def _write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, default=str) + "\n", encoding="utf-8")


# ------------------------------------------------------------------- the loaders and the seal
#: A REF target the seal accepts: `specs/<...>/evidence/<name>.md`, plain path characters only (no `\`, no
#: `:` -- an NTFS stream -- no drive). Stricter than null_scale_gate's SCOPE, which also admits docs/*.md.
_REF_PATH_RE = re.compile(r"specs(/[A-Za-z0-9._-]+)*/evidence/[A-Za-z0-9._-]+\.md")


def _ref_ok(ref):
    return bool(_REF_PATH_RE.fullmatch(ref)) and ".." not in ref.split("/")


def unseal_problem(root=REPO):
    """None iff og1-organoid-stream.md -- the only file considered -- holds an og1_succession_w*ms
    NULL-RECORD, and every such record's retest= is either `PENDING since <sha>` with <sha> at or after A8's
    landing commit (git ancestry; fails closed without history), or `REF:` to a `specs/**/evidence/*.md`
    file holding a RETEST-RECORD of the SAME method whose `of=` is og1-organoid-stream.md (null_scale_gate's
    R-RETEST-REF rule, on a narrower path set). Else the reason."""
    from snn_data_lake.gates.null_scale_gate import (
        PENDING_RE,
        REF_RE,
        git_ancestry,
        git_introduced,
        nulls_for,
        retests_for,
    )

    root = Path(root)
    try:
        recs = nulls_for(EVIDENCE, NULL_METHOD_RE, root)
    except OSError as e:
        return f"cannot read {EVIDENCE}: {e}"
    if not recs:
        return f"no {NULL_METHOD_RE} NULL-RECORD in {EVIDENCE}"
    a8 = None
    for n in recs:
        if m := PENDING_RE.fullmatch(n.retest):
            a8 = a8 or git_introduced(A8_HEADING, EVIDENCE, root)
            if a8 is None or git_ancestry(a8, m.group(1), root) is not True:
                return f"{n.method}: PENDING since {m.group(1)[:12]} is not at or after A8's landing commit"
        elif m := REF_RE.fullmatch(n.retest):
            ref, method = m.groups()
            ok = (
                method == n.method
                and _ref_ok(ref)
                and (root / ref).is_file()
                and any(r.of == EVIDENCE for r in retests_for(ref, re.escape(method), root))
            )
            if not ok:
                return f"{n.method}: REF {ref}#{method} names no RETEST-RECORD of it with of={EVIDENCE}"
        else:
            return f"{n.method}: retest={n.retest[:60]!r} does not unseal"
    return None


def _load_sorted(directory, prefix, root=REPO):
    """The rows of `<prefix>sessions.json` with their arrays. The sealed prefix is read only when
    `unseal_problem(root)` is None and `directory` IS `root`'s sealed directory, whoever calls; every file
    read is a plain name that resolves inside `directory` (no absolute, `..` or symlinked-out path)."""
    import numpy as np

    directory = Path(directory).resolve()
    if prefix == OG1B_PREFIX:
        problem = unseal_problem(root)
        # root resolved, the sealed path NOT: a data/organoid_0b that is a link to another tree's sealed
        # directory resolves away from root.resolve()/OG1B_DIR and is refused
        if problem is None and directory != Path(root).resolve() / OG1B_DIR:
            problem = f"{directory} is not the sealed directory of the tree whose record was read"
        if problem:
            raise IngestRefused(f"load_0b: sealed ({problem})")

    def inside(name):
        p = directory / name
        if not (
            re.fullmatch(rf"{re.escape(prefix)}[A-Za-z0-9._-]+", name)
            and p.resolve().parent == directory
        ):
            raise IngestRefused(f"{name!r} is not a plain {prefix}* file inside {directory}")
        return p

    out = []
    for row in json.loads(inside(f"{prefix}sessions.json").read_text(encoding="utf-8")):
        with np.load(inside(row["artifact"]), allow_pickle=False) as z:
            out.append({**row, **{k: z[k] for k in z.files}})
    return out


def load_0b(directory=None, root=REPO):
    """The sealed re-test artifacts; refuses unless the NULL-RECORD unseals them (A8 section 8)."""
    return _load_sorted(directory or Path(root) / OG1B_DIR, OG1B_PREFIX, root)


def load_bridge(directory=None, root=REPO):
    """The bridge artifacts (DEV, unsealed)."""
    return _load_sorted(directory or Path(root) / BRIDGE_DIR, BRIDGE_PREFIX, root)


def seal_problems(root=REPO):
    """Every src/, tools/, tests/ or run_selfchecks.py file other than this module that names the sealed
    directory or prefix (A8 section 7, seal). Compiled caches are skipped: their sources are read."""
    root = Path(root)
    me = (root / "src" / "snn_data_lake" / "sensorimotor" / "organoid_ingest.py").resolve()
    files = [root / "run_selfchecks.py"]
    for top in ("src", "tools", "tests"):
        files += [p for p in (root / top).rglob("*") if "__pycache__" not in p.parts]
    hits = []
    for p in files:
        if not p.is_file() or p.resolve() == me:
            continue
        data = p.read_bytes()
        if any(n in data for n in _SEAL_NEEDLES):
            hits.append(p.relative_to(root).as_posix())
    return hits


# =============================================================================================
# Synthetic fixtures (shared with tests/test_organoid_ingest.py) and the self-check
# =============================================================================================
#: The default fixture units: sub-ms fractions so floor and round bins differ.
_FIXTURE_UNITS = [[0.1006, 0.5004, 1.2007], [0.3009, 1.9003], [0.7002]]


def write_fixture_nwb(
    path, units=None, bins=2000, rate=1000.0, index=None, span=True, raster=None, positions=True
):
    """A small NWB-shaped HDF5 file. `units` = list of per-unit spike-time lists (seconds). The stored
    raster is the declared-convention rebuild of the TRUE units unless `raster` is given. `positions`
    writes the units table's x_pos / y_pos (unit i at (100 i, 50 i)); False leaves them out."""
    import h5py
    import numpy as np

    units = units if units is not None else _FIXTURE_UNITS
    flat = np.array([t for u in units for t in u], dtype=np.float64)
    idx = (
        np.cumsum([len(u) for u in units]).astype(np.int64) if index is None else np.asarray(index)
    )
    with h5py.File(str(path), "w") as f:
        f.create_dataset("units/spike_times", data=flat)
        f.create_dataset("units/spike_times_index", data=idx)
        f.create_dataset("general/institution", data=np.bytes_("Fixture University"))
        if positions:
            f.create_dataset("units/x_pos", data=100.0 * np.arange(len(units)))
            f.create_dataset("units/y_pos", data=50.0 * np.arange(len(units)))
        if span:
            if raster is None:
                true_idx = np.cumsum([len(u) for u in units]).astype(np.int64)
                with np.errstate(invalid="ignore"):  # a NaN fixture time draws no cell
                    raster = rebuild_raster(flat, true_idx, bins, rate).astype("u1")
            f.create_dataset("processing/curated_binning/t_spk_mat/data", data=raster)
            st = f.create_dataset("processing/curated_binning/t_spk_mat/starting_time", data=0.0)
            st.attrs["rate"] = rate
    return Path(path)


def fixture_entry(path, subject="HO1", name="sub-HO1/sub-HO1_ses-20250101T000000.nwb"):
    sha, n = stream_sha256(path)
    return {"path": name, "subject": subject, "size": n, "sha256": sha}


def fixture_pin(entry, license_="spdx:CC-BY-4.0"):
    return {"dandiset": "000000", "version": "fixture", "license": license_, "assets": [entry]}


#: The 0b fixture map: a 2 x 2 square at 17.5 um (one G1 pitch).
_FIXTURE_MAP = [(0.0, 0.0), (17.5, 0.0), (0.0, 17.5), (17.5, 17.5)]
_FIXTURE_RATE, _FIXTURE_SAMPLES = 10000.0, 20000


def fixture_trains():
    """`fake_sorter`'s two clean default units (76 and 48 spikes, ISIs far above 1.5 ms)."""
    import numpy as np

    return [np.arange(100, 19000, 250), np.arange(50, 19000, 400)]


def write_fixture_raw(
    path,
    rate=_FIXTURE_RATE,
    n_samples=_FIXTURE_SAMPLES,
    subject="sample-well014",
    stimulus=False,
    templates=False,
    epochs=False,
    n_series=1,
    with_rate=True,
    scaleoffset=False,
    map_cols=("rel_x", "rel_y"),
    rel_z=False,
    map_nan=False,
    region=None,
    table=True,
    t0=0.0,
):
    """A small raw-NWB-shaped HDF5 file: one ElectricalSeries of zeros on `_FIXTURE_MAP`, gzip-compressed
    (or scaleoffset, a filter gate (l) refuses), plus the planted (l) reds: stimulus series, templates,
    epochs, extra or missing series, no rate, a NaN map row, an electrodes `region` of other rows, no
    electrodes table, x/y-only columns (`map_cols`), a `rel_z` column."""
    import h5py
    import numpy as np

    xy = np.array(_FIXTURE_MAP, dtype=np.float64)
    if map_nan:
        xy[1, 0] = np.nan
    with h5py.File(str(path), "w") as f:
        f.create_dataset("general/subject/subject_id", data=np.bytes_(subject))
        if table:
            tab = f.create_group("general/extracellular_ephys/electrodes")
            tab.create_dataset(map_cols[0], data=xy[:, 0])
            tab.create_dataset(map_cols[1], data=xy[:, 1])
            if rel_z:
                tab.create_dataset("rel_z", data=np.zeros(len(xy)))
        for k in range(n_series):
            es = f.create_group(f"acquisition/ElectricalSeries{k or ''}")
            es.attrs["neurodata_type"] = "ElectricalSeries"
            opts = {"scaleoffset": 0} if scaleoffset else {"compression": "gzip"}
            es.create_dataset(
                "data", data=np.zeros((n_samples, len(xy)), np.int16), chunks=True, **opts
            )
            es.create_dataset(
                "electrodes", data=np.arange(len(xy)) if region is None else np.asarray(region)
            )
            st = es.create_dataset("starting_time", data=t0)
            if with_rate:
                st.attrs["rate"] = rate
        if stimulus:
            f.create_group("stimulus/presentation/pulse")
        if templates:
            f.create_group("stimulus/templates/pulse")
        if epochs:
            f.create_group("intervals/epochs")
    return Path(path)


def fixture_entry_0b(
    path, role="retest", subject="sample-well014", age="P52D", stamp="20260622T185903"
):
    sha, n = stream_sha256(path)
    return {
        "role": role,
        "dandiset": "000000",
        "path": f"sub-{subject}/sub-{subject}_ses-{stamp}_ecephys.nwb",
        "asset_id": f"fixture-{subject}-{stamp}",
        "size": n,
        "sha256": sha,
        "subject": subject,
        "age": age,
    }


def fixture_pin_0b(entries, license_="spdx:CC-BY-4.0"):
    return {"stage": "0b", "sources": {"000000": {"license": license_}}, "assets": list(entries)}


def write_fixture_tool(directory):
    """A stand-in tool script + lock pair (with its set C0 sidecar `og1_sort_c0.json` beside them) for gate
    (f), and the freeze text that matches the lock."""
    d = Path(directory)
    d.mkdir(parents=True, exist_ok=True)
    (d / "tool.py").write_bytes(
        b'PARAMS = {"sorter": "kilosort4", "drift_bound_choices_um": [10.0]}\n'
    )
    (d / "og1_sort_c0.json").write_bytes(b'{"batch_seconds": 2.0, "drift_bound_um": 10.0}\n')
    (d / "tool.lock").write_bytes(
        b"# fixture lock\nNumPy==2.5.1 \\\n    --hash=sha256:" + b"0" * 64 + b"\n    # via x\n"
    )
    return d / "tool.py", d / "tool.lock", "numpy==2.5.1\n"


def fixture_control(pins, **over):
    """A passing control artifact for `pins` (`tool_pin`'s dict: its pin_c0, pin_final and C0 bound)."""
    return {
        "pass": True,
        "pin_c0": pins["pin_c0"],
        "pin_final": pins["pin_final"],
        "drift_bound_um": pins["c0"]["drift_bound_um"],
        "presence_ratio_dropped": False,
        **over,
    }


def write_fixture_handoff(out, units, per_file):
    """The hand-off as `tools/og1_sort.py::write_handoff` lays it out (sort.npz + sort.json)."""
    import numpy as np

    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    flat, counts = _flatten(units["spike_samples"])
    arrays = {
        "unit_id": np.asarray(units["unit_id"], dtype=np.int64),
        "spike_samples": flat,
        "spike_counts": counts,
        **{k: np.asarray(units[k], dtype=np.float64) for k in UNIT_FLOATS},
    }
    np.savez(out / "sort.npz", **arrays)
    doc = {k: per_file[k] for k in FILE_FIELDS}
    doc["units"] = {
        "unit_id": arrays["unit_id"].tolist(),
        **{k: [float(v) for v in arrays[k]] for k in UNIT_FLOATS},
    }
    (out / "sort.json").write_text(json.dumps(doc, indent=1, sort_keys=True), encoding="utf-8")


def fake_sorter(
    pin_hash, trains=None, edit=None, code=0, rate=_FIXTURE_RATE, n_samples=_FIXTURE_SAMPLES
):
    """A mock of the COMPUTE subprocess: writes a passing hand-off for `trains` (two clean units by
    default), lets `edit(units, per_file)` plant a red, and returns `(code, stderr)`."""
    import numpy as np

    def run(raw, out):
        ts = fixture_trains() if trains is None else trains
        ts = [np.asarray(t, dtype=np.int64) for t in ts]
        n = len(ts)
        units = {
            "unit_id": list(range(n)),
            "spike_samples": ts,
            "x_um": [5.0 + i for i in range(n)],
            "y_um": [5.0 + i for i in range(n)],
            "isi_violation_fraction": [isi_violation_fraction(t, rate) for t in ts],
            "firing_rate_hz": [firing_rate_hz(t.size, n_samples, rate) for t in ts],
            "snr": [10.0] * n,
            "amplitude_cutoff": [0.01] * n,
            "presence_ratio": [0.95] * n,
        }
        per_file = {
            "status": "sorted",
            "rate_hz": rate,
            "n_samples": n_samples,
            "motion_peak_um": 1.0,
            "g3": {"pass": True},
            "pin_final": pin_hash,
            "peak_vram_mib": 512.0,
            "vram_baseline_mib": 300.0,
            "vram_poll_error": None,
        }
        if edit:
            edit(units, per_file)
        write_fixture_handoff(out, units, per_file)
        return code, ""

    return run


def _float_train_sorter(pin_hash):
    """A hand-off whose spike samples are float64 with a NaN: gate (c)'s non-finite red."""
    import numpy as np

    def run(raw, out):
        fake_sorter(pin_hash)(raw, out)
        with np.load(Path(out) / "sort.npz", allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        arrays["spike_samples"] = arrays["spike_samples"].astype(np.float64)
        arrays["spike_samples"][0] = np.nan
        np.savez(Path(out) / "sort.npz", **arrays)
        return 0, ""

    return run


def _selfcheck_0b(must_refuse, failures):
    """The sorted kind's constructed reds and its green control, on synthetic fixtures. No download, no
    GPU, no tool: the COMPUTE subprocess is `fake_sorter`."""
    import tempfile

    import numpy as np

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        script, lock, freeze = write_fixture_tool(td / "tool")
        pins = tool_pin(script, lock)
        ph = pins["pin_final"]
        ctl = fixture_control(pins)
        raw = write_fixture_raw(td / "raw.nwb")
        entry = fixture_entry_0b(raw)
        pin = fixture_pin_0b([entry])

        def run(sorter=None, e=entry, p=pin, c=ctl, path=raw):
            return ingest_sorted(
                path, e, p, c, ph, td / "out", td / "scratch", sorter or fake_sorter(ph)
            )

        def peak(v):
            return fake_sorter(ph, edit=lambda u, f: f.update(motion_peak_um=v))

        r = run()
        art = td / "out" / sorted_artifact_name(entry, OG1B_PREFIX)
        with np.load(art, allow_pickle=False) as z:
            sizes = [t.size for t in fixture_trains()]
            if not (z["spike_counts"].tolist() == sizes and float(z["duration_s"]) == 2.0):
                failures.append("0b green control: artifact does not round-trip")
        if r["i_drops"]["units_dropped"] or r["e2_roundtrip"] != sum(sizes):
            failures.append(f"0b green control: readings {r['i_drops']} {r['e2_roundtrip']}")
        if list((td / "scratch").glob("*")):
            failures.append("0b: the tool's scratch was not deleted")
        art.unlink()
        if SORT_SCRIPT.exists() and (drift := mirror_problems()):
            failures.append(f"0b: the hand-off mirror drifted from the tool: {drift}")

        # (f) freeze != lock; an empty lock; control pin != tool pin; sort.json pin != tool pin
        must_refuse(
            "(f) freeze", lambda: gate_tool_pin(ctl, freeze + "torch==2.9\n", script, lock), "(f)"
        )
        empty = td / "tool" / "empty.lock"
        empty.write_bytes(b"# nothing pinned\n")
        must_refuse(
            "(f) empty lock", lambda: gate_tool_pin(ctl, "", script, empty), "freeze != lock"
        )
        must_refuse(
            "(f) control",
            lambda: gate_tool_pin({**ctl, "pin_final": "0" * 64}, freeze, script, lock),
            "(f)",
        )
        must_refuse(
            "(f) sort.json",
            lambda: run(fake_sorter(ph, edit=lambda u, f: f.update(pin_final="0" * 64))),
            "(f)",
        )
        must_refuse(
            "(f) pin_c0",
            lambda: gate_tool_pin({**ctl, "pin_c0": "0" * 64}, freeze, script, lock),
            "pin_c0",
        )
        sidecar = script.with_name("og1_sort_c0.json")
        set_c0 = sidecar.read_bytes()
        sidecar.write_bytes(b'{"batch_seconds": null, "drift_bound_um": null}')
        must_refuse("(f) c0 unset", lambda: gate_tool_pin(ctl, freeze, script, lock), "not set")
        sidecar.write_bytes(b'{"batch_seconds": 2.0, "drift_bound_um": 20.0}')
        moved = tool_pin(script, lock)
        if moved["pin_c0"] != pins["pin_c0"] or moved["pin_final"] == pins["pin_final"]:
            failures.append("(f) a sidecar edit must move pin_final and leave pin_c0")
        must_refuse(
            "(f) c0 bound",
            lambda: gate_tool_pin({**ctl, "pin_final": moved["pin_final"]}, freeze, script, lock),
            "drift bound",
        )
        sidecar.write_bytes(set_c0)
        # (n) a retest subject shared with Stage 0; a bridge paired to another subject; an unknown role.
        # BRIDGE FAIL (pairing): the bridge file's own subject_id differing from its pin
        s0 = {
            "assets": [
                {
                    "path": "sub-x/sub-x_ses-20250101T000000.nwb",
                    "sha256": "0",
                    "subject": "sample-well014",
                    "asset_id": "s",
                }
            ]
        }
        must_refuse("(n) retest", lambda: gate_overlap(pin, s0), "(n)")
        bridge = {**entry, "role": "bridge", "paired_sorted_asset_id": "s", "subject": "HO1"}
        must_refuse("(n) bridge", lambda: gate_overlap(fixture_pin_0b([bridge]), s0), "(n)")
        must_refuse(
            "(n) role",
            lambda: gate_overlap(fixture_pin_0b([{**entry, "role": "x"}]), {"assets": []}),
            "unknown role",
        )
        must_refuse(
            "bridge pairing",
            lambda: run(e={**entry, "role": "bridge", "subject": "HO1"}),
            "BRIDGE FAIL (pairing)",
        )
        # (m) the order refuses a well carrying one age twice
        must_refuse("(m) age twice", lambda: retest_order(fixture_pin_0b([entry, entry])), "(m)")
        # (b)=(g) a sha and a size mismatch, both transfer faults (no verdict); (a)
        must_refuse("(b)", lambda: run(e={**entry, "sha256": "0" * 64}), "(b)")
        try:
            run(e={**entry, "size": 1})
        except InstrumentRefusal:
            pass
        except IngestRefused:
            failures.append("(b): a byte mismatch was a verdict, not a transfer fault")
        must_refuse("(a)", lambda: run(p=fixture_pin_0b([entry], "")), "(a)")
        # (l) stimulation, templates, epochs, two series, none, no rate, a lossy filter, a NaN map row, a
        # region of the wrong length, no electrodes table
        for label, kw in (
            ("(l) stimulus", {"stimulus": True}),
            ("(l) templates", {"templates": True}),
            ("(l) epochs", {"epochs": True}),
            ("(l) two series", {"n_series": 2}),
            ("(l) no series", {"n_series": 0}),
            ("(l) no rate", {"with_rate": False}),
            ("(l) filter", {"scaleoffset": True}),
            ("(l) map nan", {"map_nan": True}),
            ("(l) region", {"region": [0, 1, 2]}),
            ("(l) no table", {"table": False}),
            ("(l) x/y only", {"map_cols": ("x", "y")}),
            ("(l) rel_z", {"rel_z": True}),
        ):
            bad = write_fixture_raw(td / f"{re.sub(r'\W', '_', label[4:])}.nwb", **kw)
            e_bad = fixture_entry_0b(bad)
            must_refuse(
                label, lambda b=bad, e=e_bad: run(e=e, p=fixture_pin_0b([e]), path=b), "(l)"
            )
        # (d) a series that starts after 0 s (og1-int #4829)
        late0 = write_fixture_raw(td / "t0.nwb", t0=0.5)
        e_t0 = fixture_entry_0b(late0)
        must_refuse(
            "(d) t0",
            lambda: run(e=e_t0, p=fixture_pin_0b([e_t0]), path=late0),
            "(d) the series starts",
        )
        # (h) control fails; its bound leaves no (j) room; G3 fails on this file
        must_refuse("(h) control", lambda: run(c={**ctl, "pass": False}), "(h)")
        must_refuse("(h) bound", lambda: run(c={**ctl, "drift_bound_um": 2.5}), "(h) drift bound")
        must_refuse(
            "(h) G3",
            lambda: run(
                fake_sorter(
                    ph, code=3, edit=lambda u, f: f.update(status="refused:g3", g3={"pass": False})
                )
            ),
            "(h) G3",
        )
        # instrument refusals: a crash, a non-finite per-file value, an unset sort venv
        must_refuse("crash", lambda: run(fake_sorter(ph, code=1)), "crashed")
        for code, status in ((EXIT_REFUSED, "refused:c0"), (0, "refused:g3")):
            try:
                run(fake_sorter(ph, code=code, edit=lambda u, f, s=status: f.update(status=s)))
                failures.append(f"exit {code} + {status}: accepted")
            except InstrumentRefusal:
                pass
            except IngestRefused as e:
                failures.append(
                    f"exit {code} + {status} was a verdict, not an instrument refusal: {e}"
                )
        must_refuse("non-finite", lambda: run(peak(math.nan)), "non-finite")
        must_refuse("venv", lambda: sort_python(""), "OG1_SORT_VENV")
        # (c) zero units, unsorted, negative, float with a NaN, counts that do not split the samples, float
        # counts
        must_refuse("(c) zero units", lambda: run(fake_sorter(ph, trains=[])), "(c) zero units")
        must_refuse("(c) unsorted", lambda: run(fake_sorter(ph, trains=[[5, 3, 900]])), "(c)")
        must_refuse("(c) negative", lambda: run(fake_sorter(ph, trains=[[-1, 300, 900]])), "(c)")
        must_refuse("(c) float nan", lambda: run(_float_train_sorter(ph)), "(c)")
        split = td / "split"
        fake_sorter(ph)(raw, split)
        with np.load(split / "sort.npz", allow_pickle=False) as z:
            arrays = {k: z[k] for k in z.files}
        arrays["spike_counts"] = arrays["spike_counts"] + 1
        np.savez(split / "sort.npz", **arrays)
        must_refuse("(c) counts", lambda: read_handoff(split), "(c)")
        arrays["spike_counts"] = (arrays["spike_counts"] - 1).astype(np.float64)
        np.savez(split / "sort.npz", **arrays)
        must_refuse("(c) float counts", lambda: read_handoff(split), "(c)")
        # (d) past n_samples, a 30 kHz rate
        must_refuse("(d) span", lambda: run(fake_sorter(ph, trains=[[100, 900, 20000]])), "(d)")
        must_refuse(
            "(d) rate",
            lambda: gate_sorted_span([np.array([1, 2], np.int64)], _FIXTURE_SAMPLES, 30000.0),
            "(d)",
        )

        # (i) a planted disagreement; a 1-spike unit is dropped and the file kept
        def lie(u, f):
            u["isi_violation_fraction"][0] += 1e-12

        must_refuse("(i) recompute", lambda: run(fake_sorter(ph, edit=lie)), "(i)")
        one = run(fake_sorter(ph, trains=[np.arange(100, 19000, 250), [700]]))
        if one["i_drops"]["units_dropped"] != 1 or one["units"] != 1:
            failures.append(
                f"(i) 1-spike unit: expected 'unit dropped, file kept', got {one['i_drops']}"
            )
        with np.load(td / "out" / one["artifact"], allow_pickle=False) as z:
            if [z[k].shape for k in ("spike_counts", "unit_id", "x_um", "snr")] != [(1,)] * 4 or (
                z["unit_id"].tolist() != [0]
            ):
                failures.append("(i) 1-spike unit: the dropped unit reached the artifact")
        (td / "out" / one["artifact"]).unlink()
        # (j) a planted 2x-bound peak, and one just above bound - 2.5; (k) outside the hull, non-finite
        must_refuse("(j) 2x", lambda: run(peak(20.0)), "(j)")
        must_refuse("(j) margin", lambda: run(peak(7.6)), "(j)")
        must_refuse(
            "(k) hull",
            lambda: run(fake_sorter(ph, edit=lambda u, f: u["x_um"].__setitem__(0, 40.0))),
            "outside the routed hull",
        )
        must_refuse(
            "(k) nan",
            lambda: run(fake_sorter(ph, edit=lambda u, f: u["y_um"].__setitem__(0, math.nan))),
            "non-finite position",
        )
        # (e'') one spike moved by one sample
        good = run()
        trains = fixture_trains()
        trains[1] = trains[1].copy()
        trains[1][3] += 1
        must_refuse("(e'')", lambda: gate_roundtrip(td / "out" / good["artifact"], trains), "(e'')")
        # (m) a file completed twice; a run off the order prefix
        log = [
            {"path": "a", "pin_hash": ph, "outcome": o, "reason": ""}
            for o in ("accepted", "refused")
        ]
        must_refuse("(m) twice", lambda: gate_selection(log, ["a", "b"], ph), "(m)")
        must_refuse("(m) prefix", lambda: gate_selection(log[:1], ["b", "a"], ph), "(m)")
        # seal: a planted test naming the sealed prefix; the real tree is clean
        (td / "tree" / "tests").mkdir(parents=True)
        (td / "tree" / "tests" / "t.py").write_text(f"X = '{OG1B_PREFIX}x'\n", "utf-8")
        if seal_problems(td / "tree") != ["tests/t.py"]:
            failures.append("seal: a planted file naming the sealed prefix was not found")
        if hits := seal_problems():
            failures.append(f"seal: the tree names the sealed directory or prefix in {hits}")
        _selfcheck_unseal(td / "seal", must_refuse, failures)


def _selfcheck_unseal(root, must_refuse, failures):
    """load_0b's reds. The record in ANOTHER file is one that WOULD unseal if it were read."""
    ev = root / EVIDENCE
    ev.parent.mkdir(parents=True)
    ref = "specs/r/evidence/r.md"
    (root / ref).parent.mkdir(parents=True)
    rec = "NULL-RECORD: og1_succession_w10ms | units=n/a | ticks=239993 | seeds=200 | mde=0.1 | retest="
    retest = "RETEST-RECORD: {m} | axis=ticks | ticks=2399930 | result=null | of={of}\n"
    (root / ref).write_text(
        "# r\n"
        + retest.format(m="og1_succession_w10ms", of=EVIDENCE)
        + retest.format(m="og1_succession_w5ms", of="specs/x/evidence/x.md")
        + retest.format(m="m", of=EVIDENCE),
        "utf-8",
    )
    wrong_of = "specs/r/evidence/w.md"
    (root / wrong_of).write_text(
        "# w\n" + retest.format(m="og1_succession_w10ms", of="specs/x/evidence/x.md"), "utf-8"
    )
    ev.write_text("# og1\n", "utf-8")
    (ev.parent / "other.md").write_text(f"# x\n{rec}REF:{ref}#og1_succession_w10ms\n", "utf-8")
    sealed_dir = root / OG1B_DIR
    _write_json(sealed_dir / f"{OG1B_PREFIX}sessions.json", [])
    must_refuse("load_0b elsewhere", lambda: load_0b(sealed_dir, root), "sealed")

    def sealed(label):
        if unseal_problem(root) is None:
            failures.append(f"load_0b {label}: accepted the constructed red")

    for label, retest_value in (
        ("pending without history", f"PENDING since {'a' * 40}"),
        ("REF another method", f"REF:{ref}#og1_succession_w5ms"),
        ("REF non-OG1", f"REF:{ref}#m"),
        ("REF wrong of=", f"REF:{wrong_of}#og1_succession_w10ms"),
        ("REF absolute", f"REF:{(root / ref).as_posix()}#og1_succession_w10ms"),
        ("STRUCTURAL", "STRUCTURAL: the re-test read BLIND, lab route owed (D7)"),
    ):
        ev.write_text(f"# og1\n{rec}{retest_value}\n", "utf-8")
        sealed(label)
    good = f"{rec}REF:{ref}#og1_succession_w10ms"
    ev.write_text(f"# og1\n{good}\n{good.replace('w10ms |', 'w5ms |', 1)}\n", "utf-8")
    sealed("one bad of two")
    ev.write_text(f"# og1\n{good}\n", "utf-8")
    if (problem := unseal_problem(root)) is not None or load_0b(sealed_dir, root) != []:
        failures.append(f"load_0b: a REF to its own RETEST-RECORD did not unseal: {problem}")
    outside = root.parent / "outside"
    _write_json(outside / f"{OG1B_PREFIX}sessions.json", [])
    must_refuse("load_0b another directory", lambda: load_0b(outside, root), "not the sealed")
    if unseal_problem() is None:
        failures.append("load_0b: the real tree unseals with no NULL-RECORD")


def _selfcheck():
    """Every gate's constructed red, then a green control, on synthetic fixtures. No download."""
    import tempfile

    import numpy as np

    failures = []

    def must_refuse(label, gate, needle):
        try:
            gate()
        except IngestRefused as e:
            if needle not in str(e):
                failures.append(f"{label}: refused for the wrong reason: {e}")
            return
        except Exception as e:  # a red that crashes instead of refusing is a failure, never a pass
            failures.append(f"{label}: crashed instead of refusing: {e!r}")
            return
        failures.append(f"{label}: accepted the constructed red")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = write_fixture_nwb(td / "good.nwb")
        entry = fixture_entry(good)
        pin = fixture_pin(entry)
        rows = ingest_file(good, entry, pin, td / "out")
        with np.load(td / "out" / artifact_name(entry), allow_pickle=False) as z:
            if not (
                z["spike_times"].size == 6
                and int(z["spike_times_index"][-1]) == 6
                and float(z["duration_s"]) == 2.0005
            ):
                failures.append("green control: artifact does not round-trip")
            if not (
                list(z["x_pos"]) == [0.0, 100.0, 200.0]
                and list(z["y_pos"]) == [0.0, 50.0, 100.0]
                and z["x_pos"].dtype == np.float64
            ):
                failures.append("green control: positions do not round-trip")
        if (
            rows["d_time_units"]["distance_s"]["seconds"]
            >= rows["d_time_units"]["distance_s"]["milliseconds"]
        ):
            failures.append("green control: seconds not closest")

        # (a) license empty
        must_refuse("(a)", lambda: gate_license(fixture_pin(entry, "")), "(a)")
        # (b) one byte flipped
        raw = bytearray(good.read_bytes())
        raw[len(raw) // 2] ^= 0x01
        flipped = td / "flipped.nwb"
        flipped.write_bytes(bytes(raw))
        must_refuse("(b)", lambda: gate_bytes(flipped, entry), "(b)")
        # (c) truncated index
        bad_c = write_fixture_nwb(td / "c.nwb", index=[3, 5, 5])
        must_refuse(
            "(c)",
            lambda: ingest_file(bad_c, fixture_entry(bad_c), fixture_pin(fixture_entry(bad_c)), td),
            "(c)",
        )
        # (c) a NaN time, a negative time
        for label, units in (
            ("(c nan)", [[0.1006, float("nan")], [0.3009]]),
            ("(c neg)", [[-0.4, 0.5004], [0.3009]]),
        ):
            bad = write_fixture_nwb(td / f"{label[3:6]}.nwb", units=units)
            e_bad = fixture_entry(bad)
            must_refuse(
                label,
                lambda b=bad, e=e_bad: ingest_file(b, e, fixture_pin(e), td),
                "(c)",
            )
        # (c) a units table without positions
        nopos = write_fixture_nwb(td / "nopos.nwb", positions=False)
        must_refuse(
            "(c pos)",
            lambda: ingest_file(nopos, fixture_entry(nopos), fixture_pin(fixture_entry(nopos)), td),
            "no x_pos",
        )
        # (d) spike times x 1000
        bad_d = write_fixture_nwb(
            td / "d.nwb", units=[[100.0, 500.0, 1200.0], [300.0, 1900.0], [700.0]]
        )
        must_refuse(
            "(d)",
            lambda: ingest_file(bad_d, fixture_entry(bad_d), fixture_pin(fixture_entry(bad_d)), td),
            "(d)",
        )
        # (d) spikes up to 1.9 s in a 1.0 s span
        late = write_fixture_nwb(td / "late.nwb", units=[[0.1006, 1.9003], [0.3009]], bins=1000)
        must_refuse(
            "(d span end)",
            lambda: ingest_file(late, fixture_entry(late), fixture_pin(fixture_entry(late)), td),
            "at or past",
        )
        # (d) no recorded span
        nospan = write_fixture_nwb(td / "n.nwb", span=False)
        must_refuse(
            "(d span)",
            lambda: ingest_file(
                nospan, fixture_entry(nospan), fixture_pin(fixture_entry(nospan)), td
            ),
            "(d)",
        )
        # (d) a span that starts after 0 s (og1-int #4829, review F5)
        import h5py

        shifted = write_fixture_nwb(td / "t0.nwb")
        with h5py.File(str(shifted), "a") as f:
            f["processing/curated_binning/t_spk_mat/starting_time"][()] = 0.5
        must_refuse(
            "(d t0)",
            lambda: ingest_file(
                shifted, fixture_entry(shifted), fixture_pin(fixture_entry(shifted)), td
            ),
            "not 0",
        )
        # (e') times x 1000 against the true raster; unit-index off-by-one; one planted bin flip
        fl = np.array([t for u in _FIXTURE_UNITS for t in u])
        ix = np.cumsum([len(u) for u in _FIXTURE_UNITS])
        true_r = rebuild_raster(fl, ix, 2000, 1000.0).astype("u1")
        must_refuse(
            "(e' x1000)", lambda: gate_reproduce(fl * 1000, ix, true_r, 0.0, 1000.0), "(e')"
        )
        must_refuse(
            "(e' col)",
            lambda: gate_reproduce(fl, ix, np.roll(true_r, 1, axis=1), 0.0, 1000.0),
            "(e')",
        )
        flip = true_r.copy()
        flip[777, 1] ^= 1
        must_refuse("(e' flip)", lambda: gate_reproduce(fl, ix, flip, 0.0, 1000.0), "(777, 1)")
        # duplicates: identical arrays -> duplicate; one spike moved by 1e-9 -> distinct
        dup_rows = []
        for sess, units in (
            ("20250101T000001", _FIXTURE_UNITS),
            ("20250101T000002", _FIXTURE_UNITS),
            (
                "20250101T000003",
                [
                    [t + 1e-9 if (i, j) == (0, 0) else t for j, t in enumerate(u)]
                    for i, u in enumerate(_FIXTURE_UNITS)
                ],
            ),
        ):
            q = write_fixture_nwb(td / f"{sess}.nwb", units=units)
            e2 = fixture_entry(q, name=f"sub-HO1/sub-HO1_ses-{sess}.nwb")
            dup_rows.append({"outcome": "ok", **ingest_file(q, e2, fixture_pin(e2), td / "dup")})
        man = session_manifest(
            td / "dup", dup_rows, {"assets": [{"subject": "HO1", "split": "dev"}]}
        )
        if [m["duplicate_of"] for m in man] != [None, "20250101T000001", None]:
            failures.append(f"duplicates: wrong grouping {[m['duplicate_of'] for m in man]}")
        if order_counts(np.array([1.0, 1.0, 0.5, 2.0, 0.1]), np.array([4, 5])) != (1, 1):
            failures.append("order_counts: wrong count on a planted unit")
        # pin != freeze
        freeze = [{"path": entry["path"], "MB": entry["size"] / 1e6, "sha": "0" * 64}]
        must_refuse("pin", lambda: check_pin_against_freeze(pin, freeze), "pin != freeze")
        if list((td / "out").glob("*.npz")) != [td / "out" / artifact_name(entry)]:
            failures.append("a refusal wrote an artifact")
    _selfcheck_0b(must_refuse, failures)
    if failures:
        for f in failures:
            print(f"organoid_ingest self-check FAILED: {f}")
        return 1
    print(
        "organoid_ingest self-check OK: reds (a)(b)(c)(c nan, negative, no positions)(d)(d-span)(d past span)(d t0)(e' x1000, column shift, flip)(pin) "
        "refuse, green control converts, duplicate rule groups; Stage 0b sorted kind: reds (f)(n)(bridge"
        " pairing)(m)(b)(a)(l)(h)(crash)(non-finite)(venv)(c)(d)(i)(j)(k)(e'')(seal)(load_0b) refuse, a"
        " 1-spike unit is dropped from the artifact with the file kept, a REF unseals"
    )
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["--convert"] and len(argv) == 2:
        rows = convert_all(argv[1])
        session_manifest(argv[1], rows)
        print(json.dumps(rows, indent=1, default=str))
        return 0 if all(r["outcome"] == "ok" for r in rows) else 1
    if argv[:1] == ["--sorted"] and len(argv) == 3 and argv[1] in ("retest", "bridge"):
        summary = run_sorted(argv[1], argv[2])
        print(json.dumps(summary, indent=1, default=str))
        return 0 if summary["status"] in ("stop target reached", "order exhausted") else 1
    return _selfcheck()


if __name__ == "__main__":
    sys.exit(main())
