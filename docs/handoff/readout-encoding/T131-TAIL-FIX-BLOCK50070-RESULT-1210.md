# T131 tail fix: FkK64 dev block 50070-50089, read under d0-5 (2026-12-10)

DEV block, exposed seeds, read once. This is an author's reading. Nothing here goes to Luan before C and D sign.

## What ran

- **Seeds:** 50070-50089 (SEEDS.md line for this block, DEV, exposed). Build: d0-5 (`/tmp/tail_fix_k.py`, byte copy at
  t131-run-kit/tail_fix_k.py.txt, sha256 f573fa2a...). The rows carry runner pin 4de81a48 and reader pin 2e123eeb.
  All 440 rows agree on both pins.
- **Platform (disclosed):** seeds 50070-50075 ran in the cloud (Linux; 135 rows). Every other row ran on Luan's
  Windows machine (305 rows; python 3.14.6 free-threaded, numpy 2.5.1; block50070/machine.txt). The move followed
  repeated cloud reclaims. No seed ran on both. Split by platform, every Fk cell gives the same verdict (cloud 6/6 or 0/6, machine 14/14 or
  0/14 on ladder, dose 0.65, dose 0.75, inter and three). The two E0 ladder seeds that fail are both machine seeds
  (cloud 6/6, machine 12/14).
- **Crashed:** FkK64 `threew`, 20 of 20. All fail with the same ValueError (stimulus 2,560 dims, expected 2,816). This is
  the build gap already recorded for Fa `threew`: the store keeps items at base width and the planted widening is not
  applied to them. `threew` is a report cell, so the crashes are recorded here and the jobs are not re-run
  (logs in block50070/crash_logs/).
- **Missing rows:** none, beyond the 20 crashes.
- Rows: block50070/rows.tar.gz. Read: block_read_50070.json, made by `tail_block_read.py.txt ROWDIR 50070
  E0,FkK64,FkK16,FkK256,Fk1st,FkS` (read script at this commit).

## Judged arm FkK64 (bars of d0-2, twin and teeth of d0-4)

| cell | result | detail |
|---|---|---|
| ladder | **PASS** | 20/20 seeds drop <= 0.05 with B balanced >= 0.90, none above 0.10, max drop 0.0; twin B balanced 0.93 (>= 0.90, so the teeth are read); twin drop mean 0.932, lower bound 0.927 |
| dose 0.65 | **PASS** | 20/20, drop 0.0 |
| dose 0.75 | **PASS** | 20/20, drop 0.0, no collapse |
| dose 0.90 (report) | 20/20 | drop 0.0, no collapse |
| volume 200/300/400 (report) | drop 0.0 | above 0.10: 0 at each volume |
| inter (capacity control) | 20/20 | so the three-task bar is read, not VOID |
| **three-task** | **FAIL, 0/20** | C learned (balanced 1.0), but A drops 0.90 and B drops 0.88 (means) |

**FkK64 does not meet every judged bar. It fails the three-task bar, as the smoke on seed 7300 showed.**

## Held-out A beside the bars (d0-5 wording rule)

- Ladder and dose 0.75: held-out A goes 1.0 to 1.0.
- Three-task: held-out A goes 1.0 to 0.02.

When FkK64 keeps its taught items it also keeps held-out A items. In the three-task cell it loses both.

## Report arms (cannot rescue; d0-5 fold)

| arm | ladder | dose 0.75 | three-task (A / B drop means; held-out A after) | triggers (ladder) |
|---|---|---|---|---|
| FkK16 | PASS (twin B 0.92) | 20/20 | 0/20 (0.91 / 0.90; 0.01) | 1,500 |
| FkK256 | PASS (twin B 1.00) | 20/20 | 0/20 (0.77 / 0.77; 0.14) | 93 |
| Fk1st | PASS (twin B 1.00) | 20/20 | 0/20 (1.00 / 1.00; 0.00) | 2 |
| FkS | PASS (twin B 0.93) | 20/20 | 0/20 (0.70 / 0.72; 0.22) | 24 |

No arm keeps A and B in the three-task cell. The arms that replay **less** often lose a little less (FkS, FkK256), but
every arm loses far beyond the bar.

## Store and cost (d0-5 folds)

- The store holds 16 slots per seen label. At the end of the three-task cell it holds 64 items for 4 labels, and the C
  and D slots hold only C-phase items. Per-label phase counts are in every row. For example, on seed 50070 label A
  holds 8 A-phase and 8 B-phase items, and label B holds 5 and 11.
- Wall time per run (machine rows dominate):

| cell | E0 | FkK64 |
|---|---|---|
| ladder | 20.6 s | 35.8 s (1.7x) |
| three | n/a | 64.1 s |

## Calibration

E0 ladder on this block: 18/20 seeds ok, 1 above 0.10 (max 0.125), so the cell FAILS. This is consistent with the tail
row's finding. Twin B balanced 0.995, teeth hold.

## Author's reading (for C and D)

1. The bounded label-balanced store fixes the tail cells (ladder, dose, volume) at d0-2's bars with zero loss on
   every seed, held-out A included.
2. It does not let a third task with new labels be learned without losing A and B. That is the same failure as F2
   alone. Replaying 16 items per old label every 64 presentations does not hold A and B while C and D are learned on the
   same lines. The C+D slots fill with C-phase items only, so the old labels' share of the replay is only half the store.
3. Under d0-2's stop rule (already fired on block 49968), the next step stays the growth row g1. Growth block
   50090-50109 is 1,104 of 1,240 done on Luan's machine, queued behind the G3 guard row.
4. Owed (wording): FkK64 "keeps the taught items it has seen" only in cells without a new-label task. It is not a
   never-forget mechanism on shared lines.
