# REVIEW A, KERNEL lens (first kernel review), re-check of CI1 PREREG-DRAFT.v6-DRAFT.md section 0b (sha256 742a70339674...)

2026-12-03. Reviewer A, independent of reviewer B. Text only, no runs; nothing else edited. Code reference: a7b52b6e.

## VERDICT: FIX FIRST (1 blocking item, 1 should-fix)

## Folded as intended
- **K-1:** `_restore_input_map` dispatches on a schema field, and its reds cover reopen identity, a mismatch refused, an
  unknown schema refused, and the default brain byte-identical.
- **K-3:** the width-700 tag passes the journal write, hydration and the codec, with one red per site plus the kept
  unregistered-width refusal.
- **K-4:** the four restored pool fields are named in the store-audit row.
- **K-2:** N and c of PROJ are fit in-stream on task 1 and then frozen.

## Blocking
1. **Skipping replay in the journal must not stitch live pairs across the replay gap at reopen.** 8c(ii) drives replay
   through the wake path "with journaling OFF for every replay event". `_record_percept` documents that "every ATTEMPT
   consumes a pseq, so a refused or failed write leaves the visible gap hydration breaks the chain at".
   - If the replay switch bypasses `_record_percept` entirely, no pseq is consumed and no gap is left. At reopen,
     `hydrate_transitions` can then pair the last live percept before a replay segment with the first live percept after
     it. That is a transition that never happened in-process, where K1's chain break and the replay sat between them.
   - Fix: say how hydration sees the cut. Either (a) every skipped replay event still consumes a pseq, leaving a gap; or
     (b) `break_chain` journals a chain-break marker that hydration honours.
   - Add a red: on a reopened R brain, no hydrated (percept_{t-1}, target_t) pair spans a replay segment. A planted
     variant that skips replay without a cut must produce such a pair.
   - Also name the switch. A Brain-level "journaling off" flag is new code on the wake path. It belongs in the driver's
     commit list, with R-0-style default byte-identity.

## Should fix
2. **Say that the invariance record's reset is a record-only intervention.** 2b's "pool reset at each task start" uses
   `reset_carriers`, which rebuilds the KernelTick (the reason v4.4 rejected it). State that the reset arm exists only in
   that one-seed record and never in a counted run, so the frozen tick rule of the counted runs is untouched.
