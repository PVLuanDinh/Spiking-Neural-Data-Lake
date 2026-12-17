"""G10 capacity family, why-not-learned look N-A (criteria r2, report only). Smoke reads use seed 11
only. Reds first."""

import hashlib
import itertools
import pathlib
import pickle

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import g10_why_not_learned as na
from snn_data_lake.readout import problem_generator_pure as pg


@pytest.fixture
def seed11(monkeypatch):
    real = gl.seed_block
    monkeypatch.setattr(gl, "seed_block", lambda b=gl.SEED_BLOCK: b if b == (11, 12) else real(b))
    return (11, 12)


@pytest.fixture
def tree_blobs(monkeypatch):
    """Pins EXPECTED_BLOBS to THIS tree's identity code: dump and diagnose here run one code.

    2026-12-15: the module's pins are the N-A run's own code (dd835f59 = PR 44 03be7dfe; signed
    result b57933189). readout/interaction_learning.py was 972a82fa, moved by 7a951ce32,
    7e4050a29, 426f85046, 7f9c35bcf, 2a4eaf80a (now 5456a849); instruments/g10_shared_weights.py
    was e4349f33, moved by 071c14abc (now 80dcd159). Those pins stay: a diagnose of the N-A
    pickles on later code must read NOT IDENTICAL. These tests dump and diagnose on one tree, so
    they pin that tree's own blobs (working bytes, as blobs_ok reads them, so a CRLF checkout
    pins its own bytes too)."""
    root = pathlib.Path(na.__file__).resolve().parents[1]
    here = {}
    for rel in na.EXPECTED_BLOBS:
        data = (root / rel).read_bytes()
        here[rel] = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    monkeypatch.setattr(na, "EXPECTED_BLOBS", here)
    return here


@pytest.fixture(scope="module")
def dumped(tmp_path_factory):
    real = gl.seed_block
    gl.seed_block = lambda b=gl.SEED_BLOCK: b if b == (11, 12) else real(b)
    try:
        d = tmp_path_factory.mktemp("dump")
        pid = pg.all_ids("cap4r", 0)[1]
        row = na.dump_one(11, pid, None, d / "a.pkl", block=(11, 12), epochs=40)
        return row, d / "a.pkl"
    finally:
        gl.seed_block = real


def test_the_dump_records_identity_reads_max_out_and_the_pickle_sha(dumped):
    row, path = dumped
    assert set(row["identity"]) == {"codec_sha", "state_digest"}
    assert len(row["reads"]) == 4 and row["pickle_sha256"] == na.file_sha(path)
    assert row["max_out_reached"] >= 0.0


def test_a_clean_hand_off_loads_identical_and_diagnoses_once(dumped, tree_blobs):
    row, path = dumped
    out = na.load_and_diagnose(row, path, reference=na.reference_shapes())
    assert out["hand_off"] == "IDENTICAL", out.get("why")
    assert out["stack_stale"] is False
    assert out["cascade_before"] == out["cascade_after"]
    assert out["kind"] in ("SEPARABLE", "UNRESOLVED", "CAPACITY")
    for k in ("w_max", "scale", "floor", "margin", "margin_class", "bound_in_force"):
        assert k in out


def test_a_planted_extra_attribute_reads_hand_off_not_identical(dumped, tmp_path):
    row, path = dumped
    box = pickle.load(open(path, "rb"))
    box["learner"].neurons[0].planted = 1.0
    bad = tmp_path / "bad.pkl"
    pickle.dump(box, open(bad, "wb"))
    planted = {**row, "pickle_sha256": na.file_sha(bad)}
    out = na.load_and_diagnose(planted, bad, reference=na.reference_shapes())
    assert out["hand_off"] == "HAND-OFF NOT IDENTICAL" and "kind" not in out


def test_a_changed_pickle_sha_reads_not_identical(dumped):
    row, path = dumped
    out = na.load_and_diagnose(
        {**row, "pickle_sha256": "0" * 64}, path, reference=na.reference_shapes()
    )
    assert out["hand_off"] == "HAND-OFF NOT IDENTICAL"


def test_a_reachable_closure_is_found():
    def make():
        x = 1

        def f():
            return x

        return f

    class Holder:
        pass

    h = Holder()
    h.g = make()
    assert na.closures(h) == 1
    h.g = len
    assert na.closures(h) == 0


def test_margin_class_and_normalisation_are_fixed_before_data():
    assert na.margin_class(0.4, 4.0) == "BELOW CAP"
    assert na.margin_class(1.0, 4.0) == "CAPPED"
    assert na.margin_class(0.4, None) == "NO BAND"
    assert na.normalised(0.4, 4.0, 2.0) == pytest.approx(0.05)
    assert na.normalised(0.4, None, 2.0) is None


def _ref(*vals):
    return [{"kind": "SEPARABLE", "margin_class": c, "normalised": v, "box_contact": False}
            for c, v in vals]  # fmt: skip


def _run(v, cls="BELOW CAP", box=False):
    return {"kind": "SEPARABLE", "margin_class": cls, "normalised": v, "box_contact": box}


def test_the_hypothesis_line_per_run():
    """Reference rule (A+B 06:45Z): SUPPORTED below the smallest reference (exact or capped lower
    bound); NOT SUPPORTED is never issued; box-bound or capped runs read NOT RESOLVED."""
    exact3 = _ref(("BELOW CAP", 0.03), ("BELOW CAP", 0.05), ("BELOW CAP", 0.04))
    assert na.hypothesis(_run(0.01), exact3) == ("SUPPORTED", None)
    assert na.hypothesis(_run(0.04), exact3) == ("NOT RESOLVED", "at or above an exact reference")
    assert na.hypothesis(_run(0.01, cls="CAPPED"), exact3)[0] == "NOT RESOLVED"
    assert na.hypothesis(_run(0.01, box=True), exact3)[0] == "NOT RESOLVED"  # the box binds
    assert na.hypothesis({"kind": "UNRESOLVED"}, exact3) is None


def test_a_capped_reference_with_a_run_below_it_reads_supported():
    refs = _ref(("CAPPED", 0.02), ("BELOW CAP", 0.05), ("BELOW CAP", 0.04))
    assert na.hypothesis(_run(0.01), refs) == ("SUPPORTED", None)


def test_a_run_between_a_capped_reference_and_an_exact_reference_is_not_resolved():
    refs = _ref(("CAPPED", 0.02), ("BELOW CAP", 0.05), ("BELOW CAP", 0.04))
    line, tag = na.hypothesis(_run(0.03), refs)
    assert line == "NOT RESOLVED" and tag is None


def test_fewer_than_three_references_reads_not_resolved_reference():
    refs = _ref(("BELOW CAP", 0.05), ("BELOW CAP", 0.04))
    assert na.hypothesis(_run(0.01), refs) == ("NOT RESOLVED", "reference: fewer than 3")
    bad = [*refs, {"kind": "SEPARABLE", "margin_class": "NO BAND", "normalised": None}]
    assert na.hypothesis(_run(0.01), bad) == ("NOT RESOLVED", "reference: fewer than 3")


def test_margin_class_reads_the_certificate_cap(monkeypatch):
    from snn_data_lake.growth import capacity_certificate as cc

    monkeypatch.setitem(cc.READER, "margin_cap", 0.5)
    assert na.margin_class(0.6, 4.0) == "CAPPED"


def test_the_blob_check_refuses_a_changed_codec_file(monkeypatch, tree_blobs):
    assert na.blobs_ok() is True
    monkeypatch.setattr(
        na, "EXPECTED_BLOBS", {**na.EXPECTED_BLOBS, "readout/interaction_learning.py": "0" * 40}
    )
    assert na.blobs_ok() is False


def test_a_class_attribute_the_pickle_lacks_reads_hand_off_not_identical(dumped, tree_blobs):
    """Shape check alone: the PR 44 class (reference) has an attribute the pickle lacks; identity,
    reads and closures all pass, so only the shape compare can refuse it (no default is taken)."""
    row, path = dumped
    ref = na.reference_shapes()
    key = next(k for k in ref if k.endswith("RSTDPNeuron"))
    ref[key] = ref[key] | {"added_on_pr44"}
    out = na.load_and_diagnose(row, path, reference=ref)
    assert out["hand_off"] == "HAND-OFF NOT IDENTICAL" and "class shapes" in out["why"]


# ---- N-B (criteria r1): fresh fixture look on the merged tree ----


def test_margin_share_reports_raw_contribution_total_and_an_unbounded_share():
    """[A1]: numerator in drive units and the total margin beside the share; share n/a at a margin
    <= 0, and not bounded to [0, 1]."""
    out = {7: [0.5, 0.1, 0.0]}
    phi = {7: 2.0}
    drives = [1.0, 0.95, 0.2]  # y = 0, k* = 1, total margin 0.05
    s = na.unit_share(out, phi, drives, y=0)
    assert s[7]["raw"] == pytest.approx((0.5 - 0.1) * 2.0)
    assert s[7]["total"] == pytest.approx(0.05)
    assert s[7]["share"] == pytest.approx(0.8 / 0.05)  # 16: above 1, as the file says
    wrong = na.unit_share(out, phi, [0.9, 1.0, 0.2], y=0)
    assert wrong[7]["share"] == "n/a" and wrong[7]["total"] < 0


def test_lifting_and_later_lifting_units_and_growth_after_the_lift_are_fixed():
    """[A3]/[A4] on planted per-admission reads."""
    reads = [
        {"units": [1, 2], "unit_lifts_real": [False, False], "unit_lifts_flat": [False, False],
         "run_lift_real": False, "run_lift_flat": False},
        {"units": [1, 2, 3], "unit_lifts_real": [True, False, True],
         "unit_lifts_flat": [False, False, False], "run_lift_real": True, "run_lift_flat": False},
        {"units": [1, 2, 3, 4], "unit_lifts_real": [True, False, True, False],
         "unit_lifts_flat": [False, False, True, False], "run_lift_real": True,
         "run_lift_flat": True},
    ]  # fmt: skip
    s = na.nb_summary(reads)
    assert s["lifting_units"] == [3]  # unit 1 did not lift at its own admission
    assert s["later_lifting_units"] == [1]
    assert s["first_lift_admission"] == 1
    assert s["growth_after_lift"] is True
    assert s["first_form"] == "latency"
    same = [dict(r) for r in reads[:2]]
    same[1]["run_lift_flat"] = True
    assert na.nb_summary(same)["first_form"] == "same admission"
    assert na.nb_summary(same)["growth_after_lift"] is False
    assert na.nb_summary(reads[:1])["first_lift_admission"] is None


def test_an_nb_read_with_a_moved_cascade_is_refused(dumped, monkeypatch):
    """[A2]: a read whose cascade digest moves across it is REFUSED, nothing of it read."""
    from snn_data_lake.growth import capacity_certificate as cc

    _, path = dumped
    learner = pickle.load(open(path, "rb"))["learner"]
    items = cf.items(pg.all_ids("cap4r", 0)[1])
    ok = na.nb_read(learner, items, diagnosis=None)
    assert ok["integrity"] == "OK" and "lift" in ok
    calls = itertools.count()
    monkeypatch.setattr(cc, "cascade_digest", lambda _l: str(next(calls)))
    bad = na.nb_read(learner, items, diagnosis=None)
    assert bad["integrity"].startswith("REFUSED") and "lift" not in bad


def test_an_nb_smoke_run_records_admission_and_attempt_reads(seed11):
    pid = pg.all_ids("cap4", 0)[0]
    row = na.nb_run(11, pid, block=seed11, epochs=20)
    assert row["admission_reads"] and all("integrity" in r for r in row["admission_reads"])
    assert row["attempt_reads"] and all("integrity" in r for r in row["attempt_reads"])
    assert "summary" in row and "max_out" in row["attempt_reads"][-1]


def test_a_refused_admission_read_keeps_its_position_in_the_admission_index():
    """A 07:30Z: a refused read before the lift must not shift first_lift_admission, and a refused
    read at the end still counts as an admission after the lift."""
    ok = {
        "units": [1],
        "unit_lifts_real": [False],
        "unit_lifts_flat": [False],
        "run_lift_real": False,
        "run_lift_flat": False,
    }
    lift = {"units": [1, 2], "unit_lifts_real": [False, True], "unit_lifts_flat": [False, False],
            "run_lift_real": True, "run_lift_flat": False}  # fmt: skip
    refused = {"refused": True}
    s = na.nb_summary([ok, refused, lift])
    assert s["first_lift_admission"] == 2
    assert s["growth_after_lift"] is False
    assert na.nb_summary([ok, lift, refused])["growth_after_lift"] is True
