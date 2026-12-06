# G10 row 3, one-sitting read: P-R2 under the grow-when-slow trigger (stream check owed), 2026-12-06

Status: fixture look, not a measurement. Testbed learner only. It fills no rung and claims nothing. **Stream
check owed** (criteria g10-row3-distance-half-CRITERIA-2026-12-06.md, r3 L2). Under that ruling this note
states **no label**. It reports the count only.

Dated finding, repeated as L2 requires (row 2, signed): **per-sitting gains did not compose.** One sitting's
shortening says nothing about a stream.

## What ran

- Instrument at PR 44 742a5b0d (`row3run OUT SEED WORLD`), on the 12 screen sittings (positions 1-12 of stream
  B) of fixture seed 7 / world 0 and fixture seed 8900 / world 1 = 24 sittings. Seven arms per sitting:
  - FULL;
  - J (ei+cons.off);
  - J+X (P-R2 units, learning);
  - J+S (the same units, outputs held at 0);
  - J+O (oracle, halfway to W2);
  - PC1 (hand-built units, planted outputs held);
  - PC2 (the same units, learning from 0).
- Rows: g10-row3-one-sitting/rows.jsonl. Reading: g10-row3-one-sitting/reading.json (`readrow3` against
  g10-cumulative-part-off/rows.jsonl).
- **Admission path and why this read stands.** The run admitted units through growth_campaign's one-problem
  ArmLearner port. A+B then ruled that units go on the instrument's own learner directly. That is built at
  PR 44 1736fb51 (`direct_admit`). The parity red passes, so the read stands as is:
  - the state at admission (port and weights) is byte-identical to the port path on a single problem;
  - the same six teaching epochs give the same reads and the same final state.

  Three further reds pass:
  - same code: one make_admission and one admit_rows call per batch, and the same clip;
  - carry: earlier units are bit-identical across a second problem's batch, and harm stays within the clip;
  - scope: the admitter refuses any learner the instrument did not build.

  The parity and carry reds were mutation-checked. Also checked: the four unit arms on seed 11, sitting 3 (not
  a run seed) give byte-identical outputs at 742a5b0d and at 1736fb51.

## Checks (all pass)

- FULL and J reproduce the cumulative read's costs on all 24 sittings.
- J+S outputs stayed at 0.
- No unit's input weights moved.
- No crash.
- No PC unit was refused or clipped, so the bound was not too tight for the control.

## Counts

| | value |
|---|---|
| PC-1 met (cost below J) | 24 / 24 (PC1 cost 4 = one pass on every sitting) |
| sittings with at least one admitted unit (readable) | 24 / 24 (7-8 of k = 9 admitted; 1-2 refused as inactive; 0 for zero slack) |
| shortened (J+X at least 4 below FULL and at least 4 below J+S) | **3 / 24** (7/2, 7/8, 7/12); the share is 21 |
| earlier items lost, any unit arm, end or worst epoch | 0 |
| held answers changed after hold | none |
| held margin minus save margin, J+X, smallest per sitting | 0.000148 to 0.116 (all positive) |

Costs in presentations, one row per sitting:

| arm | range | notes |
|---|---|---|
| FULL | 24-96 | |
| J | 16-24 | |
| J+X | 16-28 | vs J: 4 fewer on 3 sittings, equal on 15, 4 more on 6 |
| J+S | equal to J on all 24 | |
| J+O | 8-12 | |
| PC2 | 12-24 | |

Nearly all of FULL minus J+X is J's own gain (the step half). The units add almost nothing beyond J. J's figure
is a one-sitting report only and decides nothing.

## Control size beside k

The control needs 2-3 hand-built units per sitting (one per item answered wrong), against k = 9. No sitting
needs more units than the arm is allowed (`control_exceeds_k` is empty). So a shortening count this low cannot
be put down to too small a budget.

## Observations, reported and judged nowhere

- **The clip binds hard.** In J+X it scaled unit outputs 87-396 times per sitting. Each unit's worst harm over
  its bound reads 1.0000000000000004 on its binding item: the units are held at their bound. The 4e-16 over 1
  is floating-point rounding in the clip's one sign-preserving factor. Every held margin stayed above its save
  margin (smallest 0.000148), and no held answer changed. A reading of why the units add little: the bound
  that keeps held items safe leaves their outputs too small to move the new problem. That is a reading, not
  tested.
- PC-1 shows the read can see a one-pass gain on every sitting. PC-2 (the same exact units, learning) reaches
  12-24, close to J. Learned outputs under the same clip do not reach the planted ones.

## Question for A+B (before the stream build)

The criteria's stream check section runs the stream "if SHORTENS THE DISTANCE HALF is met". The one-sitting
count is 3 / 24 against a share of 21. Under L2 no label is stated, so it is open whether the stream check still
runs or is moot. The Sample size section names NO SHORTENING SHOWN as the futility that closes row 3's
extra-units form. The author builds nothing for the stream until A+B rule on this.
