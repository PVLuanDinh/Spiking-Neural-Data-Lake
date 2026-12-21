# P9e: one reader and one growth form (P2): two-stage A/B, pre-registration DRAFT d1 (pre-data, 2026-12-14; d0 + lens A/B folds)

Status: DRAFT, UNCERTIFIED, not frozen. Nothing is built or run under this text and no seed is claimed. Written
pre-data now and adopted later, as the owner decision says (`PLAN-FINAL-2026-09-02.md`, block "Owner decisions settled
as recommended (2026-12-14)", item "One reader and one growth form (row P9e)"). Adoption of either stage waits for
T131 part B and the P5b breadth row. No live use follows from any outcome here: each first live use stays under the
plan's first-live-use preconditions, one at a time.

Convention in this file: every number is either quoted from a frozen or signed record (source named), or marked
**OWED** with the read that sets it. No new bar is invented where a frozen one exists.

## 0. The question

P2 allows one surviving mechanism per job. Two jobs here have more than one candidate:

1. **The reader** (who turns pool activity into an answer, and how it is taught). Two lines exist on branches:
   - **E.S1**, the reader thread's event-code reader (PR 46, `origin/claude/project-thread-6ycc2d`; reader 2e123eeb).
   - **`label_margin_v1`**, the POSED-READER RULE (design `posed-reader-rule-DESIGN-1207.md`; PR 57, merged into PR 23,
     `origin/claude/project-thread-sc86l2`, commit 26540991f): error-gated label teaching with a margin floor
     m_r = D1(reader) = lr x |phi|^2 (0.2112487 on today's posed reader). Landed dormant in `engine/brain.py`: a
     live-home bind is refused (`READER_RULE_DORMANT`, commit 1138607ce).
2. **The growth form** (how capacity is added when the certificate says CAPACITY). Three forms answer one finding
   (capacity on shared lines; engine design d2.8 row P9e):
   - **GF-W**, the reader widened by joined units (T131 growth row, `T131-GROWTH-ROW-PREDATA-DRAFT-1206.md`:
     `widen(k)` appends zero-weight lines fed by units joined on the T117a join path);
   - **GF-R**, grown units inside the readout (G3 one-grower, PR 23; `g3-growth-loop.md` 2.6);
   - **GF-C**, G10 rung C, composition ("pick the neuron sets that help, grow more if the existing neurons cannot
     solve it"), recorded in the plan as "blocked on routing".

The reader is decided first, because Z14 (G3 thread, 2026-12-05, reviewers C and D): the eligibility screen "must be
RERUN under whichever reader is adopted before any grown-arm contrast is read, or growth may be credited for the
reader's gain".

## 1. Stage 1: the reader

### 1.1 Arms

| arm | reader | pin |
|---|---|---|
| S1-E | E.S1 as built, or the one fix part A names (whichever T131 part B's dated candidate line fixes) | reader 2e123eeb, or the fix's own pin |
| S1-M | `label_margin_v1` on the same fixture, m_r recomputed by its own formula at each rung's n_in | **OWED**: a runner adaptor and pin (section 6) |

Both arms see identical inputs (P2 honesty guard): same seed, same fixture items, same pool features per rung.

### 1.2 What stage 1 reads

The T131 part B cell, unchanged (`T131-TAIL-ROW-PREREG-DRAFT-1206.md` r1, FROZEN 2026-12-06, confirmed by C and D at
d582f498): plain cell plus conflict twin, task A for 60 epochs, then task B for 60 epochs (B5 and B25 reported). Per
seed: the plain B60 drop on A's taught items. Judged rungs 256, 2,048 and 16,384; 65,536 report-only on the block's
first 120 seeds.

**S1-M is judged on every cell part B judges at its read, as amended, under the same B-learned definition.** Once a
fix is pinned, part B gains the lopsided-B judged cell (share 0.75), the three-task cell, the T4 re-cut gate (PD-P1),
and B learned read as balanced accuracy (PR 46, `T131-TAIL-FIX-DESIGN-DRAFT-1206.md` lines 67-68 and 156). Whatever
cell list part B carries at its read, S1-M is read on all of it; no cell is judged for one arm only.

Seeds: **block 49568-49967** (400 seeds, SEEDS.md line 110, held by C and D's choice of 2026-12-06 12:09Z) is part B's.
This draft asks, as its recommendation, that S1-M run on the same seed numbers, so the two readers are paired seed by
seed. That needs a dated amendment to part B by its owners (C and D). If they refuse, S1-M owes its own fresh block of
400 from the board, and the comparison is unpaired. Either way, **seeds OWED; no claim**. No part B seed is shown to
any dev read (part B's own rule).

**Independence of the two arms (J7, red P9-R10).** The S1-M pin, its runner adaptor and its `teach_cap` line are
frozen before part B's candidate line and before any part B seed runs. Neither arm's rows are opened until both are
complete. The amendment adds S1-M as a separate section: it changes none of part B's bars, cells or claims, and the
E.S1 read never waits on S1-M.

### 1.3 Bars (all reused, none new)

Per rung, per arm, each from its frozen source:

- **Tail bar (part B).** The one-sided 95% upper bound (exact binomial, Clopper-Pearson) of the share of tail seeds
  (drop > 0.10) is at most 0.05; with n = 400 a rung passes with at most 12 tail seeds.
- **B learned (ladder rule, carried by part B "unchanged per rung").** A cell counts only if the reader's B accuracy in
  it is at least 0.90, read as part B reads it at its read (balanced accuracy once a fix is pinned; section 1.2), the
  same definition for both arms.
- **Teeth (ladder rule, carried).** The reader's mean twin drop at B60 is at least 0.30 and its one-sided 95% lower
  bound is above 0.05; otherwise the rung reads NOT READ, never a pass.
- **Mean bar (ladder, `docs/handoff/readout-encoding/T131-LADDER-RESULT-1206.md` on PR 46).** One-sided 95% upper
  bound of the mean plain drop at most 0.05. Part B's record line (reviewer D): "live adoption needs both bars". E.S1
  as built has it at all three rungs (244 seeds). S1-M has no ladder read; this draft reads the mean bar for S1-M on
  the stage 1 block (judgment call J2, section 8). If S1-E is a fix, its mean bar is read on the stage 1 block like
  S1-M's. The lengths read (B60, or B5/B25/B60) are named at freeze, and are the same for both arms.
- **Claim binding.** As in the ladder: the largest rung with every rung below it passed.
- **VOID.** More than 5% of seeds crash; a second cut-off of a seed is a crash. One read.

Reported beside, never judged: largest single drop, counts above 0.20 and 0.25, items lost, seeds with lost > 0, and
(Z14's cells) the posed-path solves of i.S0C1 and c1d under each reader.

### 1.4 What each stage 1 outcome means

| outcome | reading |
|---|---|
| One arm binds at a higher rung than the other (all four bars at each rung up to it) | That reader is ADOPTED at its binding rung. The record discloses that the family-wise false-positive rate of this pick (whichever reader passes) is at most 0.10, not 0.05 (J2). The other leaves every path that binds a reader; its retirement follows P2 (unique capability ported first). The claim wording is part B's only: "at most about 1 in 20 seeds loses more than a tenth of its taught items", never "never forgets". |
| Both bind at the same rung (including both at 16,384) | TIE. The incumbent stays (J1: `label_margin_v1`). A MERGE (P2 route 2) may be proposed only by its own pre-data amendment. |
| Neither passes at 256 | NO READER ADOPTED. Stage 2 does not run. This is a fail on the bar, not a null on a mechanism: nothing is deleted, the dormant refusal stays, and the row waits for a part A fix (part B's record line expects E.S1 as built to fail). |
| VOID | No reading; the seeds are spent; a new block is owed by a dated line. |

An adopted reader licenses no live use by itself. Its live bind needs the plan's first-live-use preconditions, the
reader band and bind marker items, and Luan's standing rule (one at a time, both reviewers).

## 2. Stage 2: the growth form, under the adopted reader

### 2.1 Preconditions (before any stage 2 seed)

1. Stage 1 has ADOPTED a reader (section 1.4 row 1 or 2). Every stage 2 arm runs that reader at one pin.
2. **Eligibility screen rerun under the adopted reader (Z14).** The G3 screen (c1d, i.S0C1, and any other candidate
   problem) is rerun with the adopted reader and no growth, at the stage-2 reader pin (P9-R3). A problem the adopted
   reader solves without growth is INELIGIBLE and leaves stage 2's judged set.
3. The decision-2 trial-on-copy guard is wired, not dormant, and passes its planted-loss control (red P9-R5).
4. The G11 cost leg runs for every arm (owner decision on presized ties: "A cost leg (G11) is required before any tie
   is read").

### 2.2 Arms (matched unit budget)

| arm | what grows | source |
|---|---|---|
| INCUMBENT | nothing (adopted reader, no growth); must stay unsolved on every judged problem | G3 2.6 |
| GF-W | reader widened by joined units: k lines per joined unit, zero-padded (feed-column law) | T131 growth row s1, s4 |
| GF-R | grown units inside the readout, certificate-gated loop | G3 2.6, one-grower |
| GF-C | rung C composition: existing neuron sets picked first, growth only if they cannot solve | G10 rung C |
| PRESIZED SELECTED | fresh presized networks on the growth arm's size grid, same candidate source as the targeted form, equal candidate evaluations and candidate-training epochs, chosen all at once | G3 2.8 "PRESIZED SELECTED" (`g3-growth-loop.md` line 333 on) |
| PRESIZED FROZEN | a presized twin of the matched final size, never selected; reported beside, not a primary contrast | G3 "PRESIZED FROZEN" |
| RANDOM | random-unit growth to the matched final size | G3 "RANDOM GROWTH" |
| SHAM | identical bookkeeping (units appended, placed, labelled, ledgered), output synapses held at zero; must match the INCUMBENT | G3 "SHAM EXPANSION" |

**Unit budget.** The G2 Problem record owns the values (G3 2.6: "G3 owns the MECHANISM, G2's Problem record owns the
VALUES"). Every arm uses the same per-problem budget from that record; PRESIZED and RANDOM are evaluated on the growth
arm's size grid with G3's exposure matching (G3 section on the restricted score). For GF-C, units picked from the
existing population count against the budget the same as grown ones (J5). **Exposure matching for picked units is
OWED**: G3's rule replays the targeted arm's recorded teaching sequence into presized networks, but a picked existing
unit carries teaching it received before the arm started; how that prior exposure is counted (or matched in
PRESIZED SELECTED and RANDOM) is set by a dated line before GF-C is buildable, or GF-C is NOT RUN.

### 2.3 What stage 2 reads

- **Solve (primary).** G3's restricted solve/failure score R(arm, seed): the unit count at the first stable-10 solve
  that also reads `solved` on the future read, learning OFF; a failure scores G3's failure penalty. Paired contrasts per
  growth form F: D_pre(F) = R(PRESIZED SELECTED) - R(F) (G3's D_sel, `g3-growth-loop.md` line 333) and
  D_rand(F) = R(RANDOM) - R(F). SHAM is read against the INCUMBENT as G3 reads it (bookkeeping alone buys nothing); a
  SHAM that differs from the INCUMBENT VOIDs that form's contrasts. PRESIZED FROZEN is reported beside.
- **Retention (decision 2).** Every growth action and every re-teach is tried on a copy at sleep; if a saved answer
  outside the change's declared scope reads wrong, the change is refused and journaled. Reported per arm: refusals,
  their cost (option (c) of decision 2, owed measurement), and any saved-answer loss that escapes the guard.
- **Cost (G11).** `instruments/g11_cost.py` at each arm's final size: per-added-unit slope, intercept, log-log exponent,
  and its findings (SUPERLINEAR, DENSE, RESTORE_REFUSED, UNCONSTRUCTED). The instrument decides nothing.

### 2.4 Bars

- **A form is CREDITED** on a problem when both contrasts pass G3's PASS rule: paired one-sided t above the critical
  value at alpha .05 for the seed count reached (G3 used 1.895 at 8 seeds; the value follows n, OWED with n) AND mean
  D at least G3's size-grid floor (L4), with G3's wording limit: "fewer neurons" only when both arms solve on at least
  6 of 8 seeds (scaled as G3 scales it), otherwise a solve-rate difference.
- **Retention.** Any saved-answer loss that escapes the trial on a copy is a HARM reading for that arm (see 2.5).
- **Between credited forms.** Paired contrast of R on the same seeds, same rule as above. Multiplicity: Holm across
  all stage 2 primary contrasts, the count fixed when the buildable arm list is frozen (J4). That count includes every
  between-form pair of the buildable forms (for three forms: 2 per form against controls plus 3 between-form pairs),
  whether or not a pair is later read; a pair not read keeps its place in the count.

### 2.5 What each stage 2 outcome means

| outcome | reading |
|---|---|
| Exactly one form CREDITED, no escaped loss | That form is ADOPTED at the measured size. The others leave the live path; each keeps its code as a dev arm with a NULL-RECORD (P4d: owner-drawn parts are never deleted on a null; P8 amendment item 4). |
| Several CREDITED, one beats each other on R | That form is ADOPTED; the rest as above. |
| Several CREDITED, none beats the others | TIE: the incumbent form stays (J3: GF-R). A MERGE needs its own pre-data amendment. |
| PRESIZED ties a form | Owner decision, fixed pre-data: growth is not credited at that size; the presized twin is the incumbent at that size; the form stays a dev arm; one 10x retest on the unit axis is owed. Retiring growth outright stays the owner's. |
| No form credited | No growth form adopted at this size. Each gets a NULL-RECORD naming its scale (units, ticks, seeds, mde); deletion waits for one 10x retest and never applies to an owner-drawn part. |
| A contrast with mde above the claimed effect | INCONCLUSIVE (P8 item 4), not a null. |
| An escaped saved-answer loss | Measured HARM for that arm; it is not adopted and the reading goes to C and D and the owner. This draft deletes nothing. |
| The rerun screen (2.1 item 2) leaves no eligible problem | Stage 2 NOT READ; no form retired. |
| An arm not buildable at freeze | NOT RUN. P2 needs a measurement, so an unrun form is not retired by this A/B; any adoption among run arms carries "provisional: P2 debt open for <form>". |

The cost leg decides nothing alone. If the stage 2 winner carries a G11 finding (SUPERLINEAR or DENSE) that the
incumbent does not, adoption is held for C and D and the owner (J6).

## 3. Reds (each owes its check before the first seed of its stage)

- **P9-R1, reader gain credited to growth (Z14).** A stage 2 contrast read on a problem the INCUMBENT (adopted reader, no
  growth) solves, or before the eligibility screen is rerun under the adopted reader, is VOID. Planted check: a
  constructed problem the reader alone solves must be refused from the judged set.
- **P9-R2, both reader lines live.** No live home, posed actor or brain binds both E.S1 and `label_margin_v1`. The
  static scan names its symbols: (a) every construction of `EventCodeLearner` under `src/snn_data_lake/engine/`
  (today none: E.S1 has no bind site under `engine/`), and (b) every live-home `reader_teach` value on the posed path.
  The posed path has four (`readout/posed_problem.py` lines 1388-1400 on PR 23): `label_1a`, `label_1a_margin`,
  `label_margin_v1` (dormant, `READER_RULE_DORMANT`) and `pa1_band_v1` (dormant, `PA1_RULE_LIVE` refusal in
  `engine/brain.py`). P2 status, to be stated at freeze: `label_margin_v1` is S1-M; `label_1a` and `label_1a_margin`
  are its predecessor steps (the rule is the margin step with the reader-fixed floor) and `pa1_band_v1` is a separate
  dormant teach; none of the three is an arm here, and each is listed in the stage 1 record as not adopted by this
  A/B (its own P2 debt stays open). After stage 1, the losing line's live bind is refused in code, with a planted red:
  a live bind of the losing line must be refused.
- **P9-R3, reader pin drift.** Every stage 2 arm runs the adopted reader at one pin; a pin mismatch VOIDs the stage.
- **P9-R4, budget mismatch.** PRESIZED and RANDOM final unit counts and exposure differ from the growth arm's grid or
  recorded teaching sequence: VOID (G3's exposure matching).
- **P9-R5, guard dormant.** A planted out-of-scope loss on the copy must be refused and journaled; if not, stage 2
  does not start.
- **P9-R6, seed exposure.** A stage 1 seed read by any dev read before the block: VOID (part B's rule).
- **P9-R7, install counted as growth.** A SOLVED-INSTALLED answer (row P13d) counted in any arm's solve: red (owner
  decision: kept out of every growth and learning count). This red depends on the P13d label, which is not built;
  until it is, R7 has no reachable check and stage 2 does not start.
- **P9-R8, stage order.** Any stage 2 seed claimed before stage 1's reading is signed: VOID.
- **P9-R9, cost leg missing.** A tie read without a G11 record for every tied arm: red.
- **P9-R10, arm independence (J7).** An S1-M pin, adaptor or `teach_cap` line dated after part B's candidate line or
  after any part B seed runs; either arm's rows opened before both are complete; or the S1-M section changing any of
  part B's bars, cells or claims, or delaying the E.S1 read: red, and S1-M's read is VOID.
- **P9-R11, teach cap cuts the cell.** `POSED_TEACH_CAP` cutting A60 or B60 for S1-M on any seed: red, and S1-M's read
  is VOID unless the cap was set by a dated line before freeze.

## 4. Sample size (P1)

**Stage 1 (fixed count, P1 amendment item 3).** No measured SD applies: the quantity is a count of tail seeds.
Reused from part B's frozen section 3: design effect = a true tail share of 0.02 against the 0.05 margin, one-sided
alpha .05, exact binomial; **target n = 400** per reader (one block reused across judged rungs), per-rung power 0.938,
joint power 0.826 over the 3 judged rungs. Looks: one (a single read at the end). Spending: none (one look, the whole
alpha at it). Futility: none (one look). Cap: 400, no seed added. Two readers are each judged on their own bar; the
adoption rule is a comparison of binding rungs, not a test between arms, so no multiplicity correction is added (J2).
Picking whichever reader passes does inflate the chance that some reader is adopted on a false pass: up to about
2 alpha. This draft chooses disclosure over a per-reader alpha split, because a split (alpha .025 each) needs a new
tail count at n = 400 and new power numbers, which this draft does not invent: the stage 1 claim states its
family-wise error as at most 0.10.

**Stage 2 (sequential).**
- **Measured SD: OWED.** Set by a pre-registered dev pilot on spent seeds: the paired SD of D_pre and D_rand per form
  under the adopted reader, on the problems that pass the rerun screen.
- **Effect: G3's size-grid floor (L4)**, the smallest mean D a PASS accepts. Reused, not new.
- **Target: OWED**, the fixed-sample n at power .8, one-sided .05 after Holm across the frozen contrast count, from the
  pilot's SD.
- **Looks: OWED** (seed blocks named at freeze); **spending:** Lan-DeMets O'Brien-Fleming (the P1 amendment's named
  example); **futility:** non-binding, taken only at a look whose mde is at or below the effect; **cap:** target times
  the design's inflation factor, **OWED** from the simulation the P1 honesty guard requires (planted null keeps the
  false-positive rate; planted effect crosses with power .8).
- **Seeds OWED. No claim.**

## 5. Dependencies

- **T131 part B** read (held; if no fix is pinned by 2026-12-31 it runs on E.S1 as built with block 49568-49967).
- **G9 depends on this row.** The G9 lifting amendment (branch g9-local, `LIFTING-AMENDMENT-1214.md` section 1) lifts
  RC R1.21 on this row's stage 1 adoption line (a dated line adopting one reader by name and commit), so that line
  must name the reader and its commit.
- **P5b** breadth row and a second fixture (G3 thread): "Still owed before any live use".
- **Z14** screen rerun, after stage 1.
- **Decision 2** guard built and wired; `read_held` (what "saved answer" means) defined; the retention read over every
  solved actor (gap ii).
- **Join path** live in dev for GF-W: joins are held (`JOIN_GROWTH_LIMIT`), the NOCOIN contrast is unread (PR 31).
- **G10 routing** for GF-C (rung C "blocked on routing").
- **G11** pre-registration (`evidence/g11-cost/PREREG-G11-DRAFT.md`, parked) for the cost leg's wording.

## 6. Not buildable now

- S1-M on the T131 fixture: no runner mode runs `label_margin_v1` on the ladder cell; its `teach_cap`
  (`POSED_TEACH_CAP`) must be shown not to cut A60 or B60, or be set by a dated line (red P9-R11).
- E.S1's carrier: `state_dict` refuses (T131 growth row s4), so E.S1 cannot be saved in the lake yet.
- GF-W under `label_margin_v1`: `widen(k)` exists only on `EventCodeLearner`; the posed reader needs its own zero-pad
  widen with the growth row's s4 reds.
- GF-C: routing not built.
- The decision-2 trial-on-copy guard: "Nothing here is built, run or pre-registered" (plan, decision 2).
- G11 on a widened reader or a composed set: `g11_cost.py` constructs a reservoir and a `SpikingInteractionLearner`;
  per-form adaptors are owed.

## 7. Who signs

Stage 1: reviewers C and D (owners of part B). Stage 2: the G3 thread's reviewers for the solve contrasts, C and D for
the reader pin, the G10 owner for GF-C. Freeze needs each named owner's confirmation by a dated line.

## 8. Judgment calls in this draft (open to the reviewers before freeze)

- **J1. Stage 1 incumbent = `label_margin_v1`.** Reason: it is landed (dormant) on the posed path in `brain.py` with
  a carrier through the posed journal; E.S1 has no carrier. Reviewers may reverse it.
- **J2. S1-M's mean bar read on the stage 1 block** (n = 400 is at least the ladder's 244) instead of a separate ladder
  block, and S1-E's too if it is a fix; and no alpha split in stage 1: the family-wise error of picking whichever reader
  passes (at most 0.10) is disclosed in the claim instead (section 4).
- **J3. Stage 2 incumbent form = GF-R**, the most-built form (filtered births signed PASS, rows P4/P5a).
- **J4. Holm** across stage 2 primary contrasts, the count fixed at freeze including every between-form pair.
- **J5. GF-C counts picked existing units against the same budget** as grown ones.
- **J6. A G11 finding the incumbent lacks holds adoption** for the reviewers and owner, rather than deciding it.
- **J7. Paired stage 1 seeds** (same block for both readers) is a recommendation needing C and D's amendment. Its
  independence terms are in section 1.2 and red P9-R10.
- **J8. Stage 2 control arms follow G3 2.8.** D_pre uses PRESIZED SELECTED (G3's D_sel); SHAM is restored (d0 dropped
  it without a reason); PRESIZED FROZEN is reported beside. No swap from G3 is made.
- **New numbers:** none. Every number above is quoted from part B, the ladder, G3 2.6 or the posed-reader design, or is
  OWED with the read that sets it.

## 9. Review response (d1, 2026-12-14)

Lenses A and B: CONFIRM WITH FOLDS. All folds taken; none declined.

- A1 (high): S1-M judged on every cell part B judges at its read, same B-learned definition (1.2, 1.3).
- A2 (high): a fix's mean bar read on the stage 1 block; lengths named and equal for both arms (1.3).
- A3 (high): disclosure chosen over an alpha split, because a split needs a new tail count and power numbers;
  family-wise error at most 0.10 stated in the claim (1.4, 4, J2).
- A4 (low): rerun screen with no eligible problem: Stage 2 NOT READ; no form retired (2.5).
- A5 (low): mean bar cites `T131-LADDER-RESULT-1206.md` (1.3).
- A6: Holm count fixed at freeze includes every between-form pair (2.4, J4).
- B1 (high): D_pre = R(PRESIZED SELECTED) - R(F), as G3's D_sel; SHAM restored; recorded as J8 (2.2, 2.3).
- B2 (high): independence text added (1.2) and red P9-R10.
- B3 (high): P9-R2 names scanned symbols and the four posed `reader_teach` values with P2 status; losing line's live
  bind refused in code with a planted red after stage 1.
- B4 (low): `POSED_TEACH_CAP` cutting A60/B60 is red P9-R11.
- B5 (low): GF-C exposure matching for picked units marked OWED (2.2).
- B6 (low): Z14 screen runs at the stage-2 reader pin (2.1 item 2).
- B7 (low): P9-R7 depends on the unbuilt P13d label (3).
- G9 dependency line added (5).
