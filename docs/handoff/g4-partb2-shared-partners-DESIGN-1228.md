# G4 Part B2: does measured brain wiring show shared partners beyond distance? (DESIGN r2, 2026-12-28)

Status: DRAFT pre-registration. r1 was read by A, B, E and F; section 11 lists what r2 changes. No H01 connection has been paired with a position by this row.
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
- The 9 strata cut s_ij at quantiles inside each distance step. s_ij stands for the partners i and j would share if they
  picked places, not neurons. For each partner k of i, count j's links to the cell bodies within 75 um of k (k itself
  left out), times k's degree over the summed degrees of those bodies; add over k; average the i and j directions; the
  pair's own link is out. If i and j just send their axons to the same place, s carries it and beta in model 2 falls.
  If they pick the same neuron, s does not carry it.
- Fit: Poisson likelihood by iterative proportional fitting; beta by Newton steps. A fit that has not settled in 60
  sweeps refuses the read.

Hold-out (A12, unchanged): every ordered pair, linked or not, goes to one of 5 folds from stream 2 of the partition
seed; m, s, the strata cuts and all factors come from the other four folds' links only; the gain is the held-out
log-likelihood with beta minus without it, in nats, summed over folds. beta is the mean over folds, so it is fitted
on a graph with 4/5 of the links (disclosed by A12; the full-graph value is reported beside it). Only the gains decide.

Also reported, no veto: the part of each gain that comes from pairs touching the 1 % of neurons with the most links (B),
and the part of the location effect that comes from links in an empty stratum (E; section 5).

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
| L0.5, L1, L2, L3 _bar | look-alike "axon", strength 0.5 / 1 / 2 / 3 | 12 each | set the first family's bars |
| L0.5, L1, L2, L3 _check | the same | 4 each | never PASS |
| M0.5, M1, M2, M3 _bar | look-alike "both", the same strengths | 12 each | set the second family's bars |
| M0.5, M1, M2, M3 _check | the same | 4 each | never PASS |
| S0.2 | beta 0.2 | 8 | PASS in at least 6; mean beta of both models within 25 % |
| S0.2_L1 | beta 0.2 AND look-alike strength 1 | 4 | PASS in at least 3; beta reported only |
| S0.15, S0.1 | beta 0.15, 0.1 | 4 each | reported only: below the mde |

Look-alike "axon" of strength v: every axon field is moved off its cell body by a normal draw of 30 v um on each of the
two tangential axes and its width is multiplied by a log-normal of SD 0.3 v. Look-alike "both" (A): the field that a
neuron's inputs land on is moved too, by its own draw of the same size. No partner rule in either.

Bonus worlds: links redrawn in turn with p * (1 + beta m), 8 sweeps, with the degree factors re-tuned every sweep.
Without that re-tuning a beta of 0.5 ran away into hubs in development.

Bars: a one-sided normal tolerance bound on the held-out gain over the bar worlds (95 % of such worlds fall below it,
with 95 % confidence), and never below 0. If any "must do" fails, the reading is REFUSED, H01 is not read, and T4 stays at beta = 0 with the clause
"untested" (3.1b).

## 5. Development worlds (seeds 10060-10099, development range, no claim)

51 worlds, one partition each; mean (SD between worlds); gains in nats. Every world: `specs/022-unified-brain-arc/evidence/g4-partb2/DEV-worlds-1228.json`.

| look-alike | true beta | worlds | beta, model 1 | gain 1 | beta, model 2 | gain 2 | location effect |
|---|---|---|---|---|---|---|---|
| none | 0 | 6 | 0.025 (0.004) | -21 (3) | 0.014 (0.008) | -6 (3) | -1494 (61) |
| none | 0.05 | 1 | 0.104 | -1 | 0.083 | 17 | -1697 |
| none | 0.1 | 3 | 0.125 (0.008) | 39 (13) | 0.092 (0.012) | 48 (13) | -1508 (18) |
| none | 0.15 | 4 | 0.179 (0.008) | 110 (29) | 0.139 (0.008) | 96 (20) | -1497 (26) |
| none | 0.2 | 3 | 0.233 (0.012) | 237 (15) | 0.187 (0.020) | 201 (22) | -1539 (112) |
| axon 0.5 | 0 | 3 | 0.041 (0.009) | -19 (9) | 0.023 (0.008) | -4 (7) | -1484 (19) |
| axon 1 | 0 | 4 | 0.094 (0.005) | 12 (14) | 0.049 (0.009) | 8 (8) | -1300 (77) |
| axon 1 | 0.1 | 1 | 0.219 | 252 | 0.143 | 154 | -1237 |
| axon 1 | 0.2 | 2 | 0.356 (0.001) | 653 (20) | 0.241 (0.000) | 391 (10) | -970 (55) |
| axon 2 | 0 | 3 | 0.212 (0.008) | 262 (22) | 0.074 (0.004) | 56 (12) | 282 (92) |
| axon 2 | 0.2 | 1 | 0.559 | 1334 | 0.330 | 647 | 532 |
| axon 3 | 0 | 3 | 0.275 (0.018) | 360 (61) | 0.085 (0.013) | 59 (22) | 1444 (53) |
| axon 4 | 0 | 1 | 0.344 | 452 | 0.098 | 66 | 1908 |
| both 0.5 | 0 | 4 | 0.064 (0.010) | -15 (8) | 0.038 (0.009) | 0 (4) | -1473 (87) |
| both 1 | 0 | 6 | 0.140 (0.007) | 87 (21) | 0.072 (0.007) | 35 (14) | -906 (70) |
| both 2 | 0 | 3 | 0.296 (0.025) | 370 (103) | 0.139 (0.016) | 124 (49) | 730 (78) |
| both 3 | 0 | 3 | 0.352 (0.020) | 424 (43) | 0.177 (0.023) | 156 (27) | 1172 (110) |

What they show:

- With no bonus, model 1 still fits beta 0.03 but the held-out gain is negative, so the gain decides, not beta.
- A look-alike of strength 2 gives model 1 the beta (0.21) and the gain of a true 0.2. Model 1 alone would call it
  shared partners. Model 2 cuts it to 0.07 and a gain of 56, below what a true 0.15 gives (96), but not to zero. That is why the
  look-alike bars exist, and why H01's own location effect picks which of them applies.
- A's second family fools model 2 more: a gain of 35 at strength 1 and 124 to 156 at strengths 2 and 3, against 8, 56 and
  59. Without its bars, a graph like "both 2" could have passed (gain 2 up to 180, against an "axon" bar of about 117).
- The location effect is negative when there is none. E explained it on two of these worlds: the strata take over part of
  the degree differences between neurons, so the fit shrinks each neuron's own degree factors harder, and nine steps
  replace part of what those factors knew. That is 60 to 73 % of the loss; it is not overfitting (the training pairs lose
  too) and not the pair's own link. Links in a distance-by-stratum cell with no training link are another part (about
  13 % in our worlds at full size). H01 and the planted worlds are scored the same way, and it is only used to
  compare them. It separates strengths 2 and 3 from the rest. It does not separate 0 from 0.5, so a graph that looks
  like 0 is often held to the bar of 1 as well. With the second family that bar is about 73, which costs power
  (section 7).
- The most connected 1 % of neurons carry 24 and 30 % of gain 1 and 12 and 16 % of gain 2 in the two worlds with a true
  0.15 where it was counted.
- An earlier trial version stopped its fits too soon, and the no-bonus world scored with it showed a false gain of 48. The
  stop rule was fixed, all worlds above are from the fixed code, and a test now compares it with a much tighter stop.
- Tried and dropped: a second covariate added to model 1 (it absorbed a true beta), and strata of the partners
  expected from distance alone (they left most of the look-alike in place). The 75 um radius was picked on these worlds from
  50, 75 and 100. The rules in section 6 were settled after seeing them. No claim rests on them.

## 6. The reading of H01 (first line that applies)

A gain must clear its bar on average over the eight partitions and by the paired t rule (1.895).

1. REFUSED: the planted stage does not hold, or a fit does not settle.
2. RED_NO_BONUS: model 1's gain from beta is not above the N0 bar. beta stays 0.
3. NOT_SEPARATED_LOCATION_TOO_STRONG: H01's location effect (gain of the strata over distance alone, no beta) is above
   the lowest of the 12 bar worlds at strength 3, in either family. beta stays 0.
4. NOT_SEPARATED: model 2's gain from beta is not above the N0 bar and the bars of BOTH look-alike families. In each
   family the bars used are those up to the first strength whose location effect is at least H01's in every one of its
   bar worlds. beta stays 0.
5. PASS: shared partners beyond distance, depth, pathway, degree and partner location to within about 75 um, in this
   tissue sample.

A strong real location effect in H01 ends in 3 or 4 whatever the truth about partners. So a useful answer is not sure,
and "not separated" is not evidence against shared partners.

On PASS the sentence is always given whole: "In this one piece of one person's cortex, connected neurons share more
partners than distance, depth, pathway, degree and partner location to within about 75 um explain. Hidden cell subtypes,
or axons wrongly joined or split in the reconstruction, could do the same." Two hidden cell types that link three times
as often within a type gave A a gain of 102 on model 2, as much as a true beta of 0.15, and above the bar of about 73 that
applies when there is little location effect. If over half of model 2's gain
comes from pairs touching the most connected 1 % of neurons, the sentence adds "mostly in the most connected 1 % of
neurons". Model 2's beta may be given as a rough size only: with a location effect present it reads high (a planted 0.2
read 0.24 at strength 1 and 0.33 at strength 2). It may never be said that neurons look for shared partners.

On 2: not that H01 has no partner effect, only that it is smaller than section 7's detectable size.

A null record with mde=0.2 is written only for RED_NO_BONUS, or for NOT_SEPARATED when the bars used go up to strength 1.
Otherwise H01's location effect could hide a bonus of 0.2: the result is recorded as "untested", with the bar that
applied, and no NULL-RECORD is written. The record's form:
`NULL-RECORD: shared-partner bonus | units=14215 | ticks=n/a | seeds=8 | mde=0.2 | retest=<denser reconstruction>`.

What a PASS does not do: the growth rule still runs at beta = 0. Handing beta to `growth/wiring_prior.py` needs its own
clearance file, as the lateral kernel did. beta is never fitted on, or compared with, modularity.

## 7. Sample size (P1)

One-shot design: H01 is one graph and is read once on a fixed count of eight partitions, because more partitions add no
tissue and no second look is possible. No look, spending or futility rule applies; the cap is the plan itself.

- Measured SD between worlds (one partition each, section 5): gain 2 is 3 with no bonus, 14 / 49 / 27 at "both" 1 / 2 / 3,
  and 20 to 22 at beta 0.15 and 0.2.
- Effect (mde): beta 0.2 with no strong location effect. r1 said 0.15; the second family's bars raise it. A simulation of
  this plan from the measured means and SDs (2,000 repeats, normal draws, SDs floored at half the pooled value;
  `/mnt/project-files/g4-partb2/proto/power2.py`) gives a PASS rate of 1.00 at beta 0.2, 0.85 at 0.15 and 0.06 at 0.1. For
  worlds with no bonus it is at most 0.001, but 0.007 at "both" 2. With "axon" 1 or 2 present, a planted 0.2 passed. A
  planted beta with the "both" look-alike present is not measured.
- Target: 0.90 for one graph at the mde (1.00 simulated), and 0.90 that the planted stage holds when the instrument
  works (0.97 simulated; nearly all of the rest is a "both" 2 check world that passes).
- Limit: these SDs come from 1 to 6 worlds per row and are rough. The planted stage measures them again with 12.

## 8. How it could fool us, and the check for each

| failure | check |
|---|---|
| a held-out link leaks into m, s or a degree | test: changing only held-out answers leaves both betas identical |
| the pair's own link counts | test: m against a dense count; s against its definition with the own link removed |
| nanometres read as micrometres | the F4 population refuses |
| H01 read early or twice | `read_h01` writes an "opened" file before it uses the links and refuses if one exists, so a read that dies midway is spent. It also refuses without: a holding planted record made by this exact source and plan, A's and B's signatures over this design's and that record's hashes, eight claimed seeds, and no earlier record |
| spent seeds reused | 10350-10357 refused by name; so is a wrong number of seeds, or a planted seed that is also an H01 seed |
| a rule that cannot fail | every reading above is reached by a test |
| the read rests on a few well-traced neurons | the 1 % share is reported and can change the sentence |
| a look-alike we did not plant | stated limit; two families are planted. s is built from cell bodies, so an effect finer than 75 um that is not about the same neuron could still pass |

## 9. Seeds and cost

Planted stage: 168 worlds, one seed each. H01: 8 partition seeds. 176 in all.

- H01 partitions: 10358-10365 (this row's registered range).
- Planted, in plan order: 10366-10399 (34, the rest of that range), then 261612-261745 (134).
- Free check, 2026-12-28: the keeper holds all of them on the seed board (last block on line 285) and checked main, PR 265
  and the PC's files. This row searched the text files at the tips of all branches (480 for the first blocks, 489 for
  261687-261745), single numbers and written spans: 10358-10399 is named as seeds only for Part B2, the rest not at all.
  Older commits were not searched. Nothing is claimed until A and B sign.
- Development used 10060-10098 only. 10350-10357 stay spent.

Measured cost: 150 to 250 core-seconds a world, so about 9 core-hours for the planted stage (about 2.5 hours on a
4-core cloud machine) and about half an hour for the H01 read. No PC time.

## 10. Order

1. A and B sign this text. 2. E and F read the code. 3. Seeds claimed and written into the module (that commit is
read again). 4. Planted stage in the cloud. 5. A and B read the planted record and sign its hash. 6. One H01 read. The
"opened" file lies in the checkout, so a lost machine or a fresh clone would not refuse a second read. So the starter
commits and pushes a note that the read is being opened before calling it, and pushes the "opened" file right after (F).

## 11. What r2 changes

- From the new worlds: the mde is 0.2, not 0.15. S0.2 (now 8 worlds) must pass, S0.15 (now 4) is only reported.
- A: a second look-alike family with its own bars; the PASS sentence says "to within about 75 um" and gives the size of
  the hidden-type rival; a strong location effect is said beforehand to end in "not separated".
- B: section 6 line 3 says what the code does; the share of the most connected 1 %; the PASS sentence carries its rivals.
- E: what drives the location effect (section 5, E's probes: `/mnt/project-files/reviews-e/probes/`); the planted record is tied to the source of the pathway amplitudes
  too; planted and H01 seeds may not overlap; a rate never goes below 0.
- F: the "opened" file; the description of s now says what the code does; the planted record names the H01 file's hash.
