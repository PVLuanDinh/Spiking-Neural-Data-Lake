"""New units get their places from a text key (seed, problem, batch), not from seed + batch number.

Ruled by reviewers A and B, 2027-01-02 (the seed block's ruling of 2026-12-28): the sum repeats after
the block's width, and is the same for batch 1 of every problem under the per-problem count. Off
unless named. Two groups of one brain: test_pairs_group.py. Nothing measured."""

import pytest
from test_g3_n39_admission_stream import S, _adm, _call, _grow, seeds  # noqa: F401
from test_growth_loop import VALUES, _source

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import Ledger

KEY = "text.v1"
PINNED = 6712322698604613057  # sha256 of "g3:place:9950:p:7", its first 8 bytes


def drawn(adm, problem, batch):
    """What a batch's place is: (offsets across the column, depth, layer) of each unit. The first two
    come from `place_labeled`'s second draw, the other two from its first."""
    labels, _ticket = _call(adm, problem, batch)
    return [(r["position"][2:4], r["position"][4], r["layer"]) for r in labels]


def apart(one, two):
    """No unit of the one shares an offset or a depth with its twin, and the layers differ somewhere."""
    return all(a[0] != b[0] and a[1] != b[1] for a, b in zip(one, two, strict=True)) and [
        a[2] for a in one
    ] != [b[2] for b in two]


def test_today_batch_0_and_batch_1000_share_their_places_and_with_the_key_they_do_not():
    assert drawn(_adm(), "p", 0) == drawn(_adm(), "p", 1000)
    assert apart(drawn(_adm(places=KEY), "p", 0), drawn(_adm(places=KEY), "p", 1000))


def test_no_two_of_5000_batches_share_a_number_in_either_draw(monkeypatch):
    asked = []
    monkeypatch.setattr(gl, "place_labeled", lambda *_a, **kw: asked.append(kw["seed"]) or [])
    monkeypatch.setattr(gl, "require_admissible", lambda *_a, **_kw: None)
    adm = _adm(places=KEY)
    for batch in range(5000):
        adm([], "p", batch, resolve_problem=None, known_unit=None)
    assert len(set(asked)) == 5000
    assert len({n & 0xFFFFFFFF for n in asked}) == 5000  # all that the second draw looks at


def test_the_same_batch_gets_the_same_places_after_a_restart(seeds):  # noqa: F811
    """The number is pinned: Python's own `hash` of a text changes at each start, a digest doesn't."""
    assert drawn(_adm(places=KEY), "p", 7) == drawn(_adm(places=KEY), "p", 7)
    assert gl.place_stream_key(S, "p", 7) == "g3:place:9950:p:7"
    assert {n for _p, n in seeds} == {PINNED}


def test_batch_1_of_two_problems_differs_when_batches_are_counted_per_problem(tmp_path):
    def second_batches(**kw):
        ledger, draw = Ledger(tmp_path / f"{len(kw)}.bin", VALUES), _source(9)
        adm = _adm(per_problem_ledger=ledger, **kw)
        for problem in ("p", "q"):
            _grow(ledger, adm, problem, draw)
        return [drawn(adm, problem, ledger.next_batch_id()) for problem in ("p", "q")]

    one, two = second_batches()
    assert one == two
    assert apart(*second_batches(places=KEY))


def test_the_per_problem_count_stays_the_same_on_two_ledgers(tmp_path):
    """G10's common draws hold with the key too: other problems' batches don't move this one's."""
    busy, fresh = Ledger(tmp_path / "a.bin", VALUES), Ledger(tmp_path / "b.bin", VALUES)
    _grow(busy, _adm(), "other", _source(9))
    one, two = (
        drawn(_adm(per_problem_ledger=at, places=KEY), "p", at.next_batch_id())
        for at in (busy, fresh)
    )
    assert one == two


def test_two_seeds_get_different_places():
    assert apart(drawn(_adm(places=KEY), "p", 0), drawn(_adm(seed=S + 1, places=KEY), "p", 0))


def test_the_key_opens_no_seed_and_no_other_name_is_taken():
    for seed in (0, 8999, 10000):
        with pytest.raises(ValueError, match="outside the allowed block"):
            _adm(seed=seed, places=KEY)
    with pytest.raises(ValueError, match="places"):
        _adm(places="text.v2")
