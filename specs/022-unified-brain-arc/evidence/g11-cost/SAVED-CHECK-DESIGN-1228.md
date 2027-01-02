# The check of saved answers, limited to what a change can touch (G11, decision 2)

Status: r4, 2026-12-28. SIGNED as a design by A (07:45Z) and B (07:44Z); their edits are in. The build may start.
BUILT, off by default, at
876a11c6c: `readout/saved_reads.py`, turned on by `Brain.saved_reads_on` (`shared_home.teach(saved=True)`),
refused on the live home. What the build settled is in section 7. 
**Section 8 (2026-12-28) is new; A and B said yes to it for practice homes with the additions that r2 holds**: the version that looks only at what was added. Where it differs
from sections 3 and 7 it says so.
Times are cloud times (Xeon 2.10 GHz, 4 cores, 1 thread per process, Python 3.15.3t), practice brains of the
exposed seed 9900 only.

## 1. The problem, measured

After every change the engine asks each solved problem all its 128 held texts again. Nothing limits this today.
The speed-up of the thread "Teach one brain 25 problems" makes each read cheaper and skips some of
them, but what is left still reads every old item.

One check after one birth for another problem (medians of 3; `g11_cost --saved 9900`):

| saved items | units | full check | limited check |
|---|---|---|---|
| 32 | 201 | 2.32 s | 0.61 s |
| 64 | 204 | 4.74 s | 0.64 s |
| 128 | 207 | 10.17 s | 0.65 s |
| 256 | 210 | 20.88 s | 0.73 s |

Full: 83 ms per saved item, log-log exponent 1.06. Limited: 0.60 s, plus 0.5 ms per item. The 0.60 s is
the eight reads it always takes (section 3).

| units in the brain | one read | full, 32 items | limited, 32 items |
|---|---|---|---|
| 201 | 70 ms | 2.23 s | 0.59 s |
| 804 | 231 ms | 7.39 s | 1.78 s |
| 2,407 | 973 ms | 31.13 s | 8.10 s |

A read itself grows with the units (exponent 1.07, then 1.31 in the last step). A solved problem brings about
99 units, so the full check grows with the square of the number of problems or faster. Estimate, not
measured: at 25 problems (about 2,500 units, 3,200 items) one full check is near 50 minutes
and one limited check near 9 seconds. Problems and units were multiplied by reading the same two solved
problems under other names and by copying units that no measured problem hears.

## 2. What a read uses

A held read is cold, with learning off, on a reset copy of the pool, and is rolled back. Its answer and drives
depend on three things:

1. the problem's own actor: reader, wiring, constants;
2. the pool's reset copy;
3. per text, the grown units that the problem hears AND that fire on that text, with their feed columns. A
   unit that does not fire adds exactly 0.0.

## 3. The rule

For each solved problem the check keeps the outputs of its last real reads (answer and exact drive bits, what
`held_output` returns) and a mark of what they used. At the next check:

- (a) **Own state or pool differs in any bit: read all items of that problem.** The mark is a sha256 over
  everything the objects hold. What it leaves out is a short list by name (`NOT_IN_MARK`,
  `TEACH_ONLY`, `PER_UNIT`). A new attribute counts without anyone naming it, and an object that cannot be seen
  into means a full read. Forgetting something therefore costs time and not an answer. This
  happened once already: draft batch 17 (PR 252) adds a list the mark cannot see into, and the check read
  everything until that name was looked at.
- (b) **The return port's weights and rows are in no mark**, because a held read empties the return context first
  and one event takes its arrivals once. After each batch of real reads the check compares what the last one
  recorded (`last_held_afferents`) with the digest of the empty context; if it is another, it reads all and keeps nothing.
- (c) **Units are compared one by one**: input weights, feed column, threshold, window, sign, scope, pulse and
  every other field but `out`. An item is read again when a unit that differs, was added or is gone may fire
  on one of its texts, as it was or as it is now. "May fire" compares the drive with a threshold lowered
  by one part in 10^9, far above rounding.
- (d) **Another order of the units, or a unit that hears another unit: read all.**
- (e) **Eight items are read at every check whatever the marks say**, in turn over all problems, at least one
  per population. They pass through the shared return port, so a fault there raises as it does now. If one
  of them differs from its kept value the check raises `SAVED_READS_MISSED` and forgets everything it kept.
  In the engine this closes the learning latches and writes no row; one full check runs for the report, and
  the limited check stays off in that brain until A and B have seen it.
- (f) **One full read of all solved problems before a commit**, after its last lesson and its last change of units, as
  A and B ruled on 2026-12-28 09:09Z (it replaces their signed line of one per growth; practice homes only):
  - a commit is read in full if it solves the problem, or if since the last full read that was committed any unit was
    born, removed or changed (a refused batch too), an old problem's own state or the pool moved, or the return
    port's weights or rows are not bit for bit the same. The check's log says which (`last["full"]`);
  - a commit of lessons alone may be limited. Before the run's end is written, and before another problem starts, everything is
    read in full if such commits stand after the last full read. That read comes after those commits: a miss there
    closes learning and is reported, and the row says so in place of an end, but the lessons are saved;
  - each full read writes a `saved_full_read` row: the commits it stands behind and one digest per old problem. The first start
    in every new process reads in full and holds it against the last row, whether commits came after it or not, so a stop
    hides nothing; it writes a row of its own;
  - the row carries what is left of the 25 checks side by side and the code they ran on: the bytes of every source file and
    compiled module, the platform and the training core. The next process on the same three goes on from there (A and B,
    10:04Z); any difference, or a missed change, starts at 25 again.
  Before any live use this comes back to A and B.
- (g) After a restart nothing is kept, so the first check is the full one. Only the digests of (f) are in the ledger.

The check never asks a change what it says about itself.

**Read in full, always (named limits):** composite problems, problems with a changed path (`factory["path"]`, G9's path
arms: found by D, a unit outside the problem's scope can move its answers there), grown units linked to grown units, every
change of the pool (join, leave, prune, a learned pool weight). If the live pool learns between two checks,
the limited check is as slow as the full one.
**After a restart** the first check is the full one, near 50 minutes at 25 problems by the estimate above, and so
is (f). Before live use both must run in pieces, not inside one admission. If anything a mark covers moves between
two pieces, it starts again.
**Memory and copying**: each check copies every unit's weights and feed column, about 50 MB at 2,400 units and 2 GB at
100,000. A version that looks only at what was added is owed by 2027-02-28 (this thread); it
has to answer for the cost of (f) too, not only for the marks (A).
**Not seen by the marks:** code, environment switches and module constants changed inside a running process.
Only (e) and (f) could catch them.
**Still grows:** about 18 ms per solved problem and check for its mark, whatever moved.

## 4. Does it miss anything?

"Same" means the same answers and drive bits as the full check, or an error where the full check raises.

- **Planted changes** on the practice brain with two solved problems: 23 kinds that both checks could read or
  refuse (units added loud, silent, for another problem, 30 at once; removed; threshold, weights, window, sign,
  switched off; feed lost, one ulp, in place; scope wider, narrower; pulse lost; order; output band;
  return weights; pool weights; a source name). All the same.
- **Sweep**: each stored value reachable from an actor and the pool changed by itself (long lists: first and
  middle entry), 1,014 changes, 6 texts each. 79 of them moved or broke the full check. 78 were caught.
  **One was missed**: a name in the return port's list of sources, which only some answers use. The port's
  record now counts in the mark (all but its three per-unit lists, which every read checks whole);
  that part of the sweep, 130 changes, was run again: none missed. The whole sweep on the final code (f3e8bb022):
  1,014 changes, 79 moved or broke the full check, none missed. The eight reads of (e) were cut to
  one in the planted changes and the sweep, so they could not hide a miss.
- **Planted loss**: one loud unit that every problem hears turned 33 of 64 right answers wrong (19 and 14). Both
  checks name the same 33.
- **Shadow run**: the practice brain (seed 9900, two solved problems) learned a third, `gs.t2.q4.3`, through its
  whole first growth: lessons, 99 units in batches of 9, commit and solve. Both checks ran at every place where the
  grower or the judge reads an old problem; one check here is one problem's 128 items.

  | | full | limited |
  |---|---|---|
  | checks | 145 | 145, no difference |
  | of these after a real change of units | 47 | 47 |
  | items read | 18,560 | 384 judged touched, and 1 always read per check |
  | seconds | 1,846 | 57 |

  **A real birth does not send the check back to all items**: in the first 125 checks 42 came after a change of
  units and touched none. The 384 are the first look at each of the two problems (256) and 128 in the last 20 checks,
  around the solve; the log does not name them, most likely the first look at the third problem.
  What this run does not show: no birth moved an old answer, because each problem hears only its own units, and
  no batch was refused. That a real loss is seen rests on the planted changes and the sweep. A batch refused by the
  judge itself is owed with the engine build, where the judge first uses this check. The run used the
  prototype of 947e97e8f; later commits changed only what the mark refuses to see into, and the port's
  per-unit list and the empty-context test.
- **Tests**: `tests/test_saved_reads.py`. Each case also asserts whether the full check moves, so a change
  that does nothing does not count as a catch. A name left out of the mark is changed by itself and must move
  no answer. Four names are used by a read, so every planted value is refused aloud; the test holds that list:
  `drive` (a read first puts its own pool fork there), `reservoir_of` (gives the pool, which is marked),
  `targets` and `birth_rows` (every read checks them whole).

## 5. Where it is used

One `SavedReads` per brain serves every place in growth that reads solved plain problems, all of them in one check:

- `Grower._guard_taught` (its report-only read stays, at the limited cost) and `_guard_retention`;
- `Brain._g9_shared_admit_judge`: right before and wrong after, and the held_out.v1 records, both from
  the same outputs.

`trial_on_copy` stays as it is: it judges changes of the pool, and those are always read in full.

No row, field or refusal changes its meaning. A composite's probe stays as it is. In a new brain the full check
also runs beside the limited one until they have agreed on 25 checks that came after a real change of units
(a birth, a removal, a weight change); checks with nothing changed do not count.
The full read of (f) is the one A and B agreed to for the 25-problem brain. It stays; the limited check comes on
top of it at every other admission. The older wording, "old problems are read once at the eleventh admission", goes
in the same change that builds this one in; the two rules never run together.

**A change that would void this text**: anything that makes a read depend on the read before it, or on
something outside the actor, its population and the pool; a held read under return arrivals; or the feed summed
as a matrix product. Today it adds, in order and in plain Python, only the units that fired, so a silent unit
cannot change the rounding.

## 6. Asked of A and B

1. Is the rule in section 3 right, with its named limits? A and B: yes.
2. Are eight reads per check enough? B: only together with (f). A: yes, as an alarm, not as proof.
3. Is the side-by-side start wanted? B: yes, counted as in section 5. A: at commits, which (f) does.

## 7. The build

- **Rule 3 (f)** sits in `Grower._guard_retention` (the commit), `GrowthLoop._report` (before any end but a solve),
  `Brain.saved_reads_settle` (the start, and the last read) and `Brain.saved_reads_committed` (the row).
- **A missed change**: the learning latches close, `saved_reads_missed.json` with every item that differs goes beside
  the lake, no row is written by the check, and the brain is back on full reads. `saved_reads_on` refuses that
  home until the file is gone, which is for A and B to say. A run by `shared_home.teach` that dies of it, in a trial or
  inside the commit, writes its usual row about a crash and refuses no problem.
- **The start row is true**: `teach(saved=False)` on a brain where the check is on is refused (`SHARED_SAVED`).
- **Side by side** does not count a check that found the units reordered or linked: it reads everything and holds
  nothing against anything.
- **Refused by the judge itself** (`tests/test_saved_reads.py`): the same loud unit through a real admission, once with
  each check. Same refusal, same problem and items, population, carriers, rows and counts equal. Three things
  are planted and named: the labels of the held texts, the silence test before the judge (it would refuse a loud
  unit first), and in the limited run `always` and `beside` at 0, so that only the marks can find it.
- **The shadow run on the engine's own code** (500697c11's comparison, seed 9900, the third problem of a practice brain with
  two solved ones, taught by `shared_home.teach(saved=True)`, side by side set to 0): SOLVED with 99 units, 71 checks of both
  problems at once, 23 after a change of units, every one held against full reads: **0 differences**. Outside the
  full reads of rule (f): 17,664 answers in full, 1,737 s; limited 76 s. Only the first check read everything
  ("nothing kept"). All others found nothing touched and read the 8 of rule (e); each row names its reason (shadow2.log).
- **What rule (f) costs** (C's problem that stays unsolved, small texts, seed 9900: 64 commits, 135 units, about 205 checks). The
  hours are for 25 problems at up to 50 minutes a full read (an estimate):

  | | full reads at commits and ends | full reads elsewhere | in all | hours |
  |---|---|---|---|---|
  | the first 25 checks of a new code, if they come at 25 problems | 45 | 78 | 123 | 103 |
  | a later process on the same home and code | 19 | 0 | 19 | 16 |
  | the full check | | | 205 | 171 |

  The 19: the first commit after a start, 15 with new units, 3 at the ends of its runs. The other 48 commits held lessons
  only; the return port moved at none of them. A solved problem of 8 attempts takes 2 to 3 once side by side is over.
  In a brain taught from its first problem the 25 come while a full read is still short. Keep one code for a whole practice row.
- **Side by side over a restart** (A and B 10:04Z): only the last row counts. A stop between two rows repeats the checks made since
  the last one and never invents any. A start with the check off hands the number on, or writes 25 if its code is another.
- **After a miss** `saved_reads_missed.rows` stays beside the lake, also when A and B have taken the report away: no row up to
  there is held against anything again or gives its count, so the home goes on, from 25 (D: before, every later start missed again).
  An answer that moves between the miss and the next start is not looked for. The report is written first, so a stop between
  the two files leaves it, and a start with the check off finds the miss again (D). The report has one line for each miss.
- **Tests of rule (f)**: a commit after a return weight moved by one ulp is full, the same commit with nothing moved reads only
  the items of (e); a batch that came and was refused makes the next commit full; an old problem that reads otherwise after a stop behind a
  limited commit is found at the next start, and is let through when the ledger's row is taken away; the same with no commit after the row; two processes that together make the
  checks side by side, after which only the items of (e) are read; another source digest starts again; so does a home after a miss.
- **Named limits of (f)**: the port's rows carry the ids of their events, which differ between a trial and the lake, so
  the port is marked from the committed brain right after the commit, whose state digest was checked against the trial's. An old answer
  that is corrected after the last row reads as moved at the next start in a new process, and with the check off at the next
  start or end too (D). So does one whose drive a batch rightly changed, if the stop falls between the commit and its row (B).
  Both are loud and lose nothing, but the check stays off there until A and B have looked. That hold is for `saved=True` only: with
  `saved=False` the next start goes on at once, and its row takes the answers as they are then as the new base (D). A void end (`CORE_VOID`) is written without the last read: it voids the home. A start with the
  check off settles too if the home was taught with it (C); a night in pieces on such a home then has one full read without stops.
  A start on another machine than the last full read's is refused by name (`SAVED_READS_KEY`) if commits stand after that read;
  if none do, it reads everything, cannot compare it, and starts at 25.
- **"Eleventh admission"**: no such code exists in the engine. The wording stands only in the threads of A and B and is
  replaced by this text.
- **Joined with batches 16 to 20** (275da228d): a corrected answer counts as right (`newest_label`), with a test. Night practice
  in pieces refuses `saved`: its judge stops after each text and the limited check has no stop inside.
- **Joined with PR 220 on batch 21** (c6e4d07a): the judge takes a plain problem's outputs from the limited check where it is on. As with
  the full check, an actor that the last judge of the trial staged is held against that judge's record, so one that moved between two
  admissions is refused by both checks (C). A commit now reads the old problems once and not twice, so there are fewer checks than counted above,
  with either check. A memory unit (G3) counts as a unit that hears a unit: rule 3 (d), read all. (Until 2027-01-02; since then section 9.)
- **The seconds and hours above were measured before PR 220, which makes a full read cheaper too.** On the join a third whole
  growth was held against full reads (seed 9900, second problem, 8cc794aa): 63 checks, 23 after a change of units, 0
  differences; 158 s in full, 13 s limited. A full read took about 19 ms per text at 99 to 189 units, before about 80 ms at
  about 200. By the number of units (one hand-placed problem, both codes at once): 82 to 62 ms at 210, 302 to 164 at 813, 1,093 to
  414 at 2,416. So the estimate of a full read at 25 problems falls from 50 to about 20 minutes, and the hours of the table to
  about 6 (19 reads), 40 (123) and 66 (205). An estimate, not measured on a brain of that size.
- **Limit, dated 2026-12-28 (reviewer D, landing batch 23)**: a problem learned again (`Brain.relearn_posed`) has another reader than
  the last `saved_full_read` row holds. Unless its answers and drives are bit for bit the old ones, the next start in that
  process reads this as a missed change, once: learning closes, and nothing is lost. A home taught with the check before meets
  it with `saved=False` too. `night_practice` refuses `relearn` with `saved` by name (`RELEARN_SAVED`).
- **Off switch** (P3): owner this thread, expires 2027-02-28.
- C and D confirmed the build on batch 15 (fb26c94e5; D with nothing open, C with three folds, made here).
  D read the join at 4c0041fd4 and found the changed path. D confirmed 6a234ee6. What A and B asked for at 10:04Z came after it.

## 8. The version that looks only at what was added (r2, 2026-12-28; r1 answered by A and B)

**CORRECTION, 2026-12-29: the seconds in this section are too high for a shared brain.** They were measured on an actor with a population of its own,
which copies its whole return port at every read. A shared brain does not. Measured again there (WORD-INDEX-DESIGN-1229.md), 64 texts:
everything read, before and now, 1.9 and 0.97 s at 2,401 units, 5.7 and 1.6 s at 9,403; limited check 0.38 and
0.90 s. So the gain is about 2 and 3.5 times, not 5 and 7. The estimates of point 4 (20 minutes for everything at 25 problems, 6 and 40 hours) and
of point 6 (20 minutes for the whole last read) rest on the high figures; by the new ones a read of all 3,200 texts on all units
takes about 2 minutes. No rule and no answer depends on these seconds.
The same fault is in the older lines above (A): the milliseconds by number of units (414 ms a text at 2,416 units; a shared brain takes about
30), and with them the 50 and 20 minutes a full read and the 6, 40 and 66 hours at 25 problems.

**To decide when the switch comes up for adoption, at the latest when it expires on 2027-02-28 (B).** By the new seconds, scaled to 25 problems
(3,200 texts, 2,401 units; B's estimate): everything on all units 95 s, everything on own units 48 s, limited check 19 s; for 123
checks 3.2, 1.7 and 0.6 hours. So most of the saving comes from own units alone, which keeps nothing and needs no marks. The
three are then measured side by side in a shared brain, and the kept answers stay only if they save enough over plain reads on own units
to be worth their code. Until then nothing changes.
That comparison is made with PR 304 in (its thread, 05:20Z): in a brain with several problems the scope check was repeated in full at every read,
and every read cut out the columns of all fired units. With both repaired the seconds here fall again and the gap between the three narrows.
A first look with it and the word index in (WORD-INDEX-DESIGN-1229.md; one problem that hears 103 units, 64 texts at 2,401 units): all units 0.92 s, own units 0.60 s,
limited check 0.24 s. The comparison itself is still owed, in a brain with many learned problems.

**THE COMPARISON, 2027-01-01** (practice only, seed 9968: a throwaway copy of the finished brain with 25 rules of one form, 2,520 units, opened with the code
that taught it, 39c65be6b, which holds this check and PR 304; one cloud run; /mnt/project-files/saved-check-1228/decide-drive.py and decide-off.jsonl).
Core-seconds to check all 3,200 kept answers once:

| way | one check | the 64 checks of one more rule |
|---|---|---|
| everything on all units | 94 (from 800 texts, median of 3) | about 6,000 (64 times one check) |
| everything on own units, nothing kept | 43 (the same way) | about 2,700 (64 times one check) |
| limited check | 0.9 when only the 8 alarm texts are read, 40 to 47 when all are | 181 (measured: 61 limited, 3 in full) |

Learning the 26th rule took 1,200 core-seconds with the limited check, this 181 included. With plain reads on own units it would take about 3,700, on all units about 7,000
(added up, not run). Every answer of the three ways was equal on the 800 texts. No old answer was touched in this run, so there was nothing to miss (A): what speaks for the check is that its full reads agreed
and that the changes planted in the tests are caught. Afterwards 1 of the 2,496 kept questions of the 26 rules is wrong, the one of gs.t13.p5.3 that was wrong from the day it was learned: all 26
lists of answers are equal to those of the two earlier runs of the same rule (brain25/p25/ab/old26, next-run/newm326). So the kept answers are worth their code: learning in a full
brain would take about three times as long without them. One brain, rules of one form, 8 attempts.
To keep the time of 25 side-by-side full readings out (the machine was another one), the run began after one full check; a real run on changed code still pays for them, about 18 minutes.

**Agreed by A and B, 2027-01-01: the check stays, in use for practice.** Owner: thread "Make saved-answer checks affordable at scale". It ends with night practice if that is given up. The 25-rule brain was taught with it from the first rule to the last, its full reads agreed,
and a new process found all 2,400 kept questions answered as before. The setting stays one that a run names (`saved=True`), since the live home refuses it.
Nothing else changes: before live use it goes back to A and B, and a counted run first pays the debt in this section.
**One more debt of a counted run (B, 2027-01-01):** its last read of everything on all units (`full="whole"`) starts with the kept times emptied
(`grown_code._QUIET`), so that it takes nothing worked out before. The word index did that on the way; with it gone, the code is written with that run. For practice the kept times are
fine: they are tested as equal to the last bit.

Built on batch 22, off by default, same switch. It is the version owed by section 3 and answers for the cost of
rule (f). Kept answers, marks and refusals mean what they meant.

**Where the time went** (one hand-placed problem of 99 units, 64 texts, other units added that it does not hear; one cloud
run, not a median):

| units in the brain | a text on all units | a text on its own units | everything read, before | now | limited check now |
|---|---|---|---|---|---|
| 199 | 0.035 s | 0.024 s | 2.2 s | 1.9 s | 0.6 s |
| 2,401 | 0.40 s | 0.035 s | 25.5 s | 5.2 s | 5.1 s |
| 9,403 | 2.3 s | 0.043 s | 146 s | 20.5 s | 17.9 s |

"Before" is 64 times the first column. Copying the units was never the large part (0.02 s at 2,400). A read was: it times
every unit in the brain, heard or not.

1. **Only a unit that is new or moved is copied.** Units are still compared one by one by what they hold (rule (c)
   as signed), also in the staged copy every admission makes, but one that is as it was last seen is kept by
   reference. At 9,403 units: 0.08 s and 1.2 MB a check, where two copies of everything stood before.
2. **A text is read on a copy of its actor that holds only the units the problem hears** (`on_own_units`). A unit outside the
   scope adds exactly 0.0 to every feed, so answers and drive bits are the same (tested on every planted change). The
   whole actor is read where that does not hold: units that hear units, and a changed path.
3. **The alarm for point 2**: the eight texts of rule (e) are read on the actor itself with ALL units at every check, as before.
   In a check that reads everything, so is one more text of every problem: the one on which the most units fire that this
   problem does NOT hear, of those born or changed since the last full read; if none of them fires, one on which any such unit does; else
   the next in turn (B: a leak shows only where the unit fires). A text read both ways must
   give the same bits, else `SAVED_READS_MISSED`. These whole reads are now nearly all the cost, and the only part that still
   grows with the brain.
4. **Rule (f) keeps its places and reasons; only how its reads are taken changes** (points 2 and 3). ESTIMATE at 25 problems (2,500
   units, 3,200 texts): about 2 minutes for everything, not 20. The table's 19 reads for one unsolved problem fall from about
   6 hours to under 1, the 123 from about 40 to about 5. Not measured on a brain of that size.
5. **Practice in pieces may use it.** The check stops after each text, as the full judge does. After the last stop all marks are
   taken again. If anything they cover moved, nothing is kept or judged, and it starts again; the third time it reads
   without a stop, so that a brain that learns at every tick does get an answer. Chat waits for that one read (E).
   The `saved_full_read` row counts the rounds thrown away (`again`), and a thrown-away round's texts are asked again (A, B). **Not for the live brain**: there a
   tick, and an E-STOP with it, would wait for that read. It needs another way first, for example no lessons while the check runs (B). This also puts stops into the full reads of rule (f) at a
   start and an end.
6. **A counted run ends with one read of every text on ALL units** (`Brain.saved_reads_settle(whole=True)`, asked for by its driver; the row says
   `whole`). What the run says about kept answers rests on that read (B). By the old figures about 20 minutes at 25 problems.
7. **Beside a group of problems** (a composite) the plain problems now stay limited. Before, one group among the old problems sent all of
   them back to full reads. The group itself is read in full, on all units, every time, and is in no mark: its answers also
   rest on its parts' answers and on return weights. So groups are not cheaper yet.

The start row says `touched.v2`. A home taught by another code starts at 25 side by side, as before.

**Checked, small runs only** (Luan, 17:23Z: no tests for now; no battery and no whole growth beside full reads was run):
`tests/test_saved_reads.py`, all of it. New there: own-unit and whole reads equal on each planted change; a copy that leaves a heard unit out is
loud; a move inside a stop keeps nothing; two small problems taught at night seven lessons a tick end equal with and
without the check. A unit that leaks out of its
scope on one text only is found by the next full read. Point 7 is tested with stand-ins, not with a grown group.
**Owed before it is used for a counted run**: one whole growth held against full reads on all units, as for sections 4 and 7;
a night in pieces and one real group belong to it (F).
E and F confirmed b5722b1de by reading. E's folds: with the switch off nothing is looked at first, and a report also names the texts on
which only the two ways of reading differ. Two folds from F: what can't be marked goes straight to the read without stops, and reads on
own units leave the brain's kept latencies in place, which the next lesson needs.

**Answered by A and B** (17:49Z and 17:52Z, for practice homes only): (i) a read on the units a problem hears is good enough for rule (f), with
points 3 and 6 as they stand now; (ii) the third time without a stop is right in practice, not on the live brain.

## 9. Beside memory units (2027-01-02; for A and B to read)

Rule 3 (d) reads, from this date: **another order of the units, or a PLAIN unit that hears another unit: read all.** The line in section 7
that counts a memory unit as a unit that hears a unit no longer holds.

Why it may: a memory unit (G3) hears no other unit. What it remembers starts new at every episode, so whether it spikes is
a function of the unit and of the texts and roles of that episode alone, in their order. A changed memory unit can therefore change
an old answer only on an item in which it spikes, as it was or as it is now. Three things are done for it:

1. **The item is asked as a whole and not turn by turn**: an earlier turn can make a memory unit spike on a later one. The question goes to the
   engine's own cells (`MemoryCells`), so there is no second copy of the memory's rule, and no slack is needed.
2. **Its kind** (`cell`) is one of the fields of rule (c). All the others were there.
3. A read on own units leaves out memory units too that the problem does not hear. A leak out of a scope still shows only in a read on all units
   (rules (e) and (f)), and the text chosen for it is now also one on which a memory unit spikes.

Unchanged: rules (a), (b), (e) and (f), the 25 checks side by side at a start, every planted case, and a plain unit that hears a unit, which is read in full.
Planted for it in `tests/test_g3_mixed_kinds.py`, each on a memory unit: a changed weight, a unit switched off, one gone, a changed feed column, a scope
widened to the problem, and the text that rule (e) picks for a unit that the problem does not hear.

**This holds while a memory unit draws nothing at random. If noise is ever put on these units, both lapse: the limited check then reads in full
and no spikes are kept** (A). The second is `grown_code.memory_spikes`, which keeps for each episode which units spiked.
