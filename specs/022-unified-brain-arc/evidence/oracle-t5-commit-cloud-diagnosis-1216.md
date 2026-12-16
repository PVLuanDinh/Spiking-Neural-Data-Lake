# PR 89 oracle loss: the T5 commit's share (cloud diagnosis, 2026-12-16)

Thread "Find the prune-step cause of the batch's drop". DIAGNOSIS ONLY: cloud (Linux, Python
3.15t), **on the real packs** (`unified` true on every row: the PC's `models/eprop_nmnist.pt`,
`eprop_shd.pt` and the two packs copied read-only from the PC), T4 forced off, the ORACLE_PREVCAT
cell through each tree's own `_l_cell`, spy from `tests/oracle_attrib3_win32.py` (`--knockout
t5off` exactly as defined there). Seeds 54000-54047 only (already exposed); no seed claimed.
Numbers are direction only; the counted comparison stays on the PC. Raw rows and driver:
`/mnt/project-files/oracle-t5-1216/` (t5cell.py, batch.sh, cmp.py, *.jsonl).

## How close the cloud is to the PC

Cloud landing (cdef6cac8, same src as f0ea04b74) vs cloud main 697c0961b: mean d -0.0226,
LB -0.0381, worse/better/tied 25/7/16, units 3.85 vs 4.58. PC block: -0.0200, LB -0.0382, 25/10/13.
Per seed the cloud equals the PC on landing units 37/48, landing oracle 34/48, main 32/48 both.
Without the packs (an earlier run, and the seed-change thread's runs, `unified` false) the stream
is a different one, and there T5 off moves almost nothing (units equal on 47/48 seeds): off-pack
runs under-read T5.

## Mechanism (file and line, cdef6cac8)

`growth/grower.py` `commit_percept` (l. 327 ff.): each pending birth group is judged by
`candidate_lifecycle.heldout_prune(S, Y, y, solve, 0.0, eligible=cols)` on the rows buffered since
its birth, as few as `MIN_VERDICT_SLICE` = 10, with an 8-row window (`max(8, 0.2 N)`) at tol 0.0.
On the bursty oracle stream that slice often holds ONE category. A unit carrying another category
costs nothing there, so it is "no worse" removed and dropped. Only candidates are eligible, so
`select_unearned`'s keep-one survivor never fires for the group (the other columns are +inf), and a
whole group can go. Main has no such step: its only prune is the refit's, on the refit's buffer.

Per-verdict log, landing, 48 seeds: 863 candidate verdicts, 405 pruned; 256 of the 405 pruned units
had their top readout category absent from the 8-row window (68 of 458 kept ones did); 234 of the
405 were judged on a window of one category. Slices of 12 rows carry 151 of the prunes.

Seed 54004 (PC: main 3 units +0.000, landing 2 units -0.1639; the cloud matches both): the
category-1 unit is pruned at ticks 40, 60 (two units), 80, 100, 120 on slices of 12-25 rows whose
window holds only category 2; at tick 120 the net is down to 1 unit. With T5 off: 3 units, +0.000.

## How much of the loss T5 carries

| arm (cloud, real packs, vs cloud main) | mean d | LB (1.645 se) | w/b/t | units (main 4.58) |
|---|---|---|---|---|
| landing | -0.0226 | -0.0381 | 25/7/16 | 3.85 |
| landing, T5 off (t5off) | -0.0093 | -0.0237 | 17/10/21 | 4.60 |
| landing, coverage rule (below) | -0.0102 | -0.0256 | 17/12/19 | 7.38 |
| landing + a3' stop (PR 113's fix) | +0.0009 | -0.0098 | 17/12/19 | 5.90 |
| landing + a3' stop, T5 off | +0.0074 | -0.0024 | 13/19/16 | 8.04 |

T5 carries about 59 % of the summed deficit (-1.086 -> -0.447) and all of the mean unit gap. The
rest is the tie-order / absolute-stop cause the seed-change thread found (PR 113): e.g. 54010 and
54018 stay worse with T5 off. Seeds where landing is worse and T5 off ties main: 54001, 54004,
54015, 54017, 54021, 54047. The two fixes compose.

## Proposed fix and red (branch claude/project-thread-q5cc56, on cdef6cac8)

- `grower.T5_COMMIT_LIVE = False` (dated P3 row, expires 2026-12-31): admitted units are not made
  pending, `restore_percept` restores none, `commit_percept` judges nothing; the refit prune runs on
  every unit (`eligible=None`). This is the pre-data rule's "T5 carries -> dormant flag", and it is
  exactly attrib3's `t5off` knockout, moved into the source.
- Reds in `tests/test_one_grower_t5_commit.py` (the module forces the flag on for its own T5 tests):
  `test_a_slice_missing_a_buffer_category_gives_no_verdict` (strict xfail: the live commit judges a
  candidate on a slice of one category; it must pass before the flag is switched on again) and
  `test_t5_ships_dormant_and_the_engine_keeps_no_candidate` (nothing pending over 200 synthetic
  ticks, every refit prune unrestricted).
- Considered and not proposed as is: a coverage rule (no verdict unless every category with 2+
  buffer rows has 2+ slice rows; branch claude/t5-cover-wip, local). It recovers the accuracy like
  T5 off, but candidates stay pending and protected from the refit prune, so units balloon (mean
  7.38, max 50, 4.8 pending at the end). It needs a pending bound before it can be the live rule.

## Not confirmed in the cloud

- Win32 counts; the PC attribution run (54100-54115, t5off knockout) decides under the pre-data
  rule. Any route still needs the pre-registered fresh block.
- CAP1 DEAD (main 10, landing 0) was not read here.
- Flag-off moves grower fingerprints / pinned reds wherever T5 was live (re-pins owed on win32).
