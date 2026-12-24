"""Grown cascade: grown units reading EARLIER grown units' spikes.

Option A, decided by reviewers C+D on 2026-12-05. Decision record:
specs/022-unified-brain-arc/evidence/GROWN-CASCADE-DESIGN-1205.md section 7. Each test is one of the
note's reds (section 4) or a decided condition (section 7). Fixtures only: no Brain, no lake,
no live path.
"""

import hashlib
import inspect
import json
import struct
import zlib

import pytest

from snn_data_lake.growth import grown_cascade as gc
from snn_data_lake.growth.grown_code import (
    GrownUnit,
    apply_unit_row,
    column_latencies,
    grown_version,
    latencies,
    latency,
    segment_psp,
)
from snn_data_lake.growth.growth_loop import GrowthLoop, trace_train
from snn_data_lake.growth.growth_loop import Ledger as GrowthLedger

TAU = 8.0
RANKS = (1, 3)
UM = 10.0  # um_per_step of the fixture wiring record
UM_SRC = "assumed: fixture"  # its tag (amendment 2026-12-21)


def _link(source, sign, weight, distance_um=5.0):
    return gc.Link(
        source=source,
        sign=sign,
        weight=weight,
        delay=gc.delay_of(distance_um, UM),
        distance_um=distance_um,
        um_per_step=UM,
    )


def _a():  # spikes at step 2 on RANKS from the frozen code alone
    return GrownUnit(0, (2.0, 0.0), 1.0, 12, 1, (0.1,))


def _b(weight=0.8, distance_um=5.0, depth=1, window=12):  # never spikes alone (max drive 0.44)
    pre = (_link(0, 1, weight, distance_um),)
    return GrownUnit(
        1, (0.0, 0.5), 1.0, window, 1, (0.1,), pre=pre, depth=depth, chain=2 + pre[0].delay
    )


def _seg(*units):
    seg = ()
    for u in units:
        seg = apply_unit_row(seg, {"op": "admit", "unit": u})
    return seg


def _old_version(units):  # today's grown_version, copied verbatim (red 1's reference)
    crc = 0
    for u in sorted(units, key=lambda u: u.unit_id):
        blob = struct.pack("<qdqb?", u.unit_id, u.threshold, u.window, u.sign, u.active)
        blob += struct.pack(f"<{len(u.w_in)}d", *u.w_in) + struct.pack(f"<{len(u.out)}d", *u.out)
        crc = zlib.crc32(blob, crc)
    return crc


# ---- red 1: byte identity with every `pre` empty


def test_red1_unlinked_segment_is_byte_identical():
    units = (
        _a(),
        GrownUnit(1, (0.0, 0.5), 1.0, 12, 1, (0.1,)),
        GrownUnit(2, (1.5, 1.5), 1.0, 12, -1, (-0.1,)),
    )
    assert grown_version(units) == _old_version(units)
    assert latencies(units, RANKS, TAU) == [latency(u, RANKS, TAU) for u in units]
    assert gc.cascade_latencies(units, RANKS, TAU) == {
        u.unit_id: latency(u, RANKS, TAU) for u in units
    }
    body = {
        "unit_id": 0,
        "w_in": [2.0, 0.0],
        "threshold": 1.0,
        "window": 12,
        "sign": 1,
        "out": [0.1],
    }
    row = GrowthLedger._birth_row(None, _a(), _label(0), "p", 0)
    assert row["digest"] == hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    assert "pre" not in row and "depth" not in row


# ---- red 3 / 4: propagation positive control and causality


def test_red3_link_fires_target_and_neutered_link_does_not():
    assert latency(_a(), RANKS, TAU) == 2
    assert gc.cascade_latencies(_seg(_a(), _b()), RANKS, TAU) == {0: 2, 1: 4}
    assert gc.cascade_latencies((_a(), _b(weight=0.0)), RANKS, TAU)[1] is None  # built directly
    with pytest.raises(ValueError, match="zero"):
        _seg(
            _a(), _b(weight=0.0)
        )  # a zero link reads nothing but would pin its source (reviewer D)


def test_red4_a_spike_at_t_acts_from_t_plus_delay_plus_one():
    seg = _seg(_a(), _b(distance_um=25.0))  # delay 2
    assert seg[1].pre[0].delay == 2
    t = gc.cascade_latencies(seg, RANKS, TAU)
    assert t[1] == 5 and t[1] >= t[0] + 2 + 1


def test_segment_calls_route_through_the_cascade_only_when_linked():
    seg = _seg(_a(), _b())
    assert latencies(seg, RANKS, TAU) == [2, 4]
    assert segment_psp(seg, RANKS, TAU, 6)[1] > 0.0
    with pytest.raises(ValueError, match="links"):
        latency(seg[1], RANKS, TAU)  # a linked unit alone would silently drop its links
    with pytest.raises(ValueError, match="links"):
        column_latencies(seg, RANKS, TAU, 0.0)


# ---- red 2 / condition 2: acyclic, known, active, kept sources


def test_red2_unknown_or_later_source_is_refused_never_dropped():
    with pytest.raises(ValueError, match="unknown"):
        _seg(_b())  # source 0 not admitted yet
    late = GrownUnit(0, (2.0, 0.0), 1.0, 12, 1, (0.1,), pre=(_link(1, 1, 0.5),), depth=1, chain=2)
    with pytest.raises(ValueError, match="earlier"):
        _seg(GrownUnit(1, (0.0, 0.5), 1.0, 12, 1, (0.1,)), late)
    with pytest.raises(ValueError, match="duplicate"):
        _seg(
            _a(),
            GrownUnit(
                1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(_link(0, 1, 0.4),) * 2, depth=1, chain=2
            ),
        )


def test_condition2_silenced_source_and_unkept_source_are_refused():
    seg = apply_unit_row(_seg(_a()), {"op": "silence", "unit_id": 0})
    with pytest.raises(ValueError, match="active"):
        apply_unit_row(seg, {"op": "admit", "unit": _b()})
    gc.check_kept([_b()], kept={0})
    with pytest.raises(ValueError, match="kept"):
        gc.check_kept([_b()], kept=set())


# ---- red 6: sign rule


def test_red6_link_sign_is_its_source_sign_and_mismatch_is_refused_never_clipped():
    with pytest.raises(ValueError, match="sign"):
        _seg(
            _a(),
            GrownUnit(
                1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(_link(0, -1, -0.5),), depth=1, chain=2
            ),
        )
    with pytest.raises(ValueError, match="sign"):
        _seg(
            _a(),
            GrownUnit(
                1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(_link(0, 1, -0.5),), depth=1, chain=2
            ),
        )
    with pytest.raises(ValueError, match="finite"):
        _seg(
            _a(),
            GrownUnit(
                1,
                (0.0, 0.5),
                1.0,
                12,
                1,
                (0.1,),
                pre=(_link(0, 1, float("nan")),),
                depth=1,
                chain=2,
            ),
        )


# ---- condition 5: stored depth == recomputed; condition 6: delay rule and window


def test_condition5_stored_depth_must_equal_recomputed():
    with pytest.raises(ValueError, match="depth"):
        _seg(_a(), _b(depth=2))
    with pytest.raises(ValueError, match="depth"):
        _seg(GrownUnit(0, (2.0, 0.0), 1.0, 12, 1, (0.1,), depth=1))
    seg = _seg(
        _a(),
        _b(),
        GrownUnit(2, (0.0, 0.0), 1.0, 12, 1, (0.1,), pre=(_link(1, 1, 0.5),), depth=2, chain=3),
    )
    assert [gc.depth_of(u, {v.unit_id: v for v in seg}) for u in seg] == [0, 1, 2]


def test_condition6_delay_comes_from_the_rule_and_must_land_in_the_window():
    assert gc.delay_of(0.0, UM) == 0 and gc.delay_of(25.0, UM) == 2
    for bad in ((-1.0, UM), (5.0, 0.0), (float("inf"), UM)):
        with pytest.raises(ValueError):
            gc.delay_of(*bad)
    hand = gc.Link(source=0, sign=1, weight=0.8, delay=3, distance_um=5.0, um_per_step=UM)
    with pytest.raises(ValueError, match="delay"):
        _seg(_a(), GrownUnit(1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(hand,), depth=1, chain=2))
    _seg(_a(), _b(distance_um=100.0))  # delay 10: chain 1 + 10 + 1 = 12 lands in window 12
    with pytest.raises(ValueError, match="window"):
        _seg(_a(), _b(distance_um=110.0))  # delay 11: 13 > 12


def test_condition6_depth_limit_is_window_minus_one_at_zero_delay():
    seg = _seg(GrownUnit(0, (2.0, 0.0), 1.0, 4, 1, (0.1,)))
    for uid in (1, 2, 3):
        seg = apply_unit_row(
            seg,
            {
                "op": "admit",
                "unit": GrownUnit(
                    uid,
                    (0.0, 0.0),
                    1.0,
                    4,
                    1,
                    (0.1,),
                    pre=(_link(uid - 1, 1, 0.5),),
                    depth=uid,
                    chain=uid + 1,
                ),
            },
        )
    with pytest.raises(ValueError, match="window"):
        apply_unit_row(
            seg,
            {
                "op": "admit",
                "unit": GrownUnit(
                    4, (0.0, 0.0), 1.0, 4, 1, (0.1,), pre=(_link(3, 1, 0.5),), depth=4, chain=5
                ),
            },
        )


# ---- red 5 / condition 7: silencing


def test_condition7_silencing_a_read_unit_is_refused_and_leaf_first_retirement_works():
    seg = _seg(_a(), _b())
    assert gc.reader_counts(seg) == {0: 1, 1: 0}
    with pytest.raises(gc.SilenceRefused, match="1 active reader"):
        apply_unit_row(seg, {"op": "silence", "unit_id": 0})
    seg = apply_unit_row(seg, {"op": "silence", "unit_id": 1})
    assert gc.reader_counts(seg) == {0: 0, 1: 0}
    seg = apply_unit_row(seg, {"op": "silence", "unit_id": 0})
    assert [u.active for u in seg] == [False, False]
    assert seg[1].pre  # red 5: the link stays in the record and the count


def test_condition7_report_share_with_reader_and_refusals():
    seg = _seg(_a(), _b(), GrownUnit(2, (1.0, 1.0), 1.0, 12, 1, (0.1,)))
    assert gc.silence_report(seg, refused=3) == {
        "active_units": 3,
        "with_reader": 1,
        "share_with_reader": 1 / 3,
        "silencings_refused": 3,
    }


def test_red5_silenced_source_contributes_zero():
    a = _a().silenced()
    units = (a, _b())  # built directly: the absolute rule refuses this state through the journal
    assert gc.cascade_latencies(units, RANKS, TAU) == {0: None, 1: None}


# ---- condition 5: only requested units and their ancestors are evaluated


def test_condition5_requested_units_touch_only_their_ancestors(monkeypatch):
    seg = _seg(_a(), _b(), GrownUnit(2, (1.0, 1.0), 1.0, 12, 1, (0.1,)))
    seen = []
    real = gc._node_latency
    monkeypatch.setattr(
        gc, "_node_latency", lambda u, *a, **k: seen.append(u.unit_id) or real(u, *a, **k)
    )
    assert gc.cascade_latencies(seg, RANKS, TAU, requested={1}) == {0: 2, 1: 4}
    assert sorted(seen) == [0, 1]


# ---- condition 1: a column is one node


def test_condition1_column_is_one_node_and_feeds_later_links():
    e0 = GrownUnit(0, (2.0, 0.0), 1.0, 12, 1, (0.1,))
    e1 = GrownUnit(1, (0.0, 0.9), 1.0, 12, 1, (0.1,))
    i2 = GrownUnit(2, (1.5, 1.5), 1.0, 12, -1, (-0.1,))
    d3 = GrownUnit(3, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(_link(0, 1, 0.8),), depth=1, chain=2)
    seg = _seg(e0, e1, i2, d3)
    col = column_latencies((e0, e1, i2), RANKS, TAU, 0.5)
    t = gc.cascade_latencies(seg, RANKS, TAU, columns=[((0, 1, 2), 0.5)])
    assert {k: t[k] for k in (0, 1, 2)} == col
    assert t[3] == 4
    with pytest.raises(ValueError, match="column"):
        gc.cascade_latencies(seg, RANKS, TAU, columns=[((0, 3), 0.5)])


# ---- red 7 / condition 4: birth rows carry the links inside the digest; restore


def _label(uid):
    return {
        "unit_id": uid,
        "batch_id": 0,
        "position": (0.0, 0.0, 0.0),
        "layer": "L2/3",
        "sign": 1,
        "region": "cortex",
        "problem_id": "p",
    }


def test_red7_birth_row_carries_links_in_digest_and_restores_exactly():
    b = _b(distance_um=25.0)
    row = GrowthLedger._birth_row(None, b, _label(1), "p", 0)
    assert row["depth"] == 1
    assert row["pre"] == [
        {"source": 0, "sign": 1, "weight": 0.8, "delay": 2, "distance_um": 25.0, "um_per_step": UM}
    ]
    plain = GrowthLedger._birth_row(
        None, GrownUnit(1, (0.0, 0.5), 1.0, 12, 1, (0.1,)), _label(1), "p", 0
    )
    assert row["digest"] != plain["digest"]
    assert gc.unit_from_birth_row(row) == b
    restored = _seg(
        gc.unit_from_birth_row(GrowthLedger._birth_row(None, _a(), _label(0), "p", 0)),
        gc.unit_from_birth_row(row),
    )
    assert grown_version(restored) == grown_version(_seg(_a(), b)) != _old_version(restored)
    assert gc.cascade_latencies(restored, RANKS, TAU) == gc.cascade_latencies(
        _seg(_a(), b), RANKS, TAU
    )
    with pytest.raises(ValueError, match="unknown"):
        _seg(gc.unit_from_birth_row(row))


# ---- condition 3: drawn first, fitted under the sign rule, crossing includes afferents


def test_condition3_draw_is_seeded_sorted_and_from_kept_ids_only():
    a = gc.draw_sources([5, 1, 9, 3], 2, "g9:candidate:9001:7")
    assert a == gc.draw_sources([3, 9, 1, 5], 2, "g9:candidate:9001:7") and a == sorted(a)
    assert set(a) <= {1, 3, 5, 9} and len(set(a)) == 2
    with pytest.raises(ValueError):
        gc.draw_sources([1], 2, "k")


def test_condition3_fit_keeps_link_signs_and_unlinked_fit_is_unchanged():
    items = [((1, 3), (1.0, 0.0), (0.5, 0.5)), ((3, 1), (0.0, 1.0), (0.5, 0.5))]
    plain = trace_train([0.1, 0.1], 1.0, 12, TAU, items, 0.05, 5, seed="k")
    w, lw = gc.fit_linked([0.1, 0.1], (), 1.0, 12, TAU, [(*it, {}) for it in items], 0.05, 5, "k")
    assert w == plain and lw == ()
    links = (_link(0, 1, 0.0), _link(1, -1, 0.0))
    linked_items = [(*items[0], {0: 2, 1: 3}), (*items[1], {0: None, 1: 2})]
    w2, lw2 = gc.fit_linked([0.1, 0.1], links, 1.0, 12, TAU, linked_items, 0.05, 20, "k")
    assert lw2[0] >= 0.0 and lw2[1] <= 0.0
    assert lw2 != (0.0, 0.0)  # the links did train


# ---- red 8: cost on the requested path (tiny smoke here; the measured record is the evidence file)


def test_red8_cost_measurement_runs_and_reports_the_bound():
    rec = gc.measure_cost(ns=(30,), ks=(0, 2), seed=9001, repeats=1)
    assert {r["k"] for r in rec["rows"]} == {0, 2}
    for r in rec["rows"]:
        assert r["bound"] == pytest.approx(1 + 2 * r["k"] / 52)
        assert r["requested_touched"] <= r["reach_bound"]


# ---- conditions 2 + 6 at the growth loop (folded with reviewers C and D, 2026-12-05)


M = {"placement_source": "fixture: measured", "region": "cortex"}


def _pos(x, y):
    return (0.5, 0.5, x, y, 0.3)


def _wired_b(src_xy, dst_xy, um=UM):
    import math as _m

    d = _m.hypot(dst_xy[0] - src_xy[0], dst_xy[1] - src_xy[1])
    link = gc.Link(0, 1, 0.8, gc.delay_of(d, um), d, um)
    return GrownUnit(1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(link,), depth=1, chain=2 + link.delay)


def _births(**extra):
    return {
        0: {
            "unit_id": 0,
            "problem_id": "p",
            "kind": "unit",
            "position": list(_pos(0.0, 0.0)),
            **M,
            **extra,
        }
    }


def _open_gates(monkeypatch):
    monkeypatch.setattr(gc, "MEASURED_PLACEMENT_SOURCES", frozenset({"fixture: measured"}))
    monkeypatch.setattr(gc, "SILENCING_SITES", {k: True for k in gc.SILENCING_SITES})


def test_check_wiring_kept_reader_distance_law_and_one_um_per_step(monkeypatch):
    _open_gates(monkeypatch)
    lab = {**_label(1), "position": _pos(30.0, 40.0), **M}
    b = _wired_b((0.0, 0.0), (30.0, 40.0))  # 50 um -> delay 5
    assert b.pre[0].delay == 5
    gc.check_wiring([b], [lab], _births(), lambda: {0}, UM, UM_SRC)
    gc.check_wiring([_a()], [_label(0)], {}, None, None)  # no links: nothing to check
    with pytest.raises(ValueError, match="kept"):
        gc.check_wiring([b], [lab], _births(), None, UM, UM_SRC)
    with pytest.raises(ValueError, match="kept"):
        gc.check_wiring([b], [lab], _births(), lambda: set(), UM, UM_SRC)
    with pytest.raises(ValueError, match="um_per_step"):
        gc.check_wiring([b], [lab], _births(), lambda: {0}, None)
    with pytest.raises(ValueError, match="um_per_step"):
        gc.check_wiring(
            [_wired_b((0.0, 0.0), (30.0, 40.0), um=5.0)], [lab], _births(), lambda: {0}, UM, UM_SRC
        )
    with pytest.raises(ValueError, match="distance"):
        gc.check_wiring(
            [_wired_b((0.0, 0.0), (3.0, 4.0))], [lab], _births(), lambda: {0}, UM, UM_SRC
        )
    with pytest.raises(ValueError, match="cross-region"):
        gc.check_wiring([b], [lab], _births(region="thalamus"), lambda: {0}, UM, UM_SRC)


# ---- reviewers C + D, 2026-12-05: stored chain, admission cost, placement, percept, sites


def test_stored_chain_must_equal_recomputed():
    b = _b()
    assert b.chain == 2
    from dataclasses import replace

    with pytest.raises(ValueError, match="chain"):
        _seg(_a(), replace(b, chain=3))


class _CountingDict(dict):
    reads = 0

    def get(self, key, default=None):
        _CountingDict.reads += 1
        return super().get(key, default)

    def __getitem__(self, key):
        _CountingDict.reads += 1
        return super().__getitem__(key)


def test_admission_cost_is_o_k_at_the_deepest_registered_depth():
    """Window 12 -> depth limit 11 at delay 0; k = 8 links per unit in a dense ladder. A walk
    over paths would read sources ~8^11 times; stored values read each source a constant number
    of times."""
    k, units = 8, []
    for level in range(12):
        for j in range(k):
            uid = level * k + j
            pre = tuple(_link((level - 1) * k + i, 1, 0.01) for i in range(k)) if level else ()
            units.append(
                GrownUnit(
                    uid,
                    (0.1, 0.1),
                    1.0,
                    12,
                    1,
                    (0.1,),
                    pre=pre,
                    depth=level,
                    chain=level + 1 if pre else 0,
                )
            )
    by_id = _CountingDict({u.unit_id: u for u in units[:-1]})
    _CountingDict.reads = 0
    gc.check_links(units[-1], by_id)
    assert units[-1].depth == 11 and _CountingDict.reads <= 4 * k


def test_check_wiring_fails_closed_on_unnamed_placement(monkeypatch):
    _open_gates(monkeypatch)
    lab = {**_label(1), "position": _pos(30.0, 40.0), **M}
    b = _wired_b((0.0, 0.0), (30.0, 40.0))
    unnamed = {0: {k: v for k, v in _births()[0].items() if k != "placement_source"}}
    with pytest.raises(ValueError, match="measured source"):
        gc.check_wiring([b], [lab], unnamed, lambda: {0}, UM, UM_SRC)
    with pytest.raises(ValueError, match="measured source"):
        gc.check_wiring(
            [b], [{**lab, "placement_source": None}], _births(), lambda: {0}, UM, UM_SRC
        )
    with pytest.raises(ValueError, match="measured source"):
        gc.check_wiring(
            [b],
            [lab],
            _births(placement_source="provisional: G7 D6 fixture"),
            lambda: {0},
            UM,
            UM_SRC,
        )


def test_check_wiring_refuses_an_untagged_um_per_step(monkeypatch):
    # amendment 2026-12-21: um_per_step carries "measured: <what>" or "assumed: <citation>"
    _open_gates(monkeypatch)
    lab = {**_label(1), "position": _pos(30.0, 40.0), **M}
    b = _wired_b((0.0, 0.0), (30.0, 40.0))
    for bad in (None, "", "assumed: ", "assumed:x", "600", "measured:", "Assumed: Olah 2025"):
        with pytest.raises(ValueError, match="um_per_step_source"):
            gc.check_wiring([b], [lab], _births(), lambda: {0}, UM, bad)
    gc.check_wiring([b], [lab], _births(), lambda: {0}, UM, "measured: fixture")
    gc.check_wiring([_a()], [_label(0)], {}, None, None)  # no links: no tag needed


def test_um_per_step_and_its_tag_come_from_one_record():
    rec = {"source": "part_b", "frame": "tangential", "um_per_step": 600.0}
    tag = "assumed: a citation"
    assert gc.wiring_um_per_step(dict(rec, um_per_step_source=tag)) == (600.0, tag)
    with pytest.raises(ValueError, match="um_per_step_source"):
        gc.wiring_um_per_step(rec)
    for bad in (None, 0.0, -1.0, float("nan"), float("inf"), "600", True):
        with pytest.raises(ValueError, match="positive float"):
            gc.wiring_um_per_step(dict(rec, um_per_step=bad, um_per_step_source=tag))
    # a measured value names the record it was measured in
    named = dict(rec, edges_sha256="abcdef0123456789")
    ok = "measured: axon recordings, edges abcdef012345"
    assert gc.wiring_um_per_step(dict(named, um_per_step_source=ok)) == (600.0, ok)
    unnamed = "measured: none of the record's edges are named"
    for r, tag_ in ((named, "measured: axon recordings"), (rec, ok), (rec, unnamed)):
        with pytest.raises(ValueError, match="must name its record"):
            gc.wiring_um_per_step(dict(r, um_per_step_source=tag_))
    # the loop takes the record, never a value and a tag apart
    params = inspect.signature(GrowthLoop.__init__).parameters
    assert "wiring_record" in params
    assert not {"um_per_step", "um_per_step_source"} & set(params)


def test_a_percept_unit_is_never_a_link_source(monkeypatch):
    _open_gates(monkeypatch)
    lab = {**_label(1), "position": _pos(30.0, 40.0), **M}
    with pytest.raises(ValueError, match="percept"):
        gc.check_wiring(
            [_wired_b((0.0, 0.0), (30.0, 40.0))],
            [lab],
            _births(problem_id="percept"),
            lambda: {0},
            UM,
            UM_SRC,
        )


#: every site that silences grown units; adding or dropping one must be reviewed here too
SITES = {
    "growth/grown_code.py::apply_unit_row",
    "growth/candidate_lifecycle.py::silence_units",
    "instruments/growth_campaign.py::MASKED",
    "instruments/joint_mask_search.py::_masked",
    "instruments/g6_mask_binding.py::apply_mask",
    "instruments/g6_mask_binding.py::save_winner",
    "readout/posed_problem.py::_effect silenced read",
    "growth/grower.py::percept unit_retire",
    "growth/grower.py::taught trial unit_retire",
    "engine/brain.py::retire_posed_unit",
}


def _valid_linked_batch():
    lab = {**_label(1), "position": _pos(30.0, 40.0), **M}
    return [_wired_b((0.0, 0.0), (30.0, 40.0))], [lab], _births(), lambda: {0}, UM, UM_SRC


def test_no_linked_admission_until_every_silencing_site_enforces(monkeypatch):
    """Every site enforces the rule now, so each row is re-opened alone: one open site is enough
    to refuse a batch that is otherwise admitted, and the refusal names that site and no other."""
    assert gc.SILENCING_SITES == dict.fromkeys(SITES, True)
    _open_gates(monkeypatch)
    gc.check_wiring(*_valid_linked_batch())  # control: nothing else refuses this batch
    for site in sorted(SITES):
        monkeypatch.setattr(gc, "SILENCING_SITES", {**dict.fromkeys(SITES, True), site: False})
        with pytest.raises(ValueError, match="silencing site") as err:
            gc.check_wiring(*_valid_linked_batch())
        assert [s for s in SITES if s in str(err.value)] == [site]


def test_linked_admission_stays_refused_with_every_silencing_site_closed():
    """No monkeypatch: with the shipped tables, closing the last site opens nothing. The batch the
    control above admits is refused because no placement source is registered as measured (G4)."""
    assert all(gc.SILENCING_SITES.values())
    with pytest.raises(ValueError, match="not a registered measured source"):
        gc.check_wiring(*_valid_linked_batch())


def test_latency_refuses_a_linked_unit_whatever_afferents_holds():
    seg = _seg(_a(), _b())
    for aff in (None, {}, {1: [(2.0, 0.5)]}):
        with pytest.raises(ValueError, match="links"):
            latency(seg[1], RANKS, TAU, afferents=aff)


def test_birth_rows_with_links_round_trip_through_the_real_lake_codec(tmp_path):
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

    ledger = Ledger(tmp_path / "lake.bin", BudgetValues(52, None))
    ledger.open_problem("p", 4)
    units = (_a(), _b(distance_um=25.0))
    labels, _ticket = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )(units, "p", 0, resolve_problem=lambda p: p == "p", known_unit=ledger.known_unit)
    ledger.record_units(units, labels, "p", 0)
    births = Ledger(tmp_path / "lake.bin", BudgetValues(52, None)).birth_records()
    assert tuple(gc.unit_from_birth_row(births[u.unit_id]) for u in units) == units


def test_taught_guard_2_compares_a_linked_units_links():
    """One-grower T6c taught guard 2 compares immutable birth fields on the stored bytes; a
    linked unit's links are among them (PR 45 owed row). Unlinked bytes are unchanged."""
    from dataclasses import replace

    from snn_data_lake.growth.grower import _birth_bytes, _unit_fields

    a, b = _a(), _b(distance_um=25.0)
    row_a = GrowthLedger._birth_row(None, a, _label(0), "p", 0)
    row_b = json.loads(json.dumps(GrowthLedger._birth_row(None, b, _label(1), "p", 0)))
    assert _birth_bytes(_unit_fields(a)) == _birth_bytes(row_a)
    assert b"pre" not in _birth_bytes(row_a)
    assert _birth_bytes(_unit_fields(b)) == _birth_bytes(row_b)
    altered = replace(b, pre=(replace(b.pre[0], weight=0.25),))
    assert _birth_bytes(_unit_fields(altered)) != _birth_bytes(row_b)
    dropped = replace(b, pre=(), depth=0, chain=0)
    assert _birth_bytes(_unit_fields(dropped)) != _birth_bytes(row_b)


# ---- assumed placement density (G4 Part B REFUSED; A+B 2026-12-05 23:20Z)


def test_the_measured_set_is_exactly_empty_and_never_holds_an_assumed_source():
    from snn_data_lake.growth.grower import PLACEMENT_SOURCE
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_SOURCE

    assert (
        gc.MEASURED_PLACEMENT_SOURCES == frozenset()
    )  # any addition is a reviewed change: this pin moves
    assert DENSITY_ASSUMED_SOURCE not in gc.MEASURED_PLACEMENT_SOURCES
    assert PLACEMENT_SOURCE not in gc.MEASURED_PLACEMENT_SOURCES


def test_check_wiring_refuses_links_on_assumed_density_positions_even_if_the_set_is_widened(
    monkeypatch,
):
    from snn_data_lake.growth.grower import PLACEMENT_SOURCE
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_SOURCE

    _open_gates(monkeypatch)
    b = _wired_b((0.0, 0.0), (30.0, 40.0))
    for source in (DENSITY_ASSUMED_SOURCE, PLACEMENT_SOURCE):
        births = {0: {**_births()[0], "placement_source": source}}
        lab = {**_label(1), "position": _pos(30.0, 40.0), **M, "placement_source": source}
        with pytest.raises(ValueError, match="assumed density"):
            gc.check_wiring([b], [lab], births, lambda: {0}, UM, UM_SRC)
        # the measured set widened to take it: still refused, before any write
        monkeypatch.setattr(
            gc, "MEASURED_PLACEMENT_SOURCES", frozenset({"fixture: measured", source})
        )
        with pytest.raises(ValueError, match="added to MEASURED_PLACEMENT_SOURCES"):
            gc.check_wiring([b], [lab], births, lambda: {0}, UM, UM_SRC)
        monkeypatch.setattr(gc, "MEASURED_PLACEMENT_SOURCES", frozenset({"fixture: measured"}))
