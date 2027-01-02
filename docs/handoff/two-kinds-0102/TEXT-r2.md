# One new problem that needs two kinds of old answers: text r2, January 2, 2027

Piece 3 of `next-pieces-0102/ROUND-2-r2.md` (629c4e7768f3). Owner: thread "Combine different kinds of old answers". **The rule, the bars and the reading go to F or D alone.**
A and B have read a sealed result; until January 5, 01:57Z they give only one dated line on scope and safety, asked for in part 6. This text compares itself with no other test.
**r2 = r1 (d2f527e65480) with reviewer F's five changes (F1 to F5 below) and part 6 as A and B signed it.** Each was written before any brain was opened for this piece.
Practice: two used seeds (9900, 9901), throwaway brains, in the cloud, switched off. Never evidence for a plan row.

## 1. In one line
A brain that has solved a memory problem (f64) and a word rule (`gs.t0.p3.0`) gets a new problem whose answer is "exactly one of those two says yes". A group of 36 new neurons hears the two old answers, no words, and learns the rule from 32 lessons.

**What it shows, if it passes:** old answers of two different kinds, one from neurons with memory and one from plain neurons, can be used again in one new problem.
**What it doesn't show:** the two parts are given, not found or chosen. The 36 neurons are new, and their wiring is written by hand. With all four pairs of answers the group is a written-out table; the reader learns which rows mean yes.

**Known beforehand:** both parts were learned on both seeds in PR 372's practice, with every never-taught answer right (32 of 32 and 96 of 96). A group of this form has learned "exactly one" from 24 lessons on eight used seeds, 9900 and 9901 among them,
with answers given by hand. So a pass is likely. **New (F5): on 9901 the order word rule, then f64. PR 372's practice had f64 first there,** so that f64 is learned after the word rule on 9901 isn't known beforehand.
Also new: a part with a memory reader and a 66-turn lesson, each part with an episode of its own, and real answers of two kinds.

## 2. The problem
- **One question** = a conversation for f64 (a cue, 64 filler words, f64's question) and then a five-word sentence. Right answer: yes when exactly one of these is true: the cue says yes (f64's true rule), the sentence says yes (`gs.t0.p3.0`'s true rule).
- **Each part gets its own episode:** f64 hears the 66 turns, the word rule hears the sentence. The group's own turn is the sentence; its 36 neurons hear no word, while the shared pool hears the sentence, as in every group of this form.
  The sentence alone can't give the answer: in each class of sentences the cue is yes half the time.
- **Sentences:** slot q's, which share no text with what `gs.t0.p3.0` was taught or examined on (counted on both seeds: 0 shared). **Conversations:** new filler draws, on streams of their own.
- **32 lessons,** 8 for each of the four cases: the first 8 word groups of slot q's taught block. **Exam: 128 questions, 32 for each case,** slot q's validation block. No sentence of the exam is in a lesson. The cue is dealt by a seeded shuffle within each class of sentences, in blocks of 32.
- **Right answers come from the true rules.** The group hears what the parts really say. No question is dropped because a part was wrong.
- Taught 25 rounds of the 32 lessons, once. Each part answers a lesson's question once and the rounds name those recorded answers. In the exam both parts answer afresh.

## 3. The bars
Counted on 128 exam questions in each brain. Every wrong answer counts, also one that a part caused.

| | Bar | Guessing |
|---|---|---|
| **1. "Exactly one says yes"**, the group in the brain | at most 2 of 128 wrong, in both brains | always no: 64 wrong |
| **2. No older answer changes** | f64's 960 lessons (every distinct one it was taught) and 32 never-taught questions, the word rule's 128 and 96: every answer and drive bit for bit as at its solve, after the group's birth, after it is taught and after a restart. The group's 128 exam answers are the same after the restart. **Compared also when bar 1 is missed and nothing is marked solved (F3)** | |
| **3. Shuffled old answers fail,** "exactly one" | at least 32 of 128 wrong, in both brains, in each of three arms: both answers, only f64's, only the word rule's come from another question, in lessons and exam | 64 expected, spread about 6 |

**How answers are shuffled (F4).** The seed of each arm is its name in the program (`two-arms:{arm}:{split}:{seed}`), fixed before the run. Within the 32 lessons, and apart from them within the 128 exam questions, the questions stand in a shuffled ring and each gets what the parts said to the next one, so none keeps its own.
"Both" moves the two answers together, from the same other question. A fresh group is taught for each arm.

**An old problem that isn't solved in its own run (F2):** that seed is "not tested". No second try, and the page says so.

All three met in both brains = passed. Anything else = not passed, and the page says which one and why. An arm of bar 3 under 32 means that the task doesn't need that part, so bar 1 then says nothing.

**Beside it, reported without a bar:**
- **"Both say yes"**, the same lessons and exam with the other rule, on a group beside the brain. Always saying no gets only 32 of 128 wrong here, so wrong answers are shown for each case.
- **36 neurons that hear ONE answer each,** "exactly one" and "both", beside the brain.
- **Wrong answers for each of the four cases,** and each part's own wrong answers on lessons and exam.
- **A counting program:** a table of the four pairs, filled from the same lessons in the same order. How many lessons until all four rows are filled, and its wrong answers on the exam. It will most likely do as well as the group; that is said in the same sentence as the group's number.
- **New neurons from words alone:** 45 neurons with memory (`memory.alif.v1`, the most that (r) gives such a problem), picked by today's memory source from the whole conversation, sentence included, with f64's reader. **The 45 are taken in one draw (F1):** several draws of nine pick the same neurons again. Once with the same 32 lessons and once with 128, 25 rounds each. **The source picks from the first 64 lessons at most, so the run with 128 picks from 64.**
  The kind is named because plain neurons can't hold f64's cue over 64 words. It hears nothing of the old answers. It is one try of one source: "these 45 neurons got N wrong", never "new neurons can't".

## 4. How it runs
1. A new home, marked `flat_mixed_v1`. `gs.t0.p3.0` is learned (exam.v2, column.v2, floor99.v1, core `many_brains.v3`), then f64, as in PR 372's practice. This order lets the fast training core do the word rule.
2. A new process: the older answers are compared; the problem is opened on the ledger, its 36 neurons are born (`grow_pairs`), taught and examined. The older answers are compared after the birth. Then the group is marked solved, if bar 1 is met, and they are compared again either way.
3. A new process: the comparison after the restart, older answers and the group's.
4. The arms "beside the brain" run on a copy of the finished home, each in a throwaway group with the same wiring, placed by hand. Nothing is written to the brain.
   The program also teaches the same hand-placed group with the answers unshuffled, as its own check that such a group learns there at all.

**Tries: one for each seed.** No second seed, order, number of lessons or setting for the same claim. A process that the machine stopped starts again from the copy taken before its step, and each such return is listed. If a fault of the program is found, F or D sees it before any run is repeated. Every run is shown.
Each later change to these terms is dated here.

**Cost:** about 2.3 core-hours for both seeds (r1 said 1.5). Measured on a small planted brain: one lesson for the neurons from words takes 0.4 s, so their 8,000 lessons are 1.2 core-hours with the search. The rest by PR 372's own times: 1.1. Stop at 3 and ask; above 5 the coordinator is told first.
**Dated change, January 2, 17:12Z, before any result of the new problem was read:** the run may go on to 5 core-hours and stops there whatever its state. Reason: this cloud machine is two to four times slower than the one PR 372's times came from, so the sum comes to about 4. Asked at 1 core-hour, allowed by the coordinator at 17:00Z. Nothing else changes.

## 5. The build (off, on PR 372)
- `readout/taught_problems.py`: one closed list, `TWO_PROBLEMS` = `two.xor`, `two.and`, with the two episodes of each question. No live caller. Kept to 2027-04-30; by then in a signed plan with a start date, or deleted.
- Everywhere a group's parts are asked about the group's own text (the mark, growth's read, the spoken rule, the check after a restart), each part gets its own episode. For every group that exists today that is its own text, as now. The limited check of saved answers doesn't speak for such a group; it is read in full.
- These problems bind only as a `pairs.v1` group over exactly these two parts in this order (`TWO_GROUP_ONLY`).
- `grow_pairs`, the list of kinds and the later poses: part 6.
- The practice's program stays outside src.

## 6. Scope and safety: one dated line, signed by A and B, January 2, 14:14Z
B's wording (`B-ANSWERS-1228.md`, 14:13Z), signed by A with the words in brackets. In `g3-growth-loop.md` after (r):

> 2027-01-02, to (r) 2, 3, 4 and 9, throwaway homes only, multi-problem port on: `two.xor` is a kind, under (r)'s terms for every other kind, the floor included. Its 36 units are born once, hear the answers of two solved problems and no word, and carry only their own problem's scope on each birth row (both checked before the first one is written). For a `pairs.v1` group that `pairs_check` has passed before the first birth row, and for nothing else, `HELD_FILLERS` is not asked. In its place every solved problem's answers and drives on every distinct lesson are compared, bit for bit, after the birth, after the group is solved and after the last restart. No later problem is posed in such a home: refused by name. "Held side by side, not combined" is not said of it. `pick_sets` stays refused. Homes marked before don't take it. Ends with (r), 2027-04-30.

Planted cases, all refused by name before any new row: a unit that hears a word; birth rows without a scope, with a second problem or with another one in it; the parts swapped; the live home; an unmarked ledger (there `HELD_FILLERS` stays); any pose after the group. A group that a second call finishes goes through the same two checks.
The floor: 32 lessons, 52 in the budget.
