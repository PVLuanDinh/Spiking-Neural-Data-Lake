# G6, P-EY: does the growth engine's own sleep pruning do harm? Pre-registration DRAFT r1 (2027-01-02)

Status: practice done 2027-01-02, its gate did not open; no counted seed was read (see the last section). The instrument
and its tests are at 59907117c (PR 369), not on main. This text answers the P-EY row in `G6-BATTERY-OWED.md` (due 2027-02-28),
which asks for another measure with its own text, margin and seeds, and a rule for a twin that cannot match live's
cuts. r1 folds the joint list of reviewers A and B (2027-01-02 10:59Z), who sign on those changes without another
look. 12021-12028 stays shut.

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
   scheduled refit or the run's end. Then the copies are thrown away. Nothing they do reaches the brain: each copy
   loses its ledger and its write-ahead sink before the refit.
3. Every wake row counts once. A seed's value is e = (live's right answers minus OFF's) + rows / 120, over all its cuts.
   A mean of e above 0 is a loss below the margin of section 3. A seed without a cut has e = 0 and counts.

On the twelve live runs of 2026-12-28 there were about 20 wake rows from one refit to the next, and 1 to 12 refits with
a cut in a run (from `ey_cuts` alone; no score was opened for this text).

**Reading 2, over the whole run.** Live and OFF as two whole runs of 900 ticks, as before. A seed's value is 100 x
(live's `live_correct / live_n` minus OFF's). Reading 1 cannot see harm that builds up over many cuts or through later
growth; this one can, at the price of more noise.

## 3. Margin

The margin is 0.8333 points: 1 answer in 120, per 100 rows, for both readings. It was fixed before anybody saw a
wake-row score, and a loss that small is one we can live with in exchange for fewer units. In these runs it is about 4
answers in a run of some 450 wake rows. Two facts beside it: P-LL's margin was also 1 in 120, but only because that
was the smallest step of its test; and the SD of 2.9 points, of the old score, was known when this number was chosen.
It does not move after the practice. If the practice asks for too many seeds, the margin is not widened.

It is fair only if the grown model's answers are worth clearly more than that. So the practice prints, for live alone,
its right answers per 100 wake rows (all seeds together) minus the better of two simple guesses on the same rows: the category just seen
(`live_persist`) and the commonest category so far. **If that gain is under two margins (1.67 points), nothing is
opened** and P-EY closes as "can't be measured on this brain".

## 4. The rule for a twin that cannot match live's cuts

How a twin falls short, from the code: (i) its growth gate is shut at that refit, so no prune runs; (ii) it has fewer
units it may cut than live cut (pending units are spared and one unit must stay). It can never cut more than live did,
because its count is read from live's schedule by grower tick.

- **Reading 1: it must match, every time.** The twin starts from live's own state, with live's gate answer, the same
  units, the same spared units. Live cut k of them and left one, so k can be cut. This holds while `full_history` is off
  and no admission slot is installed; the driver refuses any other engine. A twin that cuts another number is a fault in
  the instrument: the run stops and goes to A and B. No seed or cut is dropped for it.
- **Reading 2: a short twin is kept as it is.**
  1. No seed is left out for it, no cut is made up later, and live's count is never lowered to fit. Whether the gate
     shuts is itself a result of the cuts, so leaving those seeds out would pick seeds by outcome.
  2. Each shortfall is listed with seed, grower tick, number missing, and the reason, (i) or (ii). Any other reason is a
     fault: stop, A and B.
  3. If the twin loses to live (t over all seeds), the whole-run score can see bad cuts, and fewer than live's number
     were enough to show it.
  4. If it does not lose, that says nothing about live's cuts. The verdict's own sentence then ends with: "Over a whole
     run, even the worst cuts were not seen to hurt (N of M cuts could be made), so the whole-run reading alone does not
     show that the cuts are safe."
- Reading 2's twin never decides the verdict. Reading 1's twin guards the words "no harm" (R2).

This replaces amendment M's "any mismatch with live refuses the seed" for reads under this text only.

## 5. How it is read, in this order

- **R0, the instrument.** SAME equals live byte for byte after the refit and at the end of its wake rows, at every cut on
  every seed. Live with the copies attached ends in the same brain state as live without them (practice seeds). One
  failure: stop, no verdict.
- **R1, harm.** OFF beats live in a reading at one-sided .025 (two readings, .05 in all), and that reading does not
  show the loss to be below the margin (R3). Then: **HARM**, whatever TWIN did: a measure that sees OFF win is not blind.
  A and B first look at whether the new readout solve did it, not the cut (see the limits), then recommend what to do; the
  owner decides. Nothing is switched off by this text. In reading 1 the test is on right answers alone, without rows / 120.
- **R2, can the measure see a bad cut?** In reading 1 OFF must beat TWIN by more than the margin: the mean of (OFF's right
  answers minus TWIN's) - rows / 120 is above 0 (one-sided t, .05). If OFF beats TWIN by less: "INCONCLUSIVE: even the
  worst cuts cost less than the margin here". If it does not beat TWIN at all: INCONCLUSIVE, blind. Live against TWIN is
  printed beside it and decides nothing.
- **R3, no harm.** In both readings live minus OFF plus the margin is above 0 (one-sided t, .05 each; both must pass, so
  no correction is due). Then, with R2 met: **NO HARM FOUND, loss below 1 answer in 120**, with both means and 95%
  intervals. If a mean is also significantly below 0, the words are "a loss, smaller than the margin". These words
  also stand when R2 is not met or the other reading leaves the verdict INCONCLUSIVE; both readings are then printed.
- **Otherwise INCONCLUSIVE**, with the interval reached and the seeds it would need. Not a null (P8 item 4).

KEEP still needs what it always did besides no harm: a benefit or measured work saved (reading E, from live's and OFF's
whole runs, unchanged).

**Limits.** When a prune drops a unit it also solves the readout again, on about 80 % of the rows; without a drop the
readout stays solved on all of them. So live minus OFF is the cut and that new solve together. A brain at seed s also
draws from seeds s+1 to s+13 for other jobs, so neighbours share some draws; the counted read prints the correlation
of neighbouring seeds' values, as a report only. No verdict says anything about cuts made when a unit is committed (on
in every arm), about runs longer than 900 ticks, a lake that evicts rows (`full_history`), or the PC, whose arithmetic
differs. The runs are in the cloud, on the brain the repository builds by default.

## 6. Practice first, on exposed seeds

Seeds 12201-12208 and 12011-12018 (spent by other G6 reads, outside 12001-12008), live, OFF and TWIN, and
live once more with the copies attached (R0 compares the two): 64 runs.
It prints only:

- R0: yes or no; reading 1's twin matched at every cut: yes or no; reading 2's shortfalls with their reasons;
- the SD of live minus OFF in each reading, and the share of seeds with a cut;
- whether OFF beats TWIN in reading 1 (one-sided .05, against 0): yes or no;
- live's gain over the better simple guess (section 3);
- the seed count from "Sample size (P1)", and seconds per run.

No mean, sign or score of live minus OFF is printed or worked out by anyone. The old OFF and twin records of
12011-12018, where both P-EY arms were broken, stay closed. The records are committed first. The counted read opens
only if R0 holds, both twins behave as section 4 says, OFF beats TWIN, live's gain is at least 1.67 points, and the
count is at or below the cap. The coordinator gets the cost before it starts. Otherwise P-EY stays INCONCLUSIVE,
nothing fresh is opened, and A and B decide whether anything follows.

## Sample size (P1)

margin: 0.8333

- **Measured SD:** from the practice (16 seeds), each reading's own. Each is raised to its upper 80% bound (x 1.206 at 15
  degrees of freedom), because an SD from 16 seeds is often too low. Known today: 2.9 points for the old held-out score
  over a whole run; for the wake-row score none is known.
  In reading 1 the SD in points is 100 x SD(e) / (mean rows over all seeds).
- **Effect:** a true difference of 0 against the margin of 0.8333.
- **Target:** power .9 in each reading, one-sided .05, so that both pass at least 8 times in 10 if pruning does no harm.
  The larger of the two counts is used.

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

What these counts can do, each per reading (noncentral t, same SD): if pruning costs two margins (1.67 points), HARM
is found more than 99 times in 100; if it costs one margin, 83 in 100; if it costs half a margin, "no harm" comes only
43 times in 100. R2 is met about 9 times in 10 if the worst cuts cost two margins, so "no harm" also needs cuts that
can hurt.

**If the container is lost midway:** nothing is finished elsewhere. Stop, and go to A and B. They will ask for equal
machine facts and for one finished seed, run again, to be equal byte for byte. So each finished seed is committed and
pushed as it ends, unread. The run is kept alive by staying with it in one working turn, in waits of at most 10 minutes.
A stop inside the same container goes on with the same command, as in amendment M.

## 7. What is built, and what it costs

Built in `instruments/sleep_pruner_census.py` only, with its tests; no brain code changes: the copies at a cut, the
wake-row score for a run, the list of shortfalls with reasons, and a driver. First red tests: a copy that writes back
to the brain (also the lake file's length and the ledger's rows), a SAME that differs, a twin short by one, a gate
asked twice. It needs a new freeze (code, build, perception files, one container, as in amendment O).

Cost, from the 24 runs of 2026-12-28 (under 27 minutes, so at most about 67 seconds a run, one at a time, in the cloud):

| step | runs | one at a time | three at a time (a guess) |
|---|---|---|---|
| practice | 64 | about 1.2 hours | about 30 minutes |
| counted, 153 seeds | 459 | about 8.5 hours | about 3 hours |
| counted, at the cap of 300 | 900 | about 17 hours | about 6 hours |

The copies add a few refits per run (not measured; the practice prints it). No PC time. No risk to the living brain.

## Result of the practice (2027-01-02): nothing is opened, P-EY closes as "can't be measured on this brain"

64 runs at dd86d8d41 in one container, records in `g6-pey-0102/practice/`. The first start (7b2ebc430) stopped after 12
runs on a fault in the driver and was thrown away unread; all 64 ran again. At the end the driver failed once more, only
while saving its result (a number type that JSON refuses); that line was fixed and the same records were read.

| gate | result | needed |
|---|---|---|
| R0 and the twin rule | hold; no fault | hold |
| OFF beats TWIN at the cut | yes | yes |
| live's gain over the better simple guess | **-8.0 points** | at least +1.67 |
| seeds needed, reading 1 and reading 2 | **976 and 851** (SD 7.4 and 6.9 points) | at most 300 |

- Two of the four gates fail. 12601-12900 stays unread and goes back to the board.
- The gain is from live alone, 6,636 wake rows: the grown model is right on 87.0 of 100, "same category again" on 95.1, the
  commonest category so far on 57.4. "Same again" is ahead on all 16 seeds. So by section 3 this score is worth too little
  here to judge a cut by. It is this workload and this brain of 900 ticks, in the cloud; no claim beyond that.
- The whole-run twin fell short on one seed (12011, 3 cuts at grower tick 100, too few units). At the cut it always matched.
- No mean, sign or score of live minus OFF was printed or worked out.
- It says "harm not measured". It does not say that the pruning is harmless, or that it should be switched off.
- A and B recounted the records and confirmed it (2027-01-02, 11:55Z and 11:56Z). How the row ends and when it opens again
  stands in `G6-BATTERY-OWED.md`. In their words: no third measure on this workload.
