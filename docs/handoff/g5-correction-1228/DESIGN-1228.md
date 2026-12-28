# The correction rule, item step: design as built (G5, 2026-12-28)

r1, for reviewers A and B (design) and E and F (code). Off: refused on the live home (`CORRECT_LIVE`).
r1 takes in A's and B's changes to r0 (head 025250f77), both "yes, with changes": see the last section.
Plan row G5, dated note 2026-12-11. The looks and their rules are in PLAN-1228.md, the results in RESULT-1228.md.

## What it does
`Brain.correct_posed(problem_id, turns, new, teacher=, time=)`: a teacher says that one saved text of a solved problem has
another answer. The teacher is `person:<name>` or `test:<name>`. One transaction, the same shape as `consolidate_posed`:

1. Refusals by name, before anything is written (table below).
2. The problem is copied. The copy must equal the original to the last bit (weights, sums, units, pool), or the call stops:
   a copy off by one digit could take another number of lessons, and then no restart could repeat the row.
3. On the copy: lessons on that text until it reads the new answer. If another saved answer moved, one pass over the other
   saved texts with the answers they had. Then again, at most 1,600 lessons on the text and 50 passes.
4. Every saved answer is read on the copy, and every never-taught question. Those that changed are named in the row.
5. The text reads the new answer and nothing else moved: a `correct` row goes in the journal and the original takes the same
   lessons. Otherwise a `correct_held` row says whether the text was fixed and which texts moved, and nothing changes.

The `correct` row is the supersede row the plan asks for: text, old answer, new answer, teacher, time, never-taught answers changed. Nothing is deleted.
Correcting back is another row. A restart repeats the lessons from the journal and checks that the count is the same.

**Readers take the newest row.** `PosedActor.newest_label` gives the newest correction, or the taught label. The retire
trial's two saved-answer reads, the growth loop's `held_items` and its check on earlier problems (`_retention_read`) use it, so
a corrected answer is not counted as forgotten. A test lists every other place in src/ that reads a taught label beside a
posed problem, with the reason it is safe: it works on an open problem, only hands the label over, or is a runner that poses
its own problems on a throwaway home. A new place turns that test red.

## What it does not do
- It does not change the rule. Three corrections of one kind, tried at sleep, is the rule step: another thread builds it.
- It moves only this problem's own reader weights. No unit, no reservoir weight, no other problem.
- It does not touch a composite, or a problem that a composite is answered through.

| Refusal | When |
|---|---|
| `CORRECT_LIVE` | the live home; the first live use needs the owner's own yes |
| `G9_TRIAL_OPEN` | a growth or retire trial is open |
| `CORRECT_PART`, `CORRECT_COMPOSITE` | the problem is part of a composite, or is one |
| `CORRECT_UNSOLVED` | the problem is still open: teach it instead |
| `CORRECT_TEACHER` | not a named person or test: a looked-up web page is no teacher until the web test has passed and allows it |
| `CORRECT_KIND` | kinds `u`, `us` and `if`: their texts or answers differ by epoch |
| `CORRECT_READER` | any reader but the two below |
| `CORRECT_NOT_SAVED`, `CORRECT_LABEL`, `CORRECT_OLD` | not a saved text; no such answer or no change; stale `old` |
| `CORRECT_UNSOUND` | the copy reads differently before any change |
| `CORRECT_ONE_TRANSACTION` | a row that did not come from `correct_posed` |
| `CORRECT_REPLAY` | the original took another number of lessons than the trial |

Readers: `event.v3/vrls160`, and `event.v1/raw` taught by `label_margin_v1`. ticks4 is refused until it has a planned caller and
its own test. A reader goes live only if its own counted test passed.

## Why this way and not another
The first two looks compared the ways on spent seeds. On vrls160 the plain re-teach was clean every time. On raw and ticks4,
which read grown problems, it was not (0 to 17 of 32 clean by seed): one lesson fixes the text and moves others. Passes over
the other saved texts repaired that every time. So the plain lessons go first and the passes run only if something moved.

## Known limits, each owed before live use
1. **Cost grows with the saved texts.** Each correction reads them all, and each pass teaches them all. That is right for a
   first build and wrong for a brain with millions of saved answers. Owner: this thread, with the thread that makes
   saved-answer checks affordable.
2. **Never-taught answers can change.** They are counted and named, not guarded: a change there can be the correction spreading
   correctly. A limit is owed before live use.
3. **No grown units in the looks.** raw is here for grown problems, so its counted test must use one with grown units.
4. **The counted test** is done: ROW-RESULT-1228.md, MET for both readers. It needed fresh seeds, a freeze and both signatures: vrls160 and raw, each with its own verdict, with
   the never-taught counts printed beside the `same` control.
5. **A correction can be refused for good** when two texts look alike to the reader. The held row names them; growth or the
   rule step would have to answer it.

## Disposition (P3)
No live caller. Expires 2027-02-28: by then a counted test has passed and a caller is planned, or the code goes.

## Sample size (P1)
This design makes no claim from a run. The looks use 16 spent seeds x 32 corrections and only size the counted test.

6. **After a correction the solve seal and the held digest read "moved".** That is the correction, not damage: a later check must
   compare with the digest after the newest `correct` row (reviewer F).
7. **A unit that joins or leaves between a `correct` row and its replay** makes the replay stop with `CORRECT_OLD` or
   `CORRECT_REPLAY`. It stops by name; nothing is lost silently (reviewer E).
8. **PR 247 keeps a solved problem's answers in memory (`_said`).** A correction in the same process would leave them stale. Nobody
   does both today; whoever merges the two clears that cache on a `correct` row (reviewer F).
9. **The census of taught-label reads sees `.label` only,** not a label read as `[2]` (reviewer E).
10. **More than eight corrections in a row:** changed never-taught answers add up, and later corrections need more lessons, so some may
   be refused (stops: 1,600 lessons on the text, 50 passes over the others). Practice with all 32 texts, in two orders: look 6 in
   RESULT-1228.md.

## What it may claim
"Changes that answer only" is for problems like c1d, 32 texts taught many times each. On i.S1C0 with 16 fillers, extra lessons
alone moved other answers on some seeds, corrected or not. That kind is refused here.

## The rule step (another thread builds it)
A and B agree that decision 2 stands: a rule change may not change a saved answer that was not itself corrected. So the rule
step passes only when every saved text in its scope is corrected; before that it is held, and the row names the texts that stand
against it. Softening decision 2 is the owner's choice.

## Reviews of r0 (2026-12-28)
- A, 03:10Z: yes, with named teacher kinds, every taught-label judge listed or changed, `if` and `us` refused, ticks4 out.
- B, 03:13Z: signed with three changes: exact copy check, the census test, never-taught changes in the row; ticks4 out.
- Beyond their lists: kind `u` is refused too, since its answers also differ by epoch.
- E, 04:35Z: code confirmed at f314fdabe, with their own crash and restart after five corrections. F, 04:40Z: code confirmed at
  f314fdabe. Their notes are limits 6 to 9.
