# D3 + joined-pool restore: battery owed (branch claude/project-thread-uuvpcs)

Owner rule 2026-12-05: no battery runs until one final full battery. UNCERTIFIED, NOT TO MERGE.
Base: main f37dd1bf. Each line: part, commit, what the final battery owes. Targeted tests named here were run in the
cloud (py3.14t) only to see red then green; they are not a battery.

| part | commit | owed |
|---|---|---|
| D3 Change A re-land (gate arms on KernelLsmPool) | dccca48e | determinism_gate --assert and replay_gate --assert (pool arms print EQUAL/FIRED), run_selfchecks, full pytest |
| Joined-pool restore: design note + red tests | fd370e52 | citation_guard + doc_command_guard on the note |
| Joined-pool restore: reservoir_from_joins + restore_reservoir(joins=) | b7efbb0f | full pytest incl. pool/slow markers (test_reservoir_restart, test_feed_readout), dormancy_gate, run_selfchecks, ruff |
