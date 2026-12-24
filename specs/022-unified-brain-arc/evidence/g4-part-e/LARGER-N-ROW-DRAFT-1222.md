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

**N after the planted check (A and B, 2026-12-22; `n_after_planted_check`).** This replaces the 2.8 % proposal that stood here.
World 1 of PR 123's design section 31 plants H01's fit 12 times. For each of the 12, the record's sigma, lambda and rho
(c / a) are multiplied by true / recovered, and N is the largest that any of them needs by the same bar and rounding (A).
B asked for the largest amount by which true lambda exceeds the fitted one. A's form does not always cover that, because
errors in sigma and rho can offset it, so lambda alone is scaled as well and the larger N is taken. **N never drops below
25,000.** A true lambda 5 % above the fit gives 26,000; 10 % gives 29,000. If N changes, IR1 and IR2 run at the new N
before the draw. If world 1 does not read RECOVERED, or world 2 does not read NO_MIXTURE_GAIN, Part E does not run and a larger N does not
rescue it: it waits for A's and B's ruling.

The row is refused when the settled rule's own N already meets the bar. Seed 10090 now runs only with
`larger_n=True`, on top of the earlier guards (exact confirmatory and Louvain seeds, non-fixture record). It is also
refused on any networkx but 3.6.1 and without the planted check's record, and it always takes the claimed fresh IR
seeds. Each has a red. The sha256 of the planted check's file goes in the output.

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

## 4b. The repair: a finishing step (A and B CONFIRM at 048ab780 with changes, folded here; C reads the scorer)

After each Louvain restart, Louvain's own single-unit move step is repeated on the finished partition until no unit can
raise Q by moving **into a neighbour's group**; then the maximum over restarts is taken as before. Moves out to a new group
are not tried, so this is not a proof that the maximum Q was found, and restarts still differ. Gains are compared in whole
numbers, so ties cannot differ between machines.

- **One switch** (`finish`, on only with `larger_n=True`): IR1, IR2, every arm and the k* secondary. A test counts every
  graph that a run scores. With the switch off, results and output fields are as before.
- **Both values are reported** for every arm. The finished Q decides. A verdict that differs between the two is labelled as
  depending on the search.
- **The layer term is claimed only if both agree.** A saw the step move it from t 1.4 to 3.0 at N 4000 on a made-up kernel.
- **The step does not favour RULE over the random graphs** (A and B, own versions, made-up kernels, networkx 3.6.1). It lifts
  random graphs most: RULE minus RANDOM went from 0.211 to 0.183 at N 25,000 (A, 3 seeds, 4 restarts).

Full IR1 and IR2 at N 25,000, same seeds and 10 restarts:

| | IR1 NMI (8 seeds) | IR1 | planted Q | random Q (16 graphs) | IR2 |
|---|---|---|---|---|---|
| as defined | 0.776-0.780 | FAILS | 0.655-0.658 | 0.258-0.260 | passes, t -0.19 |
| with the step | 0.994-0.996 | passes | 0.750 | 0.295-0.299 | passes, t 0.22 |

This table is the prototype's (networkx 3.7, gains in floats). The repair was found after IR1 failed, on IR1's own dev
seeds, before any T4 graph was drawn on H01's kernel. IR1's bar and blocks stay as they are.

**Rehearsed on the built code (reviewer A, head 8b452bee).** N 25,000, networkx 3.6.1, development seeds, all 10
restarts: IR1 passes (NMI 0.994-0.996; 0.774-0.777 without the step) and IR2 passes (t 0.29; 0.16 without). It is
repeated only if the scorer changes.

**Fresh seeds, one attempt.** The counted run takes 8 new seeds for IR1, and those 8 plus 8 new twins for IR2:
**13300-13307 and 13310-13317** (`COUNTED_IR_SEEDS`; claimed 2026-12-22, SEEDS.md line 210, single use). They run inside the counted call, before the draw. A failure
refuses the run with 10090 unspent and goes back to A and B; no new seeds unless both agree. **IR2 fails by chance about 1
time in 20** even when nothing is wrong.

## Sample size (P1)

**One-shot, fixed count:** 8 paired arm seeds on one substrate draw, because seed 10090 is single-use; there is no second
look and no seed is added. The count is G7 2.7's, not derived for this row, so its power is stated here instead.

**Effect and target.** For a one-sided paired t test at .05, 8 pairs reach the target power of .8 at an effect of 0.98 SD.

| contrast | measured SD of the paired difference (dev seeds, finished Q) | smallest effect at power .8 | expected effect |
|---|---|---|---|
| RANDOM vs its twin (IR2) | 0.0020 | 0.0020 | none |
| RULE vs NO-LAYER | 0.0065 (plain 0.0063) | 0.0064 | about 0.01 (A, made-up kernel) |

The first SD is from the prototype's IR2 (section 4b). The second is `layer-sd-1222.json`: the built step on networkx 3.6.1,
the 8 dev arm seeds, substrate 10598, a made-up kernel (sigma 30, c / a 1, lambda 50). Only SDs were written; means, t
values and verdicts were withheld. On H01's kernel the SD is not known.

RULE's expected lead over RANDOM, RANDOM-SEQ and the flat kernel is 0.17 to 0.18 (A), far above these SDs.
**The layer term is the weak one.** If the effect really is 0.01 with this SD, power is about 0.99; at 0.005 it is only
about 0.62. Those figures are for the finished search alone; the claim needs both searches to agree, so its real power is
somewhat lower. A NOT MET layer result, or one that is MET in only one of the two searches, is INCONCLUSIVE and deletes
nothing (P8 item 4).

**Not covered:** variation between substrate draws and between tissue samples. Every claim stays "on one substrate draw".

## 5. Order before the counted run

1. The G4 instrument thread's two planted worlds pass (PR 123 design section 31). The code refuses unless world 1 reads
   RECOVERED and world 2 NO_MIXTURE_GAIN; any other reading waits for A and B.
2. A and B confirm the follow-up diff. C confirmed the scorer and A and B the row at 8b452bee.
3. One go from the coordinator, then `python -m snn_data_lake.instruments.g4_part_e counted`. It calls `run()`, so every refusal applies: it checks
   networkx, sizes N, runs IR1 and IR2 on the fresh seeds and only then draws. It saves each graph as it finishes.
   10090 counts as spent from the first call that reaches the draw.

**DATED RULE, 2026-12-22, before the run (asked by B).** If the machine stops after the draw, resuming with the same commit,
inputs and seeds is the same read, not a second one. The runner refuses to resume on another commit, another networkx or
other input files, and dates every draw in `draws.txt`. It draws the sheet again on each pass, so one read leaves several
lines; every line must show the same arguments, and 10090 is spent at the first (A and B).

**Run note.** The output folder is outside the checkout, on storage that outlives the machine. If a worker is killed (out
of memory, say) the run hangs: stop it and give the same command again. A stopped run must be finished, and nobody opens
the saved graphs before it is.

**DATED LINE, 2026-12-22 19:23Z, committed before the counted run.** 10090 and the claimed IR seeds are unspent.

| what | value |
|---|---|
| code | commit 6fa61dfd2c66b049cef20c72f6143e30f129846e; the run's own commit adds only this line, and `run.json` records it |
| H01 record | `RECORD-f4-h01.json` (PR 123, 770962d2), sha256 `54ddb657fd5b2da7e5ded2bb7b938803da13d67df3291e8a06cd6925762180df` |
| planted check | `planted-f4-h01fit.json` (PR 123, 770962d2): RECOVERED, NO_MIXTURE_GAIN; sha256 `0593ba20b73784335463316ff1a72584f16014d0ebcf355d4021110a09495a65` |
| size | N 25,000 before and after the planted check, M 126,511, k* 25 |
| networkx, machine | 3.6.1; cloud container, Linux x86_64, 4 cores, Python 3.15 free-threaded, 4 workers |
| output folder | `/mnt/project-files/g4-part-e/counted-10090/` |
| seeds | substrate 10090; arms 13210-13217; IR 13300-13307, twins 13310-13317; Louvain 13900-13909 |

Driver rehearsal at full size on that commit (made-up kernel, 10598, dev seeds, networkx 3.6.1): killed after the draw with 32 of
96 graphs saved, resumed with the other 64, and finished SCORED. The 32 were unchanged and all 3 draw lines show the
same arguments. Q values and verdicts were not looked at.
