# Round 6 prototype -- within-burst quasi-independence null (rows only)

`rows/proto_qi.py` (NOT committed: `tools/p4c_ratchet.py` counts any new `.py` outside the governed tree; it sits
untracked in this worktree, `D:\AI-project\lanes\sndl-og1-census5-1023\rows\`) wrote `rows/proto_qi.out.txt`.
Nothing in `src/` or `tests/` changed. Synthetic data only. Run: Windows venv 3.14t, one process, `resource:timing`
held, `N_NULL = 200`, 10 seeds per row, total **341 s** (the longest row, a2-R3 Poisson on the 308-unit / 600 s
shape, 87 s). PASS = readable (T >= 10 x distinct observed off-diagonal cells) and E > 0.

## The table (spec rows; the four `x` rows are mine and labelled)

| row | cell | PASS /10 | median E | R2 pass | median T | K | must | reads |
|---|---|---|---|---|---|---|---|---|
| a1 real-shape dev, NO sequence | 5 ms G4 | **6** | +0.0041 | 1 | 730 | 14 | FAIL | **WRONG** |
| a2 real-shape held, NO sequence | 5 ms G4 | **10** | +0.0525 | 0 | 1647 | 14 | FAIL | **WRONG** |
| a1-R3 Poisson, dev shape | 5 ms G4 | 0 | -0.0014 | 1 | 10664 | 15 | FAIL | ok |
| a2-R3 Poisson, held shape | 5 ms G4 | 1 | -0.0009 | 0 | 26151 | 15 | FAIL | ok (1 of 10, the null's own rate) |
| b planted spatial propagation | 20 ms G2 | **0** | 0.0000 | 0 | 49 | 2 | PASS | **WRONG** |
| c same onsets, no order | 20 ms G2 | 0 | n/a | 0 | 0 | 0 | FAIL | ok (T = 0: no within-burst transition) |
| d drift halves, no succession | 20 ms G4 | **10** | +0.0812 | 0 | 399 | 6 | FAIL | **WRONG** |
| e slow drift, no succession | 20 ms G4 | 1 | -0.0085 | 0 | 499 | 4 | FAIL | ok |
| f semi-Markov dwell | 20 ms G4 | 0 | -0.0090 | 1 | 449 | 4 | FAIL | ok |
| g silence alternating with random bursts | 20 ms G4 | 0 | -0.0274 | 0 | 140 | 4 | FAIL | ok |
| h skewed i.i.d. bins, R large | bins | 0 | -0.0004 | 1 | 4026 | 3 | FAIL | ok |
| i coupling-preserving PC2 (dev shape) | 5 ms G4 | 10 | +3.3663 | 3 | 730 | 15 | PASS | ok |
| j R3 Poisson (three-phase fixture) | 20 ms G2 | 0 | -0.0120 | 0 | 186 | 3 | FAIL | ok |
| k 3-bit successor map inside bursts | bins | 10 | +2.7312 | 0 | 1998 | 8 | PASS | ok |
| x1 [extra] three-phase ordered cycle | 20 ms G2 | 2 | -0.0254 | 1 | 72 | 3 | PASS | not read (weak, flickering) |
| x2 [extra] three-phase random order | 20 ms G2 | 0 | -0.0330 | 1 | 72 | 3 | FAIL | ok |
| x3 [extra] dense 4-assembly ordered cycle | 20 ms G4 | 10 | +1.5079 | 0 | 114 | 4 | PASS | ok |
| x4 [extra] dense 4-assembly random order | 20 ms G4 | 0 | -0.0574 | 0 | 112 | 4 | FAIL | ok |
| x5 [diag] dev shape, bursts alike, no seq | 5 ms G4 | 2 | -0.0063 | 1 | 738 | 14 | FAIL | ok |
| x6 [diag] held shape, bursts alike, no seq | 5 ms G4 | **10** | +0.0788 | 1 | 1666 | 15 | FAIL | **WRONG** |

What the new null fixes: the controls. R3 Poisson now FAILS (0/10 and 1/10, it passed 4 of 4 under the run-level
null), R2 passes at most 1 of 10 on the real shapes, skewed i.i.d. bins fail (h), silence/burst alternation fails
(g). With these reds the harness would read green on the real shape.

## Rows that read wrong (the findings; the spec was not tuned)

1. **a1, a2: the no-sequence real-shape sessions themselves pass** (6/10 and 10/10). The statistic reads
   within-burst structure in data that has none. Diagnostic x5 (same process, but every burst has the same expected
   per-unit spike count, so bursts do not differ in WHICH units are active) drops the dev shape to 2/10 (E -0.006):
   per-burst random composition (each spike picks a random burst) is a latent variable that a block-pooled QI cannot
   model, and most of a1 is that. x6 does the same for the held shape and STILL reads 10/10 (E +0.079): a second
   source remains for the 308-unit / 600 s shape and I did not find it (not the burst composition; K = 15, B = 10,
   about 165 transitions per block, 84 occupied cells).
2. **b: planted spatial propagation reads E = 0.0000 exactly** (K = 2, T ~ 49). A burst that goes x-low group then
   x-high group has ONE within-burst transition type; any one-cell (or two-code) table is fitted exactly by QI, so
   the statistic is blind to it by construction. The same holds for any propagation that the median split reduces to
   two groups. The three-phase ordered cycle (x1) is also not read (2/10): its bursts are fragmented by flicker. A
   dense 4-state cycle is read (x3, 10/10), and so is the successor map (k).
3. **d: drift halves pass 10/10 (E +0.081)**: the stream has no silence, so the whole session is one burst; the change
   point (transition 200) lies inside a block (about 57 transitions each, B = 7), and the block-pooled fit leaks it
   exactly as the run-level null did (0.1 bit at R = 330 earlier). Block count is the whole defence against drift.

## Deviations from the brief, none that change a row

- K = the non-silent codes that occur in a within-burst transition; a burst of one run contributes none.
- When a block's fitted chain has no column other than the current state, the draw is uniform over the other codes;
  that fallback never fired in any row or seed (the last number of each per-seed tuple in the out file is 0).
- Rows unreadable or with T = 0 print E as nan; PASS requires readable.
- R2 for every row is the 201st surrogate (index n_null) scored against the q95 of the first 200; R3 is the
  per-unit Poisson at the unit's mean rate with the real positions (rows a1-R3, a2-R3, j).
- Row g: bursts of 1-3 back-to-back 100 ms single-group epochs, 0.5-1.2 s of silence between, 148 s. Row i: PC2 of
  the a1 dev-shape state stream. Row k: codes 1..8 with c' = (3 (c - 1) + 1) % 8 + 1, bursts of 3-9 runs.
- Cells: real-shape rows at (5 ms, G4) (the cell the dev grid chose earlier); the spike-level tests' own cells for the
  rest.
