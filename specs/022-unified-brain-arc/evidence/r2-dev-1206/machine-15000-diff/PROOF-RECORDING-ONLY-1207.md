# The tier-recording build is recording-only on the counted tree (B condition, 2026-12-07 ~23:20Z; cloud key)

Tree for the machine counted run: a92ccd42 with ONLY src/snn_data_lake/instruments/replay_hydration.py replaced by blob
7b8f5def (from PR 55). Git tree hash a2d0791e (a92ccd42's tree is 0a7b14cf). Build it with
`git checkout a92ccd42 && git checkout <PR 55 head> -- src/snn_data_lake/instruments/replay_hydration.py`, then check
`git write-tree` equals 973e7cee. The diff from a92ccd42 is that one file: perception fields on rows, the per-job sha
cache, and the refusal in seed_comparisons/verdict; no arm path changed.

Proof: spent cloud dev seed 15000, re-run on that tree (cloud, 4 cores, OpenBLAS 0.3.34), both heads (r2 at the tree,
base at e1b3ae3c with this instrument file), compared with the counted-era rows (dev-1207-cloud-2, blob cc473d0a) by
proof-recording-only/cmp.py after removing ONLY each arm's `perception` field:
- r2 head: 114 of 114 arms byte-equal; base head: 6 of 6 byte-equal; no other row field differs (job stamps
  seconds / instrument_blob / tree differ by construction and are listed).
- Every arm carries a perception record. r2 head: tier stdlib, asset_rule model_asset, packs present (nmnist 9863a50e,
  shd 295eef17), no e-prop checkpoints. Base head: tier stdlib, asset_rule env-or-cwd, no asset found (the base build
  resolves models/ against the working directory).
- Read with the new code (seed_comparisons + verdict on these rows): PASS, perception named, seed complete
  (verdict-15000-a01e52e7.json; the scratch driver copy used for the run still stamps its old "dev, cloud platform"
  line: it is a dev reading and the label is right here).
- Run first on blob f8839951 (same result, cmp-15000-f8839951.json). That run found that the two heads' records differ
  in asset shas by resolution rule, which would have refused every seed; fixed in a01e52e7 (within a head the full
  record must agree, across heads only tier and real/audio flags) and the proof was re-run on a01e52e7.
- FINAL (2026-12-08 ~00:10Z, D's fold of A/B/C on the cross-head rule): blob 7b8f5def, tree a2d0791e. Re-run of seed
  15000, both heads: 114/114 + 6/6 arms byte-equal apart from `perception`, no other field differs
  (cmp-15000-7b8f5def.json); new-code read PASS, seed complete; the packs the stdlib tier does not use differ across
  heads (r2 found them, base did not from its cwd) and are reported as `perception_unused_assets_differ`, not refused
  (per_seed-15000-7b8f5def.json). The a01e52e7 tree (973e7cee) is superseded: build a2d0791e.
