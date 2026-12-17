# G1C-RETEST reference files (for the step 3 reopen amendment, draft PR 51)

- FINDING-LOOKAHEAD-1202.md: the 2026-12-02 finding, copied unchanged from the local ticket.
- LOOKAHEAD-READABLE-DRIVE-1202.out: the two result lines of the test-only TAG 9003 run, copied unchanged.

The script that drew TAG 9003's fixed per-category pattern was not kept: no copy was found on the
machine on 2026-12-06 (the instrument g1c_real_pool.py carries only the TAG 9001 self-check). The
finding states the recipe: the encoder output replaced by a fixed 64-wide pattern per category, with
the same arms, shift, readout and t rule as the registered TAG 232 check.
