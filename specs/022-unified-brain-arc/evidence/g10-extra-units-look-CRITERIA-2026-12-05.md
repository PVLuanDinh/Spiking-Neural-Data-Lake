# G10 extra-units fixture look: criteria (2026-12-05, written before the look; confirmed by both reviewers 19:59Z with two pins, folded here before the look runs)

UNCERTIFIED draft, not to merge. A fixture look for Amendment 5 r1, Part 1(a), of
`g10-shared-weights-testbed-PLAN-2026-12-05.md`. Report only. Claims nothing toward G10. No board seed.
The units here are "extra units". They are admitted unconditionally by the instrument, so they are not
growth and are never named growth.

## The question

On stream B under `combined`, at a position where the cost over fresh is already high, does giving the
problem extra units whose outputs learn lower its cost at all? This decides only whether the sized capacity
control is worth running.

## What runs

- Fixture seeds 7 and 8900 (the seeds of the earlier fixture looks), worlds 0 and 1. Rate 0.06, cap 320.
- Stream B, problems 0 to 4 as generated, cell `combined`. The chosen problem is position 4 (amendment 4's
  highest mean excess, 80.0; position 3 or later as ruled). Chosen now, not after seeing fixture costs.
- Three sittings of the chosen problem per seed, each on its own rebuilt stream (problems 0 to 3 taught
  identically first):
  1. `plain`: `combined` as it is.
  2. `extra`: before the sitting, one batch of k units is admitted for the chosen problem through the
     existing one-problem port (`growth_campaign.ArmLearner`'s admit, the existing targeted source); their
     output weights learn.
  3. `sham`: the same units, every output weight held at zero (`hold_outputs`).
- k = the engine's batch size read from code (`column_batch.batch_size` for the registered unit arm). Not
  tuned; one value; no second k is tried.
- Silence rule: a unit is admitted only if silent on every held text and on filler-only text; refused units
  are counted. If every unit is refused on a seed, that seed reads "no unit admitted" and counts as no
  movement.
- Path: fixture learner, no ledger, no Brain, no lake. Built on the PR 44 stack. If `ArmLearner` cannot take
  these fixture seeds without its `allowed_block` argument, the block passed is stated in the result.
- The look script is committed before launch and retired from the tree after (history keeps it).

## The reading, fixed now

- COULD NOT BE ADDED (reviewer A's pin, checked first): if every unit is refused by the silence rule on BOTH
  seeds, the record reads "capacity could not be added under the silence rule on reused words", not "no
  movement". That finding goes straight to the real rung's design; the control is not run.
- NO MOVEMENT: on neither seed is the chosen problem's cost under `extra` at least 4 presentations (one
  pass) lower than under `plain` (reviewer B's pin: a drop of 1 to 3 is single-sitting noise; a capped
  sitting counts as 320; a seed with every unit refused counts as not lower). Then the capacity control is
  not run and the record reads "not pursued, two fixture seeds". Never "capacity does not help". Not a null
  under P8.
- Otherwise (cost under `extra` at least 4 lower than `plain` on at least one seed): the capacity control
  goes ahead. Its size is not set here (still with the reviewers); no board seed until it is settled.
- Refused and admitted unit counts are printed per seed in every case.
- Reported beside it, deciding nothing: `sham` cost; `extra` minus `sham`; units admitted and refused;
  earlier solved items lost at the chosen problem's end under each sitting; the fresh twin's cost.
- Nothing else is read. No second position, no second k, no further seed is tried after seeing the costs.

## Sample size (P1)

A fixture look, not a measurement. measured SD: none (two seeds). effect: any drop in presentations on at
least one seed. target: 2 fixture seeds. looks: one. spending: none. futility: the NO MOVEMENT rule above.
cap: 2 seeds.
