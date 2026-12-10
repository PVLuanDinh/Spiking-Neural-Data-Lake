"""GAP4 build step 11, MEASURE FIRST (r21-FROZEN 3.3a item 12; reviewers A and B, 2026-12-05 18:37Z):
a READ-ONLY count of what the percept transition fold refuses on a real lake.

PROMOTED 2026-12-10 (P4c, G3 onto main) from
specs/022-unified-brain-arc/evidence/gap4_step11_refusal_count_1205.py (last there at d021c844);
the walk, the fold and the output are unchanged. Run it on a COPY of the lake file:

    python -m snn_data_lake.instruments.gap4_refusal_count PATH/TO/COPY/OF/brain_lake.bin [MAX_LEARNER_BYTES]

With no argument it runs its self-check instead: a planted lake in a temp dir (two episodes and a
torn tail) whose census, torn-byte count, cap fallback and untouched bytes are known in advance.
The fold over real percept events is pinned by tests/test_gap4_fold_count.py.

BOUNDED MEMORY, NO REPAIR (r2, 2026-12-05 after the device thread's hold). It never constructs a BinLog:
no dedup replay of every payload into memory and no `_repair_torn_tail` (which can truncate a torn
copy). The file is opened once, "rb", and walked frame by frame with BinLog.replay_located's own stop
rule (short head, zero length or short payload ends the walk; nothing is repaired). One frame is held
at a time; only decoded episodes of the learner-event kinds are kept. Peak memory = the largest single
frame + the kept learner events and the fold's rows over them, NOT the lake size. The kept events are
capped: once their payload bytes pass MAX_LEARNER_BYTES (default 100 MB) the walk finishes as a census
only and `fold` is null with the reason, instead of growing. Measured on a 44 KB fixture lake
(tracemalloc, fixed overhead included): peak 9.5 times the learner-event payload bytes, so about 1 GB
at the default cap and less on a lake whose learner events are smaller than the cap.

It prints one JSON object and nothing else:
  census          frames walked, bytes by record tag, episode payload bytes by kind, bytes after the
                  last whole frame (a torn tail, reported, never touched), the largest frame
  events          eligible learner events by kind, as the shared reader gives them (compatibility
                  mode: the same schema and identity rules as the boot pass, without its receipt)
  scan_refusals   events the shared reader refused, by reason (these never reach the fold)
  next_session    from every episode in the file
  fold            the fold run twice, because `stale_proto` depends on what the booting process holds
                  (hydrate_transitions' n_units and current_session), which a file read cannot know:
                    strict   no proof from the booting process (n_units None): the MOST refusals
                    lenient  the booting process proves every prototype of the last session
                             (n_units very large): the FEWEST refusals
                  each with: refusals by reason, total pairs admitted, percept events seen
  sessions        how many sessions hold a percept event

Reading (D-1 record section 18, rule 3a): both folds refusing nothing = the whole-history fold reads C
at the first boot. A refusal means the first boot on step 11 resyncs (restart mode once, one resync
row), not that the fold cannot be the home. A refusal only in `strict` depends on the boot's own proof.
No seed, no model, no learning, no write."""

import json
import os
import sys
from collections import Counter

from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions
from snn_data_lake.substrate import home, learner_events
from snn_data_lake.substrate.binlog import _LEN, _MAGIC

MAX_LEARNER_BYTES = 100 * 2**20


def walk(path, cap):
    """One read-only pass: (census, kept learner episodes or None, next_session)."""
    tags, kinds, kept, kept_bytes, top, frames, biggest = Counter(), Counter(), [], 0, 0, 0, 0
    with open(path, "rb") as f:
        if f.read(len(_MAGIC)) != _MAGIC:
            raise SystemExit("not a lake file (magic)")
        end = len(_MAGIC)
        while True:
            head = f.read(_LEN.size)
            if len(head) < _LEN.size:
                break
            (n,) = _LEN.unpack(head)
            payload = f.read(n) if n else b""
            if n == 0 or len(payload) < n:
                break
            end += _LEN.size + n
            frames += 1
            biggest = max(biggest, n)
            tags[payload[:1].hex()] += n
            if payload[:1] != home._T_EPISODE:
                continue
            try:  # load_episodes' compatibility rule: an undecodable episode is skipped
                episode = home.unpack_episode(payload[1:])
            except Exception:
                kinds["undecodable"] += n
                continue
            kinds[str(episode.get("kind"))] += n
            top = max(top, home.session_number(episode) or 0)
            if episode.get("kind") in learner_events.KIND_SPECS and kept is not None:
                kept_bytes += n
                if kept_bytes > cap:
                    kept = None
                else:
                    kept.append(episode)
    census = {
        "frames": frames,
        "bytes_by_tag": dict(tags),
        "episode_bytes_by_kind": dict(kinds),
        "bytes_after_last_whole_frame": os.path.getsize(path) - end,
        "largest_frame": biggest,
    }
    return census, kept, top + 1


def main(argv):
    path, cap = argv[0], int(argv[1]) if len(argv) > 1 else MAX_LEARNER_BYTES
    census, kept, next_session = walk(path, cap)
    out = {"census": census, "next_session": next_session, "fold": None}
    if kept is None:
        out["fold_skipped"] = f"learner-event payloads pass {cap} bytes; rerun with a larger cap"
        print(json.dumps(out, sort_keys=True))
        return
    real = home.load_episodes
    home.load_episodes = lambda **_kw: kept  # the shared reader over the episodes already walked
    try:
        events, scan_refusals, _ = learner_events.scan_learner_events(
            tuple(learner_events.KIND_SPECS), path=path
        )
    finally:
        home.load_episodes = real
    percepts = [e for e in events if e.get("kind") == "percept"]
    out.update(
        events=dict(Counter(e.get("kind") for e in events)),
        scan_refusals=scan_refusals,
        sessions=len({e["session"] for e in percepts}),
        fold={},
    )
    for name, n_units in (("strict", None), ("lenient", 10**9)):
        fold = hydrate_transitions(
            events,
            width=None,
            n_units=n_units,
            buffer_cap=10**9,
            current_session=None if n_units is None else next_session,
        )
        out["fold"][name] = {
            "refusals": fold["refusals"],
            "total_pairs": len(fold["x"]),
            "percept_events": len(percepts),
        }
    print(json.dumps(out, sort_keys=True))


def _selfcheck():
    """Planted: two non-learner episodes and an 8-byte torn tail. The census counts 2 frames and the
    8 torn bytes, the bytes are untouched, and a 1-byte cap still walks (no learner events kept)."""
    import hashlib
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        lake = os.path.join(tmp, "copy.bin")
        for i in (1, 2):
            assert home.save_episode(
                {"kind": "note", "session": str(i), "text": f"n{i}"}, path=lake
            )
        with open(lake, "ab") as f:
            f.write(b"\x40\x00\x00\x00torn")  # a frame that promises 64 bytes and holds 4
        before = hashlib.sha256(open(lake, "rb").read()).hexdigest()
        census, kept, nxt = walk(lake, MAX_LEARNER_BYTES)
        assert census["frames"] == 2 and census["bytes_after_last_whole_frame"] == 8, census
        assert kept == [] and nxt == 3, (kept, nxt)
        census_capped, kept_capped, _ = walk(lake, 1)
        assert census_capped == census and kept_capped == [], kept_capped
        assert hashlib.sha256(open(lake, "rb").read()).hexdigest() == before
    print(
        "gap4_refusal_count self-check OK: census 2 frames, 8 torn bytes untouched, cap path walks"
    )


if __name__ == "__main__":
    if sys.argv[1:]:
        main(sys.argv[1:])
    else:
        _selfcheck()
