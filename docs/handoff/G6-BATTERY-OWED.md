# G6 battery-owed log

Luan, 2026-12-05: "I don't want any battery test for now, run the full SNDL Engine build and log each part to
do a final full battery". Each line is a part built WITHOUT the operator battery. The final battery must cover
every line before anything here heads for main. Cloud checks that DID run are noted beside each line; they are
not the battery.

| part | commit | battery owed | cloud checks run |
|---|---|---|---|
| (b) mask binding, campaign_b, A13 median; (a) campaign_a + dp_floor liveness | a51673a | full pytest (both passes), run_selfchecks.py, every lint-job gate, ruff | G6 + governance tests, gates except p5b/native_ratchet (red on base) |
| dormancy EXEMPT row + gradient-claim declaration for g6_mask_binding | b65479c | dormancy_gate, gradient_claim_gate in the battery | both gates green |
| seam to (d): prepared_row, MaskedNetwork, save_winner, C18 on the planted population | 165f189 | full pytest, run_selfchecks.py | G6 tests incl. test_g6_p4.py |
| (a) dev_calibration reader (reads dev runs; moves no margin) | 87f5b7d | full pytest, run_selfchecks.py | none |
| A6 legacy adapters (g6_legacy_adapters.py: whole-unit reversible overlays, 8 populations + 2 aliases; Luan's Dec 5 ruling) and their use in BoundMaskProblem reads/cost; dormancy EXEMPT row, REGIONS, run_selfchecks | this commit | full pytest, run_selfchecks.py, dormancy_gate, gradient_claim_gate, ruff | tests/test_g6_legacy_adapters.py + test_g6_mask_binding.py (36 pass, incl. a real scratch brain), both self-checks, dormancy gate, ruff |

## Known gaps carried with these parts (not battery items)

- A dropped legacy unit's executed-work saving is NOT metered (A11 forbids a proxy; the census meters count
  loop bounds, which zeros do not shrink). `BoundMaskProblem.unmetered_legacy` discloses the paths; a net
  savings claim over legacy units needs its own meter first.
- Lazily built populations (NGSNN before its first refit; PC and JEPA before the first tick) are zero-unit
  overlays on a fresh brain. Adapters are built per search instance on a warmed brain.

## After the stacks are composed (coordinator's merge map, ENGINE-BATTERY-OWED.md section 2i)

PR 24 touches none of the heavy-overlap files (brain.py, neurogenesis_engine, interaction_learning, binlog,
learner_events, doc_reader_map). Its only shared file is gates/dormancy_gate.py (EXEMPT rows; also PR 23)
plus `__init__.py` REGIONS and run_selfchecks.py (list entries). These tests must pass after the compose:
tests/test_g6_mask_binding.py, tests/test_g6_legacy_adapters.py, tests/test_g6_campaign_a.py,
tests/test_g6_p4.py (PR 26), tests/test_joint_mask_search.py, tests/test_sleep_pruner_census.py, and the
dormancy / gradient-claim gate tests. test_g6_legacy_adapters reads live attribute names on the brain
(brain._ixn, neuro._model W/b/beta/_batch_beta, attractor.W, arm.learner.prototypes, _reason.codebook,
_pc w1/w2, arm.jepa, _episode_consolidator W/_mask): a rename in the compose turns it red by design.
