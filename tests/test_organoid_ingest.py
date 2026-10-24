"""OG1 Stage 0 gates, each with a reachable red on a small synthetic HDF5 fixture."""

import json
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.sensorimotor import organoid_ingest as oi
from snn_data_lake.sensorimotor.organoid_ingest import IngestRefused

FREEZE = Path(r"D:\AI-project\lanes\organoid-og1-1023\og1_dandi_assets_freeze.json")


@pytest.fixture
def good(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "good.nwb")
    e = oi.fixture_entry(p)
    return p, e, oi.fixture_pin(e)


def test_green_control_converts_and_round_trips(good, tmp_path):
    p, e, pin = good
    r = oi.ingest_file(p, e, pin, tmp_path / "out")
    with np.load(tmp_path / "out" / oi.artifact_name(e), allow_pickle=False) as z:
        assert z["spike_times"].dtype == np.float64 and z["spike_times"].size == 6
        assert z["spike_times_index"].dtype == np.int64 and list(z["spike_times_index"]) == [
            3,
            5,
            6,
        ]
        assert float(z["duration_s"]) == 2.0005 and z["duration_s"].ndim == 0
        assert str(z["subject"]) == "HO1" and str(z["session"]) == "20250101T000000"
        assert str(z["source_sha256"]) == e["sha256"]
        assert z["x_pos"].dtype == np.float64 and list(z["x_pos"]) == [0.0, 100.0, 200.0]
        assert z["y_pos"].dtype == np.float64 and list(z["y_pos"]) == [0.0, 50.0, 100.0]
    assert r["devices"] == "none recorded in the file" and r["e_reproduce"]["mismatch_cells"] == 0


def test_a_license_empty_is_refused():
    with pytest.raises(IngestRefused, match=r"\(a\)"):
        oi.gate_license({"license": ""})
    with pytest.raises(IngestRefused, match=r"\(a\)"):
        oi.gate_license({"license": "spdx:Proprietary"})
    assert oi.gate_license({"license": "spdx:CC-BY-4.0"}) == "cc-by-4.0"


def test_b_flipped_byte_is_refused_before_h5py_opens(good, tmp_path, monkeypatch):
    p, e, pin = good
    raw = bytearray(p.read_bytes())
    raw[len(raw) // 2] ^= 1
    bad = tmp_path / "flipped.nwb"
    bad.write_bytes(bytes(raw))

    def boom(path):
        raise AssertionError("h5py opened a file whose bytes were never verified")

    monkeypatch.setattr(oi, "_open_h5", boom)
    with pytest.raises(IngestRefused, match=r"\(b\)"):
        oi.ingest_file(bad, e, pin, tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_b_wrong_size_is_refused(good):
    p, e, _ = good
    with pytest.raises(IngestRefused, match=r"\(b\)"):
        oi.gate_bytes(p, dict(e, size=e["size"] + 1))


def test_c_truncated_index_is_refused(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "c.nwb", index=[3, 5, 5])
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"\(c\).*truncated"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")


def test_c_decreasing_and_empty_index_are_refused(tmp_path):
    spikes = np.arange(6.0)
    with pytest.raises(IngestRefused, match=r"decreases"):
        oi.gate_index(spikes, np.array([4, 2, 6]))
    with pytest.raises(IngestRefused, match=r"zero units"):
        oi.gate_index(np.array([]), np.array([], dtype=np.int64))


def test_c_uint16_wrap_reads_as_int64_then_refuses(tmp_path):
    import h5py

    p = oi.write_fixture_nwb(tmp_path / "w.nwb")
    with h5py.File(str(p), "a") as f:
        del f["units/spike_times_index"]
        f.create_dataset(
            "units/spike_times_index", data=np.array([3, 5, 70000 % 65536], dtype=np.uint16)
        )
    with h5py.File(str(p), "r") as f:
        spikes, idx = oi.read_units(f)
    assert idx.dtype == np.int64
    with pytest.raises(IngestRefused, match=r"\(c\)"):
        oi.gate_index(spikes, idx)


def test_d_times_x1000_is_refused(tmp_path):
    p = oi.write_fixture_nwb(
        tmp_path / "d.nwb", units=[[100.0, 500.0, 1200.0], [300.0, 1900.0], [700.0]]
    )
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"\(d\).*milliseconds"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")


def test_d_samples_at_20khz_is_refused():
    with pytest.raises(IngestRefused, match=r"samples_20khz"):
        oi.gate_time_units(np.array([40000.0 * 3.0]), 3.0)


def test_d_no_recorded_span_is_refused(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "n.nwb", span=False)
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"no recording span"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")


def test_refusal_carries_readings_and_writes_no_artifact(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "d.nwb", units=[[100.0, 1900.0]])
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused) as ei:
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    assert ei.value.readings["n_units"] == 1 and "source_sha256" in ei.value.readings
    assert not list((tmp_path / "out").glob("*.npz")) if (tmp_path / "out").exists() else True


def test_pin_shape_and_freeze_check():
    pin = oi.load_pin()
    a = pin["assets"]
    assert pin["dandiset"] == "001603" and pin["version"] == "0.260923.0623" and len(a) == 24
    assert pin["license"] == "spdx:CC-BY-4.0" and pin["citation"].startswith(
        "van der Molen, Tjitse"
    )
    assert {x["subject"] for x in a if x["split"] == "dev"} == {"HO1", "HO2", "HO3", "HO4"}
    assert {x["subject"] for x in a if x["split"] == "held-out"} == {"HO5", "HO6", "HO7", "HO8"}
    assert all("_ecephys" not in x["path"] and len(x["sha256"]) == 64 for x in a)
    assert len({oi.artifact_name(x) for x in a}) == 24
    assert oi.gate_license(pin) == "cc-by-4.0"


def test_pin_differing_from_freeze_is_refused():
    pin = oi.load_pin()
    freeze = [{"path": x["path"], "MB": x["size"] / 1e6, "sha": x["sha256"]} for x in pin["assets"]]
    assert oi.check_pin_against_freeze(pin, freeze) == 24
    freeze[3] = dict(freeze[3], sha="0" * 64)
    with pytest.raises(IngestRefused, match=r"pin != freeze"):
        oi.check_pin_against_freeze(pin, freeze)
    with pytest.raises(IngestRefused, match=r"pin != freeze"):
        oi.check_pin_against_freeze(pin, freeze[:-1])


@pytest.mark.skipif(not FREEZE.exists(), reason="freeze-time census lives outside the repo")
def test_pin_equals_the_real_freeze_census():
    freeze = json.loads(FREEZE.read_text(encoding="utf-8-sig"))
    assert oi.check_pin_against_freeze(oi.load_pin(), freeze) == 24


def test_selfcheck_passes():
    assert oi._selfcheck() == 0


def _true(units=oi._FIXTURE_UNITS, bins=2000):
    fl = np.array([t for u in units for t in u])
    ix = np.cumsum([len(u) for u in units])
    return fl, ix, oi.rebuild_raster(fl, ix, bins, 1000.0).astype("u1")


def test_e_exact_reproduction_and_extremum_agreements():
    fl, ix, r = _true()
    out = oi.gate_reproduce(fl, ix, r, 0.0, 1000.0)
    a = out["agreement"]
    assert a["declared"] == 1.0 and out["mismatch_cells"] == 0
    for k in ("floor", "round", "floor_plus_half", "shift_plus1", "shift_minus1"):
        assert a[k] < 1.0, k


def test_e_plain_floor_raster_is_refused():
    """A1.1's old declaration: a raster built with plain floor no longer reproduces."""
    fl, ix, _ = _true()
    plain = oi.rebuild_raster(fl, ix, 2000, 1000.0, 0.0, "floor").astype("u1")
    with pytest.raises(IngestRefused, match=r"\(e'\) rebuilt raster != stored"):
        oi.gate_reproduce(fl, ix, plain, 0.0, 1000.0)


def test_e_rows_below_zero_are_dropped_and_row_zero_is_kept():
    spikes = np.array([0.0004, 0.0006])  # x = 0.4 -> row -1 (dropped); x = 0.6 -> row 0
    r = oi.rebuild_raster(spikes, np.array([1, 2]), 5, 1000.0)
    assert r.sum() == 1 and r[0, 1] and not r[:, 0].any()


def test_e_times_x1000_is_refused():
    fl, ix, r = _true()
    with pytest.raises(IngestRefused, match=r"\(e'\) rebuilt raster != stored"):
        oi.gate_reproduce(fl * 1000, ix, r, 0.0, 1000.0)


def test_e_unit_index_off_by_one_is_refused():
    fl, ix, r = _true()
    with pytest.raises(IngestRefused, match=r"\(e'\)"):
        oi.gate_reproduce(fl, ix, np.roll(r, 1, axis=1), 0.0, 1000.0)


def test_e_single_bin_flip_is_refused_and_reports_the_cell():
    fl, ix, r = _true()
    r[777, 1] ^= 1
    with pytest.raises(IngestRefused, match=r"\(777, 1\)") as ei:
        oi.gate_reproduce(fl, ix, r, 0.0, 1000.0)
    assert ei.value.readings["mismatch_cells"] == 1 and ei.value.readings["mismatch_fraction"] > 0


def test_e_round_convention_stored_raster_is_refused():
    fl, ix, _ = _true()
    rnd = oi.rebuild_raster(fl, ix, 2000, 1000.0, 0.0, "round").astype("u1")
    with pytest.raises(IngestRefused, match=r"\(e'\)"):
        oi.gate_reproduce(fl, ix, rnd, 0.0, 1000.0)


def test_e_extremum_rule_refuses_when_the_data_cannot_tell_floor_from_declared():
    same = [[0.1006], [0.3006], [0.7006]]  # every remainder >= 0.5: floor == declared
    fl, ix, r = _true(same)
    with pytest.raises(IngestRefused, match=r"not decided by the data"):
        oi.gate_reproduce(fl, ix, r, 0.0, 1000.0)


def test_e_through_ingest_file_refuses_a_flipped_stored_raster(tmp_path):
    _, _, r = _true()
    r[1, 0] ^= 1
    p = oi.write_fixture_nwb(tmp_path / "f.nwb", raster=r)
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"\(e'\)") as ei:
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    assert not (tmp_path / "out").exists() and ei.value.readings["n_units"] == 3


def _rows(tmp_path, specs):
    rows = []
    for sess, units in specs:
        q = oi.write_fixture_nwb(tmp_path / f"{sess}.nwb", units=units)
        e = oi.fixture_entry(q, name=f"sub-HO1/sub-HO1_ses-{sess}.nwb")
        rows.append({"outcome": "ok", **oi.ingest_file(q, e, oi.fixture_pin(e), tmp_path / "o")})
    return rows


PIN = {"assets": [{"subject": "HO1", "split": "dev"}]}


def test_duplicates_identical_arrays_keep_the_lexicographically_first(tmp_path):
    u = oi._FIXTURE_UNITS
    rows = _rows(tmp_path, [("20250101T000009", u), ("20250101T000001", u)])
    man = oi.session_manifest(tmp_path / "o", rows, PIN)
    assert [(m["session"], m["duplicate_of"]) for m in man] == [
        ("20250101T000001", None),
        ("20250101T000009", "20250101T000001"),
    ]
    saved = json.loads((tmp_path / "o" / "og1_sessions.json").read_text(encoding="utf-8"))
    keys = (
        "npz subject session split source_sha256 units duration_s duplicate_of "
        "dup_timestamps out_of_order"
    ).split()
    assert set(saved[0]) == set(keys)
    assert saved[0]["split"] == "dev" and saved[0]["units"] == 3


def test_one_spike_moved_by_1e9_is_not_a_duplicate(tmp_path):
    u = oi._FIXTURE_UNITS
    moved = [
        [t + (1e-9 if (i, j) == (0, 0) else 0.0) for j, t in enumerate(v)] for i, v in enumerate(u)
    ]
    man = oi.session_manifest(
        tmp_path / "o", _rows(tmp_path, [("20250101T000001", u), ("20250101T000002", moved)]), PIN
    )
    assert [m["duplicate_of"] for m in man] == [None, None]


def test_equal_counts_but_different_spikes_are_not_duplicates(tmp_path):
    a = [[0.1006, 0.5004], [0.3009]]
    b = [[0.2006, 0.6004], [0.4009]]
    man = oi.session_manifest(
        tmp_path / "o", _rows(tmp_path, [("20250101T000001", a), ("20250101T000002", b)]), PIN
    )
    assert [m["duplicate_of"] for m in man] == [None, None]


def _refused(tmp_path, name, match, **kw):
    p = oi.write_fixture_nwb(tmp_path / name, **kw)
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=match):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_c_nan_spike_time_is_refused(tmp_path):
    _refused(tmp_path, "nan.nwb", r"\(c\).*not finite", units=[[0.1006, float("nan")], [0.3009]])


def test_c_infinite_spike_time_is_refused(tmp_path):
    _refused(tmp_path, "inf.nwb", r"\(c\).*not finite", units=[[0.1006, float("inf")], [0.3009]])


def test_c_negative_spike_time_is_refused(tmp_path):
    _refused(tmp_path, "neg.nwb", r"\(c\).*negative \(-0\.4", units=[[-0.4, 0.5004], [0.3009]])


def test_d_spikes_past_the_recorded_span_are_refused(tmp_path):
    _refused(
        tmp_path,
        "late.nwb",
        r"\(d\).*at or past the recorded span 1\.0005 s",
        units=[[0.1006, 1.9003], [0.3009]],
        bins=1000,
    )


def test_d_a_spike_exactly_at_the_span_is_refused_and_just_inside_is_not():
    with pytest.raises(IngestRefused, match=r"at or past"):
        oi.gate_time_units(np.array([0.5, 2.0]), 2.0)
    assert oi.gate_time_units(np.array([0.5, 1.999]), 2.0)["last_spike"] == 1.999


def _drop(path, key):
    import h5py

    with h5py.File(str(path), "a") as f:
        del f["units/" + key]


@pytest.mark.parametrize("key", ["x_pos", "y_pos"])
def test_c_units_table_without_positions_is_refused(tmp_path, key):
    p = oi.write_fixture_nwb(tmp_path / "np.nwb")
    _drop(p, key)
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=rf"\(c\).*no {key}"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    assert not (tmp_path / "out").exists()


def test_c_positions_wrong_length_or_nan_are_refused(tmp_path):
    import h5py

    p = oi.write_fixture_nwb(tmp_path / "short.nwb")
    _drop(p, "x_pos")
    with h5py.File(str(p), "a") as f:
        f.create_dataset("units/x_pos", data=np.array([1.0, 2.0]))
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"x_pos has shape"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    q = oi.write_fixture_nwb(tmp_path / "nanpos.nwb")
    _drop(q, "y_pos")
    with h5py.File(str(q), "a") as f:
        f.create_dataset("units/y_pos", data=np.array([1.0, np.nan, 3.0]))
    e = oi.fixture_entry(q)
    with pytest.raises(IngestRefused, match=r"y_pos holds a non-finite"):
        oi.ingest_file(q, e, oi.fixture_pin(e), tmp_path / "out")


def test_positions_are_the_units_table_values_in_nwb_order(tmp_path):
    import h5py

    p = oi.write_fixture_nwb(tmp_path / "pos.nwb")
    _drop(p, "x_pos")
    with h5py.File(str(p), "a") as f:
        f.create_dataset("units/x_pos", data=np.array([700.5, 122.0, 3798.0]))
    e = oi.fixture_entry(p)
    oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    with np.load(tmp_path / "out" / oi.artifact_name(e), allow_pickle=False) as z:
        assert list(z["x_pos"]) == [700.5, 122.0, 3798.0] and list(z["y_pos"]) == [0.0, 50.0, 100.0]


def test_order_counts_skip_the_unit_boundary():
    st = np.array([1.0, 1.0, 0.5, 2.0, 0.1])  # unit 0 = first four, unit 1 = [0.1]
    assert oi.order_counts(st, np.array([4, 5])) == (1, 1)
    assert oi.order_counts(np.array([5.0, 1.0]), np.array([1, 2])) == (0, 0)
    assert oi.order_counts(np.array([1.0]), np.array([1])) == (0, 0)


def test_manifest_records_planted_duplicates_and_out_of_order(tmp_path):
    planted = [[0.1006, 0.1006, 0.7002, 0.5004], [0.3009, 1.9003]]
    clean = oi._FIXTURE_UNITS
    rows = _rows(tmp_path, [("20250101T000001", planted), ("20250101T000002", clean)])
    man = oi.session_manifest(tmp_path / "o", rows, PIN)
    assert [(m["dup_timestamps"], m["out_of_order"]) for m in man] == [(1, 1), (0, 0)]
    saved = json.loads((tmp_path / "o" / "og1_sessions.json").read_text(encoding="utf-8"))
    assert [(m["dup_timestamps"], m["out_of_order"]) for m in saved] == [(1, 1), (0, 0)]


def test_d_span_is_the_a21_raster_edge_n_rows_plus_half_over_rate(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "s.nwb", bins=1000)
    import h5py

    with h5py.File(str(p), "r") as f:
        assert oi.recorded_span(f)[0] == 1.0005


def test_d_spike_at_exactly_the_raster_edge_is_refused(tmp_path):
    _refused(
        tmp_path,
        "edge.nwb",
        r"\(d\).*at or past the recorded span 1\.0005 s",
        units=[[0.1006, 1.0005], [0.3009]],
        bins=1000,
    )


def test_d_spike_just_below_the_raster_edge_is_accepted(tmp_path):
    p = oi.write_fixture_nwb(tmp_path / "in.nwb", units=[[0.1006, 1.0004], [0.3009]], bins=1000)
    e = oi.fixture_entry(p)
    r = oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")
    assert r["duration_s"] == 1.0005 and r["d_time_units"]["last_spike"] == 1.0004


# =============================================================================================
# Stage 0b, the sorted kind (A8). Sealed names come from the module's constants, never literals.
# =============================================================================================
import hashlib  # noqa: E402
import math  # noqa: E402
import subprocess  # noqa: E402

FIRST_8 = [
    "sub-sample-well014/sub-sample-well014_ses-20260622T185903_ecephys.nwb",
    "sub-sample-well009/sub-sample-well009_ses-20260622T202514_ecephys.nwb",
    "sub-sample-well012/sub-sample-well012_ses-20260622T225444_ecephys.nwb",
    "sub-sample-well020/sub-sample-well020_ses-20260623T005311_ecephys.nwb",
    "sub-sample-well016/sub-sample-well016_ses-20260622T185903_ecephys.nwb",
    "sub-sample-well002/sub-sample-well002_ses-20260622T195034_ecephys.nwb",
    "sub-sample-well018/sub-sample-well018_ses-20260622T231116_ecephys.nwb",
    "sub-sample-well022/sub-sample-well022_ses-20260623T005311_ecephys.nwb",
]
REC = "NULL-RECORD: og1_succession_w10ms | units=n/a | ticks=239993 | seeds=200 | mde=0.1 | retest="
RETEST = "RETEST-RECORD: {m} | axis=ticks | ticks=2399930 | result=null | of={of}\n"


# ---------------------------------------------------------------- the pin, the order, the bins


def test_0b_pin_has_120_retest_and_2_paired_bridge_entries():
    pin = oi.load_pin_0b()
    retest = [a for a in pin["assets"] if a["role"] == "retest"]
    bridge = [a for a in pin["assets"] if a["role"] == "bridge"]
    assert len(retest) == 120 and sum(a["size"] for a in retest) == 261_232_362_266
    assert sum(a["path"].startswith("sub-sample-well") for a in retest) == 96
    assert pin["sources"]["001872"]["version"] == "0.260630.1038"
    assert pin["sources"]["001603"]["version"] == "0.260923.0623"
    assert {s["license"] for s in pin["sources"].values()} == {"spdx:CC-BY-4.0"}
    for a in pin["assets"]:
        assert len(a["sha256"]) == 64 and a["size"] > 0 and a["age"]
        assert a["path"].split("/")[0] == f"sub-{a['subject']}"
    assert [(b["subject"], b["size"], b["paired_sorted_asset_id"][:8]) for b in bridge] == [
        ("HO1", 2_149_923_599, "27acb682"),
        ("HO4", 2_178_130_991, "0ca461d3"),
    ]


def test_section3_order_pins_the_first_8_paths_and_the_44_file_prefix():
    order = oi.retest_order(oi.load_pin_0b())
    assert len(order) == 96 and [a["path"] for a in order[:8]] == FIRST_8
    assert len({a["subject"] for a in order[:24]}) == 24
    assert round(sum(a["size"] for a in order[:44]) / 1e9, 1) == 121.0


def test_bins_null_ticks_and_the_10khz_reading_are_a8s():
    assert oi.bins(1.0, 5) == 200 and oi.bins(0.0049, 5) == 0 and oi.bins(2.0, 50) == 40
    assert oi.bins(600.0, 20) == 30_000 and oi.bins(4.35, 5) == 870  # round, not int: 869
    assert oi.NULL_TICKS == {5: 479_987, 10: 239_993, 20: 119_995, 50: 47_997}
    assert (oi.PASS_X, oi.STOP_X) == (10, 11)
    assert oi.TIME_READINGS["samples_10khz"] == 1e-4


# ---------------------------------------------------------------- (n) overlap


def test_n_real_pins_share_nothing_and_the_bridge_pairs_by_subject():
    assert oi.gate_overlap(oi.load_pin_0b(), oi.load_pin()) == {"retest": 120, "bridge": 2}


def test_n_reds_a_shared_sha_session_or_subject_a_mispaired_bridge_and_an_unknown_role():
    s0 = {
        "assets": [
            {
                "path": "sub-a/sub-a_ses-20250101T000000.nwb",
                "sha256": "f" * 64,
                "subject": "a",
                "asset_id": "q",
            }
        ]
    }
    base = {
        "role": "retest",
        "path": "sub-b/sub-b_ses-20260101T000000_ecephys.nwb",
        "sha256": "e" * 64,
        "subject": "b",
    }
    assert oi.gate_overlap({"assets": [base]}, s0) == {"retest": 1, "bridge": 0}
    for planted in (
        {"sha256": "f" * 64},
        {"subject": "a"},
        {"path": "sub-b/sub-b_ses-20250101T000000_x.nwb"},
        {"role": "spare"},
    ):
        with pytest.raises(IngestRefused, match=r"\(n\)"):
            oi.gate_overlap({"assets": [{**base, **planted}]}, s0)
    bridge = {**base, "role": "bridge", "paired_sorted_asset_id": "q"}
    with pytest.raises(IngestRefused, match=r"\(n\) bridge"):
        oi.gate_overlap({"assets": [bridge]}, s0)
    assert oi.gate_overlap({"assets": [{**bridge, "subject": "a"}]}, s0)["bridge"] == 1


def test_m_the_order_refuses_a_well_carrying_one_age_twice():
    e = {"role": "retest", "path": "sub-sample-well001/x_ses-20260101T000000.nwb", "age": "P52D"}
    with pytest.raises(IngestRefused, match="twice"):
        oi.retest_order({"assets": [{**e, "subject": "sample-well001"}] * 2})


# ---------------------------------------------------------------- (f) the tool pin


def test_tool_pin_c0_is_three_digests_and_pin_final_adds_the_sidecars(tmp_path):
    script, lock, _ = oi.write_fixture_tool(tmp_path)
    params = '{"drift_bound_choices_um":[10.0],"sorter":"kilosort4"}'
    c0 = '{"batch_seconds":2.0,"drift_bound_um":10.0}'
    digests = [
        hashlib.sha256(script.read_bytes()).hexdigest(),
        hashlib.sha256(lock.read_bytes()).hexdigest(),
        hashlib.sha256(params.encode()).hexdigest(),
        hashlib.sha256(c0.encode()).hexdigest(),
    ]
    pins = oi.tool_pin(script, lock)
    assert (
        pins["pin_c0"]
        == hashlib.sha256("".join(d + "\n" for d in digests[:3]).encode()).hexdigest()
    )
    assert (
        pins["pin_final"] == hashlib.sha256("".join(d + "\n" for d in digests).encode()).hexdigest()
    )


def test_a_sidecar_edit_moves_pin_final_only_and_a_params_edit_moves_both(tmp_path):
    script, lock, _ = oi.write_fixture_tool(tmp_path)
    before = oi.tool_pin(script, lock)
    script.with_name("og1_sort_c0.json").write_text(
        '{"drift_bound_um": 20.0, "batch_seconds": 2.0}', encoding="utf-8"
    )
    side = oi.tool_pin(script, lock)
    assert side["pin_c0"] == before["pin_c0"] and side["pin_final"] != before["pin_final"]
    script.write_text('PARAMS = {"sorter": "x"}\n', encoding="utf-8")
    both = oi.tool_pin(script, lock)
    assert both["pin_c0"] != side["pin_c0"] and both["pin_final"] != side["pin_final"]


@pytest.mark.parametrize("sidecar", [None, "[]", '{"batch_seconds": 2.0}', "{not json"])
def test_f_a_missing_or_malformed_sidecar_is_an_instrument_refusal(tmp_path, sidecar):
    script, lock, _ = oi.write_fixture_tool(tmp_path)
    side = script.with_name("og1_sort_c0.json")
    if sidecar is None:
        side.replace(tmp_path / "moved.json")
    else:
        side.write_text(sidecar, encoding="utf-8")
    with pytest.raises(oi.InstrumentRefusal, match="C0 sidecar"):
        oi.tool_pin(script, lock)


def test_tool_pin_reads_crlf_as_lf(tmp_path):
    script, lock, _ = oi.write_fixture_tool(tmp_path / "lf")
    crlf = tmp_path / "crlf"
    crlf.mkdir()
    for p in (script, lock, script.with_name("og1_sort_c0.json")):
        (crlf / p.name).write_bytes(p.read_bytes().replace(b"\n", b"\r\n"))
    assert b"\r\n" in (crlf / script.name).read_bytes()
    assert oi.tool_pin(crlf / script.name, crlf / lock.name) == oi.tool_pin(script, lock)


def test_name_versions_normalises_names_and_skips_hashes_and_comments():
    lock = (
        "Foo_Bar==1.0 \\\n    --hash=sha256:00\n    # via x==9\n"
        "torch==2.9.0+cu130\nzope.Interface==7\n"
    )
    assert oi.name_versions(lock) == {"foo-bar==1.0", "torch==2.9.0+cu130", "zope-interface==7"}


def test_f_reds_freeze_drift_either_way_an_empty_lock_and_the_control_pin(tmp_path):
    script, lock, freeze = oi.write_fixture_tool(tmp_path)
    ctl = oi.fixture_control(oi.tool_pin(script, lock))
    assert oi.gate_tool_pin(ctl, freeze, script, lock)["packages"] == 1
    for frz in ("numpy==2.5.2\n", freeze + "torch==2.9\n", ""):
        with pytest.raises(oi.InstrumentRefusal, match="freeze != lock"):
            oi.gate_tool_pin(ctl, frz, script, lock)
    empty = tmp_path / "empty.lock"
    empty.write_bytes(b"# nothing\n")
    with pytest.raises(oi.InstrumentRefusal, match="freeze != lock"):
        oi.gate_tool_pin(ctl, "", script, empty)
    for key in ("pin_c0", "pin_final"):
        with pytest.raises(oi.InstrumentRefusal, match=f"control artifact {key}"):
            oi.gate_tool_pin({**ctl, key: "1" * 64}, freeze, script, lock)
    with pytest.raises(oi.InstrumentRefusal, match="drift bound"):
        oi.gate_tool_pin({**ctl, "drift_bound_um": 20.0}, freeze, script, lock)


def test_f_an_unset_sidecar_refuses_the_campaign(tmp_path):
    script, lock, freeze = oi.write_fixture_tool(tmp_path)
    script.with_name("og1_sort_c0.json").write_text(
        '{"batch_seconds": null, "drift_bound_um": null}', encoding="utf-8"
    )
    pins = oi.tool_pin(script, lock)
    with pytest.raises(oi.InstrumentRefusal, match="not set"):
        oi.gate_tool_pin(oi.fixture_control(pins), freeze, script, lock)


@pytest.mark.parametrize(
    "text,match",
    [
        ("PARAMS = dict(a=1)\n", "cannot read PARAMS"),
        ("PARAMS = {\n", "cannot read PARAMS"),
        ("X = 1\n", "no module-level PARAMS"),
    ],
)
def test_f_a_tool_without_a_params_literal_is_an_instrument_refusal(tmp_path, text, match):
    script, lock, _ = oi.write_fixture_tool(tmp_path)
    script.write_text(text, encoding="utf-8")
    with pytest.raises(oi.InstrumentRefusal, match=match):
        oi.tool_pin(script, lock)


def test_f_a_missing_tool_or_lock_is_an_instrument_refusal(tmp_path):
    script, lock, _ = oi.write_fixture_tool(tmp_path)
    for s, k in ((tmp_path / "gone.py", lock), (script, tmp_path / "gone.lock")):
        with pytest.raises(oi.InstrumentRefusal, match=r"\(f\)"):
            oi.tool_pin(s, k)


def test_f_the_freeze_runner_refuses_an_unset_venv_a_failed_run_and_a_non_zero_exit(monkeypatch):
    monkeypatch.delenv("OG1_SORT_VENV", raising=False)
    with pytest.raises(oi.InstrumentRefusal, match="OG1_SORT_VENV"):
        oi.sort_python()

    def broken(argv, timeout=None):
        raise OSError("no interpreter")

    monkeypatch.setattr(oi, "_run", broken)
    with pytest.raises(oi.InstrumentRefusal, match="did not run"):
        oi.sort_venv_freeze("C:/venv")
    exited = subprocess.CompletedProcess([], 1, stdout="", stderr="boom")
    monkeypatch.setattr(oi, "_run", lambda argv, timeout=None: exited)
    with pytest.raises(oi.InstrumentRefusal, match="exited 1"):
        oi.sort_venv_freeze("C:/venv")
    ok = subprocess.CompletedProcess([], 0, stdout="numpy==2.5.1\n", stderr="")
    seen = []
    monkeypatch.setattr(oi, "_run", lambda argv, timeout=None: seen.append(argv) or ok)
    assert oi.sort_venv_freeze("C:/venv") == "numpy==2.5.1\n" and seen[0][1] == "-I"


@pytest.mark.skipif(not oi.SORT_SCRIPT.exists(), reason="tools/og1_sort.py lands with og1-0b-drv")
def test_the_hand_off_mirror_equals_the_tool():
    assert oi.mirror_problems() == []


@pytest.mark.parametrize("drift", ["UNIT_FLOATS", "FILE_FIELDS", "EXIT_REFUSED", "C0_KEYS"])
def test_mirror_problems_sees_each_drifted_name(tmp_path, drift):
    names = {
        "UNIT_FLOATS": oi.UNIT_FLOATS,
        "FILE_FIELDS": oi.FILE_FIELDS,
        "EXIT_REFUSED": 3,
        "C0_KEYS": oi.C0_KEYS,
    }
    names[drift] = names[drift] + ("extra",) if drift != "EXIT_REFUSED" else 4
    tool = tmp_path / "t.py"
    tool.write_text("".join(f"{k} = {v!r}\n" for k, v in names.items()), encoding="utf-8")
    assert [p.split(":")[0] for p in oi.mirror_problems(tool)] == [drift]


# ---------------------------------------------------------------- one file through the sorted path


@pytest.fixture
def sorted_kit(tmp_path):
    script, lock, freeze = oi.write_fixture_tool(tmp_path / "tool")
    pins = oi.tool_pin(script, lock)
    raw = oi.write_fixture_raw(tmp_path / "raw.nwb")
    entry = oi.fixture_entry_0b(raw)
    kit = {
        "ph": pins["pin_final"],
        "ctl": oi.fixture_control(pins),
        "raw": raw,
        "entry": entry,
        "pin": oi.fixture_pin_0b([entry]),
    }
    kit.update(
        script=script, lock=lock, freeze=freeze, out=tmp_path / "out", scratch=tmp_path / "scratch"
    )

    def run(sorter=None, **over):
        k = {**kit, **over}
        return oi.ingest_sorted(
            k["raw"],
            k["entry"],
            k["pin"],
            k["ctl"],
            k["ph"],
            k["out"],
            k["scratch"],
            sorter or oi.fake_sorter(k["ph"]),
        )

    kit["run"] = run
    return kit


def _edit(**per_file):
    return lambda u, f: f.update(per_file)


def _unit(key, i, value):
    return lambda u, f: u[key].__setitem__(i, value)


def _no_npz(kit):
    return not (kit["out"].exists() and list(kit["out"].glob("*.npz")))


def test_0b_green_writes_the_sealed_artifact_with_its_provenance_and_deletes_the_scratch(
    sorted_kit,
):
    r = sorted_kit["run"]()
    assert r["artifact"].startswith(oi.OG1B_PREFIX) and r["units"] == 2
    with np.load(sorted_kit["out"] / r["artifact"], allow_pickle=False) as z:
        sizes = [t.size for t in oi.fixture_trains()]
        assert z["spike_samples"].dtype == np.int64 and z["spike_counts"].tolist() == sizes
        assert int(z["n_samples"]) == 20000 and float(z["rate_hz"]) == 10000.0
        assert str(z["role"]) == "retest" and str(z["session"]) == "20260622T185903"
        assert str(z["age"]) == "P52D" and str(z["source_sha256"]) == sorted_kit["entry"]["sha256"]
        assert str(z["pin_final"]) == sorted_kit["ph"]
    assert r["l_endpoint"]["filters"] == ["deflate"]
    assert r["l_endpoint"]["map_columns"] == ["rel_x", "rel_y"]
    assert not list(sorted_kit["scratch"].glob("*"))


def test_0b_bridge_writes_the_bridge_prefix_and_a_retest_file_needs_no_pairing(
    sorted_kit, tmp_path
):
    raw = oi.write_fixture_raw(tmp_path / "ho1.nwb", subject="HO1")
    e = oi.fixture_entry_0b(raw, role="bridge", subject="HO1", stamp="20250924T011900")
    r = sorted_kit["run"](raw=raw, entry=e, pin=oi.fixture_pin_0b([e]))
    assert r["artifact"] == f"{oi.BRIDGE_PREFIX}HO1_20250924T011900.npz"
    with pytest.raises(IngestRefused, match=r"BRIDGE FAIL \(pairing\)"):
        sorted_kit["run"](entry={**e, "subject": "HO4"}, raw=raw, pin=oi.fixture_pin_0b([e]))
    other = oi.write_fixture_raw(tmp_path / "w.nwb", subject="another-id")
    e2 = oi.fixture_entry_0b(other)
    assert sorted_kit["run"](raw=other, entry=e2, pin=oi.fixture_pin_0b([e2]))["units"] == 2


def test_a_refusal_carries_its_readings_and_writes_no_artifact(sorted_kit):
    with pytest.raises(IngestRefused) as e:
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(motion_peak_um=20.0)))
    assert e.value.readings["source_sha256"] == sorted_kit["entry"]["sha256"]
    assert e.value.readings["l_endpoint"]["rate_hz"] == 10000.0 and _no_npz(sorted_kit)


# ---------------------------------------------------------------- (b)=(g), (a), (l)


def test_b_a_byte_mismatch_is_a_transfer_fault_found_before_h5py_opens(sorted_kit, monkeypatch):
    monkeypatch.setattr(oi, "_open_h5", lambda p: (_ for _ in ()).throw(AssertionError("opened")))
    for planted in ({"size": 1}, {"sha256": "0" * 64}):
        with pytest.raises(oi.InstrumentRefusal, match=r"\(b\).*download"):
            sorted_kit["run"](entry={**sorted_kit["entry"], **planted})


def test_a_an_unlicensed_source_is_refused(sorted_kit):
    with pytest.raises(IngestRefused, match=r"\(a\)"):
        sorted_kit["run"](pin=oi.fixture_pin_0b([sorted_kit["entry"]], ""))


@pytest.mark.parametrize(
    "kw,match",
    [
        ({"stimulus": True}, r"\(l\)"),
        ({"templates": True}, r"\(l\)"),
        ({"epochs": True}, r"\(l\)"),
        ({"n_series": 2}, r"\(l\)"),
        ({"n_series": 0}, r"\(l\)"),
        ({"with_rate": False}, r"\(l\)"),
        ({"scaleoffset": True}, r"\(l\)"),
        ({"map_nan": True}, r"\(l\)"),
        ({"region": [0, 1, 2]}, r"\(l\)"),
        ({"region": [0, 1, 2, 9]}, r"\(l\)"),
        ({"region": [0, 1, 2, -1]}, r"\(l\)"),
        ({"region": [0, 1, 2, 4]}, r"\(l\)"),
        ({"table": False}, r"\(l\)"),
        ({"map_cols": ("x", "y")}, "rel_x/rel_y"),
        ({"rel_z": True}, "rel_x/rel_y"),
    ],
)
def test_l_reds_before_the_sorter_runs(sorted_kit, tmp_path, kw, match):
    raw = oi.write_fixture_raw(tmp_path / "bad.nwb", **kw)
    e = oi.fixture_entry_0b(raw)

    def never(raw, out):
        raise AssertionError("the sorter ran on a file (l) refuses")

    with pytest.raises(IngestRefused, match=match):
        sorted_kit["run"](never, raw=raw, entry=e, pin=oi.fixture_pin_0b([e]))
    assert _no_npz(sorted_kit)


def test_l_an_empty_stimulus_group_is_not_stimulation(sorted_kit, tmp_path):
    import h5py

    raw = oi.write_fixture_raw(tmp_path / "s.nwb")
    with h5py.File(str(raw), "a") as f:
        f.create_group("stimulus/presentation")
    e = oi.fixture_entry_0b(raw)
    assert sorted_kit["run"](raw=raw, entry=e, pin=oi.fixture_pin_0b([e]))["units"] == 2


def test_l_filter_table():
    assert oi.gate_filters([2, 1]) == ["shuffle", "deflate"]
    for bad in ([6], [32013], [1, 32017]):
        with pytest.raises(IngestRefused, match="unsupported"):
            oi.gate_filters(bad)


# ---------------------------------------------------------------- the tool's verdicts and faults


@pytest.mark.parametrize("code", [1, -9, 137])
def test_a_tool_crash_is_an_instrument_refusal(sorted_kit, code):
    with pytest.raises(oi.InstrumentRefusal, match="crashed"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], code=code))


@pytest.mark.parametrize(
    "code,status",
    [
        (3, "refused:c0"),
        (3, "refused:map"),
        (3, "refused:gpu"),
        (3, "sorted"),
        (0, "refused:c0"),
        (0, "refused:g3"),
    ],
)
def test_a_non_g3_tool_refusal_or_a_mismatched_exit_is_an_instrument_refusal(
    sorted_kit, code, status
):
    with pytest.raises(oi.InstrumentRefusal, match="the tool said"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], code=code, edit=_edit(status=status)))


def test_h_a_g3_refusal_is_a_verdict_only_under_this_pin(sorted_kit):
    g3 = _edit(status="refused:g3", g3={"pass": False, "reason": "bar 1"})
    with pytest.raises(IngestRefused, match=r"\(h\) G3") as e:
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], code=3, edit=g3))
    assert not isinstance(e.value, oi.InstrumentRefusal)

    def drifted(u, f):
        g3(u, f)
        f["pin_final"] = "0" * 64

    with pytest.raises(oi.InstrumentRefusal, match=r"\(f\) refused:g3"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], code=3, edit=drifted))


@pytest.mark.parametrize("key", ["rate_hz", "n_samples", "motion_peak_um", "peak_vram_mib"])
def test_a_non_finite_per_file_value_is_an_instrument_refusal(sorted_kit, key):
    for bad in (math.nan, "1.0"):
        with pytest.raises(oi.InstrumentRefusal, match="non-finite"):
            sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(**{key: bad})))


def test_f_a_sort_json_under_another_pin_is_pin_drift(sorted_kit):
    with pytest.raises(oi.InstrumentRefusal, match=r"\(f\) sort.json pin"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(pin_final="0" * 64)))


def _handoff(kit, tmp_path):
    out = tmp_path / "h"
    oi.fake_sorter(kit["ph"])(kit["raw"], out)
    with np.load(out / "sort.npz", allow_pickle=False) as z:
        return out, {k: z[k] for k in z.files}


@pytest.mark.parametrize(
    "name,change",
    [
        ("spike_samples", lambda a: a.astype(np.float64)),
        ("spike_counts", lambda a: a.astype(np.float64)),
        ("spike_counts", lambda a: a + 1),
        ("spike_counts", lambda a: np.array([a[0] + a[1] + 1, -1])),
    ],
)
def test_c_reds_a_non_integer_or_mis_split_hand_off(sorted_kit, tmp_path, name, change):
    out, base = _handoff(sorted_kit, tmp_path)
    np.savez(out / "sort.npz", **{**base, name: change(base[name])})
    with pytest.raises(IngestRefused, match=r"\(c\)"):
        oi.read_handoff(out)


def _json_edit(out, fn):
    doc = json.loads((out / "sort.json").read_text(encoding="utf-8"))
    (out / "sort.json").write_text(json.dumps(fn(doc)), encoding="utf-8")


@pytest.mark.parametrize(
    "damage",
    [
        "empty",
        "truncated",
        "missing_json",
        "json_list",
        "json_missing_field",
        "units_not_object",
        "string_floats",
        "float_unit_id",
        "short_x_um",
        "short_unit_id",
    ],
)
def test_a_damaged_hand_off_is_an_instrument_refusal(sorted_kit, tmp_path, damage):
    out, base = _handoff(sorted_kit, tmp_path)
    npz = out / "sort.npz"
    edits = {
        "string_floats": {"snr": np.array(["a", "b"])},
        "float_unit_id": {"unit_id": base["unit_id"].astype(np.float64)},
        "short_x_um": {"x_um": base["x_um"][:1]},
        "short_unit_id": {"unit_id": base["unit_id"][:1]},
    }
    if damage == "empty":
        npz.write_bytes(b"")
    elif damage == "truncated":
        npz.write_bytes(npz.read_bytes()[:200])
    elif damage == "missing_json":
        (out / "sort.json").unlink()
    elif damage == "json_list":
        _json_edit(out, lambda d: [d])
    elif damage == "json_missing_field":
        _json_edit(out, lambda d: {k: v for k, v in d.items() if k != "motion_peak_um"})
    elif damage == "units_not_object":
        _json_edit(out, lambda d: {**d, "units": []})
    else:
        np.savez(npz, **{**base, **edits[damage]})
    with pytest.raises(oi.InstrumentRefusal, match="hand-off"):
        oi.read_handoff(out)


# ---------------------------------------------------------------- VERIFY: (h) (c) (d) (i) (j) (k)


@pytest.mark.parametrize("bound", [2.5, 1.0, math.nan, None, "10"])
def test_h_a_bound_with_no_margin_is_control_fail(sorted_kit, bound):
    with pytest.raises(IngestRefused, match=r"\(h\) drift bound"):
        sorted_kit["run"](ctl={**sorted_kit["ctl"], "drift_bound_um": bound})


@pytest.mark.parametrize("value", [False, 1, "true", None])
def test_h_only_a_literal_true_passes_the_control_and_g3(sorted_kit, value):
    with pytest.raises(IngestRefused, match=r"\(h\) the control"):
        sorted_kit["run"](ctl={**sorted_kit["ctl"], "pass": value})
    with pytest.raises(IngestRefused, match=r"\(h\) G3"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(g3={"pass": value})))
    with pytest.raises(IngestRefused, match=r"\(h\) G3"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(g3=[True])))


@pytest.mark.parametrize(
    "trains,match",
    [
        ([], r"\(c\) zero units"),
        ([[5, 3, 900]], r"\(c\).*sorted"),
        ([[-1, 300, 900]], r"\(c\).*negative"),
        ([[100, 900, 20000]], r"\(d\).*n_samples"),
    ],
)
def test_c_and_d_reds(sorted_kit, trains, match):
    with pytest.raises(IngestRefused, match=match):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], trains=trains))


def test_d_the_last_sample_and_equal_samples_are_in_span(sorted_kit):
    last = np.append(np.arange(100, 19900, 100), 19999)
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], trains=[last]))
    assert r["units"] == 1
    assert oi.gate_sorted_index([np.array([4, 4, 9], np.int64)]) == 1
    with pytest.raises(IngestRefused, match=r"\(d\) rate"):
        oi.gate_sorted_span([np.array([1, 2], np.int64)], 20000, 30000.0)


@pytest.mark.parametrize(
    "edit,match",
    [
        (_edit(rate_hz=20000.0), r"\(d\) tool read"),
        (_edit(n_samples=19999), r"\(d\) tool read"),
        (_edit(motion_peak_um=7.5000001), r"\(j\)"),
        (_unit("y_um", 1, -0.01), r"\(k\).*outside"),
        (_unit("x_um", 0, math.nan), "non-finite position"),
        (
            lambda u, f: u["firing_rate_hz"].__setitem__(1, u["firing_rate_hz"][1] * (1 + 1e-15)),
            r"\(i\) the tool's firing_rate_hz",
        ),
        (
            lambda u, f: u["isi_violation_fraction"].__setitem__(0, 1e-12),
            r"\(i\) the tool's isi",
        ),
    ],
)
def test_verify_reds(sorted_kit, edit, match):
    with pytest.raises(IngestRefused, match=match):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=edit))
    assert _no_npz(sorted_kit)


def test_j_accepts_exactly_at_bound_minus_margin(sorted_kit):
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(motion_peak_um=7.5)))
    assert r["j_motion_peak_um"] == 7.5


def test_k_accepts_a_unit_on_the_hull_edge_and_ignores_a_dropped_units_position(sorted_kit):
    assert (
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_unit("x_um", 0, 17.5)))["k_units"]
        == 2
    )

    def dropped_far(u, f):
        u["x_um"][1] = 400.0
        u["snr"][1] = 1.0

    assert sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=dropped_far))["units"] == 1


def test_k_a_collinear_map_has_no_hull():
    line = np.array([[0.0, 0.0], [17.5, 0.0], [35.0, 0.0]])
    with pytest.raises(IngestRefused, match="no 2-D hull"):
        oi.gate_positions(np.array([1.0]), np.array([0.0]), line)


def test_i_sort_json_disagreeing_with_the_npz_is_refused(sorted_kit):
    def write_then_lie(raw, out):
        oi.fake_sorter(sorted_kit["ph"])(raw, out)
        _json_edit(out, lambda d: {**d, "units": {**d["units"], "snr": [10.000000000000002, 10.0]}})
        return 0, ""

    with pytest.raises(IngestRefused, match=r"\(i\) sort.json snr"):
        sorted_kit["run"](write_then_lie)


def _two(key, a, b):
    return lambda u, f: u.update({key: [a, b]})


def _isi_one_violation(u, f):
    # unit 1 gets one ISI under 15 samples among its 47: fraction 1/47 > 0.01
    t = u["spike_samples"][1].copy()
    t[1] = t[0] + 5
    u["spike_samples"][1] = t
    u["isi_violation_fraction"][1] = oi.isi_violation_fraction(t, 10000.0)


@pytest.mark.parametrize(
    "edit,drops",
    [
        (_two("snr", 5.0, 4.999), {"snr": 1}),
        (_two("amplitude_cutoff", 0.0999, 0.1), {"amplitude_cutoff": 1}),
        (_two("presence_ratio", 0.8001, 0.8), {"presence_ratio": 1}),
        (_isi_one_violation, {"isi": 1}),
    ],
)
def test_i_each_bar_at_its_threshold(sorted_kit, edit, drops):
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=edit))
    assert (
        r["units"] == 1
        and {k: v for k, v in r["i_drops"].items() if v and k != "units_dropped"} == drops
    )


def test_i_the_isi_and_fr_bars_at_their_thresholds():
    # 101 spikes, 1 short ISI: fraction 0.01 passes ISI_MAX; 0.05 Hz passes FR_MIN_HZ
    assert oi.ISI_MAX == 0.01 and oi.FR_MIN_HZ == 0.05 and oi.SNR_MIN == 5.0
    t = np.concatenate([[0, 5], 20 + 100 * np.arange(1, 100)]).astype(np.int64)
    assert oi.isi_violation_fraction(t, 10000.0) == 0.01
    assert oi.firing_rate_hz(5, 1_000_000, 10000.0) == 0.05


def test_i_an_fr_only_failure_drops_the_unit(sorted_kit, tmp_path):
    # 50 s: unit 0 fires at 1.5 Hz, unit 1 twice (0.04 Hz < FR_MIN_HZ, its one ISI far above 1.5 ms)
    raw = oi.write_fixture_raw(tmp_path / "long.nwb", n_samples=500_000)
    e = oi.fixture_entry_0b(raw)
    sparse = [oi.fixture_trains()[0], np.array([100, 19000])]
    r = sorted_kit["run"](
        oi.fake_sorter(sorted_kit["ph"], trains=sparse, n_samples=500_000),
        raw=raw,
        entry=e,
        pin=oi.fixture_pin_0b([e]),
    )
    assert r["units"] == 1 and r["i_drops"] == {
        "isi": 0,
        "fr": 1,
        "snr": 0,
        "amplitude_cutoff": 0,
        "presence_ratio": 0,
        "units_dropped": 1,
    }


def test_i_nan_metric_drops_the_unit_and_keeps_the_file_and_the_artifact_holds_only_kept(
    sorted_kit,
):
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_unit("snr", 1, math.nan)))
    assert r["units"] == 1 and r["i_drops"]["snr"] == 1 and r["i_drops"]["units_dropped"] == 1
    with np.load(sorted_kit["out"] / r["artifact"], allow_pickle=False) as z:
        assert z["spike_counts"].tolist() == [oi.fixture_trains()[0].size]
        assert z["unit_id"].tolist() == [0]
        assert all(z[k].shape == (1,) for k in oi.UNIT_FLOATS)


def test_i_every_unit_dropped_refuses(sorted_kit):
    with pytest.raises(IngestRefused, match=r"\(i\) no unit kept"):
        sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_two("amplitude_cutoff", 0.1, 0.2)))


def test_i_presence_ratio_bar_follows_the_c0_trigger(sorted_kit):
    low = _unit("presence_ratio", 0, 0.5)
    assert sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=low))["units"] == 1
    ctl = {**sorted_kit["ctl"], "presence_ratio_dropped": True}
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=low), ctl=ctl)
    assert r["units"] == 2 and "presence_ratio" not in r["i_drops"]


def test_isi_and_fr_recompute_definitions():
    assert math.isnan(oi.isi_violation_fraction(np.array([], np.int64), 10000.0))
    assert math.isnan(oi.isi_violation_fraction(np.array([7], np.int64), 10000.0))
    # 15 samples = 1.5 ms at 10 kHz: 14 is a violation, 15 is not
    assert oi.isi_violation_fraction(np.array([0, 14, 29], np.int64), 10000.0) == 0.5
    assert oi.isi_violation_fraction(np.array([0, 30, 59], np.int64), 20000.0) == 0.5
    assert oi.firing_rate_hz(3, 20000, 10000.0) == 1.5


# ---------------------------------------------------------------- (e'') round trip


def test_e2_round_trip_red(sorted_kit):
    r = sorted_kit["run"]()
    trains = oi.fixture_trains()
    assert oi.gate_roundtrip(sorted_kit["out"] / r["artifact"], trains) == sum(
        t.size for t in trains
    )
    trains[0] = trains[0].copy()
    trains[0][-1] -= 1
    with pytest.raises(IngestRefused, match="e''"):
        oi.gate_roundtrip(sorted_kit["out"] / r["artifact"], trains)


def test_e2_refuses_a_non_int64_or_unreadable_artifact(tmp_path):
    p = tmp_path / "a.npz"
    np.savez(p, spike_samples=np.array([1, 2], np.int32), spike_counts=np.array([2]))
    with pytest.raises(IngestRefused, match="e''"):
        oi.gate_roundtrip(p, [np.array([1, 2])])
    np.savez(p, spike_samples=np.array([1, 2], np.int64))
    with pytest.raises(IngestRefused, match="does not read back"):
        oi.gate_roundtrip(p, [np.array([1, 2])])


def test_e2_a_failed_round_trip_through_ingest_leaves_no_artifact(sorted_kit, monkeypatch):
    def boom(art, trains):
        raise IngestRefused("(e'') planted")

    monkeypatch.setattr(oi, "gate_roundtrip", boom)
    with pytest.raises(IngestRefused, match="planted"):
        sorted_kit["run"]()
    assert _no_npz(sorted_kit)


# ---------------------------------------------------------------- (m) the ordered driver


def _campaign(tmp_path, ph, wells=2, n_samples=20000):
    data = tmp_path / "data"
    (data / "nwb").mkdir(parents=True)
    entries = []
    for w in range(wells):
        for k, age in enumerate(oi.ORDER_AGES):
            subject = f"sample-well{w:03d}"
            raw = oi.write_fixture_raw(
                tmp_path / f"{w}{k}.nwb", subject=subject, n_samples=n_samples + w * 10 + k
            )
            entries.append(
                oi.fixture_entry_0b(raw, subject=subject, age=age, stamp=f"2026062{k}T00000{w}")
            )
            raw.replace(data / "nwb" / oi.local_name(entries[-1]))
    return data, oi.fixture_pin_0b(entries)


def _sorter_for(ph, edit=None):
    """`fake_sorter` with the file's own n_samples; `edit(units, per_file, call_no)` per call."""
    calls = []

    def run(raw, out):
        with oi._open_h5(raw) as h5:
            n = int(h5["acquisition/ElectricalSeries/data"].shape[0])
        calls.append(raw)
        e = (lambda u, f: edit(u, f, len(calls))) if edit else None
        return oi.fake_sorter(ph, n_samples=n, edit=e)(raw, out)

    return run


def _kw(k, **over):
    return {
        "stage0": {"assets": []},
        "control": k["ctl"],
        "freeze": k["freeze"],
        "script": k["script"],
        "lock": k["lock"],
        **over,
    }


def _runs(out, prefix=oi.OG1B_PREFIX):
    return json.loads((out / f"{prefix}runs.json").read_text(encoding="utf-8"))


def test_m_driver_runs_the_order_prefix_and_stops_on_a_missing_file(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    order = oi.retest_order(pin)
    (data / "nwb" / oi.local_name(order[2])).unlink()
    out = tmp_path / "o"
    s = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), **_kw(k))
    assert s["status"] == "download" and s["accepted"] == 2
    assert (s["next_path"], s["next_asset"]) == (order[2]["path"], order[2]["asset_id"])
    assert [r["path"] for r in _runs(out)] == [e["path"] for e in order[:2]]
    s2 = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), **_kw(k))
    assert s2["accepted"] == 2 and len(_runs(out)) == 2
    # two ~2.001 s files: 400 / 200 / 100 / 40 whole bins each
    assert s2["ticks"] == {5: 800, 10: 400, 20: 200, 50: 80}


def test_m_an_instrument_refusal_halts_and_does_not_consume_the_prefix(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    out = tmp_path / "o"
    with pytest.raises(oi.InstrumentRefusal):
        oi.run_sorted(
            "retest", data, out, pin=pin, sorter=oi.fake_sorter(k["ph"], code=1), **_kw(k)
        )
    s = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k))
    first = oi.retest_order(pin)[0]["path"]
    assert [(r["path"], r["outcome"]) for r in _runs(out)] == [
        (first, "instrument"),
        (first, "accepted"),
    ]
    assert s["status"] == "limit" and s["accepted"] == 1


@pytest.mark.parametrize("exc", [RuntimeError("boom"), KeyboardInterrupt(), OSError("disk full")])
def test_m_an_unexpected_exception_or_an_interrupt_is_never_logged_as_a_verdict(
    sorted_kit, tmp_path, exc
):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    out = tmp_path / "o"

    def dies(raw, o):
        raise exc

    with pytest.raises(type(exc)):
        oi.run_sorted("retest", data, out, pin=pin, sorter=dies, **_kw(k))
    assert [r["outcome"] for r in _runs(out)] == ["instrument"]
    assert _runs(out)[0]["reason"].startswith(type(exc).__name__)
    s = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k))
    assert _runs(out)[-1] == {**_runs(out)[0], "outcome": "accepted", "reason": ""}
    assert s["accepted"] == 1


def test_m_a_manifest_row_the_log_never_accepted_is_not_counted(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    out = tmp_path / "o"
    oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=2, **_kw(k))
    log = _runs(out)
    oi._write_json(out / f"{oi.OG1B_PREFIX}runs.json", log[:1])  # a halt between the two writes
    s = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k))
    man = json.loads((out / f"{oi.OG1B_PREFIX}sessions.json").read_text(encoding="utf-8"))
    assert s["accepted"] == 2 and len(man) == 2 and len({r["file"] for r in man}) == 2


def test_m_a_failing_control_refuses_before_any_file(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    with pytest.raises(IngestRefused, match=r"\(h\)"):
        oi.run_sorted(
            "retest",
            data,
            tmp_path / "o",
            pin=pin,
            sorter=_sorter_for(k["ph"]),
            **_kw(k, control={**k["ctl"], "pass": False}),
        )
    assert not (tmp_path / "o").exists()


def test_m_driver_logs_a_refusal_and_advances_the_prefix(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    out = tmp_path / "o"

    def first_refused(u, f, call):
        if call == 1:
            u["snr"] = [1.0, 1.0]

    s = oi.run_sorted(
        "retest", data, out, pin=pin, sorter=_sorter_for(k["ph"], first_refused), limit=2, **_kw(k)
    )
    assert [r["outcome"] for r in _runs(out)] == ["refused", "accepted"]
    assert s["refused"] == 1 and s["accepted"] == 1


def test_m_driver_halts_after_10_g3_refusals(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"], wells=3)
    g3 = oi.fake_sorter(k["ph"], code=3, edit=_edit(status="refused:g3", g3={"pass": False}))
    s = oi.run_sorted("retest", data, tmp_path / "o", pin=pin, sorter=g3, **_kw(k))
    assert s["status"] == "CONTROL FAIL (G3)" and len(_runs(tmp_path / "o")) == 10


def test_m_the_driver_stops_at_11x_not_at_10x(sorted_kit, tmp_path, monkeypatch):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    # every ~2.001 s file gives 400 / 200 / 100 / 40 bins; 1 file is 10x (and under 11x) of these,
    # 2 files reach 11x at every W
    monkeypatch.setattr(oi, "NULL_TICKS", {5: 40, 10: 20, 20: 10, 50: 4})
    one = oi.run_sorted(
        "retest", data, tmp_path / "a", pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k)
    )
    assert one["status"] == "limit" and all(one["pass_10x"].values())
    s = oi.run_sorted(
        "retest", data, tmp_path / "a", pin=pin, sorter=_sorter_for(k["ph"]), **_kw(k)
    )
    assert s["status"] == "stop target reached" and s["accepted"] == 2
    monkeypatch.setattr(oi, "NULL_TICKS", {5: 41, 10: 1, 20: 1, 50: 1})
    low = oi.run_sorted(
        "retest", data, tmp_path / "b", pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k)
    )
    assert low["pass_10x"] == {5: False, 10: True, 20: True, 50: True}


def test_m_the_bridge_role_runs_only_bridge_entries_into_the_unsealed_dir(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"], wells=1)
    stage0 = {"assets": []}
    for subject in ("HO1", "HO4"):
        raw = oi.write_fixture_raw(tmp_path / f"{subject}.nwb", subject=subject)
        e = oi.fixture_entry_0b(raw, role="bridge", subject=subject, stamp="20250924T011900")
        e["paired_sorted_asset_id"] = f"s-{subject}"
        pin["assets"].append(e)
        raw.replace(data / "nwb" / oi.local_name(e))
        stage0["assets"].append(
            {
                "path": f"sub-{subject}/sub-{subject}_ses-20250924T002125.nwb",
                "sha256": subject,
                "subject": subject,
                "asset_id": f"s-{subject}",
            }
        )
    out = tmp_path / "b"
    s = oi.run_sorted(
        "bridge", data, out, pin=pin, sorter=oi.fake_sorter(k["ph"]), **_kw(k, stage0=stage0)
    )
    assert s["status"] == "order exhausted" and s["accepted"] == 2
    assert [r["artifact"] for r in oi.load_bridge(out)] == [
        f"{oi.BRIDGE_PREFIX}HO1_20250924T011900.npz",
        f"{oi.BRIDGE_PREFIX}HO4_20250924T011900.npz",
    ]
    assert not list(out.glob(f"{oi.OG1B_PREFIX}*"))


def test_m_a_pin_change_drops_the_old_pins_rows_and_reruns_the_prefix(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    out = tmp_path / "o"
    s1 = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=3, **_kw(k))
    assert s1["accepted"] == 3
    k["script"].write_bytes(
        b'PARAMS = {"sorter": "kilosort4", "drift_bound_choices_um": [10.0, 20.0]}\n'
    )
    pins2 = oi.tool_pin(k["script"], k["lock"])
    ph2 = pins2["pin_final"]
    kw = _kw(k, control=oi.fixture_control(pins2))
    s2 = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(ph2), limit=3, **kw)
    assert s2["accepted"] == 3 and s2["ticks"] == s1["ticks"] and s2["refused"] == 0
    man = json.loads((out / f"{oi.OG1B_PREFIX}sessions.json").read_text(encoding="utf-8"))
    assert {r["pin_hash"] for r in man} == {ph2} and len(man) == 3
    assert [r["path"] for r in _runs(out)][3:] == [r["path"] for r in _runs(out)][:3]


def test_m_a_partial_download_is_not_consumed(sorted_kit, tmp_path):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    first = data / "nwb" / oi.local_name(oi.retest_order(pin)[0])
    whole = first.read_bytes()
    first.write_bytes(whole[: len(whole) // 2])
    out = tmp_path / "o"
    with pytest.raises(oi.InstrumentRefusal):
        oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), **_kw(k))
    first.write_bytes(whole)
    s = oi.run_sorted("retest", data, out, pin=pin, sorter=_sorter_for(k["ph"]), limit=1, **_kw(k))
    assert [r["outcome"] for r in _runs(out)] == ["instrument", "accepted"]
    assert s["accepted"] == 1


def test_m_the_default_sorter_runs_the_pinned_script(sorted_kit, tmp_path, monkeypatch):
    k = sorted_kit
    data, pin = _campaign(tmp_path, k["ph"])
    ran = []
    monkeypatch.setattr(oi, "sort_python", lambda venv=None: Path("py"))
    monkeypatch.setattr(
        oi,
        "_run",
        lambda argv, timeout=None: ran.append(argv) or (_ for _ in ()).throw(OSError("stop")),
    )
    with pytest.raises(oi.InstrumentRefusal, match="did not start"):
        oi.run_sorted("retest", data, tmp_path / "o", pin=pin, **_kw(k))
    assert ran[0][1] == str(k["script"])


def _row(path, outcome, reason="", ph="p"):
    return {"path": path, "pin_hash": ph, "outcome": outcome, "reason": reason}


def test_m_selection():
    log = [_row("a", "accepted"), _row("b", "instrument"), _row("b", "refused")]
    assert oi.gate_selection(log, "abc", "p") == 2
    assert oi.gate_selection([_row("x", "accepted", ph="old")], "abc", "p") == 0
    with pytest.raises(IngestRefused, match="prefix"):
        oi.gate_selection([_row("b", "accepted")], "abc", "p")
    with pytest.raises(IngestRefused, match="two completed runs"):
        oi.gate_selection([_row("a", "accepted"), _row("a", "refused")], "aab", "p")


def test_m_the_g3_run_counts_only_this_pins_trailing_g3_refusals():
    g3 = "(h) G3 failed on this file's map"
    streak = [_row(str(i), "refused", g3) for i in range(10)]
    assert oi.g3_run(streak, "p") == 10
    assert oi.g3_run([*streak[:4], _row("y", "accepted"), *streak[4:7]], "p") == 3
    assert oi.g3_run([*streak[:9], _row("y", "instrument")], "p") == 9
    assert oi.g3_run([*streak[:5], _row("z", "refused", g3, ph="old")], "p") == 5
    assert oi.g3_run([*streak[:5], _row("c", "refused", "(h) the control artifact")], "p") == 0


# ---------------------------------------------------------------- the seal and the loaders


def _seal_root(tmp_path, evidence_text):
    ev = tmp_path / oi.EVIDENCE
    ev.parent.mkdir(parents=True, exist_ok=True)
    ev.write_text(evidence_text, encoding="utf-8")
    return tmp_path


def _retest_file(root, rel, *records):
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text("# r\n" + "".join(records), encoding="utf-8")


def _git(root, *argv):
    flags = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=false"]
    return subprocess.run(
        ["git", *flags, *argv], cwd=root, capture_output=True, text=True, check=True
    ).stdout.strip()


def _commit(root, message):
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)
    return _git(root, "rev-parse", "HEAD")


def test_load_0b_pending_since_must_be_at_or_after_the_a8_commit(tmp_path):
    root = _seal_root(tmp_path, "# og1\n")
    _git(root, "init", "-q")
    before = _commit(root, "before A8")
    _seal_root(tmp_path, f"# og1\n{oi.A8_HEADING} today\n")
    a8 = _commit(root, "A8")
    for since in (before, "b" * 40, a8[:12]):
        _seal_root(tmp_path, f"# og1\n{oi.A8_HEADING} today\n{REC}PENDING since {since}\n")
        assert oi.unseal_problem(root) is not None, since
    _seal_root(tmp_path, f"# og1\n{oi.A8_HEADING} today\n{REC}PENDING since {a8}\n")
    _commit(root, "since = A8")
    assert oi.unseal_problem(root) is None


def test_load_0b_fails_closed_when_git_cannot_answer(tmp_path, monkeypatch):
    from snn_data_lake.gates import null_scale_gate as ng

    root = _seal_root(tmp_path, f"# og1\n{REC}PENDING since {'a' * 40}\n")
    monkeypatch.setattr(ng, "git_introduced", lambda *a, **k: "c" * 40)
    monkeypatch.setattr(ng, "git_ancestry", lambda *a, **k: None)
    assert "not at or after" in oi.unseal_problem(root)
    monkeypatch.setattr(ng, "git_ancestry", lambda *a, **k: True)
    assert oi.unseal_problem(root) is None


def test_load_0b_refuses_no_record_structural_a_dangling_ref_and_a_suffixed_method(tmp_path):
    root = _seal_root(tmp_path, "# og1\n")
    with pytest.raises(IngestRefused, match="sealed"):
        oi.load_0b(None, root)
    assert "cannot read" in oi.unseal_problem(tmp_path / "empty")
    for line in (
        f"{REC}STRUCTURAL: NOT an item-4 structural null; the re-test read BLIND",
        f"{REC}REF:{oi.EVIDENCE}#og1_succession_w10ms",
        f"{REC}REF:specs/x/evidence/gone.md#og1_succession_w10ms",
        REC.replace("w10ms |", "w10ms_x |", 1) + "PENDING since " + "a" * 40,
    ):
        _seal_root(tmp_path, f"# og1\n{line}\n")
        assert oi.unseal_problem(root) is not None, line


def test_load_0b_a_record_that_would_unseal_in_another_file_is_never_read(tmp_path):
    ref = "specs/x/evidence/r.md"
    _retest_file(tmp_path, ref, RETEST.format(m="og1_succession_w10ms", of=oi.EVIDENCE))
    elsewhere = tmp_path / "specs/022-unified-brain-arc/evidence/other.md"
    elsewhere.parent.mkdir(parents=True, exist_ok=True)
    elsewhere.write_text(f"# x\n{REC}REF:{ref}#og1_succession_w10ms\n", encoding="utf-8")
    _seal_root(tmp_path, "# og1\n")
    assert "no og1_succession" in oi.unseal_problem(tmp_path)
    _seal_root(tmp_path, f"# og1\n{REC}REF:{ref}#og1_succession_w10ms\n")
    assert oi.unseal_problem(tmp_path) is None  # the same record, in the pinned file, does unseal


@pytest.mark.parametrize(
    "ref",
    [
        "specs/x/evidence/r.md#og1_succession_w5ms",
        "specs/x/evidence/r.md#m",
        "specs/x/evidence/w.md#og1_succession_w10ms",
        "specs/x/evidence/../evidence/r.md#og1_succession_w10ms",
        "specs/x/r.md#og1_succession_w10ms",
        "docs/x/evidence/r.md#og1_succession_w10ms",
        "specs/x/notes/r.md#og1_succession_w10ms",
        "specs/x/evidence/r.txt#og1_succession_w10ms",
        "specs/x/evidence/r.md:s.md#og1_succession_w10ms",
        "specs\\x\\evidence\\r.md#og1_succession_w10ms",
    ],
)
def test_load_0b_ref_must_be_its_own_method_of_the_evidence_in_a_specs_evidence_md(tmp_path, ref):
    good = RETEST.format(m="og1_succession_w10ms", of=oi.EVIDENCE)
    for rel in (
        "specs/x/evidence/r.md",
        "specs/x/r.md",
        "docs/x/evidence/r.md",
        "specs/x/notes/r.md",
        "specs/x/evidence/r.txt",
    ):
        _retest_file(tmp_path, rel, good, RETEST.format(m="m", of=oi.EVIDENCE))
    _retest_file(
        tmp_path, "specs/x/evidence/w.md", RETEST.format(m="og1_succession_w10ms", of="x.md")
    )
    _seal_root(tmp_path, f"# og1\n{REC}REF:{ref}\n")
    assert oi.unseal_problem(tmp_path) is not None


def test_load_0b_an_absolute_ref_never_unseals(tmp_path):
    outside = tmp_path.parent / f"{tmp_path.name}-abs" / "specs/x/evidence/r.md"
    _retest_file(
        outside.parents[3],
        "specs/x/evidence/r.md",
        RETEST.format(m="og1_succession_w10ms", of=oi.EVIDENCE),
    )
    _seal_root(tmp_path, f"# og1\n{REC}REF:{outside.as_posix()}#og1_succession_w10ms\n")
    assert oi.unseal_problem(tmp_path) is not None


def test_load_0b_every_record_must_qualify(tmp_path):
    ref = "specs/x/evidence/r.md"
    _retest_file(tmp_path, ref, RETEST.format(m="og1_succession_w10ms", of=oi.EVIDENCE))
    good = f"{REC}REF:{ref}#og1_succession_w10ms"
    w5 = REC.replace("w10ms |", "w5ms |", 1)
    _seal_root(tmp_path, f"# og1\n{good}\n{w5}STRUCTURAL: the re-test read BLIND, lab route owed\n")
    assert oi.unseal_problem(tmp_path) is not None


def _unsealed_root(root, artifacts=()):
    ref = "specs/x/evidence/r.md"
    _retest_file(root, ref, RETEST.format(m="og1_succession_w10ms", of=oi.EVIDENCE))
    _seal_root(root, f"# og1\n{REC}REF:{ref}#og1_succession_w10ms\n")
    sealed = root / oi.OG1B_DIR
    sealed.mkdir(parents=True, exist_ok=True)
    oi._write_json(sealed / f"{oi.OG1B_PREFIX}sessions.json", list(artifacts))
    return sealed


def test_load_0b_unseals_only_its_roots_own_sealed_directory(sorted_kit, tmp_path):
    sealed = _unsealed_root(tmp_path)
    r = oi.ingest_sorted(
        sorted_kit["raw"],
        sorted_kit["entry"],
        sorted_kit["pin"],
        sorted_kit["ctl"],
        sorted_kit["ph"],
        sealed,
        tmp_path / "scratch",
        oi.fake_sorter(sorted_kit["ph"]),
    )
    oi._write_json(sealed / f"{oi.OG1B_PREFIX}sessions.json", [oi._manifest_row(r)])
    rows = oi.load_0b(None, tmp_path)
    assert len(rows) == 1 and rows[0]["spike_counts"].tolist() == [76, 48]
    for directory in (tmp_path, tmp_path / "out", tmp_path.parent):
        with pytest.raises(IngestRefused, match="not the sealed directory"):
            oi.load_0b(directory, tmp_path)
    # an ancestor root cannot vouch for a descendant tree's sealed directory
    with pytest.raises(IngestRefused, match="sealed"):
        oi.load_0b(sealed, tmp_path.parent)


@pytest.mark.parametrize("name", ["abs", "dotdot", "noprefix"])
def test_load_0b_reads_only_plain_artifact_names_inside_the_sealed_directory(tmp_path, name):
    target = tmp_path / "elsewhere" / f"{oi.OG1B_PREFIX}x.npz"
    target.parent.mkdir()
    np.savez(target, a=np.array([42]))
    artifact = {
        "abs": str(target),
        "dotdot": f"../../elsewhere/{oi.OG1B_PREFIX}x.npz",
        "noprefix": "x.npz",
    }[name]
    root = tmp_path / "root"
    _unsealed_root(root, [{"artifact": artifact}])
    with pytest.raises(IngestRefused, match="not a plain"):
        oi.load_0b(None, root)


def test_the_private_loader_is_sealed_too(tmp_path):
    with pytest.raises(IngestRefused, match="sealed"):
        oi._load_sorted(tmp_path, oi.OG1B_PREFIX, tmp_path)


def test_load_bridge_needs_no_record(sorted_kit, tmp_path):
    raw = oi.write_fixture_raw(tmp_path / "ho4.nwb", subject="HO4")
    e = oi.fixture_entry_0b(raw, role="bridge", subject="HO4", stamp="20250924T011900")
    r = sorted_kit["run"](raw=raw, entry=e, pin=oi.fixture_pin_0b([e]))
    oi._write_json(sorted_kit["out"] / f"{oi.BRIDGE_PREFIX}sessions.json", [oi._manifest_row(r)])
    assert oi.load_bridge(sorted_kit["out"], tmp_path / "nothing")[0]["subject"] == np.array("HO4")


def test_the_live_tree_is_sealed_and_a_planted_name_is_found(tmp_path):
    assert oi.seal_problems() == []
    for rel, text in (
        ("tests/a.py", oi.OG1B_PREFIX),
        ("tools/b.json", oi.OG1B_DIR),
        ("run_selfchecks.py", oi.OG1B_DIR),
    ):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    (tmp_path / "src/snn_data_lake/sensorimotor").mkdir(parents=True)
    (tmp_path / "src/snn_data_lake/sensorimotor/organoid_ingest.py").write_text(
        oi.OG1B_PREFIX, encoding="utf-8"
    )
    (tmp_path / "tests/__pycache__").mkdir()
    (tmp_path / "tests/__pycache__/a.pyc").write_text(oi.OG1B_PREFIX, encoding="utf-8")
    assert sorted(oi.seal_problems(tmp_path)) == ["run_selfchecks.py", "tests/a.py", "tools/b.json"]


def test_seal_needles_are_the_sealed_constants():
    d, p = oi._SEAL_NEEDLES
    assert oi.OG1B_DIR.encode().endswith(d) and d.endswith(b"/") and d.count(b"/") == 1
    assert p == oi.OG1B_PREFIX.encode()


def test_the_real_tree_does_not_unseal():
    assert oi.unseal_problem() is not None


# ---------------------------------------------------------------- t0 (og1-int #4829, review F5)


def test_d_a_stage0_span_starting_after_0_is_refused(tmp_path):
    import h5py

    p = oi.write_fixture_nwb(tmp_path / "t0.nwb")
    with h5py.File(str(p), "a") as f:
        f["processing/curated_binning/t_spk_mat/starting_time"][()] = 0.5
    e = oi.fixture_entry(p)
    with pytest.raises(IngestRefused, match=r"\(d\) the span starts at 0.5"):
        oi.ingest_file(p, e, oi.fixture_pin(e), tmp_path / "out")


def test_d_a_sorted_series_starting_after_0_is_refused_before_the_sorter(sorted_kit, tmp_path):
    raw = oi.write_fixture_raw(tmp_path / "t0.nwb", t0=0.5)
    e = oi.fixture_entry_0b(raw)

    def never(raw, out):
        raise AssertionError("the sorter ran")

    with pytest.raises(IngestRefused, match=r"\(d\) the series starts"):
        sorted_kit["run"](never, raw=raw, entry=e, pin=oi.fixture_pin_0b([e]))


def test_a_vram_poll_error_is_recorded_not_refused(sorted_kit):
    r = sorted_kit["run"](oi.fake_sorter(sorted_kit["ph"], edit=_edit(vram_poll_error="nvml gone")))
    assert r["vram_poll_error"] == "nvml gone" and r["units"] == 2


# ---------------------------------------------------------------- review round 3 coverage folds


@pytest.mark.parametrize(
    "ref,ok",
    [
        ("specs/evidence/r.md", True),
        ("specs/a/b/evidence/r.md", True),
        ("specs/x/evidence/r.md:s.md", False),
        ("specs\\x\\evidence\\r.md", False),
        ("specs/x/evidence/r.md junk", False),
        ("specs/x/evidence/r.mdx", False),
        ("specs/../evidence/r.md", False),
    ],
)
def test_ref_ok_is_decided_by_the_path_rule_alone(ref, ok):
    assert oi._ref_ok(ref) is ok


def test_load_0b_a_ref_file_holding_only_another_methods_record_does_not_unseal(tmp_path):
    ref = "specs/x/evidence/r.md"
    _retest_file(tmp_path, ref, RETEST.format(m="og1_succession_w5ms", of=oi.EVIDENCE))
    _seal_root(tmp_path, f"# og1\n{REC}REF:{ref}#og1_succession_w10ms\n")
    assert oi.unseal_problem(tmp_path) is not None


def test_load_0b_refuses_an_artifact_that_is_a_link_out_of_the_sealed_directory(tmp_path):
    target = tmp_path / "elsewhere" / "real.npz"
    target.parent.mkdir()
    np.savez(target, a=np.array([42]))
    root = tmp_path / "root"
    sealed = _unsealed_root(root, [{"artifact": f"{oi.OG1B_PREFIX}x.npz"}])
    try:
        (sealed / f"{oi.OG1B_PREFIX}x.npz").symlink_to(target)
    except OSError:
        pytest.skip("this host cannot create symlinks")
    with pytest.raises(IngestRefused, match="not a plain"):
        oi.load_0b(None, root)
