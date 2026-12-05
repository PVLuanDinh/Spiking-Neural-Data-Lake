# Freeze checklist extractor: planted reds (D-717 ruling G)

Script: freeze_checklist.py (same folder). All predictions below are HAND-DERIVED from reading r15 and the script; nothing was run by this lane. Counts marked (probe) come from a read-only token listing of r15 made while writing, not from the script. Any prediction that fails on the first run is a finding about the script or about this file, not a reason to bend either.

Common setup: copy r15 to a scratch file (never edit r15). Use the same --allow on every run: --allow p1-departures-freeze-record,cond3-inputs-590,checklist-extract-11,freeze-time-compare-11

Scope rules the script applies (read these before judging a plant): R1 to R3 and the body-state side of R4 and R5 read only text OUTSIDE sections whose heading contains "CHANGE LOG" or "OWED INDEX" (case-insensitive; a section ends at the next heading of equal or higher level). The index side of R4 reads the LAST section whose heading contains "OWED INDEX" (the r15 OWED INDEX, line 2433). Sub-heading state words in that index: BEFORE, AFTER, UNCLASSIFIED, DISCHARGED. R1 fires only if zero live tokens parse (blind instrument).

## P0: real r15, no edit

Command: python freeze_checklist.py PREREG-GAP4-STANDING-PROBLEM.r15.md --allow p1-departures-freeze-record,cond3-inputs-590,checklist-extract-11,freeze-time-compare-11

Predicted counts (hand-derived from the r15 OWED INDEX lines 2439-2571, with (probe) token counts): BEFORE ids=5 tokens=5; AFTER ids=72 tokens=72; UNCLASSIFIED ids=0 tokens=0; DISCHARGED ids=46 tokens=47 (46 not 47 because of the baseline finding below; p3-row-12 carries two DISCHARGED tokens, lines 664 and 676, same state, not a red).
Predicted open BEFORE list: line 4 confirm-r15-hdr; line 575 p1-departures-freeze-record; line 607 cond3-inputs-590; line 668 checklist-extract-11; line 669 freeze-time-compare-11.

Predicted findings, in print order (3, so "CHECKLIST RED: 3 findings", exit 1):
- RED R2 line 295: near-miss token. Cause: the token [DISCHARGED: ruleB-hydrated-premise, ...] has a capital B in its id, which breaks the id grammar [a-z0-9][a-z0-9-]*, so it is not a live token. (probe: it is the only damaged token outside change logs.)
- RED R4 line 2530: id ruleB-hydrated-premise is in the OWED INDEX but has no live token in the body (same cause).
- RED R6 line 4: open BEFORE id not in --allow: confirm-r15-hdr (stays red until its confirm closes, as the orchestrator expected).
So the ids red are confirm-r15-hdr (R6, expected) and ruleB-hydrated-premise (R2 plus R4, NOT expected: a real defect in r15 found by the script). Fix options, orchestrator's choice: rename the id to lowercase in line 295 and in index line 2530 (and the r15 change-log quote if any), or widen the id grammar. After a lowercase rename, P0 should print exactly one finding (R6 confirm-r15-hdr) and the plants below drop their baseline.

Every plant below must ADD exactly the stated findings on top of the P0 baseline (3), keeping the baseline ones.

## P1: extra open BEFORE token on a new line, not in the index

Edit (r15 copy), old string (occurs once, line 1):
# PREREG-GAP4-STANDING-PROBLEM.r15 -- pre-registration of the percept standing problem
New string (the old line, then a blank line, then a new line):
# PREREG-GAP4-STANDING-PROBLEM.r15 -- pre-registration of the percept standing problem

Planted line. [OWED-BEFORE-FREEZE: planted-extra-1]
Expected added findings (total 5): RED R4 line 3 "id planted-extra-1 is a live token but is not in the OWED INDEX"; RED R6 line 3 "open BEFORE id not in --allow: planted-extra-1". BEFORE ids=6 tokens=6. Line numbers of the other open BEFORE ids shift by 2 (confirm-r15-hdr 6, and so on).

## P2: one live BEFORE token stripped of its opening bracket

Old string (occurs once, line 607): [OWED-BEFORE-FREEZE: cond3-inputs-590]
New string: OWED-BEFORE-FREEZE: cond3-inputs-590]
Expected added findings (total 5): RED R2 line 607 near-miss (colon form without the opening bracket); RED R4 line 2441 "id cond3-inputs-590 is in the OWED INDEX but has no live token in the body". BEFORE ids=4 tokens=4. No R6 change (the id was allowed anyway).

## P3: one index entry deleted

Old string (occurs once, whole line including its newline, index line 2442):
- checklist-extract-11 | section 11 | r14 line 666 (r15 added token) | state: open
New string: empty (the line is removed).
Expected added finding (total 4): RED R4 line 668 "id checklist-extract-11 is a live token but is not in the OWED INDEX". Counts unchanged from P0.

## P4: one id both open and discharged in the body

Old string (occurs once, line 692): [OWED-AFTER-FREEZE: step12-12]
New string: [OWED-AFTER-FREEZE: step12-12] [DISCHARGED: step12-12, D-999]
Expected added finding (total 4): RED R5 line 692 "id step12-12 is both open and discharged in the body (lines 692,692)". No R4 state finding for this id (the script skips the state compare when R5 owns it). Counts: AFTER ids=72 tokens=72; DISCHARGED ids=47 tokens=48.

## Order and acceptance

Run P0 first, then P1 to P4, each on a fresh copy. The script is accepted when every plant fires exactly its stated RED rule with the stated line, P0 prints its predicted baseline, and a final green control passes: a copy of r15 with the ruleB id lowercased at line 295 and index line 2530, run with --allow the four ids plus confirm-r15-hdr, must print "CHECKLIST GREEN: 0 open before-freeze ids outside the allow list; 5 allowed ids closed by the freeze record: ..." and exit 0 (HYPOTHESIS: no other damaged token exists; the probe found none).

## Evidence mode (round 2): freeze_checklist.py --evidence FILE.md [--root DIR ...]

What it does: for each line of FILE.md, pairs every file name ending .md, .py, .json or .log with the hex digest (12 to 64 lowercase hex characters) that follows it on the same line before the next file name; if none follows, with an unused digest written as "sha" or "sha256 <hex>" before the name. Resolution order: the folder of FILE.md, then D:\AI-project\lanes\tickets\ENGINE-INT-1119, then each --root folder (a path with folders is tried whole, then by its base name). A claimed digest that is a prefix of the computed sha256 matches. RED E1 line N: NAME claimed <hex> computed <hex12>; RED E2 line N: NAME not found; RED E3 (my addition) if no pair parsed at all, so a blind checker cannot print GREEN. Exit 0 prints "EVIDENCE GREEN: <k> digests verified"; exit 1 prints the reds then "EVIDENCE RED: <n> findings (<k> digests verified)". The --root option is my addition: three digests in the real file name lane-head files that are not in the two default folders.

All predictions are HAND-DERIVED from reading FREEZE-RUNS-GAP4-1129.md as it stood when read (13 lines; line 12 appears cut after about 494 characters, so the file may still be growing, HYPOTHESIS: re-derive if it changed) and from sha256sum reads of the files named (a read, not a run of the script).

### P6: the real FREEZE-RUNS-GAP4-1129.md

Command: python freeze_checklist.py --evidence D:\AI-project\lanes\tickets\ENGINE-INT-1119\FREEZE-RUNS-GAP4-1129.md
Pairs the script will check (line: name, claimed digest):
- line 5: freeze_checklist.py ade6f8704761 ; PREREG-GAP4-STANDING-PROBLEM.r18.md 78aeb2790a04b984e7d43c2aa95ff9cebbb98739a29af5e71fdd57aeca955bb0
- line 6: freeze_compare.py f7cf19971d4d
- line 8: gap4_cap_printer.py a7fedf723b5b97339383f6884673fa67147331e0349ce4653deaa6c6474b8512 ; pool_selection.py 07d (full 64-hex digest as written in the file)
- line 9: gates/sample_size_gate.py 0a2d2317501a
- line 12: DEBATE-GAP4-FREEZE-VERDICT-fable.md 6095155604c9
Names without a digest after them (FREEZE-FACTS-GAP4.md on lines 5 and 6, the r18 path and ssg_run.py on line 9, seedscan.py and c9scan.py on line 10, the memory file on line 12) are not checked. Line 7 has no file name, so its hashes are not checked.

Predicted today (verified by sha256sum reads: r18 78aeb279..., freeze_compare.py f7cf1997..., DEBATE verdict 60951556... match; freeze_checklist.py is now 46f625865ca2, so its claim is stale):
- RED E1 line 5: freeze_checklist.py claimed ade6f8704761 computed 46f625865ca2 (the round 2 edit changed the script; the claim at line 5 must be refreshed to the final sha after the last edit, and it names the script run in item 1, so the orchestrator decides whether item 1 must be re-run on the new script)
- RED E2 line 8: gap4_cap_printer.py not found
- RED E2 line 8: pool_selection.py not found
- RED E2 line 9: gates/sample_size_gate.py not found
- EVIDENCE RED: 4 findings (3 digests verified), exit 1.
The three E2 files are lane-head files at 47ee84fc: none is in ENGINE-INT-1119 (test -f read). Pass --root with the folder that holds them (gates/ resolves under a repo root; the other two by base name); where that folder is was not read here (HYPOTHESIS: the int3 lane worktree at 47ee84fc). After the claim at line 5 is refreshed and the roots are given, predicted GREEN with 7 digests verified (the five above on lines 5, 6, 8, 9, 12 plus the two on line 8 count as: freeze_checklist.py, r18, freeze_compare.py, gap4_cap_printer.py, pool_selection.py, sample_size_gate.py, DEBATE verdict; hand-counted), provided the three lane files really hash to the claims.

### P5: one hex character of one digest changed (on a COPY)

Copy FREEZE-RUNS-GAP4-1129.md to a scratch name (never edit the original). Old string (occurs once, line 6): freeze_compare.py sha f7cf19971d4d
New string: freeze_compare.py sha f7cf19971d4e
Command: same as P6 on the copy (the copy's folder is searched first, then ENGINE-INT-1119, so the name still resolves).
Expected: RED E1 line 6: freeze_compare.py claimed f7cf19971d4e computed f7cf19971d4d, added to the P6 baseline findings (so 5 findings and 2 digests verified, not 3, when run without --root). With the refreshed line 5 and the --root folders, P5 alone must print exactly one finding, E1 on line 6.

## Per-token listing (round 3): token_listing.py PREREG.md [--root DIR ...] [--out FILE.md]

Separate script (imports nothing from freeze_checklist.py; the token grammar and the change-log/OWED INDEX exclusion are copied). One line per live token: id | line | state | cited text (DISCHARGED: the text after the first comma; open: "-") | name=<sha256 first 12 now> or name=NOT-FOUND per file name in the cited text | D-n=row per decision-row id. A digest of 12 or more lowercase hex characters right after a file name (optionally written "sha " or "sha256 ") is compared with the computed sha256 (prefix match): a difference prints MISMATCH(claimed <hex>) on that line. NOT-FOUND is reported, not red. Ends with counts, files line, and LISTING GREEN (exit 0) or "LISTING RED: <k> mismatches" (exit 1). "D-n=row" is a literal marker that the cite names a decision row; the script does not look the row up (my reading of the brief). If no live token parses at all it prints a blind-instrument line and goes RED.
Predictions are HAND-DERIVED from a read-only probe of PREREG-GAP4-STANDING-PROBLEM.r21-FROZEN.md (sha256 first 12 at probe time: e4e89f169462) and test -f reads, not from running the script. Re-derive if the file's sha has changed.

### P7: wrong digest appended to one DISCHARGED token (on a COPY of r21-FROZEN)

Old string (occurs once, line 9): [DISCHARGED: confirm-r20-hdr, superseded by confirm-r21-hdr]
New string: [DISCHARGED: confirm-r20-hdr, superseded by confirm-r21-hdr, PANEL-CONFIRM-GAP4-r18-opus.md 0123456789ab]
Command: python token_listing.py <copy>
Expected: the line for confirm-r20-hdr reads "confirm-r20-hdr | 9 | DISCHARGED | superseded by confirm-r21-hdr, PANEL-CONFIRM-GAP4-r18-opus.md 0123456789ab | PANEL-CONFIRM-GAP4-r18-opus.md=<12 hex of the real file> MISMATCH(claimed 0123456789ab)"; files line "32 resolved, 2 not found; 1 mismatches"; last line "LISTING RED: 1 mismatches"; exit 1. (The file name resolves from the ENGINE-INT-1119 folder even if the copy sits elsewhere.) The same copy without the edit must be P8.

### P8: the real final bytes of r21-FROZEN

Command: python token_listing.py D:\AI-project\lanes\tickets\ENGINE-INT-1119\PREREG-GAP4-STANDING-PROBLEM.r21-FROZEN.md
Predicted (hand-derived from the probe): counts: BEFORE=6, AFTER=75, UNCLASSIFIED=0, DISCHARGED=56, total=137; files: 31 resolved, 2 not found; 0 mismatches; LISTING GREEN, exit 0. The cited texts hold no hex digest today, so no MISMATCH is possible until one is written (that is what P7 plants). Of the 33 file-name occurrences in DISCHARGED cites (12 distinct names, 24 tokens), the two NOT-FOUND are text fragments, not files: "-code-opus.md" (from "PANEL-CONFIRM-GAP4-r6-stats, -method, -code-opus.md") and "r13-method-opus.md" (from "r10-code and r10-stats ... r13-stats-opus.md and r13-method-opus.md"); the other ten names exist in the folder. 37 D-n references appear in the cited texts. The 6 BEFORE tokens in a file named FROZEN are as the probe found them: this lister does not judge them (freeze_checklist.py does).
