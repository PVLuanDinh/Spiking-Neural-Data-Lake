# Step 0 re-pick on the exact in-code certificate (2026-12-07, report-only, dev seed 0, no seeds)

**Setup.** A+B GO 11:12Z. The rule, the list, the order and the binds are the same as f47df27d (first in
CANDIDATES with c1-c4 all true; RSTDP_D; silent seed unit; c3 is 200 epochs). Code at 6d7beb33: exact
path, all 14 perturbations, early stop (ii), budget 600 s / 200k pivots.
- Prediction, written before the run (design sec 10): c1 holds on 5 candidates, and the pick is i.S1C0.
- Run 11:14-12:08Z. Driver: `tests/unit_source_step0.py --pick`. Rows: pick.jsonl.

**PICK = i.S1C0. The prediction HELD**: c1 holds on the predicted 5.

| candidate | c1 kind | licence (base, verdict, split, reads run) | s / pivots | m_band (T 0.2112) | c2 | c3 (first all-right epoch) | c4 |
|---|---|---|---|---|---|---|---|
| **i.S1C0** | CAPACITY_IN_BAND | IN_BAND, licenses, 14 x IN_BAND, 14 | 65.3 / 2,220 | 0.10081 | yes | yes (154) | yes |
| i.S1C1 | CAPACITY_IN_BAND | IN_BAND, licenses, 14 x IN_BAND, 14 | 64.1 / 2,220 | 0.10115 | yes | yes (never) | yes |
| aii | UNRESOLVED (budget) | - | 600.3 / 4,019 | - | yes | yes (never) | yes |
| U | CAPACITY_IN_BAND | IN_BAND, licenses, 14 x IN_BAND, 14 | 69.1 / 2,220 | 0.10006 | yes | yes (198) | yes |
| U_S | CAPACITY_IN_BAND | IN_BAND, licenses, 14 x IN_BAND, 14 | 64.3 / 2,220 | 0.09153 | yes | yes (never) | yes |
| ac1d | UNRESOLVED (budget) | - | 601.3 / 3,279 | - | yes | yes (never) | yes |
| i.S0C1 | CAPACITY_IN_BAND | IN_BAND, licenses, 14 x IN_BAND, 14 | 61.5 / 2,220 | 0.08336 | yes | yes (168) | yes |
| i.S0C0 | SEPARABLE_IN_CONE | SEPARABLE, licenses, 14 x SEPARABLE, 14 | 59.7 / 2,220 | 2.34753 | yes | yes (never) | yes |

The c1 kinds and margins match the agreement table (90504985) exactly.

**Beside the pick (report-only):**
- **ac1d under the early stop (ii)** still does not decide inside 600 s (601.3 s, 3,279 pivots).
  - The early stop cannot help it: its reads stay on the CAPACITY side (the tool's one read was IN_BAND),
    so all 14 must run.
  - It stays in-code UNRESOLVED (budget), counted apart and not licensed.
- **Would ac1d rank above the winner if it were licensed?** **No.** The rule ranks by list order. ac1d is
  6th, and i.S1C0 is 1st and passes c1-c4.
- **c3 detail on the pick (A or B may want this).**
  - i.S1C0 had all 8 held items right at epoch 154 under RSTDP_D, but not at epoch 200: the end state has
    items 4 and 7 wrong.
  - c3 reads the end state ("not solved by the existing rule"), so it passes as written.
  - U (198) and i.S0C1 (168) show the same pattern.
  - So the existing rule touches a full solve on the pick and then loses it. That does not contradict c1:
    CAPACITY_IN_BAND says no in-band separator reaches the one-deposit margin T, and the best in-band margin
    is 0.1008, under T = 0.2112. A transient all-right read below that margin is allowed.
- No seed was claimed or spent. The held block 50174-50181 is untouched.
