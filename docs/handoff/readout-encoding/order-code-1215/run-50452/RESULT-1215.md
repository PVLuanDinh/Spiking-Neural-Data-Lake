# RESULT: order code event.v2/ticks2, counted check on seeds 50452-50459 (Dec 15)

Verdict by the frozen reader (read_bar.py.txt 685e5daa, pre-data ORDER-CODE-PREDATA-1215.md): **NOT RELEASED**.

- Board: SEEDS.md line 162 claims 50452-50459 for this check. All 8 seeds are now SPENT.
- Build pin: src at 7935d367a (unchanged through fda0117ca). Driver exp2.py.txt 47317d80. 60 epochs, label_margin_v1 + band, all labels.
- 32 jobs (8 seeds x {ii.xor, ii.twin} x {rule, rule-shuf}), all exit 0, run in the cloud, 3 at a time. The aborted first launch wrote no rows (RUN-NOTE.txt).

## Per cell
- 15 of 16 seed x part cells pass (a) >= 2 distinct answers, (b) >= 12/16, (d) margin >= 0.05.
- FAIL: 50452 ii.xor. The reader answers one label at every read (epochs 1-60), acc 0.5, so (a) and (b) fail.
- 50454 ii.xor passes at 0.75 (12/16, the floor).
- Pooled shuffled clause (c): 136/256 = 0.531 < 0.625, passes.

## What the failure shows (reported, not a bar)
The four held orders give 4 distinct percepts on every seed, but the smallest Hamming distance between them varies by seed: 50452 = 1 bit, 50453 = 2, others 5-9. On 50452 the ii.xor percepts differ by one line, and the reader never splits them. ii.twin on the same seed (also min 1) does learn, so one bit can be enough for one part and not the other. The fixture seeds 9901-9903 had min 9/6/6.

## What this means
Under the frozen rule a single failed cell is NOT RELEASED: event.v2/ticks2 is not released as G5's part reader. A K=4 code or any other change needs a new design and a new seed block (pre-data section "after a fail"). Nothing here is counted D2.
