# Widening: two diagnostics and one placement test (FROZEN TEXT, 2026-12-05, pre-data)

Status: written and frozen before any run; this file's commit sha is the frozen text. Ruled by reviewers C and D
(two rounds, coordinator relay ~17:24Z). Draft branch claude/project-thread-mk8trc only (PR 33, UNCERTIFIED). Fixture
seeds only: diagnostics 47400-47404, placement test 47410-47419 (fresh; sent to the board for a check before running).
Nothing here touches a real home, a board seed or the incumbent learner's default path.

Law today (unchanged by anything below): **W1 is not neutral; every join is judged by the transaction alone.** A block
of one line is a constant under any block rule.

## Shared fixture
- Pools: for fixture seed s and pool index j, `make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(s) +
  1_000_000 * j, "carried", window=0)` (j = 0 is exactly `make_reservoir(s)`'s pool). j >= 1 gives recording seeds
  above 2,000,002, outside every brain's recording range. A width of 256 m is the concatenation of pools j = 0..m-1's
  features (m = 1, 4, 8 -> 256, 1,024, 2,048); disclosed as a stand-in for a wider pool, not a grown one.
- Items: 200 distinct texts per seed, 3 to 6 words each from a 60-word synthetic vocabulary ("w0".."w59"), drawn by
  `random.Random(s)`; features `pool_features(pool, text)` per pool, each pool reset to rest (`reset_carriers`) before
  each item, so an item's features do not depend on item order.
- Learner: `SpikingInteractionLearner(labels, n_in, seed=s)` (the posed learner's build: t_post = n_in, tau 8).

## Diagnostic 1 (lines carrying the drive)
Per seed and width 256 / 1,024 / 2,048: three labels assigned by `random.Random(s + 1)`, taught 30 epochs (item order
shuffled by the learner's own rng). For each item, on the winning neuron, contributions c_i = |w_i * PSP(t_post -
rank_i)|. Report, before and after teaching: the median and max over items of (i) the number of lines carrying 95% of
sum c, (ii) the effective line count (sum c)^2 / sum c^2. Also report: the share of feature values that are exactly 0
or 1; the median count F of nonzero features; the share of items where the 50 latest-ranked lines are all zero-valued
and are the 50 highest-index zero-valued lines (C's reading: binary features, ties broken by index, so the learner reads
the silence pattern of its highest-indexed units).

## Diagnostic 2 (last-32 truncation)
Same taught learners. Zero every weight outside each item's last 32 ranks (ranks n_in-32 .. n_in-1), per item, on
every neuron; report how many of the 200 answers change, per seed and width.
Also confirmed from code, no run: `_psp(dt)` returns 0.0 for dt <= 0, so with t_post pinned at 256 while n_in grows,
every rank >= 256 gets a kernel of exactly zero.

## Placement test (ONE attempt; runs after the diagnostics are read, whatever they show)
Rule (opt-in `PlacementLearner`, readout/block_rank.py, born width b = 256, t_post untouched at 256): born lines keep
`rank_code(x[:b])`, no born time moves; the joined block of k lines is ranked within itself, `q = rank_code(x[b:])`, and
joined line j spikes at time (b - k) + q_j. So the block overlaps the last k born time slots, the largest joined value
takes slot b - k and the smallest takes the latest slot b - 1. **Tie order:** rank_code sorts descending with Python's
stable sort, so equal values keep index order: among joined lines with equal values the lowest index takes the earlier
slot and the highest index the later one. With 0/1 features: firing joined lines take the block's first slots in index
order, silent ones the rest, and the highest-index silent joined line lands in slot b - 1.

Task per seed s in 47410-47419: two labels A/B, assigned by `random.Random(s)`, balanced in expectation; born features
= pool j = 0's features of the item text (as above, 200 train items, 200 test items, distinct texts); joined line 0 = 1.0
for A and 0.0 for B; joined lines 1..k-1 = independent 0/1 draws (p = 0.5) from `random.Random(s + 2)`. The learner is
widened by k zero lines before any teaching (W1: weight 0, eligibility 0, t_pre None), then taught 30 epochs on the
train items; read on the test items with learning off.
k = 1, 4 and 32.

Bars, fixed now, on EVERY seed:
- Neutrality red (exact): after widening, before teaching, drives on 20 old items are byte-identical to the unwidened
  learner's for joined inputs all 0, all 1, and random 0/1.
- Reachable (k = 4 and k = 32): test accuracy >= 0.90.
- k = 1 (negative check of the constant property): test accuracy <= 0.65. A block of one line is a constant, so the
  learner cannot read it.
- Control (k = 4 and 32): the same run with the joined lines' input vectors permuted across items (train and test, by
  `random.Random(s + 3)`) must fall to chance: accuracy <= 0.65.
- Reported, no bar: the share of the winning neuron's drive carried by joined lines after teaching (median over test
  items), per k.
Expectation at k = 32: the block covers the whole read window (slots 224-255 hold about 98% of the kernel mass
sum exp(-(256 - t)/8)), so joined lines compete with the born lines in those slots on equal terms.

A pass on every bar is an interim rule for still-learning learners on this draft branch only, expiring when the
readout encoding row decides; it lifts no live hold and is never cited as evidence about the encoding. Any failure
leaves the law as it is. A different bar or k afterwards is a new dated text and counts as the one attempt.

## Disclosure before freezing
One smoke run of the runner (docs/handoff/phase-b/widening/widening_runs.py; promoted 2026-12-10 to src/snn_data_lake/instruments/widening_runs.py, the copy used here pinned at f517a617fbc7) was made before this text was committed,
on the already exposed fixture seed 7300 (not a seed of this test), to check that the code runs: placement k = 4 gave
neutral True, accuracy 0.47, joined drive share 0.41; diagnostic 1 at 256 gave a binary share of 1.0. Nothing above
was changed after it; the bars are as first written. C and D should weigh this smoke read when reading the result.

## Losing positions (recorded)
No placement test unless the diagnostics refute the narrow-window reading (C round 1, D round 2); the placement test
now on the old fixture seeds 7300-7306 (D round 1).
