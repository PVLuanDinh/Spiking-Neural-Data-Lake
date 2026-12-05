# REVIEW A (DESIGN and KERNEL) of A-SECTION-CI1-v6-DRAFT.md (sha12 e4a48bb519e9): the J5 change

2026-12-04. Reviewer A, independent of reviewer B. Read only, no runs. Code: commit 3d17ed37 on claude/project-thread-gseyoc.
J1-J3 are unchanged, so REVIEW-A-ASECTION-CI1-v6.md stands for them: J1's census gap (`_growth_stop` / `_lp`) and J2's
schedule rule are still BLOCKING. J4 and J6 are still acked.

## VERDICT: FIX FIRST (J1 and J2 as before). J5 is acked with two additions.

## J5 as built
`run_task` reads `p0 = state()["reservoir_ticks"]` and `kt0 = reservoir._kt.tick_index` after construction, then
`dp, dkt` after eval, and reports `ok = (dkt == t_in * dp)`.
- The window is right. It starts after construction (and so after the pool restore) and ends after eval, so eval's
  `_drive_reservoir` calls are counted. The KernelTick rebuild at a reopen falls outside it, so summing per task is the
  sum-over-rebuilds form the frozen text allows.
- The test asserts `ok` with `P > 0` (non-vacuous).

## Additions
1. **A planted red is missing.** The test shows `ok` is true on a clean run. Nothing shows it can go false. Add one planted
   variant that advances the kernel outside a counted percept (for example, one extra `reservoir.percept` or `_tick` call
   not routed through `_drive_reservoir`) and must read `ok = False`. Without it the check could be tautological. The point
   of the D14 method is to catch kernel ticks that no counted percept explains, such as a sleep or spontaneous path ticking
   the pool.
2. **Say what a failure does.** At present `reach.ok` is only reported. State the consequence, under the frozen text's VOID
   rule: a task whose reach check fails voids that arm's seed, and the campaign rule is "ok for every task of every arm".
   Then make the driver refuse to record a counted result with `ok = False`, rather than leave it to the reader.
