"""P4b: a start reloads the last episodes and the one each known cue recalls, so every known place
and mood recalls the same episode as before (reviewer A's rule, 2026-12-24)."""

import collections
import itertools
import random
import types
import zlib

import numpy as np
import pytest

from snn_data_lake.faculties.affect_core import AffectCore
from snn_data_lake.faculties.vsa_reasoning import _HV_CACHE, D, bundle, draw, hv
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


def slow_reload(store, episodes, last, places=(), moods=(), valued=(), block=1024):
    """`to_reload` as it was until 2026-12-29, one code at a time: the faster scan must equal it."""
    # dicts, not sets: their order does not depend on the process
    met = (store._valstr(ep["where"]) for ep in episodes() if ep.get("where") is not None)
    places = dict.fromkeys([*places, *met])
    at_place = [{"where": p} for p in places]
    in_mood = [{"affect": m} for m in moods]
    both = [{**p, **m} for p in at_place for m in in_mood]
    cues = both + [{"who": "self", **c} for c in [{}, *at_place, *in_mood, *both]]
    cue_traces = np.empty((len(cues), D), dtype=np.float32)
    for i, cue in enumerate(cues):
        cue_traces[i] = store._trace(cue, register=False)
    best, winner = np.full(len(cues), -np.inf), [None] * len(cues)
    newest, valued = collections.deque(maxlen=last), set(valued)
    known = set(_HV_CACHE)
    rows, unread = [], 0  # rows: (position, episode, trace)

    def judge():
        if rows:
            score = cue_traces @ np.array([row[2] for row in rows], dtype=np.float32).T
            top = np.argmax(score, axis=1)  # the first of equals, as `_retrieve` ranks them
            for i in np.flatnonzero(score[np.arange(len(cues)), top] > best):
                best[i], winner[i] = score[i, top[i]], rows[top[i]][:2]
            rows.clear()
        for label in list(_HV_CACHE):  # every episode has fillers of its own: do not keep them
            if label not in known:
                _HV_CACHE.pop(label, None)

    for at, ep in enumerate(episodes()):
        try:
            for slot in ep:
                store._ensure_slot(slot)
            valued.discard(store._episode_key(ep))
            trace = store._trace(ep, register=False)
        except Exception:
            trace = None
        if trace is None:  # `encode` refuses it too
            unread += 1
            continue
        newest.append((at, ep))
        rows.append((at, ep, trace))
        if len(rows) == block:
            judge()
    judge()
    back = dict([*newest, *filter(None, winner)])
    return [back[at] for at in sorted(back)], valued, unread


def _old_bundle(vecs):
    out = []
    for col in zip(*vecs, strict=True):
        up = sum(1 for s in col if s == 1)
        out.append(1 if up * 2 >= len(col) else -1)
    return out


@pytest.mark.parametrize("block", [1, 7, 50, 1024])
def test_the_faster_scan_picks_what_the_slow_one_did(block):
    """Reviewers A and B, 2026-12-29: the same episodes in the same order, the same lost values, the
    same count of unreadable ones."""
    eps = _life(300)
    for at in (6, 7, 49, 50, 51, 299):  # ties on both sides of a block's edge
        eps[at] = dict(eps[at % 5])
    eps[20] = {"who": "self", "where": "1"}  # two parts: a tie in half of the lines
    eps[21] = {"what": "HOLD"}
    eps[22] = dict(eps[22], extra="x")  # six
    eps[23] = dict(eps[23], affect=None)  # four
    eps[24] = dict(eps[24], where=["a", 1], what=3)
    eps[30], eps[31] = {}, {"who": None}  # nothing to store
    eps[32] = dict(eps[32], what="\u00e9")
    eps[33] = dict(eps[33], where="only the lake knows")
    keys = {_store([eps[40]])._episodes[0]["key"], 123}
    args = lambda: iter(eps), 16, ["None", "new"], ["calm", "joy", "fear", "sad"], keys, block
    got, want = (f(EpisodicRecall(seed=0), *args) for f in (EpisodicRecall.to_reload, slow_reload))
    assert got == want and got[1:] == ({123}, 3) and len(got[0]) > 40


def test_a_bundle_is_the_old_one_for_any_number_of_parts():
    """The wake tick bundles too, so the same list of the same ints."""
    for n in range(1, 13):
        parts = [hv(f"part {n} {i}") for i in range(n)]
        got = bundle(parts)
        assert got == _old_bundle(parts) and {type(x) for x in got} == {int}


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
