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

## What was seen (fixture seeds 7 and 8900, world 0, stream A; committed after the text above at 2be171a)

Scratch trace script and per-problem traces: `g10-nofill-look/` (the script is filed as text; it is not an
instrument). d = carried minus fresh on problems 6 to 10; wrong answers counted at every epoch end of
problems 2 to 10; filler margin = weaker taught neuron's filler-line drive minus the strongest untaught
neuron's, after each problem.

| seed | cell | d | wrong: other taught label / an untaught label | solved | filler margin, problem 0 -> 10 |
|---|---|---|---|---|---|
| 7 | a | +0.0 | 66 / 0 | 11/11 | +1.07 -> +0.78 |
| 7 | protect.full | -20.0 | 0 / 0 | 11/11 | +1.07, constant |
| 7 | nofill | +100.8 | 0 / 1400 | 9/11 | -0.10 -> -0.47 at problem 2, then -0.25 |
| 7 | nofill, inhibitory trim off | +0.8 | 3 / 46 | 11/11 | -0.09, constant |
| 7 | nofill, scaling off | +100.8 | 0 / 1400 | 9/11 | as nofill (identical) |
| 7 | nofill, consolidation off | +46.4 | 0 / 711 | 10/11 | -0.11 -> -0.83, then -0.29 |
| 8900 | a | +0.8 | 90 / 0 | 11/11 | +1.02 -> +0.80 |
| 8900 | protect.full | +1.6 | 58 / 0 | 11/11 | +1.02, constant |
| 8900 | nofill | +104.0 | 0 / 1179 | 9/11 | -0.00 -> -0.43, then -0.25 |
| 8900 | nofill, inhibitory trim off | +1.6 | 9 / 0 | 11/11 | +0.01, constant |
| 8900 | nofill, scaling off | +104.0 | 0 / 1179 | 9/11 | as nofill (identical) |
| 8900 | nofill, consolidation off | +49.6 | 0 / 713 | 10/11 | -0.01 -> -0.83, then -0.29 |

Against the three fixed lines, on both seeds:
1. **Who answers: HOLDS.** In `nofill` every wrong answer is an untaught label (1400 and 1179, none the other
   taught label); in `a` and `protect.full` none is.
2. **Filler margin: HOLDS.** In `a` the first problem builds a filler margin of about +1 for the two taught
   neurons (this IS the "the other seven answers are not right" bias) and it stays positive; in `nofill` it
   is never built (the deposit never reaches those lines) and is driven below zero.
3. **The agent: HOLDS.** With the inhibitory trim off, `nofill`'s carried-minus-fresh cost goes from about
   +100 to about +1 (more than 99% removed) and the filler margin no longer moves. Scaling off changes
   nothing at all (it never ran); consolidation off removes about half.

**Explained, on fixture seeds:** the inhibitory trim rewrites the whole row of a deposited neuron, filler
lines included. As found, deposits on the filler lines keep rebuilding the taught neurons' advantage there.
With the deposit kept off the filler lines, the trim only ever lowers the two taught neurons' filler
weights, while the seven untaught neurons' rows are almost never deposited on and so never trimmed; the
untaught neurons then win every new text until each is beaten down on that text's own word lines.

## What it means for the candidate fix (the author's reading; for both reviewers)

- The rule is always written in its PAIRED form (reviewer A, 17:12Z): "a row rewrite touches only the lines
  the deposit touched, or the bias is frozen"; a filler mask on label rows alone is never written as a rule.
- "Nothing reads / writes an always-on filler line" is harmful ALONE on the label neurons: the filler lines
  carry the label-set bias, and the trim keeps eroding it. It is only safe together with "a row rewrite
  touches only the lines the deposit touched" (cell `combined`, and `nofill` with the trim off, both cheap
  and stable here) or with the bias held frozen (`protect.full`).
- The first problem's filler margin (+1.07, then frozen under `protect.full`) is a concrete candidate for
  what reviewer A calls transfer: a learned, frozen "these seven are not the answer" bias. The amendment's
  control (a fresh learner whose filler lines are frozen at their untrained values) separates it from the
  bare effect of fixed lines.
- Limits: two fixture seeds, world 0, stream A, the bare learner; no dev seed; a trace, not a test.
