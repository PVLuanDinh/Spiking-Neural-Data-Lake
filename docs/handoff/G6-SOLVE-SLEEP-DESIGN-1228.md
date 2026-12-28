# G6 (c) and (e): a solve asks for sleep, and longer sleep in stages. Design r1, 2026-12-28

For reviewers A and B (design), then E and F (code). Base: batch 15's head 3f7104b2b. Everything is off by default.
No fresh seed. Contract: specs/022 evidence/g6-sleep-durable-memory.md 2.5, 2.7, A4 (c) and (e).
Out of scope: `g6_*.py`, `sleep_pruner_census.py`, `sleep_mask_apply.py`, the practice block at the end of `Brain.tick`.

## 1. What I checked first (3f7104b2b)
- `GrowthLoop(solved_sink=)` is called once per solve, after the save. In src nobody passes a sink, and `Grower` and
  `Brain` have none. So the harness's "solve" arm can only be given a hand-made list of ticks. MISSING, as listed.
- `campaign_c` has four arms: solve is not one of them.
- FOUND: the harness's own lesson plan (`BurstWorkload`) can't run on a brain that saves, which is the default of
  `run_seed_arm`: `interact` is refused ("persistent learner effect requires the common R2 boundary"). A3 says so
  too. So today no arm of (c) runs as registered.
- Staged sleep: one length only (320 presentations), one fixed shuffled order (REM last), and one save for a whole bout. A
  bout can't stop part way and go on in another process. MISSING, as listed.
- FOUND: an ordinary night has no replay since 2026-10-13, so moving a night can't help memory (A4 (c) asks for a
  "lawful sleep-learning carrier"). Until a night carries something, (c)'s oracle can't beat the clock and (c) ends REFUSED.

## 2. Part (c): the request
**Sink.** `Grower.solved_sink = None`. `Grower.pose` hands it to a loop that has no sink of its own. No other change in growth.

**Harness.** `SolveRequests`: its `sink` takes the grower's real solves, and the arm asks for sleep at the next tick.
A list of ticks still works (a fixed trace). A solve arm in which nothing was solved is refused: it is the clock arm.
`run_seed_arm(..., workload=)` takes a lesson plan that poses a problem; the same plan runs in every arm, so only the
request differs. `campaign_c(..., solve=True)` adds the fifth arm.

**Live input, `make_brain(sleep_on_solve=True)`, default False.** One scheduler: the clock is never moved.
- A solve at a wake tick reads the clock's next night off a COPY of the clock: its start S and length N.
- The next tick t falls asleep and sleeps N ticks. From t+N to S+N the brain is awake: that night was moved, not added.
  Then the clock decides again. This is `Rescheduler`'s rule, so sleep ticks and nights stay equal.
- Absorbed (counted, nothing else): asked while asleep, asked again before S+N, or when t is S itself.
- The moved night is written with the clock's record at sleep onset and at close, so a restart in the middle goes on
  with it. A kill between the solve and the next onset loses the request; the clock's own night still comes.
- `state()["sleep_on_solve"]` shows asked, absorbed and the moved night. Off: no key, no changed byte.
- Problems solved by night practice are solved asleep, so their request is absorbed.
- P3 disposition: no live caller, owner this thread, expires 2027-02-28. The live brain gets it only by Luan's yes.

**Tests that fail without it.** Real grower solve on a real brain gives the request tick; harness plan == live brain's
sleep/wake for the same solves (C13); budgets equal (C12) with one planted extra tick refused; restart in the middle of a
moved night == uninterrupted twin; off == base; solve arm with no solve refused.

## 3. Part (e): longer sleep
**Night in parts** (`engine/staged_sleep_bout.py`). `run_night(brain, stages, rng_seed=, stop=)` cuts the stage list
where an NREM (or flat) stage follows a REM stage. Each part is one ordinary saved bout (`run_bout`), with its own seed
`rng_seed * 1000 + part`. No new record kind, no new payload profile, no change to the redo.
- `stop()` is asked between parts. A new process calls the same `run_night`: it reads the saved bouts, sees how many parts of
  this night are done and does the rest. A kill inside a part is redone at boot by the existing redo.
- Position = the saved bouts; random draws = the part's seed; traces = the learner's checkpoint plus redo. Pending candidates: none
  exist (a structural budget is still refused).
- Refused by name: a lesson or a turn after the first part (`NIGHT_TAUGHT_INTO`: it is another night now), and
  a night whose parts aren't in order. A finished night called again does nothing.
- Difference from one long bout: REM recombines only what its own part has replayed.

**Arms** (`instruments/sleep_length_arms.py`, practice only, no verdict table). One cycle = NREM 32, REM 16, NREM 32.
| length | cycles | sleep presentations | filler |
|---|---|---|---|
| short | 1 | 80 | 1,200 |
| medium | 4 | 320 | 960 |
| long | 16 | 1,280 | 0 |

- EQUAL WORK: every arm does 1,280 forward presentations. Filler = the learner answers replayable texts with learning off, and a
  digest shows that nothing changed. Counted by a wrapper that doesn't rely on the runner's own numbers.
- Per length: STAGED; FLAT (one kind of stage, cut into parts of the same sizes); SHUFFLED (the night's own stages in a
  seeded random order that differs from STAGED). The first stage of a night must be NREM, else REM has nothing to work on.
  For short there is only one such order.
- NONE (all filler). STAGED-STOPPED per length with at least two parts: ended after its first part, continued in a new
  process; weights and answers must equal STAGED exactly.
- Teaching, held-out texts, restore and scoring are R3's own functions (`sleep_plasticity_ab`), so the one-owner rule holds.
- Practice seeds: R3's exposed 16000-16007.

## 4. Questions for A and B
1. May the live input be BUILT now, off by default? The contract puts the live wire after (c)'s deciding test (P4). My
   reading: built and off is allowed, switched on is not. Recommended: yes.
2. Filler as "equal work" across lengths, with FLAT and SHUFFLED inside each length. Recommended: yes.
3. A night saved in parts, REM limited to its own part. Recommended: yes. The other way (one RNG and one pool across the night) needs a
   new record profile.
4. `BurstWorkload` teaches through `learn_turn` (the saved path) in place of `interact`, so (c) can run at all. It changes the
   registered lesson plan's door, not its lessons. Recommended: yes, with a dated line.
5. NOT built, needs your word: a night in (c) carries one staged bout, so that WHEN it comes can matter. Recommended as the next
   step: `run_night` with the short length at each night's onset, in every arm alike.
