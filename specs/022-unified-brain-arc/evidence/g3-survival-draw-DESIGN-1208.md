# G3 survival draw: new neurons are born varied and kept by competition (DESIGN r1, 2026-12-08, TEXT ONLY, NOT BUILT)

**Status:** r1 for reviewers A and B (via the coordinator). Nothing here is built. No seed is claimed by this text.
Branch `claude/project-thread-20muvq` (local; its push waits on the battery hook), cut from PR 23 head 929c64a1d.
A NEW design row: it restores no T13 code, and it inherits as EXPOSED the spent blocks 9752-9767 (T13) and
50190-50197 (unit-source re-cut). The only run behind this text is a report-only read of the exposed 50190-50197
rows (section 2.3).

**Ask (Luan, via the coordinator, 2026-12-08):** new neurons should be drawn by a brain-like rule, not at random.
Keep never-forget (P4b). Weigh scale to millions of neurons.

**The choice that is Luan's (section 3):** what the brain literature supports is NOT "choose each new neuron's
wiring at birth". It is "make several new neurons, keep the one whose own activity wins a competition". This rule
therefore keeps randomness at birth and puts the choice at survival. The closer literal reading of "not random"
is the incumbent GROWTH draw (trained toward the error at birth), which already exists; section 2 shows what it
buys and what it misses.

## 1. What is random in the draw today (the counted run's driver, `tests/unit_source_recut.py::draw`, at 929c64a1d)

Both arms start from the SAME seeded row (`selective_w0`, Gaussian 0.1 / 0.05 from the key), train with the same
gated_v1 rule, epochs, eta, clamp, sign and held negatives, and get their output column from the SAME producer
(`witness_column`). Only the training target differs:

| arm | training target | random parts |
|---|---|---|
| GROWTH (incumbent) | witness form: +1 on the probe text of the support item picked by `witness_item` (crc32 order), -1 on every other own text | start row; which item |
| SHAM | random-feedback form: a fixed random vector B on the reader's residual | start row; B |

`sham_column` exists in `growth_loop.py` but the counted run did not use it. GROWTH is already error-directed in
what it trains toward.

## 2. What the exposed counted run says (recomputed from the 24 job files and rows at c63353fcb)

### 2.1 Per offer, staged re-certificate margin (bar T = 0.211 on every seed)

| seed | GROWTH offers | SHAM offers | SHAM outcome |
|---|---|---|---|
| 50190 | 0.290 | 0.039, 0.039, 0.039, **2.393** | install, solved |
| 50191 | 0.100, 0.302 | 0.100, 0.100, 0.039, 0.039 | no lift, not solved |
| 50192 | 0.290 | 0.039, 0.039, **2.262** | learned, solved |
| 50193 | 0.289 | **1.647** | learned, solved |
| 50194 | 0.111, 0.377 | 0.039, **2.639** | nights refused (CONSOLIDATE_SENSITIVE), not solved |
| 50195 | 0.291 | **2.995** | learned, solved |
| 50196 | 0.291 | **2.871** | learned, solved |
| 50197 | 0.290 | 0.100, 0.039, 0.039, **2.918** | nights refused (CONSOLIDATE_KIND), not solved |

- GROWTH lifts on 8 of 10 offers, every lift at 0.29-0.38 (1.4-1.8 times the bar); 8 of 8 solved, all by the
  night-1 install.
- SHAM lifts on 7 of 20 offers (35%), at 1.6-3.0 (8-14 times the bar). But only 1 of its 7 lifts installed; 4
  solved by ordinary learning; 2 lifted and still ended NOT SOLVED because their nights refused.
- So a big margin did not mean a solve here. A margin endpoint alone would reward the arm with the worse outcome
  (section 6 ties adoption to solves).
- This matches A's and B's unexplained observation: the targeted unit makes the problem separable only at the band
  edge (install needed), a random unit that lands makes it separable with room for online learning.

### 2.2 Firing sets (from `fires_on_support`)

GROWTH lifters fire on exactly 2 of 4 support items (0011, 0110, 1001, 1010): two-item conjunctions, not the
one-item detectors the unit-source design argued for. SHAM lifters fire on 4, 3, 2 or 0 items; SHAM non-lifters
on 4 or 0. The firing set does not tell a SHAM lifter from a non-lifter.

### 2.3 Report-only probe: can a cheap score pick SHAM's lifters before staging?

Script (scratch, not in the tree): for every offer, the stored trained row, the unit's first-spike earliness on each
episode's probe text as its feature, and the cascade-correlation score sum_c |cov(feature, one-hot label c)|.
Result: **0.000 on all 30 offers of both arms; AUC lifters vs non-lifters among SHAM's 20 = 0.50.** On this xor
fixture a single unit's response on the probe texts carries no covariance with the labels alone, including every
GROWTH lifter: a unit lifts here through how it combines with the EXISTING units, which only the reader's actual
residual (y - p, with p from the live drives) or the staged certificate can see. p is not in the stored rows, so the
probe could not use it. So the score in r0 (Eq. 6 against the label residual) is BLIND on this fixture, and r1
changes section 4 accordingly.

### 2.4 A prior result on best-of-k (PR 28, d6a36461, A+B signed 2026-12-06)

The taught learner's `targeted_source` (k = 4 trace-trained candidates, the one with the largest Eq. 6 contribution
on validation kept) drew timing-lifting units 4.5% of the time vs SHAM 3.5% (64 runs each): no better than chance,
on another engine path. That is the closest existing test of "best-of-k by residual contribution", and it did not
work. Disclosed here because r0 left it out. What differs below: the score is the problem's own certificate, not a
residual proxy.

## 3. What brains do at the draw step (two web rounds, 2026-12-08)

| finding | source (what was read) | maps to | used here? |
|---|---|---|---|
| New dentate neurons survive or die by their OWN NMDA-receptor input activity, competitively, in a short critical period after birth | Tashiro et al. 2006, Nature 442:929 (abstract) | keep-or-discard decided per candidate from its own activity, against rival candidates | **yes: the mechanism** |
| More adult-born neurons are made than survive; survival is experience-dependent | Aimone et al. 2014, Physiol Rev (search snippet); Kempermann 2015 (snippet) | a pool of births per draw, most discarded | **yes: pool of k** |
| Cascade-correlation: a pool of trained candidates, the one most correlated with the residual error installed, its input weights frozen | Fahlman & Lebiere 1989, NeurIPS (section 1 read) | pool, survival, freeze | **pool and freeze yes; its score is blind here (2.3)** |
| Spine turnover predicts learning; new spines cluster near recently potentiated synapses ("hotspots") | Frank et al. 2018, Nat Commun 9:422 (abstract); Harris 2020, Curr Opin Neurobiol (snippet) | where a birth's input lines start | no: a second mechanism, named for a later row |
| Immature neurons are hyperexcitable before they sharpen | Kim et al. 2023 (snippet); Aimone 2014 (snippet) | a lowered threshold during training | no: named for a later row |
| Allocation to neurons with higher relative excitability (CREB), limited by lateral inhibition | Han et al. 2007, Science (snippet); Josselyn 2010 (snippet); Rao-Ruiz et al. 2019 (snippet) | which EXISTING neurons are recruited | no: the selection row's (G10 S2); the winner-take-all among the pool is the same competition in kind |
| Allocation follows the cells whose inputs get potentiated by learning | Jeong et al. 2021, Nat Commun 12:3915 (abstract) | which existing neurons | no: selection row |
| Memories made close in time share neurons | Cai et al. 2016, Nature (title only) | linking problems | no: selection row |
| Add neurons where error is high | Draelos et al. 2016 (snippet) | WHEN to grow | already done: the certificate licence |
| Dopamine/acetylcholine gate plasticity | generic review hits only | a third factor | dropped: nothing specific read; the licence already gates growth |

Not read: Malakasis et al. 2023 (only the title loaded). Not cited. No source read here says how specific a new
neuron's wiring is at birth; this text makes no claim about that.

## 4. The proposed rule: ONE mechanism, competitive survival by the certificate

At each licensed CAPACITY checkpoint (licence unchanged, `source_licensed`):

1. **Birth.** A pool of `k = K_CANDIDATES = 4` candidates from THE one source, `trace_train`, in the
   random-feedback form (Q1), with the counted run's arguments; candidate j has stream key
   `candidate_stream_key(seed, problem, ordinal) + ":b<j>"` (its own w0 and B). No new trainer (R-ONE-SOURCE).
2. **Elimination.** A candidate that crosses on any held negative after training dies (held silence).
3. **Competitive survival.** Each survivor of step 2 is staged; the one whose staged re-certificate has the
   largest margin survives (ties: lowest j). This is the door's own measure, read before the offer, so it is not
   a proxy that 2.3 shows can be blind. Only the winner is offered; the door judges it unchanged.
4. **Death spends ids.** Losers spend their ids and count as births.
5. **Caps** stay `|S|` admissions and `4|S|` offers; births are reported beside them.

Alternative for Q2: Eq. 6 on the reader's actual residual (live p) instead of staging. Cheaper, but untested here
(2.3 could not read p) and the PR 28 precedent is negative. Proposed only after a report-only dev probe shows an
AUC clearly above 0.5 on exposed seeds.

What this is not: no change to the licence, the door, the column producer, the reader or the sleep install.

**P2 line.** `instruments/growth_campaign.targeted_source` is the existing best-of-k (taught path, Eq. 6 score).
This row is the posed grower's version with a different score; if confirmed, the two share one pool helper and the
score is the only argument, and the incumbent GROWTH draw is compared and the loser retired.

## 5. Never-forget and scale

- **P4b.** Every candidate trains against every solved actor's held texts; one that still fires on any dies before
  staging; the door's held_out.v1 exact check stays the only judge; an admitted unit's `w_in` is frozen after
  admission (`grown_code.GrownUnit`). A loser never enters the brain.
- **Cost.** Per licensed checkpoint: k trainings plus up to k staged re-certificates (each about 22-26 s of column
  work in the counted run) instead of 1. That is up to 4 times the staging of one draw, against fewer offers per
  lift (SHAM needed 2.9 offers per lift here). Nothing in the draw grows with the brain's total neuron count; the
  staged certificate's cost grows with the problem's support and the actor's units, not the whole brain. The
  growing cost is the held-negatives list, which needs the inverted index the unit-source row already owes (its
  section 9). This row inherits that debt and adds none. At a million neurons the open item is that index, not
  the draw.
- **Live:** built switched off (default source unchanged); first live use is Luan's.

## 6. Pre-registration sketch (frozen only after A and B confirm; no seed runs before)

**Fixture:** i.S1C0, fresh seeds from the board.

**Arms (paired, same seeds):**
- SURVIVE: section 4.
- POOL-RANDOM (control, not the method): the same k births, training and elimination; the survivor is drawn
  uniformly by the key's own stream, then staged and offered. It neuters exactly step 3.
- GROWTH: the incumbent, for the P2 comparison.

**Endpoints (lead question Q4; proposed):**
1. **counted_solve** (SOLVED-HELD by the frozen read), SURVIVE vs POOL-RANDOM and SURVIVE vs GROWTH, the paired
   sign rule of the counted run (6 discordant pairs needed).
2. **Margin of the final solution** (A's next-row finding: certified margin and max |w| of the installed or learned
   solution), SURVIVE minus GROWTH, paired; unsolved = 0.
3. Reported beside, never a reading: offers to first lift, births per lift, solves by learning vs install (B's
   learned-route question), admits minus k*, nights refused, wall time.

**Sample size (P1).** Endpoint 1 is a count with GROWTH at 8/8 on this fixture, so SURVIVE vs GROWTH can only tie
or lose on solves here; its claim is "not worse". The claim that can be won is SURVIVE vs POOL-RANDOM. Planning
from the counted run (SHAM 5/8 as the POOL-RANDOM proxy; disclosed, it is not this rule's control): to show
8/8 vs 5/8 with the sign rule needs at least 6 discordant pairs; at a discordance of 3/8 per seed that has power
.59 at 16 seeds, .82 at 20 and .93 at 24 (exact binomial). Endpoint 2's
planning SD from SHAM minus GROWTH on first-lift margin is 1.00 (the final-solution margin is not in the stored
rows; disclosed). Looks at 8, 16 and 24 seeds, O'Brien-Fleming spending, non-binding futility, cap 24; the
simulation check of the boundaries is owed before seeds are claimed. If a pilot puts the cap under power .8, the
row closes UNSIZED, as T13 did.

**Reachable reds (built before any seed):**
- R-SURVIVOR-PLANTED: a pool whose staged margins are planted must keep the largest; a reversed order must pick the
  other end.
- R-ELIMINATE: a candidate planted to fire on one held text is never staged.
- R-POOL-SAME: SURVIVE and POOL-RANDOM produce byte-identical births on one seed.
- R-NO-WIN-AT-K1: with k = 1, SURVIVE and POOL-RANDOM are byte-identical (the score has nothing to choose).

**Readings.** SURVIVE replaces the incumbent only if it beats POOL-RANDOM on endpoint 1 AND is not worse than
GROWTH on endpoint 1 AND beats GROWTH on endpoint 2. A miss at a powered look is a null at this scale (P8
amendment): NULL-RECORD, axis pool size times input width, one 10x re-test before any deletion.

**Ambition record (raising-ambition, self-applied).** Axis: how the brain chooses its new neurons. Rungs:
(1) re-read the counted run (B: not enough); (2) this row, competitive survival by the door's own measure on one
fixture; (3) the same rule across the G10 problem family with the selection row live, so reuse-first and grow-second
are tested together. Picked: rung 2. Rung 3 is ruled out by P4c's amendment and the selection row's state: G10 S2
is not built, so there is nothing to test it with. Outside judge: POOL-RANDOM (P8 item 2), plus reviewers A and B.

## 7. Questions for A and B

- **Q4 (lead).** Endpoints as in section 6 (solve first, final-solution margin second), or something else?
- **Q1.** Births in the random-feedback form (proposed: the biology puts the choice at survival, and SHAM's units
  are the ones that gave room for learning) or the witness form ("best of 4 GROWTH")?
- **Q2.** Staged certificate as the survival score (exact, up to 4 times the staging), or Eq. 6 on the live
  residual after a dev probe?
- **Q3.** k = 4 reuses `K_CANDIDATES`; chosen, not derived. A report-only sweep of k in {2, 4, 8} on exposed
  seeds, or freeze 4?
