# G4 Part B2: does measured brain wiring show shared partners beyond distance? (DESIGN r1, 2026-12-28)

Status: DRAFT pre-registration for reviewers A and B. No H01 connection has been paired with a position by this row.
Spec: `specs/022-unified-brain-arc/evidence/g4-wiring-prior.md` 3.1b, 2.14 A8 / A9 / A12, and the Part B2 amendment
(line 937). Code: `src/snn_data_lake/instruments/h01_partb2_shared.py`, tests `tests/test_h01_partb2_shared.py`.

## 1. The question

Two neurons that have a partner in common may be more likely to be connected. The growth rule has a place for this
(`1 + beta * m`, m = partners in common) and runs at beta = 0 because nobody has measured it. Neurons that sit close
together share partners anyway, so the question is whether H01 shows more than that.

The registered model corrects for distance, depth, pathway and degree. Development worlds show this is not enough
(section 5): when each axon field simply sits off its cell body, with no partner rule at all, the registered model
reads a beta of 0.21, where a true 0.2 reads 0.23. So this row asks two questions in order: is there a bonus beyond distance and
degree (model 1), and is it about the SAME neuron rather than about any neuron in that spot (model 2)?

## 2. What H01 has already told us (exposure)

- Edges already joined to positions by earlier rows: T3's 3-D fit; the F4 lateral kernel read (seeds 10350-10357,
  `RECORD-f4-h01.json`: kernel, pathway amplitudes, dbar, 880 reciprocal pairs, 55,156 of 70,001 links kept); T4's
  larger-N read, which used that kernel.
- Consequence: H01's lateral kernel is NOT held out from this row. It is used only to make planted worlds. The H01
  fit here uses a free step function of distance and never the exported kernel. A text search found no earlier row that counted shared
  partners or anything that needs a two-step path. The reciprocal count touches the pair, not a third neuron.
- Read by this row so far, all on A8's permitted list: file hash, positions, layer, sign, type, and the out- and
  in-degree of each neuron. H01's degrees fix how many partners a neuron has, not who they are.
- H01 is one piece of one person's cortex. The eight partition seeds re-split it; they are not eight samples.

## 3. The measurement

Domain: Part B-L's kept pairs (frame F4, depth difference <= 200 um, frame-ambiguous pairs out) with lateral distance
< 400 um: 17,295,910 ordered pairs. Links outside the domain are dropped from the graph and from m; the read reports
how many.

For an ordered pair i -> j the expected number of links is

    model 1   out_i * in_j * A[pathway, 196] * R[depth, 8] * K[distance, 40]             * (1 + beta * m_ij)
    model 2   out_i * in_j * A[pathway, 196] * R[depth, 8] * K[distance, 40 x 9 strata]  * (1 + beta * m_ij)

- m_ij: neurons linked (either direction) to both i and j. The pair's own link never counts.
- The 9 strata cut s_ij at quantiles inside each distance step. s_ij is the number of partners i and j would be
  expected to share if each shared partner were swapped for a random cell body within 75 um of it, chosen in
  proportion to its degree. If i and j just send their axons to the same place, s carries it and beta in model 2
  falls. If they pick the same neuron, s does not carry it.
- Fit: Poisson likelihood by iterative proportional fitting; beta by Newton steps. A fit that has not settled in 60
  sweeps refuses the read.

Hold-out (A12, unchanged): every ordered pair, linked or not, goes to one of 5 folds from stream 2 of the partition
seed; m, s, the strata cuts and all factors come from the other four folds' links only; the gain is the held-out
log-likelihood with beta minus without it, in nats, summed over folds. beta is the mean over folds, so it is fitted
on a graph with 4/5 of the links (disclosed by A12; the full-graph value is reported beside it). Only the gains decide.

Region blocks (ruling 22): each gain is also split by the polar-angle quartile of neuron i. Reported, never a veto.

### Declared changes to the frozen text (need A and B's yes)

1. Degrees are shrunk: out_i and in_j are (k + a) / (E + a), a by maximum likelihood, instead of the raw count. About
   a quarter of the neurons have out-degree 0 in the file, and a raw 0 gives a held-out link probability 0.
2. The distance term is a free step function, not the exported kernel, so a misfit of that kernel cannot pass as beta.
3. Model 2 and its look-alike worlds are new. They can only make a PASS harder.
4. Poisson instead of binomial likelihood (planted probabilities are capped at 0.9; 249 of 17 M pairs reach it with no look-alike, 2,432 at strength 3).

## 4. The planted worlds (H01 positions and degrees, never its links)

| rows | world | worlds | must do |
|---|---|---|---|
| N0_bar | distance, depth, pathway, degree only | 12 | set the no-bonus bars |
| N0_check | the same | 8 | never PASS |
| L0.5, L1, L2, L3 _bar | look-alike, strength 0.5 / 1 / 2 / 3 | 12 each | set the look-alike bars |
| L0.5, L1, L2, L3 _check | the same | 4 each | never PASS |
| S0.15 | beta 0.15 | 8 | PASS in at least 6; mean beta of both models within 25 % |
| S0.2 | beta 0.2 | 4 | PASS in at least 3; the same recovery |
| S0.2_L1 | beta 0.2 AND look-alike strength 1 | 4 | PASS in at least 3; beta reported only |
| S0.1 | beta 0.1 | 4 | reported only: near the detection limit |

Look-alike of strength v: every axon field is moved off its cell body by a normal draw of 30 v um on each of the two
tangential axes and its width is multiplied by a log-normal of SD 0.3 v. No partner rule.

Bonus worlds: links redrawn in turn with p * (1 + beta m), 8 sweeps, with the degree factors re-tuned every sweep.
Without that re-tuning a beta of 0.5 ran away into hubs in development.

Bars: a one-sided normal tolerance bound on the held-out gain over the bar worlds (95 % of such worlds fall below it,
with 95 % confidence), and never below 0. If any "must do" fails, the reading is REFUSED, H01 is not read, and T4 stays at beta = 0 with the clause
"untested" (3.1b).

## 5. Development worlds (seeds 10060-10099, development range, no claim)

34 worlds, one partition each; mean (SD between worlds); gains in nats. Every world: `specs/022-unified-brain-arc/evidence/g4-partb2/DEV-worlds-1228.json`.

| look-alike | true beta | worlds | beta, model 1 | gain 1 | beta, model 2 | gain 2 | location effect |
|---|---|---|---|---|---|---|---|
| 0 | 0 | 5 | 0.026 (0.004) | -21 (3) | 0.015 (0.007) | -6 (4) | -1500 (66) |
| 0 | 0.05 | 1 | 0.104 | -1 | 0.083 | 17 | -1697 |
| 0 | 0.1 | 3 | 0.125 (0.008) | 39 (13) | 0.092 (0.012) | 48 (13) | -1508 (18) |
| 0 | 0.15 | 4 | 0.179 (0.008) | 110 (29) | 0.139 (0.008) | 96 (20) | -1497 (26) |
| 0 | 0.2 | 3 | 0.233 (0.012) | 237 (15) | 0.187 (0.020) | 201 (22) | -1539 (112) |
| 0.5 | 0 | 3 | 0.041 (0.009) | -19 (9) | 0.023 (0.008) | -4 (7) | -1484 (19) |
| 1 | 0 | 4 | 0.094 (0.005) | 12 (14) | 0.049 (0.009) | 8 (8) | -1300 (77) |
| 1 | 0.1 | 1 | 0.219 | 252 | 0.143 | 154 | -1237 |
| 1 | 0.2 | 2 | 0.356 (0.001) | 653 (20) | 0.241 (0.000) | 391 (10) | -970 (55) |
| 2 | 0 | 3 | 0.212 (0.008) | 262 (22) | 0.074 (0.004) | 56 (12) | 282 (92) |
| 2 | 0.2 | 1 | 0.559 | 1334 | 0.330 | 647 | 532 |
| 3 | 0 | 3 | 0.275 (0.018) | 360 (61) | 0.085 (0.013) | 59 (22) | 1444 (53) |
| 4 | 0 | 1 | 0.344 | 452 | 0.098 | 66 | 1908 |

What they show:

- With no bonus, model 1 still fits beta 0.03 but the held-out gain is negative, so the gain decides, not beta.
- A look-alike of strength 2 gives model 1 the beta (0.21) and the gain of a true 0.2. Model 1 alone would call it
  shared partners. Model 2 cuts it to 0.07 and a gain of 56, below what a true 0.15 gives (96), but not to zero. That is why the
  look-alike bars exist, and why H01's own location effect picks which of them applies.
- The location effect is negative when there is none: 320 extra factors are fitted to noise. It separates strengths 2
  and 3 from the rest; it does not separate 0, 0.5 and 1 well, so a graph that looks like 0 is held to the bar of 1 as well.
- An earlier trial version stopped its fits too soon, and the no-bonus world scored with it showed a false gain of 48. The
  stop rule was fixed, all worlds above are from the fixed code, and a test now compares it with a much tighter stop.
- Tried and dropped: a second covariate added to model 1 (it absorbed a true beta), and strata of the partners
  expected from distance alone (they left most of the look-alike in place). The 75 um radius was picked on these worlds from
  50, 75 and 100. The rules in section 6 were settled after seeing them. No claim rests on them.

## 6. The reading of H01 (first line that applies)

A gain must clear its bar on average over the eight partitions and by the paired t rule (1.895).

1. REFUSED: the planted stage does not hold, or a fit does not settle.
2. RED_NO_BONUS: model 1's gain from beta is not above the N0 bar. beta stays 0.
3. NOT_SEPARATED_LOCATION_TOO_STRONG: H01's location effect (gain of the strata over distance alone, no beta) is
   larger than that of the strongest look-alike. beta stays 0.
4. NOT_SEPARATED: model 2's gain from beta is not above both the N0 bar and the look-alike bars. The look-alike bars
   used are those up to the first strength whose location effect is at least H01's in every one of its worlds.
5. PASS: shared partners beyond distance, depth, pathway, degree and partner location, in this tissue sample.

May say on PASS: the sentence in 5, and model 2's beta as a rough size only: with a location effect present it reads
high (a planted 0.2 read 0.24 at strength 1 and 0.33 at strength 2). May NOT say: that neurons look for shared partners (hidden cell
subtypes, or one axon wrongly split or joined by the reconstruction, could do the same), or anything about other
tissue. May NOT say on 2: that H01 has no partner effect, only that it is smaller than section 7's detectable size.

A null is recorded as
`NULL-RECORD: shared-partner bonus | units=14215 | ticks=n/a | seeds=8 | mde=0.15 | retest=<denser reconstruction>`.

What a PASS does not do: the growth rule still runs at beta = 0. Handing beta to `growth/wiring_prior.py` needs its own
clearance file, as the lateral kernel did. beta is never fitted on, or compared with, modularity.

## 7. Sample size (P1)

One-shot design: H01 is one graph and is read once on a fixed count of eight partitions, because more partitions add no
tissue and no second look is possible. No look, spending or futility rule applies; the cap is the plan itself.

- Measured SD between worlds (one partition each, section 5): gain 1 is 3 with no bonus and 29 at beta 0.15; gain 2 is
  4 with no bonus, 8 / 12 / 22 at look-alike strength 1 / 2 / 3, and 20 at beta 0.15.
- Effect (mde): beta 0.15 with no strong location effect. A simulation of this plan from the measured means and SDs
  (2,000 repeats, normal draws, SDs floored at half the pooled value; `/mnt/project-files/g4-partb2/proto/power.py`)
  gives a PASS rate of 0.97 at beta 0.15, 0.80 at 0.1, 0.14 at 0.05, and at most 0.001 for every world with no bonus.
  With strength 2 present, a planted 0.2 passed; smaller values there are not measured.
- Target: 0.90 for one graph at the mde (0.97 simulated), and 0.90 that the planted stage holds when the instrument
  works (0.95 simulated).
- Limit: these SDs come from 1 to 5 worlds per row and are rough. The planted stage measures them again with 12.

## 8. How it could fool us, and the check for each

| failure | check |
|---|---|
| a held-out link leaks into m, s or a degree | test: changing only held-out answers leaves both betas identical |
| the pair's own link counts | test: m against a dense count; s against its definition with the own link removed |
| nanometres read as micrometres | the F4 population refuses |
| H01 read early or twice | `read_h01` refuses without: a holding planted record made by this exact source and plan, A's and B's signatures over this design's and that record's hashes, eight claimed seeds, and no earlier record |
| spent seeds reused | 10350-10357 refused by name; a wrong number of seeds is refused |
| a rule that cannot fail | every reading above is reached by a test |
| a look-alike we did not plant | stated limit. s is built from cell bodies, so an effect finer than 75 um that is not about the same neuron could still pass |

## 9. Seeds and cost

Planted stage: 104 worlds, one seed each. H01: 8 partition seeds. 112 in all.

- H01 partitions: 10358-10365 (this row's registered range).
- Planted, in plan order: 10366-10399 (34, the rest of that range), then 261612-261681 (70). 261682-261686 are spare.
- Free check, 2026-12-28: the keeper checked the seed board, main, PR 245 and the PC's folder names. This row searched the
  text files at the tip of all 480 branches, single numbers and written spans: 10358-10399 is named as seeds only for Part
  B2, and 261612-261686 is not named at all. Older commits were not searched. Nothing is claimed until A and B sign.
- Development used 10060-10098 only. 10350-10357 stay spent.

Measured cost: 150 to 250 core-seconds a world, so about 5.5 core-hours for the planted stage (about 1.5 hours on a
4-core cloud machine) and about half an hour for the H01 read. No PC time.

## 10. Order

1. A and B sign this text. 2. C and D read the code. 3. Seeds claimed and written into the module (that commit is
read again). 4. Planted stage in the cloud. 5. A and B read the planted record and sign its hash. 6. One H01 read.
