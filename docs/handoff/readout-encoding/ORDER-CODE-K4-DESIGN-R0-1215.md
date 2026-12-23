# Order code K=4 (`event.v2/ticks4`): design r0 (Dec 15)

Owner: T131 (posed reader / readout encoding). Status: r0, for lenses C (plan/evidence) and D (code as built).

## Why
The counted check of `event.v2/ticks2` on 50452-50459 (SEEDS.md line 162, SPENT) was NOT RELEASED
(order-code-1215/run-50452/RESULT-1215.md): 15/16 cells passed; 50452 ii.xor stayed constant for 60 epochs. On that
seed the four held ii.xor orders were 1 bit apart in the K=2 percept (posed path; other seeds 2-9). The frozen
pre-data said a K=4 attempt needs a new design and a new block (lens C). This is that design.

## Change (one thing)
K = 4 instead of 2. Tick 1 = the fork's own percept (unchanged); ticks 2-4 = three further `pool_features` calls on
ONE scratch deepcopy of the fork under the same input and feed (the existing `_scratch_ticks` with K-1 = 3).
Width 4 x 256 = 1024 lines. Everything else is as frozen for K=2: rule label_margin_v1 + band, D1 per active line
(margin_counted x k), marker form, live refusal (READER_CODE_LIVE), certificate/gate10/widen refusals, restart.

Build (on PR 93, src only):
- event_code.py: `CODE_RULE_TICKS4 = "event.v2/ticks4"`, `Tick4CodeLearner(TickCodeLearner)` (CODE_RULE only).
- interaction_learning.py: the state-attrs name list also names Tick4CodeLearner.
- posed_problem.py: `READER_CODE_TICKS4`, READER_CODES gains `ticks4: 4`; `_reader_learner` picks the class by code.
- brain.py: READER_CODE_LIVE message names ticks4.
- event.v2/ticks2 stays as built (its counted record stands as NOT RELEASED).
Reds: tests/test_posed_order_code_k4.py (5): names/width/D1; four ticks on one scratch copy, tick k = k-th step
after the fork's tick 1, fork state = the one-tick path; restart bit-equality; live refusal; widen refusal.
Door parity at K=4: proposed as a re-run of test_posed_order_code_door.py with the marker set to ticks4 (same 2
exclusions), owed before the counted run.

## Evidence (exposed seeds only, not counted)
1. Separation probe (order-code-k4-1215/sep.py.txt, sep-rows.jsonl): the factory pool, no feed, 11 exposed seeds
   (9901-9903 fixtures, 50452-50459 spent). Smallest Hamming gap between the four held orders, CAT_K:
   K=2: 2-10; K=3: 10-25; K=4: 17-42; K=8: 67-148. Per tick, tick 1 is 0-3 bits, tick 2 1-7, ticks 3+ 5-25.
   (The posed path adds feed; there K=2 gave 1 on 50452 and K=4 gives 15.)
2. Posed path, exp2.py.txt unchanged (47317d80) with CODE=event.v2/ticks4, 60 epochs (rows-dev.jsonl):
   - 50452 ii.xor rule: 0.5 at epochs 1-5, 0.75 at 15, 1.0 at 30 and 60 (the failed cell).
   - 50452 ii.twin rule: 1.0 at 30 and 60. 9901 ii.xor rule: 1.0 from epoch 15.
   - 50452 rule-shuf: ii.xor 0.25, ii.twin 0.75 at epoch 60 (both parts share texts; scored on the true labels).
   - About 5-9 min per job (K=2 was 3-6).

## Why K=4 and not something else
- Seed floor on separation (exclude seeds whose orders are close): rejected. It conditions the check on the pool,
  and a reader that fails on some pools is the finding we want to see.
- K=3: smallest gap 10 on the probe; K=4 gives margin on every exposed seed at 4x width. K=8 doubles width and run
  time for no need shown.
- ANY_K (fired at any tick): fails 9903 in the earlier probe (drops order again).

## Counted pre-data (proposed, unchanged bar)
- Same driver (47317d80), same reader (read_bar.py.txt 685e5daa), same modes {rule, rule-shuf}, 60 epochs, both parts.
- Bar unchanged: per seed and part (a) >= 2 distinct, (b) >= 12/16, (d) median margin >= 0.05; (c) pooled shuffled
  < 0.625 over 8 seeds x 2 parts (false-fail 0.038). RELEASED iff all hold; a missing row is a fail.
- n = 8 FRESH seeds, claimed on SEEDS.md by the coordinator before the run; never 50452-50459 or 9901-9903.
- Pin: the src head that carries this build (dated line), driver and reader as above.
- If K=4 fails, any further change needs another design and block; no move on these seeds.
- Run: 32 jobs, 3 at a time, about 80-100 min in the cloud (short-run rule: cloud, foreground wait).

## Disclosed
Same reader in every arm; label_margin_v1 parts are not RSTDP_BRAIN-tuned; the reader change voids D2-PC's reach
(G5 owes a fresh D2-PC block); dormant on the live home. Dev rows were read on the spent block 50452 (the failed
cell); they choose the design and are not evidence for release.
