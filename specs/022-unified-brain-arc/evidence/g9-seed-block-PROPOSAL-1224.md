# A new seed block for G9: proposal, 2026-12-24

**Agreed as text by A, B, C, D and the G3 thread, 2026-12-24.** No code is changed, no seed is claimed, nothing is run. The keeper checks the block against the seed board when the PC is back; until then it is only proposed.

## 1. Why

Growth admission accepts only seeds 9000-9999. By the G3 thread's count about 230 of them have no named use, and G3's grow-on-failure test (80) and the growth confirmation (108) need 188. G9 needs 8 for its screen, 17 for its pilot, and 49 to 69 for its need test: 74 to 94 in all, plus 8 for a development block. They do not fit. It is tighter still than the count says: each growth confirmation run also draws positions from up to 15 seeds in a row.

## 2. The block

**672000-735999, for G9 only. A run may use every 64th number as its seed: 672000, 672064, 672128, and so on, 1,000 seeds in all.** The 63 numbers after a seed belong to that seed and are never a seed themselves.

| Use | Seeds | From the clean list (section 4), in order |
|---|---|---|
| Screen | 8 | the first 8: 672064 to 672640 |
| Pilot | 17 | the next 17: 672704 to 673792 |
| Need test | up to 69 | the next 69: 673856 to 678912 |
| Development block for the time budget B | 8 | the next 8: 679040 to 679552 |
| Spare | the rest, 762 | from 679616 |

A 70th need-test seed would need Luan's yes first (sign-off text, row 11).

"To" means along the clean list, not every number between. **The board line reserves all of 672000-735999 for G9,** so no other thread takes the numbers in between; the listed seeds are then claimed inside it. The spares are there because the full campaign's mean-score parts could need hundreds of seeds; whether to run that is Luan's choice later, and nothing here asks for it.

Why not a smaller block: the size costs nothing (G9 runs only on listed seeds), and a second new block later would mean this whole change again.

## 3. How it stays clear of positions drawn from neighbouring seeds

- **The problem.** Each batch of new units draws its positions from the number `seed + batch number`. A run that grows to 135 units admits 15 batches, so a run on seed s also uses s+1 to s+14. A second run on seed s+1 would then place its units almost exactly as the first did, one batch later, and the two would not be independent.
- **The fix is the spacing.** The batch number counts all batches in one brain, over all its problems. 64 numbers cover four problems of 15 batches (60). Two G9 seeds can then never share a position draw.
- **What the spacing does not cover.** It fits arms that grow in batches of nine. Arm A7 grows one unit at a time, up to 156 over three budgets, and a brain with more than four problems at 135 units also passes 64. Neither is read today. Each needs its own spacing rule first, and until then its pose is refused at the start, not at batch 64.
- **One count for the whole brain.** `make_admission` has an option (`per_problem_ledger`, used by G10) that starts the count again at 0 for each problem. G9 leaves it off, because its problems would then share positions.
- **At the edge.** Position numbers wrap round at the end of a block. The last seed is 735936 and its 63 numbers end at 735999, so nothing wraps.
- **Other draws are already safe.** New units' starting weights are keyed by a text holding the seed, the problem and the unit's place in line, so neighbouring seeds share nothing there.

## 4. How it stays clear of used seeds

- **Direct use.** On every branch of the repository (415 references), I searched code files for a number in the block, and .md and .txt files for one beside the word "seed". None is a seed: the hits are byte counts, timings and network sizes. The closest named seed ranges are 741000-743999 and 772000-772063 above, and 261019-261137 below.
- **Not searched:** the board itself (on the PC), files kept only on the PC, and all of the project's shared files. A narrower look at the shared G2, G3, G9 and G10 folders and the T131 folder for a written range found none. **The keeper's check decides.**
- **Hard limit.** A brain seed must be at most 999,999. The block is inside it.
- **Indirect use.** The code also makes other whole numbers from a seed: `seed + 7,777,777`, `+ 8,888,888` and `+ 9,999,999` for the read orders, `seed × 1000 + 1, 2, ...` for the reader's starting weights, and `(1,000,003 + seed) × 31 + ...` for the reservoir. I compared all of these, for the 1,000 seeds, with the same numbers for every other seed from 0 to 999,999.
  - Between two G9 seeds: no shared number.
  - With other seeds: 136 of the 1,000 share one, always for two different purposes (one run's text order and another run's starting weights, for example). That is probably harmless, but leaving them out costs nothing. **The clean list is the other 864.**
  - The script is `g9-seed-block-check-1224.py.txt`, beside this note. It covers the integer draws listed here, with up to 16 answers per reader; it does not trace every draw in the repository.

## 5. What has to change in the code

1. **`growth_loop.py`:** add `G9_BLOCK = (672000, 736000)` and the spacing 64, with the date and the board line, and let `seed_block` accept it by name. Every guard that takes this block by name, the growth loop's own as well as `make_admission`, refuses a seed off the spacing. Every default stays 9000-9999, so no other caller changes.
2. **`make_admission`:** for this block, refuse a seed that is not on the spacing, and refuse a number of 64 or more added to the seed (the check is on the number really added, whichever count it comes from). Without the second check a long run would run into the next seed's numbers unseen. G10's run block stays refused here, as today.
3. **`growth_confirm.pose`:** G9's screen builds its arms through this function, which uses 9000-9999 for both the brain and the positions. It needs an optional block, off by default. **That file is part of the growth confirmation's frozen build, so this waits until the confirmation has been read.** G9's screen waits for the same result, so no time is lost. Two conditions from the G3 thread, both accepted: with the block left out the pose stays byte-identical, with a test, because the grow-on-failure driver (PR 174) uses the same function; and if that driver's test is still running then, the change also waits for its last seed.
4. **G9's own files:** `g9_screen.py` passes the block, a G9 pose whose arm and problems could need 64 batches or more is refused before it starts, and the claimed seeds go into its `SEEDS` and into `g9_recut_run.SEEDS`. This is the commit that lifts the hold, and it already goes to C and D.
5. **Tests:** a seed on the spacing is accepted by name and refused by default; a seed off it, a batch number of 64 and any other block are refused; two neighbouring G9 seeds share no position over 64 batches; and a posed brain on such a seed is saved, started again and read. `test_no_block_but_g3s_and_g10s_is_registered` says today that only two blocks exist and must be changed openly.

Reviewer D's three points, added 2026-12-24:

- **Two places, or none.** `growth_confirm.pose` hands the block both to the returned keywords (`allowed_block`, against which `pose_taught` checks the brain's seed) and to `make_admission`. A test shows that naming only one is refused. With the block left out, the returned keywords gain no new key.
- **Show the batch count before the claim.** A batch number of 64 stops a run midway, after the computing is spent. So each G9 plan shows, before its seeds are claimed, that its largest run (all problems in one brain, times the batches each can admit) stays under 64. More than four problems at 15 batches does not fit.
- **No change under a running test.** `growth_loop.py` is part of the source record that the growth confirmation and the grow-on-failure test keep. Items 1 and 2 may land earlier, but both tests finish on their own pinned commits, and no working copy moves in the middle of a test.

Reviewer A's points, added 2026-12-24:

- **A stop midway is not a failed solve.** A plan that could need more than 64 batches in one brain (numbers 0 to 63) is refused before the first teaching. If a run still reaches the limit, its row is VOID.
- **For G9's test seeds only, never for a live brain.** 64 batches of nine are 576 units, and a live brain must be free to pass that.
- **A later change could end the need for spacing:** drawing positions from a text key, as the starting weights already are. It is not part of this proposal.

Reviewer C's four folds for the code commit, added 2026-12-24:

- **The count before the start comes from the real budgets.** It adds `k_max` times the whole batches in each problem's budget, over the problems, from the budget the ledger really opens, not a typed 15. A problem with more than 52 texts opens higher.
- **The block is not saved with the pose.** The restart test shows that posing again with the block goes on, and that posing without it is refused.
- **672000 counts as a real seed.** `g9_arms` treats only 9900-9999 as fixtures, and `g9_recut_run.SEEDS` does not hold it. The tests use the screen's own `pose_for`, add a row marked "tests only", and do not widen `RED_SEEDS`.
- **Test the stop midway.** A brain at batch 64 gives a VOID row, not "not solved", and writes no birth row.

**DATED 2026-12-28 (reviewer C).** The text above says both "more than 64" and "64 or more". The stricter holds: a plan that could need 64
batches or more is refused before the first teaching. The code (PR 221, `G9Arm.check_batches`) does that.

Nothing else needs the block: the reader's fixture check (9000-9099 and 9900-9999) and the seed checks of G3, G5 and G10 stay as they are. The random-column arm's own check already takes a block by name.

**A test can only use an exposed seed.** The tests in 5 use grid seeds that are not on the clean list and so are never claimed for a run: 672000, and for the test of two neighbours 674944 and 675008.

## 6. G9's older proposed seeds

G9 no longer needs **9080-9087**, **9456-9472** or the fallback **9120-9136**. They were only proposed, never claimed. If this proposal is refused, G9 asks again; it does not take them back by itself.

Two signed or drafted texts name them and need a dated line once this is agreed:
- the sign-off text, S9 and row 12 (S9 is signed, so the line goes to C and D);
- the rule in the campaign draft that G9's seeds lie inside 9000-9999 (R1.9, C4). The dated line goes under the old text: G9's seeds come from the clean list in 672000-735999, the guard takes this block by name, and fixtures stay in 9900-9999. G3's default guard stays 9000-9999 for every other caller. The old text stays standing.

Three more places rest on the old rule and get the same dated line: R1.11's development block ("inside the C4 carve"), line 61 of the item 4 values draft (the development block, which now has its own eight seeds in section 2), and the text at `g9_recut_run.py:47` (with the code change).

## 7. What I ask

- **G3 thread: agreed, 2026-12-24 00:42Z,** on the text at 4db0e795d, both the block with its spacing and the optional block in `growth_confirm.pose`, with the two conditions in section 5, item 3. It looked for a whole-number draw missing from section 4 and found none on these arms.
- **A and B:** the block, the spacing and the change to R1.9.
  - **A, 2026-12-24 00:46Z: yes to all three as text,** pending the keeper's check, with its points now in as written.
  - **B, 2026-12-24 00:46Z: yes to all three as text,** once its points were in. They now are, as written. The keeper's check stays a condition before any claim.
- **C and D:** section 5, and the dated line to S9.
  - **D, 2026-12-24 00:46Z: section 5 confirmed with the three changes above, now in, and this line for S9 signed:** "2026-12-24: the proposed seeds 9080-9087, 9456-9472 and 9120-9136 are replaced by seeds of 672000-735999 from the clean list, every 64th number. Sizes 8 and 17 stay. Nothing is claimed while the hold stands. If the keeper refuses the block, S9 names no seeds." D reran the check script and got the same lists. D reads the code when it is built.
  - **C, 2026-12-24 01:12Z: section 5 confirmed with the four folds above, for the code commit, and D's S9 line signed.**
- **Keeper, when the PC is back:** is 672000-735999 free on the board and in files kept only on the PC?
