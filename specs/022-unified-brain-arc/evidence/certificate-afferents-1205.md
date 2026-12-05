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
