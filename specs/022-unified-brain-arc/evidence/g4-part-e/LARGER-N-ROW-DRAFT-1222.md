# DRAFT, dated row 2026-12-22 -- T4's wiring half on a larger sheet, for H01's F4 kernel

**When this was chosen.** AFTER H01's kernel was read (PR 123, `RECORD-f4-h01.json` at 026bc3c1) and BEFORE any T4
graph was drawn on it. Only the record's fields and sizing arithmetic had been looked at. Seed 10090 is unspent.
Reviewers A and B both chose this row over the two N <= 4000 options (2026-12-22). The settled sigma rule
(`PART-E-AMENDMENT-DRAFT-1221.md` section 3 item 2) is not edited. G7 2.7 forbids improvising a larger N; this is the
separate costed row that the settled text names for this case.

## 1. Why the settled sizes do not hold this kernel

H01's fit: sigma 21.2 um, lambda 54.1 um, c / a 2.83; the exponential part carries 92 % of the kernel. dbar 10.12
(LOWER BOUND). L2-L6 density 48,020 per mm^2. The settled rule reads sigma only and gives N = 1000.

| N | sheet side (um) | kernel mass beyond the half-side |
|---|---|---|
| 1000 (settled rule) | 144 | 58 % |
| 2000 | 204 | 42 % |
| 4000 | 289 | 24 % |
| 25,000 (this row) | 722 | 0.92 % (1.09 % at the lambda bound) |

The bar is e^-4.5 = 1.111 %. At N <= 4000 T4 could credit RULE but could not count against it. Here it can do both.

## 2. The rule (`choose_larger_n`, `run(larger_n=True)`)

N = `n_for_tail` on the record with lambda x **1.028**, rounded up to a multiple of 1000 (IMPOSED's columns of 8 and
IR1's 20 blocks divide it). On H01's record: 23,437 at the fitted lambda, 24,792 at the bound, **N = 25,000**,
M = 126,511.

**The bound.** 1.028 is twice the largest fold-interval half-width of lambda over the 8 seeds (1.4 %, PR 123 design
section 30). It is above every one of the 40 fold fits (-1.6 % to +1.3 %). The factor 2 is a choice, made knowing that
B wanted about 25,000. The folds re-split one tissue sample and links are clustered by neuron, so the true
uncertainty is larger than the folds show and is not measured. N = 25,000 keeps the tail under the bar up to a
lambda 3.2 % above the fit. If lambda were 14.3 % higher, the tail would be 1.9 %, still far below the 24 % at N 4000.
c / a is not bounded separately: with c / a also 20 % higher, N before rounding is 24,866, the same row.

**Proposed for A and B:** if the planted world at H01's fit (section 5) recovers lambda with an error above 2.8 %, N is
recomputed by the same rule with that error in place of 2.8 %, before the draw, as a dated line here.

The row is refused when the settled rule's own N already meets the bar. Seed 10090 now runs only with
`larger_n=True`, on top of the earlier guards (exact confirmatory and Louvain seeds, non-fixture record). Each has a red.

## 3. What is unchanged

Arms, edge count rule, statistic, seeds, bars and verdicts are G7 2.7's and the settled Part E text's. IR1 keeps 20
blocks and 20 % between-block edges, so its blocks are 1,250 units here. Every claim reads "on one substrate draw".
T4 applies the in-shell kernel to every L2-L6 pair (extrapolated in depth), and dbar is a lower bound.

**IMPOSED at k = 8 is reported REFUSED at any N.** It needs M / N = 5.06 edges per unit and the cap is 3.5
(M <= 7N / 2). The k* = 25 secondary is reported and never decides.

## 4. Rehearsal at full size (made-up kernel, exposed seed 10598, dev arm seeds)

N 25,000, M 126,511 (H01's sizes; T3's widths with c = 0.0125, never H01's kernel). Record:
`rehearsal-larger-n-1222.json`. Drivers: `/mnt/project-files/g4-part-e/`. The arms' Q values and verdicts were withheld.

| part | result |
|---|---|
| IR1 (20 blocks) | **FAILS.** NMI 0.776-0.780 on all 8 seeds, bar 0.9; the planted-vs-RANDOM contrast is MET |
| IR2 | passes (t -0.19) |
| arms | complete, SCORED; only IMPOSED at k = 8 and its random control are refused (count limit) |
| cost | arms 4.7 CPU hours for 56 drawn graphs, 94 minutes with 3 workers; IR1 55 and IR2 74 minutes on one core each |

**So as the statistic stands, this row would refuse itself at IR1, before the draw, with 10090 unspent.**

**Cause.** The search stops early. The planted partition scores Q = 0.750; networkx's Louvain ends at 0.655-0.658 (best of
10 restarts). On the seed looked at closely it had the right number of groups with about 12 % of units in the wrong
one. The loss grows with N: NMI 0.99 at 1000 and 2000, 0.95 at 4000, 0.8 at 8000 (one graph each, 1-2 restarts).

**Version.** G7 2.7 names networkx 3.6.1; the cloud runs above used 3.7, whose Louvain file differs. Re-checked on 3.6.1:
one planted graph at N 25,000, one restart, NMI 0.767 and Q 0.650 against 0.750. The failure is the same. The full
IR sets have not been run on 3.6.1; the counted run and its fresh-seed instrument checks must use 3.6.1.

## 4b. PROPOSED repair (not built; A + B, and C for G7's scorer)

After each Louvain restart, repeat Louvain's own single-unit move step on the finished partition until no move raises
Q; then take the maximum over restarts as now. It applies to EVERY arm, RANDOM included, and only to this row, so
every N <= 4000 result stays byte-identical. IR1's blocks and bar and IR2 are not changed.

Full IR1 and IR2 at N 25,000, same seeds and 10 restarts:

| | IR1 NMI (8 seeds) | IR1 | planted Q | random Q (16 graphs) | IR2 |
|---|---|---|---|---|---|
| as defined | 0.776-0.780 | FAILS | 0.655-0.658 | 0.258-0.260 | passes, t -0.19 |
| with the step | 0.994-0.996 | passes | 0.750 | 0.295-0.299 | passes, t 0.22 |

This repair was found after IR1 failed, on IR1's own dev seeds, before any T4 graph was drawn on H01's kernel. If it is
adopted, IR1 and IR2 must be confirmed on fresh seeds before the counted run. **Not recommended:** lowering IR1's
bar or using smaller blocks. That would pass the instrument without repairing the search the arms are scored with.

## 5. Order before the counted run

1. The G4 instrument thread's two planted-world checks pass (PR 123 section 30, limits 1 and 2).
2. A and B confirm this row and rule on 4b; if adopted, it is built default-off with reds, C confirms the scorer change,
   and IR1 and IR2 pass on fresh seeds.
3. One go from the coordinator. 10090 counts as spent from the first call that reaches the draw.
