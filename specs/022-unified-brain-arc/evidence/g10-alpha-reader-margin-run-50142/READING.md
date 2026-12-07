# G10 alpha READER MARGIN + HELD-AFTER-CONTINUED-TEACHING run: RESULT (2026-12-07, G3, cloud)

Intents g10-alpha-reader-margin-INTENTS-1207.md r0 fc393871 + sec 7 (04e5ff95, pre-data); seeds 50142-50149
(a0748a88; SEEDS.md line 118), read ONCE, now SPENT. Build 52dbc85e (A+B GO 04:24Z before the run). Driver
tests/alpha_reader_margin.py 58f0e511. 48 runs (8 seeds x 2 starts x 3 arms), 4-process pool. Files: result.json,
log.txt.

Labels on every result: "WITH error-gated label teaching on Q's reader" (+ "with margin floor m_r" on the margin
arms), "should-fire planted", "parts presented in this process", one level, two parts, AND family, window 12, exact
delivery, guard OFF, "retention under other problems' teaching owed separately". Scope (A): GR, RG and RR share
one reader code; the reader cannot tell part order.

## Verdict (each arm judged alone; tiers fixed pre-data)

| arm | m_r | tier (16/16) | min margin over 4 combos at 40 (range) | last label step | label steps total |
|---|---|---|---|---|---|
| (iii) PRIMARY | 0.2029078 | PATH SHOWN-HELD | 0.2043-0.2147 | epoch 17-29 | 33-59 |
| (ii) beside | 0.016 | PATH SHOWN-HELD | 0.0625-0.2147 | epoch 12-18 | 24-35 |
| label_1a beside | (> 0) | PATH SHOWN-HELD | 0.0004-0.0154 | epoch 6-18 | 10-33 |

- On every run: the unit inside the exact (2, 2) AND polytope with its spikes right at 40 and 80; Q right on all 4
  combos (argmax over all labels) at 40 and 80; both parts' held digests unchanged; the 14 other keyed rows never
  moved. No INSTRUMENT FAULT.
- Epochs 41-80: 0 repairs on all 48 runs. Margins and return rows at 80 are BYTE-EQUAL to 40 on all 48.

## Wording (A+B 04:13Z / 04:24Z)

- (iii): the floors cleared on all 16 by epoch 29; every item's lead at 40 and 80 is >= 0.2029 (one own +1 step).
  It may say "held against one own step", in this scope: epochs 41-80 are a determinism check by construction
  (reward path off), so the 0 repairs earn nothing on their own; "held" here means the floors cleared, with the
  margins above.
- (ii): floors cleared on all 16 (min 0.0625). label_1a: right on all 16 with margins 0.0004-0.0154 (thin, as in the
  feed-path run).
- NOT a retention claim: retention under other problems' teaching is owed separately.

## Against the predictions (pre-data)

- B (iii may not clear by 40; then "cosine 0.96 codes cannot give held composite answers at a margin that survives
  one step"): did NOT hold. (iii) cleared on 16/16, last step at epoch 17-29.
- A+B (sec 7): (ii) and (iii) differ only in whether and when the floors clear by 40 ((iii) slower): HELD. (iii)'s
  last step 17-29 vs (ii)'s 12-18; epoch 80 unchanged from 40 in both: HELD (byte-equal).
- G3 (label_1a unchanged at 80, thin margins): HELD.
- B's (ii) reward-drift prediction: withdrawn before the run (sec 7).

## Not claimed

No composition claim (vote planted, parts presented in this process, delivery pinned, part order not readable). No
retention claim under other problems' teaching. No live use; the owed trial-path line comes before any.

## Signed (A+B, relay 2026-12-07 04:35Z): reading CONFIRMED. Wording fixes

- label_1a reads "right, no floor", NOT "PATH SHOWN-HELD" (B). The table's label_1a tier is replaced by that
  wording; (iii) and (ii) keep PATH SHOWN-HELD in the sec 7 scope.
- (A) "Epoch 80 = 40" is by construction: it shows that the floor stops the label step, not stability under outside
  pressure.
- B's failed prediction "(iii) may not clear by 40" is recorded as a good result for the unit: the 0.96-cosine codes
  DO give composite answers at a margin that survives one own step.
- Next (joint): (c) learned vote first; (a) retention intents written now, run straight after (c); (b) trial path
  after (a), before any live use.
