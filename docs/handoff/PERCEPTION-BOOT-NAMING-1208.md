# Perception boot naming (owed item 17, reviewer A) -- design note for A+B, code lens C+D

Branch `claude/project-thread-2jk1gf` on the landing branch (PR 18, 223940e7). Reds 4b31b34e
(`tests/test_perception_boot_named.py`, 6 tests), build d56b58b3 (`engine/brain.py` only). Cloud,
stdlib tier, nothing on the live brain, no new lake write.

## What is built

`Brain._perception_boot`, computed once in `__init__` right after the prototype restore:

```
{"tier", "real", "audio",                  # as R2's _perception (PR 55 blob 7b8f5def)
 "assets": {SNN_EPROP_CKPT, SNN_PERCEPTION_PACK, SNN_EPROP_AUDIO_CKPT, SNN_SHD_PACK: sha256|None},
 "asset_rule": "model_asset",               # _model_asset(env, rel): env as given, else repo root
 "missing": [{"asset", "why", "path"}]}
```

Same asset table and rule as the R2 instrument; the table now lives in `brain.py`
(`_PERCEPTION_ASSETS`, `_asset_sha`). R2 is not changed (its tree is pinned).

`missing` = an asset this boot EXPECTED and did not get:

| why | when |
|---|---|
| configured | an `SNN_*` override is set NON-EMPTY and its path is not a file (empty = deliberate no asset, unchanged) |
| failed | a checkpoint file is there but its encoder did not load (was the blanket `except`, no trace) |
| home | the home holds vision/audio prototypes (restored, or carried after a refusal) but this boot has no real percepts of that kind |

Logging: a persisting boot prints `perception boot: tier=... real=... audio=... <env>=<sha12|absent>`
to stderr. Any `missing` prints `PERCEPTION DEGRADED: expected and missing: ...` on every boot
(persisting or not). Hermetic `persist=False` brains with nothing missing stay quiet.

Tests: 6/6 green in the cloud; `test_perception_assets_root` unchanged (3 pass, 3 skip, no
encoders here). Neighbouring brain tests (9 files): the same 16 failures on the base and on the build
(`test_grower` byte-identity vs machine-pinned traces, `test_binding_instrument` faulted binder), none
new.

## Asked of A+B

1. **Refuse or boot degraded-and-named?** Built: degraded-and-named. Reasons: a missing `models/`
   file would otherwise stop the always-on daemon; nothing is lost (home prototypes stay restored or
   carried and are flushed back unchanged); every row/record can carry the tier and shas, and R2's
   `perception_mismatch` already refuses comparisons across unequal tiers. Alternative: refuse when
   `persist` and `missing` is non-empty, with a named override to boot degraded. Your call.
2. **The "home" signal.** It reads existing home data (real-percept prototypes), so no new write.
   The stronger signal, a home record of the last boot's tier and shas compared at the next boot,
   needs a new lake write each boot; not built. Want it?
3. **Encoder present, pack absent.** Not counted as expected today (tier `eprop-snn`, `real` False,
   nothing in `missing`). An encoder on disk arguably means real frames were intended. Count it?
4. **state() exposure.** Kept on the brain only; adding a `state()` key changes the pinned leaf-path
   count. Leave it, or add it with the count change?
5. **Boot cost.** Each boot hashes the files that exist (repo packs 0.75 + 1.6 MB; machine
   checkpoint sizes not measured here). Acceptable, or cache like R2's `R2_ASSET_SHA_CACHE`?

## Asked of C+D (code)

`brain.py` `_PERCEPTION_ASSETS`/`_asset_sha` (after `_model_asset`), `Brain._name_perception_boot`
(before `_attach_percept_transitions`), one call line after the prototype restore. Check the
`failed` rule (`loaded[env] is None` with the file present), and the `home` rule
(`n_units` or a carried `vis`/`aud` record).

## Round 1 answers folded (2026-12-08, reds 59756e00, build f04d3d4b)

- **Q1 (A+B agree): freeze.** A kind missing for `home` or `failed` is read-only for the whole boot:
  `_consume_perception` refuses its percepts, counted in `_perception_refused[kind]`; its restored
  prototypes flush byte-equal (red). The other kind keeps learning (red). `configured` with no home
  prototypes boots degraded as built, not frozen (red). Callers that force stdlib with absent paths
  (test_ci1_driver, test_perception_assets_root) now get the DEGRADED line only; nothing refuses
  them (C). A's wider freeze (grower observe, arm recruitment, proto_recruit rows) is in the
  reconciled proposal below, not built.
- **failed attribution (C+D MEDIUM): fixed.** Each except keeps the failing stage's asset and
  `repr(exc)`; `missing` names that file, its kind and the error (red: good checkpoint + corrupt pack
  names the pack). Shared setup failure names stage `setup` for both kinds.
- **Q3 (C, compatible with A/B/D):** encoder loaded with no pack = `why: "pack"`, named, not frozen;
  tier `eprop-snn` with `real=False` printed side by side (red).
- **C low:** boot and `_asset_sha` both use `os.path.isfile` now.
- **Not built, noted:** D's T052-iii contract-shape check (`why: "contract"`); C's table-equality red
  between brain.py and R2's `_PERCEPTION_ASSETS`, owed when PR 55 and this branch meet.

## Joint A+B answer (2026-12-08 00:29Z) and owed rows

A and B agreed the reconciled proposal: Q2, Q4, Q5 as proposed. Q4 condition (built, red first):
both boot lines carry tier, the degraded reason and `frozen=[kinds]`; `close()` prints
`PERCEPTION FROZEN at close: refused {...}` when any percept was refused.

Owed rows (to the battery-owed list):

1. **Q1-wide, PRECONDITION of the first live restart on any build carrying PR 61** (A+B joint): while
   degraded, grower observe, arm-learner recruitment and proto_recruit rows are refused by name and
   red-tested (boot degraded, run wake ticks, zero percept-keyed rows / prototype changes, refusal
   counter rises). Built and red-tested before that restart, not only named in the ask. Until it is
   built, the restart ask must say plainly that it is missing (B's alternative: a persisting
   home/failed boot refuses the grower's observe).
2. **Q2 perception field**: the existing `growing_learners.json` flush carries `perception` (tier,
   real/audio, used-asset shas); a home without it reads "tier unknown, first naming boot", not
   degraded. Built before any degraded boot of the live home; its live switch-on goes in the restart
   ask.
3. **Q5 machine hash timing**: measure real checkpoint hashing on Luan's machine at a lock turn
   (seconds/GB on the boot line); adopt R2's (path, size, mtime) cache only if over ~1 s per boot.

## Owed rows 1 and 2 built (2026-12-10, branch `claude/perception-freeze-1210` off d2b68ba4)

Reds d6a16d9f (`tests/test_perception_boot_named.py`, 4 new: 2 reds + 2 controls), build in the
next commit (`engine/brain.py`, `engine/autonomous_loop.py`). Cloud, nothing on the live brain.

**Row 1 (Q1-wide).** On a boot with any frozen kind (`why` home or failed):
- the grower's feed in `_wake_tick` is refused, counted at `_perception_refused["grower_observe"]`;
- `AutonomousArm.recruit_frozen` is set at boot; `step()` then calls `learner.classify` (no
  recruit, no refine), counted at `arm.recruit_refused`, mirrored to
  `_perception_refused["arm_recruit"]`. An EMPTY arm learner has nothing to recognise against, so
  that tick holds (`unit None`, `action None`, `frozen True`): no category, no new q row.
- "proto_recruit rows" are PR 55's R2 prototype journal rows (066ec949, branch
  claude/project-thread-rxmtbu; not in this tree). Checked there: `_consume_perception` calls
  `_journal_recruit` (which appends the row) only after this tree's per-kind frozen `continue`, so a
  frozen kind writes no `proto_recruit` row once the two meet; the unfrozen kind keeps writing its
  own (A+B Q1: it keeps learning). Its arm-side `percept` rows come from the grower's
  `transition_sink`, reached only through `grower.observe`, which row 1 refuses. No code change
  here; the row-level red (zero `proto_recruit`/`percept` rows on a frozen boot) is owed where
  PR 55 meets PR 61/63.
- Not frozen (first build; see the A+B fold below for what changed).
- Dormant in the sense the restart ask needs: it acts only on a degraded-and-frozen boot, and the
  live brain runs none of this until its first restart on a build carrying PR 61 (Luan's ask).
- Changed claim (named): `test_growing_learner_restart::test_a_width_mismatched_record_never_reaches_a_wake_tick`
  plants a vision record with no real frames, so that boot is home-frozen; its last line now asserts
  the freeze (zero arm units, refusals counted) on a frozen boot and recruitment otherwise.

**Row 2 (Q2).** `_flush_prototypes` writes `perception = {tier, real, audio, assets}` where
`assets` holds the sha256 of each asset USED (an encoder that loaded; its pack when that kind's
frames are real); the stdlib tier writes `assets {}`. Restore pops the home's `perception` out of the
carried set (so an old value is never written back over this boot's) and `_perception_boot["home"]`
holds it, or "tier unknown, first naming boot" for an older home (not degraded, red). Its live
switch-on is the same first restart.

Owed at the final battery (ENGINE-BATTERY-OWED items 19 + 20; that file is not on this branch):
full suite (every `make_brain` / `AutonomousArm` consumer, P4b restart tests, arm self-check),
run_selfchecks (autonomous_loop), dormancy/import gates; reviewers A+B (design) and C+D (code).

Cloud 2026-12-10: test_perception_boot_named 16 passed. 40 files that build a brain or an arm:
459 passed, 28 failed; 25 of the 28 fail the same on d2b68ba4 (test_grower machine-pinned bytes and
census, eligible_circuit_census, binding_instrument faulted binder). The other 3 (g9 home recorder,
g9live fixture) depend on which tests ran earlier in the process; run as whole modules they pass (15).

## A+B fold on 5e38058e (2026-12-10; both CONFIRM WITH CHANGES)

1. **Q values freeze** under `recruit_frozen`: the tabular / latent-Q / MLP-Q update and the SWR
   replay are skipped; the arm acts on its existing Q. Counted at `arm.q_refused`, mirrored to
   `_perception_refused["arm_q"]` (red: the frozen test checks `arm_q > 0` and `q_state_dict()`
   unchanged). A recognised unit without a restored q row still gets a zero row in memory (the
   existing `if unit not in self.q` line), never updated.
2. **Empty-learner hold** goes through `SAFE_ACTION` (`apply_observed`, tapped) and then the
   postural recovery reflex, now `AutonomousArm._postural_recovery` (moved out of `step` unchanged,
   called from both sites). Red: a frozen empty arm on three ground-contact ticks returns
   SAFE_ACTION each tick and fires one recovery. Threat/interoceptive caution only biases selection
   toward SAFE_ACTION, which the hold already is. No brainstem file is touched (CONTACT is imported).
3. **Reservoir drive keeps running and takes degraded percepts (disclosed).** On this tree
   `_drive_reservoir` changes no learned state: the Brain's pool is form "carried", window 0
   (`make_reservoir`), so `percept_drive` never reaches `_at_boundary`'s lesion; only carried
   dynamics (membranes, spikes, the kernel's adaptive threshold state) move, and they are restored
   from the lake record, not learned. **OWED (dated 2026-12-10):** D3's adaptive reservoir threshold
   (PR 34) and any reservoir plasticity must join this freeze when they land.
4. **proto_recruit: merge-time red, owed to whichever of PR 55 and PR 61/63 lands second.** On a
   frozen boot: zero `proto_recruit` and zero `percept` rows for the frozen kind; the healthy kind
   still writes its own `proto_recruit` rows; restore replay recruits nothing new. Healthy-kind rows
   are NOT covered (A+B confirmed). Checked here: no healthy-kind prototype learner reads a joint or
   cross-modal percept. `_vis_learner` reads `_real_percept` only, `_aud_learner` `_audio_percept`
   only; a frozen kind's percept is None on this tree (`_perceive_real` / `_perceive_audio` return
   None unless that kind is flowing), so `_xmodal.register/bind` (needs both) and `_learned_attn`
   (vision) never run on it. The arm's context pattern mixes both channels, which is why the whole
   arm freezes (item 7).
5. **One-way door red:** `test_an_older_build_boots_a_home_carrying_the_perception_key` exports
   d2b68ba4's `src` + `tools` by `git archive`, boots it in a child process over a home whose
   `growing_learners.json` carries `perception`: restore note None, arm units restored. (The older
   build carries the key back unchanged; it only iterates its known stores.)
6. **Home vs boot tier** is reported on the boot line, never refused: `home tier X, boot tier Y`,
   plus "(used asset shas differ)" when only the shas differ (red).
7. `recruit_frozen = bool(frozen)`: **the whole arm freezes when any ONE kind is frozen**, because
   its context pattern carries both the visual and audio channels.
8. Restart test (c) accepted. Its frozen branch cannot show `grower_observe > 0`: the planted arm
   record is width-refused, the arm is empty, so every tick holds with no category and nothing
   reaches the grower feed. It asserts that instead (`grower_observe` absent). The cloud ran the
   FROZEN branch (stdlib tier, no real frames); a machine with the packs runs the other one.
9. **Owed list, order-dependent failures:** in the 40-file neighbour run the g9 home-recorder /
   g9live fixture tests fail or pass depending on which tests ran earlier in the process (first run:
   test_g9_growth_adapter::test_no_g9_test_leaves_its_home_behind, test_g9live_live_home::
   test_require_isolated_home_and_the_decoy_check_stay_green, ::test_the_fixture_declares_the_temp_home_live;
   second run: ::test_an_instrument_is_still_refused_on_the_live_home_after_the_opening,
   ::test_patching_the_wrong_binding_leaves_the_refusal_in_place). Both modules pass whole (28).
   The final battery must run them as CI does (loadgroup, whole modules) and name any that stay red.

Cloud 2026-12-10 after the fold: test_perception_boot_named 19 passed, test_growing_learner_restart
3 passed + 1 base red (packs absent); autonomous_loop self-check OK; 40 neighbour files: the same 25
base reds plus the order-dependent g9 set above, nothing else.

## A+B additions on e449f8cb (2026-12-10; both CONFIRM)

1. (8) Covered by `test_a_frozen_boot_refuses_grower_observe_and_arm_recruitment`: its arm keeps the
   healthy boot's restored units, so recognised percepts reach the feed and are refused
   (`grower_observe > 0`, zero grower calls); it now also checks the grower unchanged
   (`transitions_buffered`, `len(_buf_x)`, `grown_units` equal before and after).
2. (1) A zero q row made while frozen is recorded in `AutonomousArm._frozen_rows` and left out of
   `q_state_dict()`, the one path `_flush_prototypes` persists q through. Red
   `test_frozen_ticks_leave_the_persisted_q_byte_equal`: a home whose q record holds no rows for its
   restored arm units; after frozen wake ticks the persisted q record is byte-equal (it was red
   before: the zero rows were flushed).
3. (B) The moved `_postural_recovery` body is byte-identical to the old block in `step` at
   d2b68ba4 (779 bytes, same indentation; checked by slicing both files), and `step` now calls it in
   the old block's place. Existing recovery tests (test_coverage_stall, test_agency_monitor) pass
   on d2b68ba4 and here, 14 and 14. The frozen-hold site is covered by
   `test_a_frozen_empty_arm_holds_and_still_recovers_posture`.

Cloud: test_perception_boot_named 20 passed; test_growing_learner_restart 3 passed + 1 base red
(packs absent).

A+B CLOSED PR 63 at 1ab57975 (2026-12-10 09:02Z). Note (A, non-blocking): `_frozen_rows` is
boot-scoped, since the freeze is decided at boot and never lifts mid-process. Any future mid-process
unfreeze must clear or re-admit those rows.

## Landing merges (2026-12-21)

- PR 131 (PR 61+63 + main): one conflict in `_wake_tick`, union. Reviewer D fold 104478ae: a frozen
  boot refuses `set_class_target` and `set_percept_origin("replay")` by name (+ red). C+D confirmed.
- PR 133 (PR 55 prototype journal on PR 131): the owed proto_recruit merge-time red is
  tests/test_perception_freeze_proto_journal.py. D folds: under a class target no arm-unit proofs
  (adopted None, arm rebuild named "lost, not rebuilt (N rows)" with the residuals, durable count
  stays K). C folds: wake-tick percept red over a home with arm units; r2_cursor presence asserted;
  the older-build round trip archives a92ccd42 itself (no skip); dated line on
  `stream_transition_pairs` (must take `adopted` when wired). C+D confirmed a0aa2a06.

### Open item (reviewer C, not from this merge)

Nothing in src stops one home booting with and then without `class_vocab`: the second boot would
read class labels in the percept rows as arm prototype ids. The CI1 driver always passes 20, so no
live path does it today. Proposed fix (own small row, not built): persist `class_vocab` in the lake
beside the input-map record and refuse a boot whose value differs, as `_restore_input_map` does.
