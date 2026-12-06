# T131 E.S1 per-seed loss tail row: pre-registration DRAFT t0 (2026-12-06), not frozen

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Nothing has run under this text and no
seed is claimed. This is the sixth pre-adoption item (C and D, 2026-12-06 10:55Z). There is no first live use of
E.S1 at any width until this row is read. Any live use stays Luan's own yes.

## 0. Why

The ladder (T131-LADDER-RESULT-1206.md, signed) passed on the mean at 256, 2,048 and 16,384. But the per-seed loss
tail widens with width:

- seeds with plain B60 drop above 0.10: 16 / 15 / 19 of 244;
- seeds above 0.20: 0 / 3 / 7;
- largest drop: 0.195 / 0.24 / 0.33.

The losses are seed-specific: 15 of the 19 seeds above 0.10 at 16,384 are also above 0.10 at 2,048 and at 256. A mean
bar cannot see this. P4b asks about what is lost, so the row bounds the tail directly.

**What must not be hidden in any wording:**
- The ladder's pass is a mean pass.
- On 7 of 244 seeds, E.S1 lost more than a fifth of the taught items at 16,384.
- The cause is unknown (part A exists to find it).

## 1. Part A: mechanism read (dev, spent seeds only; no fresh seed)

- **Seeds.** The 244 spent ladder seeds 49143-49386, read from their committed files and re-run where a measure needs
  the learner. Named losers: the 19 seeds above 0.10 at 16,384 (49143, 49146, 49152, 49158, 49161, 49163, 49194,
  49202, 49204, 49229, 49241, 49244, 49272, 49280, 49282, 49283, 49304, 49324, 49379). Comparison set: 19 seeds with
  drop 0 at every rung, chosen by a fixed rule (the first 19 such seeds by number). The look is at 2,048, where a seed
  costs about 40 s, with 16,384 used only to confirm.
- **Hypotheses**, from the reviewers' pointers, written before any look:
  - H1 (C), A/B interference: the loss tracks how hard B is for that seed. Measure: the number of error-driven
    deposits during the B60 teaching, and how much A's and B's pool features overlap (mean cosine between A-item and
    B-item pool vectors, by label).
  - H2 (D), step size: rejected as the main cause if the per-seed step stays uncorrelated with the drop (already
    -0.07 / -0.09). Reported only.
  - H3, where the lost drive goes: for each losing seed's lost A items, split the change in drive from end of A to end
    of B60 into planted block 1, planted block 2, and pool lines.
  - H4, label mix: the per-seed share of label A in task A and in task B, since a lopsided B could pull the
    always-on lines toward one answer.
- **Rule for "explained".** A measure explains the tail only if both hold:
  - it separates losers from the comparison set at AUC at least 0.90 on 2,048;
  - one fixture intervention that the measure points to removes the loss (drop at most 0.05) on at least 15 of the
    19 losers at 2,048. Examples: stop pool-line deposits during B; balance B's labels.
  Otherwise the tail is reported as "UNEXPLAINED on dev", and part B still runs on E.S1 as is.
- **Futility.** Part A ends after the four hypotheses. No new hypothesis is added after a look without a dated line.
- Part A's output is a dev note. It may name a candidate fix. A fix is a new reader version: its own pinned build and
  its own build review, and the carry rules for every T131 test apply before part B can use it.

## 2. Part B: the per-seed bound (confirmatory, fresh seeds)

- **Candidate.** Fixed by a dated line before any fresh seed is claimed: either E.S1 as built (reader 2e123eeb) or one
  fix named by part A.
- **Cell.** As the ladder: plain cell plus conflict twin, A for 60 epochs, B for 60 epochs (B5 and B25 are reported).
  The B-learned and teeth rules carry unchanged per rung.
- **Rungs.**
  - 2,048 and 16,384, plus the next rung up, **65,536** (256 pools of 256). 256 is dropped: the claim is about growing
    widths, and 256 already has a tail with no seed above 0.20.
  - C asked for "the next rung up". 65,536 is proposed over 131,072 on cost; see section 4. If the timing check shows
    131,072 is affordable, it replaces 65,536 by a dated line before any seed.
- **Per-seed quantity.** Each seed's plain B60 drop on A's taught items. A seed is a "tail seed" if its drop is above
  0.10.
- **Bar (per rung).** The one-sided 95% upper bound (exact binomial, Clopper-Pearson) of the share of tail seeds must
  be at most 0.05.
  - Reported beside it: the largest single drop, the count above 0.20, items lost, and seeds with lost > 0.
  - For reference: on the spent ladder seeds the shares were 0.066 / 0.061 / 0.078 (upper bounds 0.098 / 0.093 / 0.112), so E.S1
    as built would fail this bar. The row is written knowing that.
- **The alternative form (C named it; the reviewers choose one).** A cap: no seed's drop above 0.25. This needs no
  sizing but is decided by one seed, so its outcome depends on n. My recommendation is the share bar, because it is
  stable in n and answers "how often". The cap can be reported beside it.
- **Claim binding.** As in the ladder: the largest rung with every rung below it passed.
- **VOID.** More than 5% of seeds crash. A second cut-off of a seed is a crash. One read.

## 3. Sample size (P1)

- **Design assumption.** True tail share 0.02 (what a fix would need to reach), margin 0.05, one-sided alpha 0.05,
  exact binomial, joint power 0.80 over 3 rungs (per rung 0.928).
- **Power by n (per rung, true share 0.02):** 300 seeds give 0.85, 400 give 0.94, 500 give 0.97. So **n = 400 per
  rung** (joint about 0.83), with one block reused across rungs.
- At a true share of 0.01, 200 seeds already give 0.95. At the shares seen on spent seeds (about 0.07), the bar fails
  with near certainty.
- No measured SD applies, because the quantity is a count. The planning value is written down and not taken from a
  pilot.

## 4. Cost (measured where possible; the timing check is owed)

- Measured in the ladder at 16,384, with 3 processes sharing the 4 cores: the plain cell takes about 175 s and the
  twin about 195 s per seed.
- 65,536 is about 4 times wider, so about 25 minutes per seed for both cells, plus about 25 s of features.
- Memory: 400 items x about 82,000 floats as Python lists is roughly 0.8 GB per process (the box has 15 GB).
- **Total for 400 seeds at 3 processes: about 60-70 hours at 65,536, plus about 8 hours for the two lower rungs.** That
  is past Luan's Monday Dec 7, 9 PM Chicago window by a wide margin.
- **Choice for C and D:**
  - (a) run the full design (about 3 days of cloud time, in pieces);
  - (b) run 65,536 on a fixed first 120 seeds of the block. At a true share of 0.02 that is too small for the 0.05
    margin (power about 0.3), so it is report-only, and the bar is judged at 2,048 and 16,384 only;
  - (c) move the 65,536 rung to Luan's machine, if its cores and wall time fit (the device threads own that queue).
- My recommendation is (b) now with a dated line, plus (a) or (c) before any first live use above 16,384. The claim
  would then bind at 16,384 at most, as it does today.
- A timing check on two spent seeds at 65,536 (about an hour) runs before any block is asked.

## 5. Order

1. C and D rule on t0 (bar form, rungs, n, cost choice).
2. Part A dev read on spent seeds, with its criteria file committed first. Result to C and D.
3. A dated line names the candidate, and the timing check runs at 65,536.
4. Freeze, board block, runner `tail` mode with its own pin, build review, run in pieces, one read.

## 6. Open for C and D

- Bar form: share above 0.10 with an upper bound of 0.05 (recommended), or a cap at 0.25.
- Rungs: drop 256, and use 65,536 as the next rung (or 131,072 if affordable).
- n = 400, joint 0.80 at a true share of 0.02.
- Cost choice (a), (b) or (c).
- Part A's comparison set rule and its "explained" rule (AUC 0.90; an intervention fixing 15 of 19).
