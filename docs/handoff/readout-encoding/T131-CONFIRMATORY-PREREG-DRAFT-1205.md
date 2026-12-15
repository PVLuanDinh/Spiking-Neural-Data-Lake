# T131 readout-encoding row: confirmatory pre-registration (pre-data draft p1, 2026-12-05, NOT frozen)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Nothing may run under it until reviewers
C and D confirm it, a fresh seed block of the size in section 4 is claimed on the SEEDS.md board and written in, and
the freeze commit is confirmed. Any live use of a new readout encoding is Luan's own yes; this read does not license it.

## 0. Why this text exists, and what came before

- Contest text 91bf5b8b + errata 8a0d09f4, read at aa4640af: no arm adoptable, T4 VOID. T4 re-cut frozen at 30861380,
  read at 2c9922f8: VOID again.
- C and D's signed sentence (20:10Z): "T4 is VOID twice: its entry rule was tied to an incumbent solve rate that sits
  on the 0.90 line (R solved PD-P1 on 9 of 24 seeds, mean 0.872; the 8-of-10 rate from exposed seeds was wrong). Both
  candidates scored 1.000 held-out on all 24 seeds, recorded, not a pass. Nothing is adopted. A VOID is not a null under
  P8, so nothing is deleted."
- C and D decided: no third dev gate (a re-cut on the 24 exposed seeds is a forking path). **The dev gate is disclosed
  as VOID twice and skipped**, for the reason in that sentence. This text is the confirmatory read the T4 text owed.
- Carried from the contest read by name, while `readout/event_code.py` stays at sha256 2e123eeb...: T0, T1, T2, T3, T5,
  T6, T7 (a), (b), (c), T8. T7 (b) is an exact property of the code and separates nothing.

## 1. What must not be hidden

- S2 did not pass (E.S2 failed T7 (a) on seed 48284); E.S2 and Eb.S2 stay failed.
- Only the S1 arms are clean, and S1's step grows with width: one lesson moves the own-target drive by about 1.4-3.3
  at 256 lines and 14-20 at 2,048. **At millions of lines one lesson could overwrite the answer: a forgetting risk.**
  Section 5's width ladder must pass before any live use; this read alone cannot license one.
- Everything here is fixture pools and fixture seeds.
- "Solves where R does not" is a benefit claim and needs its own sized text. This text reads no-loss only.

## 2. Candidate: E.S1 only (reviewer C's check, done)

C asked whether E.S1 and Eb.S1 differ at all on these problems. From the committed seed files:
- T4 re-cut, 24 seeds: every real-label cell is identical between the two arms (PD-P1 accuracy, i.S1C0 and i.S0C0
  accuracy and solved, i.S0C1 under carry and neuter_carry). They differ only on 6 shuffled-label PD-P1 runs.
- Contest planted T3 cells: they differ on 24 of 60 (accuracy and shuffled accuracy over 3 widths x 10 seeds).
- Eb.S1's bias line carries about 0.6% of the winning drive at 2,048 lines (contest T7 report).
So on the problems this read uses, Eb.S1 behaves as E.S1. **Proposed: E.S1 is the only candidate.** By the contest
text's rule 3, E is preferred for pool readers and the Eb result goes to the text learner's owed row (note 9.3); the
bias line is a separate question for that row. (For C and D to rule.)

## 3. Primary read: paired no-loss on accuracy against today's reader

**Problems (eight), and what "held-out" means for each** (reviewer D; checked in `taught_problems.py` `_episodes`:
for a problem whose kind is not "combo", every split draws its items from the teach set, in a new order):
- **Taught-item accuracy (five):** i.S0C0, i.S0C1, i.S1C0, i.S1C1, aii. Their "future" split re-presents the taught
  items in another order, so d measures accuracy on taught items, not generalisation.
- **Held-out accuracy (three):** PD-P1 (G5's planted stream, fresh held-out draws, pool `pd_pool(seed, "reset")`, 30
  epochs by label) and c1d, ac1d (combo problems: the "future" split uses items never taught).
- Part D and combo problems run through `g5_part_d_cells`' own `_path` walk and teaching loop, mode `carry`,
  `PD_EPOCHS` epochs, learner swapped only. R = today's `SpikingInteractionLearner`.

Per seed and problem: d = accuracy of E.S1 minus accuracy of R on the problem's read split, same seed, same stream.

- **No-loss on a problem:** the one-sided 95% lower bound of mean d (t, n - 1 degrees of freedom) is above -m.
- **Claim:** passes only if all eight pass (intersection-union, no multiplicity correction on the claim; each problem
  reported with its own bound). Worded: **"no loss larger than 0.05 on taught-item accuracy for five problems and on
  held-out accuracy for three"**, on fixture pools.
- **Margin m = 0.05** (confirmed by C and D). Per-seed accuracy on 8-probe problems moves in steps of 0.125; m is a
  margin on the mean over seeds.
- **Entry:** none. No cell depends on R solving anything. No-loss on accuracy needs no solve, so R's 0 or 1 solve in 10
  on c1d and ac1d does not matter. A candidate at ceiling is fine.
- **With E.S1 at ceiling the read only informs where E.S1 falls below 1** (reviewer C): where E.S1 is at 1.000 on every
  seed, d = 1 - R and the bound passes whenever R is below 1; the read has teeth only on problems where E.S1 itself
  misses.
- **Shuffled red, every problem:** E.S1 taught with labels shuffled (`random.Random(s + 6)`) must have mean accuracy
  below chance + 0.15 on that problem, chance = 1 / (number of labels) stated per problem in the runner's output. A
  problem that fails it is VOID and cannot pass.
- **Carried from the T4 runner:** the runner hash is pinned in a `T4-RUNNER-PIN`-style line before the first seed and
  the read refuses seed files with another; each seed file carries the reader's hash and the read refuses any other
  than 2e123eeb....
- **Crashes:** attempt marker before computing; no rerun; a crashed seed is left out and named; more than 5% of the
  seeds crashed makes the read VOID as a whole.
- **Reported without a bar:** per-problem mean d with a two-sided 95% interval; R's and E.S1's solved counts.

## 4. Sample size (P1)

Planning SD of d per problem, from seeds already read (no fresh seed is spent on sizing):
- PD-P1 0.098, i.S1C0 0.164, i.S0C0 0.158: observed paired SD on the 24 T4 seeds (E.S1 at 1.000 on every seed there).
- i.S0C1, i.S1C1, aii, c1d, ac1d: no paired data. R's SD on the 10 exposed seeds: 0.106, 0.181, 0.175, 0.118, 0.161.
  **Planning value 0.25** for all five (confirmed; inflated because a candidate below ceiling adds its own spread).
- Design assumption: true mean d = 0. Joint power 0.80 for "all eight pass" needs each at 0.8^(1/8) = 0.973.
- One-sided alpha 0.05, t-based, SD 0.25, m 0.05: **n = 320 seeds.**
- Achieved power is reported from the observed SDs; no extension of the sample on any outcome.
- **Seeds: 48753-49072** (320 fixture seeds; SEEDS.md line 100, confirmatory, one read, PR 46; board of 100 lines,
  sha256 d09ce820062fc7e2ff7acb91a31806821f15a481820487692a33b2d1f728da46).
- Cost: measured on the smoke seed 7300 (not in the block), one full seed takes about 7 s, so 320 seeds take about 13
  minutes at 3 processes (corrected before the freeze; the earlier two-hour figure was an over-estimate).

## 5. Width ladder: the P4b never-forget check for S1 (blocks live use only)

S1's step grows with width. This ladder is the never-forget (P4b) check for that step: does one more lesson at a
wider rung erase what was taught, compared with today's reader at the same width? It runs after the primary read and
blocks only live use.

- **Rungs:** 256, 2,048 and 16,384 lines (fixture pools: 1, 8, 64 pools of 256) as the minimum. **131,072** (512
  pools) is added if the runner reaches it: measured here, one teaching presentation at 131,072 lines takes about 0.04 s
  for E.S1 and 0.11 s for R (16,384: 0.005 s and 0.013 s), so one seed of the cell below costs about an hour for R at
  that rung. The feature cost of 512 pools is not yet measured. The dated sizing line (below) states whether the rung
  runs; if it does not, the claim binds to 16,384.
- **Cell (retention), same for both readers, no solve-rate entry anywhere:** split the fixture items into task A and
  task B (same labels, other items). Teach A for 60 epochs. Copy the learner three times and teach B for 5, 25 and 60
  epochs (interference lengths). Read A before B and after each length. Drop = A accuracy before minus after.
- **Bar (per rung, per length):** paired no-loss against R at the same rung: the one-sided 95% upper bound of mean
  (E.S1 drop minus R drop) is at most 0.05.
- **Trend rule 1 (reviewer D):** across rungs, the slope of (E.S1 drop minus R drop) against log2 width: its one-sided
  95% upper bound must be at most 0.05 over 12 doublings (about 0.004 per doubling). Otherwise S1 is not adoptable at
  any width above the top rung run.
- **Trend rule 2 (reviewer C):** across rungs, the ratio of S1's own-target drive change per lesson to the median
  winning margin: if it rises with width, S1 is not adoptable above the largest rung passed, and the fix is a
  width-normalised step, not more rungs. **Failing statistic: the one-sided 95% LOWER bound of that slope is above
  zero** (a point estimate above zero would fail on noise).
- **Either trend rule failing blocks adoption above the largest rung passed** (D's rule and C's rule stand side by side).
- **Dated line, 2026-12-05, before the freeze (reviewer D's question: is C's rule already decided?).** The contest seed
  files record the step but not the winning margin, so the margin was recomputed on the EXPOSED contest seeds
  48282-48291 (E.S1 and R, gate data, cap 60, 256 and 2,048 lines; the re-run reproduces the committed step on all 20
  cells exactly). Rows and script: t131-ratio/. Median over seeds: E.S1 step 2.08 at 256 and 16.8 at 2,048 (factor
  8.2); E.S1 winning margin 1,654 and 13,050 (factor 7.9); step-to-margin ratio 0.00128 at both widths (per-seed ratio
  of 2,048 to 256: median 0.99, range 0.84 to 1.99). For R the ratio is 0.33 and 0.30. **So the margin grew by about the
  same factor as the step, and C's rule does not already fail S1 above 256 on this evidence.** The primary tests S1 as
  written, and the ladder runs on S1. (Two widths and exposed seeds only: this is a reason to run the ladder, not a
  pass of C's rule.)
  Beside it (reviewer D): R's step-to-margin ratio is 0.30 to 0.33, about 250 times E.S1's, so by this measure today's
  reader moves a much larger share of its margin per lesson; the ladder's R comparator will show whether that means
  more forgetting.
- **Claim binding:** the claim is bound to the largest rung passed. Any wider live use needs its own rung.
- **Seeds:** not 24. Sized from the primary read's observed SDs in a dated pre-data line written before the ladder runs,
  with its own board block.
- Any live use of the event code stays Luan's own yes.

## 6. What this read can and cannot say

- Pass: the claim wording in section 3, on fixture pools. Not: better; not: live; not: at any width above the ladder's
  largest passed rung.
- Fail on a problem: that problem is named with its loss bound, and the row returns to C and D.
- Nothing is deleted on any outcome without P8's own rules (a VOID is not a null).

## 7. Debate record

Round 1 (C and D, 20:14Z): confirmed E.S1 only, margin 0.05, planning SD 0.25, shuffled red at chance + 0.15 and the 5%
crash limit. Folded: shuffled red on every problem (both); runner pin and reader-hash refusal carried (C); ceiling line
(C); "held-out" defined per problem with c1d and ac1d added and the sample re-sized for eight (D; C reads it here); the
ladder's comparator is R at the same rung (both); no solve-rate entry, A for 60 epochs, B at 5 / 25 / 60 (coordinator's
merge of C and D); two trend rules (D and C); 131,072 if reachable and the claim bound to the largest rung (D, C); the
ladder sized by a dated line from the primary's SDs (both).

Signed by C and D (20:17Z) with four folds, all made before the freeze: the lower bound as C's failing statistic (D);
the step-to-margin ratio computed and dated (D); both trend rules side by side (D); the T4 result's "held-out" wording
corrected in that note (C).
