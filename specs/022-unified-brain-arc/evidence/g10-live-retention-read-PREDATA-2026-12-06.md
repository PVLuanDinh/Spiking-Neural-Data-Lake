# G10 live-lake retention read (read-only, on a copy): pre-data text DRAFT r0 (Dec 6)

Owed by the dated finding of Dec 6 in the testbed plan's findings list (the live posed path has no held
snapshot and no freeze row; drift on the live lake is unmeasured). Asked by reviewer A; text for A+B before
anything runs. It runs on Luan's machine, never in the cloud. It measures; it decides nothing, changes nothing
and fills no rung.

## Copy only

- The live home (its directory, including brain_lake.bin) is copied byte for byte to a fresh scratch directory.
  The read runs with NORD_HOME set to the copy. The live home is never opened for writing.
- Check before and after: the SHA-256 of every file in the live home is recorded before the copy and again
  after the read; any difference stops the read and is reported (it would mean something wrote to the live
  home during the read, which the read must not cause).
- The read process refuses the live path in code (home.assert_not_live_home on its own home), and the copy is
  deleted only by Luan.
- Nothing from the copy leaves the machine except the counts and problem ids below. No problem text, no
  conversation, no weights are pushed.

## What counts as "solved"

A posed problem counts as solved if its growth-loop ledger, folded on the copy (GrowthLoop.ledger(problem_id)),
has state SOLVED, i.e. an "attempt" row with solved = true. The ledger is the only source. The seed and
problem definition it was solved under come from the copy's own records (its open row and the actor's saved
state). If either cannot be recovered for a problem, that problem is reported as NOT READABLE with the reason,
never guessed. Problems in any other state are counted by state and not read.

## What "still reads right" means

For each solved problem: the brain is booted from the copy as it boots today, and the problem's posed actor
is restored from the copy's saved state. Then one learning-off read of the problem's validation split is
made through the posed read path (tp.read_split, read index 0). It is scored by tp.solved, the same predicate
that recorded the solve: every probe answered right. No teaching, no sleep, no wake tick, no replay runs. The
future split is read the same way and reported beside it.

The read is made twice. If the two reads differ in any answer, that problem is REFUSED (non-deterministic
read) and reported.

## What is reported (no label decides anything)

- N = solved problems on the ledger; R = how many still read right on validation; R_future on future; the ids
  that no longer read right; NOT READABLE and REFUSED counts with reasons.
- For each problem: its ledger position at solve and the ledger's latest position (how much later learning
  it has seen), so drift can be set against age.
- If N = 0: "no solved posed problem on the live lake; nothing to read."
- Wording fixed now: "on <date>, R of N solved posed problems on the live lake still read right (copy, one
  read)". Never "the brain forgets" or "the brain retains" from this alone. It is one snapshot, not a rate.

## Owed before it runs (the device thread, from code on Luan's machine)

Where the ledger rows live in the lake (record kind) on the live build; how a posed actor's problem, seed and
saved state are recovered on boot; and that booting from a copy runs no wake tick or sleep before the read. If
any of these cannot be confirmed, the read does not run and that is reported.

## Sample size (P1)

A one-time descriptive read, not a test. measured SD: none. effect: none claimed. target: every solved posed
problem on the live lake (N, whatever it is). looks: one. spending: none. futility: not applicable
(descriptive). cap: one read of each problem (two for the determinism check).
