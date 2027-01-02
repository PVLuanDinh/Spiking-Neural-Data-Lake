# Learning a problem again when its saved reader could not be restored: text for reviewers A and B, r7

2026-12-28, thread "Relearn answers that can't be restored". Replaces r4 (3bb09bbf832a), which A and B signed (18:10Z)
and which is built at PR 282 head f1beb3c17 (in batch 23). **r5 adds part 8 of UNBUILT-PARTS-1228-b24.md: stops between
the lessons, corrected problems and combined problems.** What is new is in section 6; sections 1 to 5 are r4, with B's
sentence about the failed check (3d) and the lines of section 4 that no longer hold. **r6 is r5 (1d2151453e07) with the
changes A (18:43Z) and B (18:44Z) signed it with;** 6.5 lists them.
**r7 (2026-12-29) is r6 (384232ec926b, in batch 25) with section 7: unsolved problems, and problems that were given
another problem's units.** Two rows of section 4 and one line of its "owed" are gone with it.

**Off.** `Brain.relearn_posed(problem_id)` refuses the live home by name (`RELEARN_LIVE`). The first live use is Luan's
own yes. If it is not switched on or renewed by **2027-02-28**, the code is deleted. Counted runs keep it off.

## 1. Today

At a restart, a saved reader that no longer answers as saved (or is damaged) is refused alone: carrier kept, its lessons
stay in the journal, and it is "lost until re-solve". Re-solve was never built. On a home with shared units one refused
problem also stops every new problem, every admission, every retire and night practice, for good.

## 2. What it does

1. **Start, under the common lock.** The refusals of section 4; the journal's rows; a fork of the reservoir; digests of
   the population, of every other reader and of the reservoir's structure.
2. **The lessons, without the lock (B6), each on the population it was given on (A1).** A throwaway stand-in for the
   brain starts empty and takes the journal in its order through **boot's own replay function**:
   - this problem: every row it has, under its own event ids;
   - every other problem: only bind, admission, retire and the freeze part of its solve row. Its lessons are not
     repeated. When it is solved, its frozen connections get the weights they have today, which are the ones they had
     then, because a frozen connection takes no lesson;
   - left out: rows of a bracket that never closed, and earlier `relearn` and `relearn_failed` rows (A3).
   So every row meets as many return connections, and the same memory units, as when it was written.
3. **The finished reader goes onto a copy of today's population.** Only the reader and the problem's own episode state
   are taken over; the stand-in's return weights are thrown away. Its units must be today's units, field by field,
   else `RELEARN_POPULATION`. For a problem that shares its population with nobody the units and return weights are its
   own, so they come along.
4. **It must earn the solve again, by the whole check it was solved by (B5):**
   - `exam.v1`: 0 wrong. `exam.v2`: the ledger's own rule `level_passed` on the attempts since the last new units: four
     attempts, three right, the fourth among them; or, where the journal holds five, the rule's own second form (only
     the fourth was wrong, and the fifth decides). The earlier attempts are examined where they end in step 2, the last
     one on today's population. No growth exam named: the validation split, 0 wrong;
   - every saved text that was right in any of its solve snapshots (`taught_solve_snapshot`) is right again (A). Else a
     later pose would refuse to hold this problem and growth would stop there. No snapshot: the exam alone decides.
     The texts are the ones its own binding names: a problem that curiosity's picker chose was taught fewer than it
     has, and in a new process nothing else says so (F);
   - every solved group that hears this problem and whose other parts are here: `_g9_composite_retire_check`, with
     its solved mark and any corrections on top. **Asked in step 5, under the lock, after the digests (F):** the group
     and its other parts are the live ones, and a read moves them for a moment.
5. **The swap, under the lock.** The digests of step 1 are taken again; any difference throws the try away by name
   (`RELEARN_MOVED`, B4). Chat may have learned during the lessons, so it is not compared with step 1 (A): its digest is
   taken before the reader joins today's units and again just before the row, and must be the same. The old carrier
   goes into the lake under its own name and is read back, its sha compared (B1).
   Then one row `relearn`, the swap, and a checkpoint at once. If that checkpoint fails, learning closes by name.

**No bar on the other saved texts:** r1 demanded that every saved text is right. The original solve never asks the saved
texts, so a perfectly repeated reader could have been refused. (r2 gave another reason, a test home with 4 of 32
validation texts wrong. That home's solve row was planted by the test, so it shows nothing.) The row says how many saved
texts are right now, and how many were right in the refused reader where that can still be read (B).

## 3. The rulings, as built

- **(a) The old record** `posed_replaced.<problem>.<sha>.json` is the kept carrier as it stands in the refusal, damaged
  or not. No carrier: `was: null`. The same record from an earlier try is no error.
- **(b) The row is a record.** `{op: relearn, problem_id, was, reader, saved, saved_was, same_as_solved, check,
  attempts,
  failed_before}`: sha of the old carrier, digest of the new learner, saved texts [right, of], how many the old reader
  had right (or null), whether the new reader's digest, taken without the solved mark, is the solve snapshot's (null: no snapshot, or it was solved alone and shares its units now, so the two digests have different forms), check [wrong, of],
  exam.v2's attempts, failed tries before.
  **Boot from a save before the row (B2, A2):** the problem is refused by name, whether or not the old carrier loads,
  and can be learned again. Binds of other problems after that row replay, and the home starts.
- **(c) Counts as lost.** The factory keeps `relearned: [event ids]`; `posed_port_report` lists them.
- **(d) Night practice**, `night_practice(..., relearn=True)`, default False: a night that finds refused problems learns
  one of them again and does nothing else. With `piece=` too (6.1). It takes them in name order and goes on to the next one
  when a problem is refused by name before any lesson (chat held, group, parts, installed, same again), so
  one that can't be learned doesn't hold up the others (F). A failed check ends practice until the next start of the
  brain, because the error stays as the practice fault (B). The same holds when none of the refused can be learned.
- **A failed check writes `relearn_failed`** (B3): `{op, problem_id, check, attempts, saved, lost, groups, population,
  code}`. With the same population
  digest and the same code digest it is refused at once (`RELEARN_SAME_AGAIN`). Such a row changes nothing at boot: a
  carrier that a repaired build can load still comes back as before.

## 4. Refused by name, stays as today

| Name | When | Why |
|---|---|---|
| `RELEARN_CHAT_HELD` | the refusal holds a chat context or a skipped chat sync | chat's own updates win |
| `RELEARN_GROUP` | a combined problem that is not a `pairs.v1` group (the older hand-placed form) | its lessons also change units |
| `RELEARN_PARTS` | a group of problems, one of whose parts is refused or not solved | the part comes first |
| `RELEARN_INSTALLED` | its weights came from the sleep install | they were not learned |
| `RELEARN_POPULATION` | the shared population is missing, or the stand-in ends on other units | the neurons are missing, not the reader |

**Not exact in two cases, and the check decides then.** (1) Another problem's return weights at the time of a lesson are
known only if that problem was solved before it or untaught. For one that was still open, the stand-in has start
weights. The same holds for another problem or group that was corrected after it was solved (B). (2) The lessons run
on a fork of today's reservoir, so units that joined or left it since are heard differently than they were (F).

**Owed before live use:** the time of
the two places without a stop (6.1) on a real brain; and 3d: a failed or refused try is reported and the night goes on,
so that one lost problem can't keep the brain from practising. Only a fault after the `relearn` row stops practice (A).

## 5. Tests

On small constructed homes, no experiment: comes back and survives a restart; two problems grown one after the other,
the FIRST learned again, reader weights bit for bit the old ones (A1); nothing else moves; a failed check changes
nothing, writes its row, is not asked again; a lost text of the snapshot; exam.v2 with four and five attempts; boot
from the save before the row, with and without a later bind (B2, A2);
a crash between row and checkpoint; population moved meanwhile; a damaged and a missing carrier; each refusal; off on
the live home.

**Words for Luan:** "learned again from its saved lessons", never "restored" or "remembered".

## 6. New in r5

### 6.1 Stops
`night_practice(relearn=True, piece=n)` is allowed. The lessons then run inside `Pieces` as every other lesson of the
night does: a stop after each journal row, each exam text, each saved text and each question to a group. At a stop the
common lock is given up, so ticks, chat and an E-stop go on. All of that works on the stand-in or on copies, and a live
group is only read, so nothing half done is ever visible.
- **What the brain did between the pieces** is caught by the comparison that is there already: refusal, population,
  readers and reservoir structure must be the same before the group questions and again just before the row. Between that
  second comparison and the checkpoint there is no stop.
- **`RELEARN_MOVED` is no fault of the night, and not silent.** It names what moved (population, which reader,
  reservoir, refusal), writes nothing, and the next night tries again. `state()["night_practice"]["not_learned_again"]`
  lists it for each night in a row. After three in a row the other refused problems go first.
- **A brain that closes loses the try.** No row, nothing to clean up; the next process starts it from the first lesson.
- **Two places have no stop:** the lessons of one correction, and the swap with its checkpoint. The stop after a
  correction ends the piece. With `practice_live` (PR 280) an E-stop is served beside a piece, also there.

### 6.2 Corrected problems
The journal holds every correction with its words, so each is repeated in its place, by boot's own replay: it refuses if
the text is not answered as the row says, or if it takes another number of lessons. Held corrections changed nothing and
are left out. An undo is repeated too.
- **The solve's own check is asked at the solve row**, before the first correction. After it the exam's labels are no
  longer all the right ones.
- **A corrected rule must meet all it was taken for again**, asked right after its row: every saved and every
  never-taught text of the case gives the new answer, no other saved answer moves, and at most `RULE_REST` of the other
  never-taught texts change. Else `RELEARN_RULE`. `correct_rule` and this take their texts from one function.
- **The solve's exam texts are read twice more at the end**, on the stand-in and among today's units, and must be
  answered alike (`RELEARN_JOINED`). No right answers are needed for that.
- **At the end every corrected text must give its newest answer**, beside the saved texts of the solve snapshots. So the
  old answer can't come back in silence, which was the reason for `RELEARN_CORRECTED`.
- `same_as_solved` of a corrected problem is taken at the solve row, before its first correction.

### 6.3 Combined problems (`pairs.v1`: groups of recipes and web groups)
Lessons of this form change only the reader, never the group's 36 units. Each lesson's row holds what the two parts said,
so the lessons don't ask the parts. **What is asked at the end, with today's parts, under the lock:**
- its own solved mark, by `_g9_composite_retire_check`, corrections on top: every question answered as marked;
- where a night built it (`combined_build` row): that night's exam again, at most 2 of its texts wrong, asked at the
  solve if it was corrected later;
- the solved groups that hear it, as for a plain problem.

The digests of the parts belong to the `population` digest of a failed try, so a part that was learned again or corrected
since makes a new try possible. A web group has no exam of its own to repeat: the mark on all its lessons decides.

### 6.4 A try that ends before its check
A refusal by name after the first lesson (`RELEARN_POPULATION`, a correction that can't be repeated, a changed list of web
lessons) now writes a `relearn_failed` row too, with `check` and `saved` null and `why`. So it is not repeated every night
(E, 18:11Z).

### 6.5 What A and B changed in r5
- Corrections (A1, B1): the four conditions of a rule instead of one; the exam texts read again among today's units;
  `same_as_solved` at the solve row.
- Groups (B2): the exam of a corrected group is asked at its solve row with **today's parts of the live brain**, read
  under the lock, never with the stand-in's untaught ones. That is the copy B asked for, without keeping one. A part
  that moves afterwards ends the try as `RELEARN_MOVED`.
- `RELEARN_MOVED` (A2, B3): named, shown and counted as in 6.1.
- 6.4 is for refusals by name only. Full memory, a stop or an unknown error writes no row (B).

### 6.6 Tests of the new part
On small homes: a corrected problem with and without an undo; a stricter limit refuses the rule and isn't asked again; a
web group with and without a correction; a corrected group of recipes (with PR 283's `fixed` and `harmed`); a group that
a night built, one whose part is missing, and one with a spoiled reader, which must fail its mark (A); pieces with the
lock free between them, units that move meanwhile, and a brain that closes halfway.

## 7. New in r7

### 7.1 Problems that were given another problem's units (G10's set steps)
A `grant` row changes only which units the reader hears. The stand-in repeats it by its own effect, as boot does, and
the lessons after it count as "since the last new units". Of a set step only the kept attempt is in the journal; the
attempts before it were made on copies that were thrown away. What each of those gave stands in the closing commit
(`report.step.earlier`). So the solve's rule is asked as it was: `step_passed([*earlier, now])`, where only the last one is
read again. The row's `attempts` lists them all.

### 7.2 Unsolved problems
Nothing was mastered, so there is no solve to earn again and no saved text to keep. The aim is that growth goes on from
where it stood. **What must hold instead: the attempts on record.** The ledger holds the wrong answers of each finished
exam. Every finished attempt since the last new units is examined again, the last one on today's population, and must
give the same wrong answers to the same texts. Else `RELEARN_ATTEMPTS`, with a `relearn_failed` row, so it isn't
repeated every night.
- The ledger may hold fewer than the journal: a stop came before the last row, or a batch was paid and never joined
  (the record starts again at the payment). Then the ones on record must match the journal's last ones. More on record
  than in the journal is refused.
- A set that was kept but whose solve row is missing: the one exam in the closing commit.
- **Not compared:** a half-done attempt, and a problem without a growth exam or without a finished attempt. Its next real
  exam judges the reader, as it would have anyway.
- The row says how much was compared: `open: [exams on record, exams in the journal, last]`, with `check: null`. `[0, n,
  false]` means nothing was compared (B). `last` says whether the attempt that was asked among today's units is on
  record; the others are asked on the stand-in (A).
- **A combined problem that a night was still teaching** comes back without a check, because it has no mark yet. The night
  then finishes the lessons, asks its exam and marks it, all as usual. Its parts must be here (`RELEARN_PARTS`).

**Its own return weights.** For a solved problem they are frozen and today's are right, unless this start skipped rows of
it: then its units may have joined with start weights (7.3) and been frozen so (B). An unsolved one's still learn, and
the lessons after the last save are in none of today's. So for an unsolved problem, and for a solved one with skipped
rows, the weights that end in its own units come from the stand-in. If that changes a number of today's population, every solved problem's saved answers and drive are taken on a
copy before and after (`held_output_record`, the check of a shared admission). Any change: `relearn_failed` with
`why: RELEARN_HEARD` and the names. A solved problem that is itself refused can't be asked; the row names it
(`not_asked`), and it gets its own whole check on these weights when it is learned again (A). The swap then puts the reader and these weights in together, and `RELEARN_SWAP` expects
exactly that population. If anything fails before the row, the old weights go back.

Where another problem's solve row freezes units on the stand-in, only units that no earlier row froze and that are not
this problem's own get today's weights; its own come from its lessons (found by PR 291's thread).

The copy for that comparison takes every problem at once, under the lock and without a stop: a third such place beside
the two in 6.1, and its time is owed before live use too (F).

**Not exact, beside the two cases of section 4:** return weights of another problem that is still open. The exams on
record decide.

### 7.3 A start that used to stop altogether (row dated 2026-12-07; this changes a path that is not off)
If the last good save is older than a shared admission and that problem's reader is refused, the whole start refused
(`SHARED_ADMIT_REPLAY_OWNER_REFUSED`). Now the units join as recorded: the factory comes from the problem's own bind row
in the lake, its units, feed and attachments from the admit row, through the same label contract and the same prefix
check as every admission. The reader stays refused. Which of the units' outputs may learn is the reader's matter and is
not decided here; `relearn_posed` takes it from the admission itself. Nothing changes for a home whose readers all load.
**One limit (B): if another problem was taught or corrected after such an admission,** its lessons would be repeated beside
units with start weights, and it would silently become another reader. Then the whole start refuses as before, by the
old name. This is counted within one start only; a save taken after it ends it.
The same stop holds when the save is older than a `relearn` row that put new return weights in (it carries `not_asked`)
and another problem was taught after that row (B). **Older than this change, owed before live use:** an unsolved
problem's lessons that were skipped without any admission leave the same gap when another problem that hears its units
was taught after them (A, B). **Also owed before live use (D):** after a start that set this stop, with an unsolved owner,
another open problem can be taught directly; a crash before the next save would then stop every later start, though those
lessons were given beside the start weights. A save at the end of such a start closes it. Night practice can't reach it.
**The log's order still holds (A):** an admission after a refusal that a save had already recorded stops the start, as
a bind does.

### 7.4 Tests
All pass (03:2xZ, Dec 29), on small constructed homes; no full-size problem and no times. Eight lessons leave the return
weights at their start, so the tests move them by a fixed step a lesson. The tests found one fault: a problem that was
learned again before its solve could not be posed again (`factory fields`), because its mark was taken for a bind field.
An unsolved problem stopped in an attempt,
before an exam, before its row, after a batch and beside a solved problem, each compared with the run without a stop
(weights, population, every exam as read, the solve); a changed record (none wrong, and another text with the same answers); units that joined after the last good save, unsolved
and solved, with another problem taught beside them, and after a recorded refusal; a save
from before new return weights, with another problem taught after them; a
problem solved with a given set, and one whose units were given; a kept set without its solve row; a combined problem
that a night was still teaching.

**Dated line 2027-01-02: `RELEARN_INSTALLED` is gone from the table above.** The sleep install left the code (reviewers
A and B, 2027-01-01). A home that holds its row no longer opens for learning (`POSED_INSTALL_RETIRED`), so a relearning
can't meet one.
