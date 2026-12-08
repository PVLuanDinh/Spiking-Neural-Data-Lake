# POSED-READER RULE row: learnability + retention RUN, READING (2026-12-07, cloud)

Intents posed-reader-rule-INTENTS-1207.md r0 + amendment A1 (c1040d31, dev-informed) + sec 9 (two INSTRUMENT FAULT
fixes during the run, f9422f6a and 73ba0aaf, both stopped the pool before any affected job wrote a result). Seeds
50182-50189 (SEEDS.md line 123), read ONCE, now SPENT. Build 1a108982 (A+B GO on driver 5656151a, 09:49Z). 88 jobs,
4 processes, one file per job (jobs.tar.gz); summary.json from tests/posed_reader_rule_read.py. No job reported a
fault (clip share 0 on every epoch; marked readers received only label feedback).

Labels on every result: "WITH error-gated label teaching (margin floor D1 = 0.2112487)"; reader arm named;
constructed parts (2 units, w_in 0.1 x 52, theta 0.5, window 12, feed 0.0); never "under the brain's reward rule".

## Verdicts

| arm | prediction (pre-data) | result |
|---|---|---|
| L1 ii.twin, judged at 400 (A1) | SOLVED-HELD 16/16 | SOLVED-HELD 14/16; SOLVED-THIN 2/16 (seed 50183, both arms, min lead 0.2005 < D1). NOT HELD |
| L1 at epoch 200 (A1 item 2, beside) | (none) | SOLVED-HELD 6/16, SOLVED-THIN 10/16 |
| R-ARMS-BYTE-EQUAL in the run | identical rows | RSTDP_BRAIN and RSTDP_D rows identical on all 8 seeds |
| L2 ii.xor | NOT SOLVED, CYCLING 16/16 | NOT SOLVED 16/16, GROWTH 16/16 (cycling prediction NOT HELD; see finding 2) |
| L2 branch K beside | CAPACITY or UNRESOLVED, never SEPARABLE | UNRESOLVED 16/16 ("band LP status 2; bounded exact check found no certificate"). HELD |
| L3 composite AND at D1, 40 + 40 | PATH SHOWN-HELD 16/16 | PATH SHOWN-HELD 16/16; floor epochs 7-36; min margin at 40 = 0.2139-0.2183, equal at 80; 0 repairs 41-80. HELD |
| C1 unmarked RSTDP_BRAIN | 2/4 constant answer | CONSTANT 2/4 on 16/16 (twin GREET x4, xor GOAL x4). HELD |
| C1-dev (seed 0, before the claim) | why-look rows reproduced | reproduced exactly (sec 7). HELD |

L1 epochs to the D1 floor (both arms equal), per seed: 50182 314, 50183 none by 400, 50184 257, 50185 211, 50186
251, 50187 196, 50188 200, 50189 196 (first all-right epoch: 128, 95, 157, 166, 170, 181, 5, 178). Minimum pair
distance (A1 item 5, PSP space over the held items' posed keys): 1.18e-05 overall, 0.1231 across labels, the SAME on
every seed (the problem's held items do not vary with the seed here), so the per-seed spread in epochs-to-floor
(196-314, one seed past 400) is not explained by pair distance on this fixture. A1 item 6: the ~320 projection from
dev seed 0 was not a prediction; 6 of 8 seeds reached the floor sooner, one later, one not by 400.

## Retention (reading pins A+B 09:49Z)

- RR1 (own, 400 vs 440): HELD (byte-equal held_out.v1, 0 label steps 401-440) on the 14 SOLVED-HELD runs. On seed
  50183 (SOLVED-THIN): "retention of an unsolved state (not a pass)" (pin A); 48 label steps in 401-440.
- RR2 counts only seeds where P1 reached the D1 floor (pin B):
  - PORT Brain (the quoted retention result): P1 reached the floor on 7 of 8 seeds; ii.twin's held_out.v1 HELD
    after ii.xor's 40 epochs AND after c1d's 40 epochs on 7 of 7; LOSS 0. Seed 50183 VOID (P1 not at the D1 floor
    by 400; P1 min lead 0.200510). Each verdict sentence names P1's min lead at solve (0.211277-0.211667).
  - Plain Brain ("near-true by construction (F5)"): the same 7 of 8 floored, HELD 7 of 7, LOSS 0, 50183 VOID.
- RR3 (rule switch): HELD 8/8 (an unmarked ii.xor's held_out.v1 unchanged after a marked ii.twin is bound and
  taught 40 epochs).

Wording: "On this fixture, with error-gated label teaching, a solved ii.twin's held output was unchanged while two
other problems were taught on a shared port population (7 of 7 counted seeds; one seed VOID)." Not a general
retention claim: two other problems, 40 epochs each, constructed units, feed 0.0.

## Findings

1. COST of the D1 floor (A1 item 3): at 400, 2 of 16 L1 runs are SOLVED-THIN (one seed, both arms). Reported as a
   finding about cost; not relabelled; no runner-up step (design 10.3 needs a stall; the seed's lead rose to
   0.2005, still moving: 48 label steps in 401-440).
2. L2 GROWTH, not cycling (the sec 11.1 rule's prediction failed by a wide margin: excess over the 1.8025 bound
   18.5-21.2 on every run). Trace (seed 50182, RSTDP_D): two label neurons' sum |w| rise linearly, about +0.21 per
   epoch each (77.5 -> 119.4 over 200 epochs), max |w| 0.37 -> 5.3; the other 7 neurons never move. Mechanism read
   from the rule, not traced further: on xor the answer is constant, so each epoch has two WRONG items (+1 target,
   -1 answer) and two RIGHT-but-thin items (+1 on the target only). The thin steps are uncentred and all-positive
   (phi > 0 everywhere), so on a code that cannot be separated they are never balanced: weights grow without
   bound. This is the unclipped-reader finding (sec 11.3) in action: "posed reader unclipped; magnitude not bounded
   by design" now has a measured rate on an unsolvable problem. Cost per teach stays bounded (the scale line holds);
   magnitude does not. For the band owner (G3) with the earlier finding.
3. Branch K on L1 after training: SEPARABLE_IN_CONE on 14/16, UNRESOLVED on seed 50183 (both arms), read on the
   trained weights (w0 = the end state). Reported only.

## Not claimed

No live use. No composition claim. No general retention claim (one fixture family, constructed units). xor stays
with the unit-source row; this rule does not solve it and, unclipped, grows weights on it (finding 2).

## Signed (A+B, relay 2026-12-07 11:01Z), with A's line

- A: "Under label_margin_v1 the two L1 arms are the same arm, so L1 shows nothing about RSTDP_BRAIN vs RSTDP_D. The
  50183 tail is the item-density cost, not a fault."
- Every result here, and every result before the posed-reader band lands (G3 row), carries the label "unclipped
  reader".
