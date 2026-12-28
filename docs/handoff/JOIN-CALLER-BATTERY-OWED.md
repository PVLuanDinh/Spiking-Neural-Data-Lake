# Join-fed unit live caller (T117a): battery-owed log

Branch claude/project-thread-a4e6s9, base main f37dd1bf. UNCERTIFIED, NOT TO MERGE. No battery run (Luan, 2026-12-05).

| part | commit | owed by the final battery |
|---|---|---|
| design note JOIN-CALLER-DESIGN-1205.md (docs only) | 102d098 | doc gates: citation_guard, doc_command_guard --assert, ruff (no src change) |
| design note r2 (answers to debate round 1, docs only) | 3896b53 | doc gates: citation_guard, doc_command_guard --assert |
| design note r3 (DECIDED text, docs only) | aad74c9 | doc gates: citation_guard, doc_command_guard --assert |
| leave infrastructure: join.v2 rows (prior sources, unit_crc, pool tag, feed-column crc), plan_leave/apply_leave, leave_joined_unit, rebuild replays leaves | 8df6b74 | full pytest (ran only tests/test_join_leave.py, tests/test_feed_readout.py and the join tests of tests/test_recurrent_pool.py, all pass in cloud); run_selfchecks (recurrent_pool + feed_readout self-checks); determinism, replay and manifest gates; dormancy gate (feed_readout EXEMPT reason does not yet name leave_joined_unit, left for the owner of dormancy_gate.py); ruff check + format (clean on the four files) |
| contrast pre-registration DRAFT r1 (docs only) | f5021b0 | doc gates |
| reviewer fixes r5: leave walk stop, left-unit drive mask in step, untagged rows refused, behavioural restore red, unit_crc model key | a4bd42b | full pytest (ran test_join_leave 13 + test_feed_readout + join/copy tests of test_recurrent_pool, all pass); run_selfchecks; determinism/replay gates (step() now masks left units: no effect on a pool with no leave); ruff clean |
| option (c) encoder row helper + note r6 (P4d wiring gap named) | 99c4705, c9049d8 | full pytest (ran test_join_leave 14, passes), run_selfchecks, ruff clean |
| left-unit mask index prebuilt at each leave (reviewer C note) | 653b5f0 | full pytest (ran test_join_leave + test_feed_readout, pass), determinism/replay gates, ruff clean |
| _FloatTwin mask (reviewer D), prereg r2 DECIDED text, note r7 | 8ed4105 | full pytest (ran test_join_leave, test_feed_readout, twin/b3/join tests of test_recurrent_pool: pass), run_selfchecks (recurrent_pool R-b3 red), sample_size_gate on the prereg once frozen, ruff clean |
| dormancy EXEMPT names leave_joined_unit | 7837ec2 | dormancy gate --assert + its self-check, ruff |
| contrast reading + permuted_row + dated seed-gate widening (772000-772063) + prereg r2 wording | 91e36d5 | full pytest (ran test_join_contrast_reading 10 + test_join_leave + test_feed_readout: pass), run_selfchecks (feed_readout main), sample_size_gate once frozen, ruff clean |
| prereg FREEZE (sha256 a7c830b1467159f59e9c9eaae538f26ce9942a5e31302f3f819b0c184d85b427) | 18f32e3 | doc gates; sample_size_gate --assert on the frozen file (its P1 section is filled after the pilot by a dated amendment, which the gate must accept) |
| join_in_transaction (r3 point 3: join on a copy, commit only if it holds) | 255ffcb | full pytest (ran test_join_leave 15 + test_join_contrast_reading: pass), ruff clean |
| B2 feed-column options note (docs only) | ef30faf | doc gates |
| prereg amendment A1 (FEED never solves A), proposed | d87a69f | doc gates |
| FEED-only pilot slice driver (research/join_contrast_feed_pilot.py, injected B2 law, NOT RUN) | 198656b | full pytest (ran test_join_contrast_feed_pilot: 2 pass), ruff; p4c_ratchet / doc_command_guard if they scan research/ |
| prereg amendment A2 (B2 feed-column law, return rows), proposed | f4faf92 | doc gates |
| A2 law in code (feed_readout.join_law_feed_column, feed_column_digest, expected_out_degree) + pilot driver wired (unit_sign, zero_return_rows, floor guard, per-unit targets, void units; MAX_UNIT_IDS) | 4c471a1 | full pytest (ran test_join_law_feed 3, test_join_contrast_feed_pilot 4, test_join_leave, test_join_contrast_reading: 33 pass), ruff; dormancy_gate (new public helpers in feed_readout, consumer is research/ only), gradient_claim_gate |
| merge of landing head 0894a34 (PR 18; R-KEY-UNIQUE candidate keying) into PR 31 | 44dc3ec | full pytest after merge (ran join/feed set: pass) |
| A2 aligned with C+D settled law: per-entry (row, slot) coin and key, feed_column_record (journaled pairs), return_fallback_weight / return_start_reading, seed-level void; driver uses lake-unique ids + grown_source(ledger); A2 text items 1, 2, 4, 5 | 7e37514 | full pytest (ran test_join_law_feed 6, test_join_contrast_feed_pilot 4, test_join_leave, test_join_contrast_reading, test_feed_readout: pass), ruff; dormancy_gate + gradient_claim_gate (new public helpers, research-only consumer); doc gates |
| C+D A1/A2 condition folds: solved_once, require_out_degree, check_feed_record + structure in feed_column_record, driver wired; prereg folded section | 9aa42fc | full pytest (ran test_join_law_feed 9, test_join_contrast_feed_pilot 4: pass), ruff; dormancy_gate + gradient_claim_gate (new helpers); doc gates |

Owed, scale (C+D condition 6, 2026-12-05): join_law_feed_column builds one RNG per sign-matched entry (~N k / 2 per unit). Trigger: a pool above 2,048 units or a per-unit draw above 1 s. A faster form is a new law name.
Owed, adapter owner (C+D condition 5; D: a condition of ANY live use of the feed law): check_feed_record inside GrowthLoop / CanonicalGrowthAdapter admission (today the pilot driver checks after A's growth run, before any result is opened).
2026-12-23 (PR 177, reviewer D): check_feed_record is deleted with the closed contrast. A pool mismatch is now refused at bind (check_feed_law, FEED_LAW_POOL). Still owed before the first live join, adapter owner: a pool structure check at admission.
2026-12-28: that check is BUILT (24f44424f, PR 223, in batch 17): `CanonicalGrowthAdapter.admit` calls `feed_law.check_law_pool` before anything is installed, so a pool of another size or params fingerprint than the law's is refused (FEED_LAW_POOL). Test: tests/test_join_test_brain.py::test_an_admission_on_another_pool_than_the_law_was_drawn_on_is_refused.
| C+D second fold: driver excludes a structure-refused seed from every arm (named, counted) before any result; check_feed_record docstring (no threshold claim); prereg second-fold section with pin numbers | 9e78a87 | full pytest (ran test_join_law_feed, test_join_contrast_feed_pilot: pass), ruff; doc gates |
| merge PR 30 head (p4c fix 9f57c8d3); take growth_loop.py, grown_feed.py, capacity_certificate.py, placement.py + tests test_certificate_live_probe / test_join_contrast_seed_block from PR 23 dda8fe07 (deepcopy fix, frozen-only licence label, named seed block on landing keying); FEED pilot driver moved from research/ into feed_readout (P4c ratchet: research 25 > 24) as run_feed_pilot_seed, site density = DENSITY_FIXTURE_PER_MM2 | 64f5aa6 | full pytest (ran join/feed set + certificate_live_probe + seed_block + growth_loop + fcc_e2b_pieces: pass), ruff; p4c_ratchet --assert OK; dormancy_gate, gradient_claim_gate, unit_label_gate density literal |
| take growth_loop.py, capacity_certificate.py + tests test_certificate_live_probe / test_capacity_certificate from PR 23 9e00246c (frozen + grown segment licence); attempt-2 record; prereg re-dated; attempt-3 freeze record | a0fe9fe | full pytest (ran certificate_live_probe, capacity_certificate, inseparable_mapping, growth_loop, fcc_e2b_pieces, seed_block, join/feed set: pass); doc gates |
| A3 r2 screen code: feed_readout.screen_candidate / screen_pick / SCREEN_ORDER (NOT RUN) + pick red; A3 text update (A+B adapter limit) | b17993b | full pytest (ran test_join_contrast_feed_pilot 5: pass), ruff; dormancy_gate, gradient_claim_gate; doc gates |
| A3 r2 screen code folds (C+D): exact eight seeds, port_control_owed, adapter item checks + INELIGIBLE rows, DATA (history absent) label, screen_report; prereg folds | 705bc9a | full pytest (ran test_join_contrast_feed_pilot 8: pass), ruff; dormancy_gate, gradient_claim_gate; doc gates |
| take growth_loop.py from PR 23 6213f824 (CANONICAL_PROBLEMS += c1d) + tests/test_growth_loop.py from it; test_taught_problems_home message constants (c1d); A3 lines before attempt 4; attempt-4 freeze record. NOT taken: test_canonical_adapter_problems.py (needs growth_campaign.C16_PROBLEMS, not on this base) | 21b526d | full pytest (ran growth_loop, taught_problems_home, certificate_live_probe, seed_block, feed_pilot, fcc_e2b_pieces: pass); doc gates |
Owed when the join contrast moves to a PR 23 head at or after e8e4abd2 (T6c piece A, taught guard 2; coordinator 11:20Z): prereg line that a home holding a not-rolled-back taught_refusal row voids that seed, and any fixture that installs units by hand and then runs a loop through the grower journals births and spend.
| rung 5a runner: feed_readout.pool_arm / pool_stream / pool_raster / pool_cell / e1_capacity + tests/test_join_pool_contrast.py (4); 5b DECIDED record | 147e2003 | full pytest (ran test_join_pool_contrast 4: pass), ruff; dormancy_gate (research-only consumer), gradient_claim_gate; doc gates |
| rung 5a: wake_stream, pool_harm_label (D3-form bound), pool_c1_reading (MDE), pool_sizing + reds; plan r2 text fixes 1-2 (C) | 91959626 | full pytest (ran test_join_pool_contrast 7: pass), ruff; dormancy_gate, gradient_claim_gate; doc gates |
- 2026-12-05 R4 (92e50515 merge of Phase B 31515fd4; wrapper 92426c34; C+D fold at this commit):
  leave_joined_unit copy-read-commit, replay_reader_leaves, dormancy_gate text for feed_readout.
  Owed: full battery; dormancy gate; real-reader integration (G3 held_items + steps 6-8 line_map /
  mark_left / read with left_units); scale row: two whole-pool copies per leave, delta read owed
  before pools of millions of units; Phase B's stale-test fix 72811af5 to merge next.
- 2026-12-05 R4 lot (C+D 18:47-18:50Z): retry key over reader state_mark; join_in_transaction is
  the leave's mirror (a2) and refuses while an open reader is bound (R2 held);
  RESERVOIR_READ_SITES plus a static AST red; dormancy text. Owed: full battery, dormancy gate
  run, real-reader integration.
- 2026-12-05 C+D confirmed PR 31 at f5d4725e. Carried for the live caller:
  (1) The caller joins only through join_in_transaction, never join_fed_unit directly; that goes
  in the caller's red when it is wired (C).
  (2) For the first-live-join ask (D): growth is problem-driven and a problem at its budget stays
  open, so under the "wait" default a brain with any standing unsolved problem never joins and
  the JoinWaits count only grows. Read the default as "joins stay off until readout widening (R2)
  lands", not as a short delay. The T131 result bears on taking R2 off hold.
  (3) Low, for brain.py's owner: make_brain's docstring lists posed_code_crossing but not
  neuron_models.
- 2026-12-05 scale: per-join cost stays O(N) (whole-pool fingerprint + compile); past ~10^6 units needs an incremental fingerprint/compile = record-format row (reservoir record owner). JOIN-SCALE-NOTE-1205.md.
- 2026-12-05 batched replay (C+D 19:22Z): the final battery runs the row-by-row path (replay_structure(..., batch=False), rebuild_joined_pool(..., batch=False)) over every journaled ledger as a NAMED AUDIT: the batch checks only the last (or watermark) row's params, so a corrupt middle row's params pass it (pinned by tests/test_join_batched_rebuild.py::test_a_wrong_middle_row_params_pass_the_batch_and_only_the_row_by_row_audit_sees_it).
- 2026-12-05 scale (C+D): the params fingerprint is a 32-bit CRC and does not cover encoder rows or Dale signs: thin as the only structural proof at millions of units. The record-format row should use a strong per-row hash combined incrementally (also makes a join O(k)). Each transaction scans every ledger event several times: grows with the lake, not the pool.
- 2026-12-05 batched replay still grows pre/w/w_in by a list round trip per row (grow_rows over tolist), O(N k) per row in Python; only compile + fingerprint are deferred. n=256, 32 rows: 0.092 s row by row vs 0.053 s batched.
- 2026-12-05 (D 19:45Z): the row-by-row audit must actually RUN in the final battery (not only exist). Each join still copies whole arrays, so the batch saves a constant factor, not an order, until the incremental hash + compile row lands. The first live restart on the batched path stays Luan's own yes.
- 2026-12-05 MEDIUM (D 19:58Z), fix when the live caller wires join rows into Brain: Brain._restore_reservoir catches every Exception and returns "refused: fresh pool", so a re-raised MemoryError/OSError from the batched replay would become a silent fresh 256-unit pool at boot. That catch must let host faults through, with a red. Not live (Brain passes no join rows).
- 2026-12-05 low (C+D): after a re-raised host fault the pool (and rebuild_joined_pool's caller's pool) is half replayed and uncompiled: unusable; no caller may catch the error and keep using it (docstring line added in _fall_back).
- 2026-12-05 low (D): _at_rest makes a whole-pool copy before the snapshot copy, so a batched restart holds about three pools at peak.
- 2026-12-05 (D): batch_log is in-process only; it reaches state() when the Brain wiring lands, as the leave digest log does.
- 2026-12-05 (C+D 20:14Z): joins stay OFF the live brain until the answers re-read (recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md, after the T4 re-cut names the reader) exists; until then a join/leave row's held read judges nothing about the wiring and is never no-harm evidence. The first live join stays Luan's own yes.
- 2026-12-05 fingerprint v5 (C+D decided, POOL-FINGERPRINT-V5-DESIGN-1205.md r1): Luan's own yes, in the one combined restart ask: the live writer's step v2 -> v5 on the real lake (backup + rollback named), any real-lake record migration, any change to stored weight precision. Owed: joins many units per transaction at 10^9 with the written bisect rule; incremental compile + reverse index; capacity-doubling arrays; ledger index on-disk form (G3) before 10^6 joins.
- 2026-12-05 v5 writer (C+D on ef84460a): the record stores unit ids and the left set (in row digests, not in arrays); a v5 row without rows_touched is refused; native row-digest loop owed before ~10^7 units (17-22 us/row in Python); edge-count check lands with the per-chunk audit.
- 2026-12-05 (C on d667c81e): replace_encoder and lesion restart the v5 sums with no structure row; on a persisted pool each needs a journaled row kind (the committed encoder swap row is one; a lesion row kind is owed), or restore will mismatch.
- 2026-12-05 ~21:25Z incremental compile library (INCREMENTAL-COMPILE-DESIGN-1205.md r1): kernel_tick
  plan_patch/apply_patch/TableWideChange + shared _checked_edges/_quantise; recurrent_pool _all_edges,
  _row_edges, _patched, table_check, edge_sums/table_edge_sums/patch_edge_sums. Reds
  tests/test_incremental_compile.py (22). NOT wired: apply_join/apply_leave still full-compile; the
  wiring (patch on the transaction copy, maintained sums on the pool, boot check at restore) and the
  capacity-doubling arrays are the next commits. Battery owed: full suite after wiring.
  gradient_claim_gate UNDETERMINABLE=2 and p4c_ratchet are red on the base without this commit too.
- 2026-12-05 ~21:25Z answers re-read, the commit that fills <READER> must also (C+D): move
  REACH_CENSUS["reader"] to the driver's pinned commit in the same commit, before any seed; extend the
  pinning red to assert the census reader string equals the driver's pinned commit; add a dated note
  that on non-combo problems every split draws from the teach items (taught_problems._episodes), so
  "solved" = recall of taught items on validation and future alike (only c1d, ac1d, PD-P1 have own items).
- 2026-12-05 ~21:35Z (C+D lows on 2490c3d8): the PER-CHUNK table audit the scrub needs (read one source
  chunk's bundles through by_pre and compare with that chunk's maintained sum) is NOT built; table_check
  is the full boot check only. The flush table digest retires only when the per-chunk audit lands.
- 2026-12-05 gradient_claim_gate --assert is red (UNDETERMINABLE=2 > baseline 0) on PR 31 e5123c84
  before the incremental compile commit; not fixed or waived here.
- 2026-12-05 p4c_ratchet --assert is red on PR 31 e5123c84 before the incremental compile commit (the
  known landing red: an unregistered research file); not fixed or waived here.
- 2026-12-05 ~21:55Z (C+D, plan change for (e)): capacity-doubling state arrays OWED, trigger =
  copy-free transactions (until then the transaction copy's O(N) dominates; tx-cost-1205.jsonl).
  Built instead: growable.grow_array (numpy, byte-identical to grow_rows/grow_vector) in apply_join.
  unit_label_gate's row-growth census sees neither the old list round trip nor grow_array in
  apply_join (the join row is journaled, not ticketed): for the gate owner, not changed here.
- 2026-12-05 (C low on fa499eb3), when PR 31 and PR 48 meet: extend the census pinning red to assert
  REACH_CENSUS["reader"] is a prefix of READER_SRC in docs/handoff/read-length-reset/drive.py.
- 2026-12-05 ~22:20Z (i) shared read-only bundle arrays: reservoir/kernel/join/phase-b/posed-actor
  suites pass in the cloud except tests/test_kernel_recflag.py (3 reds, also red on the base without
  this commit: goldens pinned to Luan's machine). test_g9_posed_actor's persisting-Brain census was red
  on the base (feed_readout's FEED pilot and certificate screen build make_brain(persist=True) in a
  throwaway home since 64f5aa68): listed now as ("true", False). Full battery owed.
- 2026-12-05 ~22:45Z wiring (incremental compile r1 (a)/(d)): apply_join and apply_leave (non-deferred)
  patch a share_table copy of the live table instead of a full compile; the batched replay keeps one
  full compile at its end; replay_structure ends with table_check (table vs rows) and starts the
  maintained edge sums, which later joins/leaves update and a lesion restarts. The params fingerprint
  (v4's CRC over every live edge, ~0.42 s at 10^5) still runs per join: it dominates a join after the
  patch and retires only with the v5 record (Luan's yes for the live writer step). Join/leave/record/
  restore/posed-actor suites pass in the cloud (464 tests, kernel_recflag goldens excluded). Battery owed.
- 2026-12-05 (D, standing medium, for the T117a live-caller wiring): Brain._restore_reservoir catches
  every Exception, so once join rows are wired a table_check refusal at boot (or any replay refusal)
  would become a silent fresh pool. The wiring must let these refusals through, with a red.
- 2026-12-11 (C+D rulings on the connection-picking checks, c919c183), built in one commit: the live
  caller (join_in_transaction) joins with the coin OFF and each row carries REPOINT_RULE; join_hold and
  leave_hold rows carry n; join_in_transaction refuses past JOIN_GROWTH_LIMIT = 1,024; join_sleep_batch
  joins one sleep's units in unit id order, ascending, recording sleep_order on each row; the spectrum
  finding test runs at 1,024 / 2,048 / 4,096 too. Join/feed-readout/joined-restore and the
  recurrent-pool join and spectrum tests pass in the cloud; full battery owed.
- OWED (C+D 2026-12-11), the first-live-join ask to Luan must say in plain words: joins go live WITHOUT
  the coin until read (b) (the NOCOIN arm) says otherwise, so a joined unit gets only its feed's place
  and its own drawn row (its k inputs), and no existing unit's entry is re-pointed at it: no born unit
  hears it (wording fixed 2026-12-11; "NO incoming recurrent entries" was wrong).
- OWED (C+D 2026-12-11), drift ruling: mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1
  mix crosses 0.051 between 1,024 and 2,048 units (the coin rescale does not touch it). Live joins hold
  at JOIN_GROWTH_LIMIT = 1,024 (a dated safety hold, never a capacity bound) until a ruling: change the sign forcing under 8:1, or accept it on a
  measured read of mean weight vs N that shows no harm.
- OWED (C+D 2026-12-11): coin rescale to (1/(N+1)) / matched share under its own dated pre-data
  amendment (draft docs/handoff/JOIN-COIN-RESCALE-AMENDMENT-1211.md), signed by C+D before code;
  lands before the first live join at any size above 256. Then pre-data texts for the retention dose
  read (a) and the NOCOIN contrast arm (b). LATER: the geometric-skip sampler, after the rescale's law
  red passes (exact-expectation red + distribution test; a dated line naming every pinned digest that
  moves if draws change for a given (unit, N)).
- 2026-12-11 coin rescale BUILT (amendment r1 signed by C+D): reds R-EXACT/R-SAMPLED/R-REPLAY pass in
  the cloud; join-touching cloud suites pass (one base env red). OWED on Luan's machine: any pinned
  golden over a drawn join (tests/pin, fingerprint pins) re-checked; a moved one is listed by test and
  value in a dated line before anything else changes.
- 2026-12-14 (fed-unit join thread, branch claude/project-thread-0m8ks7 on this head; reviewers A+B as
  Opus subagents, A CONFIRM, B's two fixes folded): (1) PLAN-FINAL G3 still-owed line (PR 66), the
  determinism red at each measured N: tests/test_join_determinism_n.py grows the born pool through
  join_sleep_batch (coin OFF) to 257, 512 and 1,024 on two lakes; byte-equal pools, a restart replay
  from the REOPENED lake file (batched route asserted, then the row-by-row audit) rebuilds the same
  pool, identical rasters; [1024] is marked slow (~40 s). (2) G11/T142 join cost: check_feed,
  _retire_column (retires the 12-05 "grow_rows over tolist" item), _live_edges and the coin-OFF
  draw_join are numpy with the same bytes (tests/test_join_cost_vectorized.py pins each to the old
  loop). Measured in the cloud, one live join at 256+64 joins: 0.040 -> 0.018 s; a raw coin-off join
  (draw + dry + apply): 9.2e-6 -> 6.0e-6 s per unit at 2,560, 1.20e-5 -> 8.2e-6 at 10^5 (still O(N):
  the v4 params fingerprint, ~4 per live join, stays until the v5 record). No drawn value, journaled
  field or fingerprint moves. Owed: the PC selected battery (feed_readout / recurrent_pool /
  grown_feed importers + self-checks), pinned goldens re-checked on Luan's machine.
