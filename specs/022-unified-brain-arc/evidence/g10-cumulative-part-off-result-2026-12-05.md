# G10 cumulative part-off read: result (Dec 5-6)

Criteria r1: g10-cumulative-part-off-CRITERIA-2026-12-05.md (PR 28 6111acd0 plus fold lines 7267ab1b),
confirmed by reviewers A+B for the run. Build: PR 44 f22e99b8, folds c88cb4b8 (`cum5`, `readcum5`). Run once
on the 24 screen sittings (fixture seeds 7 / world 0 and 8900 / world 1, stream B under `combined`, positions
1-12), every arm beside its fresh twin. Rows: g10-cumulative-part-off/rows.jsonl; reading:
g10-cumulative-part-off/reading.json. Fills no rung. Report only. SIGNED by reviewers A and B (Dec 6 00:06Z; both recomputed, exact match).

## Checks

All pass on all 24. Every arm started sitting i with the same digest. FULL reproduces the screen's carried
cost on every sitting. Held lines are exactly 0.0 net on every arm, carried and fresh. Every switched-off
part's state is unmoved, except consolidation's `_prev`, which put-back wrote on 4-10 entries per cons-off
sitting (counted; excluded by the criteria). ei.reset equals FULL in every fresh twin.

## Table (by the written rule)

Sittings meeting each level's per-sitting rule (all arms keep zero earlier items lost, at the end and at the
worst epoch, on all 24):

| arm | ROUTE (2x fresh + fresh check) | PARTIAL (half the excess + fresh check) | without the exposed sitting (ROUTE / PARTIAL, of 23) |
|---|---|---|---|
| ei.reset | 0 | 11 | 0 / 11 |
| ei.off | 0 | 11 | 0 / 11 |
| short.off | 1 | 2 | 0 / 1 |
| cons.off | 1 | 19 | 0 / 18 |
| ei+cons.off (joint, report-only ceiling) | 8 | 23 | 7 / 22 |
| all3.off (joint, report-only ceiling) | 11 | 20 | 11 / 20 |

Label: PARTIAL ei+cons.off, with 23 of 24 (22 of 23 without the exposed sitting). The edge rule (exactly 21
of 24 and 20 of 23) does not apply. B's losing position (20 of 23) is recorded; it decides nothing here. No
arm reaches ROUTE. No single arm reaches PARTIAL, so the joint arm is read (Z2).

What the written rule opens: a LIMITED row 2 that addresses the E/I and consolidation interaction jointly.
Its claim is "lowers the cost, step half", never "route". Row 3 (the distance half) may be drafted alongside;
drafting runs nothing. Never-forget limits apply: the row touches consolidation, so it needs a forward
retention read on the shared-weights stream first. cons.off here shows only within-sitting speed and loss,
never "consolidation can be weakened or dropped".

Exposed sitting (seed 7, position 1): named. Carried costs FULL 36, ei.reset 32, ei.off 32, short.off 24,
cons.off 20, ei+cons.off 20, all3.off 16 against fresh 12. The verdict is the same with and without it.

## Reading (reviewers A+B, signed)

"Switching off E/I trim and consolidation together for one sitting halves the carried excess on 23 of 24, with
nothing lost inside the sitting. cons.off alone does so on 19 (short of 21) and ei alone on 11. ei.reset equals
ei.off on 20 of 24, so E/I's carried effect is controller state built over earlier problems. Even with both
off, carried cost stays 1.7-6 times fresh; the distance half remains. 'Nothing lost inside the sitting' says
nothing about retention over later learning, which consolidation exists for." This record never says
consolidation can be weakened.

LIMITED row 2 candidate (both reviewers): one joint rule with two halves, claiming only "lowers the cost, step
half", never "route", never "never forgets". E/I half: the E/I controller state (`_ctrl`, `_t`) is reset to
the fresh-learner state at the start of each new problem, and E/I keeps acting within the problem.
Consolidation half: deferred to solve, not weakened. While a problem is unsolved its own free lines are not
consolidated; consolidation runs as built on every held line and every solved problem's lines; at solve the
problem's lines are committed in one step on the occasion the freeze row is written, and from then on run as
today. The put_back -> `cons._prev` baseline is named as the suspected mechanism. Before any build of row 2:
the forward retention read (g10-row2-forward-retention-CRITERIA-2026-12-06.md). Row 3 (distance half):
design text only, baseline = the joint arm's cost, nothing of it runs before row 2's forward read lands.

## Reported beside, deciding nothing

- ei.reset and ei.off give the same carried cost on 20 of 24 sittings, within one epoch (4 presentations) on the rest. They
  roughly halve the carried cost (for example 64 -> 40, 96 -> 48). So the E/I trim's carried-specific effect
  is the controller state built over the earlier problems: resetting that state does what switching the
  part off does. This bears on A's lead. In every fresh twin ei.reset = ei.off = FULL (the trim never fires
  on a fresh learner).
- The joint ei+cons.off brings carried cost to 20-24 against fresh 4-12. That is 1.7-6x fresh, and within
  2x fresh on 8 of 24 sittings. The excess over fresh is cut by 40-86% (median about 0.73). The distance half
  remains (the step look's signed sentence).
- all3.off fails the fresh check more often, because the short-term gain also speeds the fresh twin (fresh
  12 -> 8 on several sittings). That makes it a general, not carried-specific, effect.
- Lead (A), for any row 2 touching consolidation: in FULL, put-back writes into `cons._prev`, so
  consolidation sees each put-back restore as its new baseline and is told that put-back's undoing is not a
  change. That may be intended or a fixture artefact.
- Zero earlier items lost on every arm on every sitting (end and worst epoch). This is within one sitting
  only. Forward retention under a changed stabilizer is not measured here.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none. effect: per-arm cost and loss against FULL and fresh
(ROUTE at 2x fresh, PARTIAL at half the excess). target: the 24 screen sittings. looks: one. spending: none.
futility: NONE when no arm reaches PARTIAL. cap: 2 seeds, 24 sittings.
