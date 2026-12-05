# REVIEW-B, KERNEL lens (second kernel review, independent of reviewer A): CI1 PREREG v6 section 0b (2026-12-03)

Target: PREREG-DRAFT.v6-DRAFT.md, sha256 prefix 7fdef28f49da (verified on disk). I read section 0b against the brain on
claude/project-thread-gseyoc a7b52b6e, in the worktree lanes\ci-in-build-1201. Text only; nothing was run.

## Verdict: FIX FIRST (two items: K-1, K-2)

## Verified against the tree

| 0b item | Tree at a7b52b6e | Status |
|---|---|---|
| 1 grower width, phi not consumed | `brain.py:2730` `grower.observe(res["percept"], ... target)`; the comment at `:804` reads "its output is NOT consumed yet"; `_drive_reservoir` (`:2809`) applies `_input_map.apply` and then refuses width != 64 | holds |
| 2 within-task pool leak | `break_chain` (`:5680`) resets the grower chain, the input map and the label, NOT the pool. 0.9^100 = 2.7e-5 checks. | holds |
| 2b pool across tasks | `_restore_reservoir` (`:5647`) adopts `reservoir_pool.json` and the tick count; `_flush_reservoir` (`:5712`) writes it | holds |
| 2c journal width | `_record_percept` (`:6334`) refuses `"arm.percept gained width={learner.dim}"` unless the width is in `KIND_SPECS["percept"]["encoders"]`, which holds only width=64 (`learner_events.py:95`). The refusal is silent, not latched. | holds |
| 5 codec ratio | CODEC-MEASURE-1201: 56.8x measured on 1,000 raw 700-wide stretch frames, so the right width for CI1 and for 8c's replay bytes. 201.6 MB / 56.8 ≈ 3.55 MB checks. | holds |
| 6 route | `__init__` takes `percept_source`, `learner_dim`, `attention` (default True), `input_map`; `set_class_target`, `break_chain` exist | holds |
| 8b seeds | `RESERVOIR_SEED_MAX = 999_999` (`:111`), refused in `reservoir_recording_seed` (`:114-119`). 741_001..743_999 fit. | holds |

## Required

K-1. **A per-task reopen with PROJ cannot construct the brain today.** `_restore_input_map` (`:5689-`) rebuilds the
stored record ONLY through `EncoderInput.from_record`, which REFUSES a foreign schema ("ci_in.encoder.v1"). A CI1 lake
holding a PROJ record would raise at construction on the task-2 reopen, for every arm. So item 1's OPEN P2 question is
blocking: the one-interface build must land before CI1 runs. Register these reds in 0b:
- (i) a lake with a PROJ record reopens byte-identically: the same map sha, and the same u on a fixed frame;
- (ii) a PROJ lake handed a different map refuses construction;
- (iii) an unknown schema refuses construction;
- (iv) the default brain stays byte-identical.

The enforcer review rules on the shape of the fix.

K-2. **Item 1's "PROJ sees no data before the stream (seeded)" is false as written.** The same item says PROJ's map g has
"its own c solved on the learner speakers". In r5 the normaliser N was also fit on training data, all 20 classes. So N
and c are fit on recordings of FUTURE tasks before task 1 starts. This reaches no CI1 endpoint (phi is unconsumed, item
1), but the sentence must be corrected. Choose one:
- (a) fit N and c in-stream, on task 1's recordings only, then freeze, as AGN would have been; or
- (b) state that N and c are pre-stream statistics over all learner classes, and that they reach no learner in v1.

(a) is cleaner under s2's stream rule.

## Rulings asked of the kernel lens

- **2b (pool across tasks): keep the restore as built and disclose it; do not reset.** A driver-only reset would make the
  CI1 brain differ from the brain as built for no endpoint gain. phi reaches no learner (`brain.py:2730`, `:804`).
  Condition: register a ONE-seed invariance record at harness build, in the same shape as G1C's R3 disconnect record.
  Every arm's per-task accuracies must be byte-equal with the pool restored vs reset at each task start, and a planted
  phi->grower stub must break the equality. That turns "it reaches no learner" into a measured fact instead of a reading.
- **2c:** the width-700 tag is a src change in `substrate/learner_events.py`, so "owned by the CI1 driver" means the CI1
  build's first src commit. Keep its refusal red, and add a red that the default brain's 64-wide journal bytes are
  unchanged.

## Note

- One P per seed in CI1 (seeded), whereas CI-IN r5's PROJ claim was about the mean of 4 draws. No CI1 endpoint depends on
  the draw (phi is unconsumed); disclose it in a clause.
