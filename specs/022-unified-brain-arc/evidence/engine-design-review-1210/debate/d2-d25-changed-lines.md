# The read of what design d2.5 changed (2026-12-11, 00:27 to 00:40 CST)

Reviewer: accuracy reviewer (`egm-codebase-details`), read-only. It was given design d2.5, the diff of the design
from d2.4 (commit 8e5a464dd) to d2.5 (commit 4a44df28a), the earlier reviewer's 17 notes, section E of
`d2-round3-fold.md`, and this folder's packs and copies of the plan and of Luan's messages. It was asked to read
every line the diff adds or changes: who said what, whether each sentence fits its record, whether each of the 17
notes got the change section E says it got, and whether any tag moved. The brief defined a blocker as section 0 of
the design does. This is one reviewer reading the changed text. It is not a debate round.

The report below is the reviewer's. It was typed from the hand-back message, not copied by script, so a slip of
typing is possible. Only the indentation that the harness adds to each line was removed. The design's section 9
said, before this result was in, what follows from it: the notes are listed in `d2-round3-fold.md` and are not
folded unless Luan asks, and no further read follows unless Luan asks.

````text
RESULT: NO BLOCKER, 9 NOTES

R = D:\AI-project\spiking-neural-data-lake\specs\022-unified-brain-arc\evidence\engine-design-review-1210
Design = R\engine-design-2026-12-10.md (d2.5 line numbers)

E1 | NOTE
Design line 304: "The census of 2026-12-06 lists "widening (17)" among the parts with running owners." Line 409: "Item 5's widening law is "its own row"; the record that says so adds "That part was to come from the landing thread's readout-width growth." (Y21)"
Source: R\pack\EXCERPTS-other-branches-1210.md L261-265, L290-291; R\pack\EXCERPTS-after-d21-1210.md L883-884, L889-894
The census's only other words on pull request 17 are "paused Dec 2 by Luan until input widening" and "Waits on the widening pilot cell (PR 17)", and it names the landing branch as PR 18; no record read ties "widening (17)" to the readout-widening law of item 5. In Y21, "That part" is the reader side of the JOIN arm as built ("was to come from"), in a different paragraph from decision item 6 that makes the law "its own row", so line 409's "adds" joins two paragraphs the record keeps apart.

E2 | NOTE
Design lines 130-131: "For the G9 re-cut the words "owed (coordinator holds it)" are reviewers C and D's, as the coordinator relayed them (note N10)."
Source: R\pack\RELAYS-coordinator-1211.md L145-152 (N10), L108 (N6)
N10 is headed as C and D's joint answer but is not marked verbatim and mixes voices: it names "C+D" in the third person, says "send me the path and sha", and "print it as owed" has the same form as the coordinator's own "print them as "unconfirmed, owner idle"" in N6. The record does not settle who spoke the quoted words, so d2.5 replaces one flat attribution with another; rows P8b (L400), P14d (L408) and section 6 (L750 heading) still cite only "note N10".

E3 | NOTE
Design line 409: "so the row is OPEN, like the other rows that wait on G9."
Source: R\debate\d2-round3-changed-lines.md L22-25 (D2); R\debate\d2-round3-fold.md L191 (section E, D2); R\sources\PLAN-on-this-branch.md L2057-2063, L2075
Section E's cut was made where it says (sections 8 and 9, design L908-910 and L1001), but the same parity with the other G9 rows stays in row P20c's own cell, in a line d2.5 rewrote. The same cell now quotes "What this row lacked is the procedure and a reading per arm", which is the reason D2 gave for the parity being stronger than the plan.

E4 | NOTE
Design line 409: "Item 6 is a blocker that the join design's record gives to another owner: "That is PR 14's code; the build waits on its owner's answer." (row P6b)."
Source: R\pack\EXCERPTS-join-picking-1210.md L856-861, L911-917 (block C5, r2, item R3), L991 (block C6, r3), L1143-1144 (block C7)
The quote is verbatim in r2, where "That" is `replace_encoder`; r3 lists "the encoder question with PR 14" and "copy-form transport ... overwriting a joined row" as two blockers, and row P6b (L383), which the cell cites, quotes r3 and does not print this sentence. The same pack's later draft carries "PR 14 thread's encoder-swap rule (4840fd05): joined rows kept across any swap", which the cell leaves out, and unlike item 5 the line has no "unconfirmed by that owner" mark.

E5 | NOTE
Design line 409: "The note's own limits: "What this row lacked is the procedure and a reading per arm", and "No seed is read under this note before the campaign pre-registration carries it.""
Source: R\sources\PLAN-on-this-branch.md L2075-2078, L2085-2086
Both quotes are verbatim. The first is not a limit in the record: it ends in a colon and introduces the procedure and reading that the note itself adds; only the second is a limit on the note.

E6 | NOTE
Design lines 161-163 and 166-167: "The subjects of its commits after bea314b3a name a drift ruling past 1,024 units by reviewers C and D, a read under it, that read's result ..." and "The places in this document that describe that ruling as owed ... were written before it"
Source: R\pack\RELAYS-coordinator-1211.md L431-434, L439, L444-451, L454-457
"written before it" states in this thread's voice that the ruling is made, while the folder's own record says "This thread read no signed record of that ruling", N19 calls it "the C+D joint lean", and the only signature words are the coordinator's relay. The paragraph also leaves out the result that the same file carries, "**FAIL. No lift (JOIN_GROWTH_LIMIT stays 1,024).**", so a reader of the design alone cannot tell that the hold stands.

E7 | NOTE
Design lines 166-167: "The places in this document that describe that ruling as owed (section 5, item 7; section 7, item 10) were written before it and are not rewritten in d2.5."
Source: design L62-63, L744, L956-957
The list reads as complete and is not: the head says the ruling "is not made yet" (L62-63), section 6 says "The sign rule is "still unruled" in the join thread's words" (L744), and section 9 quotes "The drift past 1,024 is still unruled" (L956-957).

E8 | NOTE
Design lines 163-164: "Those commits change `src/snn_data_lake/growth/feed_readout.py` and two test files."
Source: R\pack\RELAYS-coordinator-1211.md L444-447
This thread's own record in the folder says commit 12079f804 "adds `docs/handoff/join-scale/drift-read/RESULT-1211.md` (41 lines)", so the sentence, read as the list of what the commits change, is narrower than the folder's record.

E9 | NOTE
Design lines 1031-1033: "This thread had offered that word as the way to have the 17 noted sentences cut back to their records, with one more read to follow. So the lines above, that the notes are not folded and that no further read follows, held only until Luan asked."
Source: R\debate\d2-round3-fold.md L177-179; R\sources\luan-thread-quotes.txt and R\sources\luan-chat-quotes.txt (no entry); design L1018
No file in R carries the offer. The only record of what was put to Luan is the ledger's "No further read follows in this thread. If Luan asks for the notes to be folded, the fix for each is to cut the sentence back to its record", which covers the fold and not a further read, so the scope given to Luan's one word (a fold plus this read) rests on a message the folder does not hold.

NOT VERIFIABLE WITH READ-ONLY TOOLS (not rated)
- That draft d2.4 is commit 8e5a464dd (design L8, L1029). Other files in R give c60f09f8b and 6da850e19 for d2.4 at earlier stages.
- Pull request 31's heads 12079f804 and 20d3e4b42 and the fetch times 00:16 and 00:23 CST (L160-161). They match R\pack\RELAYS-coordinator-1211.md L444 and L454, which is this thread's own record of its commands.
- The commit subjects after bea314b3a beyond the two the folder carries (RELAYS L445, L454): a drift ruling by reviewers C and D, a read under it, and a pre-data line for an attribution read (L161-163).
- Which files those commits change, and that the folder's copies of feed_readout.py are from bea314b3a and older heads and were not compared (L163-165).
- That the G3 landing branch is the only head that moved between the sweep's fourth check and the 23:37 fetch (L775-776); R\pack\freshness-sweep-1210.md L179 shows only that the sweep compared it at 2d709726d.
- Tags: the diff moves no row across a section 3 heading and the counts line (L169-171) is unchanged, so no tag changed. This rests on the diff alone, because R\sources\wip-design-d24.md already carries d2.5's text ("fold" at L74 and L1031) and no d2.4 copy is in R.
- The owner messages "send them" and "fold" were taken as genuine per the brief; 06:17:30Z is 00:17 CST as the design says. D:\AI-project\spiking-neural-data-lake\docs\POLICIES.md was not opened: no changed line quotes a policy.
````

A fact the reviewer could not have: the offer it names in E9 was in this thread's message to Luan at 00:16 CST on
2026-12-11, which ended with the words below. They were typed from the thread's record of that message, and no file
in this folder held them before this one.

````text
Next: reply "fold" if you want the 17 sentences cut back to their records. That costs one more reviewer read, about 20 minutes.
````
