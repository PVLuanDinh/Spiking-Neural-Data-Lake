# ORACLE ROUTE R3: the percept engine runs main's path (2026-12-16)

Record of the route both lenses chose after the win32 attribution read "more than one carries"
(ORACLE-FRESH-BLOCK-PREDATA-1214.md, dated lines 00:25Z / 01:10Z / 02:10Z; attribution rows
/mnt/project-files/attrib2.jsonl, attrib3.jsonl; reads attrib_read_f34b7878.txt and
attrib_read_de941773c.txt). Owner of the row: the landing batch, PR 89.

## 1. Basis (dev seeds 54100-54115, spent)

Against the landing (f0ea04b74 lineage): `t5off` +0.0134 (units 6.12 -> 7.25, toward main's 7.44),
`oldtie` +0.0295 (units toward main), `oldseed` +0.0056 (no). Two deciding knockouts carry: the rule's
"more than one" branch, so both lenses read the per-seed mechanism and chose. Against main:
`oldtie_t5off` -0.0156 (4/16 seeds equal), `oldtie_oldseed` -0.0043 (9/16), all three at once
16/16 equal to main. The cloud bisect on the spent block 54000-54047 (real data path, direction only,
/mnt/project-files/oracle-bisect-1216/RESULT.md) agrees: all three off = main 48/48, effects
non-additive (the refit seed matters only in combination). The seed-change thread's real-path re-run
(/mnt/project-files/oracle-unitloss-1216/) agrees: T5 about 59%; `fix_a3` (+0.032 on dev, units 14.4,
not toward main; +0.0009 on the spent block at twice the prune churn) is not the oracle fix.

Lens choice (A and B, 2026-12-16): R3 = put all three back to main on the percept path, behind
flags, rather than a T5-only flag (leaves -0.0156 and 12/16 unequal seeds) or a stop-rule row (a
new mechanism with no block of its own).

## 2. What is built

- `neurogenesis_engine.PERCEPT_MAIN_PARITY = True`: every refit's NGSNN seed = the engine seed
  (main's), and `admit_order="legacy"`.
- `NGSNN(admit_order="lex"|"legacy")`; `"legacy"` passes `legacy=True` to `draw_and_score` (main's
  float32 Eq. 6 ranking score) and `select_block` (main's `score + passes * 1e12` and `torch.topk`,
  verbatim). Default `"lex"` = bf9ca4581's tie-order fix, unchanged for every other consumer.
- `neurogenesis_engine.T5_COMMIT_LIVE = False`: `admit_percept` makes no candidate pending and
  `restore_percept` restores none, so `commit_percept` judges nothing and the refit prune runs with
  `eligible=None` (the pre-T5 prune).
- Both read once at construction into `_main_parity`, `_t5_live` (ENGINE_STATE: process, config).
- Tests: fixture `landing_growth_live` (tests/conftest.py) switches both rows ON for the tests that
  test them (T5 and refit_seed families; `monkeypatch.undo()` replaced by `monkeypatch.context()` where
  it would drop the fixture). Reds: tests/test_oracle_route_r3.py.
- Cloud parity (synthetic percept stream): growth_fingerprint for seeds 9000-9003 x 200/600 ticks on
  the flagged head equals main 697c0961b on all 8.

## 3. Reopened on the percept path (debts, dated)

- O5 tie order: main's float32 rank can order exact ties by the platform. Returns with the
  tie-order row (bf9ca4581) on its own block.
- Refit seed: distinct refits re-draw one candidate stream (what c2418a746 / a271c38f4 closed);
  replay after a refusal post-fit is again the pre-fix behaviour. Strict-xfail red
  `test_debt_distinct_refits_draw_distinct_candidate_streams`.
- T5 (O-C commit at a later sleep) is dormant: the percept candidates are not judged on post-birth
  rows. Returns as its own row with its own block.
- T5 return hazard (lens B F2): birth rows keep `birth_sleep` / `birth_mark` while T5 is off, so a
  build that switches T5 back on would restore every unit born meanwhile as a pending candidate.
  The T5 row must skip or fence those births before it returns (owed with that row).
- Each of the three returns as its OWN row, its own red and its own pre-registered block; none rides
  on block 3.

P3 DISPOSITION: dormant code paths, owner = the landing batch (PR 89), expires 2027-03-31 unless the
rows land or both reviewers re-date once with the reason recorded.

## 4. Disclosures

- attrib3 report-only rows for 3f3bacb35 / f83b6e397 crashed (TypeError, None - float, driver line
  454); never read by the decision.
- The refit_seed-moved readings (rb6 e1, memory_diagnostic cut_40, lp_target, ladder rung_c,
  real_percept_stream floors) are expected to return toward main's values under R3; each is re-read
  on the R3 head and disposed by a dated line, not re-pinned silently.
- One landing change stays ON in the prediction path (lens B F3): `NGSNN.decide` answers a fired row
  whose scores all tie exactly from the prior (T4 (a) e50b20b9f; main answered column 0). Rare with
  the unsigned solve; all three knockouts read equal to main 16/16 with it on. If block 3's identity
  table shows an unequal seed, this is the first suspect.
- Pins that move with R3 (lens B F1): test_candidate_lifecycle STREAM/TRAJ/ONLINE (the fingerprints
  return to main's values, e.g. 9000/200 -> 791671197), test_grower_gram_refit S1 state crc, and
  the refit_seed-moved readings above. The cloud build key has no pin entry (base fails there too);
  the win32 values are re-captured on the R3 head under the build key and committed with a dated
  line. Until then `test_reversed_admission_tie_break_changes_the_fingerprint` compares against
  stale pins (lens B re-ran it: the reversal still changes the fingerprint on all 4 seeds).
- Tests moved to `landing_growth_live` vs disposed (lens A F4): T5 and refit_seed families, rung_c,
  Y2, RS2/RS3, birth-mark mutant, first_boot run the landing rows they test. The memory_diagnostic
  transport reds carry dated R3 DISPOSITION lines: last-event-but-one returns to main's form under
  production flags (47 reaches) and keeps a landing-row variant for the refusal; the buffer-digest
  mutant and r2b stay on the landing row that calibrated them (re-calibration owed with the
  refit_seed row). Production restart numbering on a legacy lake is tested only with the T5 row on
  (owed: a production variant).
- PR 96's one-pass restart stays parked (unrelated seam).
- The win32 pins move with R3; they are re-captured on the R3 head under the build key (native_build
  sidecar), not hand-copied.

## 5. Evidence owed

Block 3, pre-registered in ORACLE-FRESH-BLOCK-PREDATA-1214.md (dated line 2026-12-16, before seed 1):
48 fresh seeds 54200-54247, frozen 1212 read (sections 6 and 8), drivers copied with BLOCK changed
only, per-seed identity table report-only.
