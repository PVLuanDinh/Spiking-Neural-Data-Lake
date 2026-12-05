# Checkpointed boot with an episode index (bounded boot piece 3) -- design r1

Status: DESIGN ONLY, for reviewers A and B. Nothing is built. Stacked on piece 2 (PR 22, 6f9d2611).
Closes owed row J2-O1 (7 boot walks) of docs/JOURNAL_OUT_OF_MEMORY_DESIGN.md; J2-O2 (the sleep tick
walk) gets a named slot here but is not in this piece's build.

## 0. Problem, in measured numbers
Piece 2 made boot memory bounded (16 B/record, 1,360 MB RSS vs 6,213 MB at 8M records) and paid in
time: a full boot on the 3.46 GB lake copy reads the whole lake 8 times (the BinLog construction pass
plus 7 walks: `_state_index`, strict pass 1, the interaction learner's hydrate, `load_growth`, two
`hydrate_transitions` walks, `load_episodes`) for 164.4 s. Every walk is O(lake). At 10x that is about
half an hour; at a billion records it is days. Boot must stop re-deriving, on every start, what the
previous start already derived from the same bytes.

## 1. Principle: the checkpoint is a cache of a pure function, never a source of truth
Every boot-time product of the lake prefix [0, E) is a deterministic function of (those bytes, the
deriving code). The checkpoint (CK) stores those products for one E, bound to a digest of the bytes
and a fingerprint of the code. A boot uses the CK only after proving both bindings hold, then walks
the tail [E, end) exactly as today. If any binding fails, the boot does the full walk it does today.
Deleting the CK is always safe; it costs one slow boot. The lake format does not change and the CK
writes nothing into the lake.

## 2. What the CK holds
One sidecar file next to the lake, `<lake>.ck` (written to `.ck.tmp`, fsync, rename; a flat header
plus raw arrays, not sqlite, because the 128 MB fingerprint array is the bulk and sqlite rows would
multiply its load time; LakeIndex stays the precedent for the binding fields).

Header (the bindings, all checked before any section is used):
- `lake_id` (inode + device + file creation stamp), `E` (byte end of the prefix), `n` (records),
  `prefix_sha256` (the existing R2 framed digest = sha256 of file bytes [4, E)), last-frame offset
  and its sha256 (the EpisodeIndex anchor shape).
- `code_fp`: sha256 over the source of the deriving modules (binlog.py, home.py, learner_events.py,
  the episode codec, growth delta codec) plus the Python and numpy versions. Any edit to them = the
  CK is stale = one full walk. Crude, and deliberately so: no hand-kept version number to forget.
- `ck_sha256` over every section byte. A torn or flipped CK fails here.

Sections (each is exactly what one current walk derives over [0, E)):
1. BinLog construction: sorted V16 fingerprint base, tag counts, count, last payload offset.
2. Named state index: name -> (seq, frame offset, fp). Blobs stay in the lake, read by offset.
3. Strict pass 1 receipt at E: `rows_chain`, `rows_count`, `refused_rows` in full,
   `critical_ordinals`, and the classifier state (`AcceptedIds` runs, `last`, `refusals`,
   `max_session`; O(sessions + gaps), already bounded by piece 1).
4. Episode index: per learner kind, (frame offset u64, ordinal u32, fp 16 B) = 28 B per in-kind frame,
   in lake order. Feeds the hydrate walk, both transition walks and `load_episodes`.
5. Growth chain: offset of the latest legacy `_T_GROWTH`, the latest verified FULL delta record, and
   every delta after it (what `load_growth`'s latest-wins rule reads today).
6. (Slot only, J2-O2) fact offsets for the sleep tick's `KnowledgeLog.replay`.

Not held: any consumer's internal state (learner weights, grower, transitions). Consumers keep piece 1's
fold code untouched and are fed the same events in the same order. Checkpointing their state would
need a separate equality proof per consumer; ruled out for this piece (named rung above, section 8).

## 3. Proof that a CK boot equals a full walk
**V-full verification, every boot (recommended, keeps whole-prefix verification).** The BinLog
construction pass, which already reads the whole file, becomes a raw sequential sha256 of [4, E) with
no parsing or decoding, then the normal parsing walk of [E, end). Equality then follows in three steps:
1. Same bytes: the computed digest equals `prefix_sha256`, on the same `lake_id`, with file size >= E.
2. Same function: `code_fp` matches, so every derivation of section 2 over those bytes is what the
   same code would compute now (all are pure: the differential test R1 is the check that they are).
3. Same continuation: the tail [E, end) is walked by today's code starting from the CK state, which is
   exactly the state today's walk holds when it reaches E.

Reading frames later by offset (sections 2, 4, 5) is checked frame by frame: the frame's sha256[:16]
must equal the fp stored beside its offset, else the boot raises as `strict_episode_replay` does
today. A byte change after verification in a frame no consumer reads is not seen by this boot (today it
would be, at the end of the walk that skipped it); nothing consumed it, and the next boot's V-full
catches it. Disclosed, not hidden.

The learner checkpoint cursor (receipt "prefix digest at the saved order") is served in the same raw
pass: the cursor's byte offset is looked up in section 4 before the pass, and the hash object is copied
at that offset. No extra read.

**Rejected as the default: V-anchor** (lake_id + size + tail anchor, O(1)). It would make boot O(tail)
but trusts every byte before E without reading it, which is the whole-prefix verification
docs/BOUNDED_BOOT_DESIGN.md section 5 refused to trade. At billion scale it may become necessary; that
is a later decision (section 7), not this piece.

## 4. When the CK is refused, and what happens then
| Finding | Meaning | Action |
|---|---|---|
| No CK, or `code_fp`/format differs | nothing to reuse | full walk, then write a CK |
| `ck_sha256` fails, CK truncated | the CK itself is damaged | keep it as `<lake>.ck.refused.<ts>`, full walk, new CK |
| `lake_id` differs | consolidation/compaction rewrote the lake | full walk, new CK (old removed: it describes a file that no longer exists) |
| same `lake_id`, size < E | committed records vanished from an append-only file | **refuse boot** (see below) |
| same `lake_id`, digest differs | bytes before E changed in place | **refuse boot** (see below) |

The last two rows are new protection. Today a full walk over a truncated or edited lake boots on it
silently, because nothing remembers what the prefix was. The CK is the first record of that, so
P4b (never forget) says such a boot must not proceed as if nothing happened. Recommended: refuse with a
message naming the first differing 4 MiB block, keep the CK, and allow an explicit operator override
(`NORD_BOOT_ACCEPT_PREFIX_CHANGE=1`) that does the full walk and records the override in `state()`.
Reviewer question Q1: refuse-with-override, or report-and-full-walk?

A refused or critical strict pass (today's refusal) never writes a CK. A boot never runs on a mix of
CK state and partial tail state: the tail walk either completes or the boot fails as it does today.

Audit boot: every 16th CK boot (counter in the CK header) also does the full walk and compares every
section and every consumer's fed event stream digest. On mismatch: report loudly, boot on the full-walk
result, keep the bad CK as `.refused`, write a fresh one. This guards against a CK writer bug that the
bindings cannot see (a wrong CK written over correct bytes). Q2: cadence 16, or every boot on a
debug env only?

## 5. Interactions
- **Consolidation (`consolidate`, every 8th night) and piece 2's streamed compaction** write a new file
  under a new inode. The CK no longer binds, the next boot is a full walk and writes a fresh CK. Later
  (named, not built): compaction writes the CK for its own output, since it already walks every kept
  record.
- **When a CK is written**: at the end of every successful boot whose tail walk was non-empty (cost
  ~1 s at 8M, one file rename). Not during the run: a long-running process does not move E, so the next
  boot walks what it appended. A sleep-time CK write is a later option if tails grow large.
- **B8 write guard.** The guard's question is "was a saved record read and adopted, or is none saved".
  The CK must never turn "present" into "absent": `load_named_state` resolves the name in section 2,
  then in the tail walk (latest wins), and reads the blob by offset with its fp checked. A name the CK
  lost would make a present record look absent and let a write through; R6 and the audit boot are the
  reds for exactly that.
- **Two writers (B8-O2)**: two processes may each write a CK; rename makes either one whole, and each
  binds only its own E. Harmless.
- **The live brain**: the first boot of this build on Luan's machine writes `brain_lake.bin.ck` into the
  live home (no lake byte changes). That boot is already Luan's call under the live-restart rule;
  the ask will name the sidecar. All measurements are on a lake copy by the journal device thread.
- **Off-switch**: `NORD_BOOT_CHECKPOINT=0` = today's full walk, no CK read or written.

## 6. Cost
Assumes the copy's 432 B/record and that most records are episodes (worst case for section 4).

| | 8M records (now, 3.46 GB) | 80M (10x, ~35 GB) | 1e9 (~430 GB) |
|---|---|---|---|
| CK size | fp 128 MB + episode index <= 224 MB + small = <= ~360 MB | <= ~3.6 GB | <= ~45 GB |
| CK boot reads | 1 raw pass of the lake + CK + in-kind frames | same | same |
| raw verify (IO-bound, ~1 GB/s) | ~4 s (one walk measured 3-4 s) | ~35-45 s | ~7 min |
| full-walk boot today | 164 s (measured) | ~30 min (linear) | ~10 h |
| fp base in RAM (exists since piece 2) | 128 MB | 1.3 GB | 16 GB |

Estimate for 8M, to be measured: construction 16.4 s -> ~6 s; boot 164 s -> raw pass + CK load +
decoding the in-kind frames only (the consumer folds stay O(learner events)). Pre-registered bar: the
CK boot is <= 50% of the full boot on the 8M copy, else the piece is not landed (deletion on a null).

The walls at a billion, none created by this piece but all made visible by it:
1. The fp dedup set (16 GB). Fix options: segmented on-disk sorted runs, or dedup scoped per segment.
2. V-full is O(bytes) per boot (~7 min). Going below it means trusting sealed segments (per-segment
   digests verified once, then trusted), a weakening of whole-prefix verification. Needs its own
   research + debate round under P4b before anyone builds it.
3. Consumer folds are O(learner events) per boot. The rung above is consumer-state checkpoints with a
   per-consumer equality proof.

## 7. Reds (each with the mutant that must make it fire)
- **R1 differential**: fixture lakes (fresh, with refused rows, with growth deltas, with named states
  before and after E) booted with CK and with `NORD_BOOT_CHECKPOINT=0`: BinLog count/tags/last/fp set,
  every named state, the strict receipt, each consumer's fed event-stream digest and final state are
  byte-identical. Mutant: drop one offset from section 4.
- **R2 pre-E corruption** (the research note's red): write a CK, flip one byte in a record before E;
  boot refuses (Q1) and names the block. Mutant: skip the raw verify.
- **R3 truncation below E** on the same inode: refuses. Mutant: accept size < E.
- **R4 damaged CK** (flip, truncate, wrong `code_fp`, wrong `lake_id`): full walk, state equal to R1's,
  `.refused` copy kept. Mutant: use the CK without checking `ck_sha256`.
- **R5 consolidation**: consolidate, reboot: full walk, new CK, equal state.
- **R6 B8**: named states saved before E, after E, and overwritten after E; every `load_named_state`
  equals the full walk, and the write guard's decision is unchanged. Mutant: CK omits one name.
- **R7 audit**: plant a self-consistent but wrong CK (correct bindings, one offset missing); the audit
  boot reports it and boots on the full walk.
- **R8 read-after-verify**: flip an in-kind frame after the raw pass, before its offset read; the fp
  check raises. Mutant: skip the per-frame fp check.
- **Control**: two full-walk boots agree (exists); a CK boot twice agrees with itself.

## 8. Build order (one change per commit, quick tests each, full battery at the end)
1. CK file format + writer + reader with bindings (unit tests, R4).
2. Raw verify in BinLog construction + section 1 + tail walk (R2, R3, R1 for BinLog).
3. Sections 2, 3, 5 (R6, R1 for state index, receipt, growth).
4. Section 4 + index-fed `strict_episode_replay` and `load_episodes` (R1 full, R8).
5. Audit boot (R7), consolidation (R5), off-switch.
6. Measurement on the 8M copy by the journal device thread; bar in section 6.

Ruled out: CK records inside the lake (would mix derived and authoritative data and grow the lake with
caches); checkpointing consumer internals in this piece; V-anchor by default; a hand-maintained CK
version number instead of `code_fp`.

## Questions for reviewers
- Q1: in-place prefix change or truncation below E: refuse with operator override (recommended), or
  report and full walk?
- Q2: audit cadence: every 16th CK boot (recommended), or another figure?
- Q3: is `code_fp` over whole module sources too coarse (home.py changes often, each change = one
  full walk)? Recommended: accept it; a narrower fingerprint is a later optimisation.

## r2: joint text decided by reviewers A and B (three rounds, 2026-12-05), in build order
This section supersedes r1 wherever they differ.
1. **Torn-tail fix first, own commit** (an exposure on today's build). Frames carry no checksum, so one
   damaged length field mid-lake reads as a torn tail and the next construction truncated everything
   after it; r1's override ("does the full walk") would have done it on purpose. Now `append` and
   `extend` enforce a pinned frame cap `_MAX_FRAME`; the boot pass truncates only when the unreadable
   remainder is smaller than one capped frame, after copying the cut bytes, fsynced, to
   `<lake>.torn.<offset>`; otherwise `TornFrameRefused`. A crashed bulk `extend` that leaves more than
   one capped frame unreadable refuses (the safe direction). The cap must sit above the largest frame
   any writer produces today; it is chosen from a read-only read of the owner lake copy's largest frame
   (`max_frame.py`), and is 256 MiB provisionally. A high cap leaves an end zone where mid-file damage
   still reads as torn; the sidecar copy is what makes that zone recoverable. Red: flip a length field
   mid-lake, file size unchanged. No build truncates below a known E under any flag. Built: 6ab53234.
   **Fold (both reviewers' conditions, follow-up commit):** a declared length above the cap is proof of
   damage and refuses wherever it appears, whatever the remainder; `extend` checks every payload's type
   and size before writing any; a save refused for size is counted (`cap_refused`) and reported, and a
   save above 1/8 of the cap is reported so the cap is revisited before it refuses. Brain-level red
   (4742e1fa): a persisting brain on a home with mid-lake damage does not come up, lake bytes unchanged.
   **Cap set to 64 MiB** from the owner copy read (7,998,985 frames, remainder 0 B; largest 243,941 B,
   tag 0x07 named state, in the newest 14 MB; 82,088 B before; growth 0x03 29,701 B, delta 0x08
   23,272 B). 275x headroom because a refused save loses state while a cut tail is kept in a sidecar;
   a single state record near 64 MiB at Luan's scale would have to be chunked anyway. D: is NTFS
   (Get-Volume; fsutil needs elevation).
   **Limit, to state in the ask to Luan:** a flip to a smaller, plausible length still mis-frames the
   rest of the file silently (the frames after it decode as garbage or as a short torn tail). Only the
   checkpoint's prefix digest or a per-frame checksum catches that; this fix does not.
   **Lows folded (A+B on 4afa73ea):** refused and near-cap saves are counted process-wide
   (`binlog.CAP_EVENTS`) and surface in `Brain.state()` as `lake_cap_refused` / `lake_cap_warned`.
   The other frame readers (`replay_located`, `read_at`, `rewrite`) do not check the cap, and need not:
   they read only bytes inside the stamped size that construction's boot pass already walked, so
   construction is the gate; `catch_up`, the one reader that adopts bytes the boot pass never saw, now
   returns False on a length above the cap, which hands the decision to a rebuild (the boot gate).
   **Which records are large:** `state_record_sizes.py` (read-only, per 0x07 name) on a 300-tick
   cloud brain shows the nightly skills' `skills/<domain>.npz` arrays at 3.3-6.0 MB (world-kb 5.98 MB),
   none of which appear on the owner copy (largest 0x07 there 243,941 B). So the live brain's first
   nightly-skills save on this code path writes records about 25x the copy's largest; 64 MiB still
   holds them about 11x, and world-kb sits near the 8 MiB report line. Correction: no record tripled.
   The same script on the owner copy shows two different states interleaved in the largest-frame list:
   `interaction_learner.json` (243,941 B, 5 records) and `growing_learners.json` (82,060-82,088 B, 5
   records); no named state grows across its writes. 5 records per nightly state is consistent with
   the 8th-night prune below.
   **For the ask to Luan (B's medium):** after a real power loss, a torn tail will often hold stale
   bytes whose length reads above the cap, so boot refuses where it used to cut, and recovering can
   need the one-shot override. Safe direction, but a crash can now stop the brain until Luan answers.
   **For the restart ask: one-time skills import at first boot** (read-only check on Luan's machine,
   2026-12-05). The live daemon has not run since 2026-10-15 (daemon.watermark lake_bytes
   3,456,242,033, head 7d5efd77, clean). The port that moved skill arrays into lake records is
   bebdd0e2 (Oct 25, on main), so the live home still holds them as legacy files under `skills/`:
   discovered-0/1/2, language, math, physics (0.97-3.57 MB each), open_world (1,867 B), plus
   `language_acq.npz` (24,736 B), about 17.4 MB. The FIRST boot of any post-Oct-25 build imports each
   once (`home._migrate_sidecar`, on first read) as a named-state record: six records of 0.97-3.57 MB,
   4x-15x today's largest frame, then one per studied domain per night. That is a one-time write to
   the real lake and part of the first-live-boot ask.
   **APPROVED by Luan 2026-12-05 17:52Z, own words: "Yes I approve all skill imports".** This covers
   the imports; the first live boot itself, with the other changes it carries, is still asked.
   - *Cap accounting covers it:* the import goes through `save_named_state` -> `BinLog.append`, so
     the cap check and `CAP_EVENTS` apply. All are far under the 8 MiB report line; a legacy file
     above 64 MiB would raise, be counted in `lake_cap_refused`, and stay under its own name
     (`_retire_sidecar` renames only after the record is in the lake), so nothing is lost.
   - *Crash mid-import:* `append` writes the frame in one write plus fsync, so a crash leaves at most
     one partial frame whose length field is the real length (<= 3.57 MB, under the cap) or zeros:
     the next boot cuts it into `<lake>.torn.<offset>` rather than refusing, and since the legacy file
     was not yet renamed, that boot imports it again. Only stale non-zero bytes after a power loss
     could read as an over-cap length and refuse (B's medium above).
2. **One measurement before the first checkpoint commit**: boot with the eight walks merged into one
   pass, same lake copy, keeping piece 2's bounded memory. If it meets the bar (<= 50% of today's boot)
   the checkpoint waits, with a pinned trigger to come back (a boot time on the live lake: a merged pass
   is still a full decode, fine at 8M, about 15 minutes at 10x); if not, the number is the recorded
   reason for the cache. Landing bar measured on a stable code fingerprint.
3. **Changed or shortened prefix: refuse with override**, loud exit code. The override is one-shot and
   bound to the finding (its value is the reported block or digest), recorded durably; the old
   checkpoint is kept. Described as a tripwire, not a never-forget guarantee.
4. **Identity = inode**, with a read-only check of the D: file system and a red that every lake rewrite
   goes through a replace. The hash pass uses chunked reads that close between chunks, identity checked
   at each reopen; if it moved, full walk. On identity mismatch: full walk, old checkpoint kept as one
   capped copy, boot reports what it described (records, E). No refusal there, no new write inside
   consolidation.
5. **Audit**: the first boot using a checkpoint under a new code fingerprint is always an audit boot,
   then every 16th; a battery switch forces it. Every-boot cross-checks: episode index counts per kind
   equal tag counts; fingerprint count equals n.
6. **Code fingerprint**: whole-module sources; a static red that the import closure of the deriving
   functions is inside the list; plus non-source inputs (registered kinds, strictness flags, env
   switches).
7. **One E for all sections**, captured once, red with a concurrent appender; the checkpoint is
   rewritten only past a pinned tail share; `.refused` and superseded copies are capped; "present but
   unreadable" is distinct from "absent" (R6).
8. **Luan's own yes each time**: the first live boot on the torn-tail commit and on the checkpoint
   build, and every override use on the live home (never under the standing delegation). Backup
   instructions must say that restoring by copy-over trips the refusal.

Losing positions, recorded: not now / report-only (Q1); refusal when a rewrite retires the checkpoint;
a plain every-16th audit without the first-use audit (Q2).

## Owed rows from the torn-tail rounds (dated 2026-12-05, on the scale list; not part of PR 42)
- **CB-O1, named state in pieces.** Whole-snapshot named-state records (`skills/<domain>.npz` at 3-6 MB
  on a cloud brain, `interaction_learner.json` 244 KB) grow with what the brain knows; each save costs
  the full size and the hard stop is a refused save, which is a forgetting event. Write them in chunks
  or as a full record plus changes. Design round with both reviewers before any build.
- **CB-O2, what the first warning triggers** (reviewer A). The first `lake_cap_warned` on any real home
  opens a dated CB-O1 build row for that record, so the response exists before a save is refused.
- **Fact settled from the code (A and B read it differently).** Both are half right.
  `NightlySkills.night()` studies ONE domain per night (`_select`), then `save()` offers every built
  domain's npz, and `save_named_state` skips a byte-identical blob, so a night writes a full new copy of
  the studied domain (plus `open_world` if its centroids moved), not all four (B's 20-25 MB/night
  assumed all four). Superseded copies are kept until the night block's `klog.consolidate` on
  `_nights % 8 == 0`, whose `_prune_state_history` keeps only the last record per name (A). So between
  prunes up to 8 copies of the studied domains accumulate (about 8 x 6 MB at today's sizes), and a
  refused or skipped consolidation night lets them accumulate further.
  **Provenance (reviewer B's check):** the prune is pre-existing behaviour on main, introduced by
  0abf1583 (2026-08-05, "_T_STATE prune"); the every-8th-night cadence is on main too (oldest
  surviving commit 62a7cdf3, 2026-09-29, which moved the engine modules). The stack (PRs 20, 22, 42)
  does not add or widen any drop: piece 2's M1 turned `_prune_state_history` into a generator over two
  walks of one snapshot with the same rule (the last record per name survives, unparseable records
  kept, nothing dropped if the retention label states no SUPERSEDED exemption), and records appended
  during the compaction are carried over whole by `rewrite(since=snap)`.

## Item 2 result: merged-pass estimate (2026-12-05, journal device thread, fresh copy of the 8M lake)
Run 3 (`boot_walk_costs.py` at PR 22 head 6f9d2611, 7,998,985 records, lock 17:38-17:54Z, live home
untouched). The instrumented boot took 788 s against Block B's uninstrumented 164 s: the harness ran a
stack walk on every decode (about 2.1M calls) outside the timed spans, so the script's printed estimate
(103%) is not usable. The timed spans themselves are usable:

| per walk | read | decode + peek |
|---|---|---|
| `_state_index` | 7.8 s | - |
| strict pass 1 | 7.8 s | 4.8 s (784,868 episodes) |
| hydrate | 6.6 s | 3.2 s |
| `load_growth` | 5.9 s | - |
| `hydrate_transitions` x2 | 17.5 s | 9.3 s |
| `load_episodes` | 10.3 s | 6.7 s (784,868) |
| total | 55.9 s | 30.0 s |

One bare read walk is 6.9 s. A merged boot keeps two passes (verify, then one apply pass feeding every
consumer; piece 1's atomicity rule) and still decodes every episode twice (verify 4.8 s, apply 6.7 s,
since `load_episodes` reads every kind): 164 - 85.9 + 2 x 6.9 + 4.8 + 6.7 = **about 103 s, 63% of
today's boot**. Even an idealised single pass (no separate verify) is about 92 s, 56%. Both miss the
<= 50% bar: the remaining ~78 s is construction (16 s) and the consumer folds, which a merged pass cannot
remove. **Reading: the merged pass alone does not meet the bar; this number is the recorded reason the
checkpoint is needed.** Confirmation rerun owed at a later lock turn with the fixed harness
(`boot_walk_costs.py` sha256 b2d2a0f41034: decodes attributed to the running walk, no per-call stack
walk; cloud check: instrumented 6.4 s vs 5.8 s uninstrumented on a small lake).

**Record (A+B, 17:59Z):** the 63% figure is an estimate from timed spans, a named deviation from the
signed item (which asked for a measured merged boot), accepted by both reviewers on a bound: about 78 s
lies outside the walks, plus at least one read (6.9 s) and one episode decode (4.8 s), so no merged boot
is under about 90 s against the 82 s bar; harness overhead can only have inflated the spans, so the
error runs in the safe direction. The fixed-harness rerun stays owed.

## Projected checkpoint boot, item by item, against the 82 s bar (8M copy, from run 3's spans)
The 164 s uninstrumented boot splits as construction about 16.4 s, walk reads and decodes 85.9 s, and a
remainder of about 61.7 s (consumer folds plus boot work that touches no lake: torch, model build; a
fresh empty home boots in 2.6-5 s in the cloud). Run 3 did not time the folds per consumer, so the
remainder cannot be split yet; the fixed harness (sha256 a2f57d730616) now records each walk's wall
span, so fold = span - read - decode per consumer, and "outside every walk" separately.

| item | today | checkpoint boot | basis |
|---|---|---|---|
| construction | 16.4 s | 6-8 s | raw sha256 of 3.46 GB (one 6.9 s bare walk is the read bound, hashing overlaps) + load 128 MB fp base |
| load checkpoint | - | about 0.5 s | fp 128 MB + episode index 784,868 x 28 B = 22 MB |
| `_state_index`, strict pass 1, `load_growth` reads | 21.5 s | about 0 s | served from sections 1-3, 5 (tail only) |
| strict pass 1 decode | 4.8 s | 0 s | receipt state in section 3 |
| hydrate read + decode + peek | 9.8 s | 2-3 s | read 123,338 in-kind frames by offset; decode 1.5 s kept |
| `hydrate_transitions` x2 | 26.8 s | 5-7 s | 2 x 123,338 frames by offset; decode 4.3 s kept; peek gone |
| `load_episodes` (boot reads `limit=64`) | 17.0 s | about 0 s | today decodes all 784,868 to keep the last 64; the index reads only 64 |
| remainder (folds + non-lake boot work) | 61.7 s | 61.7 s | unchanged by design |
| **total** | **164 s** | **about 76-81 s (46-49%)** | |

**Reading:** under the 82 s bar, but by 1-6 s, and the largest line is a remainder, the weakest number.
Per the merged rule: nothing past commit 1 until the fixed-harness rerun splits the remainder. If the
rerun puts the projection at or above 82 s, it goes back to both reviewers (add the largest fold's state
to the checkpoint with its own equality proof, or accept a result the bar will call a null). The 50%
bar is not moved. Commit 1's format reserves per-consumer state sections so a fold-state checkpoint
needs no format change.

## Policy correction found on the protocol re-read (2026-12-05, P8 amendment)
r1 section 6 and the projection say a miss at the 50% bar means "not landed, deleted". POLICIES P8
amendment item 2 says a null names its scale and deletion waits for ONE re-test at least 10x larger on
the axis the mechanism scales with. For the checkpoint that axis is lake records (the walks it removes
grow with records; the folds it keeps grow with learner events). So a miss on the 8M copy is recorded as
a NULL-RECORD (records 8M, the boot times, the bar), the module stays off the live path under a
`scale-retest` dormancy entry, and deletion waits for a re-test at >= 80M records (a constructed lake, on
a copy, never the live home). Item 4 still applies: a measured harm (a checkpoint boot slower than the
full boot) is deleted without a re-test. For both reviewers to confirm.

**Conditions on the P8 change (A+B, 18:13Z):** the >= 80M-record constructed lake keeps the live copy's
mix of record kinds (per tag: 0x01 facts, 0x03/0x08 growth, 0x04 episodes by kind, 0x07 named state),
written into the plan before it is built; the bar at the re-test is the same 50%; the dormancy row
carries the scale-retest wording and a dated expiry (tasks.md T140).

## Pins before the rerun (A+B, 18:13Z)
1. **Landing measurement (A).** Both boots in the same lock turn, on the same build and the same fresh
   copy: the full-walk boot with the checkpoint absent (`NORD_BOOT_CHECKPOINT=0`, no `.ck` file) is the
   denominator. Order: one warm-up of each (discarded), then 5 alternating pairs (full, checkpoint);
   the bar is read on the medians. The projected margin (1-6 s) is inside run-to-run spread, so a
   median ratio between 0.47 and 0.53 is reported as undecided and earns 5 more pairs before any
   disposition. After those, the median over all ten pairs is read against 0.50 as it stands, with
   no third extension; above 0.50 is a miss and follows the P8 null path (A+B, 18:17Z). The
   measurement is WARM-CACHE (the copy is read by the warm-ups first); a cold start reads the lake
   from disk eight times today and once with the checkpoint, so the warm figure understates the
   benefit. It is the bar's basis, and the record names the case.
2. **Construction's second weak number (B).** 6-8 s assumes hashing 3.46 GB overlaps the 6.9 s read;
   in one thread the hash can be extra. The rerun harness (`boot_walk_costs.py` sha256 169214b96c15)
   now also times a plain read-only sha256 pass over the lake copy.
3. **Largest fold (A).** Once the rerun splits the remainder, the largest fold is named here; it is the
   first candidate for a reserved `fold:` section. (B, if the margin is tight) hydrate and the two
   transition walks read the same 123,338 frames three times; reading them once is a few seconds.
4. **Checkpoint load, measured (B), replacing "about 0.5 s".** Cloud, 4 cores, warm page cache (the
   file was just written), `read()` plus `section()` of every section, peak RSS by ru_maxrss:
   150 MB file 0.26-0.28 s, peak 169 MB (baseline 18 MB); 1,500 MB file 2.87-3.37 s, peak 1,519 MB.
   One copy of the sections, as the fold below intends; a cold cache adds the disk read.

## Commit 1 fold (A+B)
- Read holds one section at a time and hashes each byte once: the outer digest covers the header only,
  each section is verified against its header digest when `section()` reads it (decided now, before
  anything depends on format 1). Write streams each section once, no joins.
- A digest-clean header of the wrong shape (not an object, missing keys, bad bindings, overlapping or
  duplicate sections, length mismatch) raises `CheckpointRefused`, so boot falls back to a full walk.
- `code_fingerprint` keys each file by its package-relative path, not its base name.
- `keep_refused` keeps the newest copies by modification time (tags are not times).
- New red: an unknown `fold:` section survives a read and a rewrite byte for byte.
- Carried to commit 2 (A): `section()` reopens the file by path on every call. Commit 2 verifies every
  section the boot will use before applying any of them, on one open handle, so a refusal always
  means a clean fall back to the full walk.
