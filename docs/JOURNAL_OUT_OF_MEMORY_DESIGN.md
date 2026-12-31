# Keep the journal out of memory (bounded boot, piece 2) -- design r2 (2026-12-05)

Owner: Luan, 2026-12-04, "Both" (piece 1 bounded boot now; piece 2 = stop keeping the journal in memory, a
reviewed design first, then a build). Design only. Nothing is built before Luan has read section 0.

Base: `claude/project-thread-mfc9fg` at 2d295b60 (piece 1 with its review folds: framed prefix digest, log lock held
over hydrate, decode error on a re-walk reads as a prefix change). Written in a cloud session with no access to the
owner's machine; claude-mem (local plugin) was not reachable, so the repo's records were used. Code claims were read
at 2d295b60. Timings marked "cloud" are from a synthetic lake on Python 3.13 (no 3.14t, no torch): ratio guides only.

r1 folded cloud reviewers A and B (both CHALLENGE) on r0 (9ea04651); r2 folds reviewers A and B (both CONFIRM with holes) on r1
(b1988754). Fold logs are at the end.

## 0. For Luan: what this changes (read before the build)

The lake (`brain_lake.bin`) stops being held in memory. Today the shared reader holds every record twice over
(measured 594 B per record, 1.19x the lake on disk). After this piece it holds a 16-byte fingerprint per record for the
duplicate check, and every read goes to disk.

Six things change that are yours to see:

1. **The duplicate check becomes probabilistic.** Today a write is skipped only if a byte-identical record exists. After
   this, it is skipped if a record with the same 128-bit fingerprint exists. If two different records ever share one,
   the second is silently not written: a lost memory, against P4b's never-forget. The chance is about 1 in 10^21 at a
   billion records (about n^2 / 2^129). Making it exact again would need a stored position per record and a disk read
   per duplicate (section 10, ruled out).
2. **Boot can refuse where it passes today.** The checked re-reads at boot now read the disk instead of a memory copy,
   so a disk read error, or the file changing under the brain mid-boot (another process, a failing disk), makes the
   replay check refuse and R2 closes (reported, the brain keeps running without the restored learner). Today those
   re-reads would have used the copy taken at startup. Stricter, and visible.
3. **The replay-proof rule itself: unchanged by this piece**, and changed only by the optional walk cuts:
   - Rule as of 2d295b60: pass 1 reads the whole prefix under the log lock and records a receipt (hash chains, counts,
     refused records in full, a prefix digest over each record's length and bytes); the brain holds the log lock over
     the learner's walks; every re-walk reads exactly pass 1's records and refuses at its end unless they hash to the
     same digest (a record that no longer decodes counts as changed); the learner is installed only if its own chain of
     applied ids equals the receipt's. This piece makes the re-walks read disk; the rule is the same.
   - **Cut C1** (recommended): the checkpoint cursor and its digest are checked during pass 1 instead of in a separate
     learner walk. Loss: only a bug in the learner itself (skipping or repeating an event) goes unseen until the end of
     its apply walk, on the staged copy, still before anything reaches the live brain.
   - **Cut C3** (optional, depends on piece 1): the grower is fed inside the learner's walks; its result must be held
     back until the walk's end check passes.
   - Later, not in this piece: booting from a stored offset (stage 2) would trust a stored digest for the old prefix
     instead of re-reading it. That is the rule change that time-at-scale will eventually need.
4. **Option, your call, not recommended now: deduplicate only some record types.** Facts and named state need the
   duplicate check; learner events carry unique ids and are refused as duplicates when read anyway. Dropping the check
   for other types would cut the fingerprint memory and rebuild time, but it changes what gets written (a repeated
   identical autobiographical episode would be stored twice). Worth it only past about 1e8 records.
5. **An existing never-forget hole is closed (a fix, so a behaviour change).** Today sleep compaction reads the lake,
   then rewrites it; a record another thread or process appends between the read and the rewrite is not among the
   survivors and is silently dropped (reviewer B, read in the code; whether a chat write lands during a sleep compaction
   is inferred). After this piece the compaction copies any such late records onto the end of the new file, under the
   log lock, just before it swaps the file in (M1). Writes wait only for that last step (milliseconds plus one fsync),
   not for the whole compaction. The alternative, holding the lock for the whole compaction, stalls every write for
   about 6 s on today's lake and minutes at a billion records; not recommended.
6. **A deep recall that runs during a compaction no longer reads a half-swapped file.** It retries once after the swap
   (the read raises on a swapped file, section 6). Without the retry it would answer "no lake match" for that one call.

Cost (estimate; measured on your machine before the landing ask): each full read of the lake costs about 0.4 us per
record more (owner box 2026-10-17: 2.9-3.5 s from disk vs 0.2-0.6 s from memory on 8.0M records; cloud: 0.38 s vs
0.03 s per 1M). About 3 s per walk on today's 3.46 GB lake, +1 s on a cold cache (reviewer B). Boot: roughly +30 s
before cuts, roughly +15 s with C1 and C2, plus about 3 s for each posed bind or admit event in the journal (goal-store
walks; C5 cuts that to one walk per boot). Deep recall miss: +3 s. Every fourth sleep night: about +15 s.
At a billion records: about 16 GB steady, 32 GB at a merge, about 7 minutes per walk.

Memory after this piece (all of section 3 plus fixes M1-M3 in section 5): steady 16 B per record plus about 80 B per
record written since the last merge; peaks of about 32 B per record during a merge or a compaction. On today's 8.0M
records that is about 130 MB steady and 260 MB at a peak, instead of about 4.7 GB. Two O(life) terms remain and are
named, not fixed here: the sleep policy's list of fact survivors (O(facts)) and the goal store's rows (O(goal rows,
including one per born unit)).

## 1. What is resident today, and where

`substrate/binlog.py` `BinLog.__init__` (dedup=True): one disk pass builds `payloads = list(self.replay())`, keeps
`_seen = set(payloads)` (writer dedup) and `_payloads = payloads` (the Phase 1a resident copy). `replay()` serves
`_payloads` while `stale()` holds, else reads the disk; `rewrite()` replaces both. dedup=False instances keep nothing.

- `home._log(path, dedup=True)`: one shared cached instance per lake path; every production reader below uses it. It
  is rebuilt (repair scan + replay pass) whenever `stale()` is true.
- `home._log(path, dedup=False)`: `GoalStore` (`growth/learning_progress.py:139`). Its appends change the file under the
  dedup instance, so the next `_log()` rebuilds the dedup instance. Today that rebuild is two disk passes and a set; see
  C4 for what it becomes and how this piece removes it.
- Ad-hoc `BinLog(path)` constructions (self-checks, instruments: `neurogenesis_engine.py:1413`,
  `global_workspace.py:3869/3885`, `h01_ingest.py:1866`, `signal_ring.py`, `immortal_retention.py:272`): each holds its
  own copy for its own life; none is on the tick path; they shrink with the change.

## 2. Every reader, and what replaces it

Replacement for every reader: `BinLog.replay()` walks the disk in chunks (D2). Reviewer B grepped every `.replay()` and
`_log(` call and found the list complete apart from the goal store rows added here.

| Reader (at 2d295b60) | When | Walks | After piece 2 |
|---|---|---|---|
| `BinLog.__init__` (repair scan + replay) | first `_log()`, every rebuild | 2 | 2, disk; the replay pass writes fingerprints |
| `strict_episode_pass` (home.py) | boot, pass 1, under `log._lock` | 1 | disk |
| `strict_episode_replay` via `StrictEvents`: learner verify, learner apply (under the lock since 2d295b60), grower pass 1, grower pass 2 | boot | 4 | disk; C1 cuts 1, C3 cuts 2 more |
| `_state_index` | first named-state call per instance; after each `consolidate` | 1 | disk; the index (latest blob per name) stays cached |
| `load_growth` | boot (`brain.py:1769`) | 1 | disk |
| `load_selfbuild` | boot when self-build is on | 1 | disk |
| `load_episodes(limit=cap)` via `_restore_episodes` | boot | 1 | disk; **M2** keeps only the last `cap` |
| `load_episodes()` via deep recall (`brain.py` recall tier), `lake_recall.py` standalone | per recall that misses the window | 1 each | disk, +3 s; **M2** does not apply (needs all, newest first). Successor `substrate/episode_index.py` exists, dormant until R1's deciding run |
| `load_episodes` via `next_session`, non-strict `scan_learner_events`, `sleep_plasticity_ab` | tools | 1 | disk |
| `GoalStore()` (`learning_progress.py:122`) | `_g9_birth_records` per posed bind/admit event during the boot apply walk (isolated homes), `growth_loop.py:973`, goal views | 1 per construction | disk; nested inside a boot walk (D2 makes that safe on Windows); its `_events` rows stay resident (named, section 9) |
| `KnowledgeLog.__init__` fact count | each `KnowledgeLog()` (spike chat lake, chat memory, enrich, sleep, banner) | 1 each | **C2**: 0 |
| `KnowledgeLog.replay` | chat memory, spike chat lake, enrich, sleep nights%4 | 1 each | disk |
| `KnowledgeLog.consolidate` + `BinLog.rewrite` | sleep nights%4 | 2 + rewrite; holds ~all records twice (A High 1) | disk, **M1** streams |
| coalition counts (`autonomous_loop.py:388`, `global_workspace.py:3851`) | journaller start | 1 | disk |
| `append` / `extend` dedup | per write | 0 | fingerprint lookup (D1) |
| `stale()` tail check | every `_log()` call and write | 0 | `_last` (D3) |

Not affected: `episode_index`, `lake_bridge`, `lake_segments` (dedup=False, own files).

## 3. The design

**D1. Fingerprint dedup.** `_seen` becomes `sha256(payload)[:16]` per record, in a sorted numpy `V16` array (the
base) plus a Python set of fingerprints written since the last merge (the delta). The repair scan already counts the
frames, so construction preallocates the base at exactly `16 x count` bytes, fills it in the replay pass and sorts in
place: no intermediate list of Python bytes (reviewer B: that would cost about 65 B per record). `append`/`extend` check
`fp in delta or base_contains(fp)` (`np.searchsorted`). Merge: when the delta reaches `max(1M, len(base) / 16)`
entries, a new sorted base is built from both (peak about 32 B per record during the merge; cloud sort 0.23 s per 1M
keys, reviewer B). Cost per write: lookup 2.2 us, sha256 0.6 us (cloud) against an fsync of about 459 us. Construction
gains about 0.6 us per record of hashing plus the sort: about +7 s on 8.0M records (owed a measurement).

**D2. No resident list; chunked disk walk, no handle held across a yield.** `_payloads` is deleted. The disk walk
reads one chunk (4 MiB) at a time by offset: under `_lock` it opens the file, checks the inode against the walk's
start, reads, and closes; only then does it hand out that chunk's records. A frame that spans chunks is carried into
the next read. The walk stops at the file size seen when it started (the snapshot a resident list gives readers today),
with today's torn-frame rules (short head, zero length, short payload stop it; nothing is repaired). If the inode
changed between chunks (a `rewrite`, which always replaces the file), or the file is now smaller than at the walk's
start (an in-place truncation, such as another process's torn-tail repair; reviewer B, Low 3), the walk raises "lake
changed during walk" instead of mixing bytes. Both come from the one `fstat` the chunk read already makes. Construction refuses
a file whose `st_ino` is 0 (reviewer A, Low), since both this check and `stale()` rely on the inode. Residual: an
in-place edit that keeps the inode and does not shrink the file, the blind spot `stale()` already states; checked boot
re-walks still catch it by their digest. Because no handle is open while a caller works on a record, and `rewrite` holds `_lock`
around `os.replace`, a compaction can no longer collide with a walk on Windows, nested walks hold nothing, and a caller
that raises mid-walk leaves no handle behind (reviewers A and B, High). `_replace`'s 5 s retry is unchanged. Cloud: the
chunked reader is 1.3x faster than today's disk walk (0.29 s vs 0.38 s per 1M records).

**D3. `stale()` keeps one record.** `_last` = the last payload (None for a magic-only file). `_stale(last, stamp)` does
today's tail read against it; same fingerprint and stamping rule (`_restamp`), same residual. Writers update `_last`
under `_lock` where they appended to `_payloads`.

**D4. Counters.** `count()` unchanged; C2 adds per-tag counts.

**D5. Construction otherwise unchanged:** repair scan, then one hashing pass. Merging the two is recorded in the binlog
docstring (2.3x) but restructures crash recovery; not taken.

Must keep: `replay()` order and torn-frame stop (D2, identity-tested), `stale()` invalidation (D3), writer dedup (D1,
modulo section 0 item 1), P4b (the lake is the only copy).

## 4. Walk count and cost

About `records x 0.4 us` per walk warm (3 s today), +1 s cold. Boot walks moving from memory to disk, from the code:
strict pass 1, learner verify, learner apply, grower x2, `_state_index`, `load_growth`, `_restore_episodes`,
`load_selfbuild` if on, k `KnowledgeLog()` counts (k up to 4), and g `GoalStore()` constructions (one per posed
bind/admit event during the apply walk, in isolated homes; reviewers A and B). That is 9 + k + g. Before cuts on today's
lake: roughly +30 s plus 3 s per goal store. Build step 1 counts the real number on a live boot.

Per tick: no walk on the wake path; writes +<1% (D1); `_log()` unchanged (D3), except a goal write (C4).
Per request: deep recall miss +3 s. Per sleep: nights%4 about 5 walks, +15 s; M1 keeps its memory flat.

## 5. Fixes and cuts in this piece

Memory fixes (in scope, because without them the process peak is not bounded; reviewer A, High 1-2):
- **M1, streaming compaction.** `BinLog.rewrite(survivors)` takes an iterable and streams it to the temp file, hashing
  into a new base as it goes (old base kept until the replace succeeds: peak about 32 B per record). `consolidate`
  stops building `foreign` as a list: `_prune_state_history` becomes two walks (pass A: the last ordinal per state name;
  pass B: stream every record that survives), chained with the fact survivors. Residual, named: the caller's fact list
  (`klog.consolidate(list(klog.replay()))`, `brain.py` sleep `records = list(klog.replay())`) and the immortal check's
  key set are O(facts) as dicts. Not fixed here (it is the sleep policy's interface); measured and reported.
  **Locking (reviewers A and B, Medium 2): tail carry-over.** The two walks and the streaming write run WITHOUT
  `_lock`, over one snapshot (size S, inode I) taken at pass A's start; pass B stops at S too, so a state record
  appended between the passes is carried over below rather than judged by pass A's last-per-name map. Then, under `_lock`: if the path's inode is no longer
  I, or its size is below S, the compaction aborts (temp file removed, lake untouched, reported). Otherwise every
  complete frame from S to the current end is appended to the temp file unchanged (these are records written during
  the compaction; keeping them is the safe direction), their fingerprints join the new base, then fsync and
  `os.replace`, all inside the lock. A torn final frame in that tail is not copied (it is what `_repair_torn_tail` would
  cut). This closes today's hole (a record appended between consolidate's read and rewrite's replace is dropped) for
  writers on this instance, on the dedup=False `GoalStore` instance and in other processes alike, because it works from
  the file's size, not from who holds the lock. Lock held for the tail copy, one fsync and the replace. Rejected:
  holding `_lock` for the whole compaction (closes the hole for this instance only, since `GoalStore` appends through
  its own instance and lock; and stalls every write about 6 s today, minutes at 1e9). Today the hole is latent because
  sleep and growth share the tick thread (reviewer A); streaming would widen it to a full disk walk, so it is closed
  here, not deferred.
- **M2, `load_episodes(limit=n)` keeps a `deque(maxlen=n)`** instead of decoding everything and slicing. Boot's
  `_restore_episodes` then holds `cap` episodes, not the lake's. The no-limit callers (deep recall) are unchanged.

Walk cuts:
- **C1, checkpoint check in pass 1** (BOUNDED_BOOT_DESIGN r2 B-add 1, acked). Saves 1 boot walk. Proof: section 0
  item 3. If piece 1 adopts it first, this piece drops it.
- **C2, per-tag counts.** BinLog keeps 256 counters by first byte, maintained by construction, writes and rewrite;
  `KnowledgeLog.__init__` reads its fact count from them. Saves k walks. BinLog treats payloads as opaque; the first byte
  is the least it can know, and home.py, the coalition journaller and the append observer already key on it. No proof
  change.
- **C3, grower inside the learner's walks** (reviewer A of piece 1). Saves 2 walks. Depends on piece 1's disposition;
  this piece does not need it.
- **C5, birth records cached for one hydrate** (reviewer A). `_g9_birth_records` builds a fresh `GoalStore` (a full
  walk) per posed bind/admit event during the boot apply walk. The brain holds the log lock over hydrate, so nothing on
  this instance writes birth rows meanwhile (inferred; the walk counter in build step 1 confirms it, and the cache is
  dropped if the goal instance's size changes). Cache the result for the length of one hydrate: g walks become 1.
- **C4, tail catch-up instead of a rebuild** (reviewers A and B, Medium). When `stale()` fails only because the file
  grew (same inode, size larger, and `_last` still sits exactly before the old end), `_log()` reads only the new frames,
  adds their fingerprints, updates `_last`, `_count`, tag counts and the stamp, instead of rebuilding. Without it, every
  `GoalStore` write (and any other process's append) costs a full rebuild: today two passes and a set, after D1 also a
  hash of every record and a sort (+7 s at 8M records, about 10 minutes at 1e9). Residual: the same in-place-edit blind
  spot `stale()` already states. Build step 1 also counts how often a live daemon rebuilds, with and without C4.
  **Torn tail (reviewer B, Medium 1):** catch-up adopts the new tail only if it ends exactly on a complete frame at the
  current file size. A short head, a zero length or a short payload anywhere in the new tail means a writer is
  mid-append or crashed there, and `_log()` does the full rebuild instead, so `_repair_torn_tail` runs exactly as it
  does today.

Recommended for this build: D1-D5, M1, M2, C1, C2, C4, C5. C3 only if piece 1 takes it.

Ruled out as cuts: a resident offset list (does not cut walks); a one-walk boot fan-out (every boot reader as a sink of
pass 1: 2 walks, but couples state index, growth, episodes and learner and reorders brain construction; the next rung if
the measured boot is too slow).

## 6. A rewrite between walks, with no resident copy

- At boot: pass 1 and (since 2d295b60) the learner's walks run under the log lock, which `rewrite` also takes, so a
  compaction cannot land inside them (reviewer B, Low 7). The grower walk later (`_attach_percept_transitions`) is not
  under the lock; a compaction before it makes its walk refuse at the end (framed digest), as it does today when the
  resident list is replaced.
- Anywhere: a rewrite by this process restamps the same instance, so the next walk reads the new file; a rewrite by
  another process makes the instance stale and it is rebuilt. Either way a checked re-walk refuses at its end.
- During a walk: D2 raises at the next chunk (inode changed). Today a disk walk would finish reading the old file through
  its open handle and a resident walk would finish the old list; both give old data. The new raise is visible to readers
  that run beside a sleep compaction on another thread; the one live one is the deep recall tier, which retries the walk
  once on "lake changed during walk" (after the swap, the new file reads cleanly) and only then falls back to "no lake
  match". Section 0 item 6; the build tests it.
- Windows: no handle is open across a yield (D2). On the same instance a chunk read and `os.replace` both hold `_lock`,
  so they cannot overlap. A walk on another instance (the dedup=False `GoalStore` one, or another process) holds a
  handle only for one 4 MiB read, milliseconds against `_replace`'s 5 s retry. Red: a Windows test that a compaction during a walk (and during a nested walk) succeeds, and the walk
  raises rather than mixing files.

## 7. The logged corrupt-event bug (noted, not fixed)

As logged: a corrupted journal event crashes reopen instead of being skipped and reported. F29 fixed one form; 2d295b60
makes a re-walk decode failure read as a prefix change. Interactions:
- A record corrupt before boot: the same bytes are read, so every decode path behaves as today; it is met on every walk.
- A record that goes bad during boot, or a disk read error: now seen by later walks and refused (R2 closes). This is
  section 0 item 2.
- Disk errors (`OSError`) can now come out of walks that were memory reads. Unguarded readers propagate: `load_growth`,
  `_state_index`, `GoalStore` construction (its guard covers the fold, not the read), `KnowledgeLog.replay` (guards
  decode only); strict re-walks raise inside the locked hydrate, so R2 closes. `_restore_episodes` and deep recall catch
  `Exception`. Whether an I/O error at boot should close R2 or stop boot is the same question as the logged bug and goes
  with it.
- Unchanged: a corrupted frame length is treated as a torn tail by `_repair_torn_tail` at construction, which truncates
  there. Piece 2 adds no repair path.

## 8. At millions to billions of neurons

Record count grows with time (episodes, learner events); record size grows with the network (growth blobs, reservoir
and named state); goal rows grow with born units. After this piece, memory is about 16 B per record whatever its size:
about 130 MB at 8.0M records, 16 GB steady and about 32 GB at a merge or compaction at 1e9 records (reviewer B). Still
linear in records: the memory rung, not the end state.

Time is the harder limit: every walk is linear in records. At 1e9 records one walk is about 7 minutes warm, so a boot of
5 walks does not scale. Next rungs, named, not taken:
- **Boot from a stored offset** (BOUNDED_BOOT_DESIGN stage 2): reads only records after a checked offset; changes the
  replay-proof rule (section 0 item 3). Luan's call when a measured boot is too slow.
- **Dedup at that scale:** narrower dedup scope (section 0 item 4) or an on-disk fingerprint index merged at sleep.
- **Goal store rows** (`GoalStore._events`, one per born unit among others): resident per construction. A billion born
  units means a billion resident rows per construction. **The next named memory row, with a trigger:** start its design
  when goal-store rows exceed 1% of the fingerprint memory (the build reports both sizes).

## 9. What stays resident after this piece (process peak)

Fingerprints (16 B/record, 32 B at a merge or compaction), the delta (80 B per record since the last merge, bounded by
the merge trigger), `_last` (one record), tag counts, the `_state_index` (latest blob per named state), piece 1's boot
working set (flat, about 3.4 MB), plus two O(life) terms named above: the sleep policy's fact list (M1 residual) and
`GoalStore._events`. So "about 130 MB instead of about 4.7 GB" holds for the lake reader; the process peak adds those two
terms, and the build reports them separately.

## 10. Ruled out

- A transient resident copy at boot only: keeps the boot peak that triggered the memory rule.
- 64-bit fingerprints: about a 2.7% chance of at least one dropped write by 1e9 records.
- Fingerprint-to-position map with a disk confirm on a hit: exact, but about 110 B per record (cloud) and a read per
  duplicate, for a risk already at 1e-21.
- A plain Python set of fingerprints: about 83 B per record (cloud), five times D1; simpler but against the scale goal.
- A Bloom filter: a "maybe" needs a full walk to confirm.
- `mmap`: does not cut Python's per-record cost, and on Windows an open map blocks `os.replace` for its whole life.
- Raising `_replace`'s retry bound (r0's proposal): a walk's handle stays open while its caller works, so no bound is
  safe (reviewers A and B). Replaced by D2.

## 11. Success criteria, reds, controls

- **Identity.** On piece 1's fixtures (clean 50k, dirty, cut-short, duplicate/regression, eligible teach/turn, percepts,
  checkpointed cursor, bad checkpoint digest) plus binlog's nine framing edge cases (empty file, magic only, one record,
  torn payload, torn header, zero-length frame, zero-then-data, wrong magic, frames spanning a chunk boundary), an
  external append, an own rewrite and a foreign rewrite: `replay()` output, every `append`/`extend` return, `count()`,
  tag counts, consolidate's output file, and the full boot (learner, grower, receipt, rearm) equal by value to 2d295b60.
- **Dedup reds.** Skip the fingerprint check (duplicates land); truncate fingerprints to 1 byte (a distinct record is
  refused: proves the test sees a collision); drop the delta (a same-session duplicate lands); merge without the delta
  (a duplicate of a pre-merge write lands).
- **Stale and catch-up reds.** binlog's existing `stale()` properties stay green; `_last` not updated by `extend` reds;
  C4 adopting a tail after an equal-size rewrite reds (must rebuild); C4 meeting a torn tail (a half-written frame from
  another process) reds unless it rebuilds and the torn frame is repaired.
- **Compaction reds.** A record appended by another thread (and by the dedup=False instance, and by a second process)
  between consolidate's first walk and its replace survives the compaction (today's code: red, the record is dropped);
  a rewrite or truncation by another writer during the compaction aborts it with the lake untouched; a walk that sees
  the file shrink between chunks raises; a `_T_STATE` record appended between pass A and pass B survives.
- **Recall retry red.** A deep recall walking during a compaction finds an episode that is in both the old and the new
  file (without the retry: "no lake match", red).
- **Walk reds (Windows, owner machine).** A compaction during a walk and during a nested walk succeeds; the walk raises
  rather than mixing files; a caller that raises mid-walk leaves no open handle.
- **Memory.** Residency R right after `home._log()` in a fresh process, 5k/50k/500k: R <= 20 B per record; peak during
  a forced merge and during `consolidate` <= 40 B per record above R; `_restore_episodes` holds at most `cap` episodes.
  Control: 2d295b60 reproduces 594 B per record on the 50k lake and a consolidate peak near the lake's size.
- **Cost (owner machine, the 3.46 GB lake).** Boot time old vs new, walk count, rebuild count on a live daemon with and
  without C4, deep recall miss latency, one nights%4 sleep tick, fact-list and goal-row sizes. Reported before the
  landing ask.
- **Deletion on a null.** If Luan judges the measured cost too high, piece 2 is not landed; piece 1 stands.

## 12. Build order (after Luan's read of section 0)

1. Walk and rebuild counters (test-only hook) and a live count on the owner machine. 2. D3. 3. D2 (chunked walk) with the
identity and Windows reds. 4. D1 + removal of `_payloads`, dedup reds. 5. C4. 6. M1. 7. M2 and the recall retry. 8. C2 and C5. 9. C1 unless piece 1
took it. 10. Memory and cost runs (owner box, heavy-run lock). One change per commit; full battery once at the end.

## Fold log (r1)

- A High 1 (compaction holds the lake twice) -> M1, in scope; residual O(facts) named.
- A High 2 (`load_episodes(limit)` decodes all) -> M2, in scope.
- A Medium 3 (goal store walks and rows) -> counted as g in section 4; rows named in sections 8-9, deferred.
- A/B High (Windows handle across yields; 60 s bound is a guess) -> D2 chunked walk; bound unchanged; Windows reds.
- A/B Medium (probabilistic writes not in the Luan list) -> section 0 item 1. B Medium 2b (stricter boot refusal) ->
  section 0 item 2.
- A/B Medium (rebuild cost "unchanged" is wrong) -> C4 tail catch-up, and a live rebuild count in build step 1.
- A/B Medium (16 B is steady, not peak) -> preallocation from the repair count, merge trigger, peaks stated (section 9).
- B Medium 4 option (dedup scope) -> section 0 item 4, Luan's call.
- B Low 7 and A's proof statement -> rule described as of 2d295b60; C1's loss narrowed; framed digest already adopted by
  piece 1 (r0 section 6 item 3 dropped).
- B addition (`_g9_birth_records` per posed event) -> section 2 and g in section 4.

## Fold log (r2, reviewers A and B on r1: CONFIRM with holes)

- B Medium 1 (C4 must not adopt a torn tail) -> C4 rebuilds unless the new tail ends on a complete frame; red added.
- B Medium 2 (compaction lock; existing drop-a-late-write hole) -> tail carry-over under `_lock` at the end of M1;
  section 0 item 5 for Luan; whole-compaction lock rejected with its cost; reds added.
- B Low 3 (in-place change keeps the inode) -> D2 also refuses a walk when the file shrank; residual stated.
- A M1 (goal store appends through its own instance; pass B must stop at pass A's end) -> one snapshot S for both
  passes; carry-over works from the file size, so it covers the goal instance; whole-compaction lock rejected for that
  reason too. A's re-stat-and-copy fix and B's hold-the-lock option weighed; carry-over (A's) chosen.
- A section 0 adds -> item 6 (recall during compaction, now a single retry), goal-store boot cost, billion-record line.
- A goal store deferral conditions -> trigger in section 8; C5 caches birth records for one hydrate.
- A Low (`st_ino` 0) -> construction refuses it.

## As built (2026-12-05, on piece 1 at 692e52c9), deltas from r2

- **C1 dropped here:** piece 1 moved the checkpoint check into the strict scan (692e52c9, walk cut c).
- **C3 is piece 1's** (grower rides the learner's walks); this piece does not touch `hydrate_transitions`,
  `_r2_boot` or `_attach_percept_transitions`.
- **Added: kind check before decode** (assigned here by the coordinator): `strict_episode_replay(proof, kinds)`
  reads only the `kind` slot (`binlog.episode_slot`) of each episode and decodes only those whose kind
  `StrictEvents` keeps; a byte change in a skipped record is still refused by the framed prefix digest. Pass 1
  is unchanged (it must decode and re-encode every episode to refuse non-canonical bytes).
- **C5 as built:** the birth-record answer is cached keyed on the lake file's (path, size, mtime, inode),
  not armed per hydrate (arming lived in `_r2_boot`, which piece 1 owns). Any write invalidates it. It keeps
  the born-unit rows between calls: the goal-store memory row the design already names.
- **Fingerprint buffer:** preallocated from the repair scan's frame count (D1), grown only if records were
  appended between the scan and the pass.
- **Recall retry:** after the one retry the deep tier answers with its existing visible refusal ("refused"),
  not "no lake match".
- **C4 and the named-state index:** a catch-up drops `_snn_state_index` (it was built from the old extent),
  so the next named-state read rebuilds it. Found by home's own cross-process self-check.
  *(DATED 2026-12-31: only when the adopted frames hold a saved state (their tag count moved). The nightly
  goal row brings none; dropping the index for it cost one walk of the whole lake every night with growth on.)*
- **Walk end:** a walk stops at the size seen at its start (snapshot semantics, as the resident list gave).

## Owner-machine fold (2026-12-05, block A numbers on a copy of the real lake: 7,998,985 records, 3.46 GB)

Machine numbers against piece 1's head (old) and PR 22 at 62248329 (new), fresh process each:

| measure | old | new at 62248329 | design said |
|---|---|---|---|
| lake reader after `home._log()`, resident | 4,155 MB (519 B/record) | 128 MB (16.0 B/record) | 16 B/record |
| process RSS after `home._log()` | 5,468 MB | 174 MB | |
| construction | 37.9 s | 145.7 s | about +7 s |
| GoalStore construction | 81 s, +3,887 MB peak | 227 s, +8.9 MB peak | |
| deep-recall miss | 13.4 s, RSS 5,467 MB | 86.4 s, RSS 181 MB | about +3 s |

The memory claim holds. The time claim did not. The cloud box does not reproduce the gap: on a synthetic 1M-record,
436 MB lake construction is 1.44 s old against 1.99 s new, and a 4 MiB reopen-per-chunk walk costs 0.4 s, so the
cost is the owner's machine's, and it scales with the number of times a walk reopens the file, not with the bytes:
a full walk at 4 MiB reopens the file about 825 times, and 86.4 s is about 100 ms per reopen against about 3 s for
one sequential read of the lake (the 2026-10-17 measurement). Two changes, neither giving back memory:

1. **The boot pass is fused into the torn-tail scan** (`_repair_torn_tail(end)` now returns the count, fingerprints,
   tag counts and last payload). One handle, one sequential read, ending at the size stamped first; the truncation
   moves into `__init__` and only cuts a torn frame inside that size, then restamps. r2 construction read the file
   twice (the scan, then a chunked walk); now it reads it once, which is fewer reads than the resident build too.
   Cloud: 1M records 1.99 s -> 1.30 s (old 1.44 s). The test that raced a rewrite against the boot pass now hooks
   `_repair_torn_tail` instead of `replay`.
2. **Walk chunk 4 MiB -> 64 MiB**: 16x fewer reopens per walk for a transient (one chunk plus a carried frame) that
   does not grow with the lake. A handle is still never open across a yield; it is open for one 64 MiB read.

Owed on the machine before this fold is called closed: `walk_bench.py` (project files, journal-piece2/) for where a
walk's time goes there (per reopen or per byte, and the chunk size that stops paying), then construction, GoalStore
construction and deep-recall miss again at the new head. If 64 MiB still leaves a walk far above one sequential read,
the remaining choice is holding one handle across yields (opened with FILE_SHARE_DELETE on Windows so a compaction's
rename still succeeds) against keeping reopens: that is a design choice and goes through research and debate.

**Correction, same day (walk_bench.py on the machine, two runs).** The reopen hypothesis is REFUTED: a bare
open+fstat+close costs 0.03-0.05 ms, and a full framing walk of the 8M-record lake takes 3.6/3.8 s at 4 MiB
(826 opens), 3.1/3.8 s at 64 MiB and 5.0/2.3 s on one handle. IO is about 3-4 s at any chunk size, so the 146 s
construction and 86 s recall miss are per-record Python work in the new code on that machine, which the cloud box
does not reproduce (new code there: about 2 us per record). Change 2 is reverted (chunk back to 4 MiB: 64 MiB
bought nothing measurable). Change 1 stays (one read of the file instead of two at construction). The per-record
cause is open until the machine's cProfile of one construction at b8f4b459; Windows-specific costs (hashlib on
OpenSSL, free-threaded object churn) are candidates, not findings.

**Compaction and Windows tests on the machine (block A).** Compaction on the real copy: 340.6 s, peak +145.8 MB
(18.2 B/record against the design's 40), 30,452 facts kept. Windows tests pass with one skip: the open-handle
check needed /proc, so "no handle open at any yield" was not checked on Windows. The test now also runs there,
by renaming the lake away and back at every yield (a rename fails on Windows while any handle is open).

**Re-measure without tracemalloc (machine, same day, b8f4b459 vs piece 1's head, two runs each).** The
146 s / 86 s / 227 s figures above were taken under tracemalloc, which distorts time (not bytes): harness
error, not the code. Wall time:

| measure | old | new (b8f4b459) | delta | design said |
|---|---|---|---|---|
| construction | 9.0 / 8.1 s | 16.4 / 17.1 s | about +8 s | about +7 s |
| deep-recall miss | 3.9 / 4.8 s | 8.7 / 9.4 s | about +4.5 s | about +3 s |
| GoalStore construction | 10.1 / 12.6 s | 10.3 / 10.5 s | none | |

Memory holds at 16 B/record (128.8 MB); the tracemalloc byte figures stand. The fused boot pass took
construction under tracemalloc from 145.7 s to 47.4 s, so it is kept. A cProfile of one recall miss puts the
time in `replay_located` framing and the `_read_s` / `unpack_episode` decode of 785k episodes (54 opens for the
whole walk). Piece 2's time cost is close to its design estimate; the "per-record Python work" open question
in the correction above is closed by this re-measure. Speeding up the recall-miss decode (an episode index,
the research thread's suggestion) is a later piece, not owed here.

## Owner-machine block B (2026-12-05: the full brain on copies of the real lake, 7,998,985 records, 3.46 GB)

Old = piece 1's head 1b897f6c, new = PR 22 at 2cfd720c. Warm cache only: there is no cold-cache figure
without a reboot.

| measure | old | new | change |
|---|---|---|---|
| boot, `make_brain(persist=True)` | 128.2 s | 164.4 s | +36 s (+28%) |
| RSS after boot | 6,213 MB | 1,360 MB | 4.6x less |
| peak working set at boot | 6,292 MB | 1,361 MB | 4.6x less |
| full lake replays during boot | 9 | 7 | strict pass 1 and 3 strict re-walks on both; BinLog opened once; catch_up rebuilt 0 times |
| nights%4 sleep tick | 3.3 s | 7.6 s | +4.3 s |
| peak after that tick | 6,294 MB | 1,720 MB | +360 MB during the tick |
| replays in that tick | 2 | 1 | |
| facts held by the tick / `GoalStore._events` | 30,452 / 0 | 30,452 / 0 | same |

**Where the time goes.** Fewer walks, more time: each walk now reads the disk instead of the retired resident list.
The resident list cost 0.2-0.6 s per pass; one full walk from disk with framing and decode costs about 3-9 s
(the bare framing walk measured 3-4 s; the deep-recall walk with episode decode about 9 s). Seven walks at about
5 s is the +36 s, and one decoding walk is the +4.3 s on the sleep tick. This is the price section 0 named for
dropping the resident copy (a disk pass per walk instead of a memory pass), not a defect in the walk.

**Weighed against the scale goal (millions to billions of neurons).** Both builds grow linearly with the lake, in
different resources:

- **Old:** 590 B/record of RAM for the life of the process. At 10x today's lake (80M records) that is about 47 GB
  resident, and at 1e9 records about 590 GB. It stops booting on any machine long before the scale goal.
- **New:** 16 B/record of RAM (1.3 GB at 80M records, 16 GB at 1e9), and boot time of about one disk walk per walk
  site. At 80M records seven walks are about 6 minutes; at 1e9 they are over an hour.

So the new build moves the limit from RAM, which is a wall, to boot time, which degrades. Neither scales on its
own. What scales is not walking the whole lake at boot: cut the walk count (piece 1's walk cuts) and then a
checkpointed boot plus an episode index. That is the neuroscience research thread's recommendation, and it reads
only what changed since the last checkpoint.

**Recommendation: no fix in piece 2, and an owed row.** Going back to a resident copy to win back 36 s would
re-impose the 590 B/record wall, and reading the walks into memory once and sharing them is the same thing under
another name. The cheaper steps (fewer walk sites, then a checkpointed boot) belong to piece 1 and to a later
piece.

- OWED ROW J2-O1 (dated 2026-12-05): boot walks the full lake 7 times. Each walk costs about 5 s per 8M records
  from disk. Target: one walk (pass 1) plus reads that seek, then no full walk (checkpointed boot plus episode
  index). Owner: piece 1 (walk cuts), then a new piece (checkpoint).
- OWED ROW J2-O2 (dated 2026-12-05): the nights%4 sleep tick walks once from disk (+4.3 s per tick, +360 MB
  transient). It falls with J2-O1's index.

If Luan wants boot time held at the old figure now, that is a choice between memory and boot time, and it goes
through research and debate first.
