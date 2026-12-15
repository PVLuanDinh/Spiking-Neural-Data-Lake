# G10 stabilizer attribution read: result (Dec 5)

Criteria r1: g10-stabilizer-attribution-CRITERIA-2026-12-05.md (PR 28 4edbb4fc, plus the relative-tolerance
red fold), confirmed by reviewers A+B for the run. Build: PR 44 b771850a, red fold 490852e7 (`attr5`,
`readattr5`). Run once on the 24 screen sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under
`combined`, positions 1-12), each beside its fresh twin. Rows: g10-stabilizer-attribution/rows.jsonl; reading:
g10-stabilizer-attribution/reading.json. Fills no rung. Report only. Marginal per-deposit attribution from the
FULL trajectory: a named part never means "removing it gives back the step". SIGNED NOT RESOLVED by reviewers A and B (Dec 5 23:51Z; both recomputed, 0 mismatches).

## Checks

All pass on all 24, carried and fresh. Every FULL replay equals its live deposit to 1e-12. Put-back lines
are exactly 0.0 net on every variant. Every fork left the learner's digest unchanged. Step lines: "same
lines" on all 24. NACA is absent (keep 1.0).

## Table (by the written rule)

| named part (smallest carried-specific keep ratio, 10% tie band) | of 24 | without the exposed sitting (of 23) |
|---|---|---|
| ei | 13 | 13 |
| cons+ei | 6 | 6 |
| cons | 3 | 3 |
| cons+short | 2 | 1 |
| none single | 0 | 0 |

Label: NOT RESOLVED (no single named value reaches 21, with or without the exposed sitting). The edge rule
does not apply. B's losing position (20 of 23) is recorded; it decides nothing here.

Exposed sitting (seed 7, position 1): printed once while building as "cons+short" (keep ratios cons 0.70,
short 0.74, ei 0.90). The run gives the same values.

## PRE and POST kept apart

Keep ratio carried/fresh (<= 0.8 = carried-specific on that sitting):

| part | phase | carried-specific on | range |
|---|---|---|---|
| cons (Benna-Fusi consolidation) | POST, acts on the net | 24 of 24 | 0.56-0.74 |
| short (short-term release gain) | PRE, acts through the asked step | 23 of 24 | 0.64-0.82 |
| ei (E/I trim) | POST, acts on the net | 22 of 24 | 0.51-0.93 |
| homeo (homeostatic scaling) | POST | 0 (keep exactly 1.0; never fired in either arm) | 1.0 |
| meta (BCM gate) | PRE | 0 (keep exactly 1.0; never fired in either arm) | 1.0 |
| intr (intrinsic plasticity) | POST control, moves no weight | 0 | 1.0 |

Three parts treat the carried learner differently on nearly every sitting. The rule names only the smallest
ratio, which moves between ei and cons from sitting to sitting. The named set mixes PRE (short, 2 sittings)
and POST (ei, cons) parts. Split by the build's own ratio-of-sums: the asked step per deposit on F is about
0.85-0.9 of fresh's (PRE: short's factor carried 0.74-0.84 vs fresh 0.81-0.94). What survives of the asked step
on F (net over asked) is about half of fresh's (carried 0.38-0.62 vs fresh 0.83-0.96). POST shrinks the
carried free step more than PRE does.

## Reported beside, deciding nothing

- Homeostatic ceiling (A's question): the row drive is about 1.3 in both arms (carried 1.26-1.37, fresh
  1.28-1.38). The ceiling is about 4.0-4.2, set at problem 1 for carried. Scaling never fired in either arm. Held
  lines supply 0.09-0.28 of the carried drive. So held drive does not push the carried learner over the
  ceiling; homeostatic scaling is not carried-specific here. The reviewers' guess (a whole-row norm inflated by
  the held lines) is not supported for homeostatic scaling.
- E/I trim fires on 91-100% of carried deposits and on 0% of fresh deposits. Its factor is 0.967-0.996
  carried and exactly 1.0 fresh. Its size is set by the row drive, and the row drives are about equal. So
  the row's drive does not explain why it fires on the carried learner only. The remaining candidate is the
  E/I controller's own state, built up over the earlier problems (not measured). The trim multiplies the
  whole row, so on a free line it removes a share of the WEIGHT, not of the step (reading, not measured).
- Consolidation: in the fresh twin it accounts for the whole free-step loss (POST share 1.0, ei 0.0). In the
  carried sitting ei and cons share it, and the shares sum to 1.2-1.6 (interaction).
- Short-term gain fires (gain below 1) on 95-100% of carried deposits vs 50-82% fresh.
- Put-back's constant share: on every deposit every item has the same line classes active. Carried: 4
  always-on filler lines, 1 held word line, 1 free word line, 46 silent lines. Fresh: 4 filler lines, 2 free
  word lines, 46 silent. Eligibility depends only on spike timing, and lr, the teaching sign and the gain
  cancel in the share, so the share is fixed by line counts and the spike-time pattern. A model with one
  eligibility for all word lines predicts 0.873 carried from the fresh 0.7457, not the observed 0.8649. So the
  word lines of an item differ in eligibility (position in the code), not measured further.

## Reading (reviewers A+B, signed)

"Three parts are carried-specific on nearly every sitting (consolidation 24, short-term release 23, E/I trim
22 of 24), so a single name is not stable; the name moves between ei and cons because they share the loss
(shares sum to 1.2-1.6, so they overlap). POST does most of the shrinking: net over asked is 0.38-0.62
carried against 0.83-0.96 fresh. Homeostatic scaling never fires, so the whole-row inflated-norm guess is NOT
supported. E/I fires on 91-100% of carried deposits and on 0% of fresh at equal drive; the likely source is
E/I controller state built over earlier problems, not yet measured."

Next: the cumulative read (g10-cumulative-part-off-CRITERIA-2026-12-05.md, written before it runs).

## What the written rule opened

NOT RESOLVED: nothing opens without the reviewers. The criteria's own next step for a non-single outcome is a
cumulative read (one part off from the sitting's start) with its own criteria. Which parts it covers (ei,
cons, short; homeostatic scaling and BCM are out on these rows) is for A+B. Any stabilizer change that reaches
the live chat learner is Luan's own yes.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: a per-sitting named part (ratio 0.8, 10% tie
band). target: the 24 screen sittings. looks: one. spending: none. futility: NOT RESOLVED when no label reaches
21. cap: 2 seeds, 24 sittings.
