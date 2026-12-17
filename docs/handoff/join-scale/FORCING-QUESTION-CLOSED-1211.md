# Forcing question: closing record (Dec 11)

C and D both signed gate 4 as VOID (07:54Z). They jointly recommend closing the forcing question at
1,024 for now, with no new row. This record closes it.

## 1. Outcome

**No forcing rule is adopted.** Neither MAG_RMS nor PRES takes effect, and the conditional amendments
file (FORCING-RULE-AMENDMENTS-CONDITIONAL-1211.md) stays conditional. JOIN_GROWTH_LIMIT stays 1,024,
joins stay off, the coin stays held, and live joins remain Luan's yes.

Gates on this question:

| gate | commit | outcome |
|---|---|---|
| stage 2 | b70c8440 | FAIL |
| gate 2 | eefabdda | FAIL; its reference was later shown to carry born's 256-unit sampling error (RESIDUAL-DESIGN-NOTE-1211.md, 62ce454f) |
| gate 3, shadow reference | ad7a320b | VOID; the x3 plant was too weak |
| gate 4, last | a7232240 | VOID, not run; no in-law plant reaches 2x the slack |

## 2. Dev and report-only facts (none of these is a gated result)

- **Drift cut.** The candidates cut the joiner drift by about 75-100% across the reads (C+D's
  summary; stage 2 reported about 80-90% on both streams).
- **Gate 3, as run.** Both candidates sat within .017 of the shadow reference at 4,096 (-.017 to
  +.015 over 8 seeds). BASE sat at +.043 to +.073.
- **Gate 4 sizing.** The largest in-law plant (δ = 1.0, the whole Dale interval) moves rank1 by at
  most about .11 at 1,024: MAG_RMS .068-.108 and PRES .027-.057 against the shadows.
- **Born reference error.** Shadow p90 minus born p90 reaches +.062 (gate 3, 50421 multi), which is
  the size of the effect being gated.
- **PRES hub ratio.** The PRES/BASE max-I out-degree ratio was 3.66 / 3.73 / 3.69 in gate 3, flat, and
  3.71 / 4.05 / 4.13 in gate 2.

## 3. Reopening condition

Reopen **only when a live join past 1,024 is actually in view**: when the NOCOIN contrast credits
joins, or when a grown population asks for growth past 1,024.

The new row must **design its teeth before any candidate value is read**. Options named by the
reviewers:
- **C** prefers a measure nearer the harm: a frozen-readout or retention read at 2,048 and 4,096, or
  the D3 report-only cell in the owed ≥2,560-unit campaign.
- **D** offers a slack set from the spread between two shadow sets, or an out-of-law plant on a
  diagnostic copy.

The row also carries the **depth fact**. The longest joiner chain grows by about +14 per doubling
(29 / 43 / 59 at 1,024 / 2,048 / 4,096), which carries on to about 170 at 10^6 and about 310 at 10^9.
It also carries the "older generation" question for any joiner-to-joiner cap.

## 4. Bug disclosure

The δ coercion bug was fixed at 0dd88df3. In gate2_structure, `plant=plant and arm != "BASE"` turned a
float δ into True, which ran the x3 plant instead of the shift.
- It was found at the uncounted dev-seed-0 smoke, before any claimed seed.
- A red was added: test_gate4_structure_carries_the_float_plant_not_x3.
- The sizing on 50424-50427 ran after the fix.
- Gates 2 and 3 passed plant=True, so they are unaffected.

The lane is idle.
