# T131 readout-encoding row: confirmatory pre-registration (pre-data draft p0, 2026-12-05, NOT frozen)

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

## 3. Primary read: paired no-loss on held-out accuracy

Problems (six): PD-P1 (G5's planted stream, pool `pd_pool(seed, "reset")`, 30 epochs by label) and the five Part D
cells i.S0C0, i.S0C1, i.S1C0, i.S1C1, aii (through `g5_part_d_cells`' own `_path` walk and teaching loop, mode
`carry`, `PD_EPOCHS` epochs, learner swapped only). R = today's `SpikingInteractionLearner`.

Per seed and problem: d = held-out accuracy of E.S1 minus held-out accuracy of R, same seed, same stream.

- **No-loss on a problem:** the one-sided 95% lower bound of mean d (t, n - 1 degrees of freedom) is above -m.
- **Claim:** "no loss on all six" holds only if every problem passes. This is an intersection-union read, so no
  multiplicity correction is applied to the claim; each problem is reported with its own bound.
- **Margin m = 0.05** held-out accuracy (proposed; for C and D to rule). Note: per-seed accuracy on 8-probe problems
  moves in steps of 0.125, so m is smaller than one probe on one seed; it is a margin on the mean over seeds.
- **Entry:** none. No cell depends on R solving anything. A candidate at ceiling is fine.
- **Shuffled red, kept:** E.S1 taught with labels shuffled (`random.Random(s + 6)`) must have mean held-out accuracy
  below the problem's chance + 0.15 on PD-P1 (chance = 1/classes); a problem where it does not is reported VOID.
- **Crashes:** attempt marker before computing; no rerun; a crashed seed is left out and named. If more than 5% of the
  seeds crash the read is VOID as a whole.
- **Reported without a bar:** per-problem mean d with a two-sided 95% interval; R's and E.S1's solved counts.

## 4. Sample size (P1)

Planning SD of d per problem, from the seeds already read (no fresh seed is spent on sizing):
- PD-P1 0.098, i.S1C0 0.164, i.S0C0 0.158: observed paired SD on the 24 T4 seeds (E.S1 was at 1.000 on every seed, so
  the paired SD equals R's SD there).
- i.S0C1, i.S1C1, aii: no paired data. R's SD on the 10 exposed seeds is 0.106, 0.181, 0.175; E.S1's spread there is
  unknown (it was at 1.000 on i.S0C1 in the T4 seeds). Planning value 0.25 for all three (inflated, because a candidate
  that is not at ceiling adds its own spread).
- Design assumption: true mean d = 0 (no credit taken for the +0.13 to +0.17 seen on the T4 seeds).
- Power: joint power 0.80 for "all six pass" needs each problem at 0.8^(1/6) = 0.964.
- One-sided alpha 0.05, t-based, planning SD 0.25, m 0.05: **n = 298 seeds -> 300 seeds.** (At m 0.075: 134; at m
  0.10: 76; with SD 0.164 at m 0.05: 130.)
- Cost (estimate): the T4 re-cut's 24 seeds took about 5 minutes at 3 processes with a similar amount of work per
  seed, so 300 seeds take about an hour, run as batches that each finish well inside the cloud's 2-hour limit.
- Achieved power is reported from the observed SDs; if an observed SD exceeds its planning value, the result says so.
- **Seeds: a fresh block of 300 fixture seeds on the board** (asked of the coordinator; not 48292-48301, not any read
  block).

## 5. Width ladder for S1's growing step (must pass before any live use; does not block this read)

Owed and pre-registered here, run after the primary read, on the same seed block's first 24 seeds (proposed).
- Rungs: 256, 2,048 and 16,384 lines (fixture pools: 1, 8, 64 pools of 256, as in the contest runner).
- Cell (retention): teach E.S1 on half the fixture items (task A) until test accuracy on A reaches 0.90 or 60 epochs;
  then teach the other half (task B, same labels, other items) for 5 epochs; read A again. Drop = A before minus A after.
- Bar: at every rung, mean drop is no larger than at 256 lines plus 0.05 (one-sided 95% bound). R is run beside it.
- Reported: the own-target drive change per lesson against the median winning margin, per rung.
- Scale rule: if S1 fails a rung, S1 is not adoptable for live use at or above that width, and a new scale option
  needs its own text. (The rung sizes, the 5-epoch interference length and the bar are for C and D to rule.)

## 6. What this read can and cannot say

- Pass: "E.S1 shows no loss larger than 0.05 held-out accuracy against today's reader on PD-P1 and the five Part D
  problems, on fixture pools." Not: better; not: live; not: at scale beyond the ladder.
- Fail on a problem: that problem is named as a loss bound, and the row returns to C and D.
- Nothing is deleted on any outcome without P8's own rules (a VOID is not a null).

## 7. Open for C and D

1. E.S1 only (section 2).
2. Margin 0.05 and the resulting 300 seeds.
3. Planning SD 0.25 for the three problems without paired data.
4. The shuffled red's chance + 0.15 rule and the 5% crash limit.
5. The ladder's rungs, interference length and bar, and that it runs after the primary read.
