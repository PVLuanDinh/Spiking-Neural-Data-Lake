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
