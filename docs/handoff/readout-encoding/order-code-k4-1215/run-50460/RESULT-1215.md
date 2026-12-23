# RESULT: order code event.v2/ticks4 (K=4), counted check on 50460-50467 (Dec 15): RELEASED

Second attempt; K=2 NOT RELEASED on 50452-50459 (SEEDS.md line 162).

Verdict by the frozen reader (order-code-k4-1215/read_bar.py.txt 194d16f2, pre-data ORDER-CODE-K4-PREDATA-1215.md):
**RELEASED**.

- Board: SEEDS.md line 163, 50460-50467, named in the pre-data by commit 79a8d2e7a at 04:05:26Z; the first row was
  written at 04:05:49Z (the dated line's "~04:06Z" is loose; the commit fixes the order). All 8 now SPENT (board
  marking is the coordinator's).
- Pins: src at 1b654637b (equal at run time), driver exp4.py.txt 47e9d7d1 with the PR 95 helper (sha 9b095a7b),
  60 epochs, label_margin_v1 + band, all labels. 32 jobs, all exit 0, no reruns, cloud, 3 at a time.
- Run time 04:05:28-04:08:47Z, about 20 s per job. The pre-data's "5-9 min" came from dev jobs on an earlier
  driver/build (4ef065f5f, exp2) and was wrong for this run; every job has its epoch-60 rows, and lens D re-ran
  50460 ii.xor rule byte-identically in 16.7 s.

## Bar
- (a), (b), (d): all 16 seed x part cells pass. Every cell reads 1.0 (16/16) at epoch 60 with both answers used;
  median margins 8.4 to 14.1.
- (c) pooled shuffled: 120/256 = 0.469 < 0.625, passes.

## Reported, not barred
- Posed-path percepts: 4 distinct orders on every seed and part; smallest gap (bits, same for both parts) 50460 22, 50461 41, 50462 38, 50463 27, 50464 28, 50465 31, 50466 30, 50467 28 (K=2 counted block: 1 to 9).
- Per-seed shuffled accuracy (shared reader for both parts): 0.5 on most seeds; 50464 0.25/0.25; 50465 0.25/0.75.
  Shuffled distinct answers: 50460 1, 50461 1, 50462 1, 50463 1, 50464 2, 50465 2, 50466 1, 50467 1. On 50464 the two parts sum
  to 0.5, not "near 1" as the pre-data expected; the pooled clause is unaffected.
- How much the bar shows: the shuffled reader also reports large margins (about 10-16), so (d) does not separate real
  from shuffled reads, and the shuffled reader mostly gives one answer, so (c) sits near 0.5 largely by construction.
  The release rests on (a) and (b): 16/16 cells at 16/16 with both answers, against a shuffled control at chance.

## What this releases
event.v2/ticks4 as G5's part reader under the posed path, with the pre-data's disclosures: same reader in every arm,
parts not RSTDP_BRAIN-tuned, the change voids D2-PC's reach (G5 owes a fresh D2-PC block), dormant on the live home
(READER_CODE_LIVE); editing event_code.py changed the source receipt, so carriers saved under the K=2 build go
stale (fails closed). The dev rows (spent 50452, fixture 9901) chose the design and are not evidence. It is not a live default and makes no claim about other problems.

## Review
Lens C (plan/evidence): CONFIRM WITH CHANGES; wording items folded here (timing, block time, per-seed values,
dropped disclosures, 50464, weak controls). Lens D (code/run as executed): CONFIRM; code path traced bind ->
Tick4CodeLearner -> posed teach/read, helper identical to PR 95 472248311, one cell reproduced byte-for-byte.
Owed (nice): future drivers record the learner class and reader code from the actor, not the env.
