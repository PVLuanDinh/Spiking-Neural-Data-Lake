# Seed 15000: owner's machine vs cloud, byte-diff (2026-12-07; A+B ruling of 11:30Z, item 1)

Machine row: branch claude/r2-machine-15000-win32-native-4e4763cb616e-blas-scipy-openblas-0.3.33.112.0 at 43ddfc0c
(win32, native 4e4763cb616e, scipy-openblas 0.3.33), instrument blob cc473d0a, tree a92ccd42, base e1b3ae3c.
Cloud row: dev-1207-cloud-2 (Linux x86_64, OpenBLAS 0.3.34), same blob, tree, base.

Criteria: NONE FLIPS. per_seed.json for 15000 is identical leaf for leaf on both machines (every criterion, red and
planted entry); both verdicts PASS.

Bytes:
- base head: byte-identical (87,600 leaves).
- r2 head: 91 of 114 arms byte-identical. The 23 that differ are exactly the P3 family run after session 2's own
  grower refit: pre_K1g, pre_K1gP, twin_K1g, twin_K1gP, res_K1g, res_K1gP, K1g_POS, K1g_CROSS, O_buf and the 14 K1g
  planted on/off arms. pre_K1g0 (session 1 to its night) is identical. The difference is a trajectory divergence, not
  last-digit noise: buffered categories (buf_y) differ, i.e. the brain took different percepts after the refit
  (the refit is torch/BLAS float work, and its predictions feed later actions). Within each machine every K1g
  comparison is exact (R2-c7 passes on both).
Reading: R2-c7 is a same-platform equality, as the port-golden pin rule already records for replay-equals-live;
cloud K1g bytes do not transfer to the owner's machine. Nothing here was read as a counted result.

Disclosed: the reader stamps the fixed label "dev, cloud platform" even on the machine run (driver --read
hard-codes it); the rows' own platform key is the authority. To fix in the driver before the counted blocks.

## DATED CORRECTION 2026-12-07 ~23:15Z (grower-replay trace, PR 59 e337498a; A+B confirmed the reading)

Source: specs/022-unified-brain-arc/evidence/refit-xplat-1207/BYTE-DIFF-CORRECTION-1207.md (PR 59). The text above is
kept as written; where it differs, this section wins.
- The divergence is NOT the refit ("the refit is torch/BLAS float work" above is withdrawn). Refit not implicated
  (trace f3bedaee). Sources: (1) one glibc-vs-UCRT `math.exp` rounding (a 0.502-ulp near-halfway case) in session 1's
  only grower percept (PopulationEncoder.activations, population_encoding.py:40, feature 57); (2) the perception tier:
  the machine boot found e-prop perception checkpoints and perceived real frames from the second wake tick; the cloud
  found none and ran the synthetic "stdlib" tier (to be confirmed on the machine by the `--all` asset record and P-c).
- So "criteria NONE FLIPS" compared two DIFFERENT perception tiers: it shows the R2 criteria hold on two tiers, not that
  one input replays alike on two platforms.
- R2-c7 scope = same platform (glibc vs UCRT, named). Replaying the owner's lake in the cloud is not bit-guaranteed.
- Owed row retitled: "R2 seed 15000 cross-platform divergence: refit not implicated (trace f3bedaee); sources = libm
  exp + perception tier" (was "grower refit cross-platform divergence").
- C4 built on PR 55 (this branch): every R2 row now records its perception tier (`tier`, real frames, real audio) and
  the sha256 of each perception asset as the brain resolves it; `perception_mismatch` refuses any comparison of rows
  with unequal or unnamed records (seed_comparisons marks the seed incomplete, a P3 seed too; verdict refuses seeds on
  unequal tiers). Reds: tests/test_r2_perception_tier.py. Rows written before this build (all counted cloud blocks,
  this machine row) carry no record: they are named in the readings, never compared by the new code.

### Review of faaece7d and the follow-up build (A, B, D CONFIRM; C CHALLENGE H1, fixed), 2026-12-07 ~23:20Z
- (A) The live brain runs the real-frame tier. The counted run backing any live-restart claim is therefore the
  machine run on the REAL tier, with its own counted read and claim. Before it starts, its record states which run it
  is: a real-tier claim, or a synthetic-tier cross-platform check. The silent asset fallback (brain boots stdlib
  when assets are missing, unnamed) is owed-list item 17, unowned.
- (B) The pre-build counted P1-P3 cloud rows stay pinned to a92ccd42 / cc473d0a; their tier (synthetic stdlib) is
  fixed only by the dated statement above, and they are never code-comparable to new rows (no record: refused).
  The machine counted run uses tree a92ccd42 + ONLY the new instrument blob (git tree hash in the proof file
  PROOF-RECORDING-ONLY-1207.md). Its record must show the diff from a92ccd42 is recording-only (perception fields +
  refusal, no arm-path change), proven by re-running one spent cloud seed on that tree with rows byte-equal apart from
  the new fields: done for dev seed 15000, both heads (proof file).
- (C H1, fixed) The base head e1b3ae3c has no `_model_asset`, so faaece7d's `_perception` would have raised in every
  base process (every I arm an error row, every seed INVALID). Now: `_model_asset` where it exists, else the base
  build's own rule (env, else the path relative to the working directory) with `asset_rule` named on the row. Base
  rows are written by THIS instrument file (run_seed runs this file with PYTHONPATH on the base tree), so they carry a
  perception record; the tier is the base brain's own `_perception_tier` (present at e1b3ae3c). Reds: a child on the
  base tree records a named tier with asset_rule env-or-cwd; a base row with no record, or another sha, refuses the
  seed by name (D item 1).
- (C L1) verdict refuses a per_seed record carrying neither a perception record nor a refusal ("perception not
  recorded"). (C L2, disclosed) asset shas are compared on every tier, stdlib included: stricter than tier equality
  (a machine-stdlib vs cloud-stdlib pair with different packs refuses). (C L3) torch and numpy versions are not on the
  perception record (the driver's platform key carries numpy and BLAS, not torch): not covered.
- (D cost) each job hashes each asset file once: the shas are cached per (path, size, mtime) in the job's scratch
  directory (R2_ASSET_SHA_CACHE) and reused by every process of that job.

### Cross-head rule, final (A objection; B, C, D confirmed 0da67c6a; D's fold built at 7b8f5def), 2026-12-08 ~00:10Z
- Within a head the full perception record must agree. Across heads: tier and real/audio flags equal, and for every
  asset the tier USES (the vision checkpoint on the e-prop tier, the vision pack when real frames flow, both audio
  assets when audio flows) the content sha (path-independent) must be equal and present on both heads; a used asset
  absent on one head refuses. Assets the tier does not use may differ and are reported
  (`perception_unused_assets_differ`). Reds: same files at different paths compare equal; real=true with one vision
  sha changed, or absent on one head, refuses.
- The base head's `assets` field is what that boot found from its own working directory (env-or-cwd rule), not what
  this checkout holds (C, disclosed). An unreadable sha cache is treated as empty; the cache is written temp + rename.
- No change to what either head boots on (an interim build that handed the base head this checkout's asset paths was
  dropped before push in favour of D's rule, which leaves the base arms untouched).

- 2026-12-08 ~00:10Z: A, B, C, D all CONFIRM 3a6f8e3e (machine counted run cites tree a2d0791e). Added reds, tests only
  (instrument blob unchanged, 7b8f5def): a used asset absent on both heads refuses, never "equal" (A; mutant no_used);
  `_used_assets` pinned against the brain's perception boot order (C). Known limit: an audio encoder whose pack carries
  no frames is loaded but never perceives, so its checkpoint is not a used asset.
