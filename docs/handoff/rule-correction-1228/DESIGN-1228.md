# How Luan corrects a rule the brain learned: text for reviewers A and B

2026-12-28, thread "Let Luan correct a rule the brain learned". Piece 7 of `PIECES-1228.md`; it answers what
`web-again-and-corrections-DESIGN-1227-r2.md` section 6 left owed. The item step (one answer at once) is G5's
(PR 236). This is the rule step, the way both are said, and who calls them. One path: everything a person
corrects goes through `Brain.correct_posed`, `Brain.correct_rule` or `Brain.undo_rule`.

**Off.** All three refuse the live home by name (`CORRECT_LIVE`). The first live use is Luan's own yes. If it is
not switched on or renewed by **2027-02-28**, the code and its rows are deleted.

## 1. The clash, and how this text avoids it

The plan row says: three corrections that move the same old answer to the same new one change the rule. Decision 2
says: no saved answer that was not itself corrected may change. You ruled that decision 2 stands. Together they stop
every change of a rule from three examples, because the rule's other saved texts would have to change too.

So the teacher does not give examples and leave the brain to guess the rule. **The teacher names the case in words:**
"every text with awl and bun is GOAL". That sentence corrects each saved text of the case, so decision 2 holds as it is
written. Nothing in either rule is softened. What is added to the plan row is only this: *a rule correction names its
case, and k = 3 counts the saved texts whose answer it changes.*

If Luan corrects three single texts, each one stands as he said it, and no rule changes.

## 2. What the rule step does

`Brain.correct_rule(problem, words, new, teacher, time)`, one transaction, on a copy first:

1. Teach every saved text of the case its new answer, and the others the answer they have, with G5's lessons.
2. **Settle:** pass over all saved texts until one whole pass teaches nothing (at most 50 passes).
3. Take the change only if all four are true:
   - every saved text of the case reads the new answer;
   - no other saved answer moved;
   - every never-taught text of the case reads the new answer. This is what makes it a rule and not a list;
   - at most 10% of the other never-taught texts changed. They have no label here, so they are named in the row.
4. Else one `correct_rule_held` row says which of the four failed, and nothing changes.

Refused by name before anything is written: fewer than 3 saved texts would change (`RULE_FEW`); they have more than one
answer now (`RULE_MIXED`); every text of the case was taught, so nothing can show a rule (`RULE_UNSEEN`); the reader
is not `event.v1/raw` (`RULE_READER`, section 3); and G5's own refusals: open problem, combined problem, a part of one,
a teacher who is not a person.

**Taking it back.** `Brain.undo_rule(problem)` puts back the exact weights from before the newest corrected rule. It
learns nothing and needs no limit. It is refused once the problem was changed again (`UNDO_LATER`). It exists because
saying the old rule again is a new correction, and the four limits can hold it: 1 of 32 on the grown practice brains.

The journal keeps every row. The undo keeps about 175 KB in the save of a problem with a corrected rule. The reader
keeps one correction per text, so later checks count the new answer as right.

## 3. What practice showed (old seeds, exploratory, never evidence)

Problem c1d: 32 saved texts, a case is 8 of them, 5 never-taught texts in the case and 15 outside it.

| | grown brains, 8 | one unit, 8 | `vrls160`, 4 |
|---|---|---|---|
| case fixed, no other saved answer moved | 32 of 32 | 32 of 32 | 16 of 16 |
| all new texts of the case follow | 32 of 32 | 32 of 32 | **0 of 16** |
| other new texts changed, mean (most) of 15 | 0.09 (1) | 1.06 (3) | 1.31 (4) |
| inside the 10% limit | 32 of 32 | 23 of 32 | |

- Without the settle passes the grown brains changed 0.53 (most 4), so they stay in.
- Correcting ONE text moved the rule in 0 of 32. This is why the item step alone cannot do it.
- Control, 8 texts that are no case: 3.12 other texts changed and 1 of 16 looked like a rule.
- `vrls160` learns the corrected texts by heart and new texts do not follow, so it is refused by name.
- **As built**, through the brain's own door, rule after rule in one brain: grown brains took 32 of 32, and took the old
  rule again in 31 of 32.
- The looks ran without the perception files (`perception_tier` stdlib). These problems do not use them.

Three limits were set after reading rows: settle (after the first five), 10%, and the reader refusal. A fresh test
would be needed to claim a rate. This text claims none.

## 4. How Luan says it

The same line in the cockpit's chat and at the PC's command:

```
correct c1d: awl bun cab dip = GOAL       this text has another answer (at once)
correct c1d: every awl bun = GOAL         every text with these words (tried when the brain sleeps)
correct c1d: undo                         take the newest corrected rule back
```

- **Chat** answers with what happened, or says that it waits for the night.
- **Command:** `python -m snn_data_lake.readout.corrections "correct c1d: ..."`, and `--show` for what came of it.
- **Phone:** Luan writes the line in the project chat; the session on the PC runs the command. No port is opened and
  the cockpit stays on that machine.

**Safety.** The command only leaves one small file in `<home>/corrections`. It never opens the lake or talks to the
brain, and it touches none of the five safety files. The line never passes through the chat's command reader, so it
cannot move the arm. In the chat a correction counts only when a person typed it (`human=True`): text from a
transcript, a page or a model corrects nothing. The brain accepts only three kinds of line and only names of problems
it holds.

## 5. Who calls it

`learn_daemon` once per cycle, after the ticks and the cockpit: `corrections.step(brain)` takes the files, oldest first.
A rule waits until the brain sleeps. A line also waits while practice runs or a trial is open. Every other outcome is
written to `told.jsonl` and the file goes. A crash between the two is harmless: the line is taken again and refused as
already so. On the live home the step returns at once and leaves the files.

**`look_again` (web answers that Luan corrected or that grew old).** Same place in the daemon, same rule: at most once
per cycle, only if a word of Luan's or an inbox answer waits, or one hour has passed since the last look; never while
practice runs; never unless the lookup's own switch is on. This text fixes the rule; the call is written on the
architecture thread's tree, where `look_again` lives.

**Rules of a group that hears two answers** (`pairs.v1`): the same step, where the case is named by the two part
answers ("first GOAL, second GREET"). It is the second slice, on the same tree. Until then a group's correction is
refused by name (`CORRECT_COMPOSITE`).

**Teaching Luan's word once a recipe exists** (owed item b): when a line that Luan answered himself gets a solved
problem, his word is one saved text and goes through the item step. Also second slice.

## 6. Owed before any live use

1. Luan's yes, on a card that names what changes.
2. A correction runs on the brain's own thread for 3 to 5 seconds on the cloud machine, and a queued E-STOP waits that
   long. It needs a
   worker or a time limit first.
3. The cockpit's chat has no password. Any program under Luan's Windows account could type a correction, as it can type
   any chat line today.
4. The undo's copy counted in that size, and a limit on how much a correction may write in a night, together with the
   practice thread's write limit.
5. A run with the PC's perception files, on a copy of the live lake.

## 7. What A and B are asked

1. Does naming the case satisfy decision 2, with the one added sentence in section 1?
2. Are the four conditions and the 10% right? The 10% is chosen, not derived.
3. Is the exact undo allowed? It writes old weights back, and every row stays in the journal.
4. Is the `look_again` rule in section 5 enough to build the call?
