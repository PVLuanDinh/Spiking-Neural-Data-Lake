# G10 pilot, STAGE 0: result (2026-12-05)

> **Every number here is STAGE 0.** Nothing is pinned into the campaign from it. It reads no claim contrast.
> It does NOT satisfy the live-knob gate of `g10-prereg-DRAFT.md` section 2b (d). UNCERTIFIED; no battery run.

- Reading rules: `g10-prereg-DRAFT.md` section 8a, written and pushed before the run (PR 28 at `1422d7c`).
- Instrument: `instruments/g10_stage0.py` on draft PR 44 at `776e04a`. Run in the cloud container (4 cores), one
  seed at a time, each on its own throwaway home. Seeds 48210-48217 (board line 67); reserve 48218-48225 unused.
- Rows: `g10-stage0/rows.jsonl` (8 rows, one per seed).

## Sample size (P1)

Eight seeds, fixed before the run by section 8a. Stage 0 sizes nothing and tests nothing: it prints prices,
an A/A difference and a per-seed yes/no. No interval or test is computed.

- measured SD: none is computed or used (no contrast is read).
- effect: none is claimed or sized.
- target: 8 seeds, fixed before the run.
- looks: one.
- spending: none (no test is made, so no alpha is spent).
- futility: none; the one stopping action was "no seed moved", which did not occur.
- cap: 8 seeds; the 8 reserve seeds were not used.

## What was read, by the written rules

**1. A/A (the same settings on both sides).** The difference in mean KEEP cost was exactly 0 on all 8 seeds.
Provisional stage 0 margin, by the rule: 0, with strict "lower". It is repeated on the stream.

**2. Does the readout learning rate move the KEEP cost between the ends of its range (0.02 against 0.20)?**
By the rule (difference above the A/A margin): YES on 6 of 8 seeds (48212 to 48217), NO on 2 (48210, 48211).
So the "report at once" action (no seed moved) is not triggered.

| seed | mean KEEP cost at 0.02 | at 0.20 | lower at |
|---|---|---|---|
| 48210 | 221.3 | 221.3 | tie |
| 48211 | 221.3 | 221.3 | tie |
| 48212 | 216.0 | 293.3 | 0.02 |
| 48213 | 218.7 | 229.3 | 0.02 |
| 48214 | 224.0 | 218.7 | 0.20 |
| 48215 | 224.0 | 229.3 | 0.02 |
| 48216 | 218.7 | 226.7 | 0.02 |
| 48217 | 237.3 | 221.3 | 0.20 |

**3. Positive control: which problems this learner solves at all.** This is the finding that matters most.
On every seed, only ONE of the six problems used was solved within the cap of 320 presentations: KEEP problem
`i.S0C0`. Unsolved at the cap on all 8 seeds: KEEP `i.S1C0` and `ii.twin`, TRAIN `i.S0C1` (and the fork's
`i.S1C1` is not scored), EXAM `U`. So two of the three KEEP problems contributed a constant 320 to every mean,
and all the movement in the table comes from one problem. The direction is mixed (0.02 lower on 4 seeds, 0.20
lower on 2), so stage 0 shows that the rate changes how fast `i.S0C0` is learned, and does NOT show that one
end of the range is better.

**4. Price (lower bounds: sittings teach the bare learner, no growth; cloud container, not the owner's machine).**

| piece | mean | range |
|---|---|---|
| one generation (wake, one TRAIN problem to its budget, sleep) plus one EXAM sitting | 11.0 s | 10.0 to 11.4 s |
| one keep comparison (two forks, six sittings, their copies) | 40.8 s | 38.2 to 44.0 s |
| one home copy with its two hashes | 0.04 s | 0.03 to 0.05 s |
| the home on disk | 16.5 MB | |
| examinee CPU per sitting | 4.8 s | up to 6.1 s |

Ticks on one seed: training 1,100, selection 7,728 (two comparisons). A fork's generation asked 760 replay
ticks. One arm-generation with one decision is about 52 s here.

## What follows, and what does not

- The eleven taught problems are now EXPOSED for G10.
- For the generator's contract: a KEEP or EXAM problem the learner cannot solve inside the cap carries no
  information. The positive control (solvable by this learner) is not a formality; at stage 0 it failed for five
  of six problems. The families must be graded so that most problems are solved inside the cap at some rate in
  the range.
- Not shown: that the rate has a best value, that a planted shift moves it, any keep rate, any power. Those need
  the stream.
