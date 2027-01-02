# G6, P-EY: does the growth engine's own sleep pruning do harm? Pre-registration DRAFT r0 (2027-01-02)

Status: DRAFT. Nothing has run and nothing is built. It answers the P-EY row in `G6-BATTERY-OWED.md` (due 2027-02-28),
which asks for another measure with its own text, margin and seeds, and a rule for a twin that cannot match live's cuts.
Reviewers A and B sign it before anything is built. 12021-12028 stays shut.

## 1. What went wrong before

- The margin was 1 item in 1,111, the smallest step the score can take. No affordable run can show a loss below that.
- OFF and live are two whole runs. After the first different cut they draw different candidate units, so most of their
  difference is not about the cut. SD 2.9 percentage points; the choice of machine alone moved the score by about 3.
- The twin runs on its own too, so its growth gate can be shut at a refit where live cut, and it falls short.

## 2. The measure: answers on the wake rows

At every wake percept the grower predicts the next category from the one before it, scores that answer, and only then
learns from it (`NeurogenesisSelfImprove.observe`: `live_n`, `live_correct`). That is what the grown model is for, and
no row is scored after it was learned from. Every score here is right answers per 100 wake rows. The held-out refit
score of the earlier attempts is recorded and decides nothing.

**Reading 1, at the cut.** Inside the one live run, at each refit whose adopted prune cuts at least one unit:

1. The engine's state just before that refit is copied. The copies refit from it with the same rows, the same candidate
   seed and the same answer from the growth gate (the one live got). They differ only in the prune:
   - SAME: the real prune (a control of the copying, see R0).
   - OFF: nothing is cut (`_ey_neuter`).
   - TWIN: live's number of cuts, the costliest units on the training rows (`_ey_sabotage`'s choice).
2. Live and the copies are then given the same wake percepts, each learning online by its own rule, up to the next
   scheduled refit or the run's end. Then the copies are thrown away. Nothing they do reaches the brain.
3. A seed's value is 100 x (live's right answers minus OFF's) / rows, pooled over all its cuts. A seed without a cut, or
   without a wake row after its cuts, has no value in this reading; it is counted and listed.

On the twelve live runs of 2026-12-28 there were about 20 wake rows from one refit to the next, and 1 to 12 refits with
a cut in a run (from `ey_cuts` alone; no score was opened for this text).

**Reading 2, over the whole run.** Live and OFF as two whole runs of 900 ticks, as before. A seed's value is 100 x (live's
`live_correct / live_n` minus OFF's). Reading 1 cannot see harm that builds up over many cuts or through later growth;
this one can, at the price of more noise.

## 3. Margin

The margin is 0.8333 points: 1 answer in 120, per 100 rows, for both readings. It is the margin P-LL was judged by, written down before
this question existed, and not taken from P-EY's SD. In these runs it is about 4 answers in a run of some 450 wake rows.

## 4. The rule for a twin that cannot match live's cuts

How a twin falls short, from the code: (i) its growth gate is shut at that refit, so no prune runs; (ii) it has fewer
units it may cut than live cut (pending units are spared and one unit must stay). It can never cut more than live did,
because its count is read from live's schedule by grower tick.

- **Reading 1: it must match, every time.** The twin starts from live's own state, with live's gate answer, the same
  units, the same spared units. Live cut k of them and left one, so k can be cut. A twin that cuts another number is a
  fault in the instrument: the run stops and goes to A and B. No seed or cut is dropped for it.
- **Reading 2: a short twin is kept as it is.**
  1. No seed is left out for it, no cut is made up later, and live's count is never lowered to fit. Whether the gate
     shuts is itself a result of the cuts, so leaving those seeds out would pick seeds by outcome.
  2. Each shortfall is listed with seed, grower tick, number missing, and the reason, (i) or (ii). Any other reason is a
     fault: stop, A and B.
  3. If the twin loses to live (t over all seeds), the whole-run score can see bad cuts, and fewer than live's number
     were enough to show it.
  4. If it does not lose, that says nothing about live's cuts. The result must then carry this sentence: "Over a whole
     run, even the worst cuts were not seen to hurt (N of M cuts could be made), so the whole-run reading alone does not
     show that the cuts are safe."
- Reading 2's twin never decides the verdict. Reading 1's does (R1).

This replaces amendment M's "any mismatch with live refuses the seed" for reads under this text only.

## 5. How it is read, in this order

- **R0, the instrument.** SAME equals live byte for byte after the refit and at the end of its wake rows, at every cut on
  every seed. Live with the copies attached ends in the same brain state as live without them (practice seeds). One
  failure: stop, no verdict.
- **R1, can the measure see a bad cut?** Live beats TWIN in reading 1 (one-sided t, .05). If not: INCONCLUSIVE, blind.
- **R2, no harm.** In both readings live minus OFF plus the margin is above 0 (one-sided t, .05 each; both must pass, so
  no correction is due). Then: **NO HARM FOUND, loss below 1 answer in 120**, with both means and 95% intervals. If a
  mean is also significantly below 0, the words are "a loss, smaller than the margin".
- **R3, harm.** R2 fails in a reading and OFF beats live in that reading at one-sided .025 (two readings, .05 in all).
  Then: **HARM**. A and B recommend what to do, the owner decides. Nothing is switched off by this text.
- **Otherwise INCONCLUSIVE**, with the interval reached and the seeds it would need. Not a null (P8 item 4).

KEEP still needs what it always did besides no harm: a benefit or measured work saved (reading E, from live's and OFF's
whole runs, unchanged).

**What no verdict here says:** nothing about cuts made when a unit is committed (on in every arm), about runs longer
than 900 ticks, a lake that evicts rows (`full_history`; such an engine is refused), or the PC, whose arithmetic
differs. The runs are in the cloud, on the brain the repository builds by default.

## 6. Practice first, on exposed seeds

Seeds 12201-12208 and 12011-12018 (spent by other G6 reads, outside 12001-12008), live, OFF and TWIN, 48 runs.
It prints only:

- R0: yes or no; reading 1's twin matched at every cut: yes or no; reading 2's shortfalls with their reasons;
- the SD of live minus OFF in each reading, and the share of seeds with a value in reading 1;
- whether TWIN loses in reading 1: yes or no;
- the seed count from "Sample size (P1)", and seconds per run.

No mean, sign or score of live minus OFF is printed or worked out by anyone. The records are committed first. The counted
read opens only if R0 holds, both twins behave as section 4 says, TWIN loses in reading 1, and the count is at or below
the cap. Otherwise P-EY stays INCONCLUSIVE, nothing fresh is opened, and A and B decide whether anything follows.

## Sample size (P1)

margin: 0.8333

- **Measured SD:** from the practice (16 seeds), each reading's own. Each is raised to its upper 80% bound (x 1.206 at 15
  degrees of freedom), because an SD from 16 seeds is often too low. Known today: 2.9 points for the old held-out score
  over a whole run; for the wake-row score none is known.
- **Effect:** a true difference of 0 against the margin of 0.8333.
- **Target:** power .9 in each reading, one-sided .05, so that both pass at least 8 times in 10 if pruning does no harm.
  Reading 1's count is divided by the share of seeds that had a value. The larger of the two counts is used.

| SD in the practice (points) | SD used | seeds |
|---|---|---|
| 1.0 | 1.21 | 20 |
| 2.0 | 2.41 | 74 |
| 2.9 | 3.50 | 153 |
| 3.5 | 4.22 | 222 |
| 4.0 | 4.83 | 289 |

- **Cap:** 300 seeds. Above it nothing is opened.
- **One-shot:** the count is fixed before the first counted seed, because all runs fit in one cloud container within a day
  and an early stop would save only hours. No look is taken and no seed is added. Nobody opens a record before all are
  committed.
- **Seeds:** 12601-12900, inside G6's block, claimed on the seed board through the keeper before the freeze and used from
  the lowest up. The rest go back unread.

If pruning costs two margins (1.67 points) the chance to read HARM is above .9 at every count in the table.

## 7. What is built, and what it costs

Built in `instruments/sleep_pruner_census.py` only, with its tests; no brain code changes: the copies at a cut, the
wake-row score for a run, the list of shortfalls with reasons, and a driver. First red tests: a copy that writes back to
the brain, a SAME that differs, a twin short by one, a gate asked twice. It needs a new freeze (code, build, perception
files, one container, as in amendment O).

Cost, from the 24 runs of 2026-12-28 (under 27 minutes, so at most about 67 seconds a run, one at a time, in the cloud):

| step | runs | one at a time | three at a time (a guess) |
|---|---|---|---|
| practice | 48 | about 1 hour | about 20 minutes |
| counted, 153 seeds | 459 | about 8.5 hours | about 3 hours |
| counted, at the cap of 300 | 900 | about 17 hours | about 6 hours |

The copies add a few refits per run (not measured; the practice prints it). No PC time. No risk to the living brain.
