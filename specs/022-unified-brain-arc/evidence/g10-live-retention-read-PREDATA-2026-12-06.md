# G10 live-lake retention read (read-only, on a copy): pre-data text r3 (Dec 6), CONFIRMED by A+B (r2's two pins and r3's replay pin folded); the run waits for Luan's go

r1 follows the corrected finding of Dec 6 in the testbed plan's findings list (ruled by A+B after the brain.py
owner's code reading, landing f5a20711, PR 48 71f9767d). On the live posed path no record of held values,
answers or a freeze row exists for a solved posed problem; "solved" stores only the reader's line stamp. Sleep
does not touch posed actors. One path moves a solved problem: chat teach or turn -> `_apply_turn` ->
`_g9_sync_context` -> `sync_actor_context`, which installs chat-updated output weights into a PUBLISHED actor's
grown units without checking solved status. r0's "solved = growth-loop ledger state SOLVED" is replaced below.

Asked by reviewer A; text for A+B before anything runs. The steps 6-8 owner (who owns the red and the
solved-gate design row) runs it on Luan's machine, never in the cloud. It measures; it decides nothing, changes
nothing and fills no rung.

## Precondition, tested first (the steps 6-8 owner's journal note, Dec 6 00:46Z)

Likely vacuous on the live lake today. The landing branch (f5a20711) has no "solved" op, so no live build could
have journaled one. The read-only byte scan of brain_lake.bin on 2026-12-05 (recorded in the posed_problem.py
state_dict comment) found 0 posed carriers at any schema. Expected: 0 solved posed problems, 0 syncs after a
solve. So the read first counts, on the copy, the posed_problem events and the solved events. If either is 0,
the drift row reads "NOT MEASURABLE ON THIS LAKE", never "no drift". The description section below still runs
if any posed actor exists.

## Copy only

- The live home (its directory, including brain_lake.bin) is copied byte for byte to a fresh scratch directory;
  the read runs with NORD_HOME set to the copy and refuses the live path in code (home.assert_not_live_home).
  The live home is never opened for writing.
- The SHA-256 of every live-home file is recorded before the copy and again after the read. Any difference stops
  the read and is reported.
- Only counts, problem ids and weight-change sizes leave the machine. No problem text, conversation or weights
  are pushed. The copy is deleted only by Luan.

## What counts as "solved" (r2: A+B's conditions, union)

Source order, fixed now (A), applied per actor, and the note says which source applied to each actor:
1. the PR 48 solved stamp (the reader's line stamp written at solve), if the lake carries it for that actor;
2. otherwise the grower ledger's SOLVED attempt row for that problem, if one exists;
3. otherwise "solved status unrecorded".

"Solved" is never inferred from today's read (B): that would be a check fitted after the fact.

Source 2 is KEPT (both reviewers, Dec 6 00:45Z; the open flag is closed), with two pins: it counts only
when the ledger's SOLVED row names exactly that actor's posed problem id (both); and if a later retire row
exists for that problem, the actor drops to source 3 (B).

The problem definition and seed come from the actor's saved state. If either cannot be recovered, the actor is
NOT READABLE, with the reason, never guessed.

Where no record of the solve exists (source 3) for an actor, its drift part reads "NOT READABLE: no solved
record on this lake" (B). It states no retention or drift claim, because never-learned and forgotten cannot be
told apart (A).

## What "still reads right" means (now; no solve-time record exists)

The brain is booted from the copy as it boots today, with no wake tick, sleep, teach or turn before the read.
Each solved problem's taught items are re-read once, learning off, through the posed read path (tp.read_split
on the problem's validation split, read index 0). Each problem is scored by tp.solved, every probe answered
right, the predicate that recorded the solve. The future split is read the same way and reported beside it.
Each read is made twice; any differing answer makes that problem REFUSED (non-deterministic read).

## Split and the chat path

- Every solved problem is classed by whether its actor was ever published to chat (from the copy's records).
  R and N are reported separately for published and never-published actors.
- Publication is read from the journal alone (owner's code reading, PR 48 brain.py:6376). Every posed event
  (bind/teach/read/solved/admit) calls `_g9_publish_context` on its own actor after apply. So the published
  problem after any event is the pid of the last posed_problem event, minus a refusal or boot withdrawal, which
  the ledger records.
- For published actors, the count: chat teach/turn events after a solved event while that pid is still the last
  posed event. "Solved" is journaled as a posed_problem event, so this comes from event order.
- For published actors, the SIZE of the out-weight change those syncs made: NOT in the journal (events carry
  source, target and provenance, never weights). It is measured by deterministic REPLAY of the journal on the
  copy, through the hydration path, which re-runs the same effect body and `_g9_sync_context` per chat event.
  Diffs between checkpointed carriers are not used: they only resolve at checkpoint granularity. Reported per
  actor: the largest and the summed absolute change of its grown units' output weights, from the solved event
  to the end. If replay cannot be run on the copy, this is NOT READABLE. The replay counts only if it
  reproduces the copy's last saved carriers byte-identical (B's pin); if not, the size is NOT READABLE.

## Description for every posed actor (reported whatever the source; claims nothing)

Every posed actor on the copy, solved-recorded or not: its taught items re-read now (learning off, each read
twice; any difference REFUSED), "R of N right now" per actor, published vs never published, and for each
published actor its total chat syncs (with no "after solve" split where no solved record exists). Description
only: no retention or drift statement is made from it.

## What is reported (no label decides anything)

- For solved-recorded actors only: N solved (with the source per actor), R still right on validation, R_future; each split by published / never published; the ids that no
  longer read right; NOT READABLE and REFUSED counts with reasons; sync counts and weight-change sizes per
  published actor.
- If N = 0: "no solved posed problem on the live lake; nothing to read."
- Wording fixed now: "on <date>, R of N solved posed problems on the live lake still read right (copy, one
  read); published: R_p of N_p; never published: R_u of N_u". Never "the brain forgets" or "retains" from this
  alone; one snapshot, not a rate.

## Owed before it runs (the steps 6-8 owner, from code on Luan's machine)

How the solved stamp and the published-to-chat fact are read from a restored actor; whether sync events or
at-stamp output weights are recoverable from the lake; that booting from a copy runs no wake tick, sleep, teach
or turn before the read. If the stamp or the boot condition cannot be confirmed, the read does not run, and that
is reported.

## Sample size (P1)

A one-time descriptive read, not a test. measured SD: none. effect: none claimed. target: every solved posed
problem on the live lake (N, whatever it is). looks: one. spending: none. futility: not applicable
(descriptive). cap: one read of each problem (two for the determinism check).
