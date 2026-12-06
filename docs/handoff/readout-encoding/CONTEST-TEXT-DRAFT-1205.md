# Readout encoding dev contest: the text to be frozen (DRAFT c2, 2026-12-05, pre-data)

Status: DRAFT for confirmation by reviewers C and D. It becomes the frozen text at the commit sha they confirm, once
the seed ranges below are filled from the board. Until then nothing runs. Written from the reviewers' joint decision
(two rounds, sides swapped, relayed 17:49Z) and their merged rulings on draft c0 (relayed 17:56Z) and the design note beside it
(`READOUT-ENCODING-DESIGN-DRAFT-1205.md`). Where the two differ, this text governs the contest.

Row id: T131. Draft branch claude/project-thread-6ycc2d only (PR 46, UNCERTIFIED, not to merge). Fixture seeds only. The runner
never opens a lake and never builds a Brain. One attempt: a different bar, arm, parameter or seed afterwards is a new
dated text and counts as the attempt.

## 0. Plain statements (fixed now)

- At one tick per percept no spike timing is left. The event code at T_in = 1 is a linear readout of the fired mask
  with a reward-gated update on the active lines. The note's "same kernel" means one constant, c = exp(-1/8).
- This contest does not fix one-turn problems using no recurrence (PR 29 R1.17). It changes which lines the reader
  can see, not what the pool computes.
- Every neuron starts with a drive near 0.26 x the active count (weights start near 0.3, signed, never clipped;
  0.3 x c = 0.265), equal across neurons in expectation.
- Any fixed-scale term added to an event-code drive must restate its scale. The bias line is one such term
  (section 3). A grown-unit drive summed into the posed reader's drive would be another: reviewer D found no such sum
  on the posed reader in PR 30; if reviewer C supplies a code line, it is named here before the freeze.
- A pass licenses a pre-registered confirmatory reading and an ask to Luan. It changes no default, makes no claim about
  real problems, and nothing live uses the new code. Any live default, the first live use, and anything on the live
  brain or the real lake are Luan's own yes.

## 1. What is built for the contest

- One new module, `readout/event_code.py`: `EventCodeLearner(SpikingInteractionLearner)`, a SUBCLASS.
  `SpikingInteractionLearner`, `rank_code` and the live chat learner's checkpoint are not edited, byte for byte.
- A red for that: the base class's drives on a fixed fixture are equal to a digest recorded before the build, and a
  planted one-character change to the base class's kernel makes the red fire.
- A dated `dormancy_gate.EXEMPT` row for the module, naming this row, with expiry 2026-12-31. No caller outside the
  runner. Nothing toward main.
- The encoding name is not written into any carrier during the contest (no carrier is produced). After adoption it is
  recorded in the posed reader's carrier only and checked against the class at restore.
- The runner `docs/handoff/readout-encoding/contest_runs.py` and its outputs (JSON) in the same folder.
- Smoke run: one run on the already exposed seed 7300 to check that the code runs. It prints no accuracy and no
  drive; its only output is the exit status.

## 2. The event code

Input: a feature vector whose values are each exactly 0.0 or 1.0 (anything else is REFUSED by name). Line i is active
when its value is 1.0. F = the number of active lines. Silent lines emit nothing: no drive term, no eligibility, no
weight change. c = exp(-1/8) (spike at tick 0, t_post = 1, tau 8, the base class's PSP).

Sums are correctly rounded (`math.fsum`), so a drive does not depend on the order of its terms and is unchanged by
terms equal to 0.0. Fixed-point weights are decided before any build past fixture sizes; not here.

**Zero-spike percept (F = 0).** Plain event code refuses the read by name (`ZeroSpikePercept`). The bias arm answers
by its bias weights alone.

## 3. Scale options (declared before any run)

Reason on record: a term at a fixed scale, such as the bias line, learns F times slower than the lines beside it
under the raw rule.

| option | deposit on active line i | drive | own-item drive change per deposit | widening exact? | local under R5? |
|---|---|---|---|---|---|
| S1 raw | `w[i] += lr * d * c` | `fsum(w[i] * c)` | lr c^2 F (about 1.4 at F = 30, 11 at F = 236; today's reader: 0.2) | yes | yes: pre spike, post spike, reward |
| S2 step over active count | `w[i] += lr * d * c / F` | `fsum(w[i] * c)` | lr c^2 = 0.047 | yes (F is that percept's own count; no old drive is touched at widening) | to the neuron, not to the synapse: F is the neuron's total input spike count this percept |

With the bias line (arm Eb), weight b per neuron, spiking on every percept, never divided by F: drive
`fsum(lines) + b c`, bias deposit `lr d c` under both options. Under S1 the bias moves the drive F times less than
the lines do; under S2 they are on an equal footing.

Neither option is flat in width, said now: under S1 the step grows without limit with the active count; under S2 the
spread of starting drives grows with the square root of the active count while the step stays fixed, so S2 slows as
the pool widens. **The scale rule is read again at the next width before any use past fixture sizes.**

Dropped before the freeze (reviewers, 17:56Z): S3, drive over active count (`fsum(w[i] * c) / F` with S1's deposit).
Why: it is not exact under widening when a new line fires (F changes, so every old drive is divided by a new number),
so it could not pass T2; and without a fixed-scale term it gives S1's answers exactly.

## 4. Arms

- **R**: today's reader, `SpikingInteractionLearner(labels, n, seed=s)` (t_post = n, tau 8). The planted red for T1,
  T3, T5, T6.
- **A**: the rank code with tau = n/32, run ONLY at 256 as the identity check T0.
- **E.S1, E.S2**: event code under each scale option.
- **Eb.S1, Eb.S2**: event code plus the bias line under each scale option.
- **RIDGE** (not a candidate): a ridge fit on the fired mask, fixed strength 1.0, with an intercept that is not
  penalised, targets +1 / -1, fit on the train items. The ceiling reference for T3 and the report cell.
- **VOTE** (not a candidate, report-only): the vote of the planted block with its known polarity (count of active
  polarity-A lines minus active polarity-B lines; a tie counts as wrong). Printed beside RIDGE so a VOID can be told
  apart: planted data too weak, or the ceiling reader at fault.

Candidates C, D, G and V of the note are not run.

## 5. Fixture and seeds

PR 33's fixture unchanged (`docs/handoff/phase-b/widening/widening_runs.py` at cd4a1ec5: `pools`, `texts`, `feats`):
widths 256 / 1,024 / 2,048 as 1, 4, 8 concatenated pools, stand-ins for a wider pool, not grown ones; distinct texts
of 3-6 words from a 60-word vocabulary; each pool reset before each item. Teaching is `interact(x, label)`, item order
shuffled by the learner's own rng, 30 epochs unless a test says otherwise. Every candidate and R get the same
presentation budget in every test.

- Contest seeds: **48282-48291** (board SEEDS.md line 83, dev contest; board at 87 lines, sha256 f1bf0119...ed4032f9).
- Diagnostic seeds (note 9.2, not part of this contest): 48292-48301 (board SEEDS.md line 84).
- Smoke: 7300 (exposed).

## 6. Tests and bars

Bars hold on EVERY seed and EVERY width (256, 1,024, 2,048) unless a line says otherwise. "Candidate" means each of
the four E / Eb arms separately.

**One VOID rule for all tests.** A seed is VOID for a test only through that test's red or its ceiling, never through
a candidate's own result. A test is VOID when more than two of the ten seeds are VOID for it. An arm must pass on
every seed that is not VOID. VOID seeds are listed per test in the result.

**T0 identity (arm A, 256 only).** Drives and answers byte-identical to R on all items of T5's task, before and after
teaching. Red: a planted tau of 8.5 must differ.

**T1 relabelling (R3).** After teaching on T5's task, permute the pool lines (each item's features and each neuron's
line weights together; the bias weight is not a line) by `random.Random(s + 5)`; read 20 items. Bar: drives
byte-identical to the unpermuted read. Red: R must differ on at least 1 of the 20 items; a seed where R does not
differ is VOID for T1.

**T2 widening (R4).** Append k = 1, 4, 32, 256 lines with weight 0 to the taught learner of T5; read 20 old items with
the new lines all 0, all 1, and random 0/1 (`random.Random(s + 4)`). Bar: drives byte-identical to the unwidened
learner's. Red: R widened with t_post following n must differ in at least one case; a seed where it does not is VOID
for T2.

**T3 positive control (R1).** The GATE data: a planted block of k = n/8 lines at the LOWEST indices, in front of the
pool lines (32, 128, 256 lines). Two labels by `random.Random(s)`. Planted line j has polarity A for even j, B for odd
j, and fires with probability **0.8** on items of its polarity's label and **0.2** otherwise, drawn per item by
`random.Random(s + 2)`. 200 train items, 200 distinct test items.
- Ceiling: a (seed, width) where RIDGE scores below 0.90 on the test items makes that seed VOID for T3. VOTE's
  accuracy is printed beside it.
- Bar: candidate test accuracy >= 0.90 after 30 epochs.
- Red (i): R on the same data <= 0.65. A seed where R exceeds 0.65 is not outside today's window and is VOID for T3.
- Red (ii): the candidate with the planted block permuted across items (`random.Random(s + 3)`, train and test)
  <= 0.65.

**T4 regression.** Cells are (problem, seed) pairs, ten seeds each:
(a) G5's PD-P1 planted stream (`g5_readout_cells`: `PD_CLASS_TEXTS`, `PD_FILLERS`, `PD_PER_CLASS`, `PD_HELD`, pool
`pd_pool(seed, "reset")`), taught by label for 30 epochs, held-out accuracy; solved = at least 0.90.
(b) the Part D label arm RSTDP_D on c1d and on i.S0C1, through `g5_part_d_cells`' own `_path` walk and teaching loop
with only the learner swapped, `PD_EPOCHS` epochs, solved by G2's own `taught_problems.solved(problem, seed,
"future", reads)`. This path is Brain-free (the module's header; the RSTDP_D arm builds no producer).
- Entry rule: a cell counts only if R solves it (R is this test's red side). If R solves fewer than 10 cells in total,
  T4 is VOID.
- Bar: every R-solved cell is solved by the candidate, on the same presentation budget.
- Red: the candidate with its teaching labels shuffled (`random.Random(s + 6)`) is unsolved on every counted cell.
- Reported without a bar: cells the candidate solves that R does not, under the fixed line "fixture data, not
  evidence of benefit".

**T5 window growth (R2).** PR 33's diagnostic 1: three random labels (`random.Random(s + 1)`), 200 items, 30 epochs.
After teaching: the number of lines carrying 95% of the winning neuron's drive, median over items (for Eb the bias
term is left out of the count). Bar: at each width at least 0.5 x that seed's median F, and the 2,048-to-256 ratio at
least 4. Red: R must fail the bar at 2,048 (recorded: 12-13 lines at every width); a seed where R passes is VOID for
T5.

**T6 cost (R6).** A counter of weight multiplications per read. Bar: equal to F (F + 1 for Eb) on every read. Red: R
counts n.

**T7 scale.** On T3's gate data, at 256 and at 2,048. A seed that is VOID for T3 through the ceiling is VOID for T7
as well. Teaching always runs to the cap of 60 epochs (12,000
presentations). The test items are read every 50 presentations; "presentations to solve" is the first such read at
which test accuracy is at least 0.90.
- (a) Bar: both widths solve within the cap; and when the larger of the two counts is above 400, it is at most twice
  the smaller. (At or below 400 the ratio is not judged.)
- (b) Implementation red, kept: in the last taught epoch, every presentation whose answer was correct before its own
  deposit is correct when read again right after it. Planted red: the same arm with the deposit's sign flipped must
  lose at least one.
- (c) Bar: once test accuracy first reaches 0.90, it is never below 0.85 at any later epoch end up to the cap, at both
  widths.
- Reported without a bar: the measured own-item drive change per deposit at each width, for S1 and S2; the share of
  presentations answered wrongly before their own deposit and correctly right after it; the bias weight's share of
  the winning drive (Eb arms).
- Said now: **T7 on the gate data is a weak test of scale** (the planted signal is strong, so most rules solve it
  fast). The report cell below is where scale behaviour shows.

**T8 zero-spike percept.** An all-zero vector of the learner's width. Bar: every E arm raises `ZeroSpikePercept` and
changes no weight; every Eb arm returns the label of its largest bias weight and, when taught on it, changes bias
weights only. Red: R returns an answer without complaint (recorded as the as-built behaviour).

**Report-only cell 1: weak planted signal (decides nothing).** T3's data with the planted lines firing at 0.7 against
0.3, at 256 and 2,048, taught to the 60-epoch cap. Per arm and width: test accuracy at the cap, presentations to
0.85 (read every 50), and the trace of test accuracy at every epoch end. RIDGE and VOTE are printed beside it.

**Report-only cell 2: a real pool line (decides nothing).** At 256: among pool lines 0-127, the line whose firing rate
over the 400 items is closest to 0.5 (a tie goes to the lower index; this is a fixture selection rule, not a reader's
rule); label A when it fires. Accuracy is reported for R and every candidate under the sentence fixed now: *"This
cell decides nothing: other pool lines carry the same words, so a reader may solve it without reading the labelled
line, and a reader may fail it for reasons unrelated to its window."*

## 7. Decision rule (written now)

1. An arm is *adoptable* if it passes T1, T2, T3, T4, T5, T6, T7 (a), (b), (c) and T8 on every seed that is not VOID
   for that test, at every width. Up to two VOID seeds per test do not block. A test that is VOID as a whole (more than
   two VOID seeds, or T4 under ten cells) cannot be passed by any arm (the 17:49Z ruling for T3, applied to every
   test); the result then names the test and a new dated text is needed for it.
2. Scale option, per arm family: **S2 if both S1 and S2 are adoptable** (S1's step grows without limit with the active
   count, and Luan's stated scale is millions to billions of neurons); otherwise the one that is adoptable.
3. Between families: if an E arm and an Eb arm are both adoptable, E for pool readers; the Eb results go to the
   note's owed row 9.3. If only an Eb arm is adoptable, Eb.
4. If no arm is adoptable, nothing changes; the results are reported and the row returns to debate.
5. Whatever is adopted, the scale rule is read again at the next width before any use past fixture sizes.

All results are read once, after every run has finished. No arm, seed or cell is dropped after a read.

## Sample size (P1)

A fixture gate, not a campaign: every bar is exact or holds on every seed; no mean is compared and no variance is
used, so no power figure applies. Ten seeds follows PR 33's frozen placement test. A later claim on registered seeds
is its own pre-registration with a measured SD, sequential looks and a cap.

## 8. Disclosed before freezing

- Nothing has been run for this text or for the note: no smoke, no fixture read.
- Design numbers in the note are my arithmetic, not results. They were made for 0.7 / 0.3; the gate is now 0.8 / 0.2,
  which is easier.
- T7 (b) can hardly fail for a correct implementation; it is kept as an implementation red with its planted
  sign-flip, by the reviewers' ruling.
- RIDGE at 2,048 has more features than train items; strength 1.0 is fixed and not tuned.

## 9. Losing positions (recorded by the reviewers)

Round on the design: C: encoding as an argument on the shared class with a field in every carrier; T3 without a
ceiling check; a fixed "step over active count" as the answer; the grown-port rescale as stated. D: no scale rule
needed; repeating G5 dev reads as a later part. Author (note r0): the `encoding=` argument on the shared class; a
version in every carrier.

Round on draft c0: C: a minimum-norm ceiling; 0.7 / 0.3 as the gate; "any VOID test means no arm adoptable" as a
blanket rule. D: S1 first by fewest parts; 0.9 / 0.1 as the gate. Author (c0): S1 first; the minimum-norm ceiling;
reading test items once per epoch. The gate at 0.8 against 0.2 is signed by both C and D.
