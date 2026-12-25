# D3 per-tick adaptive threshold: null record (P8 amendment form), 2026-12-05

Method: D3 Change B as briefed, `thr_q = max(1, (S * c_q) // (live << 16))`, S = sum |acc + ext_q| (recurrent
charge plus external drive), c_q 98484 (k 0.66545). Code: `KernelLsmPool(thr_c_q=...)`, `_adapt_thr_per_tick`,
now src/snn_data_lake/reservoir/d3_per_tick.py (subclass of KernelLsmPool, dormancy_gate EXEMPT "scale-retest"),
restored after an earlier removal (000f60ea) that the P8 amendment does not allow (A14 18:18Z, 18:31Z; C and D). Full account:
docs/handoff/d3/D3-PER-TICK-NULL-RECORD-1205.md and docs/handoff/d3/D3-A14-DRAFT-1205.md (PR 34).

NULL-RECORD: d3-per-tick-threshold | units=256 | ticks=600 | seeds=9 | mde=0.096 | retest=PENDING since f37dd1bf2081191170876d7bf447956bb0616224

- Scale: 256 pool units (PD_POOL_CONFIG), 600 ticks per run, five gains. The record line's sample is the
  binding stream's stopping look (rank1, look 2, n 9, mde 0.096; reviewer D: one line, one sample); 106 confirmatory
  seeds were run in all (212-227, 47100-47189). The family F_M failed on C4 (method minus the ext-only twin) by a non-binding futility stop at look 2
  on both streams: rank1 n 9, mean -0.068, mde 0.096; multi n 10, mean -0.025, mde 0.079 (one-sided .05, power .8,
  rule file seq_design r3). mde is below the claimed effect (delta 0.10) on both, so the null is POWERED, not
  INCONCLUSIVE (amendment item 4). Over all 106 seeds (report only) the twin is ahead: rank1 -0.072, multi -0.019.
- Re-test (amendment item 2): ONE run at least 10x larger on the units axis (a capacity mechanism; reviewer D's
  position, accepted by this thread): a pool of at least 2,560 units, same endpoint (E1 C4 and the method's family),
  bar and control, fresh seeds named by its own pre-registration. Owed work, dated, in
  docs/handoff/D3-BATTERY-OWED-1205.md.
- Until then: off every live path (own module, no source importer; red
  tests/test_d3_adaptive_threshold.py::test_the_live_pool_has_no_per_tick_rule_and_no_live_module_imports_it),
  exclusive with the twin's
  `thr_ext_c_q`, bound in the reservoir record and refused on restore by name. It does not ship (A14 11:15Z).
- Not a measured harm (no pre-registered harm bar was passed) and not structural, so amendment item 4's exits do not
  apply.

## The ext-only twin: null record (A14 19:01Z / 19:02Z, reviewers C and D), 2026-12-05

Method: `thr_q = max(1, (S * c_q) // (live << 16))`, S = sum |ext_q| over live units, C_Q_EXT 99416, holding on a
zero-drive tick. Code moved off the live pool (which now carries no threshold rule; the default pool's spikes,
fingerprint and saved record equal main f37dd1bf's) into src/snn_data_lake/reservoir/d3_per_tick.py
(`ExtOnlyPool`, `ExtOnlyForwardTwin`, `ext_only_pool`), under the same dormancy_gate "scale-retest" row.
Label (C+D): CONSTANT STAYS, twin NOT ADOPTED; E2 for the twin NOT RUN / NOT READ; the re-bind ask is withdrawn.

NULL-RECORD: d3-ext-only-twin | units=256 | ticks=600 | seeds=32 | mde=0.037 | retest=PENDING since f37dd1bf2081191170876d7bf447956bb0616224

- The null: the nuisance-amplitude control (A14 18:02Z/18:06Z; seeds 47420-47451, e1_ampctl.out), gain 1, at the
  brain's own per-tick spread W = 0.0423: twin minus its matched fixed threshold +0.018 [-0.013, +0.048] (VANISHES
  at the +0.10 line; sd 0.085, mde 0.037 one-sided .05 power .8, so powered); cut 0.05. The one wiring-visible read
  at wake-like spread shows the twin below the constant 1.0 by 0.289 [0.239, 0.338] (17:49Z rule 3).
- Not a measured harm: no harm bar was registered for twin minus constant in this control (P8 item 4). Losing
  position (C): a fresh pre-registered harm read at the 0.10 margin, to allow deletion without a re-test.
- Where the loss comes from (C): the fixed threshold alone, at the twin's level (about 5.05 against 1.0), loses
  the same against 1.0 (-0.306 [-0.355, -0.257]); the loss belongs to the calibrated level, not to the adapting.
  A lead for D2 (where the pool's operating point sits).
- E1's 8 of 8 (family F_T) stands where amplitude carries the targets (rank1 +0.751 [+0.719, +0.784] at gain 1).
- Re-test (P8 item 2, D's amendment 1): the same nuisance control (levels 0, 0.05, 0.15, 0.30, W; the +0.10 line;
  twin against its matched fixed threshold and against 1.0) on a pool of >= 2,560 units, in ONE campaign with the
  per-tick re-test under one pre-registration.
- D's prediction, stated before that run: the advantage vanishes again (at zero spread the twin equals its fixed
  threshold at any pool size, and the per-tick spread of a summed input shrinks as the pool grows); if it does, the
  twin is deleted with no further argument.
- Reopening condition (dated): when real percept input is recorded (percepts are never journaled today; the lake
  copy holds zero percept events), a pre-registered read of its per-tick spread and of whether its amplitude carries
  information, on a wiring-visible measure, with twin minus constant's lower bound above zero. A tap on the live
  brain is Luan's own yes and is not asked now.
- Losing position on the row kind (D): not a plain null (E1 passed 8 of 8) but a finding credited where measured,
  with a dormancy row of the "wire" kind stating the reopening condition; argument: a 10x units re-test is not
  what would reopen it. Conceded because a wire row has no expiry.

Reviewer notes at confirmation (2026-12-05 19:52Z, C+D confirmed 87c5e71e, no re-review):
- (D) KernelLsmPool's `_set_thr` / `_thr_rule_on` hook has no user inside the live class. It is removed
  together with the two off-path rules when the re-test campaign ends, unless a live user has appeared by then.
- (C) If the >= 2,560-unit re-test repeats the null, the deletion goes through its own commit with the
  closing record.
