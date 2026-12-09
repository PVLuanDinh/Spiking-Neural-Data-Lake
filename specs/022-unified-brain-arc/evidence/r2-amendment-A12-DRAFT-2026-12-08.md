# R2 amendment A12 -- FROZEN 2026-12-09 (reviewers A and B accepted v3 at 39c8b552e; pre-rerun; no fresh-seed data read)

FROZEN 2026-12-09 by the accepted ruling (coordinator relay 04:37Z). v3 adds the three-role replay result (below) to v2, which folded the reconciled A+B ruling
(relayed 2026-12-09 00:11Z). Amends 2.3 (R2-c3, R2-c7) and the stamp.

## A12.1 R2-c3 precondition for the structural reds (O_cursor, O_rw)
- A seed whose structural-ON twin (`twin_rw`) reports zero pruned and zero regenerated over every night of the window reads
  INVALID for O_cursor and O_rw (the c7 INVALID pattern). It is never a fired red and never a not-fired red.
- Floor: a P2 block needs at least 6 of 8 valid seeds for O_cursor/O_rw. Each block claims 2 reserve seeds up front in SEEDS.md.
  An INVALID seed is replaced by the next reserve in order. More than 2 invalid seeds means the block reads UNREAD /
  instrument finding, never a pass on fewer seeds.
- Report per block: the vacuity rate (INVALID seeds over seeds drawn) and the move counts per valid seed (pruned,
  regenerated per night). Disclosed limit: coverage is thin, about one move per valid seed (7 of 8 spent seeds moved exactly
  one slot, night 0, turnover 0.002).
- Two reds built before any rerun: A12-R1, a sign-stable substrate (no weight crosses zero) must read INVALID for O_cursor, and
  a mutant precondition that ignores the move count must read RED. A12-R2, a planted rewire (one live weight forced across
  zero before the night) must give >= 1 move and a non-empty O_cursor attribution, and with the cursor carrier neutered the
  attribution must differ.

## A12.2 R2-c7 precondition only
- A seed whose twin refit scores 1.0 at the minimum model (seed 15061: prior [20, 2, 1.0], twin [40, 2, 1.0]) reads INVALID
  for the positive control by a stated precondition. It is measurable and fixed before data. Replacement from reserves, same floor
  rule as A12.1 (P3: at least 6 of 8 valid, 2 reserves, more than 2 invalid = UNREAD).
- The stronger perturbation is NOT in A12. It stays an owed option and returns to both reviewers only if saturation proves
  common. Gate for it (A): the replay confirms saturation, and applied report-only to all 8 spent P3 states it moves W or beta on
  every seed. Then it replaces K1g_POS for all seeds (never alongside it): one seeded label permutation, redrawn until it differs
  from the original, no flipped fraction. If the replay shows another cause, c7 goes back to the reviewers.

## A12.3 Stamp
`platform_key()` stamps `sys.platform` with the pin rule's key names (win32, linux); the literal "cloud" is removed. An unknown
platform fails (raises). Old records stay unchanged, with a NOTES line. New red: an aggregate run with a `--platform` that
mismatches the records' stamp must refuse. Lands with a battery.

## A12.4 Reruns
Fresh seeds (blocks plus 2 reserves each) are claimed in SEEDS.md only after the freeze. None of 15040-15047, 15060-15067 is reused.
The old blocks stay spent: P2 RED, P3 NOT MET, 15061 INVALID by the pre-registered rule. The live restart cannot cite R2 until a
valid P2 and P3 exist.

## Replay result (2026-12-09, report-only, tree cd5745e11, win32, real tier, under HEAVY-RUN.lock)
Three roles of seed 15061 (pre_K1g0, twin_K1g, K1g_POS) rerun through `run_seed(roles=...)`, record in
`docs/handoff/r2-machine-counted-1208/replay-15061/`. Result: the replay is bit-deterministic against the counted run. W equal and beta equal between
twin and POS; both trajectories [[20, 2, 1.0], [40, 2, 1.0]], identical to the recorded rows. Together with the offline holdout probe
(single-class held-out slice, identical train and held-out index sets under the rotation, on 15061 only) this confirms
saturation as the cause: no other cause appeared. It does not run the stronger perturbation (that stays owed, A's gate).

## Frozen c7 wording (reviewers A and B, 2026-12-09)
The precondition stays the score test: a seed whose twin refit scores 1.0 at the minimum model reads INVALID for the positive control.
The single-class held-out slice is the DISCLOSED MECHANISM, not a swapped-in test. B's addition: the cause-as-test (single-class
held-out slice from `marginal_holdout` on the twin's buffer) is recorded as a REPORT-ONLY per-seed flag, so any future INVALID seed
says which route it took. A's note: the half-rotation can be an identity whenever the held-out slice is single-class, which is why
the stronger perturbation stays owed.

## A12.5 Rerun ranges, the reserve rule, spent seeds (2026-12-09; ranges only, frozen A12.1-A12.4 untouched)
Dated amendment. It changes no bar and no precondition of A12.1-A12.4; it fixes seed ranges and the handling of INVALID seeds. Where A12.1 and A12.2 say a floor of 6 of 8 valid seeds with replacement by reserve, this section is the operative rule: 8 valid seeds on every bar, reached by the reserve rule below.
- Ranges: P2 block 15100-15107, reserves 15108-15109. P3 block 15110-15117, reserves 15118-15119. Each block is 8 seeds plus 2
  reserves, run in that order. At most 2 replacements per block. P1 and the dev block are unchanged.
- Reserve rule. A reserve seed RUNS only when some bar has fewer than 8 valid seeds among the seeds run so far. Once a reserve has run it COUNTS FOR
  EVERY BAR (c1, c2, every red, the planted rows, c6, c7, c8, FAILWRITE), not only for the bar that needed it.
  A bar's valid seeds: for O_cursor and O_rw, the seeds with a structural move (A12.1); for P3's c7, the seeds whose positive control is
  neither saturated nor incomplete (A12.2); for every other bar, the seeds not INVALID by the existing rules.
  After both reserves have run, any bar still under 8 valid seeds makes the block verdict UNREAD (the bars read UNREAD). A deficit that
  the reserves left cannot fill (more than 2) is UNREAD without running them. `reserves_needed(per_seed, seeds)` returns 0, 1 or 2, or
  3 for "more than 2: UNREAD", and `verdict` never reads a partial block: with fewer than 8 valid seeds on a bar and a reserve still to run it
  raises "not read: needs reserve".
- An INVALID seed stays in the record. It is excluded only from the bars where it is INVALID. The existing total-invalid rule (a seed INVALID by the
  existing rules, such as an incomplete arm, still reads NOT MET) is unchanged for seeds that remain counted.
- Spent seeds. 15020-15027, 15030-15037, 15040-15047, 15050-15057 and 15060-15067 were each read once and are in `SPENT_SEEDS`. The old P2/P3 reserve
  lists (15030-15037 for P2, 15050-15057 for P3) were the Dec 7 cloud blocks, spent, not reserves. They are removed from the execution ranges.
  The execution path (`run_seed`, `run_campaign`, `run_process`, `run_failwrite`) refuses any spent seed with an error that names it. Reading recorded
  data (`verdict`, `seed_comparisons`) is unaffected (`check_seeds(..., reading=True)`), so the old P2 RED, P3 NOT MET and 15061 INVALID records stay readable.
  P1's reserve list 15020-15027 is the counted P1 block and leaves the execution range for the same reason; P1's 15010-15017 is unchanged.
- Semantics. Recorded decision: B's semantics with A's reserve rule: an INVALID seed excludes itself only from the bars where it is INVALID, and a
  reserve counts for all bars. A's semantics (a reserve replaces an INVALID seed outright, the INVALID seed leaving the record) is recorded as the
  losing position.
- Attribution rule (deviation 2, A12.1): "a fire with no fault latch must have non-empty attribution" stays conditional on the arm having no latch of its
  own. Two tests fire by the arm's own latch and broke when it was unconditional: test_cursor_completed_step_intended_mismatch_still_fires and
  test_r3_omission_fault_provenance[mismatch-O_cursor]. Two reds added: the arm's OWN latch with empty attribution counts as FIRED; a FOREIGN latch
  (probe not attributed, or a foreign exception) with empty attribution reads NOT FIRED. Each has a mutant that must read differently.

### A12.5 follow-up (2026-12-09, reviewers A and B, binding): block identity and the refusal of spent seeds
Appended; the A12.5 text above stands.
- The old semantics stay only for reads already recorded. The dev block, P1 15010-15017 and 15020-15027, P2 15030-15037 and 15040-15047, and P3 15050-15057 and 15060-15067 are registered in `BLOCKS` with semantics "recorded" (no reserve rule). Re-reading the recorded P1 PASS, P2 RED and P3 NOT MET blocks gives their recorded `verdict.json` fields byte for byte. "recorded" never licenses execution; that is `PART_SEEDS` and `SPENT_SEEDS`.
- The reserve rule is keyed to block identity, not seed arithmetic. `BLOCKS` holds each block's seeds, its reserves and a `semantics` tag; `verdict` and `reserves_needed` take the rule from the entry the seeds belong to (`_block_entry`). P2 15100-15109 (8 + reserves 15108-15109) and P3 15110-15119 are tagged "A12.5". A block added after A12.5 is registered with that tag.
- Unmarked blocks fail closed. A block with no registry entry, seeds spanning two blocks, or an entry with no tag or an unknown tag raises ValueError naming the seeds or block; no read falls back to a rule. Readable-but-unregistered seeds (15038-15039, 15058-15059; never run) fail closed in `verdict` for the same reason.
- Execute-refusal in every part. Any attempt to EXECUTE a spent seed (15020-15027 included) raises ValueError naming it, in whichever part R2_CONFIRMATORY_GO names, before the licence is consulted: `check_seeds(reading=False)`, `run_seed`, `run_campaign`, `run_process`, `run_failwrite` and the driver's run path. Only `check_seeds(reading=True)` reads spent data.
