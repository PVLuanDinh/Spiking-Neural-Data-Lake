# Keep the journal out of memory (bounded boot, piece 2) -- design r0 (2026-12-05)

Owner: Luan, 2026-12-04, "Both" (piece 1 bounded boot now; piece 2 = stop keeping the journal in memory, a
reviewed design first, then a build). This file is the design only. Nothing is built before two reviews and before
Luan has read section 6 (what changes in the replay-proof rule).

Base: `claude/project-thread-mfc9fg` at f8567c2f (piece 1, 65b9de7a, plus its design `docs/BOUNDED_BOOT_DESIGN.md`).
Written in a cloud session with no access to the owner's machine: claude-mem (local plugin) was not reachable, so the
repo's records were used instead. Every code claim below was read at f8567c2f. Every timing marked "cloud" is from a
synthetic lake on a Python 3.13 cloud box (no 3.14t, no torch) and is a ratio guide only; owner-machine figures are
quoted with their source.

## 0. Summary for Luan (plain)

- **What changes.** The lake's in-memory copy goes away. Today a deduplicating `BinLog` holds every record twice over
  (a list in write order and a set for duplicate checks): measured 594 B per record, 1.19x the lake's size on disk
  (BOUNDED_BOOT_DESIGN r2 final adds). After this change it holds a 16-byte fingerprint per record for duplicate checks
  plus one copy of the last record, and every read goes to disk.
- **Memory.** About 16 B per record (cloud, tracemalloc: sorted 16-byte array), plus about 80 B for each record written
  since boot or the last compaction. On today's 8.0M-record, 3.46 GB operator lake that is about 130 MB instead of
  about 4.7 GB.
- **Cost.** Each full read of the lake costs about 0.4 microseconds per record more than today (owner box 2026-10-17:
  2.9-3.5 s per pass from disk vs 0.2-0.6 s from memory on 8.0M records; cloud synthetic: 0.38 s vs 0.03 s per 1M
  records). So each walk costs about 3 s more on today's lake. Boot walks the lake about 10 times today (section 4),
  so boot grows by roughly 25-30 s on today's lake unless walks are cut; with the cuts in section 5 it is about 5
  walks, roughly +15 s. A durable recall that misses the recent window grows by about 3 s per call, and every fourth
  sleep night by about 15 s. These are estimates; the build measures them on your machine before anything lands.
- **Replay proof.** Removing the copy changes nothing in the rule: the re-walks already prove they read the same bytes
  as the verified pass (`prefix_sha256`), and they read those bytes from disk instead of memory. The walk cuts are
  what change it; they are listed separately in section 6 and each is optional.
- **Recommendation.** Fingerprint dedup + disk reads (section 3), with two walk cuts (section 5): the checkpoint check
  in pass 1, and per-tag counts so opening a `KnowledgeLog` stops reading the whole lake. Everything else is named
  and left out.

## 1. What is resident today, and where

`substrate/binlog.py` `BinLog.__init__` (dedup=True): one disk pass builds `payloads = list(self.replay())`, then keeps
`self._seen = set(payloads)` (writer dedup) and `self._payloads = payloads` (the Phase 1a resident copy, 2026-10-17).
`replay()` serves `_payloads` while `stale()` holds (file fingerprint unchanged and the last frame equals
`_payloads[-1]`), else reads the disk. `rewrite()` replaces both. dedup=False instances keep nothing and always read
the disk.

Who holds such an instance:
- `home._log(path, dedup=True)`: the one shared cached instance per lake path. Every production reader below goes
  through it. It is rebuilt (full construction: a repair scan and a replay pass) whenever `stale()` is true.
- `home._log(path, dedup=False)`: `growth/learning_progress.py:139` (`_T_GOAL` rows). Nothing resident. Its appends
  change the file under the dedup instance, so the next `_log()` rebuilds the dedup instance: two disk passes per goal
  write that is followed by a lake call. That cost exists today and is unchanged by this design; it is named because it
  multiplies with lake size.
- Ad-hoc `BinLog(path)` constructions, each with its own resident copy for its own life: self-checks and instruments
  (`neurogenesis_engine.py:1413`, `global_workspace.py:3869/3885`, `h01_ingest.py:1866`, `signal_ring.py`,
  `immortal_retention.py:272`, `home.py` self-check). None is on the brain's tick path; they shrink with the change and
  need no edit.

## 2. Every reader of the resident copy (through `home._log()`), and what replaces it

All replacements are the same mechanism: `BinLog.replay()` reads the disk through the existing `replay_located` walk
(same order, same torn-frame stop, no repair). The table says when each runs and what it costs after the change.

| Reader (file:line at f8567c2f) | When | Walks | After piece 2 |
|---|---|---|---|
| `BinLog.__init__` (repair scan + replay) | first `_log()`, every rebuild | 2 disk | 2 disk (unchanged); the replay pass builds fingerprints instead of the list |
| `strict_episode_pass` (home.py:1600) | boot, pass 1, under `log._lock` | 1 | disk |
| `strict_episode_replay` via `StrictEvents` (home.py:1651, learner_events.py:378): learner verify, learner apply, grower pass 1, grower pass 2 | boot | 4 | disk; section 5 cuts to 1-3 |
| `_state_index` (home.py:1115) | first `load_state`/`named_states`/`save_named_state` per instance; again after each `consolidate` | 1 | disk; the index itself (latest blob per name) stays cached as now |
| `load_growth` (home.py:1733) | boot (`brain.py:1769`) | 1 | disk |
| `load_selfbuild` (home.py:1691) | boot when the self-build learner is on (`infra/brain_native_selfbuild.py:576`) | 1 | disk |
| `load_episodes` (home.py:1538): `_restore_episodes` (`brain.py:3760`) | boot | 1 | disk |
| `load_episodes`: deep recall tier (`brain.py:3839`), `lake_recall.py:195` standalone | per durable recall that misses the window | 1 per call | disk, about +3 s per call on today's lake. The successor (`substrate/episode_index.py`, offset postings verified by `read_at`) exists, dormant until R1's deciding run adopts it; not in this design |
| `load_episodes` via `next_session`, non-strict `scan_learner_events`, `sleep_plasticity_ab` | tools, compat reads | 1 | disk |
| `KnowledgeLog.__init__` fact count (home.py:827) | every `KnowledgeLog()`: `spike_chat_lake.py:304`, `chat_memory.py:150`, `autonomous_enrich.py:165`, sleep (`brain.py:3947`), `banner` | 1 each | **cut C2**: per-tag counter, 0 walks |
| `KnowledgeLog.replay` (facts) | chat memory load, spike chat lake, enrich, sleep nights%4 | 1 each | disk |
| `KnowledgeLog.consolidate` | sleep nights%4 (`lake_consolidation.py:373`) | 2 + rewrite | disk |
| `autonomous_loop.py:388`, `global_workspace.py:3851` (coalition counts) | coalition journaller start | 1 | disk; could use C2's counter (not in this design) |
| writers `append` / `extend` dedup (`_seen`) | per write | 0 | fingerprint lookup (section 3) |
| `stale()` tail check (`_payloads[-1]`) | every `_log()` call, every write | 0 | `_last` (one payload kept) |

Not affected: `episode_index` (already `replay_located`), `lake_bridge`, `lake_segments` (dedup=False WAL),
`learning_progress` (dedup=False).

## 3. The design

**D1. Fingerprint dedup.** `_seen` becomes the set of `sha256(payload)[:16]` (128 bits) of every record, held as
a sorted numpy array (`dtype "V16"`, built once by the construction pass, 16 B/record) plus a Python set of the
fingerprints appended since (about 80 B/record). `append`/`extend` check `fp in delta or base_contains(fp)`
(`np.searchsorted`); `rewrite` rebuilds the base from the survivors and empties the delta. Cloud: lookup 2.2 us,
sha256 0.6 us per 432-byte record, against an fsync of about 459 us per `append` (binlog.py docstring), so under 1% of
a write. Construction gains the hashing: about +0.6 us/record (cloud), about +5 s on 8.0M records, owed a
measurement on the owner box.
- Collision: two different payloads with the same 128-bit fingerprint make the second look like a duplicate, so it is
  silently not written. Probability about n^2 / 2^129: 1.5e-21 at 1e9 records. Accepted as content addressing does;
  stated so a reviewer can refuse it.
- Simpler alternative if reviewers prefer: a plain Python set of the 16-byte fingerprints (cloud: 83 B/record, about
  650 MB on 8.0M records). Same semantics, no numpy, five times the memory. Recommended against for the scale goal.

**D2. No resident list.** `_payloads` is deleted. `replay()` is the disk walk it already falls back to.

**D3. `stale()` keeps one record.** `_last` = the last payload written or read by construction (`None` for a
magic-only file). `_stale(last, stamp)` does today's tail read against `_last`. Same fingerprint, same stamping rule
(`_restamp`), same residual. `append`/`extend`/`rewrite` update `_last` under `_lock` exactly where they appended to
`_payloads`. One payload resident (a growth FULL blob at worst).

**D4. Counters.** `count()` unchanged. C2 (section 5) adds per-tag counts.

**D5. Construction unchanged otherwise.** Repair scan, then one replay pass that hashes. Merging the two passes is
measured in the binlog docstring (2.3x on construction) but restructures crash recovery; recorded, not taken.

Must keep (PR 20 list): `replay()` order and torn-tail behaviour (same code path), `stale()` invalidation (D3),
writer dedup semantics (D1, modulo the stated collision bound), P4b (the lake becomes the only copy, which is P4b's
own wording made literal).

## 4. Walk count and cost

Extra time per full walk is about `records x 0.4 us` (warm page cache), i.e. about 3 s on today's lake. A cold cache
adds the disk's read time for 3.46 GB on top; owed a measurement.

Boot walks over the shared instance, today, from the code (not counted on a live boot): construction 2 (already disk),
strict pass 1, learner verify, learner apply, grower pass 1, grower pass 2, `_state_index`, `load_growth`,
`_restore_episodes`, `load_selfbuild` if on, plus one per `KnowledgeLog()` built at boot (k, up to 3-4). That is
9 + k walks that move from memory to disk: roughly +27 s to +40 s on today's lake before cuts. The build's first step
counts the real number on a live boot (a counter on `BinLog.replay`) before anything else is decided.

Per tick: no walk on the wake tick path. Writes add under 1% (D1). `_log()` cost unchanged (D3).
Per request: deep recall misses +3 s each (section 2). Per sleep: every fourth night (`KnowledgeLog()` + replay +
`consolidate`'s two + `_state_index` rebuild) about 5 walks, +15 s.

## 5. Walk cuts (each optional, each its own commit)

- **C1, checkpoint check in pass 1 (BOUNDED_BOOT_DESIGN r2 B-add 1, acked by both reviewers; reviewer A's second cut).**
  The brain loads the checkpoint before the scan; pass 1 checks the saved cursor is in the eligible prefix and the
  prefix digest at the cursor. The learner's verify walk goes away. Saves 1 walk. Proof change: section 6, item 1.
- **C2, per-tag counts.** BinLog keeps 256 counters keyed by a record's first byte, maintained by construction,
  `append`, `extend`, `rewrite`. `KnowledgeLog.__init__` reads `tag_count(_T_FACT)`. Saves one walk per
  `KnowledgeLog()`. Tension stated: BinLog treats payloads as opaque; counting by first byte is the least it can know,
  and home.py, the coalition journaller and the append observer already key on it. No proof change.
- **C3, grower rides the learner's walks (reviewer A's first cut).** Grower pass 1 rides the learner's verify walk
  (or pass 1 under C1) and grower pass 2 rides the apply walk. Saves 2 walks. Needs the grower to mutate only after
  the walk's end check passes. Proof change: section 6, item 2. **Depends on piece 1's disposition** (the piece 1
  thread is deciding it now; r3 placed the grower walk later, in `_attach_percept_transitions`).

Recommended for this build: C1 and C2 (boot about 5 walks moved to disk, roughly +15 s on today's lake). C3 if piece 1
adopts it there; this design does not depend on it.

Ruled out as cuts: a resident list of offsets (8 B/record; does not cut walks, makes them random reads); a faster
framing loop (cloud: 4 MiB chunked reader 0.29 s vs 0.38 s per 1M records, 1.3x, not worth touching the torn-frame
path); a one-walk boot fan-out (all boot readers as sinks of pass 1: 2 walks total, but couples the state index,
growth, episodes and learner in one walk and reorders brain construction; the next rung if the measured boot is too
slow).

## 6. What changes in the replay-proof rule (for Luan, separately)

**Piece 2 alone (D1-D5): nothing.** The rule as it stands after piece 1: pass 1 reads the whole prefix under the lock
and records a receipt (chains, counts, refusals in full, `prefix_sha256`); every re-walk reads exactly pass 1's record
count and refuses at its end unless the payloads hash to `prefix_sha256`; the learner installs only if its own
processed chain equals the receipt's eligible chain. Today the re-walks read the resident copy; after piece 2 they read
disk. The check is the same and now proves what it says about the file, not about a copy of it.

Changes only if the cuts are taken:
1. **C1.** Today the learner checks, in its own verify walk before it changes anything, that its id chain equals the
   receipt's and that the checkpoint cursor and its prefix digest match. After C1 the cursor and digest check is
   done by the reader in pass 1 (still before anything changes), and the learner's own id-chain comparison happens
   only at the end of its apply walk (on the staged copy, before install). What is lost: an independent learner-side
   check BEFORE its staged copy is touched. What is kept: nothing reaches the live brain unless both chains agree.
2. **C3.** The grower's state is computed inside the learner's walks. It must be held aside and installed only after
   the walk's end check (`prefix_sha256`) passes, as the learner's staged copy is (reviewer A: today's apply walk runs
   effects before its own byte check and is safe only because effects act on staged copies; C3 must keep that true
   for the grower).
3. **Recommended alongside, not required:** `prefix_sha256` should hash each frame (length + payload), not payloads
   alone (reviewer A: two lakes that split the same bytes into different records, with the same record count, hash the
   same). With disk as the only copy this is the cheap way to make the content proof exact. It is piece 1's code, so it
   is piece 1's call.

## 7. A rewrite between walks, with no resident copy

`KnowledgeLog.consolidate` calls `BinLog.rewrite` (temp file, fsync, `os.replace`). Between boot walks:
- A rewrite by this process restamps the same instance, so `_log()` returns it and the next re-walk reads the new file;
  its `prefix_sha256` differs and the walk raises at its end. Same detection as today (today the resident list is
  replaced by the survivors and the same check fires). Detection is at the walk's END, so it relies on effects acting
  on staged copies (section 6 item 2).
- A rewrite by another process makes the instance stale; `_log()` rebuilds it; the re-walk reads the new file and
  raises the same way.
- A rewrite DURING a walk: on Linux the walk's open handle keeps reading the old file, which is the verified prefix, so
  it passes, correctly. **On Windows (Luan's machine) this is a new risk:** `os.replace` fails while any handle is open
  on the lake, and `BinLog._replace` retries only 5 s. Today the re-walks are served from memory and hold no handle;
  after piece 2 every walk holds one for about 3 s on today's lake, longer as it grows. A sleep compaction that meets a
  walk (deep recall, a boot re-walk, a fact replay on another thread) fails with `PermissionError` once a walk lasts
  more than 5 s. Recommendation: size `_replace`'s bound from the measured longest walk (for example 60 s on today's
  lake) and add a Windows test that a rewrite started during a disk walk succeeds. Owed before landing.

## 8. The logged corrupt-event bug (noted, not fixed)

As logged: a corrupted journal event crashes reopen instead of being skipped and reported. F29 (f1814398) fixed one
form (a truncated episode payload in the strict read). Interactions with piece 2:
- The same bytes are read, so every decode path behaves as today on a record that was corrupt before boot. It is now
  met on every walk instead of being decoded from one in-memory copy; a reader that crashes on it crashes on whichever
  walk reaches it first, as today.
- New: a record that goes bad DURING boot (media error, external write) is now seen by later walks. The re-walks'
  `prefix_sha256` catches it and refuses (R2 closed, reported) instead of continuing on the copy read at construction.
  This is the stricter direction.
- New: disk errors (`OSError`) can now surface from walks that were memory reads. Readers with no guard propagate:
  `load_growth`, `_state_index`, `strict_episode_replay`/`StrictEvents` (raised inside `hydrate`, so R2 closes),
  `KnowledgeLog.replay` (it guards decode, not the read). `_restore_episodes` and the deep recall tier catch
  `Exception`. The build lists these in its tests; whether an I/O error at boot should close R2 or stop boot is the
  same question as the logged bug and goes with it.
- Unchanged: a corrupted frame LENGTH is still treated as a torn tail by `_repair_torn_tail` at construction, which
  truncates the lake there. Piece 2 adds no repair path (`replay()` never repairs).
- Dedup: a corrupt record's fingerprint is of its corrupt bytes, as the set holds its corrupt bytes today.

## 9. At millions to billions of neurons

What grows: record count grows with time (episodes and learner events per tick), and record size grows with the
network (growth FULL/delta blobs, reservoir and named state). Piece 2 makes memory about 16 B per record whatever the
record size, so large neuron-proportional blobs no longer sit in RAM: at 8.0M records about 130 MB; at 1e9 records about
16 GB. It is still linear in record count, so it is the memory rung, not the end state.

Time is the harder limit: every boot walk is linear in records (0.4 us each, plus reading the bytes). At 1e9 records
one walk is about 7 minutes warm, so a boot that walks 5 times does not scale. The next rungs, named and not taken:
- **Boot from a checkpoint offset** (BOUNDED_BOOT_DESIGN stage 2): read only records after a verified offset. Saves
  time, not memory, and **changes the replay-proof rule** (it trusts a stored digest for the prefix instead of
  re-reading it). Luan's call, when a measured boot is too slow.
- **Dedup at that scale:** an on-disk fingerprint index (sorted segments merged at sleep), or dedup only for tags that
  need it (facts, named state) since learner events carry unique ids. Not needed below about 1e8 records.

## 10. Ruled out

- A transient resident copy during boot only: keeps the boot peak that triggered the memory rule.
- 64-bit fingerprints: about a 2.7% chance of at least one dropped record by 1e9 records.
- Fingerprint-to-offset map with a disk confirm on each hit: cloud 110 B/record, and a read per duplicate, for a risk
  already at 1e-21.
- A Bloom filter: a "maybe" needs a full walk to confirm.
- `mmap` of the lake: does not reduce Python's per-record cost, and on Windows an open map blocks `os.replace` for the
  map's whole life (worse than section 7).
- Offsets instead of payloads: see section 5.

## 11. Success criteria, reds, controls (for the build)

- **Identity.** On the piece 1 fixtures (clean 50k, dirty, cut-short, duplicate/regression, eligible teach/turn,
  percepts, checkpointed cursor, bad checkpoint digest) plus a torn tail, an external append, an own rewrite and a
  foreign rewrite: the sequence `replay()` yields, every `append`/`extend` return value, `count()`, and the full boot
  (learner, grower, receipt, rearm decision) equal by value to f8567c2f.
- **Dedup red.** Mutants: skip the fingerprint check (duplicates land: red); truncate fingerprints to 1 byte (a distinct
  record is refused as a duplicate: red, proving the dedup test can see a collision); drop the delta set (a duplicate of
  a record appended this session lands: red).
- **Stale red.** binlog's existing self-check properties for `stale()` stay green; mutant: `_last` not updated by
  `extend` (stale after own write: red).
- **Memory.** Residency R measured as in BOUNDED_BOOT_DESIGN (tracemalloc right after `home._log()`, fresh process),
  5k/50k/500k: R <= 20 B/record at construction; delta cost reported per appended record. Control: f8567c2f
  reproduces 594 B/record on the 50k lake.
- **Cost (owner machine, the 3.46 GB lake, as Luan asked).** Boot time old vs new, walk count from the counter, deep
  recall miss latency, one nights%4 sleep tick. Reported before the landing ask.
- **Windows rewrite test** (section 7).
- **Deletion on a null.** If the owner-machine boot cost is judged too high by Luan, piece 2 is not landed; piece 1
  stands.

## 12. Build order (after both reviews and Luan's read of section 6)

1. `BinLog.replay` walk counter (test-only hook) and a live-boot count, owner machine. 2. D3 (`_last`) with the stale
mutants. 3. D1 fingerprints + D2 removal of `_payloads`, identity and dedup reds. 4. C2 tag counts. 5. C1 (only if piece
1 has not already done it). 6. `_replace` bound + Windows test. 7. Memory slope (cloud or owner box) and cost run (owner
box, heavy-run lock). One change per commit; full battery once at the end, before the push ask.
