# D3 + joined-pool restore: battery owed (branch claude/project-thread-uuvpcs)

Owner rule 2026-12-05: no battery runs until one final full battery. UNCERTIFIED, NOT TO MERGE.
Base: main f37dd1bf. Each line: part, commit, what the final battery owes. Targeted tests named here were run in the
cloud (py3.14t) only to see red then green; they are not a battery.

| part | commit | owed |
|---|---|---|
| D3 Change A re-land (gate arms on KernelLsmPool) | dccca48e | determinism_gate --assert and replay_gate --assert (pool arms print EQUAL/FIRED), run_selfchecks, full pytest |
| Joined-pool restore: design note + red tests (MOVED to its own branch on PR 31, removed here) | fd370e52 | citation_guard + doc_command_guard on the note |
| Joined-pool restore code (MOVED, removed here) | b7efbb0f, 931d6d6c (restore part) | full pytest incl. pool/slow markers (test_reservoir_restart, test_feed_readout), dormancy_gate, run_selfchecks, ruff |
| D-360 legacy fixture (constant-threshold reservoir record) | b7c1371e | full pytest |
| D3 Change B: opt-in adaptive threshold | deabd57d | full pytest (test_recurrent_pool, test_pool_selection, all pool-consuming files per PREREG A12), determinism_gate + replay_gate --assert, gradient_claim_gate (PREREG A12 says _adapt_thr needs a NOT_A_RULE block: check), red_reachability, run_selfchecks, ruff |
| D3 A14 draft + k probe (docs) | 41a0ab82 | citation_guard + doc_command_guard; probe is evidence tooling, not run as a gate |
| live-path refusal named (D) | 7b3c24c8 | full pytest (test_reservoir_default_tick, test_d3_adaptive_threshold); any test pinning state() keys |
| live-unit divisor (D) | 10e63b5c | full pytest |
| k probe both streams + results, A14 decided section | 86ad4398 | citation_guard + doc_command_guard |
| D3 E1 runner + A14 k-gap rules (docs/tooling) | 064a9060 | ruff on docs/handoff/d3; citation_guard + doc_command_guard; runner is evidence tooling, not a gate; its selfcheck ran (7 s, cloud) |
| D3 E1 selection/pilot/confirmatory records, e1_cap/e1_read, seq_design r2/r3 (docs/tooling) | 0050e0ec | ruff on docs/handoff/d3; citation_guard + doc_command_guard; repeat one E1 seed on Luan's machine (single-thread BLAS) for the same rows before the result is cited (A14 Q4) |
- Dec 5 (after the wake read PASS): per-tick rule removed (000f60ea, recurrent_pool back to main's constant host);
  ext-only twin plumbed as KernelLsmPool(thr_ext_c_q=...) off the live path (tests/test_d3_ext_threshold.py, 17 pass,
  incl. spike-for-spike parity with the wake read's measured arm). Owed in the final battery: full suite +
  run_selfchecks + gradient_claim_gate on this head; e1_run.py selfcheck now refuses (it builds the removed arm).
- OWED, dated 2026-12-05 (P8 amendment item 2, A14 18:18Z): the per-tick rule's ONE 10x re-test on the units axis (a
  pool of >= 2,560 units), same endpoint (E1 C4 / F_M), bar and control, fresh seeds by its own pre-registration;
  NULL-RECORD in specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md (retest PENDING since f37dd1bf).
  Must exist (RETEST-RECORD, or the method's removal on a second null) before the next pushed arc. Mechanical since
  A14 18:31Z: the rule lives in reservoir/d3_per_tick.py, which carries dormancy_gate EXEMPT "scale-retest" (expiry
  via null_scale_gate.expiry_problem; planted case in tests/test_d3_adaptive_threshold.py).
- 2026-12-05 (D2): the D2 criticality-mask re-test at >= 2,560 units joins the same campaign as both D3 rules,
  under one pre-registration, with the same reds and reader as the 256-unit re-probe (predicted null).
  Record: specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md.
- 2026-12-28: the campaign above is CLOSED. Per-tick rule and mask: null repeated. Twin: measured harm. Both rules deleted; see the
  closing records in the two null records. Owed in the landing battery: the D3 rows above that name the deleted tests now mean
  tests/test_d3_legacy_reservoir.py and tests/test_d3_gate_arms.py.
