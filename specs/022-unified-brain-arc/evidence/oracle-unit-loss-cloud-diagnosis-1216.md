# PR 89 oracle loss: what costs the unit (cloud diagnosis, 2026-12-16)

Thread "Find the seed-change cause of the batch's drop". DIAGNOSIS ONLY, cloud (Linux, Python 3.15t,
off the real packs, `unified` false), T4 forced off, already-exposed seeds 54000-54047, ORACLE_PREVCAT
cell via the trees' own `_l_cell` (driver drv.py reuses tests/oracle_attrib3_win32.py's spy). No new
seed claimed. Numbers are direction only; the counted comparison stays on the PC.

## Answer

The refit seed change (a271c38f4) is NOT what loses the unit. The unit is lost by the G3 tie-order
fix (bf9ca458, PR 23: admission ranked by (passes, float64 score, index) instead of float32
`score + passes * 1e12`), acting through the absolute train-RMSE stop (`eps_tol` 0.28,
growth-stop-eps-design-1205.md, the known "weak form" fault).

## Mechanism (file and line, on f0ea04b74)

1. `growth/ng_snn.py` `NGSNN.fit`: the loop stops when `_stop_reached` (absolute: RMS over all
   N x m one-hot elements < 0.28). In the oracle cell the first refit runs on 16 rows and grows until
   that fires; most of the final substrate is chosen there (per-fit trace, tr-54007-*.jsonl: main 7
   units at fit 1, then nothing added in 19 refits; landing 4, then nothing).
2. Later refits seed from the kept units (`init_W`, grow-on-top) and their RMS is already under 0.28
   (it shrinks as m grows), so about half the seeds never add a unit after fit 1 (main 22/48,
   landing 23/48 grow at all).
3. `growth/candidate_lifecycle.py` `select_block` (bf9ca458): main's float32 `score + 1e12` made
   every passing candidate one rank, so main admitted an arbitrary passing candidate each step; the
   fix admits the best one, so fit 1 reaches 0.28 with fewer units. The deficit born there persists.

## Evidence (48 seeds each; READ.txt, r-*.jsonl)

| tree | first-fit units | final units | oracle |
|---|---|---|---|
| main 697c0961b | 4.23 | 4.02 | 0.811 |
| landing f0ea04b74 | 3.67 | 3.50 | 0.768 |
| landing + old seed (engine seed) | 3.48 | 3.48 | 0.773 |
| landing + pre-a271 seed (crc32 seed,batch) | 3.58 | 3.56 | 0.798 |
| landing + main's tie-break | 4.29 | 3.77 | 0.782 |
| landing + main's tie-break + old seed | 4.27 | 3.94 | 0.804 |
| landing + a3' stop (proposed fix) | n/a | 4.44 | 0.830 |

- Tie-break alone, paired on the same seed scheme: first-fit units -0.79 (22 seeds fewer, 6 more)
  on the engine seed; -0.62 (20 fewer, 3 more) on refit_seed.
- Seed alone: no unit change (3.48 vs 3.50; 4.27 vs 4.29). Its oracle moves are re-draw noise of
  fit 1 (paired se about 0.017-0.018).
- Both knocked out: landing equals main on 41 of 48 seeds (units equal on 44). The remaining 7 carry
  T5 commit prunes (the other thread's lane).
- Landing vs main in the cloud: mean d -0.043, worse/better/tied 24/7/17, dunits -1 on 13 seeds,
  the same shape as the PC block (-0.020, 25/10/13, dunits -1 on 16).

## Proposed fix and red (branch claude/project-thread-yhlc4d, on cdef6cac8)

- Red 41b96d4d `tests/test_oracle_unit_loss_stop_red.py`: the engine fed one-hot(previous category)
  on a 90 %-deterministic 8-category chain must reach held-out 0.7 on >= 9 of 10 fixture seeds.
  Landing: 3 of 10 (mean 0.61, 4-9 units). Red.
- Fix 5e53e1ac (one line, `_refit_once`'s NGSNN): `stop_rule="a3"`, the opt-in a3' stop A+B chose in
  growth-stop-eps-design-1205.md r3 (never stops where "absolute" does not). Red goes green: 10 of 10
  (mean 0.82, 7-13 units). Cloud oracle block shape: 0.830 vs main 0.811, +0.019, 20 better / 13 worse.
- Not reverting bf9ca458: it is the cross-platform determinism fix; main's "advantage" is an
  arbitrary pick that happens to over-grow before a stop that is itself faulty.

## Not confirmed in the cloud

- Win32 counts (Windows, 3.15.3t, real packs); the PC attribution run (54100-54115) can add the
  `oldtie` knockout from drv.py to confirm.
- Whether a3' holds the margin on the frozen fresh-block read rule; any route needs the pre-registered
  fresh block (new seeds via the coordinator).
- The fix moves every grower fingerprint and pinned grower red (owed re-pins); it changes live growth,
  so it needs both reviewers' recommendation before it lands. a3' carries its own P3 expiry
  (2026-12-31) and the strict xfail in tests/test_ngsnn_eps_stop_many_classes.py still applies to
  direct NGSNN callers.
- CAP1 DEAD (main 10, landing 0) is untouched by the stop (CAP arms run eps 0); an untested guess is that it follows
  main's arbitrary pick sometimes admitting a useless single unit.

## Dated line 2026-12-16 ~01:15Z: lens B's correction (main's draw_and_score AND select_block)

Lens B: `oldtie` restored select_block only, so it still ranked the landing's float64 score. Knockout
`maintie` (drv.py) loads 697c0961b's candidate_lifecycle.py and restores BOTH draw_and_score and
select_block verbatim. The numbers hold:

| read | oldtie (select_block only) | maintie (both verbatim) |
|---|---|---|
| landing + tie + old seed vs main: oracle tied / units equal | 41 / 44 of 48 | 42 / 43 of 48 |
| tie-break alone, engine seed: first-fit dunits (fewer / more) | -0.79 (22 / 6) | -0.75 (21 / 7) |
| tie-break alone, refit_seed: first-fit dunits (fewer / more) | -0.62 (20 / 3) | -0.65 (20 / 3) |
| seed alone (under main's tie-break): first-fit units | 4.29 vs 4.27 | 4.31 vs 4.23 (17 fewer / 12 more) |
| maintie-oldseed minus oldtie-oldseed | | d -0.0014, first-fit units -0.04 (1 / 1 seeds differ) |

Lens A's reading taken: stop_rule="a3" is not a FIXED claim; it needs its own red and a fresh
pre-registered block, and the tie-order fix stays.

## Dated line 2026-12-16 ~01:55Z: reconciling with the bisect thread (T5 at e0478c561)

History: bf9ca458 (tie-order fix, 2026-12-06 10:18Z) comes AFTER e0478c561 (T5, 2026-12-05 03:21Z)
and is NOT in e0478c561's parent 2969b1c7 (nor in c2418a746's parent). So they are separate commit
ranges; at e0478c561 the old float32 `score + 1e12` ranking is still in force.

Cloud, 54000-54047, same driver (`batch0` = `_batch_cursor` pinned 0, one candidate stream as main):

| pair | d | worse/better/tied | final units fewer/more | first-fit units |
|---|---|---|---|---|
| e0478c561 - 2969b1c7 (as is) | -0.008 (se 0.010) | 7/4/37 | 4/1 | identical on all 48 |
| e0478c561 - 2969b1c7 (batch0) | -0.017 (se 0.008) | 7/0/41 | 6/0 | identical on all 48 |

Reading: T5 is a real, separate, smaller cost. It never changes the first fit; it removes a unit on 4-6
of 48 seeds through commit prunes (commit_pruned 0.38-0.44 per seed). The tie-order fix changes the
first fit on about 20-28 of 48 seeds. At the landing head, restoring main's tie-break and seed left 6-7
seeds off main with T5 still on, which is T5's share here. The two readings ADD, they are not the same
range. Not reproduced here: the bisect thread's 21 fewer / 9 more at e0478c561 (my parent-vs-commit
pair has 37-41 of 48 tied); its baseline or arm may differ.
