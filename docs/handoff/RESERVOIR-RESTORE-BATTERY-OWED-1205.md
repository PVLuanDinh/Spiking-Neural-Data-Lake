# Reservoir restore (joins + leaves): battery owed (branch claude/reservoir-restore-1205, on PR 31)

Owner rule 2026-12-05: no battery runs until one final full battery. UNCERTIFIED, NOT TO MERGE.

| part | commit | owed |
|---|---|---|
| design note + red tests (from PR 34 fd370e52) | eb807b26 | citation_guard + doc_command_guard |
| restore_reservoir(joins=) / reservoir_from_joins (from PR 34 b7efbb0f) | 9efb17b2 | full pytest (pool/slow), dormancy_gate, run_selfchecks, ruff |
| C+D fold + PR 31 format: replay_structure (joins and leaves, pool tag, size-match), untagged refused | (this head) | full pytest incl. test_feed_readout and test_reservoir_restart; dormancy_gate; ruff |
