"""specs/022 T102 (R1) P3 -- the successor's reader and episode index (2.11 P3, S1-S9).

Each test is one registered check with its constructed red. Brain-free; files live in tmp_path.
"""

import hashlib
import inspect
import struct
from pathlib import Path

import pytest

from snn_data_lake.substrate.binlog import BinLog

MAGIC = b"SNDLBIN1"
PAYLOADS = [b"alpha", b"bb", b"c" * 300, b"dd", b"\x00\x01\x02"]


def _log(tmp_path, payloads=PAYLOADS):
    path = str(tmp_path / "lake.bin")
    log = BinLog(path, dedup=False)
    for p in payloads:
        log.append(p)
    return log, path


def _frame_offsets(payloads):
    """INDEPENDENT of the reader under test: summed frame lengths (8 magic + 4 + len each)."""
    out, pos = [], len(MAGIC)
    for p in payloads:
        out.append(pos)
        pos += 4 + len(p)
    return out


def _offsets_agree(located, payloads):
    return [off for off, _p in located] == _frame_offsets(payloads) and [
        p for _o, p in located
    ] == list(payloads)


def test_s1_replay_located_offsets_are_frame_starts_and_read_at_returns_the_payload(tmp_path):
    log, path = _log(tmp_path)
    located = list(log.replay_located())
    assert _offsets_agree(located, PAYLOADS)
    for off, payload in located:
        assert log.read_at(off) == payload
    # the red: an offset taken at the PAYLOAD (frame + 4) instead of the frame fails the same check
    wrong = [(off + 4, p) for off, p in located]
    assert not _offsets_agree(wrong, PAYLOADS)
    # `start` resumes at a frame boundary: the records after the watermark, offsets unchanged
    tail = list(log.replay_located(start=_frame_offsets(PAYLOADS)[3]))
    assert _offsets_agree(tail, PAYLOADS[3:]) is False  # offsets continue from the middle...
    assert [p for _o, p in tail] == PAYLOADS[3:]
    assert [o for o, _p in tail] == _frame_offsets(PAYLOADS)[3:]  # ...and are the SAME offsets


def test_s1_read_at_refuses_a_non_frame_offset_and_a_torn_frame(tmp_path):
    log, path = _log(tmp_path)
    with pytest.raises(ValueError):
        log.read_at(0)  # inside the magic
    with open(path, "r+b") as f:  # tear the last frame: keep its head, cut its payload
        f.truncate(_frame_offsets(PAYLOADS)[-1] + 4 + 1)
    assert log.read_at(_frame_offsets(PAYLOADS)[-1]) is None
    assert [p for _o, p in log.replay_located()] == PAYLOADS[:-1]


def _parse(path):
    """INDEPENDENT reference parse of the file bytes (no BinLog): what replay() must yield."""
    data = open(path, "rb").read()
    out, pos = [], len(MAGIC)
    while pos + 4 <= len(data):
        (n,) = struct.unpack_from("<I", data, pos)
        if n == 0 or pos + 4 + n > len(data):
            break
        out.append(data[pos + 4 : pos + 4 + n])
        pos += 4 + n
    return out


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _contract_ok(replay, path):
    """S2's contract: the reference records, in order, with NO write (bytes identical after)."""
    before = _sha(path)
    got = list(replay())
    return got == _parse(path) and _sha(path) == before


def _fixtures(tmp_path):
    """clean; torn tail (partial payload); zero length prefix mid-file; torn head (2 bytes)."""
    paths = {}
    for name in ("clean", "torn", "zero", "head"):
        d = tmp_path / name
        d.mkdir()
        log, path = _log(d)
        paths[name] = path
        with open(path, "r+b") as f:
            if name == "torn":
                f.truncate(_frame_offsets(PAYLOADS)[-1] + 4 + 1)
            elif name == "zero":
                f.seek(_frame_offsets(PAYLOADS)[2])
                f.write(b"\x00\x00\x00\x00")
            elif name == "head":
                f.truncate(_frame_offsets(PAYLOADS)[-1] + 2)
    return paths


def test_s2_replay_keeps_its_contract_after_delegating_to_the_located_reader(tmp_path):
    paths = _fixtures(tmp_path)
    for name, path in paths.items():
        log = BinLog.__new__(BinLog)  # replay() reads only the file: no constructor, so no repair
        log.path = path
        assert inspect.isgeneratorfunction(BinLog.replay)
        assert _contract_ok(log.replay, path), name
    assert len(_parse(paths["torn"])) == 4 and len(_parse(paths["zero"])) == 2


def test_s2_the_contract_check_rejects_a_dropping_a_continuing_and_a_truncating_reader(tmp_path):
    paths = _fixtures(tmp_path)
    clean, torn = paths["clean"], paths["torn"]

    def dropping():  # drops one record: the digest-moving red
        yield from _parse(clean)[:-1]

    def continuing():  # reads past the torn frame: returns a record the reference refuses
        yield from _parse(torn) + [b"ghost"]

    def truncating():  # repairs the torn tail by truncating the file (a write)
        with open(torn, "r+b") as f:
            f.truncate(_frame_offsets(PAYLOADS)[-1])
        yield from _parse(torn)

    assert not _contract_ok(dropping, clean)
    assert not _contract_ok(continuing, torn)
    assert not _contract_ok(truncating, torn)


def test_lake_index_range_reads_meta_and_clear(tmp_path):
    # P3 (b): the additive range read the posting rows need (key = token hash + frame offset)
    from snn_data_lake.substrate.lake_index import LakeIndex

    idx = LakeIndex(tmp_path / "i.db")
    rows = [(256, f"aa:{o:016x}", "lake", o) for o in (40, 8, 120)] + [
        (256, "ab:" + "0" * 16, "lake", 7)
    ]
    rows += [(1, "aa:" + "0" * 16, "seg", 99)]  # another tag with a colliding key prefix
    idx.put_batch(rows, watermark=200, meta={"anchor": "x"})
    assert [s for _k, s in idx.iter_range(256, "aa:", "aa;")] == [8, 40, 120]  # key order = offset
    assert list(idx.iter_range(256, "aa:", "aa;")) == [(f"aa:{o:016x}", o) for o in (8, 40, 120)]
    assert [s for _k, s in idx.iter_range(256, "aa:", "aa;", reverse=True)] == [120, 40, 8]
    assert idx.count_range(256, "aa:", "aa;") == 3 and idx.count_range(256, "zz:", "zz;") == 0
    assert idx.meta("anchor") == "x" and idx.meta("nope") is None and idx.applied_watermark() == 200
    d = idx.logical_dump_digest()
    idx.put_batch([], meta={"anchor": "y"})  # the anchor is part of the logical state
    assert idx.logical_dump_digest() != d
    idx.clear(256, [])
    assert idx.meta("anchor") == "y"  # rows only: meta belongs to whoever wrote it
    idx.clear(999, ["anchor"])  # a tag with no rows: only the named meta key goes
    assert idx.meta("anchor") is None and idx.applied_watermark() == 200
    assert idx.count_range(256, "", "￿") == 0 and idx.get(1, "aa:" + "0" * 16) == ("seg", 99)


def test_lake_index_keeps_one_range_api_and_one_delete_api():
    # Codex P3 lens 2 MINOR (P2): delete_tag, delete_meta, range_seqs and range_rows duplicated what
    # clear and iter_range do, and only tests called them. One mechanism each.
    from snn_data_lake.substrate.lake_index import LakeIndex

    for gone in ("delete_tag", "delete_meta", "range_seqs", "range_rows"):
        assert not hasattr(LakeIndex, gone), gone
    for kept in ("clear", "iter_range", "count_range", "data_version"):
        assert callable(getattr(LakeIndex, kept)), kept


# ---- the episode index (S3, S4, S9) -----------------------------------------------------------
def _eps(n=60):
    acts = ["rest", "reach", "grasp", "look"]
    return [
        {"who": "self", "what": acts[i % 4], "where": f"p{i % 3}", "when": str(i), "affect": "calm"}
        for i in range(n)
    ]


def _lake(tmp_path, eps):
    from snn_data_lake.substrate import home as H

    path = str(tmp_path / "brain_lake.bin")
    for e in eps:
        assert H.save_episode(e, path=path)
    return H._log(path), path


def _scan(path, cue):
    """The incumbent deep tier's answer: newest-first exact sub-cue over the whole lake."""
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.lake_recall import is_subcue

    return next((e for e in reversed(H.load_episodes(path)) if is_subcue(cue, e)), None)


def _ei(tmp_path, log):
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    return EpisodeIndex(log, tmp_path / "idx.db")


CUES = [
    {"when": "5"},  # unique
    {"what": "rest", "where": "p1"},  # ambiguous: newest wins
    {"who": "self"},  # matches everything: newest
    {"what": "rest", "when": "7"},  # present tokens, no common record
    {"when": "5", "affect": "None"},  # the None trap: the slot exists with another value
    {"what": "novel"},  # absent token
]


def test_the_successor_returns_exactly_the_deep_scan_answer(tmp_path):
    log, path = _lake(tmp_path, _eps())
    ix = _ei(tmp_path, log)
    for cue in CUES:
        got = ix.recall(cue)
        want = _scan(path, cue)
        assert (got["episode"] or None) == want, cue
        assert got["source"] == ("lake" if want else "miss")
    assert ix.recall({})["source"] == "miss" and ix.recall({"session": "1"})["source"] == "miss"


def test_s3_tail_fold_finds_a_record_appended_after_the_first_sync(tmp_path):
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    log, path = _lake(tmp_path, _eps(20))
    ix = _ei(tmp_path, log)
    assert ix.recall({"when": "5"})["source"] == "lake"
    newest = {"who": "owner", "what": "wave", "where": "px", "when": "u9", "affect": "joy"}
    assert H.save_episode(newest, path=path)
    assert ix.recall({"when": "u9"})["episode"] == newest  # folded from the watermark

    class NoFold(EpisodeIndex):  # the red: the tail fold disabled after the first sync
        def sync(self):
            return 0

    frozen = NoFold(log, tmp_path / "frozen.db")
    assert frozen.recall({"when": "u9"})["source"] == "miss"  # loses the newest nonresident record


def test_s4_a_planted_wrong_offset_row_can_never_become_a_false_answer(tmp_path):
    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(20))
    ix = _ei(tmp_path, log)
    ix.sync()
    offs = [o for o, _p in log.replay_located()]
    # plant: the token row of when=3 now also points at record 9's frame
    tok = E._tok("when", "3")
    ix.idx.put_batch([(E.TAG, E._key(tok, offs[9], E._chk(log.read_at(offs[9]))), "lake", offs[9])])
    got = ix.recall({"when": "3"})
    assert got["episode"]["when"] == "3"  # verification rejected record 9 and found the real one

    class Unverified(E.EpisodeIndex):  # the red: candidates returned unverified
        def recall(self, cue):
            self.sync()
            tok = E._tok("when", cue["when"])
            top = next(s for _k, s in self.idx.iter_range(E.TAG, *E._bounds(tok), reverse=True))
            return {"episode": E.decode(self.log.read_at(top)), "confidence": 1.0, "source": "lake"}

    bad = Unverified(log, tmp_path / "bad.db")
    bad.sync()
    bad.idx.put_batch(
        [(E.TAG, E._key(tok, offs[9], E._chk(log.read_at(offs[9]))), "lake", offs[9])]
    )
    assert bad.recall({"when": "3"})["episode"]["when"] == "9"  # FALSE: the check the real one has


def _ep_payload(ep):
    from snn_data_lake.substrate import home as H
    from snn_data_lake.substrate.binlog import pack_episode

    return H._T_EPISODE + pack_episode(ep)


def test_b1_a_row_pointing_into_a_foreign_record_refuses_never_answers(tmp_path):
    # Codex P3 lens 1 B1 (BLOCKER): a ghost episode framed inside a non-episode record's payload,
    # with one posting redirected (key AND seq) to it, was answered at confidence 1.0 although the
    # framing scan never yields it. The row's frame check no longer matches the bytes: it refuses.
    from snn_data_lake.substrate import episode_index as E

    eps = _eps(4)
    ghost = {"who": "self", "what": "GHOST", "where": "px", "when": "g", "affect": "calm"}
    gp = _ep_payload(ghost)
    filler = b"~" + b"\x00" * 7 + struct.pack("<I", len(gp)) + gp
    log, path = _lake(tmp_path, [])
    for e in eps:
        log.append(_ep_payload(e))
    log.append(filler)
    locs = [o for o, _p in log.replay_located()]
    ghost_off = locs[-1] + 4 + 8
    ix = _ei(tmp_path, log)
    ix.sync()
    tok = E._tok("who", "self")
    victim = next(  # the oldest genuine posting of who=self
        k
        for k, _s in ix.idx.iter_range(E.TAG, *E._bounds(tok))
        if int(k.split(":")[1], 16) == locs[0]
    )
    with ix.idx._db:
        ix.idx._db.execute("DELETE FROM records WHERE tag = ? AND key = ?", (E.TAG, victim))
        ix.idx._db.execute(
            "INSERT INTO records (tag, key, container, seq) VALUES (?, ?, 'lake', ?)",
            (E.TAG, victim.split(":")[0] + f":{ghost_off:016x}:" + victim.split(":")[2], ghost_off),
        )
    with pytest.raises(E.IndexCorrupt):  # the verified instance: only the frame check is left
        ix._recall({"who": "self"})
    got = ix.recall({"who": "self"})  # recall heals once from the lake: the genuine newest episode
    assert got["episode"] == _scan(path, {"who": "self"}) and "GHOST" not in str(got), got


def test_b1_a_row_redirected_to_another_genuine_frame_refuses(tmp_path):
    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(6))
    ix = _ei(tmp_path, log)
    ix.sync()
    locs = [o for o, _p in log.replay_located()]
    tok = E._tok(
        "what", "rest"
    )  # rest at i = 0 and 4; point the newest (i = 4) posting at record 5's frame
    victim = next(
        k
        for k, _s in ix.idx.iter_range(E.TAG, *E._bounds(tok))
        if int(k.split(":")[1], 16) == locs[4]
    )
    with ix.idx._db:
        ix.idx._db.execute("DELETE FROM records WHERE tag = ? AND key = ?", (E.TAG, victim))
        ix.idx._db.execute(
            "INSERT INTO records (tag, key, container, seq) VALUES (?, ?, 'lake', ?)",
            (E.TAG, f"{tok}:{locs[5]:016x}:" + victim.split(":")[2], locs[5]),
        )
    with pytest.raises(
        E.IndexCorrupt
    ):  # record 5 is not 'rest' and its bytes are not the frame indexed
        ix._recall({"what": "rest"})
    got = ix.recall({"what": "rest"})
    assert got["episode"] == _scan(path, {"what": "rest"}) and got["source"] == "lake"


def test_b1_an_index_of_another_row_format_is_rebuilt_not_trusted(tmp_path):
    import sqlite3

    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(8))
    ix = _ei(tmp_path, log)
    ix.sync()
    ix.close()
    db = sqlite3.connect(str(tmp_path / "idx.db"))
    with db:  # an index written by the previous row format: no ep_fmt marker
        db.execute("DELETE FROM meta WHERE k = 'ep_fmt'")
        db.execute("UPDATE records SET key = substr(key, 1, 33) WHERE tag = 256")
    db.close()
    ix = E.EpisodeIndex(log, tmp_path / "idx.db")
    got = ix.recall({"when": "5"})
    assert got["source"] == "lake" and got["episode"]["when"] == "5"
    assert ix.idx.meta("ep_fmt") == E.FMT


def test_m3_a_row_preserving_corruption_is_caught_by_the_digest_not_the_count(tmp_path):
    # Codex P3 lens 1 M3: one flipped character of a token key keeps the row count, so the count
    # check passed and a present unique cue answered MISS. The digest over the rows catches it and
    # the index rebuilds from the lake; a count-only variant (the red) misses the same corruption.
    import sqlite3

    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(12))
    ix = _ei(tmp_path, log)
    ix.sync()
    ix.close()
    db = sqlite3.connect(str(tmp_path / "idx.db"))
    victim = db.execute(  # the newest 'reach' posting: the one a query reads first
        "SELECT key FROM records WHERE tag = ? AND key LIKE ? ORDER BY key DESC LIMIT 1",
        (E.TAG, E._tok("what", "reach") + ":%"),
    ).fetchone()[0]
    flipped = ("0" if victim[0] != "0" else "1") + victim[1:]
    with db:
        db.execute("UPDATE records SET key = ? WHERE tag = ? AND key = ?", (flipped, E.TAG, victim))
    n = db.execute("SELECT COUNT(*) FROM records WHERE tag = ?", (E.TAG,)).fetchone()[0]
    assert n == int(
        sqlite3.connect(str(tmp_path / "idx.db"))
        .execute("SELECT v FROM meta WHERE k = 'ep_rows'")
        .fetchone()[0]
    )  # the count is unchanged: the old check was blind here
    db.close()

    class CountOnly(E.EpisodeIndex):  # the red: the previous row check
        def _rows_ok(self):
            return self.idx.count_range(E.TAG, "", "￿") == int(self.idx.meta("ep_rows") or -1)

    cue = {"what": "reach"}
    want = _scan(path, cue)
    assert CountOnly(log, tmp_path / "idx.db").recall(cue)["episode"] != want  # hidden record
    got = E.EpisodeIndex(log, tmp_path / "idx.db").recall(cue)
    assert got["episode"] == want and got["source"] == "lake"  # rebuilt, then answered


def test_m7_rows_deleted_after_the_first_verification_are_not_trusted_from_the_cache(tmp_path):
    # Codex P3 lens 1 M7: the row check ran once per process; deleting a record's posting rows
    # afterwards (another connection to the index file) hid it until restart. Another connection's
    # commit voids the cached verdict; the rows are verified again, the index rebuilds, the answer
    # is the lake's. The red is the previous behaviour: the cache never voided.
    import sqlite3

    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(12))
    cue = {"what": "reach"}
    want = _scan(path, cue)
    ix = _ei(tmp_path, log)
    assert ix.recall(cue)["episode"] == want  # verified once; the verdict is cached
    other = sqlite3.connect(str(tmp_path / "idx.db"))
    with other:
        other.execute(
            "DELETE FROM records WHERE tag = ? AND key LIKE ?",
            (E.TAG, E._tok("what", "reach") + ":%"),
        )
    other.close()

    class Cached(E.EpisodeIndex):  # the red: the cached verdict is never voided
        def _guard_cache(self):
            pass

    stale = Cached(log, tmp_path / "idx2.db")
    stale.sync()
    other = sqlite3.connect(str(tmp_path / "idx2.db"))
    with other:
        other.execute(
            "DELETE FROM records WHERE tag = ? AND key LIKE ?",
            (E.TAG, E._tok("what", "reach") + ":%"),
        )
    other.close()
    assert stale.recall(cue)["episode"] != want  # a hidden record: what the guard closes
    got = ix.recall(cue)
    assert got["episode"] == want and got["source"] == "lake"
    # and our own folds do not void it: a late append is folded without a second full verification
    passes = []
    real = ix._rows_ok
    ix._rows_ok = lambda: (passes.append(1), real())[1]
    from snn_data_lake.substrate import home as H

    late = {"who": "owner", "what": "wave", "where": "px", "when": "u9", "affect": "joy"}
    assert H.save_episode(late, path=path)
    assert ix.recall({"when": "u9"})["episode"] == late and passes == []


def test_b2_a_compaction_that_keeps_the_last_frame_in_place_rebuilds_by_file_identity(tmp_path):
    # Codex P3 lens 1 B2 (BLOCKER): [F20, A, F20, Z] rewritten as [A, Fn, Z] moves A but leaves Z,
    # the last folded frame, at its offset with its bytes: the anchor passed, A's cue was lost.
    # BinLog.rewrite replaces the file, so the lake's identity changes and the index rebuilds.
    from snn_data_lake.substrate import episode_index as E

    def filler(n, k=1):  # distinct bytes per k: the log dedups identical payloads
        return b"~" + bytes([k]) * (n - 1)

    a = {"who": "self", "what": "AAA", "where": "p", "when": "uniqueA", "affect": "calm"}
    z = {"who": "self", "what": "ZZZ", "where": "p", "when": "uniqueZ", "affect": "calm"}
    log, path = _lake(tmp_path, [])
    for pl in (filler(20, 1), _ep_payload(a), filler(20, 2), _ep_payload(z)):
        log.append(pl)
    z_off = [o for o, _p in log.replay_located()][-1]
    ix = _ei(tmp_path, log)
    cue = {"when": "uniqueA"}
    assert ix.recall(cue)["episode"] == a and ix.recall({"when": "uniqueZ"})["episode"] == z
    ix.close()
    pad = (
        z_off - 8 - (4 + len(_ep_payload(a))) - 4
    )  # the second filler's size that keeps Z in place
    log.rewrite([_ep_payload(a), filler(pad, 3), _ep_payload(z)])
    assert [o for o, _p in log.replay_located()][-1] == z_off  # the construction holds: Z unmoved
    fresh = E.EpisodeIndex(log, tmp_path / "idx.db")
    assert fresh._anchor_ok() is False  # the identity (not a later heal) flags the compaction
    got = fresh.recall(cue)
    assert got["episode"] == a and got["source"] == "lake"  # rebuilt by identity, then answered

    class NoIdentity(E.EpisodeIndex):  # the red: the last-frame anchor alone
        def _lake_id(self):
            return "1:1"

    log.rewrite(
        [filler(20, 1), _ep_payload(a), filler(20, 2), _ep_payload(z)]
    )  # back to the first layout
    stale = NoIdentity(log, tmp_path / "id2.db")
    stale.sync()
    log.rewrite([_ep_payload(a), filler(pad, 3), _ep_payload(z)])
    assert stale._anchor_ok() is True  # the red: the last-frame anchor alone is blind to it


def test_s7_recall_walks_the_posting_list_lazily_and_closes_its_cursor(tmp_path, monkeypatch):
    # Codex safety lens S7: candidates were fetched as a whole list before verification, so a common
    # token (who=self on every episode) loaded every posting; the newest verified row suffices.
    from snn_data_lake.substrate.lake_index import LakeIndex

    log, path = _lake(tmp_path, _eps(300))
    ix = _ei(tmp_path, log)
    ix.sync()
    pulled, closed = [], []
    real = LakeIndex.iter_range

    def counting(self, *a, **k):
        gen = real(self, *a, **k)
        try:
            for row in gen:
                pulled.append(row)
                yield row
        finally:
            closed.append(1)
            gen.close()

    monkeypatch.setattr(LakeIndex, "iter_range", counting)
    got = ix.recall({"who": "self"})
    assert got["episode"] == _scan(path, {"who": "self"}) and got["source"] == "lake"
    assert len(pulled) == 1 and closed == [1]  # one row fetched of 300; the cursor closed


def test_s8_a_reset_that_fails_midway_leaves_a_state_the_next_call_repairs(tmp_path, monkeypatch):
    # Codex safety lens S8: rebuild() deleted the rows, then the metadata delete raised; _checked
    # stayed True, so the retry trusted an empty index under its old watermark: MISS for a
    # present episode.
    import sqlite3

    log, path = _lake(tmp_path, _eps(12))
    cue = {"when": "5"}
    want = _scan(path, cue)
    for shape in ("atomic", "rows-then-fail"):
        ix = EpisodeIndex_at(tmp_path, log, shape)
        assert ix.recall(cue)["episode"] == want  # warm: verified once, _checked True
        real = ix.idx.clear

        def failing(tag, keys, real=real, ix=ix, shape=shape):
            if shape == "rows-then-fail":  # the old two-step shape: the rows go, the markers stay
                real(tag, [])
            raise sqlite3.OperationalError("disk I/O error")

        monkeypatch.setattr(ix.idx, "clear", failing)
        with pytest.raises(sqlite3.OperationalError):
            ix.rebuild()
        assert ix._checked is False  # the cached verdict is void before anything is touched
        monkeypatch.setattr(ix.idx, "clear", real)
        got = ix.recall(cue)
        assert got["episode"] == want and got["source"] == "lake", shape


def EpisodeIndex_at(tmp_path, log, name):  # noqa: N802 - a tiny factory with its own index file
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    return EpisodeIndex(log, tmp_path / f"{name}.db")


def test_s9_a_self_consistent_wrong_pointer_heals_once_from_the_lake_and_never_touches_it(
    tmp_path, monkeypatch
):
    # Codex safety lens S9: a posting whose key offset and seq name another valid frame passes the
    # count and the anchor; verification rejected the candidate and recall answered MISS. The index
    # now rebuilds ONCE from the lake and answers; a second corruption refuses. Only the index is
    # rebuilt: the lake file is byte-identical and no lake writer is called.
    from snn_data_lake.substrate import binlog as B
    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(12))
    ix = _ei(tmp_path, log)
    ix.sync()
    locs = [o for o, _p in log.replay_located()]
    tok = E._tok("when", "1")
    victim = next(k for k, _s in ix.idx.iter_range(E.TAG, *E._bounds(tok)))
    moved = f"{victim.split(':')[0]}:{locs[2]:016x}:{victim.split(':')[2]}"
    with ix.idx._db:
        ix.idx._db.execute("DELETE FROM records WHERE tag = ? AND key = ?", (E.TAG, victim))
        ix.idx._db.execute(
            "INSERT INTO records (tag, key, container, seq) VALUES (?, ?, 'lake', ?)",
            (E.TAG, moved, locs[2]),
        )
    before = (Path(path).read_bytes(), Path(path).stat().st_mtime_ns)
    for writer in ("append", "extend", "rewrite"):
        monkeypatch.setattr(
            B.BinLog, writer, lambda *a, **k: (_ for _ in ()).throw(AssertionError("lake write"))
        )
    got = ix.recall({"when": "1"})
    assert got["source"] == "lake" and got["episode"]["when"] == "1", got
    assert (Path(path).read_bytes(), Path(path).stat().st_mtime_ns) == before  # the lake: untouched

    healed = []
    real = ix.rebuild
    monkeypatch.setattr(ix, "rebuild", lambda: (healed.append(1), real())[1])
    monkeypatch.setattr(
        ix,
        "_recall",
        lambda cue: (_ for _ in ()).throw(E.IndexCorrupt("the lake itself disagrees")),
    )
    refused = ix.recall(
        {"when": "1"}
    )  # a corruption a rebuild does not cure refuses, after ONE heal
    assert refused["source"] == "refused" and "disagrees" in refused["reason"] and healed == [1]


def test_p3_a_watermark_that_disagrees_with_its_anchor_rebuilds_instead_of_hiding_appends(tmp_path):
    # Codex P3 lens 2 MAJOR: the anchor validated the previous frame but not that the watermark was
    # that frame's end, so progress corrupted to the new lake end hid every record appended since.
    import sqlite3

    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate import home as H

    log, path = _lake(tmp_path, _eps(6))
    ix = _ei(tmp_path, log)
    ix.sync()
    ix.close()
    late = {"who": "owner", "what": "wave", "where": "px", "when": "u9", "affect": "joy"}
    assert H.save_episode(late, path=path)
    size = Path(path).stat().st_size
    db = sqlite3.connect(str(tmp_path / "idx.db"))
    with db:
        db.execute("UPDATE meta SET v = ? WHERE k = 'ep_watermark'", (str(size),))
    db.close()

    class NoWatermarkCheck(E.EpisodeIndex):  # the red: the previous anchor check
        def _anchor_ok(self):
            off, sha = self.idx.meta("ep_anchor_off"), self.idx.meta("ep_anchor_sha")
            payload = self.log.read_at(int(off))
            return hashlib.sha256(payload).hexdigest() == sha

    cue = {"when": "u9"}
    assert NoWatermarkCheck(log, tmp_path / "idx.db").recall(cue)["source"] == "miss"  # hidden
    fresh = E.EpisodeIndex(log, tmp_path / "idx.db")
    assert fresh._anchor_ok() is False
    got = fresh.recall(cue)
    assert got["episode"] == late and got["source"] == "lake"


def test_p3_the_successor_is_registered_in_a_selfcheck_tier():
    # Codex P3 lens 2 BLOCKER: substrate.episode_index was governed (REGIONS) but in no tier of
    # run_selfchecks, so the runner's registration assertion failed at import (the red).
    import importlib

    runner = importlib.import_module("run_selfchecks")
    assert "substrate.episode_index" in runner.CORE
    assert "episode_index" in importlib.import_module("snn_data_lake").REGIONS["substrate"]


def test_s9_the_builder_constructs_no_second_binlog(tmp_path, monkeypatch):
    from snn_data_lake.substrate import binlog as B

    log, path = _lake(tmp_path, _eps(10))
    built = []
    real = B.BinLog.__init__

    def counting(self, *a, **k):
        built.append(a)
        real(self, *a, **k)

    monkeypatch.setattr(B.BinLog, "__init__", counting)
    ix = _ei(tmp_path, log)
    ix.sync()
    ix.recall({"when": "3"})
    assert built == []  # reads through the instance it was handed
    B.BinLog(path)  # the red: a builder constructing BinLog(path) is caught by the same wrap
    assert len(built) == 1


def test_learner_events_advance_the_watermark_but_are_never_indexed(tmp_path):
    from snn_data_lake.substrate import home as H

    log, path = _lake(tmp_path, _eps(5))
    teach = {
        "kind": "teach",
        "event_id": "1-1",
        "session": "1",
        "seq": "1",
        "source": "k",
        "target": "t",
    }
    assert H.save_episode(teach, path=path)
    ix = _ei(tmp_path, log)
    ix.sync()
    assert ix.recall({"source": "k"})["source"] == "miss"  # not a lived episode
    assert ix._wm() == len(open(path, "rb").read())  # but its frame was folded past


def test_s5_a_compaction_is_detected_and_the_index_rebuilds(tmp_path):
    # BinLog.rewrite moves every offset and keeps stale() False; the anchor catches it
    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(30))
    ix = _ei(tmp_path, log)
    ix.sync()
    survivors = list(log.replay())[3:]  # a sleep compaction that drops the three oldest records
    log.rewrite(survivors)
    assert ix.recall({"when": "20"})["episode"]["when"] == "20"  # detected -> rebuilt -> found
    assert ix.recall({"when": "1"})["source"] == "miss"  # the dropped record is genuinely gone

    class NoDetect(E.EpisodeIndex):  # the red: detection disabled
        def _anchor_ok(self):
            return True

    (tmp_path / "b").mkdir()
    log2, path2 = _lake(tmp_path / "b", _eps(30))
    blind = NoDetect(log2, tmp_path / "blind.db")
    blind.sync()
    log2.rewrite(list(log2.replay())[3:])
    # stale offsets: present in the lake, unreachable through the blind index (a hidden record)
    assert blind.recall({"when": "20"})["source"] == "miss"
    assert _scan(path2, {"when": "20"}) is not None


def test_s5_a_truncated_lake_also_rebuilds(tmp_path):
    log, path = _lake(tmp_path, _eps(10))
    ix = _ei(tmp_path, log)
    ix.sync()
    with open(path, "r+b") as f:
        f.truncate(60)  # far shorter than the watermark
    assert (
        ix.recall({"when": "9"})["source"] == "miss"
    )  # rebuilt over what remains, no stale answer
    assert ix._wm() <= 60


def test_s6_a_read_failure_refuses_visibly_never_a_miss(tmp_path, monkeypatch):
    from snn_data_lake.substrate import episode_index as E

    log, path = _lake(tmp_path, _eps(10))
    ix = _ei(tmp_path, log)
    ix.sync()

    def boom(*a, **k):
        raise OSError("planted sqlite failure")

    monkeypatch.setattr(ix.idx, "iter_range", boom)
    got = ix.recall({"when": "3"})
    assert got["source"] == "refused" and "planted sqlite failure" in got["reason"]

    class Quiet(E.EpisodeIndex):  # the red: a variant that answers miss on an error is caught
        def recall(self, cue):
            try:
                return super()._recall(cue)
            except Exception:  # noqa: BLE001
                return {"episode": {}, "confidence": 0.0, "source": "miss"}

    quiet = Quiet(log, tmp_path / "q.db")
    monkeypatch.setattr(quiet.idx, "iter_range", boom)
    assert quiet.recall({"when": "3"})["source"] == "miss"  # exactly the hidden record B4 forbids


def _digest(index_path):
    from snn_data_lake.substrate.lake_index import LakeIndex

    idx = LakeIndex(index_path)
    try:
        return idx.logical_dump_digest(), idx.row_count()
    finally:
        idx.close()


def test_s7_rebuild_equality_with_a_planted_row_red_and_a_lake_tracking_control(tmp_path):
    from snn_data_lake.gates import lake_rebuild_gate as G
    from snn_data_lake.substrate import episode_index as E
    from snn_data_lake.substrate import home as H

    _lake(tmp_path, _eps(40))
    ok, msg = G.assert_rebuild(
        tmp_path, tmp_path / "idx.db"
    )  # delete -> rebuild -> equal, both tiers
    assert ok, msg
    clean, rows = _digest(tmp_path / "idx.db")
    assert rows > 40  # pointer rows AND episode posting rows live in the one file
    # the planted-row red: a row added behind the gate's back moves the digest; a rebuild drops it
    from snn_data_lake.substrate.lake_index import LakeIndex

    idx = LakeIndex(tmp_path / "idx.db")
    idx.put_batch([(E.TAG, E._key(E._tok("who", "ghost"), 99, "00000000"), "lake", 99)])
    idx.close()
    assert _digest(tmp_path / "idx.db")[0] != clean
    G._delete_index(tmp_path / "idx.db")
    G._build_all(tmp_path, tmp_path / "idx.db")
    assert _digest(tmp_path / "idx.db")[0] == clean
    # the lake-tracking control: one appended EPISODE must move the rebuilt digest
    late = {"who": "owner", "what": "wave", "where": "px", "when": "u9", "affect": "joy"}
    assert H.save_episode(late, path=str(tmp_path / "brain_lake.bin"))
    G._delete_index(tmp_path / "idx.db")
    G._build_all(tmp_path, tmp_path / "idx.db")
    assert _digest(tmp_path / "idx.db")[0] != clean


# ---- B4: corruption and staleness never hide a record (the eight registered faults) ----------
def _b4_world(tmp_path):
    from snn_data_lake.substrate import home as H

    log, path = _lake(tmp_path, _eps(40))
    ix = _ei(tmp_path, log)
    ix.sync()
    ix.close()
    return H, log, path, tmp_path / "idx.db"


def _b4_verdict(ix, path):
    """Every present cue is answered as the lake's own scan answers it, or refused visibly; every
    absent cue is a miss. Returns the list of violations (empty = B4 holds)."""
    bad = []
    for cue in [{"when": str(i)} for i in range(44)] + [
        {"what": "novel"},
        {"when": "5", "what": "zz"},
    ]:
        got, want = ix.recall(cue), _scan(path, cue)
        if got["source"] == "refused":
            continue
        if (got["episode"] or None) != want:
            bad.append((cue, got["source"], want is not None))
    return bad


def _flip(db, frac=0.5):
    data = bytearray(open(db, "rb").read())
    for i in range(int(len(data) * frac), min(len(data), int(len(data) * frac) + 400)):
        data[i] ^= 0xFF
    open(db, "wb").write(bytes(data))


def _fault_truncated(env):
    with open(env[3], "r+b") as f:
        f.truncate(env[3].stat().st_size // 2)


def _fault_garbled(env):
    _flip(env[3])


def _fault_wrong_offset(env):
    import sqlite3

    db = sqlite3.connect(str(env[3]))
    with db:
        db.execute("UPDATE records SET seq = seq + 4 WHERE tag = 256 AND seq > 200")
    db.close()


def _fault_rows_deleted(env):
    import sqlite3

    db = sqlite3.connect(str(env[3]))
    with db:  # every posting row of ONE episode (the one at the smallest offset past the first)
        db.execute(
            "DELETE FROM records WHERE tag = 256 AND "
            "seq = (SELECT MIN(seq) FROM records WHERE tag = 256 AND seq > 8)"
        )
    db.close()


def _fault_watermark_ahead(env):
    import sqlite3

    db = sqlite3.connect(str(env[3]))
    with db:
        db.execute("UPDATE meta SET v = '999999999' WHERE k = 'ep_watermark'")
    db.close()


def _fault_appended_behind(env):
    env[0].save_episode({"who": "owner", "what": "wave", "where": "px", "when": "41"}, path=env[2])


def _fault_consolidated(env):
    env[1].rewrite(list(env[1].replay())[5:])


def _fault_torn_tail(env):
    with open(env[2], "r+b") as f:
        f.truncate(Path(env[2]).stat().st_size - 3)


FAULTS = {
    "index_truncated": _fault_truncated,
    "index_garbled": _fault_garbled,
    "wrong_offset_rows": _fault_wrong_offset,
    "one_episode_rows_deleted": _fault_rows_deleted,
    "watermark_ahead_of_lake": _fault_watermark_ahead,
    "lake_appended_behind": _fault_appended_behind,
    "lake_rewritten_by_consolidate": _fault_consolidated,
    "torn_lake_tail": _fault_torn_tail,
}


@pytest.mark.parametrize("fault", sorted(FAULTS))
def test_b4_each_fault_is_answered_correctly_or_refused_never_hidden_or_false(tmp_path, fault):
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    env = _b4_world(tmp_path)
    FAULTS[fault](env)
    ix = EpisodeIndex(
        env[1], env[3]
    )  # a NEW process's view: a fresh instance over the damaged state
    assert _b4_verdict(ix, env[2]) == [], fault


def test_b4_the_defences_are_what_make_it_hold(tmp_path):
    # reds: with the row-count check, then the progress-ahead check, off, a fault hides a record
    from snn_data_lake.substrate.episode_index import EpisodeIndex

    class NoRowCheck(EpisodeIndex):
        def _rows_ok(self):
            return True

    class NoAheadCheck(EpisodeIndex):
        # the anchor off AND the corruption not made visible (no refusal, no heal): a stale offset
        # then hides the record. (With the frame check and the heal on, removing the anchor alone
        # no longer hides it -- layered defences; this arm removes the visibility layer too.)
        def _anchor_ok(self):
            return True

        def recall(self, cue):
            try:
                return self._recall(cue)
            except Exception:  # noqa: BLE001
                return {"episode": {}, "confidence": 0.0, "source": "miss"}

    for name, cls, fault in (
        ("rows", NoRowCheck, "one_episode_rows_deleted"),
        ("ahead", NoAheadCheck, "lake_rewritten_by_consolidate"),
    ):
        d = tmp_path / name
        d.mkdir()
        env = _b4_world(d)
        FAULTS[fault](env)
        assert _b4_verdict(cls(env[1], env[3]), env[2]) != [], name
