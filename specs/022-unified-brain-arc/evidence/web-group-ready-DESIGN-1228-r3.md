# When a skill that hears looked-up facts counts as learned (r3)

2026-12-28, architecture thread. The text owed by pairs-group-born-DESIGN-1227.md section 6, item T11 ("what counts as a ready part when its answer comes from a record"), before the web test. The code is built beside this text as a first draft, off like the rest of the web row, and not pushed (build-web-group-ready/). It changes with your answers. r1 (6777ca429e2b) was never signed; r2 adds the last sentences of R1, R2, R5 and R6, and section 6.

## 1. What is missing
A web group has two parts that are questions ("born before 1850?", "higher than 4,000 m?"), not recipes. Today
- the brain's door can't teach it: each part's answer in a lesson comes from that part's own held read, and these parts have no recipe. The tests put a fixed answer into the part by hand;
- it can't be marked solved: the mark needs both parts solved (COMPOSITE_PARTS_UNSOLVED). `work_out` takes only a solved group, so without the mark the web test can't run;
- its retention checks (the probe, the held_out.v1 record, the grower's held read) read the parts too.

## 2. The rule
**R1. A lesson for a web group states its two facts.** The lesson's own words give them: "first yes, second no, so the answer is L". `teach` takes them as `part_said`, one yes or no for each part, only for a group with `web`, and never together with `part_turns` or `part_events`. The door turns them into the two deliveries. The row keeps `part_said`, so a restart applies the same lesson and reads nothing. A web group takes no other kind of lesson, and it is asked only by its held read, so its door has no `read`.

**R2. No web fact gets into a lesson.** The signed line "no lesson, weight or label can hold a web fact" stays. The caller of `teach` is the lesson program, and three things keep it so:
- `web_think.py`, `web_inbox.py` and `web_fetch.py` don't import or call `teach` (a test reads their source, as T8's does);
- a lesson's text that holds a name with any web row (record, guess, answer, owner's word) is refused. The name counts as a whole word, capital or not, so "Ur" isn't found in "during";
- the lessons' names are made up, or come from a fixed list with the facts stated as "suppose".

**R3. A web part is ready when its line can be trusted to answer, not when a recipe is solved.** Ready means:
1. its line is in the signed table (`LINES`), and
2. the code that reads the sources for it is the signed one: the sha256 of `web_lookup.py`'s birth and height rules equals the one written beside the table. Today the reader's sha is 14bdc3f68cdb (A, B, C, D, 2026-12-27).

No network is needed for this, so being offline doesn't undo it. Any change of the reading rules makes the part not ready until A and B sign the new sha.

**R4. The mark.** A web group is marked solved when it passed the same exam as any other group (its texts state both facts) and both parts are ready. Its solve row holds for each part `{"ready": "web-line", "line", "reader"}` in place of `{"solved": true, "digest"}`. The rest of the mark is as signed.

**R5. The retention checks** take the parts' answers from the group's own problem: the facts that its first lesson round states, in that order. One helper gives them to all three readers. For this the problem must be of the kind "stated": each of its lessons is a text, two facts (yes or no) and a label. A web group on any other problem can't be marked (WEB_FACTS_UNSTATED). So a check never touches the web, a record or the clock, and gives the same bits every night.

**R6. After the mark** a changed line or reader doesn't undo what the group learned (its rule is about yes and no, not about years). `work_out` asks R3 again at every call: a part that is not ready gives no answer, and the question waits on the practice list, with the reason. It is answered by itself once the reader is the signed one again. The owner's own word needs no reader, so it still counts.

**R7. The living brain.** PART_UNSOLVED ("the live home teaches a composite on solved parts only") reads R3 for a web part. PAIRS_LIVE and the web switch stay, so nothing runs there before the web test and Luan's own yes.

## 3. What this does not claim
- That the looked-up facts are right. That is for the source rules' own counts and for the web test.
- That the brain finds out by itself which two questions a sentence asks. The caller names them.
- A program that knows the rule does the same. The web row says so already.

## 4. Tests, written first
1. A web group is taught only by stated facts, passes its exam, is marked, is asked through `work_out`, and all of it is the same after a restart.
2. Refused, each by name, nothing written: `part_said` for a group of recipes; `part_said` with `part_turns`; one fact only; a label that isn't yes or no; a text with a name that has a web row; a mark with a line outside the table; a mark or a `work_out` with another reader sha.
3. The three retention readers give equal bits with the network cut, with no web row, and with a contrary web row for a name.
4. Source scan of R2.
5. Groups of recipes: every byte as before.

## 5. Questions
1. R3.2 ties the mark to the sha of the reading rules. Is the whole file's sha right (a comment changes it), or a digest over the rule functions? My answer: the whole file. It is strict, and that file changes rarely.
2. R2's second line refuses real names that were ever looked up. Is it needed when the names are made up? My answer: yes. It costs one lookup, and it is the only guard that doesn't rest on the caller.

## 6. Small print from the build
- A web group is not born while one of its two lines isn't ready (PAIRS_PARTS), as a group of recipes isn't born on unsolved parts.
- Ready is one function, `web_records.ready(line)`; the signed sha stands beside the table as `READER`. A file with Windows line ends has the same sha.
- On a shared population the solve row's `held_out_records` is empty for a web group: a question has no record of answers. Later learning is still judged on the group itself.
- The shared population opens only problems of its own family (`gs.`). So a web group can't be opened there today, and the test borrows such a name. Nothing here changes that.
- No test checks that a lesson's `part_said` agrees with its words. That is the lesson program's work, and the exam would show it.

## 7. Lines from A and B, 2026-12-28 05:39Z
A and B signed r2 (sha 256f35847c57) for the web test. r3 is r2 with the lines they asked for. They asked for no code before the test. Where a line below says something else than R1 to R7, the line holds.
- **R1 (B).** The lesson GIVES its two facts beside its sentence, in `part_said`. In the web test's lessons.csv the sentence only asks. The group doesn't read the facts out of the words, and this text doesn't claim it (section 3).
- **R3 (B).** The sha covers the reading of a page only. How several sources settle into one answer stands in `web_records.py`, outside the sha.
- **R3 (A).** "Ready" says that the reading code is the signed one, not that its answers are right. If the web test doesn't pass, both lines leave the signed table (`LINES`) with a dated note, so the parts are not ready any more.
- **R3 (A).** When A and B sign a new reader, the same line says what happens to the records that the old one made: they stand, or they are read again. Today an old record would stand again without a word as soon as the new sha is in.
- **R5 (B).** "The same bits every night" holds only while the program registers the same lessons. The list lives in the program, not in the home.
- **R5 (A).** A nightly check of a web group shows that its rule about yes and no is kept. It says nothing about the facts, and no report may call it a check of them.
- **R2 (F, on the code, 05:48Z).** The name guard compared letter for letter: a lesson with two spaces or a hyphen in the name, or an accent typed as its own sign, got in. Mended after the head that the web test uses (claude/name-guard). Made-up names stay the real protection.
- **R1 (F).** Once a lake holds a lesson for a web group, code older than this can't read that row. Going back means the backup.
- **R5 (F).** `compose_held_read` still reads the two parts of a web group, which have no recipe, so its answer means nothing there. Only tests call it.

## 8. Owed, from these lines. Owner: the architecture thread
1. **Before a web group is taught in the living brain** (B; not before the web test, whose lessons.csv is pinned by its sha): the mark keeps the sha256 of the stated lessons, and the three checks refuse by name when the registered list is another one; the mark also asks that each of the four pairs of facts occurs in the list, because a missing pair is never checked at night.
2. **Before the first change of the reader** (A): a web record keeps the sha of the reader that made it, if it doesn't yet.
3. The web test may use this once E and F have confirmed the head. If that head changes anything that the test's program uses, one practice seed runs again first and must give the same counts (A).
