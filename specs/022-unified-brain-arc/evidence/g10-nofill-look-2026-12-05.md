# The `nofill` look (2026-12-05): question and what counts, written BEFORE looking

> A time-boxed diagnostic look asked by the coordinator (17:03Z) on the shared-weights testbed's unexpected
> cell. Existing rows plus FIXTURE seeds only (7 and 8900, world 0, stream A): no dev seed, no claim, no
> verdict. Weight traces on the instrument's own learner instance; nothing in the tree is changed.

## Question

Why is the carried learner far slower and forgetful when the deposit is kept off the lines that carry no
word of the taught text (`nofill`: +105 presentations, 302 items lost on stream A), when the fresh learner
under the same switch is the fastest of all (10.9)?

## Hypothesis under test (both reviewers', untested)

The filler lines hold the bias that keeps the seven untaught label neurons below the two taught ones. In
`nofill` the row rewrites keep trimming the two taught neurons' rows, filler lines included, and no deposit
tops those lines up again, so the untaught neurons come to win on new texts.

## What counts as an explanation (fixed now)

All three, on both fixture seeds:
1. **Who answers.** In `nofill`, most wrong answers at epoch ends on problems 2 to 10 are one of the seven
   untaught labels; in `a` and `protect.full` they are not (wrong answers there are the other taught label).
2. **Filler margin.** The filler-line drive (weights on the always-on lines times their activity) of the
   weaker taught neuron minus that of the strongest untaught neuron FALLS across problems in `nofill` and
   goes below zero, and does not in `a` or `protect.full`.
3. **The agent.** `nofill` with the inhibitory trim off (`ei=False`), all else equal, removes more than half
   of the carried-minus-fresh cost seen with it on (fixture seeds, second-half problems).

If 1 and 2 hold and 3 does not, the swing is explained but the trim is not the agent: the scaling and the
consolidation step are then each switched off alone and the one that removes more than half is named. If 1
or 2 fails, the hypothesis is NOT supported and the look ends as "unexplained", with the traces filed.
