# Reservoir restore (joins + leaves): battery owed (branch claude/reservoir-restore-1205, on PR 31 99c4705a)

Owner rule 2026-12-05: no battery runs until one final full battery. UNCERTIFIED, NOT TO MERGE.

| part | commit | owed |
|---|---|---|
| design note + red tests (from PR 34 fd370e52) | fa1e6fd3 | citation_guard + doc_command_guard |
| restore_reservoir(joins=) / reservoir_from_joins (from PR 34 b7efbb0f) | 51811aaf | full pytest (pool/slow), dormancy_gate, run_selfchecks, ruff |
| C+D fold + PR 31 format: replay_structure (joins and leaves, pool tag, size-match), untagged refused | 64f4a2ea | full pytest incl. test_feed_readout and test_reservoir_restart; dormancy_gate; ruff |
| encoder-swap row refused by name (C's condition) | 5659a7c8 | full pytest; ruff |
| reservoir record v4 definition (members, watermark replay, reds) | 4ff56aeb | full pytest (test_reservoir_record_v4, test_reservoir_joined_restore, test_recurrent_pool, every file pinning brain.py constants); run_selfchecks; citation_guard + doc_command_guard; ruff |
| v4 fold (row kinds, ring check, P refusal, size check, in_flight format) | 9f224e2a | as the v4 line; plus test_reservoir_default_tick (restore path changed) |
| OWED with the v4 writer: KernelTick faulted latch surfaced in brain.py (state field, refused-save count, recovery) | not built | lands with the v4 writer when PR 33 meets this branch |
| in_flight normalisation (D, 10:46Z) | (this commit) | test_reservoir_record_v4; OWED at the meet: a red with a real Phase B ring pool (empty and non-empty) |
