# PREREG-GAP4-r21-fold-report (lane gap4-prereg-r21, 2026-11-29; document lane, nothing run)

Output: D:\AI-project\lanes\tickets\ENGINE-INT-1119\PREREG-GAP4-STANDING-PROBLEM.r21.md (r20 plus the changes below; DRAFT, UNFROZEN; the FREEZE LABEL slot of the r12 block is still empty; nothing says anyone froze, approved or confirmed it). r21 line = r20 line + 2 up to r20 line 414, + 3 after it (the status block after line 2 and the new red-3 paragraph after line 414).

## 1. Recount (hand-counted, then compared id by id; every id matches [a-z0-9][a-z0-9-]*)
- OPEN OWED-BEFORE-FREEZE: 6 (confirm-r21-hdr, freeze-record-readings-9-2, p1-departures-freeze-record, cond3-inputs-590, checklist-extract-11, freeze-time-compare-11). OPEN OWED-AFTER-FREEZE: 75. UNCLASSIFIED: 0. OPEN total 81.
- DISCHARGED: 55 (r20's 53 plus confirm-r20-hdr and red3-gaps-670, issued already discharged). Ids ever issued 136. The r21 OWED INDEX has 136 rows, each id once. This matches the judge's prediction (6, 75, 55, 136). The single id red3-gaps-670 covers two acts (gaps 3a and 3b), as the verdict keeps it; splitting it would give 56 and 137.
- No token-like string outside live tokens: the r21 CHANGE LOG writes every token as "token <id> (class)"; a string check finds no round-bracket or square-bracket token form in the r21 change log and no "covered by (OWED" anywhere.

## 2. Changes (r20 line, r21 line)
1. Verdict D-736 section 3.1: r20 670 (r21 673), the end of the condition (4) note: the gaps 3a and 3b are now "ruled in section 4, red 3, paragraph RED-3 BLOCK AND LENGTH ...", with token red3-gaps-670 issued already discharged.
2. Verdict 3.2: new paragraph RED-3 BLOCK AND LENGTH inserted after r20 line 414 (r21 line 417), as one line, exact words by string. One deviation, logged: its internal pointer reads "on line 673" (the token's actual r21 line), where the verdict's words say "on line 670" (an r20 number).
3. Verdict 3.3 bookkeeping: the index row red3-gaps-670 (DISCHARGED) and the recount (above).
4. Verdict 4.1: r20 667 (r21 670), freeze condition 1: "has read the latest revision (r19) and CONFIRMED it" now "has read the latest revision and CONFIRMED it" (the anchor carried its prefix "Not frozen until: (1) a 3-lens review panel").
5. Verdict 4.2: r20 685 (r21 688), section 12 step 1: "this r4." now "this r4 (r4 wording, kept as history)." The verdict rules it history; FREEZE-IMPORT row s11-c1-stale-r4 is closed by 4.1 and 4.2 in the verdict's reading.
6. Order, item 2: r20 698 (r21 701), step 8: "after r4 is frozen" now "after this pre-registration is frozen" (the verdict 4.3 names the same pattern, not ruled; the orchestrator wording of D-736 is applied as ordered).
7. Header: r20 line 4 (r21 line 6) confirm-r20-hdr discharged as superseded by confirm-r21-hdr; confirm-r21-hdr added in the new r21 status block (r21 lines 3 to 4).
8. Bookkeeping beyond the verdict (logged): the live pointers on r20 lines 318, 667, 673 and 678 (r21 lines 320, 670, 676, 681) were renumbered and repointed (token freeze-time-compare-11 is on r21 line 682, token cond3-inputs-590 on line 620, and the pointers to the confirm token now name confirm-r21-hdr on line 4) because the target lines moved and confirm-r20-hdr is discharged. Checked: each target line carries the named token. The pointer in the verdict's own words on r20 line 667 ("Not touched" in 4.1) therefore changed from naming confirm-r20-hdr to confirm-r21-hdr; flagged because the verdict said not to touch it, for the reason that it names a token id, which this fold discharges.
9. The r20 OWED INDEX heading renamed as history; the r21 CHANGE LOG and OWED INDEX added at the end.

## 3. Every changed line of r21 (for the confirm read)
r21 lines 3 to 4 (status block), 6 (header discharge), 320, 417, 670, 673, 676, 681, 688, 701, and the tail (r21 CHANGE LOG, r21 OWED INDEX, the renamed r20 index heading).

## 4. Notes
- The r20 fold report's notes on stale pointers apply again at the next fold (the pointers carry line numbers that every fold shifts); a pointer without a number would not go stale.
- No lens has read the r21 changed lines (confirm-r21-hdr).
