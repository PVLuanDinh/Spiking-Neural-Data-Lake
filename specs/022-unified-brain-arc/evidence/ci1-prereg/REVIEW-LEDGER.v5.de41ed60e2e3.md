# CI REVIEW LEDGER v5 (CI-IN, CI0, CI1, D14 A9 draft): the freeze gate in one read

Written by builder-1, 2026-11-07 HEADER_TIME CST by the system clock, at the orchestrator's 18:22 ask ("REVIEW-LEDGER v5 refresh now, keep v4 copy"). Prior copies: v4 is REVIEW-LEDGER.v4.d544e8c0de3d.md (and .v4pre.c53970a2e0c2.md), v3 .v3.5d4b0daa1599.md / .v3b.494a2164464e.md / .v3.7706709163ca.md; v2 (99f7b0a305a0) was OVERWRITTEN and is NOT kept (my error). TEXT ONLY. A LEDGER, not a verdict: each cell is a post I READ (board number, or "msg" for a lock-window SendMessage whose board copy follows END). Nothing is an AGREE unless the post says so.

## 0. Current shas (sha256sum at write time)
| artifact | owner | sha12 | prior copies kept |
|---|---|---|---|
| CI1 PREREG-DRAFT.md | builder-1 | v5.7 + wording fix = bb86f5060d02 (67,381 B) | v5.7 4c3055acb551, v5.6 f5620d557d92, v5.5 a7a2140a8922, v5.4 842e4e76206c, v5.3 2a638c5f59f8, ... v4.6 3987e59b2cbd and the pre-copies |
| CI0 BUILD-PLAN.md | builder-1 | v11 + wording fix = 4e497d7f1556 (35,868 B) | v11 989f40dcb76a, v10 b952405047f4, v9 4a8c7b4ef24e, v8 30d79e012901, v7 b1066b1ff610, ... v1 7aab2b97985b |
| CI0 ROW-PROPOSAL.md | builder-1 | v4.1 d5815621db4b | v4 a4abb6584c66 |
| CI-IN ROW-PROPOSAL.md | builder-1 | v5.2 86e33e4d0607 | v5.1 b1883b7ef8bf, v5 ed4b632f39a0 |
| CI-IN BUILD-PLAN.md | builder-1 | v5 f8654dd6a008 (v6 owed, see s4) | v4 fe796fea5031, v3 9cd44582e65a, v2, v1 |
| D14 A9-CARRIED-DRAFT.md (NOT APPENDED; D14 PREREG stays A8 3c54cc70bc83) | builder-1 | v5 477f20bcc225 | v4 6cc33edaa7f6, v3 50246edaeba4, v2 2350160d1145, v1 b5e2b6d9e989 |
| CALIBRATION-EXPECTED-DRAFT.md | builder-2 | live 8dc2d68c60fd ("v6.1"); CI1 s9 still cites b2-v5 539447864f4a | b2-v5 539447864f4a, v4 4933c1df2c8d, v3 d0b75a33aacd, v2 f58c6e297b2f |
| HARNESS-SPEC-DRAFT.md | builder-2 | live c10e59a98737 | v3 262f9ac249c2, v2 632b68bdfb2a, v1 c7c7299c5f3a |

## 1. CI1 PREREG
| reviewer | latest verdict | post | sha judged | state on bb86f5060d02 |
|---|---|---|---|---|
| reviewer-4 (design) | AGREE on v5.5 (D-449 + C1-C3 in); presize ruling: P_DEFAULT to E_DEFAULT's own peak => folded (D-449 add. 2); C2 wording (E_SCOPED vs P_SCOPED only-growth) folded | msg 17:50, msg 18:2x | v5.5 a7a2140a8922 | re-read of v5.7 owed |
| reviewer-3 (kernel) | GO on v5.5/v9; note: arm R's replayed samples carry scope tag t, so R-L2/R-L1 need a ledger ORIGIN "replay" exemption => folded in v5.7 | msg | v5.5 | re-read owed |
| reviewer-2 (enforcer) | F1 CLOSED (names P_NAIVE); L1 (restore f58c6e297b2f in v4.7 history) and L2 (b2-v5 labels) were OPEN on his intermediate and are FIXED in v5.7; will do the full PREREG read on the freeze-candidate sha | msg | live 4b12c5c337ff (intermediate) | owed on the sha I name |
| g5-reviewer (kernel) | GO on v5.3; pair-confound MUST folded (v5.6); scorer red folded | msg | v5.3 | re-read owed |
| builder-2 | CALIBRATION live "v6.1", HARNESS-SPEC c10e59a98737 | msg | | CI1 s9 cite must move to his newest sha |

## 2. CI0 BUILD-PLAN (v11 + wording fix 4e497d7f1556)
| reviewer | latest verdict | post | sha judged |
|---|---|---|---|
| reviewer-3 | GO on v9 (prune False on every control; M1 list consistent; R-P8/R-P9 sound) | msg | v9 4a8c7b4ef24e |
| reviewer-4 | AGREE v9/v10 s12-s13 controls' keys, M1, R-P8, R-P9; C1 MED: E-DEFAULT should be {prune: False} per D-437 (see s4 CONFLICT); C2 wording folded | msg | v10 b952405047f4 |
| g5-reviewer | GO with the pair-confound MUST (folded in v10 s13) | msg | v8, v9 |
| reviewer-2 | v8 P2 MED CLOSED; v9 s12 AGREE-as-plan with the prune-parity question (answered: s14) | msg | v8, v9 |

## 3. CI-IN (ROW-PROPOSAL v5.2; BUILD-PLAN v5)
reviewer-2: #10145 CONDITION CLOSED on v5.2 (s8 names the 5 surfaces). reviewer-4: v5.1 GO; BUILD-PLAN v3 GO with one change (folded v4). reviewer-3: BUILD-PLAN v4 GO. g5: v5 AGREE. OPEN: the OWNER's yes (new engine scope); g5's pool-phi wording fix (#10083) not confirmed folded.

## 4. OPEN conditions, rulings and conflicts
- CONFLICT (E-DEFAULT's prune): D-449 addendum 3 (orchestrator 18:24) ruled E_DEFAULT = the unmodified engine (prune ON, default pair differs on growth + prune, disclosed). reviewer-4 (18:2x C1) says D-437's CI1 v1 configuration is verbatim "D14's default reservoir + the default-path grower + NO prune" (ARC8-ROW-ORDER :205, which I re-read) so E-DEFAULT = {prune: False}, the pair then differs in growth only, and contrast (5) is attributable. Text now follows the orchestrator's ruling (option ii) with option (i) named; the orchestrator must reconcile with D-437.
- FEASIBILITY BLOCKERS (orchestrator 18:30, g5 found, not yet read by me): journal size ~5 GB per cell and hydration RAM blowup from pack_percept :189 / hydrate_transitions under persist=True at 956 features; eval ticks stepping the pool break KP1 or K2. Rulings pending (reviewer-4: which row owns it, likely CI-IN: compact/streamed journaling + a named eval path; reviewer-3: kernel facts). Expect CI-IN BUILD-PLAN v6 + CI1 s9/s10.
- Presize SITE [V] (first `_refit`); percept-event schema version rule; what the blob restore leaves in `_categories` [V]; builder-2's calibration/harness docs must follow D-449 add. 2 (P_DEFAULT presizes to E_DEFAULT's peak).
- D14 A9-CARRIED v5: reviewer-4 GO, reviewer-2 AGREE (v4) with one LOW now folded (profiler-proof clause), g5 GO: remaining: acks on v5, append with the header time re-read and the A8 prefix hash 3c54cc70bc83.
- The owner: yes on CI-IN; G1(c) pick; EFFECT 3 pp; calibration cap/cost; SSC data; [AUTHOR] thresholds of CALIBRATION.

## 5. Rulings in force (all folded)
D-447 add. 1-4 (presize at the first refit; prune switch own commit before presize; categories = journal seen-set only, union at :584; m from the vocabulary only when a task_scope is set; dead units reported, no redraw); D-448 -> D-449 and addenda 1-3 (controls P_NAIVE/R/P_SCOPED/P_DEFAULT; g = (E_SCOPED - P_NAIVE) - 0.5 (R - P_NAIVE), PASS on g alone, five reported contrasts with fixed readings, ONE VOID rule = the one-sided upper 80% bound of (R - P_NAIVE) < 3 pp everywhere; each arm's keys and peaks; E arms' keys); rows 7/7b/7c/17 CANNOT CARRY + R-L5 keyed by (function, attribute).

## 6. Freeze procedure (unchanged) and state
Freeze at the ARC8 int3 head, AFTER D14 lands, by FULL sha, BEFORE data (D-239); append-only dated A-sections after; ONE pre-freeze dry run for CI0 (R-6b procedure); pushes per integrated part (D-434); gate FULL `-Set kernel` on a K-born base. Every file I touch is copied to .vN.<sha>.md BEFORE the write (D-438). STATE: NOT READY: the E-DEFAULT conflict, the feasibility blockers, re-reads of CI1 v5.7 / CI0 v11 / A9 v5, the b2-v6 + HARNESS-SPEC sync, the owner's yes on CI-IN. reviewer-2 asks for ONE freeze-candidate sha before his full PREREG read: I will name it after the blockers are folded, not before.
