# A new seed block for G9: proposal, 2026-12-24

**Text only. No code is changed, no seed is claimed, nothing is run.** The keeper checks the block against the seed board when the PC is back; until then it is only proposed.

## 1. Why

Growth admission accepts only seeds 9000-9999. By the G3 thread's count about 230 of them have no named use, and G3's grow-on-failure test (80) and the growth confirmation (108) need 188. G9 needs 8 for its screen, 17 for its pilot, and 49 to 70 for its need test: 74 to 95 in all. They do not fit. It is tighter still than the count says: each growth confirmation run also draws positions from up to 15 seeds in a row.

## 2. The block

**672000-735999, for G9 only. A run may use every 64th number as its seed: 672000, 672064, 672128, and so on, 1,000 seeds in all.** The 63 numbers after a seed belong to that seed and are never a seed themselves.

| Use | Seeds | From the clean list (section 4), in order |
|---|---|---|
| Screen | 8 | the first 8: 672064 to 672640 |
| Pilot | 17 | the next 17: 672704 to 673792 |
| Need test | up to 70 | the next 70: 673856 to 679040 |
| Spare | the rest, 769 | after 679040 |

"To" means along the clean list, not every number between. The claim would list each seed. The spares are there because the full campaign's mean-score parts could need hundreds of seeds; whether to run that is Luan's choice later, and nothing here asks for it.

Why not a smaller block: the size costs nothing (only listed seeds are ever claimed), and a second new block later would mean this whole change again.

## 3. How it stays clear of positions drawn from neighbouring seeds

- **The problem.** Each batch of new units draws its positions from the number `seed + batch number`. A run that grows to 135 units admits 15 batches, so a run on seed s also uses s+1 to s+14. A second run on seed s+1 would then place its units almost exactly as the first did, one batch later, and the two would not be independent.
- **The fix is the spacing.** The batch number counts all batches in one brain, over all its problems. 64 numbers cover four problems of 15 batches (60). Two G9 seeds can then never share a position draw.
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

1. **`growth_loop.py`:** add `G9_BLOCK = (672000, 736000)` and the spacing 64, with the date and the board line, and let `seed_block` accept it by name. Every default stays 9000-9999, so no other caller changes.
2. **`make_admission`:** for this block, refuse a seed that is not on the spacing, and refuse a batch number of 64 or more. Without the second check a long run would run into the next seed's numbers unseen. G10's run block stays refused here, as today.
3. **`growth_confirm.pose`:** G9's screen builds its arms through this function, which uses 9000-9999 for both the brain and the positions. It needs an optional block, off by default. **That file is part of the growth confirmation's frozen build, so this waits until the confirmation has been read.** G9's screen waits for the same result, so no time is lost. Two conditions from the G3 thread, both accepted: with the block left out the pose stays byte-identical, with a test, because the grow-on-failure driver (PR 174) uses the same function; and if that driver's test is still running then, the change also waits for its last seed.
4. **G9's own files:** `g9_screen.py` passes the block, and the claimed seeds go into its `SEEDS` and into `g9_recut_run.SEEDS`. This is the commit that lifts the hold, and it already goes to C and D.
5. **Tests:** a seed on the spacing is accepted by name and refused by default; a seed off it, a batch number of 64 and any other block are refused; two neighbouring G9 seeds share no position over 64 batches; and a posed brain on such a seed is saved, started again and read. `test_no_block_but_g3s_and_g10s_is_registered` says today that only two blocks exist and must be changed openly.

Nothing else needs the block: the reader's fixture check (9000-9099 and 9900-9999) and the seed checks of G3, G5 and G10 stay as they are. The random-column arm's own check already takes a block by name.

**A test can only use an exposed seed.** The tests in 5 should use one listed grid seed set aside for them: 672000, which is not on the clean list and so is never claimed for a run.

## 6. G9's older proposed seeds

G9 no longer needs **9080-9087**, **9456-9472** or the fallback **9120-9136**. They were only proposed, never claimed. If this proposal is refused, G9 asks again; it does not take them back by itself.

Two signed or drafted texts name them and need a dated line once this is agreed:
- the sign-off text, S9 and row 12 (S9 is signed, so the line goes to C and D);
- the rule in the campaign draft that G9's seeds lie inside 9000-9999 (R1.9, C4).

## 7. What I ask

- **G3 thread: agreed, 2026-12-24 00:42Z,** on the text at 4db0e795d, both the block with its spacing and the optional block in `growth_confirm.pose`, with the two conditions in section 5, item 3. It looked for a whole-number draw missing from section 4 and found none on these arms.
- **A and B:** the block, the spacing and the change to R1.9.
- **C and D:** section 5, and the dated line to S9.
- **Keeper, when the PC is back:** is 672000-735999 free on the board and in files kept only on the PC?
