# REVIEW-B, KERNEL lens r2: CI1 PREREG v6 (sha256 prefix 742a70339674, verified) (2026-12-03)

I diffed section 0b against SECTION-0b-v6-DRAFT.r0.47e60ba92c67.md. The only changes are the folds listed in the
relay. Text only.

## Verdict: CONFIRM (no further round)

- K-1 FIXED. One input-map class with a schema field; `_restore_input_map` dispatches on schema; "ci_in.projection.v1"
  is a ported formula, and input_projection.py is not restored. The four reds are registered (reopen identity,
  mismatch refused, unknown schema refused, default brain byte-identical).
- K-2 FIXED. PROJ's N and c are fit in-stream on task 1 and frozen for tasks 2..10; the false sentence is withdrawn.
- 2b ruling folded: disclose, do not reset. The four restored fields are named (state, acc, tick index, rings), with a
  store-audit CANNOT CARRY row whose red is CI0's R-9'. The one-seed restored-vs-reset invariance record and the planted
  phi->grower stub are registered, with a tripwire if anything starts consuming phi.
- 2c FIXED. The width-700 tag must pass all three width checks (journal write, hydration, codec at 700), each with a
  red; the unregistered-width refusal red is kept.
- 8b: CI0's 750_000-750_999 is added to the collision scan.
- 8c(ii) (from A): the replay store is persisted; replay events are never journaled; the R-L2 ledger is rebuilt at
  reopen; reds for count equality across a reopen and for a planted journaled replay event. This is consistent with the
  tree: `_record_percept` is the only percept journal sink, so a journaling-off path for replay is a harness switch, not
  a second sink.

## Note (one line at freeze, not blocking)

- K-2's in-stream fit needs an ORDER. Either one fit pass over task 1's recordings before task 1's first wake tick
  (deterministic), or a stated running estimate. Neither reaches a scored learner, but the order fixes the pool bytes
  that the 2b invariance record and the reopen-identity red compare.
