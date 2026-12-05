# The capacity certificate reads the return port's afferents (dated change 2026-12-05)

Status: UNCERTIFIED, on draft PR 23, its own commit, for reviewers A and B. It changes the growth licence's
input, so the first restart of the live brain on a build that carries it is Luan's to approve.

## The gap (found by reviewer A in the separability-reader debate, PR 43)

`capacity_certificate.current_keys` computed each grown unit's latency with `latencies(units, r, tau)` and no
afferents, while the real reader (`posed_problem.chat_grown_drives`) calls `segment_psp(..., afferents=aff)`.
Once a return port holds afferents, the contradiction count and the CAPACITY witness (the branches that
license growth) were computed on a code the reader does not use.

## The change

- `current_keys(learner, texts, units=(), afferents=None)` and `diagnose(..., afferents=None)` pass the queue
  to `latencies` exactly as the reader passes it to `segment_psp`. The default (None) is the old behaviour.
- `ArmLearner.diagnose` (G3's instrument) takes the queue from the reader's own parse
  (`posed_problem._chat_context`), so the instrument and the reader cannot disagree about its shape.

## Reds (`tests/test_certificate_afferents.py`, fixture seed 9900)

1. An afferent moves one unit's latency (None -> a spike) and the keys follow; an empty queue changes nothing.
2. The arm's diagnosis hands `current_keys` the very queue the reader parses, on a port holding an afferent
   that changes the reader's segment PSP.
3. A port with no afferents reads the keys it read before (C16's incapable units still read CAPACITY).

## What this does NOT establish, and one finding

- No G3 arm supplies afferents today (`ArmLearner._install` writes empty queues), so no measured result moves.
- **Finding, not changed here:** the LIVE adapter `growth_loop.CanonicalGrowthAdapter.diagnose` calls the
  certificate with `units=()`: it diagnoses the frozen 52-rank code alone, with neither the grown segment nor
  its afferents. On that path the certificate cannot change after an admission (a CAPACITY reading stays
  CAPACITY until the solve or the budget), which is a different licence from G3's instrument (frozen + grown
  segment). Passing the segment and the queue there changes the live growth licence and G9's recorded
  behaviour; it needs its own dated change, the G9 re-cut's owners and reviewers A and B. Reported to the
  coordinator.
- The separability reader (PR 43) is separate; this change does not make UNRESOLVED readable.

## Reviewers' ruling (2026-12-05 09:59Z relay): A and B CONFIRM e6942f38; folds

- **(A, condition) built.** `diagnose` refuses (ValueError "REFUSED") when units are given, no queue is
  passed, and the learner's own context holds a non-empty queue: a caller cannot pass units and forget the
  queue. Red: `test_units_without_the_queue_are_refused_when_the_port_holds_afferents`. A call with no units
  (the frozen code alone) is unchanged.
- **(B) disclosed.** `ArmLearner.diagnose` now parses the context with the reader's own check, so it RAISES on
  a malformed context where it used to read: fail-closed, intended.
- **(B) owed.** When the first real afferent source exists, add a red that a diagnosis KIND changes because of
  an afferent; today's reds prove only that the queue is passed.
- The live adapter's `units=()` call is in reviewer debate; not built.

## Live probe fix (2026-12-05, own commit; found by the join pilot before any data)

`separating_witness` built its probe with `copy.deepcopy(learner)`. On a real Brain the learner is
`Brain._ixn`, whose `event_sink` is a bound Brain method; the Brain holds an RLock, so the copy raised
"TypeError: cannot pickle '_thread.RLock' object". Fix: the copy leaves the sink out
(`copy.deepcopy(learner, {id(sink): None})`); the caller's learner is not touched. The probe only reads the
readout through `route_text`, and with no sink it cannot journal through the brain.
Red (`tests/test_certificate_live_probe.py`, real Brain in a throwaway home, separable problem ii.twin): the
diagnosis returns SEPARABLE (it raised before the fix, reproduced), the brain's sink is never called by the
probe, the learner's weights are unchanged and the lake file does not grow.

Which earlier readings could have run: the probe is built ONLY on the separable branch (no contradiction, no
Farkas witness, no grown units, LP feasible). A `for_brain` diagnosis on a problem the certificate reads
CAPACITY or DATA (ii.xor, C1-d, S0C1 before growth) never reached the copy and ran. A `for_brain` diagnosis
on a separable problem (ii.twin, the A tasks), and so any LEARNING_RULE_DEFICIT disposition through the live
adapter, could not have run on a Brain whose learner carries the sink (since the R2 journaled boundary,
18ca5695). Bare learners (G2's and G3's instruments, no sink) were never affected.

## Live adapter `units=()`: decision and label (2026-12-05 10:03Z relay; A+B, three rounds, both signed)

- The fix (the live adapter passes the grown segment and the queue from the learner's context) is built as
  its own dated commit AFTER the separability reader (PR 43) lands; it does not wait for T6b. Losing position
  recorded: wait for T6b. The first live restart on the build carrying it is Luan's own yes.
- Until then the posed door's result rows carry the label "frozen-only licence"
  (`growth_loop.FROZEN_ONLY_LICENCE`, written into the diagnosis log and the journaled evidence), and no
  disposition, arm number or G9 seed goes through that door. Built now; red in
  `tests/test_certificate_live_probe.py`.
- Reds owed with the fix: one queue; a diagnosis after an admission can leave CAPACITY; a single-admission
  run is unchanged; units and queue come from the learner's context.
- "Build at once if the door can admit on the live home today" does not fire: the read-only grep on Luan's
  machine found no caller that binds the posed door against the live home (daemon at main 9986ca48, its
  shims, startup scripts, the scheduled task; `for_brain` has no caller in src, tools or root scripts;
  `replay_hydration` runs on a fresh home and asserts not-live).
