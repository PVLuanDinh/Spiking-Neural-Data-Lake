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
