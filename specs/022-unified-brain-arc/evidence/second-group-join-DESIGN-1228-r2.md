# A second group joins a shared population (r2)

2026-12-28, architecture thread. This is the text owed by section 6 of pairs-group-born-DESIGN-1227.md (r2, sha 4c3dd0755e88), item T3: "The joining check in engine/brain.py has to look at the scope, as `admit` does." Off like the rest of the group: nothing in the living brain calls it (PAIRS_LIVE).

**Signed on r1 (cf195a8365a7), 2026-12-28 02:41Z: B as it was, A with a stricter rule 2. Their changes are in this version and in commit 0c1c04a9.** C and D are asked to read it.

## 1. The fault
On a shared population each neuron carries a scope: the list of problems its column feeds. `admit` (ordinary growth) judges the silence of a scoped neuron only on the problems in its scope. The joining of a new reader (`_g9_port_join`) did not look at the scope. It judged each new neuron on the words of every solved problem and of every composite. The neurons of a second group on the same two parts listen to the same delivered answers as the first group's, so they were refused, always. One brain could hold one group.

## 2. The rule
1. A joining neuron with a scope is judged for silence on the problems in its scope. One without a scope is judged on all, as before.
2. In return, if any joining neuron has a scope, before the bind is written:
   - the held_out.v1 record of **every solved problem and of every composite that has had a lesson**, marked or not, is read before and after the joining, and must be the same bit for bit (`compare_held_out`, one key);
   - the scope tripwire runs over every reader, the new one included: no reader may take a non-zero feed from a neuron whose scope leaves it out.
   A problem that is bound but was never taught has no answers to keep, so it gets the tripwire only. The port report says which problems were compared and which had only the tripwire.
   If either fails, the bind is refused, by the names of what moved, and the population is put back as it was.
3. `grow_pairs` rehearses the joining before its first birth (as signed), so a refusal costs no neuron and writes nothing.
4. A restart applies the recorded bind as decided. That is unchanged.

This is `admit`'s rule (the "B form" in its comment, in the code since 2026-12-14: silence in scope, the staged read, the tripwire), applied to the joining. No bar is lowered for a neuron that can reach a problem.

## 3. What is not judged, said plainly
- The held_out.v1 record covers a problem's taught texts (one round of its lessons), not every text. That a neuron outside the scope changes no answer on any other text follows from the feed: its column is set to 0 for that reader in the one place where a read sums the feed (`posed_problem.py`, "a column feeds only the readers in its unit's scope"), for composites too. A composite's second way of answering (`answer: out_v1`) reads only its own neurons, and the neurons of a pairs.v1 group have no vote at all.
- A problem outside the scope that was never taught gets no record compared. The tripwire covers it. Before, a loud neuron was refused on it.
- The records are of taught texts. So the first counted use of a second group also asks each earlier group its fresh texts, before and after (B).
- Cost: two reads of the record for each solved problem, at the rehearsal and at the bind. One such read of all taught texts took about 10 s on a copy of practice brain 9000 (234 neurons, four brains and tests running beside it). So with 4 solved problems about 160 s for one joining (4 reads each). It grows with the number of solved problems: with 25 of them about 17 minutes a joining. Owner of a cheaper check: this thread, by 2027-02-28, before a brain gets that full (A).

## 4. Tests
New, in tests/test_pairs_group.py, on the small shared population with two problems grown there:
- a first group is taught "exactly one", then a second group on the **same two parts** is born, joins and is taught "both". Each gets at most 1 of 64 new texts wrong. The held_out records of all five earlier problems are equal before the joining, after it, and after the second group's 192 lessons. After a restart all six records are equal and the second group still answers right.
- without scopes the second group is refused, as before ("fire on composite"), and nothing is written.
- a first group that was taught but that nobody marked is protected too: when its record moves, the joining is refused and names it (A).
- with a feed that ignores the scopes it is refused by the tripwire, after the append, and the lake, the ledger and the population are as they were.
Removed: the old test's lines that a second group is refused.

**Once at real size** (exploratory, spent seed 9000, results/second-group-1228/): on a copy of practice brain 9000's part 2 (234 neurons, two grown recipes and their "both" group), a second group was born on the same two recipes and taught "exactly one of the two" with the same 36 lessons. It got 0 of 224 wrong (128 exam texts, 96 held out). The first group still got 0 of 224 wrong, and the records of the first group and of both recipes were the same after the joining and after the lessons. 36 new neurons; birth and joining took 93 s of computing. The first group was not marked solved there, and it was one try on one brain, so it shows that it can work, not how often.

Limits of the small tests: the two parts say what the lesson says they do (their own answers are not tested here). 

## 5. Settled
1. A and B: a bound but never taught composite gets the tripwire only. A: a taught one is compared, marked or not (rule 2).
2. A and B: "one such group per brain" may go from texts that are not signed yet. Each says how many groups its brain holds. The signed old-answers text and its practice stay as they are.
