# Fold of debate round 3 into design d2.4 (2026-12-10 CST)

Round 3 is the last debate round on this design. Three fresh reviewers read design d2.3 at commit 83bfb0ebb, each
with read-only tools. Their reports are saved beside this file:

- `d2-round3-fold-check.md`: checked the owner-answers fold row by row. Result line: no blocker; 22 notes (A1 to A22).
- `d2-round3-independent.md`: saw only `pack/`, never the design, and answered four questions from the records.
- `d2-round3-attribution.md`: checked who said what and each row's tag. It came in at 23:24 CST, after this file's
  first commit. Result: 3 blockers and 22 notes (its B1 to B25, called C1 to C25 here).

How each point was handled. This thread opened the source lines a point names and read them. HOLDS means the source
says what the reviewer says. The change column says what d2.4 does. Nothing here was taken on the reviewer's word.

State: this file was started at 23:05 CST while the third reviewer was still reading, so no edit to the design or to
the owner-answers ledger had been made yet. Sections A and B are as first committed, except one line added to row
B1. Section C and the last section were written after the third report came in.

## A. The fold check (22 notes)

| Note | What it says, in short | Read against | Verdict | Change in d2.4 |
|---|---|---|---|---|
| A1 | Row P9b says this thread read no line that puts the three-task cell into part B. The folder's own copy of the tail-fix design carries one. | `pack/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`, dated line d0-2 | HOLDS | The sentence is replaced by the record's line. Ledger row R-a is corrected. |
| A2 | The dev-gate bullet in section 1 leaves out the label its record puts on guard results. | W4, W6 | HOLDS | The label is added to the bullet. |
| A3 | K3 prints the steps 6-8 thread's precision as relayed, but the signed record carries it. | Z37 | HOLDS | K3 quotes the record. Only the part about the look not being started stays marked as relayed. |
| A4 | K5 prints the owed sweep re-run as relayed, but the record carries it. | Z38, the status table at its end | HOLDS | K5 quotes the record. |
| A5 | Two sentences say every built guard's record refuses the live home by name and says it is dormant. | W20 to W24, Z13 | HOLDS IN PART | Reworded block by block. W22 and W23 open with the word for dormant. W24 says no live caller and a refusal by name. W20 and W21 word a condition on a new live bind. Z13 does not mention the live home. The word that covers all of them is the G3 thread's, as relayed. |
| A6 | Rule 5 says each owning thread confirmed its lines. The reader thread confirmed none of its four. | Section 9's own table, N7 | HOLDS | Reworded: the threads answered, confirming some lines and correcting others. |
| A7 | The design says every record that made a line stale was on a fetched head, in a file not opened or below the part copied. That holds for four of seven. | N7, W26, `pack/T131-GROWTH-ROW-PREDATA-DRAFT-1206.md` section 2 | HOLDS | Reworded in the three places, and in the relays file. Two corrections rest on no pushed record. For one, a file already in this folder named the read, its block and its date. |
| A8 | The reader thread's sentence that the restricted read is confirmed is not printed as relayed. | Z20, N7 | HOLDS | Printed as relayed, beside the record's own line. The second identifier in it is in no record this thread read. |
| A9 | Row P9c lists the producer's arms as first written. A later amendment adds an arm. | W9, W11 | HOLDS | The bypass arm and the second red are added to the candidates column. |
| A10 | Three stale reader lines are kept with the correction after them, though the owner wrote to replace them. | N7; section 7's own sentence on corrections | HOLDS | The owner's status leads in each place. The older pushed sentence stays only as what the branch's file prints, with its date. |
| A11 | The three lines that must not be hidden are in section 1 only. | W1 | HOLDS | A pointer is added at section 7, item 9. Ledger row R-d is corrected. |
| A12 | Some confirmations are cited by cross-reference, without the note they rest on. | Rows P6e, P11, K2; section 5 | HOLDS IN PART | The note number is added where a confirmation is cited. Section 5's items describe their rows and are left as they are. |
| A13 | Three statements rest on notes alone and are not on the ledger's list. | N9, N10 | HOLDS | Added to the list in `d2-owner-answers-fold.md`. |
| A14 | The folder's copy carries two of the four failed bars, and its word for Fa is not a fail. | `pack/T131-TAIL-FIX-DESIGN-DRAFT-1206.md`, dated line d0-4 | HOLDS | Row P9b says what the folder's copy carries for each of the four. |
| A15 | The rows that rest on the G9 re-cut print only that it has no running owner. | N10 | HOLDS | The note's whole sentence is printed in each place, and section 7 no longer reads it as being about the dated line only. |
| A16 | Row P20c names no owner for three of section 1's items. | Section 1, rows P6b, P8b and P17 | HOLDS | Owners added, with the unconfirmed mark where the owner is idle. |
| A17 | Section 8 cites a ledger row without saying which ledger. | `d1-round1-fold.md` | HOLDS | The file is named. |
| A18 | Parts of the owners' answers are not printed anywhere. | N7, N9, N10, N11, N13 | HOLDS IN PART | The parts that bear on a row are printed as relayed: the night phase in the counted run, the licence count, the mover names, and the reviewers' confirmation against the join branch. Identifiers that no record carries are printed only inside the note they came in. |
| A19 | One quote drops the record's own mark that the confirmation was relayed. | W27, heading of its section 8 | HOLDS | The mark is added. |
| A20 | A quote in row P13d is tagged with the wrong blocks. | `pack/EXCERPTS-other-branches-1210.md`, the install design's first draft; Z16 | HOLDS | The tag names the first draft. Z16's later wording is quoted beside it. |
| A21 | The answers pack says 28 lines and eight stale. The design says 24 and seven. The relays file's count of relay-only items is shorter than the ledger's list. | The pack's introduction, the relays file, the ledger | HOLDS | The pack's introduction and the relays file are corrected to the ledger's counts. Both are this thread's wording, outside the fenced records. |
| A22 | The decision 6 file matches its source. | No finding | NONE | None. |

## B. The independent analyst (four questions, records only)

| Point | What the report says | Read against | Verdict | Change in d2.4 |
|---|---|---|---|---|
| B1 | Tags from the records for seven rows. Six match the design: P9b OPEN, P9c OPEN, P13d LUAN, P5b OWED, P20c OWED, and P10 by the notes. | Section 3 | MATCH, except P20c | None for five of the six. Row P20c: the third report's first blocker (C1) overturns OWED. The analyst did not have the plan or the design, and the row's own cell names the G9 campaign and its red. |
| B2 | Connection 6's charge reads OWED from the pack: a read label exists, no copied record says what its outcomes mean, and its campaign is not registered. The design tags row P11c OPEN. | Section 0's definition of OPEN; plan red G-R5; W9, W12 | TAG KEPT, with a caveat | The reviewer did not have the plan. The plan's red says what the outcomes mean, and the owner's record names the read, so the row meets section 0's definition. d2.4 adds to the row that the campaign the read belongs to is not registered. |
| B3 | The correction rule reads OWED from the records. The words for decision 6 are in the notes only. | Row P10; Luan's message of 18:40Z in this thread | TAG KEPT | The tag rests on the review's decision 6, which was put to Luan, and on Luan's own sentence about it. Neither was in the pack. d2.4 quotes Luan's sentence in the row. |
| B4 | Nine counted results bear on kept answers. | Section 1's table | ALL NINE ARE IN THE TABLE | The table's seven rows hold ten reads. Three rows carry two reads each, and one read is listed so that it is not taken for a read of forgetting. d2.4 says so above the table. |
| B5 | The dose read's record binds every claim to its own scope. | Z1, Z2 item 4 | HOLDS | The lead paragraph and the table row said that re-pointing harms a frozen readout, with no scope. Both now carry the record's scope words. |
| B6 | A claim that the refit recovers must carry one sentence of reviewer C's, word for word. | Z4 fold 1, Z40 | HOLDS | The sentence is added to the table row and to row P20b. |
| B7 | The replay-coverage result is a count for one fit on one pool, never a live rule. | Z43, Z45 | HOLDS | The record's scope line is added to the table row. |
| B8 | The ladder's record lists a second sentence it must carry, reviewer D's. | W3 | HOLDS | Added beside reviewer C's. |
| B9 | The records say the first live join is Luan's. Two notes say every live join. | Y21 and the two rung records; N6, N12 | HOLDS | Section 5, item 7 said in this thread's own voice that every live join needs Luan's yes. It now gives the records' sentence and prints the note's wording as the note's. |
| B10 | The record's line on 2026-12-31 is not an expiry of the block. If no fix is pinned by then, part B runs on the reader as built. | W2 | HOLDS | Section 6 said the block expires. Reworded to the record's meaning. Row P9b already had it right. |
| B11 | No record names who makes the drift ruling. That it is the reviewers' rests on one note. An accepted lane decision of 2026-10-29 says a crossing is never a reason to drop the sign rule, and one form of the owed ruling is to change the sign rule. An advocate's line of the same debate names the owner as the one who decides. | Z46, Z47, Z50; the join-picking pack, part A1 and the debate; N12 | HOLDS | Section 5, item 7 no longer says in this thread's voice whose ruling it is. It prints the note as the note. Section 7 gains an item for the two sentences that do not fit together. |
| B12 | The census of 12-06 listed G10, G6, G4 and the G9 re-cut among running owners. The notes of 12-11 say they have none. | `pack/EXCERPTS-other-branches-1210.md`, the census head; N6, N10 | HOLDS, both can be true | Rule 5 gains the census line and its date. |
| B13 | The two pool-level reads have no signature line, their plan calls their seeds dev seeds, and the first result calls itself confirmatory. | Y23b, Y25, Y26 | HOLDS | The table row already says no signature line was read. It gains the plan's words for the seeds. |
| B14 | Statements in the notes that a record narrows: the pause of dev runs names no seeds in the record; the re-cut's reach rule is narrower than the note's wording; a line number called the plan's is in the pre-registration. | Z24, W16, W12 | ALREADY HANDLED | The design quotes the records for the reach rule and the line number, and does not print the seed range. None. |
| B15 | A longer list of statements that rest on a note alone. | Notes N6 to N13 | HOLDS | Merged into the list in `d2-owner-answers-fold.md`. |

## How the typed reports were tested

The reports were typed from the hand-back messages, so each was run through this folder's quote checker. The first
two were run against the copied records only (the packs, the plan, the policies, the README, tasks.md and Luan's
messages).

- The independent report: 394 quotes, 389 found. The five not found were read one by one. One is the reviewer's own
  label. Two join words across comment lines of a code excerpt. One crosses the record's bold marks. One crosses a
  line break inside a quoted block. None is a typing slip.
- The fold-check report quotes the design and the ledger as well as the records, so for it the design, the
  owner-answers ledger, the decision 6 file and the review were added to the evidence: 131 quotes, 128 found. Of the
  three not found, two carry the reviewer's own elision or cross the record's bold marks, and one is from the
  round-1 ledger, which was not in the evidence. None is a typing slip.

## C. The attribution check (3 blockers, 22 notes)

"Read" in the fourth column means this thread opened the lines the reviewer names. For C17, C21 and C22 that read
came after this file's second commit (d0fada194), which had marked them accepted on the reviewer's citation alone.
The lines were then opened, and each holds.

| Point | Rated | What it says, in short | Checked | Verdict | Change in d2.4 |
|---|---|---|---|---|---|
| C1 | BLOCKER | Row P20c is tagged OWED, but its own cell names an engine-level read and red, the basis on which rows P8b and P14d are OPEN. Part of the row has neither a record nor an owner, and one item is given to the wrong thread. | Read: plan red G-R9 (v); rows P8b and P14d; Y21's line on the widening law | HOLDS | The row moves to OPEN on the G9 campaign and red G-R9 (v). The requirement of a record of which guards together are the mechanism is dropped: it was this thread's own. Owners are named per item, and item 5's widening law is printed as its own row with no holder on record. |
| C2 | BLOCKER | K2's sentence that a presized stateless layer is defined to fail on the counted fixture is this thread's own ruling. | Read: the G2 record's control line; both sign files; the look's signature block | HOLDS | The sentence is withdrawn. K2 prints what each record says and that the link is the G3 thread's to say. |
| C3 | BLOCKER | Section 5, item 1 calls part of a decision that is Luan's already answered. The owner's answer was given to another question. | Read: Y11, Y12 | HOLDS | Withdrawn. The item says what the answer was given to, and that the whole decision is open. |
| C4 | NOTE | The lead paragraph's sentence on re-pointing claims more than the signed records. | Read: Z1, Z40 | HOLDS (same as B5) | Scope words and the refit's limits added. |
| C5 | NOTE | Row P9b says no line puts the three-task cell into part B. The folder's copy carries one. | Read (A1) | HOLDS (same as A1) | The record's line is quoted. |
| C6 | NOTE | Rule 5 says the owning threads confirmed their lines. | Read (A6) | HOLDS (same as A6) | Reworded. |
| C7 | NOTE | The table row for filtered births leaves out the default draw's harm line, and names reviewer A alone. | Read: the sign file of 12-09; the look's signature blocks | HOLDS | Harm line added to the table row and to row P4. Both reviewers are named. |
| C8 | NOTE | The ladder row carries part of one of the two sentences its record says it must carry. | Read: W3 | HOLDS (same as B8) | Both sentences are printed whole. |
| C9 | NOTE | The dev-gate bullet prints a guard result without its record's label. | Read: W4 | HOLDS (same as A2) | Label and the record's own limit added. |
| C10 | NOTE | The counted re-cut's row leaves out its harm line. | Read: W18 | HOLDS | Harm line added. |
| C11 | NOTE | Table rows 4 and 5 cut the scope and the caveats of their records, and give two limits to a note that the signed records carry. | Read: Z1, Z40, Z43 | HOLDS | Scope, caveats and reviewer C's sentence added. The two limits are cited to the records. |
| C12 | NOTE | The 256-line row drops the record's words on live use and two of its limits. | Read: Z21 | HOLDS | Added. |
| C13 | NOTE | The join-cost row leaves out a qualifier in the same bullet and a condition under which the record is owed again. | Read: Y25, Y26 | HOLDS | Both added. |
| C14 | NOTE | A quote in the dev-reads bullet is from a dose read on 20 seeds at one width, not from the 244 seeds the bullet names. | Read: W2 | HOLDS | The bullet names the dose read, its seeds and its width, and what it does not claim. |
| C15 | NOTE | Two reading rules are called signed. The copied blocks do not show either as signed. | Read: Z12, Z15 | HOLDS | Reworded in K2 and row P3b. |
| C16 | NOTE | Two sentences say every built guard's record refuses the live home by name. | Read (A5) | HOLDS (same as A5) | Reworded record by record. |
| C17 | NOTE | Two statuses in section 6 reached this thread only as relayed answers and are not marked so. | Read: N7's line R-c; N11's line G3-d; the relays file's own list | HOLDS | Both marked as relayed, with the note. |
| C18 | NOTE | Section 6's sentence that the campaign's pilots run with joins off has no place of reading. The line is on another thread's copy. | Read: Z9; N10 | HOLDS | The line is quoted with its place, beside the note's sentence about the campaign's own files. |
| C19 | NOTE | Section 5, item 7 says in this thread's voice whose ruling the sign rule is. | Read (B11) | HOLDS (same as B11) | Printed as the note's. Section 7 gains item 10. |
| C20 | NOTE | Section 5, item 4 says Luan approved a plan change and cites no place for it. | Read: Luan's message of 18:40Z in this thread | HOLDS | Reworded to what Luan asked for, and row P10 quotes the sentence. |
| C21 | NOTE | Three parked rows are headed as not Luan's. The notes say only parked. | Read: N3, item 2; N6's line C-a; the review's paragraph after decision 7 | HOLDS | Reworded as this thread's reading. |
| C22 | NOTE | K1 names an owed item, what its answer decides and who owns it, with no record for any of the three. | Read: N3's five routes | HOLDS | Reworded as this thread's question and suggestion. |
| C23 | NOTE | Row P14f quotes both sides of its record's limit and leaves the limit out. | Read: Z28's lines on T3 | HOLDS | Limit added. |
| C24 | NOTE | A quoted heading drops its own mark that the confirmation was relayed, and the claim is printed without its label. | Read: W27 | HOLDS (same as A19) | Mark and label added. |
| C25 | NOTE | A quote in row P13d is tagged with the wrong blocks. | Read (A20) | HOLDS (same as A20) | Tag corrected. |

The typed report was run through the quote checker against the records, the design at commit 83bfb0ebb, the review
and the decision 6 file: 112 quotes, 111 found. The one not found crosses a line break inside a quoted block of
its record. It is not a typing slip.

One more gap, found by this thread while folding and by no reviewer. Checking C1 meant asking where the plan's
retention read is. It is in a plan note this thread wrote on 2026-12-10 on Luan's instruction, on this thread's own
branch, and it is not on `main`. The same is true of three other plan notes of that day. The design had quoted all
four as the plan's with no place of reading. d2.4 says so in section 0's table and in section 7, item 5.

## What round 3 shows

- Round 3 found three blockers, all in the third report, and all three hold. The first two reports had rated no
  point a blocker. So d2.3 did not pass the test that rule 4 of the design's section 0 sets.
- The blockers are fixed in d2.4, and one tag moves (row P20c, from OWED to OPEN). No reviewer has read d2.4.
- The same kind of error came back a third time. Round 1 found claims this thread wrote itself. Round 2 and the
  owners found lines that said a record did not exist. Round 3 finds this thread's own rulings (C2, C3), sentences
  wider than their records (B5, B9, C4, C11), lines marked as relayed that a record in this folder already carried
  (A1, A3, A4), and results printed without the limits or harm lines their records bind to them (C7 to C14, C23).
- The stop rule set before the round said: if no blocker, fold and stop. It had no branch for a blocker found in
  the last round. What this thread did about that is in the design's section 9: one reviewer reads every line that
  d2.4 changed, and the outcomes are written there before the read.

## D. The read of what d2.4 changed

In at 00:07 CST on 2026-12-11: no blocker, 17 notes. The report as typed is `d2-round3-changed-lines.md`. By the
design's section 9, written before the result, the notes are listed here and not folded. This thread did not re-derive
them from the records. Each row gives the reviewer's point in short, in this thread's words. The report has the
reviewer's own words and its sources. The line numbers are those of the design as the reviewer read it (commit
6da850e19). The design has gained lines since: add one to a line number above 7, two above 69, and ten above 999.

| Point | Design line (d2.4) | The reviewer's note, in short |
|---|---|---|
| D1 | 388 | Row P20c: the tag fits, but the only procedure the cell quotes is this thread's own unmerged plan note, and two limiting lines of that note are left out. |
| D2 | 977 to 979 | The parity with rows P8b and P14d is stated more strongly than the plan carries. |
| D3 | 388 | Item 6 (copy-form transport) is given to the join-caller thread, while the join design's record says it is another pull request's code and waits on that owner. |
| D4 | 284, 388 | Where the design says it read no record of who holds the row, the next sentence of the record it quotes, and the census's list of running owners, bear on that and are not printed. |
| D5 | 886, 388 | The withdrawal describes the old sentence as wider than it was (it was scoped to the live brain), and the cell does not print the plan's scratch-brain limit. |
| D6 | 47, 759, 956 | Of the two corrections said to rest on answers with nothing pushed, the relay names a pull-request commit for one, and two lines state an absence as fact. |
| D7 | 66, 1002 | Two reviewers read d2.3, not three, and one of those two found no blocker. Section 9's table has it right. |
| D8 | 122 | One sentence on the G9 re-cut is given to the coordinator here and to reviewers C and D in section 7, item 7. |
| D9 | 123 | The census's list of running owners does not name R2. It lists R2 first among the parts with no running owner. |
| D10 | 146 | The changed head table now contradicts an unchanged sentence at line 755, that no owner's head moved. |
| D11 | 185 | The heading of the 43-seed record, which calls that read confirmatory, is left out. |
| D12 | 383 | The sentence that the campaign is not registered is wider than its record and states another thread's absence as fact. |
| D13 | 730 | A sentence states as fact what is absent from another thread's files. It rests on relayed words only. |
| D14 | 722, 189, 360, 520 | Four places drop the mark, carried by their records, that a confirmation or signature was relayed. |
| D15 | 828 | The third form called published is this thread's own reading, and the round 5 notes label it so. |
| D16 | 644, 649 | Two flat sentences on the owner's answer are this thread's reading. The records support only the narrower sentence in the same item. |
| D17 | 184 | The quoted sentences limit five legs, not two. |

Not rated by the reviewer: the git statements in the changed text, which it could not check with read-only tools.

Two notes were then read against the blocker definition, because the reviewer tied each to a blocker of round 3. D3
(tied to C1): the last cell of row P20c lists the join-caller thread for items 3 and 6, and the join design's own
record says of item 6 that it is another pull request's code and that the build waits on that owner's answer (block C5
of `pack/EXCERPTS-join-picking-1210.md`). The note holds. It is one wrong name in a list of where each guard's read
stands. The row's tag, its quotes, its record and its other owners are not touched by it, and row P6b of the same
design says the blocker is not the join design's own to clear. Not a blocker by section 0's definition. D16 (tied to
C3): the two sentences say that the owner's answer of 2026-10-29 does not answer decision 1 and that the decision is
open. They are this thread's reading and are wider than the records (blocks Y11 and Y12 of
`pack/EXCERPTS-after-d21-1210.md`), as the note says. They leave the decision with Luan and decide nothing for Luan.
Deciding it for Luan is what made C3 a blocker in d2.3. Not a blocker by the same definition. Both stay listed and
unfolded. The other 15 ratings rest on the reviewer.

What this leaves. The design carries these 17 sentences as d2.4 wrote them, and its head and section 9 now say so.
No further read follows in this thread. If Luan asks for the notes to be folded, the fix for each is to cut the
sentence back to its record, as section 9 says for a blocker.

## E. The fold of the 17 notes (design d2.5)

Luan wrote in this thread on 2026-12-11 at 00:17 CST: "fold". Each note in section D was read against the record
lines the reviewer cited, in this folder's copies. All 17 hold. The table says what d2.5 changed for each. A cut
removes this thread's wording. A quote puts the record's own words in its place. Nothing here is a new claim about
another thread's work, with one exception that is marked.

| Note | Read against | What d2.5 changes |
|---|---|---|
| D1 | The plan copy on this branch, row G9's dated note of 2026-12-10 | Quote added to row P20c: the note's own two limiting lines, that the row lacked the procedure and a reading per arm, and that no seed is read under the note before the campaign pre-registration carries it. |
| D2 | The same plan row | Cut in sections 8 and 9: the clause that row P20c is OPEN by the same rule as rows P8b and P14d. |
| D3 | `pack/EXCERPTS-join-picking-1210.md`, block C5, item R3 | Row P20c: item 6 is taken from the join-caller thread's entry, and the join design's own sentence on whose code it is stands in its place. |
| D4 | `pack/EXCERPTS-after-d21-1210.md`, block Y21; `pack/EXCERPTS-other-branches-1210.md`, the census's first list | Cut in section 1, item 5, and in row P20c: the sentence that this thread read no record of who holds the widening row. Quotes added: the next sentence of Y21 and the census's entry. Both are marked unconfirmed by the owner. |
| D5 | The diff from d2.3 to d2.4; the plan's row G9 | Section 8 and row P20c now give the old sentence its own scope, a read on the live brain. Quote added to row P20c: the plan's line that G9 runs in scratch brains. |
| D6 | `pack/RELAYS-coordinator-1211.md`, note N7, lines R-b and R-c | Cut in three places: the statement that nothing was pushed for the two corrections, and that no pushed record carries them. They now say only that the two rest on the reader thread's relayed answer. |
| D7 | `d2-round3-independent.md`, its head; section 9's table | The head's count is corrected: three reviewers, of whom two read d2.3. The sentence under research round 5 no longer says the reviewers read the design. |
| D8 | N10 | The words on the G9 re-cut are given to reviewers C and D, as relayed, in section 0 as they already were in section 7. |
| D9 | The census in `pack/EXCERPTS-other-branches-1210.md` | Section 0 now says four of the five were listed with running owners and R2 first among the parts with none. |
| D10 | Section 0's table; `pack/freshness-sweep-1210.md` | The sentence in section 7 that no owner's head moved is replaced by one that names the G3 landing branch. Marked exception: a new paragraph under section 0's table says pull request 31 moved again at 00:16 CST, by this thread's own fetch. |
| D11 | Y25's heading | Quote added to section 1's table: the 43-seed record's own heading. |
| D12 | `pack/EXCERPTS-owner-answers-1211.md`, block W12 | Cut: the clause that the campaign is not registered. The quote of W12 stays. |
| D13 | N10 | Cut: the clause that the campaign's own files do not carry the line. The relayed words and their three places stay, given to reviewers C and D. |
| D14 | `pack/EXCERPTS-sweep-1210.md`, blocks Z15 and Z20; `pack/g3-learnability-look-1208.md`, two signature headings | Quotes added in four places: each record's own mark that the confirmation or signatures were relayed. |
| D15 | `research-round5-digest.md`, section A | The third form is called this thread's own reading of a published result, not a published form. |
| D16 | Y11 and Y12 | Cut: the clause that the owner's answer does not answer decision 1, and the sentence that the whole decision is open. The narrower sentence stays. |
| D17 | `pack/EXCERPTS-sweep-1210.md`, block Z21 | The count of limited legs is corrected from two to five. |

d2.5 was checked by script as each draft before it: every quote searched in the records, the row count, line
lengths and the word lists. One reviewer then reads every line d2.5 changed. Its result is added below.

## F. The read of what d2.5 changed

In at 00:40 CST on 2026-12-11: no blocker, 9 notes. The report as typed is `d2-d25-changed-lines.md`. By the design's
section 9, written before the result, the notes are listed here and are not folded unless Luan asks, and no further
read follows unless Luan asks. This thread did not re-derive them from the records. Each row gives the reviewer's
point in short, in this thread's words. Line numbers are those of d2.5 as the reviewer read it (commit 4a44df28a).

| Point | Design line (d2.5) | The reviewer's note, in short |
|---|---|---|
| E1 | 304, 409 | No record read ties the census's entry for pull request 17 to the readout-widening law of item 5. In Y21 the sentence added from the record is in a different paragraph from the one that makes the law its own row. |
| E2 | 130 to 131 | N10 mixes voices and is not marked verbatim, so the record does not settle who spoke the words on the G9 re-cut. d2.5 put one flat attribution in place of another. |
| E3 | 409 | The parity with the other G9 rows was cut in sections 8 and 9 and stays in row P20c's own cell. |
| E4 | 409 | The sentence quoted for item 6 is from the join design's second round, where it is about the encoder swap. The third round lists two blockers. A later draft in the same pack carries a rule from that owner, which the cell leaves out. The line has no mark that the owner did not confirm it. |
| E5 | 409 | Of the two quotes called the note's own limits, only the second is a limit. The first introduces what the note adds. |
| E6 | 161 to 167 | The new paragraph on pull request 31 says in this thread's voice that the ruling was made, while the folder's records call it a lean and hold only relayed words on its signing. It also leaves out the read's result, so a reader of the design alone cannot tell that the hold on joins stands. |
| E7 | 166 to 167 | The list of places that describe the ruling as owed is not complete: the head, section 6 and section 9 also do. |
| E8 | 163 to 164 | The sentence on which files the newer commits change is narrower than this folder's own record of one of them. |
| E9 | 1031 to 1033 | No file in the folder carried this thread's offer to Luan, so the scope given to Luan's word rested on a message the folder did not hold. |

Three of the nine (E6, E7, E8) are about the one paragraph that d2.5 added in this thread's own voice. For E9, the
words of the offer are now in `d2-d25-changed-lines.md`, typed from the thread's record of the message. Not rated by
the reviewer: the git statements. It could check that no tag moved only from the diff.

What a reader of the design should take from E6 until it is folded: by the join thread's result file, as this thread
read it at commit 12079f804, the read failed and the limit on joins stays at 1,024 (`pack/RELAYS-coordinator-1211.md`,
under N19).

Two of the nine were then read against the blocker definition, because each is a status line about another thread
that d2.5 itself wrote. E4: the note holds. Block C7 of `pack/EXCERPTS-join-picking-1210.md`, a later draft in the
same pack, lists a rule from the owner of pull request 14 under which joined rows are kept across any swap. So the
cell's sentence that the build waits on that owner's answer may be out of date, and this thread did not ask that
owner. The quote is carried by its source, the row keeps its record and its owners, and the sentence decides
nothing. Not a blocker by section 0's definition. E6: the note holds. The paragraph reports a ruling as made on
relayed words and on commit subjects, and it decides nothing. Not a blocker by the same definition. Both stay
listed and unfolded. The other seven ratings rest on the reviewer.

The count of rows per tag in d2.5, by script: FIXED 17, DECIDED 6, OPEN 14, OWED 5, LUAN 4, 46 in all, as in d2.4.

What the fold showed. Eight of the nine notes are on text that d2.5 wrote: five on the sentences put in place of
the 17, and three on the new paragraph. Where the fold only removed words, no note came back. Where it added a
quote with a lead-in clause in this thread's voice, the lead-in drew a note. A next pass, if Luan wants one, should
only delete.

## G. The delete pass (design d2.6)

Luan wrote in this thread on 2026-12-11 at 01:19 CST: "delete". Each of the nine noted passages of section F is
removed from the design, and no word is added in its place. Lines were rewrapped after the removals. Besides the
removals, d2.6 adds one paragraph in section 9 and two sentences in its head that record this pass, and changes the
draft number. No reviewer read d2.6. The checks by script were run again: every quote searched in the records, the
count of rows per tag, line lengths and the word lists.

| Note | What d2.6 removes |
|---|---|
| E1 | Section 1, item 5: the sentence on the census's entry for pull request 17, and the sentence after it that leaned on it. The next sentence of Y21 stays there, where it follows the record's own preceding sentence. Row P20c: the clause that joined that sentence to the widening law, with its mark. |
| E2 | Section 0, rule 5: the words that gave the phrase on the G9 re-cut to a speaker. What is left says the phrase is relayed and names note N10. |
| E3 | Row P20c: the clause that likened the row to the other rows that wait on G9. |
| E4 | Row P20c: the whole sentence on item 6 and another owner. |
| E5 | Row P20c: the first of the two quotes, and the plural ending of the word before them. |
| E6 | The paragraph on pull request 31: the sentence on what its commit subjects name. |
| E7 | The same paragraph: the sentence listing the places that describe the ruling as owed. |
| E8 | The same paragraph: the sentence on which files the commits change, and the sentence after it that leaned on it. |
| E9 | Section 9: the two sentences on this thread's offer to Luan and on what held until Luan asked. |

What the removals leave unsaid. With E6 to E8 gone, the design says only that pull request 31 moved and where this
thread's record of it is. Its head, section 5, item 7, section 6, section 7, item 10 and section 9 still describe the
ruling on the sign rule past 1,024 units as owed or not made. By the coordinator's notes N17 to N19 and the join
thread's result file, a read under reviewers C and D's lean was run and failed, and the limit on joins stays at 1,024
(`pack/RELAYS-coordinator-1211.md`). A reader should take those places with that record.
