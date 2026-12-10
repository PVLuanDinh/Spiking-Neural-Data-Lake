# G3 survival draw: new neurons are born varied and kept by competition (DESIGN r3 FROZEN, 2026-12-08; TEXT, NOT BUILT)

**Status:** r3, FROZEN: A and B confirmed r2 (7c78881a, relays 15:18Z) and settled D1 and D2 (section 8); r3
folds A's three D2 conditions and B's report-only licence-loss line, nothing else. Build may proceed, switched
off; no seed is claimed until the pre-claim simulation passes. r2 folded A's and B's reads of r1 (1336acbb, both CONFIRM WITH CHANGES, relays 15:16Z); the two
points they disagree on are put to debate in section 8. Nothing here is built. No seed is claimed by this text.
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

### 2.3a Why a staged "robust" lift later met refusing nights (B's HIGH line)

Not different perturbation sets: the state moved. SHAM 50194's offer at epoch 50 staged SEPARABLE_IN_CONE on all 14
reads (2.639, jitter robust). Teaching went on to epoch 400 after the admit, and by then the checkpoint read 12
SEPARABLE_IN_CONE + 1 UNRESOLVED, which the nights refused as CONSOLIDATE_SENSITIVE. 50197 (2.918 at epoch 100) ended
UNRESOLVED and the nights refused it as CONSOLIDATE_KIND. So a staged lift is a statement about the state at the
offer; this rule's licence (step 3) is read on the same staged state, and the nights still re-judge.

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
3. **Licensing filter (A and B, HIGH).** Each candidate left after step 2 is staged. It is ELIGIBLE only if its
   staged re-certificate passes the night's own licence: the robust licensing kind on all 14 perturbation reads
   (the same decision the ablation uses), margin >= T, in band.
4. **Competitive survival.** Among the eligible, the largest staged margin survives; ties go to the lowest j.
   Margin only ranks licensed candidates (B: it is a tie-break among them, never a licence). This is the door's own
   measure read before the offer, not a proxy that 2.3 shows can be blind. Only the winner is offered; the door
   judges it unchanged.
5. **None eligible (in debate, section 8).** Proposed (A): grow nothing at this checkpoint; the 4 births are
   spent and logged with the best rejected margin and its kind; no re-draw until the next licensed checkpoint.
6. **Death spends ids.** A losing or ineligible candidate's staging leaves the actor byte-equal and spends only
   its own id (red R-LOSER-INERT). Losers count as births.
7. **Caps** stay `|S|` admissions; the draw cap `4|S|` counts licensed checkpoints that drew a pool; births are
   reported beside it.

Eq. 6 on the live residual is OUT of this row (A and B on Q2): it may come back only as its own row, after its
own dev probe shows an AUC clearly above 0.5 on exposed seeds.

What this is not: no change to the licence, the door, the column producer, the reader or the sleep install.

**P2 line.** `instruments/growth_campaign.targeted_source` is the existing best-of-k (taught path, Eq. 6 score).
This row is the posed grower's version with a different score; if confirmed, the two share one pool helper and the
score is the only argument, and the incumbent GROWTH draw is compared and the loser retired.

## 5. Never-forget and scale

- **P4b.** Every candidate trains against every solved actor's held texts; one that still fires on any dies before
  staging; the door's held_out.v1 exact check stays the only judge; an admitted unit's `w_in` is frozen after
  admission (`grown_code.GrownUnit`). A loser never enters the brain.
- **Cost.** Per licensed checkpoint: k trainings plus k = 4 staged re-certificates (scale line, A) (each about 22-26 s of column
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
- POOL-RANDOM (control, not the method): the same k births, training, elimination AND licensing filter; the
  survivor is drawn uniformly among the eligible by the key's own stream. It neuters exactly step 4. Assumption,
  stated (B, LOW): without the filter, a random survivor of k births lifts per offer like SHAM's one draw; with the
  filter it does not, so SHAM's figures are a planning proxy only.
- GROWTH: the incumbent, for the P2 comparison.

**Endpoints (written pre-data; endpoint 2 in debate, section 8):**
1. **counted_solve** (SOLVED-HELD by the frozen read), SURVIVE vs POOL-RANDOM, the counted run's paired sign rule
   (6 discordant pairs). SURVIVE vs GROWTH on counted_solve is a GUARD only (A): GROWTH is 8/8 here, so it can tie
   or lose, never win.
2. **SOLVED-LEARNED (settled, D2)**, SURVIVE vs GROWTH, the same paired sign rule; the adoption endpoint over the
   incumbent. Definition (A's conditions): (a) the frozen read is SOLVED-HELD before the first installing night,
   with the night schedule identical across arms; epochs-to-solve reported; (b) the run must still read SOLVED-HELD
   at run end, with never-forget checked as for installs (held_moved empty); a learned solve lost later does not
   count.
3. **Reported and pre-written (A):** the solved solution's normalised margin, `band_margin` = staged
   re-certificate margin / (w_max x feature scale) as `capacity_certificate`'s report-only band_margin computes it
   (BATTERY-OWED-PR23 lines 161 and 170), unsolved = 0, SURVIVE minus GROWTH paired; with max |w| beside it.
4. Reported beside, never a reading, per arm: solved-by-install vs solved-by-learning (A and B), offers to first
   lift, births per lift, checkpoints that grew nothing (with the best rejected margin and kind), admits minus k*,
   nights refused, wall time, and (B) the count of offers licensed at the offer but refused or UNRESOLVED at a night,
   with the epoch at which each licence was lost.

**Sample size (P1).** Planning
from the counted run (SHAM 5/8 as the POOL-RANDOM proxy; disclosed, it is not this rule's control): to show
8/8 vs 5/8 with the sign rule needs at least 6 discordant pairs; at a discordance of 3/8 per seed that has power
.59 at 16 seeds, .82 at 20 and .93 at 24 (exact binomial). Endpoint 2, sized separately (B): GROWTH learned 0
of 8 and SHAM 4 of 8, so the proxy discordance is about 4/8 (disclosed: SHAM, not SURVIVE); 6 discordant pairs at
1/2 per seed has power .90 at 16 and .98 at 20. Disclosed (A): .98 is a SHAM proxy; the pre-claim simulation
re-checks endpoint 2's power with the licensing filter assumed, and below .8 the row closes UNSIZED. **n = 20 (A).** One look at 20, no early stop; the planned n is
fixed before data. Owed before any seed claim (A): a simulation of the adoption reading at n = 20, including a
SURVIVE/GROWTH tie at 8/8 on endpoint 1, a planted null (POOL-RANDOM = SURVIVE) and a planted effect of the sizes
above; if it puts power under .8, the row closes UNSIZED, as T13 did.

**Reachable reds (built before any seed):**
- R-SURVIVOR-PLANTED: a pool whose staged margins are planted must keep the largest; a reversed order must pick the
  other end.
- R-ELIMINATE: a candidate planted to fire on one held text is never staged.
- R-POOL-SAME: SURVIVE and POOL-RANDOM produce byte-identical births on one seed.
- R-NO-WIN-AT-K1: with k = 1, SURVIVE and POOL-RANDOM are byte-identical (the score has nothing to choose).
- R-LICENCE-BEATS-MARGIN (B): a planted largest-margin candidate whose staged reads include a SENSITIVE one must
  lose to a licensed candidate with a smaller margin.
- R-NONE-ELIGIBLE (A): when all 4 fail the filter, nothing is offered, the 4 ids are spent, the log names the
  best rejected margin, and no second pool is drawn at that checkpoint.
- R-LOSER-INERT (A): staging a losing candidate leaves the actor's digest byte-equal and spends only its own id.

**Readings.** SURVIVE replaces the incumbent only if it beats POOL-RANDOM on endpoint 1 AND is not worse than
GROWTH on endpoint 1 (the guard) AND beats GROWTH on the adoption endpoint settled in section 8. Endpoint 1 alone
supports only "choosing by survival beats choosing at random among the same births". A miss at a powered look is a null at this scale (P8
amendment): NULL-RECORD, axis pool size times input width, one 10x re-test before any deletion.

**Ambition record (raising-ambition, self-applied).** Axis: how the brain chooses its new neurons. Rungs:
(1) re-read the counted run (B: not enough); (2) this row, competitive survival by the door's own measure on one
fixture; (3) the same rule across the G10 problem family with the selection row live, so reuse-first and grow-second
are tested together. Picked: rung 2. Rung 3 is ruled out by P4c's amendment and the selection row's state: G10 S2
is not built, so there is nothing to test it with. Outside judge: POOL-RANDOM (P8 item 2), plus reviewers A and B.

## 7. Settled by A and B on r1

- **Q1:** random-feedback births (B: witness births are near-identical, 0.289-0.302).
- **Q2:** the staged certificate, with the licensing filter of section 4 step 3; Eq. 6 out of this row.
- **Q3:** k = 4 FROZEN, labelled chosen, not derived; births per lift reported; no sweep. A k sweep becomes the
  NULL-RECORD's re-test axis only if this row reads null.
- **Q4:** counted_solve vs POOL-RANDOM first; vs GROWTH a guard; solved-by-install vs solved-by-learning split per
  arm; adoption endpoint in section 8.
- First live use, and the literal-vs-survival reading of "not random", stay Luan's.

## 8. Debate, round 1 -- SETTLED 15:18Z (A and B agree on both)

- **D1 settled: grow nothing.** B conceded and withdrew its fallback, the narrower form included (A: margin >= T is
  part of the night licence). B's fallback is recorded as the losing position.
- **D2 settled: SOLVED-LEARNED decides**, band_margin reported beside, with A's three conditions (section 6).

The round as it was put:

**D1. All 4 candidates fail the filter.** A: grow nothing, logged, no re-draw. B: keep the largest-margin lift,
labelled. Author's position: **A's.** The filter exists because a staged lift that is not robustly licensed is what
the nights refused on 50194 and 50197 (2.3a); admitting it anyway re-creates that failure and adds to admits minus
k*. B's information need is kept: the log carries the best rejected candidate's margin and kind, and the per-arm
count of checkpoints that grew nothing is reported. If B holds that starving a problem is the larger harm, the
fallback could be restricted to a candidate that passes every read except margin >= T; the author would accept that
narrower form, not an unlicensed lift.

**D2. Adoption endpoint over GROWTH.** A: normalised margin. B: SOLVED-LEARNED. Author's position: **B's as the
deciding endpoint, A's pre-written and reported beside it.** Reason: in 2.1 a big margin did not mean a solve (two
SHAM lifts at 2.6-2.9 ended NOT SOLVED), so a margin win could adopt a rule that solves less; SOLVED-LEARNED is a
solve, and it is the route A and B both flagged (GROWTH 0/8 learned, SHAM 4/8). It is also the better-powered
endpoint at n = 20 (.98). band_margin stays pre-written so the margin question is answered on the same seeds.

## 10. Pre-claim simulation result (2026-12-08, after the r3 freeze): the row closes UNSIZED

Sample-size status (dated 2026-12-10): UNSIZED_CLOSED

**DATED 2026-12-10 (A+B compose ruling at 45a73a1f3): UNSIZED_CLOSED.** Not run, no seed spent, no claim.
The closed record is this section (power sim `g3-survival-draw-power-sim-1208.py`: "CLOSED UNSIZED at n =
20" below). Any reopening is a new row with its own Sample size (P1) section.

The owed simulation (`g3-survival-draw-power-sim-1208.py`, seed 1208, 20,000 runs per cell) models one seed pair
as: a shared learned solve with probability L (the arms see the same teaching stream); C licensed checkpoints; at
each, k = 4 births, each eligible under the night licence with probability p_e, staged margins uniform on the
counted run's SHAM lift range 1.6-3.0; an admitted survivor reaches SOLVED-HELD with durability b = 1/7 (SHAM:
1 of 7 lifts installed). Planted effect: the largest-margin eligible birth is durable with probability `top`.
Planted null: durability does not depend on margin. Reading: the counted run's rule (6 or more discordant pairs
for SURVIVE, none against). Design check: discordance 3/8 all favouring reproduces .82.

| anchors | E1 power at n = 20, best case (top = 1) |
|---|---|
| measured: L = 0.5 (SHAM learned 4/8), p_e = 0.35 (7/20), C = 1-3 | 0.000-0.013 |
| p_e = 0.6, L = 0.5 | 0.000-0.250 |
| L = 0 (no learned solve), p_e = 0.35 | 0.023-0.217 |
| L = 0, p_e >= 0.6, C = 1 only | 0.92-1.00 (the only cells above .8) |

Planted null false wins: 0.000-0.004 in every cell (the rule is safe; it is blind). Why: the licensing filter
makes POOL-RANDOM offer only licensed births too, so the two arms differ only when two or more births are eligible
AND they pick differently AND that choice changes the solve; learned solves are concordant; one reverse pair voids
a win. Endpoint 1 is a reading of SURVIVE (adoption requires it), so under r3's own rule ("below .8 the row closes
UNSIZED, as T13 did") **the row closes UNSIZED before any seed or driver build.** This is not a null on survival
selection; it names its scale (n = 20, the r3 rule, the counted run's anchors). No seed is requested.

Built and kept on this branch only: the pure pieces (`growth_loop.birth_key`, `survival_licence`, `survive_pick`,
`best_rejected`) with 16 tests (b7b9f19dc). They have no live caller; under P3 they are retired with the row unless
A and B re-size it (a different endpoint with a denser signal, e.g. per-checkpoint licence survival, not a larger n).

## 11. Closing record (2026-12-08, A and B both chose (a))

**CLOSED UNSIZED** at n = 20 under the r3 rule and the counted run's anchors. This is not a null on survival
selection and not a NULL-RECORD. Evidence kept: this text and `g3-survival-draw-power-sim-1208.py`. A re-ran the
simulation at 4,000 runs per cell: design check 0.81, measured anchors 0.000-0.012, best cell 0.236, planted-null
false wins 0.000-0.001. B added that margin order showed no link to durability in the counted run: SHAM 2.393
installed, while 2.639 and 2.918 lost their licence.

**Retired under P3:** `growth_loop.birth_key`, `survival_licence`, `survive_pick`, `best_rejected` and
`tests/test_survival_draw.py` (16 tests). They had no live caller and are removed by revert 123d58e74. They can be
recovered from b7b9f19dc by its sha.

**No re-size on a denser endpoint (B).** That would be post-hoc hunting over clustered data.

**Re-open trigger (A):** a problem family where GROWTH counted_solve is 6/8 or lower, or where admits minus k*
is high.

**Proposed next, its own row, waiting on Luan's direction (B):** what makes a lifted problem learnable by the
reader's rule, not only installable (GROWTH learned 0/8 vs random 4/8; 2.3a licence wear). The first step would
be a report-only look at exposed seeds 50190-50197, comparing per admitted unit the reader-rule margin against
the certificate margin.
