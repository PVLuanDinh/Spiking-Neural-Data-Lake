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

## 10. r1: A+B CONFIRMED r0 for r1 WITH CHANGES (relay 2026-12-07 09:05Z). Folds, written before any build

Where this section and sections 1-9 differ, this section holds.

### 10.1 Q1 rule: `label_margin_v1` adopted

- Every result under the rule carries "WITH error-gated label teaching (margin floor D1)", never "under the brain's
  reward rule". The chat learner (`brain._ixn`) is untouched: the marker exists only on posed factories.
- Earlier posed results that relied on REWARD learning (reader bound with the fixture `_bind` default arm
  RSTDP_BRAIN, tests/test_g9_posed_actor.py:19, and no `reader_teach`), located from the drivers: why-look
  RSTDP_BRAIN rows (d3b5a679); feed-path probe on spent 50110; row (b) dev control 50110 and the row (b) re-run
  (tests/alpha_learnability.py); path run 50126 (tests/alpha_path_learnability.py). Label-taught (ungated
  RSTDP_D): parts readers in tests/alpha_retention_port.py and the branch K probes. Gated (`label_1a*`): feed-path
  run 50134, (c) vote 50150-50157 (tests/alpha_learned_vote.py), reader-margin run 50142. Every one keeps its own
  label; nothing is re-labelled or re-read by this row.

### 10.2 Q2 floor m_r = D1, with the proof (not 2 x D1)

Claim: for a posed reader, one +1 label deposit made on code i changes any neuron's drive on any code j by
lr x phi_i . phi_j, and |lr x phi_i . phi_j| <= D1 := lr x |phi|^2, with equality at j = i.

Proof, from the code (build d9c99be1):
1. Drive (interaction_learning.py `_drive`): v_n(j) = sum_s w_n[s] x psp(t_post - c_j[s]), psp(dt) = exp(-dt/tau)
   for dt > 0, else 0. Write phi_j[s] = psp(t_post - c_j[s]), so v_n(j) = w_n . phi_j (linear in w).
2. Deposit (`_deposit` -> `RSTDPNeuron.reward` -> `reward_deltas`): delta w_n[s] = lr x d x e[s], with e[s] the
   STDP eligibility of synapse s after pre spikes at c_i[s] and the post spike at t_post, a_plus 1.0, tau_plus = tau
   (interaction_learning.py:400-406), so e[s] = phi_i[s]. The posed reader has no stack and no naca
   (`g5_part_d_cells._learner` builds `SpikingInteractionLearner(labels, n_in, seed)`, both default None), so
   nothing else touches w. Hence delta v_n(j) = lr x d x phi_i . phi_j; for the +1 step, d = 1.
3. `rank_code` (rank_order_coding.py:23) returns a permutation of 0..n_in-1 for every input, so the multiset
   {phi_j[s]} = {psp(t_post - k) : k = 0..n_in-1} is the same for every code j, and |phi_j|^2 = |phi|^2 is a constant
   of the reader.
4. Cauchy-Schwarz: |phi_i . phi_j| <= |phi_i| |phi_j| = |phi|^2, equality iff phi_j = phi_i (j's code = i's code).
   So |delta v_n(j)| <= lr x |phi|^2 = D1. A margin (target drive minus another label's drive) changes under a +1
   step on ONE neuron by at most D1. QED.
5. Number: n_in = t_post = 256, tau = 8, lr = 0.06: |phi|^2 = sum_{k=1}^{256} exp(-2k/8) = 3.5208117,
   D1 = 0.2112487.

Not 2 x D1 (A+B): once answers are right only the thin step (+1 target only) is left, which moves any margin by
at most D1.

### 10.3 Q3 thin step: +1 on the target only (P2)

As built. A runner-up step (-1 on the top other label) comes only by a dated amendment, and only if the
saturation read (10.8) shows a stall.

### 10.4 Q4 RSTDP_BRAIN allowed, producer inert

- The marker binds on either production arm. On RSTDP_BRAIN the BrainProducer is constructed (reader state schema
  unchanged) and never invoked.
- Reds: R-PRODUCER-INERT-STATIC (the marked branch of `_effect_read_teach` and `_reader_label_1a` contain no
  reference to `producer`; AST scan); R-PRODUCER-INERT-DYNAMIC (a producer whose `factor` raises, installed on a
  marked RSTDP_BRAIN reader, survives 40 teaching epochs; its saved state is byte-equal before and after).
- L1's "same weights for both arms" becomes red R-ARMS-BYTE-EQUAL: on one fixture and seed, a marked RSTDP_BRAIN
  reader and a marked RSTDP_D reader hold byte-equal weights after every epoch (the reader seed does not depend on
  the arm; checked in the red, refused if it does).
- Every result names the reader arm. Disclosed: a marked RSTDP_BRAIN reader's certificate uses the STRUCT cone
  (10.6); an UNMARKED RSTDP_BRAIN reader's certificate stays free-sign (CONE_FREE).

### 10.5 Q5 live-home refusal in this row

Built here: on a live home, a NEW bind without `label_margin_v1` (unmarked, `label_1a`, `label_1a_margin`) is
refused at write time; replay of old rows is unaffected. Goes on Luan's first-restart ask (the live brain's first
restart on a build carrying this row), with the note that it changes nothing already bound.

### 10.6 Q6 branch K reads the marker

- The marker goes into the rule digest the certificate is taken under (so a certificate taken before marking is
  stale, refused by the existing stale-digest check).
- A marked reader is read with CONE_STRUCT_ARMS' cone whatever its arm. Reds: R-CONE-STRUCT (marked RSTDP_BRAIN ->
  STRUCT cone) and R-CONE-FREE-KEPT (unmarked RSTDP_BRAIN still reads CONE_FREE).

### 10.7 Q7 and MEDIUM 1: which answer the gate judges

- No result at m_r(iii) = 0.2029 carries to D1 without L3. If L3 misses at epoch 40 it is a finding; no
  extension, no retune.
- From the code (`_effect_read_teach`, posed_problem.py:2318-2326): `answer = learner.respond(features)` is taken
  while the actor's `_g9_posed_out` is set, so `_argmax_label` adds the out term (interaction_learning.py
  `_argmax_label`, posed_out branch). `_reader_label_1a` sets pred = index(answer). So "wrong" is judged on the FULL
  read, out term included. The lead (the margin test) is computed from `learner._drive` only, out term EXCLUDED.
  Both stay as built; under `label_margin_v1` the step is: full read wrong -> label step; full read right and
  reader lead < D1 -> thin step; else nothing.
- Red R-OUT-FLIP: a planted out vote (up to 0.893, above D1) that flips a full read whose reader lead is >= D1
  makes the teach a WRONG answer and one label step follows.
- SOLVED-HELD is judged on the FULL read (right on every item), with the reader lead and the out term reported
  beside each item.

### 10.8 MEDIUM 2: reader weight clip and saturation

- Stated from code: the posed reader has NO weight clip. No stack (so `label_band` is None, no consolidation
  w_max, no `stabilize`), no naca, and `RSTDPNeuron.reward` adds lr x d x e with no bound. The drive is linear in w.
- Reported anyway, every arm, every epoch: share of reader weights at a clip (0 by construction; a non-zero value
  is an INSTRUMENT FAULT), max |w| per label neuron, sum |w| per label neuron. If L1 fails and these show a cause
  (for example one label neuron's weights running away), that is the recorded cause, not a retune.
- L2 (ii.xor) reworded: prediction "CYCLING, not saturation-stuck". Bound (A, number pre-written): one full
  deposit changes a label neuron's sum |w| by at most lr x sum_{k=1}^{256} exp(-k/8) = 0.06 x 7.5104 = 0.4506.
  CYCLING = every label neuron's sum |w| stays within 2 full deposits (+-0.9012) of its epoch-100 value through
  epoch 200, while xor is never solved. Outside that band = GROWTH (finding: the perceptron cycling picture is
  wrong here). Why-look's untraced item 5 (RSTDP_D xor |w| static) is the expected cancellation inside the
  near-identical pairs.

### 10.9 LOW: RR2 labels

RR2 on a plain Brain is labelled "near-true by construction (F5: separate readers, shared pool fork only)". The
port Brain (one shared population) is the real test, and only its verdict is quoted as the retention result.

### 10.10 Reds added by r1

R-PRODUCER-INERT-STATIC, R-PRODUCER-INERT-DYNAMIC, R-ARMS-BYTE-EQUAL, R-CONE-FREE-KEPT, R-OUT-FLIP,
R-NO-CLIP (posed reader has stack None and naca None; `label_band` None). Plus sec 6's list.

## 11. r1 CONFIRMED FOR BUILD (A+B, relay 2026-12-07 09:07Z). Pre-data folds

1. (B) L2 CYCLING rule replaces 10.8's +-0.9012 band (too tight: 4 wrong steps per epoch can move sum |w| by
   about 1.80). CYCLING = for every label neuron, max sum |w| over epochs 101-200 <= max sum |w| over epochs 1-100
   + one epoch's bound (items x 0.4506 = 4 x 0.4506 = 1.8025 for ii.xor). GROWTH = above that (finding). The
   per-epoch sum |w| trajectory and max |w| are reported beside.
2. (B) Scale line addition: with no clip, an unsolvable taught problem keeps cycling at a bounded cost per teach
   (the same one-read-plus-at-most-two-deposits as any teach). The growth loop's own stop (attempt cap, or a
   CAPACITY certificate sending the problem to growth) ends it; this row adds no stop.
3. (A) FINDING recorded: "posed reader unclipped; magnitude not bounded by design" (10.8). Logged by the
   coordinator with the band owner (G3) for a deliberate decision; not decided in this row.

## 12. Build record (2026-12-07, cloud)

- Reds first: tests/test_posed_reader_rule.py at c981acfd (before any code). Two reds were corrected to the built
  names after the first run, disclosed here: R-PRODUCER-INERT-STATIC looks for the branch testing
  `READER_TEACH_GATED` (the tuple that holds `READER_TEACH_RULE`), and R-DOOR-OLD-REFUSES reads the bound actor's
  factory (the fixture `_bind` returns the factory from before the marker was added).
- posed_problem.py: `READER_TEACH_RULE = "label_margin_v1"`, `READER_TEACH_GATED` (label_1a, label_1a_margin,
  label_margin_v1), `reader_d1(learner)` (sec 10.2, from the learner's own PSP and eligibility kernels; refuses a
  reader with a stack, naca, or mixed kernels). Bind validation: label_margin_v1 on any factory, `m_r` required
  with it; PosedActor construction refuses `m_r != reader_d1(reader.learner)`. `_reader_label_1a` takes the
  margin form for label_margin_v1; `_effect_read_teach` routes all three gated markers to it (the producer branch
  is never entered).
- brain.py `_g9_trace_marker` (live door only, never journal replay): a new bind on the live home without
  label_margin_v1 is refused, "READER_RULE_LIVE".
- capacity_certificate.py: `CONE_STRUCT_TEACH = ("label_margin_v1",)`; `cone_signs`, `cone_coverage`,
  `cone_rule_digest`, `_branch_k`, `diagnose_posed` take `reader_teach`; a marked RSTDP_BRAIN reader reads the
  STRUCT cone; the marker enters the digest only when present (every unmarked digest equals d9c99be1's, red).
  growth_loop.py passes `reader_teach=actor.factory.get("reader_teach")`.
- DATED NARROWING (sec 3, "a marked reader refuses learner.replay"): built as a STATIC red
  (R-NO-UNGATED-REPLAY: no source calls `.replay(` on a posed reader's learner). A dynamic refusal would add an
  attribute to the learner, and `state_dict` encodes the learner's whole `__dict__` (r2.v1), so it would change
  every marked reader's checkpoint schema. A caller appearing turns the red.
- FINDING (disclosed, not changed): the save-time behaviour probe (`behaviour_digest`) runs a DEEPCOPY of a
  RSTDP_BRAIN reader's producer through the reward form on a twin, also for marked readers. The reader's own
  producer is never invoked (R-PRODUCER-INERT-DYNAMIC keys on identity). The probe is a code-change fingerprint;
  it does not exercise the gate (its docstring already says it does not exercise this file's turn loop).
- Reds: 24 pass. Put-backs: margin form removed from the rule -> R-RULE-EQ-MARGIN fails; D1 check removed ->
  R-M_R-BOUND[m_r_off] fails.
- Related suites (cloud, py3.14.6t): test_branch_k_exact_lp, test_capacity_certificate, test_g10_alpha_route,
  test_g10_feed_path, test_g10_held_output_digest, test_g10_unit_answer_path, test_g9_posed_actor,
  test_gate10_branch_k, test_growth_loop: parallel pass + pool/timing serially, one failure, by design:
  test_r_plain_is_refused_on_the_live_home bound unmarked factories on a planted live home and now meets
  READER_RULE_LIVE first. Dated edit of that test: both binds carry label_margin_v1 (m_r = reader_d1), so the
  plain refusal is still the one under test; it passes. Tests use reader_d1 on a fresh reader for the factory
  value (exact float); the pinned sum differs only in summation order and is checked to 1e-12.
- Not run: the full battery (test-at-the-end rule).

## 13. A+B CONFIRMED the build 7c1aeabb (relay 2026-12-07 09:28Z); folds (2) and (3), built

- (2) Static replay red accepted; DYNAMIC partner added: R-REPLAY-DYNAMIC (every learner's `replay` raises,
  class-level; teach, held read, checkpoint, in-process restart from the journal, held read again; throwaway home).
  Passes: the marked reader restores with byte-equal state mark and held_out.v1 digest.
- (3) From code: the save-time probe GATES. `OwnedPartDReader._bound` saves `behaviour_digest`; at restore
  `load_state_dict` recomputes it on a staged twin and refuses "G9_BEHAVIOUR_CHANGED" when it differs (same
  host), "G9_PROBE_RAISED" when the probe raises. So, per the gating branch: a reader bound with
  label_margin_v1 is probed in ITS OWN form, the label step (no producer, copy or own, is invoked).
  `OwnedPartDReader.rule` (None, or READER_TEACH_RULE set by PosedActor from the bind row; never saved, the bind
  row is the record; copied onto the staged twin at restore) picks the form. Every other reader keeps the arm's
  form, so no saved digest moves (red against d9c99be1's `behaviour_digest`).
- Reds added: R-REPLAY-DYNAMIC, R-PROBE-LABEL-FORM (marked digest equals the same reader's with no producer;
  a raising producer class is never reached; put-back: the old condition fails it), R-PROBE-UNMARKED-UNCHANGED,
  R-SAVE-BYTE-EQUAL (state_dict, held_out.v1 record and the journal's episodes byte-equal across a probed save).
  28 pass; posed actor and feed-path suites green.

## 14. STOP for unsolved problems (A+B 11:01Z item 1, B's; a one-line rule, no design round). Built

- Every `label_margin_v1` bind carries `teach_cap` (a positive int, teach events, exactly with the marker; refused
  otherwise, "teach_cap"). The cap is journaled in the bind row and restored with it; the actor's `teaches` count is
  in its carrier. At the door (all modes, before the append): a teach on an actor with `teaches >= teach_cap` is
  refused, "POSED_TEACH_CAP". A solved reader is already frozen (G9_SOLVED_FROZEN), so the cap only meets unsolved
  readers. Reads are not capped. Unmarked readers carry no cap (unchanged).
- Why not branch K as the stop: it reads UNRESOLVED on xor (run 50182, 16/16).
- Door: d9c99be1 now refuses a marked factory already at "factory fields" (unknown key teach_cap), earlier than
  "reader_teach"; R-DOOR-OLD-REFUSES matches either.
- Reds (tests/test_posed_reader_rule.py): R-TEACH-CAP bind refusals x4 (missing, zero, float, without the marker),
  R-TEACH-CAP refused at the cap (weights and count unchanged, reads still allowed) AND after an in-process restart
  from the journal, R-TEACH-CAP unmarked has none. Put-back: the cap check removed -> the cap red fails.
- The value of the cap is the caller's (every bind names it); no live caller exists (landing is dormant, item 3).
  The spent run's driver (5656151a) binds without a cap and would now be refused; it is a record, not re-run.

## 15. Item 3: dormant landing + the two owed lines (dated 2026-12-07, A+B 11:01Z / 11:05Z)

- **Dormant.** `_g9_door` refuses a live-door bind carrying `reader_teach = label_margin_v1` on the live home (`READER_RULE_DORMANT`). Off a live home (fixtures, private homes) the bind is taken. Replay is not touched. R-LIVE-HOME-MARKED's second half is replaced by `test_r_dormant_a_live_home_refuses_a_marked_bind_too` (dated change). Lifted only after the posed-reader band (G3 row); the first live use is Luan's. Every pre-band result stays labelled "unclipped reader".
- **Owed line 1, the cap's source.** `posed_problem.TEACH_CAP_V1 = 400` is the registered source: the L1 cap of amendment A1 (c1040d31), stated before data. `TEACH_CAP_CEILING = TEACH_CAP_V1`; `posed_source` refuses any `teach_cap` above it at bind. On the live home the door judges `teach_cap == TEACH_CAP_V1` (`TEACH_CAP_SOURCE`) BEFORE the dormant refusal, so the check already stands for the first live bind. The ceiling is raised only by a dated amendment after the band lands. Every result names the cap it ran under.
- **Owed line 2, at-cap visible.** `posed_port_report()["unsolved_at_teach_cap"]` = `{pid: {teaches, teach_cap}}` for every label_margin_v1 actor unsolved with `teaches >= teach_cap`. There is no separate boot report in the build: the port report read after a reopen is the boot report (the red reads it before and after a fresh-process restart). This is the hand-off to growth, never a silent stall.
- Reds (tests/test_posed_reader_rule.py): over-ceiling bind refusal (param `over_ceiling`), `test_r_teach_cap_ceiling_is_the_registered_l1_cap`, `test_r_teach_cap_source_a_live_home_bind_carries_the_registered_cap`, at-cap report lines in the cap-and-restart red, empty report line on the unmarked red. Fixture default caps 10,000 -> 400 (10,000 is now over the ceiling).

### 15.1 Folds (dated 2026-12-07, A+B 11:11Z)

- **Units (A, medium).** CORRECTION of sec 15's first owed-line bullet: one teach event = one `learn_part_d_episode` = one item (`PosedActor.teaches += 1` per teach op), and an epoch is 4 events on ii.twin and ii.xor (32 on c1d). So `TEACH_CAP_V1 = TEACH_CAP_L1_EPOCHS (400, A1) x TEACH_CAP_L1_ITEMS_PER_EPOCH (4) = 1600` events. It is still pre-data because it carries A1's 400. The 400-event value at 1f6f8d80 equalled 100 epochs, below every L1 floor epoch (196-314). That value was never used in a run. Red: an L1 twin reader with its counter planted at 313 epochs takes its whole 314th epoch. OPEN: the cap counts events, so a c1d bind gets 50 epochs under 1600.
- **Boot line (A's form).** At boot, after replay and next to the refusal lines, `_g9_report_teach_caps` prints one stderr line per reader: "posed actor <pid> unsolved at teach cap (<n> teaches, cap <c>); waits on growth". It uses the `_report_ixn_refusal` form. The cap red reads the line itself after a fresh-process reopen.
- **Unsolved only.** A reader is listed only while `reader.solved is None`. Red: a reader at its cap has a solved stamp PLANTED and drops off. A real solve on exactly the last allowed teach would need a seed search. A refused reader is not in the registry, so it is not listed. No op today removes a reader from the registry other than a boot refusal.

### 15.2 Per-problem cap (dated 2026-12-07, A+B 11:14Z; supersedes 15.1's 1600-for-all)

- `TEACH_CAP_V1 = 400` EPOCHS, the value A1 registered (c1040d31). `teach_cap_for(problem_id, seed)` = 400 x the item count of the problem's own first teach epoch, taken from the registered texts (`taught_problems.PROBLEMS`), never from the caller. An unregistered problem is refused ("teach_cap: a registered problem"). `TEACH_CAP_CEILING` and the L1 items constant are removed. Item counts do not depend on the seed (checked on seeds 0, 1, 7 and 50182).
- At bind, `posed_source` refuses `teach_cap > teach_cap_for(...)` everywhere. On the live home the door requires `teach_cap == teach_cap_for(...)` (TEACH_CAP_SOURCE), and that check comes before READER_RULE_DORMANT. The cap rides in the bind row's factory, and the door counts events against it.
- Values: ii.twin and ii.xor get 1,600; c1d (and every composite Q on c1d) gets 12,800.
- c1d was never run to 400 epochs, so its cap is a stop, not a measured floor.
- Scale line: the effort bound grows with item count. Per-synapse magnitude is bounded by the band row (G3), not by this cap. Until the band lands, every result names its cap in both epochs and events.
- Reds: `test_r_teach_cap_is_400_epochs_times_the_problem_items` (1,600 / 1,600 / 12,800); `test_r_teach_cap_an_unregistered_problem_is_refused_at_bind`; `over_ceiling` = the product + 1, refused everywhere; live home refuses 8 and 1,599 (TEACH_CAP_SOURCE) and takes the product up to the dormant refusal. The epoch-314 red now reads the bound cap of 1,600. Items 2 and 3 stand as built at 85869d2c. The retired-reader case is dropped.

### 15.3 Item-count check + merge of PR 23's band head (dated 2026-12-07, A 11:18Z low; base 0d1b5f82)

- `teach_cap_for` reads the first `TEACH_CAP_EPOCHS_CHECKED = 4` teach epochs and refuses if their item counts differ ("teach epochs differ in item count"). Reds: a sweep over every registered problem (seeds 0-3, 16 epochs each) finds one count per epoch and checks `teach_cap_for == 400 x` that count; a planted ragged `teach_epochs` is refused. By construction `teach_epochs` samples the same item list every epoch.
- Merged PR 23 head 0d1b5f82 (posed-reader band r1 build + stage A driver) into this branch. Conflict resolutions:
  - The factory field set takes both `teach_cap` and `reader_band`.
  - The live-home reds bind banded, because READER_BAND_LIVE in `_g9_trace_marker` is judged before TEACH_CAP_SOURCE and READER_RULE_DORMANT.
  - `_bind_banded` carries the registered cap and takes an optional `teach_cap`.
  - DATED CHANGE to band red `test_14b`: the live home now refuses a banded rule bind with READER_RULE_DORMANT, and the bind is taken off the live home.
  - The dormant message no longer says "until the band lands", since the band is on PR 23. It now reads "no live caller yet (dormant landing; the first live use is Luan's)".
  - Drivers: `tests/posed_reader_rule_run.py` (spent record) and `tests/posed_reader_band_stageA.py` now add the registered cap to their marked binds. Both changes are post-run and recorded here. Run 50182 ran before the cap existed. The values match its frozen caps: L1 400 epochs = 1,600 events; L3 on c1d is 12,800, above its frozen epochs.

## 16. Documented exception: a compose problem's Q reads by `label_1a` (dated 2026-12-15, G10; CONFIRMED by lenses A and B with folds)

- **The exception.** Q of a compose problem (`cq.and`, `cq.null`; constant cue "rum ten", `w_feed` 0) reads by
  `label_1a`, not `label_margin_v1`. Source: `g10-composite-answer-label-DESIGN-1215.md` section 10 r3.2
  (CONFIRMED by lenses A and B, docs PR 92 36884a8c5).
- **Why.** `label_margin_v1` / `label_1a_margin` count the reader's margin with the out term excluded. On a constant
  cue with `w_feed` 0 the features never change, so the margin can never hold on both labels and the reader
  ping-pongs. `label_1a` is answer-gated and counts the out term.
- **Scope.** The code's `reader_teach` check (`posed_problem.py` ~1018-1024) admits `label_1a` and
  `label_1a_margin` on any composite factory (c1d included). This line licenses compose Q only; every other posed
  problem, other composites included, keeps sec 2's rule.
- **Never the live home.** Q's Brain is a scratch home. On the live home READER_RULE_LIVE (sec 12; `_g9_trace_marker`,
  brain.py ~8409-8417) refuses this bind, and an unbanded Q would also meet READER_BAND_LIVE (~8418-8421).
  READER_RULE_DORMANT (sec 15) fires only on `label_margin_v1` and does not apply. The red-3 driver (draft PR 99,
  `tests/cq_red3.py`) runs on a throwaway home (`require_isolated_home`).
- **What secs 2, 14 and 15 do not cover here (named departures).** A `label_1a` bind carries no `teach_cap` and no
  `m_r` (refused if it does, `posed_source` ~1063-1081); the band is not required and the red-3 binds carry none. So
  sec 14's POSED_TEACH_CAP stop and sec 15's `unsolved_at_teach_cap` report and boot line do not cover Q, and Q is
  not band-clipped. Q's effort is bounded by the driver's Q_TEACHES (240). Q's results are labelled "label_1a, out
  term included, no margin floor" and "unclipped reader" unless banded. Sec 2's certifiability reason (3) is not
  claimed for Q.
- **Evidence it is needed and works (planted parts, not a counted run).** Red 3 JUDGE passed 8 of 8 at
  Q_TEACHES 240, out step x2, born 0.3, w0 0.35 with Q on `label_1a` (docs PR 92 a970d7972,
  `g10-cq-red3/PRE-SURVIVORS.md`).
