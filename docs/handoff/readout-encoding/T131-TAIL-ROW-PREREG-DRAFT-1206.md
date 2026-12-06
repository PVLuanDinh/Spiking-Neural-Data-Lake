# T131 E.S1 per-seed loss tail row: pre-registration r1, FROZEN (2026-12-06; confirmed by C and D at d582f498)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. **FROZEN** at the commit that adds this
line (2026-12-06 ~11:05Z). C and D confirmed r1 at d582f498; the only change since is D's wording fix in section 0.
After the freeze, only dated lines may be added: part A's criteria file and result, the timing check, part B's seed
range from the board, and the candidate line. Nothing has run under this text and no seed is claimed. This is the sixth pre-adoption item (C and D, 2026-12-06 10:55Z). There is no first live use of
E.S1 at any width until this row is read. Any live use stays Luan's own yes.

## 0. Why

The ladder (T131-LADDER-RESULT-1206.md, signed) passed on the mean at 256, 2,048 and 16,384. But the per-seed loss
tail widens with width:

- seeds with plain B60 drop above 0.10: 16 / 15 / 19 of 244;
- seeds above 0.20: 0 / 3 / 7;
- largest drop: 0.195 / 0.24 / 0.33.

The losses are seed-specific: of the 19 seeds above 0.10 at 16,384, 15 are also above 0.10 at 2,048, 15 at 256, and 13 at both. A mean
bar cannot see this. P4b asks about what is lost, so the row bounds the tail directly.

**What must not be hidden in any wording:**
- The ladder's pass is a mean pass.
- On 7 of 244 seeds, E.S1 lost more than a fifth of the taught items at 16,384.
- The cause is unknown (part A exists to find it).

## 1. Part A: mechanism read (dev, spent seeds only; no fresh seed)

- **Seeds.** The 244 spent ladder seeds 49143-49386, read from their committed files and re-run where a measure needs
  the learner. The rung read is **2,048** (about 40 s per seed). Named losers there: the **15 seeds with plain B60 drop
  above 0.10 at 2,048** (listed in the dev note before any measure is computed). Choice stated (C's rung-mismatch
  point): intervene at 2,048 on those 15 and require 12 of 15, rather than at 16,384 on the 19 named there.
  Intervention control: the first 19 seeds by number with drop 0 at every rung. That set is used only as the
  intervention control, never for the AUC.
- **Hypotheses**, from the reviewers' pointers, written before any look:
  - H1 (C), A/B interference: the loss tracks how hard B is for that seed. Measures: the number of error-driven
    deposits during the B60 teaching, and how much A's and B's pool features overlap (mean cosine between A-item and
    B-item pool vectors, by label). **Disclosure:** H1 is not fully pre-data. C reported the drop's correlation with
    the seed's own B60 accuracy (-0.81 / -0.85 / -0.87) before this text. B60 accuracy is NOT one of H1's measures.
  - H2 (D), step size: report-only (correlation with the drop already -0.07 / -0.09).
  - H3, where the lost drive goes: for each losing seed's lost A items, split the change in drive from end of A to end
    of B60 into planted block 1, planted block 2, and pool lines.
  - H4, label mix: the per-seed share of label A in task A and in task B, since a lopsided B could pull the
    always-on lines toward one answer.
- **Rule for "explained on dev".** A measure earns that label only if both hold:
  - it separates tail seeds (drop above 0.10) from non-tail seeds at AUC at least 0.90, computed on **all 244 seeds**
    at 2,048;
  - one fixture intervention that the measure points to (for example, stop pool-line deposits during B, or balance
    B's labels) brings the drop to at most 0.05 on at least **12 of the 15** losers at 2,048. On those seeds the
    learner must still learn B (B60 accuracy at least 0.90), the twin must keep its teeth (mean drop at least 0.30,
    lower bound above 0.05), and the intervention control's drop must stay at most 0.05.
  Otherwise the tail is reported as "UNEXPLAINED on dev", and part B still runs on E.S1 as is.
- **What the label means (D).** "Explained on dev" is a dev label, not evidence. Any fix is a new reader version: its
  own pinned build, its own build review, and the T131 carry rules. It must pass part B on fresh seeds, and part B's
  seeds are never shown to part A.
- **Futility.** Part A ends after the four hypotheses. No new hypothesis is added after a look without a dated line.
- Part A's output is a dev note. It may name a candidate fix. A fix is a new reader version: its own pinned build and
  its own build review, and the carry rules for every T131 test apply before part B can use it.

## 2. Part B: the per-seed bound (confirmatory, fresh seeds)

- **Candidate.** Fixed by a dated line before any fresh seed is claimed: either E.S1 as built (reader 2e123eeb) or one
  fix named by part A.
- **Cell.** As the ladder: plain cell plus conflict twin, A for 60 epochs, B for 60 epochs (B5 and B25 are reported).
  The B-learned and teeth rules carry unchanged per rung.
- **Rungs (judged): 256, 2,048 and 16,384**, on fresh seeds. 256 is judged because it is the live width; its bound on
  the spent seeds is 0.098, so it fails today too.
- **65,536, report-only, on the block's first 120 seeds** (cost choice (b), C and D). At a true share of 0.02 its power
  is about 0.3, so it is never judged. The claim binds at 16,384 at most. Either a full 65,536 rung (choice (a)) or the
  rung on Luan's machine (choice (c)) is owed before any live use above 16,384. A timing check on two spent seeds at
  65,536 runs first, and its result goes in a dated line before any block is asked.
- **Per-seed quantity.** Each seed's plain B60 drop on A's taught items. A seed is a "tail seed" if its drop is above
  0.10.
- **Bar (per rung).** The one-sided 95% upper bound (exact binomial, Clopper-Pearson) of the share of tail seeds must
  be at most 0.05.
  - Reported beside it: the largest single drop, the count above 0.20 and above 0.25 (C), items lost, and seeds with
    lost > 0.
  - Claim wording if a rung passes (C): "at most about 1 in 20 seeds loses more than a tenth of its taught items", never
    "never forgets". P4b's goal stays zero loss; this bar is a test line, not the goal.
  - For reference: on the spent ladder seeds the shares were 0.066 / 0.061 / 0.078 (upper bounds 0.098 / 0.093 /
    0.112).
  - **Record line (D):** E.S1 as built is expected to fail this bar. That is consistent with the signed mean pass,
    and live adoption needs both bars.
- **The alternative form (C named it; the reviewers choose one).** A cap: no seed's drop above 0.25. This needs no
  sizing but is decided by one seed, so its outcome depends on n. My recommendation is the share bar, because it is
  stable in n and answers "how often". The cap can be reported beside it.
- **Claim binding.** As in the ladder: the largest rung with every rung below it passed.
- **VOID.** More than 5% of seeds crash. A second cut-off of a seed is a crash. One read.

## 3. Sample size (P1)

- **Design assumption.** True tail share 0.02 (what a fix would need to reach), margin 0.05, one-sided alpha 0.05,
  exact binomial, joint power about 0.80 over 3 judged rungs.
- **n = 400**, one block reused across the judged rungs. A rung passes with at most 12 tail seeds of 400. At a true
  share of 0.02, per-rung power is 0.938, so **joint power over the 3 judged rungs is 0.826** (D's computation).
- At a true share of 0.01, 200 seeds already give 0.95. At the shares seen on spent seeds (about 0.07), the bar fails
  with near certainty.
- No measured SD applies, because the quantity is a count. The planning value is written down and not taken from a
  pilot.

## 4. Cost (measured where possible; the timing check is owed)

- Measured in the ladder at 16,384, with 3 processes sharing the 4 cores: the plain cell takes about 175 s and the
  twin about 195 s per seed.
- 65,536 is about 4 times wider, so about 25 minutes per seed for both cells, plus about 25 s of features.
- Memory: 400 items x about 82,000 floats as Python lists is roughly 0.8 GB per process (the box has 15 GB).
- **Under choice (b):** at the ladder's measured rate (about 3 seeds per 10 minutes at 3 processes for these three
  rungs), 400 seeds take about 22 hours. 120 seeds at 65,536 take about 17 hours more, so about 39 hours in pieces,
  which ends after Luan's Monday 9 PM Chicago window. If the timing check shows 65,536
  costs more than about 30 minutes per seed, the 120-seed report sample shrinks by a dated line before any seed.
- A timing check on two spent seeds at 65,536 (about an hour) runs before any block is asked.

## 5. Order

1. C and D confirmed r1; frozen.
2. Part A dev read on spent seeds, with its criteria file committed first. Result to C and D.
3. A dated line names the candidate, and the timing check runs at 65,536.
4. Freeze, board block, runner `tail` mode with its own pin, build review, run in pieces, one read.

## 6. Settled in r1 (C and D, 2026-12-06 10:58Z)

- The share bar, n = 400 (joint 0.826 over 3 judged rungs), cost choice (b), and 256 as a judged rung.
- Part A at 2,048 (12 of 15), AUC on all 244 seeds, the fix conditions, the H1 disclosure, the dev-label line, and the
  record line.
- C and D confirmed r1 (2026-12-06 11:00Z). Frozen with D's wording fix.

**Dated line, 2026-12-06 11:07Z (part B seeds, from the board).** SEEDS.md line 110: 49568-49967, 400 contiguous seeds,
PENDING-REVIEW, owner PR 46 @74c9d9ad; board sha256 f185a8db... The first 120 (49568-49687) also run the 65,536 report
rung. No seed in this range is read before: the part A result, the candidate line, the 65,536 timing check, and the
runner's `tail` mode with its own pin and C and D's build review.

**Dated line, 2026-12-06 ~12:50Z (65,536 timing check, spent seeds 49143 and 49149).** Runner pin 4de81a48, mode
`tailtime` (65,536 rung only, E.S1 plain + twin), peak via /tmp/peak.py (getrusage of children; no /usr/bin/time in the
cloud). Both ran at once, beside two dev control processes (4 busy cores of 4). Per seed: features 31 s, cells
1,884-1,892 s, wall 1,915-1,924 s (about 32 min), peak RSS 2,683 MB, exit 0. PROCS: 3 for big seeds (about 8 GB of
15 GB); at 3 processes the 120 big seeds add about 40 x 32 min = about 21 h to part B's small rungs. Part B stays held
(C and D's choice (ii), 12:09Z); this line only sets PROCS when it runs.

**Dated line, 2026-12-06 ~13:25Z (D's question on the timing line).** Section 4 says the 120-seed sample shrinks if
65,536 "costs more than about 30 minutes per seed". Measured: 32.0 and 31.9 minutes wall, with all 4 cores busy (2 timing
+ 2 dev control processes). That is 2 minutes, about 7%, over 30. My reading: it falls inside "about 30", and the
120 stays, so TAIL_BIG_N = 120 in code needs no re-pin. This is the author's reading, not a ruling; C and D decide.
If they read it as over, shrinking the sample changes TAIL_BIG_N in code, which is a re-pin of the tail runner with its
own build review.

**Dated line, 2026-12-06 13:27Z (reviewers' ruling on the timing, as relayed by the coordinator).** Measured: 32.0 and
31.9 minutes wall per 65,536 seed with all 4 cores busy. Relayed ruling of C and D: this is within "about 30 minutes",
so there is no re-pin and TAIL_BIG_N stays 120; at 3 processes the big seeds add about 21 hours. Rule adopted (D's):
once part B starts, the 65,536 sample does not change, whatever the real cost per seed. Losing position, recorded (C's):
shrink the sample mid-run if a piece goes above 36 minutes per seed.
