# F1 compact journal boot read -- design r0 (2026-12-04)

Fixes log entry: lanes/REMAINING-FIXES.md F1. Base: origin/main f37dd1bf (branch claude/project-thread-mfc9fg,
worktree lanes/compact-reader-1204). The boot-read path (home.load_episodes strict, learner_events.scan_learner_events,
interaction_learning.hydrate, binlog codec) is identical on main and on the CI0 stack 46b9d5b4 (the stack changes only
the percept encoder registry and OPTIONAL_SLOTS in learner_events, plus brain.py / neurogenesis_engine.py outside the
read). Build on main; confirm on stack + patch before any land.

## What the memory is (measured, light, 50,000-event synthetic lake, tracemalloc, this worktree at base)
- Held after the strict scan: events 3,058 B/event + receipt bytes 291 B/event = 3,349 B/event.
- Peak inside the scan: 4,979 B/event (receipt rows dicts, its JSON, scan's json.loads re-parse, `classified`, the
  second JSON). hydrate's own `json.loads(receipt)` puts 4,936 B/event peak on top of the held events.
- Cause of most of the held figure: `binlog.unpack_episode` makes fresh key strings for every record (16 keys per
  percept), and every low-cardinality value (kind, schema, encoder, session, valid, split, stream, provenance,
  category, proto counts) is a fresh string too. Probe: sharing keys + those values drops held events to
  **1,492 B/event (-51%)**; also sharing event_id/seq/pseq buys only 76 B more, so they stay unshared.
- Task-10 scale (509,500 events): about 0.8 GB less held at boot. The light check cannot certify the 3.0 / 4.0 GiB
  lines; only the locked task-10 reopen (CI0 rss harness, HEAVY-RUN turn) can.

## Design (simplest that works; two commits, each byte-identical by construction)
1. **Shared strings in the strict pass.** In `home.load_episodes` strict branch, after the existing decode and canonical
   check (decoder untouched, so decode-refusal `cause` text and exception types are unchanged), rebuild each decoded
   episode with a per-pass memo dict (`memo.setdefault(s, s)`): every key, and the values of an allow-list of
   low-cardinality slots. Never `event_id`, `seq`, `pseq`, `x`, `source`, digests. The memo dies with the pass (no
   `sys.intern`, nothing immortal). Strings only, never shared dict objects. Equal values, so events, receipt bytes,
   prefix digest and hydration are unchanged.
2. **One receipt serialization, not two.** `scan_learner_events` takes the proof dict from a private strict helper
   instead of `json.loads(load_episodes(...)[1])`; the public `load_episodes(..., return_receipt=True)` keeps
   returning the dumped bytes from the same helper. Same dict content, `sort_keys` dump, so the final receipt bytes are
   identical; one dumps + one full parse of the rows go away from the scan peak.
Not changed: the receipt contract with `hydrate` (it still parses the receipt), the brain keeping `_r2_receipt`, the
non-strict reader.

## Success criterion, red, control
- Identity (the criterion): old reader (worktree at f37dd1bf) vs new on the same lakes, compared byte for byte:
  receipt bytes; events by pickle and by `pack_episode` bytes; refusals; next_session; hydrate report
  (receipt_sha, prefix_digest, cursor, processed ids) or its refusal text; restored transition buffer. Lakes: clean
  50k (complete, hydrates) and dirty 2k (every refusal path incl. duplicate id, a truncated episode payload, foreign
  tags; incomplete, hydrate refuses).
- Reachable red: a mutant that shares one value wrongly (memo keyed so two different `category` values collapse)
  must change the identity dump; recorded before the real change is judged.
- Control (not the method): the base reader dumped twice on the same lake must agree (the dump is deterministic), and
  the memory probe on the base reader is the before figure.
- Memory: B/event held and peak per stage, before vs after each commit (attribution per commit, not the total).
- Deletion on a null: a commit that does not lower held or peak B/event is dropped.

## Scale limit (said plainly)
This is a constant factor. Boot memory stays proportional to every event ever written (events held, receipt rows,
eligible_ids). At about 1,500 B/event held the CI1-width reopen crosses 4 GiB near 2x task-10's journal instead of
1.5x. For millions of neurons and long lives the next rung is a boot that does not hold every event and every receipt
row (a streamed receipt or a checkpoint + digest-chained receipt). It changes the receipt contract with `hydrate` and
R2's proof semantics, so it is the owner's decision; not built here.

## Ambition record
Picked: rung 2 (share strings + single serialization; byte-identical). Rung above: streamed/checkpointed receipt,
ruled out by the task's own constraint (receipt and replay byte-identical) and by being a contract change the owner
rules on. Outside judge: the byte-identity dump against the untouched base reader, plus the locked task-10 RSS rerun.

## r1 fold + result (2026-12-04, after reviews A and B, both CHALLENGE on the harness, design sound)
- A1/B1 folded: identity compares by VALUE (canonical JSON of events + every value `type is str`, pack_episode bytes,
  transitions by repr of sorted values). Pickle dropped: it memoizes by id(), so a correct change reds it.
- Dirty lake now uses a decodable NONCANONICAL episode (refused as episode_decode_refused) plus foreign tags.
  PRE-EXISTING finding, not changed here: a TRUNCATED episode payload raises `struct.error`, which the strict pass's
  except list (TypeError, ValueError, IndexError, OverflowError, UnicodeError) does not catch, so boot reconciliation
  crashes instead of recording a refusal. Logged for a separate row.
- A3 precondition grep (id(), `is` on values, weakref) over home, learner_events, interaction_learning, binlog,
  neurogenesis_engine at f37dd1bf AND 46b9d5b4: one hit, interaction_learning checkpoint staging keyed by id() of
  learner objects, never of event strings. Holds on both.
- Identity, commit 1 (b8a9d6f3) vs base (pristine f37dd1bf archive): clean 50k and dirty 2k lakes: identity.json and
  receipt bytes SAME; base dumped twice SAME (control); wrong-sharing mutant (memo keyed by (slot, len)) DIFF on both
  (red reached). Unit test tests/test_compact_boot_read.py: green with the change, red without it.
- Memory (50k clean, tracemalloc): held 3,349 -> 1,784 B/event (-47%); scan peak 4,979 -> 3,413 (-31%); hydrate
  parse peak 4,936 -> 3,371.
- Commit 2 DROPPED (deletion on a null, B2 moot): the boot peak is max(scan peak, hydrate parse peak) and after
  commit 1 those are 3,413 vs 3,371 B/event, so removing scan's round trip can lower the boot peak by at most
  ~42 B/event. The hydrate parse is the receipt contract, not touched.
- Projection only (not a measurement): ~0.75 GiB off the 3.224 GiB task-10 reopen, i.e. about 2.5 GiB. Certified only
  by the locked task-10 rerun on the CI0 stack + this commit.
