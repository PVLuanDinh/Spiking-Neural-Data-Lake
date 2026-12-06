# G10 row 3, one-sitting read: P-R2 under the grow-when-slow trigger, 2026-12-06

**SIGNED READING (A+B, Dec 6 01:07Z, both recomputed the rows at 2289cc2a): NO SHORTENING SHOWN by the written
rule, and not blind** (PC-1 met 24/24; the control needs 2-3 units against k = 9). Scale (P8, B): the testbed
learner, stream B (reused words), k = 9, 24 sittings on 2 fixture seeds, under P-R2's per-item bound. The
stream check is MOOT (both): the futility clause closes row 3's extra-units form. Direct admission (PR 44
1736fb51) confirmed by both; the read stands as run. The text below the observations section is as first
written, with the reviewers' corrections folded where marked.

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

## Observations, reported and judged nowhere (CORRECTED from the rows, A+B Dec 6 01:07Z)

These are observations, not tested claims. The first wording ("the safety bound leaves outputs too small to
help") is withdrawn.

- **The admitted J+X units are not selective.** 168 of the 181 admitted units fire on every held item: their
  overlap count is 4 x position, all held items at that sitting. Of the other 13, 11 overlap no held item (seed
  7, sittings 1-10 and 12, one each) and are never clipped. 7/11 has 2 units that overlap 2 of its 44 held
  items (30 and 2 clips). (Count corrected from 12 to 11 by A+B, Dec 6 01:10Z.) "Not selective" (the cause)
  and "too weak under the bound" (the consequence) do not conflict; both stand. On reused
  words a unit that fires on every held item must be held to that item's bound, so the clip has to bind.
- **The bound is not tight in general.** The PC units fire on no held text by construction, are never clipped
  and were never refused. So a fix that stays within the bound exists on every sitting.
- **Learning speed is a second limit.** PC2 is the same selective, unclipped units learning from 0, and it
  still costs 12-24, about what J costs. PC1, with planted outputs, costs 4.
- A's sentence: "The clip bound on every sitting (87-396 scalings). The oracle arm J+O, moved halfway to the
  nearest setting, costs 8-12 against J's 16-24, about fresh cost; so the distance half is real and reachable in
  principle."
- **Tolerance (red, PR 44 761e97a0).** Each unit's worst harm over its bound reads at most 1.0000000000000004,
  which is 2 ulps of rounding in the clip's factor. The reading now REFUSES any unit above 1 + 8 eps (A's
  form), so a real overshoot still fails. The signed rows re-read unchanged under the check.

## Question for A+B (before the stream build): ANSWERED, stream check MOOT (both)

The criteria's stream check section runs the stream "if SHORTENS THE DISTANCE HALF is met". The one-sitting
count is 3 / 24 against a share of 21. Under L2 no label is stated, so it is open whether the stream check still
runs or is moot. The Sample size section names NO SHORTENING SHOWN as the futility that closes row 3's
extra-units form. The author builds nothing for the stream until A+B rule on this.
