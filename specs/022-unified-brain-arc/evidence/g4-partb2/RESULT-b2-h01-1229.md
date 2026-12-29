# G4 Part B2, shared partners in H01: result of the one read (2026-12-29)

**Reading: NOT_SEPARATED_LOCATION_TOO_STRONG. Recorded as "untested". No NULL-RECORD is written, and beta stays 0.**

In this one piece of one person's cortex, the test cannot say whether connected neurons share partners beyond what
distance, depth, pathway, degree and where partners sit explain. Where partners sit matters more in H01 than in any
made-up network the test was calibrated on, so no bar applies. This is not evidence for shared partners, and not
evidence against them.

## Numbers (mean and SD over the eight partitions; gains in nats)

| | H01 | planted, for comparison |
|---|---|---|
| location effect (`gain_s`) | 2572 (50) | strongest look-alikes, strength 3: "axon" 1440 (100), "both" 1250 (120) |
| beta and gain, model 1 | 0.278 (0.003), 313 (22) | look-alike "both" 2, no partner rule: 0.29, 380; true 0.2: 0.22, 215 |
| beta and gain, model 2 | 0.116 (0.002), 110 (11) | look-alike "both" 2: 0.14, 128; "both" 3: 0.16, 137; true 0.2: 0.17, 177 |
| part of gain 1 / gain 2 from the most connected 1 % | 0 % / -19 % | true 0.15: 37 % / 22 % |

- The bar that applied: none. Rule 6.3 stops before a bar is picked, because 2572 is above the weakest strength 3 world of
  both families (1280 and 1089). For reference, the highest bars on gain 2 are 110 ("axon") and 234 ("both"); H01's gain
  on model 2 is 110.
- Whole-graph betas: 0.310 (model 1), 0.122 (model 2). Of the location effect, -46 comes from links in a
  distance-by-stratum cell with no training link.
- By quarter of the tissue: location effect 207 / 765 / 864 / 737, gain 1 7 / 89 / 98 / 119,
  gain 2 13 / 32 / 15 / 48. The planted worlds are uneven between the quarters too.
- All eight partitions settled and agree. 55,095 of 70,001 links lie in the read's range.

## What may be said

- Model 1, this design's form of the registered model (distance, depth, pathway, degree), alone would have reported shared
  partners with a beta of 0.28. Made-up networks with no partner rule give similar values for beta and gain, so that
  report would not have been safe.
- Not a registered finding: the location measure, built from cell bodies within 75 um of a neuron's partners, predicts
  left-out links in H01 much better than distance, depth, pathway and degree alone, and better than in any planted world
  (2572 against 1696 in the strongest of the 168). The size is outside the calibrated range. Real targeting, hidden cell types, tissue position, tracing quality
  and differences between neurons that the degree terms miss could each cause it; this read does not tell them apart.

## What follows

- T4 keeps beta = 0, with the clause "shared partners untested". Nothing in the growth rule changes.
- The read is spent: seeds 10358-10365 are used, and H01's links have now been scored by this model. A new test on H01
  would need a new text signed by A and B that says so, with look-alikes at least as strong as H01, or another sample.
  H01's location effect is now known, so look-alikes made to match it are chosen after seeing H01, and that text must
  say so too. Nothing waits for such a test.

## Confirmed

Reviewers A and B confirmed the reading on 2026-12-29 (05:58Z), each by their own count from the record. Both signed the
text on condition of their changes, which are in (first version: 6d214c94d).

## Files

`RECORD-b2-h01.json` (sha256 422b36e5ba95128a133e201911caeac0758ebadfffda5cb3e2087707a7878649), `RECORD-b2-planted.json`,
`OPENING-NOTE-b2-h01.md` and `OPENED-b2-h01.json`. The note was pushed at 05:29Z, the "opened" file by 05:31Z, and the
read ended at about 05:56Z. Code and seeds: 0039422af. Design: cec53b2e4d17.
