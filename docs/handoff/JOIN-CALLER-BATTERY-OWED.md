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
| C+D second fold: driver excludes a structure-refused seed from every arm (named, counted) before any result; check_feed_record docstring (no threshold claim); prereg second-fold section with pin numbers | 9e78a87 | full pytest (ran test_join_law_feed, test_join_contrast_feed_pilot: pass), ruff; doc gates |
| merge PR 30 head (p4c fix 9f57c8d3); take growth_loop.py, grown_feed.py, capacity_certificate.py, placement.py + tests test_certificate_live_probe / test_join_contrast_seed_block from PR 23 dda8fe07 (deepcopy fix, frozen-only licence label, named seed block on landing keying); FEED pilot driver moved from research/ into feed_readout (P4c ratchet: research 25 > 24) as run_feed_pilot_seed, site density = DENSITY_FIXTURE_PER_MM2 | (this commit) | full pytest (ran join/feed set + certificate_live_probe + seed_block + growth_loop + fcc_e2b_pieces: pass), ruff; p4c_ratchet --assert OK; dormancy_gate, gradient_claim_gate, unit_label_gate density literal |
