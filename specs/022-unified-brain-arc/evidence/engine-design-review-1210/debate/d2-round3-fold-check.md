# Debate round 3 on design d2.3: the fold check (2026-12-10, 22:14 to 22:48 CST)

Reviewer: structure reviewer (`egm-structural`), read-only. It was given the design at commit 83bfb0ebb, the ledger
`d2-owner-answers-fold.md`, the relays file, the packs and the decision 6 file, and asked whether the ledger was
applied to the design row by row. It read this folder's copies only, so it could not judge whether a status line is
current. The brief defined a blocker as section 0 of the design does.

The report below is the reviewer's. It was typed from the hand-back message, not copied by script, so a slip of
typing is possible. Only the indentation that the harness adds to each line was removed.
What this thread did with each finding is in `d2-round3-fold.md`.

````text
NO BLOCKER

A1. NOTE
Design (D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\engine-design-2026-12-10.md) line 324, row P9b: "This thread read no line that puts K1's three-task cell into part B."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-DESIGN-DRAFT-1206.md lines 154-157 (dated line d0-2): "**Three-task bar (both reviewers), alongside every d0-1 bar.** [...] In part B it becomes a judged cell on fresh seeds (tail = drop above 0.10 on A or B; C must be learned)."
Problem: this folder's copy of the reader thread's tail-fix design, in the same dated line from which K1 quotes the stop rule (design lines 381-382; source lines 181-182), carries a line that puts the three-task bar into part B as a judged cell, so the sentence is not supported, and neither is the part of ledger row R-a (D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 21) that says what the frozen cell does not cover.

A2. NOTE
Design lines 156-158, section 1, dev reads: "G3 thread, the install's dev gate, third attempt (dev seed 0; W4): "others' held_out byte-equal", a replay that "reaches a byte-equal weight digest", and a fresh process whose "held_out byte-equal to the live brain"."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md lines 444-445 (W4): "Guard results here carry the label "fixture plants by live identity" (design sec 15)."; line 517 (W6): "Runs already read keep their label (counted 50190-50197, dev gate attempts 1-3)."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md lines 695-696 (Z18).
Problem: the dev gate's guard result is printed without the label its own record says it carries, while the design prints that label only for the counted run (line 143) and ledger line 48 lists only the counted re-cut's label, so the dev-gate result reads stronger than W4 supports.

A3. NOTE
Design lines 530-532, K3 read 3: "The steps 6-8 thread adds, as relayed on 2026-12-11 (N8): "7 of the 8 harm units are ac1d, on 3 brain seeds, at the label's floor; the owed ac1d look is not started.""
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md lines 1409-1410 (Z37, signed by C and D on 2026-12-07): "The harm sits in ac1d (7 of 8) on 3 brain seeds, at the label's floor."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md lines 7-9 and 26.
Problem: the first clause is carried by a signed record in a block the same item cites (Z35 to Z37), so under the ledger's own rule it should be quoted from the record and only "the owed ac1d look is not started" marked as relayed, whereas ledger row S-b names N8 as the only source.

A4. NOTE
Design lines 565-566, K5: "The steps 6-8 thread adds, as relayed on 2026-12-11 (N8): "the battery also owes the 9-file sweep re-run for RETURN-EPISODE-BOUNDARY.""
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md line 1460 (Z38): "| RETURN-EPISODE-BOUNDARY | DECIDED H (A+B); built e214622a; battery owes the 9-file sweep re-run in the final battery |"; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 66.
Problem: block Z38, cited in the same bullet, carries the owed sweep re-run, so the item is wrongly on the ledger's "What rests on the relay alone" list and is printed as relayed where a record carries it.

A5. NOTE
Design lines 222-223: "Every built guard's record says it refuses the live home by name (W20 to W24)."; lines 165-166: "Each is on a branch, and where one is built its record says it is dormant on the live home."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md lines 889-890 (W20): "a new bind on the live home without label_margin_v1 is refused, "READER_RULE_LIVE"."; lines 899-900 (W21): "a new live posed bind carrying `reader_teach label_margin_v1` must also carry `reader_band`"; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md lines 505-531 (Z13).
Problem: the copied lines of W20 and W21 word a refusal of a live bind that lacks the rule or the band and do not carry the word "dormant", and the copied lines of Z13 do not mention the live home, so only W22 to W24 support the two general sentences, and "all dormant" is N11's wording (D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 159).

A6. NOTE
Design lines 84-86, section 0, rule 5: "The join thread confirmed its lines on 2026-12-11, and so did the reader thread, the G3 thread, the steps 6-8 thread, row G5's thread and reviewers C and D (section 9)."
Source: the design's own line 837: "| Reader thread (N7) | 0 | 4 | 1: what a reader on a wider pool needs |"; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md lines 117-120 (R-a to R-d, each STALE), line 138 (G5-b STALE), lines 159-160 (G3-d and G3-e STALE).
Problem: section 9 and the notes show that the reader thread confirmed none of its four lines and that two other threads called three more stale, so rule 5 states more than the answers support, which is that these threads answered, confirming some lines and correcting others.

A7. NOTE
Design lines 684-685: "The seven stale lines of d2.2 came from files on the same heads that this thread had not opened, or from the top of a file whose later sections recorded the build."; lines 847-848: "Every record that made a line stale was on a head this thread had already fetched, so the cause was reading too little of each branch, not reading it too early."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md lines 118-119 (R-b: "nothing is pushed as of 03:03Z"; R-c: "Cloud seeds 50070-50075 are run but unread"); D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 62; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-GROWTH-ROW-PREDATA-DRAFT-1206.md lines 38-39: "The tail is answered separately by part B (E.S1 as built, block 49568-49967, expiry 2026-12-31), or by a later reader-rule row."
Problem: for R-b and the stale half of R-c the newer state is in no pushed record (the ledger lists both as relay-only), and for R-a part B, its block and its expiry were already named in a pack file that K1 quotes, so the stated cause holds for the other four lines and not for all seven.

A8. NOTE
Design lines 424-425, K1: "As read on pull request 46 it is built, and "C and D confirmed the build at e4365f17 with three additions, as relayed" (Z20)."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 119 (N7, R-c): "d0-6 is confirmed by C+D (c52ea75b, PR 46 0673cb9c)."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md lines 789 and 798 (Z20: the confirmation "at e4365f17 with three additions", then "New build sha256 c52ea75b.").
Problem: an omission: the answer's statement that the build is confirmed under c52ea75b at 0673cb9c (an identifier that no record in this folder carries) is neither printed as relayed nor on the ledger's relay-alone list, while section 6 (line 649) states "The restricted read's build is confirmed" and the quoted record carries only the confirmation at e4365f17 with additions asked.

A9. NOTE
Design line 325, row P9c, candidates: "The producer arm RSTDP_BRAIN, read against RSTDP_NOTUNE, a neutered producer and a shuffled one (pull request 25; W9)"
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md lines 625-631 (W11): "PD-R1b is MET iff contrast(RSTDP_BRAIN - RSTDP_BYPASS) is MET"; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 138 (N9): "read by PD-R1 (:1218) and PD-R1b (:1414-1421)".
Problem: the column lists the arms of PD-R1 as first written (W9), while W11 amends PD-R1 to the NOTUNE and SHUF contrasts and adds PD-R1b against RSTDP_BYPASS, so the arm that the answer's PD-R1b reads against is left out although the row's last cell cites the amendment.

A10. NOTE
Design lines 386-387 (K1) and line 649 (section 6): ""Growth block 50090-50109 is 1,104 of 1,240 done on Luan's machine, queued behind the G3 guard row.""; lines 425-426 (K1): "The copied record says "nothing run on spent seeds yet"."; lines 735-736 (section 7, item 9): "This thread read no record that names the read which would license a reader on a wider pool."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md lines 116-120 (N7: "Replace your lines:"; R-b "STALE"; R-c "STALE in its second half"; R-d "STALE").
Problem: the three lines the reader thread called stale and asked to have replaced are still printed, each with the correction placed after it, so they are kept beside the answer and not replaced.

A11. NOTE
Design lines 372-376 (K1, "Signed"): ""all three rungs pass and the claim binds to 16,384 lines on fixture pools; both recomputed it from the 244 files."" and "Section 1 carries the lines that must travel with this result."; lines 740-742 (section 7, item 9): "The width ladder passed "256/2,048/16,384 on fixture pools" (N7; the signed record is W3), with "Still no live use and no reader adopted.""
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md lines 48-51 (W1): "**What must not be hidden in any wording:**" with its three lines; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 24.
Problem: ledger row R-d says K1 "Signed" gains the sentences the record says must travel with the pass, but the three lines are printed only in section 1's table (line 138), K1 holds a pointer, and section 7 item 9 words the pass with neither the lines nor a pointer.

A12. NOTE
Design line 289, row P11: "Row G5's thread and the G3 thread both answered on 2026-12-11 that the port is part of connection 6 (section 7, item 8)." and "The steps 6-8 thread confirmed this row's status line on 2026-12-11 and added one debt (K5)."; line 321, row P6e: "This thread read no run record for them, which the G3 thread confirmed on 2026-12-11 (row P3b)."; also lines 460-461 (K2), 588-592 (section 5, item 4) and 593-596 (section 5, item 5).
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md lines 27, 32, 37, 39, 69-70 and 94.
Problem: the ledger says these places print the answers "as relayed" (rows S-c, G5-d, G3-c) or "quote" the record (row G3-e and the N13 row), but rows P11 and P6e and K2 hold a cross-reference with no "as relayed" or note number of their own, and section 5 items 4 and 5 describe the reviewers' text, the dev-gate record and the counted re-cut without quoting them (item 4's only quote is the coordinator's routing line).

A13. NOTE
Design lines 719-720 (section 7, item 7): "**Confirmed by reviewers C and D on 2026-12-11, as relayed (N10):** "main line 370 and the re-cut lines near 514 and 559 still gate on T117a.""; line 325 (row P9c): "The words "answered by design" are that thread's."; line 323 (row P8b): "Its re-cut has no running owner (note N10)."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md lines 60-83 (the list) and line 30; the design's own lines 671-672 ("its re-cut beyond the lines K3 quotes and blocks W15 and W16").
Problem: each of these rests on a note alone, since W15 and W16 copy only lines 817 to 856 of the re-cut, the ledger's own row G5-b treats "answered by design" as the G5 thread's wording, and "no running owner" is carried only by N6 and N10, yet none of the three is on the ledger's relay-alone list.

A14. NOTE
Design line 324, row P9b: "The reader thread on 2026-12-11, as relayed (N7): "no candidate yet (F2, Fa, Fb, FkK64 each fail a judged dev bar; growth g1 pending)"."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md lines 64-65: "Block W26 carries FkK64's failed bar only."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\T131-TAIL-FIX-DESIGN-DRAFT-1206.md line 152 ("F2 alone can never be pinned: it fails the keeping half"), lines 224-225 ("Fb fails the three-task bar (0 of 20). Fa's ladder cell is **NOT READ (no teeth)**, which is not a pass") and lines 363-364.
Problem: no W, Y or Z block carries these, but this folder's whole-file copy of the reader thread's tail-fix design does carry the F2 and Fb fails and words Fa's result as not read and "not a pass", so within this folder that part of the item does not rest on the relay alone, and the copy's wording for Fa is not "fail".

A15. NOTE
Design line 323, row P8b: "G9 campaign. Its re-cut has no running owner (note N10)." (row P14d, line 331, has the same sentence; section 6, line 657, has "its re-cut has no running owner").
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 148 (N10): "The G9 re-cut has no running owner, so print it as owed (coordinator holds it)."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 51: "The G9 re-cut is marked owed and held by the coordinator."
Problem: the rows and section 6 print only "no running owner", and "owed (coordinator holds it)" appears only inside the quote at section 7 item 7 (lines 722-723), where the design applies it to the dated line ("Of that line the same note says"), so no row is marked as the ledger describes and the two files read N10's "it" differently.

A16. NOTE
Design line 342, row P20c: "Each guard has its own owed read (section 1, items 1 to 8)." and "G3 thread (section 1, items 1 and 4), reader thread (item 2), join-caller thread (items 3 and 5), G6 thread (item 8)."
Source: the design's own lines 229-233 (items 6 and 7); D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 106 (N6): "G4, G6, R2 and G10 have no running owner: print them as "unconfirmed, owner idle" with your read date."
Problem: the row names no owner for items 6 (copy-form transport) and 7 (the G10 composition line), and it names the G6 thread for item 8 without the "unconfirmed, owner idle" mark that N6 asks for and that rows P13c and P17 carry.

A17. NOTE
Design line 756, section 8: "**The 3 x 2 offline check.** It could not tell its two factors apart (ledger row C-c)."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d1-round1-fold.md line 74 (row C-c: "The 3x2 check cannot tell its two factors apart."); D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 20 (row C-c: "Both stay under "What is Luan's"").
Problem: this fold added a ledger with its own rows C-a to C-c, so the unqualified "ledger row C-c" now matches two rows in `debate/`, of which round 1's is the one meant.

A18. NOTE
Design line 143: "Then units are admitted, and on every growth seed a certified answer is installed at night: "GROWTH 8 raw, 8 counted", "all on night 1"."; line 350: "And "the sleep caller that runs `consolidate_posed` at a night" is listed under "Not built here"."; lines 720-722: "They ask that the G9 owner carry the withdrawal as one dated line for all three places, "with the join-count-0 condition (non-zero refuses via G9_POOL_WIDTH_CHANGED)", after which "PR 31's copy is then marked superseded.""; line 325: ""A D1 result read under AMD-1 holds only until growth into the pool (T117a) lands on main." (Z23)".
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 160 (N11, G3-e: "A fixture night phase (N=16) ran in the counted unit-source re-cut 50190-50197", "14/14 licenses", "GUARD_OTHERS now names movers"); line 148 (N10: "C+D confirm it against PR 31"); line 137 (N9: "pauses dev runs on 11510-11525", "and is re-read"); line 117 (N7: "74c9d9ad, runner 4de81a48, seeds 49568-49967 SEEDS line 110"); line 244 (N13: "D has already confirmed the content.").
Problem: these parts of the answers are left out of the design (the last is only in D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\decision-6-options-relayed-1211.md line 71), and without N11's word "fixture" the install "at night" in section 1 sits beside the night caller "Not built here" in row P13d with nothing to reconcile them.

A19. NOTE
Design lines 186-187: "The fixture plant behind that refusal was rebuilt on 2026-12-10, and "A + B confirmed the build d387d69da" with this claim:"
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md line 1099 (W27): "## 8. A + B confirmed the build d387d69da (2026-12-10 08:57Z, relayed); wording folded".
Problem: the record marks this confirmation as relayed and the design's quote stops before that word, where its quote of Z20 at line 425 keeps "as relayed", so the confirmation reads as first-hand when the record says it is not.

A20. NOTE
Design line 350, row P13d: "The design (G3 thread, pull request 23; Z16 to Z18): "B records this as the losing option. It goes to Luan framed as a choice, never built without both reviewers and Luan's yes.""
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-other-branches-1210.md lines 196-197; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-sweep-1210.md lines 583-584 (Z16: "B still records it as the losing option to learning.").
Problem: blocks Z16 to Z18 do not contain this sentence, which is in this folder's older copy of the same file (its sections 1 to 5), so the named file carries the quote and only the block tag is wrong, which is why this is a NOTE and not a BLOCKER.

A21. NOTE
Design lines 42-43: "Fourteen lines were confirmed, seven were stale, and four questions were answered."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\EXCERPTS-owner-answers-1211.md lines 6-8: "Design d2.2 printed 28 status lines about other threads' work [...] Eight lines were stale."; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 206: "Three things in the answers were not found in a record this thread read at the owners' heads"; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md lines 62-83.
Problem: notes N7, N9 and N11 carry seven STALE labels, which supports the design, while the excerpt pack's introduction says eight, and the relays file's "three things" is not reconciled with the thirteen relay-only items the ledger lists.

A22. NOTE
Design line 349, row P10: "At their request their text is in this folder as `decision-6-options-relayed-1211.md`, copied by script from note N13, unsigned, for them to sign."
Source: D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\decision-6-options-relayed-1211.md lines 31 and 37-66; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\pack\RELAYS-coordinator-1211.md line 45 and lines 247-276; D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210\debate\d2-owner-answers-fold.md line 120.
Result: no difference was found between the file's reviewers' text and the lines between N13's two markers, or between its routing line and the first line of N4's block, and every quote in row P10 is in N13; the line endings, the final line feed and the sha256 that the ledger records were not verified.
````
