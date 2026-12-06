# T131 tail row, part A: dev mechanism read, result (2026-12-06)

UNCERTIFIED draft (PR 46), not to merge. Dev only, on the 244 spent ladder seeds; no fresh seed was read. Criteria:
T131-TAIL-PARTA-CRITERIA-1206.md (3e81069b, confirmed by C and D). Script: t131-tail-a/tail_parta.py.txt (b252f9f4) and
tail_parta_read.py.txt. Rows: t131-tail-a/base, I1, I2. Read: t131-tail-a/parta_read_full.txt.

**Disclosure.** Before the script was committed, it was run once on seed 49143 (a loser) to check that it reproduced the
committed drop (0.24, 48 items). No measure was compared across seeds before the commit.

## Result (label as ruled by C and D, 2026-12-06 12:09Z): "EXPLAINED ON DEV: task B's make-up explains the tail; I2 (balanced B) removes it on 15 of 15". This is a dev label, not evidence.

D's narrower wording holds until the separation controls read, because I2 also cuts B's error deposits (H1a). It is
upgraded to "by H4" only if a balance arm fixes and the count-matched removal does not. C's facts: the predictor is
ABSOLUTE B imbalance (AUC 0.991), not mismatch with A (0.715) or A's own imbalance (0.611), and 15 of the 31 imbalanced
seeds lose, so imbalance is near-necessary but not sufficient. D's wording: "E.S1 forgets taught items when a later
task's labels are lopsided" is a dev finding at 2,048; the link to G10's shared lines stays a hypothesis.

- **Re-run check:** the instrumented re-run reproduced the committed 2,048 plain B60 drop on all 244 seeds (0
  mismatches). The 15 tail seeds are exactly the listed L.
- **AUC (tail 15 against non-tail 229, fixed directions):**

| measure | AUC | qualifies (>= 0.90) |
|---|---|---|
| H1a, B errors (deposits during B60) | 0.905 | yes |
| H1b, conflict proximity on pool lines | 0.291 | no |
| H4, task B label imbalance | 0.991 | yes |

- **H2 (report-only):** the step's correlation with the drop at 2,048 is -0.07.
- **H3 (report-only):** the mean margin change on L's lost items, by group (block 1 / block 2 / pool), is -3,304 /
  -4,282 / -3,926. So the lost margin is spread over all three groups, not over the pool lines alone.
- **Interventions (criteria rule 3):**

| intervention | losers fixed (drop <= 0.05, B60 >= 0.90) | twin over L: mean / lower bound | control Z: worst drop | pass |
|---|---|---|---|---|
| I1, no pool-line learning during B (for H1a) | 10 of 15 | 0.825 / above 0.05 | 0.000 | **no** (needs 12) |
| I2, balanced B (for H4) | **15 of 15** (B60 accuracy 1.000 on all) | 0.983 / 0.971 | 0.000 | **yes** |

- I1 does not pass. It is not a "removes the loss by not learning" case (C's note): B60 accuracy stayed at 0.955 or
  above on every loser. It simply leaves 5 of 15 with drops of 0.075 to 0.105. D's wording for an I1 pass does not
  apply.
- **I2 passes on every condition** (label as ruled above).

## What the label means, and its limits

- The 15 tail seeds all have task B label shares of 0.41-0.435 or 0.555-0.615 (imbalance at least 0.055). Among the 229
  non-tail seeds, 16 are as imbalanced, so imbalance is close to necessary on these seeds but not sufficient.
- **I2 is confounded with "fewer B items".** It removes |nA - nB| items from B (up to 46 of 200), so it changes both the
  label mix and the amount of B teaching. A control that balances B by relabelling, with no items removed, would
  separate the two. It was not written into the criteria and is not run here.
- **This is not a candidate fix.** I2 changes the task, not the reader. A live learner meets lopsided data, so the
  reading is that E.S1 forgets taught items when a later task's labels are lopsided. A reader-side fix would be a new
  reader version, for example a deposit that does not let the majority label's drive grow on lines shared with earlier
  items. It would need its own design, pinned build, build review and carry, and it must pass part B on fresh seeds.
  Part B's seeds are never shown to part A.
- The link to earlier work is a hypothesis only. G10's testbed found always-on lines acting as a per-answer bias shared
  across problems; a lopsided B may push the same kind of shared bias here.
- **Record line (D):** E.S1 as built is expected to fail part B's bar.

## For C and D: the candidate line and whether part B runs now

- The candidate line must name the reader before any part B seed. The only buildable candidate is E.S1 as built (the
  runner refuses anything else).
- **Choice:**
  - (i) Run part B on E.S1 now: about 39 h, expected to fail. It would record the tail on fresh seeds as a sized result.
  - (ii) Hold the claimed block, design and build a reader fix on dev seeds first, then run part B once on the fix.
- My recommendation is (ii). A run on E.S1 spends the 400-seed block on an expected fail, a fix would need a new block
  anyway, and the cause is now pointed to. If they choose (i), the TAIL-CANDIDATE line is "E.S1" and the run starts
  after the timing line.
- The 65,536 timing check (under `/usr/bin/time -v`) runs now, because it is needed either way.

## C and D's ruling on the choice (2026-12-06 12:09Z): (ii)

Block 49568-49967 is held, and a reader fix is designed first. The conditions, in order:

1. Separation controls on dev, written first as a dated line: T131-TAIL-PARTA-CRITERIA-1206.md, section "Dated line 1".
2. A dose read (dev, report-only) at B shares 0.65, 0.75 and 0.90.
3. Fix design on spent seeds only: ladder seeds 49143-49386 and earlier exposed blocks, at all three judged rungs, with
   each rung's own losers, and including the 16 imbalanced non-tail seeds with no harm to them.
4. A fix is a new reader version. It needs a pinned build, a build review, its own ladder mean result and the T4
   re-cut gate (PD-P1) on fresh seeds, because E.S1's carries hold only at 2e123eeb. One combined pre-data text with
   part B, signed by D.
5. A lopsided-B judged cell is added to part B (for example B share 0.75 at each judged rung, under the share bar), by
   a dated amendment together with the new candidate line and pin.
6. Block expiry: if no fix is pinned by 2026-12-31, part B runs on E.S1 as built with this block. Nothing from the
   block is ever shown to the fix design.
