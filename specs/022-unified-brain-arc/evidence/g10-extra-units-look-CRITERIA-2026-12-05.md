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

## Addendum 1 (2026-12-05 ~20:15Z, written before it runs; asked by both reviewers after the look; confirmed by both 20:14Z with three one-liners folded before the run): the spike count

Why. The look read plain = extra = sham to the presentation on both seeds, the signature of a check that
could not have moved (P8 item 4). The look's NO MOVEMENT record does not stand until this count lands.

What runs. The same two fixture seeds (7, world 0; 8900, world 1), the same code path as the look, the
`extra` sitting only, rebuilt deterministically. Read, learning off, nothing else changed:
- For each admitted unit: whether it spikes (first-spike latency inside its window, `grown_code.latency`
  with the learner's own PSP constant, as the read path uses) on each of the chosen problem's teach texts
  (`problem.items(seed, "teach")`, the texts the sitting teaches). Counted per unit and per seed.
- For each admitted unit: its output weights at admission and at the end of the sitting; the change is
  reported as the largest absolute change over its output synapses. "Moved" = that change is above 0. This
  relies on the fixed run order (the read is deterministic); the float type of the weights is recorded
  beside the change values (reviewer A).
- The `sham` sitting's units are checked to have output weights exactly 0 at the end (instrument check).

Outcomes, fixed now:
- (i) Zero admitted units spike on the chosen problem's teach texts, on both seeds: record "COULD NOT BE
  ADDED: admitted units silent on the chosen problem under the silence rule on reused words (admitted
  units inert)". Routes to the real rung's design; the capacity control is not run, for this reason and
  not for NO MOVEMENT.
- (ii) Some admitted units spike, but no admitted unit's output weights move during the sitting:
  INSTRUMENT FAULT (form N, settled by both reviewers 20:12Z). The look is REFUSED; the fault is fixed; the
  look is re-run ONCE on the same seeds under the same criteria. Reviewer A's condition: if the re-run is
  also frozen, the look is REFUSED and the record says why; there is no second fix. Losing position:
  reviewer A's form M (a finding "admitted units fire, outputs did not learn in the sitting", NO MOVEMENT
  stands).
  Reviewer B: if the fix needs a change to the learner itself rather than the look's wiring, A's finding is
  written beside the REFUSED as the cause.
- (ii-b) Sham output weights not exactly 0 at the end of the sitting: instrument fault, REFUSED, as in (ii)
  (reviewer B).
- (iii) Some admitted units spike and their output weights move, yet costs are identical: NO MOVEMENT stands
  as written.
- (iv) The seeds split (one seed in one outcome, the other in another): both reported; NOT RESOLVED; no
  24-seed claim.
Reported per seed in every case: the count of admitted units spiking on the chosen problem's teach texts,
and the output-weight change of each admitted unit.
