# CI REVIEW LEDGER v7: the FREEZE-CANDIDATE round (CI1, CI0, CI-IN, D14 A9 draft)

Written by builder-1, 2026-11-07 18:09 CST by the system clock, at the orchestrator's D-450 addendum 5 go. Prior copies: v5 is REVIEW-LEDGER.v5.de41ed60e2e3.md, v4 .v4.d544e8c0de3d.md, v3 .v3.5d4b0daa1599.md (and the v3b / v3 / v4pre side copies); v2 (99f7b0a305a0) was OVERWRITTEN and is NOT kept (my error). TEXT ONLY. A LEDGER, not a verdict. Each cell is a post I READ (board number, or "msg" for a lock-window SendMessage whose board copy follows END).

## 1. THE FREEZE-CANDIDATE LIST (one sha per document; reviewer-2 reads THESE ONLY)
| document | owner | freeze-candidate sha12 | bytes | prior copies kept |
|---|---|---|---|---|
| CI1 PREREG-DRAFT.md | builder-1 | v5.15 3bed53c1529d | 73617 | v5.14 3e328607ed96 (the held read set), v5.13 379751510d35, v5.12 15902d279227, v5.11 c0c580808941, v5.10 70230bbb98d0 and every earlier version |
| CI0 BUILD-PLAN.md | builder-1 | v18 aafd96282dc9 | 46784 | v17 ecbdf53789bf (the held read set), v16 fd9da620bf08, v15 f57c51a792ed, v14 5e5f1c7ef9d5, v13 862fd5b8ed02 ... v1 7aab2b97985b |
| CI0 ROW-PROPOSAL.md | builder-1 | v4.1 d5815621db4b | | v4 a4abb6584c66 |
| CI-IN BUILD-PLAN.md | builder-1 | v6q 8a4502e9c894 | 29747 | v6p cf6c3b479508, v6o 7e0b35a24608 (the held read set), v6n b4e0bceb5273 (kept as a file), v6m 1a0f4ea2b84d, v6l b6a0e5f667de (the boot-read owner split), v6k a3496df8c842, v6j fea98baed80c ... v1 |
| CI-IN ROW-PROPOSAL.md | builder-1 | v5.5 ec596f083b7c | 26023 | v5.4 4ee671b6323c, v5.3 0c979893e67a (the held read set), v5.2 86e33e4d0607, v5.1 b1883b7ef8bf |
| D14 A9-CARRIED-DRAFT.md (NOT APPENDED; D14 PREREG stays A8 3c54cc70bc83) | builder-1 | v6 7ded701c3182 | 11,120 | v5 477f20bcc225 ... v1 |
| PAIRED: CALIBRATION-EXPECTED-DRAFT.md | builder-2 | b2-v7.2 3b6d53458026 (FROZEN, D-451) | 27084 | b2-v6.x and earlier |
| PAIRED: HARNESS-SPEC-DRAFT.md | builder-2 | v8 CLEAN 6b4ffd455d84 (HELD per D-451 addendum FINAL; builder-2 moves it live) | 30365 | v7.4 638d6febe889, v7.3 e472d6a9fa79 ... v1 |
CI1 s9 cites CALIBRATION 3b6d53458026 and HARNESS-SPEC 6b4ffd455d84 (done in v5.14). reviewer-2: read each file at exactly these shas; if any file moves, I re-name it here.

## 2. Verdicts on (or carried to) the candidates
| document | reviewer | latest verdict | post | sha judged |
|---|---|---|---|---|
| CI1 | reviewer-3 | GO v5.10 (kernel); LOW (E-DEFAULT label) folded in v5.9 | msg | v5.10 70230bbb98d0 |
| CI1 | reviewer-4 | AGREE v5.5 + journal/eval folds on v5.8 | msg | v5.8 8b41882600be |
| CI1 | g5 | GO v5.3; pair-confound MUST folded | msg | v5.3; reads of v5.11 owed |
| CI1 | reviewer-2 | L1/L2/F1 closed; full read owed on the candidate | msg | live 8b41882600be |
| CI0 BUILD-PLAN | reviewer-3 | GO v13 (decode-and-discard) | msg | v13 862fd5b8ed02 |
| CI0 BUILD-PLAN | g5 | GO v13 | msg | v13 |
| CI0 BUILD-PLAN | reviewer-4 | AGREE v12d (two-pass lazy decode final) | msg | v12d 0c4f485f4920 |
| CI0 BUILD-PLAN | reviewer-2 | v8 P2 CLOSED; v9 AGREE-as-plan; v13/v14 diff owed | msg | v9 4a8c7b4ef24e |
| CI-IN BUILD-PLAN | reviewer-3 | GO v6k (superseded bullets marked); v6l changes only the boot-read owner sentence | msg | v6k a3496df8c842 |
| CI-IN BUILD-PLAN | reviewer-4 | AGREE v6g (one decision rule) | msg | v6g 65abedac3671 |
| CI-IN BUILD-PLAN | g5 | GO v6f/v6i (encoding item, split asserts) | msg | v6f, v6i |
| CI-IN ROW-PROPOSAL | reviewer-2 | #10145 CONDITION CLOSED on v5.2; v5.3 s9 append owed | msg | v5.2 86e33e4d0607 |
| D14 A9 | reviewer-4 | GO v4 (A9.3 ruled (a)); fed-AND-carried sentence supplied by him is in v6 | msg | v4 |
| D14 A9 | reviewer-2 | AGREE v4; v6 diff owed | msg | v4 6cc33edaa7f6 |
| D14 A9 | g5 | KERNEL GO v4 (A9.2b faithful) | msg | v4 |
| CALIBRATION / HARNESS-SPEC | reviewer-3/-4/-2 | reads of b2-v7 and v7.4 pending (per the orchestrator) | | |

## 3. What changed since the v5 ledger (all folded, all in the candidates)
D-450 add. 3 (planted B in EVERY process, unconditional "- 1": KT_train - 1 == 8 x P_feed, KT_eval == 8 x P_eval, TI == KT - 1, P_feed > 0 or VOID); D-450 add. 5 (the boot-read contingent change splits by FILE: reader = CI-IN, hydration pass-2 fetch by handle = CI0, one shared receipt digest, both contingent on the measured peak RSS at the last task's reopen > 4 GB); reviewer-3's decode-and-discard pass 1 with two new R-H1 records; the pre-registered encoding measure (A zlib / B byte-plane shuffle then zlib, ratio over stored base64 text totals, adopt reads only the 1,000 CI-IN percepts, >= 10x or STOP); CI-IN ROW v5.3 s9 (class_scores, the eval step, the codec); E-DEFAULT = default-path grower with prune off; A9 v6.

## 4. Still open (none of it is a build licence)
- The OWNER's yes on CI-IN (new engine scope); the G1(c) pick; EFFECT 3 pp; calibration cap/cost; SSC data; the [AUTHOR] thresholds of CALIBRATION.
- The presize SITE [V] (first `_refit`); the percept-event schema version rule; what the blob restore leaves in `_categories` [V]; the BinLog offset [V] (only if the boot-read change fires).
- g5's pool-phi wording fix (#10083, leak-only bound) is NOT confirmed folded in CI-IN ROW; I did not edit s4.
- reviewer-2's full enforcer read of the candidates; reads of CALIBRATION b2-v7 / HARNESS-SPEC v7.4 by the three reviewers.

## 5. Freeze procedure (unchanged) and state
Freeze at the ARC8 int3 head, AFTER D14 lands, by FULL sha, BEFORE data (D-239); each file frozen byte-for-byte at the GO sha; later changes are append-only dated A-sections whose prefix hash is the GO sha's (0 CR, 0 control bytes), diffed before each append. ONE pre-freeze dry run for CI0 (the R-6b procedure). Pushes per integrated part (D-434); gate FULL `-Set kernel` on a K-born base. Every file I touch is copied to its .vN.<sha>.md BEFORE the write (D-438). STATE: CANDIDATES NAMED; NOT READY TO FREEZE until reviewer-2's read and the owner's yes on CI-IN.

## 7. UPDATE (D-452 WRAP; ledger v7): after the ONE re-cut
- reviewer-3 (kernel read of the re-cut): CI1 v5.15 3bed53c1529d GO; CI0 BP v18 aafd96282dc9 GO; CI-IN ROW v5.4 / BP v6p: ONE BLOCKER (the v1 tag must contain a character outside the base64 alphabet, e.g. "v1:", so the parent's `unpack_percept` :195-203 raises; "loud" = a counted named refusal in `transition_refusals`; planted red: a v1 string fed to the parent's `unpack_percept` returns None, including a payload whose zlib length equals 8 x width). FOLDED as a pure append: CI-IN ROW v5.5 ec596f083b7c (s11) + CI-IN BP v6q 8a4502e9c894. Re-read owed.
- g5-reviewer on CI0 s16: BLOCKER for the CONDITIONAL handle family only, non-blocking for the freeze; items 17-19 of A-SECTIONS-OWED.md (sha 54db7d7fc0d7), first in the file.
- reviewer-2: B1/B3/B4 diff-verify of the re-cut owed (he reads the fixes by diff against the held shas); reviewer-2 also owes the CI0 PREREG draft read.
- CI0 own PREREG draft: PREREG-DRAFT.md 5fe05231191e (11,431 B, NOT a candidate, text only), from the D-451 assignment; unreviewed.
- THE CURRENT FROZEN-CANDIDATE SET (D-451, with the v1-tag append): CI1 v5.15 3bed53c1529d; CI0 BP v18 aafd96282dc9; CI0 ROW d5815621db4b; CI-IN BP v6q 8a4502e9c894; CI-IN ROW v5.5 ec596f083b7c; A9 v6 7ded701c3182 (not appended); CALIBRATION v7.2 3b6d53458026; HARNESS v8 6b4ffd455d84 (live path since 18:04:38 per the orchestrator).
