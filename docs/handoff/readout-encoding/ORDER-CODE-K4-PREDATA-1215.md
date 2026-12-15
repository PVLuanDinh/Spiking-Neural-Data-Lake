# Order code K=4 event.v2/ticks4: counted pre-data line (Dec 15, second attempt)

Design: ORDER-CODE-K4-DESIGN-R0-1215.md r0, read by lenses C (plan/evidence) and D (code as built), both CONFIRM
WITH CHANGES; every required item is folded at 1b654637b (listed at the end). First attempt: event.v2/ticks2 was NOT
RELEASED on 50452-50459 (SEEDS.md line 162; order-code-1215/run-50452/RESULT-1215.md). That record stands.

- Build pin: src as at commit 1b654637b02492faa1252dbe14982d6138065c87 on claude/posed-event-reader-1215.
  Any later head that touches src needs a dated line before it may run the block.
- Driver: order-code-k4-1215/exp4.py.txt (sha256 prefix 47e9d7d1). It is exp2 (47317d80) plus a hash check on its
  helper. Helper: /tmp/gap/g5_part_d2_pr95.py = PR 95 commit 472248311, src/snn_data_lake/instruments/g5_part_d2.py
  (sha256 prefix 9b095a7bd0c0bac5; recreate with `git show 472248311:src/snn_data_lake/instruments/g5_part_d2.py`).
  The K=2 run used the same helper file (disclosed now; lens C2).
  Run per seed x part x mode: `CODE=event.v2/ticks4 python -P exp4.py.txt SEED 60 PART MODE all ROWS`,
  MODE in {rule, rule-shuf}, parts ii.xor and ii.twin. Modes as in the K=2 pre-data.
- Reader: order-code-k4-1215/read_bar.py.txt (sha256 prefix 194d16f2) = the K=2 reader with the code as the third
  argument: `read_bar.py.txt ROWS SEEDS event.v2/ticks4`. Plants: tests/test_order_code_read_bar_k4.py (clean
  RELEASED, leak, unlearned, missing, other-code rows read as missing).
- Door parity at K=4: tests/test_posed_order_code_door_k4.py, 57 door reds pass with the same 2 named exclusions,
  plus a red that the override is in force (Tick4CodeLearner). Build reds: tests/test_posed_order_code_k4.py (5).
- Seeds: n = 8 FRESH seeds, claimed on SEEDS.md by the coordinator. The block and its board line are written here
  in a dated line BEFORE any row exists. Never 50452-50459 or 9901-9903. Read once; spent after the run.
- COUNTED bar (unchanged from K=2): on every seed and part, at 60 epochs only, through the posed path: (a) >= 2
  distinct answers, (b) true-label accuracy >= 12/16, (d) median top-two margin >= 0.05. (c) pooled: shuffled reads
  scored against the true labels, pooled over 8 seeds x 2 parts (256 events); pass iff < 0.625; false-fail 0.038
  under the null (lens C). The two parts share one shuffled reader per seed (same rng seed+7001, same texts), so
  per-seed shuffled accuracy of the parts sums near 1; it is reported, not barred.
- RELEASED iff every seed and part passes (a), (b), (d) and the pool passes (c). A missing row is a fail.
- No reruns: a job that crashes after writing rows counts as missing (fail). Only a launch that wrote no rows may
  restart, with a RUN-NOTE (K=2 precedent).
- Reported in the RESULT, not barred: posed-path min_hamming and distinct percepts per seed and part, per-seed
  shuffled accuracy and distinct answers.
- On fail: the order-code line goes back to G5 and the coordinator. No automatic K=3 or K=8 on another block.
- On release: cited everywhere as "second attempt; K=2 NOT RELEASED on 50452-50459 (SEEDS.md line 162)".
- Disclosed: same reader in every arm; label_margin_v1 parts are not RSTDP_BRAIN-tuned; the reader change voids
  D2-PC's reach (G5 owes a fresh D2-PC block); dormant on the live home (READER_CODE_LIVE). Editing event_code.py
  changes the source receipt, so carriers saved under the K=2 build go stale (fails closed). Dev rows (spent 50452 and
  fixture 9901) chose the design and are not evidence; dev learned more slowly at K=4 (50452 ii.xor 0.75 at epoch 15,
  1.0 from 30), hence the epoch-60 read stays.
- Run size: 32 jobs of 5-9 min, 3 at a time, about 60-100 min in the cloud, progress logged to files.

Lens folds at 1b654637b: C1/D R1 reader takes the code; C2 helper pinned; C3/D R2 door parity run; C4 shared
shuffled reader stated; C5 min_hamming reported, not barred; C6 on-fail and citation; C7 block named before rows;
C8 no-rerun rule; C9 epoch 60 kept; D N3 explicit class map; D N4 docstring; D N5 receipt disclosed; D N6 feed count.

Dated line 2026-12-15 ~04:06Z (before any row): seeds 50460-50467 (n = 8), SEEDS.md line 163, claimed by the
coordinator ("T131 order code K=4, event.v2/ticks4, second attempt, PR 93 060e98acc"). Src at run time equals the
pin 1b654637b (commits after it touch docs only). Run in the cloud, 3 jobs at a time, rows to run-50460/.

Dated line 2026-12-15 ~05:20Z (after the counted run; src changes, behaviour unchanged): precheck folds at the next
commit change src after the pin 1b654637b: _turn_features keeps ONE pool_features site (G10 R-FEED; the scratch
ticks call the last turn's own `read`), READER_CODE_LIVE also refuses a saved marked carrier at boot (a gap: a
carrier restored on the live home without refusal), and census/pin rows. Equivalence: 50460 ii.xor rule and
rule-shuf re-run at 15c889d60 give rows byte-identical to run-50460/rows.jsonl (10/10;
run-50460/eqv-15c889d60.jsonl). Coverage: 10 of 160 rows (one cell, both modes); the rest rests on the change being
a pure refactor of the read path (the same pool_features call and arguments) plus guards that run only on the live
home, which the counted run never reaches (lens C, 15c889d60). The counted record stands
at 1b654637b; the release carries to the new head by this equivalence line.
