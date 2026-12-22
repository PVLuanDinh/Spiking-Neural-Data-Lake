# The capacity certificate reads the return port's afferents (dated change 2026-12-05)

Status: UNCERTIFIED, on draft PR 23, its own commit, for reviewers A and B. It changes the growth licence's
input, so the first restart of the live brain on a build that carries it is Luan's to approve.

**Re-label, dated 2026-12-06 (A+B ruling):** every diagnosis kind this record reports through `for_brain` or
the live adapter (SEPARABLE on ii.twin, CAPACITY before admission, UNRESOLVED after it) is a certificate on the chat learner (not the taught learner); gate 10. The
posed path teaches the actor's own Part D learner (gate10-certificate-chat-learner-FINDING-1206.md). The readings stand as read; only their label
changes.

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

## The live-adapter fix, built (2026-12-05, own commit on top of the confirmed reader, PR 43 at 6c4df7b0)

`CanonicalGrowthAdapter.diagnose` now reads the code the learner reads: the taught items (the adapter's
pre-frozen teach epoch), plus the grown segment and its return queue taken from the learner's OWN
`_g9_context` by the reader's own parse (`posed_problem._chat_context`); a context holding another problem's
segment is refused. With grown units it passes `taught=(texts, labels)` to the reader, as the reader now
requires. With no context the call is the old one, argument for argument. Rows carry
`growth_loop.GROWN_LICENCE` ("frozen + grown segment licence", scope "canonical-frozen-plus-grown-segment")
when grown units were read, else the frozen-only label and scope.

Reds (`tests/test_certificate_live_probe.py`, a real Brain in a throwaway home, ii.xor, one durable-born unit
admitted through the real ledger and the bound adapter):
1. One queue: the units and the queue the certificate receives equal the reader's parse of the learner's
   context, and the units equal the adapter's segment.
2. Taught items: the texts and labels are the teach epoch's, and `taught=` is that same pair.
3. After the admission the diagnosis leaves CAPACITY; the frozen code alone still reads CAPACITY.
4. Before any admission the diagnosis and its Farkas witness equal the frozen-only door's.

NOT established: "a single-admission run is unchanged" is covered only as far as red 4 plus the code path
(the loop reads the certificate once before its first admission, and again only if the attempt after it does
not solve); a full loop run with one admission and a solve was not compared row for row. On the real Brain
the plasticity stack is on, and the reader is stack-off only, so the post-admission reading here is
UNRESOLVED with the reader's log, not SEPARABLE.

Also in this commit: `separating_witness` uses the reader's `_detached_copy` (every sink set to None on the
copy), so a plain-function sink is not shared either; red
`test_the_frozen_witness_probe_shares_no_plain_function_sink`. (B allowed this to wait for the follow-on
witness amendment; it was built now.)

The first restart of the live brain on a build carrying this commit is Luan's own yes.

## Reviewers' ruling on the live-adapter fix (2026-12-05 10:22Z relay): CONFIRMED by A and B at 9e00246c

Accepted: the stack-on UNRESOLVED after an admission (the reader decides the ending's label, not whether
growth continues); "single-admission run unchanged" by red 4 plus the code path, for a draft.
- **Owed at the final battery (Luan's machine):** the row-for-row comparison of a full one-admission loop run
  before and after this fix (BATTERY-OWED-PR23.md).
- **Red 4 covers both starting cases (B):** a learner with no context (the old call) and a bound learner
  whose context holds zero units (the new argument path); built.
- **For the witness follow-on amendment's list (A):** with no grown units the old frozen-only witness
  (`separating_witness`) still runs on a stack-ON learner with UNBOUNDED probe weights, although the stack
  bounds the weights the learner can reach; a SEPARABLE reading there can name a separator the stack-on
  learner cannot hold. Covered today only by the interim label on branch 4; to be settled in that amendment.
