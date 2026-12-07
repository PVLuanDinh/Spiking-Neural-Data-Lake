# POSED-READER RULE row: one answer-learning rule for ALL posed problems: DESIGN r0 (draft, 2026-12-07)

Owed row from A+B (relay 2026-12-07 05:20Z, recorded in g10 retention-cone notes): "one posed-reader rule for all
posed problems (label teaching like O3, or an exploration term), plus a retention read and a one-way door for old
journals. O3 stays composite-only until this row lands." Draft only: no build, no seed, no run until A+B confirm.
Branch claude/project-thread-583k9p, cut from PR 23 head d9c99be1. "Build the G3 growth runners" owns PR 23 merges.

## 1. Facts (build d9c99be1)

- F1. Two production reader arms (`PRODUCTION_ARMS`, posed_problem.py:32). RSTDP_BRAIN: `interact(features,
  reward)` with the BrainProducer factor, deposited only on the neuron that answered. RSTDP_D: `interact(features,
  label)` ungated: +1 on the target EVERY teach, -1 on a wrong answer.
- F2. Why-look d3b5a679 (g10-alpha-parts-whylook/READING.md): under RSTDP_BRAIN real taught ii.twin and ii.xor stall
  at 2/4 with a constant answer; label neurons' |w| identical at epochs 50 and 200 (the factor goes quiet once the
  outcome is predicted; the other label is never answered, so never deposited on). RSTDP_D solves twin at epoch 116,
  xor never: the posed code pairs items 1~4 and 2~3 (eligibility rows differ <= 1.5e-5 inside pairs), xor gives
  opposite labels inside each pair. xor is a unit-source problem (another thread), not a rule problem.
- F3. O3 (d7bb5efc) and its margin form (52dbc85e): composite-only marker `reader_teach` = `label_1a` /
  `label_1a_margin` + `m_r`. Gate = the ONE helper `out_arm_d("1a", ...)`; wrong -> the existing label step;
  right but lead < m_r -> the same step (+1 target only); right by m_r -> nothing. Producer never called (red
  R-REWARD-PATH-OFF). Run 50142: PATH SHOWN-HELD 16/16 at m_r(iii) = 0.2029078, last step epoch 17-29.
- F4. The reader's code is `rank_code` (rank_order_coding.py:23), always a PERMUTATION of 0..n_in-1. PSP kernel and
  STDP eligibility kernel are the same exp(-dt/tau) (a_plus 1.0, tau_plus = tau). So for every code,
  |phi|^2 = sum_{k=0}^{n_in-1} psp(t_post - k)^2 is a constant of the reader, and one +1 deposit on code i moves
  any neuron's drive on code j by lr x phi_i . phi_j <= lr x |phi|^2 (Cauchy-Schwarz, equality at j = i).
  Posed reader (n_in 256, t_post 256, tau 8, lr 0.06): |phi|^2 = 3.5208117, so D1 := lr x |phi|^2 = 0.2112487.
  This is the "D1 one deposit" already used by branch K (twin margin 0.5079 vs D1 0.2112) and the bound that
  m_r(iii) = 0.2029 sat just under.
- F5. Each posed problem has its OWN reader (`PosedActor.reader`). Teaching problem B never writes problem A's
  reader weights. What B can move in A's read is shared state only: pool fork, feeds of shared population units
  (port Brain), return rows, grown units' out. The reader rule does not touch any of those.
- F6. Branch K (capacity_certificate.py:910) certifies label-signed arms (CONE_STRUCT_ARMS: RSTDP_D, BYPASS);
  RSTDP_BRAIN is CONE_FREE (producer factor unconstrained), so its certificate cannot resolve.
- F7. Posed teaches are re-executed in journal order on replay; nothing in the posed path draws randomness for the
  reader's step today.

## 2. The rule (choice and reasons)

RULE `label_margin_v1` (recommended): every posed reader learns by ERROR-GATED LABEL TEACHING WITH A MARGIN FLOOR,
i.e. exactly the built `label_1a_margin` step (F3), with the floor fixed by the reader, not by the problem:

    m_r = D1(reader) = lr x sum_{k=0}^{n_in-1} psp(t_post - k) x elig(t_post - k)      (= 0.2112487 today)

- wrong answer -> `interact(features, label)` (+1 target, -1 answer);
- right, lead (target drive minus top other label's, out term excluded) < m_r -> same call (+1 target only);
- right with lead >= m_r -> nothing. The producer is never called. No new step, one helper (P2).

Why this and not an exploration term:
1. Posed teaching always carries the label (`turns[-1][2]`). Reward-on-answer throws it away and, F2, stalls; an
   exploration term only works around a signal the brain already has.
2. Determinism and replay (F7): the label rule draws nothing. An exploration term needs either an RNG (state into
   every snapshot and journal replay; a new failure surface) or a deterministic schedule, which is a second rule.
3. Certifiable (F6): the label rule's deposits have label signs (c_y >= 0, c_k <= 0), so branch K's STRUCT cone
   holds for every marked reader whatever its arm. This is what lets the brain "pick existing neurons first, grow
   only if needed" (Luan, Dec 6 19:18Z): the certificate can say CAPACITY (grow) vs SEPARABLE (select) only on a
   certifiable rule. Under RSTDP_BRAIN every posed certificate stays UNRESOLVED.
4. Retention (sec 4): a problem whose items all clear m_r deposits NOTHING when taught again, so re-teaching a
   solved problem is a no-op on its reader; reward-on-answer keeps depositing on right answers.
5. Evidence: twin solved under label teaching (F2), composites PATH SHOWN-HELD (F3); nothing comparable exists for
   any exploration variant.

Why the floor is D1: it is the largest change ONE thin step (the only step left once every answer is right) can
make to any item's margin, for EVERY problem (F4), so it is problem-independent and needs no probe on spent seeds
(m_r(iii) needed one). D1 >= m_r(iii) for every problem.

COST, said plainly: posed readers no longer learn under the brain's reward rule. Every result under this rule says
"WITH error-gated label teaching (margin floor D1)", never "under the brain's reward rule". RSTDP_BRAIN stays a
reader arm for instruments and controls (G5 arm comparisons), not as the posed learning rule.

Not claimed by the rule: it cannot make a non-separable code separable (xor, F2). Under the rule, a problem that
is CAPACITY in branch K's cone needs a unit (grow); the rule only guarantees learning where the code is separable
by a margin. The run says so (sec 5, xor arm).

## 3. Journal and replay compatibility (one-way door)

- Marker: factory `"reader_teach": "label_margin_v1"` with `"m_r"`, on ANY posed factory (composite or not). Bind
  validation refuses unless `m_r` == D1 of the reader as constructed (same formula, exact float), so a later change
  of lr/tau/t_post cannot silently change an old row's floor.
- Old builds refuse new rows: d9c99be1 and earlier refuse `reader_teach` on a non-composite factory ("composite
  factory only") and refuse the value `label_margin_v1` on a composite (unknown value). Builds before d7bb5efc
  refuse the key outright ("factory fields"). Red R-DOOR-OLD-REFUSES runs the d9c99be1 bind validator on a new row.
- New build replays old rows as written: an unmarked bind replays under its arm (F1); `label_1a` / `label_1a_margin`
  replay as built. No reader is migrated or rewritten (red R-OLD-JOURNAL-REPLAY: a journal written by d9c99be1
  boots to byte-equal reader weights and held_out.v1 records on the new build).
- New binds (write time, not row validation): a bind written on a LIVE home must carry `label_margin_v1`;
  unmarked, `label_1a` and `label_1a_margin` binds are refused on a live home (`assert_not_live_home` precedent, as
  "plain" is today). Off a live home (fixtures, instruments, controls) every form stays allowed. Composite binds
  move to `label_margin_v1` too; `label_1a*` become replay-only on live homes.
- Learner replay: `SpikingInteractionLearner.replay` re-drives recorded feedback UNGATED. The posed path does not
  call it today; a marked reader refuses it (red R-NO-UNGATED-REPLAY), until R2/T103 rules otherwise.
- No live brain change: the live brain holds no posed problem bound under this rule; nothing here restarts or
  migrates it (that stays Luan's ask).

## 4. Retention of already-solved problems (P4b, held_out.v1)

- What the rule can and cannot move (F5): it writes only the acting reader. So under this rule a solved problem's
  reader is moved only by its own teaching, and that is a no-op once its floors clear. Shared state (pool, shared
  units, return rows, out) is moved by OTHER rows; the read below checks the whole held output, not the reader.
- Retention read (reuses tests/alpha_retention_port.py shape and `held_out_check`, 85ad7b89):
  - RR1 own: after floors clear, N = 40 more epochs of own teaching; held_out.v1 record byte-equal (deterministic by
    construction under the gate; labelled so, earns nothing alone).
  - RR2 others: on one Brain, P1 = ii.twin taught under the rule to floors, record h1 = held_output_record(P1).
    Then teach, 40 epochs each: P2 = ii.xor (never solves, so its reader deposits every epoch: worst-case stressor)
    and P3 = c1d. After each, held_out_check(P1, h1). Twice: a plain Brain and a multi_problem_port Brain (one
    shared population).
  - Verdicts: HELD everywhere = "solved problems held under others' teaching (this fixture)". Any MOVED = LOSS,
    P8 finding, no retune; the row does not land on live homes until a loss is explained. UNREAD (platform key
    changed) = no claim.
- RR3 rule switch: binding new problems under the rule never changes an old-rule problem's held_out.v1 record
  (same Brain, one old-rule problem bound first, then a new-rule problem taught 40 epochs).

## 5. Learnability pre-data test on fixtures (intents in their own commit after A+B confirm this design)

Fixtures: the why-look's constructed parts (2 units, w_in 0.1 x 52, theta 0.5, window 12, feed 0.0) and the
reader-margin run's composite fixture. 8 FRESH seeds, claimed after the intents are confirmed (board line through
the coordinator). Cap 200 epochs for parts, 40 for the composite (as in 50142). Read once, no retune, no extension.

| arm | problem | arms read | prediction (pre-data) |
|---|---|---|---|
| L1 | ii.twin | marked, reader arm RSTDP_BRAIN and RSTDP_D | SOLVED-HELD both (all right, every lead >= D1) by 200; same weights for both arms (the producer is never called) |
| L2 | ii.xor | marked, both arms | NOT SOLVED at 200 (code not separable); weights stay bounded (perceptron cycling); branch K read beside: CAPACITY or UNRESOLVED, never SEPARABLE |
| L3 | composite AND (50142 fixture) | marked, m_r = D1 | PATH SHOWN-HELD 16/16 at 40 (50142 cleared 0.2029 by epoch 29; D1 is 4% higher, risk named) |
| C1 | ii.twin, ii.xor | UNMARKED RSTDP_BRAIN | 2/4 constant answer, byte-equal to why-look rows (old path unchanged) |

Tiers per run: SOLVED-HELD (right x4, every lead >= D1, and right after 40 more epochs) / SOLVED-THIN / NOT SOLVED.
Beside: first all-right epoch, first floors-cleared epoch, label steps per epoch, min lead per item, label neurons'
|w| per epoch. Then the retention read (sec 4) on the same seeds.

## 6. Reds (intent list; own commit before code)

- R-RULE-EQ-MARGIN: on a marked reader the step equals the built `label_1a_margin` step with m_r = D1 (golden grid).
- R-D1-EXACT: D1 from the formula equals the measured drive change of one +1 deposit on code i read on code i
  (|d| <= 1e-12), and is >= the change on any other code (random permutations).
- R-M_R-BOUND: bind refuses `m_r` != D1(reader); `m_r` only with `label_margin_v1`.
- R-ANY-PROBLEM: the marker binds on a non-composite factory and on a composite factory; both arms.
- R-REWARD-PATH-OFF (extended): producer never called and `interact` never gets a float on a marked teach.
- R-DOOR-OLD-REFUSES, R-OLD-JOURNAL-REPLAY, R-LIVE-HOME-MARKED, R-NO-UNGATED-REPLAY (sec 3).
- R-CONE-STRUCT: branch K reads a marked reader with the STRUCT cone whatever its arm.
- R-ONE-HELPER: static: the gate is the one `out_arm_d("1a", ...)` call site; `label_1a*` code paths unchanged.

## 7. Scale line

Per teach: one extra drive read over the labels (L x n_in multiply-adds) for the lead, the same size as the
`respond` already done; no new state per reader; D1 computed once at bind in O(n_in). Readers are per problem and
n_in is fixed (256), so cost grows with problems x teaches, not with total neuron count. At millions of neurons the
rule adds nothing per neuron. The retention read's cost is one held_out.v1 record per solved problem per check
(already priced in 85ad7b89's scale line).

## 8. Open questions for A+B

- Q1. Rule: `label_margin_v1` (recommended) vs an exploration term on RSTDP_BRAIN (reasons in sec 2).
- Q2. Floor: m_r = D1 (recommended: one thin step, problem-independent) vs 2 x D1 (also covers a full wrong-answer
  step, +1 and -1, which can move another item's margin by up to 2 x D1) vs per-problem m_r(iii).
- Q3. Thin step: +1 on the target only, as built (recommended, P2) vs also -1 on the runner-up (a true multiclass
  margin step; a second step form).
- Q4. Arm under the marker: keep RSTDP_BRAIN allowed with its producer constructed but never called (recommended:
  no reader state schema change) vs require RSTDP_D.
- Q5. Live-home write-time refusal of unmarked and `label_1a*` binds: in this row (recommended) or with the landing.
- Q6. R-CONE-STRUCT (branch K adapter reads the marker) in this row (recommended, one adapter line) or by the cone
  owner.
- Q7. Composite results under `label_1a_margin` (0.2029) stay labelled with their own rule; none carries to D1
  without L3.

## 9. Not claimed

No result until the run. No live use. No composition claim. xor stays with the unit-source row.
