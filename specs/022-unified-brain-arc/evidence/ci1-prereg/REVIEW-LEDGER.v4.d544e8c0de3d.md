# CI REVIEW LEDGER v4 (CI-IN, CI0, CI1, D14 A9 draft): the freeze gate in one read

Written by builder-1, 2026-11-07 17:45 CST by the system clock, at the orchestrator's 17:55 ask. Prior copies: v3 (5d4b0daa1599) is REVIEW-LEDGER.v3.5d4b0daa1599.md, its s9 update is REVIEW-LEDGER.v3b.494a2164464e.md, the first v3 write is .v3.7706709163ca.md; v2 (99f7b0a305a0) was OVERWRITTEN and is NOT kept (my error, disclosed in v3). TEXT ONLY. A LEDGER, not a verdict: each cell is a post I READ (board number, or "msg" for a quiet-window SendMessage whose board copy comes after END) and the sha it judged. Nothing here is an AGREE unless the post says so.

## 0. Current shas (sha256sum at write time)
| artifact | owner | sha12 | prior copies kept |
|---|---|---|---|
| CI1 PREREG-DRAFT.md | builder-1 | v5.4 842e4e76206c | v5.4pre3 d5eb5907fa1c, v5.4pre2 dc986de7dbe6, v5.4pre 647b65d69060, v5.3 2a638c5f59f8, v5.2 7e4ea252b5fc, v5.1 bc93fa8eb4f0, v5 fd3c332388c2, v4.9 ee754e5fb118, v4.8 5fafb1031830, v4.7 721a3b571cd7, v4.6 3987e59b2cbd |
| CI-IN ROW-PROPOSAL.md | builder-1 | v5.2 86e33e4d0607 | v5.1 b1883b7ef8bf, v5 ed4b632f39a0 |
| CI-IN BUILD-PLAN.md | builder-1 | v5 f8654dd6a008 | v4 fe796fea5031, v3 9cd44582e65a, v2 ded54780199a, v1 235e061079b8 |
| CI0 ROW-PROPOSAL.md | builder-1 | v4.1 d5815621db4b | v4 a4abb6584c66 |
| CI0 BUILD-PLAN.md | builder-1 | v8 30d79e012901 | v7 b1066b1ff610, v7pre2 35518776ff48, v7pre 01b1b6bcb6ed, v6 4eeee4e17316, v5 45bc9d4c400f, v5-two-paths b71369dc8f6a, v4 ffac5acfd96c, v3 e60f252f208c, v2 409e360b3dfd, v1 7aab2b97985b |
| D14 A9-CARRIED-DRAFT.md (NOT APPENDED; D14 PREREG stays A8 3c54cc70bc83) | builder-1 | v3 50246edaeba4 | v2 2350160d1145, v1 b5e2b6d9e989 |
| CALIBRATION-EXPECTED-DRAFT.md | builder-2 | b2-v5 539447864f4a | b2-v4 4933c1df2c8d, b2-v3 d0b75a33aacd, b2-v2 f58c6e297b2f, v1 c8a50fcf21e0 |
| HARNESS-SPEC-DRAFT.md | builder-2 | v3 262f9ac249c2 | v1 c7c7299c5f3a |

## 1. CI1 PREREG
| reviewer | latest verdict | post | sha judged | state |
|---|---|---|---|---|
| reviewer-3 (kernel + P1) | AGREE on s3.8 (rows 3, 7b incl. fallback :3626-3631, caller :4668, writer :6022); persistence AGREE (v4.8) | msg, #10202, #10174 | v5.3 2a638c5f59f8 | D-448 text and the s4/s5 edits not yet read |
| reviewer-4 (design) | AGREE on the v5.3 fold; L1 (:4287), L2 (stale bracket), B1 MED (census by symbol) FOLDED in v5.4; dead-unit redraw request OVERRULED by D-447 add. 4 | msg | v5.3 | v5.4 re-read owed |
| reviewer-2 (enforcer) | AGREE-AS-DRAFT carried to v4.7 | #10081, #10102 | v4.7 721a3b571cd7 | diff check of v5.x owed |
| g5-reviewer (kernel) | GO on v5.3 (the 7-17 site list now carries every site of his grep) | msg | v5.3 | D-448 text re-read owed |
| builder-2 (design read, not a role AGREE) | CALIBRATION b2-v4 encodes D-448 (cases 2.14a P_SCOPED, 2.14b P_DEFAULT); his two OPEN items ANSWERED by the D-448 addendum folded in v5.4 (g's P and R's body = P_SCOPED; each P presizes to its own pair's peak) | msg | v5.2 | HARNESS-SPEC v3 follows D-448? not checked by me |

## 2. CI-IN (ROW-PROPOSAL v5.2 86e33e4d0607; BUILD-PLAN v5 f8654dd6a008)
| reviewer | latest verdict | post | sha judged |
|---|---|---|---|
| reviewer-4 | ROW v5.1 GO; BUILD-PLAN v3 GO with ONE change (files 13-14 not built) FOLDED in v4 | #10133 | v5.1; v3 |
| reviewer-3 | BUILD-PLAN v4 GO from the kernel lens (the census site list moved to CI1 s3.8: folded v5) | #10174, #10097 | v4; v1 |
| g5-reviewer | BUILD-PLAN v2 AGREE; v5 AGREE (B1/B2) | #10112, #10204 | v2; v5 |
| reviewer-2 | AGREE-as-plan (v3) WITH ONE CONDITION (#10145, D-239): every engine parameter the plan adds must be named in the CI-IN PREREG text before the freeze | #10145 | BUILD-PLAN v3 |
#10145 CONDITION, ANSWER (the orchestrator's 17:55 question): of the three names it listed, `grower_kwargs` MOVED to CI0 (D-447) and `episodes=` / `value_replay=` are NOT BUILT (D-447, reviewer-4 #10133), so those three are overtaken in plan v5; but ROW-PROPOSAL v5.1 did NOT name `set_class_target` / `_grower_target` / `break_chain` (0 hits). They are NAMED NOW in ROW-PROPOSAL v5.2 s8 together with `percept_source`, `learner_dim` and `attention`, each with its red. So the condition is FOLDED in v5.2 as an append; reviewer-2's re-read is owed.
OPEN on CI-IN: the OWNER's yes (new engine scope); g5's pool-phi wording fix (#10083, leak-only bound) NOT confirmed folded.

## 3. CI0 (ROW-PROPOSAL v4.1 d5815621db4b; BUILD-PLAN v8 30d79e012901)
| reviewer | latest verdict | post | sha judged |
|---|---|---|---|
| reviewer-3 | v6: CHALLENGE, 3 items (R-C3 not red on the parent; seen-set membership; M1 breaks R-0 at scope None): all FOLDED in v7 s11 | msg | v6 4eeee4e17316 |
| reviewer-4 | v5/v6 AGREE on the seen-set ruling, M1, R-9 structural; ONE MED (gate default identity on the scope token) FOLDED in v7; redraw request OVERRULED | msg | v5, v6 |
| g5-reviewer | v6 AGREE on M1 as folded, ONE MUST challenge (R-0 false at scope None) FOLDED in v7 | msg | v6 |
| reviewer-2 | v7: AGREE-as-plan + P2 MED (blob map and seen-set are two stores of one fact) FOLDED in v8 (s7a dropped) | via orchestrator 18:03 | v7 01b1b6bcb6ed |
OPEN on CI0: reads of v8; the PRESIZE SITE [V] (first `_refit`, ng_snn); the percept-event schema version rule; what the blob restore leaves in `_categories` [V]; D-448 keys (P_scoped / P_default) in `grower_kwargs` (v7 s11 item 7).

## 4. D14 A9-CARRIED-DRAFT v3 50246edaeba4 (NOT APPENDED)
reviewer-4: GO-with-2, A9.3 RULED (a) disclosure only (C1 the P4b sentence, C2 the history-free-stream context, the lane path) FOLDED in v2. reviewer-2: AGREE as D-239 text (via orchestrator 18:03). g5-reviewer: KERNEL GO with one SHOULD (what KP1 certifies about form: TI == KT - 1 holds only if the KernelTick is never rebuilt, so a pass certifies the carried form structurally) FOLDED in v3, plus a cc note for reviewer-2 that the triage line's prose "stream length and pool width are fixed by the design" is loose (ticks is a parameter; apply_join exists unwired) -- that wording belongs in the triage file, not A9. Append only with the header time re-read from the clock and the A8 prefix hash 3c54cc70bc83 proven.

## 5. Rulings and conditions in force, and what they cost
- D-447 add. 1-4: presize at the FIRST refit; prune switch its own commit before presize; categories = journal seen-set ONLY (no blob), union at :584; seen-set joins only `out_of_scope`-refused events; `m` from the vocabulary only when a task_scope is set; R-C3 = scoped hydration WITHOUT the seen-set (planted); dead/constant presized units REPORTED, no redraw. All in CI0 v7/v8.
- D-448 and its addendum: P inherits the FULL scope configuration of its paired E arm. The g-contrast's P and R's body are P_SCOPED; P_DEFAULT is E-DEFAULT's twin for the calibration and attribution report only; each P presizes to its own pair's peak. In CI1 v5.4 s4/s4.1/s5. THREE CONSEQUENCES FLAGGED, not decided by me, ruling owed (orchestrator / reviewer-4) before the freeze: (i) R_scoped's replay cannot update frozen past columns, so R may collapse onto P and the VOID floor can fire by construction; (ii) neither P is a naive floor with forgetting; (iii) the claim sentence must change to "parameter-isolated head, no rehearsal" vs "same head, with replay".
- Rows 7 / 7b / 7c / 17 CANNOT CARRY + the R-L5 census keyed by (function, attribute), line numbers re-derived at the freeze: in CI1 v5.4.
- The owner: the yes on CI-IN; the G1(c) pick; EFFECT 3 pp; calibration cap/cost; SSC data; the [AUTHOR] thresholds of CALIBRATION.

## 6. Freeze procedure (unchanged) and state
Freeze at the ARC8 int3 head, AFTER D14 lands, by FULL sha, BEFORE data (D-239); each file frozen byte-for-byte at the GO sha; later changes are append-only dated A-sections whose prefix hash is the GO sha's (0 CR, 0 control bytes), diffed before each append; in-place edits stop at the freeze. ONE pre-freeze dry run for CI0 (the R-6b procedure, BUILD-PLAN s8). Pushes per integrated part (D-434); gate set FULL `-Set kernel` on a K-born base, `kernel-prek` only pre-K. Every file I touch is copied to its .vN.<sha>.md BEFORE the write (D-438; two breaches today, ledger v2 and CI1 v1). STATE: NOT READY: the D-448 consequences, the re-reads of CI1 v5.4 / CI0 v8 / CI-IN ROW v5.2 / A9 v3, reviewer-2's read of CALIBRATION b2-v5, the owner's yes on CI-IN.
