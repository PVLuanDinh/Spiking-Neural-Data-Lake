# PREREG-GAP4-r19-fold-report (lane gap4-prereg-r19, 2026-11-29; document lane, nothing run)

Output: D:\AI-project\lanes\tickets\ENGINE-INT-1119\PREREG-GAP4-STANDING-PROBLEM.r19.md (r18 plus the changes below; DRAFT, UNFROZEN; the FREEZE LABEL slot of the r12 block is still empty; nothing says anyone froze, approved or confirmed it). Words were copied by string; each anchor matched exactly once. r19 line = r18 line + 2.

## 1. Recount (hand-counted, then compared id by id; every id matches [a-z0-9][a-z0-9-]*)
- OPEN OWED-BEFORE-FREEZE: 6: confirm-r19-hdr, freeze-record-readings-9-2 (new), p1-departures-freeze-record, cond3-inputs-590, checklist-extract-11, freeze-time-compare-11.
- OPEN OWED-AFTER-FREEZE: 75 (unchanged). UNCLASSIFIED: 0. OPEN total 81. DISCHARGED: 52 (r18's 51 plus confirm-r18-hdr, citing PANEL-CONFIRM-GAP4-r18-opus.md (CONFIRM, no BLOCKING finding)). Ids ever issued 133; the r19 OWED INDEX has 133 rows, each id once.

## 2. Findings of READ-GAP4-r18-untagged-acts-opus.md (r18 line; r19 line = +2)
- B1, r18 314 (3.3a item 8, the re-run at the freeze): pointer appended: " (covered by (OWED-BEFORE-FREEZE: freeze-time-compare-11) on line 677)". The extractor does not read it (round brackets). The pointer line number was checked in the r19 file (the live token is on r19 line 677).
- B2, r18 584 (9.2 row looks): no token covers the line-187 scope reading in the freeze record, so a new live token was added at the end of the row: freeze-record-readings-9-2 (BEFORE). Act that closes it: the stats lens says whether "the two" in "the freeze record names the two together" means the two session readings (the scope of item 2, line 187, and item 3's word 'power') or the two departures. If it means the two readings, the freeze record names both readings together with both departures, and the token is discharged by that record; if it means the two departures, the act is covered by p1-departures-freeze-record and this token is discharged with a pointer to it.
- B3, r18 663 (section 11 condition 1): pointer to the live successor: " (covered by (OWED-BEFORE-FREEZE: confirm-r19-hdr) on line 4)". The line still names the discharged confirm-r14-hdr in its own words (kept; the pointer carries the live id).
- B4, r18 669 (condition 7, EXISTENCE_BLOCK comparison): pointer to freeze-time-compare-11 (line 677).
- B5, r18 674 (the r15 STATE paragraph): three pointers, one after each clause: (a) to freeze-time-compare-11 (line 677), (b) to cond3-inputs-590 (line 615), (c) to confirm-r19-hdr (line 4).
- B6, r18 567 (9, gate note, freeze marker, token freeze-marker-9-1, AFTER): NOT changed; the class stays, as ordered. The two readings, quoted from the read file:
  - Reading 1 (BEFORE or AT-FREEZE): "Its own words make the marker a condition of the freeze ('A freeze needs'), so it cannot come after the freeze. DEBATE-GAP4-FREEZE-VERDICT-fable.md 5.4 (f) lists as a pre-freeze row 'gates/sample_size_gate.py --assert on the final bytes with its planted-missing red', and that gate passes a frozen section only through this marker. The AFTER part of the line, that the file is gated only once a copy lands under specs/**/evidence, is truly after." Fix proposed there: "split the line into the marker (BEFORE or AT-FREEZE, read with 5.4 (f)) and the specs/**/evidence gating (AFTER)."
  - Reading 2 (the current class, AFTER): the D-724 (2) ruling "freeze-marker-9-1 AFTER (the freeze record writes the marker)", with the read file's own caution: "HYPOTHESIS: the freeze lane may treat writing the marker as the freeze act itself, not as an owed act; then the token wants a third class (AT-FREEZE), not BEFORE." The read file notes that the extraction program of 5.4 (d), keyed on OWED-BEFORE-FREEZE, would not list the marker as things stand.
  For the orchestrator to decide.

## 3. FREEZE-IMPORT-GAP4.md row s11-c1-stale-r4
- Section 11 condition 1 (r18 663) said "a 3-lens review panel has read this r4 and CONFIRMED it". That span is the condition's own requirement, a state, not a quote; replaced by "has read the latest revision (r19) and CONFIRMED it". (It will read stale again at the next revision; the lead's wording was kept as ordered.)
- NOT changed: section 12 step 1 (r18 681, "1. Document, lane gap4-prereg: this r4. Then the 3-lens panel CONFIRM on r4 ..."), which records what the first build step produced in r4 (a record of the step, not a state of the document), and r18 813, which is a before-and-after quote in the r4 to r5 change log (history). The import row names step 1 as well; the orchestrator decides whether it wants step 1 reworded.

## 4. Status sentence and header
- The r19 STATUS carries the sentence you gave (after the r19 fixes, no owed act is left in free prose ...), word for word. Caveat for the reader: the sentence speaks of acts owed before the freeze; the untagged AFTER acts of the read file's section C are not covered by it, and B6 is class-disputed (section 2).
- confirm-r18-hdr discharged as ordered; confirm-r19-hdr added.

## 5. Every changed line of r19 (r18 line, r19 line)
4 (r19 6; the header discharge); 314 (r19 316); 584 (r19 586); 663 (r19 665; two edits); 669 (r19 671); 674 (r19 676; three pointers); the new r19 status block (r19 lines 3 to 4); the r19 CHANGE LOG and OWED INDEX at the end, and the renamed r18 OWED INDEX heading (history).

## 6. Could not do or settle
- B2's class reading (stats lens); B6's class (orchestrator).
- No lens has read the r19 changed lines (confirm-r19-hdr).
