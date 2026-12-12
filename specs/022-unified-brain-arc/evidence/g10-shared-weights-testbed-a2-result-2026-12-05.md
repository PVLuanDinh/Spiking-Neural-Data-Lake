# G10 shared-weights testbed, amendment 2: result (2026-12-05) — table confirmed by both reviewers (18:57Z)

UNCERTIFIED draft, not to merge. Fills no rung. Dev read; no disposition follows from it.

Plan: `g10-shared-weights-testbed-PLAN-2026-12-05.md`, Amendment 2 r3 (confirmed by both reviewers at 78bb0fd).
Seeds: dev 48258-48281 (owner's board, SEEDS.md line 85), written into the plan at db3141c before any seed;
now SPENT. One read, no reserve. Owner's go-ahead for the run: project chat, 2026-12-05 18:50Z.
Code: run commands `fresh2`, `carried2`, `read2` of `instruments/g10_shared_weights.py`, committed at 020a1da
before any seed. Fresh rows filed at 45047e9 before any carried row. Rows: `g10-shared-weights-testbed-a2/`
(`fresh.jsonl` 1,440 rows, `carried.jsonl` 3,168 rows, `reading.json`). No row crashed. The reading was opened
once.

Reproduce: `python -m snn_data_lake.instruments.g10_shared_weights read2 FRESH CARRIED` on the two row files.

## The table (problem 10, costs in presentations, means over 24 seeds; cap 320)

| cell | carried, switched | carried, same | fresh, switched | fresh, same | K (mean, 2 SE) | capped: carried sw / fresh sw / carried same / fresh same | label |
|---|---|---|---|---|---|---|---|
| `fillfreeze` (judged) | 320.0 | 7.5 | 20.3 | 19.5 | +311.7, 4.4 | 24 / 0 / 0 / 0 | COSTS (K is a lower bound) |
| `protect.full` (judged) | 320.0 | 6.2 | 20.3 | 19.5 | +313.0, 4.2 | 24 / 0 / 0 / 0 | COSTS (K is a lower bound) |
| `a` (reported) | 23.2 | 27.3 | 20.3 | 19.5 | -5.0, 6.0 | 0 / 0 / 0 / 0 | not judged |
| `combined` (reported) | 11.2 | 17.5 | 11.0 | 10.7 | -6.7, 1.9 | 0 / 0 / 0 / 0 | not judged |
| `frozenfill` (reported) | 8.8 | 44.3 | 11.8 | 11.0 | -36.3, 4.5 | 0 / 0 / 0 / 0 | not judged |

Per seed, K ran from 284 to 336 in both judged cells (median 314 and 316).

## The judged cells, each with its own label

- `fillfreeze`: **COSTS**. The switched problem was solved on 0 of 24 seeds in 320 presentations (solved share
  0); fresh solved it on 24 of 24 at 20.3. K is a lower bound.
- `protect.full`: **COSTS**. Solved on 0 of 24 seeds; fresh 24 of 24. K is a lower bound.
- The second comparison, carried minus FRESH `frozenfill` on the switched problem: +308.2 (2 SE 2.5) in both
  cells, interval wholly above zero. By the plan's own line that is **"harms"**, a lower bound.
- Which label answered wrongly on the switched problem, over all epochs and seeds: `fillfreeze` GREET 3,965,
  GOAL 3,670, nothing else; `protect.full` GREET 4,107, GOAL 3,573, nothing else. At the end of the sitting the
  96 items were answered GREET 63, GOAL 30, INTEROCEPT 2, MEMORY 1 (`fillfreeze`) and GREET 52, GOAL 44
  (`protect.full`). The old pair answered; the new pair almost never did.
- Items of problems 0 to 9 lost at the end: zero in both judged cells, both streams (worst epoch also zero).

## Checks the plan asked for

- `plant.swap` lost items on 24 of 24 seeds (fewest 11): the retention read can see a loss.
- Same-answers problem 10 was solved on 24 of 24 seeds in every cell, carried and fresh: no censoring on that
  side.

## Reported, not judged

- Cell `a` (one line per stream): items of problems 0 to 9 lost at the end, same-answers stream 389 of 960
  (16.2 per seed, every seed loses some); switched stream 960 of 960 (40.0 per seed: every earlier item on
  every seed). The unprotected learner learns the new answers at fresh cost and loses all it held.
- `combined` and `frozenfill` (fillers never trained): no cost on the switched problem (11.2 and 8.8 against
  fresh 11.0 and 11.8); wrong answers there are spread over nine labels. `frozenfill` still loses 875 to 960
  earlier items in both streams, as in amendment 1.

## Against the pre-written expectations

- "K above zero and wrong answers are GREET or GOAL" under `protect.full` and `fillfreeze`: seen, and far larger
  than "costs more": not learned at all inside the cap.
- `frozenfill` and `combined` near zero: `combined` -6.7, `frozenfill` -36.3 (its same-answers cost is high,
  44.3, so its K is below zero for that reason, not because switching helps).
- `a` small: -5.0 with 2 SE 6.0.

## Limits (the plan's, restated, plus what the rows cannot say)

- One later problem per seed, one alternative pair of answers, the bare learner, no growth.
- The plan's line stands: a frozen bias that cannot be unlearned is the cell's own design, so this cost is a
  property of the freeze and says nothing about a brain that could re-learn its bias.
- "Never" is not shown: the cap is 320 presentations (80 passes). K's size beyond the cap is unknown.
- WHY the new pair cannot overtake the old one inside the cap is NOT measured here (which lines hold the old
  pair's lead, and whether the lead is a fixed gap or one the freeze keeps restoring). The same thing shows on
  the fixture seed 7 with three problems (320, unsolved, wrong answers GREET and GOAL only), so a look on
  fixture seeds, criteria written first, is possible without another dev seed.

Sample size (P1): as the plan's amendment 2 section: 24 seeds, sized on SD 6 for an effect of 4; the observed
effect is two orders larger than the smallest effect and every seed agrees.

## Reviewers' confirmation and notes (2026-12-05 18:57Z, relayed by the coordinator)

Both reviewers CONFIRM the table at a45653b; each recomputed K from the filed rows (reviewer A from all 4,608).
COSTS as a lower bound in both judged cells; the "harms" line is met. Their notes, folded:
- (A) `reading.json` now marks the three reported cells "not judged" (a `judged` flag; the label function is
  applied to the two judged cells only). The file was regenerated from the same rows after the read; no number
  changed. The table above already said "not judged".
- (B) The "2 SE" beside K in the judged cells is NOT an interval on K: the carried switched cost is the cap on
  every seed, so the figure is only the spread of the other three terms. K is a lower bound with no upper end.
- Wording: "not within 80 passes (320 presentations)", never "never".
- (B) Amendment 1's "gain from carrying" (about 4 presentations) was a lean toward the old pair of answers; it
  is not credited as carried knowledge.
- No disposition follows: a dev read that fills no rung.
Next, asked by both: a fixture-seed "why" look with criteria written first
(`g10-switched-answers-why-look-CRITERIA-2026-12-05.md`), and a draft of the next judged read (Amendment 3 in
the plan file).

**Platform key (dated line, 2026-12-06, A's condition relayed 05:34Z):** computed in a cloud container on 2026-12-05; that container's exact native sha and BLAS build were not recorded at the time. The current container key is: Linux 6.18.44 x86_64, glibc 2.39, CPython 3.14.6 free-threaded; native module `_native.cpython-314t-x86_64-linux-gnu.so` sha256 62bb43d42ca5bbae2835287e47037b72b280f66e7c3816ffc12e007ed847d601; numpy 2.5.5 / scipy 1.18.1 with scipy-openblas 0.3.34.237.2. If a cross-platform check finds a discrete difference (a crossing or latency flipped by a last-bit float), these results do not transfer automatically to the live brain.
