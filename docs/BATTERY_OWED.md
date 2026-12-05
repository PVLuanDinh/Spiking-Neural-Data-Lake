# Battery owed: bounded boot (branch claude/project-thread-mfc9fg, draft PR 20)

Owner ruling 2026-12-05 (Luan): no battery between parts; one final full battery covers everything. Each line is a
part built and pushed WITHOUT its battery. "Ran" lists the targeted checks that did run; "Owed" is what the final
battery must cover for that part. Base: 46b9d5b4 (CI0 stack).

| Part | Commits | Ran (targeted only) | Owed |
|---|---|---|---|
| F1 string sharing in the strict boot read (later retired) | 643d0c05, 973fd864, d44635c8 | identity old vs new by value; the memo tests (deleted with the memo) | full pytest + run_selfchecks + ruff on the final head |
| F29 truncated episode refused, not raised | f1814398 | tests/test_r2_truncated_episode.py | full battery |
| Grower hydrate_transitions in two bounded passes + one-shot guard | d3ec37fe, 85e15f18 | diff_grower coverage + mutants; percept transition tests | full battery |
| Two-pass strict boot read with chained receipt (steps 2+3) | 65b9de7a | ~790 R2/CI0/G5/G9/replay-hydration tests; identity on 6 journals; 7 mutants | full battery incl. pool and timing tests |
| Review folds (framed prefix digest, lock over hydrate, decode error as prefix change) | 2d295b60 | bounded-boot tests; mutant set | full battery |
| No lake rewrite between boot scan and grower attach | 126c60e3 | the test itself (planted red seen) | full battery |
| Checkpoint cursor checked in pass 1 (walk cut c) | 692e52c9 | bounded-boot, R2 hydration, truncated, percept, G0c, replay-hydration instrument tests; identity on 6 journals; 2 new mutants | full battery; the replay-hydration instrument's live arms end to end |
| Runtime walk count (4) over a real reopen | f4e09445 | the test itself (planted red seen) | full battery |
| Design notes r2/r3/r3.1, this log | f8567c2f, 9e0c564d, 0721481a, (this commit) | none needed | citation_guard / doc_command_guard in the battery |
