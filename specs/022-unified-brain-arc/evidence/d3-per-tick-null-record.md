# D3 per-tick adaptive threshold: null record (P8 amendment form), 2026-12-05

Method: D3 Change B as briefed, `thr_q = max(1, (S * c_q) // (live << 16))`, S = sum |acc + ext_q| (recurrent
charge plus external drive), c_q 98484 (k 0.66545). Code: `KernelLsmPool(thr_c_q=...)`, `_adapt_thr_per_tick`,
now src/snn_data_lake/reservoir/d3_per_tick.py (subclass of KernelLsmPool, dormancy_gate EXEMPT "scale-retest"),
restored after an earlier removal (000f60ea) that the P8 amendment does not allow (A14 18:18Z, 18:31Z; C and D). Full account:
docs/handoff/d3/D3-PER-TICK-NULL-RECORD-1205.md and docs/handoff/d3/D3-A14-DRAFT-1205.md (PR 34).

NULL-RECORD: d3-per-tick-threshold | units=256 | ticks=600 | seeds=9 | mde=0.096 | retest=REF:specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md#d3-per-tick-threshold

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

NULL-RECORD: d3-ext-only-twin | units=256 | ticks=600 | seeds=32 | mde=0.037 | retest=NOT-NEEDED: harm the fresh 16-seed read at 2,560 units lost 1.094 [0.964, 1.223] against a registered line of 0.10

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

## Closing record, 2026-12-28: both rules deleted

RETEST-RECORD: d3-per-tick-threshold | axis=units | units=2560 | result=null | of=specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md

- **Per-tick rule, null repeated.** 32 fresh seeds at 2,560 units, 6,000 ticks: minus the twin, rank1 -0.052 [-0.063, -0.041] and
  multi -0.037 [-0.054, -0.019], line +0.10, detectable effects 0.016 and 0.025. It is not worse at every gain (rank1 at gain
  0.1 +0.001; multi at gains 1 and 10 +0.017 and +0.033; none near 0.10). `docs/handoff/d3/RETEST-2560-RESULT-1228.md`.
- **Twin, measured harm (P8 amendment item 4).** The same run left it inconclusive against its own fixed threshold at W
  (+0.086 [+0.011, +0.161]). A fresh registered read (16 seeds, line -0.10) then gave twin minus constant 1.0 -1.094
  [-1.223, -0.964], with the control at +1.058 [+1.019, +1.098]. The label: on an evened-out stream set to the brain's spread W,
  at gain 1, the twin with its calibrated constant 99416 is harmful. `docs/handoff/d3/TWIN-HARM-RESULT-1228.md`.
- **In one sentence:** the twin is worse than constant 1.0 where every tick's strength is nearly even, and better where the
  input's strength carries the answer (both C4 streams, all five gains, +0.30 to +2.94).
- **Why it loses:** the level, not the adapting. A fixed threshold at the twin's mean (5.09) lost as much (1.053 against 2.395).
- **On a brain's own wake stream** (256 units), twin minus constant 1.0 at gains 0.1, 0.3, 1, 3 and 10: +7.99, +3.05, -0.19, -0.76
  and -1.01 on 66 seeds; +7.96, +3.24, +0.26, -1.09 and -1.50 on the four earlier seeds. C and D ruled (2026-12-05 17:31Z) that this
  score reads input passing through, not memory: it rises by 0.57 when all recurrence is zeroed. The large plus comes from the
  level: a fixed threshold at the twin's firing rate gives 14.3 and 15.7 at gains 0.1 and 0.3, the twin 14.1 and 15.9.
- **It reopens** on real recorded input whose strength carries information, or with another constant. Another constant needs
  its own text, which says why that constant and names the plain fixed threshold at the same level as the rival.
- **Removed:** `reservoir/d3_per_tick.py`, its registry, dormancy and self-check rows, its two test files, the pool's threshold
  hook, and the two reads in `engine/brain.py`. **Kept:** the refusal to restore a record that names either rule.
- **Last commit that holds the code:** ba57425ae431fd254eee1f95ef53467f48195301. `e1_run.py`, `e1_ampctl.py`, `retest2560.py` and
  `retest2560_twin.py` run there and not after it.
- **Scripts:** the 22 finished D2 and D3 scripts under `docs/handoff/d2/` and `docs/handoff/d3/` left the tree the same day (P4c:
  no build outside the brain's tree). Commit 423ed712bd44eb3ed5c4d1f2f96cbb0128ef80ea holds all of them. Rows, outputs and texts stay.

## Sample size (P1)

Added 2026-12-28 for landing batch 19 (`sample_size_gate` R-NO-SECTION), after every read named here. DISCLOSED P1 OMISSION: this
section was owed before the seeds ran. It records the sizing that was used and changes no count, line or reading.

The first runs (256 units) are sized in the same section of `docs/handoff/d3/D3-A14-DRAFT-1205.md`: a sequential campaign with
looks, O'Brien-Fleming spending, non-binding futility and a cap of 106 seeds. The two runs at 2,560 units:

- Re-test, a one-shot fixed block of 32 seeds, read once. The count was the twin's first control's (32), not derived from an SD at
  this size. Measured SD at 256 units: 0.0519 (rank1) and 0.0460 (multi) for per-tick minus twin, 0.085 for twin minus its fixed
  threshold. Effect 0.10. Target power 0.8, checked after the run: the detectable effects were 0.016 and 0.025 for the
  per-tick rule. For the twin the SD came out larger, and that read was INCONCLUSIVE.
- Harm read, a one-shot fixed block of 16 seeds, read once. Measured SD 0.278 (the re-test's 32 seeds, twin minus constant 1.0 at W).
  Effect: a loss beyond 0.10. No target power was written in its text; at a true loss of 1.257 and that SD, 16 seeds are far more
  than enough (the 95% half width is 0.15).
