# Learning again: the five owed items (2027-01-01, addition to DESIGN-1229-r7.md)

DESIGN-1229-r7.md stays as signed. Where this text differs from its 6.1, 7.3 and 7.4, this text is newer. The part stays
off (`RELEARN_LIVE`); the first live use is Luan's own yes. Seed 9900 is exposed: practice, no claim.
Programs and rows: `/mnt/project-files/relearn-1228/full-size-0101/`.

## 1. The stop at a start is now about lessons, not about units (A, B, E). This path is not off
Before: a start refused altogether if units of a refused problem joined at it, and any other problem was taught after.
Now: it refuses if (a) a skipped lesson of a refused problem, or its `relearn` row with new return weights, may have moved the
return weights of some units, and (b) a problem that hears one of those units was taught or corrected after it.
The name stays `SHARED_ADMIT_REPLAY_OWNER_REFUSED`.
- **Wider:** it needs no admission. That was the gap.
- **Narrower, twice.** A problem that doesn't hear the units can't be changed by them. And under the gated teaching rules
  (every `gs.` problem, and every new bind on the live home) the return port gets no reward, so a lesson moves no return weight
  at all: 0 of 99 moved in 25,600 lessons. The exception is a group with unit credit (the factory's `credit` mark, with or
  without `answer`; A and E): its lessons do move them, and it counts. Such a start goes on, and nothing is different from the run without a crash.
- Only the weights are shared. The traces of a lesson (`eligibility`, `pre`, `post`) belong to each problem's own view of the
  port, so a skipped lesson's missing traces reach no other problem (B's question, A's answer).
- It is about what may have moved, not what did: with the older reward rule a lesson that changed nothing counts too.

## 2. A save at the end of such a start (D)
If a start has skipped lessons of that kind, it saves once before anything is taught. What is taught next is taught beside
these weights, and the next start must not take it for a lesson beside the right ones.
If that save can't be written, learning closes by name at once (`SKIPPED_LESSONS_NOT_SAVED`) and nothing is taught (B).
**What it costs:** the skipped lessons of every refused problem of that start, also of one that didn't cause the save (F), are then behind it, as after any normal close. If the
refusal had a passing cause, an ordinary restart no longer brings the problem back by itself; `relearn_posed` does.

## 3. Return weights that really moved (E)
`test_return_weights_that_learned_for_real_come_back`: two problems under the older reward rule, where the return weights do
learn. Six lessons in the save, six after it. The units' weights and the reader come back to the bit. Nothing in it is set by the test.
No exam belongs to such a problem, so the row says `open: [0, 0, false]`: nothing was compared by the relearn itself.

## 4. Full size, with times (one cloud core, two or three other jobs beside it)
| | crash halfway, two problems | answers lost, two problems | answers lost, three problems |
|---|---|---|---|
| learned again | gs.t1.q3.1 (save at lesson 12,800 of 25,600) | gs.t0.p3.0 | gs.t0.p3.0 |
| time | 206 s | 229 s | 258 s |
| check texts wrong | 0 of 288 | 0 of 288 | 0 of 288 |
| its weights | as in the run without a crash | as at its first solve | as at its first solve |
| the other solved problems | unchanged | unchanged | unchanged |
| after one more start | the same | the same | the same |

The two homes with lost answers are those of `connect-parts-1227/planted-0101` (weights turned around on purpose, then set aside).
The problem answers again, but it stays listed as set aside and lost for every claim.

**Repaired:** `same_as_solved` said false on those two homes although the weights are the same. That snapshot is from
before digests carried their form ("v2:"), by a problem that was alone then and shares units now. A digest without a form
doesn't say which kind it is, so now only an equal one says true, and an unequal one says null. The rows kept in the folder still say false.

## 5. The stretches without a stop
| place | time |
|---|---|
| reading the journal at the beginning, under the lock | 4.6 to 7.4 s with two problems, 11.4 s with three; grows with the journal |
| swap and save at the end, under the lock | 4.0 to 6.0 s |
| `_g9_copy_slice`, three problems | 0.5 s |
| `_relearn_heard`, only if return weights changed: one stretch per solved problem | 6.1 to 8.6 s, 21.6 s for three |
| one correction's lessons (387 to 770 lessons in all) | 0.6 to 1.6 s each time it runs |
| any other stretch | at most 1.9 s |

The first was not on the list of 6.1. **In night practice in pieces these stretches stand on the tick thread**, so an emergency stop
could wait up to about 11 s. **Before any live use (A and B):** learning again runs on a worker while the main thread serves
stops, as a typed correction does in PR 342; a limit is not enough, for the first stretch grows with the home. To show: during
the longest stretch, on the largest home at hand, a stop takes hold within 0.1 s. And the journal is read without the lock,
with only the newer rows taken under it, or chat and lessons wait as long. This is the one thing still open here.

## 6. The journal read, smaller and without the lock (2027-01-02; A and B)
Live practice already runs a whole piece, relearning included, on its worker, and the daemon looks for a stop every 20 ms.
So no new worker was needed. What changed is the read (`Brain._posed_rows`, used by `relearn_posed` and `set_aside`):
- one row at a time; of a bind row's value only what it combines is kept. `relearn_posed` leaves other problems' lessons out;
  `set_aside` keeps every lesson's number and owner, for PR 355's count of the lessons that came after a save;
- a direct `relearn_posed` reads without the lock (in pieces the night lets go of it at each stopping place, F), with a stopping place after every 100 rows (F: each one counts as a lesson of the
  night). If a posed row was written meanwhile, or the lake was rewritten, it reads again, also without the lock (B).
  Only the mark of the last row is taken under the lock, because a row is marked just before it is saved (E, F). After three
  times it refuses by name (RELEARN_MOVED), with no row, and a later night tries again.

| | before | now |
|---|---|---|
| journal of the 25-rule brain (`brain25/fast27`, 5.6 GB) | killed for lack of memory on 16 GB, other jobs beside it | for `relearn_posed`: 211 s, highest memory 1.5 GB, longest collector pause 0.25 s. For `set_aside` (704,330 rows): 243 s, 1.6 GB, 0.36 s |
| full-size relearning, three problems | 233 s | 248 s (more jobs beside it), same result: 0 of 288 wrong |
| its longest stretch without a stopping place | 8.1 s (read), 5.9 s (swap and save) | 6.1 s (swap and save) |

The 25-rule brain opens with today's code, but refuses all 25 problems (its code is older), so no relearning could be measured on it.

**Stops over a whole relearning:** 1,453 pressed, all served, usually in 14 ms, the longest in 217 ms (the first of the process).
The presses came from a thread that the collector halts too, so few fell into a pause. For a person's press the lengths of the
pauses count, up to 1.1 s (A).
**But the 0.1 s of A and B is not met:** Python's memory collector halts all threads, so a press inside a pause waits for its end.
During relearning there were ten such pauses in 248 s, up to 1.0 s (1.1 s in the run before), and 0.25 s in the whole collection
forced right after the end. The same home without relearning, only ticking, pauses too: 0.24 to 0.37 s, about once a second.
`gc.freeze` after the start doesn't help there. So the cause is the engine's, but relearning makes single pauses longer.
**In place of the 0.1 s (A and B):** relearning owes that no single pause is longer than the same brain has without it, today 1.0
to 1.1 s against 0.37 s. Live use stays closed until the pauses are solved for the whole engine. Also owed: a whole relearning and
a whole `set_aside` with 25 problems, on the first such home that today's code opens, before `set_aside` is used on one.
**Together with PR 356** (the engine's repair for slow ticks), on a quiet machine, one run each: 1,676 presses over a whole relearning,
all served, usually in 14 ms, the longest in 192 ms (the first of the process). Nine pauses in 281 s, up to 1.23 s. The same home
without relearning: 16 pauses in 60 s, up to 0.56 s. So the term is still not met.
**Where the longer pauses come from** (`why.py`, `why2.py`, two more runs, without a claim): no pause waited for a thread to halt (0 ms
each), so the time is the collection itself. Each one began on the worker, while it was building or copying something large. Four of the eight during the
second run began while an old answer was checked (`read_held`, which copies the problem's state and puts it back), three of them the
longest: 1.04, 1.19 and 1.10 s. The others began in the journal read, a replayed lesson, `_relearn_keep` and the flush. The collector then
looked at 3.7 to 4.9 million objects, against 2.8 million at rest, and in the three longest threw away 0.85 million. At the
stopping places (`heap.py`) there were only 3.28 million, so the extra ones are mostly short-lived copies. Not tried: whether
fewer copies make the pauses shorter. That copy is in `posed_problem.py` (`_effect`), which changes only through T131's build.
Peak memory of the relearning: 2.2 GB (1.6 GB at its start). Programs and rows: `full-size-0101/stop*`, `idle*`, `read25*`, `why*`.
