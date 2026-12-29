# G9 re-cut: item 4 values for the E-RET arms, dated 2026-12-17, r8 (DRAFT, pre-data; UNCERTIFIED)

**Status.** Pre-data. No seed is claimed, read or spent. Proposed by the arms build thread for reviewers C and D.
r0 (18667807a) drew C: CHALLENGE (epochs, t_post_g, A7 cap, return weight) and D: CONFIRM WITH FOLDS; r1 folds all
of them (section "Review" below) and goes back to C and D. Nothing here is ruled until both confirm. It fills the
values `instruments/g9_arms.py` takes from the pre-registration (`g9-campaign-prereg-DRAFT.md` section 6 item 4,
R1.11) for the arms built so far (A0, A7, A10, A10T). Unbuilt arms get no values here.

**Feasibility read (not a result).** On fixture seed 9900 (`growth_campaign.RED_SEEDS`), A0 posed with
`unit_arm="COL"` ran end to end on ii.twin and on c1d (pose, loop to pause, 10 sleep ticks, no fault) at a fixture
schedule (1 epoch per attempt). Only that it ran is recorded; no score was read or kept. It does not vouch for the
cost at the registered epochs (V3).

## V1. Problems, order and splits

- **Usable today.** The canonical adapter accepts ii.xor, ii.twin and c1d (`growth_loop.CANONICAL_PROBLEMS`).
  ii.xor is C16-REFUSED (unread in G3): not used. That leaves **c1d and ii.twin**. i.S0C1 (R1.22's candidate) is
  not canonical, so it cannot be posed on the real loop; admitting it is G3's row.
- **Order (proposed): (c1d, ii.twin).** E-RET's headline is the first problem, and the headline is held-out only
  where real held-out items exist (c1d; lifting amendment section 5). c1d reads `future` (held-out); ii.twin reads
  recall.
- **ii.twin is E-RET recall only.** It has no TEST split apart from its taught and validation items, so it is
  outside E1, G-a and R1.11's seed-SOLVED definition. c1d's splits are G2's 8/2/3/3 (`delayed_cue.SPLIT_SIZES`):
  teach, validation (the loop's stop), `future` (E1's TEST and E-RET's held-out read, each once, neither teaching),
  `future_d` (G6(d)).
- **Blocked on BETA.** With diagnosis off growth always precedes the first attempt, so any c1d solve has positive
  spend, and posing ii.twin after it refuses `BETA_UNSET`. A two-problem row runs only when c1d does not solve.
  Under current code a two-problem E-RET row cannot be both run and counted until G3's dated beta amendment.
- **R1.22 (unchanged).** Both are one-turn problems: no reservoir-crediting leg reads on them.

## V2. `sleep_ticks` (S_sleep), the sleep after each problem

- Named `sleep_ticks` here, never "S" (S is the seed count, PLAN row G9 and RC section 4.2).
- **Proposed: 10**, every arm, entered from wake, then one wake tick (one more settling wake tick if the brain is
  asleep at entry), so a problem's sleep is 11 or 12 brain ticks. 10 is the G10 carried-lake driver's default
  (`engine_generation.CarriedLakeEngine`), so G9 and G10 sleep in one unit. Losing position: 1 tick. 10x = 100 is
  runnable (P8 axis).
- **A10 vs A0 on posed answers is a structural null today**, and is registered as such (R1.17-style): with joins
  off and `consolidate_posed` dormant, a sleep cannot move a posed learner. The arms now check it, not assume it:
  every `arm.sleep` compares each posed reader's `state_mark` before and after and refuses `G9_SLEEP_MOVED_POSED`.
  So A10's contrast is **NOT READ on posed E1/E-RET**; it reads the percept side only (the percept grower's
  sleep growth, the chat learner and rewirer under `_r2_sleep_learning`, the attractor prune).

## V3. Budget B

R1.11: B per problem = max of (a) three fresh pause budgets converted once and statically, and (b) twice the engine
arm's largest ticks-to-solve and exchanges over a DEV block.

- **Epochs per attempt: 400**, G3's frozen attempt length (`growth_campaign.EPOCHS`, D-G2-7; `GrowthLoop`'s
  default). r0's 1 was a fixture value. The arms refuse a pose that names no `epochs` (`G9_EPOCHS_UNREGISTERED`).
- **(a) at A0 (COL, k = 8, batch 9, diagnosis off).** A budget of 52 admits batches at spend 0, 9, 18, 27, 36 (the
  next, 45 + 9 > 52, pauses): **at most 5 attempts per budget**. The arm draws the next budget by
  `Ledger.new_teaching` before re-running (built 2026-12-17; a re-run on a spent budget would add a no-growth retry
  instead), up to k_max = 3: **at most 15 attempts x 400 epochs = 6,000 epochs**. Teaching episodes per epoch are
  fixed by `SPLIT_SIZES` (c1d 32, ii.twin 4), so B(a) = **192,000 exchanges (c1d), 24,000 (ii.twin)**, plus the
  problem's 11-12 sleep ticks (teaching never ticks the brain). The teaching schedule is frozen at bind, so the pose
  registers E = 6,000 epochs and cannot extend it later.
- **Upper bounds, counted as they happen.** Under `held=` a refused trial writes no attempt row, two refusals in a
  row end the run with budget left, and a dry source pauses early. Each taught row records per budget its state,
  spend and attempts; exchanges are counted per loop iteration (a discarded trial still taught on the copy).
- **(b) needs a DEV block**, claimed on the seed board inside R1.9 C4's carve (9000-9999), outside every
  range in Review r4's list, never reused as pilot or campaign seeds; 8 seeds proposed.
  `run_row` admits it only by a dated SEEDS line. B = max((a), (b)) is fixed after it, before any pilot.
  Dated line, 2026-12-24: the carve is now 672000-735999 for G9, and this block takes its own eight seeds there
  (section 2 of `g9-seed-block-PROPOSAL-1224.md`).
- **Cost.** At 400 epochs a c1d A0 row is about 192,000 exchanges, far above the feasibility read; the dev block
  measures it before the pilot is sized.

## V4. Per-arm pose settings

Common to every built arm:
- `diagnosis=False` (gate 10), `epochs=400`, `k=8` (`column_batch.K_PRIMARY`).
- Factory: `population_origin="born"`, `arm="RSTDP_BRAIN"`, `w_feed` 256 empty columns (born 256, joins off),
  **`t_post_g=13.0`** (G3's `growth_campaign.T_POST_G`; r0's 15.0 was a fixture value), `source_signs` all +1, no
  attachments.
- Projections: one entry per lifetime ordinal, `feed` by `join_law_ordinal.v1` (r4,
  2026-12-23; r1-r3's 256 zeros are withdrawn, see Review r4), `return` one row per label, sign +1,
  delay 0, **weight 0.2 registered as a G9 author value from a test fixture** (no src constant, no G5
  registration). Known risk: at 0.2 the warm carried bound starved unscoped shared admissions
  (`g3-unit-source-recut-INTENTS-1207.md`), so under `held=` held-silence refusals are counted per row and read as
  STARVATION, never as retention.
- Admission: `make_admission(site=(0.5/14, 1.5/4), centre_um=(0, 0), density_per_mm2=DENSITY_FIXTURE_PER_MM2,
  seed=<campaign seed>)` (G7's fixture site; fixture density until G4 Part B records one).
- `held=`: the second problem is posed holding the first, with `report=` (required by `pose_arm`) and the held
  entry from the first problem's `learner.as_held()`. This is G3's grow-time trial, not decision 2's sleep trial;
  a claimed pose refuses a held problem with no solve snapshot (an UNSOLVED first problem), so a counted
  two-problem row needs the first solved, which in turn needs BETA (V1).

Per arm:
- **A0: `unit_arm="COL"` at gamma 0.** The posed source makes 8 E + 1 I uncoupled and never calls `coupling`, so
  posed COL is BATCH9: A0 credits the 8E+1I batch size, not column coupling.
- **A7: `unit_arm="SINGLE"`, disclosed, not matched.** A unit-matched cap would need a new stop object for an arm
  that is NOT READ (R1.20). Its claim sentence carries: up to 52 units and 52 attempts per budget against A0's 45
  and 5 (about 10x A0's compute); every single unit is inhibitory (a one-unit draw is its own last unit,
  `growth_loop.grown_source`); G3's T1-size granularity guard (median U_SINGLE >= 80) is not met at one budget.
  Projection table 156 ordinals; schedule 3 x 52 x 400 epochs.
- **A10, A10T:** A0's pose exactly; only the sleep differs.
- **A5 (built 2026-12-17, r2): A0's pose plus `presize` = len(A0's `unit_ids`)** on the same seed and problem:
  A0's kept units at the end of B (born minus `unit_retire`), never `spend_units` (under `held=` they differ). A0
  runs before A5 on every seed. A5 is posed without `held=` (`G9_A5_HELD`) and with diagnosis off. The loop's
  first run admits the N units from the same grown source A0 draws from, by whole batches before any attempt
  (spend rows tagged `presized`), then never grows; every budget gets floor(budget / batch) = 5 attempts, so
  A5's cap is A0's B(a) (15 x 400 epochs), not A0's actual count (which would let A0's outcome set A5's
  compute). **Claim sentence for L2:** "growth interleaved with attempts beats the same units admitted up
  front", not "growth picks better units". Disclosed: budget 1's spend exceeds its budget when N > 52, so
  `budget_unspent` on that budget's pause rows reads negative for A5 only. A partial presize refuses
  `G9_A5_PRESIZE_PARTIAL`, a bad N refuses `G9_PRESIZE_INVALID` before binding, a re-pose must name the same N.

## V5. C-COST (collected 2026-12-17, r2; reading still HELD)

- **Collected on every row.** Each taught row carries `cost` (process CPU seconds, all threads, and wall seconds
  of the pose and all its runs); each fresh read carries `cpu_s` for the read alone (not the learning-off
  digests around it). `process_time` stands in for G11's T142 slope method, which is a scan over constructed
  sizes and carries no A0-vs-A5 signal at equal N; this substitution is registered here, not implied.
- **Metric (proposed, C 2026-12-17).** Per (seed, problem) d = ln(cost.cpu_s[A5] / cost.cpu_s[A0]); the per-seed
  value is the mean of d over problems; A0 and A5 interleaved on one machine. **Direction:** C-COST "favours A0"
  when the two-sided 90% interval for mean d lies wholly above ln(1.10) (A0 credibly more than 10% cheaper; 90%
  matches E-RET and TOST). Per-answer cost (`cpu_s / n`) and per-unit cost (`cpu_s / len(unit_ids)`) are
  descriptive, never the tie decider.
- **Still held.** The lifting amendment's "C-COST cannot be built or read yet" (G11 PARKED, D2.8 P16) now reads
  "collected, not read" until this metric is confirmed; no tie reads before that.

## V6. A5's control: SC-012b equal-count silencing (built 2026-12-21, r3)

- **Reading (C 2026-12-21): cross-arm, k = N.** In the fresh-process E-RET read, after every intact read, each
  problem is read again with ALL its kept units silenced (`unit_ids`, `silenced` on a `read_v 2` read): A0's grown
  units, A5's presized units. N is equal by construction (A5's presize = len(A0's `unit_ids`)). `g9_recut_run.sc012b`
  pairs the A0 and A5 rows of one seed and reports, per problem, `a0_drop` and `a5_drop` (intact minus silenced
  right count). The within-engine reading (pool's born lines) has no built route (the posed read masks reader
  neurons and return rows only); the `resource_receipt` constructed-copy comparator is a different SC-012b form.
- **A REPORTED contrast, gates nothing** (PLAN-FINAL: engine against presized "gates nothing"; the prereg row's
  bar wording yields to it, settled as recommended under the owner's standing rule).
- **Pre-data reading.** A0 drops and A5 does not: the answers depend on growth's units. Both drop: the answers
  need those units however they arrived (a width effect, not a growth effect; read with L2 and the tie rule).
  Neither drops: the units carry no answer (the reservoir or reader does). A5 drops and A0 does not: reported
  as found, no claim.
- **Reds.** Ids outside the actor's segment (`G9_SILENCED_OUTSIDE_SEGMENT`) and a silencer that leaves a unit
  active (`G9_SILENCE_NOT_APPLIED`) refuse before the append; a silenced read on the live home refuses
  (`SILENCED_READ_LIVE`, first live use is Luan's); `silenced` needs `read_v 2`; a silenced answer is never a
  composite part's answer; a refused silenced read is recorded per problem and never voids the headline; the
  pairing refuses wrong arms, seeds, orders, void rows, unequal counts or item counts.

## Suggestions from the 2026-12-21 research round (not adopted; for C+D before freeze)

- A full retention matrix (read every earlier problem after each problem's teach and sleep; backward transfer
  per arm), beside E-RET's single headline. Costs one fresh read per stage.
- A dev rehearsal of `run_row` on G3's planted witness units (C16 cells), so the read path is checked on a
  known-solved actor before any counted seed.

## Still missing (owed before freeze)

- G-R9 (v)'s regression bound, which E-RET's score reads against (PLAN row G9, "the bound (v) names").
- The dev block (V3) and its run; B fixed after it.
- G3's BETA; i.S0C1 admitted as canonical (R1.22).
- What this does not lift: R1.21, R1.22, item 12, item 14a; R1.11's descriptive 4B run of A5 has no route (`new_teaching` caps at k_max = 3).

## Review

r0, 2026-12-17: C CHALLENGE, D CONFIRM WITH FOLDS. Folded in r1: epochs 400 (C1, D3), t_post_g 13.0 (C2), COL at
gamma 0 (C3, D4), order wording + ii.twin recall-only + splits (C4, C9), `sleep_ticks` name, tick count and A10
structural null with the `G9_SLEEP_MOVED_POSED` red (C5; lifting amendment Q4), B(a) via the built re-teach loop,
SPLIT_SIZES, dev block exclusions (C6, D2, D5, D15), A7 disclosed not matched (C7, D13, D14), return weight as an
author value with STARVATION reading (C8), counts as upper bounds (D1), retry rule (D2), held= needs report= and a
solved first problem (D6, D7, D8). Declined: none.

r2, 2026-12-17 (A5 and C-COST built): C CONFIRM WITH FOLDS (claim sentence, N by field + run order, budget
disclosure, diagnosis refused, presized ids on the row, exact-attempt red; C-COST metric + direction), D CONFIRM
WITH FOLDS (partial presize red, presize on the pose row, held= refused, budget rows disclosed, read-only cost
span, `>= 0` on CPU, presize checked before binding, stop rule per attempt). All folded. Declined: none. The
re-pose red (D2) is in code (grower pose row) without its own restart test.

r3, 2026-12-21 (A5's SC-012b control built): C ruled the reading (cross-arm, k = N, reported); D CONFIRM WITH
FOLDS (headline never voided by a silenced read, pairing gaps, read_v 2 only, live-home guard, no composite
answer, real A0-A5 pair test). All folded. Declined: none.

r4, 2026-12-23 (pre-data, NOT yet reviewed; sign-off text in `g9-first-counted-run-SIGNOFF-DRAFT-1223.md`):
- **Feed columns corrected.** r1-r3 misread R1.14, which bars only an awake-tick feed. With zero columns the grown
  units cannot reach the reader, so A0 against A5 was null by construction (fixture check in the sign-off file). The
  law needs `feed_law=` (PR 102), not on main at 8480739d5.
- **One problem, B = B(a)** are proposed there (S3, S4). V1's two-problem order and V3's leg (b) stand until signed.
- **Seed exclusions, completed from the repo** (the board on the PC decides): 9000-9016, 9040-9047, 9060-9070,
  9100-9115, 9200-9215, 9300-9315, 9380-9387, 9400-9439, 9440-9455, 9520-9543, 9599-9767, 9800-9999.

r5, 2026-12-23 (pre-data; D's rulings on r4 folded, C's awaited; text in the sign-off file, S2, S4, S6):
- **Once signed, these replace V3's and V4's lines.** Epochs per attempt 26 (option b), so B = 15 x 26 x 32 = 12,480
  teaches for c1d over all three budgets (`k_max` 3). V4's factory gains `reader_code = "event.v1/raw"`, `reader_teach = "label_margin_v1"`, its `m_r`,
  `teach_cap = 12800` and `reader_band` (`ratchet_v1`). Teaching is by label, not reward.
- Until then V3's 400 epochs stand, but they cannot run with that rule: the cap refuses the second attempt.
- **Return weight 0.2** is the author's choice with no measured basis, frozen before the dev block.

r6, 2026-12-23 (pre-data; reviewer B's finding, text in the sign-off file, sections 1c and S4): every arm attempts once
before any growth, so r5's 15 x 26 becomes **16 attempts x 25 epochs x 32 = 12,800 teaches**, exactly the teach cap. V3's
"at most 15 attempts" becomes 16 and V4's poses gain `attempt_first=True`; A5 gets the same extra attempt. New arm N0 is
A0's pose with zero feed columns and no `feed_law`.

r7, 2026-12-23 (pre-data; the growth rulings on PR 169, cee269208; text in the sign-off file, section 1d; A and B have answered its six questions):
- **Feed, source, restart.** `join_law_ordinal.v3` replaces v1; `growth_fix` source `column.v1` for A0, A5, A10, A10T; restart `start_weights.v1` for A0, A10,
  A10T, none for A5; N0 runs in both forms, with and without it (r8, after B).
- **`t_post_g` 15** replaces 13.0, as in the confirmation. The confirmation runs on a multi-problem port Brain with a
  scope; G9 has one problem, so it boots without the port and poses without a scope, as `g9_recut_run` does today (r8, after B).
- **Return rows:** one per unit, from the label EXPLORE, weight 0.2, in every arm; a delivered return signal voids the row. This replaces V4's one row per
  label, which left signals pending and slowed teaching (fault row of 2026-12-23).
- **Fixed schedule:** all 16 attempts run in every arm; the solved check is recorded and stops nothing. The switch is not built.
- **Problem:** M1 in place of c1d for the need contrast, if the confirmation passes on it (A and B agree). ii.twin and the two-problem order are not
  in the first read. Budget: the first budget only (52 x 3 draws, 135 units); BETA unset; amendment (o) is no precedent.
