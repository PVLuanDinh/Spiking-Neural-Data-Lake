# T131 readout-encoding row: T4 regression re-cut (draft r1, 2026-12-05, NOT frozen)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. A dev text on fixture pools and fixture
seeds. Nothing may be run under it until reviewers C and D confirm it, the 24-seed block is claimed on the SEEDS.md board
and written into section 3, and the freeze commit is confirmed. Any live use of a new readout encoding is Luan's own yes.

Parent: CONTEST-TEXT-DRAFT-1205.md at 91bf5b8b, errata at 8a0d09f4, result T131-CONTEST-RESULT-1205.md at aa4640af.
C and D confirmed that reading (19:26Z): no arm adoptable, T4 VOID as a whole, and the void is an entry-rule error in
the text (c1d and i.S0C1 are problems today's reader does not solve), not an instrument fault.

## 1. What must not be hidden

- **S2 did not pass.** E.S2 failed T7 (a) on seed 48284 (100 presentations at 256 against 750 at 2,048). Eb.S2 failed
  T3, T7 (a) and T7 (c). Both stay failed; this text does not re-run them.
- **Only the S1 arms are clean, and S1's step grows with width.** One lesson moves the own-target drive by about 1.4
  to 3.3 at 256 lines and about 14 to 20 at 2,048. At millions of lines one lesson would overwrite the answer: a
  forgetting risk. **The scale rule is open.** An adoption text needs a width ladder before any live use.
- Cells a candidate solved that the incumbent did not (i.S0C1 on 10 of 10 seeds, c1d on 2 or 3) are "fixture data, not
  evidence of benefit". Whether the event reader solves i.S0C1 without growth is a benefit claim and needs its own
  sized pre-registration; this text makes no such claim.
- A pass here would make an arm adoptable only in the dev contest's sense. It adopts nothing.

## 2. The cheap check (done, exposed seeds only, incumbent reader only)

Reviewer C's check: G5's own label-arm loop (`g5_part_d_cells._run_label_arm`, arm RSTDP_D, `PD_EPOCHS` = 30, read by
`taught_problems.solved(problem, seed, "future", reads)`) on the already-read seeds 48282-48291. No candidate arm was
run. The contest runner's incumbent cell gave the same solved / unsolved answer on all 90 (problem, seed) pairs.

| problem | solved by today's reader, of 10 | held-out accuracy per seed |
|---|---|---|
| c1d | 0 | 0.83 0.67 0.50 0.67 0.50 0.58 0.42 0.58 0.58 0.50 |
| i.S0C1 | 0 | 0.50 0.75 0.62 0.88 0.75 0.75 0.62 0.62 0.62 0.75 |
| ii.xor | 0 | 0.75 0.50 0.50 0.50 0.50 0.50 0.50 0.50 0.50 0.50 |
| ii.twin | 1 | 0.75 0.50 0.50 1.00 0.50 0.50 0.75 0.50 0.50 0.50 |
| ac1d | 1 | 0.50 0.75 0.83 0.83 0.50 0.92 0.83 0.75 0.75 1.00 |
| aii | 1 | 0.75 0.50 0.50 0.50 1.00 0.50 0.50 0.50 0.75 0.50 |
| i.S1C1 | 1 | 0.50 0.50 0.62 0.75 0.50 0.50 0.50 1.00 0.62 0.88 |
| i.S0C0 | 3 | 0.75 0.75 1.00 0.88 0.50 0.75 0.75 0.75 1.00 1.00 |
| i.S1C0 | 5 | 1.00 0.75 1.00 1.00 1.00 0.75 0.88 1.00 0.88 0.75 |
| PD-P1 (from the contest read) | 8 | not recorded per seed |

So G5's own loop also reads c1d and i.S0C1 unsolved on every seed. Reviewer D's candidates ii.twin and ac1d are not
supported: today's reader solves each on 1 seed of 10.

## 3. T4 as re-cut (form X, ruled by C and D at 19:40Z after two rounds)

**Seeds.** A fresh block of 24 fixture seeds on the SEEDS.md board: **48689-48712** (SEEDS.md line 95: 24 fixture
seeds, one read, PR 46; board of 95 lines, sha256
d5382416aeceecb063926cc02d56d1a9f0051b5c6abd27e4fd23dae4f7c02760). Not 48292-48301 (reserved for the owed diagnostics). One attempt per seed, one read.

**Candidates.** E.S1 and Eb.S1 only. R is the red side.

**The gate: PD-P1 only.** One cell per seed, 24 cells, exactly as in the parent text: the planted stream, pool
`pd_pool(seed, "reset")`, taught by label for 30 epochs, held-out accuracy, solved = at least 0.90.

- Entry rule (unchanged): a cell counts only if R solves it. Under 10 counted cells, T4 is VOID.
- Bar (unchanged): every counted cell is solved by the candidate on the same presentation budget.
- Red (unchanged): the candidate with its teaching labels shuffled (`random.Random(s + 6)`) is unsolved on every
  counted cell. A seed where a shuffled candidate solves a counted cell is VOID for T4.
- VOID as a whole: under 10 counted cells, or more than 2 VOID seeds, at any block size. Every VOID seed is named in
  the result with its cause.
- Held-out accuracy is recorded per cell for every arm (R, both candidates, both shuffled runs).

**Sample size (P1).** The bar is a count, not a contrast. If the exposed rate holds (R solved PD-P1 on 8 of 10 seeds),
counted cells expected: 24 x 0.8 = 19.2, and fewer than 10 has probability under 0.00001 (binomial, 24 trials at 0.8). If a
candidate truly fails a fraction q of the cells R solves, the chance that 19 counted cells show at least one failure is
1 - (1 - q)^19: 0.865 at q = 0.10, 0.623 at q = 0.05, 0.986 at q = 0.20. A regression rarer than that can pass.

**This is a thin dev gate, said now.** It reads one planted problem. The confirmatory pre-registration it licenses
must carry a sized no-loss read on the Part D problems, with a margin and a sample size; passing this gate is not that
read.

**Report cells on the same 24 seeds, no bar: i.S1C0 and i.S0C0.** Through `g5_part_d_cells`' own `_path` walk and
teaching loop with only the learner swapped, `PD_EPOCHS` epochs. Reported, all under the fixed line "fixture data, not
evidence of benefit":
- held-out accuracy per seed for R and for each candidate;
- cells one reader solves (`taught_problems.solved`) and the other does not, in both directions;
- per problem and candidate, the paired difference in held-out accuracy (candidate minus R, one pair per seed): its
  mean and a two-sided 95% t interval over the 24 seeds. **A loss whose interval excludes zero is named as a loss in
  the result note.**
  Printed beside every interval (reviewer C): held-out accuracy moves in steps of one probe in eight, so the interval
  is rough, and the four intervals carry no correction; "named as a loss" is a description, not a verdict.
Why these are not gated (recorded): "every held probe correct" on 8 probes makes a reader that is right 0.8 to 0.9 of
the time a coin flip per seed, so neither i.* problem can carry an every-cell bar. The 3-of-10 selection rule of draft
r0 is dropped.

**Disclosed.** Every arm's PD-P1 result on the old seeds 48282-48291 has been seen (R 8 of 10; all four candidates 10
of 10, shuffled 0). No candidate has been run on i.S1C0 or i.S0C0 on any seed.

## 4. The other tests

T0, T1, T2, T3, T5, T6, T7 (a), (b), (c) and T8 are carried by name from the read at aa4640af for E.S1 and Eb.S1 and
are not re-run: both arms passed each on every seed, with no VOID seed. T7 (b) is an exact property of the code and
separates no candidates.

Conditions of the carry:
- `src/snn_data_lake/readout/event_code.py` is byte-identical to its state at aa4640af, sha256
  2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373. Each new seed file records the reader file's hash,
  and the read refuses a file that carries another.
- The incumbent digest red (tests/test_event_code.py) holds at the freeze commit.
- If the reader file changes, nothing is carried and every test reruns.

If T4 passes for an arm, that arm is adoptable in the parent text's sense; between the two, E.S1 for pool readers and
the Eb.S1 result goes to the text learner's owed row (parent decision rule 3). The parent's rule 2 (S2 preferred)
cannot apply: no S2 arm passed.

## 5. Report cells added (no bar, cannot change the reading)

- **Per-line rate (reviewer A's near-always-on question).** For each new seed's fixture pool at 256, 1,024 and 2,048
  lines over the 400 fixture items: each line's firing rate across items, as a ten-bin histogram, with the count of
  lines at 0.9 and above and at 0.1 and below.
- **i.S0C1 with recurrence zeroed.** E.S1 and Eb.S1 on i.S0C1 under mode `neuter_carry` (the pool's recurrent weights
  set to zero) beside the default `carry`, same seeds, same loop, solved count for each. 10 of 10 in the first read
  does not show that the context turn is used; this cell reports whether the solve survives without recurrence. Fixed
  line: "fixture data, not evidence of benefit".

## 6. Build

The runner (`instruments/readout_contest.py`) gets a `t4` mode for these cells and report cells; the contest modes and
the committed seed files stay as they are. The new runner hash is pinned beside the freeze before the first seed. The
build is reviewed by C and D before any seed, as before.

## 7. Debate record

Ruled by C and D (19:40Z, two rounds), form X as written above. Losing positions: the 3-of-10 and 5-of-10 selection
lines with gated i.* problems; a total-correct-probes bar on i.S1C0; a whole-test VOID count proportional to block
size. Reviewer D's candidates ii.twin and ac1d were not supported by the check in section 2.
