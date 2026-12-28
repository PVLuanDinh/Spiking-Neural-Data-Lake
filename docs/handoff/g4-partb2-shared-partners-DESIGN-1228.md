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
reads a beta as large as a true 0.2. So this row asks two questions in order: is there a bonus beyond distance and
degree (model 1), and is it about the SAME neuron rather than about any neuron in that spot (model 2)?

## 2. What H01 has already told us (exposure)

- Edges already joined to positions by earlier rows: T3's 3-D fit; the F4 lateral kernel read (seeds 10350-10357,
  `RECORD-f4-h01.json`: kernel, pathway amplitudes, dbar, 880 reciprocal pairs, 55,156 of 70,001 links kept); T4's
  larger-N read, which used that kernel.
- Consequence: H01's lateral kernel is NOT held out from this row. It is used only to make planted worlds. The H01
  fit here uses a free step function of distance and never the exported kernel. No earlier row counted shared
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
on a graph with 4/5 of the links (disclosed by A12; the full-graph value is reported beside it).

Region blocks (ruling 22): each gain is also split by the polar-angle quartile of neuron i. Reported, never a veto.

### Declared changes to the frozen text (need A and B's yes)

1. Degrees are shrunk: out_i and in_j are (k + a) / (E + a), a by maximum likelihood, instead of the raw count. About
   a quarter of the neurons have out-degree 0 in the file, and a raw 0 gives a held-out link probability 0.
2. The distance term is a free step function, not the exported kernel, so a misfit of that kernel cannot pass as beta.
3. Model 2 and its look-alike worlds are new. They can only make a PASS harder.
4. Poisson instead of binomial likelihood (largest planted probability is capped at 0.9; 248 of 17 M pairs reach it).

## 4. The planted worlds (H01 positions and degrees, never its links)

| rows | world | worlds | must do |
|---|---|---|---|
| N0_bar | distance, depth, pathway, degree only | 12 | set the no-bonus bars |
| N0_check | the same | 8 | never PASS |
| L05, L1, L2, L3 _bar | look-alike, strength 0.5 / 1 / 2 / 3 | 6 each | set the look-alike bars |
| L05, L1, L2, L3 _check | the same | 2 each | never PASS |
| S01 | beta 0.1 | 4 | PASS in at least 3; mean beta within 25 % |
| S02 | beta 0.2 | 4 | the same |
| S02_L1 | beta 0.2 AND look-alike strength 1 | 4 | the same |

Look-alike of strength v: every axon field is moved off its cell body by a normal draw of 30 v um on each of the two
tangential axes and its width is multiplied by a log-normal of SD 0.3 v. No partner rule.

Bonus worlds: links redrawn in turn with p * (1 + beta m), 8 sweeps, with the degree factors re-tuned every sweep.
Without that re-tuning a beta of 0.5 ran away into hubs in development.

Bars: a one-sided normal tolerance bound over the bar worlds (95 % of worlds below it, with 95 % confidence), one per
quantity. If any "must do" fails, the reading is REFUSED, H01 is not read, and T4 stays at beta = 0 with the clause
"untested" (3.1b).

## 5. Development worlds (seeds 10060-10099, development range, no claim)

<!-- DEVTABLE -->

## 6. The reading of H01 (first line that applies)

Each quantity must clear its bar on average over the eight partitions and by the paired t rule (1.895).

1. REFUSED: the planted stage does not hold, or a fit does not settle.
2. RED_NO_BONUS: gain or beta of model 1 not above the N0 bar. beta stays 0.
3. NOT_SEPARATED_LOCATION_TOO_STRONG: H01's location effect (gain of the strata over distance alone, no beta) is
   larger than that of the strongest look-alike. beta stays 0.
4. NOT_SEPARATED: gain or beta of model 2 not above both the N0 bar and the look-alike bars. The look-alike bars used
   are those up to the first strength whose location effect is at least H01's in every one of its worlds.
5. PASS: shared partners beyond distance, depth, pathway, degree and partner location, in this tissue sample.

May say on PASS: the sentence in 5 and model 2's beta. May NOT say: that neurons look for shared partners (hidden cell
subtypes, or one axon wrongly split or joined by the reconstruction, could do the same), or anything about other
tissue. May NOT say on 2: that H01 has no partner effect, only that it is smaller than section 7's detectable size.

A null is recorded as
`NULL-RECORD: shared-partner bonus | units=14215 | ticks=n/a | seeds=8 | mde=<section 7> | retest=<denser reconstruction>`.

What a PASS does not do: the growth rule still runs at beta = 0. Handing beta to `growth/wiring_prior.py` needs its own
clearance file, as the lateral kernel did. beta is never fitted on, or compared with, modularity.

## 7. Sample size (P1)

<!-- POWER -->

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

<!-- SEEDS -->

## 10. Order

1. A and B sign this text. 2. C and D read the code. 3. Seeds claimed and written into the module (that commit is
read again). 4. Planted stage in the cloud. 5. A and B read the planted record and sign its hash. 6. One H01 read.
