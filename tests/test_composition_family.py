"""G10 rung C composition family (criteria r3, PR 28 b34ba991): reds for the context set, the
item-form witness, and proofs 1-4 and 6 with the in-band proof 2. Construction only: the proof
incumbent, no teaching."""

import functools

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.instruments import composition_family as comp

#: FINDING on the build (2026-12-06): with r3 pin 1's context set (partner excluded), a part-FIRST
#: item unit (ranks 2-3 in "ta tb") does not fire when the rank-0/1 words are the partner's unseen
#: items, so the union reads CAPACITY on all 5 w0 AND pairs. These three expectations (written from
#: the (b) probe, whose contexts held the partner) stay strict xfail until A+B rule on pin 1.
PIN1 = pytest.mark.xfail(strict=True, reason="r3 pin 1: part-first units do not generalise")


@functools.cache
def _ids():
    return cf.all_ids("cap4", 0)


@functools.cache
def _pair_proofs(form):
    a, b = comp.pairs(0)[0]
    return comp.proofs(cf.incumbent(), a, b, form, world=0)


def test_pairs_are_consecutive_served_ids_and_the_last_is_unpaired():
    ids = _ids()
    assert comp.pairs(0) == [(ids[i], ids[i + 1]) for i in range(0, 10, 2)]
    assert comp.unpaired(0) == [ids[10]]


def test_context_set_excludes_the_part_and_its_partner_and_has_both_positions():
    a, b = comp.pairs(0)[0]
    ctx = comp.contexts(a, 0)
    own = {t for t, _ in cf.items(a)} | {t for t, _ in cf.items(b)}
    assert len(ctx) == 36 and not own & set(ctx)
    texts = comp.part_texts(a, 0)
    item = cf.items(a)[0][0]
    assert len(texts[item]) == 72
    assert {f"{item} {c}" for c in ctx} | {f"{c} {item}" for c in ctx} == set(texts[item])


def test_item_units_fire_on_their_item_everywhere_and_are_silent_otherwise():
    a, _ = comp.pairs(0)[0]
    units, report = comp.item_units(cf.incumbent(), a, 0, base=1000)
    assert units is not None and len(units) == 4, report
    assert comp.check_item_units(cf.incumbent(), a, 0, units)


def test_check_item_units_reds_when_a_unit_is_swapped_to_another_item():
    a, _ = comp.pairs(0)[0]
    units, _ = comp.item_units(cf.incumbent(), a, 0, base=1000)
    swapped = (units[1], units[0], *units[2:])  # unit 0 now claims item 1's texts
    assert not comp.check_item_units(cf.incumbent(), a, 0, swapped)


@PIN1
def test_c1_and_pair_passes_proofs_1_to_4_and_6_with_proof_2_in_band():
    p = _pair_proofs("AND")
    assert p["fresh"]["kind"] == "CAPACITY"
    assert p["union"]["kind"] == "SEPARABLE" and p["union"]["in_band"] is True
    assert all(r["kind"] == "CAPACITY" for r in p["drop"].values())
    assert p["sham"]["kind"] == "CAPACITY" and p["lookup_ok"] is True
    assert p["verdict"] == "SERVED"


def test_c2_xor_union_is_capacity_and_is_not_served_without_a_linked_witness():
    p = _pair_proofs("XOR")
    assert p["union"]["kind"] == "CAPACITY"
    assert p["verdict"] == "REFUSED: C2 needs a linked-unit witness (not built)"


@PIN1
def test_leak_red_a_q_one_part_alone_solves_is_refused_by_proof_3():
    a, b = comp.pairs(0)[0]
    p = comp.proofs(cf.incumbent(), a, b, "A_ONLY", world=0)
    assert p["drop"][b]["kind"] == "SEPARABLE"
    assert p["verdict"].startswith("REFUSED: proof 3")


def test_lookup_red_a_context_set_holding_a_q_text_is_refused_by_proof_4():
    a, b = comp.pairs(0)[0]
    assert comp.lookup_ok(a, b, 0)
    leaky = comp.contexts(a, 0) + [t for t, _ in cf.items(b)]
    assert not comp.lookup_ok(a, b, 0, contexts_a=leaky)


def test_sham_red_a_sham_set_holding_a_part_is_refused_by_proof_6():
    a, b = comp.pairs(0)[0]
    p = comp.proofs(cf.incumbent(), a, b, "AND", world=0, sham=(b, comp.unpaired(0)[0]))
    assert p["verdict"].startswith("REFUSED: proof 6")


@pytest.mark.parametrize(
    "union, verdict",
    [
        (
            {"kind": "SEPARABLE", "in_band": False},
            "REFUSED: proof 2 (SEPARABLE only with box-sized outputs)",
        ),
        ({"kind": "SEPARABLE", "in_band": None}, "REFUSED: proof 2 (no band read)"),
    ],
)
def test_box_red_a_union_separable_only_in_the_box_is_refused(union, verdict):
    fresh, drop, sham = {"kind": "CAPACITY"}, {"x": {"kind": "CAPACITY"}}, {"kind": "CAPACITY"}
    assert comp.verdict("AND", fresh, union, drop, sham, True) == verdict


@PIN1
def test_real_unit_proof_reads_not_reusable_when_the_carried_units_are_not_the_parts():
    a, b = comp.pairs(0)[0]
    ua, _ = comp.item_units(cf.incumbent(), a, 0, base=1000)
    ub, _ = comp.item_units(cf.incumbent(), b, 0, base=2000)
    q = comp.q_items(a, b, "AND")
    assert comp.real_unit_proof(cf.incumbent(), (*ua, *ub), q)["label"] is None
    assert comp.real_unit_proof(cf.incumbent(), ua, q)["label"] == "carried units not reusable"
