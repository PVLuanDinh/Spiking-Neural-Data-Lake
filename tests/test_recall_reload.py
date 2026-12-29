"""P4b: a start reloads the last episodes and the one each known cue recalls, so every known place
and mood recalls the same episode as before (reviewer A's rule, 2026-12-24)."""

import itertools
import random
import types
import zlib

import numpy as np
import pytest

from snn_data_lake.faculties.affect_core import AffectCore
from snn_data_lake.faculties.vsa_reasoning import _HV_CACHE, D, draw, hv
from snn_data_lake.substrate.episodic_recall import EpisodicRecall

PLACES, MOODS = [str(i) for i in range(12)], ["calm", "joy", "fear"]


def _life(n, seed=0):
    rng = np.random.default_rng(seed)
    acts = ["HOLD", "ENGAGE", "REACH", "WAVE"]
    return [
        {
            "who": "self",
            "what": acts[rng.integers(4)],
            "where": PLACES[min(11, int(rng.integers(1, 3 + i // 8)))],
            "when": str(5 * i),
            "affect": MOODS[rng.integers(3) if i % 3 else 0],
        }
        for i in range(n)
    ]


def _cues(eps, new_places=()):
    """The wake tick's cues and chat's, for every place and for all moods, felt so far or not."""
    places = {EpisodicRecall._valstr(e["where"]) for e in eps} | {"None", *new_places}
    moods = {*AffectCore().emotions, "sad"}
    pairs = [{"where": p, "affect": m} for p, m in itertools.product(places, moods)]
    chat = [{}, *({"where": p} for p in places), *({"affect": m} for m in moods), *pairs]
    return pairs + [{"who": "self", **c} for c in chat]


def _store(eps):
    r = EpisodicRecall(seed=0)
    for e in eps:
        r.encode(e)
    return r


def _start(monkeypatch, eps, value=None, capacity=16):
    """A brain's two stores as a start fills them from a lake holding `eps`."""
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.substrate import home

    lake = [dict(e, session="1") for e in eps]
    monkeypatch.setattr(home, "iter_episodes", lambda: iter(lake))
    monkeypatch.setattr(home, "load_episodes", lambda limit: lake[-limit:])
    b = types.SimpleNamespace(slept=[], notes=[])
    b._episode_consolidator = types.SimpleNamespace(
        capacity=capacity, encode=lambda c: c, store=lambda code, ep: b.slept.append(ep)
    )
    b._episodic, b._affect_core = EpisodicRecall(seed=0), AffectCore()
    b._grid_place = types.SimpleNamespace(_places={"new": None})
    b._recall_value, b._add_restore_note = value or {}, b.notes.append
    Brain._restore_episodes(b)
    Brain._restore_recall(b)
    return b


def _same(a, b, cues):
    return sum(a.complete(c)["key"] == b.complete(c)["key"] for c in cues)


@pytest.mark.parametrize("n", [5, 16, 300])
def test_every_known_cue_recalls_the_same_after_a_start(monkeypatch, n):
    eps = _life(n)
    # a tie: the first episode again, but for its time, which no cue names
    eps = eps[: n // 2] + [dict(eps[0], when="9999")] + eps[n // 2 :]
    # a slot of its own, and a place that is not a word
    eps[1] = dict(eps[1], where=["a", 1], extra="x")
    eps[0] = dict(eps[0], extra="y", mode="z")
    full, cues = _store(eps), _cues(eps, ["new"])
    b = _start(monkeypatch, eps)
    for c in cues:
        was, now = full.complete(c), b._episodic.complete(c)
        assert (was["key"], was["confidence"]) == (now["key"], now["confidence"]), c
    assert len(b._episodic) <= 16 + len(cues) and len(b._episodic) <= len(eps)
    assert b.slept == b._episode_window and len(b.slept) == min(16, len(eps)), "the sleep store"
    assert b.notes == []
    # and as the life goes on, with a mood never felt before the start
    for i in range(200):
        ep = dict(eps[i % len(eps)], when=f"later{i}", affect=["boredom", "anger"][i % 2])
        full.encode(ep), b._episodic.encode(ep)
    assert _same(full, b._episodic, cues) == len(cues)


def test_the_last_ones_alone_do_not_keep_the_recall():
    eps = _life(300)
    cues = _cues(eps)
    assert _same(_store(eps), _store(eps[-16:]), cues) < len(cues) // 2


def test_the_scan_gives_the_same_in_any_block_and_keeps_no_codes():
    eps, full = _life(300), EpisodicRecall(seed=0)
    args = lambda: iter(eps), 16, [], ["calm", "joy"]
    whole, *_ = full.to_reload(*args)
    before = len(_HV_CACHE)
    eps = [dict(e, when="x" + e["when"]) for e in eps]
    full.to_reload(*args)
    assert len(_HV_CACHE) == before, "the scan keeps a code for every episode of the lake"
    eps = _life(300)
    assert whole == full.to_reload(*args, block=7)[0] == [e for e in eps if e in whole]


def test_a_code_is_the_one_drawn_a_choice_at_a_time():
    """Every code in every kept brain was drawn this way."""
    for label in ["", "ROLE|who", *(f"FILLER|when|{i}" for i in range(300))]:
        rng = random.Random(zlib.crc32(label.encode()))
        _HV_CACHE.pop((label, D), None)
        assert hv(label) == [rng.choice((-1, 1)) for _ in range(D)] == draw(label).tolist()


def test_an_episode_that_cannot_be_read_and_a_value_without_one_are_counted(monkeypatch):
    eps = _life(20)
    bad = dict(eps[0], what="\u00e9")  # the store takes ascii only
    key = _store(eps[:1])._episodes[0]["key"]
    value = {(key, "ENGAGE"): 0.5, (123, "ENGAGE"): 0.5}
    b = _start(monkeypatch, [bad, *eps, bad], value)
    assert b.notes == [
        "recalled episodes with a value that the lake lacks: 1",
        "episodes the recall store could not read: 2",
    ]
    assert _same(_store(eps), b._episodic, _cues(eps)) == len(_cues(eps))


def test_a_scan_that_fails_leaves_the_last_ones(monkeypatch):
    monkeypatch.setattr(EpisodicRecall, "to_reload", lambda *a: 1 / 0)
    b = _start(monkeypatch, _life(40))
    assert len(b._episodic) == 16 and "the last episodes only (ZeroDivisionError" in b.notes[0]
