# Records the owning threads named in their answers (2026-12-11, 03:03 to 03:06Z)

Byte-exact copies, made by a script from git objects. Nothing here is this thread's wording except the headings and this
introduction.

**Why this file exists.** Design d2.2 printed 24 status lines about other threads' work and sent them to their owners
through the coordinator. The owners answered within minutes (notes N6 to N11 in `RELAYS-coordinator-1211.md`). Seven
lines were stale. For four of them the record was already on the owner's branch at the head this thread had fetched,
in a file this thread had not opened or below the part it had copied. For a fifth, a file already in this folder
named the read. The other two were corrected by answers that no pushed record carries. The parts those answers point
to are copied below. (Counts and causes corrected after debate round 3: this paragraph had said 28 lines, eight
stale, and a record on the fetched head in each case.)

| Owner | Where | Head read | Fetched (CST, 2026-12-10) |
|---|---|---|---|
| Reader thread | pull request 46 | 33ca19cd0 | 21:14 |
| G3 thread | pull request 23 | f9492207b | 21:14 |
| G5 build session | pull request 25 | 59fdf84de | 21:14 |
| G9 re-cut | `claude/g9-recut-1205` | 20a6612ae | 21:14 |
| `origin/main` | | 6380fd807 | 21:14 |

None of these heads had moved since the fetch of 20:26. None of the branches is on `main`.

# Part 1: the reader thread (pull request 46)

## W1. The tail row's pre-registration, frozen 2026-12-06: part B is the sized read, whole file

Source: `pull/46:docs/handoff/readout-encoding/T131-TAIL-ROW-PREREG-DRAFT-1206.md`, lines 1,149 (commit 33ca19cd0).

````text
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
````

## W2. The tail row's part A result: why block 49568-49967 is held, whole file

Source: `pull/46:docs/handoff/readout-encoding/T131-TAIL-PARTA-RESULT-1206.md`, lines 1,145 (commit 33ca19cd0).

````text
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

## Dated line 1 results (2026-12-06 ~13:30Z; separation controls and dose read, dev, spent seeds, report to C and D)

Run by the dated line at ecdfc90b (criteria file "Dated line 1"), same form and bars as rule 3, 2,048 lines. Rows in
t131-tail-a/{b,a1,a2,dose}/; read by t131-tail-a/tail_parta_read.py.txt into parta_read_controls.json (full print in
parta_read_controls_full.txt). The earlier I1/I2 numbers re-read unchanged.

| arm | losers fixed with B60 >= 0.90 (of 15) | fixed but B below 0.90 | twin mean / lower | Z above 0.05 | rule 3 |
|---|---|---|---|---|---|
| I1 (no pool learning) | 10 | 0 | 0.825 / 0.770 | none | FAIL |
| I2 (balanced by removal) | 15 | 0 | 0.983 / 0.971 | none | PASS |
| (b) count-matched removal, share kept | 13 | 0 | 0.613 / 0.567 | none | PASS |
| (a1) oversample minority to balance | 15 | 0 | 0.994 / 0.987 | none | PASS |
| (a2) relabel to balance | 14 | 1 | 0.915 / 0.893 | none | PASS |

**Separation reading, by the written rule: both a balance arm and (b) pass, so it is reported as found and the label
stays as ruled** ("task B's make-up explains the tail"). It is not upgraded to "by H4". Plainly: balancing B with
nothing removed (a1) fixes all 15, and cutting B's volume while keeping its share (b) fixes 13. Both the label mix and
the B volume carry the tail on dev, and this read cannot rank them. (b)'s twin has weaker teeth (0.61) than the others.

**Dose read** (report-only, E.S1, 20 pre-named balanced non-tail seeds; every seed had A-before >= 0.98 and drop
<= 0.05 as found):

| B share of label A | B items (mean) | plain B60 drop mean / largest | seeds above 0.10 | B60 accuracy mean (min) |
|---|---|---|---|---|
| 0.65 | 153.8 | 0.140 / 0.255 | 16 of 20 | 0.853 (0.832) |
| 0.75 | 133.4 | 0.496 / 0.535 | 20 of 20 | 0.750 (0.748) |
| 0.90 | 111.0 | 0.504 / 0.550 | 20 of 20 | 0.901 (0.898) |

At shares 0.75 and 0.90 the reader collapses to answering B's majority label: B60 accuracy equals the majority share
exactly on 19 of 20 and 20 of 20 seeds, and A falls to about chance (drop about 0.5). At 0.65 it does not collapse
(0 of 20 exact) but still loses A on 16 of 20 seeds. Two consequences for the fix design and part B:

1. **The "B learned >= 0.90" rule is blind on a lopsided cell.** At share 0.90 a constant guess scores 0.90, so the
   collapsed reader "learns B". A lopsided judged cell (condition 5) needs a B-learned rule that a constant answer
   cannot meet, for example balanced accuracy on B (mean of the per-label accuracies) at least 0.90. Proposed for the
   amendment; nothing is changed now.
2. **The fix must hold at 0.65, where E.S1 does not collapse but still forgets.** A design that only blocks the
   constant answer would not be enough.

Not claimed: a mechanism beyond "label mix and B volume both carry it on dev"; anything at 256 or 16,384 (dose read was
2,048 only); anything for R.

## Dated line 2 result (2026-12-06 ~13:45Z; incumbent R dose read, report-only)

Run by dated line 2 (criteria file, eb55d54d); 20 pre-named seeds, 2,048 lines, plain cell; rows t131-tail-a/rdose/,
summary rdose_read.json.

| B share | R A-before balanced (mean, min) | A drop plain / balanced | B60 plain / balanced | B majority-answer share | collapsed seeds |
|---|---|---|---|---|---|
| 0.65 | 0.576 (0.495) | 0.078 / 0.070 | 0.660 / 0.524 | 0.958 | 15 of 20 |
| 0.75 | 0.576 (0.495) | 0.085 / 0.076 | 0.750 / 0.500 | 1.000 | 20 of 20 |

- **A: NOT READABLE** by the written rule (mean balanced A-before 0.576, below 0.70). R does not learn the planted A task
  (as in T3 and the ladder pilot), so it has almost nothing to lose; the small drops say nothing about safety.
- **B: R collapses to the majority label.** At 0.75 it answers the majority label on every B item of every seed (B
  balanced 0.500), and after B it answers that label on A too (A balanced 0.500 on all 20). At 0.65 it collapses on
  15 of 20 seeds. So on this fixture a lopsided task drives the incumbent reader to a constant answer, as it does E.S1.
  The difference is that R never held A, so the collapse costs it no learned knowledge here.
- Not claimed: anything about R on the live chat path (different inputs, t_post 6), or at other widths.
````

## W3. The width ladder: result of the one reading (2026-12-06), whole file

Source: `pull/46:docs/handoff/readout-encoding/T131-LADDER-RESULT-1206.md`, lines 1,94 (commit 33ca19cd0).

````text
# T131 width ladder: result of the one reading (2026-12-06)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Fixture pools and fixture seeds. Nothing is
adopted by this note, and any live use of the event code is Luan's own yes. Reviewers C and D SIGNED the reading
(2026-12-06 10:55Z): all three rungs pass and the claim binds to 16,384 lines on fixture pools; both recomputed it from
the 244 files.

- Text: section 5 of T131-CONFIRMATORY-PREREG-DRAFT-1205.md (frozen at b34a8360), as amended by amendment 1 with F1
  form Y (T131-LADDER-SIZING-DRAFT-1205.md sections 7-10). Dated errata lines in CONTEST-ERRATA-1205.md cover the
  stricter binding reading, the piece-1 check and the no-edit fallback.
- Seeds 49143-49386 (SEEDS.md line 103), 244 seeds. R ran report-only on 49143-49166. The run took 8 pieces between
  23:02Z Dec 5 and 11:00Z Dec 6, each under 2 hours.
  - 244 finished, 0 crashed, 0 cut-offs.
  - The count check matched after every piece (finished files = .attempt files, no .cutoffs, no leftover temporary
    homes).
  - The driver behaved as written, so the no-edit fallback was never used.
  - The last seed ran in a short eighth piece because of the 20-minute no-start rule.
- Runner hash in all 244 files: a30e23fe... = LADDER-RUNNER-PIN. Reader 2e123eeb... = the pin. No presentation was
  refused. The read ran once, after every seed had exited.
- Files: t131-ladder/ladder_seed_<seed>.json (plus attempt markers), t131-ladder/ladder_reading.json,
  t131-ladder/piece*.out.

## The reading, by the pre-written rule

**All three rungs PASS. The claim binds to 16,384 lines.** At B60, every rung has B learned (E.S1's mean plain B
accuracy is at least 0.90) and the twin has teeth. The one-sided 95% upper bound of E.S1's mean plain drop is at most
0.05.

| rung | status | plain drop B60: mean / SD / upper bound | mean B acc B60 (min) | twin drop B60: mean / lower bound | seeds with net drop > 0 / items lost | largest single drop |
|---|---|---|---|---|---|---|
| 256 | PASS | +0.026 / 0.042 / +0.031 | 0.989 (0.91) | 0.935 / 0.928 | 182 / 1,568 | 0.195 |
| 2,048 | PASS | +0.013 / 0.043 / +0.017 | 0.997 (0.90) | 0.942 / 0.931 | 51 / 726 | 0.24 |
| 16,384 | PASS | +0.016 / 0.058 / +0.022 | 0.997 (0.92) | 0.939 / 0.927 | 34 / 859 | 0.33 |

- No seed has B accuracy below 0.90 at B60 at any rung. The sensitivity line (the bar without such seeds) therefore
  equals the bar. It is a sensitivity line only, never the decision (C).
- B25 named cell: it would not have qualified at any rung. The twin's drop at B25 is 0.091 / 0.049 / 0.036 (no
  teeth). Its upper bounds are -0.005 / -0.002 / -0.001.
- Report cells:
  - B5 and B25 plain drops are -0.007 to -0.002 (A improves during B).
  - Mean plain B accuracy is 0.63 / 0.72 / 0.77 at B5 and 0.945 / 0.994 / 0.997 at B25.
  - The twin's B accuracy is about 0.04 at B5 and about 0.27 at B25.
- R (report-only, first 24 seeds, near chance on this data, not a comparator): A-before 0.59 at every rung; drop at
  B60 0.074 / 0.071 / 0.068.

## Sentences this result must carry (C and D, written before the run)

- (C) A pass means no loss beyond 0.05, never "never forgets". In this block 220 / 53 / 34 of 244 seeds lost at least
  one item (at 256 / 2,048 / 16,384), and per-item losses stand beside the bar (above). (Corrected after D's check:
  the table's 182 / 51 / 34 counts seeds with a positive NET drop, not seeds that lost an item.)
- (D) At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on the teeth
  rule and the B-learned rule. Both held at every rung, by wide margins.

## Flag for C and D: the tail widens with width (post hoc, not in the rule, reported because it is plain in the data)

- As width grows, FEWER seeds lose anything (182, then 51, then 34), but the seeds that do lose, lose MORE:

| rung | seeds with drop > 0.05 | > 0.10 | > 0.20 | top 5 drops |
|---|---|---|---|---|
| 256 | 46 | 16 | 0 | 0.16, 0.16, 0.165, 0.195, 0.195 |
| 2,048 | 26 | 15 | 3 | 0.17, 0.20, 0.205, 0.24, 0.24 |
| 16,384 | 22 | 19 | 7 | 0.23, 0.245, 0.31, 0.32, 0.33 |

- The SD of the drop rises from 0.042 to 0.058. In the 34-seed pilot it was 0.013 at 16,384, so the pilot did not
  see this tail.
- The losses are seed-specific. Of the 19 seeds above 0.10 at 16,384, 15 are also above 0.10 at 2,048 and 15 at 256
  (strict >; corrected from 16 after C and D's recount).
- The mean stays near +0.02, so the bar passes as written. But a per-seed loss of up to a third of the taught items
  at 16,384 is the forgetting risk that S1's growing step was suspected of (the T4 ruling at 19:26Z Dec 5). This
  result does not rule it out for single seeds, and it grows from 2,048 to 16,384.
- Reading it as a scale trend is not licensed: both trend rules are report-only and no rule for the tail was written
  in advance. A sized look at the tail (which seeds, why, and whether it keeps growing above 16,384) would need its
  own text.

## What this result does not say

- **It licenses no live use.** First live use of E.S1 stays Luan's own yes, after the owed pre-adoption items (O(F)
  deposit, refuse-by-name for the five dropped base behaviours, carrier-probe twin, ENCODING constant).
- The claim binds to 16,384 lines on fixture pools. Millions of units need their own rung.
- It is not a benefit claim, and it is not "never forgets".
- R is not a comparator here.

## Reviewers' rulings on the flag (C and D, 2026-12-06 10:55Z)

- The flag opens a row, because it touches P4b. A sixth pre-adoption item is added: **"E.S1 per-seed loss tail row"**.
  There is no first live use at any width until that row is pre-registered and read.
- The row needs a per-seed bound fixed first, a mechanism read on the named losing seeds (spent seeds as dev), and the
  next rung up. Draft: T131-TAIL-ROW-PREREG-DRAFT-1206.md.
- Post-hoc pointers, hypotheses only:
  - C: the drop tracks the seed's own B accuracy (correlation -0.81 / -0.85 / -0.87), not the step-to-margin ratio,
    which suggests seed-specific A/B interference.
  - D: step size barely varies within a rung and does not track the drop (correlation -0.07 / -0.09), so the cause
    is unknown.
- No re-read of this block.
````

# Part 2: the G3 thread (pull request 23)

## W4. Sleep install: the dev-gate record with its three attempts, whole file

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-sleep-install-devgate/README.md`, lines 1,30 (commit f9492207b).

````text
# Sleep install dev gate (posed reader, L2 dev seed 0), 2026-12-08

Build: PR 23 c9c86e92 (sleep install, dormant), merged with PR 58 in a local scratch worktree
(merge 019719ff3, not pushed). Driver: `l2_v2dev.py.txt` (tests/l2_v2dev_tmp.py there), run as
`l2_v2dev_tmp.py /tmp/l2cutSI.jsonl /tmp/ctSI.json v1 256 builtcold install`: teach online (v1 rule,
cold keys) to the teach cap, then call `Brain.consolidate_posed(P, night=1)` once. Dev only, no
counted seed. Guard results here carry the label "fixture plants by live identity" (design sec 15).

## Attempts
- Attempt 1: stopped, nothing read (copy refused `composite_solved`; POST_BIND_MARKS fix, sec 13).
- Attempt 2 (`attempt2-stopped.json`): stopped, nothing read. Its GUARD_OTHERS refusal was an
  instrument artefact (fixture plant on a copy), design sec 14-15.
- Attempt 3 (`attempt3.json`, `attempt3.log`): the read below.

## Attempt 3
- Online phase to the cap: 3,200 teaches, NOT SOLVED at epoch 400 (5/8 right), as expected for v1.
- Certificate: SEPARABLE_IN_CONE, margin 0.38184 vs threshold D1 0.21125, w_max 4.0; all 14 signed
  perturbation reads SEPARABLE_IN_CONE (verdict "licenses"); exact core 40.8 s, whole transaction 54.2 s.
- Guards: held read 8/8 right and 8/8 ahead by D1 over all labels (min lead 0.38184 = the certificate
  margin); others' held_out byte-equal; no composite probe on this brain.
- After: 8/8 right, all ahead by D1, max |w| 4.0 (13 weights on the band), provenance
  "certificate-installed, not learned". Report: `solved_installed` = [P], the other fixture actors
  under `solved_learned`. Label SOLVED-INSTALLED.
- Replay: a codec copy taken before the install, given the journaled row, reaches a byte-equal weight
  digest.
- Fresh process: restart from the lake, no fault, no refusal, P solved and installed, held_out
  byte-equal to the live brain.
- Rows vs step 0's separator w*: max |diff| 6.68. The installed rows are the certificate's own LP
  solution on the post-teach reader (margin 0.38184); step 0's w* is another solution (margin 0.377).
  LP solutions are not unique; this is reported, not a pass condition.
````

## W5. The copy-invariant fixture plant: head of the design

Source: `pull/23:specs/022-unified-brain-arc/evidence/fixture-copy-invariant-plant-DESIGN-1210.md`, lines 1,30 (commit f9492207b).

````text
# Owed row: copy-invariant fixture plant, and a guard red on a composite that computes (r0)

Date: 2026-12-10. Owner: G3 runners thread (PR 23). Status: DESIGN r0, nothing built. Test code only
(tests/), no src/ change, no reach-pinned function edited, no seed spent.

Source of the debt: posed-sleep-install-DESIGN-1207.md sec 15, A (2): "owed row, a copy-invariant
fixture plant. Until it lands, every guard result on this fixture carries the label 'fixture plants by
live identity'", and A's confirm (00:26Z Dec 8): the row also covers "a composite whose unit actually
reads", so the guard is shown once on a computing composite. The counted re-cut (50190-50197) carried
the label in full (GUARD_LABEL in tests/unit_source_recut.py).

## 1. What is wrong today (read from the code)

- The alpha fixtures (tests/alpha_retention_port.py `_instrumented.planted`, tests/unit_source_recut.py
  `respond`, tests/alpha_retention_forced.py) patch `SpikingInteractionLearner.respond` and return the
  planted label when `self is brain._g9_actors[pid].reader.learner`: the plant is keyed on the LIVE
  learner object.
- A codec copy (`Brain._g9_copy_slice`, `PosedActor.restore` of a deep-copied state) has a new learner,
  so it reads xor's real answer. The re-cut driver patched one copy path (`admitted_onto`, by a side list
  of staged learners); `_g9_copy_slice` and a fresh-process restore are not covered. That is why attempt
  2's GUARD_OTHERS refused (sec 14) and why the guard's equality on xor and c1d was proven against
  planted answers on the live learner only.
- The dependent red (`test_a_an_install_that_moves_a_dependent_composite_is_refused_by_the_others_guard`)
  plants the composite's own held read as a join of its part answers, because the fixture composite's
  unit has out = 0 and reads nothing. It proves routing (staged P reaches the dependent), not that a
  computing composite's answer moves.

## 2. Proposal

### 2a. Plant keyed on the actor's problem id (recommended)
````

## W6. The copy-invariant fixture plant: runs already read keep their label

Source: `pull/23:specs/022-unified-brain-arc/evidence/fixture-copy-invariant-plant-DESIGN-1210.md`, lines 72,80 (commit f9492207b).

````text

- After 2a lands, a guard run on the new helper carries no "live identity" label. Its label is
  "fixture plants by problem id: ii.xor's answer is planted on every actor with that id (live, staged,
  copied); ii.twin's is learned".
- Runs already read keep their label (counted 50190-50197, dev gate attempts 1-3). Nothing is re-read.

## 4. Questions for A + B

- Q1: 2a (problem-id key) as the plant, (b) and (c) rejected as above?
````

# Part 3: row G5's pre-registration on its build session's branch (pull request 25)

## W7. Connection 5: the option the design takes

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 596,608 (commit 59fdf84de).

````text
    brain its producer.
  - **The claim is limited until the owner answers.** While the signal is the teacher's d, a Part D win is licensed
    only as "readout neurons on the reservoir, tuned by an external teaching signal, solve the posed problem and return
    to the brain". It is NEVER credited as demonstrating connection 5, the brain's tuning connection. The results record
    states that limit in those words.
  - **Owed before Part D's amendment freezes (a freeze precondition, not build work for now).** Either the owner accepts
    external feedback for connection 5 (and the limit above is lifted by the owner's words, quoted), or the amendment
    names three things:
    - (a) the brain PRODUCER of the tuning signal: named brain neurons, for example a neuromodulatory or error output
      that receives the teacher's d and the readout's answer;
    - (b) its transformation into the modulatory factor;
    - (c) the receiving port on the label neurons.
    It then registers an ablation of that producer as a path-breaking control: with the producer neutered and d still
````

## W8. Connection 6: the declared port

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 660,675 (commit 59fdf84de).

````text
  - the tuning port time-shuffled;
  - the feed neutered (grown neurons not fed), when G3's feed exists.
  - Secondary performance numbers sit beside the endpoint. Structural statistics are diagnostics only.
- **The return path (connection 6).** Readout neurons project through a declared port (FR-012), with plastic synapses,
  into the labeled grown population that posed the problem (G7). They never project into the action gate (P6).
  - Targets are resolved through G7's readers on the one extended placement record: `labels_by(records, key)` and
    `label_of(records, unit_id)`. There is no second label store.
  - At every build or rebuild of the projection, never per tick, the port calls
    `gates/unit_label_gate.py::require_labeled_targets(target_ids, records)`, which raises `UnitLabelRefused` on an
    unknown id, an unlabeled legacy unit or a failed record. G7 owns it, with constructed red R13; section 10, row 3.
  - **"The population that posed the problem" is G5's selection rule, registered explicitly.** G7's gate does not own it:
    problem_id is LINEAGE, not ownership, and Astra's reusable-batch contract lets a batch grown for P1 serve P2.
    - PRIMARY: strict, `labels_by(records, 'problem_id')[P]`, the units grown because P was posed.
    - SECONDARY, once G3's reuse record exists: lineage-inclusive, strict plus the batches G3's record shows serving P.
    - Both are reported. The primary decides. The choice is open question 6 for the owner. Red (P6's
  test): neutering the return path leaves the brain's own next answer and next attempt unchanged against the
````

## W9. Part D reds PD-R1 to PD-R4

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 1212,1232 (commit 59fdf84de).

````text

Cells: G2's (i) 2x2: S0C0 (sanity, the incumbent solves it), S0C1 (capacity), S1C0 and S1C1 (state), plus (ii) (capacity).
Primary endpoint: held-out (future split, never-taught presentations) accuracy of the brain-tuned label neurons, S0C1 for
the tuning claim and S1C1 for the state claim; secondary numbers and structural statistics are printed beside, never
bars. G2's `solved(reads)` predicate is the solved reading.
- PD-R0 (instrument sanity; opens the read): on S0C0, contrast(RSTDP_D - RSTDP_NOTUNE) MET. NOT MET halts the D1 read.
- PD-R1 (connection 5, "tuned by the brain"): on S0C1, ALL of contrast(RSTDP_BRAIN - RSTDP_NOTUNE),
  contrast(RSTDP_BRAIN - RSTDP_BRAIN_PRODNEUTER) and contrast(RSTDP_BRAIN - RSTDP_BRAIN_SHUF) are MET. Any NOT MET: the
  claim stays "external d", nothing is credited as connection 5, the producer adaptor is reverted (P4d), the readout
  neurons stay.
- PD-R2 (reservoir): on S0C1, contrast(RSTDP_D on CARRY - RSTDP_D on EXPANSION_H) MET AND contrast(CARRY - RES_NEUTER)
  MET, read only beside EXPANSION_H solving S0C1 at G2's certified H = 64 (else NOT READ, not red). On S1C0/S1C1,
  contrast(CARRY - RESET) MET and the exact bound 0.5 respected by RES_NEUTER/EXPANSION_H (an expansion solving an S1
  cell reads HALT, "construction wrong", per G2 log rows 14-16).
- PD-R3 (rule vs incumbent, P2): per rule R in {DELTA, PC, SOM}: R replaces R-STDP for the posed-problem job only if
  contrast(R - RSTDP_D) MET on S0C1 AND R's own control is NOT MET (SOM0 for SOM; for PC the neutered-coupling twin; for
  DELTA the shuffled twin). Otherwise R's implementation is reverted and the incumbent stays; ties keep the incumbent.
- PD-R4 (the return path, connection 6) and the feed neuter belong to D2 (D.6); not read in D1.
- Seeds, shift, vacuity floor and same-rows machinery are `g5_readout_cells`' (PA3/PA4/PA8/PA10 reused). The reserve rule
  of record 4 applies unchanged (a whole seed block, only on an instrument failure).

````

## W10. The producer arms, with RSTDP_BRAIN

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 1280,1293 (commit 59fdf84de).

````text
1. **The producer's live status, restated exactly (corrects D.3's "not a Brain member").** `engine/autonomous_loop.py:2298-2302`
   lazily builds `self._dopa = DopamineNuclei(seed=self._seed)` (with `LateralHabenula` and `ValenceLearner`) on the live
   `AutonomousArm` tick when `self._dopa_on` (the canonical Brain -> LiveBrain -> AutonomousArm stack). Its output is
   `da = self._dopa.da_level(rpe)`, stored as `self._da_level` and `self._rpe` (`:2311`, `:2318-2326`); `_rpe` is read at
   `:1504` to scale the arm's own `_plan_w` update, and `brain.py:4268` reads `_da_level` as telemetry.
   `faculties/competence_executive.py:164` `DopamineModulator` "accepts an ALREADY-LIVE DopamineNuclei" (`nucleus=`). So the
   producer EXISTS on the live tick. NO live path routes it into `SpikingInteractionLearner.interact(feedback=)`: the only
   engine callers of `learn_turn`/`interact` are `engine/live_brain.py:938, 952, 978, 1127`, and those pass a LABEL
   (`feedback=intent`), the teacher's external d. Part D's harness therefore runs its OWN `DopamineNuclei` instance on a
   scratch brain; the claim it licenses is "the label neurons are tuned by the brain's dopamine nucleus (the module the
   live tick already owns), through a port the harness builds", and the live routing of that output into the learner is the
   missing connection, a G9 charge.
2. **P2: one RPE -> modulation mechanism (D.3(b) amended; supersedes the phasic-rate transform).**
   `DopamineModulator.modulate(competence_gain, expected_gain)` (`competence_executive.py:234`) already computes
````

## W11. PD-R1b

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 1410,1423 (commit 59fdf84de).

````text
   not two. The build carries a test that asserts the weight equality (so it can go red if a deposit with d = 0 ever
   changes a weight) and the reader counts them once.
2. **PD-R1 is split into what it licenses (amends D.4).**
   - **PD-R1 ("outcome-driven scalar tuning"):** on S0C1, contrast(RSTDP_BRAIN - RSTDP_NOTUNE) MET AND
     contrast(RSTDP_BRAIN - RSTDP_BRAIN_SHUF) MET. It licenses "the label neurons are tuned by an outcome-driven scalar
     delivered through the dopamine nucleus's output"; it does NOT license "the nucleus's transformation tunes".
   - **PD-R1b ("the nucleus adds", a bar):** `RSTDP_BYPASS` is defined as `interact(stimulus, r)` with r in {+1, -1}
     directly (the same outcome the nucleus receives, no nucleus). PD-R1b is MET iff contrast(RSTDP_BRAIN - RSTDP_BYPASS)
     is MET (superiority, stated before data). PD-R1b NOT MET leaves PD-R1 as the claim, and the record says in those
     words that the producer's transformation was not shown to add beyond relaying the outcome.
   - Item 9's "tuned by the brain" credit therefore reads: PD-R1 MET gives the external-outcome-through-a-brain-module
     claim; only PD-R1 AND PD-R1b MET give "the brain producer tunes". This is stricter than D.4 as committed.
3. **D2 id handling (G7 points 1 and 2, carried into D2's amendment):** `labels_by(records, 'problem_id')[P]` raises
   `KeyError` for an absent P; D2 treats that as a REFUSAL of the return path (no target set), never an empty target set. D2
````

## W12. What is available today, and what it is not

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 1578,1590 (commit 59fdf84de).

````text
- D.2 learner implementation CHANGED: readout/interaction_learning.SpikingInteractionLearner.interact calls
  _require_effect_boundary and _remember; _deposit checks that boundary, an optional _g9_neuron_mask and optional
  grown-context deposits. __init__ sets event_sink, _g9_context and _g9_neuron_mask to None. D1 _learner creates
  a detached instance, with no stack or persistent sink supplied; label teaching still reinforces the correct
  neuron/depresses the wrong one, while a scalar deposits on the answering neuron. respond/encode source text
  is unchanged; interact/_deposit text is changed. This is a static default-off argument, not measured parity.
- D.3/D.6 ownership CHANGED: readout/posed_problem.OwnedPartDReader owns a BrainProducer under PosedActor;
  PosedActor._effect supplies grown feed to pool_features. chat_grown_drives/chat_grown_deposit conditionally
  couple the live learner. growth/grown_code.GrownReturnPort provides real plastic return attachments.
  Brain._record_learner_event is bound as the live learner's event_sink. Thus "no live path" is obsolete as an
  absolute statement. These available paths are neither a D1 result nor a registered D2/Part C campaign.
  OwnedPartDReader/PosedActor._effect also implements RSTDP_BRAIN_SHUF through shifted_label and recomputed
  outcomes, not scalar-stream replay. The D2 route inherits that label-shuffle mismatch until its own amendment;
````

## W13. Owner item 9, as that file records it

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 1721,1730 (commit 59fdf84de).

````text
Board #2565, same relay provenance, owner selection verbatim: "Bouts scale with labels".
The integrator's RULING gives bouts=7 x rows and the A/B shared-weight trade-off; these are not extra owner
words or proof of current retention acceptance. Neither ruling authorizes G5 held-out execution here.

Board #123 is a G5 WORKER NOTE relaying OWNER_DECISIONS_2026-10-04.md items 9/10, not an owner message.
Its quoted item 9 is: 'Part D is credited "tuned by the brain" only with a named brain producer of the tuning signal'.
Item 10's two jobs and strict-target primary are reported by that worker. The original decision file is UNREAD;
the existing D.3/note (f) credit split and strict-target primary stay binding as registered, without inventing
newly witnessed owner words. #518's owner "X1: A" concerns checkpoint translation, not a G5 criterion change.
#1048 is a claim, #1779 an operation-preparation note, and #2757/#2782 are reviews, not owner authorization.
````

## W14. Amendment AMD-1, condition C1

Source: `pull/25:specs/022-unified-brain-arc/evidence/g5-readout-variants.md`, lines 2510,2528 (commit 59fdf84de).

````text
that path.

**Three conditions from the research-and-debate round, APPROVED by the owner (see the ruling above).** They
bind every D1 read under AMD-1:
- **C1 (expiry on growth into the pool).** A D1 result read under AMD-1 holds only until growth into the pool
  (T117a) lands on main. After that, the result is re-read on the grown pool under its own dated amendment.
  It is not carried forward as-is.
  The trigger cannot be missed (reviewer B, low note): every persisted D1 record carries a fixed `expires`
  field in its provenance ("when growth into the pool (T117a) lands on main ..."). The D1 result template
  must carry the same field, and it is checked the way P8's NULL-RECORD expiry is checked, so a later claim
  citing an expired result fails until the result is re-read.
  Mechanical hook (reviewer A, note 1): `g5_part_d_campaign.record_citable(path)` re-hashes every bound
  source and refuses citation of a persisted D1 record if any differs from what the record captured. Growth
  into the pool changes `recurrent_pool.py` or the brain factory, so T117a's landing expires every earlier
  record. Any other bound change does too, which errs toward refusing (tests/test_g5_part_d_campaign.py pins
  it). Named owner: the integrator who lands T117a on main checks C1 at that merge and opens the re-read
  amendment. The result template carrying `expires` is owed with the D1 result, and it does not block
  appending AMD-1.
- **C2 (the claim, named exactly).** The licensed claim is "readouts on pools from the brain's factory at
````

# Part 4: the G9 re-cut (branch `claude/g9-recut-1205`)

## W15. R1.21: the hold

Source: `origin/claude/g9-recut-1205:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 817,829 (commit 20a6612ae).

````text
### R1.21 HOLD, dated 2026-12-05: G9 waits on the posed-problem readout row (reviewers C and D, reversible)

Finding (PR 33 `claude/project-thread-mk8trc` at cd4a1ec5, `docs/handoff/phase-b/widening/RESULT-1205.md`): the
rank-coded learner that reads the reservoir for posed problems gets binary features, so its rank code is almost all
ties broken by index. 12-13 lines carry 95% of the drive after teaching at 256, 1,024 and 2,048 inputs alike (the
highest-index silent units); zeroing weights outside the last 32 ranks changes 0-3 answers of 200. A wider pool cannot
help this readout as configured.
- **G9 does not freeze and spends no confirmatory seed** until the new readout-encoding row ("Redesign how posed
  problems read the reservoir") decides. Its decision reaches G9 only through a dated amendment of these pins (R1.1-R1.20,
  especially R1.4's width rule, R1.17-R1.19's recurrence legs and R1.18's widening law).
- **The c1d population dev check (seeds 9960, 9961) still runs**, and its record carries: *"a problem may be unsolved
  because of the read window, so units grown to fix it may be fixing the reader."*

````

## W16. R1.22: the recurrence census ruling and its folds

Source: `origin/claude/g9-recut-1205:specs/022-unified-brain-arc/evidence/g9-campaign-prereg-DRAFT.md`, lines 830,856 (commit 20a6612ae).

````text
### R1.22 Recurrence census ruling, dated 2026-12-05 (reviewers C and D; doc only, nothing run)

Finding (PR 31 at 063b6f3e, posed code 9ae29fd4, seeds 100-107, read by C and D): the reservoir's recurrent wiring
cannot affect any one-turn posed problem as built. ii.xor, ii.twin, aii, c1d and ac1d are BLIND on 8 of 8 seeds,
because the read is the first tick after a reset. On the three-turn problems (i.*, U, U_S) recurrence reaches the read
lines; whether it changes their answers is NOT YET MEASURED, since no learner solved them.
- **A reservoir-crediting arm counts only on a problem labelled REACHES ANSWERS.** So G9 needs at least one multi-turn
  problem with that label before any reservoir-crediting arm can be read.
- **Any leg that needs recurrence or a join to change a one-turn posed answer is NOT YET REACHABLE** and says so in
  the claim sentence (R1.19), beside the legs already NOT READ under R1.20.
- **Second dependency:** the T131 contest showed part of the "needs growth" diagnosis on c1d and i.S0C1 may come from
  the old reader's 13-line window. The c1d eligibility screen is rerun under whichever reader R1.21's readout row
  adopts, and the 9960/9961 dev check record carries R1.21's read-window caveat until then.

**R1.22 folds (reviewers C and D confirmed 0e44ac9b, dated 2026-12-05; doc only):**
1. **"Reservoir-crediting arm" means an arm whose contrast is the recurrent wiring, a join or leave, or carried
   state.** An arm that removes or swaps the whole pool still changes one-turn answers, because on the first tick the
   pool is a feed-forward projection. Such an arm stays readable on one-turn problems, but its claim sentence credits
   the projection, not the recurrence.
2. **NOT YET REACHABLE is a structural not-read.** It carries no null record and deletes nothing (P8's deletion on a
   null does not apply). It re-opens when the read-length row lands or when the three-turn answers are re-read with a
   solved learner.
3. **The BLIND / REACHES labels are bound to the posed reader at 9ae29fd4 and to one-tick reset reads.** Any change to
   the reader, the read length or the carry reopens them. The pinning red is PR 31's
   `test_held_by_structure_is_pinned_to_one_turn_one_tick_reset_reads`.
4. **NOT YET REACHABLE covers reservoir and join legs only.** A leg where a grown unit reaches the owner through its
   feed or return port is outside this census and keeps its own status under R1.20.
````

# Part 5: `origin/main`

## W17. tasks.md on main: task T129, paused

Source: `origin/main:specs/022-unified-brain-arc/tasks.md`, lines 270,270 (commit 6380fd807).

````text
- [ ] T129 [G1C-NEW] 2026-12-02 step 3 re-cut for the brain as built (owner, verbatim: "Re-cut the test for the brain as built"): PREREG-NEW v26 (lanes/tickets/G1C-RETEST, frozen sha256 555fe10d) on the CI-IN stream through the pinned seed-9300 encoder into the live pool (T_in 1, lambda 0.9). Built: instruments/pool_ir.py re-pinned to v26 0a item 4; instruments/g1c_real_pool.py (Carried / Settled / NoRec arms, real-pool POOL-IR zero-start + warmed, ENCODER-IR, section 6 reds (i) and (ii)). Owed: red (a) draw (TAG 222) on the pinned harness, the A-section with both acks, the SD pilot, then the readings and ONE terminal record. Honest prior (0a item 6): a null is expected; it is recorded with its scale and owes one 10x re-test before any deletion. PAUSED 2026-12-02 (owner, verbatim: "Pause step 3 and go to step 4"): red (a)'s planted look-ahead reads NOT MET through the ENC input map (TAG 232, n 26, t 0.270 on 0284f12e) while a category-carrying drive reads MET (t 106.07), so the miss is pin-caused (0a item 2: the encoder output does not carry 1b's raw-frame category) and v26 is not run as written (lanes/tickets/G1C-RETEST/FINDING-LOOKAHEAD-1202.md). No registered datum was read. Re-open after the reservoir / encoder input-widening row, with a new version. OPEN (paused).
````

# Part 6: more records the answers name (added 21:20 CST)

Read at the same heads as above. The first eight blocks are on the G3 thread's branch: the counted re-cut of the
unit-source row, the sections of its intents that govern the run and the read, the lines that say each first-live-use
guard is dormant, and the shared admit's retention condition. The last block is the reader thread's dev block 50070,
up to the part that block Z19 of `EXCERPTS-sweep-1210.md` already copies.

## W18. The counted unit-source re-cut, seeds 50190-50197: result record

Source: `pull/23:specs/022-unified-brain-arc/evidence/unit-source-recut-counted/README.md`, lines 1,44 (commit f9492207b).

````text
# Unit-source re-cut, counted run, seeds 50190-50197 (2026-12-08)

Pin 89d6019ee (driver head a9c518670 + fix), intents r1 + 9.8-9.15, rerun whole from 02:09Z to ~11:05Z
(the 01:52Z launch is VOID, 9.14). 24 jobs (GROWTH / SHAM / BARE x 8 seeds), 3 at a time, all rc 0. No
VOID-RESUME, no INVALID, no re-run besides the whole rerun. One read with `tests/unit_source_recut_read.py`
at db9426fdf: `READ.json`. Per-job results `SEED-ARM.json`; fsynced rows gzipped in `rows/`; job end
times in `done.txt`. Raw copy at /mnt/project-files/g3/usr-counted-1208/.

Guard label: fixture plants by live identity: the solved set's ii.xor answers are planted on its live
learner and reach c1d as a part answer, so GUARD_OTHERS proves byte-equality of ii.xor's and c1d's
held_out against planted answers; ii.twin's is a learned answer.

## The read (as the script reports it; the reviewers' signed sentence goes here, by their own commit)
- Resume check: all 24 results consistent with their rows. Faults: none. Precondition: all 8 seeds
  licensed CAPACITY at the first checkpoint on every arm (n = 8, bar 6, SHAM bound 2).
- counted_solve: GROWTH 8/8, SHAM 5/8, BARE 0/8.
- Paired sign rule: vs BARE 8 for, 0 against = GROWTH BEATS. vs SHAM 3 for, 0 against = INCONCLUSIVE
  (fewer than 6 discordant pairs).
- SHAM counted 5/8 > 2 (raw SHAM installs 1): no comparative "selective beats random" claim.
- Script reading: INCONCLUSIVE (GROWTH meets the bar and beats BARE; the SHAM comparison is
  inconclusive).
- Installs: GROWTH 8 raw, 8 counted (every ablation robust CAPACITY_IN_BAND), 0 cone-moved, all on night 1
  (82-109 s each). SHAM 1 raw install (50190, counted), 4 learned-only solves (teach phase, epochs 50-100,
  after an admit). BARE 0 installs; every BARE night read CAPACITY_IN_BAND and stopped early at night 2.
  Cone-moved headline row: 0 / 0 / 0. BARE cone-moved rate 0.
- Harm (admits - k*, k* = 1): GROWTH 0 on 6 seeds, 1 on 2 (50191, 50194); SHAM 0 to 3.

## Observations (report only, not part of the reading)
- Every GROWTH seed reached a judged lift (robust jitter) with 1-2 admits; SHAM reached a judged lift on
  7 of 8 seeds, after 1-4 admits.
- Of the 3 SHAM seeds that ended NOT SOLVED: 50191 never lifted in 4 admits (nights CAPACITY_IN_BAND);
  50194 lifted, but its nights refused CONSOLIDATE_SENSITIVE; 50197 lifted, but its nights refused
  CONSOLIDATE_KIND (UNRESOLVED).
- No GROWTH seed solved in the teach phase after its lift; 4 SHAM seeds did. Not explained here.
- One SHAM seed (50196) ended with max |w| 1.747; every other run reached the band (4.0).

## Reviewers' signatures (by pointer; each reviewer wrote its own file)
- Reviewer A signed INCONCLUSIVE, as read: /mnt/project-files/reviews/A-sign-unit-source-counted-1208.md
  (sha256 prefix d163bb30), with its signed sentence and a report-only next-row finding (GROWTH vs SHAM
  certified margin and max |w|).
- Reviewer B signed INCONCLUSIVE, as read: branch claude/project-thread-t7m6uy at 22f01cf2, copy at
  /mnt/project-files/reviews/REVIEWER-B-UNIT-SOURCE-COUNTED-1208.md. B: a learned-route question needs a
  pre-registered learned-only comparison of the two unit sets, not a re-read.
- First live use of the sleep install stays Luan's (CONSOLIDATE_LIVE).
````

## W19. The re-cut's intents: the run, the void launch and the read script (sections 9.13 to 9.15)

Source: `pull/23:specs/022-unified-brain-arc/evidence/g3-unit-source-recut-INTENTS-1207.md`, lines 438,487 (commit f9492207b).

````text
### 9.13 RUN, 2026-12-08 (A+B GO, relayed 01:48Z, on dd7d28d4a)

- Seeds 50190-50197 (claimed in 9.11) are run under intents r1 + 9.8-9.12.2 at driver head dd7d28d4a plus
  the `--judged` entry point only (one job per seed and arm; a finished job never reruns; a partial one
  resumes under 9.8). 24 jobs, three at a time, out dir /tmp/usr_counted (rows + one json per job).
  Every result carries the guard label "fixture plants by live identity". One read after all 24 jobs and
  the resume check; every re-run is listed.

### 9.14 Launch of 01:52Z VOID; rerun whole on 89d6019ee (A+B ruling relayed 02:02Z)

- **VOID launch:** pin a9c518670 (dd7d28d4a + `--judged`), started 01:52Z, stopped 02:03Z by me. Cause:
  `growth_loop.witness_column` built keys through `posed_keys` on a staged unit with a stub port, and since
  the cold-teach build 7f9c35bc `posed_keys` also takes a held read (KEY_MISMATCH check), which the stub
  port cannot serve (AttributeError `episode_state`). GROWTH and SHAM on 50190 and 50191 crashed inside
  draw:1's compute (no draw row written); the rest were killed. No result json, never read for results.
  Rows kept at /mnt/project-files/g3/usr-void-0152/ (sha256 prefixes): 50190-BARE 7eefc630a36851b4,
  50190-GROWTH 886e3b651e2e5a87, 50190-SHAM 886e3b651e2e5a87, 50191-BARE bdecfd9d57a7934c, 50191-GROWTH
  e2be9622d37d0456, 50191-SHAM e2be9622d37d0456, 50192-GROWTH ad58dbbc7f9e2f94 (partial).
- **Fix 89d6019ee** (A and B confirmed): `posed_keys(held_check=True)` by default; only `witness_column`
  passes False. Disclosed miss: the 3 witness_column reds in `tests/test_unit_output_path.py` had failed
  since 7f9c35bc.
- **Related tests (B), derived by grepping callers of the changed functions** (`posed_keys`,
  `witness_column`; src callers growth_loop.py and posed_problem.py `consolidate_certificate`): ran
  test_exact_posed_certificate.py, test_g10_alpha_route.py, test_gate10_posed_certificate.py,
  test_posed_cold_teach.py, test_unit_output_path.py, test_posed_sleep_install.py on the pin: 158 passed.
  (Other callers are dev scripts, not test files.)
- **Unstubbed licensed draw (A), dev seed 0, real driver at 89d6019ee, stopped after recert:1**
  (/mnt/project-files/g3/usr-devA-0205/): cert:25 CAPACITY_IN_BAND 14/14, margin 0.1008 < T 0.2112,
  support 1,3,6,7; draw:1 candidate on item 6 (fires on support item 6 only), column 21.5 s, 130 nonzero
  sensitivities, door ADMITTED; recert:1 CAPACITY_IN_BAND 14/14, margin 0.1110, support 1,3,5,7 (no lift).
- **Rerun:** all 24 jobs from fresh rows, one pin /home/claude/pin-usr2 at 89d6019ee, out /tmp/usr_counted,
  started 02:09Z. BARE check (B): a watcher compares the new 50190/50191 BARE rows with the VOID BARE rows
  over their common prefix every 30 s; any difference stops the run.

### 9.15 Read script (pre-data; B confirmed abf004abf, A cleared it with fixes, relayed 03:41Z)

- `tests/unit_source_recut_read.py`, run once after all 24 jobs. Folds: (A1) fewer than 6 discordant pairs =
  INCONCLUSIVE; 6 or more with any pair against GROWTH = NOT SHOWN for that comparison, never
  INCONCLUSIVE. (A2) SHAM <= 2/8 counts counted_solve; raw SHAM installs are reported beside it. (B1) the
  SHAM bound is floor(2/8 x n): 2 at n = 8, **1 at n = 7**.
- (A3) Preflight of record: the unstubbed licensed draw on dev seed 0 through draw:1 and recert:1 at
  89d6019ee (9.14, 02:05Z).
- (A4) The BARE byte-check (9.14) compared row bytes only (`cmp` over the common prefix); no outcome
  field of any row or result was looked at. It passed: 50190-BARE equal on all 105 common rows, 50191-BARE
  on all 16.
- (B2) Guard label in full: "fixture plants by live identity" means the solved set's ii.xor answers are
  planted on its live learner (the driver's indicator plant) and reach c1d as a part answer, so
  GUARD_OTHERS (and the per-install held_out compare) proves byte-equality of ii.xor's and c1d's held_out
  against PLANTED answers. B's reading is right for those two; ii.twin's held_out is a learned (RSTDP_D)
  answer, so for twin the guard is against a learned answer.
````

## W20. Dormant by name: the reader rule on the live home

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-reader-rule-DESIGN-1207.md`, lines 302,304 (commit f9492207b).

````text
  is never entered).
- brain.py `_g9_trace_marker` (live door only, never journal replay): a new bind on the live home without
  label_margin_v1 is refused, "READER_RULE_LIVE".
````

## W21. Dormant by name: the reader band on the live home

Source: `pull/23:specs/022-unified-brain-arc/evidence/g10-posed-reader-band-DESIGN-1207.md`, lines 55,57 (commit f9492207b).

````text
  every deposit with the recorded band, so a marked actor replays byte-identical; unmarked rows replay unchanged.
- Live: once this row lands, a new live posed bind carrying `reader_teach label_margin_v1` must also carry
  `reader_band` (the same live-home check as READER_RULE_LIVE). Live use still needs Luan's yes.
````

## W22. Dormant by name: the PA1 rule on the live home

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-reader-pa1-DESIGN-1207.md`, lines 61,61 (commit f9492207b).

````text
- Dormant: a live-home bind with the marker is refused by name (PA1_RULE_LIVE). Live use needs Luan's yes.
````

## W23. Dormant by name: cold teaching on the live home

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-cold-teach-DESIGN-1207.md`, lines 52,53 (commit f9492207b).

````text
- Dormant: `COLD_TEACH_LIVE`. A live home with `teach_key` is refused by name, as READER_BAND_LIVE is. Live
  use needs Luan's yes (it joins the live-restart ask).
````

## W24. Dormant by name: the sleep install on the live home

Source: `pull/23:specs/022-unified-brain-arc/evidence/posed-sleep-install-DESIGN-1207.md`, lines 69,70 (commit f9492207b).

````text
- `CONSOLIDATE_LIVE`: no live caller, and the live home refuses the op by name. Turning it on is Luan's
  choice, put to Luan as a choice: the brain may install what its certificate proves, labelled "not
````

## W25. The shared admit: every solved actor's held-out record must be bit-identical after an admit

Source: `pull/23:specs/022-unified-brain-arc/evidence/g10-shared-admit-DESIGN-1207.md`, lines 113,118 (commit f9492207b).

````text
### MEDIUM 1 (B): numeric false refusals
Red 1 runs at realistic widths: the 256-line pool (the port fixture's pool; Check A at 85ad7b89 already showed
held_out.v1 bit-identical across a JOIN at n = 256) and at 2,048 lines if the fixture accepts that width. After
a silent admit, every solved actor's held_out.v1 must be BIT-identical. If it is not, the cause is written down
and the remedy is fixed-order summation, or per-segment held reads summed in a fixed order. Never a tolerance.

````

## W26. Reader thread, dev block 50070-50089: the result up to the clause status

Source: `pull/46:docs/handoff/readout-encoding/T131-TAIL-FIX-BLOCK50070-RESULT-1210.md`, lines 1,117 (commit 33ca19cd0).

````text
# T131 tail fix: FkK64 dev block 50070-50089, read under d0-5 (2026-12-10)

DEV block, exposed seeds, read once. This is an author's reading. Nothing here goes to Luan before C and D sign.

## What ran

- **Seeds:** 50070-50089 (SEEDS.md line for this block, DEV, exposed). Build: d0-5 (`/tmp/tail_fix_k.py`, byte copy at
  t131-run-kit/tail_fix_k.py.txt, sha256 f573fa2a...). The rows carry runner pin 4de81a48 and reader pin 2e123eeb.
  All 440 rows agree on both pins.
- **Platform (disclosed):** seeds 50070-50075 ran in the cloud (Linux; 135 rows). Every other row ran on Luan's
  Windows machine (305 rows; python 3.14.6 free-threaded, numpy 2.5.1; block50070/machine.txt). The move followed
  repeated cloud reclaims. No seed ran on both. Split by platform, every Fk cell gives the same verdict (cloud 6/6 or 0/6, machine 14/14 or
  0/14 on ladder, dose 0.65, dose 0.75, inter and three). The two E0 ladder seeds that fail are both machine seeds
  (cloud 6/6, machine 12/14).
- **Crashed:** FkK64 `threew`, 20 of 20. All fail with the same ValueError (stimulus 2,560 dims, expected 2,816). This is
  the build gap already recorded for Fa `threew`: the store keeps items at base width and the planted widening is not
  applied to them. `threew` is a report cell, so the crashes are recorded here and the jobs are not re-run
  (logs in block50070/crash_logs/).
- **Missing rows:** none, beyond the 20 crashes.
- Rows: block50070/rows.tar.gz. Read: block_read_50070.json, made by `tail_block_read.py.txt ROWDIR 50070
  E0,FkK64,FkK16,FkK256,Fk1st,FkS` (read script at this commit).

## Judged arm FkK64 (bars of d0-2, twin and teeth of d0-4)

| cell | result | detail |
|---|---|---|
| ladder | **PASS** | 20/20 seeds drop <= 0.05 with B balanced >= 0.90, none above 0.10, max drop 0.0; twin B balanced 0.93 (>= 0.90, so the teeth are read); twin drop mean 0.932, lower bound 0.927 |
| dose 0.65 | **PASS** | 20/20, drop 0.0 |
| dose 0.75 | **PASS** | 20/20, drop 0.0, no collapse |
| dose 0.90 (report) | 20/20 | drop 0.0, no collapse |
| volume 200/300/400 (report) | drop 0.0 | above 0.10: 0 at each volume |
| inter (capacity control) | 20/20 | so the three-task bar is read, not VOID |
| **three-task** | **FAIL, 0/20** | C learned (balanced 1.0), but A drops 0.90 and B drops 0.88 (means) |

**FkK64 does not meet every judged bar. It fails the three-task bar, as the smoke on seed 7300 showed.**

## Held-out A beside the bars (d0-5 wording rule)

- Ladder and dose 0.75: held-out A goes 1.0 to 1.0.
- Three-task: held-out A goes 1.0 to 0.02.

When FkK64 keeps its taught items it also keeps held-out A items. In the three-task cell it loses both.
**Held-out A is disjoint from A's taught items:** 200 A-form items built on texts 600-799 (taught cells use texts 0-599),
with their own label and block draws (Random(seed + 51), Random(seed + 50)). They are never taught and never stored or
replayed (`heldout_a` in tail_fix_k.py.txt).

## Report arms (cannot rescue; d0-5 fold)

| arm | ladder | dose 0.75 | three-task (A / B drop means; held-out A after) | triggers (ladder) |
|---|---|---|---|---|
| FkK16 | PASS (twin B 0.92) | 20/20 | 0/20 (0.91 / 0.90; 0.01) | 1,500 |
| FkK256 | PASS (twin B 1.00) | 20/20 | 0/20 (0.77 / 0.77; 0.14) | 93 |
| Fk1st | PASS (twin B 1.00) | 20/20 | 0/20 (1.00 / 1.00; 0.00) | 2 |
| FkS | PASS (twin B 0.93) | 20/20 | 0/20 (0.70 / 0.72; 0.22) | 24 |

Every arm loses A and B far beyond the bar, whatever its replay rate (4 to 2,100 triggers). The loss does not follow
replay frequency, which points at the C/D learning on shared output lines rather than too little replay (C's ruled
sentence; it corrects the author's "less replay, a little less loss", which Fk1st contradicts).

## Store and cost (d0-5 folds)

- The store holds 16 slots per seen label. At the end of the three-task cell it holds 64 items for 4 labels, and the C
  and D slots hold only C-phase items. Per-label phase counts are in every row. For example, on seed 50070 label A
  holds 8 A-phase and 8 B-phase items, and label B holds 5 and 11.
- Wall time per run (machine rows dominate):

| cell | E0 | FkK64 |
|---|---|---|
| ladder | 20.6 s | 35.8 s (1.7x) |
| three | n/a | 64.1 s |

## Calibration

E0 ladder on this block: 18/20 seeds ok, 1 above 0.10 (max 0.125), so the cell FAILS. This is consistent with the tail
row's finding. Twin B balanced 0.995, teeth hold.

## Author's reading (for C and D)

1. The bounded label-balanced store fixes the tail cells (ladder, dose, volume) at d0-2's bars with zero loss on
   every seed, held-out A included.
2. It does not let a third task with new labels be learned without losing A and B. That is the same failure as F2
   alone. Replaying 16 items per old label every 64 presentations does not hold A and B while C and D are learned on the
   same lines. The C+D slots fill with C-phase items only, so the old labels' share of the replay is only half the store.
3. Under d0-2's stop rule (already fired on block 49968), the next step stays the growth row g1. Growth block
   50090-50109 is 1,104 of 1,240 done on Luan's machine, queued behind the G3 guard row.
4. Owed (wording): FkK64 "keeps the taught items it has seen" only in cells without a new-label task. It is not a
   never-forget mechanism on shared lines.

## Reviewer C's signature and ruled wording (2026-12-10 08:39Z, as relayed by the coordinator; D to come)

C SIGNED the read at 1c166d2e with the report-arm sentence fixed (above) and this ruled wording, which replaces the
author's item 4 (SUPERSEDED by the merged wording below):

"FkK64 lost no taught item, and no held-out A item, in the cells where no new label is taught after A (ladder; doses
0.65 to 0.90; volumes 200 to 400; 20 of 20 dev seeds, maximum drop 0.0). When a third task brings new labels it loses A
and B almost entirely (0 of 20 seeds; drops 0.90 and 0.88; held-out A 1.0 to 0.02). It is not a never-forget mechanism
on shared output lines."

C's condition is answered above: held-out A is disjoint from A's taught items. Next step: growth g1 (block 50090).

## Reviewer D's confirmation and the merged wording (2026-12-10 08:40Z, as relayed by the coordinator)

D CONFIRMS the read. **FINAL wording, signed by C and D at d14af8c3** (C's numbers plus D's "below chance"):

"FkK64 lost no taught item, and no held-out A item, in the cells where no new label is taught after A on the same lines
(ladder; doses 0.65 to 0.90; volumes 200 to 400; 20 of 20 dev seeds, maximum drop 0.0). When a third task brings new
labels on the same lines, it loses A and B almost entirely and falls below chance, which means the old labels are
overwritten (0 of 20 seeds; drops 0.90 and 0.88; held-out A 1.0 to 0.02). It is not a never-forget mechanism on shared
output lines."

Record notes (D):
- No cross-platform parity was measured. Cloud and machine ran different seeds, and only verdicts are compared.
- The tail win is modest: E0 fails the ladder on only 2 of 20 seeds in this block.
- The FkK64 `threew` store-width crash must be fixed or refused by name before any growth pairing that carries an Fk
  store. It does not block g1 (owed row in the battery-owed log).
- Stop rule accepted. Next: growth g1, block 50090-50109.

````

Block W5 copies the head of the fixture plant's design. Its status line there still reads "DESIGN r0, nothing built".
The same file, further down, records the build and the reviewers' confirmation of it. Those sections are the next block,
and they are the ones to read for the plant's status.

## W27. The copy-invariant fixture plant: the build (section 7) and its confirmation by A and B (section 8)

Source: `pull/23:specs/022-unified-brain-arc/evidence/fixture-copy-invariant-plant-DESIGN-1210.md`, lines 168,206 (commit f9492207b).

````text
## 7. Build (2026-12-10)

- tests/posed_plant.py: `planted` (problem-id key, fail closed with `PLANT_NO_CONTEXT`, counter
  `unscoped`), `scoped` (the wrapper), `identity_planted` (the old plant, mutant only).
- src/snn_data_lake/engine/brain.py, `consolidate_posed`: GUARD_OTHERS's message names the actors
  that moved (`... moved: ['c1d']`). No other src change; no pinned function touched.
- Reds: tests/test_posed_plant.py, 11 pass (P1-P6, C0, C1, C2 x3). tests/test_posed_sleep_install.py
  37 pass after the message change.
- Disclosed red fix after the intents commit: C1's mutant install now runs on night 2, because the
  refused night-1 attempt spends night 1's budget (`consolidate_posed` returned None).
- C1 mutant (both guards blind): the install goes through, twin GOAL x4 -> changed, c1d's held_out
  moves with at least one held ANSWER changed (not drives only).
- C2 outcomes:
  - A1 (unit out AND its feed into the reader zeroed): installs; c1d unchanged (asserted).
  - A2 (out only zeroed): CONSOLIDATE_GUARD_OTHERS naming ['c1d'] (c1d still moves).
  - A3 (feed only zeroed): CONSOLIDATE_GUARD_OTHERS naming ['c1d'] (c1d still moves).
  So the move needs the grown unit, and either of the unit's two routes (its vote on the answer, its
  feed into the reader's lines) carries it alone. Pool features without the unit do not move it.
- Proposed wording (A Q3, first case): "On the alpha port fixture the guard is shown on a composite
  whose grown unit carries the move: the twin install moves c1d's answer through c1d's grown unit
  (through its vote or its feed into the reader, either alone); with the unit silenced the same install
  goes through and c1d does not move." Scope (sec 6.3): alpha Q, taught over planted part answers,
  right on the 4 combos, not solved on c1d's held items; c1d's taught-unit Part D composite stays owed.

## 8. A + B confirmed the build d387d69da (2026-12-10 08:57Z, relayed); wording folded

- S1 (a) and (b) accepted. The night-2 mutant, the GUARD_OTHERS message change, the report that
  GUARD_PROBE alone catches the mutant, and the read table (6.1) are accepted.
- Claim (A): "the guard refuses an install that would move a dependent composite's recorded held
  answers (alpha Q on c1d's id, right on the 4 combos, not solved on its held items)". Sec 7's sentence
  stands otherwise.
- Label (B clause added; (b) as proposed): "fixture plants by problem id: ii.xor's own held reads cannot
  move (planted); the plant applies to answers; weight and key reads see xor's real learner; ii.twin's
  answers are learned. Q taught over planted part answers; twin real (unsolved, capped) at the install.
  The protected held_out is c1d's 32 items, on which Q is not right; the guard compares bytes, not
  correctness."
- C2's first-case wording accepted: the "computes" debt CLOSES FOR THIS FIXTURE ONLY. Still owed before
  any Part D composite claim: c1d's own Part D composite with a taught unit.
- Row DONE.
````

