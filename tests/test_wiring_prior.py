"""G4 Part C fixtures (g4-wiring-prior.md 3.2, 2.14 A13): the rule on SYNTHETIC label records.

No H01 file, no Brain, no lake, no deciding number. The record the rule reads is a Part B record
(tangential frame); T3's 3-D soma-distance record is refused by construction. Records are the label
dicts of `placement.place_labeled` (unit_id, position = (ap, dv, x_um, y_um, depth), layer, sign).

  PYTHONUTF8=1 PYTHONPATH=src pytest tests/test_wiring_prior.py -q --no-cov
"""

import json
import math
import shutil
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.growth import wiring_prior as wp
from snn_data_lake.instruments import g4_part_d
from snn_data_lake.reservoir.cortical_microcircuit import CONN_PROB

REC = {
    "source": "part_b",
    "frame": "tangential",
    "a": 1.0,
    "sigma_um": 50.0,
    "c": 0.0,
    "lambda_um": 100.0,
}


def _u(uid, x, y, layer="Layer 4", sign=1, cell=(0, 0)):
    return {"unit_id": uid, "position": (cell[0], cell[1], x, y, 0.5), "layer": layer, "sign": sign}


def _p(src, dst, rec=REC, partners=None):
    return wp.attach_probabilities([src], [dst], rec, partners=partners)[0, 0]


def test_refuses_the_3d_t3_record():
    t3 = {
        "artifact_sha256": "a1d0491a",
        "model": "mix",
        "width_um": {"sigma": 42.757, "lambda": 104.266},
    }
    with pytest.raises(wp.RecordRefused):
        _p(_u("a", 0, 0), _u("b", 10, 0), t3)


def _h01():
    path = wp.LATERAL_CLEARANCE.parent / "RECORD-f4-h01.json"
    return json.loads(path.read_text(encoding="utf-8"))["record"]


@pytest.fixture
def cleared(tmp_path, monkeypatch):
    """The committed clearance as if both reviewers had confirmed it; returns its editor."""
    doc = json.loads(wp.LATERAL_CLEARANCE.read_text(encoding="utf-8"))
    for name in doc["files_sha256"]:
        shutil.copy(wp.LATERAL_CLEARANCE.parent / name, tmp_path / name)
    doc["confirmed"] = {"A": "test", "B": "test"}
    path = tmp_path / "clearance.json"

    def write(**changes):
        wp._cleared_texts.cache_clear()
        path.write_text(json.dumps(doc | changes), encoding="utf-8")

    write()
    monkeypatch.setattr(wp, "LATERAL_CLEARANCE", path)
    yield write
    wp._cleared_texts.cache_clear()


def test_the_cleared_h01_record_serves_its_kernel(cleared):
    got = wp.kernel_shape(_h01())([0.0, 20.0, 50.0, 100.0, 200.0])
    assert got == pytest.approx([1.0, 0.678, 0.310, 0.116, 0.018], abs=1e-3)


def test_an_edit_of_the_handed_out_record_is_refused_and_the_true_record_still_serves(cleared):
    edited = wp.lateral_clearance(wp.LATERAL_CLEARANCE)[1]
    edited["edited_in_place"] = True
    with pytest.raises(wp.RecordRefused, match="not the one its clearance names"):
        wp._check(edited)
    wp._check(wp.lateral_clearance(wp.LATERAL_CLEARANCE)[1])


def test_the_committed_clearance_opens_only_with_both_confirmations(cleared):
    for confirmed in ({"A": None, "B": None}, {"A": "x", "B": None}, {"A": None, "B": "x"}, {}):
        cleared(confirmed=confirmed)
        with pytest.raises(wp.RecordRefused, match="not both confirmed"):
            wp.kernel_shape(_h01())


def test_no_flag_and_no_edit_gets_a_lateral_record_in(cleared):
    rec = _h01()
    assert rec["usable_by_t2"] is False  # the spent record is never edited
    for edit in ({"usable_by_t2": True}, {"sigma_um": rec["sigma_um"] + 1e-9}, {"planted": True}):
        with pytest.raises(wp.RecordRefused, match="not the one its clearance names"):
            wp.kernel_shape(rec | edit)
    fixture = Path(__file__).parent / "fixtures/f4_record_PLANTED_FIXTURE.json"
    planted = json.loads(fixture.read_text(encoding="utf-8"))
    with pytest.raises(wp.RecordRefused, match="not the one its clearance names"):
        wp.kernel_shape(planted.get("record", planted))


def test_a_lateral_record_relabelled_as_part_b_is_refused(cleared):
    relabelled = _h01() | {"source": "part_b", "frame": "tangential"}
    for flag in (False, True, None):
        with pytest.raises(wp.RecordRefused, match="own source and frame only"):
            wp.kernel_shape(relabelled | {"usable_by_t2": flag})
        with pytest.raises(wp.RecordRefused, match="own source and frame only"):
            _p(_u("a", 0, 0), _u("b", 10, 0), relabelled | {"usable_by_t2": flag})


def test_a_clearance_with_a_wrong_or_missing_file_is_refused(cleared, tmp_path, monkeypatch):
    names = json.loads(wp.LATERAL_CLEARANCE.read_text(encoding="utf-8"))["files_sha256"]
    for name in names:
        cleared(files_sha256=names | {name: "0" * 64})
        with pytest.raises(wp.RecordRefused, match="is not the file"):
            wp.kernel_shape(_h01())
    cleared(files_sha256={"planted-f4.json": names["planted-f4.json"]})
    with pytest.raises(wp.RecordRefused, match="does not name its record"):
        wp.kernel_shape(_h01())
    monkeypatch.setattr(wp, "LATERAL_CLEARANCE", tmp_path / "absent.json")
    with pytest.raises(wp.RecordRefused, match="no clearance"):
        wp.kernel_shape(_h01())


def _sheet(density, n=400, seed=0, layers=("Layer 2", "Layer 3", "Layer 4", "Layer 5", "Layer 6")):
    rng = np.random.default_rng(seed)
    r = math.sqrt(n / (density * math.pi)) * 1000.0 * np.sqrt(rng.random(n))
    th = 2.0 * math.pi * rng.random(n)
    return [
        _u(
            k,
            3000.0 + r[k] * math.cos(th[k]),
            900.0 + r[k] * math.sin(th[k]),
            layers[k % len(layers)],
        )
        for k in range(n)
    ]


def test_the_lateral_kernel_is_refused_at_any_other_density(cleared):
    rec = _h01()
    bands = rec["density"]["per_band_per_mm2"]
    want = sum(bands[str(b)] for b in range(1, 6))
    assert want == pytest.approx(48020, abs=1)
    for seed in range(20):
        wp.check_lateral_density(_sheet(want, seed=seed), rec)
    for wrong in (1.1e5, 2.7e4, 9.0e3, 1.35 * want, 0.7 * want):
        with pytest.raises(wp.RecordRefused, match="this kernel holds at"):
            wp.check_lateral_density(_sheet(wrong), rec)
    # the same layers: a Layer 2 + 3 sheet is held to those layers' density, band 5 + band 4
    upper = bands["5"] + bands["4"]
    wp.check_lateral_density(_sheet(upper, layers=("Layer 2", "Layer 3")), rec)
    with pytest.raises(wp.RecordRefused, match="this kernel holds at"):
        wp.check_lateral_density(_sheet(want, layers=("Layer 2", "Layer 3")), rec)
    with pytest.raises(wp.RecordRefused, match="too few"):
        wp.check_lateral_density(_sheet(want, n=99), rec)
    two = _sheet(want)
    two[0] = _u(0, 3000.0, 900.0, cell=(0, 1))
    with pytest.raises(wp.RecordRefused, match="more than one site"):
        wp.check_lateral_density(two, rec)


def test_attachment_with_the_lateral_kernel_checks_the_density(cleared):
    rec = _h01()
    sheet = _sheet(48020.0)
    p = wp.attach_probabilities(sheet[:1], sheet, rec)  # a unit given twice counts once
    assert p.shape == (1, 400) and (p > 0.0).all()
    with pytest.raises(wp.RecordRefused, match="this kernel holds at"):
        wp.attach_probabilities(sheet[:1], _sheet(1.1e5), rec)
    # Part D's twin wiring reads the same kernel under the same check
    assert (g4_part_d.twin_weights(sheet[0], sheet, rec) > 0.0).all()
    with pytest.raises(wp.RecordRefused, match="this kernel holds at"):
        g4_part_d.twin_weights(sheet[0], _sheet(1.1e5), rec)


def test_the_clearance_states_the_records_weights_and_its_limits():
    doc = json.loads(wp.LATERAL_CLEARANCE.read_text(encoding="utf-8"))
    rec, must = _h01(), doc["t2"]["record_must_state"]
    assert (must["a"], must["c"]) == (rec["a"], rec["c"])
    assert must["kernel_scale"] == pytest.approx(1.0 / (rec["a"] + rec["c"]))
    assert doc["t2"]["may_run"] is False
    assert set(doc["limits"]) == {"sample", "dbar", "timing", "depth", "radial_factor", "density"}


def test_refuses_a_non_tangential_part_b_record():
    with pytest.raises(wp.RecordRefused):
        _p(_u("a", 0, 0), _u("b", 10, 0), dict(REC, frame="3d"))


@pytest.mark.parametrize("layer", ["Layer 1", "White matter"])
def test_unmodelled_layer_is_refused_explicitly(layer):
    with pytest.raises(wp.LayerNotModelled):
        _p(_u("a", 0, 0, layer=layer), _u("b", 10, 0))


def test_layer_target_reads_conn_prob_at_zero_distance():
    # source L4e (pop 2) -> target L5e (pop 4): CONN_PROB[target][source]
    got = _p(_u("a", 0, 0, "Layer 4", 1), _u("b", 0, 0, "Layer 5", 1))
    assert math.isclose(got, CONN_PROB[4][2])


def test_l2_and_l3_aggregate_to_one_population():
    l2 = _p(_u("a", 0, 0, "Layer 2", -1), _u("b", 0, 0, "Layer 4", 1))
    l3 = _p(_u("a", 0, 0, "Layer 3", -1), _u("b", 0, 0, "Layer 4", 1))
    assert l2 == l3 == CONN_PROB[2][1]


def test_kernel_falls_with_tangential_distance_and_ignores_depth():
    near, far = _u("n", 10, 0), _u("f", 200, 0)
    src = _u("s", 0, 0)
    assert _p(src, near) > _p(src, far) > 0
    deep = dict(near, position=(0, 0, 10, 0, 0.9))
    assert _p(src, deep) == _p(src, near)


def test_gaussian_core_value():
    d = 60.0
    want = CONN_PROB[2][2] * math.exp(-(d**2) / (2 * 50.0**2))
    assert math.isclose(_p(_u("s", 0, 0), _u("t", d, 0)), want)


def test_no_kernel_across_map_cells():
    assert _p(_u("s", 0, 0, cell=(0, 0)), _u("t", 1, 0, cell=(1, 0))) == 0.0


def test_shared_partner_bonus_and_beta_zero_default():
    s, t = _u("s", 0, 0), _u("t", 30, 0)
    base = _p(s, t)
    partners = {"s": {"x", "y"}, "t": {"x", "y", "z"}}
    assert _p(s, t, dict(REC, beta=0.0), partners) == base
    assert math.isclose(_p(s, t, dict(REC, beta=0.5), partners), min(1.0, base * 2.0))


def test_probabilities_are_in_unit_interval_and_shape_is_new_by_existing():
    new = [_u(f"n{i}", i, 0) for i in range(3)]
    old = [_u(f"o{i}", 0, i, "Layer 5", -1) for i in range(5)]
    p = wp.attach_probabilities(new, old, dict(REC, beta=10.0), partners={"n0": {"q"}, "o0": {"q"}})
    assert p.shape == (3, 5) and np.all((p >= 0) & (p <= 1))


def test_clip_fires_on_both_sides():
    # rv5 #292 / mutant M7: the case above never exceeds 0.2827, so it cannot see the clip. Here the
    # unclipped product target * f(0) * (1 + beta * m) is driven past 1 and below 0
    # (a constructed record).
    s, t = _u("s", 0, 0), _u("t", 0, 0)  # L4e -> L4e, d = 0: target CONN_PROB[2][2], f(0) = 1
    shared = {"s": {"q1", "q2", "q3"}, "t": {"q1", "q2", "q3"}}  # m = 3
    hi_beta, lo_beta = 100.0, -1.0
    assert CONN_PROB[2][2] * (1.0 + hi_beta * 3) > 1.0
    assert CONN_PROB[2][2] * (1.0 + lo_beta * 3) < 0.0
    assert _p(s, t, dict(REC, beta=hi_beta), partners=shared) == 1.0
    assert _p(s, t, dict(REC, beta=lo_beta), partners=shared) == 0.0


def test_deterministic_and_inputs_not_mutated():
    new, old = [_u("n", 0, 0)], [_u("o", 5, 5)]
    snap = repr((new, old))
    a = wp.attach_probabilities(new, old, REC)
    b = wp.attach_probabilities(new, old, REC)
    assert np.array_equal(a, b) and repr((new, old)) == snap


def test_kernel_shape_is_one_at_zero_and_matches_attach():
    f = wp.kernel_shape(dict(REC, c=0.3, lambda_um=80.0))
    d = np.array([0.0, 25.0, 90.0])
    assert math.isclose(f(d)[0], 1.0) and np.all(np.diff(f(d)) < 0)
    s, t = _u("s", 0, 0), _u("t", 25, 0)
    assert math.isclose(
        _p(s, t, dict(REC, c=0.3, lambda_um=80.0)), CONN_PROB[2][2] * float(f(np.array([25.0]))[0])
    )


def test_layer_term_directed_and_symmetrised():
    assert wp.layer_term(2, 4) == CONN_PROB[4][2]
    assert wp.layer_term(2, 4) != wp.layer_term(4, 2)
    want = 1 - (1 - CONN_PROB[2][4]) * (1 - CONN_PROB[4][2])
    assert math.isclose(wp.layer_term_sym(2, 4), want) and wp.layer_term_sym(
        2, 4
    ) == wp.layer_term_sym(4, 2)


def test_xy_shape_and_values():
    got = wp.xy([_u("a", 1.5, -2.0), _u("b", 3.0, 4.0)])
    assert got.shape == (2, 2) and got.tolist() == [[1.5, -2.0], [3.0, 4.0]]


def _pooled_rec(width=160.0, keep="pooled", key=105):
    return dict(REC, keep=keep, pathway_widths={key: [width, width]})


def test_pooled_record_delivers_the_pathway_width_that_was_read():
    # L4e -> L4e is Part B cell 105 (class 7; 7*14+7): its width 160 um replaces the global 50 um
    s, t = _u("s", 0, 0), _u("t", 100, 0)
    base = CONN_PROB[2][2]
    assert math.isclose(_p(s, t, _pooled_rec(160.0)), base * math.exp(-(100.0**2) / (2 * 160.0**2)))
    assert math.isclose(
        _p(s, t, _pooled_rec(160.0, key="105")), _p(s, t, _pooled_rec(160.0))
    )  # JSON keys
    assert math.isclose(
        _p(s, t, REC), base * math.exp(-(100.0**2) / (2 * 50.0**2))
    )  # no widths: global
    assert _p(s, t, _pooled_rec(160.0, keep="global")) == _p(
        s, t, REC
    )  # a global-keeping record ignores them
    other = _u("o", 100, 0, "Layer 5", 1)  # another pathway keeps the global width
    assert _p(s, other, _pooled_rec(160.0)) == _p(s, other, REC)


def test_pooled_record_without_its_widths_is_refused_not_served_the_global_kernel():
    """B2 / F9 (fold-lens round 2): the frozen text refuses a field the record should carry; a
    pooled record with no `pathway_widths` must not quietly deliver the global kernel."""
    s, t = _u("s", 0, 0), _u("t", 100, 0)
    with pytest.raises(wp.RecordRefused, match="pathway_widths"):
        _p(s, t, {**REC, "keep": "pooled"})
    empty = {**REC, "keep": "pooled", "pathway_widths": {}}  # pooled, every offset zero: all global
    assert _p(s, t, empty) == _p(s, t, REC)
    assert wp.kernel_shape({**REC, "keep": "pooled"})  # no pathway asked for: nothing to refuse


def test_a_falsy_pathway_entry_is_refused_not_served_the_global_kernel():
    """G7's own lens MINOR: `if hit:` treats an empty pooled pathway_widths entry as ABSENT and
    silently serves the global kernel -- the repair shape this module's docstring forbids. A
    pathway the pooled record names must be honoured or refused, never replaced."""
    s, t = _u("s", 0, 0), _u("t", 100, 0)
    for bad in ((), [], "", 0):  # every falsy shape an entry can take
        with pytest.raises(wp.RecordRefused, match="pathway_widths"):
            _p(s, t, {**REC, "keep": "pooled", "pathway_widths": {105: bad}})


def test_pathway_cell_matches_part_b_class_arithmetic():
    assert wp.pathway_cell(_u("a", 0, 0, "Layer 4", 1), _u("b", 0, 0, "Layer 4", 1)) == 105
    assert wp.pathway_cell(_u("a", 0, 0, "Layer 2", -1), _u("b", 0, 0, "Layer 6", 1)) == 2 * 14 + 11
    assert (
        wp.pathway_cell(_u("a", 0, 0, 3, 1), _u("b", 0, 0, 3, 1)) == 105
    )  # a layer index works too
