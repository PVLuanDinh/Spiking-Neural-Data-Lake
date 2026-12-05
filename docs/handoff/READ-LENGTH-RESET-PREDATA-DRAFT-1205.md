# Read length by reset on posed accuracy with a solved reader: pre-data text (2026-12-05, DRAFT r1)

UNCERTIFIED DRAFT on draft PR 48, not to merge. Asked by the coordinator 19:32Z for reviewers C and D,
with C's two conditions of 19:33Z. Nothing here has been run. No seed is claimed yet.

## Two conditions this row is bound by (reviewer C)

1. **Measurement only.** It changes nothing in the live reader, the pool config or F32's RESET
   choice. Adopting any longer read needs its own contest row, because a longer read changes the
   encoding and voids the tests the T4 re-cut carries by name.
2. **It runs after the T4 re-cut read** (PR 46, seeds 48689-48712), so that read is taken on the
   reader as frozen. This row does not start before that read is recorded.

Any live config change stays Luan's own yes. No outcome below licenses one.

## Question

On a reader that has SOLVED its problem, does posed accuracy depend on read length (1 tick
against 2) and on the carrier rule (reset per event against carried), and do the two interact?

Why it is asked: the recurrence-reach census (PR 31 063b6f3e, seeds 100-107, posed code 9ae29fd4)
found the five one-turn problems BLIND to recurrent wiring on 8 of 8 seeds, cause = the read is the
first tick after a reset. Carried alone or T_in 2 alone restored reach to the LINES. It could not
say whether reach matters for ANSWERS, because no learner there was solved (near chance after 10
epochs). F32 measured carried against reset once on accuracy (a292a585, 92af39d4: carried cost
0.116) and chose RESET. That probe was at T_in 1 only and is the one prior on this table.

## Relation to reviewer C's alternative (no duplicate)

C's alternative is a T_in 2 CONTEST row in the readout-encoding thread after the T4 re-cut read.
That row would ask "should the reader adopt T_in 2" and would carry the T4 tests. This row asks
only "is there an effect worth contesting, and under which carrier rule", on dev seeds, with no
adoption arm. Order: T4 re-cut read, then this row, then C's contest row only if this row's label
is EFFECT. If this row reads NO EFFECT or INCONCLUSIVE, C's row is not proposed by this text. This
row's seeds and result are dev exposure and may not be reused as the contest row's evidence.

## Code

- Posed code pinned at the PR 48 head at run time (today 774f4835 plus a docs-only merge), run from
  a detached checkout; the driver records the commit and `dirty`. Void if the readout encoding
  changes before the run (T131).
- Driver: the join thread's `docs/handoff/recurrence-reach/run.py` and `read.py` on PR 31, extended
  with the cells below. No second harness (P2). Throwaway home, nothing merged, no live home.
- Teaching loop and solved predicate are the existing ones: `g5_part_d_cells._run_label_arm`, arm
  RSTDP_D, PD_EPOCHS = 30, and `taught_problems.solved(problem, seed, split, reads)` (every probe
  correct) with `solves_stably` (the last STABLE = 10 epoch-end reads). "Solved" is not softened.

## Cells (2 x 2, copies of the pool; the brain's pool is never edited)

| | reset per event (as built) | carried |
|---|---|---|
| T_in 1 (as built) | R1 | K1 |
| T_in 2 | R2 | K2 |

- **Carried, defined**: the episode fork is not reset between events of one epoch; it is reset at
  the epoch start. This is F32's probe form (92af39d4). Under it, event order is an input.
- **Arm applies at train AND read (primary).** Each cell teaches its own learner in its own
  regime, then reads in the same regime. Feature form differs by design: at T_in 1 features are a
  0/1 fired mask; at T_in 2 they are a mean over two ticks (0, 0.5, 1).
- **Read-only alternative (report only)**: the R1-taught learner read under R2, K1, K2. Reported
  beside the primary, never used for the label, because the learner never saw that feature form.
- Pool config otherwise as built: g 4, k 8, lambda 0.9, w 0.25, window 0.

## Problems

One-turn: ii.xor, ii.twin, ac1d. Three-turn: i.S0C0, i.S1C0, PD-P1 if the driver binds it, else
i.S1C1. Chosen because the T4 re-cut text's table (G5 loop, seeds 48282-48291) shows today's reader
solving them at least sometimes: i.S1C0 5 of 10, i.S0C0 3, ii.twin 1, ac1d 1, PD-P1 8, ii.xor 0.
ii.xor stays in as the problem the census called most blind; it is expected to fail the
precondition in R1 and is reported as such.

## Precondition: a solved learner (may be empty)

A (problem, seed, cell) enters the accuracy table only if its learner `solves_stably` in that cell.
The solved RATE per cell is itself reported and is the first result: a cell that makes more
learners solve is an effect on learning, shown separately from accuracy.

Paired comparison needs the same (problem, seed) solved in both cells compared. If fewer than 3
(problem, seed) pairs are solved in both R1 and the compared cell, for one-turn or for three-turn
problems, that group's accuracy label is **INCONCLUSIVE-PRECONDITION**. On the T4 table's rates
this is the likely label for one-turn problems. That outcome is a finding about the reader, not a
failure of the row, and is reported with the solved counts.

## Seeds

Dev seeds, **to be claimed through the coordinator on the SEEDS board before any run**; none are
named here. Asked: 8 brain seeds not exposed to posed reads (not 100-107, not 48282-48291, not
48689-48712). Episode seed = brain seed. Learner seed fixed as in the fixture factory, disclosed:
variation is by pool only.

## Controls (none is the method itself)

1. **Recurrence-zeroed twin, per cell.** Same cell with every recurrent weight 0, installed with
   `pool._syn = pool._compile()`. The driver asserts the installed table differs from the intact
   one before reading (an earlier probe of mine discarded the compiled table and read a void zero).
   A T_in 2 or carried gain that survives zeroed recurrence is not a recurrence effect; it is a
   longer-integration or leak effect and is labelled so.
2. **Order shuffle, carried cells.** K1 and K2 are rerun with event order shuffled within the epoch
   (shuffle seed derived from the brain seed by crc32). If accuracy on a one-turn problem moves
   with order, the carried gain is leakage between events (the previous event's answer in the
   membrane), not a property of the problem.
3. **Encoder-zero positive control.** ENC0 as in the census: accuracy must fall to chance. If it
   does not, the measure is blind and the run is void.
4. **Bind check first.** Whether the posed bind and carrier accept a T_in 2 pool is NOT verified:
   the carrier's behaviour probe and the line comment in `posed_problem.py` assume the one-tick 0/1
   form. Step 0 binds each cell on one seed. A cell that refuses is recorded NOT BOUND by name, the
   run goes on without it, and no guard is edited to make it bind (that would be the config change
   this row may not make). Any driver-side shim is disclosed line by line.

## What counts, and reachable reds

Counted per (problem, seed, cell): solved or not; on solved pairs, held-out probe accuracy.
The pool and learner are deterministic, so a rerun of one row must be byte-equal; the driver
reruns one row per cell and voids the run on a difference.

- Criterion A (precondition holds): red when under 3 solved pairs. Reachable: ii.xor at R1 solves
  0 of 10 today.
- Criterion B (measure sees a change): red when ENC0 stays above chance. Reachable by a driver
  that fails to install the zeroed encoder; the assertion in control 1's form guards it.
- Criterion C (effect): see labels. Reachable both ways: the census showed lines move under T_in 2
  and under carried, and F32 showed carried moving accuracy by 0.116.

## Sample size (P1 amendment)

No measured SD exists for paired posed accuracy on solved learners; the only number is F32's
single 0.116 difference. So this row makes no significance claim and plans no stopping rule: it is
a one-shot census of counts on 8 seeds, one look, no extension. Reported: per-problem, per-seed
tables, the paired difference per pair, its mean and SD per group. The SD measured here is what a
later contest row would size itself from. Smallest difference this row will call an effect: every
solved pair in a group moves the same way AND the mean moves by at least 0.05; anything less is
NO EFFECT AT THIS SCALE (8 seeds, 30 epochs, this pool size), and the null names that scale (P8
amendment). Nothing is deleted on this null.

## Labels (per group: one-turn, three-turn; per contrast: R2, K1, K2 against R1)

- **INCONCLUSIVE-PRECONDITION**: under 3 solved pairs.
- **NO EFFECT AT THIS SCALE**: precondition holds, criterion C not met.
- **EFFECT, RECURRENT**: criterion C met and the zeroed twin loses the gain.
- **EFFECT, NOT RECURRENT**: criterion C met and the zeroed twin keeps it.
- **EFFECT, LEAK**: carried cells only; the gain moves with event order.
- **HARM**: every solved pair moves down and the mean falls by at least 0.05.
- Interaction is reported as the table, with no label: 8 seeds cannot carry one.

## What each outcome would propose (proposals only)

| Outcome | Proposes |
|---|---|
| R2 EFFECT, RECURRENT | C's T_in 2 contest row in the readout-encoding thread, sized from the SD measured here |
| R2 EFFECT, NOT RECURRENT | the same contest row, with the note that recurrence is not the cause; a2 stays HELD BY STRUCTURE |
| K1 or K2 EFFECT (not LEAK) | a question to C+D whether F32's RESET measurement should be repeated at T_in 2; no change proposed |
| any EFFECT, LEAK | nothing; recorded as a reason RESET stands |
| HARM | nothing; recorded as support for the as-built choice |
| NO EFFECT AT THIS SCALE | nothing; one-turn a2 stays HELD BY STRUCTURE; C's contest row not proposed by this text |
| INCONCLUSIVE-PRECONDITION | nothing on read length; reports that solved learners are too few to ask, which points back at the T4 re-cut contest |
| solved RATE differs by cell | reported to the readout-encoding thread as input to its contest; no proposal here |

## Attribution and disclosure

Per-problem and per-seed rows are published, not only group means. Disclosed now: (1) the arm
changes training and reading together, so an accuracy change cannot be split between them from
the primary cells; the read-only alternative is the partial answer. (2) At T_in 2 the learner's
input statistics differ (three levels, not two), so a gain may be feature resolution, not time;
the zeroed twin separates recurrence from that but not resolution from integration. (3) Learner
seed is fixed. (4) Dev seeds only: nothing here is confirmatory.

## Ambition record

Axis: depth. Rung picked: a controlled 2 x 2 with a zeroed-recurrence twin and an order control on
solved learners. Rung above: a confirmatory contest with an adoption arm, ruled out by condition 1
(adoption needs its own contest row) and by the missing SD (P1 amendment). Outside judge: the
existing `taught_problems.solved` predicate and held-out probes, neither written for this row.
