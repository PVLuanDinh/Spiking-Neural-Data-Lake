# PREREG-GAP4-r13-fold-report (lane gap4-prereg-r13, 2026-11-29; document lane, nothing run)

Output: D:\AI-project\lanes\tickets\ENGINE-INT-1119\PREREG-GAP4-STANDING-PROBLEM.r13.md (r12 plus the changes below; DRAFT, UNFROZEN; the FREEZE LABEL slot of the r12 block is still empty; nothing says anyone froze or approved it). Line numbers below are r12 lines (r12 and the verdict share them).

## Token counts (hand-counted, then compared id by id with the file)
- OPEN OWED-BEFORE-FREEZE: 17 (r12's 32, minus 17 discharged, plus 2 new: ruleB-hydrated-premise, confirm-r13-hdr).
- OPEN OWED-AFTER-FREEZE: 63 (r12's 61, plus admission-seed-step6 and seed18000-refusal-run).
- OPEN OWED-UNCLASSIFIED: 7 (unchanged, left as they are).
- OPEN total 87. DISCHARGED: 17. Ids ever issued 104. No id twice. The r13 OWED INDEX lists every id once with its state; the r12 index is kept as history. Quoted old and new words in the change log show token brackets as round brackets so a program reads only live tokens.

## 1. Seed sharing (D-723, verdict 5.1, 5.2, 5.4, 6)
- r12 line 596 (the NOTE): replaced by the verdict's 5.1 sentence. One departure from its words, forced: the sentence embeds the text of the open token seed-sharing-9-2a; it is written as a discharged token so no open token stands. Token seed-sharing-9-2a DISCHARGED (D-723).
- Line 576 (9.2 row "seed set or block size"): THIRD SEED CONSUMER sentence inserted after "(engine default 7)." exactly as verdict section 6 words it, with its token [AFTER-FREEZE admission-seed-step6] (verdict's reading is AFTER; it names BEFORE as a defensible stricter reading; the orchestrator may reclassify).
- Guard sentences (5.2): line 436 after "pooled"; line 543 after "M is the number of seeds" (inserted without a comma so the original comma follows: the sentence reads awkwardly but the words are the verdict's); line 390 after "into ONE engine" (inserted in square brackets marked r13, because the original continues with a comma clause).
- 5.3 NOT applied (no paired row, no paired SD). 5.4 recount done.
- Added: new paragraph after 596 for the verdict section 6 "Also owed" (one throwaway-home run at seed 18000, positive control that make_admission(seed=18000, ...) raises), tokened [AFTER-FREEZE seed18000-refusal-run]. The verdict gives it no token; my own token rule needs one. Say if you want it removed.

## 2. Discharged (replaced by "r13: measured words [DISCHARGED: id, row]"; lines kept)
- Planted positives, D-721 (run on a verify worktree at c8717810; limit: the dormancy plant exercises the phantom-row arm, not the unreachable-module arm): open14-plants-a4a (122), open14-plants-7-3 (486, full words), open14-plants-7-3b (489), open14-plants-17-2 (1774), frz-c8-plants (654), plants-step2a (666). plants-step2a was not on your list; it is the same act, so I discharged it and noted that step 2a's other reads carry no token.
- Re-read, D-722 and REREAD file: frz-c5-reread (651), reread-17-8 (1822), carried-reread-13 (685). The re-read file itself says it ran no git, so heads are HYPOTHESIS there, and it does not say condition 5 is formally discharged; that is carried in the words.
- A.3 and grid: reviews-owed-17-1 (1750; the rest of that line stays owed under od5-line187-panel, confirm-heading-17-1, pc1-confirm-17-1) and od11-grid-17-4 (1790; D-720b already carries the recursion).
- C9 scan, D-723 part 2: c9-scan-a4a (116), c9-scan-9-2a (592, full words), c9-scan-17-2 (1768), c9-scan-17-8 (1820), frz-c3-c9scan (649; also notes seed sharing is now ruled).
- NOT discharged though related: open14-17-8 (1821: its line also names the P3 exemption row, which is p3-row-12, unclassified); frz-c1-confirm (647: its words, "a reviewer reads A.3 and 3.3a item 8 and says CONFIRM in a file", are now met by the re-read file, but condition 1 also names the lens confirm passes, so I left it; the orchestrator can discharge it with the same file).

## 3. Rule B premise (line 289)
Note added at the end of the bullet; rule not rewritten. Quotes the re-read file's finding. That file does NOT show the rule's conclusion unaffected (it says whether the event and lapse are still raised at the first slot-reaching refit cannot be read from its lines, HYPOTHESIS), so token [BEFORE-FREEZE ruleB-hydrated-premise] stands. The note also records that the re-read named no head and that 47ee84fc is taken from your order. It does not edit 3.3a item 9 (line 303), which the file says also changes (lane 558, hydration also assigns C); the note mentions it.

## 4. Cap 28 and lane head
- HYPOTHESIS wording struck at r12 lines 545 (8.4), 1823 (17.8 item 8; token unchanged) and 1829 (17.8 item 14; only the cap, other quantiles stay recalled), citing 9.2b.
- 9.2b: new paragraph after the "Tests on that head" line, and a sentence at the end of step 7 (673): lane head 47ee84fc (registry 502954fd, docstrings c8717810, self-check tier 47ee84fc); sha256 values are of 0fd27908 and say so, and that the sha256 at 47ee84fc was not read; compose gate GREEN on 47ee84fc (D-723); 502954fd and c8717810 each red outside the compose gate (D-722; D-719 for the atlas red that hid behind a green gate on 0fd27908); full gate of POLICIES 1262 on the promoted head still owed (D-722).
- Other r12 lines that still say "HYPOTHESIS until printed" are in older change logs (history) and were left.

## 5. The seven UNCLASSIFIED tokens: proposals (file leaves them UNCLASSIFIED)
1. freeze-marker-9-1 (r12 555): "A freeze needs a line the gate reads as a freeze marker (carried: FREEZE_RE ...); no line of this file matches, which is correct for a draft." Propose AFTER: the marker is written by the freeze record itself, so it cannot precede the freeze.
2. p3-row-12 (665): "...the P3 exemption row (OPEN-14); the owner question of OD-13 held ready. No commit by the builder." Propose BEFORE: freeze condition 8 names the row, and D-721 says no gate list holds it, so the orchestrator must say whether D-716 plus the code dispositions are the row, or write one.
3. t6-consult-17-2 (1761): "| OPEN-1 | RULED (b); still open: whether GAP3 T6 retires one consult | 7 |". Propose AFTER: it depends on another lane's work (GAP3 T6) and no freeze condition waits on it (condition 7 reads OPEN-1 as filled).
4. od3-orch-17-3 (1782): "3. If the orchestrator wants P4d 618's interim conflict on the owner list, add it to 8.3's question ... The orchestrator decides which fix stands." Propose AFTER: D-720d already records the 618 conflict as an item, and the choice changes no freeze condition (a wording choice for the owner list).
5. runs-mixed-17-5 (1794): "r6 additions (...): the board seed registry read; ... the three-gate run ... one planted positive per gate ...; ... Waits on an owner act or another lane ..." Propose AFTER: the registry read, the three-gate run and the plants are done (D-718, D-719, D-721); what is left are runs that follow the freeze. Stale text, and the line could be rewritten.
6. owner-report-17-8 (1818): "A one-line report to the owner (the three picks, the Q-A departure, the open intent line on the pause) is not a question the build waits on." Propose BEFORE, only if you hold that the p1-departures-notice owner-facing line (enforcer condition 7) is this report; otherwise AFTER. My reading: AFTER, because the line itself says the build does not wait on it.
7. cap-entry-17-8 (1823): "8. The printed cap: the step 7 printer's value (28, PRINTED, 9.2b ...), or the formula arm ... before any main-report seed runs." Propose AFTER: the printed value is now in the text (9.2b), and the remaining act is the re-print on the step 9 head, which is cap-reprint-9-2; it can be discharged as a duplicate.

## 6. Could not do or settle
- The sha256 values at 47ee84fc were not read; 9.2b says its values are of 0fd27908.
- I did not read the text of D-707 to D-709 or D-715, nor any lane source. The one-line report in line 1818 still says D-707 to D-709 text was not read.
- Items 2, 3, 4 of your order were applied to the lines the tokens sit on; other r12 lines that repeat the old facts (for example r12 lines 486 and 489 still say the plants are "still owed" in their earlier words) keep those words as history, with the r13 sentence and the discharged token beside them.
