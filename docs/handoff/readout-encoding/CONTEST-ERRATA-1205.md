# T131 readout-encoding contest: errata to the frozen text (pre-data)

Frozen text: CONTEST-TEXT-DRAFT-1205.md at 91bf5b8b. That file is not edited. Both errata are dated 2026-12-05 and
written before any contest seed (48282-48291) was read; reviewers C and D confirm this file's commit before seed 48282 runs.
Draft branch claude/project-thread-6ycc2d (PR 46), UNCERTIFIED, not to merge.

## E1. Runner path

The text names the runner `docs/handoff/readout-encoding/contest_runs.py`. A .py file under docs/ raises the P4c ratchet
(docs 17 > baseline 16), so the runner is `src/snn_data_lake/instruments/readout_contest.py`, a registered instrument.
Its outputs (JSON) still go in the docs folder. Nothing about the contest changes. The result names this erratum.

## E2. T7 (b): the planted red is read on the drive, not on the answer

Why. The frozen planted red ("the same arm with the deposit's sign flipped must lose at least one" answer in the last
taught epoch) is dead by construction. The flipped arm is taught from scratch for 60 epochs, learns the reversed answer,
is right on nothing in its last epoch, and so loses nothing (0 held of 0 right). Every seed would be VOID for T7 and no
arm could be adopted. Reviewer C found it on synthetic masks (rng 8900-8902, no pool), dead in all four arms; reviewer D
agrees, and adds that the real-arm half of the old bar could never fail either. No contest seed was read to find it.

T7 (b) as it is now read, replacing the frozen (b) line; (a), (c), the cap, the widths (256 and 2,048) and the data are
unchanged:

- Measured, on every presentation of the last taught epoch: the learner's drive on the presented item's OWN target
  label, read just before the presentation's deposit and again right after it. The change is after minus before.
- Bar (the arm): the change is above zero on every such presentation, at both widths. One presentation at or below
  zero fails T7 (b) for that arm on that seed.
- Planted red: the same arm with the deposit's sign flipped, taught the same way. Its change must be below zero on
  every such presentation, at both widths. A seed where any arm's flipped run has one presentation at or above zero is
  VOID for T7.
- Every presentation is judged, not the mean (both reviewers; no mean fallback).
- A zero-spike presentation that arm E refuses is left out of the count (it has no deposit). Refused presentations are
  counted per arm and width in each seed file, report-only.
- Reported without a bar: answers that were right before their own deposit and wrong right after it ("lost answers"),
  for the real and the flipped run.
- The seed file records, for the real and the flipped run at each width, the smallest and the largest per-presentation
  change as well as the mean, so the every-presentation claim can be read from the file.

Not an erratum, a build fault fixed to match the frozen text: "a seed that is VOID for T3 through the ceiling is VOID
for T7 as well" now holds at any width, 1,024 included (the first build looked at 256 and 2,048 only).

## Runner changes from the build review (no change to the frozen text)

- T0 gates every arm: if the incumbent's byte-identical check or its planted red fails on any seed, no arm reads
  adoptable.
- Every VOID raised by T3, T4 or T7 is printed with its seed, arm, width (or cell) and reason.
- Each seed file carries the runner's sha256; the read refuses seed files written by different runner versions.

## Pinned before the first seed

- Runner `src/snn_data_lake/instruments/readout_contest.py`: sha256 (LF line endings)
  c97e1aafb1d74bdb7598c5881927702cff4ad79c2ba1821e62d1080cbfe45ad3
- Reader `src/snn_data_lake/readout/event_code.py`: sha256
  2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373

## Pinned before the first T4 re-cut seed (text frozen at 30861380)

The runner gained a `t4` mode after the contest was read; the contest's own functions are unchanged (the diff adds
lines only, apart from one docstring line), and the ten contest seed files keep the hash they were written under.

- Runner `src/snn_data_lake/instruments/readout_contest.py` with the t4 mode: sha256 (LF line endings)
  bdc142a2312aed2668161a3ca881c37bdb19eb670d2601193914baaad02ed198
- Reader `src/snn_data_lake/readout/event_code.py`: unchanged,
  2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373

## T4 re-cut: one fold before any seed (2026-12-05, reviewers C and D; no T4 seed read)

- E3 (dated, reviewer D): the T4 text's "under 10 counted cells, T4 is VOID" is read on LIVE cells, counted and not VOID.
  As first built, 11 counted with 2 VOID passed on 9 judged cells; the text's intent is at least 10 judged cells.
- Crashes (reviewer C's condition for the run): each seed writes an attempt marker before computing; a rerun over a
  marker is refused; the read counts a marker without a result as a VOID seed with cause "crashed", toward the limit of 2.
  Said plainly: a crashed seed counts toward the limit of 2 VOID seeds, so a box restart during the run can void T4 as a
  whole. The seeds run 3 at a time (each takes a few minutes), well inside the cloud's 2-hour background limit.
- The read compares the seed files' runner hash with the pin line below, not only with each other.
- The frozen text's title line still says "draft r1, NOT frozen"; it is not edited. The freeze is commit 30861380, the
  file's sha256 (LF) 8bf2493a420f012ca953f57500b0a39c1c79a35b936de150e2ff30d4b0fb4a84. The result note says so.
- This supersedes the runner pin bdc142a2... above. The read takes the last pin line.

- Dated before the run (2026-12-05, reviewer C, low): the report cells' t interval uses 23 degrees of freedom as
  built, even if crashed seeds shrink the sample; it should use n - 1. The pinned runner is not edited mid-run. If any
  seed crashes, the result note reports each interval both ways (23 and n - 1 degrees of freedom); if none crashes the
  point is moot.
- The read runs only after every seed process has exited; a seed still running would be counted as crashed.

T4-RUNNER-PIN: d6db51361649e4233e7e55747d44ff748f98d2a8a54b42ee5036d7bc0e07c253

## Confirmatory primary: runner pin (T131-CONFIRMATORY-PREREG-DRAFT-1205.md)

The runner gained `conf`, `confread` and `confsmoke` modes after the T4 re-cut was read; the contest and t4 modes'
functions are unchanged. The T4 pin above (d6db5136...) was the runner the T4 seeds were written under; the current
file no longer has that hash, so `t4read` on those files now refuses by design (the T4 read is done).

CONF-RUNNER-PIN: 124b03a6c0a9184be497acdb9413d3484b7f114efe96b4a5a934a371cc87420f

## Confirmatory primary: the shuffled controls, dated pre-data lines (2026-12-05, before any seed of 48753-49072)

Freeze b34a8360 and runner e8e5a92e stay byte-identical. Nothing in 48753-49072 is read before the look's outcome below
is recorded here. Only the control may ever be amended, never the E.S1-versus-R bar.

**Balance check (recorded).** On all eight problems the best constant answer on the scored split scores exactly
1 / labels on every one of the 35 exposed seeds checked (7300, 48282-48291, 48689-48712): PD-P1 1/3 by construction;
c1d and ac1d (48 reads), i.S0C0, i.S0C1, i.S1C0, i.S1C1 (32), aii (16) 0.500. Empirical, not proven from the generator.

**What the shuffle permutes (code read).** `conf_part_d` takes the probe labels of the whole teaching stream (for c1d,
30 epochs x 32 teach items) and permutes that list with `random.Random(seed + 6)`. It breaks the pairing of each
presentation with its label; each label's total count is kept; item order (`Random(seed)`), the pool walk, the features
and the read split (`Random("g2.<family>-split:<seed>")`) are untouched. PD-P1's shuffle permutes the class list of its
training draws the same way. No path above chance in expectation was found: a constant or biased answer scores chance
on a balanced split. One seed can read high by spread: c1d's 48 reads are 4 passes over 12 items, and each repeat is
answered alike (0.667 = 8 of 12; probability 0.19 if the 12 were fair coins, 0.31 if only the 4 (p, q) pairs count).

**Losing positions (recorded).** Run as frozen with no look. The best-constant erratum (its premise was wrong: c1d
scores 48 reads on a balanced split, so best constant = 1 / labels).

**The look (pre-data, reviewer D's form).**
- Seeds: the 34 exposed seeds 48282-48291 and 48689-48712. Frozen runner, called from a separate script
  (t131-look/look_shuffled_controls.py.txt, kept as text so no new module enters the tree); the script asserts the
  runner's pinned hash and edits nothing. The frozen `conf_seed` runs only shuffled E.S1, but its own functions
  `pd_p1_acc` and `conf_part_d` take any arm, so shuffled R needs no runner change.
- Arms: shuffled E.S1 and shuffled R, all eight problems. Report-only.
- Per problem and arm: mean shuffled accuracy over the 34 seeds, a two-sided 95% t interval, and chance (1 / labels).
  **Effective n for the interval = 34 seeds.** Reads within a seed are not treated as independent (c1d's 48 reads are
  about 12 effective, since 4 passes repeat 12 items); the interval uses the spread of per-seed means across seeds,
  which already carries that within-seed dependence.
- **CONTROL BROKEN** if, on any problem and for either arm, the mean is at least chance + 0.15, or the interval's lower
  bound is above chance + 0.05: the run holds; the cause is looked for in code (first what the shuffle permutes, and
  whether held reads share surface features with taught items); the control is amended by a dated pre-data line and
  checked again on the same 34 seeds.
- **Otherwise** (no BROKEN clause met), per problem and arm: **SOUND** when the mean is below chance + 0.05, and
  **IN BETWEEN** when it is at or above chance + 0.05. (Dated fix, reviewer D: the first wording left a hole, for
  example a mean of chance + 0.04 with interval [chance + 0.02, chance + 0.06].) All problems and arms SOUND: run as
  frozen on 48753-49072. Any IN BETWEEN: run as frozen; the result note names the problem as "a route around the
  labels, size x" (x = mean minus chance). If the route appears for R too, it does not bias the paired difference. If
  for E.S1 only, that problem's no-loss is reported but not counted toward the claim.
- The rule reads 16 intervals (8 problems x 2 arms) with no multiplicity correction; the + 0.05 offset on the
  lower-bound clause keeps a false BROKEN rare (reviewer C).
- Each look row records the refused-presentation counts and the reader's sha256, as `conf_seed` does, so a refused
  deposit cannot make a control look like chance (reviewer D).
- **Reviewer C's simpler threshold, mapped:** "10-seed mean at least 0.60 on c1d or ac1d = broken" is chance + 0.10.
  Under the rule above a mean of 0.60 is IN BETWEEN by its point value, but with 34 seeds it is BROKEN through the
  lower-bound clause whenever the per-seed SD is below about 0.14 (lower bound = 0.60 - 2.03 x SD / sqrt 34 above 0.55).
  So the rule above calls broken everything C's threshold calls broken unless the seeds are very spread out, and also
  catches smaller shifts that are clearly above chance.
- Losing position (recorded): reviewer C's 10-seed "mean at least 0.60 on c1d or ac1d" line, absorbed by the
  lower-bound clause.

**Dated line with the result commit (2026-12-05, reviewers C and D; written after the one read, does not touch the
run or the no-loss read).** In the look, PD-P1's shuffled controls sat BELOW chance for both readers (E.S1 0.234,
interval [0.184, 0.284] under 0.333; R 0.289). D's wording: "PD-P1 shuffled reads below chance for both arms (E.S1
-0.10, interval excludes chance; cause not found); the PD-P1 control shows no route around the labels, but it is not a
calibrated null." A fixed-count effect does not explain it (D: exact enumeration with a plurality learner gives 1/3).
Its cause is owed as a report-only diagnostic. D notes that PD-P1's shuffled control read 0.330 in the block (chance 0.333), so the
look's below-chance reading did not repeat.

**Width ladder block runner (2026-12-05, built after C and D confirmed n = 244; awaiting their build review).** The
runner's ladder modes (`ladder`, `ladderdrive`, `ladderread`) read the block from a LADDER-SEEDS line ("first-last"),
which is written here only when the board passes the claimed line. Writing that line does not change the runner's
hash. No block seed runs before C and D confirm this pin.

LADDER-RUNNER-PIN: 037ea98ec611349285059d39d50d5b7600e1322e978d52729efb61b258e680e8

**Ladder block claimed (2026-12-05 22:59Z):** SEEDS.md line 103 = 49143-49386 (244 seeds, contiguous; E.S1 on all
244, R report-only on the first 24, 49143-49166), PENDING-REVIEW; board of 103 lines, sha256
ce8a1c100741da22e0c1422792c0a856c3bc55ea6bcb9d72eb3c4c055809b022. Read command after every seed has finished or crashed:
`python -m snn_data_lake.instruments.readout_contest ladderread OUTDIR`. No seed runs before C and D confirm the
LADDER-RUNNER-PIN build.

LADDER-SEEDS: 49143-49386

**Ladder build review folds (2026-12-05 23:00Z, reviewers C and D; written before any block seed).**
- Cut-offs: a second cut-off of the same seed is written as `.crash` and counts against the 5% rule (C).
- B learned = MEAN plain B accuracy at B60, with the minimum reported (both). Report only: the number of seeds with B
  accuracy below 0.90 at B60, and the B60 bar recomputed without those seeds (D).
- **A reading, stated so it is visible:** the claim binds to "the largest rung with every rung below it passed". This
  is stricter than the frozen wording ("bound to the largest rung passed"). A NOT READ or FAIL at a lower rung stops
  the claim there, even if a wider rung passes (D).
- The driver is accepted unexercised. Piece 1 is its exercise (C): after piece 1, check that the count of finished
  files, `.attempt` files and `.cutoffs` lines matches the driver's printout before piece 2 starts.
- **No-edit fallback (D):** the driver lives in the pinned file. If it faults, misbehaves or leaves seeds unscheduled,
  the remaining seeds run by hand through the tested per-seed entry (`ladder OUTDIR SEED`), with the pinned runner
  unchanged. The driver is never fixed mid-run.
- Each child's temporary home is removed when the child exits (C).

LADDER-RUNNER-PIN: a30e23fe2c75cbd3dc63c16e786c61db9550b0f7ccc6cba6881452bc3da82a52

**Tail row part B runner (2026-12-06, built while part A runs; awaiting C and D's build review).** Modes `tail`,
`taildrive`, `tailread`, `tailtime` in instruments/readout_contest.py. The piece driver and the per-seed attempt rules
are the ladder's (`ladder_one` / `ladder_drive` now take `kind`), so cut-offs, crashes, the second-cut-off rule and the
removal of child homes are unchanged. The reading is `tail_reading`: an exact Clopper-Pearson upper bound of the share
of seeds with plain B60 drop above 0.10, judged at 256, 2,048 and 16,384, with B-learned and teeth as in the ladder;
65,536 is report-only on the first 120 seeds. The candidate comes from a TAIL-CANDIDATE line written after part A; the
runner refuses anything but "E.S1" (a fix needs its own reader build). No part B seed runs before C and D confirm this
pin.

TAIL-SEEDS: 49568-49967
TAIL-RUNNER-PIN: 4de81a48fb472e541172285ea9e26245ffdc72fe165a8a80e60159cd400c29ba
