# RESULT: order code event.v2/ticks4 (K=4), counted check on 50460-50467 (Dec 15): RELEASED

Second attempt; K=2 NOT RELEASED on 50452-50459 (SEEDS.md line 162).

Verdict by the frozen reader (order-code-k4-1215/read_bar.py.txt 194d16f2, pre-data ORDER-CODE-K4-PREDATA-1215.md):
**RELEASED**.

- Board: SEEDS.md line 163, 50460-50467, named in the pre-data before any row; all 8 now SPENT.
- Pins: src at 1b654637b (equal at run time), driver exp4.py.txt 47e9d7d1 with the PR 95 helper (sha 9b095a7b),
  60 epochs, label_margin_v1 + band, all labels. 32 jobs, all exit 0, no reruns, cloud, 3 at a time.

## Bar
- (a), (b), (d): all 16 seed x part cells pass. Every cell reads 1.0 (16/16) at epoch 60 with both answers used;
  median margins 8.4 to 14.1.
- (c) pooled shuffled: 120/256 = 0.469 < 0.625, passes.

## Reported, not barred
- Posed-path percepts: 4 distinct orders on every seed; smallest gap 22 to 41 bits (K=2 counted block: 1 to 9).
- Per-seed shuffled accuracy (shared reader for both parts): 0.5 on most seeds; 50464 0.25/0.25; 50465 0.25/0.75.

## What this releases
event.v2/ticks4 as G5's part reader under the posed path, with the pre-data's disclosures: same reader in every arm,
parts not RSTDP_BRAIN-tuned, the change voids D2-PC's reach (G5 owes a fresh D2-PC block), dormant on the live home
(READER_CODE_LIVE). It is not a live default and makes no claim about other problems.
