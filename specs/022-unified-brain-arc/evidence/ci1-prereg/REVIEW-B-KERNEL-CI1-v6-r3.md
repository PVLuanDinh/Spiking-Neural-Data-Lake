# REVIEW-B, KERNEL lens r3: CI1 PREREG v6 (sha256 prefix d5657c47e3ab, verified) (2026-12-03)

Re-checked: 8c(ii)'s replay sequence-number design, the fit-order note, and the pool-reset scope. Checked against
a7b52b6e. Text only.

## Verdict: CONFIRM, with ONE line to add at freeze (no further round)

- **The pseq-per-skipped-event fix is correct against the tree.**
  - `hydrate_transitions` (`growth/neurogenesis_engine.py:274-`) pairs two percepts only when they share one session AND
    `pseq_t == pseq_{t-1} + 1`.
  - `_record_percept` (`brain.py:6334-6347`) already consumes a pseq on every ATTEMPT.

  A replay event that consumes a pseq and writes nothing therefore leaves exactly the gap the existing rule breaks at.
  This is P2-clean: no second chain-break mechanism.
- **The planted no-gap variant is a reachable red.** If the skip consumes no pseq, a live pair spans the segment. That
  is the right control.
- **Inside the process,** a live -> replay transition is covered by `break_chain` at each replayed recording boundary,
  plus the "replay" origin tag. That is consistent.
- **Fit order:** ONE pass over task 1's recordings before task 1's first wake tick. This settles my r2 note.
- **Pool reset** happens only in the one-seed invariance record, never in a counted run. That is correct.

## Line to add (one red, at freeze)

The skip must not trip the sink's failure latch. `_record_percept` holds an all-kind latch: an uncertain failed write
closes EVERY learner kind until reconciliation. The draft also says "today a refused journal write makes observe raise".
So the replay skip needs its own outcome, "skipped, not journaled", which:
- is distinct from refused and from failed;
- never sets `_r2_fault` or the latch;
- never raises in observe.

Add this red: after a replay segment, the next LIVE percepts are journaled (live journal events == live ticks across
the segment), with a planted variant where the skip returns the refusal path and so silences later live journaling.
None of the current reds catch a latched sink, because reopen counts and the no-spanning-pair check still pass when
live journaling has stopped.
