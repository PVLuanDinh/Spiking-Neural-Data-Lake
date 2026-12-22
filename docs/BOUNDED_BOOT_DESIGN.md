# Bounded boot WORKING SET (total memory still grows with the journal; see s4 and r2) -- design r2 (2026-12-04)

Owner: Luan, 2026-12-04 22:53Z, "Yes, design it as its own piece of work" (the option read: boot from a checkpoint plus
a running fingerprint of the history; changes how the replay proof is recorded; reviewed design, about a day of build).
This document is the design only. Nothing is built before two reviews and before Luan is told plainly what changes in
the replay-proof rule (section 4).

Follows F1 (lanes/REMAINING-FIXES.md; commits b8a9d6f3, c9d75d40 on claude/project-thread-mfc9fg), which halved
the per-event cost but leaves boot memory proportional to every event ever written.

## 1. What boot holds today, and what it actually needs
One strict pass (`home.load_episodes` -> `learner_events.scan_learner_events`) materialises, for every journal record:
the event dict, a receipt row (ordinal, tag, length, sha256, byte_end, reason, kind/schema/event_id/session), a
classified row, the eligible id list, and the receipt as JSON bytes (parsed again in `hydrate`, and kept by the brain
as `_r2_receipt`). All of it is O(records ever written).

What the consumers keep after the pass is already bounded:
- `SpikingInteractionLearner.hydrate`: the replay ring (`_REPLAY_CAP` = 64), the authority map (one entry per distinct
  taught utterance, not per event), the cursor, sleep/bout redo effects only after the checkpoint cursor, and the
  prefix digest (already a running sha256 chain, `advance_prefix_digest`).
- the grower (`hydrate_transitions`, CI0 stack `restore_transitions`): the last `buffer_cap` training pairs, the set of
  eligible categories, refusal counts, per-session prototype proof (O(sessions)).
- the reader's identity checks: `seen` (every accepted event_id: O(events)) and `last` (one order).
So the O(events) memory is the materialised list and the receipt, not anything the brain needs afterwards.

## 2. Design: one streamed pass, sinks instead of lists, a digest-chained receipt
Stage 1 (this row):
- **Stream.** The strict pass yields records one at a time to three sinks in lake order: the reader's classification,
  the learner's `hydrate` step, the grower's transition step. No list of events is ever built.
- **Identity without `seen`.** Accepted orders are strictly increasing per pass, so membership of a repeated id is kept
  as a per-session run-length set of accepted seqs (O(sessions + gaps)); sleep redo keys `(sleep_id, tick)` as a set
  (O(sleep events), small). Refusal reasons stay exactly as today (duplicate_id vs seq_regression), proven by the
  identity check below.
- **Receipt as a fingerprint.** The receipt keeps its scalar fields (home, lake, stat records, complete, byte_end,
  final_cursor, next_session, refusal counts, critical ordinals -- refusals are rare and listed in full) and replaces the
  three per-record lists (`rows`, `classified_rows`, `eligible_ids`) with running sha256 chains over the same per-record
  content (row tuple, classification tuple, eligible id) plus their counts. `hydrate`'s check becomes: complete, and the
  chain over the ids it processed equals the receipt's `eligible_chain`.
- **Grower streamed.** `hydrate_transitions` becomes a step function with a bounded tail. Its one non-local rule (D2:
  an event's prototype is proven by a later flush in its session or the boot count of session s+1) is settled per
  session: pending tail candidates and per-(session, category) counts wait until the session's proof is final.
  Output must equal the list version exactly.
- **`_r2_receipt`** keeps the (now small) receipt bytes.
Stage 2 (named, NOT in this row): a durable boot checkpoint carrying a lake byte offset, so boot reads only records
after it. It saves time, not memory, and trusting a stored offset weakens the "verify the whole prefix" property, so it
waits for a measured boot-time problem (P1: measured, not assumed).

## 3. Success criteria, red, control
- **Identity (behaviour).** Old boot vs new boot on the same lakes, compared by value: final learner state
  (`state_dict` canonical JSON), replay ring, authority, cursor, prefix digest, redone count, refusal counts by reason,
  next_session, grower buffer/categories/refusals, and the rearm decision. Lakes: F1's clean 50k and dirty fixtures, the
  R2 test fixtures (teach/turn/sleep/sleep_bout/posed/percept/ctxread), a truncated-record lake (F29), a duplicate-id
  and a seq-regression lake, a checkpointed lake (cursor mid-prefix), a stale-prototype lake (D2), CI0 scoped percepts.
  Equal on every one, or the row stops.
- **Memory (SUPERSEDED by r1 A1 and r2 below).** Boot peak bytes per journal event, slope fit over 5k/50k/500k synthetic events: today about
  3,400 B/event after F1; target <= 64 B/event (only the bounded state plus per-session sets). Final: the locked task-10
  reopen (CI0 rss harness, HEAVY-RUN turn) within 0.25 GiB of the 600-event reopen (1.03 GiB).
- **Reachable red.** The current reader IS the red for the memory criterion (it fails the slope bound by ~50x).
  For identity: mutants that (a) drop the run-length set (duplicate_id relabels to seq_regression), (b) settle D2 at
  session end instead of at s+1's boot count, (c) chain ids in a different order -- each must red the identity check.
- **Control.** The old boot run twice agrees with itself; the slope fit on the old reader reproduces F1's per-event
  figure (proves the meter).
- **Deletion on a null.** If the streamed boot does not meet the slope bound, it is not landed; F1 stands.

## 4. What changes in the replay-proof rule (for Luan, before building)
R2 2.1 (specs/022 evidence r2-typed-replay-hydration.md) says hydrate refuses unless the receipt is complete and "its
`eligible_ids` equal the events' ids". That stays true in meaning, but the receipt would no longer LIST every
record and every eligible id; it would carry a fingerprint (hash chain) of them. What is lost: reading the receipt alone
no longer shows which record had which hash or reason; you re-read the lake to see that. What is kept: the same
refusal rules, completeness, the same prefix digest, every refused record still listed by ordinal and reason, and any
tamper or mismatch still refuses boot. Tests and the replay-hydration instrument that read `rows` /
`eligible_ids` from a receipt are updated in the same row.

## 5. Base, order, ambition
- Base: the CI0 stack (46b9d5b4: it changes `restore_transitions` and the brain's boot) plus F1/F29 commits, because
  the code being made streaming is the stack's. If CI0 lands first, rebase onto main.
- Order: (1) streamed grower step + differential test vs list version; (2) streamed reader + identity sets + chained
  receipt; (3) brain boot wiring + instrument/test updates; (4) slope measurement; (5) locked task-10 run. One change per
  commit, quick tests each, full battery at the end.
- Ambition: picked rung 2 of 3 (streamed, bounded memory, full verification each boot). Rung above (stage 2, offset
  checkpoint, O(new events) time) ruled out: no measured boot-time problem (P1 amendment: measure first) and it trades
  away whole-prefix verification. Outside judge: the old boot as identity oracle, and the locked task-10 RSS run.

## r1 fold (reviewer A, CHALLENGE; reviewer B pending)
- **A1, the log is resident (confirmed, binlog.py `__init__` / `replay`).** A dedup `BinLog` keeps every payload in
  `_seen` (writer dedup) and in `_payloads` (Phase 1a resident copy, measured 2026-10-17: a disk pass costs 2.9-3.5 s on
  the 3.46 GB operator lake, the resident pass 0.2-0.6 s). That is O(lake bytes) for the whole process life, not only
  boot. F1's figures INCLUDE it (the log is constructed inside the tracemalloc window by the first strict read in a fresh
  process; the clean 50k lake is 498 B/record on disk). Re-scoped targets:
  - **This row:** boot's OWN working set (everything above the log's residency) <= 64 B/event, slope fit from fresh
    processes. Task-10 bar restated: reopen peak <= 600-event reopen + log residency (lake bytes + measured per-record
    set/list overhead) + 0.25 GiB.
  - **Named next rung, Luan's tradeoff, NOT in this row:** bound the log itself: dedup by a compact digest set and drop
    the resident list. Memory falls to ~tens of B/record; every boot pass reads the disk again (the Phase 1a cost above).
    Put to Luan with numbers after this row measures what remains.
- **A2, atomicity: two passes.** Pass 1 (verify) streams the lake through the reader only: classification, identity
  sets, chains, completeness, critical records. No learner or grower is touched. Pass 2 (apply) runs only if pass 1 is
  complete: it streams again through hydrate and grower steps and recomputes the eligible chain. Memory stays bounded;
  read time doubles (pass 2 is served from the resident log). Mutant: a critical record planted LAST must leave learner
  and grower byte-identical to today's refused boot.
- **A3, what the chain check catches (stated exactly).** Pass 2's eligible chain must equal pass 1's, and the log's
  stamp (`stale()` fingerprint) must be unchanged across both passes. Caught: hydrate skipping, duplicating or
  reordering an event; a writer landing between the passes; a lake changed on disk between passes. Not caught (same as
  today): a lake rewritten consistently BEFORE pass 1 -- the receipt proves what was read, not what should have been.
- **A4, receipt-list consumers, counted (at a0d28ba4):** learner_events.scan_learner_events (proof rows, eligible_ids,
  classified_rows); interaction_learning.hydrate (eligible_ids check; report's eligible_ids and processed_ids lists);
  brain._r2_may_rearm (compares report processed_ids vs eligible_ids); instruments/replay_hydration (two sites rebuild a
  proof); tests/test_replay_hydration_instrument.py; tests/test_r2_truncated_episode.py; tests/test_r2_p3_percept_transitions.py
  and tests/test_r2_replay_hydration.py (receipt bytes); tests/test_g0c_learner_persists.py (strict scan). The report's
  id lists become chains + counts too. "Updated in the same row" means exactly this list, re-grepped on the build base.
- **A5, D2 lakes added:** a reused session id lake, and a chat-only session whose boot count proves the previous
  session; beside mutant (b).
- **A6, remaining O(life) terms named:** the authority map (one entry per distinct taught utterance) and the sleep-key
  set (one per sleep tick) still grow; slope lakes grow both at realistic rates and their cost is reported separately.
- **Section 4 additions (lost properties):** a mismatch no longer says WHICH record (re-read the lake to find it); two
  boots' receipts can no longer be diffed row by row.

## r2 fold (reviewer B, CHALLENGE on r0; r1 already took the two-pass choice)
- **B1, atomicity registered:** two streamed passes, BOTH under `log._lock` (writers frozen, as the strict read does
  today), with the stat record AND the log stamp required unchanged between pass 1 and pass 2. Checks today's hydrate
  makes before touching state (complete, chain, saved-cursor membership, checkpoint prefix digest at the saved cursor)
  all come from pass 1, so pass 2 starts only on a passed verdict. Mutant: a lake that goes incomplete at its LAST record
  must leave learner and grower byte-equal to their PRE-BOOT state (and equal to today's refused boot).
- **B2, independent chains:** the reader's eligible chain is computed in pass 1 from its classification; hydrate's
  processed chain is computed in pass 2 from the ids it actually applied, in its own object, never reading the reader's.
  Mutant (d): hydrate reuses the reader's chain object -> must red (a skipped event then goes unseen).
- **B3, consumer list with new forms** (re-grepped on the build base before the rule lands):
  - receipt `rows`, `classified_rows`, `eligible_ids` -> `rows_chain`/`rows_count`, `classified_chain`, `eligible_chain`/
    `eligible_count`; refused rows and critical ordinals stay listed in full.
  - `hydrate` check `proof.eligible_ids == ids` -> pass-2 processed chain == receipt `eligible_chain` and counts equal.
  - `hydrate` report `eligible_ids`/`processed_ids` -> chains + counts; `brain._r2_may_rearm` compares those.
  - g5 fold "verify at saved_cursor, report at expected": `prefix_digest(events, saved_cursor)` becomes the running
    prefix-digest value captured in pass 1 when the stream passes `saved_cursor` (absent -> the existing "cursor is not in
    the eligible prefix" refusal); the report's `prefix_digest` is the value at `expected` (the final eligible order).
  - `brain._r2_receipt`: keeps the (now small) receipt bytes; test_r2_replay_hydration reads its sha only.
  - instruments/replay_hydration (drop-events patch rebuilding `eligible_ids`; the no-hydration stub's empty list) ->
    rebuild the chain over kept events; tests/test_replay_hydration_instrument.py follows.
- **Section 4 additions:** the proof moves from list equality to agreement between two independently computed hash
  chains, and that independence is what keeps it a proof; refused records stay listed, so the receipt still grows with
  refusals ever (rare by design).
- Severity note (B): F29 is corruption inside an intact frame, not a power-loss tear (frame tears are repaired by
  `_repair_torn_tail`); medium priority. REMAINING-FIXES already says so.

## r2 final adds (A text fix; B three adds). Both reviewers: no further round after these.
- **Measurement method (A).** In each fresh process: build the log first and measure its residency R (tracemalloc right
  after `home._log()`), then run the boot; report (boot peak - R) per event; fit the slope over 5k / 50k / 500k events.
  R MEASURED on the clean 50k lake: 594 B/record = 1.19x lake bytes (498 B/record on disk) -- `_seen` and `_payloads`
  share the payload objects, so R is ~1.2x lake, not 2x.
- **B-add 1:** saved-cursor membership and the checkpoint prefix digest AT the saved cursor are verified in PASS 1
  (the learner's saved cursor is pass 1's input). Mutant: a digest mismatch at the cursor leaves learner and grower
  state untouched.
- **B-add 2:** mutant (d) named and planted: pass 2 reusing pass 1's chain object or value instead of recomputing must red.
- **B-add 3:** remaining O(life) terms: authority map, sleep-key set, and refused records listed in full (receipt is
  O(refusals ever)).
- **Section 4, plain sentence (A):** After this change the brain still holds the whole journal in memory, about 600 bytes
  per event (measured: 1.2x the journal's size on disk). This row removes the extra boot cost on top of that: today,
  after F1, boot's peak is about 2,800 bytes per event above the journal itself; the target is at most 64. Making memory
  truly stop growing is the next step (bound the log: dedup by digest, no resident copy), and it costs about 3 s of extra
  disk read per boot pass on today's 3.46 GB operator lake (2026-10-17 measurement): Luan's call.

## r3 note (for the review of 65b9de7a; deltas from the acked r2 text, as built)
- **Lock window.** Pass 1 (`home.strict_episode_pass`) runs wholly under `log._lock` with the stat record
  checked start/end, as today. Pass 2 is NOT under the lock: a lock held inside a generator across yields stays
  held if the consumer raises mid-walk (the suspended generator keeps it), and hydrate's redo effects run inside
  those yields. Instead every re-walk (`home.strict_episode_replay`) reads exactly pass 1's `rows_count` records
  and checks `prefix_sha256` over their payloads at the end of the walk. A writer appending meanwhile is harmless
  (only the verified prefix is read); a rewrite or on-disk change makes the walk raise. r2 B1 asked for "stat and
  stamp unchanged between passes"; this replaces that with a content proof of the same prefix.
- **Pre-mutation checks.** r2 B-add 1 put saved-cursor membership and the checkpoint digest in pass 1. As built,
  the learner's `hydrate` does its own VERIFY walk first (id chain vs the receipt's `eligible_chain`/count, cursor
  membership, digest at the saved cursor) and only then the APPLY walk; the brain did not have to load the
  checkpoint before the scan. Same property (nothing changes before every check passes), one extra walk.
- **Independent chains (B2).** The learner's processed chain is computed from the ids it applied in the apply
  walk, in its own variables, and compared at the end (`_r2_may_rearm` compares processed vs eligible chain+count).
  Mutant (d) (trust the receipt's chain) reds `tests/test_bounded_boot_read.py`.
- **Grower placement.** The grower is not fed inside pass 2. The brain keeps the `StrictEvents` object (small) and
  `_attach_percept_transitions` walks it later; that walk is bound to the verified prefix by count and payload digest
  (option "re-read later" of the advisor's two). `restore_transitions` mutates only after `hydrate_transitions`
  returns, so a raised walk leaves the grower untouched. Its docstring's "no second lake read" was updated.
- **Re-walk cost.** A re-walk skips what pass 1 proved (per-record sha256, canonical re-encode); records pass 1
  refused are skipped by ordinal.
- **Walk count is 5, not 2:** pass 1, learner verify, learner apply, grower pass 1, grower pass 2. Measured on the
  50k-event lake with the log resident: boot read 21 s (new) vs 8.6 s (old). For piece 2 (no resident log) each
  walk also pays a disk read, so the count matters; the cheapest cut is moving the cursor check into pass 1
  (r2 B-add 1 as written), saving one walk.
- **F1 is now dormant (P3):** nothing retains the event dicts, so the per-pass string memo and its `is` test buy
  nothing. To be retired in its own commit; reviewers who acked F1 are told here.
- **Memory (step 4, tracemalloc, fresh process, above the log's residency R):** old 2,742 / 2,704 B/event at
  5k / 50k events; new 675 / 67.5 B/event, i.e. a constant ~3.4 MB (slope ~0). 500k: pending.

## r3.1 deltas (2026-12-05, heads d44635c8, 692e52c9, f4e09445)
- **Pre-mutation checks are back in pass 1 (r2 B-add 1 as written; 692e52c9).** The brain loads the checkpoint
  first and passes its saved cursor to the scan; pass 1 records `cursor` and `cursor_prefix_digest` (the canonical
  prefix digest at that cursor, None if the cursor is not an eligible event) in the receipt. `hydrate` checks the
  receipt's completeness, that it was taken at the saved cursor, membership, the binding and the digest, all before
  any change, then walks ONCE: the ids it applies are chained in its own variables and compared with the receipt's
  `eligible_chain`/count at the end (B2 unchanged). A failure there leaves a staged learner that the brain discards.
  Pinned by `test_checkpoint_is_checked_against_the_scans_own_cursor_digest`; mutants "receipt cursor not compared"
  and "digest recorded at every event" both red.
- **Walk count is 4, measured at runtime** (f4e09445, `tests/test_bounded_boot_walk_count.py`, a spy over a real
  `make_brain(persist=True)` reopen): pass 1, learner apply, grower fold, grower settle.
- **Grower cut held.** The grower's fold needs the percept width and the arm learner's durable `n_units`, which are
  restored after `_r2_boot` (arm checkpoint, then the attach). Riding pass 1 would reorder `Brain.__init__`; riding
  the learner's walk would couple the grower's proof to the hydrate stubs the replay-hydration instrument uses.
  Decided with the coordinator: measure after piece 2's kind-check-before-decode lands, then decide.
- **F1 retired** (d44635c8): the per-pass string memo and its test are gone.
- **Mixed journal (A1/B2), tracemalloc above R, fresh process:** 8k events: 452 vs 2,911 B/event held (new vs old);
  80k: held 45.2 vs 1,287.6 B/event, boot peak 135.9 vs 2,924.2 B/event, receipt 30.5 KB vs 23.2 MB, both
  restoring 1,000 grower pairs. 800k (new only, 692e52c9): held 6.9 B/event (about 5.5 MB total vs 3.6 MB at
  80k, so about 2.6 B per added event), boot peak 128.7 B/event, receipt 304 KB. The PEAK stays near 130 B/event
  because every walk re-runs the classifier, whose seen-ids (gaps) and sleep-key sets grow with id gaps and sleep
  ticks during that walk and are freed at its end (traced with tracemalloc at 60k of 80k: decoded sleep_id strings
  held by the sleep keys, plus the run-length set). This synthetic journal is sleep-tick heavy, so it is close to
  the worst case of that term. The held bound is O(sessions + id gaps + refusals ever +
  sleep ticks), not O(1): a journal with many id gaps or refusals grows with them.
- **Identity, old vs new by value:** IDENTICAL on clean50k, dirty2k, dup, mixed, percept, trunc, including the
  checkpoint and bad-digest cases, after every change above.
