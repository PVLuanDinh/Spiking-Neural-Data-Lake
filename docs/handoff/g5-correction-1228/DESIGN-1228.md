# The correction rule, item step: design as built (G5, 2026-12-28)

DRAFT r0, for reviewers A and B (design) and C and D (code). Off: refused on the live home (`CORRECT_LIVE`).
Plan row G5, dated note 2026-12-11. The looks and their rules are in PLAN-1228.md, the results in RESULT-1228.md.

## What it does
`Brain.correct_posed(problem_id, turns, new, teacher=, time=)`: a teacher says that one saved text of a solved problem has
another answer. One transaction, the same shape as `consolidate_posed`:

1. Refusals by name, before anything is written (table below).
2. The problem is copied. The copy must read every saved answer the same as the original, or the call stops.
3. On the copy: lessons on that text until it reads the new answer. If another saved answer moved, one pass over the other
   saved texts with the answers they had. Then again, at most 1,600 lessons on the text and 50 passes.
4. Every saved answer is read on the copy.
5. The text reads the new answer and nothing else moved: a `correct` row goes in the journal and the original takes the same
   lessons. Otherwise a `correct_held` row says whether the text was fixed and which texts moved, and nothing changes.

The `correct` row is the supersede row the plan asks for: text, old answer, new answer, teacher, time. Nothing is deleted.
Correcting back is another row. A restart repeats the lessons from the journal and checks that the count is the same.

**Readers take the newest row.** `PosedActor.newest_label` gives the newest correction, or the taught label. The retire
trial's two saved-answer reads and the growth loop's `held_items` use it, so a corrected answer is not counted as a loss.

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
| `CORRECT_READER` | a reader with neither rule below |
| `CORRECT_NOT_SAVED`, `CORRECT_LABEL`, `CORRECT_OLD` | not a saved text; no such answer or no change; stale `old` |
| `CORRECT_UNSOUND` | the copy reads differently before any change |
| `CORRECT_ONE_TRANSACTION` | a row that did not come from `correct_posed` |
| `CORRECT_REPLAY` | the original took another number of lessons than the trial |

Readers: `event.v3/vrls160`, and `event.v1/raw` or `event.v2/ticks4` taught by `label_margin_v1`.

## Why this way and not another
The first two looks compared the ways on spent seeds. On vrls160 the plain re-teach was clean every time. On raw and ticks4,
which read grown problems, it was not (0 to 17 of 32 clean by seed): one lesson fixes the text and moves others. Passes over
the other saved texts repaired that every time. So the plain lessons go first and the passes run only if something moved.

## Known limits, each owed before live use
1. **Cost grows with the saved texts.** Each correction reads them all, and each pass teaches them all. That is right for a
   first build and wrong for a brain with millions of saved answers. Owner: this thread, with the thread that makes
   saved-answer checks affordable.
2. **"Saved" means the first teach epoch.** Answers to never-taught questions can change, and are only counted, not guarded.
3. **No grown units in the looks.** A corrected grown problem is owed.
4. **No counted test yet.** It needs fresh seeds, a freeze and both reviewers' signatures.
5. **A correction can be refused for good** when two texts look alike to the reader. The held row names them; growth or the
   rule step would have to answer it.

## Disposition (P3)
No live caller. Expires 2027-02-28: by then a counted test has passed and a caller is planned, or the code goes.

## Sample size (P1)
This design makes no claim from a run. The looks use 16 spent seeds x 32 corrections and only size the counted test.
