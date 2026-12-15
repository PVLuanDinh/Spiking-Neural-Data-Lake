# T131 width ladder: dated sizing line, DRAFT d0 (2026-12-05), not frozen

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. This is the "dated pre-data line" that
section 5 of T131-CONFIRMATORY-PREREG-DRAFT-1205.md (frozen at b34a8360) requires before the ladder runs. No fresh seed
has been read. Reviewers C and D expect different things, so each point below states both readings and the settlement
this draft proposes. They rule on the draft. Any live use of the event code stays Luan's own yes.

## 1. Rungs

- D: 256 (re-run as the paired anchor), 1,024 and 2,560 (the P8 10x size).
- C: measure R's cost at 16,384 first, and run 131,072 only if the cost fits.
- Frozen text: 256, 2,048 and 16,384 as the minimum, and 131,072 if the runner reaches it.
- **Settlement: 256, 2,048 and 16,384, as frozen.** 16,384 is 64 times 256, so it already covers D's 10x size, and
  dropping a frozen rung would need an amendment. 256 is re-run on the ladder's own seeds as the paired anchor (D).
- **131,072 does not run (C's cost test, measured).** On smoke seed 7300 (not exposed, not in any block), with 1,200
  presentations plus reads at 16,384, R took 41 s and E.S1 11 s. Scaled to the full cell (about 25,000 presentations
  plus reads), one seed costs about 7.3 minutes for R and 1.9 for E.S1 at 16,384, and about 10.5 minutes over all
  three rungs. 131,072 is about 8 times wider, which puts R near an hour per seed and about 60 hours or more for one
  block at 3 processes. By the frozen text, the claim then binds to 16,384.
- Features are cheap: 64 pools by 400 texts takes 9 s.

## 2. The cell: task data, which the frozen text leaves open

The frozen text says "split the fixture items into task A and task B (same labels, other items)". As built, this
draft defines that split as follows (`ladder_data` in instruments/readout_contest.py):

- Task A is the 400 pool items 0-199 and task B is items 200-399. Both use labels A/B.
- In front of the pool lines sit two planted blocks of n/8 lines each.
  - Block 1 carries the label for A items (0.8 / 0.2, as in the gate data) and is noise (0.5) for B items.
  - Block 2 is the reverse.
  - The pool lines are shared, so teaching B moves lines that A reads. Plain "other items with the same planted lines"
    would only re-teach A and could show no forgetting by construction.
- Teach A for 60 epochs, then read A on its taught items. The never-forget question (P4b) is about what was taught.
- Teach B, then read A after 5, 25 and 60 epochs of B. Drop = A before minus A after.
  - B is taught in nested steps on one learner. A red test (tests/test_event_code.py) shows this is bit-identical to
    deep copies taught each length from the same state. It saves a third of B's cost.
  - B's own accuracy is reported, because a reader that never learns B is not interfered with.
- C's ratio inputs are recorded per rung: the own-target drive change per lesson on the last A epoch, and the median
  winning margin on A's items.
- **Floor risk, named in advance.** A reader near chance on A has nothing to lose, so its drop sits near zero and the
  bar then compares E.S1 against a reader with no room to fall. On the smoke seed after 3 epochs, R read A at 0.585
  and E.S1 at 0.93-0.96. **Rule: if R's mean A-before at any rung in the pilot is below 0.70, this text returns to C
  and D before any block is asked.** The bar stays the raw drop as frozen.

## 3. Sizing basis

- D: per-bar power 0.9 at the largest primary SD, 0.187 times 1.25 = 0.234, giving about 190 seeds in one block of 192
  reused across rungs.
- C: the primary's SDs measure accuracy differences, not drop differences, so plan on 0.25 unless a pilot measures it.
  Nine bars (3 rungs by 3 B lengths) at joint power 0.80 need about 330 seeds, in one block reused across rungs.
- **Settlement: C's rule, because it is the primary's own rule** (section 4: joint power 0.80 over every bar,
  t-based, one-sided alpha 0.05, margin 0.05, true difference 0).
  - Planning SD = the larger of 0.25 and 1.25 times the largest pilot SD over the nine bars.
  - Per-bar power 0.8^(1/9) = 0.976. Computed n (t-based):

| planning SD | D's rule (per bar 0.9) | this draft (joint 0.80, 9 bars) |
|---|---|---|
| 0.234 | 189 | 288 |
| 0.25 | 216 | 329 |
| 0.30 | 310 | 473 |

- At SD 0.25 the block is **330 seeds**, about 19 hours at 3 processes. Each run is one seed per process, so no command
  nears the 2-hour limit.
- **Cap: if the pilot puts n above 480, the text returns to C and D** rather than growing the block.
- One block, reused across all rungs and both readers, read paired. One read after every seed has exited. Attempt
  markers as in the primary; a crash is VOID, and the read is VOID if more than 5% of seeds crash.

## 4. The trend rules: what they can decide (please confirm this reading)

Under the frozen claim binding ("bound to the largest rung passed; any wider live use needs its own rung"):

- Rule 1 (D) failing removes widths above the top rung, which the binding already removes.
- Rule 2 (C) failing removes widths above the largest rung passed, which is again the binding.
- So neither rule changes the decision at or below 16,384. **This draft sizes no seeds for them.** Both are read once
  with their pre-written statistics and reported.
- Rule 1 has very little power at this size. The per-seed slope over log2 widths 8, 11 and 14 has SD of about
  s / sqrt(18), which is 0.059 at s = 0.25 if the rungs were independent. An upper bound of 0.05 / 12 per doubling at
  power 0.9 would then need about 1,700 seeds.
- So a rule 1 pass at 330 seeds is unlikely, and in any case it could not license extrapolation. If C and D meant a
  trend pass to license widths above the top rung, that needs its own text, more rungs or about 1,700 seeds.

## 5. Dev pilot (both reviewers asked for one; it runs only on their ruling)

- Seeds: the 34 exposed seeds, 48282-48291 and 48689-48712, all already spent. No fresh seed is read. The runner
  refuses any other seed (red test).
- Cell: all three rungs and both readers, the full schedule (A 60 epochs, B 5/25/60). About 2 hours at 3 processes,
  in two waves.
- Reports, for planning only (no bar is judged on exposed seeds):
  - the SD of d = (E.S1 drop minus R drop) per bar;
  - the SD of the per-seed slope;
  - mean drops, R's and E.S1's A-before, and B accuracy;
  - seconds per cell.
- Commands: `python -m snn_data_lake.instruments.readout_contest ladderpilot OUTDIR SEED` per seed, then
  `ladderpilotread OUTDIR`.
- After the pilot, the dated line writes the planning SD and n into section 5. Then the coordinator claims the
  block, the runner's `ladder` mode is built with its own pin and goes to build review, and then the seeds run with
  one read.

## 6. Unchanged

- The bar per rung and length: the one-sided 95% upper bound of mean (E.S1 drop minus R drop) is at most 0.05.
- The claim binds to the largest rung passed.
- No live use until the ladder passes and Luan says yes.
- The runner hash moves with the pilot modes (the CONF-RUNNER-PIN rows keep their own hash in all 320 files).

## 7. Dated pre-data conditions (2026-12-05 21:00Z, reviewers C and D; written before the pilot runs)

C and D confirmed d0 as drafted, including both trend rules as report-only. Any extrapolation above the top rung
needs its own text, and any wider live width needs its own rung (C). Their conditions:

1. **(C) B must be learned.** A cell (rung, length) counts only if E.S1's B accuracy at that length is at least R's
   minus 0.05. Otherwise the cell reads "NOT READ (B not learned)" and that rung does not pass.
2. **(D) Teeth rule, beside the floor rule.** Each planted block is n/8 lines, which is 2,048 lines per task at
   16,384, disjoint between tasks. So wide rungs may show near-zero drops for both readers by construction.
   - In the pilot: if R's mean drop at B60 is below 0.05 at a rung, that rung has no teeth. The text then returns to
     C and D (a smaller planted block, or a k that does not grow with n) before any sizing.
   - In the block result: a passed rung where R's mean drop at B60 is below 0.05 is named "no teeth".
   - If the floor rule (section 2) or the teeth rule fires in the pilot, the pilot table goes to C and D and work
     stops there.
3. **(C) Running in pieces.**
   - One seed per process, with an attempt marker written before anything is computed.
   - A driver skips seeds that have exited, so each piece stays under 2 hours (cloud background commands are killed
     at 2 hours).
   - A seed cut off by the piece limit, or by the container, is re-run from the start, and its partial output is
     discarded. The cut-off is recorded beside the seed.
   - The 5% crash rule counts only real faults (a Python exception inside the seed), not cut-offs.
4. **(D) Pilot rows** record the reader sha256 beside REFUSED, and are written with mode "x" (no overwrite). Built
   in this commit; the pilot read also prints the floor, teeth and B-learned inputs per rung.

## 8. Amendment 1 to section 5 of the frozen text (2026-12-05 ~21:30Z), DRAFT for C and D to sign before the E.S1-only pilot

**Disclosure.** This amendment was written after 3 exposed seeds (48282-48284) showed E.S1's drops on the plain cell
(up to 0.08). The 0.05 margin is the already-frozen one, and it is kept. The change of comparator follows R's floor:
R near chance on planted data was already known from the contest's T3 (R 0.50), and the pilot confirmed it at every
rung (R's A-before 0.52 to 0.605).

**Dated line on the cut pilot.** The first pilot was cut at 3 of 34 seeds. The floor rule had fired on those three by
a margin the other 31 could not plausibly close. This keeps to the rule's purpose (return to C and D before sizing),
not to its letter (a 34-seed mean). The 3 rows are kept in t131-ladder-pilot/. Those rows have no conflict twin.

Section 5's bar and cell are replaced as follows. Rungs, A for 60 epochs, B for 5 / 25 / 60 epochs in nested steps,
reading A on taught items, and the claim binding are unchanged.

1. **Teeth control, at every rung on the same seeds.** A planted-conflict twin (`conflict=True` in `ladder_data`):
   - Task B re-uses block 1, the same planted lines as A, with the label mapping reversed. Block 2 is noise. The B
     items and pool lines are as in the plain cell.
   - A reader that learns B must therefore lose A.
   - Teeth hold at a rung only if E.S1's mean drop on the twin at B60 is at least 0.30 (D) AND its one-sided 95% lower
     bound is above 0.05 (C).
   - Otherwise the rung reads "NOT READ (no teeth: the instrument cannot see forgetting)", and it is never a pass.
2. **B learned, absolute.** A cell counts only if E.S1's B accuracy in that cell is at least 0.90. Otherwise it reads
   "NOT READ (B not learned)", and the rung does not pass. **See flag F1 before signing.**
3. **Bar.** For each rung and length, the one-sided 95% upper bound of E.S1's mean drop on the plain cell must be at
   most 0.05: 9 bars, joint power 0.80, as in section 3. Reported beside each bar: the number of seeds with any drop
   above 0, and the per-item losses (A items right before B and wrong after it).
4. **R is report only.** It runs on the first 24 seeds of the block (C's form, chosen over D's every fourth seed
   because it is cheaper and fixed by position alone). It is labelled "near chance on this data; not a comparator".
5. **Sizing.** A pilot with E.S1 on the plain cell and the conflict twin on all 34 exposed seeds. The 3 seeds already
   run are re-run, because they have no twin rows. Then n by section 3's rule: planning SD = max(0.25, 1.25 x the
   largest pilot SD over the 9 bars), cap 480. The pilot also reports the teeth inputs per rung.
   - Cost measured on smoke seed 7300: about 5 s per seed at 256 and 40 s at 2,048. With 16,384 under 3-way load,
     about 7.5 minutes per seed.
   - So the pilot takes about 85 minutes, run as two pieces of 17 seeds. A 330-seed block would take about 14 hours,
     plus about 6 hours for R on 24 seeds.
6. **Scale.** The claim binds to 16,384. Millions of units need their own rung. Nothing here licenses live use, and
   the first live use of E.S1 stays Luan's own yes.
7. The run-in-pieces rule (section 7, item 3) stands.

**Flags for C and D (from the smoke seed 7300, not an exposed seed, full schedule at 256 and 2,048):**

- **F1: rule 2 as written would fail every rung at B5.** After 5 epochs of B, E.S1's B accuracy is 0.50 to 0.54 on the
  plain cell and 0.16 to 0.17 on the twin. After 25 epochs it is 0.93 to 1.00 on the plain cell. Five epochs is the
  short interference length, so B is not yet learned there by design. Proposed: apply rule 2 at B60, so that if
  E.S1's plain-cell B accuracy at B60 is below 0.90, the rung is NOT READ. B accuracy at B5 and B25 is reported, and
  the B5 and B25 bars are read as interference lengths, not as "B learned" cells. If C and D keep rule 2 per cell,
  the B5 bars can never count and no rung can pass.
- F2: the twin has strong teeth on the smoke seed. Its drop at B60 is 0.905 at 256 and 0.955 at 2,048 (185 and 191 of
  200 items lost). At B25 the twin's B accuracy is only about 0.20 and A still reads near before, so the twin forgets
  late. Teeth are judged at B60 only, as written.
- F3: on the plain cell, E.S1's A accuracy rises during B on the smoke seed (drops of -0.045 to -0.07), so many bars
  may sit below zero. That is allowed by a one-sided upper-bound bar.

**F1 DECIDED (C and D, 2026-12-05 21:28Z, two rounds, form Y). This supersedes items 2, 3 and 5 above where they
differ. Amendment 1 is SIGNED with this text.**

- **Bars: B60 only, one per rung, so 3 bars.** A rung's bar counts only if both hold:
  - E.S1's plain-cell B accuracy at B60 is at least 0.90;
  - the twin's teeth hold at B60 (mean drop at least 0.30 and one-sided 95% lower bound above 0.05).
  Otherwise the rung is NOT READ. The bar itself: the one-sided 95% upper bound of E.S1's mean plain-cell drop at
  B60 is at most 0.05.
- **Report cells** (not judged):
  - the B5 and B25 drops; B25 is a named cell and states whether it would have qualified (B accuracy at least 0.90
    and twin teeth at B25), so a qualifying B25 is visible;
  - B accuracy at all three lengths;
  - the twin's drop and B accuracy at B5 and B25;
  - seeds with any drop above zero, and per-item losses.
  Negative drops are reported as they are, not clipped (F3).
- **Sizing:** joint power 0.80 over the 3 bars (per bar 0.8^(1/3) = 0.928), with the same planning-SD rule
  (max(0.25, 1.25 x the largest pilot SD over the 3 B60 cells)) and cap 480. This needs fewer seeds than 330:
  244 at SD 0.25, 350 at 0.30, 476 at 0.35.
- **Disclosure:** the change from 9 bars to 3 follows the schedule fact seen on smoke seed 7300 (a seed in no block,
  F1), not E.S1's drops.
- The rejected forms were C's form X (each length a bar wherever B is learned and the twin has teeth at that
  length) and "0.90 at B60 with 9 drop bars" (B5 and B25 have no demonstrated teeth).
- The pilot runs on this commit with no further sign-off. C and D get the sha and the pilot table, then n and the
  block size.

## 9. Dated sizing line (2026-12-05 ~22:50Z, after the E.S1-only pilot; no fresh seed read)

The pilot ran on all 34 exposed seeds (48282-48291, 48689-48712), E.S1 on the plain cell and on the conflict twin, at
256, 2,048 and 16,384, under the commit with amendment 1 signed (c0c3b583). It ran as two pieces of 17, with 0
crashes and 0 refused presentations. Runner sha256 6681a9af... and reader 2e123eeb... are in every row. Rows:
t131-ladder-pilot2/; read: t131-ladder-pilot2/pilot_read.json. Planning numbers only; no bar is judged.

| rung | plain drop B60: mean / SD | seeds with any drop / items lost (B60) | min plain B acc at B60 | twin drop B60: mean / lower bound | teeth |
|---|---|---|---|---|---|
| 256 | +0.017 / 0.034 | 23 / 167 | 0.97 | 0.946 / 0.933 | hold |
| 2,048 | +0.001 / 0.011 | 6 / 17 | 0.985 | 0.969 / 0.955 | hold |
| 16,384 | +0.002 / 0.013 | 3 / 20 | 0.995 | 0.971 / 0.955 | hold |

- Report cells:
  - B5 and B25 plain drops are -0.008 to -0.001 at every rung (A improves during B).
  - Plain B accuracy at B5 is 0.47-0.56 at its minimum; at B25 it is 0.92 / 0.98 / 0.995.
  - The twin's mean drop at B25 is 0.082 / 0.039 / 0.030, far below 0.30, so **no B25 cell would have qualified**:
    the twin forgets only between B25 and B60.
  - The largest single plain drop at B60 is 0.12 at 256, 0.055 at 2,048 and 0.07 at 16,384.
- Floor and teeth checks: the floor rule no longer applies, because R is report-only (amendment 1). Teeth hold at
  every rung with a wide margin. B was learned at every rung at B60.
- **Planning SD = max(0.25, 1.25 x 0.034) = 0.25.** The measured SDs are far below the floor value, so the 0.25 floor
  decides.
- **n = 244 seeds** (joint power 0.80 over the 3 B60 bars, per bar 0.928, one-sided alpha 0.05, margin 0.05, true
  drop 0, t-based). This is under the 480 cap and fewer than the 330 of d0.
- **Block: 244 fresh seeds, to be claimed on the board by the coordinator.** R runs report-only on the block's first
  24 seeds.
- Cost: E.S1 plain plus twin takes about 6.6 minutes of wall time per seed at 3 processes, so about 9 hours for 244
  seeds. R on 24 seeds adds about 1.5 hours. It runs in pieces under 2 hours (section 7, item 3).
- Before any block seed: a runner `ladder` mode is built (attempt markers, the driver that skips exited seeds,
  NOT READ rules, B25 named cell, R subsample) with its own pin line, and it goes to build review by C and D.

## 10. C and D's confirmation of n, and the build (2026-12-05 ~23:00Z)

C and D confirmed n = 244 (both checked it by hand). The 0.25 SD floor stays: it was pre-written, and lowering it now
would be a post-data cut. The result text must carry two sentences:

- (C) A pass means "no loss beyond 0.05", never "never forgets". In the pilot at 256, 23 of 34 seeds lost at least one
  item (167 items, largest single drop 0.12). Per-item losses stand beside the bar.
- (D) At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on the teeth
  rule and the B-learned rule.

Both sentences are written into the reader (`LADDER_MUST_CARRY`) and come out in every reading.

Build choices for review:

1. B learned at the rung means E.S1's MEAN plain B accuracy at B60 over the block's seeds is at least 0.90; the
   minimum is reported beside it. Per seed would be the other form; the text says "B accuracy at that cell".
2. The claim binds to the largest rung with every rung up to it passed. A NOT READ or FAIL at 256 or 2,048 stops the
   claim there, even if a wider rung passes.
3. Teeth and the bar use t intervals (`_t_quantile`, df = seeds read minus 1).
4. Attempts: a Python fault writes `.crash`, and the seed counts against the 5% rule (more than 12 of 244 voids the
   read). A cut-off leaves only `.attempt`; the next attempt appends a line to `.cutoffs` and re-runs from the start.
   A finished or crashed seed refuses a re-run.
5. Driver `ladderdrive OUTDIR SECONDS PROCS`: skips finished and crashed seeds, starts no seed in the last 20 minutes,
   and kills any still running at SECONDS (a cut-off). Run with SECONDS = 6600 (about 110 minutes) and PROCS = 3.
   **The driver is not exercised end to end in the tests** (its children read the errata's seed line, which does not
   exist yet); its per-seed entry `ladder_one` is tested.
6. R runs on the block's first 24 seeds by position (`with_r` in each row), and is labelled "near chance on this data;
   not a comparator".
7. `ladderread` refuses until every seed has finished or crashed, and writes its reading with mode "x" (one read).
