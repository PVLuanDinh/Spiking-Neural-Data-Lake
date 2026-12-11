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
