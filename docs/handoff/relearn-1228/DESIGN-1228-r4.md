# Learning a problem again when its saved reader could not be restored: text for reviewers A and B, r4

2026-12-28, thread "Relearn answers that can't be restored". Replaces r2 (d88c67608c26), which A and B
signed (17:39Z) with small changes; r3 (20bfdb32b87b) adds only those. **r4 adds what reviewers E and F found in the
code (17:57Z to 18:02Z):** solved groups are asked under the lock (4), a night goes on to the next problem (3d), a second
case that is not exact (section 4), and the saved texts of a problem that was taught fewer lessons (4). Holds B's six changes (17:32Z) and A's three points (17:35Z)
too. Part 3 of UNBUILT-PARTS-1228-b22.md, on batch 22 (1efe6727a).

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
  had right (or null), whether the new reader's digest, taken without the solved mark, is the solve snapshot's (null: no snapshot), check [wrong, of],
  exam.v2's attempts, failed tries before.
  **Boot from a save before the row (B2, A2):** the problem is refused by name, whether or not the old carrier loads,
  and can be learned again. Binds of other problems after that row replay, and the home starts.
- **(c) Counts as lost.** The factory keeps `relearned: [event ids]`; `posed_port_report` lists them.
- **(d) Night practice**, `night_practice(..., relearn=True)`, default False: a night that finds refused problems learns
  one of them again and does nothing else. Not with `piece=`. It takes them in name order and goes on to the next one
  when a problem is refused by name before any lesson (chat held, group, open, corrected, installed, same again), so
  one that can't be learned doesn't hold up the others (F). A failed check ends the night.
- **A failed check writes `relearn_failed`** (B3): `{op, problem_id, check, attempts, saved, lost, groups, population,
  code}`. With the same population
  digest and the same code digest it is refused at once (`RELEARN_SAME_AGAIN`). Such a row changes nothing at boot: a
  carrier that a repaired build can load still comes back as before.

## 4. Refused by name, stays as today

| Name | When | Why |
|---|---|---|
| `RELEARN_OPEN` | the journal holds no solve row of it | A's choice: its later admissions need its factory at boot. Owed |
| `RELEARN_CHAT_HELD` | the refusal holds a chat context or a skipped chat sync | chat's own updates win |
| `RELEARN_GROUP` | combined problems, web groups, pairs groups | their lessons also change units |
| `RELEARN_CORRECTED` | a correction row was taken | repeating the lessons would bring the old answer back |
| `RELEARN_INSTALLED` | its weights came from the sleep install | they were not learned |
| `RELEARN_POPULATION` | the shared population is missing, or the stand-in ends on other units | the neurons are missing, not the reader |

**Not exact in two cases, and the check decides then.** (1) Another problem's return weights at the time of a lesson are
known only if that problem was solved before it or untaught. For one that was still open, the stand-in has start
weights. The same holds for another problem or group that was corrected after it was solved (B). (2) The lessons run
on a fork of today's reservoir, so units that joined or left it since are heard differently than they were (F).

**Owed before live use:** stops between lessons, so that an E-STOP never waits (night practice runs on the tick); open,
grouped and corrected problems.

## 5. Tests

On small constructed homes, no experiment: comes back and survives a restart; two problems grown one after the other,
the FIRST learned again, reader weights bit for bit the old ones (A1); nothing else moves; a failed check changes
nothing, writes its row, is not asked again; a lost text of the snapshot; exam.v2 with four and five attempts; boot
from the save before the row, with and without a later bind (B2, A2);
a crash between row and checkpoint; population moved meanwhile; a damaged and a missing carrier; each refusal; off on
the live home.

**Words for Luan:** "learned again from its saved lessons", never "restored" or "remembered".
