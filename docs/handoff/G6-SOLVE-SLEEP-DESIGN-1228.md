# G6 (c) and (e): a solve asks for sleep, and longer sleep in stages. Design r2, 2026-12-28

**ENDED for (c), 2026-12-28: REFUSED, see section 6. The live input described in section 2 was built, reviewed and taken out
again (648bde96 and its revert). The harness and part (e) stay, off by default.**

For reviewers A and B (design), then E and F (code). Base: batch 15's head 3f7104b2b. Everything is off by default.
No fresh seed. Contract: specs/022 evidence/g6-sleep-durable-memory.md 2.5, 2.7, A4 (c) and (e).
Out of scope: `g6_*.py`, `sleep_pruner_census.py`, `sleep_mask_apply.py`, the practice block at the end of `Brain.tick`.
r2 = r1 with A's and B's answers of 2026-12-28 (05:00-05:02Z) built in; section 5 lists them as dated lines.

## 1. What I checked first (3f7104b2b)
- `GrowthLoop(solved_sink=)` is called once per solve, after the save. In src nobody passed a sink, and `Grower` and
  `Brain` had none, so the harness's "solve" arm could only be given a hand-made list of ticks. MISSING, as listed.
- `campaign_c` had four arms: solve was not one of them.
- FOUND: the harness's own lesson plan (`BurstWorkload`) can't run on a brain that saves, the default of
  `run_seed_arm`: `interact` is refused ("persistent learner effect requires the common R2 boundary"). A3 says so
  too. So no arm of (c) ran as registered.
- Staged sleep: one length only (320 presentations), one fixed shuffled order (REM last), and one save for a whole bout. A
  bout can't stop part way and go on in another process. MISSING, as listed.
- FOUND: an ordinary night has no replay since 2026-10-13, so moving a night can't help memory (A4 (c) asks for a
  "lawful sleep-learning carrier"). Until a night carries something, (c)'s oracle can't beat the clock and (c) ends REFUSED.

## 2. Part (c): the request
**Sink.** `Grower.solved_sink = None`. `Grower.pose` hands it to a loop that has no sink of its own. No other change in growth.

**Harness** (`instruments/sleep_pressure.py`). `SolveRequests`: its `sink` takes the grower's real solves, and the arm asks
for sleep at the next tick. A list of ticks still works (a fixed trace). A solve arm in which nothing was solved is
refused: it is the clock arm. `run_seed_arm(..., workload=)` takes a lesson plan that poses a problem; the same plan runs
in every arm, so only the request differs. `campaign_c(..., solve=True)` adds the fifth arm. `night(brain, k)` runs at
the k-th sleep onset, in every arm alike: the place for the carrier (section 4).

**Live input, `make_brain(sleep_on_solve=True)`, default False. Its own last commit.** One scheduler: the clock is never moved.
- A solve at a wake tick reads the clock's next night off a COPY of the clock: its start S and length N.
- The next tick t falls asleep and sleeps N ticks. From t+N to S+N the brain is awake: that night was moved, not added.
  Then the clock decides again. This is `Rescheduler`'s rule, so sleep ticks and nights stay equal.
- Absorbed (counted, nothing else): asked while asleep, asked again before S+N, or when t is S itself.
- The moved night is written with the clock's record at sleep onset and at close, so a restart in the middle goes on
  with it, and a restart in the clock's old night wakes up awake. A kill between the solve and the next onset loses the
  request; the clock's own night still comes. The key is written only until S+N.
- What moves is SLEEP and all that a night does. The body-temperature set point and the daily baseline follow the
  clock's phase, not sleep, so they stay at the old time.
- `state()["sleep_on_solve"]` shows asked, absorbed and the moved night. Off: no key, no changed byte.
- A brain made without the switch still finishes a moved night that it finds in the record.
- Only a grow loop's solve asks. A problem marked solved without a loop (G9's `_g9_apply_source`) does not.
- Problems solved by night practice are solved asleep, so their request is absorbed.

**Tests.** `tests/test_sleep_pressure.py`: a real grower solve makes the request tick, budgets equal (C12), no solve refused,
the fifth arm; the lesson plan (section 5, Q4). `tests/test_sleep_on_solve.py`: the live brain and the harness make one plan
from the same real solve (C13), and on 200 random clocks; one planted extra sleep tick refused; both restarts; each onset's
work once, at the moved time only; absorbed asks; a malformed moved night; off.
Checked once by hand, not a test: 50 ticks with a lesson, a real solve, two nights and a restart leave 214 saved records,
byte for byte those of the base (frozen clock and ids; the base twice as control).

## 3. Part (e): longer sleep
**REMOVED on 2027-01-01: see section 7. The text below describes the code as it was at 71996d0e5.**

**Night in parts** (`engine/staged_sleep_bout.py`). `run_night(brain, stages, rng_seed=, stop=)` cuts the stage list before
each `flat` stage and where another stage follows a REM stage. Each part is one ordinary saved bout (`run_bout`), with its own
seed `rng_seed * 1000 + part`. No new record kind, no new payload profile, no change to the redo.
- `stop()` is asked before each part. A new process calls the same `run_night`: it reads the saved bouts, sees how many parts
  of this night are done and does the rest. A kill inside a part is redone at boot by the existing redo.
- Position = the saved bouts; random draws = the part's seed; traces = the learner's checkpoint plus redo. Pending candidates: none
  exist (a structural budget is still refused).
- Refused by name: `NIGHT_TAUGHT_INTO` (a lesson or a turn after the first part: it is another night now),
  `NIGHT_OUT_OF_ORDER`, and `NIGHT_MOVED`: at each part's start the learner's digests must equal those the last part
  left. A finished night called again does nothing.
- LIMIT (reviewer F): one ordinary SLEEPING tick between two parts moves the rewirer, whose digest is compared, so the rest
  of that night is NIGHT_MOVED for good. Wake ticks do no harm. A night can therefore be gone on with only if the brain does
  not sleep in between. No planned read ticks between parts; live nights in parts would need a new ruling on this check.
- Difference from one long bout: REM recombines only what its own part has replayed. STAGED-MEDIUM-ONEBOUT shows it.

**Arms** (`instruments/sleep_length_arms.py`, practice only, no verdict table). One cycle = NREM 32, REM 16, NREM 32.

| length | cycles | presentations | of them teaching |
|---|---|---|---|
| short | 1 | 80 | 64 |
| medium | 4 | 320 | 256 |
| long | 16 | 1,280 | 1,024 |

- Per length: STAGED; FLAT (as many presentations, all teaching); FLATN (as many TEACHING presentations as STAGED);
  SHUFFLED (STAGED's own stages in a seeded random order, NREM first, or REM has nothing to work on). FLAT and FLATN are
  cut into as many parts as STAGED. Plus NONE, STAGED-*-STOPPED and STAGED-*-KILLED per length, and the one bout: 20 arms.
- EQUAL WORK is within a length, counted by a wrapper that doesn't use the runner's own numbers. No filler: a longer night
  replays more, so "longer is better" may only be read as "more replay is better".
- A taught presentation the learner answers wrongly writes twice (right answer up, wrong one down), so work is counted in
  presentations. Writes, weight change, CPU and wall time, parts and each REM stage's pool are printed per arm.
- STOPPED ends its process after the first part, KILLED ends it without closing; a second process does the rest. Weights
  and answers must equal STAGED exactly, or the set of records is faulty.
- If FLAT is at the ceiling, the reading says nothing about stages.
- Teaching, held-out texts, restore and scoring are R3's own functions (`sleep_plasticity_ab`), so the one-owner rule holds.
- Practice seeds: R3's exposed 16000-16007.

## 4. The order of the reads (fixed before any of them)
1. The length arms on 16000-16007. (c)'s carrier = the shortest night that beats NONE on held-out right answers by R3's
   superiority rule over the 8 seeds; FLAT, unless STAGED beats FLAT too. It is chosen on practice seeds, so its gain is
   never quoted as a result.
2. No length beats NONE: (c) ends REFUSED "for this workload and these lengths, on 8 practice seeds", with the mean gain
   and the spread. If NONE is near the ceiling, the text says that the workload left no room.
3. Else the carrier runs at every night's onset, in every arm alike, in the harness only; live replay is Luan's. Oracle
   against clock on (c)'s dev block 12201-12208. The result goes to A and B before any other seed.
4. The deciding run uses the carrier that the G6 thread's lake-replay test adopts, if there is one by then.

**Written down before step 3's run (2026-12-28, A's and B's conditions).** Step 1 gave FLAT-SHORT (80 presentations, 2 parts),
accepted by A and B after their own recount.
- Room: if the CLOCK arm's pooled right answers are 95% or more, the reading is "no room to show a benefit", not "the oracle
  doesn't help".
- One run. No change of carrier, length or lesson plan after it, whatever it shows. With no difference, the text names the short
  night as one possible reason; no second carrier is tried on 12201-12208.
- Nights, parts and presentations are counted per arm and must be equal in both. A night that ends NIGHT_MOVED or with fewer
  parts than planned is a fault, listed by seed and arm; that seed isn't read until its cause is named.
- "Oracle beats clock" = `decide_c`'s own contrast (C11) on the 8 seeds.

**Step 3's result (2026-12-28, practice, 12201-12208, code 5bea5b5d9; records in `g6-solve-sleep-1228/oracle-clock/`).** 16 runs,
no fault; nights, parts, presentations and sleep ticks are equal in both arms on every seed, and the oracle moved 9 nights in
each. Pooled right answers: clock 55.6%, oracle 54.3%, so there was room. Oracle minus clock: mean -1.2 points, t -0.76, 3 seeds
up, 4 down, 1 even; 95% interval -5.0 to +2.6 points. The oracle does not beat the clock. The short night is one possible reason.
What follows is in section 6.

## 5. Dated lines (2026-12-28, ruled by A and B before any read)
- **Q1, the live input.** It may LAND switched off, as its own last commit. It is switched on only after (c)'s deciding test
  AND Luan's yes. It is reverted if (c) ends REFUSED, or on 2027-02-28 without a pass. Owner: the thread "Let solved problems
  ask for sleep".
- **Q2, equal work.** Within a length, no filler; FLATN added.
- **Q3, a night in parts.** Yes, with the digest check at each part's start and the medium night as ONE bout beside it.
- **Q4, the lesson plan's door.** `BurstWorkload` teaches through `learn_turn` in place of `interact`: a change of door, not of
  lessons. Tested: both doors leave equal weights where both work; every repeat of a burst still teaches; the lesson count is
  the registered one, in the registered order, under every arm's plan; the retention read writes nothing.
- **Q5, a carrier.** Yes, harness only, in section 4's order.

## 6. How (c) ended (A's and B's ruling, 2026-12-28, on 99896efb3)
- **(c) ends REFUSED** by C11, for this workload and the short flat night, on 8 practice seeds. 12211-12218 stay shut.
- It means "this workload shows no gain from timing", not "asking for sleep doesn't help": the solve arm itself was never run as
  a test. A gain of up to about 2.6 points is not excluded, and the short night is one possible reason.
- It is not a powered null, so P8 deletes nothing by it. The owner's rule in P4d, that a solve asks the one scheduler for
  sleep, stands and stays UNBUILT. Owner: the thread "Let solved problems ask for sleep". Date: 2027-02-28.
- (c) opens again only with a new text that says what is different: a carrier that a test of its own has adopted (the lake replay is
  parked until that date) and a workload in which WHEN a night comes can matter, shown first by an oracle that beats the clock
  on practice seeds.
- The live input is reverted. Kept, off by default, with owner and date (2027-02-28): the harness with its fifth arm and the
  grower's sink that feeds it, the lesson plan's repair, `run_night` and the length arms. `run_night` has no user but the arms,
  and is deleted on that date unless (e) or a live night uses it.
- Length arms, how to report them: practice, 8 used seeds. A night that replays helps memory here. Stages and longer nights were
  not shown to help, with room for only 2.75 of 20. STAGED's margin is below FLAT's on 8 of 8 seeds at short and at medium, and
  slightly above at long (7 of 8); medium's margin is above short's on 8 of 8. The gain over NONE is never quoted as a result.

## 7. What was removed, and why (A and B, 2027-01-01)
- REMOVED: `run_night` with its helpers, `sleep_length_arms`, and their tests. They went because nothing uses them, not because
  they failed: with room for 2.75 of 20, the length arms can't show that longer sleep doesn't help.
- The owner's longer sleep (POLICIES P4d: sleep "lasts longer to rewire the entire brain") stays OPEN and UNBUILT in row G6, part
  (e). Owner: the thread "Let solved problems ask for sleep".
- To take the code back: commit 71996d0e5 (on main since batch 19). The scripts and commands in `g6-solve-sleep-1228/` run there.
- KEPT to 2027-06-30: `Grower.solved_sink`, `SolveRequests` and the harness's solve arm. P4d's rule, that a solve asks the one
  scheduler for sleep, stands unbuilt, and the sink is its only producer. Earlier end: if lake replay is given up, or another
  carrier fails its test, all three go with the next removal; the rule stays in the policies as unbuilt.
- (c) stays REFUSED, and 12211-12218 stay shut.
