# T131 readout-encoding row: confirmatory primary, result of the one reading (2026-12-05)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Fixture pools and fixture seeds. Nothing is
adopted by this note, and any live use of a new readout encoding is Luan's own yes. Wording beyond the pre-written claim is
the reviewers' signed sentence below.

- Text: T131-CONFIRMATORY-PREREG-DRAFT-1205.md frozen at b34a8360 (file sha256 9113be52...). Dated pre-data lines in
  CONTEST-ERRATA-1205.md (balance check, the look and its rule, fixes at c5b1a25e).
- Look on the 34 exposed seeds (table at 759f28e5, t131-look/look_table.json): shuffled E.S1 and R SOUND on all 16
  intervals, confirmed by C and D. By the written rule the block ran as frozen.
- Seeds 48753-49072 (SEEDS.md line 100), one process each, 3 at a time, all 320 exit 0, about 13 minutes. No crash
  (320 attempt markers, 320 results). The read ran once, after every seed process had exited.
- Runner hash in all 320 files: 124b03a6c0a9184be497acdb9413d3484b7f114efe96b4a5a934a371cc87420f = the pin
  (CONF-RUNNER-PIN). Reader hash: 2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373 = the pin.
- No presentation was refused. Files: t131-conf/conf_seed_<seed>.json and t131-conf/conf_reading.json.

## Reviewers' signed reading (C and D, 2026-12-05; this is the wording that stands)

> On 320 pre-registered seeds (48753-49072, one read), the event-code reader E.S1 shows no loss larger than 0.05
> against the incumbent reader R on all eight problems, taught-item accuracy for five and held-out accuracy for three;
> every one-sided 95% lower bound is at least +0.13. Fixture pools of 256 lines only. This is a no-loss read, not a
> benefit claim. R solved c1d on 0 of 320 seeds, so the c1d comparison is against a reader that fails it. On the four
> i.* problems E.S1 is at ceiling on every seed, so those four legs could only show a loss. No live use and no width
> above 256 is licensed.

Where the read had teeth (reviewer C's counts, re-counted from the 320 seed files): E.S1 is below 1.000 on c1d on
240 seeds, aii 54, ac1d 18, PD-P1 4 (none on the four i.* problems). E.S1 is below R on 3 seeds on PD-P1, 3 on c1d
and 2 on ac1d (none elsewhere).

## The reading, by the frozen rule

**The pre-written claim holds: "no loss larger than 0.05 on taught-item accuracy for five problems and on held-out
accuracy for three, on fixture pools."** All eight problems pass (one-sided 95% lower bound of mean d above -0.05);
no problem is VOID; the read is not VOID (0 crashed of 320).

d = E.S1 accuracy minus R accuracy, per seed, 320 seeds; t intervals with 319 degrees of freedom.

| problem | kind | mean d | SD of d | one-sided 95% lower bound | two-sided 95% interval | no loss | shuffled E.S1 / chance | R solved | E.S1 solved | E.S1 at 1.000 on every seed |
|---|---|---|---|---|---|---|---|---|---|---|
| PD-P1 | held-out | +0.146 | 0.135 | +0.133 | [+0.131, +0.160] | yes | 0.330 / 0.333 | 158 | 319 | no |
| c1d | held-out | +0.301 | 0.143 | +0.288 | [+0.285, +0.317] | yes | 0.487 / 0.500 | 0 | 80 | no |
| ac1d | held-out | +0.219 | 0.147 | +0.205 | [+0.203, +0.235] | yes | 0.493 / 0.500 | 40 | 302 | no |
| i.S0C0 | taught-item | +0.178 | 0.181 | +0.161 | [+0.158, +0.198] | yes | 0.489 / 0.500 | 122 | 320 | yes |
| i.S0C1 | taught-item | +0.336 | 0.151 | +0.322 | [+0.320, +0.353] | yes | 0.505 / 0.500 | 19 | 320 | yes |
| i.S1C0 | taught-item | +0.212 | 0.181 | +0.195 | [+0.192, +0.232] | yes | 0.508 / 0.500 | 91 | 320 | yes |
| i.S1C1 | taught-item | +0.362 | 0.133 | +0.350 | [+0.347, +0.377] | yes | 0.513 / 0.500 | 6 | 320 | yes |
| aii | taught-item | +0.370 | 0.187 | +0.353 | [+0.350, +0.391] | yes | 0.497 / 0.500 | 26 | 266 | no |
- Achieved power at d = 0 (normal approximation, report-only): 0.999 to 1.000 on every problem. The observed SDs of d
  (0.133 to 0.187) are all below the 0.25 planning value.
- With E.S1 at 1.000 on every seed (i.S0C0, i.S0C1, i.S1C0, i.S1C1), d = 1 - R and the read has no teeth there, as the
  text said in advance. It has teeth on PD-P1, c1d, ac1d and aii, where E.S1 is below 1 on some seeds.

## What this result does not say

- **It is a no-loss read, not a benefit claim.** Every mean d is positive (+0.15 to +0.37) and every lower bound is
  well above zero, but "better than today's reader" and "solves where R does not" need their own sized text; this
  result makes neither claim.
- It is on fixture pools and fixture seeds, at 256 lines, not the live brain.
- **It does not license live use.** The width ladder (the P4b never-forget check for S1, section 5 of the text) has
  not run; it needs its dated sizing line from these SDs and its own board block. Until it passes, no claim reaches any
  width above 256, and S1's growing step stays an open forgetting risk.
- Taught-item accuracy on five problems is accuracy on items that were taught, not generalisation; only PD-P1, c1d
  and ac1d read items never taught.
- Nothing is deleted on any outcome without P8's rules.

## The shuffled controls (report)

- In this block, E.S1's shuffled control read at chance on every problem (PD-P1 0.330 against 0.333; the others 0.487
  to 0.513 against 0.500).
- In the look on the 34 exposed seeds (reviewer D's wording, both reviewers): "PD-P1 shuffled reads below chance for
  both arms (E.S1 -0.10, interval excludes chance; cause not found); the PD-P1 control shows no route around the
  labels, but it is not a calibrated null." D checked that an exact enumeration of the 4-per-class permutation with a
  plurality learner gives exactly 1/3, so a fixed-count effect does not explain it; the cause is in the learners
  (online order, or words shared across class texts). **Owed: a report-only diagnostic of that cause.** (The block's
  0.330 does not show the same gap; whether the look's gap was spread over 34 seeds or something in those seeds is part
  of the owed diagnostic.)
