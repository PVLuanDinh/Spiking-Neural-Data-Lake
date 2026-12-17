# Forcing gate 4 (last gate): result (Dec 11)

**Verdict: VOID. Gate 4 was not run.** No δ on the grid reaches 2x the fixed slack on every sizing
seed for both candidates, on either stream. By section 2 of FORCING-GATE4-PLANT-PREDATA-1211.md r1
(C+D confirmed 07:47Z), that means no δ*, and gate 4 is not run.

Section 6 then applies (last gate, written before data):
- the limit stays 1,024;
- Luan's report puts gate 3's report-only pass beside this VOID;
- further work needs a new row, not a gate 5.

No gate seed was claimed. Neither amendment takes effect, joins stay off, the coin stays held, and live
joins are Luan's yes.

## What ran

- **Seeds:** sizing on dev seeds 50424-50427 (SEEDS.md line 148, board 288be84), mark 1,024, both
  candidates, gate 3's shadow code.
- **Driver:** 0dd88df3. gate4_size.py sha256 begins e6b7256045d4. Files are in sizing/: sizing-<seed>.json
  and sizing-pick.json, which holds every file's sha256.
- **Reds (i)-(v)** hold on all four seeds.
- **Pick:** delta None, basis None, multi_sensitive false. Multi is insensitive (no δ meets .05 on
  every seed and arm), so the basis is rank1, and no δ meets rank1's .10 either.

## Largest plant on the grid (δ = 1.0, the whole Dale interval)

Planted overall gap vs shadows at 1,024, seeds 50424 / 50425 / 50426 / 50427:

| arm | rank1 (needs ≥ .10) | multi (needs ≥ .05) | realised mean shift | clip share |
|---|---|---|---|---|
| MAG_RMS | .092 / .068 / .108 / .073 | .090 / .062 / .076 / .032 | .206 | .92-.94 |
| PRES | .049 / .027 / .057 / .036 | .049 / .005 / .055 / -.008 | .122-.125 | 1.00 |

- At δ = 1.0, PRES's plant has every I entry clipped to 0 and every E entry at w. Even so, PRES moves
  joiner p90 by at most .057 against the shadows.
- MAG_RMS reaches .10 on rank1 on one seed of four.
- **Reading:** within Dale and the bound, no excitatory shift of joiner signed-pre entries moves p90
  by 2x the fixed slack at 1,024. So a plant that keeps the laws cannot show that
  the gate has teeth at this bar. Why it moves so little was not measured here. One untested guess:
  signed-pre entries are a minority of a joiner's inputs at 1,024, and the encoder drive dominates.

## Disclosures

- **Bug found before any claimed seed.**
  - The first dev smoke, on seed 0 (uncounted), ran x3 at every δ. gate2_structure passed
    `plant and arm != "BASE"`, which turns a float δ into True.
  - Fixed at 0dd88df3, with a red (test_gate4_structure_carries_the_float_plant_not_x3). The sizing
    on 50424-50427 ran after the fix.
  - Gate 3's plant was True, so gate 3 is unaffected.
- **Dev seed 0 smoke after the fix** (smoke-dev0/sizing-0.json, uncounted): same picture. At δ = 1.0,
  MAG_RMS reached .084 / .082 and PRES .034 / .041. It was seen before the claimed sizing. The rule
  was already frozen at r1, so nothing changed.
- **Gate 3's report-only values** (both candidates pass every mark, within -.017 to +.015 of the
  shadows at 4,096) sit beside this VOID. By section 6 they are not a gated result.

## For Luan's report (section 6)

The forcing question closes at this scale with no gated verdict:
- stage 2 FAIL;
- gate 2 FAIL (the reference was later shown to carry the born sample's error);
- gate 3 VOID (the x3 plant was too weak against the honest reference);
- gate 4 VOID (no law-keeping plant reaches the bar).

Beside them: gate 3's report-only pass for both candidates.

JOIN_GROWTH_LIMIT stays 1,024. A new row would have to answer how to show a gate has teeth when a
law-keeping plant cannot reach 2x the bar. Two possible routes: a smaller fixed slack justified by the
shadow null, or a plant outside the laws on a diagnostic copy.
