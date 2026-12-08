# G3 survival draw: new neurons are born varied and kept by competition (DESIGN r0, 2026-12-08, TEXT ONLY, NOT BUILT)

**Status:** r0 for reviewers A and B (via the coordinator). Nothing here is built or run. No seed is claimed by this
text. Branch `claude/project-thread-20muvq`, cut from PR 23 head 929c64a1d. A NEW design row: it restores no T13
code, and it inherits as EXPOSED the spent blocks 9752-9767 (T13) and 50190-50197 (unit-source re-cut).

**Ask (Luan, via the coordinator, 2026-12-08):** new neurons should be drawn by a brain-like rule, not at random.
Keep never-forget (P4b). Weigh scale to millions of neurons.

## 1. What is random in the draw today (code at 929c64a1d, `growth/growth_loop.py`)

| arm | what makes a candidate | random parts |
|---|---|---|
| GROWTH (incumbent, unit-source row r1) | `trace_train` witness form: trained toward the certificate's witness target for ONE support item; column by witness sensitivity | `selective_w0` (Gaussian start row 0.1 / 0.05 from the key) and `witness_item` (which support item, crc32 order) |
| SHAM | `trace_train` random-feedback form (fixed random B on the reader's residual); `sham_column` (8 random keyed lines) | B, the column lines and signs |

So GROWTH is already error-directed in what it trains toward; its randomness is the start row and the item order.

## 2. What the counted run says about the two kinds of unit (recomputed from the 24 job files at c63353fcb)

Per offer, the staged re-certificate's margin (bar T = 0.211 on every seed):

| seed | GROWTH offers: margins | SHAM offers: margins |
|---|---|---|
| 50190 | 0.290 | 0.039, 0.039, 0.039, **2.393** |
| 50191 | 0.100, 0.302 | 0.100, 0.100, 0.039, 0.039 (no lift) |
| 50192 | 0.290 | 0.039, 0.039, **2.262** |
| 50193 | 0.289 | **1.647** |
| 50194 | 0.111, 0.377 | 0.039, **2.639** |
| 50195 | 0.291 | **2.995** |
| 50196 | 0.291 | **2.871** |
| 50197 | 0.290 | 0.100, 0.039, 0.039, **2.918** |

- GROWTH lifts on 8 of 10 offers, but only just: every lift lands at 0.29-0.38, 1.4-1.8 times the bar.
- SHAM lifts on 7 of 21 offers (33%), and when it lifts the margin is 1.6-3.0, 8-14 times the bar.
- This fits A's and B's unexplained observation (no GROWTH seed was later solved by ordinary learning; 4 SHAM
  seeds were): the targeted unit makes the problem separable only at the band edge, a random unit that lands
  makes it separable with room to spare.

Report-only, from 8 seeds on one fixture. It is the reason for this row, not a reading.

## 3. What brains do at the draw step (two web rounds, 2026-12-08)

The finding that matters: **brains do not wire a new neuron to the problem at birth. They make more new neurons and
synapses than they keep, with fairly unspecific wiring, and keep the ones whose own input-driven activity wins a
competition.** The randomness is at birth; the selection is at survival.

| finding | source (what was read) | maps to | used here? |
|---|---|---|---|
| New dentate neurons survive or die by their OWN NMDA-receptor input activity, competitively, in a short critical period after birth | Tashiro et al. 2006, Nature 442:929 (abstract) | keep-or-discard decided per candidate from its own activity on the stuck items, against rival candidates | **yes: the mechanism** |
| Many more adult-born neurons are made than survive; survival is experience-dependent | Aimone et al. 2014, Physiol Rev (search snippet); Kempermann 2015 (snippet) | a pool of births per draw, most discarded | **yes: pool of k** |
| Cascade-correlation: a pool of candidate units, each trained, the one whose output covaries most with the residual error is installed and its input weights frozen | Fahlman & Lebiere 1989, NeurIPS (section 1 read) | the survival score and the freeze | **yes, through the existing Eq. 6 `contribution`** (section 4) |
| Spine turnover predicts learning; new spines cluster near recently potentiated synapses ("hotspots") | Frank et al. 2018, Nat Commun 9:422 (abstract); Harris 2020, Curr Opin Neurobiol (snippet) | where a birth's input lines start | no: a second mechanism, named for a later row |
| Immature neurons are hyperexcitable and broadly tuned before they sharpen | Kim et al. 2023 (snippet); Aimone review (snippet) | a lowered threshold during the candidate's training | no: named for a later row |
| Memory allocation goes to neurons with higher relative excitability (CREB), limited by lateral inhibition | Han et al. 2007, Science (snippet); Josselyn 2010 (snippet); Rao-Ruiz et al. 2019 (snippet) | which EXISTING neurons get recruited | no: this is the selection row's (G10 S2). The winner-take-all among the pool below is the same competition in kind |
| Allocation follows the cells whose input synapses get potentiated by learning | Jeong et al. 2021, Nat Commun 12:3915 (abstract) | which existing neurons | no: selection row |
| Memories made close in time share neurons | Cai et al. 2016, Nature (title only) | linking problems | no: selection row |
| Add neurons where a layer's reconstruction error is high | Draelos et al. 2016 (snippet) | WHEN to grow | already done: the certificate licence |
| Dopamine/acetylcholine gate plasticity | generic review hits only | a third factor on growth | dropped as a source: nothing specific read. The certificate licence already acts as the gate |

Not read in full: Malakasis et al. 2023 (synaptic turnover in SNNs; only the title loaded). Not cited.

## 4. The proposed rule: ONE mechanism, the survival choice

At each licensed CAPACITY checkpoint (licence unchanged, `source_licensed`):

1. **Birth.** Draw a pool of `k = K_CANDIDATES = 4` candidates with THE one source, `trace_train`, in its
   random-feedback form (SHAM's training, byte for byte: gated_v1, 200 epochs, eta 0.05, clamp 4.0, sign +1,
   the same held negatives). Candidate j gets stream key `candidate_stream_key(seed, problem, ordinal) + ":b<j>"`.
   No new trainer, no new source (R-ONE-SOURCE holds).
2. **Elimination.** A candidate that crosses threshold on any held negative after training dies (held silence,
   the never-forget condition already used by the door).
3. **Competitive survival.** Among the rest, the survivor is the candidate with the largest
   `candidate_lifecycle.contribution(feature, residual)`: `feature` = its graded response on the support items
   (`grown_code.segment_psp`, as `targeted_source` reads it), `residual` = the reader's `y - p` on those items.
   That is the existing Eq. 6 residual reduction, the cascade-correlation criterion in this tree; no new score.
   Ties go to the lowest j. Only the survivor is staged and offered; the door judges it unchanged.
4. **Death spends ids.** Losers and eliminated candidates spend their ids and count as births (as refused draws do).
5. **Caps** stay `|S|` admissions; the draw cap counts offers (`4|S|`), and births are reported beside it.

What this is not: no change to the licence, the door, the column producer, the reader, or the sleep install.

**P2 line.** The best-of-k scaffolding already exists in `instruments/growth_campaign.targeted_source` (k = 4,
Eq. 6 on validation, losers never admitted) for the taught learner. This row brings the same choice to the
grower's posed source rather than adding a second chooser; if confirmed, the two become one helper, and the
incumbent GROWTH form and this rule are compared (section 6) and the loser retired.

## 5. Never-forget and scale

- **P4b.** Every candidate trains against every solved actor's held texts; a candidate that still fires on one dies
  before any offer; the door's held_out.v1 exact check stays the only judge; an admitted unit's input row is frozen
  (as today). A loser never enters the brain, so it cannot move anything solved.
- **Cost per licensed checkpoint:** k trainings, `O(k (|S| + |negatives|) epochs window)`, plus `O(k |S|)` scoring,
  plus ONE staged re-certificate. The counted run's SHAM made 21 offers at about 21 s of staging each; the
  survival draw stages at most one per checkpoint. Nothing here grows with the brain's total neuron count, so it
  is the same work at a million neurons. The cost that does grow is the held-negatives list, which needs the
  inverted index the unit-source row already owes (its section 9); this row inherits that debt and adds none.
- **Live:** built switched off (the default source unchanged); first live use is Luan's.

## 6. Pre-registration sketch (frozen only after A and B confirm; no seed runs before)

**Fixture:** i.S1C0, as the counted run, fresh seeds from the board.

**Arms (paired, same seeds):**
- SURVIVE: section 4.
- POOL-RANDOM (the control that is not the method): the SAME k births, training and elimination; the survivor is
  drawn uniformly by the key's own stream. It neuters exactly step 3, so a win cannot come from best-of-k cost or
  the elimination alone.
- GROWTH: the incumbent (k = 1, witness form), for the P2 comparison.
- BARE is not re-run: it is 0/8 on this fixture and licenses nothing new.

**Endpoints (one-sided, Bonferroni over the two, alpha .025 each):**
1. **Margin at first lift**, SURVIVE minus GROWTH, paired: the staged re-certificate margin of the problem's
   first judged lift; 0 when the caps end with no lift. Claimed effect: +1.0 (GROWTH sits at 0.29-0.38; SHAM's
   lifts are at 1.6-3.0).
2. **Offers to first lift**, POOL-RANDOM minus SURVIVE, paired; no lift = cap + 1. Claimed effect: 1.0 offer.
3. Reported beside, never a reading: counted_solve per arm, solves by ordinary learning (B's learned-route
   question), admits minus k*, max |w|, births per lift, wall time.

**Sample size (P1).** Planning SDs from the counted run (they are SHAM-vs-GROWTH and SHAM-alone figures, not this
rule's; disclosed): margin paired SD 1.00 (SHAM minus GROWTH, no lift = 0); offers-to-lift SD 1.60 (SHAM, no lift = 5). Normal form
at alpha .025 one-sided and power .8: endpoint 1 needs 8 seeds, endpoint 2 needs 21. Sequential: looks at 8, 16 and 24 seeds,
O'Brien-Fleming spending, non-binding futility, hard cap 24. The simulation check of the boundaries (planted
null and planted effect) is owed before seeds are claimed. If a pilot shows a paired SD that puts the cap
under power .8 for the claimed effects, the row closes UNSIZED, as T13 did, and no counted seed runs.

**Reachable reds (built before any seed):**
- R-SURVIVOR-PLANTED: a pool where one candidate's feature follows the residual and the others are constant must
  pick that one; flipping the residual's sign must not change the pick (Eq. 6 is sign-free, as
  cascade-correlation's |covariance| is).
- R-SURVIVE-PERMUTED (dev, on exposed seeds only): with the residual permuted across items, SURVIVE must lose its
  offers-to-lift edge over POOL-RANDOM; if it keeps it, the score is not reading the error.
- R-ELIMINATE: a candidate planted to fire on one held text never reaches the door.
- R-POOL-SAME: SURVIVE and POOL-RANDOM produce byte-identical birth rows on one seed.

**Readings.** SURVIVE is adopted over GROWTH only if endpoint 1 crosses AND counted_solve is not worse. The
"brain-like choice beats random choice" claim needs endpoint 2 to cross. A miss on both at a powered look is a
null at this scale (P8 amendment): NULL-RECORD with units acted on, offers, seeds and mde; the scaling axis
proposed is pool size times input width, 10x for the re-test; no deletion before it.

## 7. Questions for A and B

- **Q1.** Births in the random-feedback form (SHAM's) or the witness form (GROWTH's)? Proposed: random-feedback,
  because section 2 says the witness form lands at the band edge, and the biology puts the specificity in
  survival, not birth. Witness-form births would make this "best of 4 GROWTH".
- **Q2.** Is `segment_psp` the right feature on the posed code, or the reader's own drive per item?
- **Q3.** k = 4 reuses `K_CANDIDATES`; it is chosen, not derived. Sweep k in {2, 4, 8} on the exposed seeds as
  report-only, or freeze 4?
- **Q4.** Should endpoint 1 be the first-lift margin or the margin of the final solution (A's next-row finding
  asks for certified margin and max |w| of the installed or learned solution)?
