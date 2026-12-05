# REVIEW-B, ENFORCER lens: CI1 PREREG v6 section 0b (2026-12-03)

Target: PREREG-DRAFT.v6-DRAFT.md, sha256 prefix 7fdef28f49da (verified on disk). Policies applied: P2, P3, P4b, P4c,
P8 (including the null-scale amendment), and D-340 / D-358. Tree facts are cited from REVIEW-B-KERNEL-CI1-v6.md (a7b52b6e).
Text only.

## Verdict: FIX FIRST (E-1, E-2, E-3)

## Ruling on OPEN item 1 (P2: bringing PROJ back without a second mechanism): ACCEPT the builder's proposal, with conditions

There is ONE input-map mechanism: a frozen 700 -> N_IN map with a lake record that refuses a mismatch at restart. AGN,
ENC and PROJ are three trainings or draws of that one job. The P2-clean shape is:
- one class with apply / reset / record / from_record, either `EncoderInput` generalised or a renamed `InputMap`;
- `from_record` dispatches on the record's `schema` (ci_in.encoder.v1, plus a projection schema);
- `Brain._restore_input_map` calls that one dispatcher.

Conditions:
1. The retired `reservoir/input_projection.py` is NOT restored as a file or as a code path. Its formula (the seeded
   Gaussian P, then rectify, clip and c) is PORTED into the one class as a schema, together with any unique capability
   it had (P2 port-first). Record the port in the commit's distinct-from line.
2. There is no second consumer path in Brain: one `_input_map` attribute and one restore.
3. Kernel K-1's four reds land with it (reopen identity, mismatch refusal, unknown-schema refusal, default brain
   byte-identical).
4. P3: the projection schema is live on the CI1 brain only. State its dormancy disposition for the default brain
   (unreachable there by design, with a reason, or EXEMPT with a reason) so the dormancy gate stays truthful.

## Ruling on OPEN item 2b (pool across tasks): DISCLOSE; no reset, plus the one-seed invariance record

The pool is restored across per-task reopens, as the brain is built. Resetting it only in the driver would make the CI1
brain differ from the brain under claim. It is not rehearsal: a pool state is not a past-class sample, and phi reaches no
learner in v1. Condition: kernel's invariance record (every arm's per-task accuracies byte-equal with the pool restored
vs reset; a planted phi->grower stub breaks it), registered in 0b before freeze. Without that record, "reaches no
learner" stays a reading (runtime evidence outranks static reading).

## Required

E-1. **Item 1 conditions above:** the P2 shape and the four reds. This blocks because a PROJ lake cannot reopen today
(kernel K-1).

E-2. **Item 1's "PROJ sees no data before the stream" is false.** N and c are fit on all-class learner data before the
stream. P8 owed item 4 requires disclosure of a precondition that makes a statement wrong. Fix it as kernel K-2 says:
fit in-stream on task 1 only (preferred, matching s2), or state it as a pre-stream statistic that reaches no learner.

E-3. **State plainly what CI1 v1 cannot claim (P3, P8).** In v1 the front end and the pool reach no CI1 endpoint: the
grower reads the raw 700-wide frame, and phi is unconsumed. So:
- no CI1 result is evidence about the front end (PROJ vs AGN) or about the reservoir;
- the item 1 RESULT's choice of PROJ is a build decision, not a factor CI1 tests.

Items 3 and 10 say part of this. Add one sentence to 0b scoping every CI1 claim to the grower and the replay mechanism,
so a reader cannot attribute retention to the two networks of P4d. CI1 does not test the engine's reservoir half; that
waits for the D14 fix row that makes the grower read phi.

## Confirmed (no change)

- **P4c (item 10).** CI-IN is on the branch, not main, so the result is claimable for main only after PR #14 lands. The
  third dependency (RIW) is registered.
- **Seeds (8b).** The refusal is real; the new blocks fit [0, 999_999]; disjointness is scanned, with a driver refusal on
  collision.
- **Data (item 9).** The SHD test split is spent (D-340), and its earlier use by r5.1 is disclosed. AGN's validation
  speakers {6, 9} do not touch the CI1 test reads.
- **Claim arm (8c).** One map record and one pool configuration per seed; replay stores raw frames through the same wake
  path, with K1 breaks and "replay" origin tags. The bytes check: 201.6 MB raw, about 3.5 MB at 56.8x, and 56.8x was
  measured on 700-wide frames.
- **Codec (item 5)** follows D-450 / D-453 (owner-ruled).

## Note

- **AGN's pending 10x re-test (units axis, RULING-B-AGN-RETEST-AXIS.md).** Add one clause to item 1: a later AGN charge
  does not change a frozen CI1 run's front end; switching needs a new CI1 version. Otherwise the front end could be
  argued to move after freeze.
