# PREREG-GAP4-r16-fold-report (lane gap4-prereg-r16, 2026-11-29; document lane, nothing run)

Output: D:\AI-project\lanes\tickets\ENGINE-INT-1119\PREREG-GAP4-STANDING-PROBLEM.r16.md (r15 plus the changes below; DRAFT, UNFROZEN; the FREEZE LABEL slot of the r12 block is still empty; nothing says anyone froze, approved or confirmed it). Every new word was copied from its source file by string (the verdict spans and the stats, method and code condition words were extracted programmatically and checked to match exactly once). r16 line = r15 line + 2 (the status block after line 2).

## 1. Recount (hand-counted, then compared id by id with the file)
- OPEN OWED-BEFORE-FREEZE: 5 (confirm-r16-hdr, p1-departures-freeze-record, cond3-inputs-590, checklist-extract-11, freeze-time-compare-11).
- OPEN OWED-AFTER-FREEZE: 73 (r15's 72 plus side-by-side-sentence-7).
- OPEN OWED-UNCLASSIFIED: 0. OPEN total 78. DISCHARGED: 48 (r15's 47 plus confirm-r15-hdr, "superseded by confirm-r16-hdr"). Ids ever issued 126. No id twice.
- The stats lens said BEFORE becomes 6 only with its condition 3 (void-scope-15), which is not applied (section 4), so BEFORE stays 5.

## 2. Step (1): the current verdict (D-728)
- I re-extracted every ruled span from the current DEBATE-GAP4-R14-CONFLICTS-VERDICT-opus.md by string and compared it with r15: equal for the Rule B bullet, item 9, item 10 insertion, the line 415 repair, the 9.2 row looks words, the freeze condition (1) words, the lens-conflict-8 sentence, the FREEZE-TIME COMPARISONS line, and the void-count-rule words. DIFFERENT, and replaced: (a) the lens-conflict-7 state sentence (r15 line 668): r15 carried the clause "no freeze record is written while any OWED-BEFORE-FREEZE token is open;", which the current file does not have; removed. (b) search-condition-route (r15 line 1846): the current words are the both-conditions form ((iii) a POWERED null on BOTH conditions; (iv) any other combination INCONCLUSIVE; and the ruling-not-quotation clause for the predicate half), where r15 had the looser "at least one" form. The words of the stats lens condition 1 quote are identical to the current verdict words (checked by string), so they were applied once and all are cited.
- The stats lens's last paragraph (correct the r15 CHANGE LOG entry for r14 line 1843): done; the NEW quote there now shows the current words. The r15 STATUS claim "applied with its exact words" was untrue for these two spans in r15; r16 corrects them.
- Method C7 (hash the verdict file against f26273846caf): not done (nothing run); D-728 gives the final sha 9e38622b721c, which supersedes it. Method C7 (A) is satisfied by the same replacement.
- Method C1 (delete the unruled no-record clause on line 668): satisfied by (a) above.

## 3. Step (2): conditions applied (r15 line; source and condition)
Stats: cond 1 (1846), cond 2 (1846; the lens says it changes no rule), cond 4 (583: "about 0.1673" becomes "about 0.1672", a hand-computed figure; the verdict's own 0.1673 is in a file this lane does not edit), cond 5 (684: both token edits; side-by-side-sentence-7 added to the AFTER list), cond 6 (575, 1799, 1833), cond 7 (1841).
Method: C2 and C3 (415), C4 (310, and two places in 415), C5 (492).
Code: cond 1 (700).

## 4. Not applied, for the orchestrator
- Stats cond 3 (r15 line 1845, scope and disclosure sentence and token void-scope-15): the lens marks it a PROPOSAL that widens "void" and says it goes to the judge if read as extending a ruling; it does not say it changes no rule, so it is listed here and not applied. The words are in PANEL-CONFIRM-GAP4-r15-stats-opus.md condition 3.
- Method C6 (name confirm-r15-hdr, "the successor of confirm-r14-hdr", on line 668): it changes the judge's words, and the method lens says to apply only the deletion if the verdict's words are kept to the letter. The current line 668 therefore still names (confirm-r14-hdr), a discharged token; the stale name is known and open for the confirm read.
- No lens-conflict-1x tokens were issued: no two lenses gave different words for one span.

## 5. Every changed line of r16 (r15 line, r16 line)
4 (r16 6); 310 (r16 312); 415 (r16 417); 492 (r16 494); 575 (r16 577); 583 (r16 585); 668 (r16 670); 684 (r16 686); 700 (r16 702); 1799 (r16 1801); 1833 (r16 1835); 1841 (r16 1843); 1846 (r16 1848); 2428 (r16 2430); the new r16 status block after r15 line 2 (r16 lines 3 to 4); and at the end of the file the r16 CHANGE LOG, the r16 OWED INDEX and the renamed r15 OWED INDEX heading (history). Line 4 of r15 (r16 line 6) carries the header discharge. The r15 CHANGE LOG entry for r14 line 1843 is at r15 line 2428 (r16 line 2430).

## 6. Could not do or settle
- No hash of the verdict file (nothing run).
- Lane and int3 line numbers in the method and code conditions are the lenses' reading; not re-read by this lane.
- No lens has read the r16 changed lines (confirm-r16-hdr).

## 7. Add-on (decision row D-729)
- Id grammar: ruleB-hydrated-premise is written ruleb-hydrated-premise in its live DISCHARGED token (r16 line 297, r15 line 295 plus 2) and in the r16 OWED INDEX, and in the prose mentions on live lines 663, 700 and 1839. History change logs and the older indexes keep the old spelling as quoted.
- Owner notice: live lines 577, 1801 and 1835 now say "notice sent, D-729; D-725 recorded it early", and the DISCHARGED tokens of p1-departures-notice, p1-notice-17-3 and owner-report-17-8 and their r16 index rows cite D-724, D-725 and D-729.
- Check by string after the edit: every live OWED and DISCHARGED token id, and every id in the r16 OWED INDEX, matches [a-z0-9][a-z0-9-]*; counts unchanged (open BEFORE 5, open AFTER 73, UNCLASSIFIED 0, DISCHARGED 48, 126 ids).
- Both edits are also logged in the r16 CHANGE LOG (two ADD-ON lines before the r16 OWED INDEX). Changed lines: r16 297, 577, 663, 700, 1801, 1835, 1839 and the r16 index rows for ruleb-hydrated-premise, p1-departures-notice, p1-notice-17-3 and owner-report-17-8.
