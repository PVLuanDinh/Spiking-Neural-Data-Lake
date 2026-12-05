# D3 per-tick adaptive threshold: null record (P8 amendment form), 2026-12-05

Method: D3 Change B as briefed, `thr_q = max(1, (S * c_q) // (live << 16))`, S = sum |acc + ext_q| (recurrent
charge plus external drive), c_q 98484 (k 0.66545). Code: `KernelLsmPool(thr_c_q=...)`, `_adapt_thr_per_tick`,
src/snn_data_lake/reservoir/recurrent_pool.py, restored at the commit that adds this file after an earlier removal
(000f60ea) that the P8 amendment does not allow (A14 18:18Z, reviewers C and D). Full account:
docs/handoff/d3/D3-PER-TICK-NULL-RECORD-1205.md and docs/handoff/d3/D3-A14-DRAFT-1205.md (PR 34).

NULL-RECORD: d3-per-tick-threshold | units=256 | ticks=600 | seeds=106 | mde=0.096 | retest=PENDING since f37dd1bf2081191170876d7bf447956bb0616224

- Scale: 256 pool units (PD_POOL_CONFIG), 600 ticks per run, five gains, 106 confirmatory seeds run (212-227,
  47100-47189). The family F_M failed on C4 (method minus the ext-only twin) by a non-binding futility stop at look 2
  on both streams: rank1 n 9, mean -0.068, mde 0.096; multi n 10, mean -0.025, mde 0.079 (one-sided .05, power .8,
  rule file seq_design r3). mde is below the claimed effect (delta 0.10) on both, so the null is POWERED, not
  INCONCLUSIVE (amendment item 4). Over all 106 seeds (report only) the twin is ahead: rank1 -0.072, multi -0.019.
- Re-test (amendment item 2): ONE run at least 10x larger on the units axis (a capacity mechanism; reviewer D's
  position, accepted by this thread): a pool of at least 2,560 units, same endpoint (E1 C4 and the method's family),
  bar and control, fresh seeds named by its own pre-registration. Owed work, dated, in
  docs/handoff/D3-BATTERY-OWED-1205.md.
- Until then: off every live path (no source module passes `thr_c_q`; red
  tests/test_d3_adaptive_threshold.py::test_no_source_module_turns_the_per_tick_rule_on), exclusive with the twin's
  `thr_ext_c_q`, bound in the reservoir record and refused on restore by name. It does not ship (A14 11:15Z).
- Not a measured harm (no pre-registered harm bar was passed) and not structural, so amendment item 4's exits do not
  apply.
