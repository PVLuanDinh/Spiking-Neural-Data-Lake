"""Grown cascade port: weighted and AND combining with MORE THAN ONE link per unit.

The G4 T2 positive control (PC-X, DESIGN-PCX-1214.md sections 13-15) keeps one link per
unit, so the port's multi-link combining path had no test ("the port's weighted / AND
combining stays OPEN"). These tests drive `grown_cascade.cascade_latencies` and `fit_linked`
with two or three links per unit. Planted reds run the same checks on a broken evaluator (an
OR that keeps only the strongest arrival, or a combiner that drops the weights), so a test
that cannot fail is caught. Fixtures only: no Brain, no lake, no seeds.
"""

import itertools
import math
import random

import pytest

from snn_data_lake.growth import grown_cascade as gc
from snn_data_lake.growth import grown_code
from snn_data_lake.growth.grown_code import GrownUnit, apply_unit_row, column_latencies

TAU = 8.0
UM = 10.0  # um_per_step of the fixture wiring record
PSP1 = math.exp(-1.0 / TAU)  # one arrival's PSP one step after it lands
OFF = 99  # a rank outside every window: that input line never drives


def _link(source, sign, weight, distance_um=5.0):
    return gc.Link(source, sign, weight, gc.delay_of(distance_um, UM), distance_um, UM)


def _src(
    uid, line, n=3, sign=1
):  # fires at step rank + 1 when its own input line is on, never otherwise
    w = [0.0] * n
    w[line] = 2.0
    return GrownUnit(uid, tuple(w), 1.0, 12, sign, (0.1 * sign,))


def _reader(uid, links, w_in=(0.0, 0.0, 0.0), window=12):
    srcs = {lk.source for lk in links}
    assert len(srcs) == len(links)
    chain = 2 + max(lk.delay for lk in links)  # every source here is a root (chain 1)
    return GrownUnit(
        uid, tuple(w_in), 1.0, window, 1, (0.1,), pre=tuple(links), depth=1, chain=chain
    )


def _seg(*units):  # admission path: check_links refuses a bad row, so every fixture is admissible
    seg = ()
    for u in units:
        seg = apply_unit_row(seg, {"op": "admit", "unit": u})
    return seg


def _ranks(on):  # input lines 0..2; a line in `on` fires its source at step 2
    return tuple(1 if i in on else OFF for i in range(3))


def _truth(units, reader_id, lines=(0, 1)):
    """{tuple of lines on: did the reader spike} over every subset of `lines`."""
    out = {}
    for r in range(len(lines) + 1):
        for on in itertools.combinations(lines, r):
            out[on] = gc.cascade_latencies(units, _ranks(on), TAU)[reader_id] is not None
    return out


def _or_drive(unit, ranks, tau, t, *, afferents=None):
    """PLANTED BROKEN combiner: an OR -- only the strongest arrival's PSP counts, nothing sums."""
    base = sum(
        w * grown_code._psp(t - r, tau) for w, r in zip(unit.w_in, ranks, strict=True) if w != 0.0
    )
    terms = [w * grown_code._psp(t - a, tau) for a, w in (afferents or {}).get(unit.unit_id, ())]
    return base + (max(terms) if terms else 0.0)


def _unweighted_drive(unit, ranks, tau, t, *, afferents=None):
    """PLANTED BROKEN combiner: every arrival counts with weight 1 (link weights ignored)."""
    base = sum(
        w * grown_code._psp(t - r, tau) for w, r in zip(unit.w_in, ranks, strict=True) if w != 0.0
    )
    return base + sum(
        grown_code._psp(t - a, tau) for a, _ in (afferents or {}).get(unit.unit_id, ())
    )


AND = {(): False, (0,): False, (1,): False, (0, 1): True}


# ---- AND: two sub-threshold links fire the reader only together


def test_two_subthreshold_links_combine_as_and():
    w = 0.6 / PSP1  # one arrival gives 0.6 of threshold, two give 1.2
    seg = _seg(_src(0, 0), _src(1, 1), _reader(2, [_link(0, 1, w), _link(1, 1, w)]))
    assert _truth(seg, 2) == AND
    assert gc.cascade_latencies(seg, _ranks((0, 1)), TAU) == {0: 2, 1: 2, 2: 3}


def test_planted_red_an_or_combiner_fails_the_and(monkeypatch):
    w = 0.6 / PSP1
    seg = _seg(_src(0, 0), _src(1, 1), _reader(2, [_link(0, 1, w), _link(1, 1, w)]))
    monkeypatch.setattr(grown_code, "_drive", _or_drive)
    assert _truth(seg, 2) != AND  # the OR never sums two arrivals: the conjunction is lost


def test_three_link_and_needs_all_three():
    w = 0.4 / PSP1  # two arrivals give 0.8 (< 1), three give 1.2
    links = [_link(0, 1, w), _link(1, 1, w), _link(2, 1, w)]
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2), _reader(3, links))
    got = _truth(seg, 3, lines=(0, 1, 2))
    assert [on for on, fired in got.items() if fired] == [(0, 1, 2)]


def test_two_of_three_threshold_is_a_majority_gate():
    w = 0.6 / PSP1  # one gives 0.6, any two give 1.2
    links = [_link(0, 1, w), _link(1, 1, w), _link(2, 1, w)]
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2), _reader(3, links))
    got = _truth(seg, 3, lines=(0, 1, 2))
    assert {on for on, fired in got.items() if fired} == {(0, 1), (0, 2), (1, 2), (0, 1, 2)}


# ---- weighted: the link weights, not the link count, decide


def test_graded_weights_pick_which_pairs_fire():
    # weights 0.7, 0.5, 0.2 of threshold (at one step):
    # {0,1} = 1.2 fires, {0,2} = 0.9 and {1,2} = 0.7 do not
    links = [_link(0, 1, 0.7 / PSP1), _link(1, 1, 0.5 / PSP1), _link(2, 1, 0.2 / PSP1)]
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2), _reader(3, links))
    got = _truth(seg, 3, lines=(0, 1, 2))
    assert {on for on, fired in got.items() if fired} == {(0, 1), (0, 1, 2)}


def test_planted_red_an_unweighted_combiner_fails_the_graded_case(monkeypatch):
    links = [_link(0, 1, 0.7 / PSP1), _link(1, 1, 0.5 / PSP1), _link(2, 1, 0.2 / PSP1)]
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2), _reader(3, links))
    monkeypatch.setattr(grown_code, "_drive", _unweighted_drive)
    got = _truth(seg, 3, lines=(0, 1, 2))
    assert {on for on, fired in got.items() if fired} != {(0, 1), (0, 1, 2)}


def test_a_stronger_combined_drive_never_fires_later():
    # same two sources, the second weight grows: the reader's latency is non-increasing in it
    times = []
    for frac in (0.3, 0.6, 0.9, 1.5, 3.0):  # 0.6 + 0.3 < 1: the weakest pair never fires
        seg = _seg(
            _src(0, 0), _src(1, 1), _reader(2, [_link(0, 1, 0.6 / PSP1), _link(1, 1, frac / PSP1)])
        )
        times.append(gc.cascade_latencies(seg, _ranks((0, 1)), TAU)[2])
    assert times[0] is None and all(t is not None for t in times[1:])
    assert all(a >= b for a, b in zip(times[1:], times[2:], strict=False))


def test_links_and_frozen_input_sum_into_one_drive():
    # the reader's own input line gives 0.5 of threshold, its one link 0.6:
    # neither alone fires it, both together do
    w_in = (0.0, 0.0, 0.5 / PSP1)
    seg = _seg(_src(0, 0), _reader(1, [_link(0, 1, 0.6 / PSP1)], w_in=w_in))
    t = {on: gc.cascade_latencies(seg, _ranks(on), TAU)[1] for on in [(), (0,), (2,), (0, 2)]}
    assert t[()] is None and t[(0,)] is None and t[(2,)] is None and t[(0, 2)] == 3


# ---- sign: an inhibitory link subtracts inside the same sum


def test_an_inhibitory_link_vetoes_the_and():
    w = 0.6 / PSP1
    links = [_link(0, 1, w), _link(1, 1, w), _link(2, -1, -0.5 / PSP1)]
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2, sign=-1), _reader(3, links))
    got = _truth(seg, 3, lines=(0, 1, 2))
    assert got[(0, 1)] is True and got[(0, 1, 2)] is False  # 1.2 - 0.5 = 0.7 < 1


# ---- timing: an AND only when the arrivals coincide


def test_and_needs_coincident_arrivals():
    w = 0.6 / PSP1
    near = _seg(
        _src(0, 0), _src(1, 1), _reader(2, [_link(0, 1, w), _link(1, 1, w, distance_um=5.0)])
    )
    far = _seg(
        _src(0, 0), _src(1, 1), _reader(2, [_link(0, 1, w), _link(1, 1, w, distance_um=95.0)])
    )
    assert far[2].pre[1].delay == 9
    assert gc.cascade_latencies(near, _ranks((0, 1)), TAU)[2] == 3
    # 0.6 * psp(9) + 0.6 * psp(1) = 0.6 * (e^-9/8 + e^-1/8) < 1: the first arrival has decayed
    assert gc.cascade_latencies(far, _ranks((0, 1)), TAU)[2] is None


def test_each_link_keeps_its_own_delay():
    # sources fire at steps 2 and 4; delays 2 and 0 make both land at step 4: the reader fires at 5
    w = 0.6 / PSP1
    a, b = _src(0, 0), _src(1, 1)
    seg = _seg(
        a, b, _reader(2, [_link(0, 1, w, distance_um=25.0), _link(1, 1, w, distance_um=0.0)])
    )
    t = gc.cascade_latencies(seg, (1, 3, OFF), TAU)
    assert (t[0], t[1], t[2]) == (2, 4, 5)


# ---- order and silencing


def test_link_order_does_not_change_the_combined_latency():
    ws = (0.45 / PSP1, 0.35 / PSP1, 0.3 / PSP1)
    base = None
    for perm in itertools.permutations(range(3)):
        links = [_link(j, 1, ws[j], distance_um=10.0 * j) for j in perm]
        seg = (_src(0, 0), _src(1, 1), _src(2, 2), _reader(3, links))
        got = [
            gc.cascade_latencies(seg, _ranks(on), TAU)[3]
            for on in [(0, 1), (0, 2), (1, 2), (0, 1, 2)]
        ]
        base = got if base is None else base
        assert got == base


def test_a_silenced_source_drops_out_of_the_and():
    w = 0.6 / PSP1
    units = (_src(0, 0), _src(1, 1).silenced(), _reader(2, [_link(0, 1, w), _link(1, 1, w)]))
    assert gc.cascade_latencies(units, _ranks((0, 1)), TAU)[2] is None


def test_a_two_level_and_of_ands():
    # 2 = AND(0, 1), 3 = AND(1, 2 ... via line 2); 4 = AND(2, 3): fires only when every line is on
    w = 0.6 / PSP1
    u2 = _reader(3, [_link(0, 1, w), _link(1, 1, w)])
    u3 = _reader(4, [_link(1, 1, w), _link(2, 1, w)])
    top = GrownUnit(
        5,
        (0.0, 0.0, 0.0),
        1.0,
        12,
        1,
        (0.1,),
        pre=(_link(3, 1, w), _link(4, 1, w)),
        depth=2,
        chain=3,
    )
    seg = _seg(_src(0, 0), _src(1, 1), _src(2, 2), u2, u3, top)
    got = _truth(seg, 5, lines=(0, 1, 2))
    assert [on for on, fired in got.items() if fired] == [(0, 1, 2)]
    assert gc.cascade_latencies(seg, _ranks((0, 1, 2)), TAU)[5] == 4


# ---- requested evaluation with a column node whose members carry links


def _column_segment():
    w = 1.5 / PSP1  # one arrival fires a member one step after it lands
    s0, s1 = _src(0, 0, n=2), _src(1, 1, n=2)
    m2 = GrownUnit(2, (0.0, 0.0), 1.0, 12, 1, (0.1,), pre=(_link(0, 1, w),), depth=1, chain=2)
    m3 = GrownUnit(3, (0.0, 0.0), 1.0, 12, 1, (0.1,), pre=(_link(1, 1, w),), depth=1, chain=2)
    i4 = GrownUnit(4, (0.0, 0.0), 1.0, 12, -1, (-0.1,), pre=(_link(0, 1, w),), depth=1, chain=2)
    return _seg(s0, s1, m2, m3, i4), [((2, 3, 4), 0.5)]


def test_requested_column_member_sees_every_members_links():
    # requesting member 2 evaluates the whole column; member 3 reads source 1,
    # which is not 2's ancestor.
    # Every value returned on the requested path must equal the full evaluation.
    seg, cols = _column_segment()
    full = gc.cascade_latencies(seg, (1, 1), TAU, columns=cols)
    assert full[3] == 3
    part = gc.cascade_latencies(seg, (1, 1), TAU, columns=cols, requested={2})
    assert {k: full[k] for k in part} == part


def test_requested_member_is_inhibited_by_a_member_reading_a_non_ancestor():
    # the same miss changes the REQUESTED unit's own answer: the I member reads source 1
    # (not member 2's ancestor), fires at step 3 and inhibits member 2, which would
    # otherwise fire at step 5 (link 0 + its own input line)
    s0, s1 = _src(0, 0), _src(1, 1)
    m2 = GrownUnit(
        2, (0.0, 0.0, 0.8 / PSP1), 1.0, 12, 1, (0.1,), pre=(_link(0, 1, 0.3),), depth=1, chain=2
    )
    i3 = GrownUnit(
        3, (0.0, 0.0, 0.0), 1.0, 12, -1, (-0.1,), pre=(_link(1, 1, 1.5 / PSP1),), depth=1, chain=2
    )
    seg, cols, ranks = _seg(s0, s1, m2, i3), [((2, 3), 0.5)], (1, 1, 4)
    assert (
        gc.cascade_latencies(seg, ranks, TAU, columns=[((2, 3), 0.0)])[2] == 5
    )  # no I->E: fires at 5
    full = gc.cascade_latencies(seg, ranks, TAU, columns=cols)
    assert full[3] == 3 and full[2] is None
    assert gc.cascade_latencies(seg, ranks, TAU, columns=cols, requested={2})[2] is None


def test_column_members_combine_links_with_the_column_wiring():
    seg, cols = _column_segment()
    full = gc.cascade_latencies(seg, (1, 1), TAU, columns=cols)
    alone = column_latencies(
        [gc._unlinked(u) for u in seg[2:]],
        (1, 1),
        TAU,
        0.5,
        afferents={2: [(2, 1.5 / PSP1)], 3: [(2, 1.5 / PSP1)], 4: [(2, 1.5 / PSP1)]},
    )
    assert {k: full[k] for k in (2, 3, 4)} == alone


# ---- fit_linked with several links


def _fit_items():
    # (ranks, y, p, source times): sources 0 and 1 fire together on label 0; source 2 never fires
    return [
        ((OFF, OFF), (1.0, 0.0), (0.5, 0.5), {0: 2, 1: 2, 2: None}),
        ((OFF, OFF), (0.0, 1.0), (0.5, 0.5), {0: None, 1: None, 2: None}),
    ]


def test_fit_moves_links_with_equal_arrivals_equally_and_never_a_silent_source():
    links = (_link(0, 1, 0.1), _link(1, 1, 0.1), _link(2, 1, 0.1))
    w, lw = gc.fit_linked([0.0, 0.0], links, 1.0, 12, TAU, _fit_items(), 0.2, 10, "k")
    assert lw[0] == lw[1]  # same arrival, same start: the same eligibility on every step
    assert lw[0] != 0.1  # the links did train
    assert lw[2] == 0.1  # its source never fired: no eligibility, no update


def test_fit_crossing_step_reads_the_summed_links():
    # two links at 0.6 each cross one step after arrival; ONE such link never crosses.
    # The fit's crossing step decides the eligibility, so with the pair the update is
    # psp(1)-sized, with one link it is psp(window - 2)
    # sized. A fit that combined links as an OR would give the pair the one-link update.
    w = 0.6 / PSP1
    items = [((OFF, OFF), (1.0, 0.0), (0.0, 1.0), {0: 2, 1: 2})]
    _, pair = gc.fit_linked(
        [0.0, 0.0], (_link(0, 1, w), _link(1, 1, w)), 1.0, 12, TAU, items, 0.1, 1, "k"
    )
    _, one = gc.fit_linked(
        [0.0, 0.0], (_link(0, 1, w),), 1.0, 12, TAU, [(*items[0][:3], {0: 2})], 0.1, 1, "k"
    )
    step_pair, step_one = abs(pair[0] - w), abs(one[0] - w)
    assert step_pair == pytest.approx(step_one * PSP1 / math.exp(-(12 - 2) / TAU))


def _random_column_cascade(seed):
    # 4 roots (depth 0); a column of 2 E + 1 I members (depth 1), each linking to a random
    # subset of roots; one depth-2 reader linking to a member and a root. Weights and
    # input drawn from random.Random(seed).
    rng = random.Random(seed)
    roots = [
        GrownUnit(i, tuple(rng.uniform(0.0, 1.2) for _ in range(3)), 1.0, 12, 1, (0.1,))
        for i in range(4)
    ]
    members = []
    for uid, sign in ((4, 1), (5, 1), (6, -1)):
        srcs = sorted(rng.sample(range(4), rng.randint(1, 3)))
        links = tuple(
            _link(s, 1, rng.uniform(0.2, 1.5), rng.choice((0.0, 5.0, 15.0))) for s in srcs
        )
        chain = max(1 + lk.delay + 1 for lk in links)
        w_in = tuple(rng.uniform(0.0, 0.6) for _ in range(3))
        members.append(
            GrownUnit(uid, w_in, 1.0, 12, sign, (0.1 * sign,), pre=links, depth=1, chain=chain)
        )
    m = rng.choice((4, 5))
    links = (_link(m, 1, rng.uniform(0.3, 1.5)), _link(rng.randrange(4), 1, rng.uniform(0.3, 1.5)))
    top = GrownUnit(
        7,
        (0.0, 0.0, 0.0),
        1.0,
        12,
        1,
        (0.1,),
        pre=links,
        depth=2,
        chain=max(gc.stored_chain(members[m - 4]) + 1, 2),
    )
    ranks = tuple(rng.randrange(0, 6) for _ in range(3))
    return _seg(*roots, *members, top), [((4, 5, 6), rng.choice((0.0, 0.5, 1.0)))], ranks


@pytest.mark.parametrize("seed", range(12))
def test_every_requested_unit_matches_the_full_evaluation(seed):
    seg, cols, ranks = _random_column_cascade(seed)
    full = gc.cascade_latencies(seg, ranks, TAU, columns=cols)
    for u in full:
        part = gc.cascade_latencies(seg, ranks, TAU, columns=cols, requested={u})
        assert {k: full[k] for k in part} == part, u
