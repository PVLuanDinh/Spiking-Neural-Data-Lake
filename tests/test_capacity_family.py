"""G10 capacity family, construction only (contract r3 + dated amendment 1; A+B, Dec 6 01:20Z)."""

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg


def _served(family="cap4r", world=0):
    return [q for q in cf.layout(family, world)["problems"] if q]


def test_a_separable_layout_is_caught_by_the_proof():
    """Planted: the same four words labelled by the labelled word (v1's separable rule)."""
    quad = _served()[0]
    sep = [(t, pg.LABELS[i]) for (t, _), i in zip(cf.quad_items(quad), (0, 0, 1, 1), strict=True)]
    assert cf.proof(cf.incumbent(), cf.quad_items(quad))
    assert not cf.proof(cf.incumbent(), sep)


def test_a_non_selective_unit_is_caught_by_the_witness_check():
    served = _served()
    quad, other = served[1], served[2]
    items, others = cf.quad_items(quad), [t for t, _ in cf.quad_items(other)]
    units, _ = cf.witness(cf.incumbent(), items, others)
    assert units and cf.check_witness(cf.incumbent(), items, units, others)
    # planted: a text one unit fires on (its own target) listed as another id's text; the reads
    # stay right, so only the silence half can catch it
    target = next(t for t, y in items if cf.incumbent().route_text(t) != y)
    assert not cf.check_witness(cf.incumbent(), items, units, [*others, target])


def test_a_repeated_code_pair_is_caught_by_the_text_red():
    a, b, c, d = _served()[0]
    assert cf.check_texts([(a, b, c, d)]) == []
    assert cf.check_texts([(a, b, c, d), (a, 51, c, 50)])


def test_a_code_in_a_third_problem_is_caught_by_the_draw_rule():
    served = _served()[:3]
    assert cf.check_draw("cap4r", served) == []
    a = served[0][0]
    third = (*served[2][:2], a, served[2][3])
    bad = cf.check_draw("cap4r", [*served[:2], third, (8, 9, a, 10)])
    whys = {why for _, why in bad}
    assert "a code is in at most two problems" in whys
    assert "a reused code must be in exactly one earlier problem" in whys


def test_the_real_layouts_obey_the_rules_and_serve_closed_ids():
    for family, most in (("cap4r", 21), ("cap4", 11)):
        lay = cf.layout(family, 0)
        served = [q for q in lay["problems"] if q]
        assert 0 < len(served) <= most and not lay["end_refused"]
        assert cf.check_draw(family, served) == [] and cf.check_texts(served) == []
        assert len(cf.all_ids(family, 0)) == len(served)
    pid = cf.all_ids("cap4r", 0)[0]
    assert cf.parse(pid) == ("cap4r", 0, 0)
    for bad in ("gen.cap4r.v1.w0.i1", "gen.cap4r.v1.w0.i990", "gen.cap4r.v1.w00.i0", "x"):
        with pytest.raises(cf.Refused):
            cf.parse(bad)


def test_capacity_ids_stay_out_of_the_registered_set():
    pid = cf.all_ids("cap4", 0)[0]
    with pytest.raises(cf.Refused):
        cf.scoreable(pid)
    with pytest.raises(pg.Refused):
        pg.scoreable(pid)
    from snn_data_lake.readout import taught_problems as tp

    assert "cap4" not in tp.CAP_SCOREABLE


def test_the_draw_stream_is_string_keyed():
    assert type(cf.stream_key("cap4r", 3)) is str
    with pytest.raises(cf.Refused):
        cf._stream(48242)


def test_the_proof_keys_do_not_depend_on_the_incumbent_seed():
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout import taught_problems as tp

    texts = [t for t, _ in cf.quad_items(_served()[0])]
    assert cc.current_keys(cf.incumbent(), texts) == cc.current_keys(
        tp.canonical_incumbent(8000), texts
    )


def test_the_digest_moves_with_a_label_or_the_encoder(monkeypatch):
    from snn_data_lake.growth import capacity_certificate as cc

    base = cf.digest("cap4", 0)
    assert cf.digest("cap4", 0) == base
    real_items = cf.quad_items
    monkeypatch.setattr(cf, "quad_items", lambda q: [(t, pg.LABELS[0]) for t, _ in real_items(q)])
    assert cf.digest("cap4", 0) != base
    monkeypatch.setattr(cf, "quad_items", real_items)
    real_keys = cc.current_keys
    monkeypatch.setattr(cc, "current_keys", lambda lr, ts, *a: [k[1:] for k in real_keys(lr, ts)])
    assert cf.digest("cap4", 0) != base


# --- masked-certificate helper (contract 3e pin 2; A+B Dec 6 01:20Z) ---


def _with_witness(quad, stack_off=True):
    """A copy of the incumbent carrying the id's witness units. The certificate's grown branch is
    derived for the stack OFF only, so the helper's logic is checked on a stack-off copy (see the
    finding red)."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy

    items = cf.quad_items(quad)
    units, _ = cf.witness(cf.incumbent(), items, [])
    learner = _detached_copy(cf.incumbent())
    if stack_off:
        learner.stack = None
    cf._port(learner, units)
    return learner, items


def _digest(learner):
    import hashlib
    import json

    state = {"w": [list(n.w) for n in learner.neurons], "port": learner._g9_context,
             "line": getattr(learner, "_g9_line_mask", None)}  # fmt: skip
    blob = json.dumps(state, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def test_grown_units_alone_making_it_separable_read_as_transfer_and_masking_mutates_nothing():
    learner, items = _with_witness(_served()[0])
    before = _digest(learner)
    r = cf.masked_reading(learner, items)
    assert (r["fresh"], r["carried"], r["masked"]) == ("CAPACITY", "SEPARABLE", "CAPACITY")
    assert r["label"] == "transfer" and _digest(learner) == before


def test_a_carried_change_outside_the_units_reads_as_instrument_fault():
    """Planted: the carried learner's encoder itself separates the items (a non-unit change)."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy

    quad = _served()[0]
    learner, items = _with_witness(quad)
    one = {t for t, y in items if y == pg.LABELS[1]}
    real = learner.encode

    def encode(features):
        code = list(real(features))
        if any(features == _features(t) for t in one):
            code[0], code[1] = code[1], code[0]
        return code

    learner.encode = encode
    assert _detached_copy(learner).encode is not real  # the change rides every copy
    r = cf.masked_reading(learner, items)
    assert r["carried"] == "SEPARABLE" and r["masked"] == "SEPARABLE"
    assert r["label"] == "instrument fault"


def _features(text):
    from snn_data_lake.readout.interaction_learning import text_features

    return text_features(text, cf.incumbent().n_in)


def test_masking_keeps_held_lines_held_and_a_line_wrongly_freed_flips_the_verdict():
    """B's pair: every line held on a learner that reads the items wrong -> NOT SEPARABLE UNDER
    PROTECTION; the masked run must keep that, and the same learner with the mask cleared reads
    SEPARABLE (what a helper that freed a held line would report)."""
    from snn_data_lake.growth.capacity_certificate import _detached_copy

    items = [(t, pg.LABELS[i]) for (t, _), i in zip(cf.quad_items(_served()[0]), (0, 0, 1, 1),
                                                     strict=True)]  # fmt: skip
    learner = _detached_copy(cf.incumbent())
    learner._g9_context = None
    learner._g9_line_mask = [False] * learner.n_in
    stacked = _detached_copy(learner)  # merge 2026-12-06: stack-ON + held lines is refused closed
    assert cf.masked_reading(stacked, items)["masked"] == "UNRESOLVED"
    learner.stack = None  # the protected path is the stack-OFF branch 4
    assert cf.masked_reading(learner, items)["masked"] == "NOT SEPARABLE UNDER PROTECTION"
    freed = _detached_copy(learner)
    freed._g9_line_mask = None
    assert cf.masked_reading(freed, items)["masked"] == "SEPARABLE"


def test_on_the_stack_on_learner_the_carried_read_now_says_separable_in_the_superset():
    """PR 23's stack-ON carried certificate (f14fb5e2, merged 2026-12-06) reads the carried
    learner SEPARABLE in the stack-ON reachable superset, not reached. A+B Dec 6 04:57Z (contract
    amendment 4): that is never plain "transfer"; masked_reading names it STACK_ON_TRANSFER and
    it is never pooled with stack-OFF counts."""
    learner, items = _with_witness(_served()[0], stack_off=False)
    assert learner.stack is not None
    assert all(learner.route_text(t) == y for t, y in items)
    r = cf.masked_reading(learner, items)
    assert cf.STACK_ON_TRANSFER == "transfer (stack-ON reachable superset, not reached)"
    assert r == {
        "fresh": "CAPACITY",
        "carried": "SEPARABLE",
        "masked": "CAPACITY",
        "label": cf.STACK_ON_TRANSFER,
    }


def test_a_stack_on_learner_with_protected_lines_is_not_measurable_never_transfer():
    """A+B Dec 6 04:57Z: the stack-ON basis with protected lines is not derived (STACK_HELD_WHY),
    so masked_reading says NOT MEASURABLE with that reason, whatever the certificate returns."""
    learner, items = _with_witness(_served()[0], stack_off=False)
    learner._g9_line_mask = [False] + [True] * (learner.n_in - 1)  # line 0 held
    r = cf.masked_reading(learner, items)
    assert r["label"] == cf.STACK_ON_HELD
    assert cf.STACK_ON_HELD == "NOT MEASURABLE (stack ON with protected lines: basis not derived)"


def test_the_exact_check_refuses_a_separable_layouts_candidate_witness():
    """Amendment 2 planted red: the XOR id's exact Farkas multipliers, offered for the same four
    texts under a separable labelling, are refused by the exact rational check (y >= 0, y != 0,
    A^T y = 0 from integer keys); a float-rounded copy of the true witness is refused too."""
    from fractions import Fraction

    from snn_data_lake.growth import capacity_certificate as cc

    learner, items = cf.incumbent(), cf.quad_items(_served()[0])
    texts = [t for t, _ in items]
    ys = [learner.responses.index(y) for _, y in items]
    keys = cc.current_keys(learner, texts, (), None)
    lam = cc.diagnose(learner, texts, [y for _, y in items]).witness.lam
    assert cc.check_farkas(keys, ys, lam)
    sep = [ys[0], ys[0], 1 - ys[0], 1 - ys[0]]
    assert sep != ys and not cc.check_farkas(keys, sep, lam)
    assert cc.farkas_witness(keys, sep, len(learner.responses)) is None
    nudged = {k: v + Fraction(1, 10**9) * (j == 0) for j, (k, v) in enumerate(lam.items())}
    assert not cc.check_farkas(keys, ys, nudged)


def test_the_bucket_distribution_counts_every_served_and_refused_code():
    """A+B (c): served vs refused code buckets side by side, per world, by band of 11 codes."""
    lay = cf.layout("cap4r", 0)
    dist = cf.distribution("cap4r", 0)
    assert set(dist) == {"served", "refused"} and len(dist["served"]) == len(cf.BANDS)
    assert sum(dist["served"]) == 4 * len([q for q in lay["problems"] if q])
    assert sum(dist["refused"]) == 4 * len(lay["refused"])


def test_warm_starts_no_process_pool_under_an_xdist_worker(monkeypatch):
    """Reviewer C (2026-12-21): a pool started from src under a pytest-xdist worker is invisible to
    the battery's pool census; warm must start none there (`layout` then computes lazily)."""
    cfm = cf

    started = []

    class _Spy:
        def __init__(self, *a, **k):
            started.append((a, k))
            raise AssertionError("warm started a process pool under an xdist worker")

    monkeypatch.setattr(cfm, "ProcessPoolExecutor", _Spy)
    monkeypatch.setenv("PYTEST_XDIST_WORKER", "gw0")
    monkeypatch.setattr(cfm, "_LAYOUT", {})
    cfm.warm([("cap4d", 0), ("cap4d", 1)])
    assert started == [] and cfm._LAYOUT == {}
    monkeypatch.delenv("PYTEST_XDIST_WORKER")
    try:
        cfm.warm([("cap4d", 0), ("cap4d", 1)])
    except AssertionError:
        pass
    assert len(started) == 1  # control: outside a worker the same call does reach the pool
