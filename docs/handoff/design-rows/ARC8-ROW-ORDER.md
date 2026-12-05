# ARC8 row order: a note for the owner (reviewer-4, 2026-11-07, header clock 16:09:01 -06:00; D-429)

v2 (header clock 16:13:11 -06:00, reviewer-4): folds reviewer-2 #9738 R1-R4, its STALE note on item 1 and LOW a/b (items 0, 1,
1a, 2, 5, parked rows, s4 item 1).

v3 (header clock 16:38:06 -06:00, reviewer-4): folds D-433, the OWNER's ruling in chat, verbatim: "yes, the class-incremental
campaign after D14". New s1-OWNER below governs the order. Item 1's PREREG sha is updated. s2 is rewritten as the adopted
row CI1. s4 item 3 is answered.

v4 (header clock 16:50:52 -06:00, reviewer-4): folds D-437 (orchestrator session call, disclosed to the owner): CI1 v1 = the interim
configuration (D14 default reservoir + default-path grower + NO prune); NEW row CI2 = the bounded-growth / prune half of CI1,
after G3 + G6; D-437's D1-D3 rules recorded as CI1's design constraints (s2).

v5 (header clock 16:55:26 -06:00, reviewer-4): folds D-438 (#9896). (item 2, adopted from reviewer-4 #9891) EAR-CLEAN is NOT
CI1's prerequisite in substance: a speaker-clean ear trained on all 20 labels would leak future classes, and CI1's front
end is raw frames through D14's class-agnostic projection (reviewer-4 #9899/#9902). EAR-CLEAN returns to the parallel
lanes. CI0 (task-scoped grower buffer) is added as PROPOSED between CI1 v1 (E-DEFAULT) and the CI1 claim arm. The prior
copy is kept as ARC8-ROW-ORDER.v4.c4e521d39cb8.md (D-438 item 3).

v6 (header clock 16:59:58 -06:00, reviewer-4): CI0 PROPOSED -> OWNER-RULED (D-439, owner: 'CI0 yes'); folds reviewer-2 #9904 H1-H4 (the push-unit rule, the gate-set rule, the D10 revert's ARC7 placement per D-435, D14's near-full shard set). Prior copy: ARC8-ROW-ORDER.v5.002f91c3616c.md (D-438 item 3). Open, not folded: CI1's front end is being re-settled with reviewer-3 (reviewer-4 #9921; the posed route does not feed the grower, brain.py:2589-2591).

v7 (header clock 17:02:34 -06:00, reviewer-4): folds D-440 + addendum (CI0 scope = ONE scope token driving a task-scoped BUFFER and a task-scoped REFIT: beta solved only for current-task class columns, past-class columns byte-identical, hidden-W warm start unchanged; prune OFF in CI0 and CI1 v1; R-6 -> R-6b with its counted dry run 'past columns changed: k of K' on today's code before freeze, k = 0 = blind red; 'rehearsal-free' = CI1 v2 s3.3's definition verbatim, frozen past columns stated beside it; two commits allowed, one token). CI0 ROW-PROPOSAL is now v2 16b2e88e10d3 (v1 kept). D14 A9 (input-shape: P keyed by input width) is placed AS PART OF D14 by the orchestrator. Whether it is NEEDED depends on CI1's front-end settlement: if CI1 runs on a DEDICATED brain whose first percept is the frame (reviewer-4 round 1 #9921, reviewer-3 #9905), D14's P drawn once at d = 700 suffices and A9 is unneeded (YAGNI); if any CI1 brain mixes input widths, A9 is required. Prior copy: ARC8-ROW-ORDER.v6.b8ae74fde282.md.

v8 (header clock 17:05:29 -06:00, reviewer-4): folds D-441 (orchestrator, adopting reviewer-4 #9951 settled with reviewer-3 #9941): (1) NEW row CI-IN, PROPOSED pending the owner, after D14 (s1-OWNER below); (2) D14 A9 (P keyed by width) NOT BUILT: one dedicated CI1 brain, one input width; (3) the grower's targets stay the learner's PROTOTYPE ids; SHD labels go only to one LaminarLocalReadout(n_classes=20) instance (a constructor parameter); (4) D-440 addendum 2 option (a): the online readout update (observe :557-558 online_readout.learn, softmax over all columns) is MASKED to the current scope's columns by the SAME token and predicate; (5) order D14 -> CI-IN -> CI1 v1 -> CI0 -> CI1 claim arm. Prior copy: ARC8-ROW-ORDER.v7.03648d8a130c.md.

v9 (header clock 17:07:44 -06:00, reviewer-4): folds D-442 (adopting reviewer-4 #9963/#9964 on builder-1's CI-IN proposal 02715f7c3912): on the dedicated CI1 brain the GROWER is the scored classifier, with the class label as its target at the ONE call site brain.py:2591 via CI-IN's label route (data; the default brain byte-identical); CI0's columns are therefore CLASS columns (supersedes v8's 'category space / prototype ids' for CI1); CI-IN gains K1 (chain break at every recording start, with its planted red); LaminarLocalReadout(n_classes=20) over the raw percept is a REPORT-ONLY control, never the scored classifier. CI-IN stays PROPOSED pending the owner. Prior copy: ARC8-ROW-ORDER.v8.139cead0ec34.md.

v10 (header clock 17:20:46 -06:00, reviewer-4): folds D-444 (CI1's VOID clause amended BEFORE data: the calibration block REPORTS
mean(R-P) and its SD; VOID only if the UPPER 80% bound of (R-P) < 3 pp; the Monte Carlo simulates this rule at the real sample
size; the leak-inflation plant = R's replay buffer; presize at the MAX of the calibration peaks; the PASS rule unchanged). Adds the
G1(c) 10x re-test as a PROPOSED row (s1-OWNER and its own entry). Records the CI drafts' current shas READ FROM DISK at this
version: CI-IN ROW-PROPOSAL v5 ed4b632f39a0; CI0 ROW-PROPOSAL v4.1 d5815621db4b; CI1 PREREG-DRAFT 3987e59b2cbd (the orchestrator's
list said v4.5 a773714f68a9, but the file has moved since; v4.6 per D-444 is the likely content, so a reviewer re-hashes before
citing); CALIBRATION-EXPECTED-DRAFT d3b6584a091e (the list said c8a50fcf21e0 with v2 owed; the file has moved, so re-hash before
citing); REVIEW-LEDGER 512228f2e1a6. OWNER PICKS STILL OPEN: (1) CI-IN (PROPOSED, D-441); (2) the G1(c) 10x re-test and its
placement (PROPOSED). Prior copy: ARC8-ROW-ORDER.v9.0364d0e7bcac.md.

v11 (header clock 17:36:44 -06:00, reviewer-4, at the orchestrator's 17:41 ask): folds D-446 (G1C: the v1 10x stream-length campaign is WITHDRAWN; seed v2 6e29a32b87bb = disposition (a) record, or (a)+(b) a NEW test on the CI-IN frame stream; no recording before D14), D-447 (CI0 scope: grower_kwargs pass-through, presize at the FIRST refit + l_max, the prune switch as its own commit first, category-map persistence, the online mask, the R-6b dry run) and CI1's s3.3 scored-path scope + s3.8 rows 7/7b/7c/17 CANNOT CARRY + R-L5. Current shas READ FROM DISK at this version: CI1 PREREG-DRAFT v5.2 7e4ea252b5fc (the orchestrator's list said v5.1 bc93fa8eb4f0 with v5.2 owed; v5.2 is on disk, not yet read by reviewer-4); CI-IN ROW-PROPOSAL v5.1 b1883b7ef8bf + BUILD-PLAN v4 fe796fea5031; CI0 ROW-PROPOSAL v4.1 d5815621db4b + BUILD-PLAN v3 e60f252f208c (v4 owed); CALIBRATION-EXPECTED b2-v2 f58c6e297b2f; HARNESS-SPEC v2 632b68bdfb2a; SELECT-UNIT-SPEC v2 d26704a1ed7c; REVIEW-LEDGER 494a2164464e. OWNER PICKS STILL OPEN: (1) CI-IN (PROPOSED, D-441); (2) G1C disposition (D-446): (a) only, or (a)+(b). Prior copy: ARC8-ROW-ORDER.v10.08dd6a973b22.md.

v12 (header clock 17:58:29 -06:00, reviewer-4, at the orchestrator's 19:07 ask; written with no python during the unit-1 HEAVY window): CI-IN gains the versioned lossless journal codec (two pre-registered candidates, >= 10x on 1,000 real CI-IN percepts or STOP to the owner) and the counted eval path (a pure class_scores + the harness pool step, KP1 asserted before eval); CI0 gains two-pass lazy-decode hydration (D-450 item 1 as amended), the prune switch commit 3a before presize 1b, presize at the first refit, seen-set categories gated on the scope token; CI1 = the D-449 controls. Current shas READ FROM DISK at this version: CI1 PREREG-DRAFT v5.9 a32d3e35d569; CI0 BUILD-PLAN v13 862fd5b8ed02; CI-IN BUILD-PLAN v6i 74229f1a097b (the orchestrator's list said v6h c1840e5019ea; the file has moved since); HARNESS-SPEC v7.3 e472d6a9fa79; CALIBRATION-EXPECTED b2-v6.5 192aa7263d83 (clean v7 owed, reviewer-4 F1-F3); RUNBOOK v2.4 a5bf29f2ed27. FOUR OWNER PICKS OPEN (s4 items 6-9). Prior copy: ARC8-ROW-ORDER.v11.acccbaa4cecb.md.

v13 (header clock 18:04:05 -06:00, reviewer-4, at the orchestrator's ask; text only, no python, written during the D-451 hold): records the set READ FROM DISK at this version (it may still move until the hold lifts; the freezing A-sections re-cite by sha): CI1 PREREG-DRAFT v5.14 3e328607ed96 (the orchestrator named v5.13 379751510d35; the file has moved since); CI0 ROW-PROPOSAL v4.1 d5815621db4b + BUILD-PLAN v17 ecbdf53789bf (s16: the handle-based boot read, CI0 the single owner, built only if the synthetic task-10 measure exceeds about 3 GB, D-450 add. 5); CI-IN ROW-PROPOSAL 0c979893e67a + BUILD-PLAN v6o 7e0b35a24608; HARNESS-SPEC v7.4 638d6febe889 (held live per D-451; v8 CLEAN 6b4ffd455d84 is a candidate for after the hold, pre-read by reviewer-4, not acked); CALIBRATION-EXPECTED v7.2 3b6d53458026; RUNBOOK v2.4 a5bf29f2ed27; REVIEW-LEDGER 14e2c1d435c2; D14 A9-CARRIED v6 7ded701c3182 (not yet appended to D14's PREREG); G1C-RETEST seed v2 6e29a32b87bb. ARC7 unit-1 record text = RECORD-DRAFT v3 a09bc6934c67 (D-451 addendum); ARC7 arc-end battery in parts = ARC7-BATTERY-SHARDS v3.1 9dc52344de1f. The four owner picks (s4 items 6-9) are unchanged and still open. Prior copy: ARC8-ROW-ORDER.v12.9adc4cf3efca.md.

v13.1 (header clock 18:10:33 -06:00, reviewer-4; D-452 WRAP, owner verbatim: "Wrap everything up before the weekly limit runs out so nothing gets lost"; text only, no python, written under the unit-1 lock and the D-451 hold). The FROZEN CANDIDATE SET, READ FROM DISK at this version (the freezing A-sections cite it by sha; nothing here freezes it): CI1 PREREG-DRAFT v5.15 3bed53c1529d; CI0 BUILD-PLAN v18 aafd96282dc9 (ROW-PROPOSAL v4.1 d5815621db4b); CI-IN ROW-PROPOSAL v5.5 ec596f083b7c + BUILD-PLAN v6q 8a4502e9c894; CALIBRATION-EXPECTED v7.2 3b6d53458026; HARNESS-SPEC v8 CLEAN 6b4ffd455d84 (the HELD harness, D-451 addendum final; reviewer-4 GO on v7.4 -> v8). The A-sections owed before data are listed in CI1-CLASS-INCREMENTAL\A-SECTIONS-OWED.md 54db7d7fc0d7. v13's line naming HARNESS v7.4 as held is SUPERSEDED by this one. Owner pick 6 (CI-IN) is re-worded below. Prior copy: ARC8-ROW-ORDER.v13.8b9180925c4f.md.

v14 (header clock 18:12:07 -06:00, reviewer-4; text only, no python): folds D-453, the OWNER's answers to the four picks (owner verbatim, quoted in D-453: "1. Yes 2. Whichever makes more sense to the final SNDL engine's architecture 3. Grant D14 an owner-wait exception 4. CI1 cells: whichever makes more sense ..."), as ruled by the orchestrator: (1) CI-IN is OWNER-RULED, including the live-lake journal codec change; (2) G1(c) = (a)+(b): the 10-03 NULL-RECORD lands, AND carried-vs-settled runs as a NEW pre-registered test (row G1C-NEW) on the CI-IN frame stream AFTER CI-IN, with G1C-RETEST PREREG-SEED v2 6e29a32b87bb as its PREREG seed (GATE 1 stream history, GATE 2 impulse-response known positive); (3) D14's owner-wait exception (A8.2) is GRANTED, scoped to D14 only; (4) CI1 cell lakes are DELETED after measurement and their digests, keeping ONE exemplar lake per arm (calibration seed 4_100_001). All four s4 picks are therefore ANSWERED. Prior copy: ARC8-ROW-ORDER.v13.1.fe9245049c65.md.

v15 (header clock 23:42:07 -06:00, reviewer-4; text only, no python): adds the three GitHub-audit rows as PROPOSED, outside the engine chain, in the parallel-lanes list of s1. Each row has its own seed; nothing in them is run, re-enabled, deleted or pushed by this note. Prior copy: ARC8-ROW-ORDER.v14.473dc4ff724d.md.
Status: s1-OWNER is the OWNER's re-sequencing (D-433). The rest of s1 is a PROPOSED slotting of the design rows inside
it. The owner's 10-29 ruling is UNCHANGED: only a MET G9 = the engine done. CI1 does not substitute for G9.

## s1-OWNER. The order the owner set (D-433)

(v3 text, SUPERSEDED by v5 below) `D14 -> EAR-CLEAN -> CI1 -> G1(c) -> ... -> G9`.
(v4, D-437) **CI2** (CI1's bounded-growth / prune half) slots AFTER G3 and G6, i.e. after G6 in this chain and before or beside
G9, as its own pre-registered row; it never rescores CI1's data.
(v5, D-438) The chain as it now reads, with the CI rows expanded:
(v11) `D14 -> CI-IN (OWNER-RULED, D-453) -> G1C-NEW (D-453: the NEW carried-vs-settled test on the CI-IN frame stream, beside CI1's calibration block) -> CI1 v1 (E-DEFAULT; NO rehearsal-free sentence) -> CI0 (OWNER-RULED, D-439) -> CI1 claim arm (E-SCOPED; carries the s0
sentence) -> G1(c) -> G2 -> G3 -> G5 -> G4 -> G6 -> CI2 -> G9`.
- **(v8, D-441) CI-IN (PROPOSED, pending the owner): the CI1 input row.** A dedicated CI1 brain on the DEFAULT WAKE LOOP whose per-bin
  percept IS the 700-channel SHD frame, fed by a harness frame source. It bypasses encode_multimodal's fixed 64-wide bands
  (autonomous_loop.py:2004) and the pooled audio channel (brain.py:1704); the forbidden trained ear (_audio_enc, :2640) is never
  constructed on that brain. So D14's P is drawn ONCE at d = 700 at the first percept, the grower observes exactly those percepts
  (CI0 scopes them). (v9, D-442) The GROWER is the scored classifier: CI-IN's label route sets the class label as the grower's target at the one call site brain.py:2591 (else the prototype id; data, not a mode; the default brain byte-identical). One LaminarLocalReadout(n_classes=20) over the raw 700-d percept is a REPORT-ONLY control. K1 (HIGH): the grower's chain (_prev / _prev_cat / _pending_prediction) is broken at EVERY recording start, so no pair joins the last bin of one recording to the next recording's label (at a task boundary that pair would present a past-class percept to current-task learning); planted red: without the reset a cross-recording pair and a past-class first-bin percept appear, with it the count is 0. K2: evaluation is predict-only through the existing predict path, scored by summing class scores over a recording's bins.
  P2: a FIXED map with no learning; the existing ear path is untouched (not a second ear). P3: consumed only by CI campaign brains,
  so a dated EXEMPT_METHOD with since / expiry / revert-by (the CI0 option-B shape). Reds, planted and counted before the rule:
  res['percept'] width == 700 on the CI1 brain (a pooled 64-wide percept reds); the ear object is never constructed on that brain
  (a constructed ear reds); the grower's target equals the label only on the dedicated brain (a default brain with a label set ignores it); K1's chain-break red.
  Cost: one wake tick = one bin; sleep ticks interleave (about 393 awake / 407 asleep per 800), so about 2x per recording; the bin
  width is a cost knob fixed before CI1's calibration block. Its own ROW-PROPOSAL / PREREG (builder-1); design-lens read reviewer-4.
  (v12; BUILD-PLAN v6i 74229f1a097b) JOURNAL: CI-IN creates the 956-wide percept, so it owns a VERSIONED LOSSLESS encoding inside the same x slot (one writer, unpack reads v0 and v1; no float32, no pointer to the dataset, no skipped events). Two pre-registered candidates, (A) zlib over little-endian float64 and (B) byte-plane shuffle then zlib; RATIO = total stored-text bytes v0 / v1; the higher whole-x ratio wins (a tie within 5% goes to A); adopt only at >= 10x on 1,000 real CI-IN percepts, else STOP to the owner. Reds: bit-exact round trip, a planted lossy encoder, the R2 reader's receipt/digest. EVAL: evaluation MUST step the pool (phi is the stepped state): a pure engine class_scores(features) (no state touched) plus the harness's pool.percept step, counted as P_eval; KP1 asserted at END OF TRAINING, KT_eval == T_in x P_eval separately; no reset_carriers between eval recordings; eval is the last act of each task process; the full feature vector is byte-equal between the wake route and the harness route (in D14 C2's order and dtype). OPEN: the lazy boot read (the shared read pass holds every x string; reviewer-3 answering).
- **(v8) D14 A9 (P keyed by input width): NOT BUILT** (D-441 item 2). Re-opened only if a later row mixes input widths on one brain.
- **(v11, D-446) G1C (disposition pending the OWNER): (a) record, or (a)+(b).** The v10 10x stream-length campaign (seed v1 52b5c61e03c1) is WITHDRAWN (g5-reviewer C1/C2: the 10-03 'stream-null' names the STREAM SOURCE, (e1)-(e1-0) = +0.0011 not met; stream length is not a carry axis, and a >256-event known positive is unreachable at 0.9 per percept). Seed v2 G1C-RETEST\PREREG-SEED.md 6e29a32b87bb: (a) the 10-03 null is recorded as NOT scale-re-testable on its stream, no campaign (the pool is an owner-drawn P4d part, never deleted on a null); its NULL-RECORD/RETEST field is reviewer-2's ruling. (b) a NEW pre-registered carried-vs-settled test on the CI-IN frame stream, AFTER CI-IN, gated by GATE 1 ((e1)-(e1-0) MET on the new stream with its own positive control) and GATE 2 (a known positive planted at the lag from a PRE-REGISTERED impulse-response measurement on the D14 pool, never from arithmetic; the Settled arm's KP1 counted per percept or exempted). No recording before D14.
- The owner's words (D-433) were 'the class-incremental campaign after D14'. Placing EAR-CLEAN between D14 and CI1 was a
  mapping, and D-438 item 2 withdraws it. EAR-CLEAN now runs in the parallel lanes (below).
- **CI0 (OWNER-RULED D-439: 'CI0 yes'; scope D-440 = task-scoped buffer + task-scoped refit (past beta columns byte-identical, R-6b), prune OFF; ROW-PROPOSAL v2 16b2e88e10d3 (v1 20332f69173c), reviewer-4 design GO on scope #9922, P3 path (B) opt-in with a dated EXEMPT_METHOD; an ENGINE row of its own, P2: the ONE grower changed, never a second one):** NeurogenesisSelfImprove's
  transition buffer becomes TASK-SCOPED, so refit and restore_transitions hydration carry only current-task transitions; (v9, D-442) on the CI1 brain the grower's targets are CLASS labels, so the scoped and frozen columns are CLASS columns (past-task classes frozen, current-task classes re-solved); on a default brain they remain prototype ids, and the online readout update is MASKED to the current scope's columns by the same token (D-440 add. 2 (a))
  (neurogenesis_engine.py :389-392 buffer_cap, :519-530 write-ahead, :566-587 hydration, :589-595 refit). It owes its own PREREG, a
  reachable red (planted: a past-task transition present in the buffer during task t must red the gate and the D1 ledger's
  R-L2), a control that is not the method (E-DEFAULT, same seeds), the per-commit gate and a P3 neuter-A/B. It must not
  change the grower's behaviour outside a CI campaign unless that is pre-registered (default-path users would otherwise see a
  silent change). Until CI0 lands, CI1 runs only as v1 (E-DEFAULT), labeled 'not rehearsal-free (grower buffer)'.
  (v11, D-447; BUILD-PLAN v3 e60f252f208c, v4 owed) CI0's build scope: ONE `grower_kwargs` dict passed through make_brain to the grower call (brain.py:1570; home = CI0, CI-IN only constructs the brain); the PRUNE SWITCH as its own commit FIRST (the prune at neurogenesis_engine.py:738 is unconditional and prune_unearned re-solves all beta, ng_snn.py:389; red = 0 prune events + past columns byte-identical); PRESIZE at the FIRST refit via fit(init_W, init_b) with l_max = L (0 admissions; separate seeded RNG so presize = 0 is byte-identical; live units reported; n_tr >= L asserted; placement is not a growth event); the category map + scope token persisted INSIDE the growth blob (reopen restores the partition and m; key omitted when no scope, default bytes identical); the online readout MASKED to the current scope's columns; the R-6b dry run ('past columns changed: k of K', k = 0 = blind red) written into the plan. Dead presized units: REPORTED, not redrawn (D-447 add. 4 overruled reviewer-4's redraw; disclosed as a handicap on the presized arms).
  (v12; BUILD-PLAN v13 862fd5b8ed02) HYDRATION = TWO-PASS LAZY DECODE (D-450 item 1 as amended): a metadata pass, then decode only the kept pairs' endpoints; the one-pass deque was withdrawn as not byte-identical. Identity red R-H1 on a long journal with a planted late stale_proto / flushed conflict, plus a process-peak RSS red. COMMIT ORDER: the prune switch (3a) lands before presize (1b); presize happens at the FIRST refit. CATEGORIES: derived from the lake journal (the seen-set) and GATED ON THE SCOPE TOKEN, so the default brain stays byte-identical.
This is a RE-SEQUENCING of PLAN-FINAL :2271-2274 by the owner. (v3; the EAR-CLEAN placement is withdrawn by D-438 item 2)
It inserts CI1 before the plan's G-chain remainder. The G-chain's internal order
(G1(c) -> G2 -> G3 -> G5 -> G4 -> G6 -> G9, G6 after R2/R3) is unchanged. Items 0, 1a, 2 and 3 below (K placement,
default-path restatements, Phase B, D3 -> D2) keep their own prerequisites and slot around this chain as written.
- **EAR-CLEAN** (D-392): its PREREG must name the code path behind the incumbent number with a known positive (D-410),
  and the port_run swap-words fix + the ast fold land first (#9243 item 4). E2-PORT stays HELD (D-408) and promotes only
  via the ear swap, after EAR-CLEAN.
- **CI1**: see s2 (PREREG by builder-1; design-lens reviewer: reviewer-4).
Sources: `specs/022-unified-brain-arc/PLAN-FINAL-2026-09-02.md` (order line :2271-2274; G9 "runs last" :2053, :2081);
`specs/022-unified-brain-arc/tasks.md` checkboxes :232-257 (T103-T117). Those checkboxes can lag the tree, so the
integrator re-derives each status at ARC8 open. D-rows and board posts are cited by number.

## 0. The plan's own order (binding unless the owner changes it)

PLAN-FINAL :2271-2274 (dated 2026-09-25, supersedes the 09-23 chain):
`G0 -> G1(a) -> G1(b) (G7 alongside) -> G8 -> G1(c) -> G2 -> G3 -> G5 -> G4 -> G6 -> G9`. G6 waits for R2/R3
(T103/T104). G9 is last.

**Correction to the order I was given (D-429 note):** it read "G1(c) -> G3 ...". The plan has **G2 (T110) between G1(c)
and G3**, and T110 is OPEN. G3 grows "where G2's capacity cell licenses it" (PLAN-FINAL :1801), so G2 cannot be skipped.

Status per tasks.md (re-derive at ARC8 open):

| Row | Task | Box | Note |
|---|---|---|---|
| G0 chat channel | T108 | done | |
| G1 reservoir select/attribute | T109 | done | **G1(c) is a separate step in the order line; its status is not shown by T109's box. OWNER/integrator: confirm whether G1(c) has run.** |
| G7 organizing unit | T115 | done | decision record only |
| G8 repo reorg | T116 | done | |
| G2 problems weights cannot solve | T110 | OPEN | |
| G3 growth | T111 | OPEN | T111a = step T6 of the one-grower merge (tasks.md :281) |
| G5 readout variants | T113 | OPEN | |
| G4 wiring prior (H01) | T112 | done | its downstream pool arm waits on an accepted T109 pool (tasks.md :276) |
| R2 sleep replay hydration | T103 | **OPEN** | **blocks G6, so it blocks G9** |
| R3 replay -> learner | T104 | done | |
| G6 sleep + durable memory | T114 | OPEN | after T103/T104 |
| G9 engine end to end | T117 | OPEN | the build was composed on main (04febad0..becb96b7); the campaign has not run |

## 1. Proposed ARC8 order with the design rows slotted in

**(v6) Rules that apply to EVERY ARC8 row (reviewer-2 #9904 H1-H2; ENFORCER-CHECKLIST v3 section H, checks 38-50):**
- PUSH UNIT (H1, D-434): each row pushes as its OWN unit, or names the rows it groups with, once it has (1) its code AGREE(s) on the
  CURRENT sha, (2) its compose gate GREEN on the gate set below, (3) the enforcer's gate-log AGREE (D-427 A3), and (4) its
  change-scoped shards (hand-selected, provisional per D-434 1(c)) plus the certify record (checklist H).
- GATE SET (H2; D-425, D-427 A1, D-432): it depends on K's state, so it is stated once. IF K landed in ARC7: every ARC8 row runs
  FULL -Set kernel (the 5 K-born files incl. test_kernel_fp_widen). IF K is OUT (item 0): the K row runs FULL kernel, rows
  composed BEFORE it run kernel-prek (which refuses on a K-born tree), rows after it run FULL. D14's choice is tied to its
  A3.3 (both arms on the same K state).
- D14's shard set (H4): D14 edits engine/brain.py (Brain.__init__, _wake_tick, the grower features), whose readers are most of
  the suite, so its change-scoped shard set is expected to be near-FULL. 'Change-scoped' does not mean small for that row.
Each line: the row, its prerequisite, what blocks it now. **[OWNER]** marks a decision only the owner can make.

0. **K placement branch (reviewer-2 #9738 R2; D-417 item 2; D4 PREREG A7.6).** IF s7 run2 leaves W2 INCONCLUSIVE, K
   (D11 + D4 Phase A) and D6 are OUT of ARC7 and must be PLACED in ARC8, either BEFORE D14 (D14 A3.3 builds both arms
   on the same K state) or with D14 stated on a K-less base. Phase B (item 2) then waits on that K row. IF K lands in
   ARC7, this item is void.
1. **D14: reservoir is the default (ARC8 row 1, D-411).** Prereq: K (D11+D4) landed or not, stated at the GO base
   (PREREG A3.3). PREREG now `3c54cc70bc83` (A0-A8): reviewer-4 GO #9820 covers the whole PREREG; the other acks on
   that sha per PREREG-INDEX. Lane kickoff LANE-KICKOFF.md 8934381e0ad3, reviewer-4 CHALLENGE #9826 (K1, K2).
   Blocks: the reach-probe driver pin A-section is owed before the first run (A5.2). Why first: before it, nothing about the
   reservoir is claimable on the default loop (KernelTick reach = 0, D-377).
1a. **Default-path restatements (reviewer-2 #9738 R1; D-411 item 2).** Right after D14 lands: every kernel row whose
   charge was measured on the posed path only (D14 s8: D11, D4, D5/D5-PRE, D6, D3) owes an APPEND-ONLY default-path
   restatement. Owner: each row's builder. Before it lands, no row cites a default-path claim.
2. **Phase B `models=` wire (ARC8 draft, #9546/#9593).** Prereq: K landed (it widens K's P3 wire exemption) and D14's
   decision on whether Brain's pool takes `models=` (D14 A3.4). Blocks: K's landing under s7 run2 (D4 PREREG A7.6).
   **DEADLINE (reviewer-2 #9738 R3; closing record 2.2):** if K lands in ARC7, its P3 'wire' exemption expires at the
   closing record of the next pushed arc, ARC8's. Then A2.N-1 REVERTS Phase A unless Phase B's credit-branch commit
   has merged. So Phase B is off the G chain, but missing it by ARC8's record means a revert row. If K is OUT of
   ARC7, this row waits on item 0's K row.
3. **D3 adaptive pool threshold, then D2 criticality mask.** Prereq: D14 (D-411 item 3: D3 Change A waits on D14); D2
   waits on D3 (D-355). Blocks: builder-3 is down until ARC8 (D-420); D3 Change A CHALLENGE F1 #9460 owes a fold;
   reviewer-2 #9218(3). Carry: an adaptive thr RE-BINDS P4b on the pool (D14 A1.1 re-bind clause), so D3 owes the
   carrier before it lands. Slot: beside G1(c). Both are reservoir-dynamics rows and both precede G2/G3's use of the pool.
4. **G1(c)**, then **G2 (T110)**, then **G3 (T111, with G7's T1)**. Plan order. Prereq: D14 (so G3 grows into a
   reservoir that actually ticks); for G3, G2's capacity cell. Blocks: nothing reviewed yet; each needs its own PREREG.
5. **G5 (T113) readout variants, with the D10 re-land inside it.** D10 (the apical return entry for the readout's
   return signal) is a readout-coupling variant. **It re-lands as a FRESH commit under its amended PREREG (D-412 (a)(4);
   reviewer-2 #9738 R4): not a revert of the revert, and not a cherry-pick of the int3 shas a77e0a88 / 53022b35. The
   re-land plan's R1 builds it from the lane hunks as a new commit with a new message; any conflict is new code under
   full review.** Prereq for D10 (ARC8-RELAND-PLAN `98db7fd4cf75`, reviewer-4 GO #9659):
   (a) the revert LANDS WITH ARC7 PUSH UNIT 1 (D-435): 8576b47f on 53895374, gate kernel-prek, before K (reviewer-4 #9883, reviewer-2 #9855/#9863); the old K/D6-based revert row (271db979) is dropped. (b) a PREREG A-section that rebases both pilot arms to ONE ARC8 base before
   any pilot data (plan s3a); (c) reviewer-4 code AGREE on pilot.py after the real-brain selfcheck logs (#9591);
   (d) P3-1 (#9372): Path X (a real engine call site that teaches grown `out` on the posed path, which needs a design
   for the 256-input actor learner meeting the 52-input grown units) OR Path Y (a written restricted claim from reviewer-2
   + the orchestrator before the pilot). Default if neither is ruled: D10 stays on its lane.
6. **G4 (T112) downstream pool arm.** Done except the arm that needs an accepted T109 pool, which D14 + G1(c) supply.
7. **R2 (T103) sleep replay hydration**, which must land before G6. **[OWNER] priority:** T103 is the one open
   prerequisite in the G9 chain outside G; if it is not scheduled, G6 and G9 cannot run.
8. **G6 (T114)** after T103/T104. Owns the growth-vs-pruning size question (sleep-prune bounds growth).
9. **G9 (T117), last.** All arms, S = 8 paired, pre-registered (G-R9). The owner's 10-29 ruling: only a MET G9 = the
   engine done.

**Lanes independent of the G chain (can run in parallel when resources allow):**
- (v5, D-438 item 2) **EAR-CLEAN, then E2-PORT**, back in the parallel lanes: NOT CI1's prerequisite (CI1 uses raw
  frames through D14's projection; a 20-label ear would leak future classes). EAR-CLEAN's PREREG fix draft is
  97ca576d5dc7 (reviewer-4 #9890: B1/B2 real positives, B3 needs a fired top rung, B4 is not a positive). It remains the
  prerequisite for any NEW SHD number from an ear and for E2-PORT (HELD, D-408): the TEST split is spent, and the default ear
  saw dev speakers (D-358).
- **E3.** HELD on wall-time class (D-404), not a null. Prereq: the E3 speed row (#9105). **[OWNER]** whether E3 gets
  host time in ARC8 at all.

- (v15) **CI-REPAIR (PROPOSED; seed CI-REPAIR\SEED.md a8f802db1783, reviewer-3).** GitHub CI has NOT RUN since 2026-08-20: the workflow is disabled manually, and the last run (on daa2a10f) failed on the Python 3.14t self-checks and the test job. So every commit since then, including origin/main 847706a7, has never been through GitHub CI, and the 08-20 failure is not a verdict on today's tree. The row: find the smallest repair at the head, then ONE re-enabled run, read by its own record. Re-enabling the workflow is an owner/orchestrator action. Until CI-REPAIR lands, the local gate stays the gate (D-434).
- (v15) **REPO-WEIGHT-1 (PROPOSED; seed REPO-WEIGHT\SEED.md b711f2d37b6d, g5-reviewer; pins in REPO-WEIGHT\PINS.md 1d7c2b313e1c).** The largest tracked blobs are the write-once campaign pins tools/t079_agency.json (14.8 MB) and tools/t078_attention_schema.json (7.8 MB), plus the companion t078_latents.npz. No test or tool reads them, and their evidence files cite them. The row is the smallest cleanup that keeps each pin re-derivable and its sha cited. ANY removal or history rewrite is the OWNER's decision (P7; destructive git operations are owner-only).
- (v15) **REPO-BRANCHES archive (PROPOSED; plan REPO-BRANCHES\ARCHIVE-PLAN.md v2 1ca3f3cc3a61, builder-2).** 23 stale remote branches (7 early + 14 cloud/* + d1 + claude/int3) get an archive tag each, then deletion. Kept: main, engine-cycle-integration (the owner says what it is) and research/representational-drift-map. DELETION is OWNER-ONLY: the integrator runs the plan's deletion section only after the owner's explicit yes in that session, and nothing is deleted before every archive tag is verified on origin.

**Parked ARC7-OUT rows (reviewer-2 #9738 LOW b: OUT does not mean dropped).** Each waits on its own blocker; the
integrator re-derives each blocker at ARC8 open from the row's ticket and the D-rows:
- **D5-PRE, D5** (kernel; on builder-1's unpushed D11/D4/D5-PRE stack): wait on K (item 0 / s7 run2) and then the
  default-path restatement (item 1a).
- **P5ROUTE v2**: INCONCLUSIVE-BY-INSTRUMENT twice, closed for ARC7 (D-370). v1c runs only in a host-exclusive window.
- **D1, D8**: parked. Their blockers are not restated here; the integrator names them from their tickets at ARC8 open.

## 2. CI1: the class-incremental campaign (ADOPTED by the owner, D-433; ENGINE-ASSESSMENT-1107 s6)

A NEW row, CI1, with its own red register entry G-R10. The PREREG is builder-1's; reviewer-4 is its design-lens reviewer;
the enforcer AGREE is reviewer-2's. Placement (owner D-433; v5 D-438): after D14, BEFORE the plan's G1(c) ... G9 remainder.
Prerequisites: D14 landed (the reservoir ticks by default); (v5) NO EAR: raw frames through D14's projection P (reviewer-4 #9899/#9902, leak tests LT1-LT2; every SHD/SSC number is dev
only, TEST spent, default ear dev-contaminated D-358); a replay baseline at equal neuron count; its own PREREG with a P1
sequential design (looks, alpha spending, futility, cap) and the P8 set (reachable red, a control that is not the method,
per-item attribution, the null path).
**Design-lens consequence of the placement (reviewer-4, to be carried into CI1's PREREG):** CI1 now runs BEFORE G3
(growth) and G6 (sleep-prune bounded size). So CI1 cannot test the assessment's full claim ("rehearsal-free continual
learning WITH BOUNDED GROWTH"); growth-on-demand and sleep-prune are not yet built or credited. CI1's PREREG must scope its
claim to the engine as it stands at its base (D14's default reservoir + the incumbent learners/grower state), state that the
bounded-growth half is owed to a re-run after G3 + G6 (or to G9), and pre-register that re-run as a separate row, not as a
rescoring of CI1's data. Its claim language may not say 'revolutionary' (ENGINE-ASSESSMENT s2, s7).

- **(v11) CI1 scored-path scope (PREREG v5.2 7e4ea252b5fc; D-447 item 2):** 'the learner' = the SCORED path (grower, refit, online readout, scored S_sum, plus any consolidation that writes it). s3.8 rows 7 (episode consolidator), 7b (lake save_episode writes), 7c (self._episodic) and 17 (Brain.buffer) are CANNOT CARRY, disclosed, no switch built; R-L5 = a planted census of their readers (reviewer-4 #10175 B1: counted by function/attribute, line numbers re-derived at the freeze). P arm = presize + l_max through the ONE grower_kwargs dict, the prune switch its precondition.
- **(v12, D-449) CI1 controls (PREREG v5.9 a32d3e35d569):** P_NAIVE (alias P_FLOOR: scoped buffer, UNSCOPED head, growth and prune off, presized to E_SCOPED's MAX calibration peak) is g's floor and R's body; R = P_NAIVE + replay(M); P_SCOPED (growth-attribution twin of E_SCOPED) and P_DEFAULT (E-DEFAULT's twin, presized to E-DEFAULT's own peak) are REPORT-ONLY; ALL arms prune off (D-437). g = (E_SCOPED - P_NAIVE) - 0.5 (R - P_NAIVE); PASS = g alone; ONE VOID rule (upper 80% bound of R - P_NAIVE < 3 pp); FIVE reported single-difference contrasts with fixed readings, never gating. The claim sentence names the three ways E differs from R (head isolation, growth, no rehearsal).
- **(v10, D-444) CI1's calibration VOID clause:** the calibration block REPORTS mean(R-P) and its SD and is VOID only if the
  upper 80% bound of (R-P) is below 3 pp (a point threshold would stop a true 5 pp effect about 19% of the time at SD 4.52 with
  4 seeds). The counted block keeps its VOID floor on the full sample. The leak-inflation plant is R's replay buffer; R and P are
  presized at the MAX of the four calibration peaks.

**(v4) D-437 ruling: CI1 v1 scope and design constraints** (session call by the orchestrator, disclosed to the owner;
reviewer-4 #9874):
- **CI1 v1 configuration:** D14's default reservoir + the default-path grower (NeurogenesisSelfImprove) + NO prune. The
  prune attribution (E-prune) and the size claim are REPORT-ONLY. No second grower or pruner is built for CI1 (P2).
- **CI2 (new row):** the bounded-growth / prune half of CI1, after G3 (growth loop) and G6 (sleep-prune). Its own PREREG;
  it never rescores CI1's data.
- **D1 (binds):** the sample ledger covers EVERY transition the grower refits on (class of each percept from its lake event),
  with a planted red R-L2. Restoring past-class percepts through restore_transitions is either REFUSED in arm E, or the arm
  is labeled E+R (not rehearsal-free).
- **D2 (binds):** the margin is a RULE fixed before the pilot: PASS iff (ACC_final(E) - ACC_final(N)) >= 0.5 x
  (ACC_final(R) - ACC_final(N)), paired per seed; VOID if R - N < 3 pp. The pilot sizes the SD only.
- **D3 (binds):** R := P + replay(M), the same body as E (reservoir + readout + input path), growth OFF, prune OFF.
- **Rulings:** T = 10 tasks x 2 classes (5 x 4 descriptive); M = 20 per class with the curve {0, 5, 20, 100}; a disclosure
  of the replay buffer's bytes vs E's lake bytes; replay of any stored per-episode record = rehearsal.

## 3. Openings that are rows in waiting (not ordered here)

- Brain-wide single-thread ownership at `Brain.tick` (D14 A4.3): **[OWNER]** priority.
- G9-KP-MAGNITUDE (#9538): the 437 KP and D10's own apical KP birth `out` = 10000.0. Pair them with a taught KP.
- D9 RECORD_RE grammar ('+', '1.', '>' unseen; #9381).
- K Phase B debt at recurrent_pool.py:652 (#9427), folded into item 2 above.

## 4. Owner decisions, collected

1. (Not an owner decision unless the record is ambiguous; reviewer-2 #9738 LOW a.) The integrator re-derives G1(c)'s
   status from the tree and the record at ARC8 open, and asks the owner only if that is ambiguous.
2. Schedule R2/T103. It blocks G6, and so G9.
3. ANSWERED (D-433): the class-incremental campaign is adopted as row CI1, placed after D14 (EAR-CLEAN withdrawn as a prerequisite, D-438), before the
   G1(c) ... G9 remainder. The 10-29 ruling (only a MET G9 = engine done) is unchanged.
4. E3: host time in ARC8 or stay HELD.
5. The Brain.tick thread-ownership row: priority.
6. ANSWERED (v14, D-453: 'Yes'; CI-IN OWNER-RULED incl. the live-lake codec change). Was (v11; re-worded v13.1) CI-IN: adopt the PROPOSED CI1 input row (D-441/D-442). Adopting it INCLUDES a LIVE-LAKE journal format change: pack_percept writes a new versioned lossless encoding of the percept x for every brain, the default included (unpack reads both the old and the new versions, so old lakes stay readable). A later revert of CI-IN keeps the READER, so lakes written in the new format stay readable.
7. ANSWERED (v14, D-453: (a)+(b); NULL-RECORD lands + G1C-NEW after CI-IN, seed v2 6e29a32b87bb). Was (v11) G1C disposition (D-446): (a) record only, or (a)+(b) the NEW test on the CI-IN stream.
8. ANSWERED (v14, D-453: the owner-wait exception is GRANTED, scoped to D14). Was (v12) D14 A8.2: after a section-6 NULL, whether switching the default back OFF waits for the owner's answer (D-411 order, A8.2 as written) or the owner pre-approves P8's 'at once' path.
9. ANSWERED (v14, D-453: DELETE after measurement + digests; ONE exemplar lake per arm kept, calibration seed 4_100_001). Was (v12) CI1 cell lakes: delete each throwaway cell lake after its metrics are extracted (the default; peak disk = concurrency x per-cell size), or KEEP them as evidence (the owner's resource call; up to ~5 GB per cell before the encoding).
(D10's Path X/Y is ruled by reviewer-2 + the orchestrator, per #9372, unless they escalate it.)
