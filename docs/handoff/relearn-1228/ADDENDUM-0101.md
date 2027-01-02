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
**What it costs:** the refused problem's skipped lessons are then behind the save, as after any normal close. If the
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
