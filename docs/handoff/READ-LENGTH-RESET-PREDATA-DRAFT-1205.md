# Read length by reset on a posed reader's solving: pre-data text (2026-12-05, DRAFT r6)

> **F32 scope (2026-12-06, A+B):** every F32 claim in this record holds for the POOL only. The return port's afferents carry across taught episodes today (pin d2d80eef); the boundary rule is owed (design row RETURN-EPISODE-BOUNDARY in docs/handoff/BATTERY-OWED-f32.md).

UNCERTIFIED DRAFT on draft PR 48, not to merge. Asked by the coordinator 19:32Z for reviewers C and D,
with C's two conditions of 19:33Z. r2 folds the C+D challenge relayed 19:43Z. Nothing here has been
run on a claimed seed. One blank is filled later: `<READER>` (the posed code commit the T4 re-cut
read names). Seeds: **48745-48752** (SEEDS.md line 98, shared with the answers re-read, one read,
no reserve, PENDING-REVIEW; board 98 lines, sha256
4faf907f0928e103cb28678c5ac62190f5c3e439f05d319f174888f1e5a8e205).

## r4 correction: what "carried" means, and what F32 measured (builder's error in r1-r3)

r1 to r3 said the carried cells are "F32's probe form". That was wrong; I had not opened the
probe. `research/f32_carried_vs_reset_probe.py` (a292a585) compares a fork that KEEPS THE LIVE
POOL'S ongoing state (after 10 wake percepts of noise) against one that resets it, on the offline
G5 loop, every episode on its own fork. Call that **live-carried**. The census's C1, which is why
this row exists, runs posed events back to back on one fork with no reset between them. Call that
**event-carried**. They are different manipulations. Consequences: (1) K1 and K2 here are
event-carried, defined below; (2) F32's 0.116 is a measurement of live-carried at T_in 1 and is
NOT a prior on K1 or K2; (3) any earlier sentence, mine or relayed, that event-carried "reverses a
measured choice that cost 0.116" overstates: F32's RESET choice was measured against
live-carried only. Live-carried is not measured in this row (C and D, 19:52Z: no live-carried cell;
both withdrew their own "reverses F32's measured choice" line, the rulings standing on their
other ground).

## What changed from r1

r1's primary measure was accuracy on pairs solved in both cells. C and D showed it cannot move up:
"solved" means every probe correct, and for the non-combo problems each split holds the same items
in another order (taught_problems.py line 264; only ac1d has different held-out items). So r1
guaranteed NO EFFECT and could only ever read HARM. r2 makes the primary measure the one that can
move: whether and how fast a learner comes to solve.
Note (2026-12-05, C, confirmed in code by C and D): taught_problems._episodes draws every split
of a non-combo problem from the teach items; only c1d, ac1d (and PD-P1) have items of their own.
So for the non-combo problems "solved" and "held-out" mean recall of taught items, on
validation and future alike. Logic unchanged: cells are compared on the same items.

## Two conditions this row is bound by (reviewer C)

1. **Measurement only.** It changes nothing in the live reader, the pool config or F32's RESET
   choice. Adopting any longer read needs its own contest row, because a longer read changes the
   encoding and voids the tests the T4 re-cut carries by name.
2. **It runs after the T4 re-cut read** (PR 46, seeds 48689-48712), on the reader that read names.

Any live config change stays Luan's own yes. No outcome below licenses one.

## Question

Does a posed learner come to solve its problem more often, or sooner, when the read is 2 ticks
instead of 1, or when the carrier is carried instead of reset per event?

Prior on the table: the recurrence-reach census (PR 31 063b6f3e, seeds 100-107) found the five
one-turn problems BLIND to recurrent wiring on 8 of 8 seeds because the read is the first tick
after a reset; carried alone or T_in 2 alone restored reach to the LINES. F32 measured carried
live-carried against reset once at T_in 1 (a292a585, 92af39d4: live-carried cost 0.116) and chose
RESET. See the r4 correction: that is not the carried of this row.

## Relation to the two neighbouring rows (no duplicate)

- **The join thread's answers re-read** (PR 31 379e2caf,
  docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md). One driver and one
  teach-until-solved loop serve both texts (P2): same `<READER>`, same stop rule, same learner
  seeds 0 to 3, same 11 problems. This row's R1 cell is that text's taught learner, and R1's
  read-only zeroed twin is that text's ZERO arm. Ruled 19:46Z: ONE seed block, so R1 and its
  read-only twin run once and both texts read them. That text asks whether wiring changes a solved learner's
  answers as built. This row asks whether a different read regime changes solving.
- **Reviewer C's T_in 2 contest row** (readout-encoding thread, after the T4 re-cut read). That
  row would ask "should the reader adopt T_in 2" and carry the T4 tests. This row has no adoption
  arm. C's row is proposed by this text only on a CANDIDATE EFFECT label, and this row's seeds and
  result are dev exposure that may not serve as the contest row's evidence.

## Code

- Posed code at `<READER>`, detached checkout; every row carries the code hash read from the tree
  and `dirty`. Void if the readout encoding changes before the run (T131).
- Driver: the join thread's `docs/handoff/recurrence-reach/run.py` and `read.py`, extended with the
  teach-until-solved loop and the cells below. No second harness. The extended driver is written
  and pinned before any seed is claimed, and its hash goes to C and D first.
- Throwaway non-persisting home, nothing merged, no live home.
- **One shared seed block with the answers re-read (C and D, 19:46Z).** Conditions: both texts
  and both readers are frozen at named commits, and the single driver hash is with C and D, before
  any seed is claimed; neither text is read after seeing the other's result; a seed voided by
  either text (for example by the identical re-read arm) is void for both.

## Cells (2 x 2, copies of the pool; the brain's pool is never edited)

| | reset per event (as built) | carried |
|---|---|---|
| T_in 1 (as built) | R1 | K1 |
| T_in 2 | R2 | K2 |

- **Carried, defined (event-carried)**: one fork serves every event of the run for that unit and
  its carriers are never reset between events or episodes; it starts reset. This is the census's
  C1 form, not F32's. Under it, event order is an input. (r2 said "reset at the epoch start"; r4
  drops that, because the census form has no such reset and a second variant is not needed.)
- **How each cell is made (two driver-side shims, disclosed; no guard or source line is edited).**
  R1: none; it is `brain.learn_part_d_episode` and `read_held` as built. T_in 2: the actor's own
  pool source `actor.reader.reservoir_of` is overridden on that instance to return a deepcopy of
  the brain's reservoir with `t_in = 2`; the brain's pool keeps `t_in` 1 and its fingerprint.
  Event-carried: `posed_problem.reservoir_fork` is replaced for the unit's lifetime by a function
  that returns one held fork whose `reset_carriers` is a no-op, and restored after. The driver
  asserts: R1 with the harness loaded gives the same `state_mark` as R1 without it; two-tick
  features contain 0.5; the brain pool's fingerprint and `t_in` are unchanged after every unit.
- **One fresh scratch brain per unit** (problem, brain seed, learner seed, cell), so no cell sees
  another cell's return-port or producer state. `bind()` takes the learner seed as an argument.
- **Each cell teaches its own learner in its own regime and reads in the same regime.** Feature
  form differs by design: at T_in 1 a 0/1 fired mask; at T_in 2 a mean over two ticks (0, 0.5, 1).
- Pool config otherwise as built: g 4, k 8, lambda 0.9, w 0.25, window 0.

## Units, teaching and the stop rule

- Unit = (problem, brain seed, learner seed, cell). Brain seeds 48745-48752 (8), learner seeds
  0, 1, 2, 3, so 32 units per problem per cell.
- Problems: every entry of taught_problems.PROBLEMS. One-turn group: ii.xor, ii.twin, aii, c1d,
  ac1d. Three-turn group: i.S0C0, i.S1C0, i.S0C1, i.S1C1, U, U_S.
- Teaching: epochs of `learn_part_d_episode`; after each epoch an intact label-free read of the
  read split. Stop at `taught_problems.solves_stably` (STABLE = 10 consecutive solved epoch-end
  reads) or at E_max = 100 epochs. "Solved" is the existing predicate, not softened.
- **Equal epochs and equal ticks, both reported (C).** A two-tick read costs twice the pool ticks.
  T_in 2 cells are judged at E_max 100 (equal epochs) and again at their state on epoch 50 (equal
  ticks to R1's 100). The label uses the equal-ticks view; the equal-epochs view is printed beside it.
  Stated plainly (D): judging at equal pool ticks gives the T_in 2 cells half the teaching events
  R1 gets, so the label is biased against the two-tick cells in events and fair in ticks.

## Measures

1. **Primary: paired stable-solve.** For each (problem, brain seed, learner seed), solved or not
   at the stop in R1 and in the compared cell. With it: epochs to stable solve and pool ticks to
   stable solve, on units solved in both.
2. **Second: accuracy at the stop on every unit, solved or not (D).** Read-split accuracy, paired
   difference per unit, mean and SD per group. Described, never labelled. This SD is what a later
   contest row would size itself from.
3. **Report only: accuracy on units solved in both cells**, on the held-out split, with the split
   named as different from the read split that judged "solved". At the ceiling by construction
   except ac1d; printed so a fall is visible, never used for a label.
  Note (2026-12-05, C, confirmed in code by C and D): taught_problems._episodes draws every split
  of a non-combo problem from the teach items; only c1d, ac1d (and PD-P1) have items of their own.
  So for the non-combo problems "solved" and "held-out" mean recall of taught items, on
  validation and future alike. Logic unchanged: cells are compared on the same items.

## Controls (none is the method itself)

1. **Zeroed-recurrence twin, two forms per cell.** (a) read-only: the cell's taught learner read
   on a copy with every recurrent weight 0 (for R1 this is the re-read's ZERO arm). (b) taught:
   a learner taught and read on the zeroed copy. Install: set the weights, `pool._syn =
   pool._compile()`, then `_start()`, then assert by `params_fingerprint` that the plant took, as
   the PR 31 red does. An earlier probe of mine discarded the compiled table and read a void zero.
   A gain that the taught twin keeps is not a recurrence effect.
2. **Order shuffle, carried cells.** K1 and K2 rerun with event order shuffled within the epoch
   (shuffle seed = crc32 of the brain seed and learner seed). If solving on a one-turn problem
   moves with order, the carried gain is leakage between events, not a property of the problem.
3. **Encoder-zero positive control.** With the encoder zeroed no learner may reach a stable solve
   and accuracy at the stop must sit at chance. Otherwise the measure is blind and the run is void.
4. **SAME.** An identical re-run of one unit per cell must be byte-equal, else the run is void.
5. **Bind check first.** Step 0 binds each cell on one unit. Done once already on fixture seed 0
   (not a claimed seed), posed code 5241701d, ii.xor and i.S1C0: all four cells bound, taught one
   epoch and read with no fault; two-tick cells showed feature levels 0, 0.5, 1; the brain's pool
   fingerprint and `t_in` were unchanged. It is repeated at `<READER>` before the run. Per D: the carrier's behaviour probe runs only at the checkpoint
   writer, which a non-persisting scratch run never reaches, so the refusal to expect is the
   learner refusing three-level features. A cell that refuses is **NOT BOUND**, by name; no guard
   is edited. If R2 or K2 does not bind the row is **INCOMPLETE** and "the posed bind refuses a
   two-tick pool" is recorded as a build finding for the posed-path owner. Any driver-side shim is
   disclosed line by line.

## Effect rule for counts (MERGED FORM, flagged: C and D both to sign)

C and D proposed different rules; this is one merged wording. Signed by both 19:46Z, with the
3-brain-seed clause and the two twin forms.

Per group (one-turn, three-turn) and per contrast (R2, K1, K2 against R1), over the group's units:

- **Tie**: a unit solved in both cells, or in neither. Ties are counted and printed and decide
  nothing.
- **Discordant**: a unit solved in exactly one of the two cells. `gain` = solved in the cell only,
  `loss` = solved in R1 only.
- **CANDIDATE EFFECT**: at least 5 discordant units (C: three all one way happens by chance 1 in
  4), `gain - loss` at least 3, and `loss` = 0 (D: at least 3 more than R1 and losing none).
- **CANDIDATE HARM**: the mirror: at least 5 discordant, `loss - gain` at least 3, `gain` = 0.
- **MIXED**: at least 5 discordant and both `gain` and `loss` above 0. Counts toward nothing.
- **NO SIGNAL (unpowered)**: fewer than 5 discordant units. It closes nothing and may not be cited
  as a null anywhere (D, P8). It is the expected label where almost every unit ties.
- The discordant units must come from at least 3 brain seeds for a CANDIDATE label; otherwise the
  label is MIXED with the seed count printed. (Builder's addition, for C and D: four learner seeds
  on one pool are not four independent pools.)
- Epochs and ticks to solve are reported as paired medians on units solved in both. No label.

A CANDIDATE label gets a cause suffix from the controls: **RECURRENT** if the taught zeroed twin
loses the gain, **NOT RECURRENT** if it keeps it, **LEAK** if (carried cells) it moves with order.

## Reachable reds

- Rule can read CANDIDATE EFFECT: reachable if the driver is fed a cell that teaches on labelled
  features (a planted easy regime); the driver's self-check plants one and must read the label.
- Rule can read CANDIDATE HARM: reachable by planting ENC0 as the compared cell on a problem R1
  solves; the self-check must read HARM, or NO SIGNAL where R1 solves under 5.
- Positive control can fail: a driver that does not install the zeroed encoder leaves solving
  intact; the fingerprint assertion reds it.
- Both self-checks run on fixture seeds 0 to 3 already exposed, before any claimed seed.

## Cost (measured on the fixture seed, for the lock and cloud-or-local call)

One teaching epoch through the posed path took 0.3 to 0.6 s. Taught arms per unit: R1, R2, K1,
K2, four taught zeroed twins, two order-shuffled carried reruns, one encoder-zero = 11. Worst
case (no early stop) 11 problems x 32 units x 11 arms x 100 epochs is about 48 hours on one core,
about 6 hours split by brain seed over 8 processes. This is a heavy run; when and where it runs
is the coordinator's and Luan's call.

## r5: stages, the carried conditions and the driver as built (C and D, 19:52Z)

- **Driver**: drive.py with reach_run.py (retired 2026-12-10; pinned at f517a617fbc7, see docs/handoff/read-length-reset/README.md), a copy of the join
  thread's run.py at PR 31 379e2caf (git blob 2f0a2807) with one change: `bind()` takes the learner
  seed. Its sha256 goes to C and D with this text; every unit file carries it and the tree's commit.
- **Stage 1**: R1, R2, K1, K2 on every unit, plus the encoder-zero control on learner seed 0 only.
  **Stage 2**, only for a contrast and group that reads CANDIDATE in stage 1: the taught zeroed
  twins and the order-shuffled carried reruns. Stage 2 uses the same seeds and supplies only the
  cause suffix; it creates no label and is not a second look. About 4.25 taught arms per unit in
  stage 1, roughly 19 core-hours at worst. All 11 problems are kept.
- **Carried reads run on a copy.** Each epoch-end read in K1 and K2 deep-copies the held teaching
  fork, runs the read events back to back on the copy, and discards it; the teaching fork is not
  advanced, so reads are not part of the treatment.
- **Count.** `_effect` sets `pool.count = 0` on every event and the shim leaves that in place; the
  census's C1 let the count run. At window 0 (which `reservoir_fork` requires) the count is inert.
  Checked, not assumed: the driver's self-check reads the census material on census seed 100
  through this shim and must reproduce the census's C1 count for ii.xor under reversed wiring.
  It does: 81 lines moved, as in PR 31's seed-100.json (posed code 5241701d here, 9ae29fd4 there).
- **Read-only zeroed twin exists for R1 and R2 only.** In carried cells `read_held` reads the held
  fork, so a pool passed to it would be ignored; K1 and K2 get the taught twin only (stage 2).
  With it the driver records SAME: an identical re-read of the intact pool, which must change 0.
- **Splits.** Epoch-end reads and "solved" use the `validation` split; the report-only held-out
  accuracy uses `future`. Flagged for the join thread: its text says "the read split" without a
  name; one driver means one choice, and this is it unless it objects.
  Note (2026-12-05, C, confirmed in code by C and D): taught_problems._episodes draws every split
  of a non-combo problem from the teach items; only c1d, ac1d (and PD-P1) have items of their own.
  So for the non-combo problems "solved" and "held-out" mean recall of taught items, on
  validation and future alike. Logic unchanged: cells are compared on the same items.
- **Reds as built** (replaces "Reachable reds" below where they differ): the count rule is tested
  on planted tables (5 gains reads CANDIDATE EFFECT; 4 reads NO SIGNAL; 5 gains and 1 loss reads
  MIXED; 6 gains from 2 pools reads MIXED; 5 losses reads CANDIDATE HARM). On the real path,
  fixture seed 0: R1 twice gives the same state mark and SAME changes 0; the four cells give four
  different marks (a shim that did nothing would repeat one); the shuffled rerun differs again;
  encoder-zero never solves; ZERO and ENC0 plants are asserted to have taken (ENC0 by the encoder
  array, because the params fingerprint does not cover it). r4's "planted easy regime" is dropped:
  the planted tables reach the same reds with no extra cell.
- **Restart-safe.** One JSON file per unit, written by rename; a unit whose file exists is
  skipped; a killed job resumes by launching the same command. Planned by the coordinator to run
  in the cloud by the join thread while HEAVY-RUN.lock is held locally.

## r6: the driver serves both texts; pins; reader (C and D, 20:03Z to 20:11Z)

- **Reader bound (C and D decided 20:11Z).** The T4 re-cut came out VOID, so it names no reader.
  This row binds today's posed reader as built: the posed code is pinned as the git tree of `src/`
  at PR 48 commit 6da37b9b (tree 8d7c3636), constants `READER` and `READER_SRC` in drive.py; `run`
  refuses any other `src/` tree. Every label is bound to this reader. A re-read is owed after any
  encoding adoption (the E arms solve the i.* problems on 24 of 24 T4 seeds). D expects the
  one-turn precondition to come out empty under this reader; that outcome is already labelled.
- **Pins in `run`**: brain seed outside 48745-48752 refused; dirty tree refused; posed code other
  than READER_SRC refused; E_max fixed at 100 (no option).
- **Read-only arms, for the answers re-read** (its exact list, PR 31 0b834215), on the taught
  learner of every R1 intact unit, all learner seeds: SAME, ZERO, NEG, ENC0, JOIN1 for each draw
  seed 7 to 12 separately, JOIN8. On R2 intact units: SAME and ZERO (signed r5). Each records
  answers changed against the stop's intact read and born lines moved against SAME. Each plant is
  asserted before reading: NEG and ZERO by a params fingerprint differing from the brain's; ENC0
  by an all-zero encoder; joins by a pool that grew. A posed-path refusal is recorded for that arm
  by name.
- **Solved stamp.** On a stable solve the driver issues the posed `solved` op, as the live growth
  loop does. Without it a joined (wider) copy is refused for an open learner (G9_POOL_WIDTH_CHANGED,
  R2 held), which the self-check shows on an unsolved unit. Units that never solve stay open, so
  their join arms read "refused"; they are not counted cells. Disclosed: the stamp changes no
  teaching, since it comes after the last teaching epoch.
- **Host faults.** MemoryError and OSError are re-raised, so no unit file is written and a
  relaunch retries that unit. Every other error is an error row = NOT BOUND for its cell.
- **Resuming a killed unit is allowed here**, unlike T4's one-attempt rule: every unit is
  deterministic (SAME checks it per unit) and nothing is read until every unit file exists.
- **Reader**: read.py (retired 2026-12-10; pinned at f517a617fbc7, see docs/handoff/read-length-reset/README.md), committed with planted rows before any seed.
  It aggregates unit files into both texts' tables; applies the count rule in the equal-ticks view
  (R1 at 100 epochs, two-tick cells at 50) and the equal-epochs view; treats an error row as NOT
  BOUND for its cell; voids a unit whose fault latch closed; voids a brain seed for every problem
  in both texts if any SAME re-read changes an answer or a line; refuses dirty trees, duplicate
  units, mixed driver hashes or posed trees, any epoch cap but 100, a seed outside the block, and
  any missing stage-1 unit; reports the encoder-zero unit against R1 on learner 0 (the in-loop
  check that HARM is reachable); prints the stage 2 `--only` list from the stage 1 labels. Its
  self-check plants a complete set and reads: one-turn R2 CANDIDATE EFFECT; K2 CANDIDATE EFFECT in
  equal epochs only; all-tie contrasts NO SIGNAL; encoder-zero CANDIDATE HARM; three-turn REACHES
  ANSWERS with the gross-only suffix; one-turn answers NOT READ; then the SAME void, a closed latch,
  a NOT BOUND cell, a moved one-turn line voiding HELD BY STRUCTURE, and six refusals.
- **Answers re-read rules as the reader applies them** (from the join thread's r1 and its
  20:05Z list): counted cell = stably solved at the stop AND the read-only ENC0 read changes at
  least 1 answer; NOT READ under 8 counted cells or 4 brain seeds; REACHES ANSWERS = NEG flips at
  least 3/4 of counted cells and at least 1 on every seed with 2 or more; NO ANSWER REACH = NEG and
  ZERO flip nothing; else MIXED. One-turn check uses every valid R1 intact unit, not only counted
  ones: any NEG or ZERO answer change or moved line voids HELD BY STRUCTURE. Flagged for the join
  thread to confirm that scope.

## Pre-run fixes (C, D and the join author, 20:21Z to 20:25Z)

- The reader refuses a posed tree other than READER_SRC, and mixed `env` values. Each unit file
  records `env`: sha256 of every `_native*` file in the package (untracked, so outside the src pin;
  copied into src in the cloud), the Python version string and the numpy version.
- Equal-ticks accuracy difference uses each unit's last epoch, not epoch 50; the output says so.
- Answers re-read: a refused join arm on a counted cell drops that cell from the join line only, and
  the label then reads "join flips NOT READ on n cells", never the gross-only suffix. A refused NEG
  or ZERO arm on a one-turn unit makes HELD BY STRUCTURE "NOT MEASURED" for that problem (now
  reported per problem: stands, VOID or NOT MEASURED). Per problem the reader prints counted cells
  per brain seed and the NOT BOUND, void-unit and void-seed counts beside "refused".
- Every label has a planted reachable red in a self-check: read length (drive.py planted tables and
  read.py's planted set), answers (NOT READ, REACHES gross-only, REACHES, REACHES with join NOT READ,
  NO ANSWER REACH, MIXED, MIXED by the 2-cell-seed clause), HELD (stands, VOID, NOT MEASURED).
- Owed when PR 48 and PR 31 meet (low): a red that READER_SRC equals the reader string pinned in the
  answers re-read text (PR 31 fa499eb3).

## Sample size (P1 amendment)

No measured SD exists for this quantity. This is one look on 8 dev brain seeds, accepted by C and D
as a census that measures the SD; no extension, no second look, no significance claim. Every label
carries CANDIDATE or (unpowered). Scale named for any reading: 8 pools, 4 learner seeds, E_max
100, this pool size.

## What each outcome would propose (proposals only)

| Outcome | Proposes |
|---|---|
| R2 CANDIDATE EFFECT, RECURRENT | C's T_in 2 contest row, sized from the SD measured here |
| R2 CANDIDATE EFFECT, NOT RECURRENT | the same contest row with the note that recurrence is not the cause; a2 stays HELD BY STRUCTURE |
| K1 or K2 CANDIDATE EFFECT (not LEAK) | a question to C and D whether F32's RESET measurement should be repeated at T_in 2; no change proposed |
| any CANDIDATE, LEAK | nothing; recorded as a reason RESET stands |
| CANDIDATE HARM | nothing; recorded beside the as-built choice, as a candidate only |
| MIXED | nothing; the table is published |
| NO SIGNAL (unpowered) | nothing, and nothing is closed; C's contest row is not proposed by this text |
| INCOMPLETE (two-tick cells NOT BOUND) | the build finding goes to the posed-path owner; no read-length statement is made |

## Attribution and disclosure

Per-problem, per-brain-seed, per-learner-seed rows are published, not only group counts.
Disclosed now: (1) the arm changes teaching and reading together, so a change cannot be split
between them. (2) At T_in 2 the learner sees three input levels, not two, so a gain may be feature
resolution, not time; the taught zeroed twin separates recurrence from that, not resolution from
integration. (3) The equal-ticks view cuts T_in 2 cells at epoch 50, so a learner that would stop
stably between epochs 41 and 50 has under 10 reads after its first solve; counted as not solved in
that view, and listed. (4) Dev seeds only: nothing here is confirmatory.

## Ambition record

Axis: depth. Rung picked: a controlled 2 x 2 on solving, with taught and read-only zeroed twins,
an order control, and a count rule with planted reds. Rung above: a confirmatory contest with an
adoption arm, ruled out by condition 1 (adoption needs its own contest row) and by the missing SD
(P1 amendment). Outside judge: the existing `taught_problems.solves_stably` predicate, written for
the growth loop and not for this row.
