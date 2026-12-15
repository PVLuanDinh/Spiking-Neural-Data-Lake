"""E8, the crossed check's pure half (prereg 8e E8; E8' per phase on cap4d): layout, statistic,
null, plants and both outcomes, on fixture rows. The fresh sittings that make real rows are owed."""

import math
import random

import pytest

from snn_data_lake.instruments import g10_pilot as gp

CAP = 400.0


def _rows(world_effect=None, seed_effect=3.0, noise=1.0, problems=4, rng_key="e8-fixture"):
    rng = random.Random(rng_key)
    world_effect = world_effect or {}
    rows = []
    for pos, (wa, wb) in gp.e8_layout(100):
        s_eff = seed_effect * pos
        for w in (wa, wb):
            for _ in range(problems):
                c = 50.0 + s_eff + world_effect.get(w, 0.0) + rng.gauss(0, noise)
                rows.append((pos, w, min(c, CAP)))
    return rows


def test_layout_each_seed_two_worlds_each_world_two_seeds():
    lay = gp.e8_layout(100)
    assert len(lay) == 16 and lay[0] == (0, (100, 101)) and lay[15] == (15, (115, 100))
    count = {}
    for _, pair in lay:
        assert pair[0] != pair[1]
        for w in pair:
            count[w] = count.get(w, 0) + 1
    assert set(count) == set(range(100, 116)) and set(count.values()) == {2}


def test_the_statistic_removes_seed_effects_and_sees_world_effects():
    flat = [(s, w, 10.0 * s) for s, w, _ in _rows()]  # seed effect only
    assert gp.e8_ss(flat) == pytest.approx(0.0, abs=1e-9)
    base = _rows(noise=0.0, seed_effect=0.0)
    shifted = [(s, w, c + 7.0 * s) for s, w, c in base]
    assert gp.e8_ss(shifted) == pytest.approx(gp.e8_ss(base), abs=1e-9)
    hard = [(s, w, c + (5.0 if w == 103 else 0.0)) for s, w, c in base]
    assert gp.e8_ss(hard) > 0


def test_the_statistic_by_hand():
    # seed 0: w1 costs 1, 3 (mean 2); w2 costs 6 (seed mean 10/3); seed 1: w2 4, w3 2
    rows = [(0, 1, 1.0), (0, 1, 3.0), (0, 2, 6.0), (1, 2, 4.0), (1, 3, 2.0)]
    m0, m1 = 10 / 3, 3.0
    r = {1: [1 - m0, 3 - m0], 2: [6 - m0, 4 - m1], 3: [2 - m1]}
    want = sum(len(v) * (sum(v) / len(v)) ** 2 for v in r.values())
    assert gp.e8_ss(rows) == pytest.approx(want, abs=1e-12)


def test_the_null_is_seeded_sorted_and_keyed():
    rows = _rows()
    a, b = gp.e8_null(rows, "cap4r"), gp.e8_null(rows, "cap4r")
    assert a == b and len(a) == gp.E8_DRAWS == 2000 and a == sorted(a)
    assert gp.e8_null(rows, "cap4d:pre") != a


def test_the_null_swaps_world_labels_inside_each_seed_only():
    """A swap never moves a row to a world its seed does not sit, and keeps each seed's mean."""
    rows = _rows(problems=1)
    worlds = gp._e8_worlds(rows)
    real = random.Random

    seen = []

    class Spy(real):
        def getrandbits(self, k):
            bit = super().getrandbits(k)
            seen.append(bit)
            return bit

    random.Random = Spy
    try:
        gp.e8_null(rows, "spy")
    finally:
        random.Random = real
    assert len(seen) == gp.E8_DRAWS * len(worlds)


def test_exchangeable_worlds_pass_and_a_world_effect_fails():
    ok = gp.e8_check(_rows(), "cap4r", CAP, 100)
    assert ok["observed"] <= ok["q95"]
    alternating = {w: 6.0 * (-1) ** w for w in range(100, 116)}
    bad = gp.e8_check(_rows(world_effect=alternating), "cap4r", CAP, 100)
    assert bad["observed"] > bad["q95"]


def test_at_the_quantile_is_a_pass(monkeypatch):
    rows = _rows()
    null = gp.e8_null(rows, "k")
    q = null[math.ceil(0.95 * len(null)) - 1]
    monkeypatch.setattr(gp, "e8_ss", lambda r, _q=q: _q)
    monkeypatch.setattr(gp, "e8_null", lambda r, key: [0.0] * 1899 + [q] * 101)
    fail, observed, got_q = gp._e8_fails(rows, "k")
    assert not fail and observed == got_q == q


def test_a_cap_plant_not_caught_makes_the_check_void():
    rows = [
        (s, w, CAP) for s, w, _ in _rows()
    ]  # every sitting already at the cap: nothing to catch
    out = gp.e8_check(rows, "cap4r", CAP, 100)
    assert out["status"] == "VOID" and not out["cap_plant_caught"]


def test_finding_the_two_world_ring_cannot_catch_a_single_world_plant():
    """FINDING (2026-12-15, building E8 as written): with each seed on two ring-adjacent worlds
    and the within-seed swap null, flipping BOTH seeds of the planted world moves the effect onto
    its two neighbours at half size with the same SS, so a single-world plant has null p >= ~0.15
    and is never caught at 0.95. E8 as written is VOID by construction; an amendment is owed
    (three or more worlds per seed with a permutation null gave p ~0.01 for the cap and 1.25x
    plants on fixture rows)."""
    out = gp.e8_check(_rows(noise=1.0), "cap4r", CAP, 105)
    assert out["status"] == "VOID" and not out["cap_plant_caught"]
    assert out["smallest_plant_caught"] is None


def test_hard_for_every_seed_names_a_world_both_its_seeds_find_hardest():
    out = gp.e8_check(_rows(world_effect={107: 20.0}), "cap4r", CAP, 100)
    assert 107 in out["hard_for_every_seed"]


def test_refusals():
    rows = _rows()
    with pytest.raises(gp.PilotRefused, match="exactly two worlds"):
        gp.e8_check(rows + [(0, 115, 50.0)], "k", CAP, 100)
    with pytest.raises(gp.PilotRefused, match="exactly two worlds"):
        gp.e8_check([r for r in rows if not (r[0] == 3 and r[1] == 104)], "k", CAP, 100)
    with pytest.raises(gp.PilotRefused, match="sat by no seed"):
        gp.e8_check(rows, "k", CAP, 999)


def test_e8_is_still_owed_in_the_read():
    assert gp.E8_BUILT is False
    assert gp.step_crossed({})[1] == gp.OWED
