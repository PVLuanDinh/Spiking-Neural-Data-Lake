# REVIEW-B r1 on A-SECTION-CI1-v6-DRAFT.md, KERNEL + ENFORCER (2026-12-04)

The sha I read is **0420e2fffeb743be...** (A-section r1). Code was read at **6a5eb1e5** (lanes\ci-in-build-1201):
ci1_driver, ci1_ledger, ci1_store_audit and tests/test_ci1_driver.py. Read only; nothing run.

## Verdict: CONFIRM, except ONE remaining blocker (R1, one line of code)

| My item | Status at 6a5eb1e5 |
|---|---|
| 1 gate | Mostly in. `run_task` raises `VOID: observed != fed` when the grower skipped a fed frame (the reflex unit=None path). Idle ticks are paused in the ledger and counted separately. Gap: R1 below. |
| 2 site (i) | In. `Ledger.tapped_observe` compares `features` byte-wise (as floats) and `category` to the harness's `expect()`, both frame and label. A mismatch lands in `violations["substitution"]`, which `clean()` includes. Planted: `test_planted_red_a_substituted_frame_is_caught_at_site_i`. The census scope is disclosed and extended to refit-read state. |
| 3 replay bias | Fixed. `_balanced` round-robins over ALL stored past classes, each class shuffled by `Random(f"ci1_schedule:{seed}:{t}")`; n_replay = min(store, live//2); the live cut is also class-balanced and keeps stream order. Test: `test_r_schedule_is_seeded_class_balanced...`. R's live shrinkage is disclosed. |
| 4 replay store | Fixed (P4b, frozen 8c(ii)). `REPLAY_STATE = "ci1_replay_store.json"` is written with `save_state` into the arm's lake: raw frames `pack_percept` (v1), M per class, read back with `unpack_percept`. There are no recording ids outside the lake. |
| 5 reach | Fixed. A failed reach raises VOID; the planted uncounted `reservoir.step` reds (`test_planted_red_an_uncounted_kernel_tick_voids_the_task`); the D-450 add. 3 statement is given. |
| J3 | Rule stated: a model-sha mismatch is a red even when accuracies tie. |
| J4 | Now a pre-data gate on calibration. |
| d01a8424 | Identity for inputs in [0, 1], with a named test. |
| origin "live" | Legal (`Brain.PERCEPT_ORIGINS`). |

## R1 (remaining blocker): feed refusals do not VOID

`tapped_observe` appends to `ledger.inputs` BEFORE calling the engine's `observe`. If `observe` raises (a refused feed),
`Brain._wake_tick` counts it in `_neuro_feed_refusals`, but the frame is still counted as observed. So
`observed == fed` passes, while the grower never buffered that frame. The VOID message prints the refusal count but does
not act on it.

Fix, either way:
- (a) VOID when the task's `_neuro_feed_refusals` delta is > 0; or
- (b) append to `inputs` only after `observe` returns.

Add a planted refusal (an engine observe that raises once) that must VOID. After that, CONFIRM, with no further round.
