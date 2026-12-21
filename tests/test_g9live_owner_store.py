"""G9LIVE step 3 (DESIGN-G9-LIVE-HOME.md sections 2 and 6): `GoalStore(path, owner=True)`.

Owner mode folds once from byte zero at construction, then only the frames past a cursor
(`catch_up`), never constructing a BinLog on the cursor path. Every lake is pytest's tmp_path;
the live home is never touched. On the base head every owner-mode test is RED with
`TypeError: __init__() got an unexpected keyword argument 'owner'` unless it says otherwise.
"""

import json
import os
import struct
import sys
import threading

import pytest

from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog
from snn_data_lake.substrate.home import _T_GOAL, _log


@pytest.fixture(autouse=True)
def throwaway_home(tmp_path, monkeypatch):
    """Point NORD_HOME into the throwaway dir so no resolution can reach the live lake."""
    d = tmp_path / "throwaway_home"
    d.mkdir()
    monkeypatch.setenv("NORD_HOME", str(d))
    return d


def _row(tag, n):
    return {"kind": "sleep_bout", "tag": tag, "n": n}


def _frame(row):
    return _T_GOAL + json.dumps(row, sort_keys=True).encode("utf-8")


def _foreign_append(lake, row):
    """An out-of-band append by a second BinLog instance (the dedup=True episode key)."""
    assert _log(lake, dedup=True).append(_frame(row))


def _plant(lake, rows):
    plain = GoalStore(lake)
    for r in rows:
        plain.append_event(r)


def _fresh_events(lake, monkeypatch):
    """A from-disk fold: a plain GoalStore over a cleared BinLog cache."""
    monkeypatch.setattr(home, "_LOG_CACHE", {})
    return GoalStore(lake).events()


def test_a_foreign_row_between_two_owner_uses_is_folded_once(tmp_path):
    """RED 7. RED on base: no owner keyword. A second BinLog appends a goal row between two
    owner appends; the owner folds it once, in file order, and its own rows appear once."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    owner.append_event(_row("o", 1))
    _foreign_append(lake, _row("f", 2))
    owner.append_event(_row("o", 3))
    assert owner.events() == [_row("o", 1), _row("f", 2), _row("o", 3)]


def test_the_owner_boot_fold_holds_each_preexisting_row_once(tmp_path, monkeypatch):
    """RED 7, boot half. RED on base: no owner keyword. Owner construction folds the lake once
    (a counting spy on _fold sees exactly one call per pre-existing row: no second _replay)."""
    lake = str(tmp_path / "lake.bin")
    rows = [_row("p", i) for i in range(4)]
    _plant(lake, rows)
    calls = []
    real = GoalStore._fold

    def counting(self, row):
        calls.append(row["n"])
        return real(self, row)

    monkeypatch.setattr(GoalStore, "_fold", counting)
    owner = GoalStore(lake, owner=True)
    assert calls == [0, 1, 2, 3]
    assert owner.events() == rows
    assert calls == [0, 1, 2, 3]  # events() caught up with nothing new: no refold


def test_a_torn_frame_at_the_cursor_refuses_the_owner_doors(tmp_path, monkeypatch):
    """RED 8. RED on base: no owner mode. A short frame (length prefix claiming more bytes than
    follow) leaves the cursor and the earlier rows in place and makes append_event refuse by
    name without writing; CONTROL: truncating the torn bytes lets the next append land."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    owner.append_event(_row("o", 1))
    cursor = owner._cursor
    with open(lake, "ab") as f:
        f.write(struct.pack("<I", 500) + b"abc")
    size = os.path.getsize(lake)
    assert owner.events() == [_row("o", 1)]
    assert owner._cursor == cursor
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_TORN"):
        owner.append_event(_row("o", 2))
    assert os.path.getsize(lake) == size
    os.truncate(lake, cursor)
    owner.append_event(_row("o", 2))
    assert owner.events() == [_row("o", 1), _row("o", 2)]
    assert _fresh_events(lake, monkeypatch) == [_row("o", 1), _row("o", 2)]


def test_the_owner_store_refolds_from_a_cursor_not_from_byte_zero(tmp_path, monkeypatch):
    """THE CURSOR PIN. RED on base: no owner keyword (and no catch_up). After an out-of-band
    append the next use walks replay_located from the OLD cursor only (never start=None), zero
    BinLog constructions happen, and the own append is folded once. CONTROLS: a from-disk fold
    returns the same events; a truncation below the cursor re-folds fully from None."""
    lake = str(tmp_path / "lake.bin")
    _plant(lake, [_row("p", 0), _row("p", 1)])
    owner = GoalStore(lake, owner=True)
    old_cursor = owner._cursor
    assert old_cursor == os.path.getsize(lake)
    _foreign_append(lake, _row("f", 2))
    starts, built = [], []
    real_walk, real_init = BinLog.replay_located, BinLog.__init__

    def walk(self, start=None):
        starts.append(start)
        return real_walk(self, start)

    def init(self, *a, **k):
        built.append(a)
        return real_init(self, *a, **k)

    with monkeypatch.context() as m:
        m.setattr(BinLog, "replay_located", walk)
        m.setattr(BinLog, "__init__", init)
        assert owner.events() == [_row("p", 0), _row("p", 1), _row("f", 2)]
        owner.append_event(_row("o", 3))
    assert built == []
    assert starts[0] == old_cursor and None not in starts
    assert owner._cursor == os.path.getsize(lake) > old_cursor
    events = owner.events()
    assert [e["n"] for e in events] == [0, 1, 2, 3]
    assert events == _fresh_events(lake, monkeypatch)
    cut = owner._tail_off  # drop the last frame: the file is now shorter than the cursor
    os.truncate(lake, cut)
    with monkeypatch.context() as m:
        starts.clear()
        m.setattr(BinLog, "replay_located", walk)
        assert [e["n"] for e in owner.events()] == [0, 1, 2]
    assert starts == [None]
    assert owner._cursor == cut


def test_a_rewritten_tail_frame_of_the_same_size_is_refolded(tmp_path):
    """RED on base: no owner keyword. A same-length rewrite of the last frame fails the tail
    sha check and re-folds from zero (the cursor proof is the tail frame's hash)."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    owner.append_event({"kind": "x", "v": 1})
    with open(lake, "rb") as f:
        data = f.read()
    assert b'"v": 1' in data
    with open(lake, "wb") as f:
        f.write(data.replace(b'"v": 1', b'"v": 2'))
    assert owner.events() == [{"kind": "x", "v": 2}]


def test_an_owner_store_on_an_empty_file_sets_the_magic_cursor(tmp_path):
    """RED on base: no owner keyword. A new (magic-only) file leaves the cursor at 8, never 0,
    and the first append folds exactly one row."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    assert owner._cursor == 8 and owner.events() == []
    owner.append_event(_row("o", 1))
    assert owner.events() == [_row("o", 1)]
    assert owner._cursor == os.path.getsize(lake)


def test_no_row_is_folded_twice_across_an_owner_and_a_plain_store(tmp_path):
    """RED on base: no owner keyword. Owner and a second plain store append alternately on one
    file; the owner's events() equals a fresh plain store's, each row exactly once."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    plain = GoalStore(lake)
    for i in range(5):
        owner.append_event(_row("o", i))
        plain.append_event(_row("p", i))
    want = [r for i in range(5) for r in (_row("o", i), _row("p", i))]
    assert owner.events() == want
    assert GoalStore(lake).events() == want


def test_the_owner_append_keeps_the_json_check_and_the_kind_refusals(tmp_path):
    """RED on base: no owner keyword. Non-dict, missing kind, goal kinds and NaN are refused
    exactly as in the default mode, and nothing is written."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    size = os.path.getsize(lake)
    for bad in ("x", {}, {"kind": "create"}, {"kind": "lp"}, {"kind": "outcome"}):
        with pytest.raises(ValueError, match="append_event takes a non-goal event row"):
            owner.append_event(bad)
    with pytest.raises(ValueError):
        owner.append_event({"kind": "x", "v": float("nan")})
    assert os.path.getsize(lake) == size and owner.events() == []


def test_concurrent_owner_uses_fold_no_frame_twice(tmp_path, monkeypatch):
    """Round 2 (3a). RED without the lock (and on base: no owner keyword). Each iteration a
    foreign frame lands, then two threads call events() while a third calls append_event, all
    released by one barrier; the owner's events must equal a from-disk plain fold exactly.
    A PIN ONLY ON A FREE-THREADED CPython build (the GIL off, this project's interpreter), where
    the race is real; under a GIL it is probabilistic and skipped."""
    if getattr(sys, "_is_gil_enabled", lambda: True)():
        pytest.skip("a GIL build: the unlocked race window is too narrow for this test to pin")
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    errors = []
    rounds = 60

    def run(fn, barrier):
        try:
            barrier.wait()
            fn()
        except Exception as exc:  # collected, asserted empty below
            errors.append(exc)

    for i in range(rounds):
        _foreign_append(lake, _row("f", i))
        barrier = threading.Barrier(3)
        fns = [owner.events, owner.events, lambda i=i: owner.append_event(_row("o", i))]
        threads = [threading.Thread(target=run, args=(fn, barrier)) for fn in fns]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
    assert errors == []
    got = owner.events()
    assert len(got) == 2 * rounds
    assert got == _fresh_events(lake, monkeypatch)


def test_the_owner_goal_api_is_refused_by_name_and_goal_rows_fold_once(tmp_path):
    """Round 2 (3b). RED on base: no owner keyword. CHOICE: create, record_lp and record_outcome
    are REFUSED in owner mode (the design routes only append_event rows through the owner; a
    goal write followed by an in-memory _fold would be folded again by catch_up). Nothing is
    written. Goal rows another writer appended are folded once by the cursor."""
    lake = str(tmp_path / "lake.bin")
    plain = GoalStore(lake)
    gid = plain.create([1.0, 0.0], "ref")
    plain.record_lp(gid, 0.5)
    owner = GoalStore(lake, owner=True)
    size = os.path.getsize(lake)
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_NO_GOAL_WRITES"):
        owner.create([0.0, 1.0], "ref2")
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_NO_GOAL_WRITES"):
        owner.record_lp(gid, 0.1)
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_NO_GOAL_WRITES"):
        owner.record_outcome(gid, "ok")
    assert os.path.getsize(lake) == size
    assert owner.goals()[gid]["lp_history"] == [0.5]
    plain.record_lp(gid, 0.25)
    owner.events()  # catch_up
    assert owner.goals()[gid]["lp_history"] == [0.5, 0.25]


def _after_walk(monkeypatch, action):
    """Run `action` once, right after the next replay_located walk is exhausted (a frame that
    lands AFTER the walk, before the torn check)."""
    real_walk, fired = BinLog.replay_located, []

    def walk(self, start=None, upto=None):  # main adds upto (compose 2026-12-10)
        yield from real_walk(self, start, upto)
        if not fired:
            fired.append(True)
            action()

    monkeypatch.setattr(BinLog, "replay_located", walk)
    return fired


def test_a_complete_frame_landing_after_the_walk_is_not_torn(tmp_path, monkeypatch):
    """Round 2 (3c), case 1. RED on base: no owner keyword. A complete foreign frame appended
    right after the walk does not refuse the owner, and is folded on the next walk."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)
    fired = _after_walk(monkeypatch, lambda: _foreign_append(lake, _row("f", 1)))
    owner.append_event(_row("o", 2))
    assert fired == [True]
    assert owner.events() == [_row("f", 1), _row("o", 2)]
    assert owner.events() == _fresh_events(lake, monkeypatch)


def test_a_torn_frame_landing_after_the_walk_refuses_the_owner(tmp_path, monkeypatch):
    """Round 2 (3c), case 2. RED on base: no owner keyword. A torn frame (a crashed writer)
    appended right after the walk is caught by the fail-closed rule: the owner refuses with
    G9_OWNER_STORE_TORN and appends nothing."""
    lake = str(tmp_path / "lake.bin")
    owner = GoalStore(lake, owner=True)

    def torn():
        with open(lake, "ab") as f:
            f.write(struct.pack("<I", 500) + b"abc")

    _after_walk(monkeypatch, torn)
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_TORN"):
        owner.append_event(_row("o", 1))
    # the refusal came from catch_up's own torn check; the owner wrote nothing
    assert owner.events() == []
    with open(lake, "rb") as f:
        assert f.read()[8:] == struct.pack("<I", 500) + b"abc"


def test_the_default_mode_is_unchanged(tmp_path):
    """GREEN on base by design (control): owner=False folds in memory only, never reads past its
    own appends, keeps its refusals, and its goal API round-trips."""
    lake = str(tmp_path / "lake.bin")
    plain = GoalStore(lake)
    plain.append_event(_row("p", 1))
    _foreign_append(lake, _row("f", 2))
    assert plain.events() == [_row("p", 1)]  # no catch_up in the default mode
    assert [e["n"] for e in GoalStore(lake).events()] == [1, 2]
    gid = plain.create([1.0, 0.0], "ref")
    plain.record_lp(gid, 0.5)
    plain.record_outcome(gid, "ok")
    assert plain.goals()[gid]["lp_history"] == [0.5]
    with pytest.raises(ValueError):
        plain.append_event({"kind": "create"})
