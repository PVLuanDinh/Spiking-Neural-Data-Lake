# Plan: which memory should the brain use? Grown units with memory, the slow quarter, or both (G3 and G5), r2, 2027-01-02
**r2: r1 (0aeff264b31a) with reviewer B's four changes of 11:07Z. Not signed yet. Nothing has run but checks and times on seed 9900; no score of it was printed or kept.** It is the plan owed by 2027-02-14
(note sndl-memory-units-1228, its six points) and the plan that names the switch `slow_quarter`.

**START DATE: the look starts 2027-01-04, or as soon as its cost is settled. The counted run starts by 2027-02-15 and is read by 2027-03-15.**
The last day for both is 2027-04-30. If the look hasn't been read by then, the switch and the memory units go.

## 1. Questions
1. Does a brain that grows units with memory still need the slow quarter of the reservoir? If units alone do as well as both, the quarter goes.
2. Which kind of unit stays (alif, autapse, dendritic), or has each its own job?
3. In the engine's own path: do the answers pick the units? A twin that reads shuffled answers must solve at most half of the seeds.

**What is known.** Units of all three kinds solve one cue over 256 fillers, 28 of 28 seeds (RESULT-1229), but there shuffled twins solved 4 to 8 of 8, so
"nothing here shows that growth picked them". On MIXED words the search's alif sets beat the pool, random and shuffled twins on 48 of 48 used seeds, read
directly and not through the pool (RESULT-find fc5fb3c71219, signed). That practice is the basis of this plan. The quarter alone is wrong in 0.238 (MIXED) and 0.352 (NEW WORDS), today's pool in
0.387 and 0.438 (signed, 1,600 lessons).

## 2. Two steps
| | The look (this plan asks for its cost) | The counted run (opens only if the look says so) |
|---|---|---|
| Seeds | 48 used: 261746-261793, spent by the quarter's read | 28 fresh, claimed after the look |
| How | offline, all texts side by side, the engine's own functions | the engine's own path: Brain, Grower, PosedActor |
| Decides | quarter stays or goes; which kind stays; whether the run opens | whether grown, picked units hold a word, as a claim |
| Cost | **about 1.5 core-hours, stop at 3** | about 4.5 core-hours for one kind on 28 seeds, stop at 9; asked again then |

**Why the look is offline.** The engine can't feed a grown unit into the slow quarter today: `feed_law.ordinal_gain` refuses any pool with slow units. So "both"
needs a change of that law. The look shows first if it is worth one. In "both" the units use the feed drawn on today's pool of the same
seed (same wiring; the threshold, and so the law's gain, is the same in both). A fed spike that makes a slow neuron fire
also resets it, so "both" can lose some of what the quarter held. The engine would do the same.
**It stands for the engine.** On seed 9900, MIXED, a real Brain taught 480 lessons, grew its units and was taught 480 more. For alif, autapse, dendritic and alif.shuffled
the nine units and all 128 answers were the same as the look's (`engine.py.txt`). `look.py check` compares spikes of all six kinds with MemoryCells, the sets
with `memory_batch`, and the charge with the engine's pool and feed, on both pools, bit for bit.

## 3. The look
1,600 lessons, 64 questions with the lessons' filler words, 64 that also hold new ones. The reader is vrls160, which reads only the pool. Read after 480 and 1,600 lessons; 1,600 counts.

| Problem | Text | Why |
|---|---|---|
| **MIXED and NEW WORDS** | one cue, 16 to 64 fillers | question 1; the quarter's own problem |
| two, xor | two cues, 8 to 32 fillers, first XOR second | a job for a kind? |
| first counts | the cue comes twice, 4 to 16 fillers after each, the first counts | a job for a kind that latches? |
| **far, noise** | one cue, 300 to 400 fillers, noise 0.01 a tick on every pool neuron and every unit | point 4: plain quiet neurons fail here, alif didn't in A's try |

Arms, each on today's pool and on the quarter: no units; each kind (found, shuffled, random); each kind's partner with its memory cut. "far, noise" has
today's pool only, because the quarter is refused over more than 80 turns. Nine units, chosen from the first 64 lessons, as the engine does.
In "far, noise" the search reads its 64 lessons without noise; the noise comes when the chosen units and the pool run.

### How it is read (`read_look.py.txt`, once, after all 48 rows)
**Solved** = at most 6 of 64 wrong in both halves (the share of 29 of 32). **A kind passes a problem** if it solves it on at least 40 of 48 seeds and is wrong less often than
no units, its cut partner and its random twin (one-sided 95%), on today's pool.
- **Kind.** The first of alif, autapse, dendritic that passes MIXED and "far, noise" stays. The order is fixed now: alif fades by itself; the autapse lets go only at an
  episode's end, which the living brain doesn't have; the dendritic kind is told which turn is the question. Another kind stays only with a job: a problem that it passes and where it is
  more than 0.10 less often wrong than the first (95% bound). A kind without a job goes, with its partner.
- **Quarter.** It stays only if both together are wrong less often than the units alone by at least 0.02 on MIXED or on NEW WORDS, with the 95% bound above 0. **Otherwise it goes, but only after the kept kind has passed the
  counted run.** If that run is missed or never opens, the quarter comes back to A and B by 2027-04-30, so that the brain isn't left with neither memory. The doubt counts
  against it, because keeping it costs a law change, five refusals and a second pool. If it stays, the change of the feed law comes first, with its own review.
  *Written before the look:* read directly, found alif sets were wrong in 0.000 on MIXED, so a gain of 0.02 is hardly possible there and "goes" is likely. So the quarter
  has a second chance: if both together pass "two, xor" or "first counts" (on the quarter) and are wrong less often than the kept kind alone by more than 0.10 (95% bound), it goes back to
  A and B with that job.
- **Counted run.** It opens on 28 seeds if the kept kind solves at least 44 of 48 and the shuffled twin at most 18 (then each has a chance of at least 0.94 to keep its mark). Between these
  and 40 and 24, the frozen text takes enough seeds for 0.9 on each of the two, or A and B say no run. Over 24 no run opens on this problem. Then the words are "it holds a word;
  nothing shows that the answers picked it", and A and B decide on the kind by 2027-04-30.
- **No kind passes:** no counted run, and the quarter comes back to A and B, because then it is the only memory left.
- VOID: a row is missing or the program fails. Then nothing is read before A and B answer.

The look is on used seeds. It decides what is removed and what is tried next; it proves nothing about the units. The quarter's removal needs no fresh seeds: its gain over today's pool stays signed as it is.

## 4. The counted run (its frozen text comes after the look, to A and B)
- MIXED and NEW WORDS become one registered memory problem, in the closed lists `MEMORY_PROBLEMS` and `MEMORY_GROWTH_PROBLEMS`. Built after the look, off, reviewed by E and F.
- 28 fresh seeds (or more, see section 3), one batch of nine units after a failed first attempt, 480 lessons before and after (1,600 if the look says that 480 are too few).
- Arms: the kept kind, its **shuffled twin grown by the engine's own path**, its cut partner, no units. Any kind kept for a job gets its problem too, and its cost is asked with it.
- **Pass** (the numbers are for 28 seeds)**:** the kind solves at least 23 of 28 with a mean of at least 0.90 in both halves; the shuffled twin solves at most 14 of 28; the kind beats twin, partner and no units (exact
  sign test, p below 0.05 each, all needed). Then, and only for this problem, "growth picked them" may be said.
- **The kind itself fails** (under 23, under 0.90, or not better than its partner or no units): it goes by 2027-04-30.
- **Only the twin spoils it** (more than 14, or the kind isn't better than it): "it holds a word; nothing shows that the answers picked it", and A and B decide on the kind by 2027-04-30.

## 5. What this plan doesn't hold
- **No memory problem beside a solved one.** That is piece 2's text, by the thread "Mix different kinds of problems in one brain" (NEXT-PIECES-r2, section 2; the first half of what (p) 6
  promises). That text decides what becomes of (q) and `mark_memory`. If it isn't signed by 2027-02-14, or doesn't use them, they go in the next batch. Its memory problem should use alif
  units on today's pool; if the look keeps another kind, I tell that thread. `HELD_FILLERS` stays until that text replaces it.
- **No arm, seed or pass mark shared with the growth thread's own question** (g3-growth-loop.md 2.10).
- Nothing live. A pass turns nothing on.

## 6. Limits, said with every result
- The search misses an odd number of three cues, which of two words came first, and the first of several cues (partners/RESULT-LOOK). "first counts" has two cues only.
- A plain count over the 64 lessons names the cue words too, and a program that stores one word solves MIXED. The claim is about neurons that grow, not about a hard problem.
- Texts from rest, about 30 words, made-up sentences. The engine has no noise in this path, so "far, noise" is offline only.

## 7. Pins
look 5d5c82ac0170, read_look f356de6dd41c (self-check: seven planted cases), engine cc979c1bb52e. cue_texts, look2, weaker as in docs/handoff/d2/slow_quarter_1229/; engine.py also uses run.py.txt of
docs/handoff/g3-memory-units-1228/ without its last line, as mu_run.py. Source: main f9fccb6de. Before the start the three programs are checked again on the commit that is then main.
Times on seed 9900, one thread: 16 s, 11 s, 10 s and 74 s for the four problems; the Brain 2 to 3.4 minutes a kind, half of it the search.
