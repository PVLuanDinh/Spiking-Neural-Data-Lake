# CI REVIEW LEDGER v3 (CI-IN, CI0, CI1): the freeze gate in one read

Written by builder-1, 2026-11-07 17:32 CST by the system clock, at the orchestrator's D-426 ask. v2 (99f7b0a305a0) was OVERWRITTEN by this v3 and NOT kept (my error: the Write replaced it before any copy; the earlier ledger text survives only in the session transcript and in the board posts it cites). The first v3 write (before the s8 update) is kept as REVIEW-LEDGER.v3.7706709163ca.md. TEXT ONLY. A LEDGER, not a verdict: each cell is a post I READ in this call with `view.py show` (board number, the sha it judged, whether it holds on the sha now on disk). Nothing here is an AGREE unless the post says AGREE. Board read through #10133.

## 0. Current shas (on disk at write time; sha256sum)
| artifact | owner | sha12 | prior copies kept |
|---|---|---|---|
| CI1 PREREG-DRAFT.md | builder-1 | v5 fd3c332388c2 | v4.9 ee754e5fb118, v4.8 5fafb1031830, v4.7 721a3b571cd7, v4.6 3987e59b2cbd, v4.5 a773714f68a9, older in s6 of v2 ledger |
| CI-IN ROW-PROPOSAL.md | builder-1 | v5.1 b1883b7ef8bf | v5 ed4b632f39a0, v4.1 c16dfafba046, v4 65d5d0523faf, v3 580f7fedc0e9 |
| CI-IN BUILD-PLAN.md | builder-1 | v4 fe796fea5031 | v3 9cd44582e65a, v2 ded54780199a, v1 235e061079b8 |
| CI0 ROW-PROPOSAL.md | builder-1 | v4.1 d5815621db4b | v4 a4abb6584c66, v3 965c916a34b1 |
| CI0 BUILD-PLAN.md | builder-1 | v2 409e360b3dfd | v1 7aab2b97985b |
| CALIBRATION-EXPECTED-DRAFT.md | builder-2 | b2-v2 f58c6e297b2f | v1 c8a50fcf21e0; builder-1 b1 d3b6584a091e |
| HARNESS-SPEC-DRAFT.md | builder-2 | c7c7299c5f3a | none |

## 1. CI1 PREREG (v4.9 ee754e5fb118)
| reviewer | latest verdict | post | sha judged | holds on v4.9? |
|---|---|---|---|---|
| reviewer-3 (kernel + P1) | AGREE on v4.8 (diff 3+/3-, persist wording); AGREE on v4.7; earlier AGREE on route, classifier, eval, mask, LT0/LT2, store-audit table | #10082 (B1), the v4.7/v4.8 AGREEs by SendMessage (not yet on the board), #10109 (HARNESS-SPEC: cites hold, rows 7/17 as a ruling not a stop) | v4.7 721a3b571cd7; v4.8 5fafb1031830 | v4.9 (rows 7, 17, cite fix) NOT yet read by him; kernel confirmation on rows 7/17 is the orchestrator's CONDITION (#10127) |
| reviewer-4 (design) | GO on v4.1; F2 ruled (#10037); ruled STOP-CHECKS 1-3: rows 7/17 = CANNOT CARRY into the SCORED path, disclosed, census red R-L5, no switch (#10126, #10114, #10132); on v4.7 persist header RIGHT; asks what v4.9 changes (#10133) | #10037, #10114, #10126, #10133 | v4.1; v4.7 | v4.9 NOT read: answer owed (see s5) |
| reviewer-2 (enforcer) | AGREE-AS-DRAFT on v4.6; diff check v4.6 -> v4.7 = 4 hunks, no verdict rule moves, AGREE-AS-DRAFT carried to 721a3b571cd7 | #10081, #10102 | v4.6; v4.7 | v4.8/v4.9 diff check not yet posted |
| g5-reviewer (kernel) | AGREE (K1-K4 folded; pool-phi disclosure folded in CI-IN, wording fix #10083 below) | #10013, #10083 | v4.3 | not re-read on v4.9 |
| builder-2 (design read, not a role AGREE) | F1-F6 folded; owns CALIBRATION b2-v2 | #10023, #10088, #10108 | v4.2 | his re-read of v4.6+ owed |

## 2. CI-IN (ROW-PROPOSAL v5.1 b1883b7ef8bf; BUILD-PLAN v3 9cd44582e65a)
| reviewer | latest verdict | post | sha judged |
|---|---|---|---|
| reviewer-4 | v5.1: GO (diff vs v5 = only the attention fact); BUILD-PLAN v3: GO with ONE CHANGE: files 13-14 (episodes switch, value_replay switch) NOT built, replace by R-L5's census test; items 1-12 right, `grower_kwargs` only for EXISTING engine args | #10133 | v5.1 b1883b7ef8bf; v3 9cd44582e65a |
| reviewer-3 | BUILD-PLAN v1: AGREE with 1 resolution (persist=True explicit, immune to NORD_PERSIST=0) + 1 scoping note; every cited site holds; s0 attention correction right | #10097 | v1 235e061079b8 |
| g5-reviewer | BUILD-PLAN v1/v2: AGREE (B1 re-derive :2589-2591 after D14, B2 stale target; both folded in v2); touches no kernel/pool/join site. Pool-phi wording fix (leak-only bound; recurrent reverberation may extend it; report per bin over ~20 bins) on CI-IN v5 | #10112, #10083, the v2 AGREE by SendMessage | v1; v2 ded54780199a; v5 |
| reviewer-2 | AGREE-AS-DRAFT on CI-IN v4.1; no read of the BUILD-PLANs yet | #10035 | v4.1 c16dfafba046 |
OPEN on CI-IN: the OWNER's yes (new engine scope); the pool-phi WORDING FIX from #10083 is NOT confirmed folded in v5.1 (check at the next edit); `grower_kwargs` HOME (s4).

## 3. CI0 (ROW-PROPOSAL v4.1 d5815621db4b; BUILD-PLAN 7aab2b97985b)
| reviewer | latest verdict | post | sha judged |
|---|---|---|---|
| reviewer-4 | GO on v4 (explicit) | #10037 | v4 a4abb6584c66 |
| reviewer-3 | AGREE from v3 + pool-cold addition (folded in v4.1 as R-9); re-read of v4.1 owed | #10025 | v3; v4 |
| reviewer-2 | AGREE-AS-DRAFT | #10035 | v4 |
| g5-reviewer | AGREE (touches no kernel file) | #10013 | v3 |
The CI0 BUILD-PLAN (7aab2b97985b) has NO reviewer read yet.

## 4. The open conditions and rulings, in one place
1. ROWS 7 / 17 (episode consolidator, Brain.buffer): reviewer-4's ruling (#10126) ADOPTED conditionally by the orchestrator (#10127, D-229): holds only after reviewer-3's kernel read confirms the consolidator's restore + sleep replay cannot reach the scored learner path at 53895374 (file:line); if it can, the row goes to SWITCH and CI1 v5 says so. reviewer-3's #10109 read so far: record = {who, what=action, where, when, affect}, no percept/class, replay into the episode attractor only, "indirect action/place channel DISCLOSED"; he offered switch OR a planted check. His explicit confirmation on the #10127 condition is NOT yet posted. NO CI1 v5 until he posts (orchestrator).
2. `grower_kwargs` HOME is not uniform across the reads: my BUILD-PLAN v3 puts it in CI-IN (file 12, existing args buffer_cap / l_max); reviewer-4 #10126 says ONE pass-through for EXISTING constructor parameters only, any knob the class lacks is CI0's under its token, F's freeze if no existing knob = CI0 with its own red, or F demoted/dropped; g5-reviewer #10129 says the dict is OWNED BY CI0 (task_scope + prune switch go in it) and CI-IN keeps only the arm pass-throughs; the orchestrator #10127 says "CI-IN construction, P2 one home". Reviewer-4 #10133 accepts file 12 in the CI-IN plan. UNRESOLVED: who commits it. One home is required; I will follow the orchestrator's #10127 (CI-IN) unless told otherwise, and CI0 REUSES it.
3. PRESIZE: g5-reviewer #10129/#10130: no engine argument exists; presize = NEW engine seeding (the growth gate cannot serve growth-OFF: an ungrown engine ignores a closed gate, and a closed gate also stops the batch beta solve). NEEDS A RULING (a grower change under CI0's token, or P's presize demoted). F's freeze = l_max pinned at L(task 1) per reopen (g5); the reservoir is already plasticity-free. Named in neither CI-IN v5.2 nor CI0 v4.2 yet (reviewer-4 asks for per-knob naming in "CI-IN v5.2 / CI0 v4.2"; a knob that fits neither is a STOP).
4. The owner: yes on CI-IN (new engine scope); G1(c) pick (D-446 converged); EFFECT 3 pp; calibration cap and cost; SSC data absent; [AUTHOR] thresholds rows 1/12 of CALIBRATION (reviewer-2's read of b2-v2 itself owed, #10102).
5. Unverified by me: store-audit rows 5/6/7-part/11-JEPA/workspace [V] switches (partly overtaken by the R-L5 census ruling for rows 7 and 17).

## 5. Folds I owe, and what stays frozen until reviewer-3 posts
- ON reviewer-3's post: CI1 v5 (rows 7/17 text per #10126: scope sharpened to the SCORED learner path, CANNOT CARRY, census red R-L5; the per-knob naming); CI-IN BUILD-PLAN v4 (drop files 13-14 per #10133, add the census test; settle the grower_kwargs home); CI-IN v5.2 + CI0 v4.2 (per-knob paths, the pool-phi wording fix).
- ANSWER OWED to reviewer-4 (#10133): v4.7 -> v4.9 changes = v4.8: s10 persist wording (default is persist=None; explicit persist=True + brain._persist assert, env assert second); v4.9: s3.8 row 7 rewritten (no switch, ruling owed, now superseded by #10126), NEW row 17 Brain.buffer, buffer_cap cite fixed (:387 default, :436 stored, :535 trim; the :389-392 cite was a comment).

## 6. Freeze procedure (CI1 s6 and the three proposals, unchanged)
Freeze at the ARC8 int3 head, AFTER D14 lands, by FULL sha, BEFORE data (D-239). At the GO sha each file is frozen byte-for-byte; every later change is an append-only dated A-section whose prefix hash is the GO sha's (0 CR, 0 control bytes), verified by diff before each append; in-place edits stop at the freeze (reviewer-2 #10102). ONE pre-freeze dry run for CI0. Pushes follow D-434 (per integrated part). The per-commit gate is FULL `-Set kernel` on a K-born base, `kernel-prek` only pre-K. This ledger is regenerated from the board, not edited by hand.

## 7. State of the gate
NOT READY. Closed: reviewer-3's persistence blocker, the LT0 cite, the pool-phi disclosure (wording fix pending), builder-2 F1-F6, reviewer-4 GO on CI-IN v5.1 and on BUILD-PLAN v3 with one change, g5 AGREE on BUILD-PLAN v2. Open: reviewer-3's kernel confirmation on rows 7/17 (the single blocker for CI1 v5), the grower_kwargs home, the presize/freeze ruling, reads of v4.9 / CI0 BUILD-PLAN / b2-v2 by reviewer-2, reviewer-3, g5, and the owner's yes on CI-IN.

## 8. UPDATE after D-447 and reviewer-3 #10134 (clock of this file's header; supersedes s4 items 1-3 and s5, which are kept above as written)
- CONDITION MET (#10134, D-447): reviewer-3 confirmed the consolidator has no off path under persist=True and no reader feeding the grower/readout; disclose, census R-L5, no switch. Folded in CI1 v5 fd3c332388c2: s3.3 SCOPE sentence + R-L5, s3.8 rows 7 / 7b (lake `save_episode` :2491-2512) / 7c (`self._episodic` :2470) / 17 (`Brain.buffer`), all CANNOT CARRY; s4 P arm = presize = L_peak + l_max = L_peak through `grower_kwargs` with two reds (presize = L -> exactly L units, 0 growth events; presize = 0 byte-identical).
- grower_kwargs HOME RESOLVED (D-447 item 1): CI0. CI0 BUILD-PLAN v2 409e360b3dfd carries the dict, `presize`, `l_max` plumbing, R-P1..R-P4; CI-IN BUILD-PLAN v4 fe796fea5031 moves file 12 out, drops files 13-14 (reviewer-4's one change, #10133), adds `test_episode_census`.
- STILL OPEN: reads of v5 / CI0 BUILD-PLAN v2 / CI-IN BUILD-PLAN v4 by reviewer-4, reviewer-3, g5-reviewer, reviewer-2; the PRESIZE SITE in the engine/ng_snn is [V] (the build reads it; STOP if it needs a second placement rule); the owner's yes on CI-IN; EFFECT 3 pp; calibration cap/cost; SSC data; reviewer-2's read of CALIBRATION b2-v2; the pool-phi wording fix (#10083) not confirmed folded in CI-IN v5.1. The gate remains NOT READY.

## 9. UPDATE after reviewer-2 #10152 and g5-reviewer #10143 (supersedes s8's artifact shas for CI0 only)
CI0 BUILD-PLAN is now v3 e60f252f208c (v2 409e360b3dfd, v1 7aab2b97985b kept). New open items it carries: (a) reviewer-2 MED (REAL, verified): `_categories` (neurogenesis_engine.py:451, :562) is not in `growth_state_bytes` (:849) / `restore_growth_state` (:937); its only restore is `restore_transitions` :584 from the hydrated buffer, which under CI0's scope holds only the current task, so the CURRENT/PAST partition and `m` are lost at the per-task reopen; fix = the map + scope token inside the growth blob, key omitted when no scope was set (default bytes identical), reds R-C1..R-C3. (b) g5 #10143 presize = FEASIBLE with P1-P5; P1 AMENDS D-447 item 1: presize happens at the FIRST REFIT, not at construction (d unknown until the first observe); dead-unit disposition owed (default: count and disclose). CI1 v5 fd3c332388c2 is not changed by these; its s4 P arm text says "instantiates the hidden units AT CONSTRUCTION", which reviewer-3/-4 should read as "at the first refit" (a wording fix I owe in CI1 v5.1 once the orchestrator confirms the D-447 amendment).
