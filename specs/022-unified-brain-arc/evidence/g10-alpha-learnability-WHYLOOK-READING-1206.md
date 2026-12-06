# G10 alpha learnability why-look: READING (report only, 2026-12-06)

Criteria: g10-alpha-learnability-WHYLOOK-CRITERIA-1206.md (3b0778fd + dated addition 0aaca5a9), committed before
the run. Replay: spent seed 50110, both starts, driver f1c47fcd unchanged, read-only loggers on Q's port
apply/context and BrainProducer.factor. Script /mnt/project-files/g10/whylook-50110/whylook.py; log
g10-alpha-whylook-50110/log.json (epochs 1-6, 24 Q teach trials per start). Nothing new spent. No verdict.

## Identity red: HELD

Both starts replayed IDENTICAL to the spent result.json (all 40 epochs of x and the end reads, compared as JSON).
The 14 never-delivered rows: max |change| 0.0 on every logged trial.

Log note: the `clock_gap` field was taken after the call (it reads -257 = minus the event length). The `decay`
field was computed BEFORE the call from the port clock and reads exactly 1.0 on every trial.

## Main finding: return-row eligibility never decays between posed events (code fact)

- `GrownReturnPort.apply` decays eligibility only by `start - self.clock`. Posed events abut: each event's
  `start` equals the previous event's `end`, which is the port clock. So the factor is exactly 1.0, every
  trial, both starts.
- Nothing decays inside an event either.
- The rule's tau_e (1000) never acts.
- `reward_deltas` then applies lr x reward x (the WHOLE accumulated eligibility) at EVERY teach event, whether or
  not unit 40 fired in it.
- Consequence: eligibility built by the few crossings of epochs 1-2 is a permanent trace. From then on every row
  moves on every trial by lr x R x e_carried, signed by that trial's read-based reward.
- This applies to every posed actor's return rows, not only composite rows (scope for A+B).

## Predictions

- P1 (S-low) HELD.
  - Unit 40 never crosses: peak drive 0.706 on every trial. All four combinations give the same drive, because
    each packet lands on its own row at 0.40.
  - Eligibility is 0.0 at every deposit, so every weight change is 0.0. The reward is nonzero throughout
    (-1 .. +0.98), but it multiplies zero eligibility.
- P2 (S-high) HELD. The third factor is the producer's RPE on r = PD_OUTCOME (answer == label), with ONE
  expectation for the fixed cue key, shared by all four combinations.
  - Epochs 1-4: the readout answers off-family labels (INTEROCEPT, EXPLORE, ...), so r = -1 and R is negative
    on all four.
  - From trial 16 the readout answers GREET: R > 0 on GR/RG/RR (+0.48 .. +1.0) and R = -1.0 on GG.
  - The reward follows the READ, never unit 40's firing.
- P3 (the gap) HELD in its first form (carried eligibility); the other two alternatives were NOT HELD:
  - Unit 40 crosses only in trials 1-5 (epochs 1-2, peak 1.04-1.41). Each crossing adds 0.882 causally on the two
    rows delivered in that event.
  - The trace then stays fixed at e = [2.647, 1.765, 1.765, 2.647]: no decay, no new additions.
  - From trial 6 on, every weight change is the carried term alone (the e_added term is 0).
    - Epochs 2-4: the rows fall (R < 0).
    - Epochs 5-6: they climb on the three GREET-right trials and drop on GG. Example: trial 24, x =
      [0.765, 0.618, 0.512, 0.659].
  - The climb happens with no crossing at all: peak drive is below 1.0 through epoch 6.
  - "Firing hidden inside an epoch" is NOT HELD: the per-trial log shows no crossing after trial 5.
  - Stale-pre causal pairings add only negligible eligibility (rounds to 0.000).
- P3 third alternative (readout label neuron supplies the post) NOT HELD.
  - The post on delivered rows is unit 40 (this event) in trials 1-5, and unit 40 from an earlier event after
    that.
  - The packet never matches a delivered row: `packet_rows` is empty on every trial.
- P4 HELD (the 14 rows: 0.0).

## What this means for the design row (A+B's call)

1. Missing bound: the trials show it explains only how far the rows ran, as A+B said.
2. The S-high climb is driven by a non-decaying trace multiplied by a read-based RPE. It is not driven by current
   firing.
3. A credit-assigned two-sided rule (direction (b)) needs a decision on the port's eligibility time base. Two ways
   to make it: decay over the event span, or reset at each event. Without that decision the rule acts on stale
   eligibility.
4. Changing the port's decay touches every posed problem's return rows. It therefore needs the retention check on
   solved problems that A+B flagged for an all-return-rows rule.

- LABEL (2026-12-06, eligibility row r1): pre-fix (stale return trace). This reading used return-row learning under the old port rule (no decay between abutting events). It stands as a reading of the code as it was, until re-read on the fixed port.
